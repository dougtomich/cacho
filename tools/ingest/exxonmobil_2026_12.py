#!/usr/bin/env python3
"""ExxonMobil, first batch (Dec 31 2026), from ExxonMobil's own plant fact sheets
(corporate.exxonmobil.com). Each sheet names the plant and its products, so every record carries
the plant as ExxonMobil states it, one record per chemical per plant (licence key company-facts).
Where a sheet names a group (high performance base stocks at Beaumont), the CAS numbers are the
ones ExxonMobil reported to EPA CDR 2024 at that plant, and plantNote says so. Product lines with
no clear CAS (linear alpha olefins and metallocene PAO at Baytown, Exact, EXXPRO, Escorez,
adhesives, solvents) are left out for now, as are refinery fuels.
Facts only, descriptions in our own words. Writes data/sources/company-exxonmobil.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
F = "https://corporate.exxonmobil.com/-/media/global/files/locations/united-states-operations/"
PAGES = {
    "BTC": ("ExxonMobil Baytown Chemical Plant", "Baytown", "TX", F + "baytown/2026/baytown-complex-fact-sheet.pdf"),
    "BOP": ("ExxonMobil Baytown Olefins Plant", "Baytown", "TX", F + "baytown/2026/baytown-olefins-fact-sheet.pdf"),
    "MBPP": ("ExxonMobil Mont Belvieu Plastics Plant", "Mont Belvieu", "TX", F + "baytown/2026/mont-belvieu-plastics-plant-fact-sheet.pdf"),
    "BRCP": ("ExxonMobil Baton Rouge Chemical Plant", "Baton Rouge", "LA", F + "baton-rouge/2022-brcp-fact-sheet.pdf"),
    "BRPP": ("ExxonMobil Baton Rouge Plastics Plant", "Baton Rouge", "LA", F + "baton-rouge/2022-brpp-fact-sheet.pdf"),
    "BMCP": ("ExxonMobil Beaumont Chemical Plant", "Beaumont", "TX", F + "beaumont/2023-beaumont-chemical-plant-fact-sheet.pdf"),
    "BMPE": ("ExxonMobil Beaumont Polyethylene Plant", "Beaumont", "TX", F + "beaumont/2023-beaumont-polyethylene-plant-fact-sheet.pdf"),
}
INT, PLAS, OG = "Chemical intermediates", "Plastics and polymers", "Oil and gas"
PAO = "Synthetic base stock for motor oils such as Mobil 1 and for industrial lubricants."
C = {
    "74-85-1": ("Ethene", ["Ethylene"], "Basic building block for polyethylene, ethylene oxide and many plastics.", INT + "; " + PLAS, ""),
    "115-07-1": ("Propene", ["Propylene"], "Basic building block for polypropylene and other plastics and chemicals.", INT + "; " + PLAS, ""),
    "106-99-0": ("Buta-1,3-diene", ["Butadiene", "Crude butadiene"], "Monomer used to make tyres, synthetic rubber and engineering plastics.", "Rubber; " + PLAS, ""),
    "71-43-2": ("Benzene", [], "Aromatic building block for styrene, cumene, phenol and nylon intermediates.", INT, ""),
    "106-42-3": ("1,4-Dimethylbenzene", ["Paraxylene", "p-Xylene", "PX"], "Raw material for PTA, used to make polyester fibre and PET bottles.", INT + "; Textiles; " + PLAS, ""),
    "95-47-6": ("1,2-Dimethylbenzene", ["Orthoxylene", "o-Xylene", "OX"], "Raw material for phthalic anhydride, used in plasticizers and resins.", INT, ""),
    "106-98-9": ("But-1-ene", ["Butene-1", "1-Butene"], "Comonomer used to make polyethylene.", PLAS + "; " + INT, ""),
    "115-11-7": ("2-Methylprop-1-ene", ["Isobutylene", "Isobutene"], "Monomer used to make butyl rubber.", "Rubber; " + INT, ""),
    "9003-07-0": ("Polypropylene", ["PP"], "Plastic used for battery cases, car parts, carpet fibre, packaging and medical supplies.", PLAS, ""),
    "9010-85-9": ("Isobutylene-isoprene copolymer", ["Butyl rubber", "IIR"], "Rubber used for tyre inner tubes and inner liners.", "Rubber", ""),
    "9010-79-1": ("Propylene-ethylene copolymer", ["Vistamaxx", "Propylene-based elastomer"], "Elastomer used in roofing, carpet backing, car parts and adhesives.", PLAS + "; Rubber", "Vistamaxx"),
    "9002-88-4": ("Polyethylene", ["PE", "HDPE", "LDPE", "LLDPE", "Exceed", "Enable"], "Plastic used for film, shrink wrap, packaging and moulded parts.", PLAS, ""),
    "67-63-0": ("Propan-2-ol", ["Isopropyl alcohol", "IPA"], "Solvent used in cleaners, disinfectants, coatings and electronics.", "Cleaning and home care; Electronics", ""),
    "68649-12-7": ("1-Decene, tetramer, mixed with 1-decene trimer, hydrogenated", ["PAO", "Polyalphaolefin"], PAO, OG, "hpb"),
    "68649-11-6": ("1-Decene, dimer, hydrogenated", ["PAO", "Polyalphaolefin"], PAO, OG, "hpb"),
    "151006-58-5": ("1-Dodecene, dimer with 1-decene, hydrogenated", ["PAO", "Polyalphaolefin"], PAO, OG, "hpb"),
}
NOTE = {"hpb": "ExxonMobil's sheet says high performance base stocks; this CAS is one ExxonMobil reported to EPA CDR 2024 at this plant."}
TRADE = {("MBPP", "9002-88-4"): "Exceed; Enable", ("BRPP", "9010-79-1"): "Vistamaxx", ("BTC", "9010-79-1"): "Vistamaxx"}
PNOTE = {("MBPP", "9002-88-4"): "High density and linear low density polyethylene.", ("BRPP", "9002-88-4"): "Low density polyethylene.",
         ("BMPE", "9002-88-4"): "The plant's sheet names its end uses (shrink wrap, film); the product is polyethylene."}
MADE = {
    "BTC": ["115-07-1", "106-42-3", "71-43-2", "95-47-6", "106-98-9", "115-11-7", "9003-07-0", "9010-85-9", "9010-79-1"],
    "BOP": ["74-85-1", "115-07-1", "106-99-0"],
    "MBPP": ["9002-88-4"],
    "BRCP": ["67-63-0"],
    "BRPP": ["9002-88-4", "9010-79-1"],
    "BMCP": ["74-85-1", "115-07-1", "106-99-0", "71-43-2", "106-42-3", "68649-12-7", "68649-11-6", "151006-58-5"],
    "BMPE": ["9002-88-4"],
}
R = []
for plant, cass in MADE.items():
    site, city, st, url = PAGES[plant]
    for cas in cass:
        name, syn, desc, cat, g = C[cas]
        r = {"cas": cas, "name": name, "synonyms": syn, "co": "ExxonMobil", "site": site, "city": city, "region": st,
             "cc": "US", "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": TRADE.get((plant, cas), ""),
             "cat": cat, "desc": desc, "soldIn": "", "hs": "", "year": "2026", "url": url}
        n = NOTE.get(g) or PNOTE.get((plant, cas))
        if n:
            r["plantNote"] = n
        R.append(r)
# Batch 2 (Dec 31): ExxonMobil's Baton Rouge facilities page says the polyolefins plant makes HDPE and
# polypropylene (HDPE there is already covered by the plastics plant row's CAS).
R.append({"cas": "9003-07-0", "name": "Polypropylene", "synonyms": ["PP"], "co": "ExxonMobil",
          "site": "ExxonMobil Baton Rouge Polyolefins Plant", "city": "Baton Rouge", "region": "LA", "cc": "US", "act": "Manufacture",
          "plant": "ExxonMobil Baton Rouge Polyolefins Plant, Baton Rouge, LA", "trade": "", "cat": "Plastics and polymers",
          "desc": "Plastic used for packaging, fibres, car parts and household goods.", "soldIn": "", "hs": "", "year": "2026",
          "url": "https://corporate.exxonmobil.com/locations/united-states/baton-rouge-operations/our-facilities"})
src = {"source": {"id": "company-exxonmobil", "name": "ExxonMobil plant fact sheets (corporate.exxonmobil.com)",
       "url": "https://corporate.exxonmobil.com/locations/united-states", "license": "company-facts",
       "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
       "note": "First batch: Baytown, Mont Belvieu, Baton Rouge and Beaumont chemical and plastics plants."}, "records": R}
(ROOT / "data/sources/company-exxonmobil.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records,", len({r['cas'] for r in R}), "chemicals")
