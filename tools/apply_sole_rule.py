#!/usr/bin/env python3
"""Apply the sole-source rule to the lookup data already in lookup/data, without EPA's CDR files.

build_chem_lookup.py sets the rule when it builds from EPA's CSV. This tool applies the same rule
(build_chem_lookup.sole_code) to the shards and index.json that are already in the repo, so the
fix doesn't need the original EPA download. It only touches each chemical's facts.sole,
facts.actWithheld and index row field 6; everything merge_sources.py added stays as it is.

    python3 -I tools/apply_sole_rule.py           # rewrite lookup/data in place, print counts
    python3 -I tools/apply_sole_rule.py --check   # print counts, write nothing
"""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build_chem_lookup import sole_code, SOLE_FLAG, SOLE_ONE_CONFIRMED  # noqa: E402

DATA = ROOT / "lookup" / "data"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    idx = json.loads((DATA / "index.json").read_text(encoding="utf-8"))
    codes, before = {}, 0
    for i in range(idx["meta"]["shards"]):
        f = DATA / "s" / f"{i:02d}.json"
        sh = json.loads(f.read_text(encoding="utf-8"))
        for key, d in sh.items():
            facts = d.get("facts")
            if not facts:
                continue
            before += 1 if facts.get("sole") else 0
            facts["actWithheld"] = sum(1 for s in d.get("sites", []) if s.get("act") == "Withheld")
            code = sole_code(facts, bool(d.get("biocide")))
            facts["sole"] = code == SOLE_FLAG
            codes[key] = code
        if not a.check:
            f.write_text(json.dumps(sh, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    idx_before = sum(1 for r in idx["chems"] if r[6] == 1)
    for r in idx["chems"]:
        r[6] = codes.get(r[0], 0)
    if not a.check:
        (DATA / "index.json").write_text(json.dumps(idx, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    after = sum(1 for c in codes.values() if c == SOLE_FLAG)
    one = sum(1 for c in codes.values() if c == SOLE_ONE_CONFIRMED)
    print(f"sole US source: {before} -> {after} (index had {idx_before}); one confirmed maker, others undisclosed: {one}")


if __name__ == "__main__":
    main()
