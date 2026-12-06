# Chain

用产业链图谱看大宗商品的供需，供个人投资研究使用。

## 在线访问
**https://naniprince.github.io/Chain/index**
（GitHub Pages。首页是品种卡片，每张卡片是该品种主力合约的价格走势，点击进入对应图谱）

- 网站加了 `noindex, nofollow`，搜索引擎不会收录，但知道网址的人都能打开。
- 改动合并到 `main` 后，网站一般一两分钟内更新。

## 内容
- [`index.html`](index.html)：首页。品种列表在 [`commodities.js`](commodities.js)，加一个品种只需加一行。
- [`copper-map/`](copper-map/)：铜供需图谱。粗线为 LME 三个月期铜，价差为 COMEX−LME、沪铜−LME。说明见 [copper-map/README.md](copper-map/README.md)。
- [`oil-map/`](oil-map/)：原油供需图谱（万桶/日，液体燃料口径）。粗线为 ICE 布伦特，价差为 3-2-1、柴油、汽油裂解价差；周度面板为 EIA 周度库存和炼厂开工率。说明见 [oil-map/README.md](oil-map/README.md)。
- [`soy-map/`](soy-map/)：大豆供需图谱，和橡胶同一模板。粗线为 CBOT 大豆，价差为大商所盘面压榨毛利。说明见 [soy-map/README.md](soy-map/README.md)。
- [`rubber-map/`](rubber-map/)：天然橡胶供需图谱。产业链 Sankey 图谱、供需平衡表、周度面板、预警、在建产能和产能退出（净变化）。使用和改数据的方法见 [rubber-map/README.md](rubber-map/README.md)，数据来源见 [rubber-map/data/来源说明.md](rubber-map/data/来源说明.md)。
- [`gas-map/`](gas-map/)：天然气（产区 → 管道出口 / LNG 出口 / 本国使用 → 消费地，十亿立方米）。粗线为荷兰 TTF，另有美国 Henry Hub、日本 LNG 进口均价，价差为 TTF−Henry Hub（美国 LNG 出口套利）、亚洲−欧洲。
- [`coal-map/`](coal-map/)：动力煤（产区 → 出口/本国使用 → 电厂）。粗线为国家统计局旬度山西优混 5500 大卡（数据不足时用纽卡斯尔月度），价差为煤电价差、国内−进口到岸估算。平衡表：`scripts/build_balance.py`（IEA、REQ）。
- [`cokingcoal-map/`](cokingcoal-map/)：焦煤（产区 → 出口/本国使用 → 焦化厂）。粗线为大商所焦煤，价差为焦化盘面利润。
- [`aluminium-map/`](aluminium-map/)：铝（铝：铝土矿+氧化铝合并 → 电解铝 → 出口/本国使用 → 原铝消费地）。粗线为 LME 三个月期铝，价差为沪伦、沪铝−1.93×氧化铝。
- [`ironore-map/`](ironore-map/)：铁矿石（产区 → 出口/本国使用 → 钢厂）。粗线为 SGX 62% 铁矿石（备用芝商所同指数合约），价差为大连−新加坡、螺纹钢盘面利润。
- [`lithium-map/`](lithium-map/)：锂（资源产区 → 出口/本国使用 → 消费地，碳酸锂当量）。粗线为广期所碳酸锂。
- [`corn-map/`](corn-map/)、[`wheat-map/`](wheat-map/)：玉米、小麦（WASDE 平衡表，产区 → 出口/本国使用 → 消费地 → 饲用/食用/工业）。粗线为 CBOT 玉米、CBOT 小麦。
- [`cotton-map/`](cotton-map/)：棉花（产区 → 出口/本国使用 → 纺纱地）。粗线为 ICE 2 号棉花，价差为内外棉、纺纱利润。
- [`sugar-map/`](sugar-map/)：白糖（产区 → 出口/本国使用 → 消费地，原糖值）。粗线为 ICE 11 号原糖，价差为糖厂利润、郑糖−ICE。
- [`beef-map/`](beef-map/)：牛肉（全球，产区 → 出口/本国使用 → 消费地，胴体重）。粗线为芝商所活牛，价差为育肥场利润。
- [`pork-map/`](pork-map/)：猪肉（中国，龙头猪企和中小养殖户 + 进口 → 七大区消费）。粗线为大商所生猪，价差为生猪−6×玉米（猪粮比 6:1 盈亏线）。
- [`chicken-map/`](chicken-map/)：鸡肉（中国，白羽、黄羽龙头和其他养殖户 + 进口 → 七大区消费）。价格来源待接入。
- 猪肉、鸡肉的平衡表共用引擎 `shared/py/chainkit/livestock.py`。

## 自动更新
- **价格、新闻、进出口**（全部品种）：GitHub Actions（[`.github/workflows/update-trade.yml`](.github/workflows/update-trade.yml)）每天北京时间早上 6 点运行 [`scripts/update_all.py`](scripts/update_all.py)，从新浪财经、雅虎财经、欧洲央行、Google 新闻、UN Comtrade 下载，品种之间并行；进出口是年度数据，7 天内更新过就跳过。有实际变化才提交，网站随之更新。新增品种不用改工作流：有 `xxx-map/scripts/` 就会被自动发现。想立刻更新：仓库 **Actions** →「更新进出口数据」→ **Run workflow**。可选在仓库 Secrets 添加 `COMTRADE_KEY`，额度更大。
- **其他数据**（产量、周度面板、预警、在建产能、产能退出等）没有免费的自动接口，按 `rubber-map/data/来源说明.md` 里的步骤手动更新。

## 文件结构
```
index.html, home.js, home.css      首页（按能源、金属、谷物油籽、软商品分类的品种卡片）
commodities.js                     首页的品种列表和分类
home-data.js                       首页摘要（各品种主线周均价、最新新闻；自动生成，首页只加载这个小文件）
lib/echarts.min.js                 图表库
shared/                            所有品种共用的页面程序和数据脚本引擎
  app.js, price.js, units.js, style.css   图谱页面（产业链、平衡表、周度、行情新闻）和价格换算
  py/chainkit/                     数据脚本引擎：prices（价格）、news（新闻）、trade（Comtrade 进出口）、home（首页摘要）
xxx-map/                           各品种：index.html（只写品种名、颜色）、data/ 数据、scripts/ 本品种设置
scripts/update_all.py              一次更新全部或指定品种（每日更新和分支预览都用它）
scripts/build_home.py              重建首页摘要
scripts/new_commodity.py           新建一个品种文件夹
.github/workflows/update-trade.yml 每日数据更新（全部品种）
.github/workflows/preview-data.yml 开发分支上的数据预览抓取
```

## 加一个品种
1. `python scripts/new_commodity.py corn CORN 玉米 "#8a6d12"` 生成 `corn-map/`（页面、启动脚本、空数据文件）。
2. 填 `corn-map/data/` 的数据，写 `corn-map/scripts/` 里价格、新闻、进出口的设置（参照已有品种，只写合约代码、税号、搜索词等，逻辑在 `shared/py/chainkit/`）。
3. 在 `commodities.js` 加一行，写上 `category`。
