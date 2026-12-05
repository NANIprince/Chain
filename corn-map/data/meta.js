// 基本设置。改完保存，刷新浏览器即可生效。
window.CORN = {
  title: "玉米供需图谱",
  unit: "万吨",
  // 期间：美国农业部的国际市场年度（贸易年度为 10 月至次年 9 月）。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2024/25", "2025/26", "2026/27F"],
  defaultPeriod: "2025/26",
  // 年度 → UN Comtrade 日历年：2024/25 年度（美国 2024 年秋收、巴西 2025 年二茬）的出口主要发生在 2025 年
  tradeYearMap: { "2024/25": "2025", "2025/26": "2026" },
  // 链条到饲料厂、乙醇厂、淀粉厂为止；DDGS、乙醇、淀粉糖、玉米油是下游产品，不再往下画
  layers: ["产区", "流通方式", "消费地", "终端用途"],
  tradeMode: "share",
  tradeExportNode: "EXP",
  homeConsumer: { USP: "US", BRP: "BR", ARP: "AR", CNP: "CN", UAP: "ROW", OTP: "ROW" },
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "收获与出口节奏（旺 = 收获上市、出口高峰）",
  gapColorMax: 0.10,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "年度产量、出口、进口、饲用、消费和库存为美国农业部 2026 年 11 月 WASDE；流向分配和非饲用部分的用途拆分（燃料乙醇、淀粉等工业、食用）为模型估算。缺口 ≈ 当期库存变化。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "玉米种植（产区）", demand: "燃料乙醇厂、淀粉厂（玉米加工能力）" },
  capEquivUnit: "万吨玉米/年",
  capEquiv: {
    BR: { unit: "亿升/年", k: 21.5, note: "每亿升玉米乙醇约用 21.5 万吨玉米（约 2.1 升/公斤，含 DDGS 副产）" },
    US: { unit: "亿升/年", k: 26.6, note: "美国干法乙醇厂每蒲式耳约产 2.9 加仑，每亿升约用 26.6 万吨玉米" }
  },
  capEquivNote: "折算口径：乙醇厂按产能折成年耗玉米量（巴西玉米乙醇约 2.1 升/公斤，美国干法约 2.9 加仑/蒲式耳）【估】。乙醇厂、淀粉厂的新增代表玉米「需求」，种植面积代表「供应」。"
};
