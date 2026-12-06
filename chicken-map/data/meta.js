// 基本设置。改完保存，刷新浏览器即可生效。
window.CHICKEN = {
  title: "鸡肉供需图谱（中国）",
  unit: "万吨",
  periods: ["2024", "2025"],
  defaultPeriod: "2025",
  // 链条：肉鸡养殖主体（白羽、黄羽龙头和中小养殖户）和进口 → 消费大区；到屠宰后的白条鸡和分割品为止。饲料（玉米、豆粕）算上游品种
  layers: ["养殖与进口", "消费大区"],
  consLabel: "鸡肉消费合计",
  kpiExclude: ["SM", "EXO"],
  calendarTitle: "季节性（旺 = 出栏或消费高峰）",
  gapColorMax: 0.10,
  companyMinShare: 10,
  demandAlertMinLevel: "中",
  note: "禽肉产量为国家统计局数据，鸡肉按约六成估算；进出口为海关数据；温氏出栏来自公告，其余企业出栏、各大区产量和消费、企业布局为估算。只看中国。",
  flowNote: "流向口径：模型估算。企业出栏先按养殖布局比例【估】分到所在大区，其他养殖户 = 各大区产量 − 龙头企业；出口从山东等地走；各大区先满足本区消费，余量按各缺口区的缺口大小调出（东北、山东调往华南、西南），合并后得到每家企业的鸡肉流到哪些消费大区；进口按口岸分布到消费大区（比例见 scripts/build_balance.py）。",
  weeklyIsSample: false,
  capSupplyLayers: ["养殖与进口"],
  capSideNote: { supply: "养殖", demand: "屠宰和消费" },
  capEquivUnit: "亿只/年",
  capEquivNote: "第一版暂未整理产能项目。"
};
