#!/usr/bin/env python3
"""Methanex (Dec 31 2026), from its 2025 Annual Information Form (public securities filing),
which lists each production facility with its annual operating capacity. Capacities are copied as
stated (thousand tonnes a year). Idle plants (Atlas in Trinidad, the second Motunui plant) are left
out, as the filing leaves them out. Where the filing names only the country, city is left blank.
Facts only, our own words. Writes data/sources/company-methanex.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = "https://www.methanex.com/wp-content/uploads/2025-AIF.pdf"
MEOH = ("67-56-1", "Methanol", ["Methyl alcohol", "MeOH", "Wood alcohol"], "Alcohol used to make formaldehyde, acetic acid, MTBE and olefins, and as a fuel.", "Chemical intermediates; Oil and gas")
NH3 = ("7664-41-7", "Ammonia", ["NH3", "Anhydrous ammonia"], "Basic chemical used to make fertilizers, nitric acid and nylon raw materials.", "Agriculture; Chemical intermediates")
S = [("Methanex Geismar", "Geismar", "LA", "US", MEOH, "4,000 kt/yr", ""),
     ("Methanex Beaumont", "Beaumont", "TX", "US", MEOH, "910 kt/yr", ""),
     ("Natgasoline", "", "TX", "US", MEOH, "850 kt/yr", "Methanex holds a 50% interest."),
     ("Methanex Beaumont Ammonia", "Beaumont", "TX", "US", NH3, "340 kt/yr", ""),
     ("Methanex Medicine Hat", "Medicine Hat", "AB", "CA", MEOH, "560 kt/yr", ""),
     ("Methanex Titan", "", "", "TT", MEOH, "860 kt/yr", ""),
     ("Methanex Motunui", "", "", "NZ", MEOH, "860 kt/yr", ""),
     ("Methanex Chile", "", "", "CL", MEOH, "1,700 kt/yr", ""),
     ("Methanex Egypt", "", "", "EG", MEOH, "630 kt/yr", "Methanex holds a 50% interest.")]
CN = {"CA": "Canada", "TT": "Trinidad and Tobago", "NZ": "New Zealand", "CL": "Chile", "EG": "Egypt"}
R = []
for site, city, st, cc, (cas, name, syn, desc, cat), vol, note in S:
    plant = ", ".join(x for x in [site, city, st, CN.get(cc, "")] if x)
    r = {"cas": cas, "name": name, "synonyms": syn, "co": "Methanex", "site": site, "city": city, "region": st, "cc": cc,
         "act": "Manufacture", "plant": plant, "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
         "vol": vol + " operating capacity", "year": "2025", "url": URL}
    if note:
        r["plantNote"] = note
    R.append(r)
src = {"source": {"id": "company-methanex", "name": "Methanex 2025 Annual Information Form (methanex.com)", "url": URL,
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "Every operating Methanex plant with stated capacity."}, "records": R}
(ROOT / "data/sources/company-methanex.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
