// 基本设置。改完保存，刷新浏览器即可生效。
window.SUGAR = {
  title: "白糖供需图谱",
  unit: "万吨",
  // 期间：美国农业部的国际市场年度（各国口径不同，巴西 4 月-次年 3 月、印度和泰国 10 月-次年 9 月）。
  periods: ["2024/25", "2025/26", "2026/27F"],
  defaultPeriod: "2025/26",
  tradeYearMap: { "2024/25": "2025", "2025/26": "2026" },
  // 链条到消费地（精炼厂、食品饮料厂）为止；原糖和白糖统一按原糖值计
  layers: ["产区", "流通方式", "消费地"],
  consLabel: "食用消费合计",
  tradeMode: "share",
  tradeExportNode: "EXP",
  homeConsumer: { BRP: "BR", INP: "IN", EUP: "EU", CNP: "CN", THP: "TH", USP: "US", PKP: "PK", RUP: "RU", MXP: "MX", AUP: "ROW", GTP: "ROW", OTP: "ROW" },
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "压榨与出口节奏（旺 = 压榨上市、出口高峰）",
  gapColorMax: 0.10,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "年度产量、消费、进出口和库存为美国农业部海外农业局 2026 年 11 月《Sugar: World Markets and Trade》（离心糖，原糖值）；流向分配为模型估算。世界出口（6476 万吨）大于世界进口（5764 万吨），差额留在「其他地区」里。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "糖厂（甘蔗、甜菜压榨）", demand: "精炼厂" },
  capEquivUnit: "万吨糖/年",
  capEquivNote: "糖厂和精炼厂产能按年产糖量计（原糖值）。第一版暂未整理具体项目。"
};
