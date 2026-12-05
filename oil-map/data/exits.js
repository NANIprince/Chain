// 产能退出：一行 = 一个项目
// 列：节点id, 项目, 企业, 退出产能, 单位, 宣布日期, 退出完成日期, 类型(关厂/停线/改种/弃耕/拟建取消), 来源/备注
// 供应端 = 油田停产减产；需求端 = 炼厂关闭。2026-12-05 整理。
OIL.exits = [
  // —— 供应端 ——
  ["SAP", "海湾产油国战争停产（合计，挂在沙特节点）", "沙特、伊拉克、科威特、阿联酋、卡塔尔等", 250, "万桶/日", "2026-02-28", "2027-06", "停线", "EIA STEO 2026-11：2026-02-28 美伊冲突后中东原油停产 2026 年 5 月峰值 1090 万桶/日，10 月仍停 250 万桶/日；假设 2026 年内持平，2027 年二季度末大部分恢复 https://petroeyes.com/deep-dives/eia-november-2026-short-term-energy-outlook/【估：按 10 月仍停的量计，恢复时间按 EIA 假设】"],

  // —— 需求端：炼厂关闭 ——
  ["US",  "LyondellBasell 休斯敦炼厂",   "LyondellBasell", 26.4, "万桶/日", "2022-04", "2025-03", "关厂", "EIA 2026-06-29：263,776 桶/日，2025 年 3 月停止炼油 https://www.eia.gov/todayinenergy/detail.php?id=67807"],
  ["US",  "Phillips 66 洛杉矶炼厂",      "Phillips 66", 13.9, "万桶/日", "2024-10", "2025-10", "关厂", "EIA 2026-06-29：138,700 桶/日，2025 年 10 月停产 https://www.eia.gov/todayinenergy/detail.php?id=67807"],
  ["US",  "Valero 贝尼西亚炼厂",         "Valero", 14.5, "万桶/日", "2025-04", "2026-03", "关厂", "EIA 2026-06-29：145,000 桶/日，已停止炼油，2026 年 3 月起从产能统计中剔除 https://www.eia.gov/todayinenergy/detail.php?id=67807"],
  ["EUR", "格兰杰默斯炼厂（英国）",      "Petroineos", 15, "万桶/日", "2023-11", "2025-04", "关厂", "Gibson 2025-06：15 万桶/日，已关闭，改为进口终端 https://www.gibsons.co.uk/report/refinery-developments/【估：完成月份】"],
  ["EUR", "韦瑟林炼厂（德国）",          "壳牌 Shell", 15, "万桶/日", "2024-06", "2025-12", "关厂", "Gibson 2025-06：15 万桶/日，2025 年关闭或改造 https://www.gibsons.co.uk/report/refinery-developments/【估：完成月份】"],
  ["EUR", "盖尔森基兴炼厂部分装置（德国）", "BP", 8.6, "万桶/日", "2024-12", "2025-12", "停线", "Gibson 2025-06：总能力 25.7 万桶/日，2025 年关闭约三分之一，其余出售 https://www.gibsons.co.uk/report/refinery-developments/【估：按三分之一折算，完成月份】"],
  ["CN",  "大连石化炼厂",                "中国石油", 41, "万桶/日", "2024-09", "2025-06", "关厂", "Gibson 2025-06：41 万桶/日，2025 年 6 月底永久关闭（搬迁至长兴岛新项目）https://www.gibsons.co.uk/report/refinery-developments/【估：宣布月份】"],
];
