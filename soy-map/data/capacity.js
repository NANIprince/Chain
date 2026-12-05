// 在建产能：一行 = 一个项目（大豆压榨厂，单位：万吨大豆/年；1 万吨 ≈ 36.7 万蒲式耳）
// 2026-12-05：补充 AGP、Incobrasa、路易达孚、ADM 项目；嘉吉 Pemiscot 未查到 2026 年最新进展，仍待核实。
// 列：节点id, 项目, 企业, 新增产能, 单位, 开工日期, 预计投产日期, 进度%（100 = 已投产）, 来源/备注
SOY.capacity = [
  ["US", "密苏里州 Pemiscot 县压榨厂", "Cargill 嘉吉", 169, "万吨/年", "2023-03", "2026", 90, "设计 6200 万蒲式耳/年；嘉吉 2022 年公告计划 2026 年投产。进度【估】，待核实 https://www.cargill.com/2022/cargill-to-build-new-soybean-processing-facility-in-southeast-mi"],
  ["US", "内布拉斯加州 David City 压榨厂", "AGP", 136, "万吨/年", "2023-06", "2025-08", 100, "AGP 公告 2025-07-21：2025-07-17 落成，满产后年加工超过 5000 万蒲式耳，8 月底前开始商业运营 https://www.agp.com/press_release/agp-celebrates-grand-opening-of-new-soybean-processing-facility-in-david-city-nebraska/【估：开工月份】"],
  ["US", "伊利诺伊州 Gilman 新压榨厂（西厂）", "Incobrasa", 136, "万吨/年", "2024-06", "2026-07", 100, "AgriNews 2026-07-11：新厂落成，公司年加工能力翻倍至近 1 亿蒲式耳（新厂日加工 16 万蒲式耳），新增约 5000 万蒲式耳 https://www.agrinews-pubs.com/business/2026/07/11/incobrasa-expands-capacity-to-nearly-100-million-bushels/【估：开工月份；新增量按翻倍推算】"],
  ["US", "俄亥俄州 Upper Sandusky 压榨厂", "Louis Dreyfus 路易达孚", 150, "万吨/年", "2024-01", "2026-11", 100, "RFD-TV 2026-11-18：已开始 24 小时收豆，正在试车爬坡；设计年压榨约 5500 万蒲式耳，2024 年初开工 https://www.rfdtv.com/upper-sandusky-crushing-facility-open-and-receiving-soybeans"],
  ["US", "ADM 四厂扩能（印第安纳、密苏里、内布拉斯加、北达科他）", "ADM", 70, "万吨/年", "2026-09", "2029-01", 5, "Processing Journal 2026-09-15：Frankfort、Deerfield、Lincoln、Spiritwood 四厂合计新增约 70 万吨/年（超过 2500 万蒲式耳），2028 年中至 2029 年初完工 https://www.processingjournal.com/article/1155458/soybean-crush-expansion-accelerates-across-u-s【估：开工月份、进度】"],
  ["US", "艾奥瓦州 Shell Rock 压榨厂", "Shell Rock Soy Processing", 105, "万吨/年", "2022-06", "2024-10", 100, "日加工约 11 万蒲式耳【估】，2024 年投产，待核实"],
];
// 产能净变化统计窗口（月）：近 N 个月已投产 + 未来计划投产
SOY.capacityWindowMonths = 24;
