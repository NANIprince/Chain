#!/usr/bin/env python3
"""
动力煤价格更新脚本

作用：下载澳大利亚纽卡斯尔动力煤月度价格（国际货币基金组织初级商品价格，经美联储圣路易斯分行 FRED 发布，序列 PCOALAUUSDM，
      6000 大卡离岸价，美元/吨，免费、免密钥），按「离岸价 + 海运费、折 5500 大卡」算一条中国到岸估算线（见 DERIVED），
      和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      为什么是月度：ICE 纽卡斯尔煤炭期货的日线没有免费接口（雅虎财经没有这个合约），鹿特丹煤炭（MTF=F）2025 年底起也停更；
      郑商所动力煤期货 2022 年起基本无成交；秦皇岛 5500 大卡等国内现货指数（CCI、CCTD）是付费数据。
      FRED 一般在次月中旬更新上月数据。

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
    # id      来源    代码           名称                         单位       换算   显示    来源说明
    ("NEWC", "fred", "PCOALAUUSDM", "纽卡斯尔动力煤（月度）",    "美元/吨", "usd", "主线", "国际货币基金组织初级商品价格：澳大利亚纽卡斯尔 6000 大卡离岸价月均值，经 FRED（序列 PCOALAUUSDM）发布"),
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
TEXT = {"mainLabel": "纽卡斯尔动力煤（亚太定价基准，月度）", "kpiLabel": "纽卡斯尔动力煤（月度）", "defaultFreq": "M"}
CONV_NOTE = "中国到岸估算 =（纽卡斯尔 + 运费）× 5500/6000，美元/吨；乘汇率 × 1.13 约为含税人民币价（未含港杂）。"

if __name__ == "__main__":
    prices.main(globals())
