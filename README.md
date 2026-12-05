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

## 自动更新
- **进出口、价格、新闻**（橡胶、大豆、铜、原油）：GitHub Actions（[`.github/workflows/update-trade.yml`](.github/workflows/update-trade.yml)）每天北京时间早上 6 点从 UN Comtrade、新浪财经、欧洲央行、Google 新闻下载，有实际变化才提交，网站随之更新。想立刻更新：仓库 **Actions** →「更新进出口数据」→ **Run workflow**。可选在仓库 Secrets 添加 `COMTRADE_KEY`，额度更大。
- **其他数据**（产量、周度面板、预警、在建产能、产能退出等）没有免费的自动接口，按 `rubber-map/data/来源说明.md` 里的步骤手动更新。

## 文件结构
```
index.html, home.js, home.css      首页（品种卡片）
commodities.js                     首页的品种列表
lib/echarts.min.js                 图表库（首页、大豆、铜、原油图谱共用）
rubber-map/                        天然橡胶图谱（静态网站，也可本地打开）
soy-map/                           大豆图谱
copper-map/                        铜图谱
oil-map/                           原油图谱
.github/workflows/update-trade.yml 每日数据更新（橡胶、大豆、铜、原油）
.github/workflows/preview-data.yml 设计分支上的数据预览抓取
```
