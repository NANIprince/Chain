#!/usr/bin/env python3
"""
橡胶新闻自动汇总脚本

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索天然橡胶相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件（过滤掉每日行情评论），去重、分类、关联图谱节点，
      每周最多留 2 条，写入 data/news_auto.js。页面把它和人工整理的 data/news.js 合在一起标在行情图上。
      只保存标题、日期、来源、一句话摘要和原文链接，不转载正文。

用法（在 rubber-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。想调整关注点：改下面的 QUERIES（搜索词）、CATS（分类关键词和权重）、NOISE（排除词）。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "橡胶", "RUBBER"
PER_WEEK = 2          # 每周最多保留几条
MIN_SCORE = 3         # 重要性门槛（关键词权重之和）

# 搜索词：(搜索词, 语言)。中文为主，几条英文补充国际事件。
QUERIES = [
    ("天然橡胶", "zh"), ("橡胶 产区", "zh"), ("橡胶 EUDR", "zh"), ("天然橡胶 关税", "zh"),
    ("天然橡胶 收储 OR 抛储", "zh"), ("橡胶 泰国 OR 越南 OR 印尼 OR 科特迪瓦", "zh"), ("ANRPC 天然橡胶", "zh"),
    ("轮胎 反倾销 OR 关税", "zh"), ("丁二烯橡胶 OR 顺丁橡胶", "zh"),
    ("natural rubber", "en"), ("rubber EUDR", "en"), ("rubber Thailand flood OR drought", "en"), ("ANRPC rubber", "en"),
]
# 分类：类别 → [(正则, 权重)]。命中多个类别时取得分最高的。
CATS = {
    "政策": [(r"EUDR|毁林|零毁林|deforestation", 2), (r"推迟|延期|暂缓|生效|实施|通过|批准|修订|简化|禁令|终裁|初裁|delay|postpone|adopt|approv|amend|simplif|enter(s|ed)? into force|\bban\b|final ruling", 2), (r"收储|抛储|放储|国储|储备", 4), (r"出口(限制|禁令|税|配额)|export (ban|tax|curb|restriction)", 4),
             (r"反倾销|反补贴|anti-?dumping|countervailing", 3), (r"补贴|政策|法规|regulation|policy", 1)],
    "宏观": [(r"关税|tariff", 3), (r"美联储|降息|加息|Fed\b|rate cut", 2), (r"原油|crude|oil price", 1), (r"贸易战|trade war|贸易协议|trade deal", 2)],
    "供应": [(r"洪水|洪灾|水灾|flood", 4), (r"干旱|旱情|drought", 4), (r"台风|风灾|typhoon|storm", 3), (r"厄尔尼诺|拉尼娜|El Ni[nñ]o|La Ni[nñ]a", 3),
             (r"停割|开割|割胶|tapping", 2), (r"减产|增产|产量|output|production", 2), (r"白粉病|叶病|病害|leaf (fall|disease)", 3), (r"胶价.*(补贴|托底)|胶农", 1)],
    "需求": [(r"轮胎|tyre|tire", 1), (r"开工率", 1), (r"汽车(销量|产量|零售)|car sales|auto sales", 2), (r"需求|demand|消费", 1)],
    "市场": [(r"ANRPC|IRSG|天然橡胶生产国协会|国际橡胶研究组", 3), (r"上市|新合约|交易规则|保证金|listing", 2), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low", 2)],
}
EUDR_EVENT = re.compile(r"(EUDR|零毁林|毁林法|[Dd]eforestation [Rr]egulation).*(推迟|延期|暂缓|生效|实施|通过|批准|修订|简化|delay|postpone|adopt|approv|amend|simplif)|(推迟|延期|delay|postpone).*(EUDR|零毁林)", re.I)
TOPIC = re.compile(r"橡胶|胶价|胶农|轮胎|rubber|tyre|tire", re.I)
# 每日行情评论、研报、广告之类：排除
NOISE = re.compile(r"早评|午评|晚评|日评|早盘|午盘|夜盘|收盘|开盘|盘面|盘中|操作建议|策略|日报|周报|月报|快讯|一览|行情$|行情分析|价格行情|今日|最新价格|报价|走势分析|技术分析|"
                   r"股票|股份|概念股|涨停|跌停|招聘|中标|融资|手套|鞋|床垫|地板|跑道|playground|gloves|mattress|stock to buy|shares|"
                   r"指南|解读|怎么|如何|攻略|倒计时|入场券|合规工具|平台|commentary|opinion|timeline|what is|policy brief|briefing|guide|how to|what it means|explained|interview|blog|webinar|podcast|readiness|prepar|tool|platform|"
                   r"走私|逃税|查封|摩多|smuggl|coffee|cocoa|soy|palm oil|timber|furniture|leather|IKEA|咖啡|可可|大豆|棕榈油|家具", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"泰国|Thai", "TH"), (r"印尼|印度尼西亚|Indonesia", "ID"), (r"越南|Vietnam", "VN"), (r"马来西亚|Malaysia", "MY"),
    (r"科特迪瓦|Ivory Coast|C[oô]te d", "CI"), (r"海南|云南|国产胶", "CNP"), (r"欧盟|EUDR|欧洲|EU\b|Europe", "EU"),
    (r"美国|U\.?S\.?\b|United States|America", "US"), (r"印度(?!尼)|India", "IN"), (r"日本|Japan", "JP"),
    (r"全钢|卡车胎|truck tyre|TBR", "TT"), (r"半钢|乘用车胎|passenger tyre|PCR", "TP"),
]
FILTER_EXISTING = False   # 旧条目不按 TOPIC 重新过滤（EUDR 类条目标题里常不提品种）

if __name__ == "__main__":
    news.main(globals())
