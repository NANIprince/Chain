#!/usr/bin/env python3
"""猪肉（建设中）：先从国家统计局国家数据抓分省猪肉、禽肉产量，写入 data/nbs_province.json，供 build_balance.py 使用。
价格部分稍后加入。"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared", "py"))
from chainkit import nbs

if __name__ == "__main__":
    print("抓取国家统计局分省年度数据……")
    try:
        res = nbs.province_annual(["猪肉产量", "禽肉产量", "牛肉产量", "生猪出栏头数", "年末生猪存栏头数", "年末人口数"], years="LAST5")
    except Exception as e:
        raise SystemExit(f"国家数据抓取失败：{e}")
    if not res:
        raise SystemExit("国家数据一个指标都没抓到，nbs_province.json 未修改。")
    out = os.path.join(HERE, "..", "data", "nbs_province.json")
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for name, r in res.items():
        top = sorted(((v.get(max(v)), k) for k, v in r["data"].items() if v and k != "全国"), reverse=True)[:5]
        print(f"  {name}：", "、".join(f"{k} {v}" for v, k in top))
    print(f"完成：写入 {out}")
