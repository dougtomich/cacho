#!/usr/bin/env python3
"""Makers held out earlier and added on Doug's word (Dec 31 2026): Ecolab (Nalco Water Garyville LA),
Halliburton (Multi-Chem Bayport, Pasadena TX), MacDermid (MacDermid Offshore Solutions, Pasadena TX)
and Complex Chemical (Tallulah LA). Each source names the plant's product group, not single chemicals,
so the CAS below are ones the company reported to EPA CDR 2024 as made at that plant (plantNote says so).
Baker Hughes is in the master table from EPA filings; no company page ties products to a plant yet.
Facts only, our own words.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
LIC = "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md"
OG, WT, CI, CL, EN, AU = "Oil and gas", "Water treatment", "Chemical intermediates", "Cleaning and home care", "Oil and gas", "Oil and gas"

def write(sid, name, url, note, co, site, city, st, grp, rows, extra=""):
    pn = f"{note} names this plant's {grp}; this CAS is one {co} reported to EPA CDR 2024 as made there."
    recs = [{"cas": c, "name": n, "synonyms": s, "co": co, "site": site, "city": city, "region": st, "cc": "US", "act": "Manufacture",
             "plant": f"{site}, {city}, {st}", "trade": "", "cat": cat, "desc": d, "soldIn": "", "hs": "", "year": "2024", "url": url,
             "plantNote": pn} for c, n, s, d, cat in rows]
    src = {"source": {"id": sid, "name": name, "url": url, "license": "company-facts", "licenseUrl": LIC, "retrieved": "2026-12-31",
                      "note": extra or grp}, "records": recs}
    (ROOT / f"data/sources/{sid}.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(sid, len(recs))

write("company-ecolab", "Ecolab story on its Nalco Water Garyville plant (ecolab.com)",
      "https://dotcom.ecolab.com/expertise-and-innovation/success-stories/nalco-water-plant-in-garyville-louisiana-certified",
      "Ecolab's Garyville story", "Ecolab", "Nalco Water Garyville Plant", "Garyville", "LA", "water treatment blends and polymers", [
 ("79-06-1", "Prop-2-enamide", ["Acrylamide"], "Monomer for polyacrylamide flocculants used to clean water.", WT + "; " + CI),
 ("7398-69-8", "Diallyldimethylammonium chloride", ["DADMAC"], "Monomer for cationic polymers used as coagulants in water treatment.", WT + "; Pulp and paper"),
 ("10604-69-0", "Ammonium prop-2-enoate", ["Ammonium acrylate"], "Monomer for water-soluble polymers and dispersants.", WT),
 ("5165-97-9", "Sodium 2-acrylamido-2-methylpropanesulfonate", ["AMPS sodium salt", "Na-AMPS"], "Monomer for scale-inhibiting and dispersant polymers.", WT + "; " + OG),
 ("46830-22-2", "Acryloyloxyethyl dimethylbenzylammonium chloride", ["Benzyl quat acrylate"], "Cationic monomer for flocculant polymers.", WT),
 ("37971-36-1", "2-Phosphonobutane-1,2,4-tricarboxylic acid", ["PBTC", "PBTCA"], "Scale and corrosion inhibitor for cooling water.", WT),
 ("1327-41-9", "Aluminium chloride hydroxide", ["Polyaluminum chloride", "PAC"], "Coagulant that clears drinking water and wastewater.", WT),
 ("15217-42-2", "Sodium benzotriazolide", ["Benzotriazole sodium salt"], "Copper corrosion inhibitor for cooling systems.", WT),
 ("20592-85-2", "Sodium aminotris(methylenephosphonate)", ["ATMP sodium salt"], "Scale inhibitor for boilers and cooling water.", WT),
 ("29329-71-3", "Sodium etidronate", ["HEDP sodium salt"], "Scale inhibitor and chelant for water systems.", WT + "; " + CL),
])
write("company-halliburton", "Halliburton specialty chemicals contract manufacturing page (halliburton.com)",
      "https://halliburton.com/en/production/specialty-chemicals/contract-manufacturing-and-wholesale",
      "Halliburton's contract manufacturing page", "Halliburton", "Multi-Chem Bayport Plant", "Pasadena", "TX",
      "Gulf Coast chemistries (imidazolines, alkylation, quats, phosphation)", [
 ("61790-69-0", "Tall oil fatty acids, reaction products with diethylenetriamine", ["TOFA imidazoline", "Tall oil amidoamine"], "Corrosion inhibitor base for oil and gas pipelines and wells.", OG),
 ("68153-60-6", "Tall oil fatty acids, reaction products with diethylenetriamine, acetates", ["Imidazoline acetate"], "Water-soluble corrosion inhibitor for oilfield systems.", OG),
 ("68919-76-6", "Tall oil fatty acids, reaction products with aminoethylethanolamine", ["Hydroxyethyl imidazoline"], "Corrosion inhibitor for oil and gas production.", OG),
 ("68424-85-1", "Benzyl-C12-16-alkyldimethylammonium chlorides", ["Benzalkonium chloride", "ADBAC"], "Biocide and corrosion inhibitor for oilfield water.", OG + "; " + WT),
 ("73138-80-4", "Benzylcocoalkylbis(2-hydroxypropyl)ammonium chlorides", ["Benzyl coco quat"], "Quaternary amine used in oilfield corrosion inhibitors.", OG),
 ("68584-24-7", "C10-16-Alkylbenzenesulfonic acid, isopropylamine salt", ["IPA-DDBSA", "Isopropylamine dodecylbenzenesulfonate"], "Surfactant for emulsion breakers and well-treatment fluids.", OG),
 ("140-07-8", "N,N,N',N'-Tetrakis(2-hydroxyethyl)ethylenediamine", ["THEED"], "Chelant and intermediate for oilfield additives.", OG + "; " + CI),
])
write("company-macdermid", "MacDermid Offshore Solutions press release, 2013 (pr.com)", "https://www.pr.com/press-release/488402",
      "MacDermid Offshore Solutions' release", "MacDermid", "MacDermid Offshore Solutions Pasadena Plant", "Pasadena", "TX",
      "water-based hydraulic control fluids (Oceanic, Erifon)", [
 ("26919-50-6", "6-[Methyl(phenylsulfonyl)amino]hexanoic acid, triethanolamine salt", ["Sulfonamido carboxylic acid TEA salt"], "Corrosion inhibitor for water-based hydraulic fluids.", OG),
 ("26399-02-0", "2-Ethylhexyl (9Z)-octadec-9-enoate", ["2-Ethylhexyl oleate"], "Ester lubricant for biodegradable fluids.", OG),
 ("68155-20-4", "Tall oil fatty acid diethanolamide", ["TOFA DEA amide"], "Lubricity and corrosion additive for water-based fluids.", OG + "; " + CL),
 ("4719-04-4", "2,2',2''-(1,3,5-Triazinane-1,3,5-triyl)triethanol", ["Hexahydrotriazine", "Triazine biocide"], "Biocide that keeps water-based fluids from spoiling.", OG),
 ("676-47-1", "Dipotassium butanedioate", ["Potassium succinate"], "Salt used in water-based control fluids.", OG),
])
write("company-complexchem", "News report on Complex Chemical's Tallulah plant, 2010 (manufacturing.net)",
      "https://www.manufacturing.net/home/news/13129923/tornadodamaged-plant-to-restart-production",
      "A 2010 news report", "Complex Chemical", "Complex Chemical Tallulah Plant", "Tallulah", "LA", "lube oil additives", [
 ("68910-93-0", "Tall oil fatty acids, reaction products with polyethylenepolyamines", ["TOFA polyamine amide"], "Dispersant and corrosion inhibitor base for lubricants and fuels.", OG),
 ("68442-97-7", "2-(Nortall oil alkyl)-4,5-dihydro-1H-imidazole-1-ethanamine", ["Tall oil imidazoline"], "Corrosion inhibitor and emulsifier.", OG),
 ("68155-20-4", "Tall oil fatty acid diethanolamide", ["TOFA DEA amide"], "Lubricity additive and emulsifier.", OG + "; " + CL),
 ("68650-79-3", "Tall oil fatty acid amide of N,N-dimethylpropane-1,3-diamine", ["TOFA DMAPA amide"], "Intermediate for amine oxides and betaines; corrosion inhibitor.", OG + "; " + CI),
 ("61791-44-4", "N-Tallow alkyl diethanolamine", ["Tallow diethanolamine", "Ethoxylated tallow amine (2 EO)"], "Antistatic agent and emulsifier.", OG + "; Plastics and polymers"),
 ("61790-55-4", "Tall oil fatty acid salts of N-tallow propylenediamine", ["Tallow diamine tall oil salt"], "Corrosion inhibitor and asphalt emulsifier.", OG + "; Construction"),
])
