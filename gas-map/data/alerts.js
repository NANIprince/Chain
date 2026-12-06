// 预警表。列：端(供给/需求), 类型, 级别, 影响节点, 地区, 标题, 开始, 结束, 预计影响, 来源
// 「预计影响」里标「推断」的是根据事实做的判断，不是来源原话。2026-12-06 整理。
GAS.alerts = [
  ["供给", "航运", "高", "QAP,AEP,LNG", "中东", "霍尔木兹海峡航运中断：卡塔尔、阿联酋 3-10 月 LNG 装船减少 60 bcm 以上", "2026-03-01", null,
   "国际能源署：2026 年全球 LNG 供应减少约 20 bcm（−3%），为有记录以来最大降幅；北美、非洲增产抵消约三分之二；2026-2030 年累计损失约 150 bcm",
   "https://www.spglobal.com/energy/en/news-research/latest-news/energy-transition/110326-low-eu-gas-stocks-leave-reduced-buffer-against-supply-shocks-iea"],
  ["供给", "其他", "高", "EU,UK", "欧洲", "欧盟储气库进入 2026-27 年采暖季时为 2013 年以来最低", "2026-10-01", "2027-03-31",
   "国际能源署情景：寒冬 + 海峡持续中断，2027 年 3 月底储气库可能低于 10%；TTF 10 月底升到 104.9 欧元/兆瓦时，为 2022 年 12 月以来最高。推断：2027 年夏季补库需求大，紧张可能延续到 2027 年",
   "https://www.iea.org/news/low-storage-buffers-in-europe-could-prolong-global-gas-market-tightness-well-into-2027"],
  ["需求", "其他", "中", "CN,IN,JP,KR,ROW", "亚洲", "亚洲现货 LNG 3-10 月均价 21.5 美元/百万英热、同比 +80%，电力部门转用煤", "2026-03-01", null,
   "国际能源署：2026 年全球天然气需求减少约 65 bcm（−1.5%），亚太 −1.5%、欧洲 −3%、中东 −10%；12 月 JKM 一度超过 34 美元",
   "https://www.spglobal.com/energy/en/news-research/latest-news/energy-transition/110326-low-eu-gas-stocks-leave-reduced-buffer-against-supply-shocks-iea"],
  ["供给", "其他", "中", "USP,CAP", "北美", "北美 LNG 新项目：CP2 二期（40 bcm/年）、LNG Canada 二期（19 bcm/年）作出最终投资决定", "2026-01-01", null,
   "推断：2027-2030 年北美 LNG 出口继续大幅增加，TTF − Henry Hub 价差高时美国装置满负荷",
   "https://www.spglobal.com/energy/en/news-research/latest-news/energy-transition/110326-low-eu-gas-stocks-leave-reduced-buffer-against-supply-shocks-iea"],
];
