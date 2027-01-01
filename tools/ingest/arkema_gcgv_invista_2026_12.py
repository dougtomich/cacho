#!/usr/bin/env python3
"""Arkema, Gulf Coast Growth Ventures and INVISTA, first batch (Dec 31 2026), each from the
company's own pages: Arkema US site fact sheets (Beaumont, Houston, Clear Lake, Bayport);
SABIC's GCGV location page (GCGV is the ExxonMobil-SABIC joint venture at Gregory, TX); INVISTA
news releases naming adiponitrile at Victoria TX and hexamethylene diamine at Orange TX (INVISTA
is a Koch company). One record per chemical per plant (licence key company-facts). Where Arkema
names a group (linear or tertiary mercaptans), the CAS numbers are the ones Arkema reported to
EPA CDR 2024 at Houston, and plantNote says so. Facts only, our own words.
Writes company-arkema.json, company-gcgv.json and company-invista.json in data/sources/.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
LIC = "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md"
A = "https://www.arkema.com/files/live/sites/arkema_usa/files/downloads/arkema-in-the-americas/site-overviews/"
BM = ("Arkema Beaumont Plant", "Beaumont", "TX", A + "Beaumont%20Fact%20Sheet.pdf")
HO = ("Arkema Houston Plant", "Houston", "TX", A + "Houston%20Fact%20Sheet(2024).pdf")
CL = ("Arkema Clear Lake Plant", "Pasadena", "TX", A + "23-Clear%20Lake%20Fact%20Sheet.pdf")
BP = ("Arkema Bayport Plant", "Pasadena", "TX", A + "Bayport%20Fact%20Sheet%20(2024).pdf")
GC = ("Gulf Coast Growth Ventures", "Gregory", "TX", "https://sabic.com/en/locations/36509-united-states-of-america-gcgv-san-patricio-county-texas")
VI = ("INVISTA Victoria Site", "Victoria", "TX", "https://www.invista.com/news/invista-completes-technology-upgrade-in-victoria-texas")
OR = ("INVISTA Orange Site", "Orange", "TX", "https://www.invista.com/news/invista-to-continue-hmd-production-in-orange-texas")
INT, PLAS, OG, COAT = "Chemical intermediates", "Plastics and polymers", "Oil and gas", "Coatings, inks and adhesives"
LIN = "Arkema's sheet says linear mercaptans; this CAS is one Arkema reported to EPA CDR 2024 at Houston."
TER = "Arkema's sheet says tertiary mercaptans; this CAS is one Arkema reported to EPA CDR 2024 at Houston."

def rec(co, cas, name, syn, desc, cat, p, note=""):
    site, city, st, url = p
    r = {"cas": cas, "name": name, "synonyms": syn, "co": co, "site": site, "city": city, "region": st, "cc": "US",
         "act": "Manufacture", "plant": f"{site}, {city}, {st}", "trade": "", "cat": cat, "desc": desc, "soldIn": "", "hs": "",
         "year": "2026", "url": url}
    if note:
        r["plantNote"] = note
    return r

def write(sid, name, url, note, recs):
    src = {"source": {"id": sid, "name": name, "url": url, "license": "company-facts", "licenseUrl": LIC,
           "retrieved": "2026-12-31", "note": note}, "records": recs}
    (ROOT / f"data/sources/{sid}.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(sid, len(recs), "records")

K = "Arkema"
write("company-arkema", "Arkema US site fact sheets (arkema.com)", "https://www.arkema.com/usa/en/", "Beaumont, Houston, Clear Lake and Bayport, Texas.", [
    rec(K, "74-93-1", "Methanethiol", ["Methyl mercaptan"], "Organosulfur intermediate used to make methionine for animal feed and agrochemicals.", "Food and feed; Agriculture; " + INT, BM),
    rec(K, "75-08-1", "Ethanethiol", ["Ethyl mercaptan"], "Odorant added to propane so leaks can be smelled.", OG, BM),
    rec(K, "75-18-3", "Methylsulfanylmethane", ["Dimethyl sulfide", "DMS"], "Organosulfur chemical used as a gas odorant and catalyst sulfiding agent.", OG + "; " + INT, BM),
    rec(K, "3268-49-3", "3-(Methylsulfanyl)propanal", ["Methylmercaptopropionaldehyde", "MMP", "Methional"], "Intermediate used to make methionine, an amino acid for poultry and livestock feed.", "Food and feed; " + INT, BM),
    rec(K, "111-88-6", "Octane-1-thiol", ["n-Octyl mercaptan"], "Chain-transfer agent and intermediate for rubber, plastics and antioxidants.", "Rubber; " + PLAS, HO, LIN),
    rec(K, "112-55-0", "Dodecane-1-thiol", ["n-Dodecyl mercaptan", "NDM"], "Chain-transfer agent used to control polymer size in rubber and plastics.", "Rubber; " + PLAS, HO, LIN),
    rec(K, "25103-58-6", "tert-Dodecanethiol", ["tert-Dodecyl mercaptan", "TDM"], "Chain-transfer agent used in making SBR rubber, latex and ABS.", "Rubber; " + PLAS, HO, TER),
    rec(K, "25360-10-5", "tert-Nonanethiol", ["tert-Nonyl mercaptan"], "Organosulfur chemical used in lubricant additives and as a chain-transfer agent.", OG + "; " + PLAS, HO, TER),
    rec(K, "75-15-0", "Methanedithione", ["Carbon disulfide", "CS2"], "Intermediate used to make rubber chemicals, mining flotation agents and pesticides.", INT + "; Rubber; Mining and metals", HO),
    rec(K, "79-10-7", "Prop-2-enoic acid", ["Acrylic acid"], "Monomer used to make superabsorbents, acrylate esters, paints and water treatment polymers.", PLAS + "; " + COAT + "; Water treatment", CL),
    rec(K, "141-32-2", "Butyl prop-2-enoate", ["Butyl acrylate"], "Monomer used in acrylic latex paints, adhesives and textile finishes.", PLAS + "; " + COAT, CL),
    rec(K, "96-33-3", "Methyl prop-2-enoate", ["Methyl acrylate"], "Monomer used in acrylic fibre, resins and coatings.", PLAS + "; Textiles", CL),
    rec(K, "103-11-7", "2-Ethylhexyl prop-2-enoate", ["2-Ethylhexyl acrylate", "2-EHA"], "Monomer used in pressure-sensitive adhesives and coatings.", PLAS + "; " + COAT, BP)])
G = "Gulf Coast Growth Ventures"
write("company-gcgv", "SABIC location page for GCGV (sabic.com)", GC[3], "ExxonMobil-SABIC joint venture at Gregory, Texas.", [
    rec(G, "107-21-1", "Ethane-1,2-diol", ["Monoethylene glycol", "MEG", "Ethylene glycol"], "Glycol used to make polyester fibre and PET, and in antifreeze.", INT + "; Textiles; " + PLAS, GC),
    rec(G, "9002-88-4", "Polyethylene", ["PE"], "Plastic used for film, packaging and moulded parts.", PLAS, GC)])
I = "INVISTA"
VI2 = (VI[0], VI[1], VI[2], "https://www.invista.com/news/invista-victoria-site-achieves-iscc-plus-recertification")
write("company-invista", "INVISTA news releases (invista.com)", "https://www.invista.com/news", "Adiponitrile at Victoria and HMD at Orange, Texas; INVISTA is a Koch company.", [
    rec(I, "111-69-3", "Hexanedinitrile", ["Adiponitrile", "ADN"], "Intermediate used to make hexamethylene diamine for nylon 6,6.", INT + "; " + PLAS + "; Textiles", VI),
    rec(I, "124-09-4", "Hexane-1,6-diamine", ["Hexamethylene diamine", "HMD", "HMDA"], "Monomer used to make nylon 6,6 and polyurethane coatings.", PLAS + "; Textiles; " + COAT, OR),
    # Batch 2 (Dec 31): INVISTA's Victoria ISCC PLUS release names adipic acid, ADN and HMD made there.
    rec(I, "124-04-9", "Hexanedioic acid", ["Adipic acid"], "Monomer used to make nylon 6,6, polyurethanes and plasticizers.", PLAS + "; Textiles; " + INT, VI2),
    rec(I, "124-09-4", "Hexane-1,6-diamine", ["Hexamethylene diamine", "HMD", "HMDA"], "Monomer used to make nylon 6,6 and polyurethane coatings.", PLAS + "; Textiles; " + COAT, VI2)])
