#!/usr/bin/env python3
"""
铁矿石价格更新脚本

作用：下载新加坡交易所（SGX）62% 品位铁矿石掉期期货主力日线（新浪财经外盘接口，代码 FEF；
      抓不到时用雅虎财经 TIO=F，即芝商所 62% 铁矿石期货，和 SGX 一样按普氏 62% 指数结算，走势几乎一致），
      大商所铁矿石 I、螺纹钢 RB（上期所）、焦炭 J 主力连续日线（新浪财经期货接口），和美元兑人民币汇率，写入 data/prices.js。
      页面统一换算成 美元/吨：国内价格去 13% 增值税后 ÷ 汇率。

用法（在 ironore-map 文件夹里打开终端）：
    python scripts/update_prices.py
    python scripts/update_prices.py --max-age 1 --soft-fail

只用 Python 自带库。下载、解析、写文件的逻辑在共用引擎 shared/py/chainkit/prices.py，这里只放本品种的设置。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import prices   # 共用引擎：shared/py/chainkit/prices.py

NAME, NS = "铁矿石", "FE"

SERIES = [
    # id     来源      代码    名称                              单位       换算         显示    来源说明
    ("SGX", "global", "FEF", "SGX 62% 铁矿石主力",            "美元/吨", "usd",       "主线", "新加坡交易所铁矿石掉期期货（按普氏 62% 品位中国到岸指数结算，干吨），新浪财经外盘日线；备用雅虎财经 TIO=F（芝商所同指数合约）"),
    ("I",   "inner",  "I0",  "大商所铁矿石主力（去税）",      "元/吨",   "cny_vat13", "隐藏", "大连商品交易所，新浪财经主力连续日线；按湿吨计价、交割品 61% 品位粉矿，与 SGX 干吨口径不同"),
    ("RB",  "inner",  "RB0", "上期所螺纹钢主力（算价差用）",  "元/吨",   "cny_vat13", "价差", "上海期货交易所，新浪财经主力连续日线"),
    ("J",   "inner",  "J0",  "大商所焦炭主力（算价差用）",    "元/吨",   "cny_vat13", "价差", "大连商品交易所，新浪财经主力连续日线"),
]
YAHOO_FALLBACK = {"FEF": "TIO=F"}
SPREAD = [
    {"id": "大连−新加坡", "name": "大商所铁矿石（去税）− SGX（内外价差）", "legs": [["I", 1], ["SGX", -1]], "zeroLine": True,
     "kpiLabel": "大商所 − SGX 价差", "kpiNote": "去税后，未计湿干吨、品位和港杂费差异",
     "note": "大商所（湿吨、港口现货交割）减 SGX（干吨、到岸指数），反映中国港口现货相对海运价格的强弱；只看方向和变化。"},
    {"id": "钢厂利润", "name": "螺纹钢 − 1.6×铁矿石 − 0.5×焦炭（高炉盘面利润）", "legs": [["RB", 1], ["I", -1.6], ["J", -0.5]],
     "kpiLabel": "螺纹钢盘面利润", "kpiNote": "未扣其他成本，只看方向",
     "note": "每吨螺纹钢约用 1.6 吨铁矿石、0.5 吨焦炭。盘面利润走高时钢厂提产、补库，铁矿石需求增加；利润转负时减产压制矿价。"},
]
SPREAD_AXIS = "价差 美元/吨（0 线以上 = 前者升水 / 利润为正）"
TEXT = {"mainLabel": "SGX 62% 铁矿石（国际铁矿石定价基准）", "kpiLabel": "SGX 62% 铁矿石", "taxToggle": True}
FALLBACK_MAIN = "I"
CONV_NOTE = "页面换算成 美元/吨：cny_vat13 元/吨 ÷ 1.13 ÷ 汇率（去 13% 增值税）。"

if __name__ == "__main__":
    prices.main(globals())
