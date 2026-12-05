// 基本设置。改完保存，刷新浏览器即可生效。
window.COTTON = {
  title: "棉花供需图谱",
  unit: "万吨",
  // 期间：美国农业部的国际市场年度（8 月至次年 7 月）。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2024/25", "2025/26", "2026/27F"],
  defaultPeriod: "2025/26",
  // 年度 → UN Comtrade 日历年：2024/25 年度（8 月起）的出口大部分发生在 2025 年（巴西 7 月-次年 1 月出口高峰）
  tradeYearMap: { "2024/25": "2025", "2025/26": "2026" },
  // 链条到纺纱厂为止：棉纱、坯布、服装是下游产品，不再往下画
  layers: ["产区", "流通方式", "纺纱地"],
  consLabel: "纺纱用棉合计",
  tradeMode: "share",
  tradeExportNode: "EXP",
  homeConsumer: { CNP: "CN", INP: "IN", BRP: "BR", USP: "US", PKP: "PK", TRP: "TR", CAP: "ROW", AUP: "ROW", AFP: "ROW", OTP: "ROW" },
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "收获与出口节奏（旺 = 收获上市、出口高峰）",
  gapColorMax: 0.10,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "年度产量、出口、进口、纺纱用棉和库存为美国农业部 2026 年 11 月 WASDE（百万包 × 217.7 公斤折成万吨）；流向分配为模型估算。缺口 ≈ 当期库存变化。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "棉花种植（产区）", demand: "纺纱厂" },
  capEquivUnit: "万吨棉花/年",
  capEquivNote: "纺纱产能通常按纱锭数统计，折算成用棉量口径不一，第一版暂未整理。"
};
