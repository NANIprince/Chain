// 重要新闻事件：会在「行情与新闻」图上按日期标记，点击可看摘要和原文。
// 每行：日期, 类别(政策/宏观/供应/需求/市场), 标题, 摘要, 原文链接(可留空), 关联节点id(可留空，多个用逗号)
OIL.news = [
  ["2026-02-28", "宏观", "美国、以色列袭击伊朗，伊朗宣布禁止船只通行霍尔木兹海峡",
   "冲突爆发后海峡实际关闭到 6 月，布伦特从 2 月下旬约 71 美元涨到 4 月底约 126 美元。", "https://www.bloominglobal.com/media/detail/china-crude-oil-imports-2026-why-did-volumes-fall-151-20261124", "SAP,IQP,KWP,IRP,CN"],
  ["2026-05-01", "政策", "阿联酋正式退出 OPEC",
   "阿联酋 2026 年 5 月 1 日起退出 OPEC，EIA 预计其产量 2027 年升至 520 万桶/日。", "https://energynewsbeat.co/crude-oil-news/the-americas-are-the-new-oil-growth-engine-1-66-million-barrels-a-day-in-2026-as-opec-output-falls-5-4-million/", "AEP"],
  ["2026-11-04", "市场", "布伦特跌破 100 美元/桶",
   "EIA：10 月布伦特现货均价 124 美元（现货在危机中比期货高出很多），11 月 4 日跌破 100 美元；EIA 预计四季度起全球重新累库。", "https://petroeyes.com/deep-dives/eia-november-2026-short-term-energy-outlook/", ""],
  ["2026-11-16", "供应", "圭亚那 Uaru 项目投产",
   "埃克森美孚宣布 Uaru（Errea Wittu FPSO）投产，2027 年一季度达到 25 万桶/日，Stabroek 产能升至 110 万桶/日。", "https://www.rigzone.com/news/guyana_to_reach_11_mmbpd_of_oil_production_as_uaru_starts_up-17-nov-2026-185098-article/", "GYP"],
];

// 不想显示的自动汇总新闻：把标题原样复制到这里（一行一个，用英文引号）
OIL.newsHide = [
];
