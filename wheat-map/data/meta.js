// 基本设置。改完保存，刷新浏览器即可生效。
window.WHEAT = {
  title: "小麦供需图谱",
  unit: "万吨",
  // 期间：美国农业部的国际市场年度（贸易年度为 7 月至次年 6 月）。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2024/25", "2025/26", "2026/27F"],
  defaultPeriod: "2025/26",
  // 年度 → UN Comtrade 日历年：北半球 7-8 月收获后即进入出口高峰，2024/25 年度的出口大部分发生在 2024 年下半年至 2025 年上半年，取 2025 年
  tradeYearMap: { "2024/25": "2025", "2025/26": "2026" },
  // 链条到面粉厂、饲料厂为止；面粉、麸皮是下游产品，不再往下画
  layers: ["产区", "流通方式", "消费地", "终端用途"],
  tradeMode: "share",
  tradeExportNode: "EXP",
  homeConsumer: { EUP: "EU", RUP: "RU", USP: "US", CNP: "CN", INP: "IN", CAP: "ROW", AUP: "ROW", ARP: "ROW", UAP: "ROW", KZP: "ROW", OTP: "ROW" },
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "收获与出口节奏（旺 = 收获上市、出口高峰）",
  gapColorMax: 0.10,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "年度产量、出口、进口、饲用、消费和库存为美国农业部 2026 年 11 月 WASDE；流向分配和非饲用部分的用途拆分为模型估算。中国、印度产量大但几乎不参与贸易，本国使用占全球消费四成。缺口 ≈ 当期库存变化。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "小麦种植（产区）", demand: "面粉厂、饲料厂" },
  capEquivUnit: "万吨小麦/年",
  capEquivNote: "面粉厂产能按年加工小麦量计。小麦加工产能分散、新增和退出很少有统一统计，第一版暂未整理。"
};
