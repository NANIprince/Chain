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
# 电费：每吨铝耗电约 13500 度 × 电价（燃煤发电交易价格政府上限：基准价 0.3779 × 1.2 ≈ 0.4535 元/度，含税）
ELEC_PRICE = 0.4535
KWH = 13500
DERIVED = [
    {"id": "POWER", "name": "电费（每吨铝，算价差用）", "unit": "元/吨", "conv": "cny_vat13", "display": "价差",
     "note": f"{KWH} 度/吨 × {ELEC_PRICE} 元/度，固定参数", "legs": [["AL", 0]], "const": round(KWH * ELEC_PRICE, 1)},
]
SPREAD = [
    {"id": "沪伦", "name": "沪铝（去税）− LME（中国进出口窗口，参考）", "legs": [["AL", 1], ["LME", -1]], "zeroLine": True,
     "kpiLabel": "沪铝 − LME 价差", "kpiNote": "去税后，正值表示国内偏紧",
     "note": "沪铝去税 − LME 反映中国原铝进口窗口：走高时俄铝等进口增加，走低时铝材出口更有利（未计关税、运费和升水，只看方向）；"},
    {"id": "冶炼利润", "name": "电解铝冶炼利润（沪铝 − 1.93×氧化铝 − 电费）", "legs": [["AL", 1], ["AO", -1.93], ["POWER", -1]], "zeroLine": True,
     "kpiLabel": "电解铝冶炼利润", "kpiNote": "未扣阳极、氟化盐、人工、折旧",
     "note": f"每吨铝约用 1.93 吨氧化铝、{KWH:g} 度电；电价按燃煤发电交易价格的政府上限 {ELEC_PRICE} 元/度（自备电厂和水电铝更便宜，参数可改）。利润转负时高成本产能减产，利润高时复产。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 前者升水）"
TEXT = {"mainLabel": "LME 三个月期铝（国际铝价基准）", "kpiLabel": "LME 三个月期铝", "taxToggle": True}
FALLBACK_MAIN = "AL"
CONV_NOTE = "页面换算成 美元/吨：cny_vat13 元/吨 ÷ 1.13 ÷ 汇率（去 13% 增值税）。"

if __name__ == "__main__":
    prices.main(globals())
