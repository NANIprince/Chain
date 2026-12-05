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
  // 人工指定去向比例的产区：伊朗对华出口在中国海关多记为马来西亚等「转口」来源，Comtrade 里几乎看不到，按公开航运追踪估计约九成去中国【估】
  tradeShareOverride: { IRP: { CN: 0.9, ROW: 0.1 } },
  // 平衡表是液体燃料口径，Comtrade 只有原油（HS 2709）：原油部分按贸易比例分配，成品油、NGL 等其余出口按模型比例分配
  // 默认用模型流向：韩国、印度、中国、新加坡等炼油中心进口的原油多于本地消费（加工成成品油再出口），
  // 贸易口径下这些地方会显示「过剩」、欧洲显示「短缺」，那是成品油转口，不是真实缺口。点「贸易数据」可切换查看
  flowModeDefault: "model",
  tradeSharePartial: true,
  tradeSharePartialNote: "Comtrade 只有原油：各产区出口中原油部分按贸易比例分配去向，成品油、NGL 等其余部分按模型比例分配；伊朗按人工比例（约九成去中国）。注意：中国、印度、韩国等炼油中心进口原油多于本地消费（加工后出口成品油），所以这里显示的「过剩」和欧洲的「短缺」主要是成品油转口，不是真实缺口",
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
