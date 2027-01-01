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
      "IT": "Italy", "ES": "Spain", "AT": "Austria", "BR": "Brazil", "CA": "Canada",
      "FI": "Finland", "SE": "Sweden", "MX": "Mexico", "BG": "Bulgaria", "JP": "Japan", "NO": "Norway", "ID": "Indonesia", "HU": "Hungary"}
PL, CO, CI, WT, CN_, AU, PP, RU = ("Plastics and polymers", "Coatings, inks and adhesives", "Chemical intermediates", "Water treatment",
                                   "Construction", "Plastics and polymers", "Pulp and paper", "Rubber")

def rec(co, site, city, cc, url, cas, name, syn, desc, cat, vol="", trade="", note=""):
    r = {"cas": cas, "name": name, "synonyms": syn, "co": co, "site": site, "city": city, "region": "", "cc": cc, "act": "Manufacture",
         "plant": f"{site}, {city}, {CN[cc]}" if city else f"{site}, {CN[cc]}", "trade": trade, "cat": cat, "desc": desc, "soldIn": "", "hs": "", "year": "2026", "url": url}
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
# Batch 2. Evonik Marl (site page names its focus products; C4 page names isotridecanol).
EM = "https://www.evonik.com/en/company/worldwide-locations/europe/germany/marl.html"; EC = "https://c4-chemicals.evonik.com/en/who-we-are/production"; E = "Evonik"
write("company-world-evonik", "Evonik Marl site and C4 production pages (evonik.com)", EM, "Marl DE. PVC on the Marl park is not Evonik's, so it is left out.", [
 rec(E, "Evonik Marl", "Marl", "DE", EC, "27458-92-0", "Isotridecan-1-ol", ["Isotridecanol", "ITDA"], "C13 alcohol for surfactants, lubricants and plasticizers.", CI + "; Cleaning and home care", trade="ELUCARE TD"),
 rec(E, "Evonik Marl", "Marl", "DE", EM, "79-10-7", "Prop-2-enoic acid", ["Acrylic acid"], "Feedstock for superabsorbents and acrylate esters.", CI + "; Personal care"),
 rec(E, "Evonik Marl", "Marl", "DE", EM, "141-32-2", "Butyl prop-2-enoate", ["Butyl acrylate"], "Monomer for paints, adhesives and sealants.", CO),
 rec(E, "Evonik Marl", "Marl", "DE", EM, "9003-04-7", "Sodium polyacrylate", ["Superabsorbent polymer", "SAP"], "Absorbs water in diapers and hygiene products.", "Personal care; " + PL),
])
# Wanhua: company profile page (production bases and milestone capacities).
WU = "https://en.whchem.com/column/79/"; W = "Wanhua Chemical"
write("company-world-wanhua", "Wanhua Chemical profile page (whchem.com)", WU, "China production bases; capacities as the profile states them.", [
 rec(W, "Wanhua Chemical Ningbo", "Ningbo", "CN", WU, "101-68-8", "4,4'-Methylenediphenyl diisocyanate", ["MDI"], "Isocyanate for insulation foam, coatings and adhesives.", PL + "; " + CN_, vol="160,000 t/yr (2005) plus 300,000 t/yr phase II (2010)"),
 rec(W, "Wanhua Chemical Yantai Industrial Park", "Yantai", "CN", WU, "101-68-8", "4,4'-Methylenediphenyl diisocyanate", ["MDI"], "Isocyanate for insulation foam, coatings and adhesives.", PL + "; " + CN_, vol="600,000 t/yr integration project (2014)"),
 rec(W, "Wanhua Chemical Yantai Industrial Park", "Yantai", "CN", WU, "74-85-1", "Ethene", ["Ethylene"], "Cracker feedstock for polyolefins and chemicals.", PL + "; " + CI, vol="1 million t/yr project"),
 rec(W, "Wanhua Chemical Yantai Industrial Park", "Yantai", "CN", WU, "25037-45-0", "Poly(bisphenol A carbonate)", ["Polycarbonate", "PC"], "Clear, tough plastic for electronics, cars and glazing.", PL),
])
# LG Chem: 2025 company introduction lists products by plant.
LU = "https://www.lgchem.com/upload/file/introduce/2025_Introduction_of_LGChem_EN.pdf"; L = "LG Chem"
def lg(site, city, cc, cas, name, syn, desc, cat):
    return rec(L, site, city, cc, LU, cas, name, syn, desc, cat)
write("company-world-lgchem", "LG Chem 2025 company introduction (lgchem.com)", LU, "Korea and China plants; company-wide capacities only, so no volume per plant.", [
 lg("LG Chem Daesan Complex", "Daesan", "KR", "74-85-1", "Ethene", ["Ethylene"], "Made in the naphtha cracker for the site's polymers.", PL + "; " + CI),
 lg("LG Chem Daesan Complex", "Daesan", "KR", "9003-55-8", "Styrene-butadiene rubber", ["SSBR", "Solution SBR"], "Tire tread rubber for grip and fuel economy.", RU),
 lg("LG Chem Daesan Complex", "Daesan", "KR", "9002-86-2", "Poly(vinyl chloride)", ["PVC"], "Plastic for pipes, window frames and cable.", PL + "; " + CN_),
 lg("LG Chem Yeosu Complex", "Yeosu", "KR", "74-85-1", "Ethene", ["Ethylene"], "Made in the naphtha cracker for the site's polymers.", PL + "; " + CI),
 lg("LG Chem Yeosu Complex", "Yeosu", "KR", "9002-86-2", "Poly(vinyl chloride)", ["PVC"], "Plastic for pipes, window frames and cable.", PL + "; " + CN_),
 lg("LG Chem Yeosu Complex", "Yeosu", "KR", "9003-56-9", "Acrylonitrile-butadiene-styrene copolymer", ["ABS"], "Tough plastic for appliances, electronics and car interiors.", PL),
 lg("LG Chem Yeosu Complex", "Yeosu", "KR", "9003-04-7", "Sodium polyacrylate", ["Superabsorbent polymer", "SAP"], "Absorbs water in diapers and hygiene products.", "Personal care; " + PL),
 lg("LG Chem Yeosu Complex", "Yeosu", "KR", "9002-88-4", "Polyethylene", ["PE"], "Packaging film, bottles and pipe.", PL),
 lg("LG Chem Yeosu Complex", "Yeosu", "KR", "79-10-7", "Prop-2-enoic acid", ["Acrylic acid", "AA"], "Feedstock for superabsorbents and acrylates.", CI),
 lg("LG Chem Naju Plant", "Naju", "KR", "104-76-7", "2-Ethylhexan-1-ol", ["Octanol", "2-Ethylhexanol", "2-EH"], "Alcohol used to make plasticizers and acrylates.", CI + "; " + PL),
 lg("LG Chem Naju Plant", "Naju", "KR", "71-36-3", "Butan-1-ol", ["n-Butanol", "Butanol"], "Solvent and feedstock for butyl acrylate and acetate.", CO + "; " + CI),
 lg("LG Chem Tianjin", "Tianjin", "CN", "9002-86-2", "Poly(vinyl chloride)", ["PVC"], "Plastic for pipes, window frames and cable.", PL + "; " + CN_),
 lg("LG Chem Tianjin", "Tianjin", "CN", "75-01-4", "Chloroethene", ["Vinyl chloride", "VCM"], "Monomer made on site for PVC.", PL),
 lg("LG Chem Tianjin", "Tianjin", "CN", "107-06-2", "1,2-Dichloroethane", ["Ethylene dichloride", "EDC"], "Intermediate made on site for vinyl chloride.", CI),
 lg("LG Chem Ningbo", "Ningbo", "CN", "9003-56-9", "Acrylonitrile-butadiene-styrene copolymer", ["ABS"], "Tough plastic for appliances, electronics and car interiors.", PL),
 lg("LG Chem Huizhou", "Huizhou", "CN", "9003-56-9", "Acrylonitrile-butadiene-styrene copolymer", ["ABS"], "Tough plastic for appliances, electronics and car interiors.", PL),
])
# SABIC: 2021 release on Jubail United Petrochemical's third ethylene glycol plant.
SU = "https://www.sabic.com/en/news/31184-sabic-affiliate-united-begins-startup-activities-at-its-new-ethylene-glycol-plant"
write("company-world-sabic", "SABIC news release, Nov 2021 (sabic.com)", SU, "Jubail United Petrochemical (United), a SABIC affiliate.", [
 rec("SABIC", "Jubail United Petrochemical", "Jubail", "SA", SU, "107-21-1", "Ethane-1,2-diol", ["Monoethylene glycol", "MEG", "Ethylene glycol"],
     "Raw material for polyester fiber and PET bottles, and antifreeze.", "Textiles; " + PL, vol="700,000 t/yr (Ethylene Glycol Plant 3, 2021)",
     note="SABIC's release names the affiliate Jubail United Petrochemical; the city is taken from its name."),
])
# Batch 3. Reliance Industries: aromatics and fibre intermediates pages (ril.com).
RA = "https://www.ril.com/businesses/petrochemicals/aromatics"; RF = "https://www.ril.com/businesses/petrochemicals/fibre-intermediates"; R = "Reliance Industries"
PX = "4.6 million t/yr combined (Jamnagar and Patalganga)"; BZ = "1.4 million t/yr combined (Jamnagar, Hazira, Vadodara)"
def rl(site, city, url, cas, name, syn, desc, cat, vol=""):
    return rec(R, site, city, "IN", url, cas, name, syn, desc, cat, vol=vol)
write("company-world-reliance", "Reliance Industries petrochemicals pages (ril.com)", RA, "Western India sites; PX and benzene capacities are combined across sites.", [
 rl("Reliance Jamnagar", "Jamnagar", RF, "107-21-1", "Ethane-1,2-diol", ["Monoethylene glycol", "MEG"], "Raw material for polyester fiber and PET, and antifreeze.", "Textiles; " + PL, vol="1.0 million t/yr (2017 plant)"),
 rl("Reliance Jamnagar", "Jamnagar", RA, "106-42-3", "1,4-Dimethylbenzene", ["Paraxylene", "PX"], "Feedstock for PTA and polyester.", "Textiles; " + PL, vol=PX),
 rl("Reliance Patalganga", "Patalganga", RA, "106-42-3", "1,4-Dimethylbenzene", ["Paraxylene", "PX"], "Feedstock for PTA and polyester.", "Textiles; " + PL, vol=PX),
 rl("Reliance Jamnagar", "Jamnagar", RA, "71-43-2", "Benzene", [], "Feedstock for styrene, cumene and nylon intermediates.", CI, vol=BZ),
 rl("Reliance Hazira", "Hazira", RA, "71-43-2", "Benzene", [], "Feedstock for styrene, cumene and nylon intermediates.", CI, vol=BZ),
 rl("Reliance Vadodara", "Vadodara", RA, "71-43-2", "Benzene", [], "Feedstock for styrene, cumene and nylon intermediates.", CI, vol=BZ),
 rl("Reliance Jamnagar", "Jamnagar", RA, "95-47-6", "1,2-Dimethylbenzene", ["Ortho-xylene", "OX"], "Feedstock for phthalic anhydride, used in plasticizers and resins.", CI, vol="525,000 t/yr"),
])
# Batch 4. Borealis locations page.
BU = "https://www.borealisgroup.com/locations"; B = "Borealis"
PPc, PEc, PVC = "9003-07-0", "9002-88-4", "9002-86-2"
def bo(site, city, cc, cas, name, syn, desc, cat, vol="", trade="", note=""):
    return rec(B, site, city, cc, BU, cas, name, syn, desc, cat, vol=vol, trade=trade, note=note)
write("company-world-borealis", "Borealis locations page (borealisgroup.com)", BU, "European production sites; only Burghausen has a stated capacity.", [
 bo("Borealis Schwechat", "Schwechat", "AT", PPc, "Polypropylene", ["PP"], "Plastic for packaging, car parts and fibers.", PL),
 bo("Borealis Schwechat", "Schwechat", "AT", PEc, "Polyethylene", ["PE"], "Packaging film, pipe and cable plastic.", PL),
 bo("Borealis Porvoo", "Porvoo", "FI", "74-85-1", "Ethene", ["Ethylene"], "Cracker olefin feeding the site's polyethylene plants.", CI + "; " + PL, note="The page says the Porvoo complex makes olefins; ethylene is the olefin its PE plants use."),
 bo("Borealis Porvoo", "Porvoo", "FI", "108-95-2", "Phenol", [], "Raw material for bisphenol A, resins and nylon intermediates.", CI),
 bo("Borealis Porvoo", "Porvoo", "FI", PPc, "Polypropylene", ["PP"], "Plastic for packaging, car parts and fibers.", PL),
 bo("Borealis Porvoo", "Porvoo", "FI", PEc, "Polyethylene", ["PE"], "Packaging film, pipe and cable plastic; one plant uses the Borstar process.", PL, trade="Borstar"),
 bo("Borealis Burghausen", "Burghausen", "DE", PPc, "Polypropylene", ["PP"], "Plastic for packaging, car parts and fibers.", PL, vol="about 560,000 t/yr (two plants)"),
 bo("Borealis Monza", "Monza", "IT", PPc, "Polypropylene", ["PP", "PP compounds"], "Compounded polypropylene for car and appliance parts.", PL, note="The page says Monza makes polypropylene compounds."),
 bo("Borealis Stenungsund", "Stenungsund", "SE", PEc, "Polyethylene", ["PE"], "Polyethylene for wire and cable and special plastics.", PL),
])
# Braskem around-the-world page (industrial units outside the US).
KU = "https://www.braskem.com/around-the-world"; K = "Braskem"
def bk(site, city, cc, cas, name, syn, desc, cat, vol="", trade="", note=""):
    return rec(K, site, city, cc, KU, cas, name, syn, desc, cat, vol=vol, trade=trade, note=note)
PPd = "Plastic for packaging, car parts and fibers."; PEd = "Packaging film, bottles and pipe."
write("company-world-braskem", "Braskem around the world page (braskem.com)", KU, "Brazil, Germany and Mexico units; US plants are already in the table from EPA data.", [
 bk("Braskem Maceió (DCE 1)", "Maceió", "BR", "107-06-2", "1,2-Dichloroethane", ["Ethylene dichloride", "DCE", "EDC"], "Intermediate for vinyl chloride and PVC.", CI),
 bk("Braskem Marechal Deodoro", "Marechal Deodoro", "BR", PVC, "Poly(vinyl chloride)", ["PVC"], "Plastic for pipes, window frames and cable.", PL + "; " + CN_),
 bk("Braskem Camaçari", "Camaçari", "BR", PPc, "Polypropylene", ["PP"], PPd, PL),
 bk("Braskem Camaçari", "Camaçari", "BR", PEc, "Polyethylene", ["PE", "LDPE", "LLDPE", "HDPE"], PEd, PL),
 bk("Braskem Camaçari", "Camaçari", "BR", "24937-78-8", "Ethylene-vinyl acetate copolymer", ["EVA"], "Soft, flexible polymer for shoe soles, film and solar panel sheets.", PL),
 bk("Braskem Camaçari", "Camaçari", "BR", PEc, "Ultra-high molecular weight polyethylene", ["UHMWPE"], "Very tough polyethylene for wear parts and liners.", PL, trade="UTEC"),
 bk("Braskem Camaçari", "Camaçari", "BR", PVC, "Poly(vinyl chloride)", ["PVC"], "Plastic for pipes, window frames and cable.", PL + "; " + CN_),
 bk("Braskem Camaçari", "Camaçari", "BR", "7782-50-5", "Chlorine", [], "Chlor-alkali product used for vinyl chloride and PVC.", CI, note="The page lists chlor-alkali for the Camaçari site."),
 bk("Braskem Camaçari", "Camaçari", "BR", "1310-73-2", "Sodium hydroxide", ["Caustic soda"], "Co-product of chlorine electrolysis.", CI, note="The page lists chlor-alkali for the Camaçari site."),
 bk("Braskem Duque de Caxias", "Duque de Caxias", "BR", PPc, "Polypropylene", ["PP"], PPd, PL),
 bk("Braskem Duque de Caxias", "Duque de Caxias", "BR", PEc, "Polyethylene", ["PE", "HDPE", "LDPE"], PEd, PL),
 bk("Braskem Triunfo", "Triunfo", "BR", PPc, "Polypropylene", ["PP"], PPd, PL),
 bk("Braskem Triunfo", "Triunfo", "BR", PEc, "Polyethylene", ["PE", "LDPE", "LLDPE", "HDPE", "Renewable PE", "Green PE"], PEd + " Includes polyethylene made from sugarcane ethanol.", PL),
 bk("Braskem Cubatão (PE8)", "Cubatão", "BR", PEc, "Polyethylene", ["PE", "LDPE"], PEd, PL),
 bk("Braskem Paulínia (PP3)", "Paulínia", "BR", PPc, "Polypropylene", ["PP"], PPd, PL),
 bk("Braskem Mauá (PP4)", "Mauá", "BR", PPc, "Polypropylene", ["PP"], PPd, PL),
 bk("Braskem Wesseling (PP 11)", "Wesseling", "DE", PPc, "Polypropylene", ["PP"], PPd, PL, vol="225,000 t/yr"),
 bk("Braskem Schkopau", "Schkopau", "DE", PPc, "Polypropylene", ["PP"], PPd, PL, vol="320,000 t/yr"),
 bk("Braskem Idesa Petrochemical Complex", "Nanchital", "MX", "74-85-1", "Ethene", ["Ethylene"], "Made in the site's cracker for its polyethylene plants.", CI + "; " + PL),
 bk("Braskem Idesa Petrochemical Complex", "Nanchital", "MX", PEc, "Polyethylene", ["PE"], PEd + " Three plants on the site.", PL),
])
# Solvay soda ash and bicarbonate (Rosignano page, Dombasle release Jul 2025).
SR = "https://www.solvay.com/en/rosignano"; SD = "https://www.solvay.com/en/press-release/solvay-reduces-scope-3-emissions-soda-ash-and-bicarbonate-production-france"
SA_, BI = ("497-19-8", "Sodium carbonate", ["Soda ash"], "Made from salt and limestone; used mainly to make glass.", CI), ("144-55-8", "Sodium hydrogen carbonate", ["Sodium bicarbonate", "Baking soda"], "Used in flue gas cleaning, food and hemodialysis.", "Food and feed; Pharmaceuticals")
write("company-world-solvay", "Solvay Rosignano page and Dombasle release (solvay.com)", SR, "Soda ash and sodium bicarbonate plants in Italy and France; no capacities stated.", [
 rec("Solvay", "Solvay Rosignano", "Rosignano Solvay", "IT", SR, *SA_),
 rec("Solvay", "Solvay Rosignano", "Rosignano Solvay", "IT", SR, *BI),
 rec("Solvay", "Solvay Dombasle", "Dombasle-sur-Meurthe", "FR", SD, *SA_),
 rec("Solvay", "Solvay Dombasle", "Dombasle-sur-Meurthe", "FR", SD, *BI),
])
# Lotte Chemical network page: Yeosu advanced materials plant products. Daesan left out (spun off to merge with HD Hyundai Chemical in 2026).
LO = "https://www.lottechem.com/en/company/network2.do"; LT = "Lotte Chemical"
write("company-world-lotte", "Lotte Chemical business network page (lottechem.com)", LO, "Yeosu advanced materials plant; Daesan moved to a joint company with HD Hyundai in 2026, so it is not listed here.", [
 rec(LT, "Lotte Chemical Yeosu Plant (Advanced Materials)", "Yeosu", "KR", LO, "9003-56-9", "Acrylonitrile-butadiene-styrene copolymer", ["ABS"], "Tough plastic for appliances, electronics and car interiors.", PL),
 rec(LT, "Lotte Chemical Yeosu Plant (Advanced Materials)", "Yeosu", "KR", LO, "9003-53-6", "Polystyrene", ["PS"], "Plastic for packaging, appliance parts and insulation.", PL),
 rec(LT, "Lotte Chemical Yeosu Plant (Advanced Materials)", "Yeosu", "KR", LO, "25037-45-0", "Poly(bisphenol A carbonate)", ["Polycarbonate", "PC"], "Clear, tough plastic for electronics, cars and glazing.", PL),
])
# Batch 5. Wacker Nünchritz site page.
WN = "https://www.wacker.com/cms/en-us/about-wacker/production-sites/nuenchritz.html"; WK = "Wacker Chemie"
write("company-world-wacker", "Wacker Nünchritz site page (wacker.com)", WN, "Nünchritz DE; Burghausen's page names no products, so it is left out.", [
 rec(WK, "Wacker Nünchritz", "Nünchritz", "DE", WN, "63148-62-9", "Poly(dimethylsiloxane)", ["Silicone", "Silicones", "PDMS"], "Silicone fluids, rubbers and resins for sealants, coatings and personal care; the site makes about 200 silicones.", CO + "; " + CN_ + "; Personal care"),
 rec(WK, "Wacker Nünchritz", "Nünchritz", "DE", WN, "112945-52-5", "Silicon dioxide, fumed", ["Pyrogenic silica", "Fumed silica"], "Thickener and reinforcing filler in sealants, coatings and silicone rubber.", CO),
 rec(WK, "Wacker Nünchritz", "Nünchritz", "DE", WN, "7440-21-3", "Silicon", ["Polysilicon", "Polycrystalline silicon"], "Hyperpure silicon for solar cells.", "Electronics"),
])
# Arkema France: Saint-Auban and Pierre-Bénite site pages.
AS = "https://www.arkema.com/france/en/locations/production-centers/saint-auban/"; AP = "https://www.arkema.com/france/en/locations/production-centers/pierre-benite/"; AK = "Arkema"
write("company-world-arkema", "Arkema France site pages (arkema.com)", AS, "Saint-Auban and Pierre-Bénite, France.", [
 rec(AK, "Arkema Saint-Auban", "Saint-Auban", "FR", AS, "71-55-6", "1,1,1-Trichloroethane", ["Methyl chloroform", "T111"], "The plant's main product; used at Pierre-Bénite to make fluorochemicals and PVDF.", CI),
 rec(AK, "Arkema Pierre-Bénite", "Pierre-Bénite", "FR", AP, "24937-79-9", "Poly(vinylidene fluoride)", ["PVDF"], "Fluoropolymer for batteries, cable, coatings and chemical piping.", PL + "; " + CN_ + "; Electronics", trade="Kynar"),
])
# LANXESS iron oxide pigments, Krefeld-Uerdingen (release Jun 2026).
LX = "https://lanxess.com/en/media/press-releases/2026/06/100-years-as-a-pigment-pioneer-lanxess-celebrates-anniversary-of-iron-oxide-production"
write("company-world-lanxess", "LANXESS press release, Jun 2026 (lanxess.com)", LX, "Krefeld-Uerdingen DE; the 300,000 t/yr figure is group-wide, so it is not given per plant.", [
 rec("Lanxess", "LANXESS Krefeld-Uerdingen", "Krefeld", "DE", LX, "1309-37-1", "Iron(III) oxide", ["Iron oxide pigment", "Red iron oxide"], "Pigment that colors concrete, paving stones, paints and plastics.", CN_ + "; " + CO),
])
# Sumitomo Chemical virtual plant tour page.
SU2 = "https://www.sumitomo-chem.co.jp/english/ir/individual/factory/"; SC = "Sumitomo Chemical"
def sc(site, city, cas, name, syn, desc, cat, trade=""):
    return rec(SC, site, city, "JP", SU2, cas, name, syn, desc, cat, trade=trade)
write("company-world-sumitomo", "Sumitomo Chemical virtual plant tour (sumitomo-chem.co.jp)", SU2, "Japan works; no capacities stated.", [
 sc("Sumitomo Chemical Ehime Works (Niihama)", "Niihama", "59-51-8", "2-Amino-4-(methylsulfanyl)butanoic acid", ["DL-Methionine", "Methionine"], "Amino acid added to poultry and livestock feed.", "Food and feed"),
 sc("Sumitomo Chemical Ehime Works (Niihama)", "Niihama", "107-13-1", "Prop-2-enenitrile", ["Acrylonitrile"], "Monomer for acrylic fiber, ABS and nitrile rubber.", CI + "; " + PL),
 sc("Sumitomo Chemical Ehime Works (Niihama)", "Niihama", "7664-93-9", "Sulfuric acid", [], "Includes high-purity grades for semiconductor making.", CI + "; Electronics"),
 sc("Sumitomo Chemical Ehime Works (Niihama)", "Niihama", "7697-37-2", "Nitric acid", [], "Used for fertilizers, nitration and metal treatment.", CI + "; Agriculture"),
 sc("Sumitomo Chemical Ehime Works (Niihama)", "Niihama", "80-62-6", "Methyl 2-methylprop-2-enoate", ["Methyl methacrylate", "MMA"], "Monomer for acrylic sheet and coatings.", PL + "; " + CO),
 sc("Sumitomo Chemical Ehime Works (Niihama)", "Niihama", "62-53-3", "Aniline", [], "Intermediate for MDI, rubber chemicals and dyes.", CI),
 sc("Sumitomo Chemical Ehime Works (Kikumoto)", "Niihama", "1344-28-1", "Aluminium oxide", ["High-purity alumina", "Alumina"], "Over 99.99% pure alumina for sapphire, battery separators and LEDs.", "Electronics"),
 sc("Sumitomo Chemical Ehime Works (Kikumoto)", "Niihama", "25667-42-9", "Polyethersulfone", ["PES"], "Heat-resistant plastic for membranes, aircraft and electronics parts.", PL + "; Electronics"),
 sc("Sumitomo Chemical Chiba Works (Anesaki)", "Ichihara", "9002-88-4", "Polyethylene", ["PE"], "Packaging film, bottles and pipe.", PL),
 sc("Sumitomo Chemical Chiba Works (Anesaki)", "Ichihara", "75-07-0", "Acetaldehyde", ["Ethanal"], "Intermediate for acetic acid derivatives and pyridines.", CI),
 sc("Sumitomo Chemical Chiba Works (Sodegaura)", "Sodegaura", "108-46-3", "Benzene-1,3-diol", ["Resorcinol"], "Used in tire rubber adhesives and wood resins.", RU + "; " + CO),
 sc("Sumitomo Chemical Chiba Works (Sodegaura)", "Sodegaura", "75-56-9", "2-Methyloxirane", ["Propylene oxide", "PO"], "Raw material for polyols and propylene glycol.", CI),
 sc("Sumitomo Chemical Oita Works", "Oita", "122-14-5", "O,O-Dimethyl O-(3-methyl-4-nitrophenyl) phosphorothioate", ["Fenitrothion"], "Insecticide for crops.", "Agriculture", trade="Sumithion"),
 sc("Sumitomo Chemical Oita Works", "Oita", "103361-09-7", "Flumioxazin", [], "Herbicide for crops.", "Agriculture"),
])
# Mitsui Chemicals phenol (release Apr 2024). Ichihara is left out: it closes by fiscal 2026.
MU = "https://jp.mitsuichemicals.com/en/release/2024/2024_0404/index.htm"; MC = "Mitsui Chemicals"
write("company-world-mitsui", "Mitsui Chemicals news release, Apr 2024 (mitsuichemicals.com)", MU, "Phenol at Takaishi JP and Shanghai CN; Ichihara plant closing by fiscal 2026.", [
 rec(MC, "Mitsui Chemicals Osaka Works", "Takaishi", "JP", MU, "108-95-2", "Phenol", [], "Raw material for bisphenol A, resins and nylon intermediates.", CI),
 rec(MC, "Mitsui Chemicals Shanghai", "Shanghai", "CN", MU, "108-95-2", "Phenol", [], "Raw material for bisphenol A, resins and nylon intermediates.", CI),
])
# Batch 6. Sinopec 2025 annual report: ethylene projects named at Maoming and Qilu (no site capacity).
SP = "https://www.sinopec.com/listco/content_file/en/investor/reports/areport/2026/12/1578471153863753728.pdf"
write("company-world-sinopec", "Sinopec 2025 annual report (sinopec.com)", SP, "Only company-wide ethylene output is stated (15.28 Mt in 2025).", [
 rec("Sinopec", "Sinopec Maoming", "Maoming", "CN", SP, "74-85-1", "Ethene", ["Ethylene"], "Cracker olefin for polyethylene and other chemicals.", CI + "; " + PL, note="The 2025 annual report names an ethylene project at Maoming; no site capacity is given."),
 rec("Sinopec", "Sinopec Qilu", "", "CN", SP, "74-85-1", "Ethene", ["Ethylene"], "Cracker olefin for polyethylene and other chemicals.", CI + "; " + PL, note="The 2025 annual report names a Qilu ethylene project; no site capacity is given."),
])
# Toray production capacity page (as of end of March 2026). Chemicals, resins, films, carbon fiber; textiles left out.
TU = "https://www.toray.com/ir/management/man_010.html"; T = "Toray"
def tr(site, city, cc, cas, name, syn, desc, cat, vol, trade="", note=""):
    return rec(T, site, city, cc, TU, cas, name, syn, desc, cat, vol=vol, trade=trade, note=note)
ABSd = "Tough plastic for appliances, electronics and car interiors."; PETF = "Polyester film for packaging, electronics and labels."; CF = "Strong, light fiber for aircraft, cars, wind blades and sports gear."
EQ = "Toray accounts for this company by the equity method."
write("company-world-toray", "Toray production capacity page (toray.com)", TU, "Capacities as of end of March 2026; US plants come from EPA data.", [
 tr("Toray Chiba Plant", "Chiba", "JP", "9003-56-9", "Acrylonitrile-butadiene-styrene copolymer", ["ABS"], ABSd, PL, "72,000 t/yr", trade="TOYOLAC"),
 tr("Toray Plastics (Malaysia) TPM", "", "MY", "9003-56-9", "Acrylonitrile-butadiene-styrene copolymer", ["ABS"], ABSd, PL, "425,000 t/yr", trade="TOYOLAC"),
 tr("Toray Nagoya Plant", "Nagoya", "JP", "63428-83-1", "Polyamide resin", ["Nylon resin", "Nylon"], "Engineering plastic for car parts and electrical connectors.", PL, "52,000 t/yr", trade="AMILAN"),
 tr("Toray Ehime Plant", "Ehime", "JP", "26062-94-2", "Poly(butylene terephthalate)", ["PBT"], "Engineering plastic for connectors and car electrical parts.", PL + "; Electronics", "23,000 t/yr", trade="TORAYCON"),
 tr("Toray BASF PBT Resin TBPR", "", "MY", "26062-94-2", "Poly(butylene terephthalate)", ["PBT"], "Engineering plastic for connectors and car electrical parts.", PL + "; Electronics", "63,000 t/yr", trade="TORAYCON", note=EQ),
 tr("Toray Tokai Plant", "Tokai", "JP", "25212-74-2", "Poly(phenylene sulfide)", ["PPS"], "Heat- and chemical-resistant plastic for car and electronics parts.", PL + "; Electronics", "19,000 t/yr", trade="TORELINA"),
 tr("Toray Advanced Materials Korea TAK", "", "KR", "25212-74-2", "Poly(phenylene sulfide)", ["PPS"], "Heat- and chemical-resistant plastic for car and electronics parts.", PL + "; Electronics", "13,800 t/yr", trade="TORELINA"),
 tr("Toray PNR", "", "ID", "25038-59-9", "Poly(ethylene terephthalate)", ["PET resin", "PET"], "Resin for bottles, fiber and film.", PL + "; Textiles", "80,000 t/yr", note=EQ),
 tr("Toray Ehime Plant", "Ehime", "JP", "7440-44-0", "Carbon fiber", ["Carbon fibre", "PAN-based carbon fiber"], CF, PL, "8,970 t/yr (regular tow)", trade="TORAYCA"),
 tr("Toray Carbon Fibers Europe CFE", "", "FR", "7440-44-0", "Carbon fiber", ["Carbon fibre"], CF, PL, "5,200 t/yr (regular tow)", trade="TORAYCA"),
 tr("Toray Advanced Materials Korea TAK", "", "KR", "7440-44-0", "Carbon fiber", ["Carbon fibre"], CF, PL, "4,700 t/yr (regular tow)", trade="TORAYCA"),
 tr("Zoltek (Toray group)", "", "HU", "7440-44-0", "Carbon fiber", ["Carbon fibre", "Large tow"], CF, PL, "35,000 t/yr combined with Mexico (large tow)"),
 tr("Zoltek (Toray group)", "", "MX", "7440-44-0", "Carbon fiber", ["Carbon fibre", "Large tow"], CF, PL, "35,000 t/yr combined with Hungary (large tow)"),
 tr("Toray Mishima Plant", "Mishima", "JP", "25038-59-9", "Poly(ethylene terephthalate) film", ["PET film", "Polyester film"], PETF, PL + "; Electronics", "36,500 t/yr", trade="LUMIRROR"),
 tr("Toray Gifu Plant", "Gifu", "JP", "25038-59-9", "Poly(ethylene terephthalate) film", ["PET film", "Polyester film"], PETF, PL + "; Electronics", "55,300 t/yr", trade="LUMIRROR"),
 tr("Toray Films Europe TFE", "", "FR", "25038-59-9", "Poly(ethylene terephthalate) film", ["PET film", "Polyester film"], PETF, PL + "; Electronics", "30,600 t/yr", trade="LUMIRROR"),
 tr("Toray Advanced Materials Korea TAK", "", "KR", "25038-59-9", "Poly(ethylene terephthalate) film", ["PET film", "Polyester film"], PETF, PL + "; Electronics", "150,000 t/yr", trade="LUMIRROR"),
 tr("Penfibre", "", "MY", "25038-59-9", "Poly(ethylene terephthalate) film", ["PET film", "Polyester film"], PETF, PL + "; Electronics", "27,000 t/yr", trade="LUMIRROR"),
 tr("Toray Tsuchiura Plant", "Tsuchiura", "JP", "9003-07-0", "Polypropylene film", ["BOPP film", "PP film"], "Film for capacitors, packaging and labels.", PL + "; Electronics", "12,500 t/yr", trade="TORAYFAN"),
 tr("Toray Films Europe TFE", "", "FR", "9003-07-0", "Polypropylene film", ["BOPP film", "PP film"], "Film for capacitors, packaging and labels.", PL + "; Electronics", "19,400 t/yr", trade="TORAYFAN"),
])
# Nouryon Europe: ISO 9001 certificate appendix (2022) listing each site's manufacturing scope.
NU = "https://www.nouryon.com/globalassets/nouryon/09-markets/2-market-segment-pages/pulp-and-paper/case-stories/nouryon-ab-9001-2022.pdf"; N = "Nouryon"
def nu(site, city, cc, cas, name, syn, desc, cat):
    return rec(N, site, city, cc, NU, cas, name, syn, desc, cat)
CLO = ("7775-09-9", "Sodium chlorate", [], "Used to make chlorine dioxide for bleaching pulp.", PP)
HPO = ("7722-84-1", "Hydrogen peroxide", [], "Bleach for pulp and textiles, and an oxidizer in chemical making.", PP + "; " + CI)
CSI = ("7631-86-9", "Silicon dioxide, colloidal", ["Colloidal silica", "Silica sol"], "Binder and polishing agent for paper, coatings and electronics.", PP + "; " + CO)
CMC = ("9004-32-4", "Sodium carboxymethyl cellulose", ["CMC", "Carboxymethylcellulose"], "Thickener for food, drilling fluids, detergents and personal care.", "Food and feed; Oil and gas")
write("company-world-nouryon-europe", "Nouryon AB ISO 9001 certificate, 2022 (nouryon.com)", NU, "European sites and their stated manufacturing scope; no capacities.", [
 nu("Nouryon Oulu", "Oulu", "FI", *CLO),
 nu("Nouryon Ambès", "Ambès", "FR", *CLO),
 nu("Nouryon Köln (Carbosulf)", "Köln", "DE", "75-15-0", "Carbon disulfide", [], "Raw material for viscose rayon, rubber chemicals and flotation agents.", CI + "; Textiles"),
 nu("Nouryon Köln (Carbosulf)", "Köln", "DE", "16721-80-5", "Sodium hydrosulfide", ["Sodium bisulfide", "NaSH"], "Used in mining flotation, leather processing and pulping.", "Mining and metals; " + PP),
 nu("Nouryon Leverkusen", "Leverkusen", "DE", *CSI),
 nu("Nouryon Wurzen", "Wurzen", "DE", *CSI),
 nu("Nouryon Rjukan", "Rjukan", "NO", *HPO),
 nu("Nouryon Bohus", "Bohus", "SE", *HPO),
 nu("Nouryon Bohus", "Bohus", "SE", "1310-73-2", "Sodium hydroxide", ["Caustic soda"], "Made here as pellets for chemical and cleaning uses.", CI + "; Cleaning and home care"),
 nu("Nouryon Bohus", "Bohus", "SE", "1310-58-3", "Potassium hydroxide", ["Caustic potash"], "Made here as pellets for soaps, fertilizers and batteries.", CI),
 nu("Nouryon Bohus", "Bohus", "SE", *CSI),
 nu("Nouryon Alby", "Alby", "SE", *HPO),
 nu("Nouryon Alby", "Alby", "SE", *CLO),
 nu("Nouryon Alby", "Alby", "SE", "3811-04-9", "Potassium chlorate", [], "Oxidizer for matches and pyrotechnics.", "Other"),
 nu("Nouryon Sundsvall", "Sundsvall", "SE", *CLO),
 nu("Nouryon Stenungsund", "Stenungsund", "SE", "75-21-8", "Oxirane", ["Ethylene oxide", "EO"], "Made on site for ethanolamines, glycols and surfactants.", CI),
 nu("Nouryon Stenungsund", "Stenungsund", "SE", "141-43-5", "2-Aminoethanol", ["Monoethanolamine", "MEA", "Ethanolamine"], "Used in gas treating, surfactants and cement additives.", CI + "; Oil and gas"),
 nu("Nouryon Stenungsund", "Stenungsund", "SE", "107-15-3", "Ethane-1,2-diamine", ["Ethylenediamine", "EDA"], "Building block for chelates, fungicides and epoxy hardeners.", CI + "; Agriculture"),
 nu("Nouryon Stenungsund", "Stenungsund", "SE", "107-21-1", "Ethane-1,2-diol", ["Ethylene glycol", "MEG"], "Antifreeze and polyester raw material.", CI),
 nu("Nouryon Arnhem", "Arnhem", "NL", *CMC),
 nu("Nouryon Äänekoski", "Äänekoski", "FI", *CMC),
 nu("Nouryon Delfzijl (Farmsum)", "Delfzijl", "NL", "79-11-8", "Chloroacetic acid", ["Monochloroacetic acid", "MCA"], "Raw material for CMC, herbicides and surfactants.", CI + "; Agriculture"),
 nu("Nouryon Rotterdam (Rozenburg-Europoort)", "Rotterdam", "NL", "115-10-6", "Methoxymethane", ["Dimethyl ether", "DME"], "Aerosol propellant and fuel.", "Personal care; Other"),
])
# Batch 7. Asahi Kasei Mizushima (May 2026 reconfiguration release): still running, set to stop or shrink by fiscal 2030.
AU2 = "https://www.asahi-kasei.com/content/dam/asahi-kasei/us/en/ir/library/initiative/pdf/260512.pdf"; AK2 = "Asahi Kasei"
STOP = "Asahi Kasei plans to stop this production by fiscal 2030 (May 2026 release)."
write("company-world-asahikasei", "Asahi Kasei Mizushima reconfiguration release, May 2026 (asahi-kasei.com)", AU2, "Mizushima Works, Kurashiki, Japan.", [
 rec(AK2, "Asahi Kasei Mizushima Works", "Kurashiki", "JP", AU2, "100-42-5", "Ethenylbenzene", ["Styrene", "Styrene monomer", "SM"], "Monomer for polystyrene, ABS and SBR.", CI + "; " + PL, vol="370,000 t/yr", note=STOP),
 rec(AK2, "Asahi Kasei Mizushima Works", "Kurashiki", "JP", AU2, "9002-88-4", "Polyethylene", ["PE", "LDPE", "HDPE"], "Packaging film, bottles and pipe.", PL, vol="120,000 t/yr LDPE plus 120,000 t/yr HDPE", note=STOP),
 rec(AK2, "Asahi Kasei Mizushima Works", "Kurashiki", "JP", AU2, "107-13-1", "Prop-2-enenitrile", ["Acrylonitrile", "AN"], "Monomer for acrylic fiber, ABS and nitrile rubber.", CI + "; " + PL, note="Asahi Kasei plans to shrink this line by fiscal 2030 (May 2026 release)."),
])
# Shin-Etsu plants page.
SE_ = "https://www.shinetsu.co.jp/en/company/network/plant/"; SH = "Shin-Etsu Chemical"
SIL = ("63148-62-9", "Poly(dimethylsiloxane)", ["Silicone", "Silicones", "PDMS"], "Silicone fluids, rubbers and resins for sealants, electronics and personal care.", CO + "; Electronics; Personal care")
SSI = ("7440-21-3", "Silicon", ["Semiconductor silicon", "Silicon wafers"], "Single-crystal silicon for chips, made by Shin-Etsu Handotai.", "Electronics")
QTZ = ("60676-86-0", "Silicon dioxide, vitreous", ["Synthetic quartz", "Fused silica"], "High-purity quartz for photomasks, optical fiber and lenses.", "Electronics")
def sh(site, city, t): return rec(SH, site, city, "JP", SE_, *t)
write("company-world-shinetsu", "Shin-Etsu Chemical plants page (shinetsu.co.jp)", SE_, "Japan plants; no capacities stated.", [
 sh("Shin-Etsu Naoetsu Plant", "Joetsu", SIL), sh("Shin-Etsu Naoetsu Plant", "Joetsu", QTZ),
 sh("Shin-Etsu Naoetsu Plant", "Joetsu", ("1310-73-2", "Sodium hydroxide", ["Caustic soda"], "Chlor-alkali product for chemical making and water treatment.", CI)),
 sh("Shin-Etsu Takefu Plant", "Echizen", SIL), sh("Shin-Etsu Takefu Plant", "Echizen", SSI),
 sh("Shin-Etsu Gunma Complex Isobe Plant", "Annaka", SIL), sh("Shin-Etsu Gunma Complex Isobe Plant", "Annaka", SSI),
 sh("Shin-Etsu Gunma Complex Isobe Plant", "Annaka", ("10043-11-5", "Boron nitride", ["PBN", "Pyrolytic boron nitride"], "Heat-resistant ceramic for crucibles and semiconductor equipment.", "Electronics")),
 sh("Shin-Etsu Gunma Complex Matsuida Plant", "Annaka", SIL),
 sh("Shin-Etsu Kashima Plant", "Kamisu", ("9002-86-2", "Poly(vinyl chloride)", ["PVC"], "Plastic for pipes, window frames and cable.", PL + "; " + CN_)),
 sh("Shin-Etsu Kashima Plant", "Kamisu", QTZ),
])
# Celanese Frankfurt IPH polyacetal (Oct 2018 release: +20 kt debottleneck).
CU = "https://www.celanese.com/-/media/Corporate/Files/News%20Releases/2018/POM-Expansion-Frankfurt---News-Release---FINAL-BW---10-18-2018.pdf"
write("company-world-celanese", "Celanese news release, Oct 2018 (celanese.com)", CU, "Frankfurt Industriepark Höchst, Germany.", [
 rec("Celanese", "Celanese Frankfurt (Industriepark Höchst)", "Frankfurt am Main", "DE", CU, "9002-81-7", "Polyoxymethylene", ["Polyacetal", "POM", "Acetal"], "Stiff, low-friction plastic for gears, clips and fuel system parts.", PL, note="The 2018 release planned a 20,000 t/yr expansion and gives no total capacity."),
])
# Yara: Sluiskil release (Sep 2026) and Porsgrunn release (Oct 2014).
YS = "https://www.yara.com/corporate-releases/europes-largest-carbon-capture-facility-officially-inaugurated-at-yara-sluiskil-in-the-netherlands/"
YP = "https://www.yara.com/news-and-media/news/archive/2014/boosting-fertilizer-capacity-in-porsgrunn/"; Y = "Yara"
AMM = ("7664-41-7", "Ammonia", [], "Base for nitrogen fertilizers and many chemicals.", "Agriculture; " + CI)
write("company-world-yara", "Yara releases on Sluiskil (2026) and Porsgrunn (2014) (yara.com)", YS, "Netherlands and Norway plants.", [
 rec(Y, "Yara Sluiskil", "Sluiskil", "NL", YS, *AMM),
 rec(Y, "Yara Porsgrunn", "Porsgrunn", "NO", YP, *AMM),
 rec(Y, "Yara Porsgrunn", "Porsgrunn", "NO", YP, "7697-37-2", "Nitric acid", [], "Made on site for nitrate fertilizers.", "Agriculture; " + CI),
 rec(Y, "Yara Porsgrunn", "Porsgrunn", "NO", YP, "10124-37-5", "Calcium nitrate", [], "Fertilizer for fruit and vegetables, and a concrete additive.", "Agriculture; " + CN_, note="The 2014 release added 200,000 t/yr of calcium nitrate capacity; total not stated."),
])
