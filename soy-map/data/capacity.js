// 在建产能：一行 = 一个项目（大豆压榨厂，单位：万吨大豆/年；1 万吨 ≈ 36.7 万蒲式耳）
// 列：节点id, 项目, 企业, 新增产能, 单位, 开工日期, 预计投产日期, 进度%（100 = 已投产）, 来源/备注
SOY.capacity = [
  ["US", "密苏里州 Pemiscot 县压榨厂", "Cargill 嘉吉", 169, "万吨/年", "2023-03", "2026", 90, "设计 6200 万蒲式耳/年；嘉吉 2022 年公告计划 2026 年投产。进度【估】，待核实 https://www.cargill.com/2022/cargill-to-build-new-soybean-processing-facility-in-southeast-mi"],
  ["US", "艾奥瓦州 Shell Rock 压榨厂", "Shell Rock Soy Processing", 105, "万吨/年", "2022-06", "2024-10", 100, "日加工约 11 万蒲式耳【估】，2024 年投产，待核实"],
];
// 产能净变化统计窗口（月）：近 N 个月已投产 + 未来计划投产
SOY.capacityWindowMonths = 24;
