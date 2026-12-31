#!/usr/bin/env python3
"""Marathon Petroleum, first batch (Dec 31 2026), from marathonpetroleum.com.

Marathon is a refiner, so its chemical list is short. The Industrial Products page names the
petrochemicals and asphalt it sells but says availability varies by refinery, so those rows start
"Plant not stated" and tools/merge_sources.py fills the plant from EPA CDR. The same page names
the refineries that make fuel-grade petroleum coke (Garyville, Galveston Bay among them), and the
Galveston Bay refinery page names propane, so those rows carry the plant. Fuels are left out.
Facts only, descriptions in our own words. Writes data/sources/company-marathon.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
IND = "https://www.marathonpetroleum.com/Operations/Industrial-Products/"
GBR = "https://www.marathonpetroleum.com/Operations/Refining/Galveston-Bay-Refinery/"
INT, OG = "Chemical intermediates", "Oil and gas"

def rec(cas, name, syn, desc, cat, url, plant=None, note=""):
    r = {"cas": cas, "name": name, "synonyms": syn, "co": "Marathon", "cc": "ZZ", "act": "Sells (catalog)",
         "plant": "Plant not stated", "trade": "", "cat": cat, "desc": desc, "soldIn": "United States", "hs": "",
         "year": "2026", "url": url, "city": "", "region": ""}
    if plant:
        r.update({"act": "Manufacture", "cc": "US", "site": plant[0], "city": plant[1], "region": plant[2],
                  "plant": f"{plant[0]}, {plant[1]}, {plant[2]}", "soldIn": ""})
    if note:
        r["plantNote"] = note
    return r

R = [
    rec("115-07-1", "Propene", ["Propylene"], "Basic building block for polypropylene, propylene oxide and acrylics.", INT + "; Plastics and polymers", IND),
    rec("1330-20-7", "Xylene", ["Xylenes", "Mixed xylenes", "Dimethylbenzene"], "Aromatic solvent and raw material for paraxylene, PET and coatings.", INT + "; Coatings, inks and adhesives", IND),
    rec("106-97-8", "Butane", ["n-Butane"], "Gas used for gasoline blending, as a petrochemical feed and as a fuel.", OG + "; " + INT, IND),
    rec("71-43-2", "Benzene", [], "Aromatic building block for styrene, cumene, phenol and nylon intermediates.", INT, IND),
    rec("108-88-3", "Toluene", ["Methylbenzene"], "Aromatic solvent and building block for TDI and gasoline blending.", INT + "; " + OG, IND),
    rec("98-82-8", "Propan-2-ylbenzene", ["Cumene", "Isopropylbenzene"], "Intermediate used to make phenol and acetone.", INT, IND),
    rec("8052-42-4", "Asphalt", ["Bitumen", "Asphalt cement"], "Binder used for road paving and roofing shingles.", "Construction", IND),
    rec("64741-79-3", "Petroleum coke", ["Fuel-grade coke", "Petcoke"], "Solid carbon fuel used for power generation and industrial heat.", OG, IND,
        ("Marathon Garyville Refinery", "Garyville", "LA"), "Fuel-grade coke."),
    rec("64741-79-3", "Petroleum coke", ["Fuel-grade coke", "Petcoke"], "Solid carbon fuel used for power generation and industrial heat.", OG, IND,
        ("Marathon Galveston Bay Refinery", "Texas City", "TX"), "Fuel-grade coke."),
    rec("74-98-6", "Propane", ["LPG"], "Fuel gas and petrochemical feedstock.", OG + "; " + INT, GBR,
        ("Marathon Galveston Bay Refinery", "Texas City", "TX")),
]
src = {"source": {"id": "company-marathon", "name": "Marathon Petroleum website (industrial products, refinery pages)",
       "url": IND, "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "Petrochemicals, asphalt, coke and propane; refinery fuels left out."}, "records": R}
(ROOT / "data/sources/company-marathon.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
