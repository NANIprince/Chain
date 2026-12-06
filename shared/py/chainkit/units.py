"""价格换算（和 shared/units.js 一致，改一处要两处一起改）：值 → 美元/吨（原油为 美元/桶）。国内含税价默认去增值税。"""
VAT = {"cny_vat9": 1.09, "cny_vat13": 1.13, "cny_vat": 1.13}
K = {"usc_bu": 36.7437 / 100, "usc_bu56": 39.3683 / 100, "usc_lb": 2204.62 / 100, "usd_st": 1.10231, "usd_gal": 42}


def to_usd(v, conv, fx):
    if v is None:
        return None
    if conv in VAT:
        return v / VAT[conv] / fx["CNY"] if fx.get("CNY") else None
    if conv == "cny":
        return v / fx["CNY"] if fx.get("CNY") else None
    if conv == "jpy_kg":
        return v * 1000 / fx["JPY"] if fx.get("JPY") else None
    return v * K.get(conv, 1)
