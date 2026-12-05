#!/usr/bin/env python3
"""
锂价格更新脚本

作用：下载广州期货交易所碳酸锂 LC 主力连续日线（新浪财经期货接口）和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨：去 13% 增值税后 ÷ 汇率。
      锂辉石精矿、氢氧化锂的现货报价（普氏、Fastmarkets、上海有色）都是付费数据，不用；
      芝商所氢氧化锂期货成交很少，也没有稳定的免费日线。

用法（在 lithium-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "锂", "LI"

SERIES = [
    # id    来源     代码    名称                          单位     换算         显示    来源说明
    ("LC", "inner", "LC0", "广期所碳酸锂主力（去税）",   "元/吨", "cny_vat13", "主线", "广州期货交易所，新浪财经主力连续日线；交割品为电池级碳酸锂（2023 年 7 月上市），是全球成交最大的锂价格"),
]
TEXT = {"mainLabel": "广期所碳酸锂（全球锂价主要参考）", "kpiLabel": "广期所碳酸锂主力", "taxToggle": True}
CONV_NOTE = "页面换算成 美元/吨：cny_vat13 元/吨 ÷ 1.13 ÷ 汇率（去 13% 增值税）。"

if __name__ == "__main__":
    prices.main(globals())
