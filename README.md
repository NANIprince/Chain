# Chain

用产业链图谱看大宗商品的供需，供个人投资研究使用。

## 在线访问
**https://naniprince.github.io/Chain/**
（GitHub Pages，打开后自动跳到天然橡胶图谱）

- 网站加了 `noindex, nofollow`，搜索引擎不会收录，但知道网址的人都能打开。
- 改动合并到 `main` 后，网站一般一两分钟内更新。

## 内容
- [`rubber-map/`](rubber-map/)：天然橡胶供需图谱。产业链 Sankey 图谱、供需平衡表、周度面板、预警、在建产能和产能退出（净变化）。使用和改数据的方法见 [rubber-map/README.md](rubber-map/README.md)，数据来源见 [rubber-map/data/来源说明.md](rubber-map/data/来源说明.md)。

## 自动更新
- **进出口数据**：GitHub Actions（[`.github/workflows/update-trade.yml`](.github/workflows/update-trade.yml)）每天北京时间早上 6 点从 UN Comtrade 下载，有实际变化才提交，网站随之更新。想立刻更新：仓库 **Actions** →「更新进出口数据」→ **Run workflow**。可选在仓库 Secrets 添加 `COMTRADE_KEY`，额度更大。
- **其他数据**（产量、周度面板、预警、在建产能、产能退出等）没有免费的自动接口，按 `rubber-map/data/来源说明.md` 里的步骤手动更新。

## 文件结构
```
index.html                         根页面，跳转到 rubber-map/
rubber-map/                        天然橡胶图谱（静态网站，也可本地打开）
.github/workflows/update-trade.yml 每日进出口数据更新
```
