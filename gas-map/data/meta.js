// 基本设置。改完保存，刷新浏览器即可生效。
window.GAS = {
  title: "天然气供需图谱",
  unit: "十亿立方米",
  periods: ["2025", "2026F", "2027F"],
  defaultPeriod: "2026F",
  // 链条：产区 → 管道出口 / LNG 出口 / 本国使用 → 消费地（到城市燃气、电厂、工业用户之前）
  layers: ["产区", "流通方式", "消费地"],
  consLabel: "天然气消费合计",
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "季节性（旺 = 消费或出口高峰）",
  gapColorMax: 0.08,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "2025 年主要国家为能源研究院《世界能源统计年鉴 2026》，其余国家和 2026-2027 年为按国际能源署 2026 年第四季度天然气市场报告估算（2026 年霍尔木兹海峡 LNG 航运中断）；单位十亿立方米（bcm）。",
  flowNote: "流向口径：模型估算。产区分成管道出口、LNG 出口和本国使用；管道和 LNG 按各消费地的进口量分配，不足部分记入其他地区（比例见 scripts/build_balance.py）。消费地缺口约等于储气库变化和统计差。",
  weeklyIsSample: false,
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "气田和液化", demand: "接收站和消费" },
  capEquivUnit: "十亿立方米/年",
  capEquivNote: "LNG 液化产能（1 百万吨/年 ≈ 1.36 十亿立方米/年）。"
};
