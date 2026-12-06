#!/usr/bin/env python3
"""
焦煤新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索炼焦煤相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 cokingcoal-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "焦煤", "CKC"
QUERIES = [
    ("焦煤 价格 OR 期货", "zh"), ("蒙古 焦煤 口岸 OR 通关", "zh"), ("山西 煤矿 安全检查 OR 停产", "zh"), ("焦化 利润 OR 提涨 OR 提降", "zh"),
    ("coking coal price Queensland", "en"), ("met coal exports India", "en"), ("Mongolia coal exports China", "en"), ("BMA OR Anglo American coking coal", "en"),
]
CATS = {
    "政策": [(r"安全检查|超产|核查|停产整顿|safety (inspection|check)|反内卷|限产", 4), (r"关税|tariff|制裁|sanction|进口|import (curb|duty)", 3), (r"政策|regulation|policy|royalt|特许权", 1)],
    "宏观": [(r"特朗普|Trump|贸易协议|trade (deal|agreement)", 2), (r"美元|dollar|柴油|diesel|油价|crude", 1)],
    "供应": [(r"矿难|事故|accident|爆炸|explosion|火灾|fire|透水", 4), (r"暴雨|洪水|flood|rain|飓风|cyclone", 3), (r"口岸|通关|border|铁路|rail|港口|port|罢工|strike", 2), (r"产量|output|production", 2)],
    "需求": [(r"高炉|blast furnace|开工率|铁水|粗钢|crude steel|steel output", 3), (r"焦化|coke|焦炭", 2), (r"补库|restock|需求|demand|消费", 1)],
    "市场": [(r"大商所|DCE|PLV|Platts|普氏|主焦煤|premium hard", 2), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|month high|month low", 2), (r"Mysteel|我的钢铁|汾渭", 2)],
}
TOPIC = re.compile(r"焦煤|炼焦煤|主焦煤|coking coal|met coal|metallurgical coal|hard coking", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|charcoal|木炭", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"山西|柳林|古交|淮北|开滦|Shanxi", "CNP"), (r"中国|China|Chinese|大商所|焦化", "CN"), (r"昆士兰|Queensland|澳大利亚|Australia|BMA|Bowen|Anglo American|Peabody", "AUP"),
    (r"蒙古|Mongolia|甘其毛都|策克|Tavan Tolgoi|TT", "MNP"), (r"俄罗斯|Russia|Kuzbass|Yakutia|Mechel", "RUP"), (r"美国|U\.?S\.?\b|United States|Appalachia|Alpha Metallurgical|Warrior", "USP"),
    (r"加拿大|Canada|British Columbia|Elk Valley|Teck", "CAP"), (r"印度|India|JSW|Tata Steel|SAIL", "IN"), (r"日本|Japan|Nippon Steel", "JP"),
    (r"欧盟|Europe|EU\b|波兰|Poland|JSW S\.A\.", "EU"), (r"越南|Vietnam|印尼|Indonesia|台湾|Taiwan|Formosa", "OAS"), (r"莫桑比克|Mozambique|哥伦比亚|Colombia", "OTP"),
]

if __name__ == "__main__":
    news.main(globals())
