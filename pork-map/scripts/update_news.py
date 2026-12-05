#!/usr/bin/env python3
"""
猪肉新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索生猪和猪肉相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 pork-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "猪肉", "PORK"
QUERIES = [
    ("生猪 价格 OR 猪价", "zh"), ("能繁母猪 存栏 OR 产能调控", "zh"), ("猪肉 收储 OR 储备", "zh"),
    ("牧原 OR 温氏 OR 新希望 出栏", "zh"), ("猪肉 进口 反倾销 OR 关税", "zh"), ("非洲猪瘟 疫情", "zh"),
    ("China hog prices pork", "en"), ("China pork imports EU anti-dumping", "en"),
]
CATS = {
    "政策": [(r"收储|储备|产能调控|调减|反倾销|anti-dumping|关税|tariff", 4), (r"农业农村部|发改委|政策|补贴|subsid", 2)],
    "宏观": [(r"CPI|消费价格|通胀|inflation", 3), (r"贸易|trade", 1)],
    "供应": [(r"非洲猪瘟|猪瘟|疫情|ASF|swine fever", 4), (r"能繁母猪|母猪|sow|存栏|出栏|产能", 3), (r"二次育肥|压栏|体重", 2)],
    "需求": [(r"消费|需求|demand|腌腊|春节|备货", 2), (r"进口|import", 2)],
    "市场": [(r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record", 2), (r"猪价|生猪期货|猪粮比|hog price", 2)],
}
TOPIC = re.compile(r"生猪|猪肉|猪价|母猪|猪企|养猪|猪粮比|\bhogs?\b|\bpork\b|\bswine\b|\bpigs?\b", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|猪八戒|小猪佩奇|Peppa|guinea pig|pig iron|piggy", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"牧原|Muyuan", "MY"), (r"温氏|Wens", "WS"), (r"双胞胎", "SBT"), (r"新希望|New Hope", "XXW"), (r"正大|CP Group|Charoen", "ZD"),
    (r"德康", "DK"), (r"正邦", "ZB"), (r"中粮|COFCO", "ZL"), (r"天邦|海大|扬翔|唐人神|新五丰|巨星|大北农|京基|立华", "OTL"),
    (r"散户|中小养殖", "SM"), (r"巴西|Brazil", "IBR"), (r"西班牙|Spain|Spanish", "IES"), (r"欧盟|EU\b|European|荷兰|丹麦", "IEU"),
    (r"美国|U\.?S\.?\b|American", "IUS"), (r"四川|云南|贵州|重庆", "XNP"), (r"河南|湖南|湖北", "HZP"), (r"广东|广西", "HN"),
    (r"山东|江西|江苏|浙江|上海", "HD"), (r"东北|辽宁|吉林|黑龙江", "DBP"),
]

if __name__ == "__main__":
    news.main(globals())
