#!/usr/bin/env python3
"""
大豆进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载大豆（HS 1201）年度分国别进出口量，汇总成图谱节点之间的流向，
      写入 data/trade.js。页面刷新后即可看到「贸易数据」口径。

用法（在 soy-map 文件夹里打开终端）：
    python scripts/update_trade.py                 # 默认下载最近两个完整年度
    python scripts/update_trade.py --years 2024 2025
    python scripts/update_trade.py --key 你的密钥     # 有免费密钥时用，额度更大、更稳定

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。免费密钥：在 https://comtradedeveloper.un.org 注册，订阅「comtrade - v1」免费套餐。
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py
from chainkit.trade import EU27

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NAME, NS = "大豆", "SOY"
CMDS_NOTE = "税号：1201 大豆；单位：万吨（净重）。页面按 meta.js 的 tradeYearMap 把日历年对应到市场年度。"
CMDS = "1201"   # 大豆（不论是否破碎）

# 出口国（合作伙伴）编码 → 图谱产区节点；不在表里的归入「其他产区」OTP
PRODUCER = {76: "BRP", 842: "USP", 32: "ARP", 600: "PYP", 156: "CNP"}
OTHER_PRODUCERS = {124: "加拿大", 858: "乌拉圭", 804: "乌克兰", 643: "俄罗斯", 68: "玻利维亚", 699: "印度"}
HOME = {"BRP": "BR", "USP": "US", "ARP": "AR", "CNP": "CN"}

# 进口国（报告国）编码 → 图谱消费地节点
IMPORTER = {156: "CN", 484: "MX", 842: "US", 76: "BR", 32: "AR", 360: "SEA", 764: "SEA", 704: "SEA", 458: "SEA", 608: "SEA"}
IMPORTER.update({c: "EU" for c in EU27})
# 报告国分组：每组 × 伙伴数 × 税号数 要 < 500 行
IMPORT_GROUPS = [[156, 484, 842, 76, 32], [360, 764, 704, 458, 608], EU27]
EXPORTERS = list(PRODUCER) + list(OTHER_PRODUCERS)

if __name__ == "__main__":
    trade.main(globals())
