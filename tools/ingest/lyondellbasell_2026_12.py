#!/usr/bin/env python3
"""LyondellBasell, first batch (Dec 31 2026), from LyondellBasell's own plant fact sheets.

Each fact sheet names the plant and lists its "products produced", so every record carries the
plant as LyondellBasell states it, one record per chemical per plant, each linked to that plant's
fact sheet (licence key company-facts). Facts only, in our own words. Descriptions are ours.
Left out: Bayport Underwood (ethylene oxide and glycols, sold to INEOS in 2024), synthesis gas,
and La Porte's acetic acid and vinyl acetate (the La Porte sheet lists them under end uses, so
it doesn't clearly say they are made there; EPA CDR lists both at LyondellBasell Acetyls, La Porte).
Writes data/sources/company-lyondellbasell.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
FS = "https://www.lyondellbasell.com/globalassets/lyb/locations/_factsheet/factsheet-"
SHEETS = {
    "Channelview": ("LyondellBasell Channelview Complex", "Channelview", "TX",
                    "https://www.Lyondellbasell.com/49f301/globalassets/lyb-around-the-world/plant-sites/fact-sheets/factsheet-channelview.pdf"),
    "Bayport": ("LyondellBasell Bayport Choate Plant", "Pasadena", "TX", FS + "bayport.pdf"),
    "La Porte": ("LyondellBasell La Porte Complex", "La Porte", "TX", FS + "laporte.pdf"),
    "Corpus Christi": ("LyondellBasell Corpus Christi Complex", "Corpus Christi", "TX", FS + "corpus_christi.pdf"),
    "Matagorda": ("LyondellBasell Matagorda Complex", "Bay City", "TX", FS + "matagorda.pdf"),
    "Victoria": ("LyondellBasell Victoria Plant", "Victoria", "TX", FS + "victoria.pdf"),
    "Lake Charles": ("LyondellBasell Lake Charles Plant", "Lake Charles", "LA", FS + "lake-charles.pdf"),
    # Batch 2 (Dec 31): La Porte site page (names the acetyls), Morris site page, Clinton fact sheet.
    "La Porte acetyls": ("LyondellBasell La Porte Complex", "La Porte", "TX", "https://www.lyondellbasell.com/en/locations/north-america/united-states/la-porte/"),
    "Morris": ("LyondellBasell Morris Complex", "Morris", "IL", "https://www.lyondellbasell.com/en/locations/north-america/united-states/morris-site/"),
    "Clinton": ("LyondellBasell Clinton Complex", "Clinton", "IA", "https://www.lyondellbasell.com/globalassets/lyb/locations/_factsheet/factsheet-clinton.pdf"),
}
INT, PLAS, OG, COAT = "Chemical intermediates", "Plastics and polymers", "Oil and gas", "Coatings, inks and adhesives"
CHEM = {  # cas: (name, synonyms, description, categories, trade)
    "74-85-1": ("Ethene", ["Ethylene"], "Basic building block for polyethylene, ethylene oxide and many plastics.", INT + "; " + PLAS, ""),
    "115-07-1": ("Propene", ["Propylene"], "Basic building block for polypropylene, propylene oxide and acrylics.", INT + "; " + PLAS, ""),
    "106-99-0": ("Buta-1,3-diene", ["Butadiene", "1,3-Butadiene"], "Monomer used to make synthetic rubber and ABS plastic.", "Rubber; " + PLAS, ""),
    "71-43-2": ("Benzene", [], "Aromatic building block for styrene, cumene, phenol and nylon intermediates.", INT, ""),
    "108-88-3": ("Toluene", ["Methylbenzene"], "Aromatic solvent and building block for TDI and gasoline blending.", INT + "; " + OG, ""),
    "64741-66-8": ("Light alkylate naphtha", ["Alkylate"], "High-octane gasoline blending component.", OG, ""),
    "67-63-0": ("Propan-2-ol", ["Isopropyl alcohol", "IPA", "Isopropanol"], "Solvent used in cleaners, disinfectants, coatings and electronics.", "Cleaning and home care; Electronics; " + COAT, ""),
    "75-56-9": ("2-Methyloxirane", ["Propylene oxide", "PO"], "Intermediate used to make polyols for polyurethane foam and propylene glycol.", INT + "; " + PLAS, ""),
    "110-63-4": ("Butane-1,4-diol", ["1,4-Butanediol", "BDO"], "Diol used to make THF, spandex fibres, PBT plastic and polyurethanes.", INT + "; " + PLAS, ""),
    "100-42-5": ("Ethenylbenzene", ["Styrene", "Styrene monomer", "Vinylbenzene"], "Monomer used to make polystyrene, ABS, SBR rubber and resins.", PLAS + "; Rubber", ""),
    "115-11-7": ("2-Methylprop-1-ene", ["Isobutylene", "Isobutene"], "Building block for butyl rubber, fuel additives and antioxidants.", "Rubber; " + OG + "; " + INT, ""),
    "67-56-1": ("Methanol", ["Methyl alcohol"], "Building block for acetic acid, formaldehyde and fuel ethers.", INT + "; " + OG, ""),
    "637-92-3": ("2-Ethoxy-2-methylpropane", ["Ethyl tert-butyl ether", "ETBE"], "Octane-boosting gasoline blending component.", OG, ""),
    "1634-04-4": ("2-Methoxy-2-methylpropane", ["Methyl tert-butyl ether", "MTBE"], "Octane-boosting gasoline blending component.", OG, ""),
    "57-55-6": ("Propane-1,2-diol", ["Propylene glycol", "PG", "1,2-Propanediol"], "Glycol used in unsaturated polyester resins, antifreeze and personal care.", PLAS + "; Personal care", ""),
    "107-98-2": ("1-Methoxypropan-2-ol", ["Propylene glycol methyl ether", "PGME", "Propylene glycol ether"], "Glycol ether solvent used in coatings and cleaners.", COAT + "; Cleaning and home care", ""),
    "75-65-0": ("2-Methylpropan-2-ol", ["tert-Butyl alcohol", "TBA", "Tertiary butyl alcohol"], "Alcohol used to make MTBE, ETBE and isobutylene.", OG + "; " + INT, ""),
    "75-91-2": ("2-Methylpropane-2-peroxol", ["tert-Butyl hydroperoxide", "TBHP"], "Oxidizer used as a polymerization initiator and in chemical synthesis.", INT + "; " + PLAS, ""),
    "74-86-2": ("Ethyne", ["Acetylene"], "Fuel gas for welding and cutting and a chemical building block.", INT, ""),
    "64-19-7": ("Acetic acid", ["Glacial acetic acid", "Ethanoic acid"], "Acid used to make vinyl acetate, PTA, acetate solvents and esters.", INT, ""),
    "108-05-4": ("Ethenyl acetate", ["Vinyl acetate monomer", "VAM", "Vinyl acetate"], "Monomer used to make polyvinyl acetate and EVA for adhesives, paints and films.", INT + "; " + COAT + "; " + PLAS, ""),
    "9002-88-4": ("Polyethylene", ["PE", "LDPE", "HDPE", "LLDPE", "High density polyethylene", "Low density polyethylene"], "Plastic used for film, bags, bottles, pipe and wire coating.", PLAS, ""),
    "9003-07-0": ("Polypropylene", ["PP"], "Plastic used for packaging, caps, car parts and appliances.", PLAS, "Catalloy"),
}
MADE = {
    "Channelview": ["74-85-1", "115-07-1", "106-99-0", "71-43-2", "108-88-3", "64741-66-8", "67-63-0", "75-56-9",
                    "110-63-4", "100-42-5", "115-11-7", "67-56-1", "637-92-3", "1634-04-4"],
    "Bayport": ["75-56-9", "115-11-7", "57-55-6", "107-98-2", "75-65-0", "637-92-3", "75-91-2"],
    "La Porte": ["67-56-1", "74-85-1", "115-07-1", "74-86-2", "9002-88-4"],
    "Corpus Christi": ["74-85-1", "115-07-1"],
    "Matagorda": ["9002-88-4"],
    "Victoria": ["9002-88-4"],
    "Lake Charles": ["9003-07-0"],
    "La Porte acetyls": ["64-19-7", "108-05-4"],
    "Morris": ["74-85-1", "115-07-1", "9002-88-4"],
    "Clinton": ["74-85-1", "115-07-1", "9002-88-4"],
}
NOTES = {("Bayport", "107-98-2"): "The fact sheet says propylene glycol ethers; EPA CDR names PGME at this plant.",
         ("Matagorda", "9002-88-4"): "High density polyethylene.", ("Victoria", "9002-88-4"): "High density polyethylene.",
         ("La Porte", "9002-88-4"): "Low, high and linear low density polyethylene.",
         ("Lake Charles", "9003-07-0"): "Catalloy polypropylene resins.",
         ("Morris", "9002-88-4"): "Low, high and linear low density polyethylene.",
         ("Clinton", "9002-88-4"): "Low and high density polyethylene."}
R = []
for plant, cass in MADE.items():
    site, city, st, url = SHEETS[plant]
    for cas in cass:
        name, syn, desc, cat, trade = CHEM[cas]
        r = {"cas": cas, "name": name, "synonyms": ([trade] if trade else []) + syn, "co": "LyondellBasell",
             "site": site, "city": city, "region": st, "cc": "US", "act": "Manufacture",
             "plant": f"{site}, {city}, {st}", "trade": trade, "cat": cat, "desc": desc, "soldIn": "", "hs": "",
             "year": "2026", "url": url}
        if (plant, cas) in NOTES:
            r["plantNote"] = NOTES[(plant, cas)]
        R.append(r)
src = {"source": {"id": "company-lyondellbasell", "name": "LyondellBasell plant fact sheets",
       "url": "https://www.lyondellbasell.com/en/", "license": "company-facts",
       "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
       "note": "First batch: products each Texas and Louisiana plant's fact sheet says it makes."}, "records": R}
(ROOT / "data/sources/company-lyondellbasell.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records,", len({r['cas'] for r in R}), "chemicals")
