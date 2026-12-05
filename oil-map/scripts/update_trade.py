#!/usr/bin/env python3
"""
原油进出口数据更新脚本（UN Comtrade）

作用：从联合国 Comtrade 数据库下载原油（HS 2709）的年度分国别进出口重量，
      折算成 万桶/日（1 吨 ≈ 7.33 桶），汇总成图谱节点之间的流向，写入 data/trade.js。
      页面用的是「比例」：出口量用平衡表，去向按出口国报告的分目的地比例；
      出口国不向 Comtrade 报告的（俄罗斯、伊朗等），改用各进口国报告的「从该国进口」比例。

用法（在 oil-map 文件夹里打开终端）：
    python scripts/update_trade.py                 # 默认下载最近两个完整年度
    python scripts/update_trade.py --years 2024 2025
    python scripts/update_trade.py --key 你的密钥

只用 Python 自带库。免费密钥：在 https://comtradedeveloper.un.org 注册，订阅「comtrade - v1」免费套餐。
注意：只统计原油，不含成品油和天然气凝析液（NGL）；1 吨按 7.33 桶折算（各油种密度不同）。
"""
import argparse, csv, re, datetime, json, os, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

CMDS = "2709"
BBL_PER_T = 7.33
# 千克 → 万桶/日
KG_TO_UNIT = BBL_PER_T / 1000 / 365 / 1e4


# 出口国（合作伙伴）编码 → 图谱产区节点；不在表里的归入「其他产区」OTP
PRODUCER = {842: "USP", 682: "SAP", 643: "RUP", 124: "CAP", 368: "IQP", 156: "CNP", 784: "AEP", 364: "IRP", 76: "BRP", 414: "KWP", 398: "KZP", 579: "NOP", 328: "GYP", 634: "QAP"}
OTHER_PRODUCERS = {484: "墨西哥", 566: "尼日利亚", 24: "安哥拉", 434: "利比亚", 12: "阿尔及利亚", 512: "阿曼", 32: "阿根廷", 170: "哥伦比亚", 826: "英国", 862: "委内瑞拉"}
PARTNERS = list(PRODUCER) + list(OTHER_PRODUCERS) + [0]   # 0 = 全世界合计
HOME = {"CNP": "CN", "USP": "US"}   # 挪威属于「欧洲」，但挪威对欧盟、英国的出口是真实的跨境原油贸易，要计入

# 进口国（报告国）编码 → 图谱消费地节点（欧洲 = 欧盟 27 国 + 英国）
EU27 = [40, 56, 100, 191, 196, 203, 208, 233, 246, 251, 276, 300, 348, 372, 381, 428, 440, 442, 470, 528, 616, 620, 642, 703, 705, 724, 752]
IMPORTER = {156: "CN", 842: "US", 392: "JP", 410: "KR", 699: "IN", 826: "EUR"}
IMPORTER.update({c: "EUR" for c in EU27})
# 报告国分组：每组 × 伙伴数 × 税号数 要 < 500 行
IMPORT_GROUPS = [[156, 842, 392, 410, 699, 826], EU27[:9], EU27[9:18], EU27[18:]]
EXPORTERS = [c for c in PRODUCER if c not in (156,)] + list(OTHER_PRODUCERS)
EXPORT_GROUPS = [EXPORTERS[i:i + 6] for i in range(0, len(EXPORTERS), 6)]

PREVIEW = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
KEYED = "https://comtradeapi.un.org/data/v1/get/C/A/HS"


MAX_TRIES = 5


def fetch(params, key, tries=None):
    tries = tries or MAX_TRIES
    url = (KEYED if key else PREVIEW) + "?" + urllib.parse.urlencode(params)
    headers = {"User-Agent": "oil-map/1.0"}
    if key:
        headers["Ocp-Apim-Subscription-Key"] = key
    for i in range(tries):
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
        out[k] = max(out.get(k, 0), weight_kg(r))   # 净重（千克）
        VALUE[k] = max(VALUE.get(k, 0), float(r.get("primaryValue") or 0))
    return out


def build_year(year, key, raw_rows):
    common = {"period": str(year), "cmdCode": CMDS, "partner2Code": 0, "customsCode": "C00", "motCode": 0}
    imp = {}
    for grp in IMPORT_GROUPS:
        print(f"  {year} 进口：报告国 {grp[:3]}… 共 {len(grp)} 个")
        rows = fetch({**common, "reporterCode": ",".join(map(str, grp)), "partnerCode": ",".join(map(str, PARTNERS)), "flowCode": "M"}, key)
        raw_rows += rows
        imp.update(collect(rows))
        time.sleep(1.5)
    exp = {}
    for grp in EXPORT_GROUPS:
        print(f"  {year} 出口（分目的地）：报告国 {grp}")
        rows = fetch({**common, "reporterCode": ",".join(map(str, grp)), "partnerCode": ",".join(map(str, [0] + list(IMPORTER))), "flowCode": "X"}, key)
        raw_rows += rows
        exp.update(collect(rows))
        time.sleep(1.5)

    flows, covered = {}, set()
    by_rep = {}
    by_val = {}
    for (rep, par, cmd, fl), kg in imp.items():
        if fl != "M" or rep not in IMPORTER:
            continue
        by_rep.setdefault(rep, {}).setdefault(par, 0)
        by_rep[rep][par] += kg
        by_val.setdefault(rep, {}).setdefault(par, 0)
        by_val[rep][par] += VALUE.get((rep, par, cmd, fl), 0)
    for rep, parts in by_rep.items():
        dest = IMPORTER[rep]
        total = parts.get(0, 0)
        # 有的年份合计行只有金额没有重量（如中国 2025 年）：按已列伙伴的平均单价把金额折成重量，
        # 否则马来西亚等未单列伙伴（含转口）的进口会被漏掉
        vals = by_val.get(rep, {})
        if not total and vals.get(0):
            kg_l = sum(kg for par, kg in parts.items() if par and vals.get(par))
            val_l = sum(v for par, v in vals.items() if par and parts.get(par))
            if kg_l and val_l:
                total = vals[0] * kg_l / val_l
                print(f"  {year} 报告国 {rep} 合计重量缺失，按金额折算：{total / 1e9:.1f} 百万吨")
        listed = 0
        for par, kg in parts.items():
            if par == 0:
                continue
            src = PRODUCER.get(par, "OTP")
            if HOME.get(src) == dest:   # 本国「进口自本国」（复进口）不计
                continue
            flows[(src, dest)] = flows.get((src, dest), 0) + kg
            listed += kg
        rest = total - listed   # 未列出伙伴（含转口地）的进口
        if rest > 0:
            flows[("OTP", dest)] = flows.get(("OTP", dest), 0) + rest
        if total > 0 or listed > 0:
            covered.add(dest)
    exports, exports_to = {}, {}
    for (rep, par, cmd, fl), kg in exp.items():
        if fl != "X":
            continue
        node = PRODUCER.get(rep, "OTP")
        if par == 0:
            exports[node] = exports.get(node, 0) + kg
        elif par in IMPORTER and HOME.get(node) != IMPORTER[par]:
            k = (node, IMPORTER[par])
            exports_to[k] = exports_to.get(k, 0) + kg
    return flows, exports, covered, exports_to


def main():
    ap = argparse.ArgumentParser(description="从 UN Comtrade 更新原油进出口数据")
    this = datetime.date.today().year
    ap.add_argument("--years", nargs="+", type=int, default=[this - 2, this - 1])
    ap.add_argument("--key", default=os.environ.get("COMTRADE_KEY", ""))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "trade.js"))
    ap.add_argument("--max-age", type=int, default=0, help="现有数据不超过这么多天就跳过下载（0 = 总是下载）")
    ap.add_argument("--soft-fail", action="store_true", help="下载失败时保留旧数据、不报错退出（给「打开图谱」用）")
    a = ap.parse_args()
    if a.max_age > 0:
        age = existing_age_days(a.out)
        if age is not None and age < a.max_age:
            print(f"进出口数据 {age} 天前已更新（{a.max_age} 天内不重复下载），跳过。")
            return
    if a.soft_fail:
        global MAX_TRIES
        MAX_TRIES = 2   # 打开图谱时不要等太久
        try:
            run(a)
        except SystemExit as e:
            print(f"⚠ 更新没有成功，继续使用旧数据。原因：{e}")
        except Exception as e:
            print(f"⚠ 更新没有成功，继续使用旧数据。原因：{e!r}")
        return
    run(a)


def existing_age_days(path):
    try:
        with open(path, encoding="utf-8") as f:
            m = re.search(r'"fetched":\s*"(\d{4}-\d{2}-\d{2})"', f.read())
        return (datetime.date.today() - datetime.date.fromisoformat(m.group(1))).days if m else None
    except OSError:
        return None


def run(a):
    print("UN Comtrade：" + ("使用密钥接口" if a.key else "使用公开预览接口（无密钥）"))
    raw_rows, imports, exports, exports_to, coverage = [], [], [], [], {}
    for y in a.years:
        flows, exp, cov, exp_to = build_year(y, a.key, raw_rows)
        if not flows:
            print(f"  {y} 年没有数据（可能尚未发布），跳过")
            continue
        coverage[str(y)] = sorted(cov)
        imports += [[str(y), s, d, round(kg * KG_TO_UNIT, 2)] for (s, d), kg in sorted(flows.items()) if kg > 0]
        exports += [[str(y), n, round(kg * KG_TO_UNIT, 2)] for n, kg in sorted(exp.items()) if kg > 0]
        exports_to += [[str(y), s, d, round(kg * KG_TO_UNIT, 2)] for (s, d), kg in sorted(exp_to.items()) if kg > 0]
    if not imports:
        raise SystemExit("没有拿到任何数据，trade.js 未修改。")
    today = datetime.date.today().isoformat()
    lines = [
        "// 进出口数据：由 scripts/update_trade.py 从 UN Comtrade 自动生成，请勿手改（重跑脚本即可更新）。",
        f"// 生成日期：{today}；税号：2709 原油；单位：万桶/日（净重 × 7.33 桶/吨 ÷ 365）。",
        "// imports：[年份, 来源产区节点, 进口消费地节点, 万桶/日]，按进口国报告的数据汇总；",
        "// exports：[年份, 产区节点, 出口总量]，按出口国报告；exportsTo：[年份, 产区节点, 目的地节点, 万桶/日]，按出口国报告的分目的地出口；coverage：每年有报告的消费地。",
        "OIL.trade = " + json.dumps({"source": "UN Comtrade", "fetched": today, "years": sorted(coverage),
                                         "coverage": coverage, "imports": imports, "exports": exports, "exportsTo": exports_to}, ensure_ascii=False, indent=1) + ";",
    ]
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    raw_path = os.path.join(os.path.dirname(a.out), "trade_raw.csv")
    keys = ["period", "reporterCode", "partnerCode", "cmdCode", "flowCode", "netWgt", "qty", "qtyUnitCode", "primaryValue", "partner2Code", "customsCode", "motCode"]
    with open(raw_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(keys)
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


if __name__ == "__main__":
    main()
