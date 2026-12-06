#!/usr/bin/env python3
"""
白糖新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索糖业相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 sugar-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "白糖", "SUGAR"
QUERIES = [
    ("白糖 进口 配额 OR 关税", "zh"), ("广西 甘蔗 压榨 OR 产糖", "zh"), ("食糖 产销 糖协", "zh"), ("糖浆 预拌粉 进口", "zh"),
    ("UNICA sugar mix", "en"), ("Brazil sugar cane crush", "en"), ("India sugar exports quota", "en"), ("India sugar ethanol diversion", "en"),
    ("Thailand sugar cane crop", "en"), ("EU beet sugar production", "en"), ("raw sugar futures", "en"), ("Indonesia sugar import", "en"),
]
CATS = {
    "政策": [(r"配额|quota|关税配额|进口许可|出口许可|export (ban|curb|allow)", 4), (r"乙醇|ethanol|E20|E27|E30|汽油价格|Petrobras", 3), (r"最低售价|MSP|FRP|甘蔗收购价|cane price|储备糖|收储|抛储", 3),
             (r"糖浆|预拌粉|走私|smuggl", 2), (r"补贴|subsid|政策|法规|regulation|policy", 1)],
    "宏观": [(r"关税|tariff", 3), (r"贸易协议|trade (deal|agreement|truce)|特朗普|Trump", 2), (r"美联储|Fed\b|美元|dollar|雷亚尔|real\b|原油|crude", 1)],
    "供应": [(r"干旱|旱情|drought|dry|热浪|heat|火灾|fire", 4), (r"霜冻|frost|洪水|暴雨|flood|excess rain", 4), (r"厄尔尼诺|拉尼娜|El Ni[nñ]o|La Ni[nñ]a|季风|monsoon", 3),
             (r"制糖比|sugar mix|ATR|crush|压榨|开榨|收榨", 3), (r"减产|增产|产量|crop|output|production|yield|单产", 2)],
    "需求": [(r"采购|购买|purchase|bought|tender|招标", 3), (r"进口|import", 1), (r"精炼|refin|饮料|beverage|食品|food|代糖|GLP-1|Ozempic|减糖", 2), (r"需求|demand|消费", 1)],
    "市场": [(r"ISO|国际糖业组织|UNICA|ISMA|Czarnikow|StoneX|Datagro|USDA|美国农业部", 3), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|month high|month low", 2), (r"持仓|open interest|基金|funds", 1)],
}
TOPIC = re.compile(r"白糖|食糖|原糖|郑糖|糖价|甘蔗|甜菜|糖厂|\bsugar\b|sugarcane|cane", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|血糖|糖尿病|diabetes|blood sugar|Sugar Land|Sugar Bowl|Sugar Ray|Candy Cane|sugar daddy|brown sugar|无糖|奶茶|蛋糕|甜品", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"巴西|Brazil|UNICA|中南部|Center-South|圣保罗|Sao Paulo|São Paulo", "BRP"), (r"印度|India|ISMA|NFCSF|马哈拉施特拉|Maharashtra|Uttar Pradesh", "INP"),
    (r"泰国|Thailand|Thai", "THP"), (r"欧盟|EU\b|European|法国|France|Germany|德国|波兰|Poland|Südzucker|Tereos", "EUP"),
    (r"广西|云南|Guangxi|Yunnan", "CNP"), (r"中国|China|Chinese|郑糖", "CN"), (r"美国|U\.?S\.?\b|United States", "US"),
    (r"巴基斯坦|Pakistan", "PKP"), (r"俄罗斯|Russia", "RUP"), (r"墨西哥|Mexico", "MXP"), (r"澳大利亚|Australia|Queensland|昆士兰", "AUP"),
    (r"危地马拉|Guatemala", "GTP"), (r"印尼|Indonesia", "ID"), (r"迪拜|阿联酋|Dubai|UAE|沙特|Saudi|阿尔及利亚|Algeria|摩洛哥|Morocco|孟加拉|Bangladesh", "ROW"),
]

if __name__ == "__main__":
    news.main(globals())
