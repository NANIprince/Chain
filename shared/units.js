// 价格单位换算（行情页和首页共用）：值 → 美元/吨（原油等按桶计价的品种为 美元/桶）。
// 新增换算方式时，同时改 shared/py/chainkit/units.py（首页摘要用）。
//   cny_vat9 / cny_vat13 / cny_vat：国内含税价（元），去 9% / 13% 增值税后 ÷ 美元兑人民币；cny：不含税人民币价 ÷ 汇率
//   usc_bu：美分/蒲式耳（大豆、小麦 60 磅/蒲式耳，1 吨 = 36.7437 蒲式耳）；usc_bu56：美分/蒲式耳（玉米 56 磅/蒲式耳，1 吨 = 39.3683 蒲式耳）
//   usc_lb：美分/磅（棉花、原糖、COMEX 铜）；usd_st：美元/短吨；usd_gal：美元/加仑 → 美元/桶；jpy_kg：日元/公斤；usd：已是美元
window.ChainUnits = (() => {
  const VAT = { cny_vat9: 1.09, cny_vat13: 1.13, cny_vat: 1.13 };
  const K = { usc_bu: 36.7437 / 100, usc_bu56: 39.3683 / 100, usc_lb: 2204.62 / 100, usd_st: 1.10231, usd_gal: 42 };
  function toUsd(v, conv, fx, withTax) {
    if (v == null) return null;
    if (VAT[conv]) return fx.CNY ? v / (withTax ? 1 : VAT[conv]) / fx.CNY : null;
    if (conv === "cny") return fx.CNY ? v / fx.CNY : null;
    if (conv === "jpy_kg") return fx.JPY ? v * 1000 / fx.JPY : null;
    return K[conv] ? v * K[conv] : v;
  }
  const text = (PU, PUC) => ({ cny_vat9: "元/吨 ÷ 1.09（去 9% 增值税）÷ 美元兑人民币", cny_vat13: "元/吨 ÷ 1.13（去 13% 增值税）÷ 美元兑人民币", cny_vat: "元/吨 ÷ 1.13 ÷ 美元兑人民币", cny: PUC + " ÷ 美元兑人民币",
    usc_bu: "美分/蒲式耳 × 36.74 ÷ 100", usc_bu56: "美分/蒲式耳 × 39.37 ÷ 100（玉米 56 磅/蒲式耳）", usc_lb: "美分/磅 × 2204.6 ÷ 100", usd_st: "美元/短吨 × 1.102", usd_gal: "美元/加仑 × 42",
    jpy_kg: "日元/公斤 × 1000 ÷ 美元兑日元", usd: PU });
  return { toUsd, text, isVat: conv => !!VAT[conv] };
})();
