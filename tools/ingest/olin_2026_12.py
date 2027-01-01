#!/usr/bin/env python3
"""Olin, batch 2 (Dec 31 2026), from Olin Chlor Alkali's locations page, which lists each plant's
products. Freeport TX is already in company-sites-freeport-tx.json and is not repeated. Cell
effluent, cell services and VPP labels are not chemicals and are left out. One record per chemical
per plant (licence key company-facts). Facts only, our own words.
Writes data/sources/company-olin.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = "https://olinchloralkali.com/about-us/locations/"
INT, WT = "Chemical intermediates", "Water treatment"
C = {
    "7782-50-5": ("Chlorine", ["Cl2"], "Basic chemical used to make PVC, solvents and water disinfectants.", INT + "; " + WT),
    "1310-73-2": ("Sodium hydroxide", ["Caustic soda", "Lye"], "Strong alkali used in pulp and paper, alumina, soaps and water treatment.", INT + "; Pulp and paper; " + WT),
    "1333-74-0": ("Hydrogen", ["H2"], "Gas used as a fuel and in refining and chemical making.", INT + "; Oil and gas"),
    "107-06-2": ("1,2-Dichloroethane", ["Ethylene dichloride", "EDC"], "Intermediate used to make vinyl chloride for PVC.", INT + "; Plastics and polymers"),
    "7664-93-9": ("Sulfuric acid", ["Oil of vitriol"], "Acid used in fertilizers, metal processing, water treatment and chemical making.", "Agriculture; Mining and metals; " + INT),
    "7681-52-9": ("Sodium hypochlorite", ["Bleach"], "Disinfectant used to treat drinking water, pools and wastewater, and in cleaners.", WT + "; Cleaning and home care"),
    "7647-01-0": ("Hydrochloric acid", ["Muriatic acid", "HCl"], "Acid used in steel pickling, oil well acidizing, water treatment and food processing.", "Mining and metals; Oil and gas; " + WT),
    "7647-14-5": ("Sodium chloride", ["Salt"], "Raw material for chlorine and caustic soda, also used for de-icing and water softening.", INT),
    "1310-58-3": ("Potassium hydroxide", ["Caustic potash", "KOH"], "Strong alkali used in fertilizers, soaps, batteries and food processing.", "Agriculture; " + INT),
}
P = {
    ("Plaquemine", "LA", "US"): ["1310-73-2", "7782-50-5", "107-06-2", "1333-74-0"],
    ("St. Gabriel", "LA", "US"): ["1310-73-2", "7782-50-5", "1333-74-0", "7664-93-9"],
    ("McIntosh", "AL", "US"): ["7681-52-9", "1310-73-2", "7782-50-5", "7647-01-0", "1333-74-0", "7647-14-5"],
    ("Niagara Falls", "NY", "US"): ["7681-52-9", "1310-73-2", "7782-50-5", "7647-01-0", "1333-74-0", "7664-93-9"],
    ("Charleston", "TN", "US"): ["7681-52-9", "1310-73-2", "7782-50-5", "7647-01-0", "1333-74-0", "1310-58-3"],
    ("Santa Fe Springs", "CA", "US"): ["7681-52-9"], ("Augusta", "GA", "US"): ["7681-52-9"],
    ("Lemont", "IL", "US"): ["7681-52-9"], ("Henderson", "NV", "US"): ["7681-52-9"],
    ("Bécancour", "QC", "CA"): ["7681-52-9", "1310-73-2", "7782-50-5", "7647-01-0", "1333-74-0"],
}
R = []
for (city, st, cc), cass in P.items():
    site = f"Olin {city} Plant"
    for cas in cass:
        name, syn, desc, cat = C[cas]
        R.append({"cas": cas, "name": name, "synonyms": syn, "co": "Olin", "site": site, "city": city, "region": st, "cc": cc,
                  "act": "Manufacture", "plant": f"{site}, {city}, {st}" + (", Canada" if cc == "CA" else ""), "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
                  "year": "2026", "url": URL})
src = {"source": {"id": "company-olin", "name": "Olin Chlor Alkali locations page (olinchloralkali.com)", "url": URL,
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "Olin chlor alkali and bleach plants outside Freeport, including Becancour, Quebec."}, "records": R}
(ROOT / "data/sources/company-olin.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
