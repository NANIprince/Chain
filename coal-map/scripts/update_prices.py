#!/usr/bin/env python3
"""
动力煤价格更新脚本

作用：抓取国家统计局每旬发布的《流通领域重要生产资料市场价格变动情况》里的「山西优混（5500 大卡）」价格（元/吨，含税，
      中国动力煤价格，作粗线；第一次运行从 2015 年回补，之后只抓新发布的旬度数据），
      下载澳大利亚纽卡斯尔动力煤月度价格（国际货币基金组织初级商品价格，经美联储圣路易斯分行 FRED 发布，序列 PCOALAUUSDM，
      6000 大卡离岸价，美元/吨，免费、免密钥），按「离岸价 + 海运费、折 5500 大卡」算一条中国到岸估算线（见 DERIVED），
      和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      为什么是月度：ICE 纽卡斯尔煤炭期货的日线没有免费接口（雅虎财经没有这个合约），鹿特丹煤炭（MTF=F）2025 年底起也停更；
      郑商所动力煤期货 2022 年起基本无成交；秦皇岛 5500 大卡等国内现货指数（CCI、CCTD）是付费数据，
      所以国内价格用国家统计局的旬度数据（上旬记为当月 10 日，中旬 20 日，下旬当月最后一天）。
      FRED 一般在次月中旬更新上月数据。

用法（在 coal-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py
import calendar, datetime, json, re, time
from chainkit.common import get as _get

HERE = os.path.dirname(os.path.abspath(__file__))
NBS_LIST = "https://www.stats.gov.cn/sj/zxfb/index{page}.html"
NBS_ITEM = "山西优混"


CACHE = os.path.join(HERE, "..", "data", "nbs_coal.json")   # 国家统计局旬度价格缓存（随数据一起提交）
BUDGET = 600
NBS_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
# 每次运行最多花 10 分钟抓国家统计局；回补没完成的下次接着抓。国家统计局偶尔很慢：少重试、短超时
# （变量名别用大写 UA：引擎会把脚本里的大写变量当成设置，覆盖掉它自己的 UA 字符串）
nbs_get = lambda url: _get(url, NBS_UA, tries=2, timeout=20)


def _title_date(title):
    m = re.search(r"(\d{4})年(\d{1,2})月(上|中|下)旬", title)
    if not m:
        return None
    y, mo = int(m[1]), int(m[2])
    return f"{y}-{mo:02d}-{ {'上': 10, '中': 20, '下': calendar.monthrange(y, mo)[1]}[m[3]]:02d}"


def _list_page(page):
    """返回 (这一页所有公告日期, [(链接, 旬度日期)])。不依赖具体标签写法：找每个公告链接，看它后面 400 个字符里的标题。"""
    html = nbs_get(NBS_LIST.format(page="" if page == 0 else f"_{page}"))
    dates = re.findall(r"/t(\d{8})_\d+\.html", html)
    items, seen = [], set()
    for m in re.finditer(r"""(?:https?://[^\s"'<>]+|\.{0,2}/?[\w/.]*?)/(\d{6})/t(\d{8})_(\d+)\.html""", html):
        u = m.group(0)
        tail = re.sub(r"<[^>]+>|\s", "", html[m.end():m.end() + 400])
        if "流通领域重要生产资料市场价格" not in tail[:120]:
            continue
        d = _title_date(tail[:120])
        if not d or u in seen:
            continue
        seen.add(u)
        if not u.startswith("http"):
            u = "https://www.stats.gov.cn/sj/zxfb/" + m.group(1) + "/t" + m.group(2) + "_" + m.group(3) + ".html"
        items.append((u, d))
    if page == 0 and dates and not items:   # 网页结构变了：打印一段原文，方便修正
        i = html.find("/t" + dates[0])
        print("    ⚠ 国家统计局列表页没认出旬度公告，原文片段：", re.sub(r"\s+", " ", html[max(0, i - 300):i + 500]))
    return dates, items


def nbs_coal(since):
    """国家统计局旬度「山西优混（5500 大卡）」。先抓列表前几页的新公告，再在时间预算内接着往前回补，结果缓存在 data/nbs_coal.json。"""
    t0 = time.time()
    try:
        cache = json.load(open(CACHE, encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    px, nxt, done = cache.get("prices", {}), cache.get("next_page", 0), cache.get("backfill_done", False)
    before = len(px)
    if not px:   # 一期都还没抓到（比如解析规则刚修好）：回补从头开始
        nxt, done = 0, False

    shown = [False]

    def grab(items):
        for u, d in items:
            if d in px or d < since or time.time() - t0 > BUDGET:
                continue
            try:
                html = nbs_get(u)
            except SystemExit:
                continue
            text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;|&#160;|\u3000", " ", html))
            v = re.search(NBS_ITEM + r".{0,80}?吨\s*([\d,]+(?:\.\d+)?)", text)
            if v:
                px[d] = float(v[1].replace(",", ""))
            elif not shown[0]:   # 详情页认不出价格：打印一段原文，方便修正
                shown[0] = True
                i = text.find(NBS_ITEM)
                print(f"    ⚠ {u} 没认出{NBS_ITEM}价格，原文片段：", text[max(0, i - 100):i + 300] if i >= 0 else text[:600])
            time.sleep(0.2)

    # 1) 新公告：从第 0 页往后翻，直到碰到已有的日期
    page = 0
    while page < 20 and time.time() - t0 < BUDGET:
        try:
            dates, items = _list_page(page)
        except SystemExit:
            break
        grab(items)
        if not items and not dates:
            break
        if any(d in px for _, d in items) and px:
            break
        page += 1
    # 2) 回补：从上次停下的页接着往前翻，直到早于 since（第 0 页一条都没认出时不回补，避免空转）
    ok0 = bool(px) or bool(_list_page(0)[1]) if time.time() - t0 < BUDGET else False
    if not done and ok0:
        page = max(nxt, page)
        while time.time() - t0 < BUDGET:
            try:
                dates, items = _list_page(page)
            except SystemExit:
                break
            grab(items)
            if not dates or min(dates) < since.replace("-", ""):
                done = True
                break
            page += 1
        nxt = page
    json.dump({"note": "国家统计局《流通领域重要生产资料市场价格变动情况》山西优混（5500 大卡），元/吨，含税；由 scripts/update_prices.py 维护",
               "next_page": nxt, "backfill_done": done, "prices": dict(sorted(px.items()))},
              open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"    国家统计局旬度价格：已有 {before} 期，新增 {len(px) - before} 期，回补{'完成' if done else f'到第 {nxt} 页（下次继续）'}，用时 {time.time() - t0:.0f} 秒")
    return px


NAME, NS = "动力煤", "COAL"

SERIES = [
    # id      来源    代码           名称                         单位       换算         显示    来源说明
    ("SXYH", "func", nbs_coal,      "山西优混 5500 大卡（旬度，去税）", "元/吨", "cny_vat13", "主线", "国家统计局《流通领域重要生产资料市场价格变动情况》（每旬发布，全国流通市场均价，含税）"),
    ("NEWC", "fred", "PCOALAUUSDM", "纽卡斯尔动力煤（月度）",    "美元/吨", "usd", "显示", "国际货币基金组织初级商品价格：澳大利亚纽卡斯尔 6000 大卡离岸价月均值，经 FRED（序列 PCOALAUUSDM）发布"),
]
# 中国到岸估算：纽卡斯尔 6000 大卡离岸价 + 海运费，按热值折成 5500 大卡（中国电煤常用口径）。
# 运费按纽卡斯尔 → 华南巴拿马型船约 14 美元/吨的固定值估算（波罗的海运价指数是付费数据），可按需要改 FREIGHT。
FREIGHT = 14.0
HEAT = 5500 / 6000
# 煤电价差：电价 × 每吨煤发电量 − 煤价，元/吨煤。
# 电价用燃煤发电市场化交易价格的政府上限：全国燃煤发电基准价平均约 0.3779 元/度 × 1.2（上浮不超过 20%）≈ 0.4535 元/度（含税）。
# 供电煤耗约 300 克标准煤/度（7000 大卡），折 5500 大卡约 0.382 千克/度 → 每吨 5500 大卡煤约发 2618 度电。
ELEC_PRICE = 0.4535
KWH_PER_T = 1000 / (0.300 * 7000 / 5500)
DERIVED = [
    {"id": "POWER", "name": "度电收入（折每吨煤，算价差用）", "unit": "元/吨", "conv": "cny_vat13", "display": "价差",
     "note": f"电价 {ELEC_PRICE} 元/度 × 每吨 5500 大卡煤发电约 {KWH_PER_T:.0f} 度（供电煤耗 300 克标准煤/度），固定参数",
     "legs": [["SXYH", 0]], "const": round(ELEC_PRICE * KWH_PER_T, 1)},
    {"id": "CFR", "name": "中国到岸估算（折 5500 大卡）", "unit": "美元/吨", "conv": "usd", "display": "显示",
     "note": f"估算 =（纽卡斯尔离岸价 + 海运费 {FREIGHT:g} 美元/吨）× 5500/6000；未含关税（澳煤自贸协定零关税）、增值税和港杂费",
     "legs": [["NEWC", HEAT]], "const": round(FREIGHT * HEAT, 3)},
]
SPREAD = [
    {"id": "煤电价差", "name": "煤电价差（度电收入折每吨煤 − 山西优混）", "legs": [["POWER", 1], ["SXYH", -1]], "zeroLine": True,
     "kpiLabel": "煤电价差", "kpiNote": "未扣折旧、人工、环保等其他成本",
     "note": f"电价按燃煤发电交易价格的政府上限 {ELEC_PRICE} 元/度（基准价 0.3779 × 1.2）、每吨 5500 大卡煤发电约 {KWH_PER_T:.0f} 度。价差收窄甚至为负时煤电厂燃料成本倒挂，压减采购、要求长协保供；价差扩大时电厂补库意愿强。电价参数在脚本里改。"},
    {"id": "内外价差", "name": "山西优混（去税）− 进口到岸估算（参考）", "legs": [["SXYH", 1], ["CFR", -1]], "zeroLine": True,
     "kpiLabel": "国内 − 进口到岸价差", "kpiNote": "去税后，都按 5500 大卡；未计港杂和国内运费",
     "note": "国内煤价减进口煤到岸估算：价差为正时进口煤有价格优势，沿海电厂多买进口煤；为负时进口减少。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 国内贵）"
FALLBACK_MAIN = "NEWC"
TEXT = {"mainLabel": "山西优混 5500 大卡（国家统计局旬度）", "kpiLabel": "山西优混 5500 大卡", "taxToggle": True, "defaultFreq": "M"}
CONV_NOTE = "cny_vat13 元/吨 ÷ 1.13 ÷ 汇率；中国到岸估算 =（纽卡斯尔 + 运费）× 5500/6000，美元/吨；乘汇率 × 1.13 约为含税人民币价（未含港杂）。"

if __name__ == "__main__":
    prices.main(globals())
