#!/usr/bin/env python3
"""
大豆新闻自动汇总脚本（与橡胶版同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索大豆相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件（过滤掉每日行情评论），去重、分类、关联图谱节点，
      每周最多留 2 条，写入 data/news_auto.js。页面把它和人工整理的 data/news.js 合在一起标在行情图上。
      只保存标题、日期、来源、一句话摘要和原文链接，不转载正文。

用法（在 soy-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。想调整关注点：改下面的 QUERIES（搜索词）、CATS（分类关键词和权重）、NOISE（排除词）。
"""
import argparse, datetime, email.utils, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "news_auto.js")
UA = "Mozilla/5.0 (compatible; soy-map/1.0)"
MAX_TRIES = 3
PER_WEEK = 2          # 每周最多保留几条
MIN_SCORE = 3         # 重要性门槛（关键词权重之和）

# 搜索词：(搜索词, 语言)。中文为主，几条英文补充国际事件。
# 搜索词：(搜索词, 语言)。
QUERIES = [
    ("大豆 进口", "zh"), ("大豆 关税", "zh"), ("中美 大豆", "zh"), ("巴西 大豆", "zh"), ("阿根廷 大豆 出口税 OR 出口关税", "zh"),
    ("大豆 收储 OR 拍卖 中储粮", "zh"), ("豆粕 生猪 饲料 需求", "zh"), ("大豆 压榨 油厂", "zh"),
    ("soybean China purchases", "en"), ("soybean Brazil crop drought OR rain", "en"), ("soybean WASDE", "en"),
    ("Argentina soybean export tax", "en"), ("biofuel RVO soybean oil", "en"), ("soybean tariff", "en"),
]
# 分类：类别 → [(正则, 权重)]。命中多个类别时取得分最高的。
CATS = {
    "政策": [(r"出口(税|关税|限制|禁令|配额)|export (tax|duty|ban|curb|restriction)|retenciones", 4), (r"收储|抛储|拍卖|国储|中储粮|储备", 3),
             (r"RVO|45Z|可再生燃料|生物柴油掺混|biofuel (mandate|blend)|blending mandate|Renewable Fuel Standard|\bRFS\b|EPA", 3),
             (r"EUDR|毁林|deforestation|soy moratorium|大豆禁令", 2), (r"转基因|GMO|biotech approv", 2), (r"补贴|政策|法规|regulation|policy", 1)],
    "宏观": [(r"关税|tariff", 3), (r"贸易协议|trade (deal|agreement|truce)|贸易战|trade war|特朗普|Trump|习近平|Xi\b", 2), (r"美联储|降息|加息|Fed\b|rate cut|美元|dollar", 1), (r"原油|crude", 1)],
    "供应": [(r"干旱|旱情|drought|dry", 4), (r"洪水|洪涝|暴雨|flood|excess rain", 4), (r"厄尔尼诺|拉尼娜|El Ni[nñ]o|La Ni[nñ]a", 3), (r"霜冻|frost", 3),
             (r"播种|收获|planting|harvest", 2), (r"减产|增产|产量|crop|output|production|yield|单产", 2), (r"巴拉那河|Paraná river|low water|水位", 2)],
    "需求": [(r"采购|购买|买入|purchase|bought|buy(s|ing)?\b|订单|flash sale|export sales", 3), (r"进口|import", 1), (r"压榨|crush", 2), (r"生猪|能繁母猪|饲料|hog|feed", 1), (r"需求|demand|消费", 1)],
    "市场": [(r"WASDE|供需报告|USDA|美国农业部|CONAB", 3), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|seven-week high|month high", 2), (r"持仓|open interest|基金|funds", 1)],
}
EUDR_EVENT = re.compile(r"(EUDR|零毁林|[Dd]eforestation [Rr]egulation).*(推迟|延期|暂缓|生效|实施|delay|postpone)", re.I)
SOYRE = re.compile(r"大豆|豆粕|豆油|油厂|压榨|soy|soybean|soymeal|soyoil|crush", re.I)
# 每日行情评论、研报、广告之类：排除
NOISE = re.compile(r"早评|午评|晚评|日评|早盘|午盘|夜盘|收盘|开盘|盘面|盘中|操作建议|策略|日报|周报|月报|快讯|一览|行情$|行情分析|价格行情|今日|最新价格|报价|走势分析|技术分析|"
                   r"股票|股份|概念股|涨停|跌停|招聘|中标|融资|食谱|做法|豆浆|豆腐|豆奶|豆芽|营养|减肥|健康|recipe|milk|tofu|sauce|"
                   r"指南|解读|怎么|如何|攻略|stock to buy|shares|dividend|commentary|opinion|what is|guide|how to|explained|interview|blog|webinar|podcast|"
                   r"Soy Sauce|Sony|soya chunk|candle", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"巴西|Brazil|马托格罗索|Mato Grosso", "BRP"), (r"美国|U\.?S\.?\b|United States|America|Midwest|Iowa|Illinois", "USP"),
    (r"阿根廷|Argentin", "ARP"), (r"巴拉圭|Paraguay", "PYP"), (r"中国|China|Chinese|中储粮|Sinograin|中粮|COFCO", "CN"),
    (r"欧盟|EUDR|欧洲|EU\b|Europe", "EU"), (r"墨西哥|Mexico", "MX"), (r"东南亚|印尼|越南|泰国|Southeast Asia|Indonesia|Vietnam", "SEA"),
    (r"生物柴油|可再生柴油|biodiesel|renewable diesel|biofuel|RVO|45Z", "BIO"), (r"生猪|饲料|豆粕|hog|feed|soymeal", "FEED"),
]
SRC_GOOGLE = "https://news.google.com/rss/search?q={q}&hl={hl}&gl={gl}&ceid={ceid}"
SRC_BING = "https://www.bing.com/news/search?q={q}&format=rss&setlang={hl}"
LANG = {"zh": ("zh-CN", "CN", "CN:zh-Hans"), "en": ("en-US", "US", "US:en")}


def get(url):
    last = None
    for i in range(MAX_TRIES):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.5"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
            time.sleep(2 * (i + 1))
    raise OSError(f"{url} → {last}")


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
    for cat, rules in CATS.items():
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
    keep = [e for e in existing if not NOISE.search(e["title"])]   # 规则调整后，旧条目也按新规则清理
    pool = []
    for c in cands:
        text = c["title"] + " " + c["desc"]
        # 必须和大豆相关；EUDR 落地、推迟这类大事例外
        if not (SOYRE.search(text) or EUDR_EVENT.search(c["title"])) or NOISE.search(c["title"]):
            continue
        cat, score = classify(text)
        if not cat or score < MIN_SCORE:
            continue
        c["cat"], c["score"] = cat, score
        pool.append(c)
    pool.sort(key=lambda c: (-c["score"], c["date"]))
    for c in pool:
        if any(similar(c["title"], k["title"]) for k in keep) or any(abs((datetime.date.fromisoformat(c["date"]) - datetime.date.fromisoformat(m[0])).days) <= 3 and similar(c["title"], m[2]) for m in manual):
            continue
        wk = iso_week(c["date"])
        if sum(1 for k in keep if iso_week(k["date"]) == wk) >= PER_WEEK:
            continue
        nodes = sorted({n for pat, n in NODES if re.search(pat, c["title"] + " " + c["desc"], re.I)})
        # 同一事件的中英文报道：同类别、同节点、相隔 3 天内，算重复
        d0 = datetime.date.fromisoformat(c["date"])
        if nodes and any(k["cat"] == c["cat"] and k.get("nodes") == nodes and abs((datetime.date.fromisoformat(k["date"]) - d0).days) <= 3 for k in keep):
            continue
        keep.append({**c, "nodes": nodes})
    return sorted(keep, key=lambda k: k["date"])


def load_existing(path):
    try:
        with open(path, encoding="utf-8") as f:
            m = re.search(r"SOY\.newsAuto = (\[.*\]);", f.read(), re.S)
        rows = json.loads(re.sub(r",\s*\]$", "]", m.group(1).strip())) if m else []   # 去掉末尾逗号
    except (OSError, ValueError):
        rows = []
    return [{"date": r[0], "cat": r[1], "title": r[2], "desc": r[3], "link": r[4], "nodes": [x for x in r[5].split(",") if x], "src": r[6], "score": r[7] if len(r) > 7 else MIN_SCORE} for r in rows]


def load_manual():
    try:
        with open(os.path.join(ROOT, "data", "news.js"), encoding="utf-8") as f:
            txt = f.read()
        return [[m.group(1), "", m.group(2)] for m in re.finditer(r'\["(\d{4}-\d{2}-\d{2})",\s*"[^"]*",\s*"([^"]*)"', txt)]
    except OSError:
        return []


def write(path, rows):
    today = datetime.date.today().isoformat()
    lines = [
        "// 自动汇总的新闻：由 scripts/update_news.py 生成（Google 新闻 / 必应新闻 RSS 关键词搜索），请勿手改。",
        f"// 生成日期：{today}。只保存标题、来源、一句话摘要和原文链接，正文请点链接阅读。",
        "// 想删掉某条：把它的标题加到 data/news.js 末尾的 SOY.newsHide 里；想补充或改写：在 data/news.js 里人工添加（人工条目优先显示）。",
        "// 每行：日期, 类别, 标题, 摘要, 原文链接, 关联节点, 来源, 重要性分数",
        "SOY.newsAuto = [",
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
    if a.backfill:
        for after, before in month_windows(a.backfill):
            n0 = len(cands)
            for q, lang in QUERIES:
                cands += fetch(q, lang, after, before)
                time.sleep(a.pause)
            print(f"  {after[:7]}：{len(cands) - n0} 条候选")
    else:
        for q, lang in QUERIES:
            got = fetch(q, lang)
            print(f"  {q}：{len(got)} 条")
            cands += got
            time.sleep(a.pause)
    since = a.since
    cands = [c for c in cands if c["date"] >= since and c["date"] <= datetime.date.today().isoformat()]
    if not cands and not existing:
        raise SystemExit("没有拿到任何新闻，news_auto.js 未修改。")
    rows = [r for r in select(cands, existing, manual) if r["date"] >= since]
    write(a.out, rows)
    new = len(rows) - len(existing)
    print(f"\n完成：{len(cands)} 条候选 → 收录 {len(rows)} 条（新增 {max(0, new)} 条），写入 {a.out}")


def main():
    ap = argparse.ArgumentParser(description="自动汇总大豆相关重要新闻")
    ap.add_argument("--backfill", help="从这个月份（YYYY-MM）起按月回补")
    ap.add_argument("--since", default="2024-12-01", help="只保留这天之后的新闻")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--pause", type=float, default=1.0, help="每次请求之间等几秒")
    ap.add_argument("--soft-fail", action="store_true")
    a = ap.parse_args()
    print("汇总大豆新闻……")
    if a.soft_fail:
        try:
            run(a)
        except (SystemExit, Exception) as e:
            print(f"⚠ 新闻更新没有成功，继续使用旧数据。原因：{e!r}")
        return
    run(a)


if __name__ == "__main__":
    main()
