// 基本设置。改完保存，刷新浏览器即可生效。（大豆版，与橡胶图谱同一模板）
window.SOY = {
  title: "大豆供需图谱",
  unit: "万吨",
  // 期间：美国农业部的国际市场年度。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2024/25", "2025/26", "2026/27F"],
  defaultPeriod: "2025/26",
  // 年度 → UN Comtrade 日历年：2024/25 年度（巴西 2025 年初收获、美国 2024 年秋收获）的出口主要发生在 2025 年
  tradeYearMap: { "2024/25": "2025", "2025/26": "2026" },
  // 环节（从左到右的列）。nodes.js 里每个节点必须属于其中一个。
  layers: ["产区", "流通方式", "压榨/消费地", "终端用途"],
  // 贸易口径：share = 出口量用平衡表、去向按 Comtrade 比例分配（日历年贸易和市场年度产量口径不同，不直接相减）
  tradeMode: "share",
  tradeExportNode: "EXP",
  // 产区「本国使用」流向哪个消费地节点（贸易口径计算用）
  homeConsumer: { BRP: "BR", USP: "US", ARP: "AR", PYP: "ROW", CNP: "CN", OTP: "ROW" },
  // 推算残差节点：缺口里含世界进出口统计差，不参与顶部「缺口/过剩最大节点」
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "收获与出口节奏（旺 = 收获上市、出口高峰）",
  // 缺口率超过这个值（±）时颜色达到最深
  gapColorMax: 0.10,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "年度产量、出口、进口、压榨、消费和库存为美国农业部 2026 年 11 月 WASDE；流向分配和豆油生物燃料占比为模型估算；企业占比、在建产能为公开报道整理，部分估算。缺口 ≈ 当期库存变化。",
  weeklyIsSample: false,
  // 产能汇总口径：压榨厂按年加工大豆量计（万吨大豆/年）
  // 产能汇总分供应端、需求端显示：下面这些环节的节点算供应端，其余算需求端
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "大豆种植（产区）", demand: "压榨厂（大豆加工能力）" },
  capEquivUnit: "万吨大豆/年",
  capEquivNote: "口径：压榨厂设计年加工大豆量，1 万吨 ≈ 36.74 万蒲式耳。压榨产能增加的是大豆「需求」（加工能力），不是大豆产量；目前只整理了美国项目，南美和中国的项目待补。"
};
