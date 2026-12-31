#!/usr/bin/env python3
"""Sasol, first batch (Dec 31 2026), from Sasol's own US pages and Lake Charles releases.

Sasol's US sites page ties phenolics to Houston and Winnie TX and alumina to Tucson AZ; its Lake
Charles Chemicals Project releases (2020) name the Ziegler alcohol unit (which also makes alumina),
the Guerbet alcohol unit and the ethylene oxide / ethylene glycol facility at Lake Charles (the
site is in Westlake, LA). One record per chemical per plant (licence key company-facts). Where
Sasol names a group (Ziegler alcohols, Guerbet alcohols, phenolics, alumina), the CAS numbers are
the ones Sasol reported to EPA CDR 2024 at the same plant, and plantNote says so. Left out:
ethoxylates (no CAS at the site in CDR) and the cracker and polyethylene units, which went into
the Louisiana Integrated Polyethylene joint venture with LyondellBasell in 2020.
Writes data/sources/company-sasol.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
US = "https://chemicals.sasol.com/whoweare/regionalsitesandlocations/unitedstateslocalizedpage"
ZG = "https://www.sasol.com/sasol-announces-beneficial-operations-fifth-and-sixth-lake-charles-chemicals-project-facilities"
ETO = "https://www.sasol.com/sasol-announces-beneficial-operations-lccp-ethoxylates-unit"
LC = ("Sasol Lake Charles Chemical Complex", "Westlake", "LA")
INT, CLEAN, PC = "Chemical intermediates", "Cleaning and home care", "Personal care"
ZA = "Straight-chain fatty alcohol used to make surfactants for detergents and personal care."
GA = "Branched Guerbet alcohol used in cosmetics, lubricants and specialty surfactants."
PH = "Cresylic chemical used to make resins, antioxidants, disinfectants and agrochemicals."
G = {"zie": "Sasol's release names the Ziegler alcohol unit; this CAS is one Sasol reported to EPA CDR 2024 at Lake Charles.",
     "gue": "Sasol's release names the Guerbet alcohol unit; this CAS is one Sasol reported to EPA CDR 2024 at Lake Charles.",
     "alu": "Sasol's page or release names alumina; this CAS is one Sasol reported to EPA CDR 2024 at this plant.",
     "phe": "Sasol's page names phenolics at this site; this CAS is one Sasol reported to EPA CDR 2024 here."}
ROWS = [  # (cas, name, synonyms, desc, cat, plant, url, group)
    ("111-27-3", "Hexan-1-ol", ["1-Hexanol", "Hexyl alcohol"], "Alcohol used in plasticizers, fragrances and as a solvent.", INT, LC, ZG, "zie"),
    ("111-87-5", "Octan-1-ol", ["1-Octanol", "Octyl alcohol"], "Alcohol used in plasticizers, fragrances and surfactants.", INT + "; " + PC, LC, ZG, "zie"),
    ("112-30-1", "Decan-1-ol", ["1-Decanol", "Decyl alcohol"], ZA, INT + "; " + CLEAN, LC, ZG, "zie"),
    ("112-53-8", "Dodecan-1-ol", ["1-Dodecanol", "Lauryl alcohol"], ZA, INT + "; " + CLEAN + "; " + PC, LC, ZG, "zie"),
    ("112-72-1", "Tetradecan-1-ol", ["1-Tetradecanol", "Myristyl alcohol"], ZA, INT + "; " + CLEAN + "; " + PC, LC, ZG, "zie"),
    ("36653-82-4", "Hexadecan-1-ol", ["1-Hexadecanol", "Cetyl alcohol"], "Fatty alcohol used in creams, lotions and surfactants.", PC + "; " + INT, LC, ZG, "zie"),
    ("112-92-5", "Octadecan-1-ol", ["1-Octadecanol", "Stearyl alcohol"], "Fatty alcohol used in creams, lotions and surfactants.", PC + "; " + INT, LC, ZG, "zie"),
    ("629-96-9", "Icosan-1-ol", ["1-Eicosanol", "Arachidyl alcohol"], "Long-chain alcohol used in cosmetics and lubricant additives.", PC + "; Oil and gas", LC, ZG, "zie"),
    ("1344-28-1", "Aluminium oxide", ["Alumina", "Ziegler alumina"], "High-purity alumina used in catalysts, ceramics, films and abrasives.", "Chemical intermediates; Electronics", LC, ZG, "alu"),
    ("1318-23-6", "Aluminium oxide hydroxide", ["Boehmite"], "High-purity boehmite alumina used for catalyst supports and coatings.", INT, LC, ZG, "alu"),
    ("3913-02-8", "2-Butyloctan-1-ol", ["2-Butyl-1-octanol", "Guerbet C12 alcohol"], GA, PC + "; Oil and gas", LC, ZG, "gue"),
    ("2425-77-6", "2-Hexyldecan-1-ol", ["2-Hexyl-1-decanol", "Guerbet C16 alcohol"], GA, PC + "; Oil and gas", LC, ZG, "gue"),
    ("5333-42-6", "2-Octyldodecan-1-ol", ["2-Octyl-1-dodecanol", "Octyldodecanol"], GA, PC + "; Oil and gas", LC, ZG, "gue"),
    ("75-21-8", "Oxirane", ["Ethylene oxide", "EO"], "Intermediate used to make glycols and ethoxylate surfactants.", INT, LC, ETO, ""),
    ("107-21-1", "Ethane-1,2-diol", ["Ethylene glycol", "MEG"], "Glycol used in antifreeze and to make polyester fibre and PET.", INT + "; Textiles; Plastics and polymers", LC, ETO, ""),
    ("1344-28-1", "Aluminium oxide", ["Alumina"], "High-purity alumina used in catalysts, ceramics and abrasives.", "Chemical intermediates; Electronics", ("Sasol Tucson Advanced Materials", "Tucson", "AZ"), US, "alu"),
]
PHEN = {"108-95-2": ("Phenol", ["Carbolic acid"]), "95-48-7": ("2-Methylphenol", ["o-Cresol", "ortho-Cresol"]),
        "108-39-4": ("3-Methylphenol", ["m-Cresol", "meta-Cresol"]), "106-44-5": ("4-Methylphenol", ["p-Cresol", "para-Cresol"]),
        "105-67-9": ("2,4-Dimethylphenol", ["2,4-Xylenol"]), "576-26-1": ("2,6-Dimethylphenol", ["2,6-Xylenol"]),
        "108-68-9": ("3,5-Dimethylphenol", ["3,5-Xylenol"])}
for cas in ["108-95-2", "95-48-7", "108-39-4", "106-44-5", "105-67-9", "576-26-1", "108-68-9"]:
    ROWS.append((cas, *PHEN[cas], PH, INT + "; Plastics and polymers; Agriculture", ("Sasol Houston Phenolics", "Houston", "TX"), US, "phe"))
for cas in ["108-39-4", "106-44-5"]:
    ROWS.append((cas, *PHEN[cas], PH, INT + "; Plastics and polymers; Agriculture", ("Sasol Winnie Phenolics", "Winnie", "TX"), US, "phe"))
R = []
for cas, name, syn, desc, cat, (site, city, st), url, g in ROWS:
    r = {"cas": cas, "name": name, "synonyms": syn, "co": "Sasol", "site": site, "city": city, "region": st, "cc": "US",
         "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
         "year": "2026", "url": url}
    if g:
        r["plantNote"] = G[g]
    R.append(r)
src = {"source": {"id": "company-sasol", "name": "Sasol website (US sites page, Lake Charles releases)", "url": US,
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "First batch: Lake Charles alcohols, alumina and EO/EG; Houston and Winnie phenolics; Tucson alumina."}, "records": R}
(ROOT / "data/sources/company-sasol.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records,", len({r['cas'] for r in R}), "chemicals")
