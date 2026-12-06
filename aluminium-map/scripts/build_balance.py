#!/usr/bin/env python3
"""
铝供需表 → 图谱数据生成脚本

作用：把下面表格里的电解铝产量、原铝消费和原料来源比例，换算成图谱用的 data/metrics.js 和 data/flows.js。
      有新数据时改表格，运行一次即可：

    python scripts/build_balance.py

只用 Python 自带库。单位：表格是百万吨，图谱用万吨（× 100）。
口径：原铝当量。链条：铝（铝土矿+氧化铝，按矿石产地）→ 电解铝 → 出口 / 本国使用 → 原铝的第一道加工地（铝加工厂，即消费地）为止；
      铝材、型材和终端用途算下游，不在本图谱里。铝土矿、氧化铝是上游原料（1 吨原铝约需 1.93 吨氧化铝、约 5 吨铝土矿），
      不再单独画层，相关风险（如几内亚铝土矿政策）写在预警里。
      再生铝（中国约 1500 万吨/年）暂不计入。
数据来源：
  电解铝产量：USGS《Mineral Commodity Summaries 2026》铝（2024 实际、2025 估计）；
             2026F 按 S&P Global 2026-10 报道：1-9 月全球原铝产量同比 −1%，海湾国家因霍尔木兹海峡间歇关闭减产超 140 万吨，
             印尼新增产能、欧洲复产约 60 万吨、俄罗斯 1-8 月 +7.7%，其余各国按估算【估】
  铝土矿、氧化铝：USGS MCS 2026 铝土矿和氧化铝；中国海关 2025 年铝土矿进口 2.005 亿吨（几内亚 1.49 亿吨、澳大利亚 3735 万吨）
  原铝消费：世界合计 = 产量 − 供需缺口（2024 小幅过剩、2025 基本平衡、2026F 短缺约 100 万吨，S&P Global CERA 2026-10）；
           欧盟按「2025 年原铝产量 120 万吨、进口 320 万吨，进口满足 70% 以上」，美国按「原铝 84% 靠进口」推算，
           中国、印度、日本、韩国为估算【估】
流向口径（模型估算）：四层「铝 → 电解铝 → 出口/本国使用 → 消费地」。
  第一层「铝」把铝土矿和氧化铝合并，按矿石产地归属、折成原铝当量（氧化铝来源比例 × 铝土矿来源比例【估】）；
  各地电解铝产量按销售去向比例【估】分到消费地，到本国消费地的算本国使用，其余算出口。
"""
import datetime, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
PERIODS = ["2024", "2025", "2026F"]
K = range(3)

# 电解铝厂：节点 → 产量（百万吨原铝）
SMELT = {
    "CNS": [44.0, 45.0, 45.0],
    "INS": [4.2, 4.2, 4.3],
    "RUS": [3.88, 3.9, 4.05],
    "GCS": [6.36, 6.35, 4.95],   # 阿联酋、巴林（USGS）+ 沙特约 100 万吨、卡塔尔 65 万吨、阿曼 40 万吨【估】
    "CAS": [3.32, 3.3, 3.3],
    "OCS": [1.90, 1.83, 1.83],   # 澳大利亚 + 新西兰约 33 万吨
    "EUS": [3.24, 3.25, 3.40],   # 挪威、冰岛（USGS）+ 欧盟约 120 万吨（S&P Global）
    "SAS": [1.35, 1.50, 1.70],   # 马来西亚（USGS）+ 印尼
    "AMS": [2.21, 2.29, 2.36],   # 美国、巴西（USGS）+ 阿根廷约 43 万吨
}
WORLD_SMELT = [72.8, 74.0, 73.3]
SMELT_NOTE = {
    "CNS": "USGS MCS 2026；中国电解铝产能上限 4500 万吨/年，2026F 按满产估算",
    "INS": "USGS MCS 2026；2026F 估算",
    "RUS": "USGS MCS 2026；2026F 按 1-8 月 +7.7%（S&P Global）估算",
    "GCS": "阿联酋、巴林为 USGS MCS 2026，沙特、卡塔尔、阿曼为估算；2026F 扣除霍尔木兹海峡间歇关闭造成的减产约 140 万吨（S&P Global 2026-10）",
    "CAS": "USGS MCS 2026",
    "OCS": "澳大利亚为 USGS MCS 2026，新西兰为估算",
    "EUS": "挪威、冰岛为 USGS MCS 2026，欧盟 2025 年 120 万吨（S&P Global）；2026F 计入西班牙圣西普里安等复产",
    "SAS": "马来西亚为 USGS MCS 2026，印尼为估算（2026 年出口翻倍到 70 万吨、新增产能 148 万吨）",
    "AMS": "美国、巴西为 USGS MCS 2026，阿根廷为估算",
}

# 电解铝厂的氧化铝来源比例【估】
ALUMINA_SRC = {
    "CNS": {"CNA": 1.0},
    "INS": {"INA": 1.0},
    "RUS": {"RUA": 0.38, "OTA": 0.38, "CNA": 0.24},     # 俄铝：本国、爱尔兰 Aughinish、牙买加，2022 年后从中国进口增加
    "GCS": {"MEA": 0.34, "AUA": 0.41, "BRA": 0.16, "OTA": 0.09},
    "CAS": {"BRA": 0.60, "AUA": 0.18, "OTA": 0.22},
    "OCS": {"AUA": 1.0},
    "EUS": {"OTA": 0.43, "BRA": 0.31, "AUA": 0.26},
    "SAS": {"AUA": 0.53, "OTA": 0.47},
    "AMS": {"BRA": 0.52, "OTA": 0.26, "AUA": 0.22},
    "OTS": {"AUA": 0.45, "OTA": 0.45, "INA": 0.10},
}
# 氧化铝厂的铝土矿来源比例【估】；中国按海关进口和国内产量逐年设置
BAUXITE_SRC = {
    "CNA": [{"GNB": 0.46, "AUB": 0.17, "OTB": 0.04, "CNB": 0.33},
            {"GNB": 0.52, "AUB": 0.13, "OTB": 0.05, "CNB": 0.30},
            {"GNB": 0.55, "AUB": 0.12, "OTB": 0.06, "CNB": 0.27}],
    "AUA": {"AUB": 1.0},
    "BRA": {"BRB": 1.0},
    "INA": {"INB": 1.0},
    "MEA": {"GNB": 0.50, "OTB": 0.50},     # 阿联酋 EGA 用几内亚 GAC 矿（2025-08 采矿证被吊销），沙特 Ma'aden 用本国矿
    "RUA": {"OTB": 1.0},
    "OTA": {"GNB": 0.35, "OTB": 0.50, "BRB": 0.10, "AUB": 0.05},
}
BAUXITE_NOTE = {
    "GNB": "USGS：2024 年 1.42 亿吨、2025 年 1.5 亿吨（干吨）；2025 年出口约 1.83 亿吨（湿吨），其中 1.49 亿吨运到中国",
    "AUB": "USGS：2024 年 1 亿吨、2025 年 9700 万吨；约一半在本国炼成氧化铝",
    "CNB": "USGS：2024 年 8050 万吨、2025 年 8700 万吨；品位下降，进口依赖度约 70%",
    "BRB": "USGS：约 3300 万吨",
    "INB": "USGS：约 2500 万吨",
    "OTB": "牙买加、俄罗斯、哈萨克斯坦、沙特、土耳其、越南、印尼（2023 年起禁止出口原矿）、塞拉利昂、圭亚那等",
}

# 电解铝厂 → 消费地比例【估】
DEST = {
    "CNS": [{"CN": 0.99, "ROW": 0.01}, {"CN": 0.99, "ROW": 0.01}, {"CN": 0.985, "ROW": 0.015}],
    "RUS": [{"CN": 0.38, "EU": 0.06, "ROW": 0.42, "KR": 0.04, "JP": 0.02, "IN": 0.08},
            {"CN": 0.42, "EU": 0.02, "ROW": 0.42, "KR": 0.04, "JP": 0.02, "IN": 0.08},
            {"CN": 0.48, "ROW": 0.40, "KR": 0.04, "JP": 0.0, "IN": 0.08}],
    "INS": {"IN": 0.62, "ROW": 0.27, "KR": 0.04, "JP": 0.03, "EU": 0.04},
    "GCS": {"US": 0.14, "EU": 0.09, "ROW": 0.50, "JP": 0.09, "KR": 0.06, "IN": 0.05, "CN": 0.07},
    "CAS": {"US": 0.78, "EU": 0.06, "ROW": 0.16},
    "OCS": {"JP": 0.35, "KR": 0.25, "ROW": 0.40},
    "EUS": {"EU": 0.88, "US": 0.02, "ROW": 0.10},
    "SAS": {"CN": 0.25, "JP": 0.20, "KR": 0.10, "ROW": 0.45},
    "AMS": {"US": 0.35, "EU": 0.10, "ROW": 0.55},
    "OTS": {"EU": 0.15, "CN": 0.05, "ROW": 0.80},
}
# 原铝消费（百万吨）；「其他地区」= 世界 − 列出各地
WORLD_USE = [72.3, 73.9, 74.3]
USE = {
    "CN": [45.9, 47.1, 47.2],
    "EU": [4.5, 4.4, 4.4],
    "US": [4.3, 4.3, 4.15],
    "IN": [3.2, 3.25, 3.25],
    "JP": [1.75, 1.7, 1.6],
    "KR": [1.35, 1.3, 1.3],
}
USE_NOTE = {
    "CN": "估算：电解铝产量 + 原铝净进口（俄罗斯为主），约占全球 63%；含加工成铝材后出口的部分",
    "EU": "按 S&P Global：2025 年欧盟原铝产量 120 万吨、进口 320 万吨，进口满足 70% 以上需求",
    "US": "按 S&P Global：美国原铝 84% 靠进口（2025 年原铝产量 66.4 万吨）；2025 年起 232 关税 50%，2026F 估算",
    "IN": "估算，待核实（印度电解铝约四成出口，内需增长快）",
    "JP": "估算，待核实（日本无电解铝厂，全部进口）",
    "KR": "估算，待核实（韩国无电解铝厂，全部进口）",
}

W = lambda v: round(v * 100, 1)


def share(tbl, node, k):
    s = tbl[node]
    return s[k] if isinstance(s, list) else s


# 电解铝产区 → 本国消费地（到这里的算「本国使用」，其余算「出口」）
HOME = {"CNS": "CN", "INS": "IN", "EUS": "EU", "AMS": "US", "OTS": "ROW"}


def main():
    smelt = dict(SMELT)
    smelt["OTS"] = [WORLD_SMELT[k] - sum(v[k] for v in SMELT.values()) for k in K]
    use = dict(USE)
    use["ROW"] = [WORLD_USE[k] - sum(v[k] for v in USE.values()) for k in K]

    agg = {}
    def add(a, b, k, v):
        agg.setdefault((a, b), [0.0, 0.0, 0.0])[k] += v
    raw = {}
    for s, vals in smelt.items():
        for k in K:
            # 上游：氧化铝来源 × 铝土矿来源 合并成「铝原料产地 → 电解铝」，按原铝当量计
            for a, fa in share(ALUMINA_SRC, s, k).items():
                for b, fb in share(BAUXITE_SRC, a, k).items():
                    add(b, s, k, vals[k] * fa * fb)
                    raw.setdefault(b, [0.0, 0.0, 0.0])[k] += vals[k] * fa * fb
            for c, f in share(DEST, s, k).items():
                mid = "HOM" if HOME.get(s) == c else "EXP"
                add(s, mid, k, vals[k] * f)
                add(mid, c, k, vals[k] * f)
    flows = [[a, b, *[W(x) for x in v]] for (a, b), v in agg.items() if max(v) > 0.0005]

    today = datetime.date.today().isoformat()
    with open(os.path.join(DATA, "flows.js"), "w", encoding="utf-8") as f:
        f.write("// 流向表：一行 = 一条实物流（单位：万吨原铝）。列：从, 到, " + ", ".join(PERIODS) + "\n")
        f.write(f"// 由 scripts/build_balance.py 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。口径见脚本开头说明。\n")
        f.write("AL.flows = [\n")
        for r in flows:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")

    m = []
    for b, v in raw.items():
        m.append([b, "产量", *[W(x) for x in v], "按电解铝用量倒推的原铝当量（≈ 铝土矿吨数 ÷ 5，含在当地或别处炼成的氧化铝），不是铝土矿实际吨数。" + BAUXITE_NOTE[b]])
    # 电解铝节点不再单独记「产量」：它的供给就是从「铝」流进来的量，单独记会重复计算（产量来源写在文件头注释里）
    for c, v in use.items():
        m.append([c, "需求", *[W(x) for x in v], USE_NOTE.get(c, "推算 = 世界原铝消费 − 上列各地（中东、东南亚、土耳其、墨西哥、巴西等）")])
    with open(os.path.join(DATA, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：万吨原铝）\n")
        f.write("// 列：节点id, 指标, " + ", ".join(PERIODS) + ", 来源/备注\n")
        f.write(f"// 由 scripts/build_balance.py 生成（{today}）。消费地的「需求」为原铝消费；缺口约等于该地库存变化和统计差。\n")
        f.write("// USGS 铝：https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-aluminum.pdf\n")
        f.write("// USGS 铝土矿和氧化铝：https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-bauxite-alumina.pdf\n")
        f.write("// S&P Global 2026-10：https://www.spglobal.com/energy/en/news-research/latest-news/metals/102126-lme-week-aluminum-sector-sees-power-costs-key-to-riding-electrification-trends\n")
        f.write("// 电解铝厂产量来源：\n")
        for n, t in SMELT_NOTE.items():
            f.write(f"//   {n}：{t}；" + "、".join(f"{p} {W(x)}" for p, x in zip(PERIODS, smelt[n])) + "\n")
        f.write("AL.metrics = [\n")
        for r in m:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")
    print(f"完成：data/flows.js（{len(flows)} 条）、data/metrics.js（{len(m)} 条）")
    for k, p in enumerate(PERIODS):
        recv = {c: sum(v[k] for (a, b), v in agg.items() if b == c) for c in use}
        print(f"  {p}：电解铝 {W(WORLD_SMELT[k])}，消费 {W(WORLD_USE[k])}，其他电解铝 {W(smelt['OTS'][k])}，其他地区消费 {W(use['ROW'][k])}")
        print("     到货−消费：" + "，".join(f"{c} {W(recv[c] - use[c][k])}" for c in use))

if __name__ == "__main__":
    main()
