#!/usr/bin/env python3
"""
铝新闻自动汇总脚本（与其他品种同一方法）

作用：从免费新闻聚合源（Google 新闻 RSS，失败时用必应新闻 RSS）按关键词搜索铝、氧化铝、铝土矿相关新闻，
      只保留政策、宏观、供应、需求方面的重要事件，去重、分类、关联图谱节点，每周最多留 2 条，写入 data/news_auto.js。

用法（在 aluminium-map 文件夹里打开终端）：
    python scripts/update_news.py                    # 抓最近的新闻，并入已有结果
    python scripts/update_news.py --backfill 2024-12 # 按月回补从 2024-12 起的新闻（第一次用）

只用 Python 自带库。抓取、筛选、写文件的逻辑在共用引擎 shared/py/chainkit/news.py，这里只放本品种的设置。
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "py"))
from chainkit import news   # 共用引擎：shared/py/chainkit/news.py

NAME, NS = "铝", "AL"
QUERIES = [
    ("电解铝 减产 OR 复产", "zh"), ("氧化铝 价格 OR 投产", "zh"), ("几内亚 铝土矿", "zh"), ("云南 电解铝 限电", "zh"), ("铝锭 社会库存", "zh"),
    ("aluminium smelter", "en"), ("aluminum tariff Section 232", "en"), ("Guinea bauxite", "en"), ("alumina price", "en"),
    ("LME aluminium stocks", "en"), ("EGA OR Alba aluminium Hormuz", "en"), ("Rusal aluminium", "en"), ("Indonesia aluminium smelter", "en"),
]
CATS = {
    "政策": [(r"232|关税配额|制裁|sanction|禁令|ban\b|采矿证|licen[cs]e|CBAM|碳边境", 4), (r"产能上限|产能置换|能耗|双碳|限电|power curb|electricity", 3),
             (r"补贴|subsid|政策|法规|regulation|policy", 1)],
    "宏观": [(r"关税|tariff", 3), (r"贸易协议|trade (deal|agreement|truce)|特朗普|Trump", 2), (r"美联储|Fed\b|美元|dollar|电价|power price|天然气|natural gas", 1)],
    "供应": [(r"减产|停产|curtail|shut|outage|事故|accident|罢工|strike", 4), (r"霍尔木兹|Hormuz|红海|Red Sea|雨季|rainy season|枯水|drought", 4),
             (r"复产|投产|restart|commission|新产能|new capacity|expansion|扩建", 3), (r"产量|output|production", 2)],
    "需求": [(r"新能源车|电动车|EV\b|光伏|solar|特高压|电网|grid|数据中心|data cent", 3), (r"进口|import|出口|export", 1), (r"铝材|铝型材|铝板带|semis|extrusion|rolled|packaging|易拉罐|can\b", 2), (r"需求|demand|消费", 1)],
    "市场": [(r"LME|上期所|SHFE|库存|stocks|inventor|升水|premium", 2), (r"创.{0,4}(新高|新低)|\d+年(来)?(新)?(高|低)|record high|year high|year low|month high|month low", 2), (r"IAI|国际铝业协会|CRU|安泰科|SMM|上海有色", 2)],
}
TOPIC = re.compile(r"电解铝|氧化铝|铝土矿|铝锭|铝价|沪铝|铝业|铝厂|alumin|bauxite", re.I)
NOISE = re.compile(news.BASE_NOISE + r"|铝合金门窗|铝箔纸|阿尔茨海默|aluminum foil recipe|aluminium-free|deodorant", re.I)
NODES = [  # 关键词 → 图谱节点
    (r"几内亚|Guinea|Boké|博凯|Simandou", "CNS"), (r"澳大利亚|Australia|Queensland|Western Australia", "OCS"), (r"巴西|Brazil|Alunorte|Hydro", "AMS"),
    (r"云南|内蒙古|新疆|山东|宏桥|中铝|Chalco|Hongqiao", "CNS"), (r"中国|China|Chinese|沪铝|上期所", "CN"), (r"印度|India|Hindalco|Vedanta|NALCO", "INS"),
    (r"俄铝|俄罗斯|Rusal|Russia", "RUS"), (r"阿联酋|巴林|沙特|卡塔尔|阿曼|海湾|EGA|Alba|Ma'aden|Qatalum|Hormuz|霍尔木兹|Gulf|UAE|Bahrain|Saudi", "GCS"),
    (r"加拿大|Canada|Quebec|魁北克", "CAS"), (r"挪威|冰岛|Norway|Iceland|Europe|欧洲|欧盟|EU\b|Spain|西班牙", "EU"),
    (r"印尼|Indonesia|马来西亚|Malaysia|Kalimantan", "SAS"), (r"美国|U\.?S\.?\b|United States|Midwest|Alcoa|Century Aluminum", "US"),
    (r"日本|Japan|MJP", "JP"), (r"韩国|Korea", "KR"),
]

if __name__ == "__main__":
    news.main(globals())
