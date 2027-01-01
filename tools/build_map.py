#!/usr/bin/env python3
"""Build lookup/map/index.html: a US choropleth with a toggle between two
public EPA datasets of production sites by state:

  1. Chemical manufacturing/import sites - EPA TSCA Chemical Data Reporting
     (CDR), from lookup/data/companies.json  [default view]
  2. Pesticide-producing establishments - EPA national establishment list,
     from data/epa-establishments.csv

Plus ranked state tables and a secondary breakdown for each. Static output:
no runtime JS libraries, no API keys, no network. Re-run by hand after a data
refresh:  python3 -I tools/build_map.py
"""
import csv, json, math, html, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "epa-establishments.csv")
GEO = os.path.join(ROOT, "data", "us-states.geojson")
COMPANIES = os.path.join(ROOT, "lookup", "data", "companies.json")
INDEX = os.path.join(ROOT, "lookup", "data", "index.json")
PEST = os.path.join(ROOT, "lookup", "data", "pesticides.json")
OUT = os.path.join(ROOT, "lookup", "map", "index.html")

STATE_NAME = {
    "AL":"Alabama","AK":"Alaska","AZ":"Arizona","AR":"Arkansas","CA":"California",
    "CO":"Colorado","CT":"Connecticut","DE":"Delaware","DC":"District of Columbia",
    "FL":"Florida","GA":"Georgia","HI":"Hawaii","ID":"Idaho","IL":"Illinois",
    "IN":"Indiana","IA":"Iowa","KS":"Kansas","KY":"Kentucky","LA":"Louisiana",
    "ME":"Maine","MD":"Maryland","MA":"Massachusetts","MI":"Michigan","MN":"Minnesota",
    "MS":"Mississippi","MO":"Missouri","MT":"Montana","NE":"Nebraska","NV":"Nevada",
    "NH":"New Hampshire","NJ":"New Jersey","NM":"New Mexico","NY":"New York",
    "NC":"North Carolina","ND":"North Dakota","OH":"Ohio","OK":"Oklahoma","OR":"Oregon",
    "PA":"Pennsylvania","RI":"Rhode Island","SC":"South Carolina","SD":"South Dakota",
    "TN":"Tennessee","TX":"Texas","UT":"Utah","VT":"Vermont","VA":"Virginia",
    "WA":"Washington","WV":"West Virginia","WI":"Wisconsin","WY":"Wyoming",
    "PR":"Puerto Rico","VI":"U.S. Virgin Islands","GU":"Guam","MP":"Northern Mariana Islands","AS":"American Samoa",
}
NAME_CODE = {v: k for k, v in STATE_NAME.items()}
COUNTRY_NAME = {
    "CHN":"China","CAN":"Canada","IND":"India","MEX":"Mexico","JPN":"Japan","GBR":"United Kingdom",
    "KOR":"South Korea","DEU":"Germany","VNM":"Vietnam","TWN":"Taiwan","FRA":"France","ITA":"Italy",
    "ESP":"Spain","BRA":"Brazil","CHE":"Switzerland","NLD":"Netherlands","BEL":"Belgium","ISR":"Israel",
    "IRL":"Ireland","AUS":"Australia","THA":"Thailand","IDN":"Indonesia","MYS":"Malaysia","TUR":"Turkey",
    "SGP":"Singapore","ZAF":"South Africa","AUT":"Austria","SWE":"Sweden","POL":"Poland","PER":"Peru",
    "ARG":"Argentina","COL":"Colombia","CHL":"Chile","NZL":"New Zealand","HKG":"Hong Kong","DNK":"Denmark",
}
US_SET = {"USA", "US", "UNITED STATES"}

def nice(name):
    nm = name.title() if name.isupper() else name
    return nm

def trunc(s, n=34):
    return s if len(s) <= n else s[:n - 1].rstrip() + "\u2026"

# ---- CDR chemical sites (companies.json) --------------------------------
cj = json.load(open(COMPANIES, encoding="utf-8"))
cdr_by_state = collections.Counter()
cdr_comp_state = collections.defaultdict(collections.Counter)
cdr_comp_nat = collections.Counter()
cdr_withheld = 0
seen_site = set()
for parent, site, city, st in cj["cdr"]["sites"]:
    parent = (parent or "").strip(); site = (site or "").strip()
    city = (city or "").strip(); st = (st or "").strip().upper()
    key = (site, city, st)
    if key in seen_site:
        continue
    seen_site.add(key)
    if not st or st not in STATE_NAME:
        cdr_withheld += 1
        continue
    cdr_by_state[st] += 1
    if parent:
        cdr_comp_state[st][parent] += 1
        cdr_comp_nat[parent] += 1
cdr_total = sum(cdr_by_state.values())
cdr_states = len(cdr_by_state)
try:
    meta = json.load(open(INDEX, encoding="utf-8"))["meta"]
    cdr_cycle = meta.get("cycle", ""); cdr_chems = meta.get("chemicals", 0)
except Exception:
    cdr_cycle = ""; cdr_chems = 0

# ---- Pesticide establishments (CSV) -------------------------------------
rows = list(csv.reader(open(CSV, encoding="utf-8", errors="replace")))[1:]
seen = {}
for r in rows:
    if len(r) >= 6:
        seen[r[0].strip()] = r
plants = list(seen.values())
pest_by_state = collections.Counter()
pest_comp_state = collections.defaultdict(collections.Counter)
country_counter = collections.Counter()
pest_us = pest_foreign = 0
for r in plants:
    country = r[4].strip().upper(); company = r[5].strip(); st = r[3].strip().upper()
    if country in US_SET:
        if st not in STATE_NAME:
            continue
        pest_us += 1; pest_by_state[st] += 1
        if company:
            pest_comp_state[st][company] += 1
    else:
        pest_foreign += 1; country_counter[country] += 1
pest_states = len(pest_by_state)
try:
    epa_date = json.load(open(PEST, encoding="utf-8")).get("epaDate", "")
except Exception:
    epa_date = ""

# ---- Albers projection (lower 48) ---------------------------------------
LAT1, LAT2, LAT0, LON0 = 29.5, 45.5, 37.5, -96.0
r1, r2, r0, l0 = map(math.radians, (LAT1, LAT2, LAT0, LON0))
nn = (math.sin(r1) + math.sin(r2)) / 2
C = math.cos(r1) ** 2 + 2 * nn * math.sin(r1)
rho0 = math.sqrt(C - 2 * nn * math.sin(r0)) / nn
def albers(lon, lat):
    lam, phi = math.radians(lon), math.radians(lat)
    rho = math.sqrt(max(C - 2 * nn * math.sin(phi), 0)) / nn
    theta = nn * (lam - l0)
    return rho * math.sin(theta), rho0 - rho * math.cos(theta)

geo = json.load(open(GEO, encoding="utf-8"))
SKIP = {"Alaska", "Hawaii"}
def rings_of(g):
    if g["type"] == "Polygon":
        return g["coordinates"]
    if g["type"] == "MultiPolygon":
        return [ring for poly in g["coordinates"] for ring in poly]
    return []
feat, xs, ys = [], [], []
for f in geo["features"]:
    name = f["properties"].get("name", "")
    if name in SKIP or name not in NAME_CODE:
        continue
    pr = [[albers(lon, lat) for lon, lat in ring] for ring in rings_of(f["geometry"])]
    for ring in pr:
        for x, y in ring:
            xs.append(x); ys.append(y)
    feat.append((NAME_CODE[name], pr))
VBW, VBH, PAD = 960, 600, 20
minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
scale = min((VBW - 2 * PAD) / (maxx - minx), (VBH - 2 * PAD) / (maxy - miny))
offx = (VBW - (maxx - minx) * scale) / 2
offy = (VBH - (maxy - miny) * scale) / 2
sx = lambda x: offx + (x - minx) * scale
sy = lambda y: offy + (maxy - y) * scale

# ---- buckets / legends ---------------------------------------------------
CDR_BUCKETS = [[0,"#eef3f5"],[1,"#cfe3e7"],[25,"#9fc9d0"],[75,"#5aa6b1"],[150,"#2a7f8f"],[300,"#14505a"]]
CDR_LEGEND  = [["0","#eef3f5"],["1\u201324","#cfe3e7"],["25\u201374","#9fc9d0"],["75\u2013149","#5aa6b1"],["150\u2013299","#2a7f8f"],["300+","#14505a"]]
PEST_BUCKETS= [[0,"#eef3f5"],[1,"#cfe3e7"],[50,"#9fc9d0"],[150,"#5aa6b1"],[400,"#2a7f8f"],[800,"#14505a"]]
PEST_LEGEND = [["0","#eef3f5"],["1\u201349","#cfe3e7"],["50\u2013149","#9fc9d0"],["150\u2013399","#5aa6b1"],["400\u2013799","#2a7f8f"],["800+","#14505a"]]
def fill_for(count, buckets):
    f = buckets[0][1]
    for lo, col in buckets:
        if count >= lo:
            f = col
    return f
def legend_html(leg):
    return "".join(f'<span class="lg"><i style="background:{c}"></i>{lab}</span>' for lab, c in leg)

# ---- paths (default fill = CDR) -----------------------------------------
paths = []
for code, rings in feat:
    d = "".join("M" + " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in ring) + "Z" for ring in rings)
    cnt = cdr_by_state.get(code, 0)
    paths.append(f'<path d="{d}" fill="{fill_for(cnt, CDR_BUCKETS)}" data-s="{code}" tabindex="0" role="img" aria-label="{html.escape(STATE_NAME[code])}"/>')

# ---- tables --------------------------------------------------------------
def state_tbody(counts, comp_state):
    out = []
    for code, cnt in counts.most_common():
        tc = ", ".join(f"{html.escape(trunc(nice(a)))} ({b})" for a, b in comp_state[code].most_common(3))
        out.append(f"<tr><td>{html.escape(STATE_NAME[code])}</td><td class=num>{cnt:,}</td><td class=comp>{tc or '\u2014'}</td></tr>")
    return "".join(out)
cdr_tbody = state_tbody(cdr_by_state, cdr_comp_state)
pest_tbody = state_tbody(pest_by_state, pest_comp_state)

country_rows = "".join(
    f"<tr><td>{html.escape(COUNTRY_NAME.get(cc, cc))}</td><td class=num>{cnt:,}</td></tr>"
    for cc, cnt in country_counter.most_common(25))
natco_rows = "".join(
    f"<tr><td>{html.escape(trunc(nice(name), 40))}</td><td class=num>{cnt:,}</td></tr>"
    for name, cnt in cdr_comp_nat.most_common(15))

def tip_map(counts, comp_state):
    return {code: {"n": STATE_NAME[code], "c": cnt,
                   "t": [f"{html.escape(trunc(nice(a)))} ({b})" for a, b in comp_state[code].most_common(3)]}
            for code, cnt in counts.items()}
CNT = {"cdr": dict(cdr_by_state), "pest": dict(pest_by_state)}
BUCK = {"cdr": CDR_BUCKETS, "pest": PEST_BUCKETS}
TIP = {"cdr": tip_map(cdr_by_state, cdr_comp_state), "pest": tip_map(pest_by_state, pest_comp_state)}

cdr_top5 = ", ".join(f"{STATE_NAME[c]} ({n:,})" for c, n in cdr_by_state.most_common(5))
pest_top5 = ", ".join(f"{STATE_NAME[c]} ({n:,})" for c, n in pest_by_state.most_common(5))
cdr_top_code, cdr_top_n = cdr_by_state.most_common(1)[0]
pest_top_code, pest_top_n = pest_by_state.most_common(1)[0]
def stat(n, label):
    return f'<div><b>{n}</b><span>{label}</span></div>'
cdr_stats = "".join([stat(f"{cdr_total:,}", "US chemical manufacturing and import sites on record with EPA"),
                     stat(f"{cdr_states}", "states and territories with a site"),
                     stat(f"{cdr_chems:,}", f"chemicals in the {cdr_cycle} CDR cycle" if cdr_cycle else "chemicals in EPA's CDR"),
                     stat(f"{cdr_top_n:,}", f"sites in {STATE_NAME[cdr_top_code]}, the most of any state")])
pest_stats = "".join([stat(f"{pest_us:,}", "EPA-registered pesticide-producing plants in the US"),
                      stat(f"{pest_states}", "states and territories with a plant"),
                      stat(f"{pest_foreign:,}", "registered plants overseas"),
                      stat(f"{pest_top_n:,}", f"plants in {STATE_NAME[pest_top_code]}, the most of any state")])

CDR_CSS_NOTE = f"EPA CDR {cdr_cycle} cycle" if cdr_cycle else "EPA CDR"
PEST_CSS_NOTE = f"EPA data {epa_date}" if epa_date else "EPA establishment list"

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>US Chemical &amp; Pesticide Plant Map: Producers by State | Made in America Chemicals</title>
<meta name="description" content="Interactive US map of chemical manufacturing sites (EPA Chemical Data Reporting) and pesticide-producing plants by state, with the top companies in each state. Free, from public EPA data.">
<meta name="robots" content="index, follow">
<link rel="canonical" href="https://cacho55.com/map/">
<meta property="og:type" content="website">
<meta property="og:title" content="US chemical &amp; pesticide plant map, by state">
<meta property="og:description" content="Where US chemical and pesticide production sites are, by state and company. Free, from public EPA data.">
<meta property="og:url" content="https://cacho55.com/map/">
<meta property="og:image" content="https://cacho55.com/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://cacho55.com/og.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/lookup.css">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-FSLYPCP9PD"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-FSLYPCP9PD');</script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Dataset","name":"US chemical and pesticide production sites by state","description":"Counts of US chemical manufacturing/import sites (EPA Chemical Data Reporting) and EPA-registered pesticide-producing establishments, by US state and company, from public EPA data.","creator":{{"@type":"Organization","name":"cacho55"}},"isAccessibleForFree":true,"url":"https://cacho55.com/map/","keywords":["chemical plants","chemical manufacturers","pesticide producers","US chemical production","EPA CDR","EPA establishments"],"spatialCoverage":"United States"}}</script>
<style>
  .map-wrap{{max-width:980px;margin:0 auto}}
  .mp-toggle{{display:inline-flex;border:1px solid var(--line2);border-radius:6px;overflow:hidden;margin:.2rem 0 1rem;flex-wrap:wrap}}
  .mp-toggle button{{font:inherit;font-size:.9rem;font-weight:600;padding:.5rem .9rem;border:0;background:#fff;color:var(--muted);cursor:pointer}}
  .mp-toggle button+button{{border-left:1px solid var(--line2)}}
  .mp-toggle button[aria-pressed=true]{{background:var(--teal);color:#fff}}
  .usmap{{width:100%;height:auto;display:block;background:#fff;border:1px solid var(--line);border-radius:6px}}
  .usmap path{{stroke:#fff;stroke-width:.6;cursor:pointer;transition:fill .12s}}
  .usmap path:hover,.usmap path:focus{{stroke:var(--ink);stroke-width:1.2;outline:none}}
  .mp-legend{{display:flex;gap:1rem;flex-wrap:wrap;margin:.6rem 0 0;font-size:.8rem;color:var(--muted);align-items:center}}
  .mp-legend .lg{{display:inline-flex;align-items:center;gap:.35rem}}
  .mp-legend i{{width:14px;height:14px;border-radius:3px;display:inline-block;border:1px solid rgba(0,0,0,.08)}}
  .mp-tip{{position:fixed;z-index:20;pointer-events:none;background:var(--ink);color:#fff;padding:.5rem .7rem;border-radius:5px;font-size:.82rem;max-width:260px;box-shadow:0 4px 14px rgba(0,0,0,.25);opacity:0;transition:opacity .08s}}
  .mp-tip b{{display:block;font-size:.9rem;margin-bottom:.15rem}}
  .mp-tip .c{{color:#9cc3ef;font-weight:600}}
  .mp-tip ul{{margin:.3rem 0 0;padding-left:1rem}}
  table.mp{{width:100%;border-collapse:collapse;font-size:.9rem;margin:.4rem 0}}
  table.mp th{{text-align:left;border-bottom:2px solid var(--line2);padding:.4rem .5rem;color:var(--muted);font-size:.78rem;text-transform:uppercase;letter-spacing:.03em}}
  table.mp td{{padding:.4rem .5rem;border-bottom:1px solid var(--line)}}
  table.mp td.num{{text-align:right;font-variant-numeric:tabular-nums;font-family:var(--mono,monospace)}}
  table.mp td.comp{{color:var(--muted);font-size:.84rem}}
  .cl .mp-stats{{margin:0 0 1rem}}
  .mp-cols{{display:grid;grid-template-columns:1.6fr 1fr;gap:1.5rem}}
  @media(max-width:760px){{.mp-cols{{grid-template-columns:1fr}}}}
</style>
</head>
<body class="cl-page">
<div class="cl"><a class="skip-link" href="#map">Skip to the map</a></div>
<header class="cl-top"><div class="cl-top-in"><a href="/" class="cl-brand"><strong>cacho55</strong></a></div></header>
<main><div class="cl map-wrap">
  <section class="cl-hero">
    <p class="eyebrow">US chemical supply data</p>
    <h1>US chemical &amp; pesticide plant map</h1>
    <p class="cl-lede">Where US chemical and pesticide plants are, by state, from public EPA data.</p>
  </section>

  <section id="map">
    <div class="mp-toggle" role="group" aria-label="Choose dataset">
      <button type="button" data-set="cdr" aria-pressed="true">Chemical sites &middot; EPA CDR</button>
      <button type="button" data-set="pest" aria-pressed="false">Pesticide plants &middot; EPA</button>
    </div>
    <section class="cl-stats mp-stats" data-view="cdr" aria-label="Chemical site figures">{cdr_stats}</section>
    <section class="cl-stats mp-stats" data-view="pest" aria-label="Pesticide plant figures" hidden>{pest_stats}</section>
    <svg class="usmap" viewBox="0 0 {VBW} {VBH}" role="group" aria-label="Choropleth map of US production sites by state">
      {''.join(paths)}
    </svg>
    <div class="mp-legend" data-view="cdr"><span style="color:var(--ink);font-weight:600">Chemical sites per state</span>{legend_html(CDR_LEGEND)}</div>
    <div class="mp-legend" data-view="pest" hidden><span style="color:var(--ink);font-weight:600">Pesticide plants per state</span>{legend_html(PEST_LEGEND)}</div>
    <p class="cl-small" style="margin-top:.5rem;color:var(--muted)">Alaska, Hawaii and territories are in the table. Hover or tap a state for its top companies.</p>
  </section>

  <div data-view="cdr">
    <section class="mp-cols">
      <div>
        <h2>Chemical manufacturing sites by US state</h2>
        <table class="mp"><thead><tr><th>State</th><th class="num">Sites</th><th>Top companies (sites)</th></tr></thead><tbody>{cdr_tbody}</tbody></table>
      </div>
      <div>
        <h2>Most sites by company</h2>
        <table class="mp"><thead><tr><th>Company</th><th class="num">Sites</th></tr></thead><tbody>{natco_rows}</tbody></table>
        <p class="cl-small" style="color:var(--muted)">Top 15 by US site count. {cdr_withheld} site(s) withheld as confidential. From EPA Chemical Data Reporting ({cdr_cycle}).</p>
      </div>
    </section>
  </div>

  <div data-view="pest" hidden>
    <section class="mp-cols">
      <div>
        <h2>Pesticide-producing plants by US state</h2>
        <table class="mp"><thead><tr><th>State</th><th class="num">Plants</th><th>Top companies (plants)</th></tr></thead><tbody>{pest_tbody}</tbody></table>
      </div>
      <div>
        <h2>Overseas producers by country</h2>
        <table class="mp"><thead><tr><th>Country</th><th class="num">Plants</th></tr></thead><tbody>{country_rows}</tbody></table>
        <p class="cl-small" style="color:var(--muted)">Top 25 of {len(country_counter)} countries. {pest_foreign:,} overseas plants in all.</p>
      </div>
    </section>
  </div>

  <section class="cl-cta" aria-labelledby="cta-h">
    <p class="eyebrow">Free report</p>
    <h2 id="cta-h">US supply report for your raw materials</h2>
    <p>List the raw materials you buy. We'll send the US producers, plant locations and reported volumes for each one.</p>
    <p class="cl-small"><a href="/demo/">See the live supply-risk demo &rarr;</a> &nbsp;&middot;&nbsp; <a href="/">Back to the chemical lookup &rarr;</a></p>
  </section>

  <section class="cl-about">
    <h2>About this map</h2>
    <p><strong>Chemical sites</strong> come from EPA's Toxic Substances Control Act <a href="https://www.epa.gov/chemical-data-reporting" target="_blank" rel="noopener noreferrer">Chemical Data Reporting</a> ({cdr_cycle}): US sites that reported making or importing a listed chemical above a volume threshold. <strong>Pesticide plants</strong> come from EPA's national list of active registered pesticide-producing establishments ({PEST_CSS_NOTE}).</p>
    <ul>
      <li><strong>Two different registers.</strong> A general chemical plant usually reports to CDR; a pesticide/biocide producer registers with EPA's pesticide office. Coatings raw materials &mdash; resins, TiO&#8322;, solvents &mdash; sit in the chemical-sites view.</li>
      <li><strong>Counts are sites, not volumes.</strong> The map shows where sites are on record, not how much they make, outages, or current availability.</li>
      <li><strong>Lower 48 on the map; everything in the tables.</strong> Alaska, Hawaii and territories are listed below. A handful of sites keep their location confidential.</li>
    </ul>
  </section>
</div></main>
<footer class="cl-foot"><div class="cl-foot-in"><p>&copy; 2026 cacho55 &middot; Data: US EPA</p></div></footer>
<div class="mp-tip" id="tip" role="status" aria-live="polite"></div>
<script>
const CNT={json.dumps(CNT, separators=(',', ':'))};
const BUCK={json.dumps(BUCK, separators=(',', ':'))};
const TIP={json.dumps(TIP, separators=(',', ':'))};
let view="cdr";
const tip=document.getElementById('tip');
function fillFor(c,b){{let f=b[0][1];for(const g of b){{if(c>=g[0])f=g[1];}}return f;}}
function render(v){{
  view=v;
  document.querySelectorAll('.usmap path').forEach(p=>{{
    const c=CNT[v][p.getAttribute('data-s')]||0;
    p.setAttribute('fill',fillFor(c,BUCK[v]));
  }});
  document.querySelectorAll('[data-view]').forEach(el=>{{
    if(el.getAttribute('data-view')===v)el.removeAttribute('hidden');else el.setAttribute('hidden','');
  }});
  document.querySelectorAll('.mp-toggle button').forEach(b=>b.setAttribute('aria-pressed',String(b.getAttribute('data-set')===v)));
}}
document.querySelectorAll('.mp-toggle button').forEach(b=>b.addEventListener('click',()=>render(b.getAttribute('data-set'))));
function show(el,ev){{
  const d=TIP[view][el.getAttribute('data-s')];
  let h;
  if(d){{h='<b>'+d.n+'</b><span class="c">'+d.c.toLocaleString()+'</span>';if(d.t&&d.t.length)h+='<ul><li>'+d.t.join('</li><li>')+'</li></ul>';}}
  else{{h='<b>'+el.getAttribute('aria-label')+'</b><span class="c">0</span>';}}
  tip.innerHTML=h;tip.style.opacity='1';
  const x=(ev.clientX||0)+14,y=(ev.clientY||0)+14;
  tip.style.left=Math.min(x,innerWidth-270)+'px';tip.style.top=Math.min(y,innerHeight-120)+'px';
}}
function hide(){{tip.style.opacity='0';}}
document.querySelectorAll('.usmap path').forEach(p=>{{
  p.addEventListener('mousemove',e=>show(p,e));
  p.addEventListener('mouseleave',hide);
  p.addEventListener('focus',()=>{{const r=p.getBoundingClientRect();show(p,{{clientX:r.left+r.width/2,clientY:r.top}});}});
  p.addEventListener('blur',hide);
}});
</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(HTML)
print(f"wrote {OUT}")
print(f"CDR chemical sites: {cdr_total:,} across {cdr_states} states | top: {STATE_NAME[cdr_top_code]} ({cdr_top_n:,})")
print(f"Pesticide plants (US): {pest_us:,} across {pest_states} states | foreign: {pest_foreign:,} | top: {STATE_NAME[pest_top_code]}")
print(f"paths drawn: {len(paths)}")
