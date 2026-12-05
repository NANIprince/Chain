// 预警表。列：端(供给/需求), 类型, 级别, 影响节点, 地区, 标题, 开始, 结束, 预计影响, 来源
// 「预计影响」里标「推断」的是根据事实做的判断，不是来源原话。2026-12-05 整理。
CKC.alerts = [
  ["供给", "其他", "高", "AUP", "全球", "澳洲主焦煤价格 9 月日内高点约 283 美元/吨，为 2024 年 3 月以来最高", "2026-08-15", null,
   "REQ：主焦煤（澳大利亚离岸）6 月季度均价 239 美元/吨，7-8 月初回落到约 224 美元/吨，8 月底涨到 263 美元/吨；预计 2026-27 财年均价 233 美元/吨，此后回落",
   "https://www.industry.gov.au/publications/resources-and-energy-quarterly-september-2026"],
  ["供给", "其他", "中", "MNP,RUP", "蒙古、俄罗斯", "蒙古、俄罗斯柴油短缺推高成本、限制出口", "2026-03-01", null,
   "REQ：蒙古出口受柴油短缺制约，俄罗斯煤企面临柴油成本压力。推断：中国北方焦化厂的进口煤供应可能偏紧",
   "https://www.industry.gov.au/publications/resources-and-energy-quarterly-september-2026"],
  ["需求", "政策", "高", "CN", "中国", "中国粗钢产量下降，炼焦煤进口逐年减少（REQ：2024 年 1.22 亿吨 → 2027 年 1.06 亿吨）", "2025-01-01", null,
   "推断：中国需求下降、印度和东南亚需求上升，海运焦煤需求重心向印度转移",
   "https://www.industry.gov.au/publications/resources-and-energy-quarterly-september-2026"],
  ["需求", "其他", "中", "IN", "印度", "印度炼焦煤进口增长：2024 年 7700 万吨 → 2026 年 9000 万吨（REQ）", "2024-01-01", null,
   "推断：印度成为最大的海运焦煤增量市场，对澳洲、美国、俄罗斯焦煤需求上升",
   "https://www.industry.gov.au/publications/resources-and-energy-quarterly-september-2026"],
];
