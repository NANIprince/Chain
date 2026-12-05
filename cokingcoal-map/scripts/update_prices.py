#!/usr/bin/env python3
"""
焦煤价格更新脚本

作用：下载大商所焦煤 JM 和焦炭 J 主力连续日线（新浪财经期货接口）和美元兑人民币汇率（欧洲央行参考汇率），写入 data/prices.js。
      页面统一换算成 美元/吨：去 13% 增值税后 ÷ 汇率。
      澳洲主焦煤离岸价（普氏 PLV HCC）是付费数据；新加坡交易所焦煤期货没有稳定的免费日线，第一版不接。

用法（在 cokingcoal-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "焦煤", "CKC"

SERIES = [
    # id    来源     代码    名称                        单位     换算         显示    来源说明
    ("JM", "inner", "JM0", "大商所焦煤主力（去税）",   "元/吨", "cny_vat13", "主线", "大连商品交易所，新浪财经主力连续日线；交割品为山西低硫主焦煤"),
    ("J",  "inner", "J0",  "大商所焦炭主力（去税）",   "元/吨", "cny_vat13", "隐藏", "大连商品交易所，新浪财经主力连续日线"),
]
SPREAD = [
    {"id": "焦化利润", "name": "焦炭 − 1.33 × 焦煤（焦化盘面利润）", "legs": [["J", 1], ["JM", -1.33]], "zeroLine": True,
     "kpiLabel": "焦化盘面利润", "kpiNote": "未扣加工费和副产品收入，只看方向",
     "note": "每吨焦炭约用 1.33 吨炼焦煤。焦化利润为负时独立焦化厂限产，压制焦煤需求；利润走高时焦化厂提产、补库焦煤。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 利润为正）"
TEXT = {"mainLabel": "大商所焦煤（中国炼焦煤定价参考）", "kpiLabel": "大商所焦煤主力", "taxToggle": True}
CONV_NOTE = "页面换算成 美元/吨：cny_vat13 元/吨 ÷ 1.13 ÷ 汇率（去 13% 增值税）。"

if __name__ == "__main__":
    prices.main(globals())
