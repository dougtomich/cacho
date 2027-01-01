#!/usr/bin/env python3
"""Export the merged producer records (lookup/data shards, after tools/merge_sources.py) as an Excel
workbook with a native Excel Table, including the EPA CDR cross-reference.

Columns follow Doug's layout (Dec 31 2026): chemical name first, then CAS, HS code, manufacturer,
plant location, trade name, volume, category, description, sold in, source link. Blank means the
source doesn't say. Needs openpyxl.

    python3 -I tools/export_xlsx.py OUT.xlsx
"""
import json, pathlib, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLS = [("Chemical name", 38), ("CAS", 13), ("HS code", 10), ("Manufacturer", 16), ("Plant location", 26),
        ("Plant note", 40), ("Trade name", 22), ("Volume", 12), ("Category", 28), ("Description", 60),
        ("Sold in", 30), ("Source", 28), ("Source link", 50), ("Retrieved", 11),
        ("Plant source", 26), ("EPA CDR sites, same company", 40), ("EPA TRI sites, same company", 40)]

def main(out):
    wb = Workbook(); ws = wb.active; ws.title = "Producers"
    ws.append([c for c, _ in COLS])
    n = 0
    meta = json.loads((ROOT / "lookup" / "data" / "index.json").read_text(encoding="utf-8"))["meta"]
    srcs = {x["id"]: x for x in meta.get("globalSources", [])}
    rows = []
    for i in range(meta["shards"]):
        for cas, ch in json.loads((ROOT / "lookup" / "data" / "s" / f"{i:02d}.json").read_text(encoding="utf-8")).items():
            for r in ch.get("global", []):
                src = srcs.get(r["src"], {"name": r["src"]})
                plant = r.get("plant") or ", ".join(x for x in (r.get("site"), r.get("city"), r.get("region"), r.get("cc") if r.get("cc") != "ZZ" else "") if x)
                rows.append([r.get("name") or ch["name"], cas, r.get("hs", ""), r.get("co", ""), plant,
                             r.get("plantNote", "") if not r.get("plantSource") else "", r.get("trade", ""), r.get("vol", ""), r.get("cat", ""),
                             r.get("desc", ""), r.get("soldIn", ""), src["name"], r.get("url", ""), src.get("retrieved", ""),
                             r.get("plantSource", "Company source" if r.get("plant") != "Plant not stated" else ""), "; ".join(r.get("cdrSites", [])), "; ".join(r.get("triSites", []))])
    for row in sorted(rows, key=lambda x: (x[3].lower(), x[0].lower())):
        ws.append(row)
        n += 1
    for i, (_, w) in enumerate(COLS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(vertical="top", wrap_text=c.column in (6, 10))
    t = Table(displayName="Producers", ref=f"A1:{get_column_letter(len(COLS))}{n + 1}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t); ws.freeze_panes = "B2"
    wb.save(out)
    print(f"{n} rows -> {out}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "cacho55-producers.xlsx")
