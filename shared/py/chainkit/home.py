"""首页摘要：从 commodities.js 列出的各品种价格、新闻文件里，算出主线的周均价（美元）、近一周/近一年涨跌和最新新闻，
写入仓库根目录的 home-data.js。首页只加载这个小文件（几十 KB），不用把每个品种十年的日线都下载下来。
价格或新闻脚本跑完后会自动调用；也可以单独运行 python scripts/build_home.py。"""
import datetime, json, os, re
from .units import to_usd

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def js_array(txt, name):
    """取出 `XX.name = [ ... ];` 里的数组（数据文件每行一条 JSON）。"""
    m = re.search(r"\." + name + r" = (\[.*?\n\]);", txt, re.S) or re.search(r"\." + name + r" = (\[.*?\]);", txt, re.S)
    if not m:
        return None
    body = re.sub(r",\s*\]$", "]", m.group(1).strip())
    body = re.sub(r"^\s*//.*$", "", body, flags=re.M)
    try:
        return json.loads(body)
    except ValueError:
        return None


def commodities():
    txt = open(os.path.join(REPO, "commodities.js"), encoding="utf-8").read()
    out = []
    for blk in re.findall(r"\{\s*id:.*?\}(?=\s*,\s*(?:\{|\]|//))", txt, re.S):
        item = {}
        for k, v in re.findall(r"(\w+):\s*(\"(?:[^\"\\]|\\.)*\"|\[[^\]]*\]|true|false)", blk):
            item.setdefault(k, json.loads(v))
        out.append(item)
    return out


def iso_week(d):
    y, w, _ = datetime.date.fromisoformat(d).isocalendar()
    return f"{y}-W{w:02d}"


def ago(daily, days):
    if not daily:
        return None
    k = (datetime.date.fromisoformat(daily[-1][0]) - datetime.timedelta(days=days)).isoformat()
    for d, v in reversed(daily):
        if d <= k:
            return v
    return None


ALERT_SIGMA = 2.5      # 单日：最近一次涨跌超过过去三个月涨跌幅标准差的几倍，就在首页标红
ALERT_VOL_RATIO = 2.0  # 持续：最近 5 次涨跌的波动率超过过去三个月波动率的几倍，也标红
ALERT_RECENT = 5       # “最近几次”涨跌算持续放大
ALERT_WINDOW = 91      # 三个月（天）
ALERT_MIN_OBS = 20     # 三个月里至少要有这么多次涨跌才算（旬度、月度序列样本太少就不判断）
ALERT_FRESH = 7        # 最新一次价格距离文件最后一天超过这么多天，就不算“当前”异动
ALERT_CONFIRM = 1.0    # 国内主力连续合约的单日跳动，要同品种另一条价格同向动了这么多倍自身 σ 才算（排除换月假跳空）


def robust_sd(xs):
    """稳健标准差：1.4826 × 中位数绝对偏差。窗口里有过一两次暴涨暴跌也不会把 σ 拉大。"""
    xs = sorted(xs)
    med = xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2
    dev = sorted(abs(x - med) for x in xs)
    mad = dev[len(dev) // 2] if len(dev) % 2 else (dev[len(dev) // 2 - 1] + dev[len(dev) // 2]) / 2
    return 1.4826 * mad


def alerts(series, rows, derived):
    """每条市场价格（不含只算价差用的、折算出来的）判断两种异动：
    单日：最近一次涨跌幅 > 2.5 × 过去三个月涨跌幅的稳健标准差；
    持续：最近 5 次涨跌的均方根 > 2 × 同一个稳健标准差。
    国内“主力连续”合约换月那天会有假跳空，所以它的单日异动要同品种另一条价格在同一天（或前后一天）同向明显变动才算。"""
    if not rows:
        return []
    end = datetime.date.fromisoformat(rows[-1][0])
    stats = []
    for k, s in enumerate(series):
        if s[4] == "价差" or s[0] in derived:
            continue
        pts = [(datetime.date.fromisoformat(r[0]), r[1 + k]) for r in rows if 1 + k < len(r) and isinstance(r[1 + k], (int, float)) and r[1 + k] > 0]
        if len(pts) < ALERT_MIN_OBS + ALERT_RECENT + 1:
            continue
        rets = [(pts[i][0], pts[i][1] / pts[i - 1][1] - 1) for i in range(1, len(pts))]
        recent = rets[-ALERT_RECENT:]
        start = recent[0][0] - datetime.timedelta(days=ALERT_WINDOW)
        win = [r for d, r in rets[:-ALERT_RECENT] if d >= start]
        if len(win) < ALERT_MIN_OBS:
            continue
        sd = robust_sd(win)
        if sd <= 0:
            continue
        stats.append({"s": s, "rets": dict(rets), "recent": recent, "sd": sd,
                      "roll": "主力连续" in str(s[5] if len(s) > 5 else ""), "fresh": (end - pts[-1][0]).days <= ALERT_FRESH})

    def confirmed(st, d, sign):
        for o in stats:
            if o is st:
                continue
            for dd in (d - datetime.timedelta(days=1), d, d + datetime.timedelta(days=1)):
                r = o["rets"].get(dd)
                if r is not None and r * sign > 0 and abs(r) >= ALERT_CONFIRM * o["sd"]:
                    return True
        return False

    out = []
    for st in stats:
        if not st["fresh"]:
            continue
        s, sd = st["s"], st["sd"]
        d_last, r_last = st["recent"][-1]
        if abs(r_last) > ALERT_SIGMA * sd and (not st["roll"] or confirmed(st, d_last, 1 if r_last > 0 else -1)):
            out.append({"kind": "jump", "name": s[1], "date": d_last.isoformat(), "chg": round(r_last, 5), "sd": round(sd, 5), "z": round(abs(r_last) / sd, 1)})
            continue
        # 持续放大：先剔除没经交叉确认的换月跳空，再算最近几次涨跌的均方根
        rs = [r for d, r in st["recent"] if not (st["roll"] and abs(r) > ALERT_SIGMA * sd and not confirmed(st, d, 1 if r > 0 else -1))]
        if len(rs) >= ALERT_RECENT - 1:
            vol = (sum(r * r for r in rs) / len(rs)) ** 0.5
            if vol > ALERT_VOL_RATIO * sd:
                out.append({"kind": "vol", "name": s[1], "date": d_last.isoformat(), "from": st["recent"][0][0].isoformat(), "vol": round(vol, 5), "sd": round(sd, 5), "z": round(vol / sd, 1)})
    return out


def summarize(c):
    def read(p):
        try:
            return open(os.path.join(REPO, p), encoding="utf-8").read()
        except OSError:
            return ""
    ptxt = read(c["prices"]) if c.get("prices") else ""
    series = js_array(ptxt, "priceSeries") or []
    rows = js_array(ptxt, "prices") or []
    fx_list = js_array(ptxt, "priceFx") or ["CNY"]
    j = next((i for i, s in enumerate(series) if s[4] in ("主线", True)), 0)
    n = len(series)
    daily = []
    for r in sorted((r for r in rows if isinstance(r, list) and re.match(r"\d{4}-\d{2}-\d{2}$", str(r[0]))), key=lambda r: r[0]):
        if not series:
            break
        fx = {k: r[1 + n + i] for i, k in enumerate(fx_list) if 1 + n + i < len(r)}
        v = to_usd(r[1 + j], series[j][3], fx)
        if v is not None:
            daily.append((r[0], v))
    weekly, cur = [], None
    for d, v in daily:
        k = iso_week(d)
        if not cur or cur[0] != k:
            cur = [k, d, 0.0, 0]
            weekly.append(cur)
        cur[1] = d
        cur[2] += v
        cur[3] += 1
    last = daily[-1] if daily else None
    chg = lambda days: (last[1] / ago(daily, days) - 1) if last and ago(daily, days) else None
    news, hide = [], set()
    for p in c.get("news") or []:
        t = read(p)
        news += js_array(t, "news") or []
        news += js_array(t, "newsAuto") or []
        hide |= set(js_array(t, "newsHide") or [])
    news = sorted((r for r in news if isinstance(r, list) and re.match(r"\d{4}-\d{2}-\d{2}$", str(r[0])) and r[2] not in hide), key=lambda r: r[0], reverse=True)
    sample = bool(re.search(r"\.pricesIsSample = true", ptxt))
    rows_ok = sorted((r for r in rows if isinstance(r, list) and re.match(r"\d{4}-\d{2}-\d{2}$", str(r[0]))), key=lambda r: r[0])
    warn = [] if sample else alerts(series, rows_ok, set(js_array(ptxt, "priceDerived") or []))
    return {"series": series[j][1] if series else None, "sample": sample,
            "weekly": [[w[1], round(w[2] / w[3], 2)] for w in weekly],
            "last": [last[0], round(last[1], 2)] if last else None,
            "chg7": chg(7), "chg365": chg(365),
            "news": [news[0][0], news[0][2]] if news else None,
            **({"alerts": warn} if warn else {})}


def build(quiet=False):
    items = {c["id"]: summarize(c) for c in commodities() if not c.get("soon")}
    path = os.path.join(REPO, "home-data.js")
    with open(path, "w", encoding="utf-8") as f:
        f.write("// 首页摘要：由 scripts/build_home.py 自动生成（价格、新闻脚本跑完后也会自动重建），请勿手改。\n")
        f.write("// 每个品种：主线名称、周均价 [日期, 美元]、最新价、近一周/近一年涨跌、最新一条新闻。\n")
        f.write("window.CHAIN_HOME = " + json.dumps({"generated": datetime.date.today().isoformat(), "items": items}, ensure_ascii=False, separators=(",", ":")) + ";\n")
    if not quiet:
        print(f"首页摘要：{len(items)} 个品种，写入 {path}（{os.path.getsize(path) // 1024} KB）")
