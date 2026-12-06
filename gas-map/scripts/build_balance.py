#!/usr/bin/env python3
"""
天然气供需表 → 图谱数据生成脚本

作用：把下面表格里各国天然气产量、管道和 LNG 进出口、消费（十亿立方米，bcm），
      换算成图谱用的 data/metrics.js 和 data/flows.js。有新数据时改表格，运行一次：
    python scripts/build_balance.py
只用 Python 自带库。
链条：产区 → 管道出口 / LNG 出口 / 本国使用 → 消费地（到城市燃气、电厂、工业用户之前的一次消费为止）。
数据来源：
  2025：能源研究院（Energy Institute）《世界能源统计年鉴 2026》：美国产量 1074、消费 913，俄罗斯产量 609、消费 480，
        伊朗产量 265，中国产量 264、消费 442（LNG 进口 90.8、管道进口 77.8），世界产量 4197、消费 4186；
        美国 LNG 出口 147（占全球 25.5%）；欧盟 LNG 进口中美国 81.6、俄罗斯 20.3，管道进口中挪威 86（占 66%）。
        其余国家按 2024 年统计年鉴和行业数据估算【估】。
  2026F：国际能源署 2026 年 10-11 月《全球天然气安全评估》和第四季度天然气市场报告：霍尔木兹海峡航运中断，
        卡塔尔、阿联酋 3-10 月 LNG 装船减少 60 bcm 以上；全球 LNG 供应减少约 20 bcm（−3%），北美、非洲增产抵消约三分之二；
        全球需求减少约 65 bcm（−1.5%）：中东 −10%、欧洲 −3%、亚太 −1.5%、非洲 +5%。各国数字为按此分摊的估算【估】。
  2027F：按海峡航运逐步恢复、北美新项目（Golden Pass、Corpus Christi 三期、CP2 一期、LNG Canada）投产估算【估】。
流向口径（模型估算）：
  产区 → 管道出口 / LNG 出口 = 该国出口量；产区 → 本国使用 = 产量 − 出口
  管道出口 → 各消费地 = 各地管道进口量；LNG 出口 → 各消费地 = 各地 LNG 进口量；不足部分记入「其他地区」
  本国使用 → 本国消费地（没有单列消费地的产区记入其他地区）
"""
import datetime, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
NS = "GAS"
PERIODS = ["2025", "2026F", "2027F"]
K = range(3)

WORLD = {"产量": [4197, 4135, 4215], "消费": [4186, 4121, 4190], "管道": [575, 570, 575], "LNG": [575, 555, 635]}
# 产区：节点 → (名称, 产量, 管道出口, LNG 出口)，bcm
PRODUCERS = {
    "USP": ("美国",       [1074, 1110, 1140], [85, 88, 90],  [147, 177, 205]),
    "RUP": ("俄罗斯",     [609, 600, 605],    [90, 88, 90],  [44, 45, 48]),
    "IRP": ("伊朗",       [265, 245, 255],    [15, 12, 14],  [0, 0, 0]),
    "CNP": ("中国",       [264, 275, 285],    [0, 0, 0],     [0, 0, 0]),
    "CAP": ("加拿大",     [205, 212, 218],    [85, 84, 84],  [4, 14, 18]),
    "QAP": ("卡塔尔",     [181, 128, 165],    [20, 20, 20],  [106, 52, 88]),
    "AUP": ("澳大利亚",   [150, 149, 150],    [0, 0, 0],     [105, 104, 105]),
    "NOP": ("挪威",       [126, 124, 122],    [112, 110, 108], [5, 5, 5]),
    "SAP": ("沙特",       [117, 110, 118],    [0, 0, 0],     [0, 0, 0]),
    "DZP": ("阿尔及利亚", [96, 97, 97],       [33, 34, 34],  [14, 15, 15]),
    "TMP": ("土库曼斯坦", [78, 80, 82],       [40, 42, 43],  [0, 0, 0]),
    "MYP": ("马来西亚",   [73, 73, 73],       [0, 0, 0],     [36, 37, 37]),
    "AEP": ("阿联酋",     [58, 52, 57],       [0, 0, 0],     [7, 3, 7]),
    # 进口国的本国产量（全部本国使用）
    "EUP": ("欧盟",       [33, 31, 30],       [0, 0, 0],     [0, 0, 0]),
    "UKP": ("英国",       [31, 29, 27],       [0, 0, 0],     [0, 0, 0]),
    "INP": ("印度",       [34, 35, 36],       [0, 0, 0],     [0, 0, 0]),
    "MXP": ("墨西哥",     [20, 19, 19],       [0, 0, 0],     [0, 0, 0]),
}
HOME = {"USP": "US", "RUP": "RU", "IRP": "IR", "CNP": "CN", "CAP": "CA", "SAP": "SA", "NOP": "ROW", "QAP": "ROW", "AUP": "ROW",
        "DZP": "ROW", "TMP": "ROW", "MYP": "ROW", "AEP": "ROW", "EUP": "EU", "UKP": "UK", "INP": "IN", "MXP": "MX", "OTP": "ROW"}
PROD_NOTE = {
    "USP": "统计年鉴 2026：1074；页岩气，LNG 出口全球第一（147，占 25.5%），管道出口墨西哥为主",
    "RUP": "统计年鉴 2026：609；管道出口中国（西伯利亚力量约 38）、土耳其和经土耳其流到南欧、独联体【估】；对欧盟除土耳其流外基本停止；LNG 出口亚马尔等",
    "IRP": "统计年鉴 2026：265；主要自用，管道出口土耳其、伊拉克；2026 年受海湾冲突影响",
    "CNP": "统计年鉴 2026：264；四川页岩气、鄂尔多斯致密气、塔里木",
    "CAP": "管道出口美国为主；LNG Canada 2025 年中投产，2026 年爬坡【估】",
    "QAP": "LNG 出口约 1.06 亿立方米级（2025）；2026 年霍尔木兹海峡航运中断，3-10 月卡塔尔和阿联酋装船减少 60 bcm 以上（国际能源署）【估】",
    "AUP": "LNG 出口约 105，与卡塔尔、美国并列前三【估】",
    "NOP": "几乎全部经管道出口欧盟和英国（欧盟管道进口中挪威 86，统计年鉴 2026）",
    "SAP": "全部自用，用于发电和石化【估】",
    "DZP": "管道出口意大利、西班牙，LNG 出口欧洲【估】",
    "TMP": "管道出口中国（中亚管道约 33）为主【估】",
    "MYP": "LNG 出口日本、中国、韩国【估】",
    "AEP": "LNG 出口经霍尔木兹海峡，2026 年受阻【估】",
    "EUP": "荷兰格罗宁根 2024 年关闭，罗马尼亚、意大利、丹麦等，逐年下降【估】",
    "UKP": "北海，逐年下降【估】",
    "INP": "孟买高地、KG 盆地【估】",
    "MXP": "墨西哥石油公司伴生气为主，逐年下降【估】",
}
# 消费地：节点 → (名称, 消费, 管道进口, LNG 进口)，bcm
CONSUMERS = {
    "US": ("美国",   [913, 925, 935], [85, 84, 84], [0, 0, 0]),
    "CN": ("中国",   [442, 440, 458], [78, 86, 90], [91, 72, 82]),
    "EU": ("欧盟",   [330, 320, 325], [130, 128, 128], [145, 142, 152]),
    "RU": ("俄罗斯", [480, 475, 478], [0, 0, 0],   [0, 0, 0]),
    "IR": ("伊朗",   [255, 232, 245], [5, 5, 5],   [0, 0, 0]),
    "CA": ("加拿大", [124, 126, 127], [7, 7, 7],   [0, 0, 0]),
    "SA": ("沙特",   [117, 110, 118], [0, 0, 0],   [0, 0, 0]),
    "JP": ("日本",   [88, 85, 85],    [0, 0, 0],   [89, 86, 86]),
    "KR": ("韩国",   [62, 60, 61],    [0, 0, 0],   [63, 61, 62]),
    "IN": ("印度",   [72, 68, 74],    [0, 0, 0],   [38, 31, 37]),
    "MX": ("墨西哥", [95, 97, 99],    [75, 78, 80], [3, 3, 3]),
    "TR": ("土耳其", [55, 54, 55],    [40, 40, 40], [15, 14, 15]),
    "UK": ("英国",   [62, 60, 60],    [25, 25, 25], [18, 18, 19]),
    "TW": ("台湾地区", [30, 30, 31],  [0, 0, 0],   [30, 30, 31]),
}
CONS_NOTE = {
    "US": "统计年鉴 2026：913；发电约四成",
    "CN": "统计年鉴 2026：442；进口占 37%（LNG 90.8、管道 77.8）；2026 年 LNG 现货贵，进口减少、管道和国产增加【估】",
    "EU": "约 330（2025）；LNG 进口中美国 81.6（56%）、俄罗斯 20.3，管道进口中挪威 86（66%）；2026 年需求 −3%（国际能源署），储气库为 2013 年以来最低【估】",
    "RU": "统计年鉴 2026：480",
    "IR": "中东 2026 年需求 −10%（国际能源署）【估】",
    "JP": "全部靠 LNG；发电、城市燃气【估】",
    "KR": "全部靠 LNG【估】",
    "IN": "进口约占 53%（统计年鉴 2026）；对价格敏感，2026 年高价时减少进口、转用煤和其他燃料【估】",
    "MX": "管道进口几乎全部来自美国【估】",
    "TR": "管道来自俄罗斯（土耳其流）、阿塞拜疆、伊朗【估】",
    "UK": "管道主要来自挪威；经海底管道向欧盟转出口约 10 bcm，所以图上显示过剩【估】",
    "TW": "全部靠 LNG【估】",
}
W = lambda v: round(v, 1)


def main():
    prod = {p: v[1] for p, v in PRODUCERS.items()}
    pipe = {p: v[2] for p, v in PRODUCERS.items()}
    lng = {p: v[3] for p, v in PRODUCERS.items()}
    prod["OTP"] = [WORLD["产量"][k] - sum(v[k] for v in prod.values()) for k in K]
    pipe["OTP"] = [WORLD["管道"][k] - sum(v[k] for v in pipe.values()) for k in K]
    lng["OTP"] = [WORLD["LNG"][k] - sum(v[k] for v in lng.values()) for k in K]
    cons = {c: v[1] for c, v in CONSUMERS.items()}
    pimp = {c: v[2] for c, v in CONSUMERS.items()}
    limp = {c: v[3] for c, v in CONSUMERS.items()}
    cons["ROW"] = [WORLD["消费"][k] - sum(v[k] for v in cons.values()) for k in K]
    pimp["ROW"] = [WORLD["管道"][k] - sum(v[k] for v in pimp.values()) for k in K]
    limp["ROW"] = [WORLD["LNG"][k] - sum(v[k] for v in limp.values()) for k in K]
    flows = []
    row = lambda a, b, vals: flows.append([a, b] + [W(v) for v in vals]) if max(vals) > 0.05 else None
    for p in prod:
        row(p, "PIPE", pipe[p])
        row(p, "LNG", lng[p])
        row(p, "HOM", [prod[p][k] - pipe[p][k] - lng[p][k] for k in K])
    for c in cons:
        row("PIPE", c, pimp[c])
        row("LNG", c, limp[c])
    homes = {}
    for p in prod:
        h = HOME[p]
        homes.setdefault(h, [0.0] * 3)
        for k in K:
            homes[h][k] += prod[p][k] - pipe[p][k] - lng[p][k]
    for h, v in homes.items():
        row("HOM", h, v)
    today = datetime.date.today().isoformat()
    with open(os.path.join(DATA, "flows.js"), "w", encoding="utf-8") as f:
        f.write("// 流向表：一行 = 一条实物流（单位：十亿立方米 bcm）。列：从, 到, " + ", ".join(PERIODS) + "\n")
        f.write(f"// 由 scripts/build_balance.py 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。口径见脚本开头说明。\n")
        f.write(f"{NS}.flows = [\n" + "".join("  " + json.dumps(r, ensure_ascii=False) + ",\n" for r in flows) + "];\n")
    m = []
    for p in prod:
        note = PROD_NOTE.get(p, "推算 = 世界产量 − 上列各国（土库曼斯坦以外的中亚、阿塞拜疆、印尼、埃及、尼日利亚、阿根廷、英国、荷兰等）")
        m.append([p, "产量", *[W(x) for x in prod[p]], note])
    for c in cons:
        note = CONS_NOTE.get(c, "推算 = 世界消费 − 上列各地（东南亚、南亚、中东其他、南美、非洲、中亚独联体等）")
        m.append([c, "需求", *[W(x) for x in cons[c]], note])
    with open(os.path.join(DATA, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：十亿立方米 bcm）。列：节点id, 指标, " + ", ".join(PERIODS) + ", 来源/备注\n")
        f.write(f"// 由 scripts/build_balance.py 生成（{today}）。消费地的缺口 ≈ 储气库变化和统计差。\n")
        f.write("// 能源研究院《世界能源统计年鉴 2026》：https://www.energyinst.org/statistical-review\n")
        f.write("// 国际能源署《全球天然气安全评估 2026》：https://www.iea.org/reports/global-gas-security-review-2026\n")
        f.write(f"{NS}.metrics = [\n" + "".join("  " + json.dumps(r, ensure_ascii=False) + ",\n" for r in m) + "];\n")
    print(f"完成：data/flows.js（{len(flows)} 条）、data/metrics.js（{len(m)} 条）")
    for k, p in enumerate(PERIODS):
        print(f"  {p}：其他产区 产量 {prod['OTP'][k]:.0f}、管道 {pipe['OTP'][k]:.0f}、LNG {lng['OTP'][k]:.0f}；其他地区 消费 {cons['ROW'][k]:.0f}、管道进口 {pimp['ROW'][k]:.0f}、LNG 进口 {limp['ROW'][k]:.0f}")
        gaps = {c: (homes.get(c, [0] * 3)[k] + pimp[c][k] + limp[c][k]) - cons[c][k] for c in cons}
        print("     到货 − 消费：" + "，".join(f"{CONSUMERS[c][0] if c in CONSUMERS else '其他'} {g:+.0f}" for c, g in gaps.items()))


if __name__ == "__main__":
    main()
