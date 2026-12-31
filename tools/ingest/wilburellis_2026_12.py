#!/usr/bin/env python3
"""Wilbur-Ellis (Nachurs Alpine Solutions) St. Gabriel LA (Dec 31 2026), rank 44 on the Texas list.
A Jan 2014 news item reports Nachurs Alpine Solutions (bought by Wilbur-Ellis) opening a liquid
fertilizer plant in St. Gabriel, LA. It names the product group only, so the CAS below are ones the
plant reported to EPA CDR 2024 as made there (plantNote). Facts only, our own words.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
U = "https://news.agropages.com/News/NewsDetail---11320.htm"
NOTE = "News report names a liquid fertilizer plant at St. Gabriel; this CAS is one the plant reported to EPA CDR 2024 as made there."
rows = [("7722-76-1", "Ammonium dihydrogen phosphate", ["Monoammonium phosphate", "MAP"], "Nitrogen and phosphate source in liquid crop fertilizers."),
        ("7783-28-0", "Diammonium hydrogen phosphate", ["Diammonium phosphate", "DAP"], "Nitrogen and phosphate source in liquid crop fertilizers."),
        ("7758-11-4", "Dipotassium hydrogen phosphate", ["Dipotassium phosphate"], "Potassium and phosphate source in liquid starter fertilizers."),
        ("584-08-7", "Potassium carbonate", ["Potash carbonate"], "Potassium source in liquid fertilizers."),
        ("127-08-2", "Potassium acetate", [], "Low-salt potassium source in liquid fertilizers."),
        ("67859-51-2", "Zinc EDTA complex (disodium)", ["Zinc EDTA", "Chelated zinc"], "Chelated zinc micronutrient for crops."),
        ("68015-77-0", "Manganese EDTA complex (disodium)", ["Manganese EDTA", "Chelated manganese"], "Chelated manganese micronutrient for crops.")]
recs = [{"cas": c, "name": n, "synonyms": s, "co": "Wilbur-Ellis", "site": "Nachurs Alpine Solutions St. Gabriel Plant", "city": "Saint Gabriel",
         "region": "LA", "cc": "US", "act": "Manufacture", "plant": "Nachurs Alpine Solutions St. Gabriel Plant, Saint Gabriel, LA", "trade": "",
         "cat": "Agriculture", "desc": d, "soldIn": "", "hs": "", "year": "2024", "url": U, "plantNote": NOTE} for c, n, s, d in rows]
src = {"source": {"id": "company-wilburellis", "name": "News report on Nachurs Alpine Solutions Louisiana plant (agropages.com)", "url": U,
                  "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
                  "retrieved": "2026-12-31", "note": "Liquid fertilizer plant, St. Gabriel LA, opened 2014."}, "records": recs}
(ROOT / "data/sources/company-wilburellis.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("company-wilburellis", len(recs))
