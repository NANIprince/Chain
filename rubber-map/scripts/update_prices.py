#!/usr/bin/env python3
"""
橡胶价格更新脚本

作用：下载上期所天然橡胶 RU、丁二烯橡胶 BR、INE 20 号胶 NR 的主力连续日线收盘价（新浪财经期货接口），
      和美元兑人民币汇率（欧洲央行参考汇率，经 Frankfurter 免费接口），写入 data/prices.js。
      页面会把价格换算成 美元/吨，RU、BR 去掉 13% 增值税。

用法（在 rubber-map 文件夹里打开终端）：
    python scripts/update_prices.py                # 下载 2015 年至今
    python scripts/update_prices.py --since 2020-01-01
    python scripts/update_prices.py --max-age 1 --soft-fail   # 「打开图谱」用：今天已更新就跳过，失败不报错

只用 Python 自带库，不需要 pip 安装任何东西。需要 Python 3.8 以上。
说明：新浪的「主力连续」（RU0 等）是把各时期的主力合约拼接起来的，换月时会有跳空，看趋势够用，
      不适合精确计算收益。交易所行情版权归交易所所有，本页面仅供个人研究。
"""
import argparse, datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "prices.js")

# 列顺序就是 prices.js 每行的顺序（日期之后）
SERIES = [
    # id    新浪代码  名称                                  单位     换算       显示    来源
    ("RU", "RU0", "上期所 RU 主力（去税）",                "元/吨", "cny_vat", "主线", "上海期货交易所，新浪财经主力连续日线"),
    ("BR", "BR0", "上期所 BR 丁二烯橡胶主力（去税）",      "元/吨", "cny_vat", "价差", "上海期货交易所，新浪财经主力连续日线；2023-07 上市"),
    ("NR", "NR0", "INE 20号胶 NR 主力",                    "元/吨", "cny",     "隐藏", "上海国际能源交易中心，新浪财经主力连续日线；2019-08 上市，保税不含税价"),
]
SINA = "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{sym}=/InnerFuturesNewService.getDailyKLine?symbol={sym}&_={ts}"
FX = "https://api.frankfurter.dev/v1/{a}..{b}?base=USD&symbols=CNY"
UA = "Mozilla/5.0 (compatible; rubber-map/1.0)"
MAX_TRIES = 4


def get(url, referer=None):
    headers = {"User-Agent": UA}
    if referer:
        headers["Referer"] = referer
    last = None
    for i in range(MAX_TRIES):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
            time.sleep(2 * (i + 1))
    raise SystemExit(f"下载失败：{url}\n  原因：{last}")


def sina_daily(sym, since):
    """返回 {日期: 收盘价}。新浪返回 JSONP：var _RU0=([{"d":"2005-01-04","o":..,"h":..,"l":..,"c":..,"v":..}, ...]);"""
    txt = get(SINA.format(sym=sym, ts=int(time.time() * 1000)), referer="https://finance.sina.com.cn")
    m = re.search(r"\((\[.*\])\)", txt, re.S)
    if not m:
        raise SystemExit(f"新浪 {sym} 返回格式变了，前 200 字：{txt[:200]!r}")
    out = {}
    for r in json.loads(m.group(1)):
        if isinstance(r, dict):
            d, c = r.get("d"), r.get("c")
        else:   # 兼容数组格式 [日期, 开, 高, 低, 收, 量]
            d, c = (r[0], r[4]) if len(r) >= 5 else (None, None)
        try:
            c = float(c)
        except (TypeError, ValueError):
            continue
        if d and d >= since and c > 0:
            out[d[:10]] = round(c)
    return out


def usd_cny(since, until):
    """欧洲央行参考汇率（美元兑人民币），按年分段下载，返回 {日期: 汇率}。"""
    out = {}
    y0, y1 = int(since[:4]), int(until[:4])
    for y in range(y0, y1 + 1):
        a = max(since, f"{y}-01-01")
        b = min(until, f"{y}-12-31")
        data = json.loads(get(FX.format(a=a, b=b)))
        for d, v in (data.get("rates") or {}).items():
            if v.get("CNY"):
                out[d] = round(float(v["CNY"]), 4)
    return out


def existing_age_days(path):
    try:
        with open(path, encoding="utf-8") as f:
            m = re.search(r"生成日期：(\d{4}-\d{2}-\d{2})", f.read())
        return (datetime.date.today() - datetime.date.fromisoformat(m.group(1))).days if m else None
    except OSError:
        return None


def run(a):
    today = datetime.date.today().isoformat()
    px = {}
    for sid, sym, name, *_ in SERIES:
        px[sid] = sina_daily(sym, a.since)
        rng = f"{min(px[sid])} ~ {max(px[sid])}" if px[sid] else "无数据"
        print(f"  {name}：{len(px[sid])} 天（{rng}）")
    if len(px["RU"]) < 100:
        raise SystemExit("RU 数据太少，prices.js 未修改。")
    fx = usd_cny(a.since, today)
    print(f"  美元兑人民币：{len(fx)} 天")
    if len(fx) < 100:
        raise SystemExit("汇率数据太少，prices.js 未修改。")

    dates = sorted(set(px["RU"]) | set(px["BR"]) | set(px["NR"]))
    fx_days = sorted(fx)
    rows, j, last_fx = [], 0, None
    for d in dates:
        # 欧洲央行假日没有汇率：用此前最近一个工作日的汇率
        while j < len(fx_days) and fx_days[j] <= d:
            last_fx = fx[fx_days[j]]
            j += 1
        if last_fx is None:
            continue
        rows.append([d] + [px[s[0]].get(d) for s in SERIES] + [last_fx])

    cols = "、".join(f"{s[2]}（{s[3]}）" for s in SERIES)
    lines = [
        "// 橡胶价格（日度）：由 scripts/update_prices.py 自动生成，请勿手改（重跑脚本即可更新）。",
        f"// 生成日期：{today}；来源：新浪财经期货主力连续日线收盘价；汇率为欧洲央行参考汇率（假日沿用上一工作日）。",
        f"// 每行：日期, {cols}, 美元兑人民币。没有数据填 null。",
        "// 页面换算成 美元/吨：cny_vat ÷ 1.13 ÷ 汇率（去 13% 增值税），cny ÷ 汇率。周度、月度由日度自动取均值。",
        "// 显示：主线 = 粗线；隐藏 = 默认不画（点图例可打开）；价差 = 只用来算和 RU 的价差。",
        "RUBBER.pricesIsSample = false;",
        "RUBBER.priceSeries = [",
    ] + ["  " + json.dumps([s[0], s[2], s[3], s[4], s[5], s[6]], ensure_ascii=False) + "," for s in SERIES] + [
        "];",
        "RUBBER.priceFx = [\"CNY\"];",
        "RUBBER.prices = [",
    ] + ["  " + json.dumps(r, ensure_ascii=False) + "," for r in rows] + ["];"]
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n完成：写入 {a.out}（{len(rows)} 个交易日，最新 {rows[-1][0]}）。刷新浏览器页面即可。")


def main():
    ap = argparse.ArgumentParser(description="更新橡胶期货价格和汇率")
    ap.add_argument("--since", default="2015-01-01")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--max-age", type=int, default=0, help="现有数据不超过这么多天就跳过（0 = 总是下载）")
    ap.add_argument("--soft-fail", action="store_true", help="下载失败时保留旧数据、不报错退出（给「打开图谱」用）")
    a = ap.parse_args()
    if a.max_age > 0:
        age = existing_age_days(a.out)
        if age is not None and age < a.max_age:
            print(f"价格数据 {age} 天前已更新，跳过。")
            return
    print("下载橡胶价格……")
    if a.soft_fail:
        global MAX_TRIES
        MAX_TRIES = 2
        try:
            run(a)
        except SystemExit as e:
            print(f"⚠ 价格更新没有成功，继续使用旧数据。原因：{e}")
        except Exception as e:
            print(f"⚠ 价格更新没有成功，继续使用旧数据。原因：{e!r}")
        return
    run(a)


if __name__ == "__main__":
    main()
