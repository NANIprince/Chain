// 基本设置。改完保存，刷新浏览器即可生效。
window.BEEF = {
  title: "牛肉供需图谱",
  unit: "万吨",
  periods: ["2025", "2026F", "2027F"],
  defaultPeriod: "2025",
  tradeYearMap: { "2025": "2025" },
  // 链条到屠宰加工厂（胴体重）为止；零售、餐饮算下游。活牛饲料（玉米、豆粕）算上游品种
  layers: ["产区", "流通方式", "消费地"],
  consLabel: "牛肉消费合计",
  tradeMode: "share",
  tradeExportNode: "EXP",
  homeConsumer: { BRP: "BR", USP: "US", CNP: "CN", EUP: "EU", INP: "IN", ARP: "AR", MXP: "MX", CAP: "CA", AUP: "ROW", NZP: "ROW", UYP: "ROW", PYP: "ROW", OTP: "ROW" },
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "季节性（旺 = 出栏或需求高峰）",
  gapColorMax: 0.06,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "产量、进出口、消费为美国农业部海外农业局 2026 年 10 月《Livestock and Poultry: World Markets and Trade》（胴体重，2026、2027 为预测）；流向为模型估算。世界出口（1391 万吨）大于世界进口（1195 万吨），差额留在「其他地区」里。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "养殖和屠宰", demand: "加工和消费" },
  capEquivUnit: "万吨/年",
  capEquivNote: "第一版暂未整理产能项目。"
};
