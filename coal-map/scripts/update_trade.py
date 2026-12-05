#!/usr/bin/env python3
"""
动力煤进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载煤（HS 2701）年度分国别进出口量，汇总成图谱节点之间的流向，写入 data/trade.js。
      HS 2701 不区分动力煤和炼焦煤，页面只用它算「出口国 → 进口国」的比例，总量仍按平衡表的动力煤出口。
      澳大利亚、美国、加拿大、俄罗斯出口里炼焦煤占比高，比例会有偏差。

用法（在 coal-map 文件夹里打开终端）：
    python scripts/update_trade.py
    python scripts/update_trade.py --key 你的密钥

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py
from chainkit.trade import EU27

NAME, NS = "动力煤", "COAL"
CMDS = "2701"
CMDS_NOTE = "税号：2701 煤（不区分动力煤和炼焦煤）；单位：万吨（净重）。只用来算去向比例。"

PRODUCER = {156: "CNP", 699: "INP", 360: "IDP", 842: "USP", 643: "RUP", 36: "AUP", 710: "ZAP", 170: "COP"}
OTHER_PRODUCERS = {496: "蒙古", 398: "哈萨克斯坦", 124: "加拿大", 508: "莫桑比克", 704: "越南", 862: "委内瑞拉", 616: "波兰"}
HOME = {"CNP": "CN", "INP": "IN", "USP": "US", "IDP": "SEA"}

IMPORTER = {156: "CN", 699: "IN", 842: "US", 392: "JP", 410: "KR", 704: "SEA", 608: "SEA", 458: "SEA", 764: "SEA", 490: "SEA", 50: "SEA", 586: "SEA"}
IMPORTER.update({c: "EU" for c in EU27})
IMPORT_GROUPS = [[156, 699, 392, 410], [704, 608, 458, 764, 490, 50, 586], EU27[:14], EU27[14:]]
EXPORTERS = [360, 36, 643, 710, 170, 842]
EXPORT_GROUP_SIZE = 3

if __name__ == "__main__":
    trade.main(globals())
