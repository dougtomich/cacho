#!/usr/bin/env python3
"""BASF, first batch (Dec 31 2026), hand-collected from basf.com and chemicals.basf.com.

Acrylic and methacrylic monomers from BASF's monomer brochure (03/2026); intermediates (diols,
acids, butanediol family, specialty amines) from BASF's investor factbook page for its
Intermediates division; MDI and aniline from BASF's Nov 2026 Geismar release; dinitrotoluene
from the North Geismar site fact sheet; ammonium sulfate and polyamide 6 from the Freeport
site fact sheet. Facts only, in our own words, each record linked to the BASF page it came
from (licence key company-facts). Where the BASF page names the plant, the record carries it;
otherwise "Plant not stated" and tools/merge_sources.py fills it from EPA CDR / TRI.
Ammonia at Freeport is already in the Freeport source and is left out here.
Writes data/sources/company-basf.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
MONO = "https://chemicals.basf.com/dam/jcr:02a25c59-a4ec-4f40-8a12-70d0d93dcb70/202603_Acrylic%20%20Methacrylic%20Monomers%20from%20BASF.pdf"
FACT = "https://www.basf.com/global/en/investors/calendar-and-publications/factbook/segments/chemicals/intermediates.html"
MDI = "https://www.basf.com/us/en/media/news-releases/2026/11/P-US-26-44"
NGEIS = "https://basf.com/dam/jcr:bd113cec-77d5-40d8-a454-c01cb58b2cd1/basf/www/us/documents/en/fact-sheets/North-Geismar-LA-SiteFactSheet-Jan2025.pdf"
FREE = "https://www.basf.com/dam/jcr:0cabd17a-443f-3bf3-9cd0-8dfe2c6886b5/basf/www/us/documents/en/fact-sheets/Freeport-TX-SiteFactSheet.pdf"

def rec(cas, name, desc, cat, url, trade="", syn=(), plant=None):
    r = {"cas": cas, "name": name, "synonyms": list(syn), "co": "BASF", "cc": "ZZ", "act": "Sells (catalog)",
         "plant": "Plant not stated", "trade": trade, "cat": cat, "desc": desc, "soldIn": "", "hs": "",
         "year": "2026", "url": url, "city": "", "region": ""}
    if plant:  # (site, city, state) as the BASF page states it
        r.update({"act": "Manufacture", "cc": "US", "site": plant[0], "city": plant[1], "region": plant[2],
                  "plant": f"{plant[0]}, {plant[1]}, {plant[2]}"})
    return r

COAT, INT, PLAS = "Coatings, inks and adhesives", "Chemical intermediates", "Plastics and polymers"
CLEAN = "Cleaning and home care"
R = []
MON = "Monomer used in acrylic resins, paints, adhesives and coatings."
for cas, name, abbr, syn, desc in [
        ("141-32-2", "Butyl prop-2-enoate", "BA", ["n-Butyl acrylate", "Butyl acrylate"], "Monomer used in acrylic latex paints, adhesives and sealants."),
        ("103-11-7", "2-Ethylhexyl prop-2-enoate", "2-EHA", ["2-Ethylhexyl acrylate"], "Monomer used in pressure-sensitive adhesives and coatings."),
        ("140-88-5", "Ethyl prop-2-enoate", "EA", ["Ethyl acrylate"], MON),
        ("96-33-3", "Methyl prop-2-enoate", "MA", ["Methyl acrylate"], "Monomer used in acrylic fibres, resins and coatings."),
        ("106-63-8", "2-Methylpropyl prop-2-enoate", "IBA", ["Isobutyl acrylate", "iso-Butyl acrylate"], MON),
        ("1663-39-4", "tert-Butyl prop-2-enoate", "TBA", ["tert-Butyl acrylate"], "Monomer used in coatings and resins that need hardness and weather resistance."),
        ("42928-85-8", "Octan-2-yl prop-2-enoate", "2-OA", ["2-Octyl acrylate"], "Partly bio-based monomer used in pressure-sensitive adhesives and coatings."),
        ("1330-61-6", "Isodecyl prop-2-enoate", "IDA F", ["Isodecyl acrylate"], "Long-chain monomer that adds flexibility to adhesives and coatings."),
        ("1473386-36-5", "Heptadecyl prop-2-enoate", "C17A", ["Heptadecyl acrylate"], "Long-chain monomer used in adhesives and coatings."),
        ("2156-97-0", "Dodecyl prop-2-enoate", "LA 12 F", ["Lauryl acrylate"], "Long-chain monomer used in adhesives, coatings and oil additives."),
        ("4813-57-4", "Octadecyl prop-2-enoate", "SA 18", ["Stearyl acrylate"], "Long-chain monomer used in coatings, adhesives and oil additives."),
        ("18299-85-9", "Docosyl prop-2-enoate", "BEA 22 F", ["Behenyl acrylate"], "Long-chain monomer used in oil additives and coatings."),
        ("79-10-7", "Prop-2-enoic acid", "GAA", ["Acrylic acid", "Glacial acrylic acid"], "Monomer used to make superabsorbent polymers, acrylate esters, paints and adhesives."),
        ("79-41-4", "2-Methylprop-2-enoic acid", "MAA", ["Methacrylic acid"], "Monomer used in acrylic resins, coatings and adhesives."),
        ("585-07-9", "tert-Butyl 2-methylprop-2-enoate", "TBMA", ["tert-Butyl methacrylate"], "Monomer used in hard, weather-resistant coatings."),
        ("101-43-9", "Cyclohexyl 2-methylprop-2-enoate", "CHMA", ["Cyclohexyl methacrylate"], "Monomer used in coatings, inks and optical resins."),
        ("688-84-6", "2-Ethylhexyl 2-methylprop-2-enoate", "2-EHMA F", ["2-Ethylhexyl methacrylate"], "Monomer used in coatings, adhesives and oil additives."),
        ("29964-84-9", "Isodecyl 2-methylprop-2-enoate", "IDMA", ["Isodecyl methacrylate"], "Monomer used in coatings, adhesives and oil additives."),
        ("85736-97-6", "Isotridecyl 2-methylprop-2-enoate", "C13MA", ["Isotridecyl methacrylate"], "Long-chain monomer used in oil additives and coatings."),
        ("32360-05-7", "Octadecyl 2-methylprop-2-enoate", "SMA 18 F", ["Stearyl methacrylate"], "Long-chain monomer used in oil additives and coatings."),
        ("26915-72-0", "Methoxy polyethylene glycol methacrylate", "MPEGMA 2000", ["MPEG methacrylate"], "Monomer used to make concrete superplasticizers and dispersants."),
        ("2478-10-6", "4-Hydroxybutyl prop-2-enoate", "4-HBA", ["4-Hydroxybutyl acrylate"], "Hydroxy monomer used in coatings and adhesives that cure with isocyanates."),
        ("86261-90-7", "Ureido methacrylate", "UMA 25%", ["UMA"], "Adhesion-promoting monomer for latex paints, sold as a solution in methyl methacrylate."),
        ("12542-30-2", "Dihydrodicyclopentadienyl prop-2-enoate", "DCPA", ["Dicyclopentenyl acrylate"], "Monomer used in coatings, inks and UV-curing resins.")]:
    cat = PLAS + "; " + COAT + ("; Oil and gas" if "oil additives" in desc else "") + ("; Construction" if "concrete" in desc else "")
    R.append(rec(cas, name, desc, cat, MONO, abbr, [abbr] + syn))
for cas, name, trade, syn, desc, cat in [
        ("126-30-7", "2,2-Dimethylpropane-1,3-diol", "NEOL", ["Neopentyl glycol", "NPG"], "Diol used to make polyester resins for powder coatings and plastics.", COAT + "; " + PLAS),
        ("629-11-8", "Hexane-1,6-diol", "HDO", ["1,6-Hexanediol"], "Diol used in polyurethanes, polyester resins and coatings.", COAT + "; " + PLAS),
        ("64-18-6", "Formic acid", "", ["Methanoic acid"], "Acid used in animal feed preservation, leather, textiles and de-icing.", "Food and feed; Textiles; " + INT),
        ("79-09-4", "Propanoic acid", "", ["Propionic acid"], "Acid used to preserve grain, feed and food, and to make herbicides.", "Food and feed; Agriculture; " + INT),
        ("149-57-5", "2-Ethylhexanoic acid", "", ["2-EHA acid", "Octoic acid"], "Acid used to make paint driers, PVC stabilizers and lubricant esters.", COAT + "; " + INT),
        ("110-63-4", "Butane-1,4-diol", "", ["1,4-Butanediol", "BDO"], "Diol used to make THF, PolyTHF, polyurethanes and PBT plastic.", INT + "; " + PLAS),
        ("872-50-4", "1-Methylpyrrolidin-2-one", "", ["N-Methylpyrrolidone", "NMP"], "Solvent used in battery electrodes, electronics and coatings.", "Electronics; " + COAT),
        ("109-99-9", "Oxolane", "", ["Tetrahydrofuran", "THF"], "Solvent and raw material for PolyTHF and spandex fibres.", INT + "; Textiles"),
        ("25190-06-1", "Polytetrahydrofuran", "PolyTHF", ["Polytetramethylene ether glycol", "PTMEG"], "Polyether used to make spandex fibres and polyurethane elastomers.", "Textiles; " + PLAS),
        ("107-22-2", "Ethanedial", "", ["Glyoxal"], "Crosslinker used in textile finishing, paper coatings and oil field chemicals.", "Textiles; Pulp and paper; Oil and gas"),
        ("60-24-2", "2-Sulfanylethan-1-ol", "", ["2-Mercaptoethanol"], "Intermediate used in PVC stabilizers, agrochemicals and drugs.", INT + "; " + PLAS),
        ("603-35-0", "Triphenylphosphane", "", ["Triphenylphosphine", "TPP"], "Reagent and catalyst ligand used in vitamin and drug synthesis.", "Pharmaceuticals; " + INT),
        ("109-55-7", "N,N-Dimethylpropane-1,3-diamine", "", ["3-(Dimethylamino)propylamine", "DMAPA"], "Amine used to make mild surfactants for shampoos and as an epoxy hardener.", "Personal care; " + COAT)]:
    R.append(rec(cas, name, desc, cat, FACT, trade, ([trade] if trade else []) + syn))
R.append(rec("101-68-8", "4,4'-Methylenediphenyl diisocyanate", "Isocyanate used to make polyurethane foam insulation, adhesives and coatings.",
             "Plastics and polymers; Construction; " + COAT, MDI, "", ["MDI", "Methylene diphenyl diisocyanate"], ("BASF Geismar site", "Geismar", "LA")))
R.append(rec("62-53-3", "Aniline", "Amine used to make MDI, rubber chemicals, dyes and farm chemicals.",
             INT + "; Rubber; Agriculture", MDI, "", ["Benzenamine", "Aminobenzene"], ("BASF Geismar site", "Geismar", "LA")))
R.append(rec("25321-14-6", "Dinitrotoluene", "Intermediate used to make TDI for flexible polyurethane foam.",
             INT + "; " + PLAS, NGEIS, "", ["DNT"], ("BASF North Geismar site", "Geismar", "LA")))
R.append(rec("7783-20-2", "Ammonium sulfate", "Nitrogen and sulfur fertilizer, made as a co-product of nylon 6 production.",
             "Agriculture", FREE, "", ["Diammonium sulfate"], ("BASF Freeport site", "Freeport", "TX")))
R.append(rec("25038-54-4", "Polyamide 6", "Nylon used for carpet and apparel fibre, food packaging film and light car parts.",
             PLAS + "; Textiles", FREE, "", ["Nylon 6", "PA6", "Polycaprolactam"], ("BASF Freeport site", "Freeport", "TX")))
# Batch 2 (Dec 31, Doug: "more from current ones"): Geismar products from the March 2026 site fact
# sheet and Freeport products from BASF's Freeport Verbund sheet, both naming the plant; oxo
# alcohols and aldehydes from BASF's alcohols page (no site named, so EPA CDR fills the plant).
GS = "https://www.basf.com/dam/jcr:aa094e94-a3d8-3b4f-8c0f-95d50469d0a2/Geismar-LA-SiteFactSheet-March2026.pdf"
FV = "https://www.basf.com/dam/jcr:cf703176-cac4-31ad-9341-9445ddd06fd0/basf/www/global/documents/en/about-us/strategy-and-organization/verbund/BASF_Freeport.pdf"
ALC = "https://chemicals.basf.com/global/en/Petrochemicals/alcohols-glycol_ethers-and-solvents/products/alcohols-and-aldehydes"
R = [r for r in R if not (r["cas"] == "25190-06-1" and r["url"] == FACT)]  # PolyTHF: the Geismar sheet names the plant
GEI, FRE = ("BASF Geismar site", "Geismar", "LA"), ("BASF Freeport site", "Freeport", "TX")
GN = {"mea": "BASF's sheet says methylamines; this CAS is one BASF reported to EPA CDR 2024 at Geismar.",
      "aea": "BASF's sheet says alkylethanolamines; this CAS is one BASF reported to EPA CDR 2024 at Geismar.",
      "spa": "BASF's sheet says specialty amines; this CAS is one BASF reported to EPA CDR 2024 at Geismar.",
      "but": "BASF's sheet says butanols.", "hyd": "BASF's sheet says hydroxylamine, a caprolactam raw material; this is the salt BASF reported to EPA CDR 2024 at Freeport."}
for cas, name, syn, desc, cat, url, plant, note in [
        ("75-21-8", "Oxirane", ["Ethylene oxide", "EO"], "Intermediate used to make glycols, surfactants and polyols.", INT, GS, GEI, ""),
        ("107-21-1", "Ethane-1,2-diol", ["Ethylene glycol", "MEG"], "Glycol used in antifreeze, polyester fibre and polyurethane foam.", INT + "; Textiles", GS, GEI, ""),
        ("584-84-9", "2,4-Diisocyanato-1-methylbenzene", ["Toluene diisocyanate", "TDI", "Toluene 2,4-diisocyanate"], "Isocyanate used to make flexible foam for furniture, bedding and car seats.", PLAS, GS, GEI, ""),
        ("7647-01-0", "Hydrochloric acid", ["Muriatic acid", "HCl"], "Acid used in chemical making, steel pickling and oil well acidizing.", "Mining and metals; Oil and gas; " + INT, GS, GEI, ""),
        ("96-48-0", "Oxolan-2-one", ["gamma-Butyrolactone", "GBL"], "Solvent and intermediate for pyrrolidones, crop chemicals and electronics.", INT + "; Electronics; Agriculture", GS, GEI, ""),
        ("616-45-5", "Pyrrolidin-2-one", ["2-Pyrrolidone"], "Intermediate used in pharmaceuticals and crop protection chemicals.", "Pharmaceuticals; Agriculture; " + INT, GS, GEI, ""),
        ("88-12-0", "1-Ethenylpyrrolidin-2-one", ["N-Vinylpyrrolidone", "NVP"], "Monomer used to make PVP and in adhesives, inks and UV coatings.", PLAS + "; " + COAT, GS, GEI, ""),
        ("9003-39-8", "Polyvinylpyrrolidone", ["PVP", "Povidone"], "Polymer used in pharmaceuticals, hair care and adhesives; its iodine complex is a disinfectant.", "Pharmaceuticals; Personal care; " + COAT, GS, GEI, ""),
        ("74-86-2", "Ethyne", ["Acetylene"], "Feedstock for butanediol and a fuel gas for cutting and welding.", INT, GS, GEI, ""),
        ("74-89-5", "Methanamine", ["Monomethylamine", "MMA"], "Amine used to make agrochemicals, pharmaceuticals and solvents.", INT + "; Agriculture", GS, GEI, "mea"),
        ("124-40-3", "N-Methylmethanamine", ["Dimethylamine", "DMA"], "Amine used to make DMF, surfactants, agrochemicals and water treatment chemicals.", INT + "; Agriculture; Water treatment", GS, GEI, "mea"),
        ("75-50-3", "N,N-Dimethylmethanamine", ["Trimethylamine", "TMA"], "Amine used to make choline for animal feed and quaternary ammonium compounds.", "Food and feed; " + INT, GS, GEI, "mea"),
        ("108-01-0", "2-(Dimethylamino)ethanol", ["Dimethylethanolamine", "DMEA", "DMAE"], "Amine used in water treatment, coatings and polyurethane catalysts.", "Water treatment; " + COAT, GS, GEI, "aea"),
        ("105-59-9", "2,2'-(Methylimino)diethanol", ["Methyldiethanolamine", "MDEA"], "Amine used to remove H2S and CO2 from natural gas.", "Oil and gas", GS, GEI, "aea"),
        ("109-02-4", "4-Methylmorpholine", ["N-Methylmorpholine", "NMM"], "Amine used as a polyurethane catalyst and in pharmaceutical synthesis.", PLAS + "; Pharmaceuticals", GS, GEI, "spa"),
        ("3033-62-3", "Bis(2-dimethylaminoethyl) ether", ["BDMAEE"], "Amine catalyst used to make polyurethane foam.", PLAS, GS, GEI, "spa"),
        ("75-64-9", "2-Methylpropan-2-amine", ["tert-Butylamine"], "Amine used to make rubber accelerators and herbicides.", "Rubber; Agriculture", GS, GEI, "spa"),
        ("25190-06-1", "Polytetrahydrofuran", ["PolyTHF", "PTMEG"], "Polyether used to make spandex fibres and engineering plastics.", "Textiles; " + PLAS, GS, GEI, ""),
        ("105-60-2", "Azepan-2-one", ["Caprolactam"], "Monomer used to make nylon 6 for fibre, carpet and plastics.", PLAS + "; Textiles", FV, FRE, ""),
        ("108-94-1", "Cyclohexanone", [], "Intermediate used to make caprolactam and adipic acid, and a solvent.", INT, FV, FRE, ""),
        ("10039-54-0", "Bis(hydroxylammonium) sulfate", ["Hydroxylamine sulfate"], "Caprolactam raw material, also used in photography and as a reducing agent.", INT, FV, FRE, "hyd"),
        ("71-36-3", "Butan-1-ol", ["n-Butanol", "1-Butanol"], "Solvent and raw material for acrylates, acetates and glycol ethers.", INT + "; " + COAT, FV, FRE, "but"),
        ("78-83-1", "2-Methylpropan-1-ol", ["Isobutanol", "i-Butanol"], "Solvent and raw material for coatings resins and acetates.", INT + "; " + COAT, FV, FRE, "but"),
        ("104-76-7", "2-Ethylhexan-1-ol", ["2-Ethylhexanol", "2-EH"], "Alcohol used to make plasticizers and 2-ethylhexyl acrylate.", INT + "; " + PLAS, FV, FRE, ""),
        ("502-44-3", "Oxepan-2-one", ["epsilon-Caprolactone", "Caprolactone"], "Monomer used in polyurethanes, coatings and biodegradable plastics.", PLAS + "; " + COAT, FV, FRE, ""),
        ("123-72-8", "Butanal", ["n-Butyraldehyde"], "Aldehyde used to make butanol, 2-ethylhexanol and PVB.", INT, ALC, None, ""),
        ("78-84-2", "2-Methylpropanal", ["i-Butyraldehyde", "Isobutyraldehyde"], "Aldehyde used to make isobutanol and neopentyl glycol.", INT, ALC, None, ""),
        ("10042-59-8", "2-Propylheptan-1-ol", ["Propylheptanol", "2-PH"], "Alcohol used to make plasticizers and surfactants.", INT + "; " + PLAS, ALC, None, ""),
        ("27458-92-0", "Isotridecanol", ["Isotridecyl alcohol"], "Alcohol used to make surfactants, plasticizers and lubricant esters.", INT + "; " + CLEAN, ALC, None, ""),
        ("71-41-0", "Pentan-1-ol", ["n-Pentanol", "Amyl alcohol"], "Solvent and intermediate for esters and flavours.", INT, ALC, None, ""),
        ("123-51-3", "3-Methylbutan-1-ol", ["Isoamyl alcohol", "3-Methyl-1-butanol"], "Solvent and intermediate for esters and flavours.", INT, ALC, None, ""),
        ("71-23-8", "Propan-1-ol", ["n-Propanol"], "Solvent used in printing inks, coatings and disinfectants.", COAT, ALC, None, "")]:
    R.append(rec(cas, name, desc, cat, url, "", syn, plant))
    if note:
        R[-1]["plantNote"] = GN[note]
# Batch 3 (Dec 31): BASF agricultural site fact sheets. Beaumont TX names dicamba and dimethenamid.
# Hannibal MO names brands only; each row is the brand's active ingredient (plantNote says so).
# Liberty Ultra is left out (its active ingredient form wasn't checked). Wyandotte names product
# groups only (polyurethanes, engineering plastics), so nothing is added there.
BMT = "https://www.basf.com/dam/jcr:b6f91d4e-fb3f-33fd-b654-7cf9f2291b47/basf/www/us/documents/en/fact-sheets/Beaumont-TX-SiteFactSheet.pdf"
HAN = "https://www.basf.com/dam/jcr:16773aca-8d79-3822-a277-d17f21231c08/basf/www/us/documents/en/fact-sheets/Hannibal-MO-SiteFactSheet.pdf"
AG = "Agriculture"
BP = ("BASF Beaumont Agricultural Products", "Beaumont", "TX")
HP = ("BASF Hannibal Site", "Hannibal", "MO")
R.append(rec("1918-00-9", "3,6-Dichloro-2-methoxybenzoic acid", "Herbicide for broadleaf weeds in soybeans, corn and wheat.", AG, BMT, "Engenia", ["Dicamba", "Engenia", "Clarity"], BP))
R.append(rec("87674-68-8", "Dimethenamid", "Pre-emergent herbicide for grass weeds in corn, soybeans and sorghum.", AG, BMT, "Outlook", ["Dimethenamid-P", "Outlook", "Frontier"], BP))
for cas, name, syn, trade, desc in [
    ("372137-35-4", "Saflufenacil", ["Kixor"], "Kixor", "Herbicide used for burndown of broadleaf weeds before planting."),
    ("40487-42-1", "Pendimethalin", ["Prowl H2O", "Prowl"], "Prowl H2O", "Pre-emergent herbicide for grass and broadleaf weeds."),
    ("114311-32-9", "Imazamox", ["Raptor"], "Raptor", "Herbicide for weeds in legumes and Clearfield crops."),
    ("81334-34-1", "Imazapyr", ["Arsenal"], "Arsenal", "Non-selective herbicide for vegetation control on industrial sites and forestry."),
    ("104098-48-8", "Imazapic", ["Cadre", "Plateau"], "Cadre", "Herbicide for weeds in peanuts and rangeland."),
    ("1417782-03-6", "Mefentrifluconazole", ["Revysol"], "Revysol", "Fungicide used on cereals, corn, soybeans and specialty crops.")]:
    r = rec(cas, name, desc, AG, HAN, trade, syn, HP)
    r["plantNote"] = f"BASF's Hannibal fact sheet names the {trade} brand made there; this is its active ingredient."
    R.append(r)
src = {"source": {"id": "company-basf", "name": "BASF website (monomer brochure, Intermediates factbook, site fact sheets)",
       "url": "https://www.basf.com/us/en/who-we-are/organization/locations", "license": "company-facts",
       "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
       "note": "First batch: acrylic monomers, intermediates, Geismar isocyanate chain, Freeport nylon chain."}, "records": R}
(ROOT / "data/sources/company-basf.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
