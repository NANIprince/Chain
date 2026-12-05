#!/usr/bin/env python3
"""
原油新闻自动汇总脚本（与橡胶、大豆、铜版同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索原油相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件（过滤掉每日行情评论），去重、分类、关联图谱节点，
      每周最多留 2 条，写入 data/news_auto.js。页面把它和人工整理的 data/news.js 合在一起标在行情图上。
      只保存标题、日期、来源、一句话摘要和原文链接，不转载正文。

用法（在 oil-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。想调整关注点：改下面的 QUERIES（搜索词）、CATS（分类关键词和权重）、NOISE（排除词）。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "原油", "OIL"
PER_WEEK = 2          # 每周最多保留几条
MIN_SCORE = 3         # 重要性门槛（关键词权重之和）

# 搜索词：(搜索词, 语言)。
QUERIES = [
    ("原油 价格 布伦特", "zh"), ("欧佩克 OR OPEC+ 增产 OR 减产", "zh"), ("霍尔木兹 原油", "zh"), ("原油 制裁 俄罗斯 OR 伊朗", "zh"),
    ("炼厂 关闭 OR 投产 炼油", "zh"), ("原油 进口 中国", "zh"), ("原油 库存 EIA", "zh"), ("柴油 短缺 OR 裂解价差", "zh"),
    ("OPEC+ output decision", "en"), ("Strait of Hormuz oil", "en"), ("oil sanctions Russia Iran", "en"), ("refinery closure OR refinery startup", "en"),
    ("IEA oil market report", "en"), ("EIA crude inventories", "en"), ("Brent crude record OR surge OR plunge", "en"), ("Guyana OR Brazil oil production FPSO", "en"),
]
# 分类：类别 → [(正则, 权重)]。命中多个类别时取得分最高的。
CATS = {
    "政策": [(r"制裁|sanction|price cap|限价", 4), (r"OPEC|欧佩克|配额|quota|减产协议|增产", 3), (r"关税|tariff|战略储备|SPR|strategic reserve|释放储备", 3),
             (r"禁运|embargo|出口禁令|export ban|policy|政策|法规|regulation", 2)],
    "宏观": [(r"美联储|降息|加息|Fed\b|rate cut|美元|dollar", 2), (r"战争|war|冲突|conflict|袭击|strike on|attack|停火|ceasefire|Iran|伊朗", 3), (r"经济|GDP|PMI|recession|衰退|刺激|stimulus", 1)],
    "供应": [(r"霍尔木兹|Hormuz|红海|Red Sea|油轮|tanker|管道|pipeline", 3), (r"停产|减产|shut[- ]?in|halt|outage|disrupt|中断|关闭", 3), (r"复产|restart|resume|投产|start[- ]?up|first oil|FPSO", 2),
             (r"产量|output|production|钻机|rig count|页岩|shale", 2), (r"炼厂|refiner|refinery|裂解|crack", 2), (r"飓风|hurricane|风暴|storm|火灾|fire|无人机|drone", 3)],
    "需求": [(r"需求|demand|消费|进口|import", 1), (r"柴油|diesel|汽油|gasoline|航煤|jet fuel|航空|air travel", 2), (r"电动车|EV\b|electric vehicle", 1)],
    "市场": [(r"IEA|国际能源署|EIA|OPEC 月报|oil market report|STEO", 3), (r"创.{0,4}(新高|新低)|历史新高|record (high|low)|all-time high|year high|飙升|暴跌|surge|plunge", 3), (r"库存|inventor|stocks\b|逆价差|backwardation|升水|premium", 2), (r"布伦特|Brent|WTI|上海原油|INE", 1)],
}
TOPIC = re.compile(r"原油|石油|油价|crude|oil|OPEC|欧佩克|炼厂|refiner|Brent|布伦特|WTI|柴油|diesel|汽油|gasoline", re.I)
# 每日行情评论、研报、广告之类：排除
NOISE = re.compile(r"早评|午评|晚评|日评|早盘|午盘|夜盘|收盘|开盘|盘面|盘中|操作建议|策略|日报|周报|月报|快讯|一览|行情$|行情分析|价格行情|今日|最新价格|报价|走势分析|技术分析|调价窗口|油价调整|加满一箱|"
                   r"股票|股份|概念股|涨停|跌停|招聘|中标|融资|stock to buy|shares|dividend|penny|earnings call|"
                   r"指南|解读|怎么|如何|攻略|commentary|opinion|what is|guide|how to|explained|interview|blog|webinar|podcast|"
                   r"olive oil|palm oil|essential oil|cooking oil|CBD|食用油|橄榄油|精油|机油|润滑油|oil painting|油画", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"沙特|Saudi|Aramco|阿美", "SAP"), (r"伊拉克|Iraq|Basra|巴士拉", "IQP"), (r"伊朗|Iran", "IRP"), (r"科威特|Kuwait", "KWP"), (r"阿联酋|UAE|Emirates|ADNOC", "AEP"),
    (r"卡塔尔|Qatar", "QAP"), (r"俄罗斯|Russia|Urals|乌拉尔|Rosneft", "RUP"), (r"加拿大|Canada|Alberta|Trans Mountain", "CAP"), (r"巴西|Brazil|Petrobras|巴西国油", "BRP"),
    (r"圭亚那|Guyana|Stabroek", "GYP"), (r"哈萨克|Kazakh|CPC|Tengiz", "KZP"), (r"挪威|Norway|Johan Sverdrup", "NOP"),
    (r"页岩|shale|Permian|二叠纪|美国.{0,4}产量|U\.?S\.? (crude )?output", "USP"), (r"中国|China|Chinese|INE|上海原油", "CN"), (r"印度|India|Reliance", "IN"),
    (r"日本|Japan", "JP"), (r"韩国|Korea", "KR"), (r"欧洲|欧盟|Europe|EU\b|Germany|德国|英国|Britain|UK\b", "EUR"), (r"美国|U\.?S\.?\b|United States|America|EIA", "US"),
    (r"柴油|diesel|瓦斯油|gasoil", "DSL"), (r"航煤|jet fuel|航空|aviation", "JET"), (r"汽油|gasoline|petrol", "GAS"), (r"船燃|bunker|燃料油|fuel oil", "FO"),
]

if __name__ == "__main__":
    news.main(globals())
