#!/usr/bin/env python3
"""
大豆新闻自动汇总脚本（与橡胶版同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索大豆相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件（过滤掉每日行情评论），去重、分类、关联图谱节点，
      每周最多留 2 条，写入 data/news_auto.js。页面把它和人工整理的 data/news.js 合在一起标在行情图上。
      只保存标题、日期、来源、一句话摘要和原文链接，不转载正文。

用法（在 soy-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。想调整关注点：改下面的 QUERIES（搜索词）、CATS（分类关键词和权重）、NOISE（排除词）。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "大豆", "SOY"
PER_WEEK = 2          # 每周最多保留几条
MIN_SCORE = 3         # 重要性门槛（关键词权重之和）

# 搜索词：(搜索词, 语言)。中文为主，几条英文补充国际事件。
QUERIES = [
    ("大豆 进口", "zh"), ("大豆 关税", "zh"), ("中美 大豆", "zh"), ("巴西 大豆", "zh"), ("阿根廷 大豆 出口税 OR 出口关税", "zh"),
    ("大豆 收储 OR 拍卖 中储粮", "zh"), ("豆粕 生猪 饲料 需求", "zh"), ("大豆 压榨 油厂", "zh"),
    ("soybean China purchases", "en"), ("soybean Brazil crop drought OR rain", "en"), ("soybean WASDE", "en"),
    ("Argentina soybean export tax", "en"), ("biofuel RVO soybean oil", "en"), ("soybean tariff", "en"),
]
# 分类：类别 → [(正则, 权重)]。命中多个类别时取得分最高的。
CATS = {
    "政策": [(r"出口(税|关税|限制|禁令|配额)|export (tax|duty|ban|curb|restriction)|retenciones", 4), (r"收储|抛储|拍卖|国储|中储粮|储备", 3),
             (r"RVO|45Z|可再生燃料|生物柴油掺混|biofuel (mandate|blend)|blending mandate|Renewable Fuel Standard|\bRFS\b|EPA", 3),
             (r"EUDR|毁林|deforestation|soy moratorium|大豆禁令", 2), (r"转基因|GMO|biotech approv", 2), (r"补贴|政策|法规|regulation|policy", 1)],
    "宏观": [(r"关税|tariff", 3), (r"贸易协议|trade (deal|agreement|truce)|贸易战|trade war|特朗普|Trump|习近平|Xi\b", 2), (r"美联储|降息|加息|Fed\b|rate cut|美元|dollar", 1), (r"原油|crude", 1)],
    "供应": [(r"干旱|旱情|drought|dry", 4), (r"洪水|洪涝|暴雨|flood|excess rain", 4), (r"厄尔尼诺|拉尼娜|El Ni[nñ]o|La Ni[nñ]a", 3), (r"霜冻|frost", 3),
             (r"播种|收获|planting|harvest", 2), (r"减产|增产|产量|crop|output|production|yield|单产", 2), (r"巴拉那河|Paraná river|low water|水位", 2)],
    "需求": [(r"采购|购买|买入|purchase|bought|buy(s|ing)?\b|订单|flash sale|export sales", 3), (r"进口|import", 1), (r"压榨|crush", 2), (r"生猪|能繁母猪|饲料|hog|feed", 1), (r"需求|demand|消费", 1)],
    "市场": [(r"WASDE|供需报告|USDA|美国农业部|CONAB", 3), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|seven-week high|month high", 2), (r"持仓|open interest|基金|funds", 1)],
}
EUDR_EVENT = re.compile(r"(EUDR|零毁林|[Dd]eforestation [Rr]egulation).*(推迟|延期|暂缓|生效|实施|delay|postpone)", re.I)
TOPIC = re.compile(r"大豆|豆粕|豆油|油厂|压榨|soy|soybean|soymeal|soyoil|crush", re.I)
# 每日行情评论、研报、广告之类：排除
NOISE = re.compile(r"早评|午评|晚评|日评|早盘|午盘|夜盘|收盘|开盘|盘面|盘中|操作建议|策略|日报|周报|月报|快讯|一览|行情$|行情分析|价格行情|今日|最新价格|报价|走势分析|技术分析|"
                   r"股票|股份|概念股|涨停|跌停|招聘|中标|融资|食谱|做法|豆浆|豆腐|豆奶|豆芽|营养|减肥|健康|recipe|milk|tofu|sauce|"
                   r"指南|解读|怎么|如何|攻略|stock to buy|shares|dividend|commentary|opinion|what is|guide|how to|explained|interview|blog|webinar|podcast|"
                   r"Soy Sauce|Sony|soya chunk|candle", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"巴西|Brazil|马托格罗索|Mato Grosso", "BRP"), (r"美国|U\.?S\.?\b|United States|America|Midwest|Iowa|Illinois", "USP"),
    (r"阿根廷|Argentin", "ARP"), (r"巴拉圭|Paraguay", "PYP"), (r"中国|China|Chinese|中储粮|Sinograin|中粮|COFCO", "CN"),
    (r"欧盟|EUDR|欧洲|EU\b|Europe", "EU"), (r"墨西哥|Mexico", "MX"), (r"东南亚|印尼|越南|泰国|Southeast Asia|Indonesia|Vietnam", "SEA"),
    (r"生物柴油|可再生柴油|biodiesel|renewable diesel|biofuel|RVO|45Z", "BIO"), (r"生猪|饲料|豆粕|hog|feed|soymeal", "FEED"),
]
FILTER_EXISTING = False   # 旧条目不按 TOPIC 重新过滤（EUDR 类条目标题里常不提品种）

if __name__ == "__main__":
    news.main(globals())
