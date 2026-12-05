// 在建产能：一行 = 一个项目（单位：万吨铜/年）
// 列：节点id, 项目, 企业, 新增产能, 单位, 开工日期, 预计投产日期, 进度%（100 = 已投产）, 来源/备注
// 2026-12-05：补充 Udokan、Tía María、智利 2026 年投产项目。
CU.capacity = [
  ["RUP", "乌多坎铜矿一期（俄罗斯）", "Udokan Copper", 15, "万吨/年", "2019-01", "2026-09", 100, "Kitco/路透 2026-09-02：2023-09 起产精矿，阴极铜因 2023-12 火灾推迟近三年后于 2026-09 投产；一期 2026 年起年产约 15 万吨，二期合计约 55 万吨 https://www.kitco.com/news/off-the-wire/2026-09-02/russias-udokan-launches-copper-cathode-production-after-fire-related【估：开工月份】"],
  ["PE", "Tía María（秘鲁）", "Southern Copper 南方铜业", 12, "万吨/年", "2025-01", "2027-09", 50, "Rio Times 2026-08-06：设计年产阴极铜 12 万吨，目标 2027 年三季度投产 https://www.riotimesonline.com/tia-maria-peru-southern-copper-snmpe-2026/【估：开工月份、进度】"],
  ["CL", "智利 2026 年投产项目合计（7 个）", "Collahuasi、Codelco Rajo Inca、Capstone Mantos Blancos 等", 50, "万吨/年", "2023-01", "2026-12", 80, "MINING.COM（约 2025-12）：7 个项目 2026 年投产，合计新增近 50 万吨/年，投资 71 亿美元 https://www.mining.com/?p=1194714【估：多为扩产和品位改善，实际增量和进度不确定】"],
  ["OTP", "奥尤陶勒盖地下矿（蒙古）", "Rio Tinto 力拓", 30, "万吨/年", "2023-03", "2028", 70, "地下矿 2023 年投产后爬坡，目标 2028-2036 年均约 50 万吨；2026 年 1-7 月蒙古精矿产量 +18%。新增量和进度【估】"],
  ["CD", "卡莫阿-卡库拉三期", "Ivanhoe / 紫金", 20, "万吨/年", "2022-06", "2024-05", 100, "三期选厂 2024 年投产；2025-05 矿井进水后整体未恢复满产。新增量【估】"],
];
CU.capacityWindowMonths = 24;
