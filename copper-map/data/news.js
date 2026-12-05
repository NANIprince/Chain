// 重要新闻事件：会在「行情与新闻」图上按日期标记，点击可看摘要和原文。
// 每行：日期, 类别(政策/宏观/供应/需求/市场), 标题, 摘要, 原文链接(可留空), 关联节点id(可留空，多个用逗号)
CU.news = [
  ["2025-12-19", "市场", "2026 年铜精矿长单加工费定为 0",
   "Antofagasta 与中国冶炼厂谈定 2026 年 TC/RC 为 0 美元/吨、0 美分/磅，创历史最低，反映精矿极度紧张。", "https://www.mining.com/web/antofagasta-agrees-zero-copper-processing-charges-for-2026-with-chinese-smelter", "CL,CN"],
  ["2026-09-10", "市场", "LME 三个月期铜盘中创纪录 14,875 美元/吨",
   "美国精炼铜关税预期把金属吸入美国、LME 库存下降，叠加智利多起事故，铜价创历史新高。", "https://fastmarkets.com/insights/base-metals-head-to-lme-week-2026-with-record-low-tcs-war-hit-supply-chains", "US,CL"],
  ["2026-10-14", "市场", "ICSG：2027 年精炼铜过剩扩大到约 37 万吨",
   "国际铜研究小组预计 2026 年过剩约 10.4 万吨，2027 年随印尼、印度、欧盟冶炼产能投产扩大到约 36.8 万吨。", "https://www.canadianminingjournal.com/news/global-copper-surplus-to-more-than-triple-by-2027-icsg/", ""],
];

// 不想显示的自动汇总新闻：把标题原样复制到这里（一行一个，用英文引号）
CU.newsHide = [
];
