#!/usr/bin/env python3
"""
新建一个品种的图谱文件夹（页面、启动脚本、空数据文件）。页面程序和样式用共用的 shared/，不需要复制。

用法（在仓库根目录）：
    python scripts/new_commodity.py corn CORN 玉米 "#8a6d12"
    参数：文件夹短名（生成 corn-map/）、数据全局变量名、中文名、顶栏颜色

生成后要做的：
  1. 改 xxx-map/data/ 里的 meta.js、nodes.js、flows.js、metrics.js 等（格式见文件里的注释，可参照 soy-map/）
  2. 写 xxx-map/scripts/update_prices.py、update_news.py、update_trade.py 的设置（参照其他品种，逻辑在 shared/py/chainkit/）
  3. 在 commodities.js 加一行（写上 category），首页就会多一张卡片
已存在的文件不会被覆盖。
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INDEX = """<!DOCTYPE html>
<html lang="zh-CN" data-ns="{ns}" data-key="{key}" style="--top:{top}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{name}供需图谱</title>
<link rel="stylesheet" href="../shared/style.css">
</head>
<body>
<header class="top">
  <div class="top-in">
    <div>
      <a class="home" href="../">← 全部品种</a>
      <h1 id="title">{name}供需图谱</h1>
      <p class="sub" id="note"></p>
    </div>
    <div class="controls">
      <div class="seg" id="periods" role="group" aria-label="期间"></div>
      <div class="seg" id="views" role="group" aria-label="视图">
        <button data-view="graph" class="on">产业链图谱</button>
        <button data-view="table">供需平衡表</button>
        <button data-view="weekly">周度面板</button>
        <button data-view="price">行情与新闻</button>
      </div>
    </div>
  </div>
</header>

<div id="warn" class="warn" hidden></div>

<section class="kpis" id="kpis"></section>

<section class="alerts" id="alerts"></section>

<main class="main">
  <div class="stage">
    <section class="capsum" id="capsum" hidden></section>
    <div class="legend" id="legend"></div>
    <div class="flowbar" id="flowbar"></div>
    <div id="graphView" class="view">
      <div id="sankey" class="chart"></div>
    </div>
    <div id="weeklyView" class="view" hidden><div id="weekly"></div></div>
    <div id="priceView" class="view" hidden><div id="price"></div></div>
    <div id="tableView" class="view" hidden>
      <div class="filters" id="filters"></div>
      <div class="scroll"><table class="bal" id="bal"></table></div>
    </div>
  </div>
  <aside class="detail" id="detail">
    <p class="empty">点击图谱中的节点或表格中的一行，查看该节点的供需明细、流入流出和历史走势。</p>
  </aside>
</main>

<footer class="foot">
  数据文件在 <code>data/</code> 文件夹：<code>meta.js</code> 设置 · <code>nodes.js</code> 节点 · <code>flows.js</code> 流向 · <code>metrics.js</code> 产量/库存等 · <code>companies.js</code> 主要企业 · <code>calendar.js</code> 季节性 · <code>capacity.js</code> 在建产能 · <code>exits.js</code> 产能退出 · <code>alerts.js</code> 供给/需求/政策预警 · <code>weekly.js</code> 周度面板 · <code>trade.js</code> 进出口（由 <code>scripts/update_trade.py</code> 生成）· <code>prices.js</code> 价格 · <code>news.js</code> 人工新闻 · <code>news_auto.js</code> 自动汇总新闻。改完保存后刷新页面。页面程序和样式是所有品种共用的，在仓库根目录的 <code>shared/</code> 文件夹。
</footer>

<script src="../lib/echarts.min.js"></script>
{scripts}
<script src="../shared/units.js"></script>
<script src="../shared/price.js"></script>
<script src="../shared/app.js"></script>
</body>
</html>
"""
DATA_FILES = ["meta", "nodes", "flows", "metrics", "companies", "calendar", "capacity", "exits", "alerts", "weekly", "trade", "prices", "news", "news_auto"]
STUB = {
    "nodes": "// 节点表：id, 名称, 环节（meta.js 的 layers 之一）, 说明\n{NS}.nodes = [\n];\n",
    "flows": "// 流向表：从, 到, 各期数值（按 meta.js 的 periods 顺序）\n{NS}.flows = [\n];\n",
    "metrics": "// 指标表：节点id, 指标（产量/消费/库存/供应/需求/开工率）, 各期数值, 来源/备注\n{NS}.metrics = [\n];\n",
    "companies": "// 主要企业：节点id, 企业, 角色, 各期占比(%), 备注\n{NS}.companies = [\n];\n",
    "calendar": "// 季节性：节点id, 1-12 月（停/低/中/旺）, 更新日期, 说明\n{NS}.calendar = [\n];\n",
    "capacity": "// 在建/新增产能：节点id, 项目, 企业, 新增量, 单位, 开工, 投产, 进度(0-100), 备注\n{NS}.capacity = [\n];\n",
    "exits": "// 产能退出：节点id, 项目, 企业, 减少量, 单位, 公告日期, 完成日期, 类型, 备注\n{NS}.exits = [\n];\n",
    "alerts": "// 预警：供给/需求, 类型, 级别(高/中/低), 节点(逗号分隔), 地区, 标题, 开始, 结束, 影响, 来源\n{NS}.alerts = [\n];\n",
    "weekly": "// 周度面板：指标 [id, 名称, 流量/存量, 单位, 节点, 说明]；每周一行 [\"2026-W49\", 数值..., \"来源\"]\n{NS}.weeklySeries = [\n];\n{NS}.weekly = [\n];\n",
    "trade": "// 进出口数据：由 scripts/update_trade.py 生成。\n",
    "prices": "// 价格：由 scripts/update_prices.py 生成。\n",
    "news": "// 人工整理的新闻：日期, 类别, 标题, 摘要, 链接, 关联节点\n{NS}.news = [\n];\n{NS}.newsHide = [\n];\n",
    "news_auto": "// 自动汇总的新闻：由 scripts/update_news.py 生成。\n{NS}.newsAuto = [\n];\n",
}
LAUNCH = {
    "打开图谱.bat": '@echo off\nchcp 65001 >nul\ncd /d "%~dp0"\necho 正在检查并更新进出口数据（7 天内已更新则跳过）……\nwhere python >nul 2>nul && (python scripts\\update_trade.py --max-age 7 --soft-fail) || (where py >nul 2>nul && (py scripts\\update_trade.py --max-age 7 --soft-fail) || echo 未找到 Python，跳过更新，直接打开图谱。)\necho 正在更新{name}价格（今天已更新则跳过）……\nwhere python >nul 2>nul && (python scripts\\update_prices.py --max-age 1 --soft-fail) || (where py >nul 2>nul && (py scripts\\update_prices.py --max-age 1 --soft-fail))\nstart "" "%~dp0index.html"\ntimeout /t 3 >nul\n',
    "打开图谱.command": '#!/bin/bash\ncd "$(dirname "$0")"\necho "正在检查并更新进出口数据（7 天内已更新则跳过）……"\nif command -v python3 >/dev/null 2>&1; then\n  python3 scripts/update_trade.py --max-age 7 --soft-fail\n  echo "正在更新{name}价格（今天已更新则跳过）……"\n  python3 scripts/update_prices.py --max-age 1 --soft-fail\nelse\n  echo "未找到 python3，跳过更新，直接打开图谱。"\nfi\nopen index.html\n',
    "更新价格数据.bat": '@echo off\nchcp 65001 >nul\ncd /d "%~dp0"\necho 正在下载{name}期货价格和汇率，约需半分钟……\npython scripts\\update_prices.py %*\nif errorlevel 9009 py scripts\\update_prices.py %*\npause\n',
    "更新价格数据.command": '#!/bin/bash\ncd "$(dirname "$0")"\necho "正在下载{name}期货价格和汇率，约需半分钟……"\npython3 scripts/update_prices.py "$@"\nread -p "按回车键关闭"\n',
    "更新进出口数据.bat": '@echo off\nchcp 65001 >nul\ncd /d "%~dp0"\necho 正在从 UN Comtrade 下载{name}进出口数据，约需 1-3 分钟……\npython scripts\\update_trade.py %*\nif errorlevel 9009 py scripts\\update_trade.py %*\npause\n',
    "更新进出口数据.command": '#!/bin/bash\ncd "$(dirname "$0")"\necho "正在从 UN Comtrade 下载{name}进出口数据，约需 1-3 分钟……"\npython3 scripts/update_trade.py "$@"\nread -p "按回车键关闭"\n',
}


def write(path, text, mode=None):
    if os.path.exists(path):
        print(f"  已存在，跳过：{os.path.relpath(path, ROOT)}")
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\r\n" if path.endswith(".bat") else "\n") as f:
        f.write(text)
    if mode:
        os.chmod(path, mode)
    print(f"  新建：{os.path.relpath(path, ROOT)}")


def main():
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    key, ns, name, top = sys.argv[1:5]
    d = os.path.join(ROOT, f"{key}-map")
    scripts = "\n".join(f'<script src="data/{f}.js"></script>' for f in DATA_FILES)
    write(os.path.join(d, "index.html"), INDEX.format(ns=ns, key=key, top=top, name=name, scripts=scripts))
    write(os.path.join(d, "data", "meta.js"), f'// 基本设置。改完保存，刷新浏览器即可生效。\nwindow.{ns} = {{\n  title: "{name}供需图谱",\n  unit: "万吨",\n  periods: ["2024", "2025", "2026F"],\n  defaultPeriod: "2025",\n  layers: ["产区", "流通方式", "消费地", "终端用途"],\n  gapColorMax: 0.10,\n  companyMinShare: 10,\n  demandAlertMinLevel: "中",\n  note: ""\n}};\n')
    for f in DATA_FILES[1:]:
        write(os.path.join(d, "data", f + ".js"), STUB[f].replace("{NS}", ns))
    for fn, text in LAUNCH.items():
        write(os.path.join(d, fn), text.format(name=name), 0o755 if fn.endswith(".command") else None)
    print(f"\n完成。下一步：改 {key}-map/data/ 里的数据，写 {key}-map/scripts/ 的设置，在 commodities.js 加一行。")


if __name__ == "__main__":
    main()
