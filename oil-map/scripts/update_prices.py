#!/usr/bin/env python3
"""
原油价格更新脚本

作用：下载 ICE 布伦特原油、NYMEX WTI 原油（新浪财经外盘期货接口，失败时用雅虎财经 BZ=F / CL=F）、
      NYMEX RBOB 汽油和超低硫柴油（雅虎财经 RB=F / HO=F，用来算裂解价差）、
      上海国际能源交易中心（INE）原油主力连续日线收盘价（新浪财经期货接口），和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/桶：成品油 美元/加仑 × 42；INE 原油（元/桶，保税交割、不含增值税）÷ 汇率。

用法（在 oil-map 文件夹里打开终端）：
    python scripts/update_prices.py                # 下载 2015 年至今
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。新浪「主力连续」是各时期主力合约拼接，换月有跳空，看趋势够用。
交易所行情版权归交易所所有，本页面仅供个人研究。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "原油", "OIL"

# 列顺序就是 prices.js 每行的顺序（日期之后）。显示：主线 = 粗线；隐藏 = 默认不画（点图例打开）；显示 = 默认画细线
SERIES = [
    # id       来源      代码    名称                              单位         换算       显示    来源说明
    ("BRENT", "global", "OIL",  "ICE 布伦特原油",                  "美元/桶",   "usd",     "主线", "洲际交易所（ICE Futures Europe），新浪财经外盘主力连续日线；备用雅虎财经 BZ=F"),
    ("WTI",   "global", "CL",   "NYMEX WTI 原油",                  "美元/桶",   "usd",     "隐藏", "纽约商业交易所（CME Group），新浪财经外盘主力连续日线；备用雅虎财经 CL=F"),
    ("RB",    "yahoo",  "RB=F", "NYMEX RBOB 汽油（折美元/桶）",    "美元/加仑", "usd_gal", "隐藏", "纽约商业交易所 RBOB 汽油期货，雅虎财经 RB=F 连续合约日线"),
    ("HO",    "yahoo",  "HO=F", "NYMEX 超低硫柴油（折美元/桶）",   "美元/加仑", "usd_gal", "隐藏", "纽约商业交易所 NY Harbor ULSD 期货，雅虎财经 HO=F 连续合约日线"),
    ("SC",    "inner",  "SC0",  "上海原油 INE（换算美元）",        "元/桶",     "cny",     "隐藏", "上海国际能源交易中心，新浪财经主力连续日线（保税交割，价格不含增值税）"),
]
YAHOO_FALLBACK = {"OIL": "BZ=F", "CL": "CL=F"}
# 价差（可以多条，画在下方同一张小图）。成品油期货先 × 42 折成 美元/桶 再相减。
SPREAD = [
    {"id": "3-2-1", "name": "3-2-1 裂解价差（美国炼厂毛利）", "legs": [["RB", 2 / 3], ["HO", 1 / 3], ["WTI", -1]],
     "kpiLabel": "3-2-1 裂解价差", "kpiNote": "3 桶原油炼 2 桶汽油 + 1 桶柴油的毛利",
     "note": "3-2-1 裂解价差 =（2 × RBOB 汽油 + 1 × 超低硫柴油）÷ 3 − WTI，是美国炼厂毛利的标准近似：走高说明成品油比原油紧，炼厂有动力提高开工；"},
    {"id": "柴油裂解", "name": "柴油裂解（超低硫柴油 − 布伦特）", "legs": [["HO", 1], ["BRENT", -1]],
     "kpiLabel": "柴油裂解价差", "kpiNote": "2026 年柴油危机的核心指标",
     "note": "柴油裂解 = 纽约港超低硫柴油 − 布伦特，反映中间馏分（柴油、航煤）的紧张程度；"},
    {"id": "汽油裂解", "name": "汽油裂解（RBOB − 布伦特）", "legs": [["RB", 1], ["BRENT", -1]],
     "kpiLabel": "汽油裂解价差", "kpiNote": "夏季驾车季通常走高",
     "note": "汽油裂解 = RBOB 汽油 − 布伦特，有明显季节性（夏季驾车旺季走高）。"},
]
SPREAD_AXIS = "裂解价差 美元/桶"
TEXT = {"mainLabel": "ICE 布伦特原油（国际原油贸易定价基准）", "kpiLabel": "ICE 布伦特原油", "taxToggle": False, "unit": "美元/桶"}
FALLBACK_MAIN = "WTI"   # 主线抓不到时改用哪条当粗线
CONV_NOTE = "页面换算成 美元/桶：usd_gal 美元/加仑 × 42；cny 元/桶 ÷ 汇率（INE 原油保税交割、不含增值税）。"

if __name__ == "__main__":
    prices.main(globals())
