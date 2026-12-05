#!/usr/bin/env python3
"""
动力煤价格更新脚本

作用：下载 ICE 纽卡斯尔动力煤期货（雅虎财经 NCF=F 连续合约）和 ICE 鹿特丹动力煤（API2，雅虎财经 MTF=F）日线，
      和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      纽卡斯尔 6000 大卡离岸价是亚太动力煤定价基准；郑商所动力煤期货 2022 年起基本无成交，不用；
      秦皇岛 5500 大卡等国内现货指数（CCI）是付费数据，不用；改用纽卡斯尔价格折算一条「中国到岸估算」线（见 DERIVED）。

用法（在 coal-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "动力煤", "COAL"

SERIES = [
    # id      来源     代码     名称                         单位       换算   显示    来源说明
    ("NEWC", "yahoo", "NCF=F", "ICE 纽卡斯尔动力煤",        "美元/吨", "usd", "主线", "洲际交易所纽卡斯尔煤炭期货（6000 大卡，澳大利亚离岸），雅虎财经 NCF=F 连续合约日线"),
    ("API2", "yahoo", "MTF=F", "ICE 鹿特丹动力煤（API2）",  "美元/吨", "usd", "隐藏", "洲际交易所鹿特丹煤炭期货（6000 大卡，欧洲到岸），雅虎财经 MTF=F 连续合约日线"),
]
# 中国到岸估算：纽卡斯尔 6000 大卡离岸价 + 海运费，按热值折成 5500 大卡（中国电煤常用口径）。
# 运费按纽卡斯尔 → 华南巴拿马型船约 14 美元/吨的固定值估算（波罗的海运价指数是付费数据），可按需要改 FREIGHT。
FREIGHT = 14.0
HEAT = 5500 / 6000
DERIVED = [
    {"id": "CFR", "name": "中国到岸估算（折 5500 大卡）", "unit": "美元/吨", "conv": "usd", "display": "显示",
     "note": f"估算 =（纽卡斯尔离岸价 + 海运费 {FREIGHT:g} 美元/吨）× 5500/6000；未含关税（澳煤自贸协定零关税）、增值税和港杂费",
     "legs": [["NEWC", HEAT]], "const": round(FREIGHT * HEAT, 3)},
]
SPREAD = [
    {"id": "纽卡斯尔−鹿特丹", "name": "纽卡斯尔 − 鹿特丹（亚欧价差）", "legs": [["NEWC", 1], ["API2", -1]], "zeroLine": True,
     "kpiLabel": "纽卡斯尔 − API2", "kpiNote": "正值表示亚洲比欧洲紧",
     "note": "纽卡斯尔（亚洲离岸）减鹿特丹（欧洲到岸）：走高时南非、哥伦比亚、俄罗斯煤更多流向亚洲。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 亚洲升水）"
TEXT = {"mainLabel": "ICE 纽卡斯尔动力煤（亚太定价基准）", "kpiLabel": "纽卡斯尔动力煤"}
CONV_NOTE = "中国到岸估算 =（纽卡斯尔 + 运费）× 5500/6000，美元/吨；乘汇率 × 1.13 约为含税人民币价（未含港杂）。"
FALLBACK_MAIN = "API2"

if __name__ == "__main__":
    prices.main(globals())
