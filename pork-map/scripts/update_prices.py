#!/usr/bin/env python3
"""
猪肉价格更新脚本

作用：下载大商所生猪主力 LH（新浪财经主力连续日线，2021 年 1 月上市）和大商所玉米主力（算猪粮比价差用），
      和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨（生猪活重）：元/吨 ÷ 汇率（生猪免增值税，不去税）。
      农业农村部 500 县集贸市场周度猪肉、仔猪价格待验证能否自动抓取后再加。

用法（在 pork-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "猪肉", "PORK"

SERIES = [
    # id    来源     代码   名称                          单位     换算   显示    来源说明
    ("LH", "inner", "LH0", "大商所生猪主力",              "元/吨", "cny", "主线", "大连商品交易所生猪期货（活重，交割标准 100-140 公斤商品猪），新浪财经主力连续日线；2021 年 1 月上市"),
    ("C",  "inner", "C0",  "大商所玉米主力（算猪粮比用）", "元/吨", "cny", "价差", "大连商品交易所，新浪财经主力连续日线；按含税价参与计算，与发改委猪粮比口径一致"),
]
# 猪粮比 = 生猪价 ÷ 玉米价。发改委《完善政府猪肉储备调节机制》以 5:1 为过度下跌一级预警线，行业常用约 6:1 作养殖盈亏平衡点。
# 比值不能直接画成线性价差，这里画「生猪 − 6 × 玉米」：0 线以上 = 猪粮比高于 6:1（盈利），以下 = 低于 6:1（亏损）。
SPREAD = [
    {"id": "猪粮比", "name": "生猪 − 6×玉米（猪粮比 6:1 盈亏线）", "legs": [["LH", 1], ["C", -6]], "zeroLine": True,
     "kpiLabel": "生猪 − 6×玉米", "kpiNote": "0 以上 = 猪粮比高于 6:1",
     "note": "猪粮比是养猪利润的常用指标：约 6:1 盈亏平衡，低于 5:1 时发改委启动过度下跌预警、收储。价差持续为负时养殖户亏损、淘汰母猪，约 10 个月后生猪供应减少；持续为正时补栏扩产。期货是远月合约，反映市场对未来几个月猪粮比的预期。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 猪粮比高于 6:1）"
TEXT = {"mainLabel": "大商所生猪主力（中国唯一的生猪期货）", "kpiLabel": "大商所生猪主力"}
CONV_NOTE = "页面换算成 美元/吨：元/吨 ÷ 美元兑人民币（生猪活重；生猪免增值税，玉米按含税价计算猪粮比）。"

if __name__ == "__main__":
    prices.main(globals())
