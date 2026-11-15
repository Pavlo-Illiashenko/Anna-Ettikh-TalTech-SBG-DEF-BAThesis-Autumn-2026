"""
12.3. Dashboard page: a self-contained web page that lets a reader explore the
valuation ratios by country, region and sector.

What it does
    Writes one HTML file with the aggregates of 12.2 embedded (no other data,
    no external requests except two Google Fonts). The page offers:
      - a ratio switch (EV/Sales, EV/EBITDA, P/E) and region / sector filters in one row;
      - country medians with interquartile ranges (log scale), or, with a sector
        chosen, the same sector across countries;
      - the distribution of the log ratio; sector medians; a country x sector
        heat-map relative to each sector's global median;
      - the US vs Western Europe gaps and the share of variance explained;
      - a table view of the country statistics, hover tooltips, light and dark themes.
    The page is published as a claude.ai artifact (private until shared); the
    same views exist as a static PDF appendix (12.4).

Reads:
    Output/12. Thesis figures and dashboard/12.2. Dashboard aggregates.json

Produces:
    Output/12. Thesis figures and dashboard/12.3. Valuation multiples atlas.html

Run from the project folder:  python "Scripts/12. Thesis figures and dashboard/12.3. Dashboard page.py"
"""

import json

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_JSON = "Output/12. Thesis figures and dashboard/12.2. Dashboard aggregates.json"
OUT_HTML = "Output/12. Thesis figures and dashboard/12.3. Valuation multiples atlas.html"

TEMPLATE = r"""<title>Valuation Multiples Atlas</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* Layout: one reading column of panels; the filter row sits above every chart it controls. */
:root{
  --bg:#f5f7f9; --panel:#ffffff; --ink:#111518; --ink2:#4d5660; --ink3:#7b858f; --rule:#dfe4e9;
  --accent:#2a78d6; --accent-soft:#2a78d633; --warm:#e34948; --mid:#eef0ee; --focus:#1c5cab;
  --display:"Bricolage Grotesque", "Avenir Next", "Segoe UI", sans-serif;
  --body:"IBM Plex Sans", "Helvetica Neue", Arial, sans-serif;
  --mono:"IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#121518; --panel:#1a1e22; --ink:#eef1f3; --ink2:#b4bdc5; --ink3:#86909a; --rule:#2c3238;
  --accent:#3987e5; --accent-soft:#3987e540; --warm:#e66767; --mid:#383835; --focus:#86b6ef; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#121518; --panel:#1a1e22; --ink:#eef1f3; --ink2:#b4bdc5; --ink3:#86909a; --rule:#2c3238;
  --accent:#3987e5; --accent-soft:#3987e540; --warm:#e66767; --mid:#383835; --focus:#86b6ef; color-scheme:dark}
body{background:var(--bg);color:var(--ink);font-family:var(--body);font-size:15px;line-height:1.5}
.wrap{max-width:1080px;margin:0 auto;padding-block:28px 48px;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));
  display:grid;gap:20px}
header{display:grid;gap:8px}
h1{font-family:var(--display);font-weight:700;font-size:clamp(28px,5vw,44px);line-height:1.05;margin:0;letter-spacing:-.01em;text-wrap:balance}
.lede{margin:0;color:var(--ink2);max-width:66ch}
.meta{font-family:var(--mono);font-size:12px;color:var(--ink3);letter-spacing:.02em}
.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.stat{background:var(--panel);border:1px solid var(--rule);border-radius:6px;padding:12px 14px;display:grid;gap:2px}
.stat .k{font-size:12px;color:var(--ink3);text-transform:uppercase;letter-spacing:.06em}
.stat .v{font-family:var(--display);font-size:28px;font-weight:500;font-variant-numeric:tabular-nums}
.stat .s{font-size:12px;color:var(--ink2);font-variant-numeric:tabular-nums}
.filters{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:end;position:sticky;top:env(safe-area-inset-top,0px);
  background:var(--bg);padding-block:10px;z-index:5;border-bottom:1px solid var(--rule)}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:10;background:var(--bg)}
.seg{display:inline-flex;border:1px solid var(--rule);border-radius:6px;overflow:hidden;background:var(--panel)}
.seg button{font:500 14px var(--body);color:var(--ink2);background:none;border:0;padding:7px 12px;cursor:pointer}
.seg button[aria-pressed="true"]{background:var(--accent);color:#fff}
.seg button:focus-visible,select:focus-visible,.link:focus-visible{outline:2px solid var(--focus);outline-offset:2px}
label.f{display:grid;gap:3px;font-size:12px;color:var(--ink3);text-transform:uppercase;letter-spacing:.06em}
select{font:14px var(--body);color:var(--ink);background:var(--panel);border:1px solid var(--rule);border-radius:6px;padding:6px 8px;min-width:0;max-width:100%}
.panel{background:var(--panel);border:1px solid var(--rule);border-radius:8px;padding:16px;display:grid;gap:10px;min-width:0}
.panel h2{font-family:var(--display);font-weight:500;font-size:20px;margin:0;text-wrap:balance}
.panel .sub{margin:0;color:var(--ink2);font-size:13px;max-width:72ch}
.grid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
svg text{fill:var(--ink2);font-family:var(--body);font-size:11px}
svg .tick line{stroke:var(--rule)}
.chart{width:100%;overflow-x:auto}
.tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--bg);font-size:12px;padding:6px 8px;border-radius:4px;
  font-variant-numeric:tabular-nums;max-width:260px;z-index:20}
.link{background:none;border:0;color:var(--accent);font:500 13px var(--body);cursor:pointer;padding:0;justify-self:start}
table{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}
th,td{text-align:right;padding:5px 8px;border-bottom:1px solid var(--rule)} th:first-child,td:first-child{text-align:left}
th{color:var(--ink3);font-weight:500;font-size:12px;text-transform:uppercase;letter-spacing:.05em}
.tablewrap{overflow-x:auto;max-height:420px}
.note{font-size:12px;color:var(--ink3);max-width:80ch}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--ink2);align-items:center}
.sw{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:-2px;margin-right:5px}
@media (max-width:720px){.grid2{grid-template-columns:1fr}.stats{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style>

<div class="wrap">
  <header>
    <span class="meta" id="period"></span>
    <h1>Valuation Multiples Atlas</h1>
    <p class="lede">How the market values listed companies across about forty countries and eleven sectors, from a BA thesis sample of the Vanguard Total World Stock ETF. Every figure is a group statistic over at least ten firms.</p>
  </header>
  <div class="stats" id="stats"></div>
  <div class="filters" role="group" aria-label="Filters">
    <div class="seg" id="ratioSeg" role="group" aria-label="Valuation ratio"></div>
    <label class="f" for="region">Region<select id="region"></select></label>
    <label class="f" for="sector">Sector<select id="sector"></select></label>
  </div>
  <section class="panel">
    <h2 id="countryTitle">Country medians</h2>
    <p class="sub" id="countrySub"></p>
    <div class="chart" id="countryChart"></div>
    <button class="link" id="tableToggle" aria-expanded="false">Show as table</button>
    <div class="tablewrap" id="tableWrap" hidden></div>
  </section>
  <div class="grid2">
    <section class="panel"><h2>Distribution</h2><p class="sub" id="histSub"></p><div class="chart" id="hist"></div></section>
    <section class="panel"><h2>Sector medians</h2><p class="sub">Median and interquartile range by sector, log scale. Financial firms have no EV ratios.</p><div class="chart" id="sectors"></div></section>
  </div>
  <section class="panel">
    <h2>Same sector, different country</h2>
    <p class="sub">Each cell is a country's median divided by the global median of the same sector. Blue means valued above the sector elsewhere, red below. Blank cells have fewer than ten firms.</p>
    <div class="legend" id="heatLegend"></div>
    <div class="chart" id="heat"></div>
  </section>
  <div class="grid2">
    <section class="panel"><h2>United States vs Western Europe</h2><p class="sub">How much higher the US median is, raw and within sectors (log-ratio regression with sector fixed effects).</p><div class="chart" id="gap"></div></section>
    <section class="panel"><h2>What explains the spread</h2><p class="sub">Share of the cross-firm variance of the log ratio explained by country, sector and firm characteristics (R², OLS fixed effects).</p><div class="chart" id="var"></div></section>
  </div>
  <p class="note" id="footnote"></p>
</div>
<div class="tip" id="tip" hidden></div>

<script>
const DATA = __DATA__;
const RATIOS = ["EV/Sales","EV/EBITDA","P/E"];
let state = {ratio:"EV/Sales", region:"All", sector:"All"};
try { const s = JSON.parse(localStorage.getItem("atlas-state")||"null"); if (s && RATIOS.includes(s.ratio)) state = Object.assign(state, s); } catch(e) {}
const $ = id => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
const fmt = v => (v >= 100 ? v.toFixed(0) : v >= 10 ? v.toFixed(1) : v.toFixed(2)) + "×";
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function el(tag, attrs, parent){ const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
const tip = $("tip");
function showTip(ev, html){ tip.innerHTML = html; tip.hidden = false; const x = Math.min(ev.clientX + 14, innerWidth - 270); tip.style.left = x + "px"; tip.style.top = (ev.clientY + 14) + "px"; }
function hideTip(){ tip.hidden = true; }
function save(){ try { localStorage.setItem("atlas-state", JSON.stringify(state)); } catch(e) {} }
function width(node){ return Math.max(300, node.clientWidth || 600); }
function logScale(lo, hi, x0, x1){ const a = Math.log(lo), b = Math.log(hi); return v => x0 + (Math.log(v) - a) / (b - a) * (x1 - x0); }
function niceTicks(lo, hi){ return [0.1,0.2,0.5,1,2,5,10,20,50,100,200,500,1000].filter(t => t >= lo && t <= hi); }

function dotPlot(node, rows, labelFn){
  node.innerHTML = "";
  if (!rows.length){ node.textContent = "No group with at least ten firms for this choice."; return; }
  const W = width(node), labW = Math.min(190, W * 0.38), rowH = 20, top = 8, H = top + rows.length * rowH + 26;
  const lo = Math.min(...rows.map(r => r.p25)) * 0.85, hi = Math.max(...rows.map(r => r.p75)) * 1.15;
  const x = logScale(lo, hi, labW + 8, W - 12);
  const svg = el("svg", {viewBox:`0 0 ${W} ${H}`, width:W, height:H, role:"img", "aria-label":"Medians with interquartile ranges"}, node);
  for (const t of niceTicks(lo, hi)){ const g = el("g", {class:"tick"}, svg); el("line", {x1:x(t), x2:x(t), y1:top, y2:H - 22}, g); const tx = el("text", {x:x(t), y:H - 8, "text-anchor":"middle"}, g); tx.textContent = t + "×"; }
  rows.forEach((r, i) => {
    const y = top + i * rowH + rowH / 2;
    const lab = el("text", {x:labW, y:y + 4, "text-anchor":"end"}, svg); lab.textContent = labelFn(r);
    el("line", {x1:x(r.p25), x2:x(r.p75), y1:y, y2:y, stroke:css("--accent-soft"), "stroke-width":6, "stroke-linecap":"round"}, svg);
    el("circle", {cx:x(r.median), cy:y, r:4.5, fill:css("--accent")}, svg);
    const hit = el("rect", {x:0, y:y - rowH / 2, width:W, height:rowH, fill:"transparent"}, svg);
    hit.addEventListener("mousemove", ev => showTip(ev, `<b>${labelFn(r)}</b><br>median ${fmt(r.median)} · IQR ${fmt(r.p25)}–${fmt(r.p75)}<br>${r.n} firms`));
    hit.addEventListener("mouseleave", hideTip);
  });
}

function renderStats(){
  $("stats").innerHTML = RATIOS.map(k => { const d = DATA.ratios[k]; return `<div class="stat"><span class="k">${k} median</span><span class="v">${fmt(d.median)}</span><span class="s">${d.n.toLocaleString("en")} firms</span></div>`; }).join("");
}

function renderFilters(){
  $("ratioSeg").innerHTML = RATIOS.map(k => `<button type="button" aria-pressed="${k === state.ratio}" data-r="${k}">${k}</button>`).join("");
  $("ratioSeg").querySelectorAll("button").forEach(b => b.onclick = () => { state.ratio = b.dataset.r; save(); renderAll(); });
  const d = DATA.ratios[state.ratio];
  const regions = ["All", ...[...new Set(d.regions.map(r => r.region))].sort()];
  const sectors = ["All", ...d.sectors.map(s => s.sector).sort()];
  if (!regions.includes(state.region)) state.region = "All";
  if (!sectors.includes(state.sector)) state.sector = "All";
  $("region").innerHTML = regions.map(r => `<option ${r === state.region ? "selected" : ""}>${r}</option>`).join("");
  $("sector").innerHTML = sectors.map(s => `<option ${s === state.sector ? "selected" : ""}>${s}</option>`).join("");
}

function countryRows(){
  const d = DATA.ratios[state.ratio];
  const regionOf = Object.fromEntries(d.countries.map(c => [c.country, c.region]));
  let rows = state.sector === "All" ? d.countries.slice() : d.country_sector.filter(c => c.sector === state.sector).map(c => Object.assign({region: regionOf[c.country]}, c));
  if (state.region !== "All") rows = rows.filter(r => r.region === state.region);
  return rows.sort((a, b) => b.median - a.median);
}

function renderCountries(){
  const rows = countryRows();
  $("countryTitle").textContent = state.sector === "All" ? `${state.ratio} by country` : `${state.ratio} in ${state.sector}, by country`;
  $("countrySub").textContent = `Median (dot) and interquartile range (bar), log scale; ${rows.length} countries with at least ten firms` + (state.region !== "All" ? ` in ${state.region}.` : ".");
  dotPlot($("countryChart"), rows, r => `${r.country} (${r.n})`);
  $("tableWrap").innerHTML = `<table><thead><tr><th>Country</th><th>Region</th><th>Firms</th><th>25th pct</th><th>Median</th><th>75th pct</th></tr></thead><tbody>` +
    rows.map(r => `<tr><td>${r.country}</td><td>${r.region || ""}</td><td>${r.n}</td><td>${fmt(r.p25)}</td><td>${fmt(r.median)}</td><td>${fmt(r.p75)}</td></tr>`).join("") + `</tbody></table>`;
}

function renderHist(){
  const h = DATA.ratios[state.ratio].histogram, node = $("hist"); node.innerHTML = "";
  const W = width(node), H = 220, l = 34, b = 26, t = 8;
  const n = h.counts.length, maxC = Math.max(...h.counts);
  const x = i => l + (i / n) * (W - l - 8), y = c => t + (1 - c / maxC) * (H - t - b);
  const svg = el("svg", {viewBox:`0 0 ${W} ${H}`, width:W, height:H, role:"img", "aria-label":"Histogram of the log ratio"}, node);
  h.counts.forEach((c, i) => { const r = el("rect", {x:x(i) + 1, y:y(c), width:Math.max(1, x(i + 1) - x(i) - 2), height:H - b - y(c), fill:css("--accent"), rx:1}, svg);
    r.addEventListener("mousemove", ev => showTip(ev, `${fmt(Math.exp(h.log_edges[i]))}–${fmt(Math.exp(h.log_edges[i + 1]))}<br>${c} firms`)); r.addEventListener("mouseleave", hideTip); });
  const lo = h.log_edges[0], hi = h.log_edges[n];
  for (const v of niceTicks(Math.exp(lo), Math.exp(hi))){ const xx = l + (Math.log(v) - lo) / (hi - lo) * (W - l - 8); const tx = el("text", {x:xx, y:H - 8, "text-anchor":"middle"}, svg); tx.textContent = v + "×"; }
  const med = Math.log(DATA.ratios[state.ratio].median), xm = l + (med - lo) / (hi - lo) * (W - l - 8);
  el("line", {x1:xm, x2:xm, y1:t, y2:H - b, stroke:css("--ink"), "stroke-dasharray":"4 3"}, svg);
  $("histSub").textContent = `${DATA.ratios[state.ratio].n.toLocaleString("en")} firms, log scale; dashed line = median ${fmt(DATA.ratios[state.ratio].median)}. Tails beyond the 1st and 99th percentile are in the end bins.`;
}

function renderHeat(){
  const d = DATA.ratios[state.ratio], node = $("heat"); node.innerHTML = "";
  const counts = {}; d.country_sector.forEach(c => counts[c.country] = (counts[c.country] || 0) + c.n);
  let countries = Object.keys(counts).sort((a, b) => counts[b] - counts[a]).slice(0, 14);
  if (state.region !== "All"){ const reg = Object.fromEntries(d.countries.map(c => [c.country, c.region])); countries = Object.keys(counts).filter(c => reg[c] === state.region).sort((a, b) => counts[b] - counts[a]); }
  const sectors = [...new Set(d.country_sector.map(c => c.sector))].sort();
  const cell = {}; d.country_sector.forEach(c => cell[c.country + "|" + c.sector] = c);
  if (!countries.length){ node.textContent = "No cell with at least ten firms for this region."; return; }
  const W = Math.max(640, width(node)), labW = 140, top = 92, cw = (W - labW - 8) / sectors.length, ch = 26, H = top + countries.length * ch + 4;
  const svg = el("svg", {viewBox:`0 0 ${W} ${H}`, width:W, height:H, role:"img", "aria-label":"Country by sector heat map"}, node);
  const blue = css("--accent"), red = css("--warm"), mid = css("--mid");
  const mix = (a, b, t) => { const p = h => [1,3,5].map(i => parseInt(h.slice(i, i + 2), 16)); const A = p(a), B = p(b); return "rgb(" + A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(",") + ")"; };
  const color = r => { const v = Math.max(-1, Math.min(1, Math.log(r) / Math.log(3))); return v >= 0 ? mix(mid, blue, v) : mix(mid, red, -v); };
  sectors.forEach((s, j) => { const tx = el("text", {x:0, y:0, transform:`translate(${labW + j * cw + cw / 2},${top - 6}) rotate(-38)`}, svg); tx.textContent = s; });
  countries.forEach((c, i) => { const lab = el("text", {x:labW - 6, y:top + i * ch + ch / 2 + 4, "text-anchor":"end"}, svg); lab.textContent = c;
    sectors.forEach((s, j) => { const v = cell[c + "|" + s]; if (!v) return;
      const r = el("rect", {x:labW + j * cw + 1, y:top + i * ch + 1, width:cw - 2, height:ch - 2, rx:2, fill:color(v.relative_to_sector)}, svg);
      const tx = el("text", {x:labW + j * cw + cw / 2, y:top + i * ch + ch / 2 + 4, "text-anchor":"middle", style:"fill:var(--ink);font-size:10px"}, svg); tx.textContent = v.relative_to_sector.toFixed(1);
      r.addEventListener("mousemove", ev => showTip(ev, `<b>${c} · ${s}</b><br>median ${fmt(v.median)} = ${v.relative_to_sector.toFixed(2)}× the sector's global median<br>${v.n} firms`)); r.addEventListener("mouseleave", hideTip); }); });
  $("heatLegend").innerHTML = `<span><span class="sw" style="background:${color(1/3)}"></span>⅓ of sector median or less</span><span><span class="sw" style="background:${mid}"></span>same as sector</span><span><span class="sw" style="background:${color(3)}"></span>3× sector median or more</span>`;
}

function bars(node, rows, valueKey, labelKey, unit){
  node.innerHTML = ""; const W = width(node), labW = 120, rowH = 26, H = rows.length * rowH + 10;
  const maxV = Math.max(...rows.map(r => r[valueKey])) * 1.15;
  const svg = el("svg", {viewBox:`0 0 ${W} ${H}`, width:W, height:H, role:"img"}, node);
  rows.forEach((r, i) => { const y = 4 + i * rowH; const lab = el("text", {x:labW - 6, y:y + rowH / 2 + 2, "text-anchor":"end"}, svg); lab.textContent = r[labelKey];
    const w = (W - labW - 60) * r[valueKey] / maxV; el("rect", {x:labW, y:y + 4, width:Math.max(1, w), height:rowH - 10, rx:2, fill:r.color || css("--accent")}, svg);
    const tx = el("text", {x:labW + w + 6, y:y + rowH / 2 + 2}, svg); tx.textContent = unit(r[valueKey]); });
}

function renderGapVar(){
  const g = DATA.us_vs_western_europe.find(x => x.ratio === state.ratio);
  bars($("gap"), [{l:"Raw gap", v:g.gap_raw_pct}, {l:"Within sector", v:g.gap_within_sector_pct, color:css("--ink3")}], "v", "l", v => "+" + v.toFixed(0) + "%");
  const order = ["country", "sector", "country + sector", "country + sector + firm variables"];
  const rows = order.map(m => { const r = DATA.variance_explained.find(x => x.ratio === state.ratio && x.model === m); return {l: m.replace(" + firm variables", " + firm"), v: r.r2}; });
  bars($("var"), rows, "v", "l", v => (v * 100).toFixed(0) + "%");
}

function renderAll(){ renderFilters(); renderCountries(); renderHist(); dotPlot($("sectors"), DATA.ratios[state.ratio].sectors.slice().sort((a, b) => b.median - a.median), r => `${r.sector} (${r.n})`); renderHeat(); renderGapVar(); }

$("period").textContent = DATA.period;
$("footnote").textContent = `${DATA.universe}. ${DATA.sample}. Medians, quartiles and counts only; no firm-level data. Groups with fewer than ${DATA.min_cell} firms are not shown. Part of the BA thesis "Predictors of valuation ratios: evidence from a global sample of listed companies" (Anna Ettikh, TalTech, 2026).`;
$("region").onchange = e => { state.region = e.target.value; save(); renderAll(); };
$("sector").onchange = e => { state.sector = e.target.value; save(); renderAll(); };
$("tableToggle").onclick = () => { const w = $("tableWrap"), open = w.hidden; w.hidden = !open; $("tableToggle").setAttribute("aria-expanded", String(open)); $("tableToggle").textContent = open ? "Hide table" : "Show as table"; };
renderStats(); renderAll();
let rt; addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(renderAll, 150); });
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", renderAll);
new MutationObserver(renderAll).observe(document.documentElement, {attributes:true, attributeFilter:["data-theme"]});
</script>
"""


def main():
    with open(IN_JSON, encoding="utf-8") as fh:
        data = json.load(fh)
    html = TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    with open(OUT_HTML, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"Wrote: {OUT_HTML} ({len(html) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
