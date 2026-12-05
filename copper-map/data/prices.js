// 铜价格：尚未下载。运行 scripts/update_prices.py（或等每日自动更新）后生成。
CU.pricesIsSample = false;
CU.priceSeries = [
  ["LME", "LME 三个月期铜", "美元/吨", "usd", "主线", "伦敦金属交易所，新浪财经外盘日线（伦铜 3 个月）"],
  ["HG", "COMEX 铜主力", "美分/磅", "usc_lb", "隐藏", "纽约商品交易所（CME Group），新浪财经外盘主力连续日线；备用雅虎财经 HG=F"],
  ["CU", "上期所沪铜主力（去税）", "元/吨", "cny_vat13", "隐藏", "上海期货交易所，新浪财经主力连续日线"],
];
CU.priceSpread = [{"id": "COMEX−LME", "name": "COMEX − LME（美国关税套利）", "legs": [["HG", 1], ["LME", -1]], "zeroLine": true, "kpiLabel": "COMEX − LME 价差", "kpiNote": "美国升水，关税预期越强越高", "note": "COMEX − LME 反映美国铜关税预期：升水越高，贸易商越倾向把金属运进美国，LME 库存被抽走；"}, {"id": "沪伦", "name": "沪铜（去税）− LME（中国进口需求）", "legs": [["CU", 1], ["LME", -1]], "kpiLabel": "沪铜 − LME 价差", "kpiNote": "去税后，正值表示国内偏紧", "note": "沪铜去税 − LME 反映中国进口需求：走高说明国内比海外紧，进口窗口打开（未计关税、运费和期限差，只看方向）。"}];
CU.priceSpreadAxis = "价差 美元/吨（0 线以上 = 前者升水）";
CU.priceText = {"mainLabel": "LME 三个月期铜（按吨计全球成交最大）", "kpiLabel": "LME 三个月期铜", "taxToggle": true};
CU.priceFx = ["CNY"];
CU.prices = [
];
