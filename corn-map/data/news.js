// 重要新闻事件：会在「行情与新闻」图上按日期标记，点击可看摘要和原文。
// 每行：日期, 类别(政策/宏观/供应/需求/市场), 标题, 摘要, 原文链接(可留空), 关联节点id(可留空，多个用逗号)
// 人工条目会和自动汇总的 data/news_auto.js 合在一起显示；同一事件人工条目优先。
CORN.news = [
  ["2026-11-10", "市场", "美国农业部 11 月：美国玉米单产下调到 179.6，南美产量上调",
   "美国 2026 年玉米产量 158.9 亿蒲式耳，比 2025 年少 10 亿蒲式耳以上；2026/27 出口下调 2500 万蒲式耳到 33 亿；巴西、阿根廷各上调 200 万吨。", "https://www.world-grain.com/articles/23493-us-harvest-wraps-up-but-war-and-trade-risks-remain", "USP,BRP,ARP"],
  ["2026-11-10", "市场", "AMIS：2026/27 全球玉米产量上调到 13.18 亿吨，贸易 2.08 亿吨",
   "阿根廷、巴西、印度、美国前景改善；巴西和美国生物乙醇需求、亚洲和北非饲用需求上调。", "https://www.fastmarkets.com/insights/amis-revises-global-wheat-and-corn-forecast-warns-on-black-sea-bottleneck/", "BRP,ARP,USP"],
];

// 不想显示的自动汇总新闻：把标题原样复制到这里（一行一个，用英文引号）
CORN.newsHide = [
];
