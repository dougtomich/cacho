#!/usr/bin/env python3
"""Topsoe Bayport (Dec 31 2026), Texas list. Topsoe's July 2021 release names its Bayport site in
Pasadena TX as the home of its hydroprocessing catalyst plant (TK catalysts, 15,000 t/yr). The page
names the catalyst family, not single chemicals, so the CAS below are ones Topsoe reported to EPA
CDR 2024 as made at that site (plantNote says so). Facts only, our own words.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
U = "https://www.topsoe.com/news/haldor-topsoe-to-build-catalyst-plant-in-the-us"
NOTE = "Topsoe names its TK hydroprocessing catalyst plant at Bayport; this CAS is one it reported to EPA CDR 2024 as made there."
D = "Ingredient of Topsoe's TK hydroprocessing catalysts, used to remove sulfur from fuels and make renewable diesel."
rows = [("1313-27-5", "Molybdenum trioxide", ["Molybdenum oxide", "MoO3"]),
        ("1313-99-1", "Nickel(II) oxide", ["Nickel oxide", "NiO"]),
        ("1307-96-6", "Cobalt(II) oxide", ["Cobalt oxide", "CoO"]),
        ("1344-28-1", "Aluminium oxide", ["Alumina", "Aluminum oxide"]),
        ("1318-23-6", "Aluminium oxide hydroxide", ["Boehmite"])]
recs = [{"cas": c, "name": n, "synonyms": s, "co": "Topsoe", "site": "Topsoe Bayport Plant", "city": "Pasadena", "region": "TX", "cc": "US",
         "act": "Manufacture", "plant": "Topsoe Bayport Plant, Pasadena, TX", "trade": "TK catalysts", "cat": "Oil and gas; Chemical intermediates",
         "desc": D, "soldIn": "", "hs": "", "year": "2026", "url": U, "plantNote": NOTE,
         **({"vol": "15,000 t/yr catalyst (plant design)"} if c == "1313-27-5" else {})} for c, n, s in rows]
src = {"source": {"id": "company-topsoe", "name": "Topsoe news release (topsoe.com)", "url": U, "license": "company-facts",
                  "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
                  "note": "Bayport, Pasadena TX hydroprocessing catalyst plant."}, "records": recs}
(ROOT / "data/sources/company-topsoe.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("company-topsoe", len(recs))
