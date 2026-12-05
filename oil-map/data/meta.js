// 基本设置。改完保存，刷新浏览器即可生效。（原油版，与橡胶、大豆、铜图谱同一模板）
window.OIL = {
  title: "原油供需图谱",
  unit: "万桶/日",
  // 期间：日历年。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2025", "2026E", "2027F"],
  defaultPeriod: "2026E",
  // 环节（从左到右的列）。nodes.js 里每个节点必须属于其中一个。
  layers: ["产区", "流通方式", "消费地", "终端用途"],
  // 贸易口径：share = 出口量用平衡表、去向按 Comtrade 出口国报告的比例分配；出口国未报告的（俄罗斯、伊朗等）改用进口国报告
  tradeMode: "share",
  tradeExportNode: "EXP",
  // 产区「本国使用」流向哪个消费地节点（贸易口径计算用）
  homeConsumer: { USP: "US", SAP: "ME", RUP: "ROW", CAP: "ROW", CNP: "CN", IRP: "ME", BRP: "ROW", IQP: "ME", AEP: "ME", KWP: "ME", KZP: "ROW", NOP: "EUR", QAP: "ME", GYP: "ROW", OTP: "ROW" },
  // 推算残差节点：不参与顶部「缺口/过剩最大节点」
  kpiExclude: ["ROW", "OTP"],
  calendarTitle: "季节性",
  gapColorMax: 0.08,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "口径为液体燃料（原油 + 凝析油 + NGL + 生物燃料），产量和消费来自 EIA《短期能源展望》2026 年 10 月版（2025 实际、2026 估计、2027 预测）；2026 年 2 月 28 日美伊冲突后霍尔木兹海峡受阻，海湾四国 2026、2027 年产量为倒推估算；本国使用、终端结构和流向为模型估算。",
  weeklyIsSample: false,
  // 价格单位（行情页和首页卡片）
  priceUnit: "美元/桶",
  // 产能汇总分供应端、需求端显示：下面这些环节的节点算供应端，其余算需求端
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "油田（上游开发项目、停产减产）", demand: "炼厂（常减压蒸馏能力）" },
  capEquivUnit: "万桶/日",
  capEquivNote: "口径：供应端为油田设计产能（万桶/日），停产按当前仍停的量计；需求端为炼厂常减压蒸馏能力（万桶/日）。炼厂能力代表原油的加工「需求」，不等于成品油消费。"
};
