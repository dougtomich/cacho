#!/usr/bin/env python3
"""Huntsman and TotalEnergies, first batch (Dec 31 2026), from each company's own pages.

Huntsman: its 2025 annual report (10-K filed Feb 2026, on huntsman.com) names Geismar, LA as an
MDI site and a maleic anhydride site; its amines plants at Freeport and Port Neches are named
without products, so they're left out. TotalEnergies: its Port Arthur platform page names
ethylene at Port Arthur TX, polypropylene at La Porte TX, polyethylene at Bayport TX and styrene
and polystyrene at Carville LA. One record per chemical per plant (licence key company-facts).
Facts only, our own words. Writes data/sources/company-huntsman.json and company-totalenergies.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
LIC = "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md"
HUN = "https://www.huntsman.com/investors/financials/sec-filings/content/0001437749-26-004524/0001437749-26-004524.pdf"
TOT = "https://totalenergies.com/en/energy-expertise/projects/refining-petrochemical-platform/port-arthur-sustainable-platform"

CERT = "https://www.huntsman.com/about/polyurethanes/management-system-certificates"

def rec(co, cas, name, syn, desc, cat, site, city, st, url):
    return {"cas": cas, "name": name, "synonyms": syn, "co": co, "site": site, "city": city, "region": st, "cc": "US",
            "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
            "year": "2026", "url": url}

def write(sid, name, url, note, recs):
    src = {"source": {"id": sid, "name": name, "url": url, "license": "company-facts", "licenseUrl": LIC,
           "retrieved": "2026-12-31", "note": note}, "records": recs}
    (ROOT / f"data/sources/{sid}.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(sid, len(recs), "records")

write("company-huntsman", "Huntsman annual report 2025 (huntsman.com)", HUN, "Geismar MDI, maleic anhydride, aniline and DPA.", [
    rec("Huntsman", "101-68-8", "4,4'-Methylenediphenyl diisocyanate", ["MDI", "Methylene diphenyl diisocyanate"],
        "Isocyanate used to make polyurethane foam insulation, adhesives and coatings.", "Plastics and polymers; Construction",
        "Huntsman Geismar Site", "Geismar", "LA", HUN),
    rec("Huntsman", "108-31-6", "Furan-2,5-dione", ["Maleic anhydride", "MAN"],
        "Intermediate used to make unsaturated polyester resins, lubricant additives and coatings.", "Plastics and polymers; Oil and gas; Chemical intermediates",
        "Huntsman Geismar Site", "Geismar", "LA", HUN),
    # Batch 2 (Dec 31): Huntsman's Geismar ISO 9001 and ISO 45001 certificate scopes name aniline, DPA
    # (made for LANXESS) and MDI products. 2,4'-MDI is the other MDI CAS Huntsman reported to EPA CDR 2024 there.
    rec("Huntsman", "62-53-3", "Aniline", ["Benzenamine", "Aminobenzene"],
        "Intermediate used to make MDI, rubber chemicals and dyes.", "Chemical intermediates; Rubber",
        "Huntsman Geismar Site", "Geismar", "LA", CERT),
    rec("Huntsman", "122-39-4", "N-Phenylaniline", ["Diphenylamine", "DPA"],
        "Intermediate used to make rubber antioxidants and lubricant additives.", "Rubber; Oil and gas; Chemical intermediates",
        "Huntsman Geismar Site", "Geismar", "LA", CERT),
    dict(rec("Huntsman", "5873-54-1", "2,4'-Methylenediphenyl diisocyanate", ["2,4'-MDI", "MDI"],
        "Isocyanate used in polyurethane foams, elastomers and adhesives.", "Plastics and polymers; Coatings, inks and adhesives",
        "Huntsman Geismar Site", "Geismar", "LA", CERT),
        plantNote="Huntsman's certificate names MDI products at Geismar; this CAS is one Huntsman reported to EPA CDR 2024 there.")])
P = "Plastics and polymers"
write("company-totalenergies", "TotalEnergies Port Arthur platform page (totalenergies.com)", TOT,
      "Ethylene at Port Arthur, polypropylene at La Porte, polyethylene at Bayport, styrene and polystyrene at Carville.", [
    rec("TotalEnergies", "74-85-1", "Ethene", ["Ethylene"], "Basic building block for polyethylene and many plastics.", "Chemical intermediates; " + P,
        "TotalEnergies Port Arthur Platform", "Port Arthur", "TX", TOT),
    rec("TotalEnergies", "9003-07-0", "Polypropylene", ["PP"], "Plastic used for packaging, car parts, fibres and household goods.", P,
        "TotalEnergies La Porte Polypropylene Plant", "La Porte", "TX", TOT),
    rec("TotalEnergies", "9002-88-4", "Polyethylene", ["PE"], "Plastic used for film, packaging and moulded parts.", P,
        "Baystar Bayport Polyethylene Plant (TotalEnergies-Borealis JV)", "Pasadena", "TX", TOT),
    rec("TotalEnergies", "100-42-5", "Ethenylbenzene", ["Styrene", "Styrene monomer"], "Monomer used to make polystyrene, ABS and synthetic rubber.", P + "; Rubber",
        "TotalEnergies Carville Plant", "Carville", "LA", TOT),
    rec("TotalEnergies", "9003-53-6", "Polystyrene", ["PS", "GPPS", "HIPS"], "Plastic used for food packaging, appliance parts and insulation.", P,
        "TotalEnergies Carville Plant", "Carville", "LA", TOT)])
