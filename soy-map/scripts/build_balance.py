#!/usr/bin/env python3
"""
大豆供需表 → 图谱数据生成脚本

作用：把美国农业部 WASDE 世界大豆供需表（下面 WASDE 表格里的数字）换算成图谱用的
      data/metrics.js（产量、需求、库存）和 data/flows.js（模型估算的流向）。
      每月 WASDE 发布后（一般是 10 号前后），把新数字抄到下面的表格里，运行一次即可：

    python scripts/build_balance.py

只用 Python 自带库。单位：WASDE 是百万吨，图谱用万吨（× 100）。
流向口径（模型估算）：
  产区 → 出口原豆 = 该国出口量；产区 → 本国使用 = 产量 − 出口（含库存变化）
  出口原豆 → 各进口地 = 各地进口量，剩余记入「其他地区」
  本国使用 → 本国（欧盟、东南亚、墨西哥本地产量记入本地；巴拉圭和其余产区记入「其他地区」）
  压榨/消费地 → 终端：压榨量 × 80% 记为豆粕（饲料），× 20% 记为豆油，豆油再按生物燃料占比分成食用油和生物燃料；
                     国内总消费 − 压榨量 记为食用、种用及其他。都按大豆折算（万吨大豆当量）。
"""
import datetime, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

PERIODS = ["2024/25", "2025/26", "2026/27F"]
SOURCE = "USDA WASDE 2026-11（WASDE-677）世界大豆供需表"
URL = "https://esmis.nal.usda.gov/sites/default/release-files/796142/wasde1126.pdf"

# 世界合计：产量、进口、压榨、国内总消费、出口、期末库存（百万吨），三期依次
WORLD = {"产量": [428.23, 429.26, 442.50], "压榨": [359.23, 376.33, 386.24], "国内总消费": [412.13, 433.05, 442.80], "出口": [184.33, 186.63, 192.55]}

# 产区：节点 → (名称, 产量, 出口)；「其他产区」= 世界 − 列出各国
PRODUCERS = {
    "BRP": ("巴西",     [172.50, 180.50, 186.00], [103.14, 114.46, 118.00]),
    "USP": ("美国",     [119.05, 115.97, 124.48], [51.50, 41.24, 46.81]),
    "ARP": ("阿根廷",   [51.11, 49.26, 50.00],    [7.87, 8.95, 6.75]),
    "PYP": ("巴拉圭",   [10.20, 12.10, 11.10],    [6.41, 8.20, 7.35]),
    "CNP": ("中国",     [20.65, 20.90, 21.00],    [0.07, 0.13, 0.10]),
}
# 产区「本国使用」流向哪个消费地节点
HOME = {"BRP": "BR", "USP": "US", "ARP": "AR", "PYP": "ROW", "CNP": "CN", "OTP": "ROW"}
# 「其他产区」里，产在欧盟、东南亚、墨西哥本地的大豆（WASDE 产量），本国使用流向对应消费地，其余记入其他地区
OTHER_LOCAL = {"EU": [2.91, 2.85, 2.70], "SEA": [0.45, 0.41, 0.38], "MX": [0.28, 0.30, 0.30]}

# 压榨/消费地：节点 → (进口, 压榨, 国内总消费, 期末库存)；「其他地区」= 世界 − 列出各地
CONSUMERS = {
    "CN":  ([108.00, 113.00, 115.00], [103.50, 109.00, 111.00], [127.40, 133.90, 136.00], [44.49, 44.36, 44.26]),
    "EU":  ([14.71, 14.00, 13.70],    [15.40, 15.00, 14.85],    [17.02, 16.57, 16.37],    [None, None, None]),
    "SEA": ([10.10, 11.33, 11.74],    [5.11, 5.95, 6.39],       [10.14, 11.56, 12.06],    [None, None, None]),
    "MX":  ([6.43, 6.89, 6.75],       [6.65, 6.95, 6.95],       [6.74, 7.05, 7.05],       [None, None, None]),
    "US":  ([0.81, 0.61, 0.68],       [66.55, 72.00, 75.66],    [68.84, 75.59, 78.76],    [8.84, 8.58, 8.17]),
    "BR":  ([0.73, 1.05, 1.00],       [58.16, 62.50, 65.00],    [62.16, 66.90, 69.60],    [37.69, 37.88, 37.28]),
    "AR":  ([6.32, 7.50, 6.50],       [43.24, 42.93, 43.50],    [48.94, 48.83, 49.65],    [24.67, 23.64, 23.74]),
}
# 豆油用于生物燃料的比例【估】：美国按 EIA/USDA 生物燃料用油、巴西按 B14-B15 掺混、阿根廷豆油大部分出口食用
BIO = {"US": [0.46, 0.51, 0.55], "BR": [0.50, 0.52, 0.55], "AR": [0.12, 0.12, 0.12], "EU": [0.25, 0.25, 0.25],
       "CN": [0.02, 0.02, 0.02], "SEA": [0.10, 0.10, 0.10], "MX": [0.0, 0.0, 0.0], "ROW": [0.10, 0.10, 0.10]}
MEAL, OIL = 0.80, 0.20   # 每吨大豆压榨出的豆粕、豆油（含损耗，按大豆当量）

W = lambda v: None if v is None else round(v * 100, 1)   # 百万吨 → 万吨


def main():
    k3 = range(3)
    prod = {p: v[1] for p, v in PRODUCERS.items()}
    exp = {p: v[2] for p, v in PRODUCERS.items()}
    prod["OTP"] = [WORLD["产量"][k] - sum(v[k] for v in prod.values()) for k in k3]
    exp["OTP"] = [WORLD["出口"][k] - sum(v[k] for v in exp.values()) for k in k3]
    imp = {c: v[0] for c, v in CONSUMERS.items()}
    crush = {c: v[1] for c, v in CONSUMERS.items()}
    dom = {c: v[2] for c, v in CONSUMERS.items()}
    inv = {c: v[3] for c, v in CONSUMERS.items()}
    imp["ROW"] = [WORLD["出口"][k] - sum(v[k] for v in imp.values()) for k in k3]   # 让出口=进口：剩余记入其他地区
    crush["ROW"] = [WORLD["压榨"][k] - sum(v[k] for v in crush.values()) for k in k3]
    dom["ROW"] = [WORLD["国内总消费"][k] - sum(v[k] for v in dom.values()) for k in k3]

    flows = []
    row = lambda a, b, vals, note="": flows.append([a, b] + [W(v) for v in vals] + ([note] if note else []))
    for p in prod:
        row(p, "EXP", exp[p])
        row(p, "HOM", [prod[p][k] - exp[p][k] for k in k3])
    for c in imp:
        row("EXP", c, imp[c])
    homes = {}
    for p, c in HOME.items():
        homes.setdefault(c, [0, 0, 0])
        for k in k3:
            homes[c][k] += prod[p][k] - exp[p][k]
    for c, vals in OTHER_LOCAL.items():
        homes[c] = vals
        for k in k3:
            homes["ROW"][k] -= vals[k]
    for c, vals in homes.items():
        row("HOM", c, vals)
    for c in dom:
        row(c, "FEED", [crush[c][k] * MEAL for k in k3])
        row(c, "FOIL", [crush[c][k] * OIL * (1 - BIO[c][k]) for k in k3])
        row(c, "BIO", [crush[c][k] * OIL * BIO[c][k] for k in k3])
        row(c, "FOOD", [max(0, dom[c][k] - crush[c][k]) for k in k3])

    today = datetime.date.today().isoformat()
    hdr = "  // 从      到       " + "  ".join(f"{p:>8}" for p in PERIODS)
    with open(os.path.join(DATA, "flows.js"), "w", encoding="utf-8") as f:
        f.write("// 流向表：一行 = 一条实物流（单位：万吨大豆当量）。列：从, 到, " + ", ".join(PERIODS) + "\n")
        f.write(f"// 由 scripts/build_balance.py 根据 {SOURCE} 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。\n")
        f.write("// 口径：产区产量/出口、各地进口/压榨/消费为 WASDE 真实数据；产区 → 进口地 的分配、豆油生物燃料占比为模型估算。\n")
        f.write("// 有 UN Comtrade 贸易数据（data/trade.js）的年度，页面默认用贸易数据画 产区 → 消费地。\n")
        f.write("SOY.flows = [\n" + hdr + "\n")
        for r in flows:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")

    names = {**{p: v[0] for p, v in PRODUCERS.items()}, "OTP": "其他产区"}
    m = []
    for p in prod:
        note = "WASDE" if p != "OTP" else "推算 = WASDE 世界产量 − 上列各国（含加拿大、印度、俄罗斯、乌克兰、玻利维亚、乌拉圭等）"
        m.append([p, "产量"] + [W(v) for v in prod[p]] + [note])
    for c in dom:
        note = "WASDE 国内总消费（压榨 + 食用/种用/损耗）" if c != "ROW" else "推算 = WASDE 世界国内总消费 − 上列各地"
        m.append([c, "需求"] + [W(v) for v in dom[c]] + [note])
    for c in inv:
        if any(v is not None for v in inv[c]):
            m.append([c, "库存"] + [W(v) for v in inv[c]] + ["WASDE 期末库存"])
    with open(os.path.join(DATA, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：万吨；开工率为 %）\n")
        f.write("// 列：节点id, 指标, " + ", ".join(PERIODS) + ", 来源/备注\n")
        f.write(f"// 由 scripts/build_balance.py 根据 {SOURCE} 生成（{today}）。年度为美国农业部的国际市场年度（各国口径不同，大致为当年 9/10 月至次年 8/9 月）。\n")
        f.write(f"// {URL}\n")
        f.write("SOY.metrics = [\n")
        for r in m:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")
    print(f"完成：data/flows.js（{len(flows)} 条）、data/metrics.js（{len(m)} 条）")
    for k, p in enumerate(PERIODS):
        print(f"  {p}：世界产量 {W(WORLD['产量'][k])} 万吨，其他产区 {W(prod['OTP'][k])}，其他地区进口 {W(imp['ROW'][k])}、消费 {W(dom['ROW'][k])}")


if __name__ == "__main__":
    main()
