#!/usr/bin/env python3
"""Build lookup/data/companies.json for search by company.

Reads the chemical data that build_chem_lookup.py wrote (lookup/data/index.json and shards),
and, optionally, EPA's pesticide product files (PPIS, www.epa.gov/pesticides/PPISdata):
  product.txt or product.zip   one row per registered product (fixed width)
  company.txt or company.zip   registrant names and addresses (fixed width)
  formula.txt or formula.zip   active ingredients (PC codes) of each product
  chemcas.txt or chemcas.zip   PC code to CAS number
Layouts follow EPA's PPIS data dictionary. With formula and chemcas it also writes
lookup/data/pesticides.json: active registered products for each CAS number.

Usage:
  python3 -I tools/build_company_index.py [--product product.zip --company company.txt [--formula formula.zip --chemcas chemcas.zip]]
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
    ap.add_argument("--formula")
    ap.add_argument("--chemcas")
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

    active = {}   # reg no -> (registrant group index, product name)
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
            active[l[:11]] = (gk, tidy(l[32:102]))
            n += 1
        for g in groups:
            g[4].sort(key=lambda p: p[1].lower())
        groups.sort(key=lambda g: g[0].lower())
        out["epa"] = {"source": "US EPA Pesticide Product Information System (PPIS), active FIFRA Section 3 registrations",
                      "companies": groups}
        print(f"EPA: {n} active products from {len(groups)} registrants", file=sys.stderr)

        if a.formula and a.chemcas:
            pc_cas = {}
            for l in lines(a.chemcas):
                if len(l) >= 16 and l[:16].isdigit():
                    d = l[6:16].lstrip("0")
                    if len(d) >= 5:
                        pc_cas.setdefault(l[:6], set()).add(f"{d[:-3]}-{d[-3:-1]}-{d[-1]}")
            order = {gk: i for i, gk in enumerate((g[0].upper(), g[2].upper(), g[3]) for g in groups)}
            prods, pidx, by_cas = [], {}, {}
            for l in lines(a.formula):
                if len(l) < 24 or not l[:24].isdigit() or l[:11] not in active:
                    continue
                for cas in pc_cas.get(l[11:17], ()):
                    r = l[:11]
                    if r not in pidx:
                        gk, name = active[r]
                        pidx[r] = len(prods)
                        prods.append([reg_no(r), name, order[gk]])
                    pct = round(int(l[17:24]) / 10000, 4)
                    entry = by_cas.setdefault(cas, {})
                    entry[pidx[r]] = max(entry.get(pidx[r], 0), pct)
            regs = [[g[0], g[2], g[3]] for g in groups]
            pest = {"source": "US EPA Pesticide Product Information System (PPIS), active FIFRA Section 3 registrations",
                    "registrants": regs, "products": prods,
                    "cas": {c: sorted(([p, v] for p, v in e.items()), key=lambda x: (regs[prods[x[0]][2]][0].lower(), prods[x[0]][1].lower()))
                            for c, e in sorted(by_cas.items())}}
            (DATA / "pesticides.json").write_text(json.dumps(pest, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
            print(f"Pesticides: {len(by_cas)} CAS numbers in {len(prods)} active products; pesticides.json "
                  f"{(DATA / 'pesticides.json').stat().st_size / 1e6:.1f} MB", file=sys.stderr)

    (DATA / "companies.json").write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"CDR: {len(sites)} named sites, {len(recs)} site records; companies.json "
          f"{(DATA / 'companies.json').stat().st_size / 1e6:.1f} MB", file=sys.stderr)


if __name__ == "__main__":
    main()
