# 铜供需图谱（v0.1）

和 [天然橡胶](../rubber-map/)、[大豆](../soy-map/) 图谱同一套模板：产业链 Sankey 图谱、供需平衡表、预警、在建产能/产能退出、行情与新闻。纯静态页面，双击 `index.html` 或 `打开图谱.bat` / `打开图谱.command` 即可打开。单位：万吨铜金属量。

## 页面上有什么
- **产业链图谱**：矿山（智利、秘鲁、刚果（金）、中国、美国、俄罗斯、印尼、赞比亚、澳大利亚、其他）+ **再生铜** → 流通方式（出口 / 本国冶炼使用 / 再生铜）→ 精炼消费地（中国、美国、欧盟、日本、韩国、印度、其他）→ 终端用途（电力电网、建筑、家电空调、交通、机械电子及其他）。缺口约等于各地库存变化，全球合计约等于 ICSG 的精炼铜过剩。
- **行情与新闻**：粗线为 **LME 三个月期铜**（美元/吨）。COMEX 铜（美分/磅 × 22.05）、上期所沪铜（去 13% 增值税后换成美元，可切换含税）默认隐藏。下方两条价差：**COMEX − LME**（美国关税套利）、**沪铜去税 − LME**（中国进口需求）。▼ 为新闻。
- **周度面板**：暂未接入。建议接 LME、上期所、COMEX 三大交易所铜库存。

### 为什么粗线用 LME
按吨计，LME 铜是全球成交最大的铜期货：2025 年日均 170,915 手（每手 25 吨，约 430 万吨/天），同比 +12%，四季度为 2013 年以来最高；CME 旗舰铜合约 2025 年成交量下降 33%。全球铜精矿、阴极铜长单也普遍以 LME 价格结算。
- https://mondovisione.com/news/lme-data-highlights-2025-202618
- https://www.zawya.com/en/news/insights/resurgent-london-metal-exchange-rides-speculative-tsunami-andy-home-xhirepuk

## 数据和怎么更新
| 文件 | 内容 | 怎么更新 |
|---|---|---|
| `data/metrics.js`、`data/flows.js` | 矿产量、精炼消费；流向 | 改 `scripts/build_balance.py` 顶部表格（USGS 每年 1 月、ICSG 每年 4 月和 10 月发布），运行 `python scripts/build_balance.py` |
| `data/prices.js` | LME、COMEX、沪铜价格和汇率；价差设置 | `scripts/update_prices.py`，每日自动；价差在脚本开头 `SPREAD` 里改 |
| `data/trade.js` | UN Comtrade 铜精矿（2603）、粗铜（7402）、精炼铜（7403），按金额 ÷ LME 年均价折含铜量 | `scripts/update_trade.py`，每日自动 |
| `data/news_auto.js` | 自动汇总新闻 | `scripts/update_news.py`，每日自动；关键词在脚本开头 |
| `data/news.js`、`alerts.js`、`capacity.js`、`exits.js`、`companies.js` | 人工新闻、预警、在建产能、产能退出、主要企业 | 手动；标【估】的是估算 |

贸易口径（页面「贸易数据」）：各矿山的出口量用平衡表，去向按出口国向 Comtrade 报告的分目的地含铜量比例分配。各国报告的精矿重量口径不一（智利报金属量、多数报毛重），所以用贸易金额 ÷ LME 年均价折算含铜量，是近似；废铜贸易（7404）未计入。
