// 供需图谱共用主程序（所有品种共用）。一般不需要改这里，改各品种 data/ 下的数据文件即可。
// 品种由页面 <html data-ns="…" data-key="…"> 指定：ns = 数据文件用的全局变量名，key = 本地保存设置用的前缀。
{
const NS = document.documentElement.dataset.ns, KEY = document.documentElement.dataset.key || String(NS).toLowerCase();
const R = window[NS] || {};
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt = v => v == null || isNaN(v) ? "–" : (Math.round(v * 10) / 10).toLocaleString("zh-CN");
const sgn = v => v == null ? "–" : (v > 0.05 ? "+" : v < -0.05 ? "−" : "") + fmt(Math.abs(v));
const pct = v => v == null || !isFinite(v) ? "–" : (v > 0.0005 ? "+" : v < -0.0005 ? "−" : "") + (Math.abs(v) * 100).toFixed(1) + "%";
const unit = R.unit || "万吨";

// ---------- 读入与校验数据 ----------
const warnings = [];
const periods = R.periods || [];
const layers = R.layers || [];
const nodes = (R.nodes || []).map((r, i) => {
  const [id, name, layer, note] = r;
  if (!layers.includes(layer)) warnings.push(`nodes.js 第 ${i + 1} 行「${id}」的环节「${layer}」不在 meta.js 的 layers 里`);
  return { id, name: name || id, layer, li: Math.max(0, layers.indexOf(layer)), note: note || "" };
});
const byId = Object.fromEntries(nodes.map(n => [n.id, n]));
if (Object.keys(byId).length !== nodes.length) warnings.push("nodes.js 里有重复的节点 id");
const rowVals = (r, start, file, i) => {
  const vals = periods.map((_, k) => r[start + k]);
  vals.forEach((v, k) => { if (v != null && typeof v !== "number") warnings.push(`${file} 第 ${i + 1} 行第 ${start + k + 1} 列不是数字：${v}`); });
  return vals;
};
const flows = (R.flows || []).map((r, i) => {
  [r[0], r[1]].forEach(id => { if (!byId[id]) warnings.push(`flows.js 第 ${i + 1} 行引用了不存在的节点「${id}」`); });
  if (r[0] === r[1]) warnings.push(`flows.js 第 ${i + 1} 行起点和终点相同`);
  return { from: r[0], to: r[1], vals: rowVals(r, 2, "flows.js", i) };
}).filter(f => byId[f.from] && byId[f.to] && f.from !== f.to);
const KEYS = { "产量": "prod", "消费": "cons", "库存": "inv", "供应": "supOv", "需求": "demOv", "开工率": "util" };
const metrics = (R.metrics || []).map((r, i) => {
  if (!byId[r[0]]) warnings.push(`metrics.js 第 ${i + 1} 行引用了不存在的节点「${r[0]}」`);
  if (!KEYS[r[1]]) warnings.push(`metrics.js 第 ${i + 1} 行的指标「${r[1]}」无法识别（可用：${Object.keys(KEYS).join("、")}）`);
  return { id: r[0], key: KEYS[r[1]], label: r[1], vals: rowVals(r, 2, "metrics.js", i), note: r[2 + periods.length] || "" };
}).filter(m => byId[m.id] && m.key);
const companies = (R.companies || []).map((r, i) => {
  if (!byId[r[0]]) warnings.push(`companies.js 第 ${i + 1} 行引用了不存在的节点「${r[0]}」`);
  return { id: r[0], name: r[1] || "", role: r[2] || "", vals: rowVals(r, 3, "companies.js", i), note: r[3 + periods.length] || "" };
}).filter(c => byId[c.id]);
const minShare = R.companyMinShare ?? 10;
const LEVELS = ["停", "低", "中", "旺"];
const calendar = Object.fromEntries((R.calendar || []).map((r, i) => {
  if (!byId[r[0]]) warnings.push(`calendar.js 第 ${i + 1} 行引用了不存在的节点「${r[0]}」`);
  const months = r.slice(1, 13);
  months.forEach((m, k) => { if (!LEVELS.includes(m)) warnings.push(`calendar.js 第 ${i + 1} 行 ${k + 1} 月的代码「${m}」无法识别（可用：停/低/中/旺）`); });
  return [r[0], { months, updated: r[13] || "", note: r[14] || "" }];
}));
const capacity = (R.capacity || []).map((r, i) => {
  if (!byId[r[0]]) warnings.push(`capacity.js 第 ${i + 1} 行引用了不存在的节点「${r[0]}」`);
  return { id: r[0], name: r[1], co: r[2], add: r[3], unit: r[4] || "", start: r[5] || "", end: r[6] || "", prog: Math.max(0, Math.min(100, +r[7] || 0)), note: r[8] || "" };
}).filter(c => byId[c.id]);
const EXIT_TYPES = R.exitTypes || ["关厂", "停线", "改种", "弃耕", "拟建取消"];   // meta.js 可改（如橡胶：砍伐改种、弃割）
const exits = (R.exits || []).map((r, i) => {
  if (!byId[r[0]]) warnings.push(`exits.js 第 ${i + 1} 行引用了不存在的节点「${r[0]}」`);
  if (r[7] && !EXIT_TYPES.includes(r[7])) warnings.push(`exits.js 第 ${i + 1} 行的类型「${r[7]}」无法识别（可用：${EXIT_TYPES.join("、")}）`);
  return { id: r[0], name: r[1], co: r[2], cut: r[3], unit: r[4] || "", ann: r[5] || "", end: r[6] || "", type: r[7] || "关厂", note: r[8] || "" };
}).filter(c => byId[c.id]);
const today = new Date().toISOString().slice(0, 10);
// 净变化：窗口内（近 N 个月投产/退出，以及未来）的新增 − 退出，按单位分别合计；拟建取消不计入
const capFrom = (() => { const d = new Date(); d.setMonth(d.getMonth() - (R.capacityWindowMonths ?? 24)); return d.toISOString().slice(0, 7); })();
const inWin = d => !d || String(d).slice(0, 7) >= capFrom;
// 退出完成日期只写到月（YYYY-MM）时，当月仍算「退出中」，下个月起算「已退出」；只写年份同理
const exitDone = e => { if (!e.end) return false; const d = String(e.end).slice(0, 10); return d.length < 10 ? d < today.slice(0, d.length) : d <= today; };
// 计入净变化：在建（未投产）的全部计入，已投产的只计窗口内；退出中的全部计入，已退出的只计窗口内；拟建取消不计入
const inNet = c => c.prog < 100 || inWin(c.end);
const exNet = e => e.type !== "拟建取消" && (!exitDone(e) || inWin(e.end));
function capNet(id) {
  const m = {};
  const get = u => m[u] || (m[u] = { add: 0, cut: 0 });
  capacity.filter(c => c.id === id && inNet(c)).forEach(c => get(c.unit).add += +c.add || 0);
  exits.filter(e => e.id === id && exNet(e)).forEach(e => get(e.unit).cut += +e.cut || 0);
  return Object.entries(m).map(([unit, v]) => ({ unit, add: v.add, cut: v.cut, net: v.add - v.cut }));
}
const netSgn = v => (v > 0 ? "+" : v < 0 ? "−" : "") + fmt(Math.abs(v));
const thisMonth = new Date().getMonth();
const SEV = { "高": 3, "中": 2, "低": 1 };
const demandMin = SEV[R.demandAlertMinLevel] || 2;
const alerts = (R.alerts || []).map((r, i) => {
  const side = r[0] === "需求" ? "需求" : "供给";
  r = r.slice(1);
  const ids = String(r[2] || "").split(/[,，\s]+/).filter(Boolean);
  ids.forEach(id => { if (!byId[id]) warnings.push(`alerts.js 第 ${i + 1} 行引用了不存在的节点「${id}」`); });
  if (!SEV[r[1]]) warnings.push(`alerts.js 第 ${i + 1} 行的级别「${r[1]}」应为 高/中/低`);
  const start = r[5] || "", end = r[6] || "";
  const status = start && today < start ? "未开始" : end && today > end ? "已结束" : "生效中";
  return { side, type: r[0] || "其他", sev: r[1], sv: SEV[r[1]] || 0, ids: ids.filter(id => byId[id]), area: r[3] || "", title: r[4] || "", start, end, impact: r[7] || "", src: r[8] || "", status };
}).filter(a => a.side === "供给" || a.sv >= demandMin).sort((a, b) => (a.status === "已结束") - (b.status === "已结束") || b.sv - a.sv || (a.start < b.start ? 1 : -1));
const nodeAlerts = id => alerts.filter(a => a.status !== "已结束" && a.ids.includes(id));
// 周度数据
const wSeries = (R.weeklySeries || []).map((r, i) => {
  if (r[4] && !byId[r[4]]) warnings.push(`weekly.js 指标第 ${i + 1} 行引用了不存在的节点「${r[4]}」`);
  if (r[2] !== "流量" && r[2] !== "存量") warnings.push(`weekly.js 指标「${r[1]}」的类型应为 流量 或 存量`);
  return { id: r[0], name: r[1], flow: r[2] === "流量", unit: r[3] || "", node: byId[r[4]] ? r[4] : null, note: r[5] || "" };
});
const wRows = (R.weekly || []).map((r, i) => {
  const m = /^(\d{4})-W(\d{1,2})$/.exec(r[0] || "");
  if (!m) { warnings.push(`weekly.js 第 ${i + 1} 行的周「${r[0]}」格式应为 2026-W48`); return null; }
  const n = wSeries.length, extra = typeof r[r.length - 1] === "string" ? 1 : 0;
  if (r.length - 1 - extra !== n) warnings.push(`weekly.js ${r[0]} 有 ${r.length - 1 - extra} 个数，指标有 ${n} 个`);
  return { key: r[0], y: +m[1], w: +m[2], vals: r.slice(1, 1 + n), src: extra ? r[r.length - 1] : "" };
}).filter(Boolean).sort((a, b) => a.y - b.y || a.w - b.w);
const wStat = wSeries.map((sr, j) => {
  const byY = {};
  wRows.forEach(r => { const v = r.vals[j]; if (v != null) (byY[r.y] = byY[r.y] || [])[r.w] = v; });
  const rows = wRows.filter(r => r.vals[j] != null);
  const last = rows[rows.length - 1]; if (!last) return { sr, empty: true };
  let prev = rows[rows.length - 2];
  if (prev && (last.y * 53 + last.w) - (prev.y * 53 + prev.w) > 8) prev = null;   // 相隔超过 8 周不算「较上次」
  const v = last.vals[j], y = last.y, w = last.w;
  const ly = (byY[y - 1] || [])[w];
  const sumTo = (yy, ww) => { const a = byY[yy]; if (!a) return null; let t = 0; for (let k = 1; k <= ww; k++) t += a[k] || 0; return t; };
  const cum = yy => { const a = byY[yy] || []; let t = 0; return Array.from({ length: 53 }, (_, k) => a[k + 1] == null ? (yy === y && k + 1 > w ? null : t) : (t += a[k + 1])); };
  return { sr, y, w, key: last.key, src: last.src, prevKey: prev ? prev.key : null, v, wow: prev ? v - prev.vals[j] : null, yoy: ly ? v / ly - 1 : null, ly,
    ytd: sumTo(y, w), ytdPrev: byY[y - 1] ? sumTo(y - 1, w) : null, byY, cum };
});

if (warnings.length) {
  const w = $("#warn"); w.hidden = false;
  w.innerHTML = "<b>数据检查发现问题：</b><ul>" + warnings.slice(0, 12).map(x => "<li>" + esc(x) + "</li>").join("") + "</ul>";
}

const periodDays = p => /^\d{4}-\d{1,2}$/.test(p) ? 30.4 : /Q\d/i.test(p) ? 91.3 : /H\d/i.test(p) ? 182.5 : 365;

// ---------- 流向口径：贸易数据（UN Comtrade）或模型估算 ----------
const T = R.trade && Array.isArray(R.trade.imports) ? R.trade : null;
// 期间 → 贸易年份：meta.js 里 tradeYearMap 可指定（如 2024/25 → 2025），否则按期间开头的年份
const tradeYear = p => { if (!T) return undefined; const y = (R.tradeYearMap || {})[p]; return y ? (T.years || []).find(x => x === y) : (T.years || []).find(x => String(p).startsWith(x)); };
// 产区的「本国消费」流向哪个消费地节点
const HOME = R.homeConsumer || { TH: "SEA", ID: "SEA", VN: "SEA", MY: "SEA", CNP: "CN", INP: "IN", CI: "ROW", OTP: "ROW" };
const mval = (id, key, k) => { const m = metrics.find(x => x.id === id && x.key === key); return m ? m.vals[k] : null; };
const modelFlows = k => flows.map(f => ({ from: f.from, to: f.to, v: f.vals[k] })).filter(f => f.v > 0);
const tradeNotes = {};
function tradeFlows(k) {
  const y = tradeYear(periods[k]); if (!y) return null;
  if (R.tradeMode === "share") return tradeShareFlows(k, y);
  const notes = tradeNotes[k] = [];
  const producers = nodes.filter(n => n.li === 0).map(n => n.id);
  const consumers = nodes.filter(n => n.li === 2).map(n => n.id);
  const prod = Object.fromEntries(producers.map(id => [id, mval(id, "prod", k) || 0]));
  const agg = {};
  T.imports.filter(r => r[0] === y && byId[r[1]] && byId[r[2]]).forEach(r => { const key = r[1] + ">" + r[2]; agg[key] = (agg[key] || 0) + (+r[3] || 0); });
  // 某产区被报告的出口超过其产量（多为转口，如越南转口柬埔寨、老挝胶），超出部分改记为「其他产区」
  const sent = {};
  Object.entries(agg).forEach(([key, v]) => { const a = key.split(">")[0]; sent[a] = (sent[a] || 0) + v; });
  producers.forEach(a => {
    if (a === "OTP" || !(sent[a] > prod[a]) || !prod[a]) return;
    const f = prod[a] / sent[a];
    notes.push(`${byId[a].name}被报告的出口 ${fmt(sent[a])} 超过产量 ${fmt(prod[a])}，超出部分视为转口，记入其他产区`);
    Object.keys(agg).filter(key => key.startsWith(a + ">")).forEach(key => {
      const d = key.split(">")[1], moved = agg[key] * (1 - f);
      agg[key] -= moved; agg["OTP>" + d] = (agg["OTP>" + d] || 0) + moved;
    });
  });
  const out = [], used = {};
  const add = (a, b, v) => { if (!(v > 0.005)) return; out.push({ from: a, to: b, v }); used[a] = (used[a] || 0) + v; };
  Object.entries(agg).forEach(([key, v]) => { const [a, b] = key.split(">"); add(a, b, v); });
  // 本国消费 = 产量 − 出口（取出口国报告值，没有就用上面已分配的量）
  const exp = {}; (T.exports || []).filter(r => r[0] === y).forEach(r => exp[r[1]] = (exp[r[1]] || 0) + (+r[2] || 0));
  producers.forEach(a => {
    const home = HOME[a]; if (!home || !byId[home]) return;
    const rest = Math.max(0, prod[a] - (used[a] || 0));
    add(a, home, Math.min(rest, Math.max(0, prod[a] - (exp[a] ?? used[a] ?? 0))));
  });
  // 当年没有报告进口的消费地：按其消费量，从各产区尚未分配的量里按比例补齐
  const cov = new Set(T.coverage && T.coverage[y] || []);
  const rem = () => Object.fromEntries(producers.map(a => [a, Math.max(0, prod[a] - (used[a] || 0))]));
  consumers.filter(c => c !== "ROW" && !cov.has(c)).forEach(c => {
    const need = mval(c, "demOv", k) ?? mval(c, "cons", k) ?? 0; if (!need) return;
    const r = rem(), tot = Object.values(r).reduce((x, v) => x + v, 0); if (!tot) return;
    notes.push(`${byId[c].name} ${y} 年没有进口报告，按消费量从各产区按比例补齐`);
    producers.forEach(a => add(a, c, need * r[a] / tot));
  });
  // 剩余（出口到未单列国家）记入其他地区
  const r = rem(); producers.forEach(a => add(a, "ROW", r[a]));
  // 消费地 → 终端沿用模型估算
  modelFlows(k).filter(f => byId[f.from].li === 2).forEach(f => out.push(f));
  return out;
}
// 比例口径（大豆、铜用）：各产区出口量用年度平衡表（模型流向里 产区 → 出口节点 的量），
// 去向按 UN Comtrade 当年各进口国报告的「从该产区进口」比例分配；出口国报告总量多出的部分记入「其他地区」。
// 本国使用沿用模型流向。这样不会把日历年贸易量和市场年度产量直接相减。
function tradeShareFlows(k, y) {
  const notes = tradeNotes[k] = [];
  const mf = modelFlows(k), EX = R.tradeExportNode || "EXP";
  const producers = nodes.filter(n => n.li === 0).map(n => n.id);
  // 去向比例：优先用出口国报告的分目的地出口（exportsTo），没有时用进口国报告（imports）
  // 出口国自己没报告分目的地的（如俄罗斯、伊朗），改用进口国报告的「从该产区进口」比例
  const agg = {}, useX = (T.exportsTo || []).some(r => r[0] === y), fromImp = [];
  if (useX) T.exportsTo.filter(r => r[0] === y && byId[r[1]] && byId[r[2]]).forEach(r => { const a = agg[r[1]] || (agg[r[1]] = {}); a[r[2]] = (a[r[2]] || 0) + (+r[3] || 0); });
  (T.imports || []).filter(r => r[0] === y && byId[r[1]] && byId[r[2]] && (!useX || !agg[r[1]] || fromImp.includes(r[1]))).forEach(r => { if (!agg[r[1]]) fromImp.push(r[1]); const a = agg[r[1]] || (agg[r[1]] = {}); a[r[2]] = (a[r[2]] || 0) + (+r[3] || 0); });
  const rep = {}; (T.exports || []).filter(r => r[0] === y).forEach(r => rep[r[1]] = (rep[r[1]] || 0) + (+r[2] || 0));
  const out = [];
  const add = (a, b, v) => { if (v > 0.005) out.push({ from: a, to: b, v }); };
  // 本国使用：把模型里「本国使用」节点流向各消费地的量，先分给以该地为本国的产区，剩下的由其余产区（其他产区等）按剩余量分担
  // 按中间节点分别记账：只有流入某个中间节点（如「本国使用」「再生铜」）的产区，才分担它的流出
  const left = {};
  mf.filter(f => byId[f.from].li === 0 && f.to !== EX).forEach(f => { left[f.from + ">" + f.to] = (left[f.from + ">" + f.to] || 0) + f.v; });
  mf.filter(f => byId[f.from].li === 1 && f.from !== EX).forEach(f => {
    let need = f.v;
    const take = p => { const k = p + ">" + f.from, v = Math.min(need, left[k] || 0); if (v > 0) { add(p, f.to, v); left[k] -= v; need -= v; } };
    producers.filter(p => HOME[p] === f.to).forEach(take);
    producers.filter(p => !HOME[p] || HOME[p] === "ROW").forEach(take);
  });
  const EXv = p => mf.filter(f => f.from === p && f.to === EX).reduce((t, f) => t + f.v, 0);
  // tradeShareFromImports（如原油的「其他产区」）：汇总节点的出口国报告不全，改用各进口国报告的「从这些国家进口」的量，直接按量分配，剩余记入其他地区
  (R.tradeShareFromImports || []).forEach(p => {
    const a = agg[p] = {};
    (T.imports || []).filter(r => r[0] === y && r[1] === p && byId[r[2]]).forEach(r => a[r[2]] = (a[r[2]] || 0) + (+r[3] || 0));
    // tradeOverrideRelabel：人工指定去向的产区（如伊朗），在进口国报告里记在这个汇总节点下（如马来西亚转口），先扣掉，避免重复
    Object.entries(R.tradeOverrideRelabel || {}).filter(([, to]) => to === p).forEach(([q]) => {
      const E = EXv(q); Object.entries((R.tradeShareOverride || {})[q] || {}).forEach(([c, sh]) => { if (a[c] != null) a[c] = Math.max(0, a[c] - E * sh); });
    });
  });
  producers.forEach(p => {
    const E = EXv(p);
    if (!E) return;
    if ((R.tradeShareOverride || {})[p]) { Object.entries(R.tradeShareOverride[p]).forEach(([c, sh]) => add(p, c, E * sh)); return; }   // meta.js 里人工指定去向比例的产区
    const d = agg[p] || {}, listed = Object.values(d).reduce((t, v) => t + v, 0);
    const base = (R.tradeShareFromImports || []).includes(p) ? Math.max(listed, E) : Math.max(listed, rep[p] || 0);
    // tradeSharePartial（如原油）：贸易数据只覆盖出口的一部分（原油），平衡表出口还含成品油、NGL。
    // 贸易能看到的部分（不超过平衡表出口）按贸易比例分配，其余按模型里「出口 → 各消费地」的比例分配。
    const part = R.tradeSharePartial ? Math.min(E, base) : E;
    if (base) { Object.entries(d).forEach(([c, v]) => add(p, c, part * v / base)); add(p, "ROW", part * (base - listed) / base); }
    const rest = base ? E - part : E;
    if (rest > 0.005) {
      if (!R.tradeSharePartial) add(p, "ROW", rest);
      else { const ex = mf.filter(f => f.from === EX), tot = ex.reduce((t, f) => t + f.v, 0); ex.forEach(f => add(p, f.to, rest * f.v / tot)); }
    }
  });
  const cov = new Set(T.coverage && T.coverage[y] || []);
  const miss = nodes.filter(n => n.li === 2 && n.id !== "ROW" && !cov.has(n.id)).map(n => n.name);
  if (R.tradeSharePartial) notes.push(R.tradeSharePartialNote || "贸易数据只覆盖部分出口：能对上的部分按贸易比例分配，其余按模型比例分配");
  notes.push(useX ? `出口量用年度平衡表，去向按 ${y} 年各出口国报告的分目的地比例分配` + (fromImp.length ? `（${fromImp.filter(p => p !== "OTP" && mf.some(f => f.from === p && f.to === EX && f.v > 0.5)).map(p => byId[p].name).join("、")}未报告，改用进口国报告的比例）` : "") : `出口量用年度平衡表，去向按 ${y} 年各进口国报告的比例分配，出口国报告多出的部分记入其他地区`);
  if (!useX && miss.length) notes.push(`${miss.join("、")} ${y} 年没有进口报告，进口量计入其他地区`);
  // 同一对节点合并成一条
  const m = {}; out.forEach(f => { const k = f.from + ">" + f.to; m[k] = m[k] ? { ...m[k], v: m[k].v + f.v } : { ...f }; });
  return [...Object.values(m), ...mf.filter(f => byId[f.from].li === 2)];
}
let flowMode = "trade";
const flowsFor = k => (flowMode === "trade" && T && tradeFlows(k)) || modelFlows(k);
const usingTrade = k => flowMode === "trade" && !!tradeYear(periods[k]);

// ---------- 计算某一期的供需 ----------
function compute(pi) {
  const S = {};
  Object.defineProperty(S, "_flows", { enumerable: false, writable: true });
  nodes.forEach(n => S[n.id] = { ...n, inflow: 0, outflow: 0, ins: [], outs: [], prod: null, cons: null, inv: null, supOv: null, demOv: null, util: null, notes: [] });
  S._flows = flowsFor(pi);
  S._flows.forEach(f => {
    const v = f.v; if (!v) return;
    S[f.from].outflow += v; S[f.from].outs.push({ id: f.to, v });
    S[f.to].inflow += v; S[f.to].ins.push({ id: f.from, v });
  });
  metrics.forEach(m => {
    const v = m.vals[pi]; if (v == null) return;
    S[m.id][m.key] = v;
    if (m.note) S[m.id].notes.push(m.label + "：" + m.note);
  });
  // 贸易口径下，「其他产区」同时承接转口和重复统计：流出超过产量时视为平衡，并在说明中注明
  if (usingTrade(pi) && S.OTP && S.OTP.prod != null && S.OTP.outflow > S.OTP.prod + 0.3) {
    S.OTP.supOv = S.OTP.outflow;
    S.OTP.notes.push(`贸易口径：流出 ${fmt(S.OTP.outflow)} 超过推算产量 ${fmt(S.OTP.prod)}，差额主要是${R.otpTradeNote || "转口和重复统计"}`);
  }
  const days = periodDays(periods[pi]);
  Object.values(S).forEach(s => {
    let sup = (s.prod || 0) + s.inflow, dem = (s.cons || 0) + s.outflow;
    if (s.prod == null && s.inflow === 0) sup = dem;          // 源头节点
    if (s.cons == null && s.outflow === 0) dem = sup;         // 终端节点
    s.supply = s.supOv ?? sup;
    s.demand = s.demOv ?? dem;
    s.gap = s.supply - s.demand;
    if (Math.abs(s.gap) < 0.3) s.gap = 0;   // 忽略四舍五入造成的微小差额
    s.ratio = s.demand > 0 ? s.gap / s.demand : 0;
    s.days = s.inv != null && s.demand > 0 ? s.inv / (s.demand / days) : null;
    s.active = s.inflow > 0 || s.outflow > 0 || s.prod != null || s.cons != null;
  });
  return S;
}
let all = [];
const recompute = () => { all = periods.map((_, i) => compute(i)); };
// 库存比值：本期库存 ÷ 上期库存（年度口径即 今年/去年）
const invRatio = (id, k = pi) => { const a = all[k] && all[k][id], b = k > 0 && all[k - 1][id]; return a && b && a.inv != null && b.inv ? a.inv / b.inv : null; };
// 周度存量指标（库存/仓单）：最新一周 ÷ 去年同周
const wInvRatios = id => (typeof wStat === "undefined" ? [] : wStat).filter(t => !t.empty && !t.sr.flow && t.sr.unit !== "%" && t.sr.node === id && t.ly).map(t => ({ name: t.sr.name, key: t.key, v: t.v, ly: t.ly, r: t.v / t.ly }));
const utilYoy = (id, k = pi) => { const a = all[k] && all[k][id], b = k > 0 && all[k - 1][id]; return a && b && a.util != null && b.util != null ? a.util - b.util : null; };
const ppTxt = d => (d > 0.05 ? "+" : d < -0.05 ? "−" : "") + fmt(Math.abs(d)) + "pp";
const ratioTxt = r => r == null ? "–" : r.toFixed(2);

// ---------- 颜色 ----------
const probe = document.createElement("i"); probe.style.display = "none"; document.body.appendChild(probe);
const css = v => { probe.style.color = `var(${v})`; return getComputedStyle(probe).color; };
let C = {};
const readColors = () => { ["--sev1", "--sev2", "--sev3", "--short", "--surplus", "--mid", "--ink", "--ink2", "--line", "--panel", "--bar1", "--bar2"].forEach(k => C[k] = css(k)); };
const rgb = s => (s.match(/[\d.]+/g) || [0, 0, 0]).slice(0, 3).map(Number);
const mix = (a, b, t) => { const x = rgb(a), y = rgb(b); return `rgb(${x.map((v, i) => Math.round(v + (y[i] - v) * t)).join(",")})`; };
const gapColor = r => {
  const max = R.gapColorMax || 0.08;
  const t = Math.max(-1, Math.min(1, r / max));
  if (Math.abs(r) < 0.002) return C["--mid"];
  return t < 0 ? mix(C["--mid"], C["--short"], 0.25 + 0.75 * -t) : mix(C["--mid"], C["--surplus"], 0.25 + 0.75 * t);
};

// ---------- 状态 ----------
const store = { get(k, d) { try { return localStorage.getItem(KEY + "." + k) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem(KEY + "." + k, v); } catch {} } };
let pi = periods.indexOf(store.get("period", R.defaultPeriod));
if (pi < 0) pi = Math.max(0, periods.indexOf(R.defaultPeriod));
let view = store.get("view", "graph");
let sel = store.get("sel", null);
flowMode = store.get("flowMode", R.flowModeDefault || "trade") === "model" ? "model" : "trade";
recompute();
function renderFlowBar() {
  const k = pi, y = tradeYear(periods[k]);
  const seg = T ? `<span class="seg2">${[["trade", "贸易数据"], ["model", "模型估算"]].map(([m, t]) => `<button data-m="${m}" class="${flowMode === m ? "on" : ""}">${t}</button>`).join("")}</span>` : "";
  let txt;
  if (!T) txt = R.flowNote || `流向口径：模型估算（按产品和消费结构比例分配）。运行 <code>scripts/update_trade.py</code> 可获取 UN Comtrade 分国别进出口数据。`;
  else if (flowMode === "model") txt = `流向口径：模型估算。贸易数据来自 ${esc(T.source)}，${esc(T.fetched)} 更新，覆盖 ${esc((T.years || []).join("、"))} 年。`;
  else if (!y) txt = `${esc(periods[k])} 没有贸易数据（覆盖 ${esc((T.years || []).join("、"))} 年），本期使用模型估算。`;
  else txt = `流向口径：${esc(T.source)} ${esc(y)} 年贸易数据（${esc(T.fetched)} 更新），产区 → ${esc(layers[2] || "消费地")}直接连线，中间的「${esc(layers[1] || "")}」层不显示` + (layers.length > 3 ? `；${esc(layers[2])} → ${esc(layers[3])}仍为模型估算。` : "。") + ((tradeNotes[k] || []).length ? `<br>${tradeNotes[k].map(esc).join("；")}` : "");
  $("#flowbar").innerHTML = `${seg}<span>${txt}</span>`;
}
$("#flowbar").addEventListener("click", e => { const b = e.target.closest("button[data-m]"); if (!b) return; flowMode = b.dataset.m; store.set("flowMode", flowMode); recompute(); renderAll(); });
let layerFilter = "全部", onlyGap = false, sortKey = null, sortAsc = false;

$("#title").textContent = R.title || "供需图谱";
document.title = R.title || document.title;
$("#note").textContent = (R.note || "") + ` 单位：${unit}。`;
$("#periods").innerHTML = periods.map((p, i) => `<button data-i="${i}">${esc(p)}</button>`).join("");
$("#legend").innerHTML = `<span>短缺</span><span class="ramp"></span><span>过剩</span><span>· 节点颜色 = 缺口率（供应−需求）÷ 需求，±${Math.round((R.gapColorMax || 0.08) * 100)}% 封顶 · 连线宽度 = 流量 · 库存（今年/去年）= 库存总量及其与上期之比 · 开工率同比单位 pp = 百分点 · <b style="color:var(--sev2)">▲</b> = 有生效中或即将开始的预警 · 产能 <b style="color:var(--surplus)">+新增</b> − <b style="color:var(--short)">退出</b> = 净变化（在建、退出中全部计入，已投产/已退出计近 ${R.capacityWindowMonths ?? 24} 个月）</span>`;

// ---------- 关键数字 ----------
function renderKpis() {
  const S = all[pi], P = all[pi - 1];
  const arr = Object.values(S).filter(s => s.active);
  const sum = (S0, f) => S0 ? Object.values(S0).filter(f).reduce((a, s) => a + s.supply, 0) : null;
  const prodOf = S0 => S0 ? Object.values(S0).reduce((a, s) => a + (s.prod || 0), 0) : null;
  const lastLayer = layers.length - 1;
  const consOf = S0 => S0 ? Object.values(S0).filter(s => s.li === lastLayer).reduce((a, s) => a + s.demand, 0) : null;
  const invOf = S0 => { if (!S0) return null; const xs = Object.values(S0).filter(s => s.inv != null); return xs.length ? xs.reduce((a, s) => a + s.inv, 0) : null; };
  const prod = prodOf(S), cons = consOf(S), bal = prod - cons;
  const chg = (a, b) => b ? `较 ${esc(periods[pi - 1])} ${pct(a / b - 1)}` : "&nbsp;";
  const skip = new Set(R.kpiExclude || []);   // 推算残差节点（如其他地区）不参与「缺口/过剩最大」
  const worst = arr.filter(s => s.gap < -0.05 && !skip.has(s.id)).sort((a, b) => a.ratio - b.ratio)[0];
  const best = arr.filter(s => s.gap > 0.05 && !skip.has(s.id)).sort((a, b) => b.ratio - a.ratio)[0];
  const tile = (k, v, d, cls = "") => `<div class="kpi"><div class="k">${k}</div><div class="v ${cls}">${v}</div><div class="d">${d}</div></div>`;
  $("#kpis").innerHTML =
    tile("总产量（产区合计）", `${fmt(prod)}<small>${esc(unit)}</small>`, chg(prod, prodOf(P))) +
    tile(R.consLabel || "终端消费合计", `${fmt(cons)}<small>${esc(unit)}</small>`, chg(cons, consOf(P))) +
    tile("全链供需差额", `${sgn(bal)}<small>${esc(unit)}</small>`, bal < 0 ? "产量低于消费，需消耗库存" : "产量高于消费，库存累积", bal < -0.05 ? "neg" : bal > 0.05 ? "pos" : "") +
    tile("已记录库存合计", `${fmt(invOf(S))}<small>${esc(unit)}</small>`, chg(invOf(S), invOf(P))) +
    tile("缺口最大节点", worst ? esc(worst.name) : "无", worst ? `<span class="neg">${sgn(worst.gap)} ${esc(unit)}（${pct(worst.ratio)}）</span>` : "&nbsp;") +
    tile("过剩最大节点", best ? esc(best.name) : "无", best ? `<span class="pos">${sgn(best.gap)} ${esc(unit)}（${pct(best.ratio)}）</span>` : "&nbsp;") +
    (window.ChainPrice ? ChainPrice.kpiTiles() : "");
}

// ---------- 预警 ----------
const sevColor = v => ["", "var(--sev1)", "var(--sev2)", "var(--sev3)"][v] || "var(--ink2)";
const nameList = ids => ids.map(id => byId[id].name).join("、");
const srcHtml = src => /^https?:\/\//.test(src) ? `<a href="${esc(src)}" target="_blank" rel="noopener">来源链接</a>` : esc(src);
const alertRow = a => `<li class="al ${a.status === "已结束" ? "done" : ""}" data-id="${esc(a.ids[0] || "")}" tabindex="0">
  <span class="sev" style="--c:${sevColor(a.sv)}">${esc(a.sev)}</span>
  <span class="at"><b>${esc(a.title)}</b><em>${esc(a.side)}端 · ${esc(a.type)} · ${esc(a.area)}${a.ids.length ? " · 影响：" + esc(nameList(a.ids)) : ""}</em>${a.impact ? `<em>${esc(a.impact)}</em>` : ""}</span>
  <span class="ad">${esc(a.start)} ~ ${esc(a.end || "未定")}<em>${esc(a.status)}${a.src ? " · " + srcHtml(a.src) : ""}</em></span></li>`;
function renderAlerts() {
  if (!alerts.length) { $("#alerts").innerHTML = ""; return; }
  const live = alerts.filter(a => a.status === "生效中");
  const hi = live.filter(a => a.sv === 3).length;
  const col = (side, title, hint) => {
    const list = alerts.filter(a => a.side === side);
    const n = list.filter(a => a.status === "生效中").length;
    return `<div class="acol"><h4>${title} <span>生效中 ${n} 条 · 共 ${list.length} 条</span></h4>${hint ? `<p class="cnote">${hint}</p>` : ""}<ul class="als">${list.map(alertRow).join("") || `<li class="cnote">暂无</li>`}</ul></div>`;
  };
  $("#alerts").innerHTML = `<details ${store.get("alertsOpen", "1") === "1" ? "open" : ""}><summary><b>预警</b> 生效中 ${live.length} 条${hi ? `，<span style="color:var(--sev3)">高级别 ${hi} 条</span>` : ""}<span class="hint">（条目和来源在 data/alerts.js 维护）</span></summary>
    <div class="acols">${col("供给", "供给端：天气、航运等", "")}${col("需求", "需求端与政策", `只显示「${esc(R.demandAlertMinLevel || "中")}」级及以上的重要政策和新闻`)}</div></details>`;
}
$("#alerts").addEventListener("click", e => {
  if (e.target.closest("a")) return;
  const li = e.target.closest("li.al"); if (li && li.dataset.id) select(li.dataset.id);
});
$("#alerts").addEventListener("toggle", e => store.set("alertsOpen", e.target.open ? "1" : "0"), true);

// ---------- 产业链图谱（Sankey） ----------
const chart = echarts.init($("#sankey"));
function renderGraph() {
  const S = all[pi];
  const used = Object.values(S).filter(s => s.inflow > 0 || s.outflow > 0);
  const last = layers.length - 1;
  chart.setOption({
    animationDuration: 400,
    tooltip: {
      trigger: "item", confine: true, backgroundColor: C["--panel"], borderColor: C["--line"], textStyle: { color: C["--ink"], fontSize: 13 },
      formatter: p => {
        if (p.dataType === "edge") {
          const s = S[p.data.source], t = S[p.data.target];
          return `${esc(s.name)} → ${esc(t.name)}<br><b>${fmt(p.data.value)}</b> ${esc(unit)}<br><span style="color:${C["--ink2"]}">占 ${esc(s.name)} 流出 ${pct(p.data.value / s.outflow).replace("+", "")}</span>`;
        }
        const s = S[p.data.name];
        return `<b>${esc(s.name)}</b> <span style="color:${C["--ink2"]}">${esc(s.layer)}</span><br>供应 ${fmt(s.supply)} · 需求 ${fmt(s.demand)}<br>缺口 <b style="color:${s.gap < 0 ? C["--short"] : s.gap > 0 ? C["--surplus"] : "inherit"}">${sgn(s.gap)}</b>（${pct(s.ratio)}）` + (s.days != null ? `<br>库存 ${fmt(s.inv)}，可用 ${Math.round(s.days)} 天` : "") + (s.util != null ? `<br>开工率 ${fmt(s.util)}%` + (utilYoy(s.id) != null ? `，同比 <b>${ppTxt(utilYoy(s.id))}</b>（上期 ${fmt(all[pi - 1][s.id].util)}%）` : "") : "") + (invRatio(s.id) != null ? `<br>库存比值 ${esc(periods[pi])}/${esc(periods[pi - 1])}：<b>${ratioTxt(invRatio(s.id))}</b>（${fmt(s.inv)} ÷ ${fmt(all[pi - 1][s.id].inv)}）` : "") + topCos(s.id) + (calendar[s.id] ? `<br><span style="color:${C["--ink2"]}">本月农时：</span>${esc(calendar[s.id].months[thisMonth])}` : "") + capNet(s.id).map(c => `<br>产能 <b style="color:${C["--surplus"]}">+${fmt(c.add)}</b> − <b style="color:${C["--short"]}">${fmt(c.cut)}</b> = 净 <b>${netSgn(c.net)}</b> ${esc(c.unit)}`).join("") + nodeAlerts(s.id).map(a => `<br><span style="color:${C["--sev" + a.sv] || "inherit"}">● ${esc(a.sev)}</span> ${esc(a.title)}`).join("");
      }
    },
    series: [{
      type: "sankey", left: 10, right: 215, top: 10, bottom: 10, nodeWidth: 16, nodeGap: 10, draggable: true,
      layoutIterations: 64, nodeAlign: "justify",
      emphasis: { focus: "adjacency" },
      lineStyle: { color: C["--ink2"], opacity: 0.13, curveness: 0.5 },
      label: { color: C["--ink"], fontSize: 12 },
      data: used.map(s => ({
        name: s.id, depth: s.li,
        itemStyle: { color: gapColor(s.ratio), borderColor: s.id === sel ? C["--ink"] : "transparent", borderWidth: s.id === sel ? 2 : 0 },
        label: {
          position: "right",
          formatter: () => (Math.abs(s.gap) > 0.05 ? `{n|${s.name}} {${s.gap < 0 ? "s" : "p"}|${sgn(s.gap)}}` : `{n|${s.name}}`) + (s.inv != null ? `\n{k|库存 ${fmt(s.inv)}${invRatio(s.id) != null ? "（今年/去年 " + ratioTxt(invRatio(s.id)) + "）" : ""}}` : "") + (s.util != null ? `\n{k|开工率 ${fmt(s.util)}%${utilYoy(s.id) != null ? "（同比 " + ppTxt(utilYoy(s.id)) + "）" : ""}}` : "") + (nodeAlerts(s.id).length ? ` {w|▲${nodeAlerts(s.id).length}}` : "") + capNet(s.id).map(c => `\n{k|产能 }{a|+${fmt(c.add)}}{k| }{x|−${fmt(c.cut)}}{k| 净${netSgn(c.net)} ${c.unit.replace("/年", "")}}`).join(""),
          rich: { a: { color: C["--surplus"], fontSize: 11, fontWeight: 600, padding: [2, 0, 0, 0] }, x: { color: C["--short"], fontSize: 11, fontWeight: 600, padding: [2, 0, 0, 0] }, k: { color: C["--ink2"], fontSize: 11, padding: [2, 0, 0, 0] }, w: { color: C["--sev" + Math.max(...nodeAlerts(s.id).map(a => a.sv), 1)], fontSize: 11, fontWeight: 600 }, n: { color: C["--ink"], fontSize: 12 }, s: { color: C["--short"], fontSize: 12, fontWeight: 600 }, p: { color: C["--surplus"], fontSize: 12, fontWeight: 600 } }
        }
      })),
      links: S._flows.filter(f => f.v > 0).map(f => ({ source: f.from, target: f.to, value: +f.v.toFixed(2) }))
    }]
  }, true);
}
chart.on("click", p => { if (p.dataType === "node") select(p.data.name); });

// ---------- 供需平衡表 ----------
const COLS = [
  ["name", "节点"], ["supply", "供应"], ["demand", "需求"], ["gap", "缺口"], ["ratio", "缺口率"], ["inv", "库存"], ["days", "可用天数"], ["util", "开工率"], ["note", "说明 / 来源"]
];
function renderTable() {
  $("#filters").innerHTML = ["全部", ...layers].map(l => `<button class="chip ${l === layerFilter ? "on" : ""}" data-l="${esc(l)}">${esc(l)}</button>`).join("") +
    `<label><input type="checkbox" id="onlyGap" ${onlyGap ? "checked" : ""}> 只看有缺口/过剩</label>`;
  const S = all[pi];
  let rows = Object.values(S).filter(s => s.active && (layerFilter === "全部" || s.layer === layerFilter) && (!onlyGap || Math.abs(s.gap) > 0.05));
  const maxAbs = Math.max(R.gapColorMax || 0.08, ...rows.map(s => Math.abs(s.ratio)));
  const row = s => {
    const w = Math.min(50, Math.abs(s.ratio) / maxAbs * 50);
    const bar = Math.abs(s.gap) > 0.05 ? `<i style="${s.gap < 0 ? `right:50%` : `left:50%`};width:${w}%;background:${gapColor(s.ratio)}"></i>` : "";
    return `<tr class="row ${s.id === sel ? "sel" : ""}" data-id="${esc(s.id)}" tabindex="0">
      <td><span class="sw" style="background:${gapColor(s.ratio)}"></span>${esc(s.name)}${nodeAlerts(s.id).length ? ` <b style="color:${sevColor(Math.max(...nodeAlerts(s.id).map(a => a.sv)))};font-size:12px">▲${nodeAlerts(s.id).length}</b>` : ""}</td>
      <td>${fmt(s.supply)}</td><td>${fmt(s.demand)}</td>
      <td class="${s.gap < -0.05 ? "neg" : s.gap > 0.05 ? "pos" : ""}">${sgn(s.gap)}</td>
      <td><div style="display:flex;align-items:center;gap:8px;justify-content:flex-end"><span>${pct(s.ratio)}</span><div class="div">${bar}</div></div></td>
      <td>${fmt(s.inv)}</td><td>${s.days == null ? "–" : Math.round(s.days)}</td><td>${s.util == null ? "–" : fmt(s.util) + "%"}</td>
      <td class="note">${esc(s.note || s.notes[0] || "")}</td></tr>`;
  };
  let body = "";
  if (sortKey) {
    rows.sort((a, b) => { const x = a[sortKey] ?? -Infinity, y = b[sortKey] ?? -Infinity; return (typeof x === "string" ? x.localeCompare(y, "zh") : x - y) * (sortAsc ? 1 : -1); });
    body = rows.map(row).join("");
  } else {
    layers.forEach(l => {
      const g = rows.filter(s => s.layer === l); if (!g.length) return;
      body += `<tr class="grp"><td colspan="${COLS.length}">${esc(l)}</td></tr>` + g.map(row).join("");
    });
  }
  $("#bal").innerHTML = `<thead><tr>${COLS.map(([k, t]) => `<th data-k="${k}" class="${sortKey === k ? "sorted" + (sortAsc ? " asc" : "") : ""}">${t}</th>`).join("")}</tr></thead><tbody>${body || `<tr><td colspan="${COLS.length}">没有符合条件的节点</td></tr>`}</tbody>`;
}
$("#filters").addEventListener("click", e => { const b = e.target.closest(".chip"); if (b) { layerFilter = b.dataset.l; renderTable(); } });
$("#filters").addEventListener("change", e => { if (e.target.id === "onlyGap") { onlyGap = e.target.checked; renderTable(); } });
$("#bal").addEventListener("click", e => {
  const th = e.target.closest("th");
  if (th) { const k = th.dataset.k; if (sortKey === k) { sortAsc ? (sortKey = null, sortAsc = false) : sortAsc = true; } else { sortKey = k; sortAsc = false; } renderTable(); return; }
  const tr = e.target.closest("tr.row"); if (tr) select(tr.dataset.id);
});
$("#bal").addEventListener("keydown", e => { const tr = e.target.closest("tr.row"); if (tr && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); select(tr.dataset.id); } });

// ---------- 周度面板 ----------
let wCharts = [];
function renderWeekly() {
  wCharts.forEach(c => c.dispose()); wCharts = [];
  if (!wSeries.length) { $("#weekly").innerHTML = `<p class="empty">还没有周度数据，可在 data/weekly.js 添加。</p>`; return; }
  const yo = (a, b) => b ? pct(a / b - 1) : "–";
  const cls = v => v == null ? "" : v > 0 ? "up" : v < 0 ? "down" : "";
  $("#weekly").innerHTML = (R.weeklyIsSample ? `<div class="warn" style="margin:0 0 10px">周度面板目前仍是<b>示例数据</b>：青岛库存、开工率等历史周度序列来自付费资讯（隆众、卓创、Mysteel 等），尚未接入。</div>` : "") + `<p class="cnote wk-note">流量类可累加：显示当周、年初至今累计和累计同比，图为累计曲线。存量/状态类不能累加：显示最新水平、环比和同比，图为每周水平。图中蓝色为今年，浅色为去年同期。数据从 2026-12 起用免费来源逐周积累，并从去年同期周报补了对应周，所以目前点数较少。</p><div class="wgrid">${wStat.map((t, j) => {
    const sr = t.sr;
    if (t.empty) return `<div class="wcard"><h4>${esc(sr.name)}</h4><p class="cnote">暂无数据</p></div>`;
    const u = esc(sr.unit);
    const body = sr.flow
      ? `<div class="wv">${fmt(t.v)}<small>${u} · ${esc(t.key)}</small></div>
         <div class="wm"><span>当周同比 <b>${t.ly ? pct(t.yoy) : "–"}</b></span><span>年初至今 <b>${fmt(t.ytd)}</b> ${u}</span><span>累计同比 <b>${yo(t.ytd, t.ytdPrev)}</b></span></div>`
      : `<div class="wv">${fmt(t.v)}<small>${u} · ${esc(t.key)}</small></div>
         <div class="wm"><span>较 ${esc(t.prevKey || "上次")} <b>${t.wow == null ? "–" : sgn(t.wow)}</b></span><span>去年同周 <b>${fmt(t.ly)}</b></span><span>同比 <b>${t.ly ? (sr.unit === "%" ? sgn(t.v - t.ly) + " 个百分点" : pct(t.yoy)) : "–"}</b></span></div>`;
    return `<div class="wcard" data-node="${esc(sr.node || "")}"><h4>${esc(sr.name)}<span class="tag">${sr.flow ? "流量" : "存量/状态"}</span></h4>${body}<div class="wc" id="wc${j}"></div><p class="cnote">${sr.node ? "关联节点：" + esc(byId[sr.node].name) + " · " : ""}${esc(sr.note)}${t.src ? "<br>最新值来源：" + esc(t.src) : ""}</p></div>`;
  }).join("")}</div>`;
  wStat.forEach((t, j) => {
    if (t.empty) return;
    const el = $("#wc" + j); const c = echarts.init(el); wCharts.push(c);
    const ws = [t.y - 1, t.y].flatMap(yy => (t.byY[yy] || []).map((v, k) => v == null ? null : k).filter(k => k != null));
    const w0 = t.sr.flow ? 1 : Math.max(1, Math.min(...ws) - 3), w1 = t.sr.flow ? 53 : Math.min(53, Math.max(...ws) + 3);
    const line = yy => (t.sr.flow ? t.cum(yy) : Array.from({ length: 53 }, (_, k) => (t.byY[yy] || [])[k + 1] ?? null)).slice(w0 - 1, w1);
    c.setOption({
      grid: { left: 38, right: 8, top: 24, bottom: 20 },
      legend: { top: 0, right: 0, itemWidth: 12, itemHeight: 2, textStyle: { color: C["--ink2"], fontSize: 11 } },
      tooltip: { trigger: "axis", confine: true, backgroundColor: C["--panel"], borderColor: C["--line"], textStyle: { color: C["--ink"], fontSize: 12 },
        formatter: ps => `第 ${ps[0].dataIndex + w0} 周` + ps.map(p => `<br>${p.seriesName}：${fmt(p.value)} ${esc(t.sr.unit)}`).join("") },
      xAxis: { type: "category", data: Array.from({ length: w1 - w0 + 1 }, (_, k) => "W" + (k + w0)), axisLabel: { color: C["--ink2"], fontSize: 10, interval: t.sr.flow ? 12 : "auto" }, axisTick: { show: false }, axisLine: { lineStyle: { color: C["--line"] } } },
      yAxis: { type: "value", scale: !t.sr.flow, splitLine: { lineStyle: { color: C["--line"] } }, axisLabel: { color: C["--ink2"], fontSize: 10 } },
      series: [
        { name: String(t.y - 1), type: "line", showSymbol: true, symbolSize: 6, connectNulls: true, data: line(t.y - 1), lineStyle: { width: 2, color: C["--bar2"] }, itemStyle: { color: C["--bar2"] } },
        { name: String(t.y), type: "line", showSymbol: true, symbolSize: 6, connectNulls: true, data: line(t.y), lineStyle: { width: 2, color: C["--surplus"] }, itemStyle: { color: C["--surplus"] } }
      ]
    });
  });
}
$("#weekly").addEventListener("click", e => { const c = e.target.closest(".wcard"); if (c && c.dataset.node) select(c.dataset.node); });
function weeklyBlock(id) {
  const ts = wStat.filter(t => !t.empty && t.sr.node === id); if (!ts.length) return "";
  return `<h3>周度指标${R.weeklyIsSample ? "（示例数据）" : ""}</h3><ul class="fl">${ts.map(t => `<li style="grid-template-columns:minmax(0,1fr) auto"><span>${esc(t.sr.name)}<em style="display:block;font-style:normal;font-size:12px;color:var(--ink2)">${esc(t.key)} · ${t.sr.flow ? "累计同比 " + (t.ytdPrev ? pct(t.ytd / t.ytdPrev - 1) : "–") : "同比 " + (t.ly ? (t.sr.unit === "%" ? sgn(t.v - t.ly) + " 个百分点" : pct(t.yoy)) : "–")}</em></span><span class="n">${fmt(t.v)} ${esc(t.sr.unit)}</span></li>`).join("")}</ul>`;
}

// ---------- 节点详情 ----------
let trend = null;
function renderDetail() {
  const box = $("#detail");
  if (trend) { trend.dispose(); trend = null; }
  if (view === "price") { ChainPrice.detail(box); return; }
  const s = sel && all[pi][sel];
  if (!s) { box.innerHTML = `<p class="empty">点击图谱中的节点或表格中的一行，查看该节点的供需明细、流入流出和历史走势。</p>`; return; }
  const list = (items, total) => items.length ? `<ul class="fl">${items.sort((a, b) => b.v - a.v).map(x => {
    const n = all[pi][x.id]; const p = total ? x.v / total : 0;
    return `<li><span>${esc(n.name)}</span><span class="n">${fmt(x.v)}</span><span class="p">${Math.round(p * 100)}%</span><span class="bar"><i style="width:${p * 100}%"></i></span></li>`;
  }).join("")}</ul>` : `<p class="empty" style="font-size:13px">无</p>`;
  box.innerHTML = `
    <h2>${esc(s.name)}</h2>
    <div class="meta">${esc(s.layer)} · ${esc(periods[pi])} · ${esc(unit)}${s.note ? "<br>" + esc(s.note) : ""}</div>
    <div class="dk">
      <div><span>供应</span><b>${fmt(s.supply)}</b></div>
      <div><span>需求</span><b>${fmt(s.demand)}</b></div>
      <div><span>缺口（供应−需求）</span><b class="${s.gap < -0.05 ? "neg" : s.gap > 0.05 ? "pos" : ""}">${sgn(s.gap)}</b></div>
      <div><span>缺口率</span><b class="${s.gap < -0.05 ? "neg" : s.gap > 0.05 ? "pos" : ""}">${pct(s.ratio)}</b></div>
      <div><span>库存${invRatio(s.id) != null ? ` · 比上期 ${ratioTxt(invRatio(s.id))}` : ""}</span><b>${fmt(s.inv)}</b></div>
      <div><span>库存可用天数</span><b>${s.days == null ? "–" : Math.round(s.days) + " 天"}</b></div>
      ${s.util != null ? `<div><span>产能利用率（开工率）</span><b>${fmt(s.util)}%</b></div><div><span>较上期</span><b>${pi > 0 && all[pi - 1][s.id].util != null ? (s.util - all[pi - 1][s.id].util >= 0 ? "+" : "−") + fmt(Math.abs(s.util - all[pi - 1][s.id].util)) + " 个百分点" : "–"}</b></div>` : ""}
    </div>
    ${calBlock(s.id)}${nodeAlertBlock(s.id)}${window.ChainPrice ? ChainPrice.nodeBlock(s.id) : ""}${weeklyBlock(s.id)}${netBlock(s.id)}${capBlock(s.id)}${exitBlock(s.id)}
    <h3>各期供应与需求</h3><div id="trend"></div>
    ${companyBlock(s.id)}
    <h3>流入（来自）</h3>${list(s.ins, s.inflow)}
    <h3>流出（去向）</h3>${list(s.outs, s.outflow)}
    <h3>口径</h3><p style="font-size:13px;color:var(--ink2);margin:0">供应 = ${s.supOv != null ? "直接指定" : (s.prod != null ? "产量 " + fmt(s.prod) + " + " : "") + "流入 " + fmt(s.inflow)}；需求 = ${s.demOv != null ? "直接指定" : (s.cons != null ? "消费 " + fmt(s.cons) + " + " : "") + "流出 " + fmt(s.outflow)}</p>
    ${s.notes.length ? `<h3>来源 / 备注</h3><ul class="src">${s.notes.map(n => `<li>${esc(n)}</li>`).join("")}</ul>` : ""}`;
  trend = echarts.init($("#trend"));
  trend.setOption({
    grid: { left: 40, right: 8, top: 28, bottom: 24 },
    legend: { top: 0, right: 0, itemWidth: 10, itemHeight: 10, textStyle: { color: C["--ink2"], fontSize: 12 } },
    tooltip: { trigger: "axis", confine: true, backgroundColor: C["--panel"], borderColor: C["--line"], textStyle: { color: C["--ink"], fontSize: 13 },
      formatter: ps => { const i = ps[0].dataIndex, x = all[i][sel]; return `<b>${esc(periods[i])}</b><br>供应 ${fmt(x.supply)}<br>需求 ${fmt(x.demand)}<br>缺口 ${sgn(x.gap)}（${pct(x.ratio)}）`; } },
    xAxis: { type: "category", data: periods, axisLine: { lineStyle: { color: C["--line"] } }, axisLabel: { color: C["--ink2"] }, axisTick: { show: false } },
    yAxis: { type: "value", splitLine: { lineStyle: { color: C["--line"] } }, axisLabel: { color: C["--ink2"], fontSize: 11 } },
    series: [
      { name: "供应", type: "bar", barGap: "10%", barMaxWidth: 22, itemStyle: { color: C["--bar1"], borderRadius: [3, 3, 0, 0] }, data: all.map(S => S[sel] ? +S[sel].supply.toFixed(1) : null) },
      { name: "需求", type: "bar", barMaxWidth: 22, itemStyle: { color: C["--bar2"], borderRadius: [3, 3, 0, 0] }, data: all.map(S => S[sel] ? +S[sel].demand.toFixed(1) : null) }
    ]
  });
}
function calBlock(id) {
  const c = calendar[id]; if (!c) return "";
  return `<h3>${esc(R.calendarTitle || "农时")}</h3><div class="cal">${c.months.map((m, k) => `<span class="m l${LEVELS.indexOf(m)} ${k === thisMonth ? "now" : ""}" title="${k + 1} 月：${esc(m)}"><b>${esc(m)}</b><i>${k + 1}</i></span>`).join("")}</div>
    <p class="cnote">本月（${thisMonth + 1} 月）：<b>${esc(c.months[thisMonth])}</b>${c.updated ? ` · 更新于 ${esc(c.updated)}` : ""}${c.note ? ` · ${esc(c.note)}` : ""}</p>`;
}
function nodeAlertBlock(id) {
  const as = alerts.filter(a => a.ids.includes(id));
  return as.length ? `<h3>相关预警</h3><ul class="als small">${as.map(alertRow).join("")}</ul>` : "";
}
function capBlock(id) {
  const cs = capacity.filter(c => c.id === id); if (!cs.length) return "";
  const sum = {}; cs.filter(c => c.prog < 100).forEach(c => sum[c.unit] = (sum[c.unit] || 0) + (+c.add || 0));
  return `<h3>在建产能</h3><ul class="cap">${cs.map(c => `<li title="${esc(c.note)}">
    <div class="ct"><span><b>${esc(c.name)}</b><em>${esc(c.co)} · 新增 ${fmt(c.add)} ${esc(c.unit)}</em></span><span class="n">${c.prog >= 100 ? "已投产" : c.prog + "%"}</span></div>
    <div class="pb"><i style="width:${c.prog}%" class="${c.prog >= 100 ? "full" : ""}"></i></div>
    <div class="cd"><span>开工 ${esc(c.start || "–")}</span><span>预计投产 ${esc(c.end || "–")}</span></div></li>`).join("")}</ul>
    ${Object.keys(sum).length ? `<p class="cnote">尚未投产合计：${Object.entries(sum).map(([u, v]) => fmt(v) + " " + esc(u)).join("，")}。部分数字为估算（来源里标【估】），悬停看来源。</p>` : `<p class="cnote">部分数字为估算（来源里标【估】），悬停看来源。</p>`}`;
}
function netBlock(id) {
  const ns = capNet(id); if (!ns.length) return "";
  return `<h3>产能净变化</h3><div class="dk">${ns.map(c => `<div><span>新增 − 退出（${esc(c.unit)}）</span><b><span class="pos">+${fmt(c.add)}</span> − <span class="neg">${fmt(c.cut)}</span> = <span class="${c.net < 0 ? "neg" : c.net > 0 ? "pos" : ""}">${netSgn(c.net)}</span></b></div>`).join("")}</div>
    <p class="cnote">在建、退出中的项目全部计入，已投产/已退出的计 ${esc(capFrom)} 以来的；拟建取消不计入。</p>`;
}
function exitBlock(id) {
  const es = exits.filter(e => e.id === id); if (!es.length) return "";
  return `<h3>产能退出</h3><ul class="cap exit">${es.map(e => `<li title="${esc(e.note)}" class="${e.type === "拟建取消" ? "cancel" : ""}">
    <div class="ct"><span><b>${esc(e.name)}</b><em>${esc(e.co)} · ${esc(e.type)} · 退出 ${fmt(e.cut)} ${esc(e.unit)}</em></span><span class="n">${e.type === "拟建取消" ? "已取消" : exitDone(e) ? "已退出" : "退出中"}</span></div>
    <div class="cd"><span>宣布 ${esc(e.ann || "–")}</span><span>${e.type === "拟建取消" ? "取消" : "退出完成"} ${esc(e.end || "–")}</span></div></li>`).join("")}</ul>
    <p class="cnote">部分数字为估算（来源里标【估】），悬停看来源。</p>`;
}
// ---------- 产能变化汇总（供需平衡表页顶部）----------
// 各项目单位不同（万条/年、亿只/年、万吨/年…）：先按原单位分别合计，再按 meta.js 的 capEquiv 折算成统一口径（capEquivUnit）；
// 单位已是「万吨/年」的直接计入；没有折算系数的单列「未折算」，不混进合计。
const EQU = R.capEquivUnit || "万吨/年";
const eqf = (id, unit) => unit === "万吨/年" || unit === EQU ? 1 : ((R.capEquiv || {})[id] && R.capEquiv[id].unit === unit ? +R.capEquiv[id].k : null);
const capVal = r => +("add" in r ? r.add : r.cut) || 0;
// 供应端 / 需求端：meta.js 的 capSupplyLayers 列出算「供应」的环节（产区、初加工等），其余环节（消费地、终端、压榨）算「需求」
const supplyLayers = R.capSupplyLayers || layers.slice(0, Math.ceil(layers.length / 2));
const sideOf = id => supplyLayers.includes(byId[id].layer) ? "supply" : "demand";
function capBuckets(rowsC, rowsE) {
  const W = R.capacityWindowMonths ?? 24;
  const B = [
    { t: "在建 · 未投产", rows: rowsC.filter(c => c.prog < 100), s: 1 },
    { t: `近 ${W} 个月已投产`, rows: rowsC.filter(c => c.prog >= 100 && inWin(c.end)), s: 1 },
    { t: "退出中", rows: rowsE.filter(e => e.type !== "拟建取消" && !exitDone(e)), s: -1 },
    { t: `近 ${W} 个月已退出`, rows: rowsE.filter(e => e.type !== "拟建取消" && exitDone(e) && inWin(e.end)), s: -1 },
  ];
  B.forEach(b => {
    b.eq = 0; b.raw = {}; b.un = {};
    b.rows.forEach(r => { const v = capVal(r), f = eqf(r.id, r.unit); b.raw[r.unit] = (b.raw[r.unit] || 0) + v; if (f == null) b.un[r.unit] = (b.un[r.unit] || 0) + v; else b.eq += v * f; });
  });
  return B;
}
const unitTxt = o => Object.entries(o).map(([u, v]) => `${fmt(v)} ${esc(u)}`).join("，");
function capSumHtml() {
  if (!capacity.length && !exits.length) return "";
  const SIDES = [
    { k: "supply", t: "供应端", d: (R.capSideNote || {}).supply || supplyLayers.join("、"), up: "供应扩张", down: "供应收缩" },
    { k: "demand", t: "需求端", d: (R.capSideNote || {}).demand || layers.filter(l => !supplyLayers.includes(l)).join("、"), up: "需求扩张", down: "需求收缩" },
  ];
  const unAll = {}, cancel = exits.filter(e => e.type === "拟建取消");
  const big = (cls, k, v, d) => `<div class="cs-b ${cls}"><span>${k}</span><b>${v}<small>${esc(EQU)}</small></b><em>${d}</em></div>`;
  const sub = (b, cls) => `<div class="cs-s ${cls}"><span>${esc(b.t)}</span><b>${b.s < 0 && b.eq ? "−" : b.s > 0 && b.eq ? "+" : ""}${fmt(b.eq)}</b><em>${b.rows.length} 个项目${Object.keys(b.raw).some(u => u !== "万吨/年" && u !== EQU) ? " · 原单位：" + unitTxt(b.raw) : ""}</em></div>`;
  const items = (rows, s) => rows.map(r => ({ r, eq: eqf(r.id, r.unit) == null ? null : capVal(r) * eqf(r.id, r.unit) })).sort((a, b) => (b.eq ?? -1) - (a.eq ?? -1)).map(({ r, eq }) => {
    const st = s > 0 ? (r.prog >= 100 ? "已投产" : "在建 " + r.prog + "%") : (exitDone(r) ? "已退出" : "退出中");
    return `<li data-id="${esc(r.id)}" title="${esc(r.note)}"><span><b>${esc(r.name)}</b><em>${esc(byId[r.id].name)} · ${esc(r.co)} · ${st} · ${esc(r.end) || "–"}</em></span><span class="n ${s > 0 ? "pos" : "neg"}">${s > 0 ? "+" : "−"}${fmt(capVal(r))} <small>${esc(r.unit)}</small>${eq != null && r.unit !== "万吨/年" && r.unit !== EQU ? `<em>≈ ${fmt(eq)} ${esc(EQU)}</em>` : ""}</span></li>`;
  }).join("");
  let n = 0;
  const blocks = SIDES.map(S => {
    const B = capBuckets(capacity.filter(c => sideOf(c.id) === S.k), exits.filter(e => sideOf(e.id) === S.k));
    const add = B[0].eq + B[1].eq, cut = B[2].eq + B[3].eq, net = add - cut;
    const addRows = [...B[0].rows, ...B[1].rows], cutRows = [...B[2].rows, ...B[3].rows];
    B.forEach((b, i) => Object.entries(b.un).forEach(([u, v]) => { const key = (i < 2 ? "新增|" : "退出|") + u; unAll[key] = (unAll[key] || 0) + v; }));
    n += addRows.length + cutRows.length;
    const head = `<div class="cs-side-h"><h3>${S.t}</h3><span>${esc(S.d)}</span></div>`;
    if (!addRows.length && !cutRows.length) return `<div class="cs-side ${S.k} empty">${head}<p class="cnote">暂无已整理的项目，可在 data/capacity.js、data/exits.js 添加（节点属于：${esc(S.d)}）。</p></div>`;
    return `<div class="cs-side ${S.k}">${head}
      <div class="cs-big">${big("pos", "新增产能", "+" + fmt(add), `在建 ${fmt(B[0].eq)} + 已投产 ${fmt(B[1].eq)}`)}${big("neg", "退出产能", "−" + fmt(cut), `退出中 ${fmt(B[2].eq)} + 已退出 ${fmt(B[3].eq)}`)}${big(net < 0 ? "neg" : net > 0 ? "pos" : "", "净变化", netSgn(net), net < 0 ? `退出多于新增，${S.down}` : `新增多于退出，${S.up}`)}</div>
      <div class="cs-sub">${sub(B[0], "pos")}${sub(B[1], "pos")}${sub(B[2], "neg")}${sub(B[3], "neg")}</div>
      <details class="cs-list"><summary>查看${S.t}全部 ${addRows.length + cutRows.length} 个项目（点击项目定位到节点）</summary><div class="cs-cols"><div><h3>新增（${addRows.length}）</h3><ul>${items(addRows, 1) || "<li>暂无</li>"}</ul></div><div><h3>退出（${cutRows.length}）</h3><ul>${items(cutRows, -1) || "<li>暂无</li>"}</ul></div></div></details></div>`;
  }).join("");
  return `<div class="cs-h"><h2>产能变化汇总</h2><span>供应端、需求端分开统计 · 按今天统计，与上方年份无关：在建和退出中的项目全部计入，已投产/已退出的只计 ${esc(capFrom)} 以来的 · 单位统一折算为 <b>${esc(EQU)}</b></span></div>
    ${blocks}
    <p class="cnote">${esc(R.capEquivNote || "")}${Object.keys(unAll).length ? ` 未折算、未计入上面合计：${Object.entries(unAll).map(([k, v]) => `${k.split("|")[0]} ${fmt(v)} ${esc(k.split("|")[1])}`).join("，")}。` : ""}${cancel.length ? ` 另有 ${cancel.length} 个拟建项目已取消（${cancel.map(e => esc(e.name)).join("、")}），不计入。` : ""} 部分数字为估算（来源里标【估】），悬停项目看来源。</p>`;
}
$("#capsum").addEventListener("click", e => { const li = e.target.closest("li[data-id]"); if (li) select(li.dataset.id); });
function topCos(id) {
  const big = companies.filter(c => c.id === id && c.vals[pi] >= minShare).sort((a, b) => b.vals[pi] - a.vals[pi]);
  return big.length ? `<br><span style="color:${C["--ink2"]}">主要企业：</span>` + big.slice(0, 4).map(c => `${esc(c.name.split(" ")[0])} ${fmt(c.vals[pi])}%`).join("、") : "";
}
function companyBlock(id) {
  const cs = companies.filter(c => c.id === id && c.vals[pi] != null);
  if (!cs.length) return `<h3>主要企业（占比 ≥ ${minShare}%）</h3><p class="empty" style="font-size:13px">暂无数据，可在 data/companies.js 添加</p>`;
  const big = cs.filter(c => c.vals[pi] >= minShare).sort((a, b) => b.vals[pi] - a.vals[pi]);
  const rest = cs.length - big.length;
  const prev = pi > 0 ? pi - 1 : null;
  const top = big.reduce((a, c) => a + c.vals[pi], 0);
  return `<h3>主要企业（占比 ≥ ${minShare}%）</h3>` + (big.length ? `<ul class="fl co">${big.map(c => {
    const v = c.vals[pi], d = prev != null && c.vals[prev] != null ? v - c.vals[prev] : null;
    return `<li title="${esc(c.note)}"><span>${esc(c.name)}<em>${esc(c.role)}${d ? ` · 较 ${esc(periods[prev])} ${d > 0 ? "+" : "−"}${fmt(Math.abs(d))} 个百分点` : ""}</em></span><span class="n">${fmt(v)}%</span><span></span><span class="bar"><i style="width:${Math.min(100, v)}%"></i></span></li>`;
  }).join("")}</ul><p class="cnote">合计约 ${fmt(top)}%${rest ? `；另有 ${rest} 家低于 ${minShare}% 未显示` : ""}。占比为示例估算，鼠标悬停看来源。</p>` : `<p class="empty" style="font-size:13px">没有占比 ≥ ${minShare}% 的企业（已记录 ${rest} 家）</p>`);
}
function select(id) { sel = id; store.set("sel", id); renderAll(); if (innerWidth <= 1000) $("#detail").scrollIntoView({ behavior: "smooth", block: "start" }); }

// ---------- 总渲染 ----------
function renderAll() {
  readColors();
  document.querySelectorAll("#periods button").forEach(b => b.classList.toggle("on", +b.dataset.i === pi));
  document.querySelectorAll("#views button").forEach(b => b.classList.toggle("on", b.dataset.view === view));
  $("#graphView").hidden = view !== "graph";
  $("#tableView").hidden = view !== "table";
  $("#capsum").hidden = view !== "table";
  if (view === "table") $("#capsum").innerHTML = capSumHtml();
  $("#weeklyView").hidden = view !== "weekly";
  $("#priceView").hidden = view !== "price";
  const noPeriod = view === "weekly" || view === "price";
  $("#legend").hidden = noPeriod;
  $("#flowbar").hidden = noPeriod;
  renderFlowBar();
  $("#periods").style.visibility = noPeriod ? "hidden" : "";
  $("#kpis").hidden = view === "price";
  renderKpis();
  if (!$("#alerts").firstChild) renderAlerts();
  if (view === "graph") { renderGraph(); chart.resize(); } else if (view === "table") renderTable(); else if (view === "price") ChainPrice.render(); else renderWeekly();
  renderDetail();
}
$("#periods").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { pi = +b.dataset.i; store.set("period", periods[pi]); renderAll(); } });
$("#kpis").addEventListener("click", e => { if (e.target.closest(".kpi.go")) window.dispatchEvent(new CustomEvent("chain:view", { detail: "price" })); });
$("#views").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { view = b.dataset.view; store.set("view", view); renderAll(); } });
document.addEventListener("keydown", e => {
  if (e.target.closest("input,textarea")) return;
  if (e.key === "ArrowLeft" && pi > 0) { pi--; renderAll(); }
  if (e.key === "ArrowRight" && pi < periods.length - 1) { pi++; renderAll(); }
});
window.addEventListener("chain:view", e => { view = e.detail; store.set("view", view); renderAll(); scrollTo({ top: 0, behavior: "smooth" }); });
const onResize = () => { window.ChainPrice && ChainPrice.resize(); chart.resize(); trend && trend.resize(); wCharts.forEach(c => c.resize()); };
window.addEventListener("resize", onResize);
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", renderAll);
new MutationObserver(renderAll).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
renderAll();
}
