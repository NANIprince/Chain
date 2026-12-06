#!/usr/bin/env python3
"""
铁矿石进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载铁矿砂及其精矿（HS 2601，含球团）年度分国别进出口量，汇总成图谱节点之间的流向，写入 data/trade.js。

用法（在 ironore-map 文件夹里打开终端）：
    python scripts/update_trade.py
    python scripts/update_trade.py --key 你的密钥

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py
from chainkit.trade import EU27

NAME, NS = "铁矿石", "FE"
CMDS = "2601"
CMDS_NOTE = "税号：2601 铁矿砂及其精矿（含焙烧黄铁矿、球团）；单位：万吨（净重）。"

# 出口国（合作伙伴）编码 → 图谱产区节点；不在表里的归入「其他产区」OTP
PRODUCER = {36: "AUP", 76: "BRP", 156: "CNP", 699: "INP", 124: "CAP", 710: "ZAP", 324: "AFP", 478: "AFP", 694: "AFP", 430: "AFP"}
OTHER_PRODUCERS = {804: "乌克兰", 752: "瑞典", 643: "俄罗斯", 152: "智利", 604: "秘鲁", 364: "伊朗", 398: "哈萨克斯坦", 842: "美国", 484: "墨西哥", 792: "土耳其"}
HOME = {"CNP": "CN", "INP": "IN"}

# 进口国（报告国）编码 → 图谱消费地节点
IMPORTER = {156: "CN", 699: "IN", 392: "JP", 410: "KR", 704: "OAS", 360: "OAS", 458: "OAS", 490: "OAS", 608: "OAS"}
IMPORTER.update({c: "EU" for c in EU27})
IMPORT_GROUPS = [[156, 699, 392, 410], [704, 360, 458, 490, 608], EU27[:14], EU27[14:]]
EXPORTERS = [36, 76, 124, 710, 699, 324, 478, 804, 752]
EXPORT_GROUP_SIZE = 3

if __name__ == "__main__":
    trade.main(globals())
