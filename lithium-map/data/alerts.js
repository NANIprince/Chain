// 预警表。列：端(供给/需求), 类型, 级别, 影响节点, 地区, 标题, 开始, 结束, 预计影响, 来源
// 「预计影响」里标「推断」的是根据事实做的判断，不是来源原话。2026-12-05 整理。
LI.alerts = [
  ["需求", "其他", "高", "CN", "中国", "储能电池需求爆发：1-9 月中国储能电池出货 790 GWh、同比 +84%（GGII）", "2026-01-01", null,
   "S&P Global：2026 年紧平衡或短缺，2027 年全球供应约 250 万吨 LCE（+26.8%）后转为过剩；2027 年储能需求增速预计放缓到 10%-20%",
   "https://www.spglobal.com/energy/en/news-research/latest-news/metals/102926-china-lithium-market-braces-for-2027-surplus-as-demand-growth-slows"],
  ["供给", "政策", "高", "CNP", "江西宜春", "宁德时代枧下窝锂云母矿停产，环评 2026-10 进入最后公示", "2025-08-10", null,
   "市场预期年底前复产。推断：复产会增加国内锂云母供应，压制碳酸锂价格",
   "https://www.spglobal.com/energy/en/news-research/latest-news/metals/102926-china-lithium-market-braces-for-2027-surplus-as-demand-growth-slows"],
  ["供给", "政策", "中", "ZWP", "津巴布韦", "津巴布韦 2027 年起禁止出口锂精矿，要求本地加工", "2027-01-01", null,
   "推断：中资企业加快建设硫酸锂厂，过渡期内精矿出口可能受影响", null],
  ["供给", "其他", "中", "AUP", "全球", "锂价反弹：锂辉石从 2025 年 7 月约 720 美元/吨涨到 2026 年 9 月初 2200 美元/吨以上（中国到岸）", "2026-09-01", null,
   "REQ：氢氧化锂约翻倍到 19000 美元/吨；预计锂辉石 2026 年均价约 2410 美元/吨、2031 年回落到约 1500 美元/吨。推断：高价促使停产的澳洲矿山复产",
   "https://www.industry.gov.au/publications/resources-and-energy-quarterly-september-2026"],
];
