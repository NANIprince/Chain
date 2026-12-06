#!/usr/bin/env python3
"""
锂新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索锂相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 lithium-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "锂", "LI"
QUERIES = [
    ("碳酸锂 价格 OR 期货", "zh"), ("锂矿 停产 OR 复产", "zh"), ("枧下窝 OR 宜春 锂云母", "zh"), ("储能电池 出货", "zh"), ("锂辉石 进口", "zh"),
    ("lithium mine restart OR curtail", "en"), ("Zimbabwe lithium export ban", "en"), ("Chile lithium Codelco SQM", "en"), ("Argentina lithium brine project", "en"),
    ("spodumene price Pilbara Minerals", "en"), ("lithium energy storage demand", "en"), ("CATL lithium mine", "en"),
]
CATS = {
    "政策": [(r"出口禁令|export ban|禁止出口|国有化|nationali|特许权|royalt|采矿证|mining licen[cs]e|环评|EIA", 4), (r"关税|tariff|IRA|通胀削减|出口管制|export control", 3),
             (r"补贴|subsid|政策|法规|regulation|policy|以旧换新", 1)],
    "宏观": [(r"贸易协议|trade (deal|agreement|truce)|特朗普|Trump", 2), (r"美联储|Fed\b|美元|dollar", 1)],
    "供应": [(r"停产|减产|curtail|halt|suspend|shut|care and maintenance", 4), (r"复产|restart|投产|commission|first production|扩产|expansion|ramp.?up", 3),
             (r"产量|output|production|guidance", 2)],
    "需求": [(r"储能|energy storage|ESS|BESS", 3), (r"新能源车|电动车|EV\b|electric vehicle|动力电池|battery demand|磷酸铁锂|LFP|固态电池|solid-state", 2), (r"需求|demand|消费|订单|orders", 1)],
    "市场": [(r"广期所|GFEX|碳酸锂期货|lithium carbonate futures|库存|inventor", 2), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|month high|month low", 2), (r"Benchmark|Fastmarkets|上海有色|SMM|Platts", 2)],
}
TOPIC = re.compile(r"锂|lithium|spodumene|锂辉石|锂云母", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|锂电池起火|电动自行车|e-bike fire|lithium battery fire|充电宝", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"澳大利亚|Australia|Pilbara|Greenbushes|Mineral Resources|Liontown|IGO", "AUP"), (r"智利|Chile|SQM|Codelco|Atacama|阿塔卡马", "CLP"),
    (r"阿根廷|Argentina|Salar|Rio Tinto lithium|Arcadium", "ARP"), (r"津巴布韦|Zimbabwe|Bikita|Arcadia", "ZWP"), (r"巴西|Brazil|Sigma", "BRP"),
    (r"马里|Mali|Goulamina|尼日利亚|Nigeria|纳米比亚|Namibia", "AFP"), (r"加拿大|Canada|Quebec", "CAP"),
    (r"宜春|枧下窝|江西|青海|西藏|四川|Jiangxi|Qinghai|Sichuan|Yichun", "CNP"), (r"赣锋|天齐|Ganfeng|Tianqi|锂盐|碳酸锂|lithium carbonate|hydroxide|氢氧化锂", "CNR"),
    (r"宁德时代|CATL|比亚迪|BYD|中国|China|Chinese|储能", "CN"), (r"韩国|Korea|LG Energy|POSCO|EcoPro|SK On|Samsung SDI", "KR"), (r"日本|Japan|Panasonic|Sumitomo", "JP"),
    (r"美国|U\.?S\.?\b|United States|Albemarle|雅保|Thacker Pass", "US"), (r"欧盟|Europe|EU\b|Germany|德国", "EU"),
]

if __name__ == "__main__":
    news.main(globals())
