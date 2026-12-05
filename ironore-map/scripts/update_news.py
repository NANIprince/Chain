#!/usr/bin/env python3
"""
铁矿石新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索铁矿石相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 ironore-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "铁矿石", "FE"
QUERIES = [
    ("铁矿石 港口库存 OR 发运", "zh"), ("粗钢 产量 调控 OR 压减", "zh"), ("西芒杜 铁矿", "zh"), ("中国矿产资源集团 铁矿石", "zh"), ("钢厂 高炉 开工率", "zh"),
    ("iron ore Simandou", "en"), ("iron ore Pilbara shipments", "en"), ("Vale iron ore production", "en"), ("iron ore price China steel", "en"),
    ("BHP OR Rio Tinto OR Fortescue iron ore", "en"), ("China steel output cut", "en"), ("India iron ore export duty", "en"),
]
CATS = {
    "政策": [(r"粗钢.{0,6}(调控|压减|平控)|产量调控|output (cut|curb|control)|限产", 4), (r"矿产资源集团|CMRG|长协|定价权|人民币结算", 3), (r"出口关税|export duty|禁令|ban\b|反倾销|anti-dumping", 3),
             (r"补贴|subsid|政策|法规|regulation|policy|稳增长|stimulus|房地产|property", 1)],
    "宏观": [(r"关税|tariff", 3), (r"贸易协议|trade (deal|agreement|truce)|特朗普|Trump", 2), (r"美联储|Fed\b|美元|dollar|PMI|专项债", 1)],
    "供应": [(r"飓风|热带气旋|cyclone|暴雨|rain|洪水|flood", 4), (r"溃坝|dam|事故|accident|停产|halt|罢工|strike|火灾|fire", 4),
             (r"投产|首船|first shipment|ramp.?up|扩产|expansion", 3), (r"发运|shipments|exports|产量|output|production|guidance", 2)],
    "需求": [(r"高炉|blast furnace|开工率|utili[sz]ation|铁水", 3), (r"钢材|steel (demand|output|production)|螺纹|rebar|电炉|EAF|废钢|scrap", 2), (r"进口|import", 1), (r"需求|demand|消费", 1)],
    "市场": [(r"港口库存|port (stock|inventor)|SGX|大商所|DCE", 2), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|month high|month low", 2), (r"Mysteel|我的钢铁|Platts|普氏|世界钢铁协会|worldsteel", 2)],
}
TOPIC = re.compile(r"铁矿|矿石|iron ore|Simandou|西芒杜|Pilbara", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|Iron Maiden|Iron Man|钢铁侠|Iron Dome|铁穹", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"澳大利亚|Australia|Pilbara|皮尔巴拉|BHP|必和必拓|Rio Tinto|力拓|Fortescue|FMG|Port Hedland|黑德兰", "AUP"), (r"巴西|Brazil|Vale|淡水河谷|Carajas|卡拉加斯", "BRP"),
    (r"几内亚|Guinea|Simandou|西芒杜|毛里塔尼亚|Mauritania|塞拉利昂|Sierra Leone|利比里亚|Liberia", "AFP"), (r"南非|South Africa|Kumba", "ZAP"), (r"加拿大|Canada|Labrador|Champion", "CAP"),
    (r"印度|India|NMDC", "IN"), (r"中国|China|Chinese|大商所|港口库存|粗钢|宝武|Baowu", "CN"), (r"日本|Japan|Nippon Steel", "JP"), (r"韩国|Korea|POSCO|浦项", "KR"),
    (r"欧盟|EU\b|Europe|LKAB|瑞典|Sweden|ArcelorMittal|安赛乐", "EU"), (r"越南|Vietnam|印尼|Indonesia|马来西亚|Malaysia|台湾|Taiwan|Formosa", "OAS"),
]

if __name__ == "__main__":
    news.main(globals())
