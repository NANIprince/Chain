// 基本设置。改完保存，刷新浏览器即可生效。
window.COAL = {
  title: "动力煤供需图谱",
  unit: "万吨",
  periods: ["2024", "2025", "2026F"],
  defaultPeriod: "2025",
  tradeYearMap: { "2024": "2024", "2025": "2025" },
  // 链条到电厂和工业锅炉为止；电力算下游
  layers: ["产区", "流通方式", "消费地"],
  consLabel: "动力煤消费合计",
  tradeMode: "share",
  tradeExportNode: "EXP",
  homeConsumer: { CNP: "CN", INP: "IN", USP: "US", IDP: "SEA", RUP: "ROW", AUP: "ROW", ZAP: "ROW", COP: "ROW", OTP: "ROW" },
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "季节性（旺 = 用煤或发运高峰）",
  gapColorMax: 0.06,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  otpTradeNote: "转口、炼焦煤混入（HS 2701 不区分动力煤和炼焦煤）和重复统计",
  note: "进出口为澳大利亚《Resources and Energy Quarterly》2026 年 9 月；产量和消费按国际能源署《Coal Mid-Year Update 2026》煤炭总量减估算的炼焦煤；流向为模型估算。实物吨，未折标准煤。全球产量比消费多约 2-3 亿吨，是库存变化和统计差（主要在中国）。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "煤矿", demand: "电厂" },
  capEquivUnit: "万吨/年",
  capEquivNote: "口径：煤矿年产能。"
};
