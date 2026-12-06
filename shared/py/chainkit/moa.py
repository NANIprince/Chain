"""农业农村部每日《农产品批发价格 200 指数》：全国农产品批发市场猪肉、牛肉、羊肉、鸡蛋、白条鸡等日均价（元/公斤）。
从农业农村部官网「最新发布」栏目（www.moa.gov.cn/xw/zxfb/）逐页找这条每日公告，打开正文取价格。
结果缓存在调用方给的 json 文件里：{"prices": {日期: {品名: 元/公斤}}}。这个栏目只保留最近的公告，没法回补历史，靠每天运行往后累积。

另有 weekly()：农业农村部畜牧兽医局每周《畜产品和饲料集贸市场价格情况》（全国 500 个县集贸市场，畜牧兽医局网站「监测预警」栏目，逐页回补历史），取鸡肉、活鸡、白条鸡、猪肉、生猪、仔猪、玉米、豆粕等周均价（元/公斤）。
官网在境外偶尔打不开；本机抓不到时在 GitHub Actions 上运行。"""
import json, re, time
from .common import get

LIST = "http://www.moa.gov.cn/xw/zxfb/index{page}.htm"
BASE = "http://www.moa.gov.cn/xw/zxfb/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
ITEMS = ["猪肉", "牛肉", "羊肉", "鸡蛋", "白条鸡"]
TITLE = re.compile(r"批发价格\s*200\s*指数")


def _get(url):
    return get(url, UA, tries=2, timeout=20)


def list_page(page):
    """返回 (这一页所有公告日期, [(链接, 日期)])。不依赖具体标签写法：找每个公告链接，看它附近的标题。"""
    html = _get(LIST.format(page="" if page == 0 else f"_{page}"))
    dates = re.findall(r"/t(\d{8})_\d+\.html?", html)
    items, seen = [], set()
    for m in re.finditer(r"""href=["']([^"']*?(\d{6})/t(\d{8})_(\d+)\.html?)["']""", html):
        near = re.sub(r"<[^>]+>|\s", "", html[m.end():m.end() + 300])
        if not TITLE.search(near[:120]):
            continue
        u = m.group(1)
        if not u.startswith("http"):
            u = BASE + f"{m.group(2)}/t{m.group(3)}_{m.group(4)}.htm"
        d = f"{m.group(3)[:4]}-{m.group(3)[4:6]}-{m.group(3)[6:]}"
        if u not in seen:
            seen.add(u)
            items.append((u, d))
    if page == 0 and dates and not items:   # 网页结构变了：打印一段原文，方便修正
        i = html.find("/t" + dates[0])
        print("    ⚠ 农业农村部最新发布列表没认出 200 指数公告，原文片段：", re.sub(r"\s+", " ", html[max(0, i - 300):i + 400]))
    if page == 0 and not dates:
        print("    ⚠ 农业农村部最新发布列表没找到任何公告链接，原文开头：", re.sub(r"\s+", " ", html[:400]))
    return dates, items


def parse(html):
    text = re.sub(r"\s+", "", re.sub(r"<[^>]+>|&nbsp;|&#160;", "", html))
    out = {}
    for name in ITEMS:
        m = re.search(name + r"(?:平均价格|均价|价格)?(?:为)?([\d.]+)元/公斤", text)
        if m:
            out[name] = float(m.group(1))
    return out


def daily(cache_path, since, budget=600):
    t0 = time.time()
    try:
        cache = json.load(open(cache_path, encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    px = cache.get("prices", {})
    before, shown = len(px), [False]

    def grab(items):
        for u, d in items:
            if d in px or d < since or time.time() - t0 > budget:
                continue
            try:
                html = _get(u)
            except SystemExit:
                continue
            v = parse(html)
            if v:
                px[d] = v
            elif not shown[0]:
                shown[0] = True
                text = re.sub(r"\s+", "", re.sub(r"<[^>]+>|&nbsp;", "", html))
                i = text.find("白条鸡")
                print(f"    ⚠ {u} 没认出价格，原文片段：", text[max(0, i - 200):i + 200] if i >= 0 else text[:400])
            time.sleep(0.2)

    # 「最新发布」栏目不是按时间排的，每日 200 指数只出现在前一两页：只抓新的，靠每天运行往后累积，没有历史回补
    for page in (0, 1):
        try:
            dates, items = list_page(page)
        except SystemExit as e:
            print(f"    农业农村部列表第 {page} 页打不开：{e}")
            break
        grab(items)
    json.dump({"note": "农业农村部《农产品批发价格 200 指数》全国农产品批发市场日均价，元/公斤；由 scripts/update_prices.py 维护",
               "prices": dict(sorted(px.items()))},
              open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"    农业农村部每日批发价：已有 {before} 天，新增 {len(px) - before} 天，用时 {time.time() - t0:.0f} 秒")
    return px


WEEKLY_LISTS = ["http://www.xmsyj.moa.gov.cn/jcyj/index{page}.htm", "http://www.xmsyj.moa.gov.cn/jcyj/index{page}.html"]
WEEKLY_ITEMS = ["鸡肉", "活鸡", "白条鸡", "猪肉", "生猪", "仔猪", "玉米", "豆粕", "鸡蛋", "牛肉", "羊肉"]
WEEKLY_TITLE = re.compile(r"集贸市场价格|价格情况|生猪和猪肉价格|生猪产品价格")


def parse_weekly(html):
    text = re.sub(r"\s+", "", re.sub(r"<[^>]+>|&nbsp;|&#160;", "", html))
    out = {}
    for name in WEEKLY_ITEMS:
        m = re.search(r"(?:全国)?" + name + r"(?:平均)?(?:价格)?(?:为)?([\d.]+)元(?:／|/)公斤", text)
        if m:
            out[name] = float(m.group(1))
    return out


def weekly(cache_path, since, budget=400):
    """农业农村部畜牧兽医局「监测预警」栏目逐页抓每周集贸市场价格。缓存 {"prices": {发布日期: {品名: 元/公斤}}, "next_page", "backfill_done"}。"""
    t0 = time.time()
    try:
        cache = json.load(open(cache_path, encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    px, nxt, done = cache.get("prices", {}), cache.get("next_page", 0), cache.get("backfill_done", False)
    if not px:
        nxt, done = 0, False
    before, shown = len(px), [False]
    base = [None]

    def page_items(page):
        urls = [base[0]] if base[0] else WEEKLY_LISTS
        for tpl in urls:
            url = tpl.format(page="" if page == 0 else f"_{page}")
            try:
                html = _get(url)
            except SystemExit as e:
                if page == 0:
                    print(f"    畜牧兽医局监测预警 {url} 打不开：{e}")
                continue
            base[0] = tpl
            root = url.rsplit("/", 1)[0] + "/"
            out, dates = [], []
            for mm in re.finditer(r"""href=["']([^"']*?t(\d{8})_(\d+)\.html?)["']""", html):
                near = re.sub(r"<[^>]+>|\s", "", html[mm.end():mm.end() + 200])[:60]
                u = mm.group(1)
                u = u if u.startswith("http") else ("http://www.xmsyj.moa.gov.cn" + u if u.startswith("/") else root + u.lstrip("./"))
                d = f"{mm.group(2)[:4]}-{mm.group(2)[4:6]}-{mm.group(2)[6:]}"
                dates.append(d)
                if WEEKLY_TITLE.search(near):
                    out.append((u, d, near))
            if page == 0 and not shown[0]:
                shown[0] = True
                titles = [re.sub(r"<[^>]+>|\s", "", html[m.end():m.end() + 200])[:40] for m in re.finditer(r"t\d{8}_\d+\.html?[\"']", html)]
                print(f"    诊断：{url} {len(titles)} 条：" + " | ".join(titles[:25]))
            return dates, out
        return [], []

    def grab(items):
        for u, d, near in items:
            if d in px or d < since or time.time() - t0 > budget:
                continue
            try:
                html = _get(u)
            except SystemExit:
                continue
            v = parse_weekly(html)
            if v:
                px[d] = v
            elif len(px) == before:
                text = re.sub(r"\s+", "", re.sub(r"<[^>]+>|&nbsp;", "", html))
                i = text.find("鸡")
                print(f"    ⚠ {u}（{near}）没认出周度价格，原文片段：", text[max(0, i - 150):i + 250] if i >= 0 else text[:300])
            time.sleep(0.2)

    page = 0
    while page < 10 and time.time() - t0 < budget:
        dates, items = page_items(page)
        grab(items)
        if not dates or (px and any(d in px for _, d, _ in items)):
            break
        page += 1
    if not done and px and time.time() - t0 < budget:
        page = max(nxt, page)
        while time.time() - t0 < budget:
            dates, items = page_items(page)
            grab(items)
            if not dates or min(dates) < since:
                done = True
                break
            page += 1
        nxt = page
    json.dump({"note": "农业农村部畜牧兽医局《畜产品和饲料集贸市场价格情况》全国 500 个县集贸市场周均价，元/公斤，日期为发布日；由 scripts/update_prices.py 维护",
               "next_page": nxt, "backfill_done": done, "prices": dict(sorted(px.items()))},
              open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"    农业农村部周度集贸市场价格：已有 {before} 周，新增 {len(px) - before} 周，回补{'完成' if done else f'到第 {nxt} 页'}，用时 {time.time() - t0:.0f} 秒")
    return px
