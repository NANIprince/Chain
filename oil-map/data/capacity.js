// 在建产能：一行 = 一个项目（单位：万桶/日）
// 列：节点id, 项目, 企业, 新增产能, 单位, 开工日期, 预计投产日期, 进度%（100 = 已投产）, 来源/备注
// 供应端 = 油田开发项目（产区节点）；需求端 = 炼厂（炼厂加工地节点，常减压蒸馏能力）。2026-12-05 整理。
OIL.capacity = [
  // —— 供应端：油田 ——
  ["GYP", "Uaru（Errea Wittu FPSO）",     "埃克森美孚", 25, "万桶/日", "2023-04", "2026-11", 100, "Rigzone 2026-11-17：埃克森美孚 2026-11-16 宣布投产，2027 年一季度达到初始产能 25 万桶/日；Stabroek 届时合计 110 万桶/日 https://www.rigzone.com/news/guyana_to_reach_11_mmbpd_of_oil_production_as_uaru_starts_up-17-nov-2026-185098-article/【估：开工月份】"],
  ["GYP", "Whiptail（Jaguar FPSO）",      "埃克森美孚", 25, "万桶/日", "2024-04", "2027-09", 70, "Energy News Beat 2026-10-24 引 EIA：Jaguar 25 万桶/日，2027 年投产 https://energynewsbeat.co/crude-oil-news/the-americas-are-the-new-oil-growth-engine-1-66-million-barrels-a-day-in-2026-as-opec-output-falls-5-4-million/【估：开工、投产月份、进度】"],
  ["GYP", "Hammerhead",                   "埃克森美孚", 15, "万桶/日", "2025-09", "2029-06", 20, "同上：15 万桶/日，2029 年投产（公司争取 2028 年）【估：开工、投产月份、进度】"],
  ["BRP", "Búzios P-78 FPSO",             "巴西国家石油", 18, "万桶/日", "2022-01", "2025-12", 100, "同上：P-78 设计 18 万桶/日，2025-12-31 投产【估：开工月份】"],
  ["BRP", "Búzios P-79 FPSO",             "巴西国家石油", 18, "万桶/日", "2022-06", "2026-05", 100, "同上：P-79 设计 18 万桶/日，2026-05-01 投产，比计划提前三个月【估：开工月份】"],
  ["OTP", "GranMorgu（苏里南）",          "道达尔能源", 22, "万桶/日", "2024-10", "2028-06", 30, "同上：22 万桶/日，2028 年年中首油【估：开工月份、进度】"],

  // —— 需求端：炼厂 ——
  ["ROW", "丹格特炼厂（尼日利亚）",       "Dangote", 65, "万桶/日", "2016-01", "2025-06", 100, "2024-01 投产，2025 年逐步满负荷，汽油全面生产 https://www.gibsons.co.uk/report/refinery-developments/【估：满负荷月份；扩建到 140 万桶/日的计划未计入】"],
  ["ROW", "Olmeca 炼厂（墨西哥 Dos Bocas）", "墨西哥国家石油 Pemex", 34, "万桶/日", "2019-08", "2025-12", 100, "Gibson 2025-06：34 万桶/日，开车推迟，2025 年下半年爬坡，满产时间不明 https://www.gibsons.co.uk/report/refinery-developments/【估：投产月份；实际开工率偏低】"],
];
OIL.capacityWindowMonths = 24;
