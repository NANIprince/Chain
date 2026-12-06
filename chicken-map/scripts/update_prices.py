#!/usr/bin/env python3
"""
鸡肉价格更新脚本

作用：中国没有肉鸡期货。主线用农业农村部每周全国 500 个县集贸市场鸡肉价格（可回补历史，缓存在 data/moa_weekly.json），
      另有每日《农产品批发价格 200 指数》白条鸡批发价（缓存在 data/moa_daily.json，只能逐日累积），和大商所玉米、豆粕主力（算饲料毛利），写入 data/prices.js。
      农业农村部数据从官网逐页抓取并缓存在 data/moa_daily.json，第一次运行只能回补一部分，之后每次接着往前补。

用法（在 chicken-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py 和 moa.py，这里只放本品种的设置。
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared", "py"))
from chainkit import prices, moa   # 共用引擎

CACHE = os.path.join(HERE, "..", "data", "moa_daily.json")
WEEKLY_CACHE = os.path.join(HERE, "..", "data", "moa_weekly.json")
_weekly = {}


def broiler(since):
    """全国批发市场白条鸡日均价（只能从现在起逐日累积）：元/公斤 → 元/吨。"""
    return {d: round(v["白条鸡"] * 1000, 1) for d, v in moa.daily(CACHE, since).items() if "白条鸡" in v}


def weekly(item):
    def f(since):
        if not _weekly:
            _weekly.update(moa.weekly(WEEKLY_CACHE, max(since, "2019-01-01")))
        return {d: round(v[item] * 1000, 1) for d, v in _weekly.items() if item in v}
    return f


NAME, NS = "鸡肉", "CHICKEN"
SERIES = [
    # id      来源    代码      名称                               单位     换算   显示    来源说明
    ("JR",  "func",  weekly("鸡肉"), "全国集贸市场鸡肉（周度）",       "元/吨", "cny", "主线", "农业农村部畜牧兽医局全国 500 个县集贸市场鸡肉周均价，原单位元/公斤 × 1000"),
    ("HJ",  "func",  weekly("活鸡"), "全国集贸市场活鸡（周度）",       "元/吨", "cny", "显示", "农业农村部畜牧兽医局全国 500 个县集贸市场活鸡周均价（有数据时），原单位元/公斤 × 1000"),
    ("BTJ", "func",  broiler, "全国批发市场白条鸡（日度）",            "元/吨", "cny", "显示", "农业农村部《农产品批发价格 200 指数》每日 14 时全国农产品批发市场白条鸡平均价，原单位元/公斤 × 1000；2026-12 起逐日累积"),
    ("M",   "inner", "M0",    "大商所豆粕主力（算饲料成本用）",   "元/吨", "cny", "价差", "大连商品交易所，新浪财经主力连续日线"),
    ("C",   "inner", "C0",    "大商所玉米主力（算饲料成本用）",   "元/吨", "cny", "价差", "大连商品交易所，新浪财经主力连续日线"),
]
# 屠宰毛利粗算：每吨白条鸡约需 1.35 吨活鸡；每吨活鸡约耗 1.6 吨配合饲料，饲料约 60% 玉米、25% 豆粕。
# 白条鸡 − 1.35 × 1.6 ×（0.6 × 玉米 + 0.25 × 豆粕）≈ 白条鸡 − 1.30 × 玉米 − 0.54 × 豆粕：扣掉饲料后每吨白条鸡剩下的部分（未扣鸡苗、人工、屠宰费）
SPREAD = [
    {"id": "饲料毛利", "name": "鸡肉 − 饲料成本（1.30×玉米 + 0.54×豆粕）", "legs": [["JR", 1], ["C", -1.30], ["M", -0.54]], "zeroLine": True,
     "kpiLabel": "鸡肉扣饲料后毛利", "kpiNote": "每吨鸡肉，未扣鸡苗、人工、屠宰费",
     "note": "按每吨白条鸡约需 1.35 吨活鸡、料肉比 1.6、饲料 60% 玉米 25% 豆粕估算（参数可改）。毛利收窄时养殖户减少补栏，约两个月后（白羽出栏周期 40 多天）鸡肉供应减少。"},
]
SPREAD_AXIS = "价差 美元/吨鸡肉（0 线以上 = 售价高于饲料成本）"
MIN_MAIN = 20   # 周度数据，一年约 52 个点
FALLBACK_MAIN = "BTJ"
TEXT = {"mainLabel": "全国集贸市场鸡肉（农业农村部周度监测）", "kpiLabel": "集贸市场鸡肉", "defaultFreq": "W"}
CONV_NOTE = "页面换算成 美元/吨：元/吨 ÷ 美元兑人民币（鸡肉为集贸市场零售价、白条鸡为批发价，玉米、豆粕为期货含税价）。"

if __name__ == "__main__":
    prices.main(globals())
