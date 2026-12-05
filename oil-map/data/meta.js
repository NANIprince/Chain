// 基本设置。改完保存，刷新浏览器即可生效。（原油版，与橡胶、大豆、铜图谱同一模板）
window.OIL = {
  title: "原油供需图谱",
  unit: "万桶/日",
  // 期间：日历年。flows.js 和 metrics.js 里每行的数字按这里的顺序排列。
  periods: ["2025", "2026E", "2027F"],
  defaultPeriod: "2026E",
  // 环节（从左到右的列）。nodes.js 里每个节点必须属于其中一个。
  layers: ["产区", "流通方式", "炼厂加工地"],
  // 贸易口径：share = 出口量用平衡表、去向按 Comtrade 出口国报告的比例分配；出口国未报告的（俄罗斯、伊朗等）改用进口国报告
  tradeMode: "share",
  tradeExportNode: "EXP",
  // 人工指定去向比例的产区：伊朗对华出口在中国海关多记为马来西亚等「转口」来源，Comtrade 里几乎看不到，按公开航运追踪估计约九成去中国【估】
  tradeShareOverride: { IRP: { CN: 0.9, ROW: 0.1 } },
  // 只算原油：平衡表和 Comtrade（HS 2709）同为原油口径，可以直接按贸易比例分配。
  // 中国的原油进口里含战略和商业储备（2025 年约 100 万桶/日），贸易口径下中国会显示「过剩」，那是累库，不是缺口
  flowModeDefault: "trade",
  // 其他产区是汇总节点，出口国报告不全：改用进口国报告的量（含马来西亚等转口）；伊朗的对华出口在中国海关里记为马来西亚等，先从其他产区扣掉
  tradeShareFromImports: ["OTP"],
  tradeOverrideRelabel: { IRP: "OTP" },
  // 产区「本国使用」流向哪个炼厂加工地节点（贸易口径计算用）
  homeConsumer: { USP: "US", SAP: "ME", RUP: "ROW", CAP: "ROW", CNP: "CN", IRP: "ME", BRP: "ROW", IQP: "ME", AEP: "ME", KWP: "ME", KZP: "ROW", NOP: "EUR", QAP: "ME", GYP: "ROW", OTP: "ROW" },
  // 推算残差节点：不参与顶部「缺口/过剩最大节点」
  kpiExclude: ["ROW", "OTP"],
  consLabel: "炼厂加工合计",
  calendarTitle: "季节性",
  gapColorMax: 0.08,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "只算原油（原油 + 凝析油，不含 NGL、生物燃料），链条到炼厂为止：成品油来自炼厂，属于其他品种，不在这里重复计算。各地「需求」= 炼厂原油加工量，节点缺口或过剩 ≈ 当地原油库存变化（含战略储备）。产量按 EIA《短期能源展望》2026 年 10-11 月版折算原油（2025 实际、2026 估计、2027 预测）；2026 年 2 月 28 日美伊冲突后霍尔木兹海峡受阻，海湾四国 2026、2027 年为倒推估算；本国使用、炼厂加工量为估算。",
  weeklyIsSample: false,
  // 价格单位（行情页和首页卡片）
  priceUnit: "美元/桶",
  // 产能汇总分供应端、需求端显示：下面这些环节的节点算供应端，其余算需求端
  capSupplyLayers: ["产区", "流通方式"],
  capSideNote: { supply: "油田（上游开发项目、停产减产）", demand: "炼厂（常减压蒸馏能力）" },
  capEquivUnit: "万桶/日",
  capEquivNote: "口径：供应端为油田设计产能（万桶/日），停产按当前仍停的量计；需求端为炼厂常减压蒸馏能力（万桶/日），也就是原油的加工需求。"
};
