#!/usr/bin/env python3
"""
鸡肉新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索肉鸡和鸡肉相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 chicken-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "鸡肉", "CHICKEN"
QUERIES = [
    ("白羽肉鸡 价格 OR 鸡苗", "zh"), ("黄羽鸡 价格 OR 出栏", "zh"), ("祖代 种鸡 引种 OR 更新", "zh"),
    ("圣农 OR 立华 OR 温氏 肉鸡", "zh"), ("鸡肉 进口 OR 出口", "zh"), ("禽流感 疫情", "zh"),
    ("China chicken imports Brazil", "en"), ("China broiler poultry production", "en"),
]
CATS = {
    "政策": [(r"反倾销|anti-dumping|关税|tariff|准入|access|禁令|ban\b|暂停", 4), (r"农业农村部|政策|补贴|subsid", 2)],
    "宏观": [(r"CPI|消费价格|通胀|inflation", 3), (r"贸易|trade", 1)],
    "供应": [(r"禽流感|疫情|avian (flu|influenza)|bird flu|HPAI", 4), (r"祖代|引种|种鸡|grandparent|breeder", 3), (r"出栏|存栏|产能|鸡苗", 2)],
    "需求": [(r"消费|需求|demand|餐饮|团餐|肯德基|KFC", 2), (r"进口|出口|import|export", 2)],
    "市场": [(r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record", 2), (r"毛鸡|鸡价|鸡苗价|broiler price", 2)],
}
TOPIC = re.compile(r"肉鸡|鸡肉|白羽|黄羽|鸡苗|种鸡|禽肉|毛鸡|\bbroilers?\b|\bchicken\b|\bpoultry\b", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|鸡汤|吃鸡|鸡血|斗鸡|rubber chicken|chicken out|鸡蛋|蛋鸡|\beggs?\b", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"圣农|Sunner", "SN"), (r"温氏|Wens", "WSJ"), (r"立华", "LHG"), (r"新希望|六和|New Hope", "XXWL"), (r"正大|CP Group|Charoen", "ZDJ"),
    (r"仙坛", "XT"), (r"凤祥", "FX"), (r"益客|春雪|民和|益生|大成", "SM"),
    (r"巴西|Brazil", "IBR"), (r"俄罗斯|Russia", "IRU"), (r"泰国|Thailand|Thai", "ITH"), (r"美国|U\.?S\.?\b|American", "IUS"),
    (r"山东|福建|江苏", "HDP"), (r"辽宁|吉林|黑龙江|东北", "DBP"), (r"广东|广西", "HN"), (r"出口|export", "EXO"),
]

if __name__ == "__main__":
    news.main(globals())
