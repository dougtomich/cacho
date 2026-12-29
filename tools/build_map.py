#!/usr/bin/env python3
"""Build lookup/map/index.html: a static US choropleth of EPA-registered
producing-plant counts by state, plus ranked state and country tables.

Sources (public):
  data/epa-establishments.csv  - EPA national list of active registered
                                 pesticide-producing establishments.
  data/us-states.geojson       - US state polygons (public domain).

Static output: no runtime JS libraries, no API keys, no network. Re-run by hand
after the establishments CSV is refreshed:  python3 -I tools/build_map.py
"""
import csv, json, math, html, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "epa-establishments.csv")
GEO = os.path.join(ROOT, "data", "us-states.geojson")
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

# ---- read & dedupe establishments ---------------------------------------
rows = list(csv.reader(open(CSV, encoding="utf-8", errors="replace")))[1:]
seen = {}
for r in rows:
    if len(r) < 6:
        continue
    seen[r[0].strip()] = r
plants = list(seen.values())

us_by_state = collections.Counter()
companies_by_state = collections.defaultdict(collections.Counter)
country_counter = collections.Counter()
us_total = foreign_total = 0
for r in plants:
    country = r[4].strip().upper()
    company = r[5].strip()
    if country in US_SET:
        st = r[3].strip().upper()
        if st not in STATE_NAME:
            continue
        us_total += 1
        us_by_state[st] += 1
        if company:
            companies_by_state[st][company] += 1
    else:
        foreign_total += 1
        country_counter[country] += 1

def top_companies(st, n=3):
    out = []
    for name, c in companies_by_state[st].most_common(n):
        nm = name.title() if name.isupper() else name
        if len(nm) > 34:
            nm = nm[:33].rstrip() + "\u2026"
        out.append((nm, c))
    return out

# ---- Albers projection (lower 48) ---------------------------------------
LAT1, LAT2, LAT0, LON0 = 29.5, 45.5, 37.5, -96.0
r1, r2, r0, l0 = map(math.radians, (LAT1, LAT2, LAT0, LON0))
n = (math.sin(r1) + math.sin(r2)) / 2
C = math.cos(r1) ** 2 + 2 * n * math.sin(r1)
rho0 = math.sqrt(C - 2 * n * math.sin(r0)) / n
def albers(lon, lat):
    lam, phi = math.radians(lon), math.radians(lat)
    rho = math.sqrt(max(C - 2 * n * math.sin(phi), 0)) / n
    theta = n * (lam - l0)
    return rho * math.sin(theta), rho0 - rho * math.cos(theta)

geo = json.load(open(GEO, encoding="utf-8"))
SKIP = {"Alaska", "Hawaii"}  # projected separately in the table, not on the lower-48 map

def rings_of(geom):
    t = geom["type"]
    if t == "Polygon":
        return geom["coordinates"]
    if t == "MultiPolygon":
        return [ring for poly in geom["coordinates"] for ring in poly]
    return []

feat_rings, xs, ys = [], [], []
for f in geo["features"]:
    name = f["properties"].get("name", "")
    if name in SKIP or name not in NAME_CODE:
        continue
    projected = []
    for ring in rings_of(f["geometry"]):
        pr = [albers(lon, lat) for lon, lat in ring]
        projected.append(pr)
        for x, y in pr:
            xs.append(x); ys.append(y)
    feat_rings.append((NAME_CODE[name], name, projected))

VBW, VBH, PAD = 960, 600, 20
minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
scale = min((VBW - 2 * PAD) / (maxx - minx), (VBH - 2 * PAD) / (maxy - miny))
offx = (VBW - (maxx - minx) * scale) / 2
offy = (VBH - (maxy - miny) * scale) / 2
def sx(x): return offx + (x - minx) * scale
def sy(y): return offy + (maxy - y) * scale   # flip: SVG y grows downward

# ---- choropleth buckets --------------------------------------------------
BUCKETS = [(0, "#eef3f5"), (1, "#cfe3e7"), (50, "#9fc9d0"),
           (150, "#5aa6b1"), (400, "#2a7f8f"), (800, "#14505a")]
def fill_for(count):
    f = BUCKETS[0][1]
    for lo, col in BUCKETS:
        if count >= lo:
            f = col
    return f
LEGEND = [("0", "#eef3f5"), ("1\u201349", "#cfe3e7"), ("50\u2013149", "#9fc9d0"),
          ("150\u2013399", "#5aa6b1"), ("400\u2013799", "#2a7f8f"), ("800+", "#14505a")]

# ---- SVG paths -----------------------------------------------------------
paths = []
tip = {}
for code, name, rings in feat_rings:
    d = []
    for ring in rings:
        d.append("M" + " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in ring) + "Z")
    cnt = us_by_state.get(code, 0)
    paths.append(
        f'<path d="{"".join(d)}" fill="{fill_for(cnt)}" data-s="{code}" '
        f'tabindex="0" role="img" aria-label="{html.escape(name)}: {cnt} plants"/>'
    )
    tc = top_companies(code)
    tip[code] = {"n": name, "c": cnt,
                 "t": [f"{html.escape(a)} ({b})" for a, b in tc]}

# ---- state & country tables ---------------------------------------------
state_rows = []
for code, cnt in us_by_state.most_common():
    comps = ", ".join(f"{html.escape(a)} ({b})" for a, b in top_companies(code))
    state_rows.append(
        f"<tr><td>{html.escape(STATE_NAME[code])}</td><td class=num>{cnt:,}</td>"
        f"<td class=comp>{comps or '\u2014'}</td></tr>"
    )
country_rows = []
for cc, cnt in country_counter.most_common(25):
    country_rows.append(
        f"<tr><td>{html.escape(COUNTRY_NAME.get(cc, cc))}</td><td class=num>{cnt:,}</td></tr>"
    )

top5 = us_by_state.most_common(5)
top5_txt = ", ".join(f"{STATE_NAME[c]} ({n:,})" for c, n in top5)
n_states = len([c for c in us_by_state if c in STATE_NAME])
epa_date = ""
try:
    pj = json.load(open(os.path.join(ROOT, "lookup", "data", "pesticides.json"), encoding="utf-8"))
    epa_date = pj.get("epaDate", "")
except Exception:
    pass

legend_html = "".join(
    f'<span class="lg"><i style="background:{col}"></i>{lab}</span>' for lab, col in LEGEND
)
faq = (
    f"Most US pesticide- and chemical-producing plants on EPA's register are in "
    f"{top5_txt}. In all, {us_total:,} active registered producing establishments are in the "
    f"United States across {n_states} states and territories, and {foreign_total:,} are overseas, "
    f"led by {COUNTRY_NAME.get('CHN','China')} ({country_counter.get('CHN',0):,})."
)

TIP_JSON = json.dumps(tip, separators=(",", ":"))

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>US Chemical &amp; Pesticide Plant Map: Producers by State | Made in America Chemicals</title>
<meta name="description" content="Interactive map of {us_total:,} EPA-registered US pesticide- and chemical-producing plants by state, plus overseas producers by country. Free, from public EPA data.">
<meta name="robots" content="index, follow">
<link rel="canonical" href="https://cacho55.com/map/">
<meta property="og:type" content="website">
<meta property="og:title" content="US chemical &amp; pesticide plant map, by state">
<meta property="og:description" content="Where chemical and pesticide production sites are, by US state and by country. Free, from public EPA data.">
<meta property="og:url" content="https://cacho55.com/map/">
<meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/lookup.css">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-FSLYPCP9PD"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-FSLYPCP9PD');</script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Dataset","name":"US pesticide- and chemical-producing plants by state","description":"Counts of EPA-registered active pesticide-producing establishments by US state and by country, from the public EPA national establishment list.","creator":{{"@type":"Organization","name":"Tomich LLC"}},"isAccessibleForFree":true,"url":"https://cacho55.com/map/","keywords":["chemical plants","pesticide manufacturers","US chemical production","EPA establishments"],"spatialCoverage":"United States"}}</script>
<style>
  .map-wrap{{max-width:980px;margin:0 auto}}
  .usmap{{width:100%;height:auto;display:block;background:#fff;border:1px solid var(--line);border-radius:6px}}
  .usmap path{{stroke:#fff;stroke-width:.6;cursor:pointer;transition:fill .1s}}
  .usmap path:hover,.usmap path:focus{{stroke:var(--ink);stroke-width:1.2;outline:none}}
  .mp-legend{{display:flex;gap:1rem;flex-wrap:wrap;margin:.6rem 0 0;font-size:.8rem;color:var(--muted)}}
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
  .mp-cols{{display:grid;grid-template-columns:1.6fr 1fr;gap:1.5rem}}
  @media(max-width:760px){{.mp-cols{{grid-template-columns:1fr}}}}
</style>
</head>
<body class="cl-page">
<div class="cl"><a class="skip-link" href="#map">Skip to the map</a></div>
<header class="cl-top"><div class="cl-top-in"><a href="/" class="cl-brand">Made in America <strong>Chemicals</strong></a><a href="/" class="cl-top-demo" style="margin-left:auto">Lookup</a><a href="/map/" class="cl-top-demo" style="margin-left:1rem">Map</a><a href="/demo/" class="cl-top-demo" style="margin-left:1rem">Live demo &rarr;</a></div></header>
<main><div class="cl map-wrap">
  <section class="cl-hero">
    <p class="eyebrow">US chemical supply data</p>
    <h1>US chemical &amp; pesticide plant map</h1>
    <p class="cl-lede">Where production sites are. {us_total:,} active EPA-registered producing establishments across {n_states} US states and territories, and {foreign_total:,} overseas, from the public EPA establishment list.</p>
    <p class="cl-for">{faq}</p>
  </section>

  <section id="map">
    <svg class="usmap" viewBox="0 0 {VBW} {VBH}" role="group" aria-label="Choropleth map of US producing plants by state">
      {''.join(paths)}
    </svg>
    <div class="mp-legend"><span style="color:var(--ink);font-weight:600">Plants per state</span>{legend_html}</div>
    <p class="cl-small" style="margin-top:.5rem;color:var(--muted)">Alaska, Hawaii and territories are listed in the table below. Hover or tap a state for its top companies.</p>
  </section>

  <section class="mp-cols">
    <div>
      <h2>Producing plants by US state</h2>
      <table class="mp"><thead><tr><th>State</th><th class="num">Plants</th><th>Top companies (plants)</th></tr></thead>
      <tbody>{''.join(state_rows)}</tbody></table>
    </div>
    <div>
      <h2>Overseas producers by country</h2>
      <table class="mp"><thead><tr><th>Country</th><th class="num">Plants</th></tr></thead>
      <tbody>{''.join(country_rows)}</tbody></table>
      <p class="cl-small" style="color:var(--muted)">Top 25 of {len(country_counter)} countries. {foreign_total:,} overseas plants in all.</p>
    </div>
  </section>

  <section class="cl-cta" aria-labelledby="cta-h">
    <p class="eyebrow">Free report</p>
    <h2 id="cta-h">US supply report for your raw materials</h2>
    <p>List the raw materials you buy. We'll send the US producers, plant locations and reported volumes for each one.</p>
    <p class="cl-small"><a href="/demo/">See the live supply-risk demo &rarr;</a> &nbsp;&middot;&nbsp; <a href="/">Back to the chemical lookup &rarr;</a></p>
  </section>

  <section class="cl-about">
    <h2>About this map</h2>
    <p>Counts are active registered pesticide-producing establishments from the US EPA national establishment list{(' (EPA data ' + epa_date + ')') if epa_date else ''}, deduplicated by EPA establishment number. A company can run more than one establishment, and one establishment can make products for several registrants.</p>
    <ul>
      <li><strong>Not every chemical plant.</strong> This list is EPA's pesticide-producing establishments. Many general chemical sites report to EPA's Chemical Data Reporting instead &mdash; search those in the <a href="/">chemical lookup</a>.</li>
      <li><strong>Location is the establishment's registered site</strong>, mapped to its state. The map shows the lower 48; Alaska, Hawaii and territories are in the table.</li>
      <li><strong>Public data.</strong> It shows registered sites, not volumes, outages or current availability.</li>
    </ul>
  </section>
</div></main>
<footer class="cl-foot"><div class="cl-foot-in"><p>&copy; 2026 Tomich LLC &middot; Data: US EPA</p></div></footer>
<div class="mp-tip" id="tip" role="status" aria-live="polite"></div>
<script>
const TIP={TIP_JSON};
const tip=document.getElementById('tip');
function show(el,ev){{
  const s=el.getAttribute('data-s'),d=TIP[s];if(!d)return;
  let h='<b>'+d.n+'</b><span class="c">'+d.c.toLocaleString()+' plants</span>';
  if(d.t&&d.t.length)h+='<ul><li>'+d.t.join('</li><li>')+'</li></ul>';
  tip.innerHTML=h;tip.style.opacity='1';
  const x=(ev.clientX||0)+14,y=(ev.clientY||0)+14;
  tip.style.left=Math.min(x,innerWidth-270)+'px';tip.style.top=Math.min(y,innerHeight-120)+'px';
}}
function hide(){{tip.style.opacity='0';}}
document.querySelectorAll('.usmap path').forEach(p=>{{
  p.addEventListener('mousemove',e=>show(p,e));
  p.addEventListener('mouseleave',hide);
  p.addEventListener('focus',e=>{{const r=p.getBoundingClientRect();show(p,{{clientX:r.left+r.width/2,clientY:r.top}});}});
  p.addEventListener('blur',hide);
}});
</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(HTML)
print(f"wrote {OUT}")
print(f"US plants: {us_total:,} across {n_states} states | foreign: {foreign_total:,} in {len(country_counter)} countries")
print(f"top5: {top5_txt}")
print(f"map features drawn (lower 48): {len(paths)}")
