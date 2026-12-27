#!/usr/bin/env python3
"""Build lookup/data/companies.json for search by company.

Reads the chemical data that build_chem_lookup.py wrote (lookup/data/index.json and shards),
and, optionally, EPA's pesticide product files (PPIS, www.epa.gov/pesticides/PPISdata):
  product.txt or product.zip   one row per registered product (fixed width)
  company.txt or company.zip   registrant names and addresses (fixed width)
Layouts follow EPA's PPIS data dictionary.

Usage:
  python3 -I tools/build_company_index.py [--product product.zip --company company.txt]
"""
import argparse, io, json, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "lookup" / "data"


def lines(path):
    p = Path(path)
    if p.suffix.lower() == ".zip":
        with zipfile.ZipFile(p) as z:
            names = [n for n in z.namelist() if n.lower().endswith(".txt") and "/" not in n.strip("/")]
            raw = z.read(names[0])
    else:
        raw = p.read_bytes()
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    return text.splitlines()


def tidy(s):
    return " ".join(s.split())


def reg_no(r):
    # EPA Reg. No. as printed on labels: company number - product number, without leading zeros
    return f"{int(r[:6])}-{int(r[6:11])}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--product")
    ap.add_argument("--company")
    a = ap.parse_args()

    idx = json.loads((DATA / "index.json").read_text(encoding="utf-8"))
    pos = {row[0]: i for i, row in enumerate(idx["chems"])}
    acts = []
    sites, site_ix, recs = [], {}, []
    for f in sorted((DATA / "s").glob("*.json")):
        for key, ch in json.loads(f.read_text(encoding="utf-8")).items():
            for s in ch["sites"]:
                if s["co"].startswith("Company withheld"):
                    continue
                sk = (s["co"], s["site"], s["city"], s["st"])
                if sk not in site_ix:
                    site_ix[sk] = len(sites)
                    sites.append(list(sk))
                act = s.get("act") or ""
                if act not in acts:
                    acts.append(act)
                recs.append([site_ix[sk], pos[key], acts.index(act)])
    recs.sort()
    out = {"cdr": {"acts": acts, "sites": sites, "recs": recs}}

    if a.product and a.company:
        cos = {}
        for l in lines(a.company):
            if len(l) < 243 or not l[:6].isdigit():
                continue
            cos[l[:6]] = (tidy(l[6:66]), tidy(l[66:126]), tidy(l[186:236]).title(), l[236:238].strip())
        groups, gix = [], {}
        n = 0
        for l in lines(a.product):
            if len(l) < 102 or not l[:11].isdigit():
                continue
            if l[22:30].strip("0 "):          # has a cancellation or transfer date: not active
                continue
            co = cos.get(l[:6])
            if not co:
                continue
            gk = (co[0].upper(), co[2].upper(), co[3])
            if gk not in gix:
                gix[gk] = len(groups)
                groups.append([co[0], co[1] if not co[1].upper().startswith("AGENT FOR") else "", co[2], co[3], []])
            groups[gix[gk]][4].append([reg_no(l[:11]), tidy(l[32:102])])
            n += 1
        for g in groups:
            g[4].sort(key=lambda p: p[1].lower())
        groups.sort(key=lambda g: g[0].lower())
        out["epa"] = {"source": "US EPA Pesticide Product Information System (PPIS), active FIFRA Section 3 registrations",
                      "companies": groups}
        print(f"EPA: {n} active products from {len(groups)} registrants", file=sys.stderr)

    (DATA / "companies.json").write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"CDR: {len(sites)} named sites, {len(recs)} site records; companies.json "
          f"{(DATA / 'companies.json').stat().st_size / 1e6:.1f} MB", file=sys.stderr)


if __name__ == "__main__":
    main()
