#!/usr/bin/env python3
"""
原油价格更新脚本

作用：下载 ICE 布伦特原油、NYMEX WTI 原油（新浪财经外盘期货接口，失败时用雅虎财经 BZ=F / CL=F）、
      NYMEX RBOB 汽油和超低硫柴油（雅虎财经 RB=F / HO=F，用来算裂解价差）、
      上海国际能源交易中心（INE）原油主力连续日线收盘价（新浪财经期货接口），和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/桶：成品油 美元/加仑 × 42；INE 原油（元/桶，保税交割、不含增值税）÷ 汇率。

用法（在 oil-map 文件夹里打开终端）：
    python scripts/update_prices.py                # 下载 2015 年至今
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。新浪「主力连续」是各时期主力合约拼接，换月有跳空，看趋势够用。
交易所行情版权归交易所所有，本页面仅供个人研究。
"""
import argparse, datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "prices.js")

# 列顺序就是 prices.js 每行的顺序（日期之后）。显示：主线 = 粗线；隐藏 = 默认不画（点图例打开）；显示 = 默认画细线
SERIES = [
    # id       来源      代码    名称                              单位         换算       显示    来源说明
    ("BRENT", "global", "OIL",  "ICE 布伦特原油",                  "美元/桶",   "usd",     "主线", "洲际交易所（ICE Futures Europe），新浪财经外盘主力连续日线；备用雅虎财经 BZ=F"),
    ("WTI",   "global", "CL",   "NYMEX WTI 原油",                  "美元/桶",   "usd",     "隐藏", "纽约商业交易所（CME Group），新浪财经外盘主力连续日线；备用雅虎财经 CL=F"),
    ("RB",    "yahoo",  "RB=F", "NYMEX RBOB 汽油（折美元/桶）",    "美元/加仑", "usd_gal", "隐藏", "纽约商业交易所 RBOB 汽油期货，雅虎财经 RB=F 连续合约日线"),
    ("HO",    "yahoo",  "HO=F", "NYMEX 超低硫柴油（折美元/桶）",   "美元/加仑", "usd_gal", "隐藏", "纽约商业交易所 NY Harbor ULSD 期货，雅虎财经 HO=F 连续合约日线"),
    ("SC",    "inner",  "SC0",  "上海原油 INE（换算美元）",        "元/桶",     "cny",     "隐藏", "上海国际能源交易中心，新浪财经主力连续日线（保税交割，价格不含增值税）"),
]
YAHOO_FALLBACK = {"OIL": "BZ=F", "CL": "CL=F"}
# 价差（可以多条，画在下方同一张小图）。成品油期货先 × 42 折成 美元/桶 再相减。
SPREAD = [
    {"id": "3-2-1", "name": "3-2-1 裂解价差（美国炼厂毛利）", "legs": [["RB", 2 / 3], ["HO", 1 / 3], ["WTI", -1]],
     "kpiLabel": "3-2-1 裂解价差", "kpiNote": "3 桶原油炼 2 桶汽油 + 1 桶柴油的毛利",
     "note": "3-2-1 裂解价差 =（2 × RBOB 汽油 + 1 × 超低硫柴油）÷ 3 − WTI，是美国炼厂毛利的标准近似：走高说明成品油比原油紧，炼厂有动力提高开工；"},
    {"id": "柴油裂解", "name": "柴油裂解（超低硫柴油 − 布伦特）", "legs": [["HO", 1], ["BRENT", -1]],
     "kpiLabel": "柴油裂解价差", "kpiNote": "2026 年柴油危机的核心指标",
     "note": "柴油裂解 = 纽约港超低硫柴油 − 布伦特，反映中间馏分（柴油、航煤）的紧张程度；"},
    {"id": "汽油裂解", "name": "汽油裂解（RBOB − 布伦特）", "legs": [["RB", 1], ["BRENT", -1]],
     "kpiLabel": "汽油裂解价差", "kpiNote": "夏季驾车季通常走高",
     "note": "汽油裂解 = RBOB 汽油 − 布伦特，有明显季节性（夏季驾车旺季走高）。"},
]
SPREAD_AXIS = "裂解价差 美元/桶"
TEXT = {"mainLabel": "ICE 布伦特原油（国际原油贸易定价基准）", "kpiLabel": "ICE 布伦特原油", "taxToggle": False, "unit": "美元/桶"}
SINA_INNER = "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{sym}=/InnerFuturesNewService.getDailyKLine?symbol={sym}&_={ts}"
SINA_GLOBAL = "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{sym}=/GlobalFuturesService.getGlobalFuturesDailyKLine?symbol={sym}&_={ts}&source=web"
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={a}&period2={b}&interval=1d"
FX = "https://api.frankfurter.dev/v1/{a}..{b}?base=USD&symbols=CNY"
UA = "Mozilla/5.0 (compatible; oil-map/1.0)"
MAX_TRIES = 4


def get(url, referer=None):
    headers = {"User-Agent": UA}
    if referer:
        headers["Referer"] = referer
    last = None
    for i in range(MAX_TRIES):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
            time.sleep(2 * (i + 1))
    raise SystemExit(f"下载失败：{url}\n  原因：{last}")


def parse_rows(rows, since, scale=1.0):
    out = {}
    for r in rows:
        if isinstance(r, dict):
            d, c = r.get("d") or r.get("date"), r.get("c") if r.get("c") is not None else r.get("close")
        else:   # 兼容数组格式 [日期, 开, 高, 低, 收, 量]
            d, c = (r[0], r[4]) if len(r) >= 5 else (None, None)
        try:
            c = float(c) * scale
        except (TypeError, ValueError):
            continue
        if d and str(d)[:10] >= since and c > 0:
            out[str(d)[:10]] = (round(c, 4) if c < 20 else round(c, 2)) if c < 10000 else round(c)
    return out


def sina_daily(kind, sym, since):
    """返回 {日期: 收盘价}。新浪返回 JSONP：var _B0=([{"d":"2005-01-04","c":..}, ...]); 外盘为 {"date":..,"close":..}"""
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
    rows = [{"date": datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date().isoformat(), "close": c} for t, c in zip(res["timestamp"], closes) if c]
    return parse_rows(rows, since)


def fetch_series(kind, sym, since):
    if kind == "yahoo":
        try:
            return yahoo_daily(sym, since), "雅虎"
        except (SystemExit, Exception) as e:
            print(f"  雅虎 {sym} 失败：{e}")
            return {}, "无"
    try:
        out = sina_daily(kind, sym, since)
        if len(out) > 100:
            return out, "新浪"
        print(f"  新浪 {sym} 只有 {len(out)} 天")
    except SystemExit as e:
        print(f"  新浪 {sym} 失败：{e}")
    if sym in YAHOO_FALLBACK:
        try:
            return yahoo_daily(YAHOO_FALLBACK[sym], since), "雅虎"
        except (SystemExit, Exception) as e:
            print(f"  雅虎 {YAHOO_FALLBACK[sym]} 失败：{e}")
    return {}, "无"


def usd_cny(since, until):
    """欧洲央行参考汇率（美元兑人民币），按年分段下载，返回 {日期: 汇率}。"""
    out = {}
    y0, y1 = int(since[:4]), int(until[:4])
    for y in range(y0, y1 + 1):
        a = max(since, f"{y}-01-01")
        b = min(until, f"{y}-12-31")
        data = json.loads(get(FX.format(a=a, b=b)))
        for d, v in (data.get("rates") or {}).items():
            if v.get("CNY"):
                out[d] = round(float(v["CNY"]), 4)
    return out


def existing_age_days(path):
    try:
        with open(path, encoding="utf-8") as f:
            m = re.search(r"生成日期：(\d{4}-\d{2}-\d{2})", f.read())
        return (datetime.date.today() - datetime.date.fromisoformat(m.group(1))).days if m else None
    except OSError:
        return None


def run(a):
    today = datetime.date.today().isoformat()
    px, used = {}, {}
    for sid, kind, sym, name, *_ in SERIES:
        px[sid], used[sid] = fetch_series(kind, sym, a.since)
        rng = f"{min(px[sid])} ~ {max(px[sid])}" if px[sid] else "无数据"
        print(f"  {name}：{len(px[sid])} 天（{rng}，{used[sid]}）")
    series = list(SERIES)
    main_id = next(s[0] for s in series if s[6] == "主线")
    if len(px[main_id]) < 100 and len(px.get("WTI", {})) >= 100:
        # 布伦特抓不到时，用 WTI 当粗线
        print("  ⚠ 布伦特数据不足，改用 WTI 作粗线")
        series = [(s[0], *s[1:6], "主线" if s[0] == "WTI" else ("隐藏" if s[6] == "主线" else s[6]), s[7]) for s in series]
        main_id = "WTI"
    if len(px[main_id]) < 100:
        raise SystemExit("主线数据太少，prices.js 未修改。")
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

    cols = "、".join(f"{s[3]}（{s[4]}）" for s in series)
    lines = [
        "// 原油价格（日度）：由 scripts/update_prices.py 自动生成，请勿手改（重跑脚本即可更新）。",
        f"// 生成日期：{today}；来源：新浪财经期货主力连续日线收盘价（外盘失败时用雅虎财经）；汇率为欧洲央行参考汇率（假日沿用上一工作日）。",
        f"// 每行：日期, {cols}, 美元兑人民币。没有数据填 null。",
        "// 页面换算成 美元/桶：usd_gal 美元/加仑 × 42；cny 元/桶 ÷ 汇率（INE 原油保税交割、不含增值税）。周度、月度由日度自动取均值。",
        "// 显示：主线 = 粗线；隐藏 = 默认不画（点图例可打开）；显示 = 默认画细线。价差和文字说明在脚本开头的 SPREAD、TEXT 里改。",
        "OIL.pricesIsSample = false;",
        "OIL.priceSeries = [",
    ] + ["  " + json.dumps([s[0], s[3], s[4], s[5], s[6], s[7]], ensure_ascii=False) + "," for s in series] + [
        "];",
        "OIL.priceSpread = " + json.dumps(SPREAD, ensure_ascii=False) + ";",
        "OIL.priceSpreadAxis = " + json.dumps(SPREAD_AXIS, ensure_ascii=False) + ";",
        "OIL.priceText = " + json.dumps(TEXT, ensure_ascii=False) + ";",
        "OIL.priceFx = [\"CNY\"];",
        "OIL.prices = [",
    ] + ["  " + json.dumps(r, ensure_ascii=False) + "," for r in rows] + ["];"]
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n完成：写入 {a.out}（{len(rows)} 个交易日，最新 {rows[-1][0]}）。刷新浏览器页面即可。")


def main():
    ap = argparse.ArgumentParser(description="更新原油期货价格和汇率")
    ap.add_argument("--since", default="2015-01-01")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--max-age", type=int, default=0, help="现有数据不超过这么多天就跳过（0 = 总是下载）")
    ap.add_argument("--soft-fail", action="store_true", help="下载失败时保留旧数据、不报错退出（给「打开图谱」用）")
    a = ap.parse_args()
    if a.max_age > 0:
        age = existing_age_days(a.out)
        if age is not None and age < a.max_age:
            print(f"价格数据 {age} 天前已更新，跳过。")
            return
    print("下载原油价格……")
    if a.soft_fail:
        global MAX_TRIES
        MAX_TRIES = 2
        try:
            run(a)
        except SystemExit as e:
            print(f"⚠ 价格更新没有成功，继续使用旧数据。原因：{e}")
        except Exception as e:
            print(f"⚠ 价格更新没有成功，继续使用旧数据。原因：{e!r}")
        return
    run(a)


if __name__ == "__main__":
    main()
