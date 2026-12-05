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

HERE = os.path.dirname(os.path.abspath(__file__))
NBS_LIST = "https://www.stats.gov.cn/sj/zxfb/index{page}.html"
NBS_ITEM = "山西优混"


def _cached(sid):
    """从现有 data/prices.js 读出这条序列已有的数据，避免每次重抓全部历史。"""
    try:
        txt = open(os.path.join(HERE, "..", "data", "prices.js"), encoding="utf-8").read()
        ids = [json.loads(m)[0] for m in re.findall(r"^  (\[\"[A-Z0-9]+\", .*\]),$", txt.split(".prices = [")[0], re.M)]
        k = ids.index(sid) + 1
        out = {}
        for m in re.findall(r"^  (\[\"\d{4}-\d\d-\d\d\".*\]),$", txt.split(".prices = [")[1], re.M):
            r = json.loads(m)
            if len(r) > k and r[k] is not None:
                out[r[0]] = r[k]
        return out
    except (OSError, ValueError, IndexError):
        return {}


def nbs_coal(since):
    """国家统计局旬度「山西优混（5500 大卡）」：翻发布列表找新的旬度价格公告，读表格里的价格。"""
    have = _cached("SXYH")
    stop = max(have) if have else since
    out, page, links = dict(have), 0, []
    while page < 400:   # 列表每页约 15 条，约一个月；回补到 2015 年约 140 页
        try:
            html = prices.get(NBS_LIST.format(page="" if page == 0 else f"_{page}"))
        except SystemExit:
            break
        dates = re.findall(r"/t(\d{8})_", html)
        items = []
        for u, inner in re.findall(r'<a[^>]+?href="([^"]+?/t\d{8}_\d+\.html)"([^>]*>.*?)</a>', html, re.S):
            t = re.sub(r"<[^>]+>|\s", "", inner.split(">", 1)[-1]) or (re.findall(r'title="([^"]+)"', inner) or [""])[0]
            if "流通领域重要生产资料市场价格" in t:
                items.append((u, None, t))
        links += [(u, t) for u, d, t in items]
        if not dates or min(dates) < stop.replace("-", ""):
            break
        page += 1
        time.sleep(0.3)
    for url, title in links:
        m = re.search(r"(\d{4})年(\d{1,2})月(上|中|下)旬", title)
        if not m:
            continue
        y, mo, x = int(m[1]), int(m[2]), m[3]
        day = {"上": 10, "中": 20, "下": calendar.monthrange(y, mo)[1]}[x]
        d = f"{y}-{mo:02d}-{day:02d}"
        if d in out or d < since:
            continue
        if not url.startswith("http"):
            url = "https://www.stats.gov.cn" + (url if url.startswith("/") else "/sj/zxfb/" + url.lstrip("./"))
        try:
            text = re.sub(r"<[^>]+>", "|", prices.get(url))
        except SystemExit:
            continue
        v = re.search(NBS_ITEM + r"[^|]*\|[|\s]*吨[|\s]*([\d.]+)", text)
        if v:
            out[d] = float(v[1])
        time.sleep(0.3)
    print(f"    国家统计局旬度价格：已有 {len(have)} 期，新增 {len(out) - len(have)} 期")
    return out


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
