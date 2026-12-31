#!/usr/bin/env python3
"""Shintech (Dec 31 2026), from Shintech's own facility pages. Freeport TX PVC is already in
company-sites-freeport-tx.json. Plaquemine LA: PVC, chlor-alkali (chlorine and caustic soda) and VCM.
Addis LA: PVC resin. Facts only, our own words. Writes data/sources/company-shintech.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
INT, PL = "Chemical intermediates", "Plastics and polymers"
C = {"9002-86-2": ("Poly(vinyl chloride)", ["PVC", "PVC resin", "Polyvinyl chloride"], "Plastic resin used in pipe, siding, window frames, wire coating and flooring.", PL + "; Construction"),
     "75-01-4": ("Chloroethene", ["Vinyl chloride monomer", "VCM", "Vinyl chloride"], "Monomer polymerized to make PVC.", INT + "; " + PL),
     "7782-50-5": ("Chlorine", ["Cl2"], "Basic chemical used to make PVC, solvents and water disinfectants.", INT + "; Water treatment"),
     "1310-73-2": ("Sodium hydroxide", ["Caustic soda", "Caustic"], "Strong alkali used in pulp and paper, alumina, soaps and water treatment.", INT + "; Pulp and paper; Water treatment")}
P = [("Shintech Plaquemine Plant", "Plaquemine", "https://www.shintech.com/plaquemine", ["9002-86-2", "75-01-4", "7782-50-5", "1310-73-2"]),
     ("Shintech Addis Plant", "Addis", "https://www.shintech.com/addis", ["9002-86-2"])]
R = []
for site, city, url, cass in P:
    for cas in cass:
        n, syn, desc, cat = C[cas]
        R.append({"cas": cas, "name": n, "synonyms": syn, "co": "Shintech", "site": site, "city": city, "region": "LA", "cc": "US",
                  "act": "Manufacture", "plant": f"{site}, {city}, LA", "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
                  "vol": "1.3 billion lb/yr (design)" if city == "Addis" and cas == "9002-86-2" else "",
                  "year": "2026", "url": url})
src = {"source": {"id": "company-shintech", "name": "Shintech facility pages (shintech.com)", "url": "https://www.shintech.com/shintech-products",
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "Plaquemine and Addis, Louisiana."}, "records": R}
(ROOT / "data/sources/company-shintech.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
