#!/usr/bin/env python3
"""Arkema batch 2 (Dec 31 2026), from Arkema USA's own plant pages. Clear Lake (Pasadena) acrylics
and Beaumont thiols are already in company-arkema.json. Group lines (Forane refrigerants, acrylic
impact modifiers, fertilizer coatings, peroxydicarbonates) have no single CAS and are left out.
Crosby TX is a peroxide depot per its page and is left out. Writes data/sources/company-arkema-b2.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = "https://www.arkema.com/usa/en/united-states/production-centers/"
rows = [
 ("24937-79-9", "Poly(1,1-difluoroethylene)", ["PVDF", "Polyvinylidene fluoride", "Kynar"], "Kynar", "Fluoropolymer used in battery binders, chemical-resistant pipe and lining, wire jacketing and coatings.", "Plastics and polymers; Coatings, inks and adhesives; Electronics", "Calvert City", "KY", B + "calvert-city-ky/"),
 ("7647-01-0", "Hydrochloric acid", ["Muriatic acid", "HCl"], "", "Acid used in steel pickling, oil well acidizing, water treatment and food processing.", "Mining and metals; Oil and gas; Water treatment", "Calvert City", "KY", B + "calvert-city-ky/"),
 ("103-11-7", "2-Ethylhexyl prop-2-enoate", ["2-Ethylhexyl acrylate", "2-EHA"], "", "Acrylic monomer used in pressure-sensitive adhesives, coatings and sealants.", "Coatings, inks and adhesives; Plastics and polymers", "Bayport", "TX", B + "bayport-tx/"),
 ("7722-84-1", "Hydrogen peroxide", ["H2O2"], "", "Oxidizer used to bleach pulp and textiles, treat water and make other chemicals.", "Pulp and paper; Water treatment; Chemical intermediates", "Memphis", "TN", B + "memphis-tn/"),
 ("94-36-0", "Dibenzoyl peroxide", ["Benzoyl peroxide", "BPO", "Luperox"], "Luperox", "Organic peroxide used to start polymerization and cure resins.", "Plastics and polymers; Chemical intermediates", "Geneseo", "NY", B + "geneseo-ny/"),
]
R = []
for cas, n, syn, trade, desc, cat, city, st, url in rows:
    site = f"Arkema {city} Plant"
    R.append({"cas": cas, "name": n, "synonyms": syn, "co": "Arkema", "site": site, "city": city, "region": st, "cc": "US",
              "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": trade, "cat": cat, "desc": desc, "soldIn": "", "hs": "",
              "year": "2026", "url": url})
src = {"source": {"id": "company-arkema-b2", "name": "Arkema USA plant pages (arkema.com)", "url": B,
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "Calvert City, Bayport, Memphis and Geneseo."}, "records": R}
(ROOT / "data/sources/company-arkema-b2.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
