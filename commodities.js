// 首页的品种列表。加一个新品种：照现有格式加一行，指向它的文件夹和价格文件即可，首页会自动多一张卡片。
// 字段：
//   id      英文短码
//   name    中文名称（卡片标题）
//   en      英文名（小字）
//   path    图谱文件夹（点击卡片进入）
//   ns      该图谱数据文件用的全局变量名（橡胶 RUBBER、大豆 SOY、铜 CU、原油 OIL）
//   prices  价格数据文件（由各自的 scripts/update_prices.py 生成）
//   news    新闻文件（卡片上显示最新一条，可省略）
//   chain   一句话产业链说明
//   accent  卡片顶部色条颜色
//   unit    价格单位（可省略，默认 美元/吨）
window.CHAIN_COMMODITIES = [
  { id: "rubber", name: "天然橡胶", en: "Natural rubber", path: "rubber-map/", ns: "RUBBER", prices: "rubber-map/data/prices.js", news: ["rubber-map/data/news.js", "rubber-map/data/news_auto.js"],
    chain: "东南亚、科特迪瓦产区 → 标胶/烟片/乳胶/混合胶 → 中国等消费地 → 轮胎、手套", accent: "#1f2421" },
  { id: "soy", name: "大豆", en: "Soybeans", path: "soy-map/", ns: "SOY", prices: "soy-map/data/prices.js", news: ["soy-map/data/news.js", "soy-map/data/news_auto.js"],
    chain: "巴西、美国、阿根廷产区 → 出口原豆/本国使用 → 中国等压榨地 → 豆粕饲料、豆油、生物燃料", accent: "#5f8a2e" },
  { id: "copper", name: "铜", en: "Copper", path: "copper-map/", ns: "CU", prices: "copper-map/data/prices.js", news: ["copper-map/data/news.js", "copper-map/data/news_auto.js"],
    chain: "智利、秘鲁、刚果（金）矿山 + 再生铜 → 精矿/阴极铜出口 → 中国等精炼消费地 → 电网、建筑、家电、交通", accent: "#b06a3b" },
  { id: "oil", name: "原油", en: "Crude oil", unit: "美元/桶", path: "oil-map/", ns: "OIL", prices: "oil-map/data/prices.js", news: ["oil-map/data/news.js", "oil-map/data/news_auto.js"],
    chain: "美国、沙特、俄罗斯等产区 → 出口/本国使用 → 中美欧等消费地 → 汽油、柴油、航煤、石化原料", accent: "#1b2733" },
];
