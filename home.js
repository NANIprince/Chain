// 首页：读取 commodities.js 里每个品种的价格文件，画主力合约的周均价走势（美元/吨；原油为美元/桶），作为进入各品种图谱的入口。
// 不含价差。换算规则和各图谱的「行情与新闻」一致。
(() => {
const LIST = window.CHAIN_COMMODITIES || [];
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const num = v => v == null || !isFinite(v) ? "–" : Math.round(v).toLocaleString("zh-CN");
const pct = d => d == null || !isFinite(d) ? "–" : (d > 0 ? "+" : d < 0 ? "−" : "") + (Math.abs(d) * 100).toFixed(1) + "%";
const store = { get(k, d) { try { return localStorage.getItem("chain." + k) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem("chain." + k, v); } catch {} } };
let years = +store.get("years", "2");

// 值 → 美元/吨（国内含税价默认去增值税，和各图谱默认一致）
const VAT = { cny_vat: 1.13, cny_vat13: 1.13, cny_vat9: 1.09 };
function usd(v, conv, fx) {
  if (v == null) return null;
  switch (conv) {
    case "cny_vat": case "cny_vat13": case "cny_vat9": return fx.CNY ? v / VAT[conv] / fx.CNY : null;
    case "cny": return fx.CNY ? v / fx.CNY : null;
    case "jpy_kg": return fx.JPY ? v * 1000 / fx.JPY : null;
    case "usc_bu": return v * 36.7437 / 100;
    case "usc_lb": return v * 2204.62 / 100;
    case "usd_st": return v * 1.10231;
    case "usd_gal": return v * 42;
    default: return v;
  }
}
const isoWeek = d => { const t = new Date(d + "T00:00:00Z"); const day = (t.getUTCDay() + 6) % 7; t.setUTCDate(t.getUTCDate() - day + 3); const y = t.getUTCFullYear(); const w = 1 + Math.round((t - Date.UTC(y, 0, 4)) / 864e5 / 7 - ((new Date(Date.UTC(y, 0, 4)).getUTCDay() + 6) % 7 - 3) / 7); return y + "-W" + String(w).padStart(2, "0"); };

// 一个品种：主线的日度、周均价（美元/吨）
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
  return { c, s, unit: c.unit || R.priceUnit || "美元/吨", daily, weekly: weekly.map(w => ({ date: w.date, v: w.sum / w.cnt })), sample: !!R.pricesIsSample,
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

function card(d) {
  const { c, s, daily } = d, last = daily[daily.length - 1];
  const chg = days => { const p = ago(daily, days); return last && p ? last.v / p - 1 : null; };
  const cls = v => v == null ? "" : v > 0 ? "up" : v < 0 ? "down" : "";
  const w = chg(7), y = chg(365);
  const head = `<div class="ch"><div><h2>${esc(c.name)}<span class="en">${esc(c.en || "")}</span></h2><p class="ml">${s ? esc(s.name) : "暂无价格"}${d.sample ? "（示意数据）" : ""}</p></div>`
    + `<div class="px"><div class="v">${last ? num(last.v) : "–"}<small>${esc(d.unit)}</small></div><div class="d"><span class="${cls(w)}">近一周 ${pct(w)}</span><span class="${cls(y)}">近一年 ${pct(y)}</span></div><div class="rg" id="rg-${esc(c.id)}"></div></div></div>`;
  const nw = d.news[0];
  return `<article class="card" style="--accent:${esc(c.accent || "var(--ink)")}" data-path="${esc(c.path)}" data-id="${esc(c.id)}" tabindex="0" role="link" aria-label="进入${esc(c.name)}图谱">
    ${head}
    <div class="mini" id="mini-${esc(c.id)}">${daily.length ? "" : `<p class="empty">还没有价格数据。运行该品种的 <code>scripts/update_prices.py</code>，或等每日自动更新。</p>`}</div>
    <p class="chain">${esc(c.chain || "")}</p>
    ${nw ? `<p class="nw"><span>最新新闻 ${esc(nw[0])}</span>${esc(nw[2])}</p>` : ""}
    <div class="go"><a href="${esc(c.path)}" data-view="graph">产业链图谱 →</a><a href="${esc(c.path)}" data-view="price">行情与新闻 →</a>${last ? `<span class="upd">价格截至 ${esc(last.date)}</span>` : ""}</div>
  </article>`;
}

function render() {
  charts.forEach(x => x.dispose()); charts = [];
  document.querySelectorAll("#range button").forEach(b => b.classList.toggle("on", +b.dataset.y === years));
  $("#grid").innerHTML = data.map(card).join("") + `<article class="card add"><h2>更多品种</h2><p>铁矿石、铝、天然气、棕榈油……复制一个现有图谱文件夹、换上数据，再在 <code>commodities.js</code> 加一行，这里就会多一张卡片。</p></article>`;
  const C = { ink: css("--ink"), ink2: css("--ink2"), line: css("--line"), panel: css("--panel"), p1: css("--p1") };
  data.forEach(d => {
    if (!d.weekly.length) return;
    const el = document.getElementById("mini-" + d.c.id);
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
$("#range").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; years = +b.dataset.y; store.set("years", String(years)); render(); });
window.addEventListener("resize", () => charts.forEach(x => x.resize()));
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);

// 依次加载各品种的价格文件（file:// 本地打开也能用）
const script = src => new Promise(res => { const s = document.createElement("script"); s.src = src; s.onload = s.onerror = () => res(); document.head.appendChild(s); });
const load = c => { window[c.ns] = window[c.ns] || {}; return Promise.all([c.prices, ...(c.news || [])].map(script)); };
Promise.all(LIST.map(load)).then(() => { data = LIST.map(prepare); render(); });
})();
