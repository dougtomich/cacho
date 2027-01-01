#!/usr/bin/env python3
"""Dow, first batch (Dec 31 2026), hand-collected from dow.com.

Solvents from Dow's oxygenated solvents selection guide; monomers, amines and glycols from Dow
product pages. Facts only, in our own words, each record linked to the Dow page it came from
(licence key company-facts). Dow's pages don't name the plant, so "plant" starts as not stated;
tools/merge_sources.py fills it from EPA CDR / TRI where Dow reported the same chemical at a site.
Chemicals already in the Freeport source (MDI, propylene oxide, propylene glycol) are left out.
Writes data/sources/company-dow.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
GUIDE = "https://www.dow.com/documents/327/327-00001-01-dow-oxygenated-solvents-selection-guide.pdf"
PDP = "https://www.dow.com/en-us/pdp."

def rec(cas, name, desc, cat, url, trade="", syn=()):
    return {"cas": cas, "name": name, "synonyms": list(syn), "co": "Dow", "cc": "ZZ", "act": "Sells (catalog)",
            "plant": "Plant not stated", "trade": trade, "cat": cat, "desc": desc, "soldIn": "", "hs": "",
            "year": "2026", "url": url, "city": "", "region": ""}

COAT = "Coatings, inks and adhesives"
CLEAN = "Cleaning and home care"
INT = "Chemical intermediates"
R = []
GE = "Glycol ether solvent used in coatings, inks and cleaners."
for cas, name, trade, syn in [
        ("107-98-2", "1-Methoxypropan-2-ol", "DOWANOL PM", ["Propylene glycol methyl ether", "PGME", "Methoxypropanol"]),
        ("34590-94-8", "Dipropylene glycol methyl ether", "DOWANOL DPM", ["DPGME", "DPM"]),
        ("25498-49-1", "Tripropylene glycol methyl ether", "DOWANOL TPM", ["TPGME", "TPM"]),
        ("1569-01-3", "1-Propoxypropan-2-ol", "DOWANOL PnP", ["Propylene glycol n-propyl ether", "PnP"]),
        ("29911-27-1", "Dipropylene glycol n-propyl ether", "DOWANOL DPnP", ["DPnP"]),
        ("5131-66-8", "1-Butoxypropan-2-ol", "DOWANOL PnB", ["Propylene glycol n-butyl ether", "PnB"]),
        ("29911-28-2", "Dipropylene glycol n-butyl ether", "DOWANOL DPnB", ["DPnB"]),
        ("55934-93-5", "Tripropylene glycol n-butyl ether", "DOWANOL TPnB", ["TPnB"]),
        ("770-35-4", "1-Phenoxypropan-2-ol", "DOWANOL PPh", ["Propylene glycol phenyl ether", "PPh"]),
        ("111-77-3", "2-(2-Methoxyethoxy)ethanol", "Methyl CARBITOL", ["Diethylene glycol methyl ether", "DEGME"]),
        ("112-35-6", "Triethylene glycol monomethyl ether", "Methoxytriglycol", ["TEGME"]),
        ("111-90-0", "2-(2-Ethoxyethoxy)ethanol", "CARBITOL", ["Diethylene glycol ethyl ether", "DEGEE"]),
        ("112-50-5", "Triethylene glycol monoethyl ether", "Ethoxytriglycol", []),
        ("2807-30-9", "2-Propoxyethanol", "Propyl CELLOSOLVE", ["Ethylene glycol propyl ether"]),
        ("111-76-2", "2-Butoxyethanol", "Butyl CELLOSOLVE", ["Ethylene glycol butyl ether", "EGBE", "Butyl glycol"]),
        ("112-34-5", "2-(2-Butoxyethoxy)ethanol", "Butyl CARBITOL", ["Diethylene glycol butyl ether", "DEGBE", "Butyl diglycol"]),
        ("143-22-6", "Triethylene glycol monobutyl ether", "Butoxytriglycol", ["TEGBE"]),
        ("112-25-4", "2-Hexoxyethanol", "Hexyl CELLOSOLVE", ["Ethylene glycol hexyl ether"]),
        ("112-59-4", "2-(2-Hexoxyethoxy)ethanol", "Hexyl CARBITOL", ["Diethylene glycol hexyl ether"]),
        ("122-99-6", "2-Phenoxyethanol", "DOWANOL EPh", ["Ethylene glycol phenyl ether", "Phenoxyethanol"]),
        ("104-68-7", "2-(2-Phenoxyethoxy)ethanol", "DOWANOL DiEPh", ["Diethylene glycol phenyl ether"])]:
    R.append(rec(cas, name, GE, COAT + "; " + CLEAN, GUIDE, trade, [trade] + syn))
for cas, name, trade, syn, desc in [
        ("108-65-6", "1-Methoxypropan-2-yl acetate", "DOWANOL PMA", ["Propylene glycol methyl ether acetate", "PGMEA", "PMA"], "Glycol ether acetate solvent used in coatings, inks and electronics."),
        ("88917-22-0", "Dipropylene glycol methyl ether acetate", "DOWANOL DPMA", ["DPMA"], "Slow-evaporating glycol ether acetate solvent for coatings and inks."),
        ("623-84-7", "Propane-1,2-diyl diacetate", "DOWANOL PGDA", ["Propylene glycol diacetate", "PGDA"], "Ester solvent used in coatings, inks and cleaners."),
        ("111109-77-4", "Dipropylene glycol dimethyl ether", "PROGLYDE DMM", ["DMM"], "Glycol diether solvent used in polyurethane coatings and inks."),
        ("123-86-4", "Butyl acetate", "", ["n-Butyl acetate"], "Ester solvent used in paints, lacquers and inks."),
        ("110-19-0", "2-Methylpropyl acetate", "", ["Isobutyl acetate"], "Ester solvent used in coatings and inks."),
        ("108-21-4", "Propan-2-yl acetate", "", ["Isopropyl acetate"], "Fast-evaporating ester solvent for coatings, inks and extraction."),
        ("109-60-4", "Propyl acetate", "", ["n-Propyl acetate"], "Fast-evaporating ester solvent used in printing inks and coatings."),
        ("590-01-2", "Butyl propanoate", "UCAR n-Butyl Propionate", ["n-Butyl propionate"], "Ester solvent used in high-solids coatings."),
        ("763-69-9", "Ethyl 3-ethoxypropanoate", "UCAR Ester EEP", ["EEP"], "Slow-evaporating ester solvent for coatings."),
        ("25265-77-4", "2,2,4-Trimethyl-1,3-pentanediol monoisobutyrate", "UCAR Filmer IBT", ["Texanol-type coalescent", "TMPD monoisobutyrate"], "Coalescing agent that helps latex paint form a film."),
        ("624-54-4", "Pentyl propanoate", "UCAR n-Pentyl Propionate", ["n-Pentyl propionate"], "Ester solvent used in coatings."),
        ("106-36-5", "Propyl propanoate", "UCAR n-Propyl Propionate", ["n-Propyl propionate"], "Ester solvent used in coatings and inks.")]:
    R.append(rec(cas, name, desc, COAT, GUIDE, trade, ([trade] if trade else []) + syn))
for cas, name, syn, desc, cat in [
        ("71-36-3", "Butan-1-ol", ["n-Butanol", "Butyl alcohol"], "Alcohol used as a solvent and to make butyl acrylate, butyl acetate and glycol ethers.", INT + "; " + COAT),
        ("104-76-7", "2-Ethylhexan-1-ol", ["2-Ethylhexanol", "2-EH"], "Alcohol used to make plasticizers and 2-ethylhexyl acrylate.", INT + "; Plastics and polymers"),
        ("78-83-1", "2-Methylpropan-1-ol", ["Isobutanol", "Isobutyl alcohol"], "Alcohol used as a solvent and to make isobutyl esters.", INT + "; " + COAT),
        ("137-32-6", "2-Methylbutan-1-ol", ["2-Methyl butanol", "Active amyl alcohol"], "Alcohol used as a solvent and intermediate.", INT),
        ("71-41-0", "Pentan-1-ol", ["n-Pentanol", "n-Amyl alcohol"], "Alcohol used as a solvent and to make esters.", INT),
        ("71-23-8", "Propan-1-ol", ["n-Propanol", "Propyl alcohol"], "Alcohol solvent used in printing inks and to make propyl acetate.", INT + "; " + COAT),
        ("79-09-4", "Propanoic acid", ["Propionic acid"], "Carboxylic acid used as a grain and feed preservative and to make propionate esters.", INT + "; Food and feed; Agriculture"),
        ("109-52-4", "Pentanoic acid", ["Valeric acid"], "Carboxylic acid used to make lubricant esters and flavors.", INT),
        ("149-57-5", "2-Ethylhexanoic acid", ["2-EHA acid", "Octoic acid"], "Carboxylic acid used to make metal driers for paint and lubricant esters.", INT + "; " + COAT)]:
    R.append(rec(cas, name, desc, cat, GUIDE, "", syn))
# Monomers, amines and glycols (Dow product pages)
for cas, name, page, syn, desc, cat in [
        ("79-10-7", "Prop-2-enoic acid", "glacial-acrylic-acid-gaa.133200z.html", ["Acrylic acid", "Glacial acrylic acid", "GAA"],
         "Monomer used to make superabsorbent polymers, water-treatment polymers, paints and adhesives.", "Plastics and polymers; Water treatment; " + COAT),
        ("79-41-4", "2-Methylprop-2-enoic acid", "glacial-methacrylic-acid-gmaa.154293z.html", ["Methacrylic acid", "GMAA"],
         "Monomer used in acrylic resins, coatings and adhesives.", "Plastics and polymers; " + COAT),
        ("80-62-6", "Methyl 2-methylprop-2-enoate", "methyl-methacrylate-mma.154299z.html", ["Methyl methacrylate", "MMA"],
         "Monomer used to make acrylic sheet (PMMA), coatings and resins.", "Plastics and polymers; " + COAT),
        ("141-32-2", "Butyl prop-2-enoate", "butyl-acrylate-ba.184012z.html", ["Butyl acrylate", "n-Butyl acrylate", "BA"],
         "Monomer used in acrylic latex paints, adhesives and textile finishes.", "Plastics and polymers; " + COAT),
        ("103-11-7", "2-Ethylhexyl prop-2-enoate", "2-ethylhexyl-acrylate-2-eha.185820z.html", ["2-Ethylhexyl acrylate", "2-EHA"],
         "Monomer used in pressure-sensitive adhesives and coatings.", "Plastics and polymers; " + COAT),
        ("141-43-5", "2-Aminoethanol", "monoethanolamine-mea-lfg-90.18321z.html", ["Monoethanolamine", "MEA", "Ethanolamine"],
         "Amine used to scrub CO2 and H2S from gas and to make surfactants and chemicals.", "Oil and gas; " + INT + "; " + CLEAN),
        ("111-42-2", "2,2'-Iminodiethanol", "diethanolamine-dea-lfg-85.88356z.html", ["Diethanolamine", "DEA"],
         "Amine used in gas treating, surfactants and metalworking fluids.", "Oil and gas; " + INT + "; " + CLEAN),
        ("102-71-6", "2,2',2''-Nitrilotriethanol", "triethanolamine-tea-lfg-85.85683z.html", ["Triethanolamine", "TEA"],
         "Amine used in cement grinding aids, personal care, cleaners and metalworking fluids.", "Construction; Personal care; " + CLEAN),
        ("78-96-6", "1-Aminopropan-2-ol", "monoisopropanolamine%20(mipa).55898z.html", ["Monoisopropanolamine", "MIPA", "Isopropanolamine"],
         "Amine used in metalworking fluids, coatings and surfactants.", INT + "; " + COAT),
        ("107-15-3", "Ethane-1,2-diamine", "ethylenediamine-eda.87918z.html", ["Ethylenediamine", "EDA"],
         "Amine used to make chelating agents (EDTA), fungicides and epoxy curing agents.", INT + "; Agriculture"),
        ("111-40-0", "N-(2-Aminoethyl)ethane-1,2-diamine", "diethylenetriamine-deta.38468z.html", ["Diethylenetriamine", "DETA"],
         "Amine used in epoxy curing agents, paper wet-strength resins and fuel additives.", INT + "; " + COAT + "; Pulp and paper"),
        ("140-31-8", "2-(Piperazin-1-yl)ethan-1-amine", "aminoethylpiperazine-hp.87917z.html", ["Aminoethylpiperazine", "AEP"],
         "Amine used as an epoxy curing agent and in asphalt additives.", COAT + "; Construction"),
        ("110-85-0", "Piperazine", "piperazine-68-aq.85627z.html", ["Piperazine 68% AQ"],
         "Amine used in gas treating and to make drugs and polymers.", "Oil and gas; Pharmaceuticals; " + INT),
        ("112-27-6", "2,2'-[Ethane-1,2-diylbis(oxy)]diethanol", "triethylene-glycol-teg.86329z.html", ["Triethylene glycol", "TEG"],
         "Glycol used to dry natural gas and to make plasticizers and resins.", "Oil and gas; " + INT)]:
    R.append(rec(cas, name, desc, cat, PDP + page, "", syn))
# Batch 2 (Dec 31, Doug: "more from current ones"): chelants, PRIMENE amines, specialty
# monomers and isopropanolamines, each from its Dow product page. Plants filled from EPA CDR.
D = "https://www.dow.com/en-us/pdp."
for cas, name, page, trade, syn, desc, cat in [
        ("60-00-4", "Ethylenediaminetetraacetic acid", "versene-acid-chelating-agent.90758z.html", "VERSENE Acid", ["EDTA", "Edetic acid"],
         "Chelating agent that binds metal ions in cleaners, water treatment and pulp bleaching.", CLEAN + "; Water treatment; Pulp and paper"),
        ("64-02-8", "Tetrasodium ethylenediaminetetraacetate", "versene-100.90684z.html", "VERSENE 100", ["Tetrasodium EDTA", "Na4EDTA", "EDTA tetrasodium salt"],
         "Liquid chelating agent used in detergents, water treatment, textiles and personal care.", CLEAN + "; Water treatment; Textiles; Personal care"),
        ("139-33-3", "Disodium ethylenediaminetetraacetate", "versene-na2-crystals-chelating-agent.9918z.html", "VERSENE NA2 Crystals", ["Disodium EDTA", "Na2EDTA"],
         "Dry chelating agent used in personal care, food, pharmaceuticals and dry cleaners.", "Personal care; Food and feed; Pharmaceuticals"),
        ("5964-35-2", "Tetrapotassium ethylenediaminetetraacetate", "versene-k4edta-chelating-agent.80346z.html", "VERSENE K4EDTA", ["Tetrapotassium EDTA", "K4EDTA"],
         "Chelating agent used where potassium is preferred, such as in liquid cleaners and agriculture.", CLEAN + "; Agriculture"),
        ("62-33-9", "Calcium disodium ethylenediaminetetraacetate", "versene-ca-chelating-agent.90789z.html", "VERSENE CA", ["Calcium disodium EDTA", "Edetate calcium disodium"],
         "Food-grade chelating agent that protects colour and flavour in foods and drinks.", "Food and feed"),
        ("68955-53-3", "Amines, C12-14-tert-alkyl", "primene-81-r-amine.175629z.html", "PRIMENE 81-R", ["tert-Alkyl primary amines C12-14"],
         "Branched primary amine used in fuel and lubricant additives, metalworking fluids and oilfield chemicals.", "Oil and gas; " + INT),
        ("68955-54-4", "Amines, C16-22-tert-alkyl", "primene-jm-t-amine.175632z.html", "PRIMENE JM-T", ["tert-Alkyl primary amines C16-22"],
         "Branched primary amine used in lubricant additives and as a chemical intermediate.", "Oil and gas; " + INT),
        ("107-45-9", "2,4,4-Trimethylpentan-2-amine", "primene-toa-amine.175637z.html", "PRIMENE TOA", ["tert-Octylamine", "TOA"],
         "Primary amine used to make rubber chemicals, light stabilizers and agrochemicals.", INT + "; Rubber; Agriculture"),
        ("80-52-4", "1,8-Diamino-p-menthane", "primene-md-amine.175633z.html", "PRIMENE MD", ["Menthane diamine"],
         "Diamine used as an epoxy curing agent and polyurethane intermediate.", COAT + "; " + INT),
        ("818-61-1", "2-Hydroxyethyl prop-2-enoate", "rocryl-420-hydroxyethyl-acrylate-hea.202524z.html", "ROCRYL 420", ["Hydroxyethyl acrylate", "HEA"],
         "Hydroxy monomer used in coatings, adhesives and UV-curing resins.", COAT + "; Plastics and polymers"),
        ("868-77-9", "2-Hydroxyethyl 2-methylprop-2-enoate", "rocryl-400-hydroxyethyl-methacrylate-hema.154347z.html", "ROCRYL 400", ["Hydroxyethyl methacrylate", "HEMA"],
         "Hydroxy monomer used in automotive coatings, dental materials and contact lenses.", COAT + "; Plastics and polymers"),
        ("106-91-2", "Oxiran-2-ylmethyl 2-methylprop-2-enoate", "glycidyl-methacrylate-gma.21187z.html", "", ["Glycidyl methacrylate", "GMA"],
         "Monomer used in powder coatings and to modify plastics and adhesives.", COAT + "; Plastics and polymers"),
        ("122-20-3", "1,1',1''-Nitrilotripropan-2-ol", "triisopropanolamine-tipa.87869z.html", "", ["Triisopropanolamine", "TIPA"],
         "Amine used as a cement grinding aid and in metalworking fluids and coatings.", "Construction; " + COAT),
        ("110-97-4", "1,1'-Iminodipropan-2-ol", "diisopropanolamine-dipa.21326z.html", "", ["Diisopropanolamine", "DIPA"],
         "Amine used in gas treating, metalworking fluids and personal care.", "Oil and gas; Personal care"),
        ("105-59-9", "2,2'-(Methylimino)diethanol", "methyldiethanolamine-mdea-high-purity-gt-grade.85613z.html", "", ["Methyldiethanolamine", "MDEA"],
         "Amine used to remove H2S and CO2 from natural gas and refinery streams.", "Oil and gas")]:
    R.append(rec(cas, name, desc, cat, D + page, trade, ([trade] if trade else []) + syn))
# Batch 3 (Dec 31): Dow location pages. Texas City names aldehydes, organic acids and vinyl acetate;
# Seadrift names polyethylene, glycols and oxide derivatives. Group names map to the CAS Dow
# (Union Carbide) reported to EPA CDR 2024 at Texas City (plantNote says so). Seadrift oxide
# derivatives are left out (no CAS tied to the site).
TXC = ("Dow Texas City Operations", "Texas City", "TX", "https://corporate.dow.com/en-us/locations/texas-city.html")
SEA = ("Dow Seadrift Operations", "Seadrift", "TX", "https://corporate.dow.com/en-us/locations/seadrift.html")
def site_rec(cas, name, syn, desc, cat, p, note=""):
    site, city, st, url = p
    r = rec(cas, name, desc, cat, url, "", syn)
    r.update({"cc": "US", "act": "Manufacture", "site": site, "city": city, "region": st, "plant": f"{site}, {city}, {st}"})
    if note:
        r["plantNote"] = note
    return r
ALD = "Dow's Texas City page names aldehydes; this CAS is one Dow (Union Carbide) reported to EPA CDR 2024 there."
ACI = "Dow's Texas City page names organic acids; this CAS is one Dow (Union Carbide) reported to EPA CDR 2024 there."
for cas, name, syn, desc, note in [
    ("108-05-4", "Ethenyl acetate", ["Vinyl acetate monomer", "VAM", "Vinyl acetate"], "Monomer used to make polyvinyl acetate and EVA for adhesives, paints and films.", ""),
    ("123-38-6", "Propanal", ["Propionaldehyde"], "Aldehyde used to make propanol, propionic acid and plasticizers.", ALD),
    ("123-72-8", "Butanal", ["n-Butyraldehyde", "Butyraldehyde"], "Aldehyde used to make butanol, 2-ethylhexanol and PVB resin.", ALD),
    ("78-84-2", "2-Methylpropanal", ["Isobutyraldehyde"], "Aldehyde used to make isobutanol, neopentyl glycol and coatings solvents.", ALD),
    ("110-62-3", "Pentanal", ["Valeraldehyde"], "Aldehyde used to make pentanoic acid and flavours.", ALD),
    ("79-09-4", "Propanoic acid", ["Propionic acid"], "Acid used as a grain and feed preservative and to make herbicides and esters.", ACI),
    ("109-52-4", "Pentanoic acid", ["Valeric acid"], "Acid used to make synthetic lubricant esters and flavours.", ACI),
    ("149-57-5", "2-Ethylhexanoic acid", ["2-EHA acid", "Octoic acid"], "Acid used to make metal driers for paints, PVC stabilizers and lubricant esters.", ACI)]:
    R.append(site_rec(cas, name, syn, desc, INT + "; " + COAT, TXC, note))
R.append(site_rec("9002-88-4", "Polyethylene", ["PE", "LDPE", "HDPE", "LLDPE"], "Plastic used in wire and cable, film, containers and molded goods.", "Plastics and polymers", SEA))
R.append(site_rec("107-21-1", "Ethane-1,2-diol", ["Ethylene glycol", "MEG"], "Glycol used in antifreeze and to make polyester fibre and PET bottles.", INT + "; Textiles; Plastics and polymers", SEA,
                  "Dow's Seadrift page names glycols for antifreeze, polyester and bottles, which is ethylene glycol."))
DPK = ("Dow Deer Park Operations", "Deer Park", "TX", "https://corporate.dow.com/en-us/locations/deer-park.html")
ACR = "Dow's Deer Park page names various acrylates; this CAS is one Dow reported to EPA CDR 2024 there."
R.append(site_rec("140-88-5", "Ethyl prop-2-enoate", ["Ethyl acrylate", "EA"], "Acrylic monomer used in paints, adhesives, textiles and acrylic fibres.", COAT + "; Textiles; Plastics and polymers", DPK, ACR))
R.append(site_rec("97-88-1", "Butyl 2-methylprop-2-enoate", ["Butyl methacrylate", "BMA"], "Methacrylic monomer used in coatings, adhesives and acrylic resins.", COAT + "; Plastics and polymers", DPK, ACR))
src = {"source": {"id": "company-dow", "name": "Dow website (products and solvent guide)", "url": "https://www.dow.com/en-us/product-and-brand-index-catalog.html",
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
       "note": "Oxygenated solvents, acrylic and specialty monomers, ethanolamines, isopropanolamines, ethyleneamines, glycols, VERSENE chelants, PRIMENE amines."}, "records": R}
(ROOT / "data/sources/company-dow.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
