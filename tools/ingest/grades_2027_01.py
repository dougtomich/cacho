#!/usr/bin/env python3
"""Grades and products (Jan 2027, Doug: "keep building out the grades and the products").
More product lines, trade names and grades per maker, with the plant where the company's own page
states it. Facts only, in our own words, a link on every record. Writes data/sources/company-grades-<co>.json.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
LIC = "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md"
CN = {"DE": "Germany", "NL": "Netherlands", "PT": "Portugal", "BE": "Belgium", "FR": "France", "CN": "China", "JP": "Japan",
      "KR": "South Korea", "TW": "Taiwan", "SA": "Saudi Arabia", "IN": "India", "SG": "Singapore", "MY": "Malaysia", "GB": "United Kingdom",
      "IT": "Italy", "ES": "Spain", "AT": "Austria", "BR": "Brazil", "CA": "Canada", "FI": "Finland", "SE": "Sweden", "MX": "Mexico",
      "BG": "Bulgaria", "NO": "Norway", "ID": "Indonesia", "HU": "Hungary", "CZ": "Czech Republic", "TH": "Thailand",
      "CH": "Switzerland", "ZA": "South Africa", "PL": "Poland", "AR": "Argentina", "AE": "United Arab Emirates", "QA": "Qatar"}
PL, CO, CI, WT, CNS, PP, RU, EL, PH, PC, FF, CL, AG, TX, OG, MM = (
    "Plastics and polymers", "Coatings, inks and adhesives", "Chemical intermediates", "Water treatment", "Construction",
    "Pulp and paper", "Rubber", "Electronics", "Pharmaceuticals", "Personal care", "Food and feed", "Cleaning and home care",
    "Agriculture", "Textiles", "Oil and gas", "Mining and metals")

def rec(co, site, city, cc, url, cas, name, syn, desc, cat, trade="", st="", vol="", note=""):
    if cc == "US":
        plant = f"{site}, {city}, {st}"
    elif site:
        plant = f"{site}, {city}, {CN[cc]}" if city else f"{site}, {CN[cc]}"
    else:
        plant = "Plant not stated"
    r = {"cas": cas, "name": name, "synonyms": syn, "co": co, "site": site, "city": city, "region": st, "cc": cc if site else "ZZ",
         "act": "Manufacture" if site else "Sells (catalog)", "plant": plant, "trade": trade, "cat": cat, "desc": desc,
         "soldIn": "", "hs": "", "year": "2026", "url": url}
    if vol: r["vol"] = vol
    if note: r["plantNote"] = note
    return r

def write(sid, name, url, note, recs):
    src = {"source": {"id": sid, "name": name, "url": url, "license": "company-facts", "licenseUrl": LIC, "retrieved": "2027-01-01", "note": note}, "records": recs}
    (ROOT / f"data/sources/{sid}.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(sid, len(recs))

# ---------- Batch 1: Evonik, Wacker, Arkema, Celanese ----------
E = "Evonik"; EX = "https://www.evonik.com/en/company/businesslines/cl/about-crosslinkers/global-network.html"
EA = "https://c4-chemicals.evonik.com/en/who-we-are/site-antwerpen/our-plant-208307.html"
ISO = ("78-59-1", "3,5,5-Trimethylcyclohex-2-en-1-one", ["Isophorone", "IP"], "Solvent and building block for isophorone crosslinkers used in coatings and composites.", CO + "; " + CI)
write("company-grades-evonik", "Evonik crosslinkers global network and Antwerp C4 plant pages (evonik.com)", EX,
      "Isophorone sites and brands from the crosslinkers network page; Antwerp C4 products from the C4 Chemicals site page.", [
 rec(E, "Evonik Herne", "Herne", "DE", EX, *ISO, trade="VESTASOL IP"),
 rec(E, "Evonik Mobile", "Mobile", "US", EX, *ISO, trade="VESTASOL", st="AL"),
 rec(E, "Evonik Shanghai", "Shanghai", "CN", EX, *ISO, trade="VESTASOL IP"),
 rec(E, "Evonik Antwerp", "Antwerp", "BE", EX, *ISO, trade="VESTASOL"),
 rec(E, "Evonik Shanghai", "Shanghai", "CN", EX, "2855-13-2", "3-(Aminomethyl)-3,5,5-trimethylcyclohexan-1-amine", ["Isophorone diamine", "IPD", "IPDA"], "Diamine hardener for epoxy floors, coatings and composites.", CO + "; " + CNS, trade="VESTAMIN IPD"),
 rec(E, "Evonik Antwerp", "Antwerp", "BE", EA, "106-98-9", "But-1-ene", ["1-Butene", "Butene-1"], "Comonomer for polyethylene.", PL + "; " + CI),
 rec(E, "Evonik Antwerp", "Antwerp", "BE", EA, "1634-04-4", "2-Methoxy-2-methylpropane", ["Methyl tert-butyl ether", "MTBE"], "Gasoline blending component and source of high-purity isobutene.", OG + "; " + CI),
])
W = "Wacker Chemie"; WO = "https://www.wacker.com/cms/en-us/about-wacker/production-sites/overview.html"
WN = "https://www.wacker.com/cms/en-us/about-wacker/production-sites/nuenchritz.html"
VAE = ("24937-78-8", "Ethylene-vinyl acetate copolymer", ["VAE", "Vinyl acetate-ethylene copolymer", "VAE dispersion"], "Water-based binder for adhesives, paints, building products and carpets.", CO + "; " + CNS)
write("company-grades-wacker", "WACKER production sites overview and Nünchritz page (wacker.com)", WO,
      "Products per site from the sites overview; Nünchritz silicones are about 200 grades.", [
 rec(W, "Wacker Charleston", "Charleston", "US", WO, "7440-21-3", "Silicon", ["Polysilicon", "Hyperpure polycrystalline silicon"], "High-purity silicon for solar cells and semiconductors.", EL, st="TN"),
 rec(W, "Wacker Holla", "Holla", "NO", WO, "7440-21-3", "Silicon", ["Silicon metal"], "Metallurgical silicon, the raw material for silicones and polysilicon.", MM + "; " + CI),
 rec(W, "Wacker Cologne", "Köln", "DE", WO, *VAE, trade="VINNAPAS"),
 rec(W, "Wacker Calvert City", "Calvert City", "US", WO, *VAE, trade="VINNAPAS", st="KY"),
 rec(W, "Wacker Nanjing", "Nanjing", "CN", WO, *VAE, trade="VINNAPAS"),
 rec(W, "Wacker Ulsan", "Ulsan", "KR", WO, *VAE, trade="VINNAPAS"),
 rec(W, "Wacker Zhangjiagang", "Zhangjiagang", "CN", WO, "63148-62-9", "Poly(dimethylsiloxane)", ["Silicone", "Silicone fluid", "PDMS"], "Silicones for sealants, coatings, personal care and textiles.", CO + "; " + PC + "; " + CNS),
 rec(W, "Wacker Eddyville", "Eddyville", "US", WO, "7585-39-9", "Betadex", ["Beta-cyclodextrin", "Cyclodextrins"], "Ring-shaped sugar that carries flavors, drugs and fragrances.", FF + "; " + PH, st="IA", note="The page names cyclodextrins as a group."),
 rec(W, "Wacker León", "León", "ES", WO, "56-89-3", "L-Cystine", ["Cystine"], "Amino acid for food, pharmaceuticals and cell culture media.", FF + "; " + PH),
 rec(W, "Wacker Stetten", "Stetten", "DE", WO, "7647-14-5", "Sodium chloride", ["Rock salt", "Salt"], "Salt mined at Stetten, used for chlorine and road salt.", CI),
])
A = "Arkema"; AF = "https://www.arkema.com/france/en/locations/production-centers/"
write("company-grades-arkema", "Arkema France production-center pages (arkema.com)", AF + "carling/",
      "Carling, Mont, Serquigny, Honfleur and Marseille pages; Carling superabsorbent is made for Sumitomo Seika.", [
 rec(A, "Arkema Carling", "Saint-Avold", "FR", AF + "carling/", "79-10-7", "Prop-2-enoic acid", ["Acrylic acid"], "Monomer for acrylic paints, adhesives, superabsorbents and water treatment.", CI + "; " + CO),
 rec(A, "Arkema Carling", "Saint-Avold", "FR", "https://www.arkema.com/global/en/media/newslist/news/global/products/coatex/20241010-biobased-ethyl-acrylate-carling/", "140-88-5", "Ethyl prop-2-enoate", ["Ethyl acrylate", "Bio-based ethyl acrylate"], "Acrylic monomer for paints, adhesives and textiles; a grade made from bioethanol is offered.", CO + "; " + TX),
 rec(A, "Arkema Carling", "Saint-Avold", "FR", AF + "carling/", "9003-04-7", "Sodium polyacrylate", ["Superabsorbent polymer", "SAP"], "Water-absorbing polymer for diapers and hygiene products; made here for Sumitomo Seika.", PC),
 rec(A, "Arkema Mont", "Mont", "FR", AF + "mont/", "947-04-6", "Azacyclotridecan-2-one", ["Laurolactam", "Lactame 12", "Lauryl lactam"], "Monomer for polyamide 12.", PL + "; " + CI),
 rec(A, "Arkema Mont", "Mont", "FR", AF + "mont/", "24937-16-4", "Polyamide 12", ["Nylon 12", "PA12", "Polyamide powder"], "Fine polyamide powders for cosmetics, coatings and 3D printing.", PC + "; " + CO, trade="Orgasol"),
 rec(A, "Arkema Mont", "Mont", "FR", AF + "mont/", "308068-56-6", "Carbon nanotubes", ["Multi-walled carbon nanotubes", "MWCNT"], "Conductive additive for batteries, plastics and composites.", EL + "; " + PL, trade="Graphistrength"),
 rec(A, "Arkema Serquigny", "Serquigny", "FR", AF + "serquigny/", "25035-04-5", "Polyamide 11", ["Nylon 11", "PA11"], "Castor oil based polyamide for tubing, sports goods and powders.", PL, trade="Rilsan"),
 rec(A, "Arkema Serquigny", "Serquigny", "FR", AF + "serquigny/", "24937-16-4", "Polyamide 12", ["Nylon 12", "PA12"], "Tough polyamide for fuel lines, cables and tubing.", PL, trade="Rilsamid"),
 rec(A, "Arkema Serquigny", "Serquigny", "FR", AF + "serquigny/", "77402-38-1", "Polyether block amide", ["PEBA", "Thermoplastic elastomer"], "Light, springy elastomer for sports shoes and medical tubing; a bio-based grade is offered.", PL, trade="Pebax; Pebax Rnew"),
 rec(A, "Arkema Honfleur", "Honfleur", "FR", AF + "honfleur/", "1318-02-1", "Zeolites", ["Molecular sieves"], "Adsorbents for drying gases, air separation and insulating glass.", CI + "; " + CNS),
 rec(A, "Arkema Marseille", "Marseille", "FR", AF + "marseille/", "2432-99-7", "11-Aminoundecanoic acid", ["Amino-11"], "Castor oil based monomer for polyamide 11.", PL + "; " + CI),
 rec(A, "Arkema Marseille", "Marseille", "FR", AF + "marseille/", "56-81-5", "Propane-1,2,3-triol", ["Glycerol", "Glycerin"], "Co-product of amino-11 production.", CI),
])
CE = "Celanese"; CD = "https://www.celanese.com/-/media/cewebjssapp/project/documents/acetic-acid-product-dossier.pdf"
AA = ("64-19-7", "Acetic acid", ["Glacial acetic acid", "Ethanoic acid"], "Technical-grade acid for vinyl acetate, esters, PTA and textiles.", CI)
write("company-grades-celanese", "Celanese acetic acid product dossier (celanese.com)", CD,
      "Three plants named for technical-grade glacial acetic acid; not food grade.", [
 rec(CE, "Celanese Clear Lake", "Pasadena", "US", CD, *AA, trade="Glacial Acetic Acid, technical grade", st="TX"),
 rec(CE, "Celanese Nanjing", "Nanjing", "CN", CD, *AA, trade="Glacial Acetic Acid, technical grade"),
 rec(CE, "Celanese Singapore", "Singapore", "SG", CD, *AA, trade="Glacial Acetic Acid, technical grade"),
])

# ---------- Batch 2: Mitsui Chemicals (Works page lists main products per plant) ----------
M = "Mitsui Chemicals"; MW = "https://jp.mitsuichemicals.com/en/corporate/ds/works.htm"
def mw(site, city, cas, name, syn, desc, cat, trade=""):
    return rec(M, f"Mitsui Chemicals {site}", city, "JP", MW, cas, name, syn, desc, cat, trade=trade)
PPG = ("25322-69-4", "Poly(propylene glycol)", ["Polypropylene glycol", "PPG", "Polyether polyol"], "Polyol for polyurethane foams, coatings and elastomers.", PL + "; " + CO)
write("company-grades-mitsui", "Mitsui Chemicals Works page (mitsuichemicals.com)", MW,
      "Main products per Works as the page lists them. Ichihara phenol left out: closure announced Apr 2024.", [
 mw("Ichihara Works", "Ichihara", "9002-88-4", "Polyethylene", ["PE"], "Packaging film and molded goods plastic.", PL),
 mw("Ichihara Works", "Ichihara", "9003-07-0", "Polypropylene", ["PP"], "Plastic for car parts, packaging and fibers.", PL),
 mw("Ichihara Works", "Ichihara", "75-65-0", "2-Methylpropan-2-ol", ["tert-Butyl alcohol", "TBA"], "Solvent and raw material for high-purity isobutene and MMA.", CI),
 mw("Mobara Branch Factory", "Mobara", "79-06-1", "Prop-2-enamide", ["Acrylamide", "AAM"], "Monomer for polyacrylamide used in water treatment, paper and oil recovery.", WT + "; " + PP + "; " + OG),
 mw("Osaka Works", "Takaishi", "79-06-1", "Prop-2-enamide", ["Acrylamide", "AAM"], "Monomer for polyacrylamide used in water treatment, paper and oil recovery.", WT + "; " + PP + "; " + OG),
 mw("Nagoya Works", "Nagoya", *PPG),
 mw("Tokuyama Branch Factory", "Shunan", *PPG),
 mw("Osaka Works", "Takaishi", "7664-41-7", "Ammonia", ["NH3"], "Feedstock for urea, melamine and nitrogen chemicals.", AG + "; " + CI),
 mw("Osaka Works", "Takaishi", "57-13-6", "Urea", ["Carbamide"], "Fertilizer and raw material for urea and melamine resins.", AG + "; " + CI),
 mw("Osaka Works", "Takaishi", "50-00-0", "Formaldehyde", ["Formalin", "Formaline"], "Raw material for wood adhesives and resins.", CO + "; " + CI),
 mw("Osaka Works", "Takaishi", "108-78-1", "1,3,5-Triazine-2,4,6-triamine", ["Melamine"], "Raw material for laminates, tableware and wood adhesives.", CO + "; " + PL),
 mw("Osaka Works", "Takaishi", "141-43-5", "2-Aminoethanol", ["Ethanolamine", "Monoethanolamine", "MEA"], "Used in gas treating, detergents and personal care.", OG + "; " + CL),
 mw("Osaka Works", "Takaishi", "67-63-0", "Propan-2-ol", ["Isopropanol", "IPA", "Isopropyl alcohol"], "Solvent for cleaning, coatings and electronics.", CL + "; " + EL + "; " + CO),
 mw("Osaka Works", "Takaishi", "75-21-8", "Oxirane", ["Ethylene oxide", "EO"], "Raw material for glycols, surfactants and ethanolamines.", CI),
 mw("Osaka Works", "Takaishi", "107-21-1", "Ethane-1,2-diol", ["Ethylene glycol", "MEG"], "Raw material for polyester fiber and PET bottles, and antifreeze.", PL + "; " + TX),
 mw("Osaka Works", "Takaishi", "7803-62-5", "Silane", ["Monosilane", "SiH4"], "Specialty gas for semiconductor and solar cell films.", EL),
 mw("Osaka Works", "Takaishi", "1590-87-0", "Disilane", ["Si2H6"], "Specialty gas for semiconductor films.", EL),
 mw("Osaka Works", "Takaishi", "80-05-7", "4,4'-(Propane-2,2-diyl)diphenol", ["Bisphenol A", "BPA"], "Raw material for polycarbonate and epoxy resins.", PL + "; " + CO),
 mw("Iwakuni-Ohtake Works", "Waki", "25068-26-2", "Poly(4-methylpent-1-ene)", ["Polymethylpentene", "PMP"], "Light, heat-resistant clear plastic for release films and labware.", PL, trade="TPX"),
 mw("Iwakuni-Ohtake Works", "Waki", "123-31-9", "Benzene-1,4-diol", ["Hydroquinone"], "Antioxidant, polymerization inhibitor and photo chemical.", CI),
 mw("Iwakuni-Ohtake Works", "Waki", "108-39-4", "3-Methylphenol", ["m-Cresol", "meta-Cresol"], "Intermediate for vitamin E, antioxidants and crop chemicals.", CI + "; " + AG),
 mw("Iwakuni-Ohtake Works", "Waki", "106-44-5", "4-Methylphenol", ["p-Cresol", "para-Cresol"], "Intermediate for antioxidants such as BHT.", CI),
 mw("Omuta Works", "Omuta", "1310-73-2", "Sodium hydroxide", ["Caustic soda"], "Strong alkali for chemical making, pulp and water treatment.", CI + "; " + WT),
 mw("Omuta Works", "Omuta", "50-78-2", "2-Acetoxybenzoic acid", ["Aspirin", "Acetylsalicylic acid"], "Active ingredient for pain relief medicines.", PH),
 mw("Omuta Works", "Omuta", "123-30-8", "4-Aminophenol", ["para-Aminophenol", "PAP"], "Intermediate for paracetamol.", PH + "; " + CI),
 mw("Omuta Works", "Omuta", "76-06-2", "Trichloronitromethane", ["Chloropicrin"], "Soil fumigant.", AG),
 mw("Omuta Works", "Omuta", "52570-16-8", "Naproanilide", [], "Rice paddy herbicide.", AG),
])

# ---------- Batch 2: Asahi Kasei (Sustainability Report 2025 site list; Ceolus news) ----------
AK = "Asahi Kasei"; AR = "https://www.asahi-kasei.com/sustainability/rc/pdf/rc_2025.pdf"; AC = "https://www.asahi-kasei.com/news/2023/e230215"
MCC = ("9004-34-6", "Cellulose, microcrystalline", ["Microcrystalline cellulose", "MCC"], "Binder and filler for tablets and foods.", PH + "; " + FF)
write("company-grades-asahikasei", "Asahi Kasei Sustainability Report 2025 site list and Ceolus plant news (asahi-kasei.com)", AR,
      "Only Mizushima and Nobeoka, whose products the list states clearly; HMD left out (phase-out announced Dec 2025).", [
 rec(AK, "Asahi Kasei Mizushima Works", "Kurashiki", "JP", AR, "108-93-0", "Cyclohexanol", ["Cyclohexanol"], "Intermediate for nylon 66 and nylon 6.", CI + "; " + TX),
 rec(AK, "Asahi Kasei Mizushima Works", "Kurashiki", "JP", AR, "110-82-7", "Cyclohexane", [], "Intermediate for nylon and a solvent.", CI),
 rec(AK, "Asahi Kasei Mizushima Works", "Kurashiki", "JP", AR, "9002-81-7", "Polyoxymethylene", ["Polyacetal", "POM", "Acetal resin"], "Stiff, low-friction plastic for gears, clips and fasteners.", PL),
 rec(AK, "Asahi Kasei Mizushima Works", "Kurashiki", "JP", AC, *MCC, trade="Ceolus"),
 rec(AK, "Asahi Kasei Nobeoka", "Nobeoka", "JP", AC, *MCC, trade="Ceolus"),
 rec(AK, "Asahi Kasei Nobeoka", "Nobeoka", "JP", AR, "124-04-9", "Hexanedioic acid", ["Adipic acid"], "Raw material for nylon 66 and polyurethanes.", CI + "; " + TX),
 rec(AK, "Asahi Kasei Nobeoka", "Nobeoka", "JP", AR, "32131-17-2", "Polyamide 66", ["Nylon 66", "PA66"], "Strong plastic and fiber for car parts, airbags and tire cord.", PL + "; " + TX),
])

# ---------- Batch 2: Solvay (Torrelavega soda ash release; BICAR Food brochure grades) ----------
SO = "Solvay"; ST = "https://www.solvay.com/en/press-release/solvay-optimizes-soda-ash-capacity-strengthen-competitiveness"
SB = "https://www.solvay.com/sites/solvay_solvay/files/2020-08/Solvay%20BicarFood%20Brochure%202020%20EN.pdf"
BIC = ("144-55-8", "Sodium hydrogen carbonate", ["Sodium bicarbonate", "Baking soda", "BICAR"], "Leavening agent, antacid, animal feed buffer and flue gas cleaner.", FF + "; " + PH)
write("company-grades-solvay", "Solvay Torrelavega release (Feb 2026) and BICAR Food brochure (solvay.com)", ST,
      "Torrelavega soda ash capacity falls from 600 to 420 kt/yr from Q3 2026, bicarbonate unchanged. Food grades listed without a plant.", [
 rec(SO, "Solvay Torrelavega", "Torrelavega", "ES", ST, "497-19-8", "Sodium carbonate", ["Soda ash"], "Raw material for glass, detergents and lithium carbonate.", CI + "; " + CNS, vol="420,000 t/yr from Q3 2026 (was 600,000)"),
 rec(SO, "Solvay Torrelavega", "Torrelavega", "ES", ST, *BIC),
 rec(SO, "", "", "", SB, *BIC, trade="BICAR Food 0/13; 0/13FF; 0/50; 13/27; 27/50; USP 1; USP 2; USP 5"),
])

# ---------- Batch 3: Eastman solvents (US regulatory information sheet names each solvent grade) ----------
EC = "Eastman Chemical"; ES = "https://www.eastman.com/content/dam/eastman/corporate/en/literature/s/sol033.pdf"
ET = "https://productcatalog.eastman.com/tds/ProdDatasheet.aspx?product=71000148"
def es(cas, name, syn, desc, trade, cat=CO, url=ES):
    return rec(EC, "", "", "", url, cas, name, syn, desc, cat, trade=trade)
KET = "Ketone solvent for coatings, inks and adhesives"
EST = "Ester solvent for coatings, inks and adhesives"
GE = "Glycol ether solvent for coatings and cleaners"
write("company-grades-eastman", "Eastman solvents US regulatory information and Texanol data sheet (eastman.com)", ES,
      "Product grades as Eastman names them; no plant per product, so the EPA cross-reference fills it where it can.", [
 es("563-80-4", "3-Methylbutan-2-one", ["Methyl isopropyl ketone", "MIPK"], KET + ".", "Eastman MIPK"),
 es("107-87-9", "Pentan-2-one", ["Methyl n-propyl ketone", "MPK"], KET + ".", "Eastman MPK"),
 es("108-10-1", "4-Methylpentan-2-one", ["Methyl isobutyl ketone", "MIBK"], KET + " and an extraction solvent.", "Eastman MIBK"),
 es("110-12-3", "5-Methylhexan-2-one", ["Methyl isoamyl ketone", "MIAK"], "Slow ketone solvent for high-solids coatings.", "Eastman MIAK"),
 es("110-43-0", "Heptan-2-one", ["Methyl n-amyl ketone", "MAK"], "Slow ketone solvent for high-solids coatings.", "Eastman MAK"),
 es("108-83-8", "2,6-Dimethylheptan-4-one", ["Diisobutyl ketone", "DIBK"], "Slow ketone solvent for coatings and vinyl resins.", "Eastman DIBK"),
 es("79-20-9", "Methyl acetate", ["Methyl ethanoate"], "Fast ester solvent for coatings, adhesives and cleaners.", "Methyl acetate; Methyl acetate, high purity"),
 es("141-78-6", "Ethyl acetate", ["Ethyl ethanoate"], EST + "; a urethane grade is sold.", "Ethyl acetate, urethane grade"),
 es("108-21-4", "Propan-2-yl acetate", ["Isopropyl acetate"], EST + ".", "Isopropyl acetate"),
 es("109-60-4", "Propyl acetate", ["n-Propyl acetate"], EST + ", common in printing inks.", "n-Propyl acetate"),
 es("110-19-0", "2-Methylpropyl acetate", ["Isobutyl acetate"], EST + ".", "Isobutyl acetate"),
 es("106-36-5", "Propyl propanoate", ["n-Propyl propionate"], EST + ".", "n-Propyl propionate"),
 es("123-86-4", "Butyl acetate", ["n-Butyl acetate"], EST + ".", "n-Butyl acetate"),
 es("97-85-8", "2-Methylpropyl 2-methylpropanoate", ["Isobutyl isobutyrate", "IBIB"], "Slow ester solvent for coatings.", "IBIB"),
 es("590-01-2", "Butyl propanoate", ["n-Butyl propionate"], EST + ".", "n-Butyl propionate"),
 es("763-69-9", "Ethyl 3-ethoxypropanoate", ["EEP", "Ethyl 3-ethoxypropionate"], "Slow ether-ester solvent for coatings and electronics.", "Eastman EEP"),
 es("103-09-3", "2-Ethylhexyl acetate", ["2-EH acetate"], "Slow ester solvent for baking enamels.", "2-EH acetate"),
 es("111-55-7", "Ethane-1,2-diyl diacetate", ["Ethylene glycol diacetate", "EG diacetate"], "Slow solvent for coatings and a foundry resin hardener.", "EG diacetate"),
 es("108-65-6", "1-Methoxypropan-2-yl acetate", ["Propylene glycol methyl ether acetate", "PM acetate", "PGMEA"], "Glycol ether ester solvent for coatings and electronics.", "PM acetate"),
 es("112-07-2", "2-Butoxyethyl acetate", ["Ethylene glycol butyl ether acetate", "EB acetate"], "Slow solvent for coatings and inks.", "EB acetate"),
 es("112-15-2", "2-(2-Ethoxyethoxy)ethyl acetate", ["Diethylene glycol ethyl ether acetate", "DE acetate"], "Slow solvent for coatings and inks.", "DE acetate"),
 es("124-17-4", "2-(2-Butoxyethoxy)ethyl acetate", ["Diethylene glycol butyl ether acetate", "DB acetate"], "Very slow solvent and coalescent for coatings.", "DB acetate"),
 es("107-98-2", "1-Methoxypropan-2-ol", ["Propylene glycol methyl ether", "PGME"], GE + ".", "Eastman PM"),
 es("2807-30-9", "2-Propoxyethanol", ["Ethylene glycol propyl ether", "EP solvent"], GE + ".", "Eastman EP"),
 es("111-76-2", "2-Butoxyethanol", ["Ethylene glycol butyl ether", "EB solvent"], GE + ".", "Eastman EB", cat=CO + "; " + CL),
 es("111-90-0", "2-(2-Ethoxyethoxy)ethanol", ["Diethylene glycol ethyl ether", "DE solvent"], GE + ".", "Eastman DE"),
 es("6881-94-3", "2-(2-Propoxyethoxy)ethanol", ["Diethylene glycol propyl ether", "DP solvent"], GE + ".", "Eastman DP"),
 es("112-34-5", "2-(2-Butoxyethoxy)ethanol", ["Diethylene glycol butyl ether", "DB solvent"], GE + ".", "Eastman DB", cat=CO + "; " + CL),
 es("1559-35-9", "2-(2-Ethylhexyloxy)ethanol", ["Ethylene glycol 2-ethylhexyl ether", "EEH solvent"], "Slow glycol ether and coalescent for water-based paints.", "Eastman EEH"),
 es("71-23-8", "Propan-1-ol", ["n-Propyl alcohol", "n-Propanol"], "Alcohol solvent for inks and coatings.", "n-Propyl alcohol"),
 es("78-83-1", "2-Methylpropan-1-ol", ["Isobutyl alcohol", "Isobutanol"], "Alcohol solvent and ester raw material.", "Isobutyl alcohol"),
 es("71-36-3", "Butan-1-ol", ["n-Butyl alcohol", "n-Butanol"], "Alcohol solvent and raw material for butyl acrylate and acetate.", "n-Butyl alcohol"),
 es("104-76-7", "2-Ethylhexan-1-ol", ["2-Ethylhexanol", "2-EH alcohol", "Octanol"], "Raw material for plasticizers and acrylates.", "2-EH alcohol", cat=CO + "; " + PL),
 es("68-12-2", "N,N-Dimethylformamide", ["DMF"], "Polar solvent for fibers, films and pharmaceuticals.", "Dimethylformamide", cat=CI + "; " + TX),
 es("872-50-4", "1-Methylpyrrolidin-2-one", ["N-Methyl-2-pyrrolidone", "NMP"], "Polar solvent for coatings, electronics and battery making.", "N-methyl-2-pyrrolidone", cat=CI + "; " + EL),
 es("25265-77-4", "2,2,4-Trimethyl-1,3-pentanediol monoisobutyrate", ["Texanol", "Ester alcohol"], "Coalescent that helps latex paints form a film.", "Eastman Texanol", url=ET),
])

# ---------- Batch 3: Huntsman JEFFAMINE D series (brand page lists the grades) ----------
HU = "Huntsman"; HJ = "https://products.huntsman.com/brands/jeffamine-21c28c69-401f-481c-9f8f-fde640d4bef2"
write("company-grades-huntsman", "Huntsman JEFFAMINE brand page (products.huntsman.com)", HJ,
      "Polyetheramine grades as the brand page lists them; no plant per grade.", [
 rec(HU, "", "", "", HJ, "9046-10-0", "Poly(propylene glycol) bis(2-aminopropyl ether)", ["Polyoxypropylenediamine", "Polyetheramine", "JEFFAMINE D series"],
     "Polyetheramine curing agent and modifier for epoxy, polyurea and adhesives; grades differ by chain length.", CO + "; " + CNS, trade="JEFFAMINE D-230; D-400; D-2000; D-4000"),
])

# ---------- Batch 4: INEOS Oxide European sites (sites page lists products per site) ----------
IN = "INEOS"; IO = "https://www.ineos.com/businesses/ineos-oxide/sites/"
EO = ("75-21-8", "Oxirane", ["Ethylene oxide", "EO"], "Raw material for glycols, surfactants, glycol ethers and ethanolamines.", CI)
MEG = ("107-21-1", "Ethane-1,2-diol", ["Ethylene glycol", "MEG"], "Raw material for polyester fiber and PET, and antifreeze.", PL + "; " + TX)
ETA = "Ethanolamines made at Lavera; the page names ethanolamines as a group."
write("company-grades-ineos-oxide", "INEOS Oxide sites page (ineos.com)", IO,
      "Cologne, Antwerp and Lavera; US sites Plaquemine and Bayport were already in the table.", [
 rec(IN, "INEOS Oxide Köln", "Köln", "DE", IO, *EO),
 rec(IN, "INEOS Oxide Köln", "Köln", "DE", IO, "75-56-9", "Methyloxirane", ["Propylene oxide", "PO"], "Raw material for polyols and propylene glycol.", CI + "; " + PL),
 rec(IN, "INEOS Oxide Köln", "Köln", "DE", IO, *MEG),
 rec(IN, "INEOS Oxide Köln", "Köln", "DE", IO, "57-55-6", "Propane-1,2-diol", ["Propylene glycol", "MPG"], "Used in de-icers, resins, food and personal care.", CI + "; " + FF),
 rec(IN, "INEOS Oxide Antwerp", "Antwerp", "BE", IO, *EO),
 rec(IN, "INEOS Oxide Antwerp", "Antwerp", "BE", IO, *MEG),
 rec(IN, "INEOS Oxide Antwerp", "Antwerp", "BE", IO, "16219-75-3", "5-Ethylidenebicyclo[2.2.1]hept-2-ene", ["Ethylidene norbornene", "ENB"], "Diene monomer for EPDM rubber.", RU),
 rec(IN, "INEOS Oxide Lavera", "Lavéra", "FR", IO, *EO),
 rec(IN, "INEOS Oxide Lavera", "Lavéra", "FR", IO, "141-43-5", "2-Aminoethanol", ["Monoethanolamine", "MEA"], "Used in gas treating, detergents and personal care.", OG + "; " + CL, note=ETA),
 rec(IN, "INEOS Oxide Lavera", "Lavéra", "FR", IO, "111-42-2", "2,2'-Iminodiethanol", ["Diethanolamine", "DEA"], "Used in gas treating, surfactants and cement additives.", OG + "; " + CL, note=ETA),
 rec(IN, "INEOS Oxide Lavera", "Lavéra", "FR", IO, "102-71-6", "2,2',2''-Nitrilotriethanol", ["Triethanolamine", "TEA"], "Used in cement grinding aids, cosmetics and metalworking fluids.", CNS + "; " + PC, note=ETA),
])

# ---------- Batch 4: Reliance Jamnagar polyethylene; Wanhua Yantai propylene oxide ----------
write("company-grades-reliance", "Reliance Integrated Annual Report 2022-23, manufactured capital (ril.com)", "https://www.ril.com/ar2022-23/manufactured-capital.html",
      "Jamnagar off-gas cracker complex with LLDPE, LDPE and MEG plants (MEG was already in the table).", [
 rec("Reliance Industries", "Reliance Jamnagar", "Jamnagar", "IN", "https://www.ril.com/ar2022-23/manufactured-capital.html", "9002-88-4", "Polyethylene", ["LLDPE", "LDPE", "Linear low density polyethylene"], "Film and packaging plastic made from refinery off-gas ethylene.", PL),
])
write("company-grades-wanhua", "Wanhua profile page (whchem.com)", "https://en.whchem.com/column/79/",
      "Yantai PO/AE integration started 2015; MDI rows were already in the table.", [
 rec("Wanhua Chemical", "Wanhua Yantai Industrial Park", "Yantai", "CN", "https://en.whchem.com/column/79/", "75-56-9", "Methyloxirane", ["Propylene oxide", "PO"], "Raw material for polyether polyols and propylene glycol.", CI + "; " + PL),
])

# ---------- Batch 5 (catalog grades, Doug: "Add catalog grades"; plant not stated) ----------
B = "BASF"; BA = "https://chemicals.basf.com/dam/jcr:b44e1b90-c374-3fd3-9184-28c0bc8b4a16/basf/chemicals/global/intermediates/brochues-for-special-applications/BASF_Amines_for_Metalworking_Fluids.pdf"
MWF = "Metalworking fluids"
def ba(cas, name, syn, desc, cat=CO + "; " + CL):
    return rec(B, "", "", "", BA, cas, name, syn, desc, cat)
write("company-grades-basf-amines", "BASF Amines for Metalworking Fluids selection guide (basf.com)", BA,
      "Amines BASF lists with CAS numbers; no plant per amine, so the EPA cross-reference fills it where it can.", [
 ba("102-71-6", "2,2',2''-Nitrilotriethanol", ["Triethanolamine", "TEA"], "Neutralizing amine for metalworking fluids, cement aids and cosmetics."),
 ba("122-20-3", "1,1',1''-Nitrilotripropan-2-ol", ["Triisopropanolamine", "TIPA"], "Amine for cement grinding aids and metalworking fluids.", CNS + "; " + CL),
 ba("105-59-9", "2,2'-(Methylimino)diethanol", ["Methyldiethanolamine", "MDEA"], "Amine for gas treating and metalworking fluids.", OG + "; " + CL),
 ba("4402-30-6", "1,1'-(Methylimino)dipropan-2-ol", ["Methyldiisopropanolamine", "MDIPA"], "Amine for metalworking fluids and coatings."),
 ba("102-79-4", "2,2'-(Butylimino)diethanol", ["Butyldiethanolamine", "BDEA"], "Corrosion-inhibiting amine for metalworking fluids."),
 ba("1704-62-7", "2-[2-(Dimethylamino)ethoxy]ethanol", ["Dimethylaminoethoxyethanol", "DMAEE"], "Amine catalyst for polyurethane foam and a metalworking fluid amine.", PL + "; " + CL),
 ba("108-01-0", "2-(Dimethylamino)ethanol", ["Dimethylethanolamine", "DMEA", "DMAE"], "Neutralizing amine for water-based paints and metalworking fluids."),
 ba("141-43-5", "2-Aminoethanol", ["Monoethanolamine", "MEA"], "Amine for gas treating, detergents and metalworking fluids.", OG + "; " + CL),
 ba("929-06-6", "2-(2-Aminoethoxy)ethanol", ["Diglycolamine", "DGA", "Aminoethoxyethanol"], "Amine for gas treating and metalworking fluids.", OG + "; " + CL),
 ba("78-96-6", "1-Aminopropan-2-ol", ["Monoisopropanolamine", "MIPA"], "Amine for metalworking fluids and surfactants.", CL),
 ba("108-16-7", "1-(Dimethylamino)propan-2-ol", ["N,N-Dimethylisopropanolamine", "DMIPA"], "Amine for coatings and metalworking fluids."),
 ba("100-37-8", "2-(Diethylamino)ethanol", ["Diethylethanolamine", "DEEA"], "Amine for corrosion inhibitors and metalworking fluids.", CL + "; " + WT),
 ba("15520-05-5", "2,2'-(Octylimino)diethanol", ["Octyldiethanolamine"], "Amine for metalworking fluids.", CL),
 ba("102-81-8", "2-(Dibutylamino)ethanol", ["N,N-Dibutylethanolamine", "DBAE"], "Amine for corrosion inhibitors and metalworking fluids.", CL),
 ba("101-83-7", "N-Cyclohexylcyclohexanamine", ["Dicyclohexylamine", "DCHA"], "Corrosion inhibitor and rubber chemical intermediate.", CL + "; " + RU),
])
X = "ExxonMobil"; XF = "https://www.exxonmobilchemical.com/-/media/media-assets/media-library-assets/1/americas_faag_brochure_fluids_at_a_glance_en.pdf"
write("company-grades-exxonmobil-oxy", "ExxonMobil Fluids at a glance, Americas 2023 (exxonmobilchemical.com)", XF,
      "Only the single-substance oxygenated solvents; Isopar, Exxsol, Varsol and Aromatic grades are mixtures with no CAS on the page.", [
 rec(X, "", "", "", XF, "67-63-0", "Propan-2-ol", ["Isopropanol", "IPA", "Isopropyl alcohol"], "Solvent for coatings, cleaners and electronics.", CL + "; " + CO + "; " + EL, trade="ExxonMobil IPA"),
 rec(X, "", "", "", XF, "108-20-3", "2-Isopropoxypropane", ["Diisopropyl ether", "IPE"], "Extraction solvent and gasoline component.", CI, trade="ExxonMobil IPE"),
 rec(X, "", "", "", XF, "78-93-3", "Butan-2-one", ["Methyl ethyl ketone", "MEK"], "Fast ketone solvent for coatings, adhesives and inks.", CO, trade="ExxonMobil MEK"),
 rec(X, "", "", "", XF, "78-92-2", "Butan-2-ol", ["sec-Butyl alcohol", "SBA", "2-Butanol"], "Solvent and raw material for MEK.", CI + "; " + CO, trade="ExxonMobil SBA"),
])
L = "LyondellBasell"; LS = "https://www.lyondellbasell.com/globalassets/lyb/our-solutions/products/documents/chemicals-technical-literature/lyondellbasell-chemicals-technicalliterature-solvent-selector-chart---printer-friendly-3061.pdf"
def ly(cas, name, syn, desc, trade, cat=CO + "; " + CL):
    return rec(L, "", "", "", LS, cas, name, syn, desc, cat, trade=trade)
write("company-grades-lyondellbasell-solvents", "LyondellBasell solvent selector chart (lyondellbasell.com)", LS,
      "Solvent grades with the CAS numbers LyondellBasell prints; no plant per grade.", [
 ly("107-98-2", "1-Methoxypropan-2-ol", ["Propylene glycol methyl ether", "PGME"], GE + ".", "Glycol Ether PM"),
 ly("34590-94-8", "(2-Methoxymethylethoxy)propanol", ["Dipropylene glycol methyl ether", "DPGME"], GE + " and a coalescent.", "Glycol Ether DPM"),
 ly("25498-49-1", "Tripropylene glycol methyl ether", ["TPGME"], "Slow glycol ether for coatings, cleaners and inks.", "Glycol Ether TPM"),
 ly("52125-53-8", "1-Ethoxypropan-2-ol", ["Propylene glycol ethyl ether", "PGEE"], GE + ".", "Glycol Ether PE"),
 ly("1569-01-3", "1-Propoxypropan-2-ol", ["Propylene glycol n-propyl ether", "PnP"], GE + ".", "Glycol Ether PNP"),
 ly("29911-27-1", "Dipropylene glycol n-propyl ether", ["DPnP"], GE + ".", "Glycol Ether DPNP"),
 ly("5131-66-8", "1-Butoxypropan-2-ol", ["Propylene glycol n-butyl ether", "PnB"], GE + ".", "Glycol Ether PNB"),
 ly("29911-28-2", "Dipropylene glycol n-butyl ether", ["DPnB"], "Slow glycol ether and coalescent for coatings and cleaners.", "Glycol Ether DPNB"),
 ly("55934-93-5", "Tripropylene glycol n-butyl ether", ["TPnB"], "Very slow glycol ether for cleaners and coatings.", "Glycol Ether TPNB"),
 ly("111-77-3", "2-(2-Methoxyethoxy)ethanol", ["Diethylene glycol methyl ether", "DM solvent"], "Glycol ether for jet fuel de-icing additives and cleaners.", "Glycol Ether DM", cat=OG + "; " + CL),
 ly("111-90-0", "2-(2-Ethoxyethoxy)ethanol", ["Diethylene glycol ethyl ether", "DE solvent"], GE + ".", "Glycol Ether DE"),
 ly("111-76-2", "2-Butoxyethanol", ["Ethylene glycol butyl ether", "EB solvent"], GE + ".", "Glycol Ether EB"),
 ly("112-34-5", "2-(2-Butoxyethoxy)ethanol", ["Diethylene glycol butyl ether", "DB solvent"], GE + ".", "Glycol Ether DB"),
 ly("112-50-5", "2-[2-(2-Ethoxyethoxy)ethoxy]ethanol", ["Triethylene glycol ethyl ether", "TE solvent"], "Slow glycol ether for brake fluids and cleaners.", "Glycol Ether TE", cat=CL),
 ly("108-65-6", "1-Methoxypropan-2-yl acetate", ["Propylene glycol methyl ether acetate", "PGMEA"], "Glycol ether ester solvent for coatings and electronics.", "Glycol Ether PMA", cat=CO + "; " + EL),
 ly("112-07-2", "2-Butoxyethyl acetate", ["Ethylene glycol butyl ether acetate", "EBA"], "Slow ester solvent for coatings and inks.", "Glycol Ether EBA", cat=CO),
 ly("124-17-4", "2-(2-Butoxyethoxy)ethyl acetate", ["Diethylene glycol butyl ether acetate", "DBA"], "Very slow solvent and coalescent for coatings.", "Glycol Ether DBA", cat=CO),
 ly("64-17-5", "Ethanol", ["Ethyl alcohol", "200 proof ethanol"], "Solvent for personal care, coatings and pharmaceuticals.", "Ethanol, 200 Proof", cat=PC + "; " + PH + "; " + CO),
 ly("872-50-4", "1-Methylpyrrolidin-2-one", ["N-Methyl-2-pyrrolidone", "NMP"], "Polar solvent for coatings, electronics and battery making.", "NMP", cat=CI + "; " + EL),
 ly("540-88-5", "tert-Butyl acetate", ["TBAc"], "VOC-exempt ester solvent for coatings and inks in the US.", "TBAc Solvent", cat=CO),
 ly("75-65-0", "2-Methylpropan-2-ol", ["tert-Butyl alcohol", "TBA"], "High-purity solvent and raw material for pharmaceuticals and chemicals.", "Tebol 99 High Purity TBA", cat=CI + "; " + PH),
 ly("109-99-9", "Oxolane", ["Tetrahydrofuran", "THF"], "Solvent for PVC cements, coatings and pharmaceuticals; raw material for spandex.", "THF", cat=CI + "; " + CO + "; " + TX),
])
CP = "Chevron Phillips Chemical"; CPS = "https://www.cpchem.com/sites/default/files/2020-05/NAO%20PSS.pdf"
NAO = "Normal alpha olefin"
def cp(cas, name, syn, desc, trade, cat=PL + "; " + CI):
    return rec(CP, "", "", "", CPS, cas, name, syn, desc, cat, trade=trade)
write("company-grades-cpchem-nao", "Chevron Phillips normal alpha olefins product stewardship summary (cpchem.com)", CPS,
      "AlphaPlus products with the CAS numbers CPChem prints; blends listed only as mixtures are left out. No plant per product.", [
 cp("106-98-9", "But-1-ene", ["1-Butene"], NAO + "; comonomer for polyethylene.", "AlphaPlus 1-Butene"),
 cp("592-41-6", "Hex-1-ene", ["1-Hexene"], NAO + "; comonomer for polyethylene.", "AlphaPlus 1-Hexene"),
 cp("111-66-0", "Oct-1-ene", ["1-Octene"], NAO + "; comonomer for polyethylene and elastomers, and a plasticizer alcohol feed.", "AlphaPlus 1-Octene"),
 cp("872-05-9", "Dec-1-ene", ["1-Decene"], NAO + "; main feed for synthetic PAO lubricants.", "AlphaPlus 1-Decene", cat=OG + "; " + CI),
 cp("112-41-4", "Dodec-1-ene", ["1-Dodecene"], NAO + "; feed for surfactants and PAO lubricants.", "AlphaPlus 1-Dodecene", cat=CL + "; " + CI),
 cp("1120-36-1", "Tetradec-1-ene", ["1-Tetradecene"], NAO + "; feed for surfactants and drilling fluids.", "AlphaPlus 1-Tetradecene", cat=CL + "; " + OG),
 cp("629-73-2", "Hexadec-1-ene", ["1-Hexadecene"], NAO + "; feed for drilling fluids, paper sizing and surfactants.", "AlphaPlus 1-Hexadecene", cat=OG + "; " + PP),
 cp("112-88-9", "Octadec-1-ene", ["1-Octadecene"], NAO + "; feed for paper sizing, lubricant additives and surfactants.", "AlphaPlus 1-Octadecene", cat=PP + "; " + OG),
 cp("26952-14-7", "Hexadecene", ["Isomerized alpha olefin C16", "IAO C16"], "Internal olefin used as a synthetic drilling fluid base.", "Isomerized Alpha Olefin C16", cat=OG),
 cp("148617-59-8", "Alkenes, C18 isomerized", ["AlphaPlus C18 ISA"], "Isomerized olefin for drilling fluids and paper sizing.", "AlphaPlus C18 ISA", cat=OG + "; " + PP),
 cp("93924-10-8", "Alkenes, C20-24 alpha-", ["Alpha olefin C20-24"], "Heavy alpha olefin for lubricant additives, waxes and oilfield chemicals.", "AlphaPlus C20-24", cat=OG + "; " + CI),
 cp("93924-11-9", "Alkenes, C24-28 alpha-", ["Alpha olefin C24-28"], "Heavy alpha olefin for waxes and lubricant additives.", "AlphaPlus C24-28", cat=OG + "; " + CI),
 cp("131459-42-2", "Alkenes, C30+ alpha-", ["Alpha olefin C30+"], "Waxy alpha olefin for candles, polishes and additives.", "AlphaPlus C30+", cat=CI),
 cp("260255-62-7", "Alkenes, C30+ alpha-, high-aromatic free", ["Alpha olefin C30+ HA"], "Waxy alpha olefin grade for coatings and additives.", "AlphaPlus C30+ HA; Alpha Olefin C30+ High Solids", cat=CI),
])
SA = "Sasol"; SN = "https://chemicals.sasol.com/wp-content/uploads/2026/05/0280_sas-br-nacol-nafol_web.pdf"
def na(cas, name, syn, desc, trade, cat=PC + "; " + CL + "; " + CI):
    return rec(SA, "", "", "", SN, cas, name, syn, desc, cat, trade=trade)
write("company-grades-sasol-nacol", "Sasol NACOL and NAFOL linear alcohols brochure (sasol.com)", SN,
      "Single-carbon NACOL grades; NAFOL blends left out (no single substance). No plant per grade.", [
 na("111-27-3", "Hexan-1-ol", ["1-Hexanol", "Hexyl alcohol"], "Linear alcohol for plasticizers, flavors and solvents.", "NACOL 6-98", cat=CI),
 na("111-87-5", "Octan-1-ol", ["1-Octanol", "Octyl alcohol"], "Linear alcohol for esters, fragrances and surfactants.", "NACOL 8-98; NACOL 8-99"),
 na("112-30-1", "Decan-1-ol", ["1-Decanol", "Decyl alcohol"], "Linear alcohol for plasticizers, surfactants and crop chemicals.", "NACOL 10-97; NACOL 10-99"),
 na("112-53-8", "Dodecan-1-ol", ["1-Dodecanol", "Lauryl alcohol"], "Fatty alcohol for surfactants such as lauryl sulfate.", "NACOL 12-96; NACOL 12-99"),
 na("112-72-1", "Tetradecan-1-ol", ["1-Tetradecanol", "Myristyl alcohol"], "Fatty alcohol for cosmetics and surfactants.", "NACOL 14-95; NACOL 14-98"),
 na("36653-82-4", "Hexadecan-1-ol", ["1-Hexadecanol", "Cetyl alcohol"], "Fatty alcohol that thickens creams and lotions.", "NACOL 16-95; NACOL 16-98"),
 na("112-92-5", "Octadecan-1-ol", ["1-Octadecanol", "Stearyl alcohol"], "Fatty alcohol for cosmetics, lubricants and plastics.", "NACOL 18-98; NACOL 18-99"),
 na("629-96-9", "Icosan-1-ol", ["1-Eicosanol", "Arachidyl alcohol"], "Long-chain alcohol for cosmetics and lubricants.", "NACOL 20-95"),
 na("661-19-8", "Docosan-1-ol", ["1-Docosanol", "Behenyl alcohol"], "Long-chain alcohol for cosmetics and hair care.", "NACOL 22-98", cat=PC + "; " + PH),
])

# ---------- Round 2 (Doug sent "Add catalog grades" again, Jan 2) ----------
NO = "Nouryon"; NP = "https://www.nouryon.com/globalassets/inriver/resources/brochure-crosslinking-peroxides-emeia-en_us.pdf"
NM = "https://www.nouryon.com/globalassets/inriver/resources/brochure-metal-alkyls-en_us.pdf"
PX = "Organic peroxide for crosslinking rubber and plastics"
def npx(cas, name, syn, desc, trade, cat=RU + "; " + PL):
    return rec(NO, "", "", "", NP, cas, name, syn, desc, cat, trade=trade)
def nma(cas, name, syn, desc, trade, cat=PL + "; " + CI):
    return rec(NO, "", "", "", NM, cas, name, syn, desc, cat, trade=trade)
write("company-grades-nouryon-peroxides", "Nouryon crosslinking peroxides brochure (nouryon.com)", NP,
      "Perkadox and Trigonox grades with the CAS numbers Nouryon prints; grades of one peroxide share a row. No plant per grade.", [
 npx("215877-64-8", "3,3,5,7,7-Pentamethyl-1,2,4-trioxepane", [], PX + ".", "Trigonox 311"),
 npx("1068-27-5", "2,5-Dimethyl-2,5-di(tert-butylperoxy)hex-3-yne", [], PX + " at high temperature.", "Trigonox 145-E85"),
 npx("110-05-4", "Di-tert-butyl peroxide", ["DTBP"], PX + " and a polymerization initiator.", "Trigonox B"),
 npx("78-63-7", "2,5-Dimethyl-2,5-di(tert-butylperoxy)hexane", ["DBPH"], PX + " and for polypropylene melt flow control.", "Trigonox 101; 101-50D-PD; 101-45B-GR; 101-45D-PD; 101-45S-PS"),
 npx("3457-61-2", "tert-Butyl cumyl peroxide", [], PX + ".", "Trigonox T"),
 npx("25155-25-3", "Di(tert-butylperoxyisopropyl)benzene", ["BIPB"], "Low-odor peroxide for crosslinking rubber and cable compounds.", "Perkadox 14S-FL; 14-40B-PD/GR-S; 14-40K-PD-S; 14-EP40"),
 npx("80-43-3", "Dicumyl peroxide", ["DCP"], PX + " and cable insulation.", "Perkadox BC-FF; BC-40B-PD/GR; BC-40K-PD; BC-40S-PS; BC-EP40"),
 npx("995-33-5", "Butyl 4,4-di(tert-butylperoxy)valerate", [], PX + " at lower temperature.", "Trigonox 17-40B-PD/GR; 17-40MB-GR"),
 npx("34443-12-4", "tert-Butylperoxy 2-ethylhexyl carbonate", ["TBEC"], PX + " and a curing agent for composites.", "Trigonox 117"),
 npx("6731-36-8", "1,1-Di(tert-butylperoxy)-3,3,5-trimethylcyclohexane", [], PX + " at lower temperature.", "Trigonox 29-40B-PD/GR-E; 29-40MB-GR-E"),
 npx("70833-40-8", "tert-Amylperoxy 2-ethylhexyl carbonate", ["TAEC"], PX + ".", "Trigonox 131"),
 npx("895-85-2", "Di(4-methylbenzoyl) peroxide", [], "Peroxide for curing silicone rubber.", "Perkadox PM-50S-PS"),
 npx("94-36-0", "Dibenzoyl peroxide", ["Benzoyl peroxide", "BPO"], "Peroxide for curing silicone rubber and resins, and a polymerization initiator.", "Perkadox L-50S-PS"),
 npx("133-14-2", "Di(2,4-dichlorobenzoyl) peroxide", [], "Peroxide for curing silicone rubber.", "Perkadox PD-50S-PS"),
])
MA = "Metal alkyl used as a co-catalyst for polyolefin production"
write("company-grades-nouryon-metalalkyls", "Nouryon metal alkyls brochure (nouryon.com)", NM,
      "Metal alkyls with the CAS numbers Nouryon prints; aluminoxanes left out. The brochure map does not tie products to sites.", [
 nma("75-24-1", "Trimethylaluminum", ["TMA"], "Metal alkyl for semiconductor and LED films and catalyst making.", "TMAL", cat=EL + "; " + CI),
 nma("97-93-8", "Triethylaluminum", ["TEA", "TEAL"], MA + ".", "TEAL"),
 nma("100-99-2", "Triisobutylaluminum", ["TIBA"], MA + ".", "TIBAL"),
 nma("1116-73-0", "Tri-n-hexylaluminum", [], MA + ".", "TNHAL"),
 nma("1070-00-4", "Tri-n-octylaluminum", [], MA + ".", "TNOAL"),
 nma("1586-92-1", "Diethylaluminum ethoxide", [], MA + ".", "DEAL-E"),
 nma("1191-15-7", "Diisobutylaluminum hydride", ["DIBAH"], "Reducing agent for pharmaceuticals and fine chemicals, and a co-catalyst.", "DIBAL-H", cat=PH + "; " + CI),
 nma("70024-64-5", "Isoprenylaluminum", [], MA + ".", "ISOPRENYL"),
 nma("96-10-6", "Diethylaluminum chloride", ["DEAC"], MA + ".", "DEAC"),
 nma("12075-68-2", "Ethylaluminum sesquichloride", ["EASC"], MA + " and for synthetic rubber.", "EASC", cat=PL + "; " + RU),
 nma("563-43-9", "Ethylaluminum dichloride", ["EADC"], "Lewis acid catalyst for chemicals and resins.", "EADC", cat=CI),
 nma("1779-25-5", "Diisobutylaluminum chloride", ["DIBAC"], MA + ".", "DIBAC"),
 nma("1888-87-5", "Isobutylaluminum dichloride", [], "Lewis acid catalyst for chemicals and resins.", "MONIBAC", cat=CI),
 nma("62202-86-2", "Butylethylmagnesium", ["BEM"], "Raw material for polyolefin catalysts.", "MAGALA BEM"),
 nma("97-94-9", "Triethylborane", ["TEB"], "Radical initiator and co-catalyst.", "TEB", cat=CI),
 nma("557-20-0", "Diethylzinc", ["DEZ"], "Chain transfer agent for polymers and a reagent for fine chemicals.", "DEZ", cat=PL + "; " + PH),
])
NI = "https://www.nouryon.com/globalassets/inriver/resources/brochure-initiators-for-thermoplastics-en_us.pdf"
INIT = """TRIGONOX 187-C30; 187-W40|Diisobutyryl peroxide|3437-84-1
TRIGONOX 99-C75; 99-W50|Cumyl peroxyneodecanoate|26748-47-0
TRIGONOX 423-C70; 423-W50|1,1,3,3-Tetramethylbutyl peroxyneodecanoate|51240-95-0
TRIGONOX 123-C75|tert-Amyl peroxyneodecanoate|68299-16-1
TRIGONOX SBP; SBPS|Di-sec-butyl peroxydicarbonate|19910-65-7
PERKADOX 16; 16S; 16-W75; 16-W40|Di(4-tert-butylcyclohexyl) peroxydicarbonate|15520-11-3
TRIGONOX EHP-C75; EHP-W60; EHP-W40S; EHPS; EHPS-C75|Di(2-ethylhexyl) peroxydicarbonate|16111-62-9
TRIGONOX 23; 23-C50; 23-W50|tert-Butyl peroxyneodecanoate|26748-41-4
PERKADOX 24-FL; 24L; 24-W35|Dicetyl peroxydicarbonate|26322-14-5
PERKADOX 26|Dimyristyl peroxydicarbonate|53220-22-7
TRIGONOX 425-C75|1,1,3,3-Tetramethylbutyl peroxypivalate|22288-41-1
TRIGONOX 125-C75|tert-Amyl peroxypivalate|29240-17-3
TRIGONOX 25-C75; 25-C40; 25-C25|tert-Butyl peroxypivalate|927-07-1
TRIGONOX 36-C75; 36-C50; 36-C37.5; 36-W50|Di(3,5,5-trimethylhexanoyl) peroxide|3851-87-4
LAUROX; LAUROX S; LAUROX W-40|Dilauroyl peroxide|105-74-8
PERKADOX AIBN|2,2'-Azodi(isobutyronitrile)|78-67-1
PERKADOX AMBN; AMBN-GR|2,2'-Azodi(2-methylbutyronitrile)|13472-08-7
TRIGONOX 141|2,5-Dimethyl-2,5-di(2-ethylhexanoylperoxy)hexane|13052-09-0
TRIGONOX 421|1,1,3,3-Tetramethylbutyl peroxy-2-ethylhexanoate|22288-43-3
TRIGONOX 121|tert-Amyl peroxy-2-ethylhexanoate|686-31-7
TRIGONOX 21S; 21-C50; 21-C30|tert-Butyl peroxy-2-ethylhexanoate|3006-82-4
TRIGONOX 41-C50|tert-Butyl peroxyisobutyrate|109-13-7
PERKADOX ACCN|1,1'-Azodi(hexahydrobenzonitrile)|2094-98-6
TRIGONOX 122-C80|1,1-Di(tert-amylperoxy)cyclohexane|15667-10-4
TRIGONOX 22-C80; 22-E50|1,1-Di(tert-butylperoxy)cyclohexane|3006-86-8
TRIGONOX 42S; 42-C60; 42-C30|tert-Butyl peroxy-3,5,5-trimethylhexanoate|13122-18-4
TRIGONOX D-C50|2,2-Di(tert-butylperoxy)butane|2167-23-9
TRIGONOX BPIC-C75|tert-Butylperoxy isopropyl carbonate|2372-21-6
TRIGONOX 127|tert-Amyl peroxybenzoate|4511-39-1
TRIGONOX F-C50|tert-Butyl peroxyacetate|107-71-1
TRIGONOX C; C-C75|tert-Butyl peroxybenzoate|614-45-9
TRIGONOX 301; 301-20PP|3,6,9-Triethyl-3,6,9-trimethyl-1,4,7-triperoxonane|24748-23-0
TRIGONOX TMBH-L|1,1,3,3-Tetramethylbutyl hydroperoxide|5809-08-5
TRIGONOX K-90; K-80|Cumyl hydroperoxide|80-15-9
TRIGONOX A-80; A-W70|tert-Butyl hydroperoxide|75-91-2
TRIGONOX TAHP-W85|tert-Amyl hydroperoxide|3425-61-4"""
def _idesc(n):
    if "Azo" in n: return "Azo initiator for polymerizing acrylics, PVC and other plastics."
    if "hydroperoxide" in n: return "Hydroperoxide initiator for emulsion polymers and resin curing."
    return "Organic peroxide initiator for making PVC, polyethylene, polystyrene and acrylics."
write("company-grades-nouryon-initiators", "Nouryon initiators for thermoplastics brochure (nouryon.com)", NI,
      "Trigonox, Perkadox and Laurox grades with printed CAS numbers; peroxides already in the crosslinking file are not repeated.", [
 rec(NO, "", "", "", NI, cas, name, [], _idesc(name), PL, trade=tr)
 for tr, name, cas in (l.split("|") for l in INIT.splitlines())
])
BR = "Braskem"; BP = "https://www.braskem.com/portal/principal/arquivos/HRP_15-015_v02_Polypropylene_Brochure_iPad.pdf"
PPH = "Inspire 6025; FF030F2; INSPIRE 6025N; INSPIRE 6021N; INSPIRE 6022N; D218; F006EC2; F008F; H521; D040A; D080T; D115A; D130C; D180A2; D180M; CP250H; CP360H; CP1200B; FT120WB2; FT120WV; FT120W2; F180A; FT200WV; ZS-751; FPT300F; CP350WV; FPT350WV3; 5E16S; F350HC2; F1000HC"
PPC = ("TI4003F; Inspire 114; TI4015F; TI4005P2; TI4007G; TI4020N; TI4040WT; TI4150WR; TI4350P; TI4900M; TI6035NB; TI6120Q4; TI6200Q4; TI6350WV; TI6550WV; TI4700P2; "
       "TI6800WV; KN-501; C7054-07NA; C702-20; C702-20NA; C7079-25RNA; C719-35RN HP; C700-35N; C7100-50NA; C758-80NA; TI2150C; TI2350C; TI2600C; TI2900C; TI7100M; "
       "6D20; R131-02A; 6D83G; 6D83K; RP650; RP250; RP350; DS6D81; DS6D82; DS6D21; DR376.01; TR3350CW2; TR3350MS; R7021-50RNA; R7022-50RNA; R7023-50RNA")
write("company-grades-braskem-pp", "Braskem polypropylene products and properties, North America (braskem.com)", BP,
      "Grade names per type. The brochure lists US units (Marcus Hook PA, Neal WV, Oyster Creek TX, La Porte TX, Seadrift TX) without saying which grade each makes.", [
 rec(BR, "", "", "", BP, "9003-07-0", "Polypropylene", ["PP homopolymer", "Polypropylene homopolymer"], "Homopolymer grades for film, fiber, injection molding and thermoforming.", PL + "; " + TX, trade=PPH),
 rec(BR, "", "", "", BP, "9010-79-1", "Propylene-ethylene copolymer", ["Polypropylene impact copolymer", "Polypropylene random copolymer", "PP copolymer"], "Impact and random copolymer grades for car parts, containers, caps and clear packaging.", PL, trade=PPC),
])
OX = "OxyChem"; OE = "https://www.oxychem.com/other-essentials/"
def ox(site, city, st, cas, name, syn, desc, cat, trade):
    return rec(OX, site, city, "US" if site else "", OE, cas, name, syn, desc, cat, trade=trade, st=st)
NAOH = ("1310-73-2", "Sodium hydroxide", ["Caustic soda"], "Strong alkali for chemical making, pulp, water treatment and food processing.", CI + "; " + WT + "; " + FF)
write("company-grades-oxychem", "OxyChem other essentials page (oxychem.com)", OE,
      "Grades and food-grade products as OxyChem lists them; plants only where the page names them.", [
 ox("OxyChem Ludington Plant", "Ludington", "MI", "10043-52-4", "Calcium chloride", ["CaCl2"], "Deicer, dust control, concrete accelerator and food-grade firming agent.", CNS + "; " + FF + "; " + OG,
    "BRINERS CHOICE; Food Grade Anhydrous 94-97% Calcium Chloride Pellets; LIQUIDOW; PELADOW; DOWFLAKE Xtra; COMBOTHERM; WellCal clear brine fluids"),
 ox("OxyChem Taft Plant", "Hahnville", "LA", *NAOH, "Food Grade Caustic Soda 50% Liquid Diaphragm"),
 ox("OxyChem Wichita Plant", "Wichita", "KS", *NAOH, "Food Grade Caustic Soda 50% Liquid Diaphragm; Food Grade Caustic Soda 50% Liquid Membrane"),
 ox("OxyChem New Johnsonville Plant", "New Johnsonville", "TN", *NAOH, "Food Grade Caustic Soda 50% Liquid Membrane"),
 ox("OxyChem Wichita Plant", "Wichita", "KS", "7647-01-0", "Hydrochloric acid", ["Muriatic acid", "HCl"], "Acid for steel pickling, oil well work and food processing.", CI + "; " + OG + "; " + FF, "Food Grade 20 Be Muriatic Acid; Food Grade 22 Be Muriatic Acid"),
 ox("OxyChem Taft Plant", "Hahnville", "LA", "1310-58-3", "Potassium hydroxide", ["Caustic potash", "KOH"], "Alkali for potassium salts, soaps, fertilizers and food processing.", CI + "; " + AG + "; " + FF, "Food Grade 45% Liquid Caustic Potash; Food Grade 50% Liquid Caustic Potash"),
 ox("OxyChem Wichita Plant", "Wichita", "KS", "7758-19-2", "Sodium chlorite", [], "Raw material for chlorine dioxide used in water treatment and pulp bleaching.", WT + "; " + PP, "Textone L; Textone XL; Textone 20; AktaKlor 25; AktaKlor 7.5"),
 ox("", "", "", "87-90-1", "Trichloroisocyanuric acid", ["TCCA", "Trichloro-s-triazinetrione"], "Chlorine source for pools, cooling towers and disinfecting tablets.", WT + "; " + CL, "ACL 90 PLUS; ACL 90T; Towerchlor 90"),
 ox("", "", "", "2893-78-9", "Sodium dichloroisocyanurate", ["Dichlor", "SDIC"], "Chlorine source for pools and disinfecting granules.", WT + "; " + CL, "ACL 60"),
 ox("", "", "", "51580-86-0", "Sodium dichloroisocyanurate dihydrate", ["Dichlor dihydrate"], "Chlorine source for pools and disinfecting granules.", WT + "; " + CL, "ACL 56; Towerchlor 56"),
 ox("", "", "", "1344-09-8", "Sodium silicate", ["Water glass", "Liquid sodium silicate"], "Binder and raw material for detergents, silica, cements and water treatment.", CL + "; " + CNS + "; " + WT, "20 Clear; 30 Clear; 40; 40 Clear; 40 Light; 42; 42 Heavy; 47; 49FG; 50; 52; JW-25; JW Clear; WD-43"),
 ox("", "", "", "6834-92-0", "Sodium metasilicate", ["Anhydrous sodium metasilicate"], "Alkaline builder for detergents and metal cleaners.", CL, "Sodium Metasilicate Anhydrous Special Grade S-25"),
 ox("", "", "", "10213-79-3", "Sodium metasilicate pentahydrate", [], "Alkaline builder for detergents and metal cleaners.", CL, "Uniflo 26"),
])
DG = "https://www.dow.com/documents/327/327-00001-01-dow-oxygenated-solvents-selection-guide.pdf"
write("company-grades-dow-solvents", "Dow oxygenated solvents selection guide (dow.com)", DG,
      "Only the one product not already in the table from earlier Dow passes.", [
 rec("Dow", "", "", "", DG, "9004-78-8", "Polyethylene glycol phenyl ether", ["Phenoxy polyethoxyethanol"], "Slow-evaporating solvent and coalescent for coatings and inks.", CO, trade="DOWANOL EPh6-M"),
])
SD = "https://www.shell.com/content/dam/shell/assets/en/business-functions/"
def sh(url, cas, name, syn, desc, cat, trade):
    return rec("Shell", "", "", "", SD + url, cas, name, syn, desc, cat, trade=trade)
write("company-grades-shell-solvents", "Shell Chemicals ShellSol technical datasheets (shell.com)", SD + "business-customer/chemicals/documents/shellsol-a100-q7391-eu-18042016.pdf",
      "One record per datasheet; the datasheets name no plant.", [
 sh("business-customer/chemicals/documents/shellsol-a100-q7391-eu-18042016.pdf", "64741-95-6", "Solvent naphtha (petroleum), light aromatic", ["C9-C10 aromatic hydrocarbon solvent"], "Fast-drying aromatic solvent for paints, inks and pesticide formulations.", CO + "; " + AG, "ShellSol A100"),
 sh("product/chemical-product/documents/datasheet-aromaticsolventsshellsola150africa.pdf", "64742-94-5", "Solvent naphtha (petroleum), heavy aromatic", ["Heavy aromatic hydrocarbon solvent"], "Slower aromatic solvent for coatings, pesticide formulations and cleaners.", CO + "; " + AG, "ShellSol A150"),
 sh("product/chemical-product/documents/shellsol-t-q7412.pdf", "64741-65-7", "Naphtha (petroleum), heavy alkylate", ["Isoparaffinic hydrocarbon solvent"], "Low-odour isoparaffin solvent for paints, cleaners and printing inks.", CO + "; " + CL, "ShellSol T; ShellSol TD"),
 sh("product/chemical-product/documents/shellsol-d60-q3522-eu.pdf", "64742-48-9", "Naphtha (petroleum), hydrotreated heavy", ["Dearomatized hydrocarbon solvent", "C10-C12 paraffins and naphthenes"], "Low-aromatic mineral spirit for paints, metal cleaning and drilling fluids.", CO + "; " + CL + "; " + OG, "ShellSol D60"),
 sh("product/chemical-product/documents/shellsol-d90-q7726-eu.pdf", "64742-47-8", "Distillates (petroleum), hydrotreated light", ["Dearomatized hydrocarbon solvent", "C12-C16 paraffins and naphthenes"], "Very low-aromatic solvent for drilling fluids, metalworking and cleaners.", OG + "; " + CL + "; " + MM, "ShellSol D90"),
])
NB = "https://image.chemical.shell.com/lib/fe2d11737364047e731176/m/1/Shell-NEODOL-Brochure.pdf"
def nd(cas, name, desc, cat, trade):
    return rec("Shell", "Shell Geismar Chemical Plant", "Geismar", "US", NB, cas, name, [], desc, cat, trade=trade, st="LA")
write("company-grades-shell-neodol", "Shell NEODOL alcohols and ethoxylates brochure (shell.com)", NB,
      "Grade names attached to the Geismar rows already in the table from Shell's plant list; the brochure names Geismar as the world-scale NEODOL plant and Singapore as an ethoxylation unit.", [
 nd("66455-17-2", "Alcohols, C9-11", "Detergent alcohol for surfactants.", CL + "; " + CI, "NEODOL 91"),
 nd("75782-86-4", "Alcohols, C12-13", "Detergent alcohol for surfactants.", CL + "; " + CI, "NEODOL 23"),
 nd("63393-82-8", "Alcohols, C12-15", "Detergent alcohol for surfactants.", CL + "; " + CI, "NEODOL 25"),
 nd("75782-87-5", "Alcohols, C14-15", "Detergent alcohol for surfactants.", CL + "; " + CI, "NEODOL 45"),
 nd("68439-46-3", "Alcohols, C9-11, ethoxylated", "Nonionic surfactant for laundry and hard-surface cleaners.", CL, "NEODOL 91-5; NEODOL 91-6; NEODOL 91-8"),
 nd("66455-14-9", "Alcohols, C12-13, ethoxylated", "Nonionic surfactant for detergents.", CL, "NEODOL 23-2"),
 nd("68131-39-5", "Alcohols, C12-15, ethoxylated", "Nonionic surfactant for laundry and cleaning products.", CL + "; " + PC, "NEODOL 25-3; NEODOL 25-7"),
])
OL = "https://olinepoxy.com/product-market-segments/liquid-resins/"; OS = "https://olinepoxy.com/products/solid-epoxy-resins/"
write("company-grades-olin-epoxy", "Olin Epoxy liquid and solid resin pages (olinepoxy.com)", OL,
      "Olin's pages give the resin chemistry but print no CAS; the CAS is the one for the chemical Olin names (bisphenol A epoxy resin, or diglycidyl ether of bisphenol A for D.E.R. 332). Modified, novolac and unstated grades are left out. No plant named.", [
 rec("Olin", "", "", "", OL, "25068-38-6", "Bisphenol A-epichlorohydrin epoxy resin", ["Bisphenol A liquid epoxy resin", "BPA epoxy resin"], "Base resin for coatings, composites, adhesives and electrical parts.", CO + "; " + PL + "; " + EL,
     trade="D.E.R. 330; D.E.R. 330-EL; D.E.R. 331; D.E.R. 331-EL; D.E.R. 336; D.E.R. 383"),
 rec("Olin", "", "", "", OS, "25068-38-6", "Bisphenol A-epichlorohydrin epoxy resin", ["Solid bisphenol A epoxy resin"], "Solid resin for powder coatings and can coatings.", CO,
     trade="D.E.R. 661; D.E.R. 661-E; D.E.R. 662; D.E.R. 662-E; D.E.R. 662-UH; D.E.R. 663-UE; D.E.R. 6116; D.E.R. 6145; D.E.R. 6155; D.E.R. 6224; D.E.R. 6625; D.E.R. 6635"),
 rec("Olin", "", "", "", OL, "1675-54-3", "Bisphenol A diglycidyl ether", ["BADGE", "DGEBA"], "High-purity epoxy for electronics and specialty composites.", EL + "; " + PL, trade="D.E.R. 332"),
])
BH = "https://www.borealisgroup.com/storage/Industries/Healthcare-literature/SummaryDataSheet_Healthcare_062025.pdf"
BM = "https://www.borealisgroup.com/storage/Polyolefins/Polymer-Solutions/Plastomers/CPM-BROCH_Polymer_Modifiers_220922_v2.pdf"
write("company-grades-borealis", "Borealis Bormed healthcare summary sheet and polymer modifiers brochure (borealisgroup.com)", BH,
      "Grade names per polymer type as Borealis groups them; the CAS is the one for that polymer type. The terpolymer grade is left out. Neither document names a plant.", [
 rec("Borealis", "", "", "", BH, "9003-07-0", "Polypropylene", ["PP homopolymer"], "Medical and pharma packaging grades.", PL + "; " + PH, trade="Bormed DM55pharm; Bormed HD800CF; Bormed HD850MO; Bormed HD810MO; Bormed HF840MO; Bormed HG820MO"),
 rec("Borealis", "", "", "", BH, "9010-79-1", "Propylene-ethylene copolymer", ["PP random copolymer", "PP heterophasic copolymer", "Soft PP"], "Clear and soft medical packaging, syringes and film.", PL + "; " + PH,
     trade="Bormed RB801CF; Bormed RD804CF; Bormed RD808CF; Bormed RD834CF; Bormed RE816CF; Bormed RF825MO; Bormed RF830MO; Bormed RG835MO; Bormed RJ880MO; Bormed BJ868MO; Bormed SC820CF; Bormed SC876CF; Bormed SB815MO; SA233CF; SD233CF; SB330CF"),
 rec("Borealis", "", "", "", BH, "9002-88-4", "Polyethylene", ["HDPE", "LDPE"], "Bottles, closures and film for pharma packaging.", PL + "; " + PH, trade="Bormed HE2581-PH; Bormed HE7541-PH; Bormed HE9621-PH; Bormed LE6607-PH; Bormed LE6609-PH; Bormed LE6600-PH"),
 rec("Borealis", "", "", "", BM, "26221-73-8", "Ethylene-1-octene copolymer", ["Polyolefin plastomer", "POE", "POP"], "Soft modifier for film, compounds, cable and medical bags.", PL,
     trade="Queo 6201LA-P; Queo 6800LA; Queo 7001LA; Queo 7007LA; Queo 8201; Queo 8201LA; Queo 8203; Queo 8210; Queo 8230; Queo 0201; Queo 0201FX; Queo 0203; Queo 0207LA; Queo 0210; Queo 0210LA; Queo 0219; Queo 0230; Queo 1007; Bormed PL8830-PH"),
 rec("Borealis", "", "", "", BM, "24937-78-8", "Ethylene-vinyl acetate copolymer", ["EVA"], "Flexible grades for film, foam, hot melts and cable.", PL + "; " + CO,
     trade="OE5309; OE5312I; OE5315I; OE5515; OE5118I; OE5318I; OE5518; OE5918; OE5325I; OE5328I; OE5528I; OE5828; OE5928"),
])
EV1 = "https://products.evonik.com/assets/90/49/VESTANAT_Building_blocks_for_polyurethane_resins_and_elastomers_EN_Asset_819049.pdf"
EV2 = "https://products.evonik.com/assets/34/20/VESTAMIN_product_range_EN_EN_243420.pdf"
write("company-grades-evonik-crosslinkers", "Evonik VESTANAT building blocks and VESTAMIN product range (evonik.com)", EV1,
      "Evonik prints the chemical but no CAS; the CAS is the one for that chemical. Isomer mixtures with no single CAS (TMDI, TMD) are left out. No plant named.", [
 rec("Evonik", "", "", "", EV1, "4098-71-9", "Isophorone diisocyanate", ["IPDI"], "Light-stable isocyanate for polyurethane coatings, elastomers and adhesives.", CO + "; " + PL, trade="VESTANAT IPDI; VESTANAT IPDI eCO"),
 rec("Evonik", "", "", "", EV1, "5124-30-1", "Dicyclohexylmethane-4,4'-diisocyanate", ["H12MDI", "HMDI"], "Aliphatic isocyanate for clear, non-yellowing polyurethanes.", CO + "; " + PL, trade="VESTANAT H12MDI"),
 rec("Evonik", "", "", "", EV2, "1761-71-3", "4,4'-Diaminodicyclohexylmethane", ["PACM"], "Epoxy curing agent and raw material for specialty polyamides and isocyanates.", CO + "; " + CI, trade="VESTAMIN PACM"),
])
# ---------- Round 3 (Doug: "Can you try again? I want to expand the grade.", Jan 2) ----------
CV = "https://solutions.covestro.com/-/media/covestro/solution-center/brochures/pdf/corrosion_protection_brochure_a4_en_digital.pdf"
write("company-grades-covestro-polyisocyanates", "Covestro raw materials for corrosion protection brochure (covestro.com)", CV,
      "Grades whose chemistry the brochure states as HDI trimer or HDI biuret; the CAS is the one for that chemical, since Covestro prints none. Desmodur ultra N 3390 is left out because the brochure calls it a trimer in one table and a biuret in another. Prepolymers and blends are left out. No plant named.", [
 rec("Covestro", "", "", "", CV, "28182-81-2", "Hexamethylene diisocyanate trimer", ["HDI trimer", "HDI isocyanurate", "HDI homopolymer"], "Aliphatic hardener for light-stable polyurethane topcoats.", CO,
     trade="Desmodur ultra N 3300; Desmodur N 3300; Desmodur ultra N 3600; Desmodur N 3800"),
 rec("Covestro", "", "", "", CV, "4035-89-6", "Hexamethylene diisocyanate biuret", ["HDI biuret"], "Aliphatic hardener for weather-resistant polyurethane coatings.", CO, trade="Desmodur N 75 MPA/X"),
])
SB = "https://www.sabic.com/en/Images/2026-AMR-Brochure-Polyolefins_tcm1010-35070.pdf"
SPE = ("SUPEER 7115A; SUPEER 7115VA; SUPEER 7115LA; SUPEER 7118A; SUPEER 7118VA; SUPEER 7118LA; SUPEER 7118LVA; SUPEER 7158A; SUPEER 7158LA; SUPEER 7358A; SUPEER 7358TA; SUPEER 7458A; "
       "118NJA; 118WJA; 218NJA; 218WJA; 318BJA; 118NJ; 118WJ; P438J; 218BJ; 218WJ; 318BJ; R50035E; M200024; MG200024; M500026; "
       "HP0322NN; HP0323NN; HP2022JN; HP2023JN; HP2023NN; HP4024WN; 2404EC; 2005EC; 7019EC; "
       "BM1052J; B5429; FI0750; FJ00952; CC027C; CC027SL; M80064; M80064S; M200056; P6006AD; P6006LS; P6006N; P6006NA")
SPP = "528K; 522K; 5271K; 500P; 5001P; 506P; 5061P; 521P; 5231P; 5212P; 5211P; 526P; 5261N; 520L; 520P; 561P; 510P; 511A; 519A; 575P; 5705P; PCGH19; 576S; 5707N; 595A"
SPC = ("VESTOLEN P9421; QR6701K; QR6731K; QR6711K; QR6771K; 46MNK45; 36MK10; 37MK10; 57MNK10; 57MNK40; 48MK40; 49MK45; 310MK10; 310MK40; 511MK46; 312MK10; 312MK40; 412MK49; 513MN40; FPC75; FPC105")
write("company-grades-sabic-polyolefins", "SABIC polyolefin polymers product catalogue, Americas 2026 (sabic.com)", SB,
      "Grade names per polymer type as the catalogue groups them; the CAS is the one for that polymer type. Plastomers and elastomers whose comonomer is not stated are left out. The catalogue names no plant.", [
 rec("SABIC", "", "", "", SB, "9002-88-4", "Polyethylene", ["LLDPE", "LDPE", "HDPE", "Metallocene polyethylene"], "Film, blow molding, injection molding, pipe and cap grades.", PL, trade=SPE),
 rec("SABIC", "", "", "", SB, "9003-07-0", "Polypropylene", ["PP homopolymer"], "Fiber, film, thermoforming and injection molding grades.", PL + "; " + TX, trade=SPP),
 rec("SABIC", "", "", "", SB, "9010-79-1", "Propylene-ethylene copolymer", ["PP random copolymer", "PP impact copolymer"], "Random copolymer for clear parts and impact copolymer for car parts and containers.", PL, trade=SPC),
 rec("SABIC", "", "", "", SB, "24937-78-8", "Ethylene-vinyl acetate copolymer", ["EVA"], "Film grade.", PL, trade="2518DF"),
 rec("SABIC", "", "", "", SB, "25038-36-2", "Ethylene-propylene-diene rubber", ["EPDM"], "Synthetic rubber for car seals, hoses and roofing.", RU, trade="245; 626; 657; 756; 855"),
 rec("SABIC", "", "", "", SB, "9003-17-2", "Polybutadiene", ["BR", "Butadiene rubber"], "Synthetic rubber for tires and plastic impact modification.", RU + "; " + PL, trade="4010; 4610; 5510"),
])
LT = "https://product.lottechem.com/en/basic_materials/datasheets.do"
def lt(page, cas, name, syn, desc, cat, trade, note=""):
    return rec("Lotte Chemical", "", "", "", LT + "?page=" + str(page), cas, name, syn, desc, cat, trade=trade, note=note)
write("company-grades-lotte", "Lotte Chemical product datasheet list (product.lottechem.com)", LT,
      "Grades from pages 35 to 41 of Lotte's datasheet list, where the list names the product type; the CAS is the one for that product. The list gives no plant. The PP grades are listed by use (film, fiber, injection, blow), not by homopolymer or copolymer.", [
 lt(38, "9002-88-4", "Polyethylene", ["HDPE", "LLDPE"], "Blow molding, film and pipe grades.", PL, "MF6000; MF6000H; MF5000U; BL7300; BL5400; FL7200; UF928"),
 lt(39, "9003-07-0", "Polypropylene", ["PP"], "Film, fiber, injection molding and blow molding grades.", PL + "; " + TX,
    "Y-135; SB-540; JM-370UN; FC-335R; FM-1912; J-180T; FM-1915; SFC-760D; BM-320; JSS-175N; JSS-180N; FC-330S; SFC-751M; SF-542H; L-870H; SFC-752M; BS-110; BS-120; FO-135A; FO-130X; FI-155S",
    "Lotte lists these by use, not by homopolymer or copolymer."),
 lt(38, "24937-78-8", "Ethylene-vinyl acetate copolymer", ["EVA"], "Flexible grades for film, foam and solar encapsulants.", PL, "VL830; VL730"),
 lt(41, "25037-45-0", "Poly(bisphenol A carbonate)", ["Polycarbonate", "PC"], "Clear, tough plastic for electronics, lighting and car parts.", PL + "; " + EL, "PC-1220UR; PC-1070UI"),
 lt(35, "111-76-2", "2-Butoxyethanol", ["Butyl glycol", "BG", "Ethylene glycol monobutyl ether"], "Solvent for coatings and cleaners.", CO + "; " + CL, "BG"),
 lt(35, "112-34-5", "2-(2-Butoxyethoxy)ethanol", ["Butyl diglycol", "BDG"], "Slow solvent for coatings and inks.", CO, "BDG"),
 lt(35, "143-22-6", "Triethylene glycol monobutyl ether", ["Butyl triglycol", "BTG"], "Solvent and brake fluid component.", CO + "; " + CI, "BTG"),
 lt(35, "111-46-6", "Diethylene glycol", ["DEG"], "Raw material for resins, plasticizers and gas drying.", CI + "; " + OG, "DEG"),
 lt(35, "112-27-6", "Triethylene glycol", ["TEG"], "Gas dehydration and resin raw material.", OG + "; " + CI, "TEG"),
 lt(35, "80-62-6", "Methyl methacrylate", ["MMA"], "Monomer for acrylic sheet, resins and coatings.", PL + "; " + CO, "MMA"),
])
LX = "https://lanxess.com/-/media/Project/Lanxess/Corporate-Internet/Products-and-Solutions/Brands/Mesamoll/Downloads/Additives_for_thermoplastics_EN_20190924.pdf"
FR = "Flame retardant for plastics, foams and electronics."
PZ = "Plasticizer for plastics, coatings and adhesives."
def lx(cas, name, syn, desc, cat, trade):
    return rec("Lanxess", "", "", "", LX, cas, name, syn, desc, cat, trade=trade)
write("company-grades-lanxess-additives", "LANXESS additives for thermoplastics brochure (lanxess.com)", LX,
      "Single substances only; LANXESS names the chemical but prints no CAS, so the CAS is the one for that chemical. Isomer mixtures with no single CAS, unnamed carbodiimides, blends and masterbatches are left out. No plant named.", [
 lx("3622-84-2", "N-Butylbenzenesulfonamide", ["BBSA"], "Plasticizer for polyamides.", PL, "Uniplex 214"),
 lx("9004-93-7", "Polyethylene glycol di-2-ethylhexanoate", [], PZ, PL + "; " + CO, "Uniplex 809"),
 lx("9005-02-1", "Polyethylene glycol dilaurate", [], PZ, PL, "Uniplex 810"),
 lx("102-76-1", "Triacetin", ["Glycerol triacetate"], "Plasticizer for cellulose acetate and a food and tobacco additive.", PL + "; " + FF, "Triacetin"),
 lx("4196-89-3", "Neopentyl glycol dibenzoate", [], "Plasticizer and flow aid for PVC, adhesives and coatings.", PL + "; " + CO, "Uniplex 512"),
 lx("77-93-0", "Triethyl citrate", ["TEC"], "Non-phthalate plasticizer for medical, food-contact and pharma coatings.", PL + "; " + PH, "Uniplex 80"),
 lx("77-94-1", "Tributyl citrate", ["TBC"], "Non-phthalate plasticizer for vinyl and cellulose plastics.", PL, "Uniplex 83"),
 lx("77-58-7", "Dibutyltin dilaurate", ["DBTL"], "Catalyst for polyurethanes and silicones.", PL + "; " + CO, "Addocat 201"),
 lx("27955-94-8", "1,1,1-Tris(4-hydroxyphenyl)ethane", ["THPE"], "Branching agent for polycarbonate.", PL, "Addolink THPE"),
 lx("115-86-6", "Triphenyl phosphate", ["TPP"], FR, PL + "; " + EL, "Disflamoll TP"),
 lx("26444-49-5", "Cresyl diphenyl phosphate", ["CDP"], FR, PL, "Disflamoll DPK"),
 lx("1241-94-7", "2-Ethylhexyl diphenyl phosphate", [], FR, PL, "Disflamoll DPO"),
 lx("78-42-2", "Tris(2-ethylhexyl) phosphate", ["TOF"], "Flame-retardant plasticizer for PVC and rubber.", PL + "; " + RU, "Disflamoll TOF"),
 lx("68937-41-7", "Isopropylated triphenyl phosphate", ["ITP"], FR, PL, "Reofos 35; Reofos 50; Reofos 65; Reofos 95"),
 lx("79-94-7", "Tetrabromobisphenol A", ["TBBPA"], "Flame retardant for circuit boards and ABS.", EL + "; " + PL, "BA-59P"),
 lx("632-79-1", "Tetrabromophthalic anhydride", [], "Reactive flame retardant for polyesters and polyols.", PL, "PHT4"),
 lx("118-79-6", "2,4,6-Tribromophenol", [], "Reactive flame retardant intermediate.", PL + "; " + CI, "PH-73FF"),
 lx("26040-51-7", "Bis(2-ethylhexyl) tetrabromophthalate", [], "Flame-retardant plasticizer for PVC and wire coatings.", PL, "Uniplex FRP-45"),
 lx("84852-53-9", "Decabromodiphenyl ethane", ["DBDPE"], FR, PL + "; " + EL, "Firemaster 2100R"),
])
KR = "https://kraton.com/wp-content/uploads/2024/10/polymer-product-guide-kraton-24-09-al-web.pdf"
write("company-grades-kraton-polymers", "Kraton polymers product guide (kraton.com)", KR,
      "Grade names per polymer type as the guide groups them; the CAS is the one for that block copolymer, since Kraton prints none. SIBS, SEPS, enhanced-rubber and functionalized grades are left out. The guide names plants (Belpre, Wesseling, Berre, Paulinia, Kashima) without tying grades to them.", [
 rec("Kraton", "", "", "", KR, "9003-55-8", "Styrene-butadiene block copolymer", ["SBS"], "Rubber for adhesives, asphalt roofing and road modification, and footwear.", CO + "; " + CNS + "; " + RU,
     trade="Kraton D1101; D1102; D1152; D1155; MD1156; D1157; D1192; MD1195; D4150; D4153; D1116; D1184; D1191; D1194; D4270; D0243; D1118"),
 rec("Kraton", "", "", "", KR, "25038-32-8", "Styrene-isoprene block copolymer", ["SIS"], "Rubber for hot-melt and pressure-sensitive adhesives.", CO,
     trade="Kraton D1111; D1113; D1114; D1117; D1119; D1161; D1162; D1163; D1164; D1165; D1193; D1124"),
 rec("Kraton", "", "", "", KR, "66070-58-4", "Styrene-ethylene/butylene-styrene block copolymer", ["SEBS", "Hydrogenated SBS"], "Weather-resistant rubber for compounds, oil gels, adhesives and cable.", PL + "; " + CO,
     trade="Kraton G1633; G1650; G1651; G1652; G1653; G1654; G1657"),
])
AP = "https://www.ashland.com/file_source/Ashland/Industries/Pharmaceutical/Links/PC-13673.1_Pharma_Overview.pdf"
AR = "https://www.ashland.com/file_source/Ashland/Documents/Performance%20Specialties%20Reference%20Guide%20(IND17-1002.2-US).pdf"
def ash(u, cas, name, syn, desc, cat, trade):
    return rec("Ashland", "", "", "", u, cas, name, syn, desc, cat, trade=trade)
EXC = "Pharma excipient (binder, thickener or film former) also used in food and personal care."
write("company-grades-ashland", "Ashland pharmaceutical product guide and performance specialties reference guide (ashland.com)", AP,
      "Ashland names the chemical for each brand but prints no CAS, so the CAS is the one for that chemical. Copolymers without a single named identity, blends and coating systems are left out. No plant named.", [
 ash(AP, "9004-64-2", "Hydroxypropyl cellulose", ["HPC"], EXC, PH + "; " + FF + "; " + PC, "Klucel HF; MF; GF; JF; LF; EF; ELF; HXF; MXF; GXF; JXF; LXF; EXF"),
 ash(AP, "9004-65-3", "Hypromellose", ["HPMC", "Hydroxypropyl methylcellulose"], EXC, PH + "; " + CNS, "Benecel E4M; E10M; K100 LV; K250; K750; K1500; K4M; K15M; K35M; K100M; K200M; K4M PH DC; K15M PH DC; K100M PH DC"),
 ash(AP, "9004-67-5", "Methyl cellulose", ["MC"], EXC, PH + "; " + CNS, "Benecel A15 LV; A4C; A15C; A4M; Culminal"),
 ash(AP, "9032-42-2", "Methyl hydroxyethyl cellulose", ["MHEC"], "Thickener for pharma, dry-mix mortars and paints.", PH + "; " + CNS, "Benecel ME 233 P"),
 ash(AP, "9004-62-0", "Hydroxyethyl cellulose", ["HEC"], "Thickener for paints, personal care, pharma and oilfield fluids.", CO + "; " + PC + "; " + PH + "; " + OG, "Natrosol 250 HHX; HHW; HX; H; M; G; L"),
 ash(AP, "71138-97-1", "Hypromellose acetate succinate", ["HPMCAS"], "Polymer for enteric coatings and spray-dried drug dispersions.", PH, "AquaSolve L; M; H"),
 ash(AP, "9004-57-3", "Ethyl cellulose", ["EC"], "Film former for controlled-release coatings and inks.", PH + "; " + CO, "Aqualon EC T10; N7; N10; N14; N22; N50; N100"),
 ash(AP, "9004-32-4", "Sodium carboxymethyl cellulose", ["CMC", "Cellulose gum"], "Thickener for food, pharma, personal care, drilling fluids and paper.", FF + "; " + PH + "; " + OG + "; " + PP,
     "Aqualon 7HF; 7H3SF; 7HOF; 9M31F; 12M31P; 7MF; 7M8SF; 9M8F; 7LF; 7L2P; Blanose 7H4XF; 9H4XF; 7M31F; 9M20F; 12M8P; 7M1F; 7LP; Bondwell; Aquasorb A200; A380; A500; A800"),
 ash(AP, "10016-20-3", "alpha-Cyclodextrin", [], "Carrier that improves solubility and stability of drugs and flavors.", PH + "; " + FF, "Cavamax W6"),
 ash(AP, "7585-39-9", "beta-Cyclodextrin", [], "Carrier that improves solubility and stability of drugs and flavors.", PH + "; " + FF, "Cavamax W7"),
 ash(AP, "17465-86-0", "gamma-Cyclodextrin", [], "Carrier that improves solubility and stability of drugs and flavors.", PH + "; " + FF, "Cavamax W8"),
 ash(AP, "9003-39-8", "Povidone", ["PVP", "Polyvinylpyrrolidone"], "Binder and film former for tablets, hair styling and coatings.", PH + "; " + PC, "Plasdone K-12; K-17; K-25; K-29/32; K-90; C-12; C-17; C-30; PVP K series"),
 ash(AP, "25086-89-9", "Copovidone", ["PVP/VA copolymer"], "Tablet binder and film former.", PH + "; " + PC, "Plasdone S-630; PVP/VA"),
 ash(AP, "25249-54-1", "Crospovidone", ["PVPP", "Polyvinylpolypyrrolidone"], "Tablet disintegrant and beverage clarifier.", PH + "; " + FF, "Polyplasdone Ultra; XL; Ultra-102; XL-102; Polyclar"),
 ash(AP, "872-50-4", "N-Methyl-2-pyrrolidone", ["NMP"], "Solvent for coatings, electronics cleaning, battery electrodes and drug formulations.", EL + "; " + CO + "; " + PH, "Pharmasolve; m-pyrol"),
 ash(AR, "109-99-9", "Tetrahydrofuran", ["THF"], "Solvent and raw material for spandex fiber and PVC coatings.", CI + "; " + PL, "THF"),
 ash(AR, "96-48-0", "gamma-Butyrolactone", ["GBL"], "Solvent and raw material for pyrrolidones.", CI + "; " + EL, "BLO"),
 ash(AR, "616-45-5", "2-Pyrrolidone", [], "Solvent and raw material for vinylpyrrolidone.", CI, "2-pyrol"),
 ash(AR, "3445-11-2", "N-(2-Hydroxyethyl)-2-pyrrolidone", ["HEP"], "Solvent for coatings and cleaners.", CO + "; " + CL, "HEP solvent"),
 ash(AR, "6837-24-7", "N-Cyclohexyl-2-pyrrolidone", ["CHP"], "Solvent for photoresist stripping and textile dyeing.", EL + "; " + TX, "CHP solvent"),
 ash(AR, "88-12-0", "N-Vinyl-2-pyrrolidone", ["NVP", "Vinylpyrrolidone"], "Monomer for PVP and UV-cured coatings.", CI + "; " + CO, "v-pyrol"),
 ash(AR, "2235-00-9", "N-Vinylcaprolactam", ["NVC"], "Monomer for UV-cured inks and gas hydrate inhibitors.", CO + "; " + OG, "v-cap"),
 ash(AR, "765-12-8", "Triethylene glycol divinyl ether", ["DVE-3"], "Reactive diluent for UV-cured coatings.", CO, "rapi-cure DVE-3"),
 ash(AR, "2687-94-7", "N-Octyl-2-pyrrolidone", ["NOP"], "Low-foam wetting agent for cleaners and agricultural sprays.", CL + "; " + AG, "surfadone LP-100"),
 ash(AR, "2687-96-9", "N-Dodecyl-2-pyrrolidone", [], "Wetting agent and surfactant booster.", CL, "surfadone LP-300"),
 ash(AR, "9011-16-9", "Methyl vinyl ether-maleic anhydride copolymer", ["PVM/MA"], "Polymer for denture adhesives, toothpaste and hair care.", PC + "; " + PH, "Gantrez AN"),
])
MC = "https://www.m-chemical.co.jp/en/products/departments/mcc/spma/product/1216660_88837.html"
MEDESC = "Monomer for acrylic resins, coatings, adhesives and inks."
ME = [("80-62-6", "Methyl methacrylate", "MMA", "M"), ("97-63-2", "Ethyl methacrylate", "EMA", "E"), ("97-88-1", "n-Butyl methacrylate", "BMA", "B"),
      ("97-86-9", "Isobutyl methacrylate", "IBMA", "IB"), ("585-07-9", "tert-Butyl methacrylate", "TBMA", "TB"), ("688-84-6", "2-Ethylhexyl methacrylate", "EHMA", "EH"),
      ("142-90-5", "Lauryl methacrylate", "LMA", "L"), ("2495-37-6", "Benzyl methacrylate", "BZMA", "BZ"), ("3683-12-3", "2-Phenylethyl methacrylate", "PEMA", "PE"),
      ("7534-94-3", "Isobornyl methacrylate", "IBOMA", "IBX"), ("106-91-2", "Glycidyl methacrylate", "GMA", "G"), ("2455-24-5", "Tetrahydrofurfuryl methacrylate", "THFMA", "THF"),
      ("96-05-9", "Allyl methacrylate", "AMA", "A"), ("868-77-9", "2-Hydroxyethyl methacrylate", "HEMA", "HO; Methacrylic Ester HISS"), ("27813-02-1", "Hydroxypropyl methacrylate", "HPMA", "HP"),
      ("6976-93-8", "2-Methoxyethyl methacrylate", "MEMA", "MT"), ("2370-63-0", "2-Ethoxyethyl methacrylate", "EEMA", "ET"), ("97-90-5", "Ethylene glycol dimethacrylate", "EGDMA", "ED"),
      ("1189-08-8", "1,3-Butylene glycol dimethacrylate", "1,3-BDMA", "BD"), ("3290-92-4", "Trimethylolpropane trimethacrylate", "TMPTMA", "TMP"), ("352-87-4", "2,2,2-Trifluoroethyl methacrylate", "3FEMA", "3FE")]
write("company-grades-mitsubishi-methacrylates", "Mitsubishi Chemical methacrylic esters page (m-chemical.co.jp)", MC,
      "Mitsubishi Chemical names each ester but prints no CAS, so the CAS is the one for that chemical. The alkyl mixture (SL) and the glycerol dimethacrylate prototype are left out. No plant named.",
      [rec("Mitsubishi Chemical", "", "", "", MC, cas, nm, [ab], MEDESC, PL + "; " + CO, trade="Methacrylic Ester " + tr) for cas, nm, ab, tr in ME]
      + [rec("Mitsubishi Chemical", "", "", "", MC, "79-41-4", "Methacrylic acid", ["MAA"], "Monomer for acrylic polymers, coatings and water-treatment polymers.", PL + "; " + CO, trade="MAA")])
