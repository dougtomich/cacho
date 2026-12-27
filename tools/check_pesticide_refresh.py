#!/usr/bin/env python3
"""Compare a fresh EPA pesticide build with the one already published.

Exits 1, so the monthly job stops without committing, when the new data is missing
or shrank sharply: fewer products, CAS numbers, registrants, names or matched plants
than MIN_SHARE of the current data.

Usage: python3 -I tools/check_pesticide_refresh.py OLD_DIR NEW_DIR
"""
import json, sys
from pathlib import Path

MIN_SHARE = 0.9


def counts(d):
    d = Path(d)
    pest = json.loads((d / "pesticides.json").read_text(encoding="utf-8"))
    names = json.loads((d / "pestnames.json").read_text(encoding="utf-8"))
    cos = json.loads((d / "companies.json").read_text(encoding="utf-8"))
    return {
        "products": len(pest["products"]),
        "cas": len(pest["cas"]),
        "registrants": len(pest["registrants"]),
        "plants matched": sum(len(v) for v in pest.get("plants", {}).values()),
        "names": sum(len(v) for v in names["names"].values()),
        "company sites (CDR)": len(cos["cdr"]["sites"]),
    }


def main():
    old_dir, new_dir = sys.argv[1], sys.argv[2]
    try:
        new = counts(new_dir)
    except Exception as e:  # missing or unreadable output
        print(f"New data can't be read: {e}")
        return 1
    try:
        old = counts(old_dir)
    except Exception:
        old = {}
    bad = []
    for k, v in new.items():
        o = old.get(k)
        print(f"{k}: {o} -> {v}")
        if v == 0 or (o and v < o * MIN_SHARE):
            bad.append(k)
    if bad:
        print("Stopping: these dropped sharply or are empty: " + ", ".join(bad))
        return 1
    print("Checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
