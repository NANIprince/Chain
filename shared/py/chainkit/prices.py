"""价格引擎：下载期货日线收盘价和美元兑人民币汇率，写入品种的 data/prices.js。

品种脚本里需要的设置（大写变量）：
    NAME           中文品种名，如 "铜"
    NS             数据文件的全局变量名，如 "CU"
    SERIES         [(id, 来源, 代码, 名称, 单位, 换算, 显示, 来源说明), ...]，列顺序就是 prices.js 每行的顺序
                   来源：inner = 新浪国内期货；global = 新浪外盘期货；yahoo = 雅虎财经；fred = 美联储圣路易斯分行 FRED 序列（月度等，免密钥 CSV）；
                         func = 自定义函数（代码位置放一个函数 f(since) → {日期: 收盘价}）
                   换算：见 shared/units.js（usd、usc_bu、usc_bu56、usc_lb、usd_gal、cny、cny_vat9、cny_vat13……）
                   显示：主线 = 粗线；隐藏 = 默认不画（点图例打开）；显示 = 默认画细线；价差 = 只用来算价差
可选：
    YAHOO_FALLBACK {新浪代码: 雅虎代码}，新浪失败时用
    FALLBACK_MAIN  主线抓不到时改用哪条序列（id）当粗线
    SPREAD         价差：一条 dict 或多条 list，{"id", "name", "legs": [[序列id, 系数], ...], "zeroLine", "kpiLabel", "kpiNote", "note", "axis"}
    SPREAD_AXIS    多条价差时小图的纵轴说明
    TEXT           页面文字：{"mainLabel", "kpiLabel", "taxToggle", "unit"}
    CONV_NOTE      写在 prices.js 开头的换算说明（一行）
    PRICE_FX       汇率列，默认 ["CNY"]
    DERIVED        由已下载序列算出的折算序列：[{"id", "name", "unit", "conv", "display", "note", "legs": [[序列id, 系数], ...], "const": 常数}, ...]
                   值 = Σ 系数 × 序列 + 常数，任一腿缺数据时为 null；排在 SERIES 之后
    MIN_MAIN       主线至少要有多少天才写文件，默认 100（逐页回补的自定义来源第一次可以设小一点）
"""
import argparse, datetime, json, os, re, tempfile, time, urllib.parse
from .common import rebuild_home, load_cfg, get as _get, file_age_days, soft_run

SINA_INNER = "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{sym}=/InnerFuturesNewService.getDailyKLine?symbol={sym}&_={ts}"
SINA_GLOBAL = "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{sym}=/GlobalFuturesService.getGlobalFuturesDailyKLine?symbol={sym}&_={ts}&source=web"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sym}&cosd={since}"
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={a}&period2={b}&interval=1d"
FX = "https://api.frankfurter.dev/v1/{a}..{b}?base=USD&symbols=CNY"

DEFAULTS = {"YAHOO_FALLBACK": {}, "SPREAD": [], "SPREAD_AXIS": None, "TEXT": {}, "FALLBACK_MAIN": None, "CONV_NOTE": "", "PRICE_FX": ["CNY"], "DERIVED": [], "MIN_MAIN": 100}
C = None          # 当前品种设置
TRIES = 4


def get(url, referer=None):
    h = {"User-Agent": C.UA}
    if referer:
        h["Referer"] = referer
    return _get(url, h, tries=TRIES)


def parse_rows(rows, since):
    out = {}
    for r in rows:
        if isinstance(r, dict):
            d, c = r.get("d") or r.get("date"), r.get("c") if r.get("c") is not None else r.get("close")
        else:   # 兼容数组格式 [日期, 开, 高, 低, 收, 量]
            d, c = (r[0], r[4]) if len(r) >= 5 else (None, None)
        try:
            c = float(c)
        except (TypeError, ValueError):
            continue
        if d and str(d)[:10] >= since and c > 0:
            out[str(d)[:10]] = (round(c, 4) if c < 20 else round(c, 2)) if c < 10000 else round(c)
    return out


def sina_daily(kind, sym, since):
    """新浪返回 JSONP：var _B0=([{"d":"2005-01-04","c":..}, ...]); 外盘为 {"date":..,"close":..}"""
    url = (SINA_GLOBAL if kind == "global" else SINA_INNER).format(sym=sym, ts=int(time.time() * 1000))
    txt = get(url, referer="https://finance.sina.com.cn")
    m = re.search(r"\((\[.*\])\)", txt, re.S)
    if not m:
        raise SystemExit(f"新浪 {sym} 返回格式变了，前 200 字：{txt[:200]!r}")
    return parse_rows(json.loads(m.group(1)), since)


def yahoo_daily(sym, since):
    a = int(datetime.datetime.fromisoformat(since).replace(tzinfo=datetime.timezone.utc).timestamp())
    data = json.loads(get(YAHOO.format(sym=urllib.parse.quote(sym), a=a, b=int(time.time()) + 86400)))
    res = data["chart"]["result"][0]
    closes = res["indicators"]["quote"][0]["close"]
    rows = [{"date": datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date().isoformat(), "close": c} for t, c in zip(res.get("timestamp") or [], closes) if c]
    return parse_rows(rows, since)


def fred_series(sym, since):
    """FRED CSV：observation_date,值；缺值为 "."。"""
    out = {}
    for line in get(FRED.format(sym=sym, since=since)).splitlines()[1:]:
        d, _, v = line.partition(",")
        try:
            if d >= since:
                out[d] = round(float(v), 4)
        except ValueError:
            pass
    return out


def fetch_series(kind, sym, since):
    """返回 ({日期: 收盘价}, 实际来源)。"""
    if kind == "func":
        try:
            return sym(since), "自定义"
        except (SystemExit, Exception) as e:
            print(f"  自定义来源失败：{e}")
            return {}, "无"
    if kind == "fred":
        try:
            return fred_series(sym, since), "FRED"
        except (SystemExit, Exception) as e:
            print(f"  FRED {sym} 失败：{e}")
            return {}, "无"
    if kind == "yahoo":
        try:
            return yahoo_daily(sym, since), "雅虎"
        except (SystemExit, Exception) as e:
            print(f"  雅虎 {sym} 失败：{e}")
            return {}, "无"
    try:
        out = sina_daily(kind, sym, since)
        stale = out and (datetime.date.today() - datetime.date.fromisoformat(max(out))).days > 30
        if len(out) > 100 and not stale:
            return out, "新浪"
        print(f"  新浪 {sym} " + (f"停在 {max(out)}，已不更新" if stale else f"只有 {len(out)} 天"))
    except SystemExit as e:
        print(f"  新浪 {sym} 失败：{e}")
    if sym in C.YAHOO_FALLBACK:
        try:
            return yahoo_daily(C.YAHOO_FALLBACK[sym], since), "雅虎"
        except (SystemExit, Exception) as e:
            print(f"  雅虎 {C.YAHOO_FALLBACK[sym]} 失败：{e}")
    return {}, "无"


def usd_cny(since, until):
    """欧洲央行参考汇率（美元兑人民币），按年分段下载，返回 {日期: 汇率}。
    同一天内各品种共用一份缓存（系统临时文件夹），一起更新时只下载一次。"""
    cache = os.path.join(tempfile.gettempdir(), f"chain-fx-usdcny-{since}-{until}.json")
    try:
        with open(cache, encoding="utf-8") as f:
            out = json.load(f)
        if len(out) > 100:
            return out
    except (OSError, ValueError):
        pass
    out = {}
    for y in range(int(since[:4]), int(until[:4]) + 1):
        data = json.loads(get(FX.format(a=max(since, f"{y}-01-01"), b=min(until, f"{y}-12-31"))))
        for d, v in (data.get("rates") or {}).items():
            if v.get("CNY"):
                out[d] = round(float(v["CNY"]), 4)
    try:
        with open(cache, "w", encoding="utf-8") as f:
            json.dump(out, f)
    except OSError:
        pass
    return out


def run(a):
    today = datetime.date.today().isoformat()
    px, used = {}, {}
    for sid, kind, sym, name, *_ in C.SERIES:
        px[sid], used[sid] = fetch_series(kind, sym, a.since)
        rng = f"{min(px[sid])} ~ {max(px[sid])}" if px[sid] else "无数据"
        print(f"  {name}：{len(px[sid])} 天（{rng}，{used[sid]}）")
    series = list(C.SERIES)
    main_id = next(s[0] for s in series if s[6] == "主线")
    fb = C.FALLBACK_MAIN
    if len(px[main_id]) < C.MIN_MAIN and fb and len(px.get(fb, {})) >= 100:
        fb_name = next(s[3] for s in series if s[0] == fb)
        print(f"  ⚠ 主线数据不足，改用 {fb_name} 作粗线")
        series = [(s[0], *s[1:6], "主线" if s[0] == fb else ("隐藏" if s[6] == "主线" else s[6]), s[7]) for s in series]
        main_id = fb
    if len(px[main_id]) < C.MIN_MAIN:
        raise SystemExit("主线数据太少，prices.js 未修改。")
    for d in C.DERIVED:   # 折算序列（如纽卡斯尔离岸价 + 运费 → 中国到岸价）
        days = set.intersection(*[set(px.get(i, {})) for i, _ in d["legs"]]) if d["legs"] else set()
        px[d["id"]] = {t: round(sum(w * px[i][t] for i, w in d["legs"]) + d.get("const", 0), 2) for t in days}
        used[d["id"]] = "无"
        series.append((d["id"], "derived", None, d["name"], d["unit"], d["conv"], d["display"], d["note"]))
        print(f"  {d['name']}（折算）：{len(px[d['id']])} 天")
    fx = usd_cny(a.since, today)
    print(f"  美元兑人民币：{len(fx)} 天")
    if len(fx) < 100:
        raise SystemExit("汇率数据太少，prices.js 未修改。")

    dates = sorted(set().union(*[set(v) for v in px.values()]))
    fx_days = sorted(fx)
    rows, j, last_fx = [], 0, None
    for d in dates:
        while j < len(fx_days) and fx_days[j] <= d:   # 欧洲央行假日沿用上一工作日汇率
            last_fx = fx[fx_days[j]]
            j += 1
        if last_fx is None:
            continue
        rows.append([d] + [px[s[0]].get(d) for s in series] + [last_fx])

    srcs = sorted({u for u in used.values() if u != "无"})
    cols = "、".join(f"{s[3]}（{s[4]}）" for s in series)
    ns = C.NS
    lines = [
        f"// {C.NAME}价格（日度）：由 scripts/update_prices.py 自动生成，请勿手改（重跑脚本即可更新）。",
        f"// 生成日期：{today}；来源：" + ("FRED 月均价" if srcs == ["FRED"] else f"{'、'.join(srcs)}期货日线收盘价（新浪为主力连续）") + "；汇率为欧洲央行参考汇率（假日沿用上一工作日）。",
        f"// 每行：日期, {cols}, 美元兑人民币。没有数据填 null。",
        "// " + (C.CONV_NOTE or "页面换算方式见 shared/units.js。") + "周度、月度由日度自动取均值。",
        "// 显示：主线 = 粗线；隐藏 = 默认不画（点图例可打开）；显示 = 默认画细线；价差 = 只用来算价差。价差和文字说明在 scripts/update_prices.py 的 SPREAD、TEXT 里改。",
        f"{ns}.pricesIsSample = false;",
        f"{ns}.priceSeries = [",
    ] + ["  " + json.dumps([s[0], s[3], s[4], s[5], s[6], s[7]], ensure_ascii=False) + "," for s in series] + ["];"]
    if C.SPREAD:
        lines.append(f"{ns}.priceSpread = " + json.dumps(C.SPREAD, ensure_ascii=False) + ";")
    if C.SPREAD_AXIS:
        lines.append(f"{ns}.priceSpreadAxis = " + json.dumps(C.SPREAD_AXIS, ensure_ascii=False) + ";")
    if C.TEXT:
        lines.append(f"{ns}.priceText = " + json.dumps(C.TEXT, ensure_ascii=False) + ";")
    if C.DERIVED:   # 折算序列不是独立的市场价格，首页价格预警跳过它们
        lines.append(f"{ns}.priceDerived = " + json.dumps([d["id"] for d in C.DERIVED]) + ";")
    lines += [f"{ns}.priceFx = " + json.dumps(C.PRICE_FX) + ";", f"{ns}.prices = ["]
    lines += ["  " + json.dumps(r, ensure_ascii=False) + "," for r in rows] + ["];"]
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n完成：写入 {a.out}（{len(rows)} 个交易日，最新 {rows[-1][0]}）。刷新浏览器页面即可。")
    if a.out == os.path.join(C.ROOT, "data", os.path.basename(a.out)):
        rebuild_home()


def main(g):
    global C, TRIES
    C = load_cfg(g, DEFAULTS)
    ap = argparse.ArgumentParser(description=f"更新{C.NAME}期货价格和汇率")
    ap.add_argument("--since", default="2015-01-01")
    ap.add_argument("--out", default=os.path.join(C.ROOT, "data", "prices.js"))
    ap.add_argument("--max-age", type=int, default=0, help="现有数据不超过这么多天就跳过（0 = 总是下载）")
    ap.add_argument("--soft-fail", action="store_true", help="下载失败时保留旧数据、不报错退出（给「打开图谱」用）")
    a = ap.parse_args()
    if a.max_age > 0:
        age = file_age_days(a.out, r"生成日期：(\d{4}-\d{2}-\d{2})")
        if age is not None and age < a.max_age:
            print(f"价格数据 {age} 天前已更新，跳过。")
            return
    print(f"下载{C.NAME}价格……")
    if a.soft_fail:
        TRIES = 2
        soft_run(lambda: run(a), "价格更新")
    else:
        run(a)
