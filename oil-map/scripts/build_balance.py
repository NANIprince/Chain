#!/usr/bin/env python3
"""
原油（液体燃料）供需表 → 图谱数据生成脚本

作用：把下面表格里的各国产量和各地消费，换算成图谱用的 data/metrics.js（产量、需求）
      和 data/flows.js（模型估算的流向）。有新数据时改表格，运行一次即可：

    python scripts/build_balance.py

只用 Python 自带库。单位：表格是百万桶/日，图谱用万桶/日（× 100）。
口径：「液体燃料」= 原油 + 凝析油 + 天然气凝析液（NGL）+ 生物燃料等，和 EIA、IEA 的世界石油平衡表一致。
数据来源：
  EIA《短期能源展望》（STEO）2026 年 10 月版表 3a-3e：各国液体燃料产量、各地区消费（2025 实际、2026 估计、2027 预测）
    https://www.eia.gov/outlooks/steo/archives/Oct26.pdf
  世界产量：2025 = 消费 + 2025 年库存累积 1.88（EIA 2026-11）；2026E、2027F = 消费 + EIA 10 月版平衡（−1.34、+4.91）
  沙特、伊拉克、伊朗、科威特 2026、2027 年 EIA 未单列：按「世界产量 − 已知各国 − 其他产区」倒推合计，
    再按战争受损程度【估】分配（沙特有东西管道绕开霍尔木兹，受损较轻；伊拉克、科威特出口几乎全靠霍尔木兹）
  韩国消费 EIA 摘录未列出，取约 2.6【估】
流向口径（模型估算）：
  产区 → 出口 = 产量 − 本国使用；产区 → 本国使用 = 本国炼厂加工并在本国消费的部分【估】
  出口 → 各消费地 = 消费 − 本国产区供应，剩余记入「其他地区」（含库存变化和统计差）
  消费地 → 终端用途：按各地成品油消费结构【估】
"""
import datetime, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

PERIODS = ["2025", "2026E", "2027F"]
WORLD_USE = [104.40, 102.43, 104.64]
WORLD_PROD = [104.40 + 1.88, 102.43 - 1.34, 104.64 + 4.91]

# 产区：节点 → (名称, 产量, 本国使用, 本国使用流向哪个消费地)；产量 None = 待倒推
PROD = {
    "USP": ("美国",       [23.73, 24.40, 25.25], [12.7, 12.8, 13.0], "US"),   # 本国使用 = 消费 − 进口（原油约 6.3 + 成品油约 1.7）【估】；出口约 11（原油 4.6 + 成品油、NGL）
    "SAP": ("沙特",       [11.21, None, None],   [3.6, 3.3, 3.5], "ME"),
    "RUP": ("俄罗斯",     [10.53, 10.39, 10.52], [3.6, 3.6, 3.6], "ROW"),
    "CAP": ("加拿大",     [6.26, 6.38, 6.47],    [2.3, 2.3, 2.3], "ROW"),
    "CNP": ("中国",       [5.45, 5.54, 5.55],    None, "CN"),     # None = 全部本国使用
    "IRP": ("伊朗",       [4.77, None, None],    [2.0, 1.9, 1.9], "ME"),
    "BRP": ("巴西",       [4.65, 5.26, 5.33],    [3.0, 3.1, 3.1], "ROW"),
    "IQP": ("伊拉克",     [4.50, None, None],    [1.0, 0.9, 1.0], "ME"),
    "AEP": ("阿联酋",     [4.34, 4.12, 5.20],    [1.1, 1.0, 1.1], "ME"),
    "KWP": ("科威特",     [2.81, None, None],    [0.5, 0.4, 0.5], "ME"),
    "KZP": ("哈萨克斯坦", [2.15, 2.08, 2.19],    [0.35, 0.35, 0.35], "ROW"),
    "NOP": ("挪威",       [2.05, 2.08, 2.08],    [0.2, 0.2, 0.2], "EUR"),
    "QAP": ("卡塔尔",     [1.88, 0.87, 1.44],    [0.35, 0.3, 0.35], "ME"),
    "GYP": ("圭亚那",     [0.75, 0.92, 1.15],    [0.0, 0.0, 0.0], "ROW"),
}
# 其他产区（墨西哥、英国、阿根廷、哥伦比亚、尼日利亚、安哥拉、利比亚、阿尔及利亚、阿曼、印尼、马来西亚、印度、埃及等）：
# 2025 年 = 世界 − 上列；2026、2027 年按 EIA「非 OPEC 非洲 +0.05」「阿根廷 +0.10」等小幅增长，取 2025 年 × 1.005、× 1.015【估】
OTHER_GROWTH = [1.0, 1.005, 1.015]
# 其他产区本国使用【估】：印度本土产量约 0.75 流向印度、英国等欧洲本土约 0.75 流向欧洲，其余（墨西哥、印尼、马来西亚、埃及、阿根廷等本国消费）流向其他地区
OTHER_HOME = {"IN": [0.75, 0.74, 0.74], "EUR": [0.75, 0.74, 0.72], "ROW": [7.5, 7.5, 7.6]}
# 海湾四国（沙特、伊拉克、伊朗、科威特）2026/2027 倒推合计的分配权重：2025 年产量 × 保留比例【估】
GULF = ["SAP", "IQP", "IRP", "KWP"]
GULF_KEEP = {"SAP": [0.80, 0.97], "IQP": [0.55, 0.92], "IRP": [0.70, 0.80], "KWP": [0.55, 0.92]}

# 消费地：节点 → 液体燃料消费（百万桶/日）；「其他地区」= 世界 − 列出各地
USE = {
    "US":  [20.74, 20.60, 20.81],
    "CN":  [16.58, 16.02, 16.29],
    "EUR": [14.31, 14.16, 14.28],
    "ME":  [9.55, 8.63, 9.12],
    "IN":  [5.67, 5.64, 5.98],
    "JP":  [3.09, 2.95, 2.95],
    "KR":  [2.60, 2.52, 2.58],
}
USE_NOTE = {
    "US": "EIA STEO 2026-10 表 3e：美国液体燃料消费",
    "CN": "EIA STEO 2026-10：中国消费 2026 年降幅最大（霍尔木兹断流、油价高）",
    "EUR": "EIA STEO 2026-10：欧洲合计（含非欧盟国家，不含俄罗斯）",
    "ME": "EIA STEO 2026-10：中东，2026 年航空出行和经济活动下降",
    "IN": "EIA STEO 2026-10：印度",
    "JP": "EIA STEO 2026-10：日本",
    "KR": "估算【估】：EIA 摘录未列出韩国，取约 2.6，2026 年随亚洲需求下降",
}
# 终端用途比例【估】：汽油、柴油/瓦斯油、航煤、石化原料（LPG/乙烷/石脑油）、燃料油/船燃、其他（沥青、润滑油、发电燃油、炼厂自用等）
END = ["GAS", "DSL", "JET", "PCH", "FO", "OTH"]
END_SHARE = {
    "US":  [0.44, 0.20, 0.08, 0.17, 0.02, 0.09],
    "CN":  [0.22, 0.24, 0.07, 0.27, 0.05, 0.15],
    "EUR": [0.14, 0.43, 0.10, 0.14, 0.04, 0.15],
    "ME":  [0.22, 0.24, 0.06, 0.15, 0.15, 0.18],
    "IN":  [0.16, 0.39, 0.04, 0.21, 0.03, 0.17],
    "JP":  [0.28, 0.20, 0.08, 0.27, 0.07, 0.10],
    "KR":  [0.12, 0.18, 0.07, 0.48, 0.05, 0.10],
}
END_DEFAULT = [0.24, 0.30, 0.06, 0.13, 0.09, 0.18]

W = lambda v: None if v is None else round(v * 100, 1)


def main():
    k3 = range(3)
    prod = {p: list(v[1]) for p, v in PROD.items()}
    known0 = sum(v[0] for v in prod.values())
    other0 = WORLD_PROD[0] - known0
    prod["OTP"] = [other0 * g for g in OTHER_GROWTH]
    for k in (1, 2):
        rest = WORLD_PROD[k] - prod["OTP"][k] - sum(v[k] for p, v in prod.items() if p != "OTP" and v[k] is not None)
        wts = {g: prod[g][0] * GULF_KEEP[g][k - 1] for g in GULF}
        tot = sum(wts.values())
        for g in GULF:
            prod[g][k] = rest * wts[g] / tot
    home = {p: (prod[p] if v[2] is None else v[2]) for p, v in PROD.items()}
    home["OTP"] = [sum(v[k] for v in OTHER_HOME.values()) for k in k3]
    exp = {p: [prod[p][k] - home[p][k] for k in k3] for p in prod}
    use = dict(USE)
    use["ROW"] = [WORLD_USE[k] - sum(v[k] for v in USE.values()) for k in k3]

    home_in = {c: [0, 0, 0] for c in use}
    for p, v in PROD.items():
        for k in k3:
            home_in[v[3]][k] += home[p][k]
    for c, vals in OTHER_HOME.items():
        for k in k3:
            home_in[c][k] += vals[k]
    imp = {c: [max(0, use[c][k] - home_in[c][k]) for k in k3] for c in use if c != "ROW"}
    imp["ROW"] = [sum(exp[p][k] for p in exp) - sum(v[k] for v in imp.values()) for k in k3]

    flows = []
    row = lambda a, b, vals: flows.append([a, b] + [W(v) for v in vals])
    for p in prod:
        row(p, "EXP", exp[p])
        row(p, "HOM", home[p])
    for c in use:
        row("EXP", c, imp[c])
    for c, vals in home_in.items():
        if any(vals):
            row("HOM", c, vals)
    for c in use:
        sh = END_SHARE.get(c, END_DEFAULT)
        for e, s in zip(END, sh):
            row(c, e, [use[c][k] * s for k in k3])

    today = datetime.date.today().isoformat()
    with open(os.path.join(DATA, "flows.js"), "w", encoding="utf-8") as f:
        f.write("// 流向表：一行 = 一条实物流（单位：万桶/日，液体燃料）。列：从, 到, " + ", ".join(PERIODS) + "\n")
        f.write(f"// 由 scripts/build_balance.py 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。口径见脚本开头说明。\n")
        f.write("// 有 UN Comtrade 原油贸易数据（data/trade.js）的年度，页面可切换为按贸易比例分配 产区 → 消费地。\n")
        f.write("OIL.flows = [\n")
        for r in flows:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")

    m = []
    for p, v in prod.items():
        if p == "OTP":
            note = "推算 = 世界产量 − 上列各国（墨西哥、英国、阿根廷、哥伦比亚、尼日利亚、安哥拉、利比亚、阿尔及利亚、阿曼、印尼、马来西亚、印度等）；2026E、2027F 小幅增长【估】"
        elif p in GULF:
            note = "2025 年为 EIA STEO 2026-10；2026E、2027F EIA 未单列，按世界产量倒推海湾四国合计后按受损程度分配【估】"
        else:
            note = "EIA STEO 2026-10 表 3a-3d（液体燃料，2025 实际、2026 估计、2027 预测）"
        m.append([p, "产量", *[W(x) for x in v], note])
    for c, v in use.items():
        m.append([c, "需求", *[W(x) for x in v], USE_NOTE.get(c, "推算 = 世界消费 − 上列各地（俄罗斯和中亚、非洲、中南美、加拿大、东南亚等）")])
    with open(os.path.join(DATA, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：万桶/日，液体燃料）\n")
        f.write("// 列：节点id, 指标, " + ", ".join(PERIODS) + ", 来源/备注\n")
        f.write(f"// 由 scripts/build_balance.py 生成（{today}）。消费地的「需求」为液体燃料消费；全链差额约等于全球库存变化。\n")
        f.write("// EIA STEO 2026-10：https://www.eia.gov/outlooks/steo/archives/Oct26.pdf\n")
        f.write("OIL.metrics = [\n")
        for r in m:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")
    print(f"完成：data/flows.js（{len(flows)} 条）、data/metrics.js（{len(m)} 条）")
    for k, p in enumerate(PERIODS):
        print(f"  {p}：产量 {W(WORLD_PROD[k])}，消费 {W(WORLD_USE[k])}，其他产区 {W(prod['OTP'][k])}，海湾四国 " +
              "、".join(f"{g} {W(prod[g][k])}" for g in GULF) + f"，其他地区消费 {W(use['ROW'][k])}、进口 {W(imp['ROW'][k])}")


if __name__ == "__main__":
    main()
