#!/usr/bin/env python3
"""INEOS, first batch (Dec 31 2026), from ineos.com site and business pages.

Each page names the plant and its products, so every record carries the plant as INEOS states
it, one record per chemical per plant (licence key company-facts). Where INEOS names a group
(linear alpha olefins, polyalphaolefins, ethylene glycols, glycol ethers), the CAS numbers are the
ones reported to EPA CDR 2024 at the same plant, and plantNote says so. The Bayport Underwood
plant was bought from LyondellBasell in 2024, so CDR 2024 still lists it under Equistar.
Batch 2: acetic acid at Texas City (Dec 2023 acquisition release), cumene at Pasadena and phenol
at Mobile AL (INEOS Phenol sites page). Facts only, our own words.
Writes data/sources/company-ineos.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
GL = ("INEOS Nitriles Green Lake", "Port Lavaca", "TX", "https://ineos.com/sites/green-lake")
CB = ("INEOS Chocolate Bayou Works", "Alvin", "TX", "https://ineos.com/sites/chocolate-bayou")
PQ = ("INEOS Oxide Plaquemine", "Plaquemine", "LA", "https://www.ineos.com/sites/plaquemine/")
TC = ("INEOS Acetyls Texas City", "Texas City", "TX", "https://www.ineos.com/news/ineos-completes-the-acquisition-of-the-eastman-texas-city-site/")
PA = ("INEOS Phenol Pasadena", "Pasadena", "TX", "https://www.ineos.com/businesses/ineos-phenol/sites/")
MO = ("INEOS Phenol Mobile", "Mobile", "AL", "https://www.ineos.com/businesses/ineos-phenol/sites/")
BU = ("INEOS Oxide Bayport Underwood Plant", "Pasadena", "TX", "https://ineos.com/businesses/ineos-oxide/sites")
INT, PLAS, OG, COAT, CLEAN = "Chemical intermediates", "Plastics and polymers", "Oil and gas", "Coatings, inks and adhesives", "Cleaning and home care"
LAO = "Linear alpha olefin used as a polyethylene comonomer and to make lubricants and surfactants."
GE = "Glycol ether solvent used in coatings, inks, cleaners and brake fluids."
N = {"lao": "INEOS's page says linear alpha olefins; this CAS is one INEOS reported to EPA CDR 2024 at this plant.",
     "pao": "INEOS's page says polyalphaolefins; this CAS is one INEOS reported to EPA CDR 2024 at this plant.",
     "eg": "INEOS's page says ethylene glycols; this CAS was reported to EPA CDR 2024 at this plant (then Equistar).",
     "ge": "INEOS's page says glycol ethers; this CAS was reported to EPA CDR 2024 at this plant (then Equistar).",
     "bu": "Plant bought from LyondellBasell in 2024; EPA CDR 2024 lists it under Equistar."}
ROWS = [
    ("107-13-1", "Prop-2-enenitrile", ["Acrylonitrile", "ACN"], "Monomer used to make ABS plastic, acrylic fibre and nitrile rubber.", PLAS + "; Textiles; Rubber", GL, ""),
    ("75-05-8", "Acetonitrile", ["Methyl cyanide", "ACN solvent"], "Solvent used in drug manufacturing, lab analysis and battery electrolytes.", "Pharmaceuticals; Electronics", GL, ""),
    ("75-86-5", "2-Hydroxy-2-methylpropanenitrile", ["Acetone cyanohydrin", "ACH"], "Intermediate used to make methyl methacrylate for acrylic sheet.", INT + "; " + PLAS, GL, ""),
    ("74-90-8", "Formonitrile", ["Hydrogen cyanide", "HCN"], "Intermediate used to make methyl methacrylate, nylon raw materials and chelates.", INT, GL, ""),
    ("106-99-0", "Buta-1,3-diene", ["Butadiene"], "Monomer used to make synthetic rubber, tyres and ABS plastic.", "Rubber; " + PLAS, CB, ""),
    ("74-85-1", "Ethene", ["Ethylene"], "Basic building block for polyethylene, ethylene oxide and many plastics.", INT + "; " + PLAS, CB, ""),
    ("115-07-1", "Propene", ["Propylene"], "Basic building block for polypropylene, propylene oxide and acrylics.", INT + "; " + PLAS, CB, ""),
    ("9003-07-0", "Polypropylene", ["PP"], "Plastic used for packaging, car parts, fibres and household goods.", PLAS, CB, ""),
    ("592-41-6", "Hex-1-ene", ["1-Hexene"], LAO, PLAS + "; " + INT, CB, "lao"),
    ("111-66-0", "Oct-1-ene", ["1-Octene"], LAO, PLAS + "; " + INT, CB, "lao"),
    ("872-05-9", "Dec-1-ene", ["1-Decene"], "Linear alpha olefin used to make polyalphaolefin synthetic lubricants.", OG + "; " + INT, CB, "lao"),
    ("112-41-4", "Dodec-1-ene", ["1-Dodecene"], LAO, INT, CB, "lao"),
    ("1120-36-1", "Tetradec-1-ene", ["1-Tetradecene"], LAO, INT, CB, "lao"),
    ("629-73-2", "Hexadec-1-ene", ["1-Hexadecene"], "Linear alpha olefin used in drilling fluids, paper sizing and surfactants.", OG + "; " + INT, CB, "lao"),
    ("112-88-9", "Octadec-1-ene", ["1-Octadecene"], "Linear alpha olefin used in drilling fluids, paper sizing and surfactants.", OG + "; " + INT, CB, "lao"),
    ("68649-11-6", "1-Decene, dimer, hydrogenated", ["PAO", "Polyalphaolefin", "PAO 2"], "Low viscosity polyalphaolefin base oil for synthetic lubricants.", OG, CB, "pao"),
    ("141-43-5", "2-Aminoethanol", ["Monoethanolamine", "MEA"], "Amine used to scrub CO2 and H2S from gas and to make surfactants.", OG + "; " + INT, PQ, ""),
    ("111-42-2", "2,2'-Iminodiethanol", ["Diethanolamine", "DEA"], "Amine used in gas treating, surfactants and herbicides.", OG + "; Agriculture", PQ, ""),
    ("102-71-6", "2,2',2''-Nitrilotriethanol", ["Triethanolamine", "TEA"], "Amine used in cement grinding aids, personal care and metalworking fluids.", "Construction; Personal care", PQ, ""),
    ("64-19-7", "Acetic acid", ["Ethanoic acid", "Glacial acetic acid"], "Acid used to make vinyl acetate, PTA for polyester, acetate solvents and food vinegar.", INT + "; Textiles; Food and feed", TC, ""),
    ("98-82-8", "Propan-2-ylbenzene", ["Cumene", "Isopropylbenzene"], "Intermediate used to make phenol and acetone.", INT, PA, ""),
    ("108-95-2", "Phenol", ["Carbolic acid"], "Intermediate used to make bisphenol A, phenolic resins and nylon.", INT + "; " + PLAS, MO, ""),
    ("75-21-8", "Oxirane", ["Ethylene oxide", "EO", "High-purity ethylene oxide"], "Intermediate used to make glycols, glycol ethers, ethanolamines and surfactants; also a sterilant.", INT, BU, "bu"),
    ("107-21-1", "Ethane-1,2-diol", ["Ethylene glycol", "MEG"], "Glycol used in antifreeze and to make polyester fibre and PET.", INT + "; Textiles; " + PLAS, BU, "eg"),
    ("111-46-6", "2,2'-Oxydiethanol", ["Diethylene glycol", "DEG"], "Glycol used in polyester resins, gas drying and as a solvent.", INT + "; " + OG, BU, "eg"),
    ("112-27-6", "Triethylene glycol", ["TEG"], "Glycol used to dry natural gas and to make plasticizers.", OG + "; " + INT, BU, "eg"),
    ("111-76-2", "2-Butoxyethanol", ["Ethylene glycol butyl ether", "EGBE", "Butyl glycol"], GE, COAT + "; " + CLEAN, BU, "ge"),
    ("112-34-5", "2-(2-Butoxyethoxy)ethanol", ["Diethylene glycol butyl ether", "Butyl diglycol"], GE, COAT + "; " + CLEAN, BU, "ge"),
    ("111-77-3", "2-(2-Methoxyethoxy)ethanol", ["Diethylene glycol methyl ether", "Methyl diglycol"], GE, COAT + "; Oil and gas", BU, "ge"),
    ("111-90-0", "2-(2-Ethoxyethoxy)ethanol", ["Diethylene glycol ethyl ether", "Ethyl diglycol"], GE, COAT + "; " + CLEAN, BU, "ge"),
]
# Batch 3 (Dec 31): INEOS O&P USA sites page (Battleground, Carson) and the Lima site page.
BG = ("INEOS Battleground Manufacturing Complex", "La Porte", "TX", "https://www.ineos.com/businesses/ineos-olefins-polymers-usa/sites/")
CA_ = ("INEOS Carson Plant", "Carson", "CA", "https://www.ineos.com/sites/carson/")
LI = ("INEOS Nitriles Lima Plant", "Lima", "OH", "https://www.ineos.com/sites/lima/")
ROWS += [
    ("9002-88-4", "Polyethylene", ["PE", "HDPE", "High density polyethylene"], "Plastic used for film, bottles, pipe and molded goods.", PLAS, BG, ""),
    ("9003-07-0", "Polypropylene", ["PP"], "Plastic used for packaging, car parts, fibres and household goods.", PLAS, BG, ""),
    ("9003-07-0", "Polypropylene", ["PP"], "Plastic used for packaging, car parts, fibres and household goods.", PLAS, CA_, ""),
    ("107-13-1", "Prop-2-enenitrile", ["Acrylonitrile", "ACN"], "Monomer used to make ABS plastic, acrylic fibre and nitrile rubber.", PLAS + "; Textiles; Rubber", LI, ""),
    ("75-05-8", "Acetonitrile", ["Methyl cyanide"], "Solvent used in drug manufacturing, lab analysis and battery electrolytes.", "Pharmaceuticals; Electronics", LI, ""),
    ("74-90-8", "Formonitrile", ["Hydrogen cyanide", "HCN"], "Intermediate used to make methyl methacrylate, nylon raw materials and chelates.", INT, LI, ""),
]
R = []
for cas, name, syn, desc, cat, (site, city, st, url), g in ROWS:
    r = {"cas": cas, "name": name, "synonyms": syn, "co": "INEOS", "site": site, "city": city, "region": st, "cc": "US",
         "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
         "year": "2026", "url": url}
    if g:
        r["plantNote"] = N[g] + ("" if g == "bu" or site != BU[0] else " " + N["bu"])
    R.append(r)
src = {"source": {"id": "company-ineos", "name": "INEOS site and business pages (ineos.com)", "url": "https://ineos.com/sites",
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "First batch: Green Lake, Chocolate Bayou, Plaquemine and Bayport Underwood."}, "records": R}
(ROOT / "data/sources/company-ineos.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records,", len({r['cas'] for r in R}), "chemicals")
