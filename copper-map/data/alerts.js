// 预警表。一行 = 一条预警，分「供给」「需求」两端并列显示。
// 列：端(供给/需求), 类型(天气/航运/需求/政策/其他), 级别(高/中/低), 影响节点(id，多个用逗号分隔),
//     地区/航线/范围, 标题, 开始日期, 结束日期(未知填 null), 预计影响, 来源(可填网址)
// 预警只做标注，不会自动改动供需数字。「预计影响」里标「推断」的是根据事实做的判断，不是来源原话。2026-12-05 整理。
CU.alerts = [
  // —— 供给端 ——
  ["供给", "其他", "高", "CL", "智利", "智利矿山事故、风暴、罢工频发：Escondida 致命事故停产、El Teniente 雪崩、Centinela 罢工", "2026-07-01", null,
   "2026 年 1-7 月全球矿产量同比 −1%，智利 −7%；Antofagasta、Lundin 下调 Los Pelambres、Caserones 指引",
   "https://fastmarkets.com/insights/base-metals-head-to-lme-week-2026-with-record-low-tcs-war-hit-supply-chains"],
  ["供给", "其他", "高", "IDP,CD", "印尼、刚果（金）", "格拉斯伯格、卡莫阿-卡库拉仍未恢复满产", "2025-09-08", null,
   "格拉斯伯格 2025-09 泥石流、卡莫阿-卡库拉 2025-05 矿井进水；ICSG 预计印尼、刚果（金）2027 年才明显恢复",
   "https://www.canadianminingjournal.com/news/global-copper-surplus-to-more-than-triple-by-2027-icsg/"],
  ["供给", "航运", "中", "CN", "霍尔木兹海峡", "霍尔木兹海峡关闭推高硫酸价格，冶炼厂副产品收入变化", "2026-06-01", null,
   "硫酸涨价一度让冶炼厂能承受更深的负加工费；推断：海峡恢复后硫酸回落，冶炼利润和开工率承压",
   "https://fastmarkets.com/insights/base-metals-head-to-lme-week-2026-with-record-low-tcs-war-hit-supply-chains"],
  ["供给", "其他", "中", "CN,JP", "全球冶炼", "铜精矿现货加工费跌到 −272 美元/吨，长单基准为 0", "2026-01-01", "2026-12-31",
   "2026 年长单 TC/RC 为 0 美元/吨、0 美分/磅；Fastmarkets 现货指数 10-09 为 −272.2 美元/吨。中国冶炼厂联合采购小组 9 月提议减产但无具体方案；三菱综合材料小名浜 2027-03 前停止加工精矿。2027 年长单谈判进行中",
   "https://fastmarkets.com/insights/base-metals-head-to-lme-week-2026-with-record-low-tcs-war-hit-supply-chains"],

  // —— 需求端与政策 ——
  ["需求", "政策", "高", "US", "美国", "美国或对精炼铜加征 232 关税，COMEX 对 LME 升水，金属持续流入美国", "2025-07-09", null,
   "精炼阴极铜目前仍豁免，但关税预期让 COMEX 长期升水；CME 铜库存 2026 年以来 +62% 创纪录，LME 库存被抽走、近月深度逆价差。推断：关税落地或取消都会让 COMEX−LME 价差剧烈变化",
   "https://www.miningweekly.com/article/global-copper-market-awaits-us-tariff-decision-bmi-reports-2026-11-06"],
  ["需求", "其他", "中", "CN,US,EU", "全球", "ICSG：精炼铜 2026 年过剩约 10 万吨，2027 年扩大到约 37 万吨", "2026-10-14", "2027-12-31",
   "2026 年精炼产量 +0.4%、消费 +1.5%；2027 年产量 +3.4%、消费 +2.5%。中国表观消费 2026 年 +2.5%，约占全球 59%",
   "https://www.canadianminingjournal.com/news/global-copper-surplus-to-more-than-triple-by-2027-icsg/"],
];
