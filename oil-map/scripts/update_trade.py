#!/usr/bin/env python3
"""
原油进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载原油（HS 2709）的年度分国别进出口重量，
      折算成 万桶/日（1 吨 ≈ 7.33 桶），汇总成图谱节点之间的流向，写入 data/trade.js。
      页面用的是「比例」：出口量用平衡表，去向按出口国报告的分目的地比例；
      出口国不向 Comtrade 报告的（俄罗斯、伊朗等），改用各进口国报告的「从该国进口」比例。

用法（在 oil-map 文件夹里打开终端）：
    python scripts/update_trade.py                 # 默认下载最近两个完整年度
    python scripts/update_trade.py --years 2024 2025
    python scripts/update_trade.py --key 你的密钥

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。免费密钥：在 https://comtradedeveloper.un.org 注册，订阅「comtrade - v1」免费套餐。
注意：只统计原油，不含成品油和天然气凝析液（NGL）；1 吨按 7.33 桶折算（各油种密度不同）。
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py
from chainkit.trade import EU27

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NAME, NS = "原油", "OIL"
CMDS_NOTE = "税号：2709 原油；单位：万桶/日（净重 × 7.33 桶/吨 ÷ 365）。"
CMDS = "2709"
BBL_PER_T = 7.33
# 千克 → 万桶/日
KG_TO_UNIT = BBL_PER_T / 1000 / 365 / 1e4
UNIT_LABEL = "万桶/日"
FILL_TOTAL_FROM_VALUE = True   # 中国 2025 年合计行只有金额：按平均单价折算，否则经马来西亚等转口的进口会被漏掉


# 出口国（合作伙伴）编码 → 图谱产区节点；不在表里的归入「其他产区」OTP
PRODUCER = {842: "USP", 682: "SAP", 643: "RUP", 124: "CAP", 368: "IQP", 156: "CNP", 784: "AEP", 364: "IRP", 76: "BRP", 414: "KWP", 398: "KZP", 579: "NOP", 328: "GYP", 634: "QAP"}
OTHER_PRODUCERS = {484: "墨西哥", 566: "尼日利亚", 24: "安哥拉", 434: "利比亚", 12: "阿尔及利亚", 512: "阿曼", 32: "阿根廷", 170: "哥伦比亚", 826: "英国", 862: "委内瑞拉"}
HOME = {"CNP": "CN", "USP": "US"}   # 挪威属于「欧洲」，但挪威对欧盟、英国的出口是真实的跨境原油贸易，要计入

# 进口国（报告国）编码 → 图谱消费地节点（欧洲 = 欧盟 27 国 + 英国）
IMPORTER = {156: "CN", 842: "US", 392: "JP", 410: "KR", 699: "IN", 826: "EUR"}
IMPORTER.update({c: "EUR" for c in EU27})
# 报告国分组：每组 × 伙伴数 × 税号数 要 < 500 行
IMPORT_GROUPS = [[156, 842, 392, 410, 699, 826], EU27[:9], EU27[9:18], EU27[18:]]
EXPORTERS = [c for c in PRODUCER if c not in (156,)] + list(OTHER_PRODUCERS)
EXPORT_GROUP_SIZE = 6   # 出口报告国每组几个

if __name__ == "__main__":
    trade.main(globals())
