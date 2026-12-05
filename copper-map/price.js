// 行情与新闻 —— 价格走势（统一换算成 美元/吨）+ 新闻标记 + 价差。数据在 data/prices.js 和 data/news.js。
// 和橡胶版同一套逻辑，但不写死品种：主线、价差、文字说明都由 data/prices.js 里的 priceSeries / priceSpread / priceText 决定。
window.CuPrice = (() => {
const R = window.CU || {};
// 价格单位：meta.js 的 priceUnit（默认 美元/吨；原油为 美元/桶）
const PU = R.priceUnit || "美元/吨", PUC = PU.replace("美元", "元");
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const num = v => v == null || !isFinite(v) ? "–" : Math.round(v).toLocaleString("zh-CN");
const store = { get(k, d) { try { return localStorage.getItem("copper." + k) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem("copper." + k, v); } catch {} } };
// 换算方式：值 → 美元/吨
//   cny_vat9 / cny_vat13：国内含税价（元/吨），去 9% / 13% 增值税后 ÷ 美元兑人民币
//   cny：不含税人民币价 ÷ 汇率；usc_bu：美分/蒲式耳（大豆 1 吨 = 36.7437 蒲式耳）；usc_lb：美分/磅；usd_st：美元/短吨；usd：已是美元/吨
const BU_PER_T = 36.7437, LB_PER_T = 2204.62, ST_PER_T = 1.10231;
const VAT = { cny_vat9: 1.09, cny_vat13: 1.13, cny_vat: 1.13 };
const CONV_TXT = { cny_vat9: "元/吨 ÷ 1.09（去 9% 增值税）÷ 美元兑人民币", cny_vat13: "元/吨 ÷ 1.13（去 13% 增值税）÷ 美元兑人民币", cny_vat: "元/吨 ÷ 1.13 ÷ 美元兑人民币", cny: PUC + " ÷ 美元兑人民币",
  usc_bu: "美分/蒲式耳 × 36.74 ÷ 100", usc_lb: "美分/磅 × 2204.6 ÷ 100", usd_st: "美元/短吨 × 1.102", usd_gal: "美元/加仑 × 42", usd: PU };

const series = (R.priceSeries || []).map(r => ({ id: r[0], name: r[1], unit: r[2], conv: r[3], role: r[4] === true ? "主线" : r[4] || "隐藏", main: r[4] === true || r[4] === "主线", src: r[5] || "" }));
const mainS = series.find(s => s.main) || series[0] || { id: "", name: "" };
const T = Object.assign({ mainLabel: mainS.name, taxToggle: false, freqNote: "" }, R.priceText || {});
// 价差：一条 { id, name, axis, legs: [[序列id, 系数], ...], note } 或多条组成的数组，美元/吨，画在下方同一张小图里
const SPS = (Array.isArray(R.priceSpread) ? R.priceSpread : R.priceSpread ? [R.priceSpread] : []).filter(x => x && Array.isArray(x.legs));
const SP = SPS[0] || null;
const m = SPS.length;
const raw = (R.prices || []).filter(r => Array.isArray(r) && /^\d{4}-\d{2}-\d{2}$/.test(r[0])).sort((a, b) => a[0] < b[0] ? -1 : 1);
const hide = new Set(R.newsHide || []);
const news = [...(R.news || []).map(r => [...r.slice(0, 6), "", false]), ...(R.newsAuto || []).map(r => [...r.slice(0, 7), true])]
  .filter(r => Array.isArray(r) && /^\d{4}-\d{2}-\d{2}$/.test(r[0]) && !hide.has(r[2]))
  .map((r, i) => ({ i, date: r[0], cat: r[1] || "", title: r[2] || "", sum: r[3] || "", link: r[4] || "", nodes: String(r[5] || "").split(/[,，\s]+/).filter(Boolean), src: r[6] || "", auto: r[7] }))
  .sort((a, b) => a.date < b.date ? -1 : 1);
const n = series.length, fxList = R.priceFx || ["CNY"];
const iCNY = 1 + n + fxList.indexOf("CNY");

let catF = "全部";
const shown = () => news.filter(e => catF === "全部" || e.cat === catF);
let freq = store.get("priceFreq", "W"), withTax = T.taxToggle && store.get("priceTax", "0") === "1", selNews = null, chart = null, C = {};

function toUsd(r) {
  const cny = r[iCNY];
  return series.map((s, k) => {
    const v = r[1 + k];
    if (v == null) return null;
    switch (s.conv) {
      case "cny_vat": case "cny_vat9": case "cny_vat13": return cny ? v / (withTax ? 1 : VAT[s.conv]) / cny : null;
      case "cny": return cny ? v / cny : null;
      case "usc_bu": return v * BU_PER_T / 100;
      case "usc_lb": return v * LB_PER_T / 100;
      case "usd_st": return v * ST_PER_T;
      case "usd_gal": return v * 42;   // 美元/加仑 → 美元/桶（1 桶 = 42 加仑）
      default: return v;
    }
  });
}
const idx = id => series.findIndex(s => s.id === id);
const spreadOne = (sp, v) => { let t = 0; for (const [id, w] of sp.legs) { const x = v[idx(id)]; if (x == null) return null; t += w * x; } return t; };
const spreadsOf = v => SPS.map(sp => spreadOne(sp, v));

const isoWeek = d => { const t = new Date(d + "T00:00:00Z"); const day = (t.getUTCDay() + 6) % 7; t.setUTCDate(t.getUTCDate() - day + 3); const y = t.getUTCFullYear(); const w = 1 + Math.round((t - Date.UTC(y, 0, 4)) / 864e5 / 7 - ((new Date(Date.UTC(y, 0, 4)).getUTCDay() + 6) % 7 - 3) / 7); return y + "-W" + String(w).padStart(2, "0"); };
function bucketed() {
  const daily = raw.map(r => ({ date: r[0], v: toUsd(r) })).map(p => ({ ...p, sp: spreadsOf(p.v) }));
  if (freq === "D") return daily;
  const key = freq === "W" ? (d => isoWeek(d)) : (d => d.slice(0, 7));
  const out = []; let cur = null;
  daily.forEach(p => {
    const k = key(p.date);
    if (!cur || cur.k !== k) { cur = { k, date: p.date, sum: Array(n + m).fill(0), cnt: Array(n + m).fill(0) }; out.push(cur); }
    cur.date = p.date; [...p.v, ...p.sp].forEach((v, j) => { if (v != null) { cur.sum[j] += v; cur.cnt[j]++; } });
  });
  return out.map(b => { const a = b.sum.map((s, j) => b.cnt[j] ? s / b.cnt[j] : null); return { date: b.date, label: b.k, v: a.slice(0, n), sp: a.slice(n) }; });
}

let probe = null;
const css = k => { if (!probe) { probe = document.createElement("i"); probe.hidden = true; document.body.appendChild(probe); } probe.style.color = `var(${k})`; return getComputedStyle(probe).color; };
const pal = () => ["--p1", "--p2", "--p3", "--p4", "--p5", "--p6"].map(css);
const sgnPct = d => d == null ? "–" : (d > 0 ? "+" : d < 0 ? "−" : "") + (Math.abs(d) * 100).toFixed(1) + "%";

function kpis(pts) {
  const last = pts[pts.length - 1], prev = pts[pts.length - 2];
  if (!last) return "";
  const P = pal(), per = freq === "D" ? "日" : freq === "W" ? "周" : "月";
  const cards = series.map((s, j) => ({ s, j })).filter(x => x.s.main || x.s.role === "卡片");
  return `<div class="pk">${cards.map(({ s, j }) => {
    const v = last.v[j], p = prev && prev.v[j], d = v != null && p ? v / p - 1 : null;
    return `<div class="pki${s.main ? " pmain" : ""}">${s.main ? `<span class="sw" style="background:${P[0]};height:4px"></span>` : ""}<div class="k">${esc(s.name)}${/^cny_vat/.test(s.conv) && withTax ? "（含税）" : ""}</div><div class="v">${num(v)}<small>${PU}</small></div><div class="d">较上${per} <b>${sgnPct(d)}</b></div></div>`;
  }).join("")}${SPS.map((S, q) => { const v = last.sp[q], pv = prev && prev.sp[q], cny = raw[raw.length - 1][iCNY];
    return `<div class="pki"><div class="k">${esc(S.name)}</div><div class="v">${num(v)}<small>${PU}${cny ? " ≈ " + num(v * cny) + " " + PUC : ""}</small></div><div class="d">较上${per} <b>${v == null || pv == null ? "–" : (v - pv > 0 ? "+" : v - pv < 0 ? "−" : "") + num(Math.abs(v - pv))}</b> ${PU}</div></div>`; }).join("")}</div>`;
}

function render() {
  C = { ink: css("--ink"), ink2: css("--ink2"), line: css("--line"), panel: css("--panel"), bg: css("--bg"), sel: css("--ink") };
  const box = $("#price");
  if (chart) { chart.dispose(); chart = null; }
  if (!raw.length) { box.innerHTML = `<p class="empty">还没有价格数据：运行 <code>scripts/update_prices.py</code>（或等每日自动更新）后刷新。</p>`; return; }
  const pts = bucketed();
  const seg = (name, opts, cur) => `<span class="seg2" data-k="${name}">${opts.map(([v, t]) => `<button data-v="${v}" class="${v === cur ? "on" : ""}">${t}</button>`).join("")}</span>`;
  box.innerHTML = (R.pricesIsSample ? `<div class="warn" style="margin:0 0 10px">⚠ 当前价格是<b>示意数据</b>，接入真实数据前不要据此判断行情。</div>` : "")
    + `<div class="flowbar">${seg("freq", [["D", "日"], ["W", "周"], ["M", "月"]], freq)}${T.taxToggle ? seg("tax", [["0", "国内价去税"], ["1", "国内价含税"]], withTax ? "1" : "0") : ""}<span>统一换算为 ${PU} · 周度、月度为当期均值 · 粗线 = ${esc(T.mainLabel)} · 其他市场默认隐藏，点图例可打开 · ▼ = 新闻事件，点击查看</span></div>`
    + kpis(pts) + `<div id="pchart" class="pchart${SP ? "" : " nospread"}"></div>`
    + `<p class="cnote">换算：${series.map(s => esc(s.id) + " " + (CONV_TXT[s.conv] || "")).join("；")}。${SPS.map(S => esc(S.note || "")).join("")}来源：${series.map(s => esc(s.name) + " — " + esc(s.src)).join("；")}；汇率为欧洲央行参考汇率。</p>`;

  const P = pal();
  const lines = series.map((s, j) => ({ s, j })).filter(x => x.s.role !== "价差").map(({ s, j }) => ({
    name: s.name, type: "line", xAxisIndex: 0, yAxisIndex: 0, showSymbol: false, connectNulls: true, z: s.main ? 5 : 3,
    data: pts.map(p => [p.date, p.v[j] == null ? null : Math.round(p.v[j])]),
    lineStyle: { width: s.main ? 3.5 : 1.5, color: P[j % P.length] }, itemStyle: { color: P[j % P.length] },
    emphasis: { focus: "series" }, endLabel: { show: true, formatter: s.id, color: C.ink2, fontSize: 11 }
  }));
  const SC = [C.ink, P[1], P[2], P[3]];
  const spreads = SPS.map((S, q) => ({
    name: S.name, type: "line", xAxisIndex: 2, yAxisIndex: 2, showSymbol: false, connectNulls: true,
    data: pts.map(p => [p.date, p.sp[q] == null ? null : Math.round(p.sp[q])]),
    lineStyle: { width: 1.5, color: SC[q % SC.length] }, itemStyle: { color: SC[q % SC.length] },
    areaStyle: m === 1 ? { opacity: 0.06, color: C.ink } : undefined,
    markLine: q === 0 && SPS.some(x => x.zeroLine) ? { silent: true, symbol: "none", lineStyle: { color: C.ink2, type: "dashed" }, label: { show: false }, data: [{ yAxis: 0 }] } : undefined,
    endLabel: { show: true, formatter: S.id || "价差", color: C.ink2, fontSize: 11 }
  }));
  const first = pts[0].date, last = pts[pts.length - 1].date;
  const newsPts = shown().filter(e => e.date >= first && e.date <= last).map(e => ({
    value: [e.date, 0], id: e.i, symbol: "triangle", symbolRotate: 180,
    symbolSize: selNews === e.i ? 20 : 13, itemStyle: { color: selNews === e.i ? C.sel : C.ink2, borderColor: C.panel, borderWidth: 2 }
  }));
  const axis = (gi, show) => ({ type: "time", gridIndex: gi, min: first, max: last, axisLabel: { show, color: C.ink2, fontSize: 11 }, axisTick: { show: false }, axisLine: { lineStyle: { color: C.line } }, splitLine: { show: false } });
  const yax = (gi, name) => ({ type: "value", gridIndex: gi, scale: true, name, nameTextStyle: { color: C.ink2, fontSize: 11, align: "left" }, splitLine: { lineStyle: { color: C.line } }, axisLabel: { color: C.ink2, fontSize: 11 } });
  const grids = SP
    ? [{ left: 56, right: 70, top: 34, height: "52%" }, { left: 56, right: 70, top: "61%", height: 22 }, { left: 56, right: 70, top: "70%", bottom: 56 }]
    : [{ left: 56, right: 70, top: 34, bottom: 104 }, { left: 56, right: 70, bottom: 58, height: 22 }];
  chart = echarts.init($("#pchart"));
  chart.setOption({
    animation: false,
    legend: [{ top: 0, left: 0, data: lines.map(l => l.name), selected: Object.fromEntries(series.filter(s => s.role !== "价差").map(s => [s.name, s.main || s.role === "显示"])), itemWidth: 18, itemHeight: 3, textStyle: { color: C.ink2, fontSize: 12 } },
      ...(m > 1 ? [{ top: "66%", left: 56, data: SPS.map(S => S.name), formatter: nm => nm + "（" + PU + "）", itemWidth: 18, itemHeight: 3, textStyle: { color: C.ink2, fontSize: 11 } }] : [])],
    axisPointer: { link: [{ xAxisIndex: "all" }] },
    tooltip: { trigger: "axis", confine: true, backgroundColor: C.panel, borderColor: C.line, textStyle: { color: C.ink, fontSize: 12 },
      formatter: ps => {
        const ls = ps.filter(p => p.seriesName !== "新闻");
        if (!ls.length) return "";
        const d = ls[0].value[0];
        const ev = news.filter(e => sameBucket(e.date, d, pts));
        return `<b>${esc(freq === "D" ? d : (pts.find(p => p.date === d) || {}).label || d)}</b>` + ls.map(p => `<br>${p.marker}${esc(p.seriesName)}：<b>${num(p.value[1])}</b> ${PU}`).join("")
          + ev.map(e => `<br>▼ ${esc(e.date)} ${esc(e.title)}`).join("");
      } },
    grid: grids,
    xAxis: SP ? [axis(0, false), axis(1, false), axis(2, true)] : [axis(0, true), axis(1, false)],
    yAxis: [yax(0, ""), { type: "value", gridIndex: 1, min: -1, max: 1, show: false }, ...(SP ? [yax(2, m === 1 ? (SP.axis || SP.name) : "")] : [])],
    dataZoom: [{ type: "inside", xAxisIndex: SP ? [0, 1, 2] : [0, 1], startValue: zoomStart(first, last) }, { type: "slider", xAxisIndex: SP ? [0, 1, 2] : [0, 1], startValue: zoomStart(first, last), height: 18, bottom: 10, borderColor: C.line, textStyle: { color: C.ink2, fontSize: 11 } }],
    series: [...lines,
      { name: "新闻", type: "scatter", xAxisIndex: 1, yAxisIndex: 1, data: newsPts, cursor: "pointer", tooltip: { trigger: "item", formatter: p => { const e = news.find(x => x.i === p.data.id); return `${esc(e.date)} · ${esc(e.cat)}<br><b>${esc(e.title)}</b><br><span style="color:${C.ink2}">点击查看</span>`; } } },
      ...spreads],
    graphic: [{ type: "text", left: 8, ...(SP ? { top: "61%" } : { bottom: 62 }), style: { text: "新闻 ▼", fill: C.ink2, fontSize: 11 } }]
  });
  chart.on("click", p => { if (p.seriesName === "新闻") pick(p.data.id); });
}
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
  if (g) { selNews = +g.dataset.goto; window.dispatchEvent(new CustomEvent("copper:view", { detail: "price" })); }
});

// 图谱顶部关键数字里的格子：主线最新价、价差（点击进入行情页）
function kpiTiles() {
  if (!raw.length) return "";
  const last = raw[raw.length - 1], prev = raw[Math.max(0, raw.length - 6)];
  const a = toUsd(last), b = toUsd(prev), im = idx(mainS.id);
  const ch = (x, y) => x != null && y ? sgnPct(x / y - 1) : "–";
  const tag = R.pricesIsSample ? "（示意）" : "";
  let h = `<div class="kpi go" title="查看行情与新闻"><div class="k">${esc(T.kpiLabel || mainS.name)}${tag}</div><div class="v">${num(a[im])}<small>${PU}</small></div><div class="d">${esc(last[0])} · 近一周 ${ch(a[im], b[im])}</div></div>`;
  spreadsOf(a).forEach((sp, q) => { const S = SPS[q]; if (sp != null) h += `<div class="kpi go" title="查看行情与新闻"><div class="k">${esc(S.kpiLabel || S.name)}${tag}</div><div class="v">${num(sp)}<small>${PU}</small></div><div class="d">${esc(S.kpiNote || "")}</div></div>`; });
  return h;
}
return { render, detail, nodeBlock, kpiTiles, resize: () => chart && chart.resize(), has: () => raw.length > 0 };
})();
