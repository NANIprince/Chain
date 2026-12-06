// 预警表。列：端(供给/需求), 类型, 级别, 影响节点, 地区, 标题, 开始, 结束, 预计影响, 来源
// 「预计影响」里标「推断」的是根据事实做的判断，不是来源原话。2026-12-05 整理。
BEEF.alerts = [
  ["需求", "政策", "高", "CN,BRP,AUP", "中国", "中国对进口牛肉实施国别配额（保障措施）：2027 年巴西配额 110 万吨", "2026-01-01", null,
   "FAS/Irish Farmers Journal：巴西对华配额比 2021-2025 年平均少约 50 万吨；2026 年配额实际限制了巴西、澳大利亚对华出口。推断：巴西牛肉转向美国、中东、东南亚",
   "https://www.farmersjournal.ie/agribusiness/news/global-beef-exports-to-fall-1-in-2027-as-brazilian-headwinds-mount-936782"],
  ["需求", "政策", "中", "EU,BRP", "欧盟", "欧盟 2026 年 9 月起暂停进口巴西牛肉，预计 2027 年不恢复", "2026-09-01", null,
   "欧盟此前占巴西出口量 10%、出口额 16%", "https://www.farmersjournal.ie/agribusiness/news/global-beef-exports-to-fall-1-in-2027-as-brazilian-headwinds-mount-936782"],
  ["供给", "其他", "高", "USP,MXP", "北美", "美国牛群处于低位、美墨活牛贸易受新世界螺旋蝇限制", "2025-01-01", null,
   "FAS：美国产量 2025 年 1184 万吨 → 2027 年 1124 万吨，进口 2026 年 288 万吨创新高；2027 年碎牛肉和阿根廷临时配额预计不再延长，进口降 3%",
   "https://apps.fas.usda.gov/psdonline/circulars/livestock_poultry.PDF"],
  ["供给", "其他", "中", "CNP", "中国", "中国肉牛产能去化：FAS 预计 2026 年产量 678 万吨（2025 年 801 万吨）", "2026-01-01", null,
   "推断：国内产量下降叠加进口配额，国内牛价回升（农业农村部集贸市场牛肉 11 月第 4 周 79.49 元/公斤、同比 +11.5%）",
   "https://www.cnfin.com/dz-lb/detail/20261203/4503890_1.html"],
];
