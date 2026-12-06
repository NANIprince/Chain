// 预警表。一行 = 一条预警，分「供给」「需求」两端并列显示。
// 列：端(供给/需求), 类型(天气/航运/需求/政策/其他), 级别(高/中/低), 影响节点(id，多个用逗号分隔),
//     地区/航线/范围, 标题, 开始日期, 结束日期(未知填 null), 预计影响, 来源(可填网址)
// 「预计影响」里标「推断」的是根据事实做的判断，不是来源原话。2026-12-05 整理。
CORN.alerts = [
  // —— 供给端 ——
  ["供给", "天气", "高", "BRP,ARP", "南美产区", "强厄尔尼诺：NOAA 发布厄尔尼诺预警，预计持续到 2027 年一季度", "2026-10-08", "2027-03-31",
   "推断：厄尔尼诺年阿根廷和巴西南部多雨、利于单产，巴西北部偏旱；2027 年巴西二茬播种窗口可能受一茬大豆收获推迟影响",
   "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml"],
  ["供给", "航运", "中", "UAP", "黑海", "黑海航运受阻：俄乌两国谷物出口下调", "2026-10-01", null,
   "AMIS 2026-11 月报：黑海地区物流受限；美国农业部 11 月下调俄乌出口、上调其期末库存。推断：乌克兰玉米出口节奏放慢，欧盟和中东买家转向巴西、阿根廷",
   "https://www.fastmarkets.com/insights/amis-revises-global-wheat-and-corn-forecast-warns-on-black-sea-bottleneck/"],
  ["供给", "其他", "中", "USP,BRP,ARP", "全球", "美国农业部 11 月：美国 2026 年玉米减产超 10 亿蒲式耳，南美增产", "2026-11-10", "2027-01-12",
   "美国产量 158.9 亿蒲式耳、单产 179.6；巴西上调到 1.41 亿吨、阿根廷 5700 万吨，各增 200 万吨。推断：2026/27 年度美国出口份额让给南美",
   "https://www.world-grain.com/articles/23493-us-harvest-wraps-up-but-war-and-trade-risks-remain"],

  // —— 需求端与政策 ——
  ["需求", "政策", "中", "USP,CN", "中美", "中国恢复采购美国玉米的预期落空", "2025-11-01", null,
   "World Grain：特朗普-习近平会谈后市场期待中国买美玉米，但没有兑现，美国玉米出口主要靠墨西哥和日本。推断：中国进口以巴西、乌克兰为主，且远低于 720 万吨配额",
   "https://www.world-grain.com/articles/23493-us-harvest-wraps-up-but-war-and-trade-risks-remain"],
  ["需求", "其他", "中", "US,BR,EU", "全球", "美伊冲突、霍尔木兹海峡风险推高化肥和能源成本", "2026-03-01", null,
   "推断：氮肥（尿素）价格上涨会压低 2027 年玉米种植意愿，利好玉米远期；能源价格高也提高燃料乙醇掺混需求",
   "https://www.world-grain.com/articles/23493-us-harvest-wraps-up-but-war-and-trade-risks-remain"],
];
