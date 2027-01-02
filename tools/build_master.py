#!/usr/bin/env python3
"""Build the master table: one row per chemical + company + plant, from every source already in the
repo, with duplicates merged and each row keeping the sources it came from.

Sources (all public):
  - EPA CDR 2024 (lookup/data/s/*.json "sites"): manufacture and import sites with volume bands
  - company pages (lookup/data/s/*.json "global", from tools/merge_sources.py)
  - EPA TRI 2025 (data/tri/tri-<year>.json): facilities that reported releasing or handling a
    chemical. TRI is not production, so TRI-only rows say so in their role.
  - EPA pesticide registrations (lookup/data/pesticides.json): the registrant of each product
    holding an active ingredient. Registrants are label holders; their plants are not per product.
End-use industries come from data/enduse.json (our own words) plus each company row's category.

Writes lookup/data/master/core.json (everything but TRI-only rows), lookup/data/master/tri.json
(TRI-only rows, loaded on demand by the page) and, with --xlsx OUT, an Excel workbook with the full
master table as a native Excel Table.

    python3 -I tools/build_master.py [--xlsx OUT.xlsx]
"""
import glob, json, pathlib, re, sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_sources import CDR_PARENTS  # noqa: E402

DATA = ROOT / "lookup" / "data"
OUT = DATA / "master"
SRC = ["EPA CDR 2024", "EPA TRI", "EPA pesticide registrations", "Company page"]
CDR, TRI, PEST, COMP = 1, 2, 4, 8
ROLE_CDR = {"Manufacture": "Makes", "Manufacture + import": "Makes and imports", "Import": "Imports",
            "Not reported": "Reported, activity not stated", "Withheld": "Reported, activity withheld"}
ROLE_TRI = "Handles or releases (TRI)"
ROLE_PEST = "Pesticide registrant"
ROLE_COMP = "Makes (company page)"
ROLE_CAT = "Sells (company catalog)"
SUFFIX = re.compile(r"[,.]?\s+(KGAA|& CO|INC|INCORPORATED|LLC|L\.L\.C|CORP|CORPORATION|CO|COMPANY|LTD|LP|L\.P|PLC|SA|SE|AG|NV|N\.V|BV|GMBH|HOLDINGS?|GROUP)\.?$", re.I)


# Parents too broad to map to one company-page company: decide by the facility name instead.
BROAD = {"BERKSHIRE": ("Berkshire Hathaway", {"OXY": "OxyChem", "OCCIDENTAL": "OxyChem"}),
         "KOCH": ("Koch", {"INVISTA": "INVISTA"})}


def canon(name, fac=""):
    """Our company name for a CDR/TRI parent (with its facility name) or a company-page company."""
    u = (name or "").upper()
    for k, (default, by_fac) in BROAD.items():
        if k in u:
            f = (fac or "").upper()
            return next((v for kk, v in by_fac.items() if kk in f), default)
    for co, keys in CDR_PARENTS.items():
        if any(k in u for k in keys):
            return co
    n = (name or "").strip()
    for _ in range(3):
        n = SUFFIX.sub("", n).strip(" ,.")
    return n.title() if n.isupper() else n


def ind_for_name(name):
    n = name.lower()
    if "(petroleum)" in n or n.startswith(("fuels,", "kerosine", "gasoline", "fuel oil")):
        return ["Energy and fuels", "Oil and gas"]
    return []


def main():
    meta = json.loads((DATA / "index.json").read_text(encoding="utf-8"))["meta"]
    enduse = json.loads((ROOT / "data" / "enduse.json").read_text(encoding="utf-8"))
    srcmeta = {s["id"]: s for s in meta.get("globalSources", [])}
    names = {}       # cas -> name
    rows = {}        # key -> row dict
    order = []

    def add(key, row):
        if key in rows:
            r = rows[key]
            r["src"] |= row["src"]
            for k in ("trade", "cat", "desc", "url", "soldIn", "note", "vol", "plantName", "srcName", "hs"):
                if row.get(k) and not r.get(k):
                    r[k] = row[k]
            if row.get("trade") and r.get("trade") and row["trade"] != r["trade"]:  # keep every grade name from every source
                have = [t.strip() for t in r["trade"].split(";") if t.strip()]
                for t in (t.strip() for t in row["trade"].split(";")):
                    if t and t.lower() not in {h.lower() for h in have}:
                        have.append(t)
                r["trade"] = "; ".join(have)
            if row["role"] in (ROLE_COMP,) and r["role"] in (ROLE_TRI, "Reported, activity not stated", "Reported, activity withheld"):
                r["role"] = ROLE_COMP
            return r
        rows[key] = row
        order.append(key)
        return row

    # 1. EPA CDR sites, then company rows that sit on top of them
    for i in range(meta["shards"]):
        shard = json.loads((DATA / "s" / f"{i:02d}.json").read_text(encoding="utf-8"))
        for cas, ch in shard.items():
            names[cas] = ch["name"]
            sitekeys = {}
            for j, s in enumerate(ch.get("sites", [])):
                co = canon(s["co"], s["site"]) if not s["co"].startswith("Company withheld") else "Company withheld (CBI)"
                withheld = s["site"].startswith("Site withheld") or co.startswith("Company withheld")
                vol = ""
                pv = s.get("pv") or {}
                for y in sorted(pv, reverse=True):
                    if pv[y] and "Withheld" not in pv[y]:
                        vol = f"{pv[y]} ({y})"
                        break
                key = (cas, co, "withheld", j) if withheld else (cas, co, s["city"].lower(), s["st"])
                add(key, {"cas": cas, "co": co, "plantName": s["site"], "city": s["city"], "st": s["st"], "cc": "US",
                          "role": ROLE_CDR.get(s["act"], s["act"]), "src": CDR, "vol": vol})
                if not withheld:
                    sitekeys[f"{s['site']}, {s['city']}, {s['st']}"] = key
            for g in ch.get("global", []):
                co = g["co"]
                src = srcmeta.get(g.get("src"), {})
                comp = {"cas": cas, "co": co, "src": COMP, "trade": g.get("trade", ""), "cat": g.get("cat", ""),
                        "desc": g.get("desc", ""), "url": g.get("url", ""), "soldIn": g.get("soldIn", ""), "hs": g.get("hs", ""),
                        "note": g.get("plantNote", ""), "vol": g.get("vol", ""), "srcName": src.get("name", g.get("src", "")),
                        "role": ROLE_COMP if g.get("act") == "Manufacture" else ROLE_CAT}
                if g.get("city"):
                    add((cas, co, g["city"].lower(), g.get("region", "")),
                        dict(comp, plantName=g.get("site", ""), city=g["city"], st=g.get("region", ""), cc=g.get("cc", "US")))
                elif g.get("cdrSites") and g.get("plantSource"):
                    for ps in g["cdrSites"]:
                        k = sitekeys.get(ps)
                        if k:
                            add(k, dict(comp, role=rows[k]["role"], plantName=""))
                elif g.get("site"):  # named plant without a city (e.g. a country-level plant)
                    add((cas, co, g["site"].lower(), g.get("cc", "")),
                        dict(comp, plantName=g["site"], city="", st=g.get("region", ""), cc=g.get("cc", "")))
                else:
                    add((cas, co, "", "not stated"), dict(comp, plantName="Plant not stated", city="", st="", cc=g.get("cc", "ZZ")))

    # 2. EPA TRI: merge into matching rows, else TRI-only rows
    trifile = sorted((ROOT / "data" / "tri").glob("tri-*.json"))
    triyear = ""
    if trifile:
        t = json.loads(trifile[-1].read_text(encoding="utf-8"))
        triyear = str(t["meta"]["year"])
        SRC[1] = f"EPA TRI {triyear}"
        for cas, chem, fac, city, st, parent, trifid in t["rows"]:
            names.setdefault(cas, chem)
            co = canon(parent if parent and parent != "NA" else fac, fac)
            add((cas, co, city.lower(), st), {"cas": cas, "co": co, "plantName": fac, "city": city, "st": st, "cc": "US",
                                               "role": ROLE_TRI, "src": TRI})

    # 3. EPA pesticide registrants
    pest = json.loads((DATA / "pesticides.json").read_text(encoding="utf-8"))
    pnames = json.loads((DATA / "pestnames.json").read_text(encoding="utf-8"))["names"]
    regs, prods = pest["registrants"], pest["products"]
    for cas, plist in pest["cas"].items():
        if cas not in names and pnames.get(cas):
            names[cas] = pnames[cas][0]
        seen = {}
        for pi, pct in plist:
            r = prods[pi][2]
            seen[r] = seen.get(r, 0) + 1
        for ri, n in seen.items():
            co = canon(regs[ri][0])
            add((cas, co, "registrant", ""), {"cas": cas, "co": co, "plantName": f"Registrant of {n} product{'s' if n > 1 else ''}; plant not stated",
                                              "city": "", "st": "", "cc": "US", "role": ROLE_PEST, "src": PEST})

    # Dictionaries
    inds = list(dict.fromkeys(enduse["industries"] + ["Plastics and polymers", "Other"]))
    ind_ix = {x: i for i, x in enumerate(inds)}
    roles = [ROLE_CDR["Manufacture"], ROLE_CDR["Manufacture + import"], ROLE_COMP, ROLE_CAT, ROLE_CDR["Import"],
             ROLE_PEST, ROLE_CDR["Not reported"], ROLE_CDR["Withheld"], ROLE_TRI]
    role_ix = {x: i for i, x in enumerate(roles)}
    chem_ix, chems = {}, []
    co_ix, cos = {}, []
    pl_ix, pls = {}, []
    vol_ix, vols = {"": 0}, [""]
    core, tri, ext = [], [], []

    def ci(cas):
        if cas not in chem_ix:
            nm = names.get(cas, cas)
            tags = [ind_ix[x] for x in enduse["cas"].get(cas, []) + ind_for_name(nm) if x in ind_ix]
            chem_ix[cas] = len(chems)
            chems.append([cas, nm, sorted(set(tags))])
        return chem_ix[cas]

    def ix(d, lst, v):
        if v not in d:
            d[v] = len(lst)
            lst.append(v)
        return d[v]

    full = []
    for k in order:
        r = rows[k]
        c = ci(r["cas"])
        if r.get("cat"):  # company-page category adds to the chemical's industries
            for x in r["cat"].split(";"):
                x = x.strip()
                if x in ind_ix and ind_ix[x] not in chems[c][2]:
                    chems[c][2].append(ind_ix[x])
        e = -1
        if r["src"] & COMP:
            e = len(ext)
            ext.append([r.get("trade", ""), r.get("cat", ""), r.get("desc", ""), r.get("url", ""), r.get("soldIn", ""), r.get("note", ""), r.get("srcName", "")])
        row = [c, ix(co_ix, cos, r["co"]), ix(pl_ix, pls, (r.get("plantName", ""), r.get("city", ""), r.get("st", ""), r.get("cc", ""))),
               role_ix[r["role"]], r["src"], ix(vol_ix, vols, r.get("vol", "")), e]
        (tri if r["src"] == TRI else core).append(row)
        full.append(r)
    for c in chems:
        c[2].sort()

    OUT.mkdir(parents=True, exist_ok=True)
    m = {"built": date.today().isoformat(), "sources": SRC, "roles": roles, "industries": inds,
         "counts": {"rows": len(full), "core": len(core), "tri": len(tri), "chemicals": len(chems), "companies": len(cos), "plants": len(pls)},
         "note": "One row per chemical, company and plant. Roles: Makes and Imports come from EPA CDR 2024; Makes (company page) from the company's own site; "
                 "Pesticide registrant from EPA pesticide registrations; Handles or releases from EPA TRI, which is not production."}
    core_doc = {"meta": m, "chem": chems, "co": cos, "pl": [list(p) for p in pls], "vol": vols, "ext": ext, "rows": core}
    (OUT / "core.json").write_text(json.dumps(core_doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (OUT / "tri.json").write_text(json.dumps({"rows": tri}, separators=(",", ":")), encoding="utf-8")
    print(f"master: {len(full)} rows ({len(core)} core, {len(tri)} TRI-only), {len(chems)} chemicals, {len(cos)} companies, {len(pls)} plants")
    print(f"sizes: core.json {(OUT / 'core.json').stat().st_size // 1024} KB, tri.json {(OUT / 'tri.json').stat().st_size // 1024} KB")
    return full, chems, inds, names


def export_xlsx(out, full, chems, inds):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo
    cols = [("Chemical name", 38), ("CAS", 13), ("HS code", 10), ("Company", 24), ("Plant", 34), ("City", 16), ("State or region", 9),
            ("Country", 9), ("Role", 22), ("Trade names", 22), ("Volume", 24), ("Category", 26), ("End-use industries", 40),
            ("Description", 50), ("Sold in", 20), ("Plant note", 36), ("Sources", 30), ("Source link", 45)]
    cmap = {c[0]: c for c in chems}
    wb = Workbook(write_only=False)
    ws = wb.active
    ws.title = "Master"
    ws.append([c for c, _ in cols])
    n = 0
    for r in sorted(full, key=lambda r: (cmap[r["cas"]][1].lower(), r["co"].lower(), r.get("city", ""))):
        ch = cmap[r["cas"]]
        srcs = "; ".join(s for b, s in zip((CDR, TRI, PEST, COMP), SRC) if r["src"] & b)
        if r["src"] & COMP and r.get("srcName"):
            srcs = srcs.replace("Company page", f"Company page ({r['srcName']})")
        ws.append([ch[1], r["cas"], r.get("hs", ""), r["co"], r.get("plantName", ""), r.get("city", ""), r.get("st", ""),
                   "" if r.get("cc") == "ZZ" else r.get("cc", ""), r["role"], r.get("trade", ""), r.get("vol", ""), r.get("cat", ""),
                   "; ".join(inds[i] for i in ch[2]), r.get("desc", ""), r.get("soldIn", ""), r.get("note", ""), srcs, r.get("url", "")])
        n += 1
    for i, (_, w) in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    t = Table(displayName="Master", ref=f"A1:{get_column_letter(len(cols))}{n + 1}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t)
    ws.freeze_panes = "B2"
    ws2 = wb.create_sheet("About")
    for line in ["cacho55 master table: one row per chemical, company and plant.",
                 f"Built {date.today().isoformat()} from public sources: " + ", ".join(SRC) + ".",
                 "Role: 'Makes' and 'Imports' are what the site reported to EPA CDR 2024. 'Makes (company page)' is from the company's own site.",
                 "'Handles or releases (TRI)' means the site reported the chemical to EPA's Toxics Release Inventory; that is not proof it makes it.",
                 "'Pesticide registrant' is the company holding an EPA registration for a product with that active ingredient; its plant is not stated per product.",
                 "End-use industries are cacho55's own tags, plus each company row's category. Blank means not tagged yet.",
                 "Company withheld (CBI) / Site withheld: EPA keeps that company or site confidential."]:
        ws2.append([line])
    ws2.column_dimensions["A"].width = 140
    wb.save(out)
    print(f"{n} rows -> {out}")


if __name__ == "__main__":
    full, chems, inds, _ = main()
    if "--xlsx" in sys.argv:
        export_xlsx(sys.argv[sys.argv.index("--xlsx") + 1], full, chems, inds)
