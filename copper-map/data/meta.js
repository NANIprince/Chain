// 基本设置。改完保存，刷新浏览器即可生效。（铜版，与橡胶、大豆图谱同一模板）
window.CU = {
  title: "铜供需图谱",
  unit: "万吨",
  // 期间：日历年。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2024", "2025", "2026F"],
  defaultPeriod: "2025",
  // 环节（从左到右的列）。nodes.js 里每个节点必须属于其中一个。
  layers: ["矿山与再生", "流通方式", "精炼消费地", "终端用途"],
  // 贸易口径：share = 出口量用平衡表、去向按 Comtrade 出口国报告的比例分配（精矿、粗铜、精炼铜按含铜量折算）
  tradeMode: "share",
  tradeExportNode: "EXP",
  // 矿山「本国使用」流向哪个消费地节点（贸易口径计算用）
  homeConsumer: { CL: "ROW", PE: "ROW", CD: "ROW", CNP: "CN", USP: "US", RUP: "ROW", IDP: "ROW", ZMP: "ROW", AUP: "ROW", OTP: "ROW", SCR: "ROW" },
  // 推算残差节点：不参与顶部「缺口/过剩最大节点」
  kpiExclude: ["ROW", "OTP", "SCR"],
  calendarTitle: "季节性",
  gapColorMax: 0.06,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "矿产量为 USGS 2026 年矿产品摘要（2026F 为估算）；精炼产量和消费按 ICSG 2026 年 10 月预测增速推算，中国约占消费 58%；欧盟、日本、韩国、印度消费和再生铜、终端结构比例为估算；流向为模型估算。单位为铜金属量。",
  weeklyIsSample: false,
  // 产能汇总口径：矿山按年产铜金属量计（万吨铜/年）
  // 产能汇总分供应端、需求端显示：下面这些环节的节点算供应端，其余算需求端
  capSupplyLayers: ["矿山与再生", "流通方式"],
  capSideNote: { supply: "铜矿山（含再生铜）", demand: "冶炼和下游加工（消费地、终端）" },
  capEquivUnit: "万吨铜/年",
  capEquivNote: "口径：矿山年产铜金属量（精矿含铜或阴极铜）。退出包括关停和事故减产（按年化减产量计）；冶炼厂产能未计入，以免和矿山重复计算。"
};
