// 基本设置。改完保存，刷新浏览器即可生效。
window.LI = {
  title: "锂供需图谱",
  unit: "万吨 LCE",
  periods: ["2024", "2025", "2026F"],
  defaultPeriod: "2025",
  // 链条：资源产区 → 出口 / 本国使用 → 锂盐消费地（正极材料、电池厂）为止；全部折成碳酸锂当量（LCE）
  layers: ["产区", "流通方式", "消费地"],
  consLabel: "锂消费合计",
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "季节性",
  gapColorMax: 0.08,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "矿产量和 2024-2025 年消费为 USGS 2026 年矿产品摘要；2026F 按 S&P Global 2026 年 10 月报道估算；冶炼去向和消费地结构为估算。LCE = 碳酸锂当量（1 吨锂 = 5.323 吨碳酸锂）。",
  flowNote: "流向口径：模型估算。各国资源产量先按加工地比例分到锂盐厂，再按客户结构比例分到消费地，合并后到本国消费地的算本国使用，其余算出口（比例见 scripts/build_balance.py）。锂精矿、碳酸锂、氢氧化锂分属多个税号，第一版没有接 UN Comtrade。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区"],
  capSideNote: { supply: "矿山和盐湖", demand: "锂盐厂和下游" },
  capEquivUnit: "万吨 LCE/年",
  capEquivNote: "口径：资源端年产能（万吨碳酸锂当量）。",
  exitTypes: ["关厂", "停线", "拟建取消", "停产"]
};
