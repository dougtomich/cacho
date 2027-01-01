#!/usr/bin/env python3
"""Rank Texas and Louisiana chemical producers by the volumes they reported to EPA CDR.

Reads the CDR shards in lookup/data and writes data/gulf-top-producers.json and .md: the top
companies by the summed midpoint of their sites' reported volume bands (latest year), counting
only manufacturing sites in TX and LA. CDR gives bands, not exact pounds, and many sites withhold
their volume (CBI), so the ranking is a rough order for choosing which company catalogs to read
next, not a market-share figure. Withheld volumes count as zero and are shown as a separate count.

    python3 -I tools/rank_gulf_producers.py [--top 30]
"""
import argparse, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "lookup" / "data"
MID = {"Under 25,000 lb": 12_500, "25,000 – 100,000 lb": 62_500, "100,000 – 1 million lb": 550_000,
       "1 – 10 million lb": 5_500_000, "10 – 50 million lb": 30_000_000, "50 – 100 million lb": 75_000_000,
       "100 million – 1 billion lb": 550_000_000, "Over 1 billion lb": 1_000_000_000}
STATES = {"TX", "LA"}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--top", type=int, default=30); a = ap.parse_args()
    meta = json.loads((DATA / "index.json").read_text(encoding="utf-8"))["meta"]
    yr = meta["latestYear"]
    cos = {}
    for i in range(meta["shards"]):
        for cas, ch in json.loads((DATA / "s" / f"{i:02d}.json").read_text(encoding="utf-8")).items():
            for s in ch.get("sites", []):
                if s.get("st") not in STATES or s["act"] not in ("Manufacture", "Manufacture + import") or s["co"].startswith("Company withheld"):
                    continue
                c = cos.setdefault(s["co"], {"lb": 0, "chems": set(), "sites": set(), "withheld": 0, "states": set()})
                band = s.get("pv", {}).get(yr)
                c["lb"] += MID.get(band, 0)
                c["withheld"] += band == "Withheld (CBI)"
                c["chems"].add(cas); c["sites"].add((s["site"], s["city"], s["st"])); c["states"].add(s["st"])
    def table(key):
        rows = sorted(cos.items(), key=lambda kv: (-key(kv[1]), kv[0]))[: a.top]
        return [{"rank": n, "company": co, "estLb": c["lb"], "chemicals": len(c["chems"]), "sites": len(c["sites"]),
                 "withheldVolumes": c["withheld"], "states": sorted(c["states"]),
                 "siteList": sorted(f"{x[0]}, {x[1]}, {x[2]}" for x in c["sites"])} for n, (co, c) in enumerate(rows, 1)]
    by_chems, by_vol = table(lambda c: len(c["chems"])), table(lambda c: c["lb"])
    (ROOT / "data" / "gulf-top-producers.json").write_text(json.dumps({"year": yr, "source": meta["source"], "byChemicals": by_chems, "byVolume": by_vol}, indent=1) + "\n", encoding="utf-8")
    head = "| Rank | Company (CDR parent name) | Chemicals | Sites | Est. volume, million lb | Withheld volumes | States |\n|---|---|---|---|---|---|---|"
    line = lambda r: f"| {r['rank']} | {r['company']} | {r['chemicals']} | {r['sites']} | {r['estLb']/1e6:,.0f} | {r['withheldVolumes']} | {', '.join(r['states'])} |"
    md = [f"# Top Texas and Louisiana producers in EPA CDR ({yr})", "",
          "Two rough orders from EPA CDR, manufacturing sites in TX and LA only, for choosing which company catalogs",
          "to read next. Not market share: CDR gives volume bands, and many big chemical makers withhold their",
          "volumes (counted as zero here), which is why refiners lead the volume list.", "",
          f"## By number of chemicals made", "", head] + [line(r) for r in by_chems] + ["",
          f"## By reported volume (band midpoints)", "", head] + [line(r) for r in by_vol]
    (ROOT / "data" / "gulf-top-producers.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[6:6 + 3 + a.top]))

if __name__ == "__main__":
    main()
