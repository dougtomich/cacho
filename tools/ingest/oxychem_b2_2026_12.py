#!/usr/bin/env python3
"""OxyChem batch 2 (Dec 31 2026), from OxyChem's manufacturing sites page, which lists each plant's
products, checked against its ISO 9001 multi-site certificate. Rows already in company-oxychem.json
(Deer Park VCM/PVC, Gregory, La Porte/Battleground, Convent EDC, Luling ACL) are not repeated.
"Chlorinated organic compounds" at Wichita map to the main CAS OxyChem reported to EPA CDR 2024 at
Wichita (plantNote says so). Deer Park caustic soda is left out: the certificate lists it as
distribution only. Facts only, our own words. Writes data/sources/company-oxychem-b2.json.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = "https://www.oxychem.com/doing-business-with-us/manufacturing-sites/"
INT, WT, CL = "Chemical intermediates", "Water treatment", "Cleaning and home care"
C = {
 "7782-50-5": ("Chlorine", ["Cl2"], "Basic chemical used to make PVC, solvents and water disinfectants.", INT + "; " + WT, ""),
 "1310-73-2": ("Sodium hydroxide", ["Caustic soda", "Lye"], "Strong alkali used in pulp and paper, alumina, soaps and water treatment.", INT + "; Pulp and paper; " + WT, ""),
 "7647-01-0": ("Hydrochloric acid", ["Muriatic acid", "HCl"], "Acid used in steel pickling, oil well acidizing, water treatment and food processing.", "Mining and metals; Oil and gas; " + WT, ""),
 "7758-19-2": ("Sodium chlorite", ["Chlorous acid, sodium salt"], "Chemical used to generate chlorine dioxide for water treatment and pulp bleaching.", WT + "; Pulp and paper", ""),
 "1310-58-3": ("Potassium hydroxide", ["Caustic potash", "KOH"], "Strong alkali used in fertilizers, soaps, batteries and food processing.", "Agriculture; " + INT, ""),
 "10043-52-4": ("Calcium chloride", ["CaCl2"], "Salt used for de-icing, dust control, oil well brines and concrete acceleration.", "Oil and gas; Construction", ""),
 "9002-86-2": ("Poly(vinyl chloride)", ["PVC", "PVC resin", "Polyvinyl chloride"], "Plastic resin used in pipe, siding, window frames, wire coating and flooring.", "Plastics and polymers; Construction", ""),
 "75-01-4": ("Chloroethene", ["Vinyl chloride monomer", "VCM"], "Monomer polymerized to make PVC.", INT + "; Plastics and polymers", ""),
 "1344-09-8": ("Sodium silicate", ["Water glass", "Silicic acid, sodium salt"], "Binder and detergent builder also used in pulp bleaching, cements and water treatment.", CL + "; Pulp and paper; Construction", ""),
 "87-90-1": ("Trichloroisocyanuric acid", ["TCCA", "Trichloro-s-triazinetrione", "ACL 90"], "Slow-dissolving chlorine source used to sanitize swimming pools and water.", WT + "; " + CL, "ACL 90"),
 "108-80-5": ("1,3,5-Triazinane-2,4,6-trione", ["Cyanuric acid", "Isocyanuric acid", "Pool stabilizer"], "Stabilizer that keeps pool chlorine from breaking down in sunlight.", WT, ""),
 "584-08-7": ("Potassium carbonate", ["Potash", "Carbonic acid, dipotassium salt"], "Alkali used in glass, fertilizers, food and as a fire-extinguishing agent.", INT + "; Food and feed; Agriculture", ""),
 "298-14-6": ("Potassium bicarbonate", ["Potassium hydrogen carbonate"], "Mild alkali used in food, fire extinguishers and organic farming.", "Food and feed; Agriculture", ""),
 "7681-52-9": ("Sodium hypochlorite", ["Bleach"], "Disinfectant used to treat drinking water, pools and wastewater, and in cleaners.", WT + "; " + CL, ""),
 "7705-08-0": ("Iron(III) chloride", ["Ferric chloride", "FeCl3"], "Coagulant used to treat drinking water and wastewater and to etch circuit boards.", WT + "; Electronics", ""),
 "74-87-3": ("Chloromethane", ["Methyl chloride"], "Intermediate used to make silicones and other chemicals.", INT, "co"),
 "75-09-2": ("Dichloromethane", ["Methylene chloride"], "Solvent used in coatings removal, pharmaceuticals and foam making.", INT + "; Pharmaceuticals", "co"),
 "67-66-3": ("Trichloromethane", ["Chloroform"], "Intermediate used to make refrigerants and fluoropolymers.", INT, "co"),
 "56-23-5": ("Tetrachloromethane", ["Carbon tetrachloride"], "Intermediate used to make refrigerants and other chemicals.", INT, "co"),
 "127-18-4": ("Tetrachloroethene", ["Perchloroethylene", "Perc"], "Solvent used in dry cleaning, degreasing and to make refrigerants.", INT + "; " + CL, "co"),
 "79-01-6": ("Trichloroethene", ["Trichloroethylene", "TCE"], "Solvent and intermediate used to make refrigerants.", INT, "co"),
}
CO = ["74-87-3", "75-09-2", "67-66-3", "56-23-5", "127-18-4", "79-01-6"]
S = [("OxyChem Wichita Plant", "Wichita", "KS", "US", ["7782-50-5", "7647-01-0", "1310-73-2", "7758-19-2"] + CO),
     ("OxyChem Convent Plant", "Convent", "LA", "US", ["7782-50-5", "1310-73-2"]),
     ("OxyChem Geismar Plant", "Geismar", "LA", "US", ["7782-50-5", "1310-73-2"]),
     ("OxyChem Taft Plant", "Hahnville", "LA", "US", ["7782-50-5", "1310-58-3", "1310-73-2"]),
     ("OxyChem Luling Plant", "Luling", "LA", "US", ["108-80-5"]),
     ("OxyChem Ludington Plant", "Ludington", "MI", "US", ["10043-52-4"]),
     ("Oxy Vinyls Pedricktown Plant", "Pedricktown", "NJ", "US", ["9002-86-2"]),
     ("OxyChem New Johnsonville Plant", "New Johnsonville", "TN", "US", ["7782-50-5", "1310-73-2"]),
     ("Oxy Vinyls Deer Park Plant", "Deer Park", "TX", "US", ["1310-58-3"]),
     ("Oxy Vinyls Pasadena Plant", "Pasadena", "TX", "US", ["9002-86-2"]),
     ("OxyChem Ingleside Plant", "Gregory", "TX", "US", ["7782-50-5", "1310-73-2", "75-01-4"]),
     ("OxyChem Sauget Plant", "Sauget", "IL", "US", ["87-90-1"]),
     ("Armand Products Muscle Shoals Plant", "Muscle Shoals", "AL", "US", ["584-08-7", "298-14-6"]),
     ("OxyChem Mobile Plant", "Mobile", "AL", "US", ["1344-09-8"]),
     ("OxyChem Augusta Plant", "Augusta", "GA", "US", ["1344-09-8"]),
     ("OxyChem Chicago Plant", "Chicago", "IL", "US", ["1344-09-8"]),
     ("OxyChem Cincinnati Plant", "Cincinnati", "OH", "US", ["1344-09-8"]),
     ("OxyChem Dallas Plant", "Dallas", "TX", "US", ["1344-09-8"]),
     ("Oxy Vinyls Niagara Falls Plant", "Niagara Falls", "ON", "CA", ["9002-86-2"]),
     ("OxyChem Talcahuano Plant", "Talcahuano", "Biobío", "CL", ["7782-50-5", "1310-73-2", "7647-01-0", "7681-52-9", "7705-08-0", "10043-52-4"])]
NOTE = "OxyChem's sites page names chlorinated organic compounds at Wichita; this CAS is one OxyChem reported to EPA CDR 2024 there."
R = []
for site, city, st, cc, cass in S:
    for cas in cass:
        n, syn, desc, cat, flag = C[cas]
        r = {"cas": cas, "name": n, "synonyms": syn, "co": "OxyChem", "site": site, "city": city, "region": st, "cc": cc,
             "act": "Manufacture", "plant": f"{site}, {city}, {st}" + {"CA": ", Canada", "CL": ", Chile"}.get(cc, ""),
             "trade": "ACL 90" if cas == "87-90-1" else "", "cat": cat, "desc": desc, "soldIn": "", "hs": "", "year": "2026", "url": URL}
        if flag == "co":
            r["plantNote"] = NOTE
        if site.startswith("Armand"):
            r["plantNote"] = "Armand Products Company, an OxyChem affiliate, per OxyChem's ISO certificate."
        R.append(r)
src = {"source": {"id": "company-oxychem-b2", "name": "OxyChem manufacturing sites page (oxychem.com)", "url": URL,
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md",
       "retrieved": "2026-12-31", "note": "Every OxyChem plant with its stated products, including Ontario and Chile."}, "records": R}
(ROOT / "data/sources/company-oxychem-b2.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
