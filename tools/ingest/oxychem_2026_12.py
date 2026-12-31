#!/usr/bin/env python3
"""OxyChem, first batch (Dec 31 2026), from OxyChem's Texas and Louisiana fast-facts sheets
(oxy.com, August 2025). OxyChem was sold by Occidental to Berkshire Hathaway on Jan 2, 2026; the
company name stays OxyChem. Where a sheet ties a product to a plant, the record carries that plant;
products the sheets list only for the state as a whole start "Plant not stated" and
tools/merge_sources.py fills the plant from EPA CDR (filed under Occidental). Luling's ACL tablets
are mapped to the CAS OxyChem reported to CDR there (plantNote says so). Facts only, our words.
Writes data/sources/company-oxychem.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
FF = "https://www.oxy.com/siteassets/documents/publications/fast-facts/"
TX, LA = FF + "oxy_fast_facts_oxychem_texas.pdf", FF + "oxy_fast_facts_oxychem_louisiana.pdf"
PLAS, INT, WT = "Plastics and polymers", "Chemical intermediates", "Water treatment"
C = {
    "75-01-4": ("Chloroethene", ["Vinyl chloride", "VCM"], "Monomer used to make PVC.", PLAS + "; " + INT),
    "9002-86-2": ("Poly(vinyl chloride)", ["PVC"], "Plastic used for pipe, siding, window frames, wire coating and flooring.", PLAS + "; Construction"),
    "74-85-1": ("Ethene", ["Ethylene"], "Building block for vinyl chloride and other plastics.", INT + "; " + PLAS),
    "7782-50-5": ("Chlorine", ["Cl2"], "Basic chemical used to make PVC, solvents and water disinfectants.", INT + "; " + WT),
    "1310-73-2": ("Sodium hydroxide", ["Caustic soda", "Lye"], "Strong alkali used in pulp and paper, alumina, soaps and water treatment.", INT + "; Pulp and paper; " + WT),
    "107-06-2": ("1,2-Dichloroethane", ["Ethylene dichloride", "EDC"], "Intermediate used to make vinyl chloride for PVC.", INT + "; " + PLAS),
    "2782-57-2": ("1,3-Dichloro-1,3,5-triazinane-2,4,6-trione", ["Dichloroisocyanuric acid", "ACL"], "Chlorinating agent used to disinfect pools and drinking water.", WT),
    "1310-58-3": ("Potassium hydroxide", ["Caustic potash", "KOH"], "Strong alkali used in fertilizers, soaps, batteries and food processing.", "Agriculture; " + INT),
    "1344-09-8": ("Sodium silicate", ["Water glass", "Liquid sodium silicate"], "Binder and cleaning aid used in detergents, cements and paper.", "Cleaning and home care; Construction; Pulp and paper"),
    "6834-92-0": ("Sodium metasilicate", ["Disodium metasilicate"], "Alkaline cleaner used in detergents and metal cleaning.", "Cleaning and home care"),
}
PL = {"DP": ("OxyVinyls Deer Park Plant", "Deer Park", "TX", TX), "IN": ("OxyChem Ingleside Plant", "Gregory", "TX", TX),
      "BG": ("OxyVinyls Battleground Chlor-Alkali Plant", "La Porte", "TX", TX), "CV": ("OxyChem Convent Plant", "Convent", "LA", LA),
      "LU": ("OxyChem Luling Plant", "Luling", "LA", LA)}
ROWS = [("75-01-4", "DP"), ("9002-86-2", "DP"), ("74-85-1", "IN"), ("9002-86-2", "IN"), ("7782-50-5", "BG"), ("1310-73-2", "BG"),
        ("107-06-2", "CV"), ("2782-57-2", "LU"), ("1310-58-3", LA), ("1344-09-8", TX), ("6834-92-0", TX)]
R = []
for cas, p in ROWS:
    name, syn, desc, cat = C[cas]
    r = {"cas": cas, "name": name, "synonyms": syn, "co": "OxyChem", "cc": "ZZ", "act": "Sells (catalog)", "plant": "Plant not stated",
         "trade": "ACL" if cas == "2782-57-2" else "", "cat": cat, "desc": desc, "soldIn": "", "hs": "", "year": "2026",
         "url": p if p in (TX, LA) else PL[p][3], "city": "", "region": ""}
    if p in PL:
        site, city, st, url = PL[p]
        r.update({"site": site, "city": city, "region": st, "cc": "US", "act": "Manufacture", "plant": f"{site}, {city}, {st}"})
    if cas == "2782-57-2":
        r["plantNote"] = "OxyChem's sheet says ACL water disinfection tablets; this CAS is one OxyChem reported to EPA CDR 2024 at Luling."
    R.append(r)
src = {"source": {"id": "company-oxychem", "name": "OxyChem fast-facts sheets, Texas and Louisiana (oxy.com, Aug 2025)", "url": TX,
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
       "note": "OxyChem is owned by Berkshire Hathaway since Jan 2, 2026 (sold by Occidental)."}, "records": R}
(ROOT / "data/sources/company-oxychem.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
