#!/usr/bin/env python3
"""Chevron Phillips Chemical, first batch (Dec 31 2026), from cpchem.com plant pages.

Each page or fact sheet names the plant and its products, so every record carries the plant as
CPChem states it, one record per chemical per plant (licence key company-facts). Where CPChem
names a product group (normal alpha olefins, polyalphaolefins, organosulfur chemicals, reference
fuels), the CAS numbers are the ones CPChem itself reported to EPA CDR 2024 at that same plant,
and plantNote says so. Facts only, descriptions in our own words.
Writes data/sources/company-cpchem.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
LOC = "https://www.cpchem.com/locations/north-america/"
PAGES = {
    "Cedar Bayou": ("CPChem Cedar Bayou Plant", "Baytown", "TX", "https://www.cpchem.com/sites/default/files/2026-06/CB%20Fact%20Sheet%202026.pdf"),
    "Port Arthur": ("CPChem Port Arthur Plant", "Port Arthur", "TX", LOC + "port-arthur-texas"),
    "Sweeny": ("CPChem Sweeny Complex", "Sweeny", "TX", LOC + "brazoria-county-texas"),
    "Old Ocean": ("CPChem Old Ocean Plant", "Old Ocean", "TX", LOC + "brazoria-county-texas"),
    "Borger": ("CPChem Borger Plant", "Borger", "TX", LOC + "borger-texas"),
    # Batch 3 (Dec 31): Pasadena Plastics Complex and STCC Polyethylene (Orange) make HDPE; Pascagoula makes benzene.
    "Pasadena": ("CPChem Pasadena Plastics Complex", "Pasadena", "TX", LOC + "pasadena-texas"),
    "Orange": ("CPChem STCC Polyethylene Plant", "Orange", "TX", LOC + "southeast-texas-chemical-complex"),
    "Pascagoula": ("CPChem Pascagoula Plant", "Pascagoula", "MS", LOC + "pascagoula-mississippi"),
}
INT, PLAS, OG, MIN = "Chemical intermediates", "Plastics and polymers", "Oil and gas", "Mining and metals"
LAO = "Normal alpha olefin used as a polyethylene comonomer and to make lubricants and surfactants."
PAO = "Polyalphaolefin base oil for synthetic motor oils and industrial lubricants."
MER = "Organosulfur chemical used as an intermediate, odorant or polymer chain-transfer agent."
C = {
    "74-85-1": ("Ethene", ["Ethylene"], "Basic building block for polyethylene, ethylene oxide and many plastics.", INT + "; " + PLAS, ""),
    "115-07-1": ("Propene", ["Propylene"], "Basic building block for polypropylene, propylene oxide and acrylics.", INT + "; " + PLAS, ""),
    "71-43-2": ("Benzene", ["Benzol"], "Aromatic used to make styrene, cumene, cyclohexane and nylon raw materials.", INT, ""),
    "9002-88-4": ("Polyethylene", ["PE", "HDPE", "LDPE", "LLDPE", "Marlex"], "Plastic used for pipe, film, bottles, packaging and coolers.", PLAS, ""),
    "592-41-6": ("Hex-1-ene", ["1-Hexene"], "Comonomer used to make linear low and high density polyethylene.", PLAS + "; " + INT, ""),
    "110-82-7": ("Cyclohexane", ["Hexahydrobenzene"], "Intermediate used to make nylon raw materials, and a solvent.", INT + "; Textiles", ""),
    "106-98-9": ("But-1-ene", ["1-Butene"], LAO, PLAS + "; " + INT, "nao"),
    "111-66-0": ("Oct-1-ene", ["1-Octene"], LAO, PLAS + "; " + INT, "nao"),
    "872-05-9": ("Dec-1-ene", ["1-Decene"], "Normal alpha olefin used to make polyalphaolefin synthetic lubricants.", OG + "; " + INT, "nao"),
    "112-41-4": ("Dodec-1-ene", ["1-Dodecene"], LAO, INT, "nao"),
    "1120-36-1": ("Tetradec-1-ene", ["1-Tetradecene"], LAO, INT, "nao"),
    "629-73-2": ("Hexadec-1-ene", ["1-Hexadecene"], "Normal alpha olefin used in drilling fluids, paper sizing and surfactants.", OG + "; " + INT, "nao"),
    "112-88-9": ("Octadec-1-ene", ["1-Octadecene"], "Normal alpha olefin used in drilling fluids, paper sizing and surfactants.", OG + "; " + INT, "nao"),
    "68649-12-7": ("1-Decene, tetramer, mixed with 1-decene trimer, hydrogenated", ["PAO", "Polyalphaolefin"], PAO, OG, "pao"),
    "151006-62-1": ("1-Dodecene, trimer, hydrogenated", ["PAO", "Polyalphaolefin"], PAO, OG, "pao"),
    "74-93-1": ("Methanethiol", ["Methyl mercaptan"], "Organosulfur intermediate used to make methionine for animal feed and agrochemicals.", "Food and feed; Agriculture; " + INT, "osc"),
    "75-18-3": ("Methylsulfanylmethane", ["Dimethyl sulfide", "DMS"], "Organosulfur chemical used as a natural gas odorant and catalyst sulfiding agent.", OG + "; " + INT, "osc"),
    "624-92-0": ("Methyldisulfanylmethane", ["Dimethyl disulfide", "DMDS"], "Organosulfur chemical used to sulfide refinery catalysts and as a soil fumigant.", OG + "; Agriculture", "osc"),
    "75-66-1": ("2-Methylpropane-2-thiol", ["tert-Butyl mercaptan", "TBM"], "Odorant added to natural gas so leaks can be smelled.", OG, "osc"),
    "75-33-2": ("Propane-2-thiol", ["Isopropyl mercaptan"], MER, INT + "; " + OG, "osc"),
    "107-03-9": ("Propane-1-thiol", ["n-Propyl mercaptan"], "Organosulfur intermediate used to make agrochemicals.", INT + "; Agriculture", "osc"),
    "109-79-5": ("Butane-1-thiol", ["n-Butyl mercaptan"], "Organosulfur intermediate used in agrochemicals, flavours and odorants.", INT + "; Agriculture", "osc"),
    "513-53-1": ("Butane-2-thiol", ["sec-Butyl mercaptan"], "Odorant component and organosulfur intermediate.", OG + "; " + INT, "osc"),
    "112-55-0": ("Dodecane-1-thiol", ["n-Dodecyl mercaptan", "NDM"], "Chain-transfer agent used to control polymer size in rubber and plastics.", "Rubber; " + PLAS, "osc"),
    "25103-58-6": ("tert-Dodecanethiol", ["tert-Dodecyl mercaptan", "TDM"], "Chain-transfer agent used in making SBR rubber, ABS and acrylic polymers.", "Rubber; " + PLAS, "osc"),
    "25360-10-5": ("tert-Nonanethiol", ["tert-Nonyl mercaptan"], "Organosulfur chemical used as a lubricant additive intermediate and chain-transfer agent.", OG + "; " + PLAS, "osc"),
    "5188-07-8": ("Sodium methanethiolate", ["Sodium methyl mercaptide"], "Organosulfur intermediate used in agrochemical and drug synthesis.", INT + "; Agriculture", "osc"),
    "126-33-0": ("Thiolane 1,1-dioxide", ["Sulfolane"], "Solvent used to extract aromatics and to clean sour gas.", OG + "; " + INT, "osc"),
    "540-84-1": ("2,2,4-Trimethylpentane", ["Isooctane"], "Reference fuel that defines the 100 point of the octane scale.", OG, "ref"),
}
NOTE = {"nao": "CPChem's fact sheet says normal alpha olefins; this CAS is one CPChem reported to EPA CDR 2024 at this plant.",
        "pao": "CPChem's fact sheet says polyalphaolefins; this CAS is one CPChem reported to EPA CDR 2024 at this plant.",
        "osc": "CPChem's page says organosulfur chemicals; this CAS is one CPChem reported to EPA CDR 2024 at this plant.",
        "ref": "CPChem's page says performance and reference fuels; this CAS is one CPChem reported to EPA CDR 2024 at this plant."}
MADE = {
    "Cedar Bayou": ["74-85-1", "115-07-1", "9002-88-4", "592-41-6", "106-98-9", "111-66-0", "872-05-9", "112-41-4",
                    "1120-36-1", "629-73-2", "112-88-9", "68649-12-7", "151006-62-1"],
    "Port Arthur": ["74-85-1", "115-07-1", "110-82-7"],
    "Sweeny": ["74-85-1", "115-07-1"],
    "Old Ocean": ["9002-88-4", "592-41-6"],
    "Borger": ["74-93-1", "75-18-3", "624-92-0", "75-66-1", "75-33-2", "107-03-9", "109-79-5", "513-53-1", "112-55-0",
               "25103-58-6", "25360-10-5", "5188-07-8", "126-33-0", "540-84-1"],
    "Pasadena": ["9002-88-4"],
    "Orange": ["9002-88-4"],
    "Pascagoula": ["71-43-2"],
}
TRADES = {"9002-88-4": "Marlex", "25103-58-6": "Sulfole 120", "126-33-0": "Sulfolane-W"}
for k, t in TRADES.items():
    if k in C and t not in C[k][1]:
        C[k][1].append(t)
R = []
for plant, cass in MADE.items():
    site, city, st, url = PAGES[plant]
    for cas in cass:
        name, syn, desc, cat, g = C[cas]
        r = {"cas": cas, "name": name, "synonyms": syn, "co": "Chevron Phillips Chemical", "site": site, "city": city,
             "region": st, "cc": "US", "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": TRADES.get(cas, ""),
             "cat": cat, "desc": desc, "soldIn": "", "hs": "", "year": "2026", "url": url}
        if g:
            r["plantNote"] = NOTE[g]
        R.append(r)
SP = "https://www.cpchem.com/what-we-do/solutions/specialty-chemicals/products/"
for cas, name, syn, desc, cat, page in [
        ("2935-90-2", "Methyl 3-sulfanylpropanoate", ["Methyl 3-mercaptopropionate", "MMP"], "Organosulfur intermediate used to make PVC heat stabilizers, agrochemicals and polymer chain-transfer agents.", INT + "; " + PLAS, "methyl-3-mercaptopropionate"),
        ("143-10-2", "Decane-1-thiol", ["n-Decyl mercaptan"], "Organosulfur chemical used as a polymer chain-transfer agent and intermediate.", PLAS + "; " + INT, "n-decyl-mercaptan")]:
    R.append({"cas": cas, "name": name, "synonyms": syn, "co": "Chevron Phillips Chemical", "cc": "ZZ", "act": "Sells (catalog)",
              "plant": "Plant not stated", "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "", "year": "2026",
              "url": SP + page, "city": "", "region": ""})
src = {"source": {"id": "company-cpchem", "name": "Chevron Phillips Chemical plant pages (cpchem.com)",
       "url": "https://www.cpchem.com/locations", "license": "company-facts",
       "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
       "note": "First batch: Cedar Bayou, Port Arthur, Sweeny, Old Ocean and Borger, Texas."}, "records": R}
(ROOT / "data/sources/company-cpchem.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records,", len({r['cas'] for r in R}), "chemicals")
