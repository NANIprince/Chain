// 重要新闻事件：会在「行情与新闻」图上按日期标记，点击可看摘要和原文。
// 每行：日期, 类别(政策/宏观/供应/需求/市场), 标题, 摘要, 原文链接(可留空), 关联节点id(可留空，多个用逗号)
WHEAT.news = [
  ["2026-11-05", "供应", "IKAR 下调俄罗斯 2026/27 小麦出口预估到 3950 万吨",
   "黑海出口走廊物流受阻，俄罗斯出口商转向铁路和波罗的海港口；芝加哥小麦从四个月低点回升到 6 美元/蒲式耳。", "https://tradingeconomics.com/commodity/wheat/news/598466", "RUP"],
  ["2026-11-10", "市场", "AMIS：2026/27 全球小麦产量上调到 8.191 亿吨，贸易下降约 8.5%",
   "土耳其天气改善，哈萨克斯坦、俄罗斯、乌克兰单产好于预期；贸易 1.932 亿吨（上年 2.112 亿吨），主要因俄乌出口受物流限制。", "https://www.fastmarkets.com/insights/amis-revises-global-wheat-and-corn-forecast-warns-on-black-sea-bottleneck/", "RUP,UAP,KZP"],
];

// 不想显示的自动汇总新闻：把标题原样复制到这里（一行一个，用英文引号）
WHEAT.newsHide = [
];
