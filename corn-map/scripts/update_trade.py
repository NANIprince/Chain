#!/usr/bin/env python3
"""
玉米进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载玉米（HS 1005，含种用）年度分国别进出口量，汇总成图谱节点之间的流向，写入 data/trade.js。

用法（在 corn-map 文件夹里打开终端）：
    python scripts/update_trade.py                    # 下载最近两年
    python scripts/update_trade.py --key 你的密钥     # 有免费密钥时用，额度更大、更稳定

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py
from chainkit.trade import EU27

NAME, NS = "玉米", "CORN"
CMDS = "1005"
CMDS_NOTE = "税号：1005 玉米；单位：万吨（净重）。页面按 meta.js 的 tradeYearMap 把日历年对应到市场年度。"

# 出口国（合作伙伴）编码 → 图谱产区节点；不在表里的归入「其他产区」OTP
PRODUCER = {842: "USP", 76: "BRP", 32: "ARP", 804: "UAP", 156: "CNP"}
OTHER_PRODUCERS = {710: "南非", 643: "俄罗斯", 600: "巴拉圭", 642: "罗马尼亚", 348: "匈牙利", 251: "法国", 124: "加拿大", 699: "印度", 598: "巴布亚新几内亚"}
HOME = {"USP": "US", "BRP": "BR", "ARP": "AR", "CNP": "CN"}

# 进口国（报告国）编码 → 图谱消费地节点
SEA = [704, 360, 458, 608, 764]
IMPORTER = {156: "CN", 484: "MX", 392: "JP", 410: "KR", 818: "EG", 842: "US", 76: "BR", 32: "AR"}
IMPORTER.update({c: "SEA" for c in SEA})
IMPORTER.update({c: "EU" for c in EU27})
# 报告国分组：每组 × 伙伴数（15）要 < 500 行
IMPORT_GROUPS = [[156, 484, 392, 410, 818, 842, 76, 32] + SEA, EU27]
EXPORTERS = list(PRODUCER) + [710, 643, 600]
EXPORT_GROUP_SIZE = 4

if __name__ == "__main__":
    trade.main(globals())
