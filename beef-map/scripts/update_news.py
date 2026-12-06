#!/usr/bin/env python3
"""
牛肉新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索牛肉和肉牛相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 beef-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "牛肉", "BEEF"
QUERIES = [
    ("进口牛肉 配额 OR 保障措施", "zh"), ("肉牛 价格 OR 存栏", "zh"), ("牛肉 进口 巴西 OR 澳大利亚", "zh"),
    ("beef exports China quota Brazil", "en"), ("US cattle herd beef prices", "en"), ("New World screwworm cattle Mexico", "en"),
    ("Australia beef exports", "en"), ("beef imports tariff", "en"), ("India buffalo meat exports", "en"),
]
CATS = {
    "政策": [(r"配额|quota|保障措施|safeguard|反倾销|anti-dumping|禁令|ban\b|暂停|suspend", 4), (r"关税|tariff|检疫|quarantine|准入|access", 3), (r"补贴|subsid|政策|regulation|policy", 1)],
    "宏观": [(r"贸易协议|trade (deal|agreement)|特朗普|Trump", 2), (r"美元|dollar|雷亚尔|real\b", 1)],
    "供应": [(r"螺旋蝇|screwworm|口蹄疫|foot.and.mouth|FMD|疯牛病|BSE|疫情|outbreak", 4), (r"干旱|drought|牧草|pasture", 3), (r"存栏|herd|屠宰|slaughter|出栏", 2), (r"产量|output|production", 2)],
    "需求": [(r"进口|import", 2), (r"消费|demand|需求|零售|retail", 1)],
    "市场": [(r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|record low", 2), (r"活牛|live cattle|架子牛|feeder cattle|USDA|美国农业部", 2)],
}
TOPIC = re.compile(r"牛肉|肉牛|活牛|架子牛|beef|cattle", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|牛市|bull market|牛奶|dairy|Beef Wellington|beef up|beefed", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"巴西|Brazil|JBS|Minerva|Marfrig", "BRP"), (r"澳大利亚|Australia|MLA", "AUP"), (r"阿根廷|Argentina", "ARP"), (r"印度|India|buffalo", "INP"),
    (r"新西兰|New Zealand", "NZP"), (r"乌拉圭|Uruguay", "UYP"), (r"巴拉圭|Paraguay", "PYP"), (r"墨西哥|Mexico|screwworm|螺旋蝇", "MXP"),
    (r"加拿大|Canada", "CAP"), (r"美国|U\.?S\.?\b|United States|Tyson|Cargill", "US"), (r"中国|China|Chinese", "CN"),
    (r"欧盟|Europe|EU\b", "EU"), (r"日本|Japan", "JP"), (r"韩国|Korea", "KR"), (r"俄罗斯|Russia", "RU"),
]

if __name__ == "__main__":
    news.main(globals())
