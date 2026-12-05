#!/usr/bin/env python3
"""
原油供需表 → 图谱数据生成脚本（只算原油：产区 → 出口/本国使用 → 炼厂加工地）

作用：把下面表格里的各国原油产量和各地炼厂原油加工量，换算成图谱用的 data/metrics.js（产量、需求）
      和 data/flows.js（模型估算的流向）。有新数据时改表格，运行一次即可：

    python scripts/build_balance.py

只用 Python 自带库。单位：表格是百万桶/日，图谱用万桶/日（× 100）。
口径：原油 + 凝析油（不含 NGL、生物燃料、炼厂增量）。链条到炼厂为止：成品油属于别的品种，不在这里重复计算。
      各地「需求」= 炼厂原油加工量（中东另含夏季直接烧原油发电）；节点缺口 ≈ 该地原油库存变化（含战略储备和统计差）。
数据来源与估算：
  美国原油产量：EIA STEO 2026-11（13.7、13.9、14.3）
  其他国家：EIA STEO 2026-10 液体燃料产量 × 各国「原油 + 凝析油占液体燃料的比例」【估】（扣除 NGL、生物燃料）；
    沙特、伊拉克、伊朗、科威特 2026、2027 年 EIA 未单列，按世界液体燃料产量倒推后按受损程度分配【估】
  炼厂加工量：按 IEA、EIA、各国统计的量级【估】（2025 年美国约 1630、中国约 1480、欧洲约 1010、印度约 550 万桶/日等）；
    全球加工量 = 全球原油产量 − 原油库存变化，库存变化按 EIA 液体燃料平衡推算【估】
流向口径（模型估算）：
  产区 → 本国使用 = 本国炼厂加工的本国原油【估】；产区 → 出口 = 产量 − 本国使用
  出口 → 各炼厂加工地 = 加工量 − 本国原油，剩余记入「其他地区」
"""
import datetime, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

PERIODS = ["2025", "2026E", "2027F"]
# 世界液体燃料产量（EIA 消费 + 平衡）：用来倒推海湾四国
WORLD_LIQ = [104.40 + 1.88, 102.43 - 1.34, 104.64 + 4.91]
# 原油库存变化（+ 累库，− 去库）【估】
CRUDE_STOCK = [1.2, -1.0, 3.5]

# 产区：节点 → (名称, 液体燃料产量（EIA）, 原油占比【估】, 本国使用, 本国使用流向哪个炼厂加工地)
PROD = {
    "USP": ("美国",       [23.73, 24.40, 25.25], None,  [10.0, 10.2, 10.6], "US"),
    "SAP": ("沙特",       [11.21, None, None],   0.839, [2.8, 2.5, 2.8], "ME"),
    "RUP": ("俄罗斯",     [10.53, 10.39, 10.52], 0.883, [5.3, 5.0, 5.2], "ROW"),
    "CAP": ("加拿大",     [6.26, 6.38, 6.47],    0.81,  [1.0, 1.0, 1.0], "ROW"),
    "CNP": ("中国",       [5.45, 5.54, 5.55],    0.789, None, "CN"),     # None = 全部本国加工
    "IRP": ("伊朗",       [4.77, None, None],    0.692, [2.0, 1.8, 1.9], "ME"),
    "BRP": ("巴西",       [4.65, 5.26, 5.33],    0.806, [1.8, 1.8, 1.8], "ROW"),
    "IQP": ("伊拉克",     [4.50, None, None],    0.978, [1.0, 0.8, 1.0], "ME"),
    "AEP": ("阿联酋",     [4.34, 4.12, 5.20],    0.783, [1.0, 0.9, 1.0], "ME"),
    "KWP": ("科威特",     [2.81, None, None],    0.907, [0.9, 0.6, 0.9], "ME"),
    "KZP": ("哈萨克斯坦", [2.15, 2.08, 2.19],    0.907, [0.3, 0.3, 0.3], "ROW"),
    "NOP": ("挪威",       [2.05, 2.08, 2.08],    0.878, [0.25, 0.25, 0.25], "EUR"),
    "QAP": ("卡塔尔",     [1.88, 0.87, 1.44],    0.55,  [0.3, 0.2, 0.3], "ME"),
    "GYP": ("圭亚那",     [0.75, 0.92, 1.15],    1.0,   [0.0, 0.0, 0.0], "ROW"),
}
US_CRUDE = [13.7, 13.9, 14.3]
OTHER_GROWTH = [1.0, 1.005, 1.015]
OTHER_RATIO = 0.88      # 其他产区原油占液体燃料比例【估】
# 其他产区本国加工【估】：印度本土原油约 0.6、英国等欧洲本土约 0.7，其余为墨西哥、阿根廷、印尼、马来西亚、埃及、阿尔及利亚、尼日利亚、委内瑞拉、哥伦比亚等本国炼厂
OTHER_HOME = {"IN": [0.6, 0.6, 0.6], "EUR": [0.7, 0.7, 0.68], "ROW": [4.6, 4.7, 4.8]}
GULF = ["SAP", "IQP", "IRP", "KWP"]
GULF_KEEP = {"SAP": [0.80, 0.97], "IQP": [0.55, 0.92], "IRP": [0.70, 0.80], "KWP": [0.55, 0.92]}

# 炼厂加工地：节点 → 原油加工量（百万桶/日）【估】；「其他地区」= 世界 − 列出各地
RUNS = {
    "US":  [16.3, 16.5, 16.6],
    "CN":  [14.8, 13.8, 14.4],
    "EUR": [10.1, 9.9, 9.8],
    "ME":  [8.3, 7.2, 8.2],
    "IN":  [5.5, 5.5, 5.8],
    "KR":  [2.8, 2.6, 2.8],
    "JP":  [2.4, 2.3, 2.3],
}
RUNS_NOTE = {
    "US": "炼厂原油加工量【估】：EIA 周报原油投入约 1600-1700 万桶/日，2026 年下半年开工率 95% 以上",
    "CN": "炼厂原油加工量【估】：2025 年约 7.4 亿吨；2026 年原油进口 1-10 月 −15.1%，加工量下降",
    "EUR": "炼厂原油加工量【估】：欧洲合计（含英国、挪威、土耳其），格兰杰默斯、韦瑟林等关闭",
    "ME": "炼厂原油加工量 + 夏季直接烧原油发电【估】；2026 年部分炼厂遭袭、出口受阻",
    "IN": "炼厂原油加工量【估】：2025 年约 2.7 亿吨（约 550 万桶/日），俄罗斯原油占比高",
    "KR": "炼厂原油加工量【估】：炼油出口大国",
    "JP": "炼厂原油加工量【估】：逐年下降",
}

W = lambda v: None if v is None else round(v * 100, 1)


def main():
    k3 = range(3)
    liq = {p: list(v[1]) for p, v in PROD.items()}
    other_liq0 = WORLD_LIQ[0] - sum(v[0] for v in liq.values())
    other_liq = [other_liq0 * g for g in OTHER_GROWTH]
    for k in (1, 2):
        rest = WORLD_LIQ[k] - other_liq[k] - sum(v[k] for v in liq.values() if v[k] is not None)
        wts = {g: liq[g][0] * GULF_KEEP[g][k - 1] for g in GULF}
        tot = sum(wts.values())
        for g in GULF:
            liq[g][k] = rest * wts[g] / tot
    prod = {p: (US_CRUDE if p == "USP" else [liq[p][k] * v[2] for k in k3]) for p, v in PROD.items()}
    prod["OTP"] = [x * OTHER_RATIO for x in other_liq]
    world_prod = [sum(v[k] for v in prod.values()) for k in k3]
    world_runs = [world_prod[k] - CRUDE_STOCK[k] for k in k3]

    home = {p: (prod[p] if v[3] is None else v[3]) for p, v in PROD.items()}
    home["OTP"] = [sum(v[k] for v in OTHER_HOME.values()) for k in k3]
    exp = {p: [prod[p][k] - home[p][k] for k in k3] for p in prod}
    runs = dict(RUNS)
    runs["ROW"] = [world_runs[k] - sum(v[k] for v in RUNS.values()) for k in k3]

    home_in = {c: [0, 0, 0] for c in runs}
    for p, v in PROD.items():
        for k in k3:
            home_in[v[4]][k] += home[p][k]
    for c, vals in OTHER_HOME.items():
        for k in k3:
            home_in[c][k] += vals[k]
    imp = {c: [max(0, runs[c][k] - home_in[c][k]) for k in k3] for c in runs if c != "ROW"}
    imp["ROW"] = [sum(exp[p][k] for p in exp) - sum(v[k] for v in imp.values()) for k in k3]

    flows = []
    row = lambda a, b, vals: flows.append([a, b] + [W(v) for v in vals])
    for p in prod:
        row(p, "EXP", exp[p])
        row(p, "HOM", home[p])
    for c in runs:
        row("EXP", c, imp[c])
    for c, vals in home_in.items():
        if any(vals):
            row("HOM", c, vals)

    today = datetime.date.today().isoformat()
    with open(os.path.join(DATA, "flows.js"), "w", encoding="utf-8") as f:
        f.write("// 流向表：一行 = 一条实物流（单位：万桶/日，原油 + 凝析油）。列：从, 到, " + ", ".join(PERIODS) + "\n")
        f.write(f"// 由 scripts/build_balance.py 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。口径见脚本开头说明。\n")
        f.write("// 有 UN Comtrade 原油贸易数据（data/trade.js）的年度，可切换为按贸易比例分配 产区 → 炼厂加工地。\n")
        f.write("OIL.flows = [\n")
        for r in flows:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")

    m = []
    for p, v in prod.items():
        if p == "USP":
            note = "EIA STEO 2026-11：美国原油产量（含凝析油，2027 年创纪录）"
        elif p == "OTP":
            note = f"推算 = 世界液体燃料 − 上列各国，× {OTHER_RATIO} 折原油【估】（墨西哥、英国、阿根廷、哥伦比亚、尼日利亚、安哥拉、利比亚、阿尔及利亚、阿曼、印尼、马来西亚、印度等）"
        elif p in GULF:
            note = f"2025 年 EIA 液体燃料 × 原油占比 {PROD[p][2]}【估】；2026E、2027F 按世界产量倒推海湾四国合计后按受损程度分配【估】"
        else:
            note = f"EIA STEO 2026-10 液体燃料 × 原油（含凝析油）占比 {PROD[p][2]}【估】"
        m.append([p, "产量", *[W(x) for x in v], note])
    for c, v in runs.items():
        m.append([c, "需求", *[W(x) for x in v], RUNS_NOTE.get(c, "推算 = 世界原油产量 − 原油库存变化 − 上列各地（俄罗斯约 500、非洲、中南美、加拿大、东南亚和新加坡等）")])
    with open(os.path.join(DATA, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：万桶/日，原油 + 凝析油）\n")
        f.write("// 列：节点id, 指标, " + ", ".join(PERIODS) + ", 来源/备注\n")
        f.write(f"// 由 scripts/build_balance.py 生成（{today}）。炼厂加工地的「需求」= 炼厂原油加工量；全链差额 ≈ 全球原油库存变化。\n")
        f.write("// EIA STEO 2026-10：https://www.eia.gov/outlooks/steo/archives/Oct26.pdf\n")
        f.write("OIL.metrics = [\n")
        for r in m:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")
    print(f"完成：data/flows.js（{len(flows)} 条）、data/metrics.js（{len(m)} 条）")
    for k, p in enumerate(PERIODS):
        print(f"  {p}：原油产量 {W(world_prod[k])}，炼厂加工 {W(world_runs[k])}，库存变化 {W(CRUDE_STOCK[k])}，其他产区 {W(prod['OTP'][k])}，"
              + "、".join(f"{g} {W(prod[g][k])}" for g in GULF) + f"，其他地区加工 {W(runs['ROW'][k])}、进口 {W(imp['ROW'][k])}")
        print("     出口：" + "、".join(f"{q} {W(exp[q][k])}" for q in exp) + "；进口：" + "、".join(f"{c} {W(imp[c][k])}" for c in imp))


if __name__ == "__main__":
    main()
