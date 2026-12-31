#!/usr/bin/env python3
"""Fetch EPA Toxics Release Inventory (TRI) basic data, latest year available, whole US.

US government data, public domain. Writes data/tri/tri-<year>.json with one compact row per
facility and chemical: [cas, chemical, facility, city, state, parent company, TRIFID]. TRI
reports releases and waste handling, not production, so a TRI row says that the facility
handles the chemical, not that it makes it. Used by tools/merge_sources.py to cross-check
company records. Runs in GitHub Actions (EPA is blocked from the cloud workspace).

    python3 -I tools/fetch/tri.py [--year 2024]
"""
import argparse, csv, datetime as dt, io, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import get, cas_key  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = "https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/{year}_US/csv"
WANT = {"cas": r"CAS", "chem": r"^CHEMICAL$", "fac": r"FACILITY NAME", "city": r"^CITY$", "st": r"^ST$",
        "parent": r"PARENT CO(MPANY)? NAME", "trifd": r"TRIF(I)?D", "year": r"^YEAR$"}


def norm(h):
    return re.sub(r"^\s*\d+[A-Z]?\.\s*", "", (h or "").replace("\ufeff", "")).strip().upper()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--year", type=int); a = ap.parse_args()
    this = dt.date.today().year
    years = [a.year] if a.year else list(range(this - 1, this - 5, -1))
    raw = year = None
    for y in years:
        url = URL.format(year=y)
        print(f"TRI: trying {url}", flush=True)
        try:
            raw = get(url, tries=2)
            if raw[:200].lstrip().startswith(b"<"):
                print("  got an HTML page, not CSV", flush=True); raw = None; continue
            year = y; break
        except Exception as e:  # noqa: BLE001
            print(f"  not available: {e}", flush=True)
    if raw is None:
        sys.exit("TRI: no year could be downloaded")
    text = raw.decode("utf-8-sig", errors="replace")
    rd = csv.reader(io.StringIO(text))
    head = [norm(h) for h in next(rd)]
    cols = {k: next((i for i, h in enumerate(head) if re.search(p, h)), None) for k, p in WANT.items()}
    print(f"TRI {year}: {len(head)} columns; matched {cols}", flush=True)
    missing = [k for k in ("cas", "fac", "st") if cols[k] is None]
    if missing:
        print("headers:", head, flush=True)
        sys.exit(f"TRI: columns not found: {missing}")
    g = lambda row, k: row[cols[k]].strip() if cols[k] is not None and cols[k] < len(row) else ""
    rows, seen, skipped = [], set(), 0
    for row in rd:
        cas = cas_key(g(row, "cas"))
        if not cas:
            skipped += 1; continue
        r = [cas, g(row, "chem"), g(row, "fac"), g(row, "city").title(), g(row, "st"), g(row, "parent"), g(row, "trifd")]
        k = (r[0], r[6] or r[2])
        if k not in seen:
            seen.add(k); rows.append(r)
    out = ROOT / "data" / "tri" / f"tri-{year}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    meta = {"source": "US EPA Toxics Release Inventory (TRI), basic data file", "year": year, "url": URL.format(year=year),
            "license": "public-domain", "retrieved": dt.date.today().isoformat(), "rows": len(rows),
            "skippedNoCas": skipped, "columns": ["cas", "chemical", "facility", "city", "state", "parent", "trifid"],
            "note": "TRI covers releases and waste handling, not production."}
    out.write_text(json.dumps({"meta": meta, "rows": rows}, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"TRI {year}: {len(rows)} facility-chemical rows ({skipped} without a CAS number) -> {out}", flush=True)


if __name__ == "__main__":
    main()
