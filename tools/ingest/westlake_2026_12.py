#!/usr/bin/env python3
"""Westlake, batch 2 (Dec 31 2026), from Westlake's Form 10-K filed Feb 26 2026 (SEC filing, US
public record). Its Performance and Essential Materials capacity table names the principal US and
Canadian sites for each product. Capacities there are company totals, not per plant, so they are not
copied. Plants closed in Dec 2025 (Aberdeen MS PVC, Lake Charles North VCM, one Lake Charles chlor-
alkali unit, Lake Charles styrene) are left out. Group lines (chlorinated derivatives, epoxy) have no
single CAS and are left out. Chlorine at Geismar and Calvert City is already in company-westlake.json.
Writes data/sources/company-westlake-10k.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = "https://investors.westlake.com/static-files/34087a7d-fc2b-4a87-80b5-b41b9b155f55"
INT, PL = "Chemical intermediates", "Plastics and polymers"
C = {"74-85-1": ("Ethene", ["Ethylene"], "Basic building block for polyethylene, PVC, glycols and many other chemicals.", INT),
     "7782-50-5": ("Chlorine", ["Cl2"], "Basic chemical used to make PVC, solvents and water disinfectants.", INT + "; Water treatment"),
     "1310-73-2": ("Sodium hydroxide", ["Caustic soda", "Caustic"], "Strong alkali used in pulp and paper, alumina, soaps and water treatment.", INT + "; Pulp and paper; Water treatment"),
     "75-01-4": ("Chloroethene", ["Vinyl chloride monomer", "VCM", "Vinyl chloride"], "Monomer polymerized to make PVC.", INT + "; " + PL),
     "9002-86-2": ("Poly(vinyl chloride)", ["PVC", "PVC resin", "Polyvinyl chloride"], "Plastic resin used in pipe, siding, window frames, wire coating and flooring.", PL + "; Construction"),
     "9002-88-4": ("Polyethylene", ["LDPE", "LLDPE", "Low-density polyethylene", "Linear low-density polyethylene"], "Plastic used in film, packaging, liners and molded goods.", PL)}
S = {("Calvert City", "KY", "US"): ["74-85-1", "1310-73-2", "75-01-4", "9002-86-2"],
     ("Lake Charles", "LA", "US"): ["74-85-1", "7782-50-5", "1310-73-2", "75-01-4", "9002-88-4"],
     ("Geismar", "LA", "US"): ["1310-73-2", "75-01-4", "9002-86-2"],
     ("Plaquemine", "LA", "US"): ["7782-50-5", "1310-73-2", "75-01-4", "9002-86-2"],
     ("Natrium", "WV", "US"): ["7782-50-5", "1310-73-2"],
     ("Longview", "WA", "US"): ["7782-50-5", "1310-73-2"],
     ("Longview", "TX", "US"): ["9002-88-4"],
     ("Beauharnois", "QC", "CA"): ["7782-50-5", "1310-73-2"]}
R = []
for (city, st, cc), cass in S.items():
    site = f"Westlake {city} Plant"
    for cas in cass:
        n, syn, desc, cat = C[cas]
        R.append({"cas": cas, "name": n, "synonyms": syn, "co": "Westlake", "site": site, "city": city, "region": st, "cc": cc,
                  "act": "Manufacture", "plant": f"{site}, {city}, {st}" + (", Canada" if cc == "CA" else ""), "trade": "",
                  "cat": cat, "desc": desc, "soldIn": "", "hs": "", "year": "2025", "url": URL})
src = {"source": {"id": "company-westlake-10k", "name": "Westlake Corp Form 10-K filed Feb 26 2026 (SEC)", "url": URL,
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "Principal sites per product from the 10-K capacity table; company-wide capacities not copied."}, "records": R}
(ROOT / "data/sources/company-westlake-10k.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
