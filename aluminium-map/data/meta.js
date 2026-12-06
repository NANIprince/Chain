// 基本设置。改完保存，刷新浏览器即可生效。
window.AL = {
  title: "铝供需图谱",
  unit: "万吨",
  // 期间：日历年。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2024", "2025", "2026F"],
  defaultPeriod: "2025",
  // 链条：电解铝产区 → 出口 / 本国使用 → 原铝消费地（铝加工厂）为止；铝土矿、氧化铝作为上游原料写在预警里
  layers: ["电解铝产区", "流通方式", "消费地"],
  consLabel: "原铝消费合计",
  kpiExclude: ["ROW", "OTS"],
  calendarTitle: "季节性",
  gapColorMax: 0.06,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "电解铝产量为 USGS 2026 年矿产品摘要（2026F 按 S&P Global 2026 年 10 月报道估算）；原铝消费和销售去向比例为估算；只计原生铝，不含再生铝。",
  flowNote: "流向口径：模型估算。各地电解铝产量按销售去向比例分到消费地，到本国消费地的算本国使用，其余算出口（比例见 scripts/build_balance.py）。原铝没有接 UN Comtrade。",
  weeklyIsSample: false,
  capSupplyLayers: ["电解铝产区"],
  capSideNote: { supply: "电解铝厂（含复产）", demand: "铝加工" },
  capEquivUnit: "万吨铝/年",
  capEquivNote: "口径：电解铝年产能（万吨原铝）。氧化铝、铝土矿产能未计入，以免重复计算。"
};
