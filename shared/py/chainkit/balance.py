"""平衡表引擎（农产品，美国农业部 WASDE 世界供需表口径）：把产区产量/出口、各消费地进口/饲用/国内总消费/期末库存
换算成图谱用的 data/metrics.js（产量、需求、库存）和 data/flows.js（模型估算的流向）。

品种脚本 scripts/build_balance.py 里的设置（大写变量），数字单位都是百万吨，图谱用万吨（× 100）：
    NS, NAME, PERIODS, SOURCE, URL
    WORLD        {"产量": [...], "出口": [...], "国内总消费": [...], "饲用": [...]}，三期依次
    PRODUCERS    {产区节点: (名称, 产量, 出口)}；「其他产区」OTP = 世界 − 列出各国
    HOME         {产区节点: 本国使用流向的消费地节点}
    OTHER_LOCAL  {消费地节点: 本地产量 − 本地出口}：属于「其他产区」、但在本地消费的部分（其余记入其他地区）
    CONSUMERS    {消费地节点: (进口, 饲用, 国内总消费, 期末库存)}；「其他地区」ROW = 世界 − 列出各地
    END_SPLIT    非饲用部分（国内总消费 − 饲用）怎么分到终端节点：{消费地节点 或 "*": {终端节点: [三期比例]}}，比例之和为 1
    FEED_NODE    饲用记到哪个终端节点，默认 "FEED"
    OTP_NOTE, ROW_NOTE  「其他产区」「其他地区」的说明
    SCALE        表格单位 → 百万吨的系数（默认 1；棉花按 480 磅包填写时为 0.217724，白糖按千吨填写时为 0.001）
    NO_END       True = 链条到消费地为止，不画终端用途（如棉花到纺纱厂、白糖到消费地）
    UNIT_NOTE    flows.js 开头写的单位，默认 "万吨"
流向口径（模型估算）：
  产区 → 出口 = 该国出口量；产区 → 本国使用 = 产量 − 出口（含库存变化）
  出口 → 各进口地 = 各地进口量，剩余记入「其他地区」
  本国使用 → 本国（OTHER_LOCAL 记入本地，其余产区记入其他地区）
  消费地 → 终端：饲用 → 饲料；国内总消费 − 饲用 按 END_SPLIT 分成食用、工业、燃料乙醇等
"""
import datetime, json, os
from .common import load_cfg

W = lambda v: None if v is None else round(v * 100, 1)   # 百万吨 → 万吨


def main(g):
    C = load_cfg(g, {"FEED_NODE": "FEED", "OTHER_LOCAL": {}, "END_SPLIT": {}, "OTP_NOTE": "推算 = 世界产量 − 上列各国", "ROW_NOTE": "推算 = 世界国内总消费 − 上列各地",
                     "SCALE": 1.0, "NO_END": False, "UNIT_NOTE": "万吨"})
    sc = lambda vals: [None if v is None else v * C.SCALE for v in vals]
    C["WORLD"] = {k: sc(v) for k, v in C.WORLD.items()}
    C["PRODUCERS"] = {p: (v[0], sc(v[1]), sc(v[2])) for p, v in C.PRODUCERS.items()}
    C["CONSUMERS"] = {c: tuple(sc(x) for x in v) for c, v in C.CONSUMERS.items()}
    C["OTHER_LOCAL"] = {c: sc(v) for c, v in C.OTHER_LOCAL.items()}
    data = os.path.join(C.ROOT, "data")
    n = len(C.PERIODS)
    K = range(n)
    WORLD = C.WORLD
    prod = {p: v[1] for p, v in C.PRODUCERS.items()}
    exp = {p: v[2] for p, v in C.PRODUCERS.items()}
    prod["OTP"] = [WORLD["产量"][k] - sum(v[k] for v in prod.values()) for k in K]
    exp["OTP"] = [WORLD["出口"][k] - sum(v[k] for v in exp.values()) for k in K]
    imp = {c: v[0] for c, v in C.CONSUMERS.items()}
    feed = {c: v[1] for c, v in C.CONSUMERS.items()}
    dom = {c: v[2] for c, v in C.CONSUMERS.items()}
    inv = {c: v[3] for c, v in C.CONSUMERS.items()}
    imp["ROW"] = [WORLD["出口"][k] - sum(v[k] for v in imp.values()) for k in K]   # 让出口 = 进口：剩余记入其他地区
    feed["ROW"] = [WORLD.get("饲用", [0.0] * n)[k] - sum(v[k] for v in feed.values()) for k in K]
    dom["ROW"] = [WORLD["国内总消费"][k] - sum(v[k] for v in dom.values()) for k in K]

    flows = []
    row = lambda a, b, vals: flows.append([a, b] + [W(v) for v in vals])
    for p in prod:
        row(p, "EXP", exp[p])
        row(p, "HOM", [prod[p][k] - exp[p][k] for k in K])
    for c in imp:
        row("EXP", c, imp[c])
    homes = {}
    for p in prod:
        c = C.HOME.get(p, "ROW")
        homes.setdefault(c, [0.0] * n)
        for k in K:
            homes[c][k] += prod[p][k] - exp[p][k]
    for c, vals in C.OTHER_LOCAL.items():
        homes[c] = [homes.get(c, [0.0] * n)[k] + vals[k] for k in K]
        for k in K:
            homes["ROW"][k] -= vals[k]
    for c, vals in homes.items():
        row("HOM", c, vals)
    for c in ([] if C.NO_END else dom):
        row(c, C.FEED_NODE, feed[c])
        split = C.END_SPLIT.get(c) or C.END_SPLIT.get("*") or {"FOOD": [1.0] * n}
        for node, sh in split.items():
            row(c, node, [max(0.0, dom[c][k] - feed[c][k]) * sh[k] for k in K])

    today = datetime.date.today().isoformat()
    ns = C.NS
    with open(os.path.join(data, "flows.js"), "w", encoding="utf-8") as f:
        f.write(f"// 流向表：一行 = 一条实物流（单位：{C.UNIT_NOTE}）。列：从, 到, " + ", ".join(C.PERIODS) + "\n")
        f.write(f"// 由 scripts/build_balance.py 根据 {C.SOURCE} 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。\n")
        f.write("// 口径：产区产量/出口、各地进口/饲用/国内总消费为 WASDE 数据；产区 → 进口地的分配、非饲用部分的用途拆分为模型估算。\n")
        f.write("// 有 UN Comtrade 贸易数据（data/trade.js）的年度，页面默认用贸易数据画 产区 → 消费地。\n")
        f.write(f"{ns}.flows = [\n")
        for r in flows:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")
    m = []
    for p in prod:
        m.append([p, "产量"] + [W(v) for v in prod[p]] + [(C.PROD_NOTE or "WASDE") if p != "OTP" else C.OTP_NOTE])
    for c in dom:
        m.append([c, "需求"] + [W(v) for v in dom[c]] + [(C.DOM_NOTE or "WASDE 国内总消费（饲用 + 食用/种用/工业）") if c != "ROW" else C.ROW_NOTE])
    for c in inv:
        if any(v is not None for v in inv[c]):
            m.append([c, "库存"] + [W(v) for v in inv[c]] + [C.STOCK_NOTE or "WASDE 期末库存"])
    with open(os.path.join(data, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：万吨）\n")
        f.write("// 列：节点id, 指标, " + ", ".join(C.PERIODS) + ", 来源/备注\n")
        f.write(f"// 由 scripts/build_balance.py 根据 {C.SOURCE} 生成（{today}）。年度为美国农业部的国际市场年度。\n")
        f.write(f"// {C.URL}\n")
        f.write(f"{ns}.metrics = [\n")
        for r in m:
            f.write("  " + json.dumps(r, ensure_ascii=False) + ",\n")
        f.write("];\n")
    print(f"完成：data/flows.js（{len(flows)} 条）、data/metrics.js（{len(m)} 条）")
    for k, p in enumerate(C.PERIODS):
        print(f"  {p}：世界产量 {W(WORLD['产量'][k])} 万吨，其他产区 {W(prod['OTP'][k])}，其他地区进口 {W(imp['ROW'][k])}、消费 {W(dom['ROW'][k])}")
