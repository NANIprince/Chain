"""新闻引擎：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索品种相关新闻，
只保留政策、宏观、供应、需求方面的重要事件（过滤掉每日行情评论），去重、分类、关联图谱节点，
每周最多留 PER_WEEK 条，写入品种的 data/news_auto.js。只保存标题、日期、来源、一句话摘要和原文链接，不转载正文。

品种脚本里需要的设置（大写变量）：
    NAME, NS     中文品种名、数据文件的全局变量名
    QUERIES      [(搜索词, "zh" 或 "en"), ...]
    CATS         {类别: [(正则, 权重), ...]}，命中多个类别时取得分最高的
    TOPIC        正则：标题或摘要必须命中，才算本品种的新闻
    NOISE        正则：标题命中就排除（行情评论、广告等）
    NODES        [(正则, 图谱节点 id), ...]
可选：
    EUDR_EVENT   正则：命中时即使不含品种词也收录（默认不用）
    FILTER_EXISTING  已收录的旧条目也按 TOPIC 重新过滤（默认 True）
    PER_WEEK = 2, MIN_SCORE = 3
"""
import argparse, datetime, email.utils, html, json, os, re, time, urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from .common import rebuild_home, load_cfg, get as _get, soft_run

SRC_GOOGLE = "https://news.google.com/rss/search?q={q}&hl={hl}&gl={gl}&ceid={ceid}"
SRC_BING = "https://www.bing.com/news/search?q={q}&format=rss&setlang={hl}"
LANG = {"zh": ("zh-CN", "CN", "CN:zh-Hans"), "en": ("en-US", "US", "US:en")}
DEFAULTS = {"EUDR_EVENT": re.compile(r"$^"), "FILTER_EXISTING": True, "PER_WEEK": 2, "MIN_SCORE": 3}
C = None
TRIES = 3
# 各品种通用的排除词（行情评论、研报、股票、广告、教程类），新品种可写 NOISE = re.compile(news.BASE_NOISE + r"|本品种排除词", re.I)
BASE_NOISE = (r"早评|午评|晚评|日评|早盘|午盘|夜盘|收盘|开盘|盘面|盘中|操作建议|策略|日报|周报|月报|快讯|一览|行情$|行情分析|价格行情|今日|最新价格|报价|走势分析|技术分析|"
              r"股票|股份|概念股|涨停|跌停|招聘|中标|融资|stock to buy|shares|dividend|penny|earnings call|"
              r"指南|解读|怎么|如何|攻略|commentary|opinion|what is|guide|how to|explained|interview|blog|webinar|podcast")


def get(url):
    return _get(url, {"User-Agent": C.UA, "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.5"}, tries=TRIES, timeout=40, raw=True, fail=OSError)


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def parse_rss(raw):
    items = []
    root = ET.fromstring(raw)
    for it in root.iter("item"):
        t = strip(it.findtext("title"))
        link = (it.findtext("link") or "").strip()
        src_el = it.find("source")
        src = strip(src_el.text) if src_el is not None and src_el.text else ""
        if not src and " - " in t:
            src = t.rsplit(" - ", 1)[1]
        if src and t.endswith(" - " + src):
            t = t[: -len(" - " + src)].strip()
        try:
            d = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "").date().isoformat()
        except (TypeError, ValueError):
            continue
        desc = strip(it.findtext("description"))
        if desc.startswith(t) or len(desc) < 20 or src and desc.endswith(src) and len(desc) < len(t) + len(src) + 10:
            desc = ""
        items.append({"date": d, "title": t, "link": link, "src": src, "desc": desc})
    return items


def fetch(query, lang, after=None, before=None):
    hl, gl, ceid = LANG[lang]
    q = query + (f" after:{after}" if after else "") + (f" before:{before}" if before else "") + ("" if after else " when:30d")
    try:
        return parse_rss(get(SRC_GOOGLE.format(q=urllib.parse.quote(q), hl=hl, gl=gl, ceid=urllib.parse.quote(ceid))))
    except (OSError, ET.ParseError) as e:
        if after:   # 回补只有 Google 支持按日期搜索
            print(f"  ⚠ {query} {after}：{e}")
            return []
        print(f"  ⚠ Google 新闻失败，改用必应：{e}")
    try:
        return parse_rss(get(SRC_BING.format(q=urllib.parse.quote(query), hl=hl)))
    except (OSError, ET.ParseError) as e:
        print(f"  ⚠ 必应新闻也失败：{e}")
        return []


def classify(text):
    best, score = None, 0
    for cat, rules in C.CATS.items():
        s = sum(w for pat, w in rules if re.search(pat, text, re.I))
        if s > score:
            best, score = cat, s
    return best, score


def norm(t):
    return re.sub(r"[\W_]+", "", t.lower())


def similar(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return False
    if a in b or b in a:
        return True
    ga = {a[i:i + 2] for i in range(len(a) - 1)}
    gb = {b[i:i + 2] for i in range(len(b) - 1)}
    return len(ga & gb) / max(1, len(ga | gb)) > 0.5


def iso_week(d):
    y, w, _ = datetime.date.fromisoformat(d).isocalendar()
    return f"{y}-W{w:02d}"


def select(cands, existing, manual):
    """打分、去重、每周限量。existing 是之前已收录的自动新闻（保留），manual 是人工整理的新闻（不重复收录）。"""
    keep = [e for e in existing if not C.NOISE.search(e["title"]) and (not C.FILTER_EXISTING or C.TOPIC.search(e["title"] + " " + e.get("desc", "")))]   # 规则调整后，旧条目也按新规则清理
    pool = []
    for c in cands:
        text = c["title"] + " " + c["desc"]
        # 必须和本品种相关；EUDR 落地、推迟这类大事例外（标题里常不提品种）
        if not (C.TOPIC.search(text) or C.EUDR_EVENT.search(c["title"])) or C.NOISE.search(c["title"]):
            continue
        cat, score = classify(text)
        if not cat or score < C.MIN_SCORE:
            continue
        c["cat"], c["score"] = cat, score
        pool.append(c)
    pool.sort(key=lambda c: (-c["score"], c["date"]))
    for c in pool:
        if any(similar(c["title"], k["title"]) for k in keep) or any(abs((datetime.date.fromisoformat(c["date"]) - datetime.date.fromisoformat(m[0])).days) <= 3 and similar(c["title"], m[2]) for m in manual):
            continue
        wk = iso_week(c["date"])
        if sum(1 for k in keep if iso_week(k["date"]) == wk) >= C.PER_WEEK:
            continue
        nodes = sorted({n for pat, n in C.NODES if re.search(pat, c["title"] + " " + c["desc"], re.I)})
        # 同一事件的中英文报道：同类别、同节点、相隔 3 天内，算重复
        d0 = datetime.date.fromisoformat(c["date"])
        if nodes and any(k["cat"] == c["cat"] and k.get("nodes") == nodes and abs((datetime.date.fromisoformat(k["date"]) - d0).days) <= 3 for k in keep):
            continue
        keep.append({**c, "nodes": nodes})
    return sorted(keep, key=lambda k: k["date"])


def load_existing(path):
    try:
        with open(path, encoding="utf-8") as f:
            m = re.search(re.escape(C.NS) + r"\.newsAuto = (\[.*\]);", f.read(), re.S)
        rows = json.loads(re.sub(r",\s*\]$", "]", m.group(1).strip())) if m else []   # 去掉末尾逗号
    except (OSError, ValueError):
        rows = []
    return [{"date": r[0], "cat": r[1], "title": r[2], "desc": r[3], "link": r[4], "nodes": [x for x in r[5].split(",") if x], "src": r[6], "score": r[7] if len(r) > 7 else C.MIN_SCORE} for r in rows]


def load_manual():
    try:
        with open(os.path.join(C.ROOT, "data", "news.js"), encoding="utf-8") as f:
            txt = f.read()
        return [[m.group(1), "", m.group(2)] for m in re.finditer(r'\["(\d{4}-\d{2}-\d{2})",\s*"[^"]*",\s*"([^"]*)"', txt)]
    except OSError:
        return []


def write(path, rows):
    today = datetime.date.today().isoformat()
    lines = [
        "// 自动汇总的新闻：由 scripts/update_news.py 生成（Google 新闻 / 必应新闻 RSS 关键词搜索），请勿手改。",
        f"// 生成日期：{today}。只保存标题、来源、一句话摘要和原文链接，正文请点链接阅读。",
        f"// 想删掉某条：把它的标题加到 data/news.js 末尾的 {C.NS}.newsHide 里；想补充或改写：在 data/news.js 里人工添加（人工条目优先显示）。",
        "// 每行：日期, 类别, 标题, 摘要, 原文链接, 关联节点, 来源, 重要性分数",
        f"{C.NS}.newsAuto = [",
    ] + ["  " + json.dumps([r["date"], r["cat"], r["title"], r["desc"][:140], r["link"], ",".join(r["nodes"]), r["src"], r["score"]], ensure_ascii=False) + "," for r in rows] + ["];"]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def month_windows(start):
    y, m = map(int, start.split("-"))
    today = datetime.date.today()
    while (y, m) <= (today.year, today.month):
        a = datetime.date(y, m, 1)
        y2, m2 = (y + 1, 1) if m == 12 else (y, m + 1)
        yield a.isoformat(), datetime.date(y2, m2, 1).isoformat()
        y, m = y2, m2


def run(a):
    existing = load_existing(a.out)
    manual = load_manual()
    cands = []
    # 搜索词之间互不依赖：用几个线程同时抓（--workers），每个线程两次请求之间仍停 --pause 秒
    def one(job):
        q, lang, after, before = job
        got = fetch(q, lang, after, before)
        time.sleep(a.pause)
        return got
    if a.backfill:
        for after, before in month_windows(a.backfill):
            n0 = len(cands)
            with ThreadPoolExecutor(a.workers) as ex:
                for got in ex.map(one, [(q, lang, after, before) for q, lang in C.QUERIES]):
                    cands += got
            print(f"  {after[:7]}：{len(cands) - n0} 条候选")
    else:
        with ThreadPoolExecutor(a.workers) as ex:
            for (q, _), got in zip(C.QUERIES, ex.map(one, [(q, lang, None, None) for q, lang in C.QUERIES])):
                print(f"  {q}：{len(got)} 条")
                cands += got
    since = a.since
    cands = [c for c in cands if c["date"] >= since and c["date"] <= datetime.date.today().isoformat()]
    if not cands and not existing:
        raise SystemExit("没有拿到任何新闻，news_auto.js 未修改。")
    rows = [r for r in select(cands, existing, manual) if r["date"] >= since]
    write(a.out, rows)
    new = len(rows) - len(existing)
    print(f"\n完成：{len(cands)} 条候选 → 收录 {len(rows)} 条（新增 {max(0, new)} 条），写入 {a.out}")
    if a.out == os.path.join(C.ROOT, "data", os.path.basename(a.out)):
        rebuild_home()


def main(g):
    global C
    C = load_cfg(g, DEFAULTS)
    ap = argparse.ArgumentParser(description=f"自动汇总{C.NAME}相关重要新闻")
    ap.add_argument("--backfill", help="从这个月份（YYYY-MM）起按月回补")
    ap.add_argument("--since", default="2024-12-01", help="只保留这天之后的新闻")
    ap.add_argument("--out", default=os.path.join(C.ROOT, "data", "news_auto.js"))
    ap.add_argument("--pause", type=float, default=1.0, help="每个线程两次请求之间等几秒")
    ap.add_argument("--workers", type=int, default=4, help="同时抓几个搜索词")
    ap.add_argument("--soft-fail", action="store_true")
    a = ap.parse_args()
    print(f"汇总{C.NAME}新闻……")
    if a.soft_fail:
        soft_run(lambda: run(a), "新闻更新")
    else:
        run(a)
