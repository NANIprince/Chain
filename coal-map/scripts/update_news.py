#!/usr/bin/env python3
"""
动力煤新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索动力煤相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 coal-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "动力煤", "COAL"
QUERIES = [
    ("动力煤 价格 OR 港口库存", "zh"), ("煤炭 产量 安全检查 OR 超产", "zh"), ("电厂 日耗 OR 迎峰度夏 OR 迎峰度冬", "zh"), ("进口煤 关税 OR 印尼煤", "zh"),
    ("thermal coal Newcastle price", "en"), ("Indonesia coal production quota", "en"), ("India coal imports power demand", "en"),
    ("coal gas switching LNG Japan Korea", "en"), ("China coal output", "en"), ("Russia coal exports sanctions", "en"),
]
CATS = {
    "政策": [(r"安全检查|超产|核查|停产整顿|safety (inspection|check)|DMO|HBA|出口禁令|export ban|配额|quota", 4), (r"关税|tariff|长协|年度合同|保供", 3),
             (r"碳中和|碳达峰|去煤|coal phase.?out|政策|regulation|policy", 1)],
    "宏观": [(r"制裁|sanction|特朗普|Trump|贸易协议|trade (deal|agreement)", 2), (r"LNG|天然气|natural gas|气价|gas price|霍尔木兹|Hormuz", 3), (r"美元|dollar|油价|crude", 1)],
    "供应": [(r"矿难|事故|accident|塌方|透水|爆炸|explosion", 4), (r"暴雨|洪水|flood|rain|雨季|飓风|cyclone", 3), (r"罢工|strike|铁路|rail|港口|port", 2), (r"产量|output|production", 2)],
    "需求": [(r"日耗|用电|电力需求|power demand|electricity demand|热浪|heatwave|寒潮|cold", 3), (r"水电|hydropower|风电|光伏|solar|wind", 2), (r"进口|import", 1), (r"需求|demand|消费", 1)],
    "市场": [(r"港口库存|秦皇岛|CCI|Newcastle|纽卡斯尔|API2", 2), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|month high|month low", 2), (r"IEA|国际能源署|中国煤炭工业协会|CCTD", 2)],
}
TOPIC = re.compile(r"动力煤|煤炭|煤价|电煤|进口煤|thermal coal|\bcoal\b", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|焦煤|焦炭|炼焦|coking coal|met coal|metallurgical coal|charcoal|木炭|coal tar", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"山西|陕西|内蒙古|鄂尔多斯|榆林|新疆|国家能源|中煤|Shanxi|Inner Mongolia", "CNP"), (r"中国|China|Chinese|秦皇岛|电厂", "CN"), (r"印度|India|CIL|Coal India", "IN"),
    (r"印尼|Indonesia|Kalimantan|加里曼丹", "IDP"), (r"澳大利亚|Australia|Newcastle|纽卡斯尔|新南威尔士|NSW|Whitehaven|Glencore", "AUP"), (r"俄罗斯|Russia|Kuzbass|库兹巴斯", "RUP"),
    (r"南非|South Africa|Richards Bay|理查兹湾", "ZAP"), (r"哥伦比亚|Colombia|Cerrejon", "COP"), (r"美国|U\.?S\.?\b|United States|Powder River", "US"),
    (r"日本|Japan", "JP"), (r"韩国|Korea", "KR"), (r"欧盟|Europe|EU\b|Germany|德国|波兰|Poland|ARA|API2", "EU"),
    (r"越南|Vietnam|菲律宾|Philippines|马来西亚|Malaysia|泰国|Thailand|台湾|Taiwan|孟加拉|Bangladesh|巴基斯坦|Pakistan", "SEA"),
]

if __name__ == "__main__":
    news.main(globals())
