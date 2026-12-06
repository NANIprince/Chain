// 基本设置。改完保存，刷新浏览器即可生效。
window.AL = {
  title: "铝供需图谱",
  unit: "万吨",
  // 期间：日历年。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2024", "2025", "2026F"],
  defaultPeriod: "2025",
  // 链条：铝土矿 → 氧化铝厂 → 电解铝厂 → 原铝消费地（铝加工厂）为止，全部折成原铝当量
  layers: ["铝土矿", "氧化铝厂", "电解铝厂", "消费地"],
  consLabel: "原铝消费合计",
  kpiExclude: ["ROW", "OTB", "OTA", "OTS"],
  calendarTitle: "季节性",
  gapColorMax: 0.06,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "电解铝、氧化铝、铝土矿产量为 USGS 2026 年矿产品摘要（2026F 按 S&P Global 2026 年 10 月报道估算）；原铝消费和原料来源比例为估算；全链折成原铝当量（1 吨铝 ≈ 1.93 吨氧化铝 ≈ 5 吨铝土矿），只计原生铝，不含再生铝。",
  flowNote: "流向口径：模型估算。各地电解铝产量按原料来源比例向上游分摊到氧化铝厂和铝土矿，按销售去向比例分到消费地（比例见 scripts/build_balance.py）。铝土矿、氧化铝和原铝分属三个税号，第一版没有接 UN Comtrade。",
  weeklyIsSample: false,
  capSupplyLayers: ["铝土矿", "氧化铝厂", "电解铝厂"],
  capSideNote: { supply: "电解铝厂（含复产）", demand: "铝加工" },
  capEquivUnit: "万吨铝/年",
  capEquivNote: "口径：电解铝年产能（万吨原铝）。氧化铝、铝土矿产能未计入，以免重复计算。"
};
