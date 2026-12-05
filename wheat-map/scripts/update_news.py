#!/usr/bin/env python3
"""
小麦新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索小麦相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 wheat-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "小麦", "WHEAT"
QUERIES = [
    ("小麦 进口", "zh"), ("小麦 最低收购价 OR 收购 OR 拍卖", "zh"), ("俄罗斯 小麦 出口", "zh"), ("小麦 产量 干旱 OR 冻害", "zh"),
    ("埃及 小麦 采购", "zh"), ("印度 小麦 出口禁令", "zh"),
    ("wheat WASDE", "en"), ("Russia wheat export tax OR quota", "en"), ("Black Sea wheat exports", "en"), ("Egypt wheat tender OR purchase", "en"),
    ("Australia wheat crop", "en"), ("Argentina wheat harvest", "en"), ("Kansas wheat drought", "en"), ("China wheat imports", "en"),
]
CATS = {
    "政策": [(r"出口(税|关税|限制|禁令|配额)|export (tax|duty|ban|curb|restriction|quota)|配额|quota", 4), (r"最低收购价|收购|收储|抛储|拍卖|国储|中储粮|储备|Sinograin|FCI", 3),
             (r"招标|tender|GASC|Mostakbal|OAIC", 3), (r"补贴|政策|法规|regulation|policy", 1)],
    "宏观": [(r"关税|tariff", 3), (r"战争|war|冲突|conflict|袭击|attack|停火|ceasefire|和谈|peace talks", 3), (r"贸易协议|trade (deal|agreement)|贸易战|trade war|特朗普|Trump", 2), (r"美联储|降息|加息|Fed\b|美元|dollar|卢布|rouble|ruble", 1)],
    "供应": [(r"干旱|旱情|drought|dry|热浪|heat", 4), (r"洪水|暴雨|flood|excess rain|冻害|霜冻|frost|freeze|winterkill", 4), (r"厄尔尼诺|拉尼娜|El Ni[nñ]o|La Ni[nñ]a", 3),
             (r"黑海|Black Sea|港口|port|航运|shipping|走廊|corridor", 3), (r"播种|收获|planting|sowing|harvest", 2), (r"减产|增产|产量|crop|output|production|yield|单产", 2)],
    "需求": [(r"采购|购买|买入|purchase|bought|buy(s|ing)?\b|订单|export sales", 3), (r"进口|import", 1), (r"面粉|flour|milling|饲料|feed", 1), (r"需求|demand|消费", 1)],
    "市场": [(r"WASDE|供需报告|USDA|美国农业部|IGC|AMIS|IKAR|SovEcon|ABARES", 3), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|month high|month low", 2), (r"持仓|open interest|基金|funds", 1)],
}
TOPIC = re.compile(r"小麦|麦价|wheat|durum", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|荞麦|燕麦|麦片|面包店|食谱|做法|营养|无麸质|recipe|buckwheat|oatmeal|gluten[- ]free|bakery|Wheaton|wheat beer|Shredded Wheat", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"俄罗斯|Russia|IKAR|SovEcon", "RUP"), (r"乌克兰|Ukrain", "UAP"), (r"欧盟|欧洲|EU\b|Europe|法国|France|Euronext|MATIF|德国|Germany|罗马尼亚|Romania", "EUP"),
    (r"加拿大|Canada", "CAP"), (r"澳大利亚|Australia|ABARES", "AUP"), (r"美国|U\.?S\.?\b|United States|Kansas|堪萨斯|America", "USP"), (r"阿根廷|Argentin", "ARP"),
    (r"哈萨克|Kazakh", "KZP"), (r"中国|China|Chinese|中储粮|Sinograin|最低收购价", "CN"), (r"印度|India|FCI", "IN"),
    (r"埃及|Egypt|GASC|Mostakbal|阿尔及利亚|Algeria|OAIC|摩洛哥|Morocco|北非|North Africa", "NAF"), (r"沙特|Saudi|伊朗|Iran|伊拉克|Iraq|中东|Middle East", "MEA"),
    (r"印尼|菲律宾|越南|东南亚|Indonesia|Philippines|Vietnam|Southeast Asia", "SEA"),
]

if __name__ == "__main__":
    news.main(globals())
