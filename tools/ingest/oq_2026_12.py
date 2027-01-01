#!/usr/bin/env python3
"""OQ Chemicals, first batch (Dec 31 2026), from OQ Chemicals' June 2024 release on its Bay City,
Texas site, which names the site's product groups: aldehydes, alcohols, carboxylic acids and
acetate esters. The CAS numbers are the ones OQ Chemicals reported to EPA CDR 2024 at Bay City,
and plantNote says so. Company name as in that release. Facts only, our own words.
Writes data/sources/company-oq.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = "https://businesswire.com/news/home/20240617815460/en"
INT, COAT = "Chemical intermediates", "Coatings, inks and adhesives"
G = {"ald": "aldehydes", "alc": "alcohols", "acid": "carboxylic acids", "est": "acetate esters"}
ROWS = [
    ("123-38-6", "Propanal", ["Propionaldehyde"], "Aldehyde used to make propanol, propionic acid and rubber chemicals.", INT, "ald"),
    ("123-72-8", "Butanal", ["n-Butyraldehyde", "Butyraldehyde"], "Aldehyde used to make butanol, 2-ethylhexanol and PVB.", INT, "ald"),
    ("78-84-2", "2-Methylpropanal", ["Isobutyraldehyde"], "Aldehyde used to make isobutanol, neopentyl glycol and coalescents.", INT, "ald"),
    ("111-71-7", "Heptanal", ["n-Heptanal", "Enanthaldehyde"], "Aldehyde used to make heptanoic acid and fragrances.", INT + "; Personal care", "ald"),
    ("124-19-6", "Nonanal", ["n-Nonanal", "Pelargonaldehyde"], "Aldehyde used to make nonanoic acid and fragrances.", INT + "; Personal care", "ald"),
    ("71-23-8", "Propan-1-ol", ["n-Propanol", "1-Propanol"], "Solvent used in printing inks, coatings and disinfectants.", COAT + "; Cleaning and home care", "alc"),
    ("71-36-3", "Butan-1-ol", ["n-Butanol", "1-Butanol"], "Solvent and raw material for butyl acrylate, butyl acetate and glycol ethers.", INT + "; " + COAT, "alc"),
    ("78-83-1", "2-Methylpropan-1-ol", ["Isobutanol", "Isobutyl alcohol"], "Solvent and raw material for isobutyl acetate and coatings resins.", INT + "; " + COAT, "alc"),
    ("111-14-8", "Heptanoic acid", ["n-Heptanoic acid", "Enanthic acid"], "Acid used to make synthetic lubricant esters for jet engines and refrigeration.", "Oil and gas; " + INT, "acid"),
    ("112-05-0", "Nonanoic acid", ["Pelargonic acid"], "Acid used to make lubricant esters, plasticizers and herbicides.", "Oil and gas; Agriculture", "acid"),
    ("109-60-4", "Propyl acetate", ["n-Propyl acetate"], "Fast-evaporating ester solvent used in printing inks and coatings.", COAT, "est"),
    ("110-19-0", "2-Methylpropyl acetate", ["Isobutyl acetate"], "Ester solvent used in coatings and inks.", COAT, "est"),
    ("123-86-4", "Butyl acetate", ["n-Butyl acetate"], "Ester solvent used in paints, lacquers and inks.", COAT, "est"),
]
R = []
for cas, name, syn, desc, cat, g in ROWS:
    R.append({"cas": cas, "name": name, "synonyms": syn, "co": "OQ Chemicals", "site": "OQ Chemicals Bay City Plant", "city": "Bay City",
              "region": "TX", "cc": "US", "act": "Manufacture", "plant": "OQ Chemicals Bay City Plant, Bay City, TX", "trade": "", "cat": cat,
              "desc": desc, "soldIn": "", "hs": "", "year": "2026", "url": URL,
              "plantNote": f"OQ Chemicals' release says the site makes {G[g]}; this CAS is one it reported to EPA CDR 2024 at Bay City."})
src = {"source": {"id": "company-oq", "name": "OQ Chemicals release on its Bay City site (June 2024)", "url": URL, "license": "company-facts",
       "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
       "note": "Bay City, Texas oxo chemicals."}, "records": R}
(ROOT / "data/sources/company-oq.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
