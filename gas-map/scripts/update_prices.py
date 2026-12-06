#!/usr/bin/env python3
"""
天然气价格更新脚本

作用：下载美国 Henry Hub 天然气期货（雅虎财经 NG=F，美元/百万英热）、欧洲荷兰 TTF 天然气期货（雅虎财经 TTF=F，欧元/兆瓦时，
      按欧洲央行欧元兑美元汇率换成 美元/百万英热）、亚洲 LNG（FRED 日本 LNG 进口均价，月度，美元/百万英热），
      和美元兑人民币汇率，写入 data/prices.js。页面统一用 美元/百万英热（MMBtu）。
      1 兆瓦时 = 3.412 百万英热。中国没有天然气期货，暂不接国内价格。

用法（在 gas-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

EURUSD = "https://api.frankfurter.dev/v1/{a}..{b}?base=EUR&symbols=USD"
MWH = 3.412   # 1 兆瓦时 = 3.412 百万英热


def ttf_usd(since):
    """TTF 欧元/兆瓦时 → 美元/百万英热：× 欧元兑美元 ÷ 3.412（汇率缺的日子沿用上一工作日）。"""
    eur = prices.yahoo_daily("TTF=F", since)
    import datetime
    today = datetime.date.today().isoformat()
    fx = {}
    for y in range(int(since[:4]), int(today[:4]) + 1):
        data = json.loads(prices.get(EURUSD.format(a=max(since, f"{y}-01-01"), b=min(today, f"{y}-12-31"))))
        fx.update({d: float(v["USD"]) for d, v in (data.get("rates") or {}).items() if v.get("USD")})
    out, last = {}, None
    days = sorted(fx)
    j = 0
    for d in sorted(eur):
        while j < len(days) and days[j] <= d:
            last = fx[days[j]]
            j += 1
        if last:
            out[d] = round(eur[d] * last / MWH, 3)
    return out


NAME, NS = "天然气", "GAS"
SERIES = [
    # id    来源     代码          名称                              单位            换算   显示    来源说明
    ("TTF", "func",  ttf_usd,      "荷兰 TTF 天然气（欧洲）",         "美元/百万英热", "usd", "主线", "洲际交易所 ICE Endex 荷兰 TTF 天然气期货，雅虎财经 TTF=F 连续合约日线（欧元/兆瓦时），按欧洲央行汇率换算"),
    ("HH",  "yahoo", "NG=F",       "美国 Henry Hub 天然气",           "美元/百万英热", "usd", "显示", "纽约商业交易所（CME Group）Henry Hub 天然气期货，雅虎财经 NG=F 连续合约日线"),
    ("JLNG", "fred", "PNGASJPUSDM", "日本 LNG 进口均价（亚洲，月度）", "美元/百万英热", "usd", "显示", "国际货币基金组织初级商品价格，FRED PNGASJPUSDM（日本 LNG 到岸均价，长协为主，滞后于现货）"),
]
FALLBACK_MAIN = "HH"
SPREAD = [
    {"id": "欧美价差", "name": "TTF − Henry Hub（美国 LNG 出口套利）", "legs": [["TTF", 1], ["HH", -1]], "zeroLine": True,
     "kpiLabel": "TTF − Henry Hub", "kpiNote": "高于约 3-4 美元（液化 + 海运）时美国 LNG 运欧有利润",
     "note": "美国 LNG 出口的毛利：美国气价 + 液化费约 2.5-3 美元 + 跨大西洋运费约 1 美元 ≈ 到欧洲成本。价差越大，美国出口装置满负荷、新项目越容易投资；价差收窄到成本以下时美国会取消装船。"},
    {"id": "亚欧价差", "name": "亚洲 LNG − TTF（参考，月度）", "legs": [["JLNG", 1], ["TTF", -1]], "zeroLine": True,
     "kpiLabel": "亚洲 − 欧洲价差", "kpiNote": "正值时现货船更多流向亚洲",
     "note": "亚洲和欧洲抢同一批 LNG 船：价差为正，大西洋船货转运亚洲；为负，更多运往欧洲。日本进口均价以油价挂钩长协为主，变化比现货慢，只作参考。"},
]
SPREAD_AXIS = "价差 美元/百万英热"
TEXT = {"mainLabel": "荷兰 TTF 天然气（欧洲和全球 LNG 边际定价基准）", "kpiLabel": "荷兰 TTF 天然气", "taxToggle": False, "unit": "美元/百万英热"}
CONV_NOTE = "页面单位：美元/百万英热（MMBtu）；TTF 欧元/兆瓦时 × 欧元兑美元 ÷ 3.412。"

if __name__ == "__main__":
    prices.main(globals())
