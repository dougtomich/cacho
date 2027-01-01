#!/usr/bin/env python3
"""Formosa Plastics USA and Westlake, first batch (Dec 31 2026), from each company's own pages.

Formosa: its Our Operations page lists the units at Point Comfort TX and Baton Rouge LA.
Westlake: its chlorine and chlor-alkali page names chlorine at Geismar LA and Calvert City KY and
muriatic acid at Lake Charles LA. Westlake's Dec 2025 release says it stopped the Lake Charles VCM
plant, one Lake Charles chlor-alkali unit and the Lake Charles styrene plant, so none of those are
listed. One record per chemical per plant (licence key company-facts). Facts only, our words.
Writes company-formosa.json and company-westlake.json in data/sources/.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
LIC = "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md"
FO = "https://www.fpcusa.com/about-formosa/our-operations"
WE = "https://westlake.com/chlorovinyls/chlorinechlor-alkali"
PLAS, INT, WT = "Plastics and polymers", "Chemical intermediates", "Water treatment"
C = {
    "75-01-4": ("Chloroethene", ["Vinyl chloride", "VCM"], "Monomer used to make PVC.", PLAS + "; " + INT),
    "9002-86-2": ("Poly(vinyl chloride)", ["PVC"], "Plastic used for pipe, siding, window frames, wire coating and flooring.", PLAS + "; Construction"),
    "74-85-1": ("Ethene", ["Ethylene"], "Basic building block for polyethylene, EDC and glycols.", INT + "; " + PLAS),
    "115-07-1": ("Propene", ["Propylene"], "Basic building block for polypropylene.", INT + "; " + PLAS),
    "9002-88-4": ("Polyethylene", ["PE", "HDPE", "LLDPE", "LDPE"], "Plastic used for film, bags, bottles and moulded parts.", PLAS),
    "9003-07-0": ("Polypropylene", ["PP"], "Plastic used for packaging, fibres, car parts and household goods.", PLAS),
    "7782-50-5": ("Chlorine", ["Cl2"], "Basic chemical used to make PVC, solvents and water disinfectants.", INT + "; " + WT),
    "1310-73-2": ("Sodium hydroxide", ["Caustic soda", "Lye"], "Strong alkali used in pulp and paper, alumina, soaps and water treatment.", INT + "; Pulp and paper; " + WT),
    "107-06-2": ("1,2-Dichloroethane", ["Ethylene dichloride", "EDC"], "Intermediate used to make vinyl chloride for PVC.", INT + "; " + PLAS),
    "107-21-1": ("Ethane-1,2-diol", ["Ethylene glycol", "MEG"], "Glycol used to make polyester fibre and PET, and in antifreeze.", INT + "; Textiles; " + PLAS),
    "7681-52-9": ("Sodium hypochlorite", ["Bleach", "Industrial bleach"], "Disinfectant used to treat drinking water, pools and wastewater, and in cleaners.", WT + "; Cleaning and home care"),
    "7647-01-0": ("Hydrochloric acid", ["Muriatic acid", "HCl"], "Acid used in steel pickling, oil well acidizing, water treatment and food processing.", "Mining and metals; Oil and gas; " + WT),
}

def rec(co, cas, site, city, st, url):
    name, syn, desc, cat = C[cas]
    return {"cas": cas, "name": name, "synonyms": syn, "co": co, "site": site, "city": city, "region": st, "cc": "US",
            "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
            "year": "2026", "url": url}

def write(sid, name, url, note, recs):
    src = {"source": {"id": sid, "name": name, "url": url, "license": "company-facts", "licenseUrl": LIC,
           "retrieved": "2026-12-31", "note": note}, "records": recs}
    (ROOT / f"data/sources/{sid}.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(sid, len(recs), "records")

PC = ("Formosa Point Comfort Plant", "Point Comfort", "TX", FO)
BR = ("Formosa Baton Rouge Plant", "Baton Rouge", "LA", FO)
write("company-formosa", "Formosa Plastics USA operations page (fpcusa.com)", FO, "Point Comfort, Texas and Baton Rouge, Louisiana.",
      [rec("Formosa Plastics", c, *PC) for c in ["75-01-4", "9002-86-2", "74-85-1", "115-07-1", "9002-88-4", "9003-07-0", "7782-50-5",
                                                 "1310-73-2", "107-06-2", "107-21-1"]] +
      [rec("Formosa Plastics", c, *BR) for c in ["9002-86-2", "75-01-4"]] +
      # Batch 2: Formosa's chlor-alkali page lists hydrochloric acid and bleach; its operations page puts
      # chlor-alkali only at Point Comfort, so they are recorded there with a plantNote.
      [dict(rec("Formosa Plastics", c, "Formosa Point Comfort Plant", "Point Comfort", "TX", "https://www.fpcusa.com/products/chlor-alkali/"),
            plantNote="Formosa's chlor-alkali page lists this product; its operations page names chlor-alkali only at Point Comfort.")
       for c in ["7647-01-0", "7681-52-9"]])
write("company-westlake", "Westlake chlorine and chlor-alkali page (westlake.com)", WE, "Chlorine at Geismar and Calvert City; muriatic acid at Lake Charles.", [
    rec("Westlake", "7782-50-5", "Westlake Geismar Plant", "Geismar", "LA", WE),
    rec("Westlake", "7782-50-5", "Westlake Calvert City Plant", "Calvert City", "KY", WE),
    rec("Westlake", "7647-01-0", "Westlake Lake Charles Complex", "Lake Charles", "LA", WE)])
