// 基本设置。改完保存，刷新浏览器即可生效。
window.PORK = {
  title: "猪肉供需图谱（中国）",
  unit: "万吨",
  periods: ["2024", "2025"],
  defaultPeriod: "2025",
  // 链条：养殖主体（龙头企业、中小养殖户）和进口 → 消费大区；到屠宰后的白条和分割肉为止，零售、餐饮算下游。饲料（玉米、豆粕）算上游品种
  layers: ["养殖与进口", "消费大区"],
  consLabel: "猪肉消费合计",
  kpiExclude: ["SM", "OTL", "EXO"],
  calendarTitle: "季节性（旺 = 出栏或消费高峰）",
  gapColorMax: 0.08,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "全国猪肉产量、出栏为国家统计局数据；龙头企业出栏来自年报、月度销售公告和行业排行榜，按全国平均每头胴体重折成万吨；进口为海关数据（不含猪杂碎）；各大区产量、消费和企业布局为估算。只看中国。",
  flowNote: "流向口径：模型估算。企业出栏先按养殖布局比例【估】分到所在大区，中小养殖户 = 各大区产量 − 龙头企业；各大区先满足本区消费，余量按各缺口区的缺口大小调出（北猪南运、西猪东运），合并后得到每家企业的猪肉流到哪些消费大区；进口按口岸分布到消费大区（比例见 scripts/build_balance.py）。",
  weeklyIsSample: false,
  capSupplyLayers: ["养殖与进口"],
  capSideNote: { supply: "养殖", demand: "屠宰和消费" },
  capEquivUnit: "万头/年",
  capEquivNote: "第一版暂未整理产能项目。"
};
