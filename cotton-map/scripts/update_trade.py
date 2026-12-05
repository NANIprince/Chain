#!/usr/bin/env python3
"""
棉花进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载原棉（HS 5201，未梳）年度分国别进出口量，汇总成图谱节点之间的流向，写入 data/trade.js。

用法（在 cotton-map 文件夹里打开终端）：
    python scripts/update_trade.py
    python scripts/update_trade.py --key 你的密钥

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py

NAME, NS = "棉花", "COTTON"
CMDS = "5201"
CMDS_NOTE = "税号：5201 未梳的棉花；单位：万吨（净重）。页面按 meta.js 的 tradeYearMap 把日历年对应到市场年度。"

# 出口国（合作伙伴）编码 → 图谱产区节点；不在表里的归入「其他产区」OTP
PRODUCER = {156: "CNP", 699: "INP", 76: "BRP", 842: "USP", 586: "PKP", 36: "AUP", 792: "TRP",
            860: "CAP", 795: "CAP", 762: "CAP", 398: "CAP",            # 中亚：乌兹别克斯坦、土库曼斯坦、塔吉克斯坦、哈萨克斯坦
            204: "AFP", 466: "AFP", 854: "AFP", 384: "AFP", 120: "AFP", 148: "AFP", 768: "AFP", 686: "AFP"}   # 西非法郎区
OTHER_PRODUCERS = {32: "阿根廷", 300: "希腊", 818: "埃及", 484: "墨西哥", 104: "缅甸", 894: "赞比亚", 508: "莫桑比克", 800: "乌干达"}
HOME = {"CNP": "CN", "INP": "IN", "BRP": "BR", "USP": "US", "PKP": "PK", "TRP": "TR"}

# 进口国（报告国）编码 → 图谱消费地节点
IMPORTER = {156: "CN", 699: "IN", 586: "PK", 50: "BD", 704: "VN", 792: "TR", 360: "ID", 76: "BR", 842: "US"}
# 伙伴数约 28，每组报告国 × 28 要 < 500 行
IMPORT_GROUPS = [[156, 699, 586, 50, 704, 792, 360, 76, 842]]
EXPORTERS = [842, 76, 36, 699, 204, 466, 854, 384, 860, 792, 300]
EXPORT_GROUP_SIZE = 4

if __name__ == "__main__":
    trade.main(globals())
