#!/usr/bin/env python3
"""
大豆价格更新脚本

作用：下载 CBOT 大豆主力连续日线收盘价（新浪财经外盘期货接口，失败时用雅虎财经 ZS=F），
      大商所豆二 B、豆一 A、豆粕 M、豆油 Y 主力连续日线收盘价（新浪财经期货接口），
      和美元兑人民币汇率（欧洲央行参考汇率，经 Frankfurter 免费接口），写入 data/prices.js。
      页面统一换算成 美元/吨：CBOT 美分/蒲式耳 × 36.7437 ÷ 100；大商所价格去 9% 增值税后 ÷ 汇率。

用法（在 soy-map 文件夹里打开终端）：
    python scripts/update_prices.py                # 下载 2015 年至今
    python scripts/update_prices.py --since 2020-01-01
    python scripts/update_prices.py --max-age 1 --soft-fail   # 今天已更新就跳过，失败不报错

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。新浪「主力连续」是各时期主力合约拼接，换月有跳空，看趋势够用。
交易所行情版权归交易所所有，本页面仅供个人研究。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "大豆", "SOY"

# 列顺序就是 prices.js 每行的顺序（日期之后）。显示：主线 = 粗线；隐藏 = 默认不画（点图例打开）；显示 = 默认画细线
SERIES = [
    # id   来源     代码   名称                              单位          换算        显示    来源说明
    ("S", "global", "S",  "CBOT 大豆主力",                 "美分/蒲式耳", "usc_bu",  "主线", "芝加哥期货交易所（CME Group），新浪财经外盘主力连续日线；备用雅虎财经 ZS=F"),
    ("B", "inner",  "B0", "大商所豆二主力（进口豆，去税）", "元/吨",       "cny_vat9", "隐藏", "大连商品交易所，新浪财经主力连续日线；交割品为进口转基因大豆，跟踪中国进口成本"),
    ("A", "inner",  "A0", "大商所豆一主力（国产豆，去税）", "元/吨",       "cny_vat9", "隐藏", "大连商品交易所，新浪财经主力连续日线；交割品为国产非转基因大豆"),
    ("M", "inner",  "M0", "大商所豆粕主力（去税）",         "元/吨",       "cny_vat9", "隐藏", "大连商品交易所，新浪财经主力连续日线"),
    ("Y", "inner",  "Y0", "大商所豆油主力（去税）",         "元/吨",       "cny_vat9", "隐藏", "大连商品交易所，新浪财经主力连续日线"),
]
# 价差：大商所盘面压榨毛利 = 豆粕 × 0.785 + 豆油 × 0.185 − 豆二（未扣加工费，约 120-150 元/吨）
SPREAD = {
    "id": "压榨利润", "name": "大商所盘面压榨毛利（豆粕×0.785 + 豆油×0.185 − 豆二）",
    "axis": "盘面压榨毛利 美元/吨（去税，未扣加工费；为负时油厂压榨亏损，倾向少买豆）",
    "legs": [["M", 0.785], ["Y", 0.185], ["B", -1]], "zeroLine": True,
    "kpiLabel": "盘面压榨毛利", "kpiNote": "豆粕×0.785 + 豆油×0.185 − 豆二",
    "note": "压榨毛利用大商所豆粕、豆油和豆二主力按出粕率 78.5%、出油率 18.5% 计算，未扣加工费；毛利走高时中国油厂积极买豆、压榨，走低或为负时减少采购，影响巴西、美国大豆出口。",
}
TEXT = {"mainLabel": "CBOT 大豆（按吨计全球最大的大豆期货）", "kpiLabel": "CBOT 大豆主力", "taxToggle": True}
YAHOO_FALLBACK = {"S": "ZS=F"}
FALLBACK_MAIN = None   # 主线抓不到时改用哪条当粗线
CONV_NOTE = "页面换算成 美元/吨：usc_bu 美分/蒲式耳 × 36.7437 ÷ 100；cny_vat9 元/吨 ÷ 1.09 ÷ 汇率（去 9% 增值税）。"

if __name__ == "__main__":
    prices.main(globals())
