#!/usr/bin/env python3
"""Export the producer records in data/sources/*.json as an Excel workbook with a native Excel Table.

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
        ("Sold in", 30), ("Source", 28), ("Source link", 50), ("Retrieved", 11)]

def main(out):
    wb = Workbook(); ws = wb.active; ws.title = "Producers"
    ws.append([c for c, _ in COLS])
    n = 0
    for p in sorted((ROOT / "data" / "sources").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8")); src = d["source"]
        for r in d.get("records", []):
            plant = r.get("plant") or ", ".join(x for x in (r.get("site"), r.get("city"), r.get("region"), r.get("cc") if r.get("cc") != "ZZ" else "") if x)
            ws.append([r.get("name", ""), r["cas"], r.get("hs", ""), r.get("co", ""), plant, r.get("plantNote", ""), r.get("trade", ""),
                       r.get("vol", ""), r.get("cat", ""), r.get("desc", ""), r.get("soldIn", ""), src["name"], r.get("url", ""), src.get("retrieved", "")])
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
