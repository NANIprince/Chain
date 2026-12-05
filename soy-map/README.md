# 大豆供需图谱（v0.1，设计分支）

和 [天然橡胶图谱](../rubber-map/) 同一套模板：产业链 Sankey 图谱、供需平衡表、预警、在建产能、行情与新闻。纯静态页面，双击 `index.html` 或 `打开图谱.bat` / `打开图谱.command` 即可打开。

## 页面上有什么
- **产业链图谱**：产区（巴西、美国、阿根廷、巴拉圭、中国、其他）→ 流通方式（出口原豆 / 本国使用）→ 压榨/消费地（中国、美国、巴西、阿根廷、欧盟、东南亚、墨西哥、其他）→ 终端用途（饲料/豆粕、食用油、生物燃料、食用/种用/其他）。单位：万吨大豆当量。节点颜色 = 缺口率，缺口约等于当期库存变化。
- **供需平衡表**、顶部**预警**（天气、政策）、节点详情（收获与出口节奏、在建压榨产能、主要企业、相关新闻）。
- **行情与新闻**：粗线为 **CBOT 大豆主力**（美分/蒲式耳 × 36.74 ÷ 100 = 美元/吨）。大商所豆二、豆一、豆粕、豆油默认隐藏（去 9% 增值税后换成美元，可切换含税），点图例打开。下方是**大商所盘面压榨毛利**（豆粕×0.785 + 豆油×0.185 − 豆二，未扣加工费），作用类似橡胶的 RU−BR 价差。▼ 为新闻。
- **周度面板**：暂未接入数据（候选：美国农业部周度出口检验、国内油厂大豆库存和压榨量）。

### 为什么粗线用 CBOT 而不是大商所
按吨计算，CBOT 大豆是全球最大的大豆期货：FIA 测算大商所整个大豆系列（豆一、豆二、豆粕、豆油）折成吨后只有 CBOT 的约 60%，其中大头是豆粕；单看大豆，CBOT 2026 年 9 月持仓创纪录 111.9 万手（每手约 136 吨），豆一、豆二的规模小得多。CBOT 也是巴西、美国出口报价和中国进口成本的定价基准。
- https://www.fia.org/marketvoice/articles/data-spotlight-measuring-size-chinas-soy-futures-market
- https://www.cmegroup.com/media-room/press-releases/2026/10/01/cme_group_sets_newopeninterestrecordinsoybeanfutures.html

## 数据和怎么更新
| 文件 | 内容 | 怎么更新 |
|---|---|---|
| `data/metrics.js`、`data/flows.js` | 产量、需求、库存；流向 | 美国农业部每月 WASDE 发布后，把新数字抄到 `scripts/build_balance.py` 顶部表格，运行 `python scripts/build_balance.py` |
| `data/prices.js` | CBOT、大商所价格和汇率 | `scripts/update_prices.py`，每日自动 |
| `data/trade.js` | UN Comtrade 大豆（HS 1201）分国别进出口 | `scripts/update_trade.py`，每日自动；2024/25 年度对应 2025 日历年（`meta.js` 的 `tradeYearMap`） |
| `data/news_auto.js` | 自动汇总新闻 | `scripts/update_news.py`，每日自动；关键词在脚本开头 |
| `data/news.js` | 人工新闻、隐藏不想要的自动新闻 | 手动 |
| `data/alerts.js`、`capacity.js`、`exits.js`、`companies.js`、`calendar.js` | 预警、在建产能、退出、企业、收获节奏 | 手动；标【估】的是估算 |
| `data/meta.js`、`nodes.js` | 标题、期间、环节、节点 | 手动 |

模型口径（`build_balance.py` 开头有完整说明）：产区 → 出口原豆 = 出口量，产区 → 本国使用 = 产量 − 出口；出口原豆按各地进口量分配；压榨量 × 80% 记为豆粕、× 20% 记为豆油，豆油按生物燃料占比【估】再分成食用和生物燃料；国内总消费 − 压榨 = 食用/种用/其他。豆粕、豆油按产地压榨计，出口后实际在别国消费。
