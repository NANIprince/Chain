#!/usr/bin/env python3
"""
牛肉进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载鲜冷牛肉（HS 0201）和冻牛肉（HS 0202）年度分国别进出口量，汇总成图谱节点之间的流向，写入 data/trade.js。
      页面只用它算「出口国 → 进口国」的比例，总量仍按平衡表（胴体重）；Comtrade 是产品重量（去骨肉约为胴体重的 70%）。

用法（在 beef-map 文件夹里打开终端）：
    python scripts/update_trade.py
    python scripts/update_trade.py --key 你的密钥

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py
from chainkit.trade import EU27

NAME, NS = "牛肉", "BEEF"
CMDS = "0201,0202"
CMDS_NOTE = "税号：0201 鲜冷牛肉、0202 冻牛肉；单位：万吨（产品净重，未折胴体重）。只用来算去向比例。"

PRODUCER = {76: "BRP", 842: "USP", 156: "CNP", 699: "INP", 32: "ARP", 36: "AUP", 484: "MXP", 124: "CAP", 554: "NZP", 858: "UYP", 600: "PYP"}
PRODUCER.update({c: "EUP" for c in EU27})
OTHER_PRODUCERS = {826: "英国", 710: "南非", 170: "哥伦比亚", 72: "博茨瓦纳", 398: "哈萨克斯坦", 112: "白俄罗斯", 586: "巴基斯坦", 643: "俄罗斯"}
HOME = {"BRP": "BR", "USP": "US", "CNP": "CN", "EUP": "EU", "INP": "IN", "ARP": "AR", "MXP": "MX", "CAP": "CA"}

IMPORTER = {156: "CN", 842: "US", 76: "BR", 484: "MX", 643: "RU", 392: "JP", 410: "KR", 124: "CA"}
IMPORTER.update({c: "EU" for c in EU27})
IMPORT_GROUPS = [[156, 842, 392, 410], [484, 643, 124, 76], EU27[:14], EU27[14:]]
EXPORTERS = [76, 36, 699, 32, 554, 124, 858, 600, 484]
EXPORT_GROUP_SIZE = 3

if __name__ == "__main__":
    trade.main(globals())
