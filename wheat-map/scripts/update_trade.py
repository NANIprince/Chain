#!/usr/bin/env python3
"""
小麦进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载小麦和混合麦（HS 1001，含硬粒小麦）年度分国别进出口量，汇总成图谱节点之间的流向，写入 data/trade.js。

用法（在 wheat-map 文件夹里打开终端）：
    python scripts/update_trade.py
    python scripts/update_trade.py --key 你的密钥

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。
注意：俄罗斯 2022 年起不向 Comtrade 报告分目的地出口，页面改用各进口国报告的「从俄罗斯进口」比例。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py
from chainkit.trade import EU27

NAME, NS = "小麦", "WHEAT"
CMDS = "1001"
CMDS_NOTE = "税号：1001 小麦及混合麦；单位：万吨（净重）。页面按 meta.js 的 tradeYearMap 把日历年对应到市场年度。"

# 出口国（合作伙伴）编码 → 图谱产区节点；欧盟各成员国都算「欧盟」产区，欧盟内部贸易在下面 HOME 里排除
PRODUCER = {643: "RUP", 124: "CAP", 36: "AUP", 842: "USP", 32: "ARP", 804: "UAP", 398: "KZP", 156: "CNP", 699: "INP"}
PRODUCER.update({c: "EUP" for c in EU27})
OTHER_PRODUCERS = {826: "英国", 792: "土耳其", 586: "巴基斯坦", 860: "乌兹别克斯坦"}
HOME = {"EUP": "EU", "RUP": "RU", "USP": "US", "CNP": "CN", "INP": "IN"}

# 进口国（报告国）编码 → 图谱消费地节点
NAF = [818, 12, 504, 788, 434]
MEA = [364, 368, 682, 887, 400, 422, 376, 784, 414, 512]
SEA = [360, 608, 704, 764, 458]
IMPORTER = {156: "CN", 699: "IN", 643: "RU", 842: "US"}
IMPORTER.update({c: "NAF" for c in NAF})
IMPORTER.update({c: "MEA" for c in MEA})
IMPORTER.update({c: "SEA" for c in SEA})
IMPORTER.update({c: "EU" for c in EU27})
# 报告国分组：伙伴数约 41（含欧盟 27 国）；每组报告国 × 41 要 < 500 行
IMPORT_GROUPS = [[156, 699, 643, 842] + NAF[:3], NAF[3:] + SEA, MEA[:5], MEA[5:], EU27[:9], EU27[9:18], EU27[18:]]
EXPORTERS = [643, 124, 36, 842, 32, 804, 398, 251, 276, 642, 616, 100]
EXPORT_GROUP_SIZE = 3

if __name__ == "__main__":
    trade.main(globals())
