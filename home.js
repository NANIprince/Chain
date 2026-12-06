// 首页：按分类列出 commodities.js 里的品种，画主力合约的周均价走势（美元/吨；原油为美元/桶），作为进入各品种图谱的入口。
// 数据优先读 home-data.js（由 scripts/build_home.py 生成的小摘要）；没有摘要时才逐个加载各品种的价格文件（换算规则和各图谱一致）。
(() => {
const LIST = window.CHAIN_COMMODITIES || [];
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const num = v => v == null || !isFinite(v) ? "–" : Math.round(v).toLocaleString("zh-CN");
const pct = d => d == null || !isFinite(d) ? "–" : (d > 0 ? "+" : d < 0 ? "−" : "") + (Math.abs(d) * 100).toFixed(1) + "%";
const store = { get(k, d) { try { return localStorage.getItem("chain." + k) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem("chain." + k, v); } catch {} } };
let years = +store.get("years", "2"), cat = store.get("cat", "全部");
const CATS = window.CHAIN_CATEGORIES || [];

// 值 → 美元/吨（国内含税价默认去增值税，和各图谱默认一致）；换算表在 shared/units.js
const usd = (v, conv, fx) => ChainUnits.toUsd(v, conv, fx, false);
const isoWeek = d => { const t = new Date(d + "T00:00:00Z"); const day = (t.getUTCDay() + 6) % 7; t.setUTCDate(t.getUTCDate() - day + 3); const y = t.getUTCFullYear(); const w = 1 + Math.round((t - Date.UTC(y, 0, 4)) / 864e5 / 7 - ((new Date(Date.UTC(y, 0, 4)).getUTCDay() + 6) % 7 - 3) / 7); return y + "-W" + String(w).padStart(2, "0"); };

// 一个品种：用首页摘要（home-data.js）
function fromSummary(c, h) {
  return { c, s: h.series ? { name: h.series } : null, unit: c.unit || "美元/吨", sample: h.sample, weekly: h.weekly.map(([date, v]) => ({ date, v })),
    last: h.last ? { date: h.last[0], v: h.last[1] } : null, chg7: h.chg7, chg365: h.chg365, news: h.news ? [[h.news[0], "", h.news[1]]] : [], alerts: h.alerts || [] };
}
// 一个品种：没有摘要时，从完整价格文件算主线的日度、周均价（美元/吨）
function prepare(c) {
  const R = window[c.ns] || {};
  const series = (R.priceSeries || []).map(r => ({ id: r[0], name: r[1], conv: r[3], main: r[4] === true || r[4] === "主线", src: r[5] || "" }));
  const j = Math.max(0, series.findIndex(s => s.main));
  const s = series[j];
  const fxList = R.priceFx || ["CNY"], n = series.length;
  const daily = (R.prices || []).filter(r => Array.isArray(r) && /^\d{4}-\d{2}-\d{2}$/.test(r[0])).sort((a, b) => a[0] < b[0] ? -1 : 1)
    .map(r => { const fx = Object.fromEntries(fxList.map((k, i) => [k, r[1 + n + i]])); return { date: r[0], v: s ? usd(r[1 + j], s.conv, fx) : null }; })
    .filter(p => p.v != null);
  const weekly = []; let cur = null;
  daily.forEach(p => { const k = isoWeek(p.date); if (!cur || cur.k !== k) { cur = { k, date: p.date, sum: 0, cnt: 0 }; weekly.push(cur); } cur.date = p.date; cur.sum += p.v; cur.cnt++; });
  const last = daily[daily.length - 1], chg = days => { const p = ago(daily, days); return last && p ? last.v / p - 1 : null; };
  return { c, s, unit: c.unit || R.priceUnit || "美元/吨", last, chg7: chg(7), chg365: chg(365), weekly: weekly.map(w => ({ date: w.date, v: w.sum / w.cnt })), sample: !!R.pricesIsSample,
    news: [...(R.news || []), ...(R.newsAuto || [])].filter(r => Array.isArray(r) && /^\d{4}-\d{2}-\d{2}$/.test(r[0]) && !(R.newsHide || []).includes(r[2])).sort((a, b) => a[0] < b[0] ? 1 : -1) };
}
// 距今 N 天前最近的一个交易日的价格
function ago(daily, days) {
  if (!daily.length) return null;
  const t = new Date(daily[daily.length - 1].date + "T00:00:00Z"); t.setUTCDate(t.getUTCDate() - days);
  const k = t.toISOString().slice(0, 10);
  for (let i = daily.length - 1; i >= 0; i--) if (daily[i].date <= k) return daily[i].v;
  return null;
}

let probe = null;
const css = k => { if (!probe) { probe = document.createElement("i"); probe.hidden = true; document.body.appendChild(probe); } probe.style.color = `var(${k})`; return getComputedStyle(probe).color; };
let charts = [], data = [];

function soonCard(c) {
  return `<article class="card soon" style="--accent:${esc(c.accent || "var(--ink)")}"><div class="ch"><div><h2>${esc(c.name)}<span class="en">${esc(c.en || "")}</span></h2><p class="ml">建设中</p></div></div>
    <p class="chain">${esc(c.chain || "")}</p></article>`;
}
function card(d) {
  if (d.c.soon) return soonCard(d.c);
  const { c, s, last } = d;
  const cls = v => v == null ? "" : v > 0 ? "up" : v < 0 ? "down" : "";
  const w = d.chg7, y = d.chg365;
  const head = `<div class="ch"><div><h2>${esc(c.name)}<span class="en">${esc(c.en || "")}</span></h2><p class="ml">${s ? esc(s.name) : "暂无价格"}${d.sample ? "（示意数据）" : ""}</p></div>`
    + `<div class="px"><div class="v">${last ? num(last.v) : "–"}<small>${esc(d.unit)}</small></div><div class="d"><span class="${cls(w)}">近一周 ${pct(w)}</span><span class="${cls(y)}">近一年 ${pct(y)}</span></div><div class="rg" id="rg-${esc(c.id)}"></div></div></div>`;
  const nw = d.news[0], al = d.alerts || [];
  const alertText = a => a.kind === "vol"
    ? `${esc(a.name)} ${esc(a.from.slice(5))}–${esc(a.date.slice(5))} 连续 5 天波动率 ${(a.vol * 100).toFixed(1)}%，是三个月常态的 ${a.z} 倍`
    : `${esc(a.name)} ${esc(a.date.slice(5))} ${a.chg > 0 ? "涨" : "跌"} ${(Math.abs(a.chg) * 100).toFixed(1)}%，是三个月常态波动的 ${a.z} 倍`;
  const alert = al.length ? `<p class="alert-line">⚠ 价格异动：${al.map(alertText).join("；")}</p>` : "";
  return `<article class="card${al.length ? " alert" : ""}" style="--accent:${esc(c.accent || "var(--ink)")}" data-path="${esc(c.path)}" data-id="${esc(c.id)}" tabindex="0" role="link" aria-label="进入${esc(c.name)}图谱">
    ${head}
    ${alert}
    <div class="mini" id="mini-${esc(c.id)}">${d.weekly.length ? "" : `<p class="empty">还没有价格数据。运行该品种的 <code>scripts/update_prices.py</code>，或等每日自动更新。</p>`}</div>
    <p class="chain">${esc(c.chain || "")}</p>
    ${nw ? `<p class="nw"><span>最新新闻 ${esc(nw[0])}</span>${esc(nw[2])}</p>` : ""}
    <div class="go"><a href="${esc(c.path)}" data-view="graph">产业链图谱 →</a><a href="${esc(c.path)}" data-view="price">行情与新闻 →</a>${last ? `<span class="upd">价格截至 ${esc(last.date)}</span>` : ""}</div>
  </article>`;
}

function render() {
  charts.forEach(x => x.dispose()); charts = [];
  document.querySelectorAll("#range button").forEach(b => b.classList.toggle("on", +b.dataset.y === years));
  const names = ["全部", ...CATS.map(x => x[0])];
  if (!names.includes(cat)) cat = "全部";
  $("#cats").innerHTML = names.map(n => `<button data-cat="${esc(n)}" class="${n === cat ? "on" : ""}">${esc(n)}<small>${n === "全部" ? data.filter(d => !d.c.soon).length : data.filter(d => d.c.category === n && !d.c.soon).length}</small></button>`).join("");
  const groups = CATS.map(([n, note]) => [n, note, data.filter(d => d.c.category === n)]);
  const rest = data.filter(d => !CATS.some(x => x[0] === d.c.category));
  if (rest.length) groups.push(["其他", "", rest]);
  $("#grid").innerHTML = groups.filter(([n, , list]) => list.length && (cat === "全部" || cat === n)).map(([n, note, list]) =>
    `<section class="cat"><h2 class="cath">${esc(n)}<span>${esc(note)}</span></h2><div class="cards">${list.map(card).join("")}</div></section>`).join("")
    + `<p class="addnote">加一个品种：运行 <code>python scripts/new_commodity.py</code> 生成文件夹，换上数据，再在 <code>commodities.js</code> 加一行（写上 category），这里就会多一张卡片。</p>`;
  const C = { ink: css("--ink"), ink2: css("--ink2"), line: css("--line"), panel: css("--panel"), p1: css("--p1") };
  data.forEach(d => {
    const el = document.getElementById("mini-" + d.c.id);
    if (!el || !d.weekly.length) return;
    const last = d.weekly[d.weekly.length - 1].date;
    let from = d.weekly[0].date;
    if (years) { const t = new Date(last + "T00:00:00Z"); t.setUTCFullYear(t.getUTCFullYear() - years); const k = t.toISOString().slice(0, 10); if (k > from) from = k; }
    const pts = d.weekly.filter(p => p.date >= from).map(p => [p.date, Math.round(p.v)]);
    const vals = pts.map(p => p[1]), lo = Math.min(...vals), hi = Math.max(...vals);
    const rg = document.getElementById("rg-" + d.c.id); if (rg) rg.textContent = `图中区间 ${num(lo)} – ${num(hi)}`;
    const ch = echarts.init(el); charts.push(ch);
    ch.setOption({
      animation: false,
      grid: { left: 44, right: 12, top: 10, bottom: 24 },
      tooltip: { trigger: "axis", confine: true, backgroundColor: C.panel, borderColor: C.line, textStyle: { color: C.ink, fontSize: 12 },
        formatter: ps => `${esc(ps[0].value[0])} 当周均价<br><b>${num(ps[0].value[1])}</b> ${esc(d.unit)}` },
      xAxis: { type: "time", axisLabel: { color: C.ink2, fontSize: 11, hideOverlap: true }, axisTick: { show: false }, axisLine: { lineStyle: { color: C.line } }, splitLine: { show: false } },
      yAxis: { type: "value", scale: true, splitNumber: 3, axisLabel: { color: C.ink2, fontSize: 11 }, splitLine: { lineStyle: { color: C.line } } },
      series: [{ type: "line", showSymbol: false, data: pts, lineStyle: { width: 2.5, color: C.p1 }, itemStyle: { color: C.p1 },
        areaStyle: { color: { type: "linear", x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: C.p1.replace("rgb(", "rgba(").replace(")", ",0.18)") }, { offset: 1, color: C.p1.replace("rgb(", "rgba(").replace(")", ",0)") }] } },
        markPoint: { symbol: "circle", symbolSize: 7, label: { show: false }, itemStyle: { color: C.p1, borderColor: C.panel, borderWidth: 2 }, data: [{ coord: pts[pts.length - 1] }] } }]
    });
  });
}

// 点击卡片进入图谱；「行情与新闻」直接打开该图谱的行情页（各图谱用 localStorage 记住视图）
document.addEventListener("click", e => {
  const a = e.target.closest(".card .go a");
  const cardEl = e.target.closest(".card[data-path]");
  if (!cardEl) return;
  const view = a ? a.dataset.view : "graph";
  try { localStorage.setItem(cardEl.dataset.id + ".view", view); } catch {}   // 各图谱的视图记在「品种id.view」
  if (!a) location.href = cardEl.dataset.path;
});
document.addEventListener("keydown", e => { const c = e.target.closest && e.target.closest(".card[data-path]"); if (c && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); c.click(); } });
$("#cats").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; cat = b.dataset.cat; store.set("cat", cat); render(); });
$("#range").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; years = +b.dataset.y; store.set("years", String(years)); render(); });
window.addEventListener("resize", () => charts.forEach(x => x.resize()));
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);

// 依次加载各品种的价格文件（file:// 本地打开也能用）
const script = src => new Promise(res => { const s = document.createElement("script"); s.src = src; s.onload = s.onerror = () => res(); document.head.appendChild(s); });
const load = c => { window[c.ns] = window[c.ns] || {}; return Promise.all([c.prices, ...(c.news || [])].map(script)); };
const H = window.CHAIN_HOME && window.CHAIN_HOME.items || {};
const need = LIST.filter(c => !c.soon && !H[c.id]);   // 摘要里没有的品种（如本地刚加的）才加载完整文件
Promise.all(need.map(load)).then(() => { data = LIST.map(c => c.soon ? { c, weekly: [] } : H[c.id] ? fromSummary(c, H[c.id]) : prepare(c)); render(); });
})();
