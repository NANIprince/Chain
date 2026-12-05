#!/usr/bin/env python3
"""
小麦价格更新脚本

作用：下载 CBOT 软红冬小麦主力连续日线（新浪财经外盘期货接口，失败时用雅虎财经 ZW=F）、
      堪萨斯硬红冬小麦（雅虎财经 KE=F）、CBOT 玉米（新浪 / 雅虎 ZC=F，用来算小麦 − 玉米价差），
      和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨：小麦 美分/蒲式耳 × 36.7437 ÷ 100（60 磅/蒲式耳），玉米 × 39.3683 ÷ 100（56 磅/蒲式耳）。
      郑商所强麦、普麦几乎没有成交，不用；泛欧交易所磨粉小麦没有免费日线来源，暂缺。

用法（在 wheat-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "小麦", "WHEAT"

SERIES = [
    # id    来源      代码    名称                          单位          换算        显示    来源说明
    ("ZW", "global", "W",    "CBOT 软红冬小麦主力",       "美分/蒲式耳", "usc_bu",   "主线", "芝加哥期货交易所（CME Group），新浪财经外盘主力连续日线；备用雅虎财经 ZW=F"),
    ("KE", "yahoo",  "KE=F", "堪萨斯硬红冬小麦主力",      "美分/蒲式耳", "usc_bu",   "隐藏", "CME Group 堪萨斯城硬红冬小麦期货，雅虎财经 KE=F 连续合约日线"),
    ("ZC", "global", "C",    "CBOT 玉米主力（算价差用）", "美分/蒲式耳", "usc_bu56", "价差", "芝加哥期货交易所，新浪财经外盘主力连续日线；备用雅虎财经 ZC=F"),
]
YAHOO_FALLBACK = {"W": "ZW=F", "C": "ZC=F"}
SPREAD = [
    {"id": "KC−芝加哥", "name": "堪萨斯硬红 − 芝加哥软红（蛋白溢价）", "legs": [["KE", 1], ["ZW", -1]], "zeroLine": True,
     "kpiLabel": "KC − 芝加哥价差", "kpiNote": "硬红麦（面包麦）相对软红麦的溢价",
     "note": "堪萨斯硬红冬小麦（高蛋白、做面包）− 芝加哥软红冬小麦（低蛋白、做饼干和饲用）反映优质麦的紧缺程度；"},
    {"id": "麦−玉米", "name": "小麦 − 玉米（饲用替代）", "legs": [["ZW", 1], ["ZC", -1]],
     "kpiLabel": "小麦 − 玉米价差", "kpiNote": "价差小时饲料厂多用小麦",
     "note": "芝加哥小麦 − 玉米（都折成美元/吨）收窄时，饲料厂会用小麦替代玉米，小麦饲用需求增加；走阔时相反。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 前者升水）"
TEXT = {"mainLabel": "CBOT 软红冬小麦（全球成交最大的小麦期货）", "kpiLabel": "CBOT 小麦主力", "taxToggle": False}
FALLBACK_MAIN = "KE"
CONV_NOTE = "页面换算成 美元/吨：usc_bu 美分/蒲式耳 × 36.7437 ÷ 100；usc_bu56（玉米）× 39.3683 ÷ 100。"

if __name__ == "__main__":
    prices.main(globals())
