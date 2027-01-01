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
# Houston and Winnie phenolics were in batch 1. Sasol's June 2026 business overview says it exited
# phenolics and production at both sites stopped in Q4 2025, so they are left out from batch 2 on.
BO = "https://sasol.com/sites/default/files/2026-06/Business%20overview%20document.pdf"
G["lab"] = "Sasol's business overview names LAB at Lake Charles; this CAS is one Sasol reported to EPA CDR 2024 at Lake Charles."
G["par"] = "Sasol's business overview names n-paraffin at Lake Charles; this CAS is one Sasol reported to EPA CDR 2024 at Lake Charles."
G["com"] = "Sasol's business overview names hexene and octene comonomers at Lake Charles; EPA CDR 2024 lists this CAS for Sasol there."
LABD = "Linear alkylbenzene, the raw material for LAS, the main surfactant in laundry and dish detergents."
NPD = "Normal paraffin used to make linear alkylbenzene and as a clean solvent."
for cas, n, syn in [("67774-74-7", "Benzene, C10-13-alkyl derivatives", ["Linear alkylbenzene", "LAB"]),
                    ("129813-58-7", "Benzene, mono-C10-13-alkyl derivatives", ["Linear alkylbenzene", "LAB"]),
                    ("129813-59-8", "Benzene, mono-C12-14-alkyl derivatives", ["Linear alkylbenzene", "Heavy LAB"])]:
    ROWS.append((cas, n, syn, LABD, INT + "; " + CLEAN, LC, BO, "lab"))
for cas, n, syn in [("124-18-5", "Decane", ["n-Decane"]), ("1120-21-4", "Undecane", ["n-Undecane"]), ("112-40-3", "Dodecane", ["n-Dodecane"]),
                    ("629-50-5", "Tridecane", ["n-Tridecane"]), ("629-59-4", "Tetradecane", ["n-Tetradecane"]),
                    ("629-62-9", "Pentadecane", ["n-Pentadecane"]), ("90622-46-1", "Alkanes, C14-16", ["n-Paraffin C14-16"])]:
    ROWS.append((cas, n, syn + ["n-Paraffin"], NPD, INT + "; Cleaning and home care", LC, BO, "par"))
ROWS.append(("592-41-6", "Hex-1-ene", ["1-Hexene", "Hexene"], "Comonomer used to make linear low-density polyethylene.", INT + "; Plastics and polymers", LC, BO, "com"))
ROWS.append(("111-66-0", "Oct-1-ene", ["1-Octene", "Octene"], "Comonomer used in polyethylene and to make plasticizer alcohols.", INT + "; Plastics and polymers", LC, BO, "com"))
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
       "retrieved": "2026-12-31", "note": "First batch: Lake Charles alcohols, alumina and EO/EG; LAB, n-paraffins and comonomers (batch 2); Tucson alumina. Phenolics exited Q4 2025."}, "records": R}
(ROOT / "data/sources/company-sasol.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records,", len({r['cas'] for r in R}), "chemicals")
