#!/usr/bin/env python3
"""Shell, first batch (Dec 31 2026), from Shell's own US site pages (shell.us, updated Mar 2026).

Each page names the plant and its products, so every record carries the plant as Shell states it,
one record per chemical per plant, linked to that page (licence key company-facts). Facts only,
descriptions in our own words. Where Shell names a product group ("linear alpha olefins",
"ethoxylates", "detergent alcohol", "butylenes"), the CAS numbers are the ones Shell itself
reported to EPA CDR 2024 for that same plant, and plantNote says so.
Shell's refinery products (fuels, LPG, coke) are left out. Writes data/sources/company-shell.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
US = "https://www.shell.us/about-us/who-we-are/shell-usa-at-a-glance/projects-and-locations/"
PAGES = {
    "Geismar": ("Shell Geismar Chemical Plant", "Geismar", "LA", US + "geismar-plant/what-we-make.html"),
    "Deer Park": ("Shell Deer Park Chemicals", "Deer Park", "TX", US + "deer-park-manufacturing-site/about-shell-deer-park.html"),
    "Norco": ("Shell Energy and Chemicals Park Norco", "Norco", "LA", US + "shell-norco/shell-norco-manufacturing-complex.html"),
}
INT, PLAS, CLEAN, PC = "Chemical intermediates", "Plastics and polymers", "Cleaning and home care", "Personal care"
LAO = "Linear alpha olefin used as a comonomer for polyethylene and to make synthetic lubricants and detergents."
ETH = "Alcohol ethoxylate surfactant used in laundry detergents, cleaners and industrial processes."
DAL = "Detergent-range alcohol used to make surfactants for detergents, shampoos and cleaners."
CHEM = {  # cas: (name, synonyms, description, categories, group note)
    "592-41-6": ("Hex-1-ene", ["1-Hexene", "Alpha hexene"], LAO, PLAS + "; " + INT, "lao"),
    "111-66-0": ("Oct-1-ene", ["1-Octene", "Alpha octene"], LAO, PLAS + "; " + INT, "lao"),
    "872-05-9": ("Dec-1-ene", ["1-Decene", "Alpha decene"], "Linear alpha olefin used to make polyalphaolefin synthetic motor oils.", "Oil and gas; " + INT, "lao"),
    "112-41-4": ("Dodec-1-ene", ["1-Dodecene"], LAO, INT + "; " + CLEAN, "lao"),
    "1120-36-1": ("Tetradec-1-ene", ["1-Tetradecene"], LAO, INT + "; " + CLEAN, "lao"),
    "629-73-2": ("Hexadec-1-ene", ["1-Hexadecene"], "Linear alpha olefin used in drilling fluids, paper sizing and surfactants.", "Oil and gas; Pulp and paper; " + INT, "lao"),
    "112-88-9": ("Octadec-1-ene", ["1-Octadecene"], "Linear alpha olefin used in drilling fluids, paper sizing and surfactants.", "Oil and gas; Pulp and paper; " + INT, "lao"),
    "107-21-1": ("Ethane-1,2-diol", ["Ethylene glycol", "MEG", "Monoethylene glycol"], "Glycol used in antifreeze and coolant and to make polyester fibre and PET bottles.", INT + "; Textiles; " + PLAS, ""),
    "75-21-8": ("Oxirane", ["Ethylene oxide", "EO"], "Intermediate used to make glycols, ethoxylates and ethanolamines.", INT, ""),
    "68131-39-5": ("Alcohols, C12-15, ethoxylated", ["C12-15 alcohol ethoxylate"], ETH, CLEAN + "; " + PC, "eth"),
    "66455-14-9": ("Alcohols, C12-13, ethoxylated", ["C12-13 alcohol ethoxylate"], ETH, CLEAN, "eth"),
    "68439-46-3": ("Alcohols, C9-11, ethoxylated", ["C9-11 alcohol ethoxylate"], ETH, CLEAN, "eth"),
    "68002-97-1": ("Alcohols, C10-16, ethoxylated", ["C10-16 alcohol ethoxylate"], ETH, CLEAN, "eth"),
    "63393-82-8": ("Alcohols, C12-15", ["C12-15 alcohol"], DAL, INT + "; " + CLEAN + "; " + PC, "dal"),
    "75782-86-4": ("Alcohols, C12-13", ["C12-13 alcohol"], DAL, INT + "; " + CLEAN, "dal"),
    "75782-87-5": ("Alcohols, C14-15", ["C14-15 alcohol"], DAL, INT + "; " + CLEAN, "dal"),
    "66455-17-2": ("Alcohols, C9-11", ["C9-11 alcohol"], "Alcohol used to make surfactants and plasticizers.", INT + "; " + CLEAN, "dal"),
    "74-85-1": ("Ethene", ["Ethylene"], "Basic building block for polyethylene, ethylene oxide and many plastics.", INT + "; " + PLAS, ""),
    "115-07-1": ("Propene", ["Propylene"], "Basic building block for polypropylene, propylene oxide and acrylics.", INT + "; " + PLAS, ""),
    "25167-67-3": ("Butene", ["Butylenes", "Butenes"], "C4 olefins used to make plastics comonomers, fuel additives and chemicals.", INT, "but"),
    "106-99-0": ("Buta-1,3-diene", ["Butadiene", "1,3-Butadiene"], "Monomer used to make synthetic rubber, tyres and ABS plastic.", "Rubber; " + PLAS, ""),
    "78-79-5": ("2-Methylbuta-1,3-diene", ["Isoprene"], "Monomer used to make synthetic rubber and adhesives.", "Rubber; Coatings, inks and adhesives", ""),
    "504-60-9": ("Penta-1,3-diene", ["Piperylene", "1,3-Pentadiene"], "Diene used to make hydrocarbon resins for adhesives, tapes and inks.", "Coatings, inks and adhesives; " + INT, ""),
    "108-95-2": ("Phenol", ["Carbolic acid", "Hydroxybenzene"], "Intermediate used to make bisphenol A, phenolic resins and nylon.", INT + "; " + PLAS, ""),
    "67-64-1": ("Propan-2-one", ["Acetone"], "Solvent and intermediate used in coatings, cleaners, MMA and bisphenol A.", INT + "; Coatings, inks and adhesives; " + CLEAN, ""),
}
GROUP = {"lao": "Shell's page says linear alpha olefins; this CAS is one Shell reported to EPA CDR 2024 at this plant.",
         "eth": "Shell's page says ethoxylates; this CAS is one Shell reported to EPA CDR 2024 at this plant.",
         "dal": "Shell's page says detergent alcohol; this CAS is one Shell reported to EPA CDR 2024 at this plant.",
         "but": "Shell's page says butylenes."}
MADE = {
    "Geismar": ["592-41-6", "111-66-0", "872-05-9", "112-41-4", "1120-36-1", "629-73-2", "112-88-9", "107-21-1", "75-21-8",
                "68131-39-5", "66455-14-9", "68439-46-3", "68002-97-1", "63393-82-8", "75782-86-4", "75782-87-5", "66455-17-2"],
    "Deer Park": ["74-85-1", "115-07-1", "25167-67-3", "78-79-5", "106-99-0", "504-60-9", "108-95-2", "67-64-1"],
    "Norco": ["74-85-1", "115-07-1", "106-99-0"],
}
R = []
for plant, cass in MADE.items():
    site, city, st, url = PAGES[plant]
    for cas in cass:
        name, syn, desc, cat, g = CHEM[cas]
        r = {"cas": cas, "name": name, "synonyms": syn, "co": "Shell", "site": site, "city": city, "region": st,
             "cc": "US", "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": "", "cat": cat, "desc": desc,
             "soldIn": "", "hs": "", "year": "2026", "url": url}
        if g:
            r["plantNote"] = GROUP[g]
        R.append(r)
# Batch 2 (Dec 31): Shell Polymers Monaca PA. Its page (rendered in a browser) says the plant
# supplies HDPE and LLDPE resin.
R.append({"cas": "9002-88-4", "name": "Polyethylene", "synonyms": ["HDPE", "LLDPE", "High-density polyethylene", "Linear low-density polyethylene"],
          "co": "Shell", "site": "Shell Polymers Monaca", "city": "Monaca", "region": "PA", "cc": "US", "act": "Manufacture",
          "plant": "Shell Polymers Monaca, Monaca, PA", "trade": "", "cat": "Plastics and polymers",
          "desc": "Plastic resin used in film, packaging, bottles, pipe and molded goods.", "soldIn": "", "hs": "", "year": "2026",
          "url": "https://www.shell.us/business/sectors/shell-polymers.html"})
src = {"source": {"id": "company-shell", "name": "Shell USA plant pages (shell.us)",
       "url": US.rstrip("/") + ".html", "license": "company-facts",
       "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
       "note": "First batch: chemicals Shell's Geismar, Deer Park and Norco pages say each plant makes."}, "records": R}
(ROOT / "data/sources/company-shell.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records,", len({r['cas'] for r in R}), "chemicals")
