#!/usr/bin/env python3
"""
鸡肉价格更新脚本

作用：中国没有肉鸡期货。这里用农业农村部每日《农产品批发价格 200 指数》里的全国批发市场白条鸡日均价（元/公斤），
      和大商所玉米、豆粕主力（算养殖饲料成本用），写入 data/prices.js。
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


def broiler(since):
    """白条鸡批发价：元/公斤 → 元/吨。"""
    return {d: round(v["白条鸡"] * 1000, 1) for d, v in moa.daily(CACHE, since).items() if "白条鸡" in v}


NAME, NS = "鸡肉", "CHICKEN"
SERIES = [
    # id      来源    代码      名称                               单位     换算   显示    来源说明
    ("BTJ", "func",  broiler, "全国批发市场白条鸡（农业农村部）",  "元/吨", "cny", "主线", "农业农村部《农产品批发价格 200 指数》每日 14 时全国农产品批发市场白条鸡平均价，原单位元/公斤 × 1000"),
    ("M",   "inner", "M0",    "大商所豆粕主力（算饲料成本用）",   "元/吨", "cny", "价差", "大连商品交易所，新浪财经主力连续日线"),
    ("C",   "inner", "C0",    "大商所玉米主力（算饲料成本用）",   "元/吨", "cny", "价差", "大连商品交易所，新浪财经主力连续日线"),
]
# 屠宰毛利粗算：每吨白条鸡约需 1.35 吨活鸡；每吨活鸡约耗 1.6 吨配合饲料，饲料约 60% 玉米、25% 豆粕。
# 白条鸡 − 1.35 × 1.6 ×（0.6 × 玉米 + 0.25 × 豆粕）≈ 白条鸡 − 1.30 × 玉米 − 0.54 × 豆粕：扣掉饲料后每吨白条鸡剩下的部分（未扣鸡苗、人工、屠宰费）
SPREAD = [
    {"id": "饲料毛利", "name": "白条鸡 − 饲料成本（1.30×玉米 + 0.54×豆粕）", "legs": [["BTJ", 1], ["C", -1.30], ["M", -0.54]], "zeroLine": True,
     "kpiLabel": "白条鸡扣饲料后毛利", "kpiNote": "每吨白条鸡，未扣鸡苗、人工、屠宰费",
     "note": "按每吨白条鸡约需 1.35 吨活鸡、料肉比 1.6、饲料 60% 玉米 25% 豆粕估算（参数可改）。毛利收窄时养殖户减少补栏，约两个月后（白羽出栏周期 40 多天）鸡肉供应减少。"},
]
SPREAD_AXIS = "价差 美元/吨白条鸡（0 线以上 = 售价高于饲料成本）"
MIN_MAIN = 20   # 农业农村部数据逐页回补，第一次运行可能只有几十天
TEXT = {"mainLabel": "全国批发市场白条鸡（农业农村部每日监测）", "kpiLabel": "白条鸡批发价"}
CONV_NOTE = "页面换算成 美元/吨：元/吨 ÷ 美元兑人民币（白条鸡为批发价，玉米、豆粕为期货含税价）。"

if __name__ == "__main__":
    prices.main(globals())
