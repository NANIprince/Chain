#!/usr/bin/env python3
"""
白糖价格更新脚本

作用：下载 ICE 11 号原糖主力连续日线（新浪财经外盘期货接口，失败时用雅虎财经 SB=F）、
      郑商所白糖 SR 主力连续日线（新浪财经期货接口），和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨：ICE 美分/磅 × 2204.62 ÷ 100；郑糖去 13% 增值税后 ÷ 汇率。
      伦敦 5 号白糖（ICE Europe）没有稳定的免费接口，暂不接。

用法（在 sugar-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "白糖", "SUGAR"

SERIES = [
    # id    来源      代码    名称                       单位     换算         显示    来源说明
    ("SB", "global", "SB",  "ICE 11 号原糖主力",       "美分/磅", "usc_lb",    "主线", "洲际交易所（ICE Futures US），新浪财经外盘主力连续日线；备用雅虎财经 SB=F；离岸价、原糖"),
    ("SR", "inner",  "SR0", "郑商所白糖主力（去税）",  "元/吨",   "cny_vat13", "隐藏", "郑州商品交易所，新浪财经主力连续日线；交割品为国产一级白砂糖"),
]
YAHOO_FALLBACK = {"SB": "SB=F"}
# 糖厂利润：郑糖 − 甘蔗成本。广西糖料蔗收购价约 500 元/吨（每个榨季由自治区定首付价），每吨糖约用 8 吨甘蔗（出糖率约 12.5%）
CANE_PRICE = 500
CANE_PER_T = 8.0
DERIVED = [
    {"id": "CANE", "name": "甘蔗成本（每吨糖，算价差用）", "unit": "元/吨", "conv": "cny", "display": "价差",
     "note": f"甘蔗 {CANE_PRICE} 元/吨 × {CANE_PER_T:g} 吨，固定参数", "legs": [["SR", 0]], "const": CANE_PRICE * CANE_PER_T},
]
SPREAD = [
    {"id": "糖厂利润", "name": "广西糖厂利润（郑糖去税 − 甘蔗成本）", "legs": [["SR", 1], ["CANE", -1]], "zeroLine": True,
     "kpiLabel": "糖厂原料利润", "kpiNote": "未扣加工费（约 700-900 元/吨糖）",
     "note": f"甘蔗按广西收购价 {CANE_PRICE} 元/吨、每吨糖 {CANE_PER_T:g} 吨计（参数可改）。利润高时糖厂抢收、扩种意愿强；利润低时地方政府可能下调蔗价或补贴。"},
    {"id": "内外糖", "name": "郑糖（去税）− ICE 原糖（内外糖价差，参考）", "legs": [["SR", 1], ["SB", -1]], "zeroLine": True,
     "kpiLabel": "郑糖 − ICE 原糖价差", "kpiNote": "去税后，未计精炼费、运费和关税",
     "note": "郑糖去税 − ICE 原糖反映国内白糖比国际原糖高多少。原糖进口后要精炼（约 100 美元/吨）、配额外关税 50%，价差扩大到能覆盖这些成本时，配额外进口和糖浆、预拌粉进口增加。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 郑糖升水）"
TEXT = {"mainLabel": "ICE 11 号原糖（国际糖价基准）", "kpiLabel": "ICE 原糖主力", "taxToggle": True}
FALLBACK_MAIN = "SR"
CONV_NOTE = "页面换算成 美元/吨：usc_lb 美分/磅 × 2204.62 ÷ 100；cny_vat13 元/吨 ÷ 1.13 后 ÷ 汇率。"

if __name__ == "__main__":
    prices.main(globals())
