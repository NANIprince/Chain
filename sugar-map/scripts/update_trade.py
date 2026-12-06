#!/usr/bin/env python3
"""
白糖进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载蔗糖和甜菜糖（HS 1701，原糖和白糖）年度分国别进出口量，汇总成图谱节点之间的流向，写入 data/trade.js。

用法（在 sugar-map 文件夹里打开终端）：
    python scripts/update_trade.py
    python scripts/update_trade.py --key 你的密钥

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py

NAME, NS = "白糖", "SUGAR"
CMDS = "1701"
CMDS_NOTE = "税号：1701 固体甘蔗糖、甜菜糖（原糖和白糖实物重量，没有折原糖值）；单位：万吨（净重）。页面按 meta.js 的 tradeYearMap 把日历年对应到市场年度。"

# 出口国（合作伙伴）编码 → 图谱产区节点；不在表里的归入「其他产区」OTP
PRODUCER = {76: "BRP", 699: "INP", 764: "THP", 842: "USP", 156: "CNP", 586: "PKP", 643: "RUP", 484: "MXP", 36: "AUP", 320: "GTP",
            97: "EUP", 251: "EUP", 276: "EUP", 616: "EUP", 56: "EUP", 528: "EUP", 40: "EUP", 203: "EUP", 380: "EUP", 724: "EUP"}
OTHER_PRODUCERS = {784: "阿联酋（转口精炼）", 710: "南非", 818: "埃及", 170: "哥伦比亚", 222: "萨尔瓦多", 192: "古巴", 608: "菲律宾", 32: "阿根廷", 112: "白俄罗斯"}
HOME = {"BRP": "BR", "INP": "IN", "THP": "TH", "USP": "US", "CNP": "CN", "PKP": "PK", "RUP": "RU", "MXP": "MX", "EUP": "EU"}

# 进口国（报告国）编码 → 图谱消费地节点
IMPORTER = {156: "CN", 360: "ID", 842: "US", 699: "IN", 586: "PK", 643: "RU", 484: "MX", 764: "TH", 76: "BR",
            97: "EU", 251: "EU", 276: "EU", 616: "EU", 56: "EU", 528: "EU", 40: "EU", 203: "EU", 380: "EU", 724: "EU"}
IMPORT_GROUPS = [[156, 360, 842, 699, 586, 643, 484, 764, 76], [251, 276, 616, 56, 528, 380, 724]]
EXPORTERS = [76, 699, 764, 36, 320, 484, 251, 276, 784, 710]
EXPORT_GROUP_SIZE = 4

if __name__ == "__main__":
    trade.main(globals())
