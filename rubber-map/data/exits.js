// 产能退出表：一行 = 一项产能退出（工厂关停、产线停产、胶园砍伐/改种/弃割、拟建项目取消）
// 列：节点id, 项目名称, 企业, 退出产能, 单位, 宣布日期, 退出完成日期, 类型, 来源/备注
// 类型可用：关厂 / 停线 / 砍伐改种 / 弃割 / 拟建取消。
//   「拟建取消」是还没建成就取消的项目，只做标注，不计入净变化（它本来就不在在建表里）。
// 退出完成日期在今天之后 = 退出中；在今天或之前 = 已退出。日期用 YYYY-MM 或 YYYY-MM-DD。
// 来源/备注写法和 capacity.js 一样：没有【估】的数字来自来源原文，【估】后面写明哪些是估算、怎么估的。
// 2026-12-05 整理。
RUBBER.exits = [
  // 节点  项目                             企业          退出产能  单位        宣布        退出完成     类型        来源/备注
  ["TP",  "法国绍莱工厂（轻卡胎）",         "米其林",      262.5,  "万条/年", "2024-11", "2026-01", "关厂",     "米其林公告 2024-11-05：2024 年产量约 262.5 万条（2019 年 437.5 万条），最迟 2026 年初停产，涉及 955 人 https://www.michelin.com/en/publications/group/the-michelin-group-announces-its-intention-to-close-the-cholet-and-vannes-sites-cp【估：完成月份】"],
  ["TP",  "美国阿德莫尔工厂（乘用/轻卡胎）", "米其林",       600,   "万条/年", "2023-10", "2025-12", "关厂",     "Manufacturing Dive 2023-10：2025 年底前停止轮胎生产，炼胶保留，涉及 1400 人 https://www.manufacturingdive.com/news/michelin-to-end-tire-production-at-oklahoma-plant-lay-off-1400/699586/【估：产能按 1400 人 × 约 4500 条/人·年推算】"],
  ["TP",  "德国富尔达工厂（乘用胎）",       "固特异",       300,   "万条/年", "2023-11", "2025-09", "关厂",     "Tyrepress 2023-11：2025 年三季度末停止轮胎生产，涉及约 1050 人 https://tyrepress.com/2023/11/goodyear-to-end-tyre-manufacturing-in-fulda-and-furstenwalde【估：产能按人数推算，2023 年已先减半】"],
  ["TP",  "德国菲尔斯滕瓦尔德工厂（乘用胎）", "固特异",     300,   "万条/年", "2023-11", "2027-12", "关厂",     "同上：轮胎生产到 2027 年底逐步退出，炼胶车间保留，裁员约 750 人【估：产能按裁员人数推算】"],
  ["TP",  "美国托纳旺达工厂（乘用/轻卡胎）", "住友橡胶",    500,   "万条/年", "2024-11", "2024-11", "关厂",     "Manufacturing Dive 2024-11：2024-11-07 停产，1550 人失业 https://manufacturingdive.com/news/sumitomo-rubber-closing-tire-plant-tonawanda-new-york-cutting-1380-layoffs/733123【估：产能按人数推算，老厂人均产量偏低】"],
  ["TT",  "美国拉弗涅工厂（卡客车胎）",     "普利司通",     203,   "万条/年", "2025-01", "2025-06", "关厂",     "普利司通公告 2025-01-23：拉弗涅全钢胎厂关闭，比原定 7 月提前约一个月 https://www.bridgestoneamericas.com/en/newsroom/press-releases/2025/bridgestone-announces-business-footprint-optimization ；Modern Tire Dealer 估日产能 5800 条【估：× 350 天】"],
  ["TT",  "德国卡尔斯鲁厄、洪堡卡车胎生产", "米其林",       100,   "万条/年", "2023-11", "2025-12", "关厂",     "ERJ 2023-11：2025 年底停止工业生产，涉及 1410 人；洪堡翻新业务保留 https://www.european-rubber-journal.com/article/2094599/michelin-to-axe-over-1400-jobs-in-germany【估：产能按人数推算，误差大】"],
  ["GL",  "马来西亚 Bestari Jaya 厂区（40 条线）", "贺特佳",       100, "亿只/年", "2023-05", "2023-12", "关厂",     "ERJ 2023-05：4 座工厂 40 条线全部退役，2023 年底完成 https://www.european-rubber-journal.com/article/2093385/rubber-gloves-maker-hartalega-launches-rationalisation-plan-to-weather-tough-market【估：产能按每条老线约 2.5 亿只/年推算，约 100 亿只】"],
  ["TSR", "印尼标胶厂关停（48 家）",        "印尼加工厂合计", 150,  "万吨/年", "2024-01", "2024-01", "关厂",     "Bisnis.com 2024-01-18 引印尼橡胶协会 Gapkindo：近 6 年 152 家标胶厂中 48 家关闭 https://ekonomi.bisnis.com/read/20240118/257/1733365/lebih-parah-dari-pabrik-ban-hung-a-banyak-pabrik-tutup-imbas-pasokan-karet-minim【估：按装机 560 万吨/152 家≈3.7 万吨/家，小厂先关，取约 150 万吨】"],
  ["MY",  "胶园弃割（约 40 万公顷未割）",   "小农户合计",   4.98,  "万吨/年", "2025-01", "2025-12", "弃割",     "The Edge 2026-08-20 引马来西亚橡胶局：约 100 万公顷胶园中约 40 万公顷未割，2025 年产量下降 49,836 吨（−12.9%）至 33.7 万吨 https://theedgemalaysia.com/node/814575 ；这里把 2025 年减产量当作当年退出产能"],
  ["TP",  "巴西工厂（拟建，已终止）",       "玲珑轮胎",    1470,   "万条/年", "2026-05", "2026-05", "拟建取消", "腾讯新闻 2026-05-28：董事会 2026-05-27 决定终止，与合作方在股比等条款上未谈拢，项目尚未实质投入；仍需股东大会通过 https://news.qq.com/rain/a/20260528A00P6J00"],
  ["TP",  "西班牙工厂（拟建，资金转摩洛哥）", "森麒麟",     1200,   "万条/年", "2025-05", "2025-05", "拟建取消", "Medias24 2025-05-05 / ERJ：西班牙 As Pontes 项目募集资金改投摩洛哥 https://www.european-rubber-journal.com/article/2095418/sentury-shifts-investment-from-spain-to-morocco【估：1200 万条为原规划半钢产能】"],
];
