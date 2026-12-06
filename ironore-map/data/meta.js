// 基本设置。改完保存，刷新浏览器即可生效。
window.FE = {
  title: "铁矿石供需图谱",
  unit: "万吨",
  periods: ["2025", "2026F", "2027F"],
  defaultPeriod: "2025",
  tradeYearMap: { "2025": "2025" },
  // 链条到钢厂（高炉、直接还原铁厂）为止；钢材、焦炭算其他品种
  layers: ["产区", "流通方式", "钢厂"],
  consLabel: "铁矿石消费合计",
  tradeMode: "share",
  tradeExportNode: "EXP",
  homeConsumer: { AUP: "ROW", BRP: "ROW", CNP: "CN", INP: "IN", CAP: "ROW", ZAP: "ROW", AFP: "ROW", OTP: "ROW" },
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "季节性（旺 = 发运或需求高峰）",
  gapColorMax: 0.06,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "产量为 USGS 2026 年矿产品摘要（可用矿，2025 估计值）；进出口为澳大利亚《Resources and Energy Quarterly》2026 年 9 月（干吨，2026、2027 为预测）；消费和流向为模型估算。2026-2027 年产量高于消费，主要来自几内亚西芒杜投产，对应港口库存累积和价格下行压力。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "矿山", demand: "钢厂" },
  capEquivUnit: "万吨矿/年",
  capEquivNote: "口径：矿山年产能（万吨铁矿石）。"
};
