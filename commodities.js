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
//   category 首页分类：能源 / 金属 / 谷物油籽 / 软商品 / 畜产品（顺序见文件末尾 CHAIN_CATEGORIES）
//   soon    true = 还在建设中，首页显示灰色占位卡片（做好后删掉这一项）
window.CHAIN_COMMODITIES = [
  { id: "rubber", name: "天然橡胶", category: "软商品", en: "Natural rubber", path: "rubber-map/", ns: "RUBBER", prices: "rubber-map/data/prices.js", news: ["rubber-map/data/news.js", "rubber-map/data/news_auto.js"],
    chain: "东南亚、科特迪瓦产区 → 标胶/烟片/乳胶/混合胶 → 中国等消费地 → 轮胎、手套", accent: "#1f2421" },
  { id: "soy", name: "大豆", category: "谷物油籽", en: "Soybeans", path: "soy-map/", ns: "SOY", prices: "soy-map/data/prices.js", news: ["soy-map/data/news.js", "soy-map/data/news_auto.js"],
    chain: "巴西、美国、阿根廷产区 → 出口原豆/本国使用 → 中国等压榨地 → 豆粕饲料、豆油、生物燃料", accent: "#5f8a2e" },
  { id: "copper", name: "铜", category: "金属", en: "Copper", path: "copper-map/", ns: "CU", prices: "copper-map/data/prices.js", news: ["copper-map/data/news.js", "copper-map/data/news_auto.js"],
    chain: "智利、秘鲁、刚果（金）矿山 + 再生铜 → 精矿/阴极铜出口 → 中国等精炼消费地 → 电网、建筑、家电、交通", accent: "#b06a3b" },
  { id: "oil", name: "原油", category: "能源", en: "Crude oil", unit: "美元/桶", path: "oil-map/", ns: "OIL", prices: "oil-map/data/prices.js", news: ["oil-map/data/news.js", "oil-map/data/news_auto.js"],
    chain: "美国、沙特、俄罗斯等产区 → 出口/本国使用 → 中美欧等消费地 → 汽油、柴油、航煤、石化原料", accent: "#1b2733" },
  { id: "gas", name: "天然气", category: "能源", en: "Natural gas", unit: "美元/百万英热", path: "gas-map/", ns: "GAS", prices: "gas-map/data/prices.js", news: ["gas-map/data/news.js", "gas-map/data/news_auto.js"],
    chain: "美国、俄罗斯、卡塔尔、澳大利亚产区 → 管道出口 / LNG 出口 / 本国使用 → 欧盟、中国、日韩等消费地", accent: "#2f4a5c" },
  { id: "coal", name: "动力煤", en: "Thermal coal", category: "能源", path: "coal-map/", ns: "COAL", prices: "coal-map/data/prices.js", news: ["coal-map/data/news.js", "coal-map/data/news_auto.js"],
    chain: "印尼、澳大利亚、俄罗斯、中国、印度矿区 → 出口/本国使用 → 电厂、工业锅炉", accent: "#33302b" },
  { id: "cokingcoal", name: "焦煤", en: "Coking coal", category: "能源", path: "cokingcoal-map/", ns: "CKC", prices: "cokingcoal-map/data/prices.js", news: ["cokingcoal-map/data/news.js", "cokingcoal-map/data/news_auto.js"],
    chain: "中国、澳大利亚、蒙古、俄罗斯、美国矿区 → 出口/本国使用 → 焦化厂", accent: "#3b3340" },
  { id: "aluminium", name: "铝", en: "Aluminium", category: "金属", path: "aluminium-map/", ns: "AL", prices: "aluminium-map/data/prices.js", news: ["aluminium-map/data/news.js", "aluminium-map/data/news_auto.js"],
    chain: "几内亚、澳大利亚、中国等铝原料（铝土矿+氧化铝，折原铝）→ 各地电解铝 → 出口 / 本国使用 → 原铝消费地（铝加工厂）", accent: "#4a5560" },
  { id: "ironore", name: "铁矿石", en: "Iron ore", category: "金属", path: "ironore-map/", ns: "FE", prices: "ironore-map/data/prices.js", news: ["ironore-map/data/news.js", "ironore-map/data/news_auto.js"],
    chain: "澳大利亚、巴西矿山 → 海运出口 → 中国等港口库存 → 钢厂高炉", accent: "#5a2e24" },
  { id: "lithium", name: "锂", en: "Lithium", category: "金属", path: "lithium-map/", ns: "LI", prices: "lithium-map/data/prices.js", news: ["lithium-map/data/news.js", "lithium-map/data/news_auto.js"],
    chain: "澳大利亚锂辉石、智利/阿根廷盐湖、中国锂云母等产区 → 出口 / 本国使用 → 锂盐消费地（正极材料厂）", accent: "#2f4f5a" },
  { id: "corn", name: "玉米", en: "Corn", category: "谷物油籽", path: "corn-map/", ns: "CORN", prices: "corn-map/data/prices.js", news: ["corn-map/data/news.js", "corn-map/data/news_auto.js"],
    chain: "美国、巴西、阿根廷、乌克兰产区 → 出口/本国使用 → 饲料厂、淀粉厂、乙醇厂", accent: "#8a6d12" },
  { id: "wheat", name: "小麦", en: "Wheat", category: "谷物油籽", path: "wheat-map/", ns: "WHEAT", prices: "wheat-map/data/prices.js", news: ["wheat-map/data/news.js", "wheat-map/data/news_auto.js"],
    chain: "俄罗斯、欧盟、加拿大、澳大利亚、美国产区 → 出口/本国使用 → 面粉厂、饲料厂", accent: "#7a5a1e" },
  { id: "cotton", name: "棉花", en: "Cotton", category: "软商品", path: "cotton-map/", ns: "COTTON", prices: "cotton-map/data/prices.js", news: ["cotton-map/data/news.js", "cotton-map/data/news_auto.js"],
    chain: "美国、巴西、印度、中国新疆、澳大利亚产区 → 出口/本国使用 → 纺纱厂", accent: "#5a5f6e" },
  { id: "sugar", name: "白糖", en: "Sugar", category: "软商品", path: "sugar-map/", ns: "SUGAR", prices: "sugar-map/data/prices.js", news: ["sugar-map/data/news.js", "sugar-map/data/news_auto.js"],
    chain: "巴西、印度、泰国甘蔗 + 欧洲甜菜 → 糖厂 → 出口原糖/白糖 → 精炼厂、消费地", accent: "#6b4a5a" },
  { id: "pork", name: "猪肉", en: "Pork", category: "畜产品", path: "pork-map/", ns: "PORK", prices: "pork-map/data/prices.js", news: ["pork-map/data/news.js", "pork-map/data/news_auto.js"],
    chain: "牧原、温氏等龙头猪企和中小养殖户 + 进口 → 七大区消费（屠宰加工为止）", accent: "#7a4a4a" },
  { id: "beef", name: "牛肉", en: "Beef", category: "畜产品", path: "beef-map/", ns: "BEEF", prices: "beef-map/data/prices.js", news: ["beef-map/data/news.js", "beef-map/data/news_auto.js"],
    chain: "巴西、美国、澳大利亚、印度产区 → 出口/本国使用 → 中国、美国等消费地（屠宰加工为止）", accent: "#6b3030" },
  { id: "chicken", name: "鸡肉", en: "Chicken", category: "畜产品", path: "chicken-map/", ns: "CHICKEN", prices: "chicken-map/data/prices.js", news: ["chicken-map/data/news.js", "chicken-map/data/news_auto.js"],
    chain: "圣农、温氏、立华等肉鸡龙头和中小养殖户 + 进口 → 七大区消费（屠宰加工为止）", accent: "#8a6a3a" },
];
// 首页分类的顺序和一句话说明
window.CHAIN_CATEGORIES = [
  ["能源", "原油、天然气、煤炭"],
  ["金属", "有色、黑色和电池金属"],
  ["谷物油籽", "饲料、口粮和油脂原料"],
  ["软商品", "热带作物和纤维"],
  ["畜产品", "肉类（猪肉、鸡肉看中国，牛肉看全球）"],
];
