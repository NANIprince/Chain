"""农业农村部每日《农产品批发价格 200 指数》：全国农产品批发市场猪肉、牛肉、羊肉、鸡蛋、白条鸡等日均价（元/公斤）。
从农业农村部官网「最新发布」栏目（www.moa.gov.cn/xw/zxfb/）逐页找这条每日公告，打开正文取价格。
结果缓存在调用方给的 json 文件里：{"prices": {日期: {品名: 元/公斤}}, "next_page": 回补到第几页, "backfill_done": bool}，
每次运行先抓新公告，再在时间预算内往前回补，回补没完成的下次接着抓。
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
    if page in (0, 1, 5):   # 诊断：列出这一页所有公告标题（确认每日 200 指数公告的标题写法）
        titles = [re.sub(r"<[^>]+>|\s", "", html[m.end():m.end() + 200])[:40] for m in re.finditer(r"/t\d{8}_\d+\.html?[\"']", html)]
        print(f"    诊断：第 {page} 页 {len(titles)} 条：" + " | ".join(titles))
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
    px, nxt, done = cache.get("prices", {}), cache.get("next_page", 0), cache.get("backfill_done", False)
    if not px:
        nxt, done = 0, False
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

    page = 0
    while page < 20 and time.time() - t0 < budget:   # 1) 新公告：翻到碰见已有日期为止
        try:
            dates, items = list_page(page)
        except SystemExit as e:
            print(f"    农业农村部列表第 {page} 页打不开：{e}")
            break
        grab(items)
        if not dates or (px and any(d in px for _, d in items)):
            break
        page += 1
    if not done and px and time.time() - t0 < budget:   # 2) 回补：从上次停下的页接着往前翻
        page = max(nxt, page)
        while time.time() - t0 < budget:
            try:
                dates, items = list_page(page)
            except SystemExit:
                break
            grab(items)
            if not dates or min(dates) < since.replace("-", ""):
                done = True
                break
            page += 1
        nxt = page
    json.dump({"note": "农业农村部《农产品批发价格 200 指数》全国农产品批发市场日均价，元/公斤；由 scripts/update_prices.py 维护",
               "next_page": nxt, "backfill_done": done, "prices": dict(sorted(px.items()))},
              open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"    农业农村部每日批发价：已有 {before} 天，新增 {len(px) - before} 天，回补{'完成' if done else f'到第 {nxt} 页（下次继续）'}，用时 {time.time() - t0:.0f} 秒")
    return px
