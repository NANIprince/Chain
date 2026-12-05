#!/usr/bin/env python3
"""
铁矿石供需表 → 图谱数据生成脚本

作用：把各国铁矿石产量、出口、进口和消费（下面表格里的数字，百万吨）换算成图谱用的 data/metrics.js 和 data/flows.js
      （模型估算的流向，万吨）。有新数据时改表格，运行一次：
    python scripts/build_balance.py
换算逻辑在共用引擎 shared/py/chainkit/balance.py。链条到钢厂（高炉、直接还原铁厂）为止，钢材算下游品种。
数据来源：
  产量：USGS《Mineral Commodity Summaries 2026》铁矿石（可用矿，2025 估计值）；2026F、2027F 为估算【估】
  进出口：澳大利亚工业科学资源部《Resources and Energy Quarterly》2026 年 9 月表 3.2（干吨），2026、2027 为预测
  消费：进口 + 本国产量 − 出口（中国按粗钢产量 2025 年 9.61 亿吨、2026 年 9.33 亿吨同步下调）【估】
注意：USGS 产量是可用矿（大多为湿吨），REQ 贸易量是干吨，两者口径略有差异，「本国使用」里含这部分差额。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import balance

NS, NAME = "FE", "铁矿石"
PERIODS = ["2025", "2026F", "2027F"]
SOURCE = "USGS MCS 2026、澳大利亚 REQ 2026-09"
URL = "https://www.industry.gov.au/publications/resources-and-energy-quarterly-september-2026"
NO_END = True
PROD_NOTE = "USGS MCS 2026（2025 估计值）；2026F、2027F 为估算"
DOM_NOTE = "估算 = 进口 + 本国产量 − 出口"
STOCK_NOTE = ""

WORLD = {"产量": [2600, 2650, 2705], "出口": [1744, 1766, 1792], "国内总消费": [2600, 2615, 2640]}
# 产区：节点 → (名称, 产量, 出口)，百万吨
PRODUCERS = {
    "AUP": ("澳大利亚",   [980, 995, 1005],  [923, 937, 946]),
    "BRP": ("巴西",       [420, 433, 445],   [413, 426, 437]),
    "CNP": ("中国",       [290, 285, 280],   [0, 0, 0]),
    "INP": ("印度",       [310, 322, 335],   [24, 20, 18]),
    "CAP": ("加拿大",     [69, 70, 71],      [62, 63, 64]),
    "ZAP": ("南非",       [66, 66, 65],      [61, 61, 60]),
    "AFP": ("西非",       [36, 56, 86],      [34, 54, 84]),   # 几内亚西芒杜、毛里塔尼亚、塞拉利昂、利比里亚
}
HOME = {"CNP": "CN", "INP": "IN"}
OTHER_LOCAL = {"EU": [15, 15, 15]}   # 瑞典 LKAB 供欧盟本地钢厂的部分【估】
# 消费地：节点 → (进口, 饲用（0）, 消费, 库存)，百万吨
Z = [0, 0, 0]
N = [None, None, None]
CONSUMERS = {
    "CN":  ([1260, 1247, 1246], Z, [1550, 1532, 1526], N),
    "IN":  ([10, 16, 26],       Z, [296, 318, 343],    N),
    "JP":  ([96, 92, 90],       Z, [96, 92, 90],       N),
    "EU":  ([100, 102, 108],    Z, [115, 117, 123],    N),
    "KR":  ([69, 65, 64],       Z, [69, 65, 64],       N),
    "OAS": ([68, 73, 76],       Z, [68, 73, 76],       N),
}
OTP_NOTE = "推算 = 世界产量 − 上列各国（俄罗斯、乌克兰、伊朗、瑞典、哈萨克斯坦、美国、智利、秘鲁、土耳其、墨西哥等）"
ROW_NOTE = "推算 = 世界消费 − 上列各地（俄罗斯、乌克兰、伊朗、巴西、美国、中东、土耳其等，多为本国矿自给）"

if __name__ == "__main__":
    balance.main(globals())
