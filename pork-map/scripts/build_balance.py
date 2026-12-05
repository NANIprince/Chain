#!/usr/bin/env python3
"""
猪肉供需表 → 图谱数据生成脚本（中国）

作用：把下面表格里的养殖企业出栏、各大区产量和消费、进口，换算成图谱用的 data/metrics.js 和 data/flows.js。
      有新数据时改表格，运行一次：
    python scripts/build_balance.py
只用 Python 自带库。单位：万吨胴体重（猪肉产量口径）；企业出栏万头 × 当年全国平均每头胴体重（全国猪肉产量 ÷ 全国出栏）折算。
链条：养殖主体（龙头企业、中小养殖场和散户）和进口 → 生产大区 → 消费大区（屠宰后的白条和分割肉，到批发和加工为止）。
数据来源：
  全国猪肉产量、生猪出栏：国家统计局（2024 年 5706 万吨、70256 万头；2025 年 5938 万吨、71973 万头）
  企业出栏：上市公司年报和月度销售公告（牧原、温氏、新希望、正邦）；双胞胎、正大、德康、中粮家佳康为行业排行榜（新猪派等）；
           前 30 家合计 2024 年约占 33%、2025 年约占 39%（新猪派 2025 年猪企出栏排行）
  进口：海关总署，2024 年约 106 万吨、2025 年 97 万吨（不含猪杂碎，2025 年猪杂碎另有 119 万吨）；来源国比例为估算【估】
  各大区产量：按各省统计年鉴猪肉产量归并（四川、河南、湖南、云南、山东为国家统计局 2024 年数据，其余省份为估算【估】）
  各大区消费：按常住人口和人均猪肉消费估算【估】（华南、西南人均高，西北低）
流向口径（模型估算）：
  养殖主体 → 生产大区：按各企业养殖布局比例【估】；中小养殖场和散户 = 大区产量 − 龙头企业
  生产大区 → 消费大区：先满足本区消费，余量按各缺口区的缺口大小分配（北猪南运、西猪东运）
  进口 → 消费大区：按口岸和冷库分布比例【估】
"""
import datetime, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
NS = "PORK"
PERIODS = ["2024", "2025"]
K = range(len(PERIODS))

NATIONAL = {"产量": [5706, 5938], "出栏": [70256, 71973], "进口": [106, 97], "出口": [10, 10]}   # 万吨、万头；出口主要到香港【估】
KG = [NATIONAL["产量"][k] / NATIONAL["出栏"][k] for k in K]   # 每头平均胴体重（吨/头 × 1 万）

REGIONS = {   # 大区：名称, 包含省份
    "HB": ("华北", "北京、天津、河北、山西、内蒙古"),
    "DB": ("东北", "辽宁、吉林、黑龙江"),
    "HD": ("华东", "上海、江苏、浙江、安徽、福建、江西、山东"),
    "HZ": ("华中", "河南、湖北、湖南"),
    "HN": ("华南", "广东、广西、海南"),
    "XN": ("西南", "重庆、四川、贵州、云南、西藏"),
    "XB": ("西北", "陕西、甘肃、青海、宁夏、新疆"),
}
# 各大区占全国猪肉产量的比例【估】（按各省统计年鉴归并，2024、2025 年用同一比例）
PROD_SHARE = {"HB": 0.083, "DB": 0.098, "HD": 0.224, "HZ": 0.222, "HN": 0.100, "XN": 0.229, "XB": 0.044}
# 各大区占全国猪肉消费的比例【估】（常住人口 × 人均消费）
CONS_SHARE = {"HB": 0.120, "DB": 0.065, "HD": 0.315, "HZ": 0.155, "HN": 0.135, "XN": 0.160, "XB": 0.050}

# 养殖企业：节点 → (名称, [各期出栏万头], 布局比例【估】, 说明)
FIRMS = {
    "MY":  ("牧原股份",   [7160, 7798], {"HZ": 0.42, "HB": 0.15, "DB": 0.10, "HD": 0.20, "XB": 0.06, "HN": 0.07},
            "全国最大，约占全国出栏 11%；自繁自养，河南起家，布局华北、东北、山东、安徽；2025 年为商品猪口径（年报）"),
    "WS":  ("温氏股份",   [3018, 4048], {"HN": 0.38, "HD": 0.25, "HZ": 0.15, "XN": 0.12, "HB": 0.05, "DB": 0.02, "XB": 0.03},
            "“公司 + 农户”代养模式，广东起家；2025 年含仔猪 503 万头（年报）"),
    "SBT": ("双胞胎集团", [1770, 2643], {"HD": 0.40, "HZ": 0.25, "HN": 0.15, "XN": 0.12, "HB": 0.05, "DB": 0.03},
            "江西南昌，饲料起家，未上市；出栏为行业排行榜数据"),
    "XXW": ("新希望",     [1652, 1755], {"XN": 0.35, "HD": 0.25, "HB": 0.15, "HZ": 0.10, "HN": 0.10, "DB": 0.05},
            "四川成都，饲料 + 养殖 + 屠宰（年报）"),
    "ZD":  ("正大（中国）", [1150, 1300], {"HD": 0.30, "HB": 0.25, "HZ": 0.15, "XN": 0.10, "DB": 0.10, "HN": 0.10},
            "泰国正大集团在华养殖，未上市；出栏为估算【估】（行业排行榜称超过 1000 万头）"),
    "DK":  ("德康农牧",   [880, 1050],  {"XN": 0.75, "HD": 0.10, "HZ": 0.10, "HN": 0.05},
            "四川，“家庭农场”代养模式，2025 年首次超过 1000 万头（港股上市）；具体数字为估算【估】"),
    "ZB":  ("正邦科技",   [415, 854],   {"HD": 0.60, "HZ": 0.25, "HN": 0.15},
            "江西，2023 年重整后由双胞胎系接手，2025 年出栏翻倍（公告）"),
    "ZL":  ("中粮家佳康", [366, 620],   {"DB": 0.35, "HB": 0.25, "HZ": 0.25, "HD": 0.15},
            "中粮集团旗下（港股），东北、华北、湖北；2025 年 +69%（行业排行榜，具体数字为估算【估】）"),
    "OTL": ("其他大型猪企", None,        {"HN": 0.30, "HZ": 0.30, "XN": 0.15, "HD": 0.15, "HB": 0.05, "DB": 0.05},
            "前 30 名里的其余企业：天邦、海大、扬翔、唐人神、新五丰、广西农垦、巨星、大北农、京基智农、立华等（推算 = 前 30 合计 − 上列）"),
}
TOP30 = [23200, 27700]   # 前 30 家猪企出栏合计（万头）

# 进口：节点 → (名称, 各期占进口比例【估】, 说明)
IMPORTS = {
    "IBR": ("巴西",     [0.24, 0.30], "南美主要来源，2025 年欧盟猪肉反倾销后份额上升"),
    "IES": ("西班牙",   [0.28, 0.25], "欧盟最大对华出口国；2025 年 9 月起对欧盟猪肉征收反倾销保证金"),
    "IEU": ("其他欧盟", [0.20, 0.18], "荷兰、丹麦、法国等"),
    "IUS": ("美国",     [0.08, 0.07], "受中美关税影响波动大"),
    "IOT": ("其他国家", [0.20, 0.20], "加拿大、智利、俄罗斯、英国等"),
}
IMPORT_DEST = {"HD": 0.45, "HN": 0.35, "HB": 0.12, "XN": 0.05, "HZ": 0.03}   # 进口肉到哪个消费大区（口岸、冷库分布）【估】


def main():
    flows, metrics = {}, []
    add = lambda a, b, k, v: flows.setdefault((a, b), [0.0] * len(K)).__setitem__(k, flows[(a, b)][k] + v)
    firms = {f: list(v[1]) if v[1] else None for f, v in FIRMS.items()}
    firms["OTL"] = [TOP30[k] - sum(v[k] for f, v in firms.items() if f != "OTL") for k in K]
    region_prod = {r: [NATIONAL["产量"][k] * PROD_SHARE[r] for k in K] for r in REGIONS}
    big = {r: [0.0] * len(K) for r in REGIONS}
    for f, heads in firms.items():
        for k in K:
            t = heads[k] * KG[k]
            for r, s in FIRMS[f][2].items():
                add(f, r + "P", k, t * s)
                big[r][k] += t * s
    for r in REGIONS:
        for k in K:
            sm = region_prod[r][k] - big[r][k]
            if sm < 0:
                raise SystemExit(f"{REGIONS[r][0]} {PERIODS[k]}：龙头企业布局超过大区产量 {-sm:.0f} 万吨，请调整布局比例")
            add("SM", r + "P", k, sm)
    cons_total = [NATIONAL["产量"][k] + NATIONAL["进口"][k] - NATIONAL["出口"][k] for k in K]
    cons = {r: [cons_total[k] * CONS_SHARE[r] for k in K] for r in REGIONS}
    imp_reg = {r: [NATIONAL["进口"][k] * IMPORT_DEST.get(r, 0) for k in K] for r in REGIONS}
    for i, (name, sh, _) in IMPORTS.items():
        for k in K:
            for r, s in IMPORT_DEST.items():
                add(i, r, k, NATIONAL["进口"][k] * sh[k] * s)
    for k in K:
        avail = {r: region_prod[r][k] - (NATIONAL["出口"][k] if r == "HN" else 0) for r in REGIONS}   # 出口（主要供港）从华南产区走
        add("HNP", "EXO", k, NATIONAL["出口"][k])
        need = {r: cons[r][k] - imp_reg[r][k] for r in REGIONS}
        local = {r: min(avail[r], need[r]) for r in REGIONS}
        surplus = {r: avail[r] - local[r] for r in REGIONS}
        deficit = {r: need[r] - local[r] for r in REGIONS}
        tot_d = sum(deficit.values())
        for r in REGIONS:
            add(r + "P", r, k, local[r])
            for d in REGIONS:
                if surplus[r] > 0 and deficit[d] > 0:
                    add(r + "P", d, k, surplus[r] * deficit[d] / tot_d)

    R1 = lambda v: round(v, 1)
    today = datetime.date.today().isoformat()
    rows = [[a, b, *[R1(x) for x in v]] for (a, b), v in flows.items() if max(v) >= 0.05]
    with open(os.path.join(DATA, "flows.js"), "w", encoding="utf-8") as f:
        f.write("// 流向表：一行 = 一条实物流（单位：万吨胴体重）。列：从, 到, " + ", ".join(PERIODS) + "\n")
        f.write(f"// 由 scripts/build_balance.py 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。口径见脚本开头说明。\n")
        f.write(f"{NS}.flows = [\n" + "".join("  " + json.dumps(r, ensure_ascii=False) + ",\n" for r in rows) + "];\n")
    for fm, heads in firms.items():
        note = FIRMS[fm][3] + "；出栏 " + "、".join(f"{p} {h:.0f} 万头" for p, h in zip(PERIODS, heads))
        metrics.append([fm, "产量", *[R1(heads[k] * KG[k]) for k in K], note])
    metrics.append(["SM", "产量", *[R1(sum(flows.get(("SM", r + "P"), [0] * len(K))[k] for r in REGIONS)) for k in K],
                    "推算 = 全国猪肉产量 − 前 30 家猪企（出栏 × 平均胴体重）"])
    for i, (name, sh, note) in IMPORTS.items():
        metrics.append([i, "产量", *[R1(NATIONAL["进口"][k] * sh[k]) for k in K], "进口量，来源国比例为估算【估】；" + note])
    for r, (name, provs) in REGIONS.items():
        metrics.append([r, "需求", *[R1(v) for v in cons[r]], f"估算：全国消费（产量 + 进口 − 出口）× 人口和人均消费比例 {CONS_SHARE[r]:.1%}；{provs}"])
    metrics.append(["EXO", "需求", *[R1(v) for v in NATIONAL["出口"]], "海关出口，主要供应香港、澳门【估】"])
    with open(os.path.join(DATA, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：万吨胴体重）。列：节点id, 指标, " + ", ".join(PERIODS) + ", 来源/备注\n")
        f.write(f"// 由 scripts/build_balance.py 生成（{today}）。养殖企业和进口的「产量」放在第一层，生产大区不重复计产量。\n")
        f.write(f"// 每头平均胴体重：" + "、".join(f"{p} {KG[k] * 1000:.1f} 公斤" for k, p in enumerate(PERIODS)) + "（全国猪肉产量 ÷ 出栏）\n")
        f.write(f"{NS}.metrics = [\n" + "".join("  " + json.dumps(r, ensure_ascii=False) + ",\n" for r in metrics) + "];\n")
    print(f"完成：data/flows.js（{len(rows)} 条）、data/metrics.js（{len(metrics)} 条）")
    for k, p in enumerate(PERIODS):
        print(f"  {p}：产量 {NATIONAL['产量'][k]}，前 30 家 {TOP30[k] * KG[k]:.0f}（{TOP30[k] / NATIONAL['出栏'][k]:.0%}），其他大型猪企 {firms['OTL'][k]:.0f} 万头")
        print("     大区产量 − 消费：" + "，".join(f"{REGIONS[r][0]} {region_prod[r][k] - cons[r][k]:+.0f}" for r in REGIONS))
        print("     中小养殖户占大区产量：" + "，".join(f"{REGIONS[r][0]} {1 - big[r][k] / region_prod[r][k]:.0%}" for r in REGIONS))


if __name__ == "__main__":
    main()
