// 基本设置。改完保存，刷新浏览器即可生效。
window.AL = {
  title: "铝供需图谱",
  unit: "万吨",
  // 期间：日历年。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2024", "2025", "2026F"],
  defaultPeriod: "2025",
  // 链条：铝（铝土矿+氧化铝合并，按矿石产地，折原铝当量）→ 电解铝 → 出口 / 本国使用 → 原铝消费地（铝加工厂）
  layers: ["铝", "电解铝", "流通方式", "消费地"],
  consLabel: "原铝消费合计",
  kpiExclude: ["ROW", "OTS", "OTB"],
  calendarTitle: "季节性",
  gapColorMax: 0.06,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "电解铝产量为 USGS 2026 年矿产品摘要（2026F 按 S&P Global 2026 年 10 月报道估算）；原铝消费和销售去向比例为估算；只计原生铝，不含再生铝。",
  flowNote: "流向口径：模型估算。「铝」把铝土矿和氧化铝合并，按矿石产地归属、折成原铝当量（约 5 吨铝土矿、1.93 吨氧化铝出 1 吨原铝），节点名带「·铝」；「电解铝」是各地电解铝厂产量，节点名带「·电解铝」。电解铝按销售去向比例分到消费地，到本国的算本国使用，其余算出口（比例见 scripts/build_balance.py）。",
  weeklyIsSample: false,
  capSupplyLayers: ["电解铝"],
  capSideNote: { supply: "电解铝厂（含复产）", demand: "铝加工" },
  capEquivUnit: "万吨铝/年",
  capEquivNote: "口径：电解铝年产能（万吨原铝）。氧化铝、铝土矿产能未计入，以免重复计算。"
};
