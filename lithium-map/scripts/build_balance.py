#!/usr/bin/env python3
"""
锂供需表 → 图谱数据生成脚本

作用：把下面表格里的各国锂资源产量、锂盐冶炼去向和锂消费，换算成图谱用的 data/metrics.js 和 data/flows.js。
      有新数据时改表格，运行一次即可：

    python scripts/build_balance.py

只用 Python 自带库。单位：表格是千吨锂金属量（t Li ÷ 1000），图谱用万吨碳酸锂当量（LCE，1 吨锂 = 5.323 吨碳酸锂）。
链条：资源产区（矿山和盐湖）→ 出口 / 本国使用 → 锂盐消费地（正极材料、电池厂等）为止；电池和整车算下游。
      内部按「资源 → 锂盐厂 → 消费地」的比例推算，图上合并成出口和本国使用（锂精矿运到中国加工后再卖给中国以外客户的，算出口）。
数据来源：
  矿产量：USGS《Mineral Commodity Summaries 2026》锂（2024 实际、2025 估计）；
          2026F 世界合计按 S&P Global CERA「2027 年供应约 250 万吨 LCE、同比 +26.8%」倒推约 197 万吨 LCE（≈ 37 万吨锂），分国为估算【估】
  消费：USGS 2025 年全球锂消费 26.3 万吨锂（2024 年 22 万吨），电池占 88%；
        2026F 按 S&P Global「2026 年紧平衡或短缺」、储能电池出货 1-9 月同比 +84% 估算【估】
  冶炼去向、消费地结构：估算【估】（中国约占锂盐冶炼七成、正极材料八成）
"""
import datetime, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
PERIODS = ["2024", "2025", "2026F"]
K = range(3)
LCE = 5.323

# 资源产区：节点 → 产量（千吨锂）
MINE = {
    "AUP": [82.7, 92.0, 98.0],
    "CLP": [48.9, 56.0, 60.0],
    "CNP": [41.4, 62.0, 75.0],
    "ARP": [13.8, 23.0, 35.0],
    "ZWP": [20.0, 28.0, 38.0],
    "BRP": [10.2, 12.0, 15.0],
    "AFP": [0.77, 9.4, 18.0],     # 马里（USGS）+ 尼日利亚、纳米比亚【估】
    "CAP": [4.82, 5.6, 7.0],
}
WORLD_MINE = [223.0, 290.0, 370.0]
MINE_NOTE = {
    "AUP": "USGS MCS 2026；西澳锂辉石精矿，几乎全部运到中国加工",
    "CLP": "USGS MCS 2026；阿塔卡马盐湖（SQM、雅保），在本国加工成碳酸锂",
    "CNP": "USGS MCS 2026；江西锂云母、青海和西藏盐湖、四川锂辉石；宁德时代枧下窝矿 2025 年 8 月停产",
    "ARP": "USGS MCS 2026（2024 年数字原文疑有排版错误，按世界合计校正）；盐湖项目快速扩产",
    "ZWP": "USGS MCS 2026；中资锂辉石矿为主，2027 年起禁止出口精矿、要求本地加工成硫酸锂",
    "BRP": "USGS MCS 2026",
    "AFP": "马里为 USGS MCS 2026（赣锋 Goulamina 投产），尼日利亚、纳米比亚为估算",
    "CAP": "USGS MCS 2026",
}
# 资源 → 锂盐厂比例【估】
TO_REF = {
    "AUP": {"CNR": 0.95, "AUR": 0.03, "OTR": 0.02},
    "CLP": {"CLR": 1.0},
    "CNP": {"CNR": 1.0},
    "ARP": {"ARR": 0.85, "CNR": 0.15},
    "ZWP": {"CNR": 1.0},
    "BRP": {"CNR": 0.90, "OTR": 0.10},
    "AFP": {"CNR": 1.0},
    "CAP": {"CNR": 0.60, "OTR": 0.40},
    "OTP": {"CNR": 0.50, "OTR": 0.50},
}
# 锂盐厂 → 消费地比例【估】
TO_USE = {
    "CNR": {"CN": 0.90, "KR": 0.03, "JP": 0.02, "ROW": 0.05},
    "CLR": {"CN": 0.52, "KR": 0.20, "JP": 0.10, "US": 0.05, "EU": 0.05, "ROW": 0.08},
    "ARR": {"CN": 0.35, "KR": 0.20, "JP": 0.15, "US": 0.12, "EU": 0.08, "ROW": 0.10},
    "AUR": {"KR": 0.40, "JP": 0.30, "US": 0.20, "ROW": 0.10},
    "OTR": {"KR": 0.25, "JP": 0.15, "US": 0.30, "EU": 0.30},
}
# 资源产区 → 本国消费地（到这里的算「本国使用」，其余算「出口」）
HOME = {"CNP": "CN", "OTP": "ROW"}
# 锂消费（千吨锂）；「其他地区」= 世界 − 列出各地
WORLD_USE = [220.0, 263.0, 372.0]
USE = {
    "CN": [165.0, 199.0, 287.0],
    "KR": [19.0, 21.0, 27.0],
    "JP": [11.0, 12.0, 14.0],
    "US": [6.0, 7.5, 10.0],
    "EU": [6.0, 7.0, 9.0],
}
USE_NOTE = {
    "CN": "估算：正极材料（磷酸铁锂、三元）和电池产量占全球八成左右；2026 年储能电池出货 1-9 月 790 GWh、同比 +84%（GGII，经 S&P Global）",
    "KR": "估算：三元正极（氢氧化锂）",
    "JP": "估算：三元正极",
    "US": "估算：《通胀削减法案》带动本土正极和电池项目",
    "EU": "估算",
}

W = lambda v: round(v * LCE / 10, 1)   # 千吨锂 → 万吨 LCE


def main():
    mine = dict(MINE)
    mine["OTP"] = [max(0.0, WORLD_MINE[k] - sum(v[k] for v in MINE.values())) for k in K]
    use = dict(USE)
    use["ROW"] = [WORLD_USE[k] - sum(v[k] for v in USE.values()) for k in K]
    agg, ref = {}, {}
    for m, vals in mine.items():
        for r, f in TO_REF[m].items():
            for k in K:
                agg.setdefault((m, r), [0.0] * 3)[k] += vals[k] * f
                ref.setdefault(r, [0.0] * 3)[k] += vals[k] * f
    for r, vals in ref.items():
        for c, f in TO_USE[r].items():
            for k in K:
                agg.setdefault((r, c), [0.0] * 3)[k] += vals[k] * f
    # 合并成「资源产区 → 出口 / 本国使用 → 消费地」：资源经锂盐厂最终到各消费地的量，到本国消费地的算本国使用，其余算出口
    direct = {}
    for (m, r), v in agg.items():
        if m in mine:
            for c, f in TO_USE[r].items():
                for k in K:
                    direct.setdefault((m, c), [0.0] * 3)[k] += v[k] * f
    out = {}
    for (m, c), v in direct.items():
        mid = "HOM" if HOME.get(m) == c else "EXP"
        for a, b in ((m, mid), (mid, c)):
            out.setdefault((a, b), [0.0] * 3)
            out[(a, b)] = [x + y for x, y in zip(out[(a, b)], v)]
    agg = {(a, b): v for (a, b), v in out.items() if b in use or a in mine}
    flows = [[a, b, *[W(x) for x in v]] for (a, b), v in agg.items() if max(v) > 0]

    today = datetime.date.today().isoformat()
    with open(os.path.join(DATA, "flows.js"), "w", encoding="utf-8") as f:
        f.write("// 流向表：一行 = 一条实物流（单位：万吨碳酸锂当量 LCE）。列：从, 到, " + ", ".join(PERIODS) + "\n")
        f.write(f"// 由 scripts/build_balance.py 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。口径见脚本开头说明。\n")
        f.write("LI.flows = [\n")
        for r in flows:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")
    m = [[n, "产量", *[W(x) for x in v], MINE_NOTE.get(n, "推算 = 世界产量 − 上列各国（葡萄牙、美国、刚果（金）等）")] for n, v in mine.items()]
    m += [[c, "需求", *[W(x) for x in v], USE_NOTE.get(c, "推算 = 世界消费 − 上列各地（东南亚、印度等电池项目和玻璃陶瓷、润滑脂等传统用途）")] for c, v in use.items()]
    with open(os.path.join(DATA, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：万吨碳酸锂当量 LCE）\n")
        f.write("// 列：节点id, 指标, " + ", ".join(PERIODS) + ", 来源/备注\n")
        f.write(f"// 由 scripts/build_balance.py 生成（{today}）。消费地缺口约等于该地库存变化（含产业链各环节库存）和统计差。\n")
        f.write("// USGS 锂：https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-lithium.pdf\n")
        f.write("// S&P Global 2026-10：https://www.spglobal.com/energy/en/news-research/latest-news/metals/102926-china-lithium-market-braces-for-2027-surplus-as-demand-growth-slows\n")
        f.write("LI.metrics = [\n")
        for r in m:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")
    print(f"完成：data/flows.js（{len(flows)} 条）、data/metrics.js（{len(m)} 条）")
    for k, p in enumerate(PERIODS):
        recv = {c: sum(v[k] for (a, b), v in agg.items() if b == c) for c in use}
        print(f"  {p}：产量 {W(WORLD_MINE[k])}，消费 {W(WORLD_USE[k])}，其他产区 {W(mine['OTP'][k])}，其他地区消费 {W(use['ROW'][k])}")
        print("     到货−消费：" + "，".join(f"{c} {W(recv[c] - use[c][k])}" for c in use))


if __name__ == "__main__":
    main()
