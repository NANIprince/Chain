"""国家统计局国家数据（data.stats.gov.cn）分省年度数据：按指标名称在指标树里找到代码，下载最近几年各省数值。
用法：
    from chainkit import nbs
    nbs.province_annual(["猪肉产量", "禽肉产量"], years="LAST5")
    → {"猪肉产量": {"code": ..., "unit": "万吨", "data": {"四川省": {"2024": 479.42, ...}, ...}}, ...}
国家数据网站只对国内和部分境外网络开放，本机抓不到时在 GitHub Actions 上运行。"""
import json, ssl, time, urllib.parse, urllib.request

BASE = "https://data.stats.gov.cn/easyquery.htm"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
      "Referer": "https://data.stats.gov.cn/easyquery.htm?cn=E0103"}
_ctx = None


def _open(url, data=None):
    """国家数据网站的证书链常缺中间证书：先正常校验，失败时用不校验的连接（只读公开统计数据）。"""
    global _ctx
    req = urllib.request.Request(url, data=data, headers=UA)
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30, context=_ctx) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.URLError as e:
            if isinstance(e.reason, ssl.SSLError) and _ctx is None:
                print("    国家数据网站证书校验失败，改用不校验证书的连接")
                _ctx = ssl._create_unverified_context()
                continue
            if i == 2:
                raise
            time.sleep(3 * (i + 1))


def tree(node="zb", db="fsnd"):
    body = urllib.parse.urlencode({"id": node, "dbcode": db, "wdcode": "zb", "m": "getTree"}).encode()
    return json.loads(_open(BASE, body))


def find(names, db="fsnd", hint=("农业", "畜", "肉", "牧")):
    """在指标树里找名称完全等于 names 中某项的叶子指标，返回 {名称: 代码}。只往名称含 hint 的分支里钻，少发请求。"""
    found, queue, seen = {}, ["zb"], set()
    while queue and len(found) < len(names):
        node = queue.pop(0)
        if node in seen:
            continue
        seen.add(node)
        for n in tree(node, db):
            name = n.get("name", "")
            if n.get("isParent"):
                if node == "zb" or any(h in name for h in hint) or any(x in name for x in names):
                    queue.append(n["id"])
            elif name in names and name not in found:
                found[name] = n["id"]
        time.sleep(0.3)
    return found


def query(code, years="LAST5", db="fsnd"):
    q = urllib.parse.urlencode({"m": "QueryData", "dbcode": db, "rowcode": "reg", "colcode": "sj",
                                "wds": json.dumps([{"wdcode": "zb", "valuecode": code}]),
                                "dfwds": json.dumps([{"wdcode": "sj", "valuecode": years}]), "k1": int(time.time() * 1000)})
    rd = json.loads(_open(BASE + "?" + q))["returndata"]
    regs = {n["code"]: n["cname"] for w in rd["wdnodes"] if w["wdcode"] == "reg" for n in w["nodes"]}
    unit = next((n.get("unit", "") for w in rd["wdnodes"] if w["wdcode"] == "zb" for n in w["nodes"]), "")
    out = {}
    for dn in rd["datanodes"]:
        if not dn["data"].get("hasdata"):
            continue
        w = {x["wdcode"]: x["valuecode"] for x in dn["wds"]}
        out.setdefault(regs.get(w["reg"], w["reg"]), {})[w["sj"]] = dn["data"]["data"]
    return unit, out


def province_annual(names, years="LAST5"):
    codes = find(names)
    res = {}
    for name in names:
        if name not in codes:
            print(f"    国家数据：指标树里没找到「{name}」")
            continue
        unit, data = query(codes[name], years)
        res[name] = {"code": codes[name], "unit": unit, "data": data}
        yrs = sorted({y for v in data.values() for y in v})
        print(f"    国家数据：{name}（{codes[name]}，{unit}）{len(data)} 个地区，年份 {yrs[0] if yrs else '-'}–{yrs[-1] if yrs else '-'}")
    return res
