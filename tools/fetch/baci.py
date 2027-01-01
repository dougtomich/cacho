#!/usr/bin/env python3
"""Fetch CEPII BACI world trade flows (HS 2022 edition) and keep the chemical chapters.

BACI is released by CEPII under the Etalab Open Licence 2.0 ("any use is authorized, provided the
source is mentioned"); cite BACI and CEPII with a link to
https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html. Values are thousands of current
USD, quantities metric tonnes. HS codes cover groups of chemicals, so flows are HS-level, never
one chemical's shipments. Not UN Comtrade (its terms bar republishing).

Writes data/baci/flows-<year>.json: for each 6-digit HS code in chapters 28, 29, 32-34, 38, 39,
the 60 largest exporter-to-importer flows of the latest year, plus each code's exporter totals
(top 30), and data/baci/countries.json and data/baci/products.json.

    python3 -I tools/fetch/baci.py
"""
import csv, datetime as dt, io, json, pathlib, re, sys, tempfile, zipfile
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import get  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = "https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html"
DATA = "https://www.cepii.fr/DATA_DOWNLOAD/baci/data/"
CHAPTERS = {"28", "29", "32", "33", "34", "38", "39"}
TOP_FLOWS, TOP_EXPORTERS = 60, 30


def find_zip():
    html = get(DOC, tries=3).decode("utf-8", errors="replace")
    links = re.findall(r'href="([^"]*BACI_HS22_V(\d+)\.zip)"', html)
    current = [(v, u) for u, v in links if "legacy" not in u.lower()]
    if current:  # the newest version that isn't in the legacy folder
        v, u = max(current)
        if u.startswith("http"):
            return u
        return DATA + u.split("/")[-1] if not u.startswith("/") else "https://www.cepii.fr" + u
    m = re.search(r"\b(20\d{4})\s+version", html) or re.search(r"V(20\d{4})", html)
    if not m:
        sys.exit("BACI: couldn't find the current version on the BACI page")
    return f"{DATA}BACI_HS22_V{m.group(1)}.zip"


def main():
    url = find_zip()
    print(f"BACI: downloading {url}", flush=True)
    tmp = pathlib.Path(tempfile.mkdtemp()) / "baci.zip"
    get(url, tmp, tries=3, timeout=1800)
    zf = zipfile.ZipFile(tmp)
    names = zf.namelist()
    print("BACI zip holds:", names, flush=True)
    yearly = sorted(n for n in names if re.search(r"BACI_HS22_Y(\d{4})_V\d+\.csv$", n))
    if not yearly:
        sys.exit("BACI: no yearly trade file in the zip")
    latest = yearly[-1]; year = re.search(r"_Y(\d{4})_", latest).group(1)
    cc_file = next((n for n in names if "country_codes" in n.lower()), None)
    pc_file = next((n for n in names if "product_codes" in n.lower()), None)
    countries = {}
    if cc_file:
        for r in csv.DictReader(io.TextIOWrapper(zf.open(cc_file), encoding="utf-8-sig", errors="replace")):
            code = r.get("country_code") or r.get("i")
            countries[code] = {"name": r.get("country_name") or r.get("country_name_full") or "",
                               "iso2": r.get("country_iso2") or "", "iso3": r.get("country_iso3") or ""}
    products = {}
    if pc_file:
        for r in csv.DictReader(io.TextIOWrapper(zf.open(pc_file), encoding="utf-8-sig", errors="replace")):
            code = (r.get("code") or "").zfill(6)
            if code[:2] in CHAPTERS:
                products[code] = r.get("description", "")
    flows, exp = defaultdict(list), defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    n = 0
    for r in csv.DictReader(io.TextIOWrapper(zf.open(latest), encoding="utf-8-sig", errors="replace")):
        k = (r.get("k") or "").zfill(6)
        if k[:2] not in CHAPTERS:
            continue
        v = float(r.get("v") or 0); q = float(r["q"]) if (r.get("q") or "").strip() not in ("", "NA") else None
        flows[k].append((v, r["i"], r["j"], q))
        e = exp[k][r["i"]]; e[0] += v; e[1] += q or 0
        n += 1
    out = {}
    for k, fl in flows.items():
        fl.sort(reverse=True)
        out[k] = {"flows": [[i, j, round(v, 1), round(q, 1) if q is not None else None] for v, i, j, q in fl[:TOP_FLOWS]],
                  "exporters": [[i, round(t[0], 1), round(t[1], 1)] for i, t in sorted(exp[k].items(), key=lambda kv: -kv[1][0])[:TOP_EXPORTERS]],
                  "total": round(sum(f[0] for f in fl), 1), "pairs": len(fl)}
    d = ROOT / "data" / "baci"; d.mkdir(parents=True, exist_ok=True)
    meta = {"source": "CEPII BACI (HS 2022), built from UN Comtrade data", "license": "etalab-2.0",
            "licenseUrl": DOC, "attribution": "BACI, CEPII", "url": url, "year": year, "retrieved": dt.date.today().isoformat(),
            "units": {"value": "thousand USD", "quantity": "metric tonnes"}, "chapters": sorted(CHAPTERS),
            "note": "HS-level trade, not single chemicals. Top flows per HS6 code only.", "rows": n, "hsCodes": len(out)}
    (d / f"flows-{year}.json").write_text(json.dumps({"meta": meta, "hs": out}, separators=(",", ":")), encoding="utf-8")
    (d / "countries.json").write_text(json.dumps(countries, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    (d / "products.json").write_text(json.dumps(products, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"BACI {year}: {n} chemical-chapter flows, {len(out)} HS6 codes -> {d}", flush=True)


if __name__ == "__main__":
    main()
