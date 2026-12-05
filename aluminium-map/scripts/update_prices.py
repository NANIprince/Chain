#!/usr/bin/env python3
"""
铝价格更新脚本

作用：下载 LME 三个月期铝（新浪财经外盘日线）、上期所沪铝 AL 和氧化铝 AO 主力连续日线（新浪财经期货接口），
      和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨：沪铝、氧化铝去 13% 增值税后 ÷ 汇率。

用法（在 aluminium-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "铝", "AL"

SERIES = [
    # id     来源      代码    名称                         单位       换算         显示    来源说明
    ("LME", "global", "AHD", "LME 三个月期铝",            "美元/吨", "usd",       "主线", "伦敦金属交易所，新浪财经外盘日线（伦铝 3 个月）"),
    ("AL",  "inner",  "AL0", "上期所沪铝主力（去税）",    "元/吨",   "cny_vat13", "隐藏", "上海期货交易所，新浪财经主力连续日线"),
    ("AO",  "inner",  "AO0", "上期所氧化铝主力（去税）",  "元/吨",   "cny_vat13", "隐藏", "上海期货交易所，新浪财经主力连续日线（2023 年 6 月上市）"),
]
SPREAD = [
    {"id": "沪伦", "name": "沪铝（去税）− LME（中国进出口窗口）", "legs": [["AL", 1], ["LME", -1]], "zeroLine": True,
     "kpiLabel": "沪铝 − LME 价差", "kpiNote": "去税后，正值表示国内偏紧",
     "note": "沪铝去税 − LME 反映中国原铝进口窗口：走高时俄铝等进口增加，走低时铝材出口更有利（未计关税、运费和升水，只看方向）；"},
    {"id": "冶炼毛利", "name": "沪铝 − 1.93 × 氧化铝（电解铝原料毛差）", "legs": [["AL", 1], ["AO", -1.93]],
     "kpiLabel": "沪铝 − 1.93×氧化铝", "kpiNote": "未扣电力（约 13500 度/吨）、阳极等成本",
     "note": "每吨铝约用 1.93 吨氧化铝。这个毛差扣掉电力和阳极成本才是冶炼利润；氧化铝价格暴涨时（如几内亚断供）毛差被压缩。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 前者升水）"
TEXT = {"mainLabel": "LME 三个月期铝（国际铝价基准）", "kpiLabel": "LME 三个月期铝", "taxToggle": True}
FALLBACK_MAIN = "AL"
CONV_NOTE = "页面换算成 美元/吨：cny_vat13 元/吨 ÷ 1.13 ÷ 汇率（去 13% 增值税）。"

if __name__ == "__main__":
    prices.main(globals())
