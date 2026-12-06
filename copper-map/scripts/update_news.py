#!/usr/bin/env python3
"""
铜新闻自动汇总脚本（与橡胶、大豆版同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索铜相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件（过滤掉每日行情评论），去重、分类、关联图谱节点，
      每周最多留 2 条，写入 data/news_auto.js。页面把它和人工整理的 data/news.js 合在一起标在行情图上。
      只保存标题、日期、来源、一句话摘要和原文链接，不转载正文。

用法（在 copper-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。想调整关注点：改下面的 QUERIES（搜索词）、CATS（分类关键词和权重）、NOISE（排除词）。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "铜", "CU"
PER_WEEK = 2          # 每周最多保留几条
MIN_SCORE = 3         # 重要性门槛（关键词权重之和）

# 搜索词：(搜索词, 语言)。
QUERIES = [
    ("铜价", "zh"), ("铜矿 减产 OR 停产 OR 事故", "zh"), ("铜精矿 加工费", "zh"), ("铜 关税 美国", "zh"), ("冶炼厂 减产 铜", "zh"),
    ("铜 库存 LME OR 上期所 OR COMEX", "zh"), ("刚果金 铜 OR 智利 铜", "zh"), ("铜 需求 电网 OR 新能源", "zh"),
    ("copper mine output", "en"), ("copper tariff Section 232", "en"), ("copper treatment charges", "en"),
    ("Chile copper Codelco OR Escondida", "en"), ("Grasberg OR Kamoa-Kakula copper", "en"), ("ICSG copper", "en"), ("copper price record", "en"),
]
# 分类：类别 → [(正则, 权重)]。命中多个类别时取得分最高的。
CATS = {
    "政策": [(r"关税|tariff|Section 232|232", 3), (r"出口禁令|出口(税|限制)|export (ban|tax|curb)|特许权|royalt", 4), (r"收储|抛储|国储|储备|stockpil", 3),
             (r"国有化|nationali|合同|contract|permit|许可|环保|regulation|policy|政策|法规", 1)],
    "宏观": [(r"美联储|降息|加息|Fed\b|rate cut|美元|dollar", 2), (r"贸易战|trade war|贸易协议|trade deal|特朗普|Trump", 2), (r"经济|GDP|PMI|recession|衰退|刺激|stimulus", 1)],
    "供应": [(r"事故|accident|fatal|死亡|塌方|雪崩|avalanche|泥石流|mudslide|进水|flood", 4), (r"罢工|strike|抗议|protest|封锁|blockade", 4), (r"停产|减产|halt|suspend|shut|curtail|cut (output|production)", 3),
             (r"复产|restart|resume|投产|ramp", 2), (r"产量|output|production|guidance|指引", 2), (r"加工费|TC/RC|TC\b|treatment charge|冶炼厂|smelter", 2), (r"地震|earthquake|风暴|storm|暴雨|rain", 3)],
    "需求": [(r"电网|grid|新能源|EV|电动车|数据中心|data cent|AI\b", 2), (r"空调|家电|房地产|property|建筑|construction", 1), (r"需求|demand|消费|进口|import", 1)],
    "市场": [(r"ICSG|国际铜研究小组|WBMS", 3), (r"创.{0,4}(新高|新低)|历史新高|record (high|low)|all-time high|year high", 3), (r"库存|inventor|stocks\b|逆价差|backwardation|升水|premium", 2), (r"LME|COMEX|上期所|SHFE", 1)],
}
TOPIC = re.compile(r"铜|copper|Codelco|Escondida|Grasberg|Kamoa", re.I)
# 每日行情评论、研报、广告之类：排除
NOISE = re.compile(r"早评|午评|晚评|日评|早盘|午盘|夜盘|收盘|开盘|盘面|盘中|操作建议|策略|日报|周报|月报|快讯|一览|行情$|行情分析|价格行情|今日|最新价格|报价|走势分析|技术分析|"
                   r"股票|股份|概念股|涨停|跌停|招聘|中标|融资|stock to buy|shares|dividend|penny|junior|drill(ing)? results|assay|"
                   r"指南|解读|怎么|如何|攻略|commentary|opinion|what is|guide|how to|explained|interview|blog|webinar|podcast|"
                   r"铜锣|铜仁|青铜|铜牌|铜像|bronze|copper ?(wire )?theft|偷|盗|jewelry|cookware|IUD|Coppergate|Copperfield|Copper Mountain", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"智利|Chile|Codelco|Escondida|Teniente|Antofagasta|Centinela|Pelambres", "CL"), (r"秘鲁|Peru|Las Bambas|Antamina|Cerro Verde", "PE"),
    (r"刚果|Congo|DRC|Kamoa|洛阳钼业|CMOC|Kinshasa", "CD"), (r"印尼|Indonesia|Grasberg|Freeport Indonesia", "IDP"), (r"赞比亚|Zambia", "ZMP"),
    (r"俄罗斯|Russia|Nornickel|诺里尔斯克", "RUP"), (r"蒙古|Mongolia|Oyu Tolgoi|巴拿马|Panama|墨西哥|Mexico", "OTP"),
    (r"中国|China|Chinese|上期所|SHFE|冶炼厂|smelter", "CN"), (r"美国|U\.?S\.?\b|United States|America|COMEX|关税|tariff", "US"),
    (r"欧盟|欧洲|EU\b|Europe|Aurubis", "EU"), (r"日本|Japan", "JP"), (r"印度|India|Adani|Hindalco", "IN"),
    (r"电网|grid|电缆|cable", "POW"), (r"电动车|新能源车|EV\b|electric vehicle", "TRN"),
]

if __name__ == "__main__":
    news.main(globals())
