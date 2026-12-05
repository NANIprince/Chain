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

只用 Python 自带库（共用引擎 shared/py/chainkit/prices.py），不需要 pip 安装任何东西。需要 Python 3.8 以上。
说明：新浪的「主力连续」（RU0 等）是把各时期的主力合约拼接起来的，换月时会有跳空，看趋势够用，
      不适合精确计算收益。交易所行情版权归交易所所有，本页面仅供个人研究。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "橡胶", "RUBBER"

# 列顺序就是 prices.js 每行的顺序（日期之后）
SERIES = [
    # id    来源     代码    名称                                  单位     换算       显示    来源说明
    ("RU", "inner", "RU0", "上期所 RU 主力（去税）",                "元/吨", "cny_vat", "主线", "上海期货交易所，新浪财经主力连续日线"),
    ("BR", "inner", "BR0", "上期所 BR 丁二烯橡胶主力（去税）",      "元/吨", "cny_vat", "价差", "上海期货交易所，新浪财经主力连续日线；2023-07 上市"),
    ("NR", "inner", "NR0", "INE 20号胶 NR 主力",                    "元/吨", "cny",     "隐藏", "上海国际能源交易中心，新浪财经主力连续日线；2019-08 上市，保税不含税价"),
]
SPREAD = [{"id": "RU−BR", "name": "RU − BR（天然胶 − 丁二烯橡胶）", "legs": [["RU", 1], ["BR", -1]],
           "kpiLabel": "RU − BR 价差", "kpiNote": "天然胶减丁二烯橡胶",
           "note": "BR（顺丁橡胶）是轮胎配方里替代天然胶最多的合成胶，成本跟着丁二烯和原油走；RU − BR 价差走阔时轮胎厂会多用合成胶，压制天然胶需求，收窄时相反。"}]
SPREAD_AXIS = "RU − BR 价差 美元/吨（天然胶减合成胶，价差越大，轮胎厂越倾向多用合成胶）"
TEXT = {"mainLabel": "成交量最大的上期所 RU", "kpiLabel": "RU 主力", "taxToggle": True}
CONV_NOTE = "页面换算成 美元/吨：cny_vat ÷ 1.13 ÷ 汇率（去 13% 增值税），cny ÷ 汇率。"

if __name__ == "__main__":
    prices.main(globals())
