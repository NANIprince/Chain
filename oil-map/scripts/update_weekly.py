#!/usr/bin/env python3
"""
美国 EIA 周度石油数据更新脚本（周度面板）

作用：下载美国能源信息署（EIA）每周三公布的《周度石油状况报告》（WPSR）主要数据：
      商业原油库存、战略储备、库欣库存、汽油库存、馏分油库存、炼厂开工率、原油产量、原油进口和出口，
      写入 data/weekly.js，在图谱的「周度面板」里显示（含同比）。

用法（在 oil-map 文件夹里打开终端）：
    python scripts/update_weekly.py                    # 下载 2023 年至今
    python scripts/update_weekly.py --key 你的EIA密钥   # 用官方 API（更稳定）

数据来源（都免费）：
  有密钥：EIA 开放数据 API v2（https://www.eia.gov/opendata/ 免费注册，密钥放在环境变量 EIA_KEY 或 GitHub Secrets 的 EIA_KEY）
  没有密钥：EIA 网站的历史数据表页面（dnav/pet/hist/LeafHandler.ashx），不需要注册
只用 Python 自带库。
"""
import argparse, datetime, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "weekly.js")
UA = "Mozilla/5.0 (compatible; oil-map/1.0)"
MAX_TRIES = 4

# id, EIA 序列代码, 名称, 类型, 显示单位, 换算系数（EIA 原始值 × 系数 = 显示单位）, 关联节点, 说明
SERIES = [
    ("crude",   "WCESTUS1",               "美国商业原油库存（不含战略储备）", "存量", "百万桶", 0.001, "US",  "EIA 周报 WCESTUS1，千桶 ÷ 1000"),
    ("cushing", "W_EPC0_SAX_YCUOK_MBBL",  "库欣原油库存",                     "存量", "百万桶", 0.001, "US",  "EIA 周报，俄克拉何马州库欣（WTI 交割地）"),
    ("spr",     "WCSSTUS1",               "美国战略石油储备",                 "存量", "百万桶", 0.001, "US",  "EIA 周报 WCSSTUS1"),
    ("gasoline","WGTSTUS1",               "美国汽油库存",                     "存量", "百万桶", 0.001, "GAS", "EIA 周报 WGTSTUS1（车用汽油合计）"),
    ("distill", "WDISTUS1",               "美国馏分油库存（柴油、取暖油）",   "存量", "百万桶", 0.001, "DSL", "EIA 周报 WDISTUS1"),
    ("util",    "WPULEUS3",               "美国炼厂开工率",                   "存量", "%",      1,     "US",  "EIA 周报 WPULEUS3；状态类指标，不累加"),
    ("prod",    "WCRFPUS2",               "美国原油产量",                     "存量", "万桶/日", 0.1,  "USP", "EIA 周报 WCRFPUS2，千桶/日 ÷ 10；日均速率，不累加"),
    ("imports", "WCRIMUS2",               "美国原油进口",                     "存量", "万桶/日", 0.1,  "US",  "EIA 周报 WCRIMUS2（不含战略储备），日均速率"),
    ("exports", "WCREXUS2",               "美国原油出口",                     "存量", "万桶/日", 0.1,  "USP", "EIA 周报 WCREXUS2，日均速率"),
]
API = "https://api.eia.gov/v2/seriesid/PET.{sid}.W?api_key={key}&length=5000"
LEAF = "https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s={sid}&f=W"
MONTHS = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}


def get(url):
    last = None
    for i in range(MAX_TRIES):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (400, 401, 403, 404):
                break
            time.sleep(3 * (i + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
            time.sleep(3 * (i + 1))
    raise OSError(f"{url.split('api_key=')[0]} → {last}")


def via_api(sid, key):
    data = json.loads(get(API.format(sid=sid, key=urllib.parse.quote(key))))
    rows = (data.get("response") or {}).get("data") or []
    return {r["period"][:10]: float(r["value"]) for r in rows if r.get("value") not in (None, "")}


def via_leaf(sid):
    """EIA 历史数据表页面：每行 = 一个月，第一格「YYYY-Mon」，之后是（周末日期 MM/DD, 数值）成对出现。"""
    txt = get(LEAF.format(sid=sid))
    out = {}
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", txt, re.S | re.I):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).replace("\xa0", " ").strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S | re.I)]
        if not cells:
            continue
        m = re.match(r"(\d{4})-([A-Z][a-z]{2})$", cells[0])
        if not m or m.group(2) not in MONTHS:
            continue
        y, mon = int(m.group(1)), MONTHS[m.group(2)]
        rest = cells[1:]
        for i in range(0, len(rest) - 1, 2):
            dm = re.match(r"(\d{2})/(\d{2})$", rest[i])
            val = rest[i + 1].replace(",", "")
            if not dm or not re.match(r"^-?\d+(\.\d+)?$", val):
                continue
            mm, dd = int(dm.group(1)), int(dm.group(2))
            yy = y + 1 if (mon == 12 and mm == 1) else (y - 1 if (mon == 1 and mm == 12) else y)
            try:
                out[datetime.date(yy, mm, dd).isoformat()] = float(val)
            except ValueError:
                pass
    return out


def iso_week(d):
    y, w, _ = datetime.date.fromisoformat(d).isocalendar()
    return f"{y}-W{w:02d}"


def run(a):
    data, used = {}, {}
    for sid_, sid, name, *_ in SERIES:
        vals, src = {}, ""
        if a.key:
            try:
                vals, src = via_api(sid, a.key), "EIA API v2"
            except (OSError, ValueError, KeyError) as e:
                print(f"  {name}：API 失败（{e}），改用网页表格")
        if len(vals) < 50:
            try:
                vals, src = via_leaf(sid), "EIA 网页表格"
            except OSError as e:
                print(f"  {name}：网页表格失败（{e}）")
        vals = {d: v for d, v in vals.items() if d >= a.since}
        data[sid_], used[sid_] = vals, src
        print(f"  {name}：{len(vals)} 周（{min(vals) if vals else '-'} ~ {max(vals) if vals else '-'}，{src or '无'}）")
        time.sleep(0.5)
    if sum(1 for v in data.values() if len(v) >= 50) < 3:
        raise SystemExit("拿到的数据太少，weekly.js 未修改。")
    weeks = {}
    for s in SERIES:
        for d, v in data[s[0]].items():
            weeks.setdefault(iso_week(d), {})[s[0]] = (d, round(v * s[5], 2))
    today = datetime.date.today().isoformat()
    srcs = "、".join(sorted({v for v in used.values() if v}))
    lines = [
        "// 周度面板：由 scripts/update_weekly.py 从美国能源信息署（EIA）《周度石油状况报告》自动生成，请勿手改（重跑脚本即可更新）。",
        f"// 生成日期：{today}；来源：{srcs}。EIA 每周三（美国节假日顺延）公布截至上周五的数据。",
        "// 类型：这里全部按「存量/状态」显示（库存是存量；产量、进出口是日均速率，开工率是百分比，都不能按周累加）。",
        "OIL.weeklySeries = [",
    ] + ["  " + json.dumps([s[0], s[2], s[3], s[4], s[6], s[7]], ensure_ascii=False) + "," for s in SERIES] + [
        "];",
        "OIL.weekly = [",
    ]
    for w in sorted(weeks):
        row = weeks[w]
        end = max(v[0] for v in row.values())
        lines.append("  " + json.dumps([w] + [row[s[0]][1] if s[0] in row else None for s in SERIES] + [f"EIA 周报，截至 {end}"], ensure_ascii=False) + ",")
    lines.append("];")
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n完成：写入 {a.out}（{len(weeks)} 周，最新 {max(weeks)}）。刷新浏览器页面即可。")


def main():
    ap = argparse.ArgumentParser(description="更新美国 EIA 周度石油数据")
    ap.add_argument("--since", default="2023-01-01")
    ap.add_argument("--key", default=os.environ.get("EIA_KEY", ""))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--soft-fail", action="store_true", help="下载失败时保留旧数据、不报错退出")
    a = ap.parse_args()
    print("下载 EIA 周度石油数据……" + ("（使用 API 密钥）" if a.key else "（无密钥，读网页表格）"))
    if a.soft_fail:
        try:
            run(a)
        except (SystemExit, Exception) as e:
            print(f"⚠ 周度数据更新没有成功，继续使用旧数据。原因：{e}")
        return
    run(a)


if __name__ == "__main__":
    main()
