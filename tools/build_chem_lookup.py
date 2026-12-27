#!/usr/bin/env python3
"""Build the data files for the Made in America Chemicals lookup (cacho55.com).

Source: EPA TSCA Chemical Data Reporting (CDR), public database, CSV version,
from https://www.epa.gov/chemical-data-reporting/access-chemical-data-reporting-data
Pass the "Manufacture-Import Information" CSV (or the zip holding it), and
optionally the "Nationally Aggregated Production Volumes" CSV:

    python3 tools/build_chem_lookup.py "2024 CDR Manufacture-Import Information.csv" \
        --national "2024 CDR Nationally Aggregated Production Volumes.csv"

It writes
    lookup/data/index.json      one small row per chemical, for search
    lookup/data/s/NN.json       site detail, split into shards
The page (lookup/index.html + app.js) loads index.json, then only the one
shard it needs for the chemical a visitor opens.

EPA's files are Windows-1252 text, not UTF-8 (the range dashes are byte 0x96);
the reader tries UTF-8 first and falls back.

What EPA withholds shows up as the text "CBI" (confidential business
information) in a field: a site's name and location, its parent company, its
activity, or its volume. The page says "withheld" wherever that happens.

Optional: data/chem-aliases.json adds other names (common or trade names)
that point at a CAS number. CDR has no trade names, so this file is the only
place they come from. Format:
    {"aliases": [{"name": "Some trade name", "cas": "123-45-6", "source": "where it came from"}]}

Column names are matched loosely, because EPA changes them a little between
reporting cycles. Run with --columns to print what was matched.
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "lookup" / "data"
ALIASES = ROOT / "data" / "chem-aliases.json"
RATINGS = ROOT / "data" / "model-ratings.json"
SHARDS = 32

csv.field_size_limit(sys.maxsize)


def norm_header(h):
    h = (h or "").replace("\ufeff", "").upper()
    h = re.sub(r"[\s_]+", " ", h)
    h = re.sub(r"\s*/\s*", "/", h)
    return h.strip()


# logical field -> list of regexes tried in order against normalised headers
WANT = {
    "name": [r"^CHEMICAL NAME$", r"CHEMICAL NAME"],
    "id": [r"^CHEMICAL ID$", r"^CAS ?(RN|NUMBER)?$", r"CHEMICAL ID(?! W/O)(?! TYPE)"],
    "idtype": [r"CHEMICAL ID TYPE"],
    "parent": [r"STANDARDIZED PARENT COMPANY NAME", r"DOMESTIC PARENT COMPANY NAME", r"PARENT COMPANY NAME"],
    "site": [r"^SITE NAME$", r"SITE NAME"],
    "city": [r"^SITE CITY$", r"SITE CITY"],
    "state": [r"^SITE STATE$", r"SITE STATE"],
    "activity": [r"^ACTIVITY$", r"ACTIVITY"],
    "never": [r"CHEM(ICAL)? NEVER AT SITE"],
}


def find_cols(headers):
    nh = [norm_header(h) for h in headers]
    cols = {}
    for key, pats in WANT.items():
        for p in pats:
            hit = next((i for i, h in enumerate(nh) if re.search(p, h)), None)
            if hit is not None:
                cols[key] = hit
                break
    years = {}
    for i, h in enumerate(nh):
        m = re.match(r"^(\d{4}) NATIONALLY AGGREGATED PV", h)
        if m:
            years.setdefault(m.group(1), {})["nat"] = i
            continue
        m = re.match(r"^(\d{4}) (DOMESTIC |IMPORT )?PV$", h)
        if m:
            kind = (m.group(2) or "TOTAL").strip().lower()
            years.setdefault(m.group(1), {})[kind] = i
    cols["years"] = years
    return cols


def looks_like_site_file(headers):
    c = find_cols(headers)
    return all(k in c for k in ("name", "id", "site", "city", "state")) and any(
        "total" in d or "domestic" in d for d in c["years"].values())


def decode(raw):
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def read_csv(path, want_site=True):
    """Return (headers, rows) for a CDR CSV, or for the site CSV inside a zip."""
    path = pathlib.Path(path)
    if path.suffix.lower() == ".zip":
        zf = zipfile.ZipFile(path)
        for n in (n for n in zf.namelist() if n.lower().endswith(".csv")):
            rd = csv.reader(io.StringIO(decode(zf.read(n))))
            head = next(rd, [])
            if not want_site or looks_like_site_file(head):
                print(f"Using {n} from the zip", file=sys.stderr)
                return head, list(rd)
        sys.exit("No CSV in the zip has chemical, site and production-volume columns.")
    rd = csv.reader(io.StringIO(decode(path.read_bytes())))
    head = next(rd)
    if want_site and not looks_like_site_file(head):
        sys.exit("This CSV doesn't have chemical, site and production-volume columns. Run with --columns to see its headers.")
    return head, list(rd)


def clean(v):
    return re.sub(r"\s+", " ", (v or "").strip())


def is_cbi(v):
    return clean(v).upper() in ("CBI", "CBI CBI")


def cas_key(v, idtype=""):
    """Chemical ID as one key. EPA sometimes prints a CAS number without its dashes;
    put them back (checking the CAS check digit) so both spellings land together.
    Accession numbers are left as they are."""
    k = clean(v).upper()
    if re.fullmatch(r"\d{5,10}", k) and "accession" not in idtype.lower():
        body, chk = k[:-1], int(k[-1])
        if sum(int(d) * (i + 1) for i, d in enumerate(reversed(body))) % 10 == chk:
            return f"{k[:-3]}-{k[-3:-1]}-{k[-1]}"
    return k


NUM_RE = re.compile(r"^-?[\d,]+(\.\d+)?$")
BANDS = [  # upper bound (exclusive) in lb, label
    (25_000, "Under 25,000 lb"),
    (100_000, "25,000 – 100,000 lb"),
    (1_000_000, "100,000 – 1 million lb"),
    (10_000_000, "1 – 10 million lb"),
    (50_000_000, "10 – 50 million lb"),
    (100_000_000, "50 – 100 million lb"),
    (1_000_000_000, "100 million – 1 billion lb"),
    (float("inf"), "Over 1 billion lb"),
]
WITHHELD = "Withheld (CBI)"


def band(v):
    """Turn a reported site volume into a band label. None means not reported."""
    v = clean(v)
    if not v or v.upper() == "NKRA":
        return None
    if is_cbi(v) or "withheld" in v.lower():
        return WITHHELD
    if NUM_RE.match(v):
        n = float(v.replace(",", ""))
        if n <= 0:
            return "0 lb"
        for top, label in BANDS:
            if n < top:
                return label
    return v


def nat_label(v):
    """EPA's national range ("10,000,000 – <25,000,000") or a small exact figure, in lb."""
    v = clean(v)
    if not v:
        return None
    if is_cbi(v) or "withheld" in v.lower():
        return WITHHELD
    v = re.sub(r"\s*[–-]\s*<\s*", " – <", v)
    return v if v.lower().endswith(("lb", "lbs")) else v + " lb"


def activity(v):
    v = clean(v)
    if not v:
        return "Not reported"
    if is_cbi(v):
        return "Withheld"
    return {"manufacture": "Manufacture", "import": "Import", "both": "Manufacture + import"}.get(v.lower(), v)


def is_mfg(act):
    return act in ("Manufacture", "Manufacture + import")


def shard_of(key):
    return int(hashlib.sha1(key.encode()).hexdigest(), 16) % SHARDS


def title_city(v):
    return " ".join(w.capitalize() if w.isalpha() else w for w in v.split())


GULF = {"TX", "LA", "MS", "AL"}
BIG_BANDS = {"1 – 10 million lb", "10 – 50 million lb", "50 – 100 million lb", "100 million – 1 billion lb", "Over 1 billion lb", WITHHELD}


def nat_bounds(v):
    """(low, high) pounds for a national volume label, or None."""
    if not v or v == WITHHELD:
        return None
    nums = [float(x.replace(",", "")) for x in re.findall(r"[\d,]*\d", v)]
    if not nums:
        return None
    if v.startswith("<"):
        return (0.0, nums[0])
    if len(nums) >= 2:
        return (nums[0], nums[1])
    return (nums[0], nums[0])


def scorecard(ch, sites, years):
    """Supply scorecard from the public CDR data, built the same way as the Tomich coatings model
    (sub-scores added up, +2 for a single source):
      suppliers  - significant US manufacturing sites: 6+ = 1, 3-5 = 2, 0-2 = 3
      geography  - share of those sites in one state: under 40% = 1, 40-69% = 2, 70%+ = 3
      trend      - national volume, first vs latest year: up or flat = 1, unclear = 2, down = 3
      single     - +2 when only one significant site
    Total 3-11: High 8+, Medium 6-7, Low 5 or less. No US manufacturer on record = High.
    A significant site reported 1 million lb or more in the latest year, or withheld its volume;
    for chemicals whose national volume is under 1 million lb, every manufacturing site counts."""
    latest = years[-1]
    mfg = [s for s in sites if is_mfg(s["act"])]
    nat_now = nat_bounds(ch["nat"].get(latest))
    small = nat_now is not None and nat_now[1] <= 1_000_000
    sig = mfg if small else [s for s in mfg if s["pv"].get(latest) in BIG_BANDS]
    n = len(sig)
    known_act = [s for s in sites if s["act"] in ("Manufacture", "Import", "Manufacture + import")]
    imp_share = sum(1 for s in known_act if s["act"] == "Import") / len(known_act) if known_act else None
    states = [s["st"] for s in sig if s["st"]]
    top_state = top_share = gulf_share = None
    if states:
        cnt = {}
        for st in states:
            cnt[st] = cnt.get(st, 0) + 1
        top_state = max(cnt, key=cnt.get)
        top_share = cnt[top_state] / len(states)
        gulf_share = sum(1 for st in states if st in GULF) / len(states)
    withheld = sum(1 for s in mfg if s["pv"].get(latest) == WITHHELD or s["site"].startswith("Site withheld"))
    trend = None
    b0, b1 = nat_bounds(ch["nat"].get(years[0])), nat_bounds(ch["nat"].get(latest))
    if b0 and b1:
        if b1[1] <= b0[0] and b1 != b0:
            trend = "down"
        elif b1[0] >= b0[1] and b1 != b0:
            trend = "up"
        else:
            trend = "flat"
    if n == 0:
        sc = {"label": "High", "points": None, "parts": None}
    else:
        sup = 1 if n >= 6 else 2 if n >= 3 else 3
        geo = 2 if top_share is None else 1 if top_share < 0.4 else 2 if top_share < 0.7 else 3
        trd = 3 if trend == "down" else 1 if trend in ("up", "flat") else 2
        single = 2 if n == 1 else 0
        pts = sup + geo + trd + single
        sc = {"label": "High" if pts >= 8 else "Medium" if pts >= 6 else "Low", "points": pts,
              "parts": {"suppliers": sup, "geography": geo, "trend": trd, "single": single}}
    sc.update({
        "mfg": len(mfg),
        "sig": n,
        "topState": top_state,
        "topShare": round(top_share, 2) if top_share is not None else None,
        "gulfShare": round(gulf_share, 2) if gulf_share is not None else None,
        "importShare": round(imp_share, 2) if imp_share is not None else None,
        "trend": trend,
        "trendYears": [years[0], latest],
        "withheld": withheld,
        "confidence": "Low" if not mfg or withheld / len(mfg) > 0.6 else "Medium" if withheld / len(mfg) > 0.3 else "High",
    })
    return sc


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="CDR Manufacture-Import Information CSV, or the public CSV zip")
    ap.add_argument("--national", help="CDR Nationally Aggregated Production Volumes CSV (adds chemicals with no public site)")
    ap.add_argument("--columns", action="store_true", help="print the matched columns and stop")
    ap.add_argument("--cycle", default="2024", help="CDR reporting cycle (default 2024)")
    ap.add_argument("--published", default="2026-04-16", help="date EPA published this cycle's public data")
    ap.add_argument("--out", help="write here instead of lookup/data (for testing)")
    a = ap.parse_args()
    if a.out:
        OUT = pathlib.Path(a.out)

    headers, rows = read_csv(a.source)
    c = find_cols(headers)
    if a.columns:
        for k, v in c.items():
            print(k, "->", {y: {kk: headers[i] for kk, i in d.items()} for y, d in v.items()} if k == "years" else headers[v])
        return
    years = sorted(y for y, d in c["years"].items() if "total" in d or "domestic" in d)
    latest = years[-1]

    def g(row, key):
        i = c.get(key)
        return clean(row[i]) if i is not None and i < len(row) else ""

    def cell(row, i):
        return row[i] if i is not None and i < len(row) else ""

    chems = {}
    nrows = 0
    for n, row in enumerate(rows):
        key = cas_key(g(row, "id"), g(row, "idtype"))
        if not key:
            continue
        nrows += 1
        ch = chems.setdefault(key, {"name": g(row, "name"), "idType": g(row, "idtype"), "nat": {}, "sites": {}})
        for y, d in c["years"].items():
            if "nat" in d and not ch["nat"].get(y):
                nv = nat_label(cell(row, d["nat"]))
                if nv:
                    ch["nat"][y] = nv
        pv = {}
        for y, d in c["years"].items():
            b = None
            for kind in ("domestic", "total"):  # domestic production if split out and non-zero, else the total
                if kind in d:
                    b = band(cell(row, d[kind]))
                    if b and b != "0 lb":
                        break
            if b:
                pv[y] = b
        site, city, st = g(row, "site"), g(row, "city"), g(row, "state")
        hidden = is_cbi(site) or is_cbi(city) or not site
        # a withheld site can't be matched to another row, so each one counts on its own
        sid = ("#", n) if hidden else (site.upper(), city.upper(), st.upper())
        parent = g(row, "parent")
        act = activity(g(row, "activity"))
        s = ch["sites"].get(sid)
        if s is None:
            s = ch["sites"][sid] = {
                "co": "Company withheld (CBI)" if is_cbi(parent) or not parent else parent,
                "site": "Site withheld (CBI)" if hidden else site,
                "city": "" if hidden else title_city(city),
                "st": "" if hidden or is_cbi(st) else st.upper(),
                "act": act,
                "pv": {},
            }
        elif s["act"] != act:
            acts = {s["act"], act}
            if {"Manufacture", "Import"} <= acts or "Manufacture + import" in acts:
                s["act"] = "Manufacture + import"
            elif s["act"] in ("Not reported", "Withheld"):
                s["act"] = act
        for y, b in pv.items():
            old = s["pv"].get(y)
            if old is None or (old == WITHHELD and b != WITHHELD):
                s["pv"][y] = b
        if g(row, "never").lower() == "yes":
            s["never"] = 1

    national_only = 0
    if a.national:
        nh, nat_rows = read_csv(a.national, want_site=False)
        ncol = find_cols(nh)
        for row in nat_rows:
            key = cas_key(cell(row, ncol.get("id")), clean(cell(row, ncol.get("idtype"))))
            if not key:
                continue
            ch = chems.get(key)
            if ch is None:
                ch = chems[key] = {"name": clean(cell(row, ncol.get("name"))), "idType": clean(cell(row, ncol.get("idtype"))), "nat": {}, "sites": {}}
                national_only += 1
            for y, d in ncol["years"].items():
                if "nat" in d and not ch["nat"].get(y):
                    nv = nat_label(cell(row, d["nat"]))
                    if nv:
                        ch["nat"][y] = nv

    ratings = {}
    if RATINGS.exists():
        rd = json.loads(RATINGS.read_text(encoding="utf-8"))
        for r in rd.get("ratings", []):
            ratings[cas_key(r["cas"])] = {"rating": r["rating"], "material": r["material"], "source": rd.get("source", "")}

    aliases = {}
    if ALIASES.exists():
        for al in json.loads(ALIASES.read_text(encoding="utf-8")).get("aliases", []):
            k = cas_key(al.get("cas"))
            if k in chems and al.get("name"):
                aliases.setdefault(k, []).append(clean(al["name"]))

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "s").mkdir(exist_ok=True)
    shards = [dict() for _ in range(SHARDS)]
    index = []
    for key, ch in sorted(chems.items(), key=lambda kv: kv[1]["name"].lower()):
        sites = sorted(ch["sites"].values(), key=lambda s: (not is_mfg(s["act"]), s["site"].startswith("Site withheld"), s["st"], s["city"], s["co"].lower()))
        mfg = sum(1 for s in sites if is_mfg(s["act"]))
        sh = shard_of(key)
        sc = scorecard(ch, sites, years)
        if key in ratings:
            sc["model"] = ratings[key]
        shards[sh][key] = {"name": ch["name"], "idType": ch["idType"], "nat": ch["nat"], "sites": sites, "score": sc}
        index.append([key, ch["name"], len(sites), mfg, sh, aliases.get(key, []), sc["label"][0]])
    for i, sh in enumerate(shards):
        (OUT / "s" / f"{i:02d}.json").write_text(json.dumps(sh, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    meta = {
        "source": "US EPA TSCA Chemical Data Reporting (CDR), public database",
        "sourceUrl": "https://www.epa.gov/chemical-data-reporting/access-chemical-data-reporting-data",
        "cycle": a.cycle,
        "published": a.published,
        "years": years,
        "latestYear": latest,
        "built": dt.date.today().isoformat(),
        "chemicals": len(index),
        "rows": nrows,
        "shards": SHARDS,
    }
    (OUT / "index.json").write_text(json.dumps({"meta": meta, "chems": index}, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"{nrows} site rows -> {len(index)} chemicals ({national_only} only in the national file), "
          f"{sum(r[2] for r in index)} site records, {sum(r[3] for r in index)} manufacturing, years {years}", file=sys.stderr)


if __name__ == "__main__":
    main()
