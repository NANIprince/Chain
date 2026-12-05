#!/usr/bin/env python3
"""
玉米价格更新脚本

作用：下载 CBOT 玉米主力连续日线（新浪财经外盘期货接口，失败时用雅虎财经 ZC=F）、
      大商所玉米 C、玉米淀粉 CS 主力连续日线（新浪财经期货接口），和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨：CBOT 美分/蒲式耳 × 39.3683 ÷ 100（玉米 56 磅/蒲式耳）；大商所价格去 9% 增值税后 ÷ 汇率。

用法（在 corn-map 文件夹里打开终端）：
    python scripts/update_prices.py                # 下载 2015 年至今
    python scripts/update_prices.py --max-age 1 --soft-fail   # 今天已更新就跳过，失败不报错

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
新浪「主力连续」是各时期主力合约拼接，换月有跳空，看趋势够用。交易所行情版权归交易所所有，本页面仅供个人研究。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "玉米", "CORN"

# 列顺序就是 prices.js 每行的顺序（日期之后）。显示：主线 = 粗线；隐藏 = 默认不画（点图例打开）
SERIES = [
    # id    来源      代码   名称                         单位          换算        显示    来源说明
    ("ZC", "global", "C",   "CBOT 玉米主力",             "美分/蒲式耳", "usc_bu56", "主线", "芝加哥期货交易所（CME Group），新浪财经外盘主力连续日线；备用雅虎财经 ZC=F"),
    ("C",  "inner",  "C0",  "大商所玉米主力（去税）",     "元/吨",       "cny_vat9", "隐藏", "大连商品交易所，新浪财经主力连续日线；交割品为国产二等黄玉米"),
    ("CS", "inner",  "CS0", "大商所玉米淀粉主力（去税）", "元/吨",       "cny_vat13", "隐藏", "大连商品交易所，新浪财经主力连续日线"),
]
YAHOO_FALLBACK = {"C": "ZC=F"}
SPREAD = [
    {"id": "内外价差", "name": "大商所玉米（去税）− CBOT 玉米（中国进口需求）", "legs": [["C", 1], ["ZC", -1]], "zeroLine": True,
     "kpiLabel": "大商所 − CBOT 价差", "kpiNote": "去税后，未计运费、关税和配额",
     "note": "大商所玉米去税 − CBOT 玉米反映中国国内比美国贵多少：价差越大，进口越有利（实际进口还要加海运费、1% 配额内关税和港杂，配额外关税 65%）；"},
    {"id": "淀粉加工", "name": "玉米淀粉 − 玉米（淀粉厂加工毛差）", "legs": [["CS", 1], ["C", -1]],
     "kpiLabel": "淀粉 − 玉米价差", "kpiNote": "淀粉厂加工毛差，未计副产品收入",
     "note": "玉米淀粉 − 玉米是淀粉厂的加工毛差（每吨玉米约出 0.7 吨淀粉，另有蛋白粉、纤维、玉米油等副产品），走高时深加工开工上升、玉米需求增加。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 前者升水）"
TEXT = {"mainLabel": "CBOT 玉米（全球成交最大的玉米期货）", "kpiLabel": "CBOT 玉米主力", "taxToggle": True}
FALLBACK_MAIN = "C"   # CBOT 抓不到时改用大商所玉米当粗线
CONV_NOTE = "页面换算成 美元/吨：usc_bu56 美分/蒲式耳 × 39.3683 ÷ 100；cny_vat9 元/吨 ÷ 1.09、cny_vat13 元/吨 ÷ 1.13 后 ÷ 汇率。"

if __name__ == "__main__":
    prices.main(globals())
