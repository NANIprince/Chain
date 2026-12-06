#!/usr/bin/env python3
"""
天然橡胶进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载天然橡胶（HS 4001）、混合胶（HS 400280）、复合胶（HS 400591）的
      年度分国别进出口量，汇总成图谱节点之间的流向，写入 data/trade.js。页面刷新后即可看到「贸易数据」口径。

用法（在 rubber-map 文件夹里打开终端）：
    python scripts/update_trade.py                 # 默认下载最近两个完整年度
    python scripts/update_trade.py --years 2024 2025
    python scripts/update_trade.py --key 你的密钥     # 有免费密钥时用，额度更大、更稳定

只用 Python 自带库（共用引擎 shared/py/chainkit/trade.py），不需要 pip 安装任何东西。需要 Python 3.8 以上。
免费密钥：在 https://comtradedeveloper.un.org 注册，订阅「comtrade - v1」免费套餐即可（每天 500 次请求）。
不填密钥时使用公开预览接口（每次最多 500 行），本脚本的请求已按这个限制拆分好。
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py
from chainkit.trade import EU27

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NAME, NS = "天然橡胶", "RUBBER"
CMDS_NOTE = "税号：4001 天然橡胶、400280 混合胶、400591 复合胶；单位：万吨（净重）。"
CMDS = "4001,400280,400591"   # 天然橡胶、天然胶与合成胶混合物（混合胶）、复合胶

# 出口国（合作伙伴）编码 → 图谱产区节点；不在表里的归入「其他产区」OTP
PRODUCER = {764: "TH", 360: "ID", 704: "VN", 384: "CI", 458: "MY", 156: "CNP", 699: "INP"}
OTHER_PRODUCERS = {116: "柬埔寨", 104: "缅甸", 418: "老挝", 608: "菲律宾", 144: "斯里兰卡", 430: "利比里亚",
                   288: "加纳", 566: "尼日利亚", 120: "喀麦隆", 320: "危地马拉", 76: "巴西", 702: "新加坡"}
HOME = {"CNP": "CN"}   # 中国「进口自中国」（复进口）不计

# 进口国（报告国）编码 → 图谱消费地节点
IMPORTER = {156: "CN", 699: "IN", 842: "US", 392: "JP", 764: "SEA", 458: "SEA", 704: "SEA", 360: "SEA", 116: "SEA"}
IMPORTER.update({c: "EU" for c in EU27})
# 报告国分组：每组 × 伙伴数 × 3 个税号要 < 500 行
IMPORT_GROUPS = [[156, 699, 842, 392], [764, 458, 704, 360, 116], EU27[:9], EU27[9:18], EU27[18:]]
EXPORTERS = list(PRODUCER) + [116, 104, 418]

EXPORT_DETAIL = False   # 橡胶页面用产量 − 出口的口径，只需要出口总量

if __name__ == "__main__":
    trade.main(globals())
