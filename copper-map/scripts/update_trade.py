#!/usr/bin/env python3
"""
铜进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载铜精矿（HS 2603）、粗铜/阳极铜（HS 7402）、精炼铜（HS 7403）的年度分国别进出口，
      按贸易金额 ÷ LME 年均价折算成含铜量（各国报告的精矿重量口径不一），汇总成图谱节点之间的流向，写入 data/trade.js。

用法（在 copper-map 文件夹里打开终端）：
    python scripts/update_trade.py                 # 默认下载最近两个完整年度
    python scripts/update_trade.py --years 2024 2025
    python scripts/update_trade.py --key 你的密钥

只用 Python 自带库。下载、汇总、写文件的逻辑在共用引擎 shared/py/chainkit/trade.py，这里只放本品种的设置。免费密钥：在 https://comtradedeveloper.un.org 注册，订阅「comtrade - v1」免费套餐。
注意：按金额折算含铜量是近似（精矿计价扣加工费，还含金银价值）。废铜（HS 7404）未计入。
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import trade   # 共用引擎：shared/py/chainkit/trade.py
from chainkit.trade import EU27

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NAME, NS = "铜", "CU"
CMDS_NOTE = "税号：2603 铜精矿、7402 粗铜、7403 精炼铜；单位：万吨含铜量（贸易金额 ÷ LME 年均价折算）。"
CMDS = "2603,7402,7403"
# 含铜量按贸易金额折算：各国报告的精矿重量口径不一（有的报毛重，有的报金属量，如智利），
# 金额更可比。含铜量 ≈ 金额 ÷（当年 LME 均价 × 计价系数）；精矿扣加工费、计价比例约 90%，粗铜约 97%，精炼铜 100%。
PAYABLE = {"2603": 0.90, "7402": 0.97, "7403": 1.0}
LME_AVG = {2022: 8797, 2023: 8523, 2024: 9267, 2025: 9971, 2026: 13475}   # 美元/吨，可被 data/prices.js 里的数据覆盖


def lme_avg_from_prices():
    """从 data/prices.js 计算各年 LME 均价（第 2 列）。"""
    out = {}
    try:
        with open(os.path.join(ROOT, "data", "prices.js"), encoding="utf-8") as f:
            for line in f:
                if line.startswith('  ["'):
                    r = json.loads(line.strip().rstrip(","))
                    if r[1]:
                        out.setdefault(int(r[0][:4]), []).append(r[1])
    except (OSError, ValueError):
        pass
    return {y: sum(v) / len(v) for y, v in out.items() if len(v) > 100}


LME_AVG.update(lme_avg_from_prices())


def QTY(r, kg):
    """按金额折算含铜量；没有金额时退回按重量（精矿按 25%）。"""
    cmd, val, y = str(r.get("cmdCode")), r.get("primaryValue"), int(str(r.get("period"))[:4])
    price = LME_AVG.get(y) or LME_AVG.get(y - 1)
    if val and price:
        return float(val) / (price * PAYABLE.get(cmd, 1.0)) * 1000
    return kg * {"2603": 0.25, "7402": 0.98}.get(cmd, 1.0)


# 出口国（合作伙伴）编码 → 图谱矿山节点；不在表里的归入「其他矿山」OTP
PRODUCER = {152: "CL", 604: "PE", 180: "CD", 156: "CNP", 842: "USP", 643: "RUP", 360: "IDP", 894: "ZMP", 36: "AUP"}
OTHER_PRODUCERS = {484: "墨西哥", 398: "哈萨克斯坦", 124: "加拿大", 496: "蒙古", 616: "波兰", 364: "伊朗", 591: "巴拿马"}
HOME = {"CNP": "CN", "USP": "US"}

# 进口国（报告国）编码 → 图谱消费地节点
IMPORTER = {156: "CN", 842: "US", 392: "JP", 410: "KR", 699: "IN"}
IMPORTER.update({c: "EU" for c in EU27})
# 报告国分组：每组 × 伙伴数 × 税号数 要 < 500 行
IMPORT_GROUPS = [[156, 842, 392, 410, 699], EU27[:9], EU27[9:18], EU27[18:]]
EXPORTERS = list(PRODUCER) + list(OTHER_PRODUCERS)
EXPORT_GROUP_SIZE = 4   # 出口报告国每组几个

if __name__ == "__main__":
    trade.main(globals())
