#!/usr/bin/env python3
"""
天然气新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索天然气和 LNG 相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 gas-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "天然气", "GAS"
QUERIES = [
    ("LNG 价格 OR 天然气价格", "zh"), ("霍尔木兹 LNG OR 卡塔尔 LNG", "zh"), ("欧洲 储气库 天然气", "zh"),
    ("中国 天然气 进口 OR LNG 进口", "zh"), ("LNG prices Asia Europe", "en"), ("Qatar LNG Hormuz", "en"),
    ("EU gas storage TTF", "en"), ("US LNG exports Henry Hub", "en"), ("LNG project final investment decision", "en"),
]
CATS = {
    "政策": [(r"制裁|sanction|禁止|ban\b|关税|tariff|储气.{0,4}目标|storage target|price cap|限价", 4), (r"政策|policy|regulation|欧盟委员会|European Commission", 2)],
    "宏观": [(r"战争|war|冲突|conflict|袭击|attack|停火|ceasefire", 3), (r"美元|dollar|经济|economy", 1)],
    "供应": [(r"霍尔木兹|Hormuz|停产|outage|shut|中断|disruption|罢工|strike|检修|maintenance", 4), (r"投产|start.?up|最终投资决定|FID|产能|capacity|装船|cargo", 3), (r"产量|production|output", 2)],
    "需求": [(r"储气库|storage|寒潮|cold|热浪|heatwave|采暖|heating", 3), (r"进口|import|需求|demand|消费", 2)],
    "市场": [(r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record|highest since|lowest since", 2), (r"TTF|JKM|Henry Hub|亨利港", 2)],
}
TOPIC = re.compile(r"天然气|LNG|液化气|气价|储气|\bgas\b|natural gas|TTF|JKM|Henry Hub", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|gas station|加油站|gasoline|汽油|tear gas|毒气|LPG|液化石油气|greenhouse gas|温室气体", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"卡塔尔|Qatar|霍尔木兹|Hormuz", "QAP"), (r"阿联酋|UAE|ADNOC", "AEP"), (r"美国|U\.?S\.?\b|Cheniere|Venture Global|Henry Hub|亨利港", "USP"),
    (r"俄罗斯|Russia|Gazprom|Novatek|北极 ?LNG|Arctic LNG", "RUP"), (r"澳大利亚|Australia|Woodside|Santos", "AUP"), (r"加拿大|Canada", "CAP"),
    (r"挪威|Norway|Equinor", "NOP"), (r"阿尔及利亚|Algeria", "DZP"), (r"伊朗|Iran", "IRP"), (r"土库曼|Turkmen", "TMP"), (r"马来西亚|Malaysia|Petronas", "MYP"),
    (r"欧盟|欧洲|Europe|EU\b|TTF|德国|Germany|意大利|Italy", "EU"), (r"中国|China|Chinese|中石油|中海油|PetroChina|CNOOC", "CN"),
    (r"日本|Japan|JERA", "JP"), (r"韩国|Korea|KOGAS", "KR"), (r"印度|India", "IN"), (r"英国|U\.?K\.?\b|Britain", "UK"),
    (r"土耳其|Turkey|Türkiye", "TR"), (r"墨西哥|Mexico", "MX"), (r"台湾|Taiwan", "TW"),
]

if __name__ == "__main__":
    news.main(globals())
