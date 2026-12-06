#!/usr/bin/env python3
"""
玉米新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索玉米相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 corn-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "玉米", "CORN"
QUERIES = [
    ("玉米 进口", "zh"), ("玉米 收购 OR 拍卖 中储粮", "zh"), ("巴西 玉米 二季", "zh"), ("玉米 深加工 OR 燃料乙醇", "zh"),
    ("玉米 产量 东北", "zh"), ("乌克兰 玉米 出口", "zh"),
    ("corn WASDE", "en"), ("Brazil safrinha corn", "en"), ("Argentina corn harvest OR drought", "en"), ("corn ethanol demand", "en"),
    ("Mexico corn imports", "en"), ("Ukraine corn exports Black Sea", "en"), ("China corn purchases", "en"),
]
CATS = {
    "政策": [(r"出口(税|关税|限制|禁令|配额)|export (tax|duty|ban|curb|restriction)|retenciones|配额|quota", 4), (r"收储|抛储|拍卖|国储|中储粮|储备|Sinograin", 3),
             (r"E15|乙醇掺混|RFS|Renewable Fuel Standard|EPA|biofuel (mandate|blend)|blending mandate", 3), (r"转基因|GMO|biotech|墨西哥.*禁令", 2), (r"补贴|政策|法规|regulation|policy", 1)],
    "宏观": [(r"关税|tariff", 3), (r"贸易协议|trade (deal|agreement|truce)|贸易战|trade war|特朗普|Trump|习近平|Xi\b", 2), (r"战争|war|冲突|conflict|袭击|attack", 2), (r"美联储|降息|加息|Fed\b|美元|dollar|原油|crude", 1)],
    "供应": [(r"干旱|旱情|drought|dry|热浪|heat", 4), (r"洪水|洪涝|暴雨|flood|excess rain", 4), (r"厄尔尼诺|拉尼娜|El Ni[nñ]o|La Ni[nñ]a", 3), (r"霜冻|frost|叶蝉|leafhopper|病害|disease", 3),
             (r"播种|收获|planting|harvest", 2), (r"减产|增产|产量|crop|output|production|yield|单产", 2), (r"黑海|Black Sea|港口|port|航运|shipping", 2)],
    "需求": [(r"采购|购买|买入|purchase|bought|buy(s|ing)?\b|订单|export sales", 3), (r"进口|import", 1), (r"乙醇|ethanol|深加工|淀粉|starch", 2), (r"生猪|饲料|hog|feed|livestock", 1), (r"需求|demand|消费", 1)],
    "市场": [(r"WASDE|供需报告|USDA|美国农业部|CONAB|AMIS", 3), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|month high|month low", 2), (r"持仓|open interest|基金|funds", 1)],
}
TOPIC = re.compile(r"玉米|corn|maize|safrinha", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|玉米须|甜玉米|爆米花|玉米饼|食谱|做法|营养|recipe|popcorn|sweet corn|corn ?dog|cornhole|corn maze|tortilla chips|Cornell|Cornwall|Cornerstone|Corning|cornerback", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"美国|U\.?S\.?\b|United States|America|Midwest|Iowa|Illinois|Nebraska", "USP"), (r"巴西|Brazil|马托格罗索|Mato Grosso|safrinha|二季", "BRP"),
    (r"阿根廷|Argentin", "ARP"), (r"乌克兰|Ukrain|黑海|Black Sea", "UAP"), (r"中国|China|Chinese|中储粮|Sinograin|中粮|COFCO|东北", "CN"),
    (r"欧盟|欧洲|EU\b|Europe", "EU"), (r"墨西哥|Mexico", "MX"), (r"日本|Japan", "JP"), (r"韩国|Korea", "KR"), (r"越南|印尼|东南亚|Vietnam|Indonesia|Southeast Asia", "SEA"),
    (r"埃及|Egypt", "EG"), (r"乙醇|ethanol|E15", "ETH"), (r"淀粉|starch|深加工", "IND"),
]

if __name__ == "__main__":
    news.main(globals())
