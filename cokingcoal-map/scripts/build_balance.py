#!/usr/bin/env python3
"""
焦煤（炼焦煤）供需表 → 图谱数据生成脚本

作用：把各国炼焦煤产量、出口、进口和消费（下面表格里的数字，百万吨）换算成图谱用的 data/metrics.js 和 data/flows.js
      （模型估算的流向，万吨）。有新数据时改表格，运行一次：
    python scripts/build_balance.py
换算逻辑在共用引擎 shared/py/chainkit/balance.py。链条到焦化厂（消费地）为止，焦炭和钢铁算下游。
数据来源：
  进出口：澳大利亚工业科学资源部《Resources and Energy Quarterly》2026 年 9 月表 4.1（冶金煤，含喷吹煤；2026 为预测）。
          该表澳大利亚一行在网页文本里不完整，按约 1.55-1.65 亿吨估算【估】
  世界消费：国际能源署（IEA）《Coal Mid-Year Update 2026》：2025 年全球炼焦煤需求 11.74 亿吨，与 2024 年基本持平，2026 年基本稳定
  各国产量和消费：估算【估】（中国按洗精煤口径，粗钢 2025 年 9.61 亿吨、2026 年 9.33 亿吨）
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import balance

NS, NAME = "CKC", "焦煤"
PERIODS = ["2024", "2025", "2026F"]
SOURCE = "IEA Coal Mid-Year Update 2026、澳大利亚 REQ 2026-09"
URL = "https://www.industry.gov.au/publications/resources-and-energy-quarterly-september-2026"
NO_END = True
PROD_NOTE = "估算（中国为炼焦精煤口径）"
DOM_NOTE = "估算 = 进口 + 本国产量 − 出口"
STOCK_NOTE = ""

WORLD = {"产量": [1170, 1174, 1180], "出口": [350, 340, 353], "国内总消费": [1170, 1174, 1180]}
# 产区：节点 → (名称, 产量, 出口)，百万吨
PRODUCERS = {
    "CNP": ("中国",       [490, 480, 470], [0, 0, 0]),
    "AUP": ("澳大利亚",   [170, 172, 177], [155, 158, 163]),
    "RUP": ("俄罗斯",     [100, 95, 95],   [37, 32, 32]),
    "MNP": ("蒙古",       [60, 64, 70],    [57, 61, 67]),
    "USP": ("美国",       [65, 60, 63],    [51, 45, 49]),
    "INP": ("印度",       [60, 62, 64],    [0, 0, 0]),
    "CAP": ("加拿大",     [30, 32, 28],    [29, 31, 27]),
}
HOME = {"CNP": "CN", "INP": "IN"}
OTHER_LOCAL = {"EU": [12, 12, 11]}   # 波兰、捷克本地炼焦煤【估】
Z = [0, 0, 0]
N = [None, None, None]
CONSUMERS = {
    "CN":  ([122, 119, 115], Z, [612, 600, 585], N),
    "IN":  ([77, 86, 90],    Z, [137, 148, 154], N),
    "JP":  ([38, 36, 36],    Z, [38, 36, 36],    N),
    "EU":  ([28, 31, 28],    Z, [40, 43, 39],    N),
    "OAS": ([34, 40, 43],    Z, [34, 40, 43],    N),
}
OTP_NOTE = "推算 = 世界产量 − 上列各国（印尼、莫桑比克、哥伦比亚、哈萨克斯坦、乌克兰、波兰、捷克、南非等）"
ROW_NOTE = "推算 = 世界消费 − 上列各地（俄罗斯、韩国、乌克兰、土耳其、巴西、美国、哈萨克斯坦等）"

if __name__ == "__main__":
    balance.main(globals())
