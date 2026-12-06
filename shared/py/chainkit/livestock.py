"""中国畜禽平衡表引擎（猪肉、鸡肉）：养殖主体（龙头企业、中小养殖户）和进口 → 消费大区。
内部先按「养殖主体 → 生产大区 → 消费大区」推算跨区调运，输出时合并掉生产大区这一层。
换算成图谱用的 data/metrics.js 和 data/flows.js（万吨胴体重）。

品种脚本 scripts/build_balance.py 里的设置（大写变量）：
    NS, PERIODS
    NATIONAL     {"产量": [万吨], "进口": [万吨], "出口": [万吨]}
    REGIONS      {大区: (名称, 包含省份)}；生产大区节点 = 大区 + "P"，消费大区节点 = 大区
    PROD_SHARE   {大区: 占全国产量比例}；CONS_SHARE {大区: 占全国消费比例}
    FIRMS        {节点: (名称, [各期产量 万吨], {大区: 布局比例}, 说明)}；产量为 None 的一家 = OTHER_FIRMS 合计 − 其余企业
    OTHER_FIRMS  可选：(节点, [各期合计 万吨])，如前 30 家猪企合计，用来推算「其他大型企业」
    SMALL        中小养殖户节点 id 和说明：(节点, 说明)；= 大区产量 − 龙头企业
    IMPORTS      {节点: (名称, [各期占进口比例], 说明)}；IMPORT_DEST {消费大区: 比例}
    EXPORT       (出口节点, {生产大区: 比例}, 说明)
    HEADER       写在 flows.js / metrics.js 开头的额外说明行（list）
流向口径（模型估算）：
  养殖主体 → 生产大区：按布局比例；中小养殖户 = 大区产量 − 龙头企业
  出口从生产大区按比例走；生产大区先满足本区消费（扣除进口），余量按各缺口区的缺口大小分配
  进口 → 消费大区：按 IMPORT_DEST
"""
import datetime, json, os
from .common import load_cfg


def main(g):
    C = load_cfg(g, {"OTHER_FIRMS": None, "HEADER": [], "EXPORT": None})
    K = range(len(C.PERIODS))
    N, R = C.NATIONAL, C.REGIONS
    flows, metrics = {}, []

    def add(a, b, k, v):
        flows.setdefault((a, b), [0.0] * len(K))[k] += v

    firms = {f: list(v[1]) if v[1] else None for f, v in C.FIRMS.items()}
    if C.OTHER_FIRMS:
        oid, tot = C.OTHER_FIRMS
        firms[oid] = [tot[k] - sum(v[k] for f, v in firms.items() if f != oid) for k in K]
    rprod = {r: [N["产量"][k] * C.PROD_SHARE[r] for k in K] for r in R}
    big = {r: [0.0] * len(K) for r in R}
    for f, t in firms.items():
        for k in K:
            for r, s in C.FIRMS[f][2].items():
                add(f, r + "P", k, t[k] * s)
                big[r][k] += t[k] * s
    sid, snote = C.SMALL
    for r in R:
        for k in K:
            sm = rprod[r][k] - big[r][k]
            if sm < 0:
                raise SystemExit(f"{R[r][0]} {C.PERIODS[k]}：龙头企业布局超过大区产量 {-sm:.0f} 万吨，请调整布局比例")
            add(sid, r + "P", k, sm)
    cons_total = [N["产量"][k] + N["进口"][k] - N["出口"][k] for k in K]
    cons = {r: [cons_total[k] * C.CONS_SHARE[r] for k in K] for r in R}
    imp_reg = {r: [N["进口"][k] * C.IMPORT_DEST.get(r, 0) for k in K] for r in R}
    for i, (_, sh, _) in C.IMPORTS.items():
        for k in K:
            for r, s in C.IMPORT_DEST.items():
                add(i, r, k, N["进口"][k] * sh[k] * s)
    eid, esrc, enote = C.EXPORT or (None, {}, "")
    for k in K:
        avail = {r: rprod[r][k] - N["出口"][k] * esrc.get(r, 0) for r in R}
        for r, s in esrc.items():
            add(r + "P", eid, k, N["出口"][k] * s)
        need = {r: cons[r][k] - imp_reg[r][k] for r in R}
        local = {r: min(avail[r], need[r]) for r in R}
        surplus = {r: avail[r] - local[r] for r in R}
        deficit = {r: need[r] - local[r] for r in R}
        tot_d = sum(deficit.values()) or 1
        for r in R:
            add(r + "P", r, k, local[r])
            for d in R:
                if surplus[r] > 0 and deficit[d] > 0:
                    add(r + "P", d, k, surplus[r] * deficit[d] / tot_d)

    small = [sum(flows.get((sid, r + "P"), [0] * len(K))[k] for r in R) for k in K]
    # 不画生产大区这一层：把「养殖主体 → 生产大区 → 消费大区」按各生产大区的去向比例合并成「养殖主体 → 消费大区」
    direct = {}
    for (a, b), v in flows.items():
        if b.endswith("P") and b[:-1] in R:
            outs = {c: w for (x, c), w in flows.items() if x == b}
            for k in K:
                tot = sum(w[k] for w in outs.values())
                for c, w in outs.items():
                    if tot > 0:
                        direct.setdefault((a, c), [0.0] * len(K))[k] += v[k] * w[k] / tot
        elif not (a.endswith("P") and a[:-1] in R):
            direct.setdefault((a, b), [0.0] * len(K))
            direct[(a, b)] = [x + y for x, y in zip(direct[(a, b)], v)]
    flows = direct

    R1 = lambda v: round(v, 1)
    today = datetime.date.today().isoformat()
    data = os.path.join(C.ROOT, "data")
    rows = [[a, b, *[R1(x) for x in v]] for (a, b), v in flows.items() if max(v) >= 0.05]
    head = [f"// 由 scripts/build_balance.py 推算生成（{today}），想改数字请改脚本顶部的表格后重跑。口径见脚本开头说明。"] + [f"// {h}" for h in C.HEADER]
    with open(os.path.join(data, "flows.js"), "w", encoding="utf-8") as f:
        f.write("// 流向表：一行 = 一条实物流（单位：万吨胴体重）。列：从, 到, " + ", ".join(C.PERIODS) + "\n" + "\n".join(head) + "\n")
        f.write(f"{C.NS}.flows = [\n" + "".join("  " + json.dumps(r, ensure_ascii=False) + ",\n" for r in rows) + "];\n")
    for fm, t in firms.items():
        metrics.append([fm, "产量", *[R1(x) for x in t], C.FIRMS[fm][3]])
    metrics.append([sid, "产量", *[R1(v) for v in small], snote])
    for i, (_, sh, note) in C.IMPORTS.items():
        metrics.append([i, "产量", *[R1(N["进口"][k] * sh[k]) for k in K], "进口量，来源国比例见说明；" + note])
    for r, (name, provs) in R.items():
        metrics.append([r, "需求", *[R1(v) for v in cons[r]], f"估算：全国消费（产量 + 进口 − 出口）× 人口和人均消费比例 {C.CONS_SHARE[r]:.1%}；{provs}"])
    if eid:
        metrics.append([eid, "需求", *[R1(v) for v in N["出口"]], enote])
    with open(os.path.join(data, "metrics.js"), "w", encoding="utf-8") as f:
        f.write("// 指标表：一行 = 某节点某指标在各期的数值（单位：万吨胴体重）。列：节点id, 指标, " + ", ".join(C.PERIODS) + ", 来源/备注\n" + "\n".join(head) + "\n")
        f.write(f"{C.NS}.metrics = [\n" + "".join("  " + json.dumps(r, ensure_ascii=False) + ",\n" for r in metrics) + "];\n")
    print(f"完成：data/flows.js（{len(rows)} 条）、data/metrics.js（{len(metrics)} 条）")
    for k, p in enumerate(C.PERIODS):
        lead = sum(t[k] for t in firms.values())
        print(f"  {p}：产量 {N['产量'][k]}，龙头企业合计 {lead:.0f}（{lead / N['产量'][k]:.0%}）" + (f"，{C.FIRMS[C.OTHER_FIRMS[0]][0]} {firms[C.OTHER_FIRMS[0]][k]:.0f}" if C.OTHER_FIRMS else ""))
        print("     大区产量 − 消费：" + "，".join(f"{R[r][0]} {rprod[r][k] - cons[r][k]:+.0f}" for r in R))
        print("     中小养殖户占大区产量：" + "，".join(f"{R[r][0]} {1 - big[r][k] / rprod[r][k]:.0%}" for r in R))
