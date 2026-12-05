"""进出口引擎：从联合国 Comtrade 下载年度分国别进出口，汇总成图谱节点之间的流向，写入品种的 data/trade.js。

品种脚本里需要的设置（大写变量）：
    NAME, NS         中文品种名、数据文件的全局变量名
    CMDS             HS 税号，逗号分隔，如 "1201" 或 "2603,7402,7403"
    CMDS_NOTE        写进 trade.js 开头的说明，如 "税号：1201 大豆；单位：万吨（净重）。"
    PRODUCER         {出口国编码: 产区节点}；不在表里的归入「其他产区」OTP
    IMPORTER         {进口国编码: 消费地节点}
    IMPORT_GROUPS    进口报告国分组（每组 × 伙伴数 × 税号数 要 < 500 行，免费接口一次最多 500 行）
可选：
    OTHER_PRODUCERS  {编码: 名称}：单独请求、计入「其他产区」的出口国
    HOME             {产区节点: 本国消费地节点}：本国「进口自本国」（复进口）不计
    EXPORTERS        出口报告国，默认 PRODUCER + OTHER_PRODUCERS
    EXPORT_GROUP_SIZE  出口报告国每组几个（0 = 一次请求）
    EXPORT_DETAIL    是否下载出口国报告的分目的地数据（exportsTo，比例口径用），默认 True
    QTY              函数 (Comtrade 一行, 净重千克) → 计入的「千克」（如铜按金额折算含铜量）；默认用净重
    KG_TO_UNIT       千克 → 页面单位，默认 1e-7（万吨）
    UNIT_LABEL       单位名称，默认 "万吨"
    FILL_TOTAL_FROM_VALUE  进口国合计行只有金额没有重量时，按已列伙伴的平均单价折算（原油用；默认关）
"""
import argparse, csv, datetime, json, os, time, urllib.error, urllib.parse, urllib.request
from .common import load_cfg, file_age_days, soft_run

PREVIEW = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
KEYED = "https://comtradeapi.un.org/data/v1/get/C/A/HS"
EU27 = [40, 56, 100, 191, 196, 203, 208, 233, 246, 251, 276, 300, 348, 372, 381, 428, 440, 442, 470, 528, 616, 620, 642, 703, 705, 724, 752]
DEFAULTS = {"OTHER_PRODUCERS": {}, "HOME": {}, "EXPORT_GROUP_SIZE": 0, "EXPORT_DETAIL": True, "QTY": None, "KG_TO_UNIT": 1e-7, "UNIT_LABEL": "万吨", "CMDS_NOTE": "", "FILL_TOTAL_FROM_VALUE": False}
C = None
TRIES = 5


def fetch(params, key):
    url = (KEYED if key else PREVIEW) + "?" + urllib.parse.urlencode(params)
    headers = {"User-Agent": C.UA}
    if key:
        headers["Ocp-Apim-Subscription-Key"] = key
    for i in range(TRIES):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                body = json.loads(r.read().decode("utf-8"))
            rows = body.get("data") or []
            if len(rows) >= 500 and not key:
                print("  ⚠ 返回 500 行，可能被截断；建议申请免费密钥后用 --key 重跑")
            return rows
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "ignore")[:200]
            if e.code in (429, 500, 502, 503, 504):
                wait = 3 * (i + 1)
                print(f"  服务器忙（{e.code}），{wait} 秒后重试…")
                time.sleep(wait)
                continue
            raise SystemExit(f"请求失败 HTTP {e.code}：{msg}\n{url}")
        except (urllib.error.URLError, TimeoutError) as e:
            wait = 3 * (i + 1)
            print(f"  网络错误（{e}），{wait} 秒后重试…")
            time.sleep(wait)
    raise SystemExit("多次重试仍失败，请检查网络后再试。")


def weight_kg(r):
    w = r.get("netWgt")
    if w in (None, 0) and r.get("qtyUnitCode") == 8:   # 8 = kg
        w = r.get("qty")
    return float(w or 0)


def is_total_row(r):
    """只保留合计口径（第二伙伴=全部、海关程序=全部、运输方式=全部），避免重复计算。"""
    return r.get("partner2Code") in (0, None) and r.get("customsCode") in ("C00", None) and r.get("motCode") in (0, None)


VALUE = {}   # (报告国, 伙伴, 税号, 流向) → 美元，用于补缺失的重量


def collect(rows):
    """(报告国, 伙伴, 税号, 流向) → 千克；同一键出现多次时取最大值，防止重复。"""
    out = {}
    for r in rows:
        if not is_total_row(r):
            continue
        k = (r.get("reporterCode"), r.get("partnerCode"), str(r.get("cmdCode")), r.get("flowCode"))
        kg = weight_kg(r)
        out[k] = max(out.get(k, 0), C.QTY(r, kg) if C.QTY else kg)
        VALUE[k] = max(VALUE.get(k, 0), float(r.get("primaryValue") or 0))
    return out


def build_year(year, key, raw_rows):
    common = {"period": str(year), "cmdCode": C.CMDS, "partner2Code": 0, "customsCode": "C00", "motCode": 0}
    partners = list(C.PRODUCER) + list(C.OTHER_PRODUCERS) + [0]   # 0 = 全世界合计
    imp = {}
    for grp in C.IMPORT_GROUPS:
        print(f"  {year} 进口：报告国 {grp[:3]}… 共 {len(grp)} 个")
        rows = fetch({**common, "reporterCode": ",".join(map(str, grp)), "partnerCode": ",".join(map(str, partners)), "flowCode": "M"}, key)
        raw_rows += rows
        imp.update(collect(rows))
        time.sleep(1.5)
    exp = {}
    n = C.EXPORT_GROUP_SIZE or len(C.EXPORTERS)
    for grp in [C.EXPORTERS[i:i + n] for i in range(0, len(C.EXPORTERS), n)]:
        print(f"  {year} 出口" + ("（分目的地）" if C.EXPORT_DETAIL else "") + f"：报告国 {grp}")
        par = ",".join(map(str, [0] + list(C.IMPORTER))) if C.EXPORT_DETAIL else "0"
        rows = fetch({**common, "reporterCode": ",".join(map(str, grp)), "partnerCode": par, "flowCode": "X"}, key)
        raw_rows += rows
        exp.update(collect(rows))
        time.sleep(1.5)

    flows, covered, by_rep, by_val = {}, set(), {}, {}
    for (rep, par, cmd, fl), kg in imp.items():
        if fl != "M" or rep not in C.IMPORTER:
            continue
        by_rep.setdefault(rep, {}).setdefault(par, 0)
        by_rep[rep][par] += kg
        by_val.setdefault(rep, {}).setdefault(par, 0)
        by_val[rep][par] += VALUE.get((rep, par, cmd, fl), 0)
    for rep, parts in by_rep.items():
        dest = C.IMPORTER[rep]
        total = parts.get(0, 0)
        # FILL_TOTAL_FROM_VALUE：有的年份合计行只有金额没有重量（如中国 2025 年原油）：按已列伙伴的平均单价把金额折成重量，
        # 否则未单列伙伴（含转口）的进口会被漏掉
        vals = by_val.get(rep, {})
        if C.FILL_TOTAL_FROM_VALUE and not total and vals.get(0):
            kg_l = sum(kg for p, kg in parts.items() if p and vals.get(p))
            val_l = sum(v for p, v in vals.items() if p and parts.get(p))
            if kg_l and val_l:
                total = vals[0] * kg_l / val_l
                print(f"  {year} 报告国 {rep} 合计重量缺失，按金额折算：{total / 1e9:.2f} 百万吨")
        listed = 0
        for p, kg in parts.items():
            if p == 0:
                continue
            src = C.PRODUCER.get(p, "OTP")
            if C.HOME.get(src) == dest:   # 本国「进口自本国」（复进口）不计
                continue
            flows[(src, dest)] = flows.get((src, dest), 0) + kg
            listed += kg
        rest = total - listed   # 未列出伙伴（含转口地）的进口
        if rest > 0:
            flows[("OTP", dest)] = flows.get(("OTP", dest), 0) + rest
        if total > 0 or listed > 0:
            covered.add(dest)
    exports, exports_to = {}, {}
    for (rep, p, cmd, fl), kg in exp.items():
        if fl != "X":
            continue
        node = C.PRODUCER.get(rep, "OTP")
        if p == 0:
            exports[node] = exports.get(node, 0) + kg
        elif p in C.IMPORTER and C.HOME.get(node) != C.IMPORTER[p]:
            k = (node, C.IMPORTER[p])
            exports_to[k] = exports_to.get(k, 0) + kg
    return flows, exports, covered, exports_to


def run(a):
    print("UN Comtrade：" + ("使用密钥接口" if a.key else "使用公开预览接口（无密钥）"))
    U = C.KG_TO_UNIT
    raw_rows, imports, exports, exports_to, coverage = [], [], [], [], {}
    for y in a.years:
        flows, exp, cov, exp_to = build_year(y, a.key, raw_rows)
        if not flows:
            print(f"  {y} 年没有数据（可能尚未发布），跳过")
            continue
        coverage[str(y)] = sorted(cov)
        imports += [[str(y), s, d, round(kg * U, 2)] for (s, d), kg in sorted(flows.items()) if kg > 0]
        exports += [[str(y), n, round(kg * U, 2)] for n, kg in sorted(exp.items()) if kg > 0]
        exports_to += [[str(y), s, d, round(kg * U, 2)] for (s, d), kg in sorted(exp_to.items()) if kg > 0]
    if not imports:
        raise SystemExit("没有拿到任何数据，trade.js 未修改。")
    today = datetime.date.today().isoformat()
    u = C.UNIT_LABEL
    data = {"source": "UN Comtrade", "fetched": today, "years": sorted(coverage), "coverage": coverage, "imports": imports, "exports": exports}
    if C.EXPORT_DETAIL:
        data["exportsTo"] = exports_to
    lines = [
        "// 进出口数据：由 scripts/update_trade.py 从 UN Comtrade 自动生成，请勿手改（重跑脚本即可更新）。",
        f"// 生成日期：{today}；{C.CMDS_NOTE}",
        f"// imports：[年份, 来源产区节点, 进口消费地节点, {u}]，按进口国报告的数据汇总；",
        f"// exports：[年份, 产区节点, 出口总量 {u}]，按出口国报告；"
        + (f"exportsTo：[年份, 产区节点, 目的地节点, {u}]，按出口国报告的分目的地出口；" if C.EXPORT_DETAIL else "") + "coverage：每年有报告的消费地。",
        f"{C.NS}.trade = " + json.dumps(data, ensure_ascii=False, indent=1) + ";",
    ]
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    raw_path = os.path.join(os.path.dirname(a.out), "trade_raw.csv")
    keys = ["period", "reporterCode", "partnerCode", "cmdCode", "flowCode", "netWgt", "qty", "qtyUnitCode", "primaryValue", "partner2Code", "customsCode", "motCode"]
    with open(raw_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for r in raw_rows:
            w.writerow([r.get(k) for k in keys])
    print(f"\n完成：写入 {a.out}（{len(imports)} 条流向），原始数据 {raw_path}")
    for y in coverage:
        tot = {}
        for yy, s, d, v in imports:
            if yy == y:
                tot[d] = tot.get(d, 0) + v
        print(f"  {y} 进口合计：" + "，".join(f"{d} {v:.1f}" for d, v in sorted(tot.items(), key=lambda t: -t[1])))
    print("刷新浏览器页面即可看到「贸易数据」口径。")


def main(g):
    global C, TRIES
    C = load_cfg(g, DEFAULTS)
    if not C.EXPORTERS:
        C["EXPORTERS"] = list(C.PRODUCER) + list(C.OTHER_PRODUCERS)
    ap = argparse.ArgumentParser(description=f"从 UN Comtrade 更新{C.NAME}进出口数据")
    this = datetime.date.today().year
    ap.add_argument("--years", nargs="+", type=int, default=[this - 2, this - 1])
    ap.add_argument("--key", default=os.environ.get("COMTRADE_KEY", ""))
    ap.add_argument("--out", default=os.path.join(C.ROOT, "data", "trade.js"))
    ap.add_argument("--max-age", type=int, default=0, help="现有数据不超过这么多天就跳过下载（0 = 总是下载）")
    ap.add_argument("--soft-fail", action="store_true", help="下载失败时保留旧数据、不报错退出（给「打开图谱」用）")
    a = ap.parse_args()
    if a.max_age > 0:
        age = file_age_days(a.out, r'"fetched":\s*"(\d{4}-\d{2}-\d{2})"')
        if age is not None and age < a.max_age:
            print(f"进出口数据 {age} 天前已更新（{a.max_age} 天内不重复下载），跳过。")
            return
    if a.soft_fail:
        TRIES = 2   # 打开图谱时不要等太久
        soft_run(lambda: run(a), "进出口更新")
    else:
        run(a)
