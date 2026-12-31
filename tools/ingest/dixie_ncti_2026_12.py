#!/usr/bin/env python3
"""Dixie Chemical and Nippon Chemical Texas (Dec 31 2026), ranks 47 and 48 on the Texas list, from
each company's own pages. Dixie's contact page says its one 50-acre plant is in the Bayport
Industrial Complex (Pasadena TX); its thermoset and paper-sizing pages list each product with CAS.
Nippon Chemical Texas (JX NCTI, an ENEOS company) names ENB and its specialty aromatic solvents at
Pasadena; the solvent CAS are ones it reported to EPA CDR 2024 there (plantNote says so).
Facts only, our own words. Writes company-dixie.json and company-ncti.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
LIC = "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md"
T, P = "https://dixiechemical.com/products/thermoset-materials/", "https://dixiechemical.com/products/paper-sizing/"
CO, PL, PP = "Coatings, inks and adhesives", "Plastics and polymers", "Pulp and paper"
CUR = "Anhydride used to cure epoxy resins for composites, electrical potting and coatings."

def rec(co, site, cas, name, syn, trade, desc, cat, url, note=""):
    r = {"cas": cas, "name": name, "synonyms": syn, "co": co, "site": site, "city": "Pasadena", "region": "TX", "cc": "US",
         "act": "Manufacture", "plant": f"{site}, Pasadena, TX", "trade": trade, "cat": cat, "desc": desc, "soldIn": "", "hs": "",
         "year": "2026", "url": url}
    if note:
        r["plantNote"] = note
    return r

def write(sid, name, url, note, recs):
    src = {"source": {"id": sid, "name": name, "url": url, "license": "company-facts", "licenseUrl": LIC, "retrieved": "2026-12-31", "note": note}, "records": recs}
    (ROOT / f"data/sources/{sid}.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(sid, len(recs))

D, DS = "Dixie Chemical", "Dixie Chemical Bayport Plant"
write("company-dixie", "Dixie Chemical product pages (dixiechemical.com)", T, "One plant, Bayport Industrial Complex, Pasadena TX.", [
    rec(D, DS, "25134-21-8", "Methyl-5-norbornene-2,3-dicarboxylic anhydride", ["Nadic methyl anhydride", "NMA", "Methyl nadic anhydride"], "NMA", CUR, CO + "; " + PL, T),
    rec(D, DS, "85-43-8", "Tetrahydrophthalic anhydride", ["THPA", "cis-1,2,3,6-Tetrahydrophthalic anhydride"], "THPA", CUR, CO + "; " + PL, T),
    rec(D, DS, "85-42-7", "Hexahydrophthalic anhydride", ["HHPA", "Cyclohexane-1,2-dicarboxylic anhydride"], "HHPA", CUR, CO + "; " + PL + "; Electronics", T),
    rec(D, DS, "34090-76-1", "Methyltetrahydrophthalic anhydride", ["MTHPA", "4-Methyltetrahydrophthalic anhydride"], "MTHPA", CUR, CO + "; " + PL + "; Electronics", T),
    rec(D, DS, "25550-51-0", "Methylhexahydrophthalic anhydride", ["MHHPA"], "MHHPA", "Anhydride used to cure clear epoxy for LED encapsulation, electrical parts and coatings.", CO + "; Electronics", T),
    rec(D, DS, "26544-38-7", "Dodecenylsuccinic anhydride", ["DDSA", "Tetrapropenyl succinic anhydride"], "DDSA", "Flexible epoxy curing agent also used in lubricant and fuel additives.", CO + "; Oil and gas", T),
    rec(D, DS, "32072-96-1", "Hexadecenylsuccinic anhydride", ["ASA 100", "Alkenyl succinic anhydride"], "ASA 100", "Sizing agent that makes paper and board resist water.", PP, P),
    rec(D, DS, "28777-98-2", "Octadecenylsuccinic anhydride", ["ODSA", "Alkenyl succinic anhydride"], "ODSA", "Sizing agent for paper and board, also used in starch modification.", PP + "; Food and feed", P),
])
N, NS, NU = "Nippon Chemical Texas", "Nippon Chemical Texas Pasadena Plant", "https://nctius.com/"
SN = "Nippon Chemical Texas names specialty aromatic solvents (capacitor fluid, heat transfer fluid) at Pasadena; this CAS is one it reported to EPA CDR 2024 there."
write("company-ncti", "Nippon Chemical Texas website (nctius.com)", NU, "JX NCTI, owned by ENEOS; Pasadena TX.", [
    rec(N, NS, "16219-75-3", "5-Ethylidenebicyclo[2.2.1]hept-2-ene", ["Ethylidene norbornene", "ENB"], "", "Comonomer used to make EPDM rubber for car seals, roofing and hoses.", "Rubber", NU),
    rec(N, NS, "3048-64-4", "5-Vinylbicyclo[2.2.1]hept-2-ene", ["Vinyl norbornene", "VNB"], "", "Intermediate used to make ENB and specialty EPDM.", "Rubber; Chemical intermediates", NU),
    rec(N, NS, "69009-90-1", "Bis(propan-2-yl)biphenyl", ["Diisopropylbiphenyl", "DIPB"], "", "Aromatic fluid used in high-voltage capacitors, heat transfer and carbonless copy paper.", "Electronics; Pulp and paper", NU, SN),
    rec(N, NS, "612-00-0", "1,1-Diphenylethane", ["1,1-Diphenylethane", "Phenylethylbenzene"], "SAS-60E", "Aromatic fluid used to impregnate high-voltage capacitors and as a heat transfer fluid.", "Electronics", NU, SN),
    rec(N, NS, "27776-01-8", "Benzyltoluene", ["Methyl(phenylmethyl)benzene"], "", "Aromatic heat transfer and capacitor fluid.", "Electronics; Chemical intermediates", NU, SN),
])
