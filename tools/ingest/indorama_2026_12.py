#!/usr/bin/env python3
"""Indorama Ventures, first batch (Dec 31 2026), from indoramaventures.com site pages.

Each page names the plant and its products, so every record carries the plant as Indorama states
it, one record per chemical per plant (licence key company-facts). Linear alkylbenzene at
Chocolate Bayou is mapped to the CAS Indorama reported to EPA CDR 2024 there (plantNote says so).
Left out: generic groups with no clear CAS (amines, surfactants at Port Neches; alkoxylates,
surfactants, polyethers, phosphate esters and blends at Dayton). Facts only, our own words.
Writes data/sources/company-indorama.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
W = "https://indoramaventures.com/en/worldwide/"
PN = ("Indorama Ventures Oxides Port Neches Plant", "Port Neches", "TX", W + "1508/indorama-ventures-oxides")
CB = ("Indorama Ventures Chocolate Bayou Plant", "Alvin", "TX", W + "1509/indorama-ventures-oxides-llc")
WL = ("Indorama Ventures Olefins", "Westlake", "LA", W + "1214/indorama-ventures-olefins")
INT, PLAS, OG = "Chemical intermediates", "Plastics and polymers", "Oil and gas"
ROWS = [
    ("74-85-1", "Ethene", ["Ethylene"], "Basic building block for polyethylene, ethylene oxide and many plastics.", INT + "; " + PLAS, PN, ""),
    ("75-21-8", "Oxirane", ["Ethylene oxide", "EO"], "Intermediate used to make glycols, ethanolamines and surfactants.", INT, PN, ""),
    ("107-21-1", "Ethane-1,2-diol", ["Ethylene glycol", "MEG"], "Glycol used in antifreeze and to make polyester fibre and PET.", INT + "; Textiles; " + PLAS, PN, ""),
    ("111-46-6", "2,2'-Oxydiethanol", ["Diethylene glycol", "DEG"], "Glycol used in polyester resins, gas drying and as a solvent.", INT + "; " + OG, PN, ""),
    ("141-43-5", "2-Aminoethanol", ["Monoethanolamine", "MEA"], "Amine used to scrub CO2 and H2S from gas and to make surfactants.", OG + "; " + INT, PN, ""),
    ("111-42-2", "2,2'-Iminodiethanol", ["Diethanolamine", "DEA"], "Amine used in gas treating, surfactants and herbicides.", OG + "; Agriculture; " + INT, PN, ""),
    ("102-71-6", "2,2',2''-Nitrilotriethanol", ["Triethanolamine", "TEA"], "Amine used in cement grinding aids, personal care and metalworking fluids.", "Construction; Personal care", PN, ""),
    ("1634-04-4", "2-Methoxy-2-methylpropane", ["Methyl tert-butyl ether", "MTBE"], "Octane-boosting gasoline blending component.", OG, PN, ""),
    ("115-07-1", "Propene", ["Propylene"], "Basic building block for polypropylene, propylene oxide and acrylics.", INT + "; " + PLAS, PN, ""),
    ("57-55-6", "Propane-1,2-diol", ["Propylene glycol", "PG"], "Glycol used in polyester resins, antifreeze, food and personal care.", PLAS + "; Personal care; Food and feed", PN, ""),
    ("75-56-9", "2-Methyloxirane", ["Propylene oxide", "PO"], "Intermediate used to make polyols for polyurethane foam and propylene glycol.", INT + "; " + PLAS, PN, ""),
    ("68890-99-3", "Benzene, mono-C10-16-alkyl derivatives", ["Linear alkylbenzene", "LAB"], "Raw material for LAS, the main surfactant in laundry detergents.", "Cleaning and home care; " + INT, CB,
     "Indorama's page says linear alkylbenzene; this CAS is one Indorama reported to EPA CDR 2024 at this plant."),
    ("74-85-1", "Ethene", ["Ethylene"], "Basic building block for polyethylene, ethylene oxide and many plastics.", INT + "; " + PLAS, WL, ""),
]
# Batch 2 (Dec 31): Indorama's US ISO 14001 multi-site certificate (Indovinya site) names oxides and
# glycols at Dayton TX; the CAS are the glycols Indorama reported to EPA CDR 2024 there.
DY = ("Indorama Ventures Dayton Plant", "Dayton", "TX", "https://indovinya.indoramaventures.com/wp-content/uploads/2026/05/ISO14001_Woodlands_Woodlands_PNO_Dayton_Pasadena_03.2028.pdf")
GN = "Indorama's certificate names glycols at Dayton; this CAS is one Indorama reported to EPA CDR 2024 there."
ROWS += [
    ("57-55-6", "Propane-1,2-diol", ["Propylene glycol", "PG"], "Glycol used in polyester resins, antifreeze, food and personal care.", PLAS + "; Personal care; Food and feed", DY, GN),
    ("111-46-6", "2,2'-Oxydiethanol", ["Diethylene glycol", "DEG"], "Glycol used in polyester resins, gas drying and as a solvent.", INT + "; " + OG, DY, GN),
]
R = []
for cas, name, syn, desc, cat, (site, city, st, url), note in ROWS:
    r = {"cas": cas, "name": name, "synonyms": syn, "co": "Indorama Ventures", "site": site, "city": city, "region": st, "cc": "US",
         "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
         "year": "2026", "url": url}
    if note:
        r["plantNote"] = note
    R.append(r)
src = {"source": {"id": "company-indorama", "name": "Indorama Ventures site pages (indoramaventures.com)",
       "url": W.rstrip("/"), "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "First batch: Port Neches, Chocolate Bayou and Westlake."}, "records": R}
(ROOT / "data/sources/company-indorama.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
