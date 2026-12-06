#!/usr/bin/env python3
"""
牛肉价格更新脚本

作用：下载芝商所活牛 LE、架子牛 GF（雅虎财经连续合约）和 CBOT 玉米（新浪 / 雅虎 ZC=F，算育肥利润用）日线，
      和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨（活重）：美分/磅 × 2204.62 ÷ 100。
      中国没有牛肉期货；农业农村部集贸市场周度牛肉价格待验证能否自动抓取后再加。

用法（在 beef-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "牛肉", "BEEF"

SERIES = [
    # id    来源      代码    名称                         单位          换算        显示    来源说明
    ("LE", "yahoo",  "LE=F", "芝商所活牛",                "美分/磅",     "usc_lb",   "主线", "CME Group 活牛期货（育肥牛活重），雅虎财经 LE=F 连续合约日线"),
    ("GF", "yahoo",  "GF=F", "芝商所架子牛",              "美分/磅",     "usc_lb",   "隐藏", "CME Group 架子牛期货（进育肥场的小牛活重），雅虎财经 GF=F 连续合约日线"),
    ("ZC", "global", "C",    "CBOT 玉米主力（算价差用）", "美分/蒲式耳", "usc_bu56", "价差", "芝加哥期货交易所，新浪财经外盘主力连续日线；备用雅虎财经 ZC=F"),
]
YAHOO_FALLBACK = {"C": "ZC=F"}
# 育肥利润：一头 750 磅架子牛喂约 50 蒲式耳玉米长到 1250 磅出栏。折成每吨出栏活重：活牛 − 0.6 × 架子牛 − 2.24 × 玉米（美元/吨）
SPREAD = [
    {"id": "育肥利润", "name": "育肥场利润（活牛 − 0.6×架子牛 − 2.24×玉米）", "legs": [["LE", 1], ["GF", -0.6], ["ZC", -2.24]], "zeroLine": True,
     "kpiLabel": "育肥场盘面利润", "kpiNote": "每吨出栏活重，未扣其他饲料、人工、利息",
     "note": "按 750 磅架子牛喂约 50 蒲式耳玉米长到 1250 磅出栏，折成每吨出栏活重。利润为负时育肥场少进架子牛，未来几个月牛肉供应减少；利润高时多进牛。"},
]
SPREAD_AXIS = "价差 美元/吨出栏活重（0 线以上 = 盈利）"
TEXT = {"mainLabel": "芝商所活牛（全球最活跃的牛肉相关期货）", "kpiLabel": "芝商所活牛"}
CONV_NOTE = "页面换算成 美元/吨：usc_lb 美分/磅 × 2204.62 ÷ 100（活重）；usc_bu56 玉米 × 39.3683 ÷ 100。"

if __name__ == "__main__":
    prices.main(globals())
