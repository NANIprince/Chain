// 基本设置。改完保存，刷新浏览器即可生效。
window.CKC = {
  title: "焦煤供需图谱",
  unit: "万吨",
  periods: ["2024", "2025", "2026F"],
  defaultPeriod: "2025",
  // 链条到焦化厂为止；焦炭、钢铁算下游
  layers: ["产区", "流通方式", "焦化厂"],
  consLabel: "炼焦煤消费合计",
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "季节性（旺 = 生产或需求高峰）",
  gapColorMax: 0.06,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "进出口为澳大利亚《Resources and Energy Quarterly》2026 年 9 月（冶金煤，含喷吹煤）；世界消费为国际能源署《Coal Mid-Year Update 2026》（2025 年 11.74 亿吨）；各国产量、消费和流向为估算，中国按炼焦精煤口径。",
  flowNote: "流向口径：模型估算。出口按 REQ 各国出口量，进口按 REQ 各地进口量，剩余记入其他地区。HS 2701 不区分动力煤和炼焦煤，所以焦煤图谱没有接 UN Comtrade。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "煤矿", demand: "焦化厂" },
  capEquivUnit: "万吨/年",
  capEquivNote: "口径：炼焦煤矿年产能。"
};
