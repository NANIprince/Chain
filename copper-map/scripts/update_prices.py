#!/usr/bin/env python3
"""
铜价格更新脚本

作用：下载 LME 三个月期铜、COMEX 铜（新浪财经外盘期货接口，COMEX 失败时用雅虎财经 HG=F）、
      上期所沪铜主力连续日线收盘价（新浪财经期货接口），和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨：COMEX 美分/磅 × 2204.62 ÷ 100；沪铜去 13% 增值税后 ÷ 汇率。

用法（在 copper-map 文件夹里打开终端）：
    python scripts/update_prices.py                # 下载 2015 年至今
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。新浪「主力连续」是各时期主力合约拼接，换月有跳空，看趋势够用。
交易所行情版权归交易所所有，本页面仅供个人研究。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "铜", "CU"

# 列顺序就是 prices.js 每行的顺序（日期之后）。显示：主线 = 粗线；隐藏 = 默认不画（点图例打开）；显示 = 默认画细线
SERIES = [
    # id     来源      代码    名称                       单位        换算         显示    来源说明
    ("LME", "global", "CAD", "LME 三个月期铜",          "美元/吨",  "usd",       "主线", "伦敦金属交易所，新浪财经外盘日线（伦铜 3 个月）"),
    ("HG",  "global", "HG",  "COMEX 铜主力",            "美分/磅",  "usc_lb",    "隐藏", "纽约商品交易所（CME Group），新浪财经外盘主力连续日线；备用雅虎财经 HG=F"),
    ("CU",  "inner",  "CU0", "上期所沪铜主力（去税）",  "元/吨",    "cny_vat13", "隐藏", "上海期货交易所，新浪财经主力连续日线"),
]
YAHOO_FALLBACK = {"HG": "HG=F"}
# 价差（可以多条，画在下方同一张小图）
SPREAD = [
    {"id": "COMEX−LME", "name": "COMEX − LME（美国关税套利）", "legs": [["HG", 1], ["LME", -1]], "zeroLine": True,
     "kpiLabel": "COMEX − LME 价差", "kpiNote": "美国升水，关税预期越强越高",
     "note": "COMEX − LME 反映美国铜关税预期：升水越高，贸易商越倾向把金属运进美国，LME 库存被抽走；"},
    {"id": "沪伦", "name": "沪铜（去税）− LME（中国进口需求）", "legs": [["CU", 1], ["LME", -1]],
     "kpiLabel": "沪铜 − LME 价差", "kpiNote": "去税后，正值表示国内偏紧",
     "note": "沪铜去税 − LME 反映中国进口需求：走高说明国内比海外紧，进口窗口打开（未计关税、运费和期限差，只看方向）。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 前者升水）"
TEXT = {"mainLabel": "LME 三个月期铜（按吨计全球成交最大）", "kpiLabel": "LME 三个月期铜", "taxToggle": True}
FALLBACK_MAIN = "HG"   # 主线抓不到时改用哪条当粗线
CONV_NOTE = "页面换算成 美元/吨：usc_lb 美分/磅 × 2204.62 ÷ 100；cny_vat13 元/吨 ÷ 1.13 ÷ 汇率（去 13% 增值税）。"

if __name__ == "__main__":
    prices.main(globals())
