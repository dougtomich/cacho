#!/usr/bin/env python3
"""Merge open-licensed producer data from other sources and countries into the lookup data.

The lookup's base data is EPA CDR (tools/build_chem_lookup.py), which covers US sites only.
This tool adds the "country / source" dimension: every file in data/sources/*.json holds
producer records from one source, already normalised by that source's ingester, and this tool
merges them into lookup/data by CAS number.

    python3 -I tools/merge_sources.py            # apply every data/sources/*.json
    python3 -I tools/merge_sources.py --check    # validate the source files, write nothing

Run it after build_chem_lookup.py, because that script rewrites the shards from CDR alone and
drops what this tool added. It is safe to run again: it first removes everything it added
before, then applies the source files fresh.

Where the data goes (US CDR fields are left exactly as they are):
    shard entry   "global": [ {co, site, city, region, cc, act, vol, year, src}, ... ]
                  "globalOnly": true when the chemical is not in CDR at all
    index row     an 8th field, the sorted country codes that have a record ([] when none);
                  a 9th field, the extra names and synonyms the sources give (only when there
                  are any), which the site's name and * wildcard search reads; chemicals not in
                  CDR are appended at the END of the index, so the positions
                  build_company_index.py relies on don't move
    index meta    "globalSources": the source descriptions, with record counts

Source file format (data/sources/<source id>.json):
    {"source": {"id": "epa-tri-2023", "name": "...", "url": "...",
                "license": "public-domain", "licenseUrl": "...", "retrieved": "YYYY-MM-DD"},
     "records": [{"cas": "67-64-1", "name": "Acetone", "co": "...", "site": "...", "city": "...",
                  "region": "TX", "cc": "US", "act": "Manufacture", "vol": "band or null",
                  "year": "2023", "synonyms": ["optional", "other names"]}],
     "names": [{"cas": "67-64-1", "synonyms": ["Propanone", "Dimethyl ketone"]}]}

Chemical names come first on cacho55 (people search by name, with * wildcards, more than by CAS
or HS code), so a source should carry every name it has: a record's "name" and "synonyms", and
the optional top-level "names" list for names with no producer record. Names are only added to
chemicals already in the lookup or created by a producer record; a name-only CAS is counted and
skipped. The 9th index field never replaces CDR's curated aliases (field 6), which set the
display title.

Legal guardrail, enforced here as well as in the ingesters: a source file is refused unless its
licence is one of OPEN_LICENSES, and refused if its address is a database whose owner reserves
database rights or bars copying (ECHA/REACH, paid trade-data sites). Linking out to those is fine;
copying their data is not.
"""
import argparse
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "data" / "sources"
OUT = ROOT / "lookup" / "data"
SHARDS = 32

# Licences that allow copying and republishing the data (attribution kept in meta.globalSources).
OPEN_LICENSES = {
    "public-domain",      # US federal government works, CC0-like dedications
    "cc0-1.0",
    "cc-by-4.0",
    "odbl-1.0",           # share-alike: our derived database must stay open too
    "ogl-uk-3.0",
    "ogl-canada-2.0",
    "dl-de-by-2.0",
    "etalab-2.0",
}
# Facts that a company states on its own website about its own plants (who makes what, where),
# restated in our own words with a link to the page on every record. Facts aren't owned by
# anyone, but the page text is, so ingesters must never copy wording, tables or images, and
# every record must carry the page's https address in "url". Added at Doug's request (Dec 31).
FACT_LICENSES = {"company-facts"}
# Never copied in bulk, whatever a file says about its licence.
BLOCKED_HOSTS = re.compile(r"(echa\.europa\.eu|volza\.|importgenius\.|panjiva\.|comtrade\.un\.org|comtradeapi\.un\.org)", re.I)
# "Sells (catalog)": the company lists it in its own product catalog but doesn't say where it is made.
ACTS = {"Manufacture", "Import", "Manufacture + import", "Sells (catalog)", "Not reported", "Withheld"}
RECORD_KEYS = ("co", "site", "city", "region", "cc", "act", "vol", "year", "url",
               # catalog layout (Doug, Dec 31): HS code, trade name, category (from CATEGORIES),
               # one-line description in our own words, regions it's sold in, and the plant
               "hs", "trade", "cat", "desc", "soldIn", "plant", "plantNote")
# One fixed list, so categories match across companies; each company's own market labels are
# mapped onto it by the ingester. "cat" may hold several, separated by "; ".
CATEGORIES = ["Agriculture", "Cleaning and home care", "Coatings, inks and adhesives", "Construction",
              "Electronics", "Food and feed", "Mining and metals", "Oil and gas", "Personal care",
              "Pharmaceuticals", "Plastics and polymers", "Pulp and paper", "Rubber",
              "Chemical intermediates", "Textiles", "Water treatment", "Other"]
# "ZZ" = plant country not stated by the source (the record still names the company).

# Cross-reference with EPA CDR: how each company appears as a CDR parent company. When CDR ties the
# same CAS to a named site of the same company, the record gets "cdrSites"; if the source didn't
# state the plant, "plant" is filled from CDR and "plantSource" says so. Add companies as they come.
CDR_PARENTS = {
    "Nouryon": ["NOURYON"],
    "Eastman Chemical": ["EASTMAN CHEMICAL"],  # not AkzoNobel: those CDR rows are AkzoNobel coatings, a separate company now
    "Dow": ["DOW INC", "DOW CHEMICAL"],
    "Olin": ["OLIN CORP"],
    "BASF": ["BASF"],
    "Shintech": ["SHIN-ETSU CHEMICAL", "SHINTECH"],
    "LyondellBasell": ["LYONDELLBASELL"],
    "Shell": ["SHELL"],
    "Marathon": ["MARATHON PETROLEUM"],
    "ExxonMobil": ["EXXON MOBIL"],
    "Chevron Phillips Chemical": ["CHEVRON PHILLIPS"],
    "Sasol": ["SASOL"],
    "Indorama Ventures": ["INDORAMA"],
    "INEOS": ["INEOS"],
    "Huntsman": ["HUNTSMAN"],
    "TotalEnergies": ["TOTALENERGIES", "TOTAL PETROCHEMICALS"],
    "OxyChem": ["OCCIDENTAL", "OXYCHEM", "BERKSHIRE"],
    "Arkema": ["ARKEMA"],
    "Gulf Coast Growth Ventures": ["GULF COAST GROWTH"],
    "INVISTA": ["KOCH", "INVISTA"],
    "Formosa Plastics": ["FORMOSA"],
    "Westlake": ["WESTLAKE CORP", "WESTLAKE CHEMICAL"],
    "OQ Chemicals": ["OQ CHEM"],
    "W. R. Grace": ["GRACE"],
    "Methanex": ["METHANEX"],
    "TPC Group": ["TPC GROUP"],
    "Dixie Chemical": ["DIXIE"],
    "Topsoe": ["TOPSOE"],
    "Covestro": ["COVESTRO"],
    "Wilbur-Ellis": ["WILBUR"],
    "Ecolab": ["ECOLAB"],
    "Halliburton": ["HALLIBURTON", "MULTI-CHEM"],
    "Baker Hughes": ["BAKER HUGHES", "BAKER PETROLITE"],
    "MacDermid": ["MACDERMID"],
    "Complex Chemical": ["COMPLEX CHEMICAL"],
    "Evonik": ["EVONIK"],
    "Wanhua Chemical": ["WANHUA"],
    "LG Chem": ["LG CHEM"],
    "Reliance Industries": ["RELIANCE INDUSTRIES"],
    "Borealis": ["BOREALIS"],
    "Braskem": ["BRASKEM"],
    "Solvay": ["SOLVAY"],
    "Lotte Chemical": ["LOTTE CHEMICAL"],
    "Wacker Chemie": ["WACKER"],
    "Lanxess": ["LANXESS"],
    "Sumitomo Chemical": ["SUMITOMO CHEMICAL"],
    "Mitsui Chemicals": ["MITSUI CHEMICALS"],
    "Toray": ["TORAY"],
    "Sinopec": ["SINOPEC"],
    "Asahi Kasei": ["ASAHI KASEI"],
    "Shin-Etsu Chemical": ["SHIN-ETSU"],
    "Celanese": ["CELANESE"],
    "Yara": ["YARA"],
    "Nippon Chemical Texas": ["NIPPON CHEMICAL TEXAS", "ENEOS"],
}
CDR_LABEL = "EPA CDR 2024 (same company, same CAS)"


TRI = {"year": None, "by_cas": {}}


def load_tri():
    """Newest data/tri/tri-<year>.json, written by tools/fetch/tri.py in GitHub Actions."""
    files = sorted((ROOT / "data" / "tri").glob("tri-*.json"))
    if not files:
        return
    d = json.loads(files[-1].read_text(encoding="utf-8"))
    TRI["year"] = d["meta"]["year"]
    for cas, chem, fac, city, st, parent, trifid in d["rows"]:
        TRI["by_cas"].setdefault(cas, []).append((fac, city, st, parent))


def tri_ref(rec, cas):
    """TRI facilities of the same company that reported this CAS. TRI covers releases and waste,
    not production, so this is weaker than CDR and is labelled that way."""
    keys = CDR_PARENTS.get(rec["co"], [rec["co"].upper()])
    hits = sorted({f"{fac}, {city}, {st}" for fac, city, st, parent in TRI["by_cas"].get(cas, [])
                   if any(k in (parent + " " + fac).upper() for k in keys)})
    if not hits:
        return None
    rec["triSites"] = hits
    if rec.get("plant") == "Plant not stated":
        rec["plant"] = "; ".join(hits)
        rec["plantSource"] = f"EPA TRI {TRI['year']} (same company reported handling this chemical there; TRI tracks releases, not production)"
        if rec.get("cc") == "ZZ":
            rec["cc"] = "US"
        return "tri-filled"
    return "tri-confirmed"


def cross_ref(rec, sites, cas=None):
    """Fill rec from CDR sites of the same company, then from TRI. Returns what happened or None."""
    keys = CDR_PARENTS.get(rec["co"], [rec["co"].upper()])
    hits = sorted({f"{s['site']}, {s['city']}, {s['st']}" for s in sites
                   if any(k in s["co"].upper() for k in keys) and not s["site"].startswith("Site withheld")
                   and s["act"] in ("Manufacture", "Manufacture + import")})
    if not hits:
        return tri_ref(rec, cas) if cas else None
    rec["cdrSites"] = hits
    if rec.get("plant") == "Plant not stated":
        rec["plant"] = "; ".join(hits)
        rec["plantSource"] = CDR_LABEL
        if rec.get("cc") == "ZZ":
            rec["cc"] = "US"
        return "filled"
    return "confirmed"


def clean(v):
    return re.sub(r"\s+", " ", str(v or "").strip())


def valid_cas(k):
    m = re.fullmatch(r"(\d{2,7})-(\d{2})-(\d)", k)
    if not m:
        return False
    body = m.group(1) + m.group(2)
    return sum(int(d) * (i + 1) for i, d in enumerate(reversed(body))) % 10 == int(m.group(3))


def shard_of(key):
    return int(hashlib.sha1(key.encode()).hexdigest(), 16) % SHARDS


def load_source(path):
    """Read and check one source file. Returns (source meta, records by CAS, name by CAS) or exits."""
    d = json.loads(path.read_text(encoding="utf-8"))
    src = d.get("source") or {}
    problems = []
    for k in ("id", "name", "url", "license", "licenseUrl", "retrieved"):
        if not clean(src.get(k)):
            problems.append(f"source.{k} is missing")
    if src.get("id") and src["id"] != path.stem:
        problems.append(f"source.id {src['id']!r} should match the file name {path.stem!r}")
    facts_only = src.get("license") in FACT_LICENSES
    if src.get("license") not in OPEN_LICENSES and not facts_only:
        problems.append(f"licence {src.get('license')!r} is not on the open list {sorted(OPEN_LICENSES | FACT_LICENSES)}")
    if BLOCKED_HOSTS.search(src.get("url", "") + " " + src.get("licenseUrl", "")):
        problems.append("this source's database may not be copied (link out to it instead)")
    recs, names, syns, bad = {}, {}, {}, 0
    for r in d.get("records", []):
        cas = clean(r.get("cas")).upper()
        cc = clean(r.get("cc")).upper()
        url = clean(r.get("url"))
        if url and (not url.startswith("https://") or BLOCKED_HOSTS.search(url)):
            problems.append(f"record for {cas} has a source address that isn't https or may not be copied")
            continue
        if facts_only and not url:
            problems.append(f"record for {cas} needs the company page address in \"url\" (company-facts source)")
            continue
        if not valid_cas(cas) or not re.fullmatch(r"[A-Z]{2}", cc) or not clean(r.get("co")):
            bad += 1
            continue
        act = clean(r.get("act")) or "Not reported"
        if act not in ACTS:
            act = "Not reported"
        rec = {k: clean(r.get(k)) for k in RECORD_KEYS if clean(r.get(k))}
        bad_cats = [c for c in rec.get("cat", "").split("; ") if c and c not in CATEGORIES]
        if bad_cats:
            problems.append(f"record for {cas} has categories not on the fixed list: {bad_cats}")
        rec.update(cc=cc, act=act, src=src["id"])
        if clean(r.get("name")):
            rec["name"] = clean(r["name"])
        recs.setdefault(cas, []).append(rec)
        if clean(r.get("name")):
            names.setdefault(cas, clean(r["name"]))
        add_syns(syns, cas, [r.get("name")] + list(r.get("synonyms") or []))
    for n in d.get("names", []):
        cas = clean(n.get("cas")).upper()
        if not valid_cas(cas):
            bad += 1
            continue
        add_syns(syns, cas, list(n.get("synonyms") or []) + [n.get("name")])
    if bad:
        print(f"{path.name}: skipped {bad} records with a bad CAS number, country code or company", file=sys.stderr)
    if problems:
        sys.exit(f"{path.name} refused:\n  " + "\n  ".join(problems))
    return src, recs, names, syns


def add_syns(syns, cas, items):
    for x in items:
        x = clean(x)
        if 2 <= len(x) <= 200:
            syns.setdefault(cas, []).append(x)


def norm_name(x):
    return re.sub(r"[^a-z0-9]+", " ", x.lower()).strip()


def dedupe(recs):
    seen, out = set(), []
    for r in recs:
        k = (r["src"], r["co"].upper(), r.get("site", "").upper(), r.get("city", "").upper(), r["cc"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return sorted(out, key=lambda r: (r["cc"], r.get("region", ""), r["co"].upper()))


def main():
    global OUT, SRC_DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate data/sources/*.json and stop")
    ap.add_argument("--sources", help="read source files from here instead of data/sources")
    ap.add_argument("--out", help="lookup data folder to update (default lookup/data)")
    a = ap.parse_args()
    if a.sources:
        SRC_DIR = pathlib.Path(a.sources)
    if a.out:
        OUT = pathlib.Path(a.out)

    sources, merged, names, syns = [], {}, {}, {}
    for p in sorted(SRC_DIR.glob("*.json")) if SRC_DIR.exists() else []:
        src, recs, nm, sy = load_source(p)
        src = {k: src[k] for k in ("id", "name", "url", "license", "licenseUrl", "retrieved", "note", "companyPlants") if k in src}
        src["records"] = sum(len(v) for v in recs.values())
        src["chemicals"] = len(recs)
        sources.append(src)
        for cas, rs in recs.items():
            merged.setdefault(cas, []).extend(rs)
        for cas, n in nm.items():
            names.setdefault(cas, n)
        for cas, n in sy.items():
            syns.setdefault(cas, []).extend(n)
    print(f"{len(sources)} source file(s), {sum(len(v) for v in merged.values())} records for {len(merged)} chemicals, names for {len(syns)}", file=sys.stderr)
    # A synonym shared by several CAS numbers is usually a group or trade-family name (like "ISO");
    # it still goes in, but searching it lists every chemical that carries it, so say so here.
    share = {}
    for cas, xs in syns.items():
        for x in xs:
            share.setdefault(norm_name(x), set()).add(cas)
    shared = sorted((k, v) for k, v in share.items() if k and len(v) >= 4)
    for k, v in shared[:20]:
        print(f"note: the name {k!r} is given for {len(v)} CAS numbers", file=sys.stderr)
    if len(shared) > 20:
        print(f"note: {len(shared) - 20} more names are shared by 4 or more CAS numbers", file=sys.stderr)
    if a.check:
        return

    idx_path = OUT / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    shards = [json.loads((OUT / "s" / f"{i:02d}.json").read_text(encoding="utf-8")) for i in range(SHARDS)]

    # 1. take out what an earlier run added
    removed = {k for sh in shards for k, v in sh.items() if v.get("globalOnly")}
    for sh in shards:
        for k in [k for k, v in sh.items() if v.get("globalOnly")]:
            del sh[k]
        for v in sh.values():
            v.pop("global", None)
    rows = [r[:7] for r in idx["chems"] if r[0] not in removed]
    if len(rows) != len(idx["chems"]) - len(removed):
        sys.exit("index.json and the shards disagree about which chemicals were added by this tool")

    load_tri()
    # 2. apply the source files
    pos = {r[0]: i for i, r in enumerate(rows)}
    added = 0
    xstats = {}
    for cas in sorted(merged, key=lambda c: (names.get(c, c).lower(), c)):
        recs = dedupe(merged[cas])
        sh = shard_of(cas)
        entry = shards[sh].get(cas)
        if entry is None:
            entry = shards[sh][cas] = {"name": names.get(cas, cas), "idType": "CASRN", "nat": {}, "sites": [], "globalOnly": True}
            rows.append([cas, entry["name"], 0, 0, sh, [], 0])
            pos[cas] = len(rows) - 1
            added += 1
        for r in recs:
            if r.get("cc") not in ("US", "ZZ"):  # EPA CDR and TRI cover US plants only
                continue
            k = cross_ref(r, entry["sites"], cas)
            if k:
                xstats[k] = xstats.get(k, 0) + 1
        entry["global"] = recs
        row = rows[pos[cas]]
        row.append(sorted({r["cc"] for r in recs if r["cc"] != "ZZ"} | ({"US"} if entry["sites"] else set())))

    # 3. extra names and synonyms, for name and * wildcard search (9th index field)
    skipped = named = 0
    for cas in sorted(syns):
        if cas not in pos:
            skipped += 1
            continue
        row = rows[pos[cas]]
        have = {norm_name(x) for x in [row[1]] + list(row[5] or [])}
        extra = []
        for x in syns[cas]:
            k = norm_name(x)
            if k and k not in have:
                have.add(k)
                extra.append(x)
        if extra:
            if len(row) == 7:
                row.append([])
            row.append(extra)
            named += 1

    for i, sh in enumerate(shards):
        (OUT / "s" / f"{i:02d}.json").write_text(json.dumps(sh, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    idx["chems"] = rows
    idx["meta"]["chemicals"] = len(rows)
    if sources:
        idx["meta"]["globalSources"] = sources
    else:
        idx["meta"].pop("globalSources", None)
    idx_path.write_text(json.dumps(idx, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"EPA CDR cross-reference: plant filled from CDR on {xstats.get('filled', 0)} records, "
          f"source plant confirmed by CDR on {xstats.get('confirmed', 0)}; "
          f"TRI {TRI['year'] or '(no file yet)'}: plant filled on {xstats.get('tri-filled', 0)}, confirmed on {xstats.get('tri-confirmed', 0)}; "
          f"{sum(len(v) for v in merged.values()) - sum(xstats.values())} with no CDR match", file=sys.stderr)
    print(f"merged into {len(merged)} chemicals ({added} new, not in CDR); extra names on {named} chemicals"
          f" ({skipped} name-only CAS numbers not in the lookup, skipped); index now {len(rows)} chemicals", file=sys.stderr)


if __name__ == "__main__":
    main()
