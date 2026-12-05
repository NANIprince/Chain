#!/usr/bin/env python3
"""
棉花新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索棉花相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 cotton-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "棉花", "COTTON"
QUERIES = [
    ("棉花 进口 配额", "zh"), ("新疆 棉花 产量 OR 采摘", "zh"), ("储备棉 轮入 OR 轮出", "zh"), ("纺织 服装 出口 订单", "zh"), ("棉花 目标价格 补贴", "zh"),
    ("cotton WASDE", "en"), ("Brazil cotton exports", "en"), ("Texas cotton drought", "en"), ("cotton India CCI", "en"),
    ("UFLPA Xinjiang cotton", "en"), ("cotton export sales China OR Vietnam OR Bangladesh", "en"), ("Australia cotton crop", "en"),
]
CATS = {
    "政策": [(r"配额|quota|滑准税|关税配额|进口许可", 4), (r"储备棉|轮入|轮出|抛储|收储|国储|CCI|最低支持价|MSP", 3), (r"UFLPA|强迫劳动|forced labo|新疆.*(禁令|制裁)|Xinjiang.*(ban|sanction)", 3),
             (r"目标价格|补贴|subsid|政策|法规|regulation|policy", 1)],
    "宏观": [(r"关税|tariff", 3), (r"贸易协议|trade (deal|agreement|truce)|贸易战|trade war|特朗普|Trump", 2), (r"美联储|降息|加息|Fed\b|美元|dollar|原油|crude|涤纶|polyester", 1)],
    "供应": [(r"干旱|旱情|drought|dry|热浪|heat", 4), (r"洪水|暴雨|flood|excess rain|冰雹|hail|飓风|hurricane", 4), (r"厄尔尼诺|拉尼娜|El Ni[nñ]o|La Ni[nñ]a|季风|monsoon", 3),
             (r"虫害|pest|棉铃虫|bollworm|whitefly", 3), (r"播种|采摘|收获|planting|harvest|弃种|abandon", 2), (r"减产|增产|产量|crop|output|production|yield|单产", 2)],
    "需求": [(r"采购|购买|purchase|bought|订单|orders|export sales", 3), (r"进口|import", 1), (r"纺纱|纺织|服装|spinning|mill|textile|apparel|garment", 2), (r"需求|demand|消费", 1)],
    "市场": [(r"WASDE|供需报告|USDA|美国农业部|ICAC|CAI|ABARES", 3), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|month high|month low", 2), (r"持仓|open interest|基金|funds|认证库存|certified stocks", 1)],
}
TOPIC = re.compile(r"棉花|棉价|郑棉|新疆棉|棉纱|cotton", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|棉签|棉被|棉袜|棉衣|棉花糖|海绵|cotton candy|cotton swab|Cotton On|cottonwood|Cottonmouth|Cotton Bowl|Joseph Cotton", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"新疆|Xinjiang|兵团", "CNP"), (r"中国|China|Chinese|储备棉|郑棉", "CN"), (r"印度|India|CCI", "INP"), (r"巴西|Brazil|ABRAPA|马托格罗索|Mato Grosso", "BRP"),
    (r"美国|U\.?S\.?\b|United States|Texas|得州|America", "USP"), (r"巴基斯坦|Pakistan", "PKP"), (r"乌兹别克|Uzbek|中亚|Central Asia", "CAP"),
    (r"澳大利亚|Australia", "AUP"), (r"贝宁|马里|布基纳|科特迪瓦|Benin|Mali|Burkina|West Africa|西非", "AFP"), (r"土耳其|Turkey|Türkiye", "TR"),
    (r"孟加拉|Bangladesh", "BD"), (r"越南|Vietnam", "VN"), (r"印尼|Indonesia", "ID"),
]

if __name__ == "__main__":
    news.main(globals())
