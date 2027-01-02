#!/usr/bin/env python3
"""Build the free US Chemical Supply Report page (lookup/report/index.html) and its
plain-text email version (data/report-email.txt) from the data that
build_chem_lookup.py and build_company_index.py wrote to lookup/data.

Everything in the report is a count or fact from EPA's data. No risk ratings.

Usage: python3 -I tools/build_report.py
"""
import hashlib, html, json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "lookup" / "data"
OUT = ROOT / "lookup" / "report"
SITE = "https://cacho55.com"

# Raw materials picked by Tomich LLC for each market. CAS numbers are checked against the data at build time.
# Polymers (HEC, PVOH, dimethicone, SLES) are left out because CDR exempts polymers, so a count of zero would mislead.
SEGMENTS = [
    ("coatings", "Coatings", [
        ("Titanium dioxide", "13463-67-7"), ("Calcium carbonate", "471-34-1"), ("Talc", "14807-96-6"), ("Kaolin", "1332-58-7"),
        ("Fumed silica", "112945-52-5"), ("Zinc oxide", "1314-13-2"), ("Barium sulfate", "7727-43-7"), ("Iron oxide", "1309-37-1"),
        ("Carbon black", "1333-86-4"), ("Butyl acrylate", "141-32-2"), ("Methyl methacrylate", "80-62-6"), ("2-Ethylhexyl acrylate", "103-11-7"),
        ("Styrene", "100-42-5"), ("Acrylic acid", "79-10-7"), ("Vinyl acetate", "108-05-4"), ("Texanol", "25265-77-4"),
        ("DPnB", "29911-28-2"), ("DPM", "34590-94-8"), ("Butyl glycol", "111-76-2"), ("Propylene glycol", "57-55-6"),
        ("AMP", "124-68-5"), ("HDI", "822-06-0"), ("IPDI", "4098-71-9"), ("Mineral spirits", "64742-88-7"),
        ("Xylene", "1330-20-7"), ("Butyl acetate", "123-86-4"), ("MIT", "2682-20-4"), ("BIT", "2634-33-5"), ("CMIT", "26172-55-4"),
        ("OIT", "26530-20-1"), ("DCOIT", "64359-81-5"),
    ]),
    ("adhesives", "Adhesives and sealants", [
        ("Vinyl acetate", "108-05-4"), ("Butyl acrylate", "141-32-2"), ("2-Ethylhexyl acrylate", "103-11-7"),
        ("Acrylic acid", "79-10-7"), ("Methyl methacrylate", "80-62-6"), ("MDI", "101-68-8"), ("TDI", "26471-62-5"), ("HDI", "822-06-0"),
        ("IPDI", "4098-71-9"), ("Bisphenol A", "80-05-7"), ("Epichlorohydrin", "106-89-8"), ("Maleic anhydride", "108-31-6"),
        ("Phthalic anhydride", "85-44-9"), ("DINP", "28553-12-0"), ("DOTP", "6422-86-2"), ("1,4-Butanediol", "110-63-4"),
        ("Adipic acid", "124-04-9"), ("Neopentyl glycol", "126-30-7"), ("Trimethylolpropane", "77-99-6"), ("Fumed silica", "112945-52-5"),
        ("Calcium carbonate", "471-34-1"), ("Toluene", "108-88-3"), ("MEK", "78-93-3"), ("Acetone", "67-64-1"),
    ]),
    ("personal-care", "Personal care", [
        ("Glycerin", "56-81-5"), ("Propylene glycol", "57-55-6"), ("Cetyl alcohol", "36653-82-4"), ("Cetearyl alcohol", "67762-27-0"),
        ("Stearic acid", "57-11-4"), ("Cyclopentasiloxane (D5)", "541-02-6"), ("SLS", "151-21-3"),
        ("Cocamidopropyl betaine", "61789-40-0"), ("Triethanolamine", "102-71-6"), ("Citric acid", "77-92-9"),
        ("Phenoxyethanol", "122-99-6"), ("Benzyl alcohol", "100-51-6"), ("Methylparaben", "99-76-3"), ("Propylparaben", "94-13-3"),
        ("Sodium benzoate", "532-32-1"), ("Potassium sorbate", "24634-61-5"), ("Benzoic acid", "65-85-0"), ("Petrolatum", "8009-03-8"),
        ("Mineral oil", "8042-47-5"), ("Zinc oxide", "1314-13-2"), ("Titanium dioxide", "13463-67-7"),
    ]),
]
# Biocide actives get their own section, from EPA pesticide registrations, because CDR
# leaves out production for pesticide use.
BIOCIDES = [("DBNPA", "10222-01-2"), ("MIT", "2682-20-4"), ("CMIT", "26172-55-4"), ("BIT", "2634-33-5"),
            ("OIT", "26530-20-1"), ("DCOIT", "64359-81-5"), ("Glutaraldehyde", "111-30-8"), ("Bronopol", "52-51-7")]
SHARDS = 32
TREND = {"up": "Up", "down": "Down", "flat": "No clear change"}
FLAG = ('<svg class="cl-flag" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M3 1.5v13" stroke="#444" '
        'stroke-width="1.4" stroke-linecap="round"/><path d="M3.7 2h9.1l-2.3 3.2 2.3 3.2H3.7z" fill="#d62828"/></svg>')
e = html.escape


KEEP_UPPER = {"LLC", "AG", "SA", "BV", "NV", "USA", "US", "ICL-IP", "OSP", "SPA", "LP", "LTD", "II", "III"}
FIXED = {"GMBH": "GmbH", "INC": "Inc", "INC.": "Inc.", "CO.": "Co.", "OF": "of", "AND": "and", "THE": "The"}


def co_name(n):
    """EPA lists registrants in capitals; write them the way a reader expects."""
    out = []
    for i, w in enumerate(n.split()):
        core = w.rstrip(",.")
        tail = w[len(core):]
        if core.upper() in KEEP_UPPER:
            out.append(core.upper() + tail)
        elif w.upper() in FIXED and not (i == 0 and FIXED[w.upper()] in ("of", "and")):
            out.append(FIXED[w.upper()])
        else:
            out.append(core.capitalize() + tail if core.isupper() or core.islower() else w)
    return " ".join(out)


def pct_txt(v):
    return (f"{v:.0f}%" if v >= 10 else f"{v:.1f}%")


def shard_of(key):
    return int(hashlib.sha1(key.encode("utf-8")).hexdigest(), 16) % SHARDS


def main():
    idx = json.loads((DATA / "index.json").read_text(encoding="utf-8"))
    meta, rows = idx["meta"], {r[0]: r for r in idx["chems"]}
    shards = {}
    pest = json.loads((DATA / "pesticides.json").read_text(encoding="utf-8")) if (DATA / "pesticides.json").exists() else None

    def chem(cas):
        sh = shard_of(cas)
        if sh not in shards:
            shards[sh] = json.loads((DATA / "s" / f"{sh:02d}.json").read_text(encoding="utf-8"))
        return shards[sh][cas]

    def tech_registrants(cas):
        if not pest or cas not in pest["cas"]:
            return None
        return len({pest["products"][p][2] for p, pct in pest["cas"][cas] if pct >= 90})

    # chemicals in EPA's CDR data only: merge_sources.py appends chemicals from other sources to the index
    total = sum(1 for cas in rows if not chem(cas).get("globalOnly"))
    with_mfg = sum(1 for r in rows.values() if r[3] > 0)
    sole_all = sum(1 for r in rows.values() if r[6] == 1)
    sections, email_sections, seen_sole, seg_counts = [], [], set(), []
    for slug, title, items in SEGMENTS:
        lines = []
        for label, cas in items:
            if cas not in rows:
                raise SystemExit(f"{label} {cas} is not in the data")
            d = chem(cas)
            if d.get("biocide"):
                continue
            f = d["facts"]
            lines.append({"label": label, "cas": cas, "f": f, "nat": d.get("nat", {}), "tech": tech_registrants(cas),
                          "biocide": bool(d.get("biocide"))})
        lines.sort(key=lambda x: (not x["f"]["sole"], x["f"]["producers"] if x["f"]["mfg"] else -1, x["label"].lower()))
        sole = [x for x in lines if x["f"]["sole"]]
        none = [x for x in lines if not x["f"]["mfg"]]
        thin = [x for x in lines if x["f"]["mfg"] and not x["f"]["sole"] and x["f"]["producers"] <= 3]
        seen_sole.update(x["cas"] for x in sole)
        seg_counts.append((title, len(lines), len(sole), len(thin)))

        def row(x):
            f = x["f"]
            if not f["mfg"]:
                prod = "None on record"
            else:
                prod = f'{f["producers"]} producer{"s" if f["producers"] != 1 else ""}, {f["mfg"]} site{"s" if f["mfg"] != 1 else ""}'
            state = (f'{e(f["topState"])} ({round(f["topShare"] * 100)}%)' if f.get("topState") and f.get("sig", 0) > 1 else "")
            note = ""
            if x["biocide"] and x["tech"] is not None:
                note = f'<br><span class="cl-muted">EPA pesticide registrants with technical grade: {x["tech"]}</span>'
            elif not f["sole"] and f["producers"] == 1 and f.get("actWithheld"):
                note = '<br><span class="cl-muted">One confirmed maker, others undisclosed</span>'
            return (f'<tr><td>{FLAG + " " if f["sole"] else ""}<a href="/chemical/{e(x["cas"])}/">{e(x["label"])}</a>'
                    f'<br><span class="cl-muted">CAS {e(x["cas"])}</span>{note}</td><td>{prod}</td><td>{state}</td>'
                    f'<td>{TREND.get(f.get("trend"), "Not comparable")}</td></tr>')

        summary = []
        if sole:
            summary.append(f'<b>{len(sole)}</b> of {len(lines)} have a single US producer on record: ' + ", ".join(e(x["label"]) for x in sole) + ".")
        if thin:
            summary.append(f'<b>{len(thin)}</b> more have three or fewer: ' + ", ".join(e(x["label"]) for x in thin) + ".")
        if none:
            summary.append(f'<b>{len(none)}</b> have no US manufacturing site in CDR: ' + ", ".join(e(x["label"]) for x in none) +
                           ". That can mean imports only, a site EPA keeps confidential, or a pesticide use that reports to EPA's pesticide office instead.")
        sections.append(
            f'<section class="cl-rsec" id="{slug}"><h2>{e(title)}</h2>' + "".join(f"<p>{s}</p>" for s in summary) +
            '<div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Raw material</th><th scope="col">US producers on record</th>'
            '<th scope="col">Most in one state</th><th scope="col">US volume, ' + e(f'{meta["years"][0]} to {meta["latestYear"]}') +
            '</th></tr></thead><tbody>' + "".join(row(x) for x in lines) + "</tbody></table></div></section>")

        def plain(xs):
            out = []
            for x in sorted(xs, key=lambda x: x["label"].lower()):
                t = f'- {x["label"]} (CAS {x["cas"]})'
                if x["biocide"] and x["tech"]:
                    t += f': {x["tech"]} compan{"ies" if x["tech"] != 1 else "y"} hold an EPA technical-grade pesticide registration'
                out.append(t)
            return "\n".join(out)
        es = [title.upper()]
        if sole:
            es.append(f"Single US producer on record ({len(sole)} of {len(lines)}):\n" + plain(sole))
        if thin:
            es.append("Three or fewer US producers:\n" + plain(thin))
        if none:
            es.append("No US manufacturing site in CDR (imports only, a confidential site, or a pesticide use):\n" + plain(none))
        email_sections.append("\n\n".join(es))

    bio_rows, bio_email = [], []
    if pest:
        for label, cas in BIOCIDES:
            rows_ = pest["cas"].get(cas, [])
            if not rows_:
                continue
            best = {}
            for p, pct in rows_:
                ri = pest["products"][p][2]
                best[ri] = max(best.get(ri, 0), pct)
            top = sorted(best.items(), key=lambda kv: -kv[1])
            tech = sum(1 for _, v in top if v >= 90)
            lead = ", ".join(f"{co_name(pest['registrants'][ri][0])} ({pct_txt(v)})" for ri, v in top[:4])
            bio_rows.append(f'<tr><td><a href="/chemical/{e(cas)}/">{e(label)}</a><br><span class="cl-muted">CAS {e(cas)}</span></td>'
                            f'<td>{len(best)} compan{"ies" if len(best) != 1 else "y"}, {len(rows_)} product{"s" if len(rows_) != 1 else ""}</td>'
                            f'<td>{tech}</td><td>{e(lead)}</td></tr>')
            bio_email.append(f"- {label} (CAS {cas}): {len(best)} registered companies, {tech} with technical grade. Strongest: {lead}")
    bio_section = ("" if not bio_rows else
        '<section class="cl-rsec" id="biocides"><h2>Biocides</h2>'
        '<p>Biocide actives made for pesticide use report to EPA\'s pesticide office, not to CDR, so CDR plant counts would mislead here. '
        'Instead, this lists the companies registered with EPA to sell products that contain each one, and the strongest registration each holds, the highest share of the ingredient in any of its products. '
        'A registrant isn\'t always the maker: EPA doesn\'t say which plant makes each product, and some registrants also have registered plants outside the US.</p>'
        '<div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Biocide</th><th scope="col">EPA registrants with active products</th>'
        '<th scope="col">With technical grade (90% or more)</th><th scope="col">Strongest registrations</th></tr></thead><tbody>' + "".join(bio_rows) +
        '</tbody></table></div></section>')

    def bars(rows, cls=""):
        mx = max([v for _, v in rows] + [1])
        return ('<div class="cl-bars">' + "".join(
            f'<span class="lab">{e(lab)}</span><span class="trk"><span class="bar{" " + cls if cls else ""}" style="width:{v / mx * 100:.1f}%"></span></span><span class="val">{v}</span>'
            for lab, v in rows) + '</div>')
    seg_short = lambda t: t
    charts = ('<section class="cl-charts" aria-labelledby="charts-h"><h2 id="charts-h">By segment</h2><div class="cl-chartgrid">'
              '<div class="cl-chart"><h3>One US producer on record</h3><p class="cl-small">Raw materials in each segment that are a sole US source.</p>'
              + bars([(seg_short(t), so) for t, n, so, th in seg_counts], "red") + '</div>'
              '<div class="cl-chart"><h3>Two or three US producers</h3><p class="cl-small">Raw materials in each segment with thin US supply.</p>'
              + bars([(seg_short(t), th) for t, n, so, th in seg_counts]) + '</div>'
              '<div class="cl-chart"><h3>Raw materials checked</h3><p class="cl-small">Biocides are counted separately below.</p>'
              + bars([(seg_short(t), n) for t, n, so, th in seg_counts], "alt") + '</div>'
              '</div></section>')

    today = date.today()
    month = today.strftime("%B %Y")
    published = date.fromisoformat(meta["published"]).strftime("%b %-d, %Y")
    n_items = len({c for _, _, items in SEGMENTS for _, c in items if not chem(c).get("biocide")})
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Free US Chemical Supply Report: coatings, adhesives and personal care raw materials</title>
  <meta name="description" content="Which common coatings, adhesives and personal care raw materials have only one US producer on record with EPA. Free report from cacho55.">
  <link rel="canonical" href="{SITE}/report/">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/lookup.css">
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-FSLYPCP9PD"></script>
  <script>window.dataLayer = window.dataLayer || []; function gtag(){{dataLayer.push(arguments);}} gtag('js', new Date()); gtag('config', 'G-FSLYPCP9PD');</script>
</head>
<body class="cl-page">
  <header class="cl-top"><div class="cl-top-in"><a href="/" class="cl-brand">Made in America <strong>Chemicals</strong></a></div></header>
  <main>
    <div class="cl">
      <section class="cl-hero">
        <p class="eyebrow">US Chemical Supply Report · {e(month)}</p>
        <h1>Sole-source and thin-supply raw materials in the US</h1>
        <p class="cl-lede">{n_items} common coatings, adhesives and personal care raw materials, checked against EPA's latest Chemical Data Reporting. {FLAG} marks a sole US source: one company reported making it in the US. Biocides are covered separately, from EPA pesticide registrations.</p>
      </section>
      <section class="cl-stats" aria-label="Headline numbers">
        <div><b>{total:,}</b><span>chemicals in EPA's {e(meta["cycle"])} CDR data</span></div>
        <div><b>{with_mfg:,}</b><span>have at least one US manufacturing site on record</span></div>
        <div><b>{sole_all:,}</b><span>have a single US producer on record {FLAG}</span></div>
        <div><b>{len(seen_sole)}</b><span>of the {n_items} raw materials below are sole US source</span></div>
      </section>
      {charts}
      <nav class="cl-rnav" aria-label="Sections">{" · ".join([f'<a href="#{s}">{e(t)}</a>' for s, t, _ in SEGMENTS] + (['<a href="#biocides">Biocides</a>'] if bio_rows else []))}</nav>
      {"".join(sections)}
      {bio_section}
      <section class="cl-rsec">
        <h2>Methodology</h2>
        <ul class="cl-why">
          <li><b>Producers on record</b> are companies that reported making the chemical at a US site to EPA for {e(meta["latestYear"])} or earlier years in the {e(meta["cycle"])} cycle (published {e(published)}). A site whose company EPA keeps confidential counts as its own producer.</li>
          <li><b>These are facts, not a forecast.</b> A single producer doesn't mean a shortage, and many producers don't rule one out. Imports, toll makers and sites below EPA's 25,000 lb reporting threshold aren't counted.</li>
          <li><b>Biocides</b> made for pesticide use report to EPA's pesticide office instead of CDR, so they're in their own section, counted by EPA registrations and not by CDR plants.</li>
          <li>Open any raw material for the full list of US plants, or <a href="/">look up your own</a>.</li>
        </ul>
      </section>
      <section class="cl-cta" id="alerts">
        <h2>Get this every month</h2>
        <p>The free monthly cacho55 supply brief: US chemical supply signals worth knowing &mdash; force majeure, plant outages, and producers added or dropped. Plain facts from public filings. No vendors, no ads.</p>
        <p><a class="cl-btn" href="https://dougtomich.beehiiv.com/?utm_source=cacho55" target="_blank" rel="noopener noreferrer">Subscribe free</a></p>
      </section>
    </div>
  </main>
  <footer class="cl-foot">
    <p>&copy; 2026 cacho55 · <a href="/">Lookup</a> · <a href="/chemicals/">All chemicals</a> · <a href="/companies/">All companies</a> · <a href="mailto:doug@tomich.co">Contact</a></p>
    <p>Data: US EPA Chemical Data Reporting and EPA pesticide registrations.</p>
  </footer>
</body>
</html>
'''
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(page, encoding="utf-8")

    email = f"""Subject: Your free US Chemical Supply Report

Hi,

Thanks for signing up. Here's the short version of this month's report. The full report, with every raw material and its US producers, is here:
{SITE}/report/

We checked {n_items} everyday coatings, adhesives and personal care raw materials against EPA's latest Chemical Data Reporting. {len(seen_sole)} of them have only one US producer on record.

{chr(10).join(chr(10) + s + chr(10) for s in email_sections).strip()}

BIOCIDES
Biocides made for pesticide use report to EPA's pesticide office, so these are counted by EPA registrations, not US plants:
{chr(10).join(bio_email)}

These are facts from EPA's data, not a forecast: one producer doesn't mean a shortage. To see every US plant for any chemical, including the ones you buy, search it here:
{SITE}/

Reply to this email with the raw materials you'd like us to watch, and we'll include them in your monthly alerts.

Doug Tomich
Made in America Chemicals, Tomich LLC
"""
    (ROOT / "data" / "report-email.txt").write_text(email, encoding="utf-8")
    print(f"report: {n_items} raw materials, {len(seen_sole)} sole source; {OUT / 'index.html'}")


if __name__ == "__main__":
    main()
