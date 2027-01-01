#!/usr/bin/env python3
"""Big makers worldwide (Jan 2027, Doug: "Big makers worldwide"): non-US plants of large producers,
from each company's own site pages. Facts only, in our own words, a link on every record.
Batch 1: Covestro Germany, Dow Germany/Netherlands/Portugal, INEOS Köln.
Writes data/sources/company-world-<co>.json per company.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
LIC = "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md"
CN = {"DE": "Germany", "NL": "Netherlands", "PT": "Portugal", "BE": "Belgium", "FR": "France", "CN": "China", "JP": "Japan",
      "KR": "South Korea", "TW": "Taiwan", "SA": "Saudi Arabia", "IN": "India", "SG": "Singapore", "MY": "Malaysia", "GB": "United Kingdom",
      "IT": "Italy", "ES": "Spain", "AT": "Austria", "BR": "Brazil", "CA": "Canada"}
PL, CO, CI, WT, CN_, AU, PP, RU = ("Plastics and polymers", "Coatings, inks and adhesives", "Chemical intermediates", "Water treatment",
                                   "Construction", "Plastics and polymers", "Pulp and paper", "Rubber")

def rec(co, site, city, cc, url, cas, name, syn, desc, cat, vol="", trade="", note=""):
    r = {"cas": cas, "name": name, "synonyms": syn, "co": co, "site": site, "city": city, "region": "", "cc": cc, "act": "Manufacture",
         "plant": f"{site}, {city}, {CN[cc]}", "trade": trade, "cat": cat, "desc": desc, "soldIn": "", "hs": "", "year": "2026", "url": url}
    if vol: r["vol"] = vol
    if note: r["plantNote"] = note
    return r

def write(sid, name, url, note, recs):
    src = {"source": {"id": sid, "name": name, "url": url, "license": "company-facts", "licenseUrl": LIC, "retrieved": "2027-01-01", "note": note}, "records": recs}
    (ROOT / f"data/sources/{sid}.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(sid, len(recs))

# Covestro Germany: production page names the product at each German site.
U = "https://www.covestro.com/en/company/covestro-worldwide/deutschland/covestro-in-deutschland/produktion"
C = "Covestro"
write("company-world-covestro", "Covestro Germany production page (covestro.com)", U, "German sites; only Dormagen TDI has a stated capacity.", [
 rec(C, "Covestro Leverkusen", "Leverkusen", "DE", U, "822-06-0", "Hexamethylene diisocyanate", ["HDI"], "Isocyanate for light-stable car and industrial coatings.", CO),
 rec(C, "Covestro Dormagen", "Dormagen", "DE", U, "26471-62-5", "Toluene diisocyanate", ["TDI"], "Isocyanate used mainly for flexible foam in mattresses and car seats.", PL, vol="300,000 t/yr"),
 rec(C, "Covestro Dormagen", "Dormagen", "DE", U, "25376-45-8", "Methylbenzenediamine", ["Toluenediamine", "TDA"], "Intermediate made on site to produce TDI.", CI),
 rec(C, "Covestro Dormagen", "Dormagen", "DE", U, "7697-37-2", "Nitric acid", [], "Made on site for the nitration step of TDI production.", CI),
 rec(C, "Covestro Krefeld-Uerdingen", "Krefeld", "DE", U, "101-77-9", "4,4'-Methylenedianiline", ["MDA", "Methylenedianiline"], "Intermediate used to make MDI.", CI),
 rec(C, "Covestro Krefeld-Uerdingen", "Krefeld", "DE", U, "25037-45-0", "Poly(bisphenol A carbonate)", ["Polycarbonate", "PC"], "Clear, tough plastic for car lights, electronics housings and glazing.", PL, trade="Makrolon"),
 rec(C, "Covestro Krefeld-Uerdingen", "Krefeld", "DE", U, "7782-50-5", "Chlorine", [], "Made by chlor-alkali electrolysis for phosgene and polycarbonate.", CI),
 rec(C, "Covestro Krefeld-Uerdingen", "Krefeld", "DE", U, "1310-73-2", "Sodium hydroxide", ["Caustic soda"], "Co-product of chlorine electrolysis.", CI),
 rec(C, "Covestro Brunsbüttel", "Brunsbüttel", "DE", U, "101-68-8", "4,4'-Methylenediphenyl diisocyanate", ["MDI"], "Isocyanate for rigid foam insulation, adhesives and elastomers.", PL + "; " + CN_),
])
# Dow: Stade page (Germany) and Netherlands locations page (Delfzijl refines crude MDI from Stade and Estarreja).
S = "https://de.dow.com/de-de/standorte/stade.html"; N = "https://nl.dow.com/en-us/locations.html"; D = "Dow"
write("company-world-dow", "Dow Stade and Netherlands location pages (dow.com)", S, "Stade DE, Delfzijl NL, Estarreja PT.", [
 rec(D, "Dow Stade", "Stade", "DE", S, "7782-50-5", "Chlorine", [], "Made by electrolysis as a building block for propylene oxide and MDI.", CI),
 rec(D, "Dow Stade", "Stade", "DE", S, "1310-73-2", "Sodium hydroxide", ["Caustic soda"], "Co-product of chlorine electrolysis.", CI),
 rec(D, "Dow Stade", "Stade", "DE", S, "1333-74-0", "Hydrogen", [], "Co-product of chlorine electrolysis.", CI),
 rec(D, "Dow Stade", "Stade", "DE", S, "75-56-9", "Methyloxirane", ["Propylene oxide", "PO"], "Raw material for polyurethane polyols and propylene glycol.", CI + "; " + PL),
 rec(D, "Dow Stade", "Stade", "DE", S, "57-55-6", "Propane-1,2-diol", ["Propylene glycol", "MPG"], "Used in de-icing fluids, resins, food and personal care.", CI + "; Food and feed"),
 rec(D, "Dow Stade", "Stade", "DE", S, "101-68-8", "4,4'-Methylenediphenyl diisocyanate", ["MDI", "Crude MDI"], "Isocyanate for foams; crude MDI goes to Delfzijl for distillation.", PL),
 rec(D, "Dow Delfzijl", "Delfzijl", "NL", N, "101-68-8", "4,4'-Methylenediphenyl diisocyanate", ["MDI", "Pure MDI", "MDI prepolymer"], "Distills crude MDI into pure MDI, prepolymers and liquefied MDI.", PL),
 rec(D, "Dow Estarreja", "Estarreja", "PT", N, "101-68-8", "4,4'-Methylenediphenyl diisocyanate", ["MDI", "Crude MDI"], "Crude MDI made here is distilled at Delfzijl.", PL),
])
K = "https://www.ineos.com/sites/koeln/"; KN = "https://www.ineos.com/businesses/ineos-nitriles/sites/"; I = "INEOS"
write("company-world-ineos", "INEOS Köln site and INEOS Nitriles sites pages (ineos.com)", K, "Köln DE: two naphtha crackers, polyethylene, nitriles.", [
 rec(I, "INEOS Köln", "Köln", "DE", K, "74-85-1", "Ethene", ["Ethylene"], "Made from naphtha in two crackers; feeds polyethylene and other chemicals.", PL + "; " + CI),
 rec(I, "INEOS Köln", "Köln", "DE", K, "9002-88-4", "Polyethylene", ["LDPE", "mLLDPE", "Low density polyethylene"], "Film and packaging plastic.", PL),
 rec(I, "INEOS Köln", "Köln", "DE", KN, "107-13-1", "Prop-2-enenitrile", ["Acrylonitrile", "ACN"], "Monomer for acrylic fiber, ABS plastic and nitrile rubber.", PL + "; Textiles; " + RU, vol="320,000 t/yr (nitrile products)"),
])
# BASF Ludwigshafen: production Verbund page (steam crackers, acrylic acid works) and acetylene plant page.
V = "https://www.basf.com/global/en/who-we-are/organization/locations/europe/german-sites/ludwigshafen/the-site/production/the-production-verbund"
A = V + "/new_acetylene_facility"; B = "BASF"
write("company-world-basf", "BASF Ludwigshafen production Verbund pages (basf.com)", V, "Ludwigshafen DE Verbund site.", [
 rec(B, "BASF Ludwigshafen Verbund Site", "Ludwigshafen", "DE", V, "74-85-1", "Ethene", ["Ethylene"], "Made in two steam crackers as a feedstock for the Verbund.", PL + "; " + CI),
 rec(B, "BASF Ludwigshafen Verbund Site", "Ludwigshafen", "DE", V, "115-07-1", "Propene", ["Propylene"], "Made in the steam crackers as a feedstock for the Verbund.", PL + "; " + CI),
 rec(B, "BASF Ludwigshafen Verbund Site", "Ludwigshafen", "DE", V, "79-10-7", "Prop-2-enoic acid", ["Acrylic acid"], "Made in the site's acrylic acid works for superabsorbents, coatings and adhesives.", CO + "; Personal care"),
 rec(B, "BASF Ludwigshafen Verbund Site", "Ludwigshafen", "DE", A, "74-86-2", "Ethyne", ["Acetylene"], "Made from natural gas and oxygen; feeds about 20 plants on site, mostly butanediol.", CI, vol="90,000 t/yr"),
 rec(B, "BASF Ludwigshafen Verbund Site", "Ludwigshafen", "DE", A, "110-63-4", "Butane-1,4-diol", ["1,4-Butanediol", "BDO"], "Made from acetylene; used for THF, PolyTHF spandex and PBT plastic.", CI + "; " + PL + "; Textiles",
     note="BASF's acetylene page says most of the site's acetylene goes to butanediol."),
])
