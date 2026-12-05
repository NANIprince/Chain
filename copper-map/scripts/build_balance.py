#!/usr/bin/env python3
"""
铜供需表 → 图谱数据生成脚本

作用：把下面表格里的矿产量、精炼产量和精炼消费，换算成图谱用的 data/metrics.js（产量、需求）
      和 data/flows.js（模型估算的流向）。有新数据时改表格，运行一次即可：

    python scripts/build_balance.py

只用 Python 自带库。单位：表格是百万吨铜金属量，图谱用万吨（× 100）。
数据来源：
  矿产量：USGS《Mineral Commodity Summaries 2026》铜（2024 实际、2025 估计）；2026F 世界合计按 ICSG 2026-10 预测增速 +1.3%，
          分国为估算（智利受事故和风暴拖累持平、印尼格拉斯伯格未完全复产等）
  精炼产量：2024 = USGS 世界精炼产量；2025、2026F 按 ICSG 增速（+4.2%、+0.4%）推算
  精炼消费：2024 = 精炼产量 − ICSG 2024 年过剩 6.9 万吨；2025、2026F 按 ICSG 增速（+3%、+1.5%）推算；
          中国按 ICSG「约占全球 58%」，美国用 USGS 报告消费量，欧盟、日本、韩国、印度为估算【估】
流向口径（模型估算）：
  矿山 → 出口 = 矿产量 − 本国使用；矿山 → 本国使用 = 本国冶炼并在本国消费的部分【估】
  再生铜及其他 = 世界精炼产量 − 世界矿产量（含废铜精炼、精矿库存变化），按各地再生铜占比【估】流向消费地
  出口 → 各消费地 = 消费 − 本国矿 − 再生铜，剩余记入「其他地区」
  消费地 → 终端用途：按终端结构比例【估】（中国电力占比高，其他地区建筑占比高）
"""
import datetime, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

PERIODS = ["2024", "2025", "2026F"]
WORLD_MINE = [23.0, 23.0 * 1.01, 23.0 * 1.01 * 1.013]
WORLD_REFINED = [27.6, 27.6 * 1.042, 27.6 * 1.042 * 1.004]
WORLD_USE = [27.6 - 0.069, (27.6 - 0.069) * 1.03, (27.6 - 0.069) * 1.03 * 1.015]

# 矿山：节点 → (名称, 矿产量, 本国使用, 本国使用流向哪个消费地)
MINES = {
    "CL":  ("智利",       [5.51, 5.30, 5.30],  [0.08, 0.08, 0.08], "ROW"),
    "PE":  ("秘鲁",       [2.74, 2.70, 2.75],  [0.03, 0.03, 0.03], "ROW"),
    "CD":  ("刚果（金）", [2.99, 3.20, 3.30],  [0.02, 0.02, 0.02], "ROW"),
    "CNP": ("中国",       [1.84, 1.80, 1.78],  None, "CN"),     # None = 全部本国使用
    "USP": ("美国",       [1.05, 1.00, 1.00],  None, "US"),
    "RUP": ("俄罗斯",     [1.02, 1.30, 1.32],  [0.40, 0.42, 0.42], "ROW"),
    "IDP": ("印尼",       [1.01, 0.71, 0.65],  [0.25, 0.25, 0.25], "ROW"),
    "ZMP": ("赞比亚",     [0.823, 0.94, 1.00], [0.02, 0.02, 0.02], "ROW"),
    "AUP": ("澳大利亚",   [0.765, 0.73, 0.73], [0.10, 0.10, 0.10], "ROW"),
}
# 「其他矿山」本国使用：欧盟本土矿（波兰、西班牙、保加利亚、瑞典、葡萄牙等）流向欧盟，其余（墨西哥、伊朗、哈萨克斯坦等）记入其他地区【估】
OTHER_HOME = {"EU": [0.85, 0.85, 0.85], "ROW": [1.20, 1.20, 1.20]}

# 消费地：节点 → 精炼铜消费（百万吨）；「其他地区」= 世界 − 列出各地
USE = {
    "CN": [WORLD_USE[1] * 0.58 / 1.04, WORLD_USE[1] * 0.58, WORLD_USE[1] * 0.58 * 1.025],
    "US": [1.58, 1.70, 1.70],
    "EU": [2.95, 2.90, 2.88],
    "JP": [0.88, 0.82, 0.80],
    "KR": [0.59, 0.58, 0.58],
    "IN": [0.75, 0.85, 0.93],
}
USE_NOTE = {
    "CN": "按 ICSG：中国约占全球精炼铜消费 58%，2025 年 +4%，2026 年 +2.5%",
    "US": "USGS 报告的精炼铜消费量；2026F 估算",
    "EU": "估算，待核实（欧洲铜业协会/ICSG 分国数据付费）",
    "JP": "估算，待核实（日本精炼产量 2025 年降 8%，消费偏弱）",
    "KR": "估算，待核实",
    "IN": "估算，待核实（印度需求增长快，Adani 冶炼厂投产）",
}
# 再生铜流向各消费地的比例【估】
SCRAP_SHARE = {"CN": 0.45, "EU": 0.17, "US": 0.08, "JP": 0.06, "KR": 0.03, "IN": 0.04, "ROW": 0.17}
# 终端用途比例【估】：电力电网、建筑、家电空调、交通（含新能源车）、机械电子及其他
END = ["POW", "BLD", "APL", "TRN", "OTH"]
END_SHARE = {"CN": [0.46, 0.09, 0.15, 0.11, 0.19]}
END_DEFAULT = [0.26, 0.27, 0.08, 0.14, 0.25]

W = lambda v: None if v is None else round(v * 100, 1)


def main():
    k3 = range(3)
    mine = {m: v[1] for m, v in MINES.items()}
    mine["OTP"] = [WORLD_MINE[k] - sum(v[k] for v in mine.values()) for k in k3]
    home = {m: (v[1] if v[2] is None else v[2]) for m, v in MINES.items()}
    home["OTP"] = [sum(v[k] for v in OTHER_HOME.values()) for k in k3]
    exp = {m: [mine[m][k] - home[m][k] for k in k3] for m in mine}
    scrap = [WORLD_REFINED[k] - WORLD_MINE[k] for k in k3]
    use = dict(USE)
    use["ROW"] = [WORLD_USE[k] - sum(v[k] for v in USE.values()) for k in k3]

    # 各消费地的本国矿来源
    home_in = {c: [0, 0, 0] for c in use}
    for m, v in MINES.items():
        for k in k3:
            home_in[v[3]][k] += home[m][k]
    for c, vals in OTHER_HOME.items():
        for k in k3:
            home_in[c][k] += vals[k]
    imp = {c: [max(0, use[c][k] - home_in[c][k] - scrap[k] * SCRAP_SHARE[c]) for k in k3] for c in use if c != "ROW"}
    imp["ROW"] = [sum(exp[m][k] for m in exp) - sum(v[k] for v in imp.values()) for k in k3]

    flows = []
    row = lambda a, b, vals: flows.append([a, b] + [W(v) for v in vals])
    for m in mine:
        row(m, "EXP", exp[m])
        row(m, "HOM", home[m])
    row("SCR", "SCRAP", scrap)
    for c in use:
        row("EXP", c, imp[c])
    for c, vals in home_in.items():
        if any(vals):
            row("HOM", c, vals)
    for c in use:
        row("SCRAP", c, [scrap[k] * SCRAP_SHARE[c] for k in k3])
    for c in use:
        sh = END_SHARE.get(c, END_DEFAULT)
        for e, s in zip(END, sh):
            row(c, e, [use[c][k] * s for k in k3])

    today = datetime.date.today().isoformat()
    with open(os.path.join(DATA, "flows.js"), "w", encoding="utf-8") as f:
        f.write("// 流向表：一行 = 一条实物流（单位：万吨铜金属量）。列：从, 到, " + ", ".join(PERIODS) + "\n")
        f.write(f"// 由 scripts/build_balance.py 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。口径见脚本开头说明。\n")
        f.write("// 有 UN Comtrade 贸易数据（data/trade.js）的年度，页面默认用贸易数据的比例分配 矿山 → 消费地。\n")
        f.write("CU.flows = [\n")
        for r in flows:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")

    m = []
    for k_, v in mine.items():
        note = "USGS MCS 2026（2024 实际、2025 估计）；2026F 为估算" if k_ != "OTP" else "推算 = 世界矿产量 − 上列各国（含墨西哥、哈萨克斯坦、加拿大、波兰、蒙古、伊朗、巴拿马等）"
        m.append([k_, "产量", *[W(x) for x in v], note])
    m.append(["SCR", "产量", *[W(x) for x in scrap], "推算 = 世界精炼产量 − 世界矿产量（废铜再生精炼为主，也含精矿库存变化和统计差）"])
    for c, v in use.items():
        m.append([c, "需求", *[W(x) for x in v], USE_NOTE.get(c, "推算 = 世界精炼消费 − 上列各地")])
    with open(os.path.join(DATA, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：万吨铜金属量）\n")
        f.write("// 列：节点id, 指标, " + ", ".join(PERIODS) + ", 来源/备注\n")
        f.write(f"// 由 scripts/build_balance.py 生成（{today}）。消费地的「需求」为精炼铜消费；缺口约等于该地库存变化和统计差。\n")
        f.write("// USGS：https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-copper.pdf\n")
        f.write("// ICSG 2026-10 预测：https://www.canadianminingjournal.com/news/global-copper-surplus-to-more-than-triple-by-2027-icsg/\n")
        f.write("CU.metrics = [\n")
        for r in m:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")
    print(f"完成：data/flows.js（{len(flows)} 条）、data/metrics.js（{len(m)} 条）")
    for k, p in enumerate(PERIODS):
        print(f"  {p}：矿产量 {W(WORLD_MINE[k])}，精炼产量 {W(WORLD_REFINED[k])}，精炼消费 {W(WORLD_USE[k])}，再生及其他 {W(scrap[k])}，"
              f"其他矿山 {W(mine['OTP'][k])}，其他地区消费 {W(use['ROW'][k])}、进口 {W(imp['ROW'][k])}")


if __name__ == "__main__":
    main()
