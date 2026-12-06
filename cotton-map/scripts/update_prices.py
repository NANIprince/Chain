#!/usr/bin/env python3
"""
棉花价格更新脚本

作用：下载 ICE 2 号棉花主力连续日线（新浪财经外盘期货接口，失败时用雅虎财经 CT=F）、
      郑商所棉花 CF、棉纱 CY 主力连续日线（新浪财经期货接口），和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨：ICE 美分/磅 × 2204.62 ÷ 100；郑棉去 9% 增值税、棉纱去 13% 增值税后 ÷ 汇率。
      Cotlook A 指数是付费数据，不用。

用法（在 cotton-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "棉花", "COTTON"

SERIES = [
    # id    来源      代码    名称                       单位     换算         显示    来源说明
    ("CT", "global", "CT",  "ICE 2 号棉花主力",        "美分/磅", "usc_lb",    "主线", "洲际交易所（ICE Futures US），新浪财经外盘主力连续日线；备用雅虎财经 CT=F"),
    ("CF", "inner",  "CF0", "郑商所棉花主力（去税）",  "元/吨",   "cny_vat9",  "隐藏", "郑州商品交易所，新浪财经主力连续日线；交割品为国产 3128B 锯齿细绒棉"),
    ("CY", "inner",  "CY0", "郑商所棉纱主力（去税）",  "元/吨",   "cny_vat13", "隐藏", "郑州商品交易所，新浪财经主力连续日线；C32S 普梳纱"),
]
YAHOO_FALLBACK = {"CT": "CT=F"}
SPREAD = [
    {"id": "内外棉", "name": "郑棉（去税）− ICE 棉花（内外棉价差）", "legs": [["CF", 1], ["CT", -1]], "zeroLine": True,
     "kpiLabel": "郑棉 − ICE 价差", "kpiNote": "去税后，未计运费、关税和配额",
     "note": "郑棉去税 − ICE 棉花反映中国国内棉价比国际高多少：价差大时纺纱厂想多用进口棉（受 89.4 万吨配额和滑准税限制），也会多进口棉纱；"},
    {"id": "纺纱利润", "name": "棉纱 − 棉花（纺纱加工毛差）", "legs": [["CY", 1], ["CF", -1]],
     "kpiLabel": "棉纱 − 棉花价差", "kpiNote": "纺纱厂加工毛差，未计其他成本",
     "note": "郑商所棉纱 − 棉花（每吨纱约用 1.1 吨棉，这里直接相减只看方向）是纺纱厂的加工毛差，走高时纺纱开工上升、用棉需求增加。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 前者升水）"
TEXT = {"mainLabel": "ICE 2 号棉花（国际棉花定价基准）", "kpiLabel": "ICE 棉花主力", "taxToggle": True}
FALLBACK_MAIN = "CF"
CONV_NOTE = "页面换算成 美元/吨：usc_lb 美分/磅 × 2204.62 ÷ 100；cny_vat9 元/吨 ÷ 1.09、cny_vat13 元/吨 ÷ 1.13 后 ÷ 汇率。"

if __name__ == "__main__":
    prices.main(globals())
