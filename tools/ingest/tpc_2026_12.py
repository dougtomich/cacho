#!/usr/bin/env python3
"""TPC Group (Dec 31 2026), from TPC Group's own product pages. TPC agreed in 2026 to be acquired by
ENEOS Holdings (pending at the time of its release), which is why ENEOS shows on the Texas list.
Houston plant: di-isobutylene, polyisobutylene and MTBE are tied to Houston on their pages;
butadiene, butene-1 and isobutylene come from its Houston C4 processing plant (EPA CDR 2024 lists
TPC making them there; plantNote says so). Facts only, our own words.
Writes data/sources/company-tpc.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
P = "https://www.tpcgrp.com/products/"
INT, PL, OG, RU = "Chemical intermediates", "Plastics and polymers", "Oil and gas", "Rubber"
C4N = "TPC's page describes a world-scale C4 processing plant in Houston; EPA CDR 2024 lists TPC making this there."
rows = [
 ("106-99-0", "Buta-1,3-diene", ["Butadiene", "1,3-Butadiene", "BD"], "Monomer used to make synthetic rubber, ABS plastic and nylon raw materials.", RU + "; " + PL + "; " + INT, P + "cc4-processing", C4N),
 ("106-98-9", "But-1-ene", ["Butene-1", "1-Butene"], "Comonomer used to make polyethylene and polybutene.", PL + "; " + INT, P + "cc4-processing", C4N),
 ("115-11-7", "2-Methylprop-1-ene", ["Isobutylene", "Isobutene"], "Intermediate used to make butyl rubber, polyisobutylene and antioxidants.", RU + "; " + INT, P + "isobutylene-derivatives", C4N),
 ("25167-70-8", "2,4,4-Trimethylpent-1-ene", ["Di-isobutylene", "DIB", "Isooctene"], "Intermediate used to make octylphenol, lubricant additives and fuel components.", INT + "; " + OG, P + "isobutylene-derivatives", ""),
 ("9003-27-4", "Polyisobutylene", ["PIB", "HR PIB", "Highly reactive polyisobutylene"], "Polymer used in fuel and lubricant additives, adhesives and sealants.", OG + "; Coatings, inks and adhesives", P + "pib-1", ""),
 ("1634-04-4", "2-Methoxy-2-methylpropane", ["Methyl tert-butyl ether", "MTBE"], "Octane-boosting gasoline blending component.", OG, P + "fuel-products", ""),
]
R = []
for cas, n, syn, desc, cat, url, note in rows:
    r = {"cas": cas, "name": n, "synonyms": syn, "co": "TPC Group", "site": "TPC Group Houston Plant", "city": "Houston", "region": "TX", "cc": "US",
         "act": "Manufacture", "plant": "TPC Group Houston Plant, Houston, TX", "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
         "year": "2026", "url": url}
    if note:
        r["plantNote"] = note
    R.append(r)
src = {"source": {"id": "company-tpc", "name": "TPC Group product pages (tpcgrp.com)", "url": P + "cc4-processing",
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "Houston C4 plant; TPC is being acquired by ENEOS Holdings."}, "records": R}
(ROOT / "data/sources/company-tpc.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
