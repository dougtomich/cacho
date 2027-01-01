#!/usr/bin/env python3
"""Covestro Baytown (Dec 31 2026), rank 54 on the Texas list. Covestro's 2024 Baytown fact sheet says
the site (started 1971, its largest in North America, 8500 West Bay Road) makes raw materials for
polyurethanes, polycarbonates, coatings, adhesives and specialties. The sheet names groups, not single
chemicals, so the CAS below are ones Covestro reported to EPA CDR 2024 as made at Baytown (plantNote).
Facts only, our own words. Writes company-covestro.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
U = ("https://www.covestro.com/-/media/covestro/corporate/company/covestro-worldwide/united-states/covestro-in-the-united-states/"
     "about-covestro-llc/sites/documents/baytown-fact-sheet-2024.pdf")
NOTE = "Covestro says Baytown makes raw materials for polyurethanes, polycarbonates and coatings; this CAS is one it reported to EPA CDR 2024 as made there."
PU, PL, CO, CI, CN = "Plastics and polymers", "Plastics and polymers", "Coatings, inks and adhesives", "Chemical intermediates", "Construction"
rows = [
 ("101-68-8", "4,4'-Methylenediphenyl diisocyanate", ["MDI", "Methylene diphenyl diisocyanate", "Pure MDI"], "Isocyanate for rigid foam insulation, spandex, adhesives and elastomers.", f"{PU}; {CN}; {CO}"),
 ("26447-40-5", "Methylenediphenyl diisocyanate (mixed isomers)", ["MDI isomers", "Monomeric MDI"], "Isocyanate used in foams, coatings and binders.", f"{PU}; {CO}"),
 ("26471-62-5", "Toluene diisocyanate", ["TDI", "Toluene diisocyanate (mixed isomers)"], "Isocyanate used mainly for flexible foam in mattresses and car seats.", f"{PU}; {CO}"),
 ("822-06-0", "Hexamethylene diisocyanate", ["HDI", "1,6-Diisocyanatohexane"], "Isocyanate for light-stable car and industrial coatings.", CO),
 ("4098-71-9", "Isophorone diisocyanate", ["IPDI"], "Isocyanate for weather-resistant coatings and elastomers.", CO),
 ("5124-30-1", "4,4'-Methylenebis(cyclohexyl isocyanate)", ["H12MDI", "Hydrogenated MDI", "Dicyclohexylmethane diisocyanate"], "Isocyanate for clear, non-yellowing coatings and elastomers.", CO),
 ("80-05-7", "4,4'-(Propane-2,2-diyl)diphenol", ["Bisphenol A", "BPA"], "Main raw material for polycarbonate plastic and epoxy resins.", f"{PL}; {CO}"),
 ("62-53-3", "Aniline", ["Aminobenzene", "Benzenamine"], "Intermediate made on site to produce MDI.", CI),
 ("98-95-3", "Nitrobenzene", ["Nitrobenzol"], "Intermediate used to make aniline for MDI.", CI),
 ("25376-45-8", "Methylbenzenediamine", ["Toluenediamine", "TDA", "Diaminotoluene"], "Intermediate used to make TDI.", CI),
 ("25321-14-6", "Dinitrotoluene", ["DNT", "Methyldinitrobenzene"], "Intermediate used to make toluenediamine for TDI.", CI),
 ("7782-50-5", "Chlorine", ["Dichlorine"], "Made on site for phosgene, which isocyanate and polycarbonate production uses.", CI),
]
recs = [{"cas": c, "name": n, "synonyms": s, "co": "Covestro", "site": "Covestro Baytown Industrial Park", "city": "Baytown", "region": "TX", "cc": "US",
         "act": "Manufacture", "plant": "Covestro Baytown Industrial Park, Baytown, TX", "trade": "", "cat": cat, "desc": d, "soldIn": "", "hs": "",
         "year": "2024", "url": U, "plantNote": NOTE} for c, n, s, d, cat in rows]
src = {"source": {"id": "company-covestro", "name": "Covestro Baytown fact sheet 2024 (covestro.com)", "url": U, "license": "company-facts",
                  "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
                  "note": "Baytown TX, started 1971, Covestro's largest North American site."}, "records": recs}
(ROOT / "data/sources/company-covestro.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("company-covestro", len(recs))
