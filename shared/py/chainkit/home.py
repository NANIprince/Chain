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
    return {"series": series[j][1] if series else None, "sample": sample,
            "weekly": [[w[1], round(w[2] / w[3], 2)] for w in weekly],
            "last": [last[0], round(last[1], 2)] if last else None,
            "chg7": chg(7), "chg365": chg(365),
            "news": [news[0][0], news[0][2]] if news else None}


def build(quiet=False):
    items = {c["id"]: summarize(c) for c in commodities() if not c.get("soon")}
    path = os.path.join(REPO, "home-data.js")
    with open(path, "w", encoding="utf-8") as f:
        f.write("// 首页摘要：由 scripts/build_home.py 自动生成（价格、新闻脚本跑完后也会自动重建），请勿手改。\n")
        f.write("// 每个品种：主线名称、周均价 [日期, 美元]、最新价、近一周/近一年涨跌、最新一条新闻。\n")
        f.write("window.CHAIN_HOME = " + json.dumps({"generated": datetime.date.today().isoformat(), "items": items}, ensure_ascii=False, separators=(",", ":")) + ";\n")
    if not quiet:
        print(f"首页摘要：{len(items)} 个品种，写入 {path}（{os.path.getsize(path) // 1024} KB）")
