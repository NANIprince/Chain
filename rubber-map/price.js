// 行情与新闻 —— 价格走势（统一换算成 美元/吨）+ 新闻标记。数据在 data/prices.js 和 data/news.js。
window.RubberPrice = (() => {
const R = window.RUBBER || {};
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const num = v => v == null || !isFinite(v) ? "–" : Math.round(v).toLocaleString("zh-CN");
const VAT = 1.13;
const store = { get(k, d) { try { return localStorage.getItem("rubber." + k) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem("rubber." + k, v); } catch {} } };

const series = (R.priceSeries || []).map(r => ({ id: r[0], name: r[1], unit: r[2], conv: r[3], role: r[4] === true ? "主线" : r[4] || "隐藏", main: r[4] === true || r[4] === "主线", src: r[5] || "" }));
const raw = (R.prices || []).filter(r => Array.isArray(r) && /^\d{4}-\d{2}-\d{2}$/.test(r[0])).sort((a, b) => a[0] < b[0] ? -1 : 1);
// 人工整理（news.js）+ 自动汇总（news_auto.js）。newsHide 里的标题不显示。
const hide = new Set(R.newsHide || []);
const news = [...(R.news || []).map(r => [...r.slice(0, 6), "", false]), ...(R.newsAuto || []).map(r => [...r.slice(0, 7), true])]
  .filter(r => Array.isArray(r) && /^\d{4}-\d{2}-\d{2}$/.test(r[0]) && !hide.has(r[2]))
  .map((r, i) => ({ i, date: r[0], cat: r[1] || "", title: r[2] || "", sum: r[3] || "", link: r[4] || "", nodes: String(r[5] || "").split(/[,，\s]+/).filter(Boolean), src: r[6] || "", auto: r[7] }))
  .sort((a, b) => a.date < b.date ? -1 : 1);
const n = series.length, fxList = R.priceFx || ["CNY", "JPY"];
const iCNY = 1 + n + fxList.indexOf("CNY"), iJPY = fxList.includes("JPY") ? 1 + n + fxList.indexOf("JPY") : -1;

let catF = "全部";
const shown = () => news.filter(e => catF === "全部" || e.cat === catF);
let freq = store.get("priceFreq", "W"), withTax = store.get("priceTax", "0") === "1", selNews = null, chart = null, C = {};

// 一行日度数据 → 各序列 美元/吨
function toUsd(r) {
  return series.map((s, k) => {
    const v = r[1 + k], cny = r[iCNY], jpy = r[iJPY];
    if (v == null) return null;
    switch (s.conv) {
      case "cny_vat": return cny ? v / (withTax ? 1 : VAT) / cny : null;
      case "cny": return cny ? v / cny : null;
      case "jpy_kg": return jpy ? v * 1000 / jpy : null;
      default: return v;
    }
  });
}
// 周度 / 月度：按 ISO 周或自然月取均值，日期记在该期最后一个交易日
const isoWeek = d => { const t = new Date(d + "T00:00:00Z"); const day = (t.getUTCDay() + 6) % 7; t.setUTCDate(t.getUTCDate() - day + 3); const y = t.getUTCFullYear(); const w = 1 + Math.round((t - Date.UTC(y, 0, 4)) / 864e5 / 7 - ((new Date(Date.UTC(y, 0, 4)).getUTCDay() + 6) % 7 - 3) / 7); return y + "-W" + String(w).padStart(2, "0"); };
function bucketed() {
  const daily = raw.map(r => ({ date: r[0], v: toUsd(r) }));
  if (freq === "D") return daily;
  const key = freq === "W" ? (d => isoWeek(d)) : (d => d.slice(0, 7));
  const out = []; let cur = null;
  daily.forEach(p => {
    const k = key(p.date);
    if (!cur || cur.k !== k) { cur = { k, date: p.date, sum: Array(n).fill(0), cnt: Array(n).fill(0) }; out.push(cur); }
    cur.date = p.date; p.v.forEach((v, j) => { if (v != null) { cur.sum[j] += v; cur.cnt[j]++; } });
  });
  return out.map(b => ({ date: b.date, label: b.k, v: b.sum.map((s, j) => b.cnt[j] ? s / b.cnt[j] : null) }));
}

let probe = null;
const css = k => { if (!probe) { probe = document.createElement("i"); probe.hidden = true; document.body.appendChild(probe); } probe.style.color = `var(${k})`; return getComputedStyle(probe).color; };
const pal = () => ["--p1", "--p2", "--p3", "--p4"].map(css);
const idx = id => series.findIndex(s => s.id === id);

function kpis(pts) {
  const last = pts[pts.length - 1], prev = pts[pts.length - 2];
  if (!last) return "";
  const P = pal();
  const chg = (v, p) => { const d = v != null && p ? v / p - 1 : null; return `较上${freq === "D" ? "日" : freq === "W" ? "周" : "月"} <b>${d == null ? "–" : (d > 0 ? "+" : d < 0 ? "−" : "") + (Math.abs(d) * 100).toFixed(1) + "%"}</b>`; };
  const iRU = idx("RU"), iBR = idx("BR");
  const sp = pt => pt && pt.v[iRU] != null && pt.v[iBR] != null ? pt.v[iRU] - pt.v[iBR] : null;
  const cards = series.map((s, j) => ({ s, j })).filter(x => x.s.role !== "隐藏");
  return `<div class="pk">${cards.map(({ s, j }) => {
    const v = last.v[j], p = prev && prev.v[j], d = v != null && p ? v / p - 1 : null;
    return `<div class="pki${s.main ? " pmain" : ""}">${s.main ? `<span class="sw" style="background:${P[0]};height:4px"></span>` : ""}<div class="k">${esc(s.name)}${s.conv === "cny_vat" && withTax ? "（含税）" : ""}</div><div class="v">${num(v)}<small>美元/吨</small></div><div class="d">${chg(v, p)}</div></div>`;
  }).join("")}${iRU >= 0 && iBR >= 0 ? (() => { const v = sp(last), pv = sp(prev), cny = raw[raw.length - 1][iCNY];
    return `<div class="pki"><div class="k">RU − BR 价差（天然胶 − 合成胶）</div><div class="v">${num(v)}<small>美元/吨 ≈ ${num(v * cny)} 元/吨${withTax ? "" : "（去税）"}</small></div><div class="d">较上期 <b>${v == null || pv == null ? "–" : (v - pv > 0 ? "+" : v - pv < 0 ? "−" : "") + num(Math.abs(v - pv))}</b> 美元/吨</div></div>`; })() : ""}</div>`;
}

function render() {
  C = { ink: css("--ink"), ink2: css("--ink2"), line: css("--line"), panel: css("--panel"), bg: css("--bg"), sel: css("--ink") };
  const box = $("#price");
  if (chart) { chart.dispose(); chart = null; }
  if (!raw.length) { box.innerHTML = `<p class="empty">还没有价格数据，可在 data/prices.js 添加。</p>`; return; }
  const pts = bucketed();
  const seg = (name, opts, cur) => `<span class="seg2" data-k="${name}">${opts.map(([v, t]) => `<button data-v="${v}" class="${v === cur ? "on" : ""}">${t}</button>`).join("")}</span>`;
  box.innerHTML = (R.pricesIsSample ? `<div class="warn" style="margin:0 0 10px">⚠ 当前价格是<b>示意数据</b>（随机生成，只用来看图表效果），接入真实数据前不要据此判断行情。新闻是第一版草稿。</div>` : "")
    + `<div class="flowbar">${seg("freq", [["D", "日"], ["W", "周"], ["M", "月"]], freq)}${seg("tax", [["0", "RU 去税"], ["1", "RU 含税"]], withTax ? "1" : "0")}<span>统一换算为 美元/吨 · 周度、月度为当期均值 · 粗线 = 成交量最大的上期所 RU · 其他市场默认隐藏，点图例可打开 · ▼ = 新闻事件，点击查看</span></div>`
    + kpis(pts) + `<div id="pchart" class="pchart"></div>`
    + `<p class="cnote">换算：${series.map(s => esc(s.id) + (s.conv === "cny_vat" ? " 元/吨 ÷ 1.13（去 13% 增值税）÷ 美元兑人民币" : s.conv === "cny" ? " 元/吨（保税不含税）÷ 美元兑人民币" : s.conv === "jpy_kg" ? " 日元/公斤 × 1000 ÷ 美元兑日元" : " 美元/吨")).join("；")}。BR（顺丁橡胶）是轮胎配方里替代天然胶最多的合成胶，成本跟着丁二烯和原油走；RU − BR 价差走阔时轮胎厂会多用合成胶，压制天然胶需求，收窄时相反。来源：${series.map(s => esc(s.name) + " — " + esc(s.src)).join("；")}；汇率为欧洲央行参考汇率。</p>`;

  const P = pal();
  const lines = series.map((s, j) => ({ s, j })).filter(x => x.s.role !== "价差").map(({ s, j }) => ({
    name: s.name, type: "line", xAxisIndex: 0, yAxisIndex: 0, showSymbol: false, connectNulls: true, z: s.main ? 5 : 3,
    data: pts.map(p => [p.date, p.v[j] == null ? null : Math.round(p.v[j])]),
    lineStyle: { width: s.main ? 3.5 : 1.5, color: P[j % P.length] }, itemStyle: { color: P[j % P.length] },
    emphasis: { focus: "series" }, endLabel: { show: true, formatter: s.id, color: C.ink2, fontSize: 11 }
  }));
  const iRU = idx("RU"), iBR = idx("BR");
  const spread = (a, b, name, dashed) => ({
    name, type: "line", xAxisIndex: 2, yAxisIndex: 2, showSymbol: false, connectNulls: true,
    data: pts.map(p => [p.date, p.v[a] != null && p.v[b] != null ? Math.round(p.v[a] - p.v[b]) : null]),
    lineStyle: { width: 1.5, color: dashed ? C.ink2 : C.ink, type: dashed ? "dashed" : "solid" }, itemStyle: { color: dashed ? C.ink2 : C.ink },
    endLabel: { show: true, formatter: name.split("：")[0], color: C.ink2, fontSize: 11 }
  });
  const spreads = [];
  if (iRU >= 0 && iBR >= 0) spreads.push(spread(iRU, iBR, "RU−BR：天然胶与丁二烯橡胶价差", false));
  const first = pts[0].date, last = pts[pts.length - 1].date;
  const newsPts = shown().filter(e => e.date >= first && e.date <= last).map(e => ({
    value: [e.date, 0], id: e.i, symbol: "triangle", symbolRotate: 180,
    symbolSize: selNews === e.i ? 20 : 13, itemStyle: { color: selNews === e.i ? C.sel : C.ink2, borderColor: C.panel, borderWidth: 2 }
  }));
  const axis = (gi, show) => ({ type: "time", gridIndex: gi, min: first, max: last, axisLabel: { show, color: C.ink2, fontSize: 11 }, axisTick: { show: false }, axisLine: { lineStyle: { color: C.line } }, splitLine: { show: false } });
  const yax = (gi, name) => ({ type: "value", gridIndex: gi, scale: true, name, nameTextStyle: { color: C.ink2, fontSize: 11, align: "left" }, splitLine: { lineStyle: { color: C.line } }, axisLabel: { color: C.ink2, fontSize: 11 } });
  chart = echarts.init($("#pchart"));
  chart.setOption({
    animation: false,
    legend: { top: 0, left: 0, data: lines.map(l => l.name), selected: Object.fromEntries(series.filter(s => s.role !== "价差").map(s => [s.name, s.role !== "隐藏"])), itemWidth: 18, itemHeight: 3, textStyle: { color: C.ink2, fontSize: 12 } },
    axisPointer: { link: [{ xAxisIndex: "all" }] },
    tooltip: { trigger: "axis", confine: true, backgroundColor: C.panel, borderColor: C.line, textStyle: { color: C.ink, fontSize: 12 },
      formatter: ps => {
        const ls = ps.filter(p => p.seriesName !== "新闻");
        if (!ls.length) return "";
        const d = ls[0].value[0];
        const ev = news.filter(e => sameBucket(e.date, d, pts));
        return `<b>${esc(freq === "D" ? d : (pts.find(p => p.date === d) || {}).label || d)}</b>` + ls.map(p => `<br>${p.marker}${esc(p.seriesName)}：<b>${num(p.value[1])}</b> 美元/吨`).join("")
          + ev.map(e => `<br>▼ ${esc(e.date)} ${esc(e.title)}`).join("");
      } },
    grid: [{ left: 56, right: 70, top: 34, height: "52%" }, { left: 56, right: 70, top: "61%", height: 22 }, { left: 56, right: 70, top: "70%", bottom: 56 }],
    xAxis: [axis(0, false), axis(1, false), axis(2, true)],
    yAxis: [yax(0, ""), { type: "value", gridIndex: 1, min: -1, max: 1, show: false }, yax(2, "RU − BR 价差 美元/吨（天然胶减合成胶，价差越大，轮胎厂越倾向多用合成胶）")],
    dataZoom: [{ type: "inside", xAxisIndex: [0, 1, 2], startValue: zoomStart(first, last) }, { type: "slider", xAxisIndex: [0, 1, 2], startValue: zoomStart(first, last), height: 18, bottom: 10, borderColor: C.line, textStyle: { color: C.ink2, fontSize: 11 } }],
    series: [...lines,
      { name: "新闻", type: "scatter", xAxisIndex: 1, yAxisIndex: 1, data: newsPts, cursor: "pointer", tooltip: { trigger: "item", formatter: p => { const e = news.find(x => x.i === p.data.id); return `${esc(e.date)} · ${esc(e.cat)}<br><b>${esc(e.title)}</b><br><span style="color:${C.ink2}">点击查看</span>`; } } },
      ...spreads],
    graphic: [{ type: "text", left: 8, top: "61%", style: { text: "新闻 ▼", fill: C.ink2, fontSize: 11 } }]
  });
  chart.on("click", p => { if (p.seriesName === "新闻") pick(p.data.id); });
}
// 默认显示最近两年（月度显示全部），拖动下方滑块看更早
function zoomStart(first, last) {
  if (freq === "M") return first;
  const d = new Date(last + "T00:00:00Z"); d.setUTCFullYear(d.getUTCFullYear() - 2);
  const s = d.toISOString().slice(0, 10); return s > first ? s : first;
}
function sameBucket(date, bucketDate, pts) {
  if (freq === "D") return date === bucketDate;
  const p = pts.find(x => x.date === bucketDate); if (!p) return false;
  return freq === "W" ? isoWeek(date) === p.label : date.slice(0, 7) === p.label;
}
function pick(i) { selNews = i; render(); detail($("#detail")); }

const node = id => ((R.nodes || []).find(r => r[0] === id) || [])[1] || id;
function card(e) {
  return `<div class="news-card"><div class="meta">${esc(e.date)} · <span class="tag">${esc(e.cat)}</span>${e.auto ? ` <span class="tag">自动汇总</span>` : ""}${e.src ? " · " + esc(e.src) : ""}</div><h2>${esc(e.title)}</h2>${e.sum ? `<p>${esc(e.sum)}</p>` : ""}`
    + (e.nodes.length ? `<p class="cnote">关联节点：${e.nodes.map(x => esc(node(x))).join("、")}</p>` : "")
    + (e.link ? `<p><a href="${esc(e.link)}" target="_blank" rel="noopener">阅读原文 ↗</a></p>` : `<p class="cnote">原文链接待补</p>`) + `</div>`;
}
function detail(box) {
  if (!news.length) { box.innerHTML = `<p class="empty">还没有新闻事件，可在 data/news.js 添加。</p>`; return; }
  const cur = news.find(e => e.i === selNews);
  box.innerHTML = (cur ? card(cur) : `<p class="empty">点击图上的 ▼ 或下面的列表查看新闻。</p>`)
    + `<h3>新闻事件（${shown().length}）</h3><div class="seg2 ncat">${["全部", "政策", "宏观", "供应", "需求", "市场"].map(c => `<button data-cat="${c}" class="${c === catF ? "on" : ""}">${c}</button>`).join("")}</div><ul class="news-list">${shown().slice().reverse().map(e => `<li><button data-i="${e.i}" class="${e.i === selNews ? "on" : ""}"><span class="d">${esc(e.date)}</span><span>${esc(e.title)}<em class="nc">${esc(e.cat)}${e.auto ? " · 自动" : ""}</em></span></button></li>`).join("")}</ul>`;
}
// 节点详情里的「相关新闻」
function nodeBlock(id) {
  const es = news.filter(e => e.nodes.includes(id)); if (!es.length) return "";
  return `<h3>相关新闻</h3><ul class="news-list">${es.slice().reverse().map(e => `<li><button data-goto="${e.i}"><span class="d">${esc(e.date)}</span><span>${esc(e.title)}</span></button></li>`).join("")}</ul>`;
}

document.addEventListener("click", e => {
  const s = e.target.closest("#price .seg2 button");
  if (s) { const k = s.parentElement.dataset.k; if (k === "freq") { freq = s.dataset.v; store.set("priceFreq", freq); } else { withTax = s.dataset.v === "1"; store.set("priceTax", withTax ? "1" : "0"); } render(); return; }
  const cb = e.target.closest("#detail .ncat button");
  if (cb) { catF = cb.dataset.cat; render(); detail($("#detail")); return; }
  const b = e.target.closest("#detail .news-list button[data-i]");
  if (b) { pick(+b.dataset.i); return; }
  const g = e.target.closest("#detail .news-list button[data-goto]");
  if (g) { selNews = +g.dataset.goto; window.dispatchEvent(new CustomEvent("rubber:view", { detail: "price" })); }
});

// 图谱顶部关键数字里的两格：RU 最新价、RU−BR 价差（点击进入行情页）
function kpiTiles() {
  if (!raw.length) return "";
  const last = raw[raw.length - 1], prev = raw[Math.max(0, raw.length - 6)];
  const a = toUsd(last), b = toUsd(prev), iRU = idx("RU"), iBR = idx("BR");
  const ch = (x, y) => x != null && y ? (x / y - 1 > 0 ? "+" : x / y - 1 < 0 ? "−" : "") + (Math.abs(x / y - 1) * 100).toFixed(1) + "%" : "–";
  const tag = R.pricesIsSample ? "（示意）" : "";
  let h = `<div class="kpi go" title="查看行情与新闻"><div class="k">RU 主力${withTax ? "（含税）" : "（去税）"}${tag}</div><div class="v">${num(a[iRU])}<small>美元/吨</small></div><div class="d">${esc(last[0])} · 近一周 ${ch(a[iRU], b[iRU])}</div></div>`;
  if (iBR >= 0 && a[iBR] != null) h += `<div class="kpi go" title="查看行情与新闻"><div class="k">RU − BR 价差${tag}</div><div class="v">${num(a[iRU] - a[iBR])}<small>美元/吨</small></div><div class="d">天然胶减丁二烯橡胶</div></div>`;
  return h;
}
return { render, detail, nodeBlock, kpiTiles, resize: () => chart && chart.resize(), has: () => raw.length > 0 };
})();
