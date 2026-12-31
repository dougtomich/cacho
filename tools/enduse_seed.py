#!/usr/bin/env python3
"""Writes data/enduse.json: the industries that use each chemical, in our own words (Tomich LLC,
general industry knowledge, Dec 31 2026). Starts with the most widely made chemicals in EPA CDR and
those Doug named (TiO2). Industries come from the same fixed list as the company rows' category.
Rows from company pages also add their own category at build time (tools/build_master.py).
    python3 -I tools/enduse_seed.py
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
I = {"AG": "Agriculture", "CL": "Cleaning and home care", "CO": "Coatings, inks and adhesives", "CN": "Construction",
     "EL": "Electronics", "FD": "Food and feed", "MM": "Mining and metals", "OG": "Oil and gas", "PC": "Personal care",
     "PH": "Pharmaceuticals", "PL": "Plastics and polymers", "PP": "Pulp and paper", "RU": "Rubber", "CI": "Chemical intermediates",
     "TX": "Textiles", "WT": "Water treatment", "EN": "Energy and fuels", "AU": "Automotive"}
T = """
13463-67-7 CO PL PP PC FD CN RU      # titanium dioxide: white pigment
64-17-5 EN FD PH PC CL CI            # ethanol
74-98-6 EN CI                         # propane
1333-74-0 OG CI EN MM FD              # hydrogen
106-97-8 EN CI OG                     # butane
124-38-9 FD WT OG PH AG               # carbon dioxide
1305-62-0 CN WT MM FD AG PP           # hydrated lime
7664-93-9 AG MM CI PP WT OG           # sulfuric acid
7647-01-0 MM OG WT FD CI              # hydrochloric acid
7704-34-9 AG RU CI MM                 # sulfur
1310-73-2 PP CI WT CL FD MM TX        # caustic soda
7664-41-7 AG CI WT TX                 # ammonia
75-28-5 EN CI PC                      # isobutane
115-07-1 PL CI                        # propylene
7681-52-9 WT CL TX PP                 # bleach
10043-01-3 WT PP                      # aluminium sulfate (alum)
7440-50-8 EL MM CN AU                 # copper
1344-28-1 CI EL CN MM                 # alumina
67-56-1 CI EN PL                      # methanol
8001-22-7 FD CO CI                    # soybean oil
8001-30-7 FD EN                       # corn oil
74-85-1 PL CI                         # ethylene
1305-78-8 CN MM WT AG PP              # quicklime
7782-50-5 PL WT CI PH                 # chlorine
7631-86-9 RU CO PC FD EL PL           # silica
1336-21-6 CL AG WT CI                 # ammonium hydroxide
10049-04-4 PP WT FD                   # chlorine dioxide
56-81-5 PC FD PH CI                   # glycerin
471-34-1 PL PP CO CN FD AG            # calcium carbonate
7429-90-5 MM AU CN EL                 # aluminium
74-84-0 CI EN                         # ethane
7783-20-2 AG                          # ammonium sulfate
71-43-2 CI PL                         # benzene
8052-42-4 CN                          # asphalt
8006-64-2 CO CL CI                    # turpentine
50-00-0 CI PL CO CN                   # formaldehyde
108-88-3 CO CI EN                     # toluene
7439-89-6 MM AU CN                    # iron
7697-37-2 AG CI MM                    # nitric acid
1317-33-5 OG AU                       # molybdenum disulfide
107-21-1 TX PL AU CI                  # ethylene glycol
1344-09-8 CL PP CN WT                 # sodium silicate
7440-21-3 EL MM CI                    # silicon
8002-26-4 CI CO                       # tall oil
7439-92-1 AU MM CN                    # lead
7722-76-1 AG FD                       # monoammonium phosphate
7757-82-6 CL PP TX                    # sodium sulfate
7631-90-5 FD PP WT                    # sodium bisulfite
64-19-7 CI FD PL TX                   # acetic acid
7727-37-9 FD EL CI OG                 # nitrogen
7440-02-0 MM AU EL                    # nickel
7758-11-4 FD AG                       # dipotassium phosphate
57-13-6 AG CI PL PC                   # urea
497-19-8 CN CL CI FD                  # soda ash
7647-14-5 CI FD WT                    # salt
7758-98-7 AG MM WT                    # copper sulfate
7782-44-7 MM PH CI                    # oxygen
6484-52-2 AG MM                       # ammonium nitrate
1330-20-7 CO CI EN                    # xylene
12042-91-0 WT PC                      # aluminium chlorohydrate
7783-06-4 CI MM                       # hydrogen sulfide
7440-37-1 MM EL                       # argon
7783-28-0 AG FD                       # diammonium phosphate
1309-48-4 CN AG MM PH                 # magnesium oxide
7439-96-5 MM                          # manganese
127-08-2 FD CI                        # potassium acetate
75-01-4 PL                            # vinyl chloride
14808-60-7 CN EL MM                   # quartz
1309-42-8 WT PH PL                    # magnesium hydroxide
1314-13-2 RU PC CO FD                 # zinc oxide
7558-80-7 FD WT CL                    # monosodium phosphate
7440-66-6 MM CN AU                    # zinc
7664-38-2 AG FD MM WT                 # phosphoric acid
7440-47-3 MM AU                       # chromium
25155-30-0 CL PC                      # sodium dodecylbenzenesulfonate
7783-18-8 AG MM                       # ammonium thiosulfate
16721-80-5 MM PP TX                   # sodium hydrosulfide
1317-38-0 EL CI AG                    # copper oxide
7778-77-0 FD AG                       # monopotassium phosphate
7440-32-6 MM AU                       # titanium metal
7439-95-4 MM AU                       # magnesium metal
7440-31-5 EL MM                       # tin
57-55-6 FD PC PH PL AU                # propylene glycol
9002-88-4 PL                          # polyethylene
107-06-2 PL CI                        # EDC
111-46-6 PL OG CI                     # diethylene glycol
1310-58-3 AG CL FD CI                 # caustic potash
67-63-0 CL PH PC CO                   # isopropanol
1309-37-1 CO CN MM                    # iron oxide
74-86-2 MM CI                         # acetylene
106-99-0 RU PL                        # butadiene
630-08-0 CI                           # carbon monoxide
100-42-5 PL RU                        # styrene
7722-84-1 PP TX WT EL                 # hydrogen peroxide
141-43-5 OG CI CL PC                  # monoethanolamine
9002-86-2 PL CN                       # PVC
9003-07-0 PL TX AU                    # polypropylene
80-62-6 PL CO                         # methyl methacrylate
79-10-7 PL CO PC                      # acrylic acid
141-32-2 CO PL                        # butyl acrylate
108-95-2 PL CI                        # phenol
67-64-1 CI CO PH                      # acetone
98-82-8 CI                            # cumene
106-42-3 PL TX                        # paraxylene
110-82-7 TX CI                        # cyclohexane
105-60-2 TX PL                        # caprolactam
124-04-9 TX PL                        # adipic acid
124-09-4 TX PL CO                     # HMD
75-21-8 CI PC CL                      # ethylene oxide
75-56-9 PL CI                         # propylene oxide
101-68-8 PL CN AU CO                  # MDI
26471-62-5 PL AU                      # TDI
108-05-4 CO PL                        # vinyl acetate
1634-04-4 EN                          # MTBE
78-93-3 CO CI                         # MEK
111-76-2 CO CL                        # butyl glycol
71-36-3 CO CI                         # n-butanol
104-76-7 PL CI                        # 2-ethylhexanol
107-13-1 PL TX RU                     # acrylonitrile
108-31-6 PL OG CO                     # maleic anhydride
85-44-9 PL CO                         # phthalic anhydride
80-05-7 PL CO                         # bisphenol A
106-89-8 CO PL                        # epichlorohydrin
62-53-3 PL RU CI                      # aniline
7775-09-9 PP                          # sodium chlorate
7758-19-2 WT PP                       # sodium chlorite
7705-08-0 WT EL                       # ferric chloride
10043-52-4 OG CN FD                   # calcium chloride
584-08-7 CI FD AG                     # potassium carbonate
87-90-1 WT CL                         # TCCA
108-80-5 WT                           # cyanuric acid
1918-00-9 AG                          # dicamba
1071-83-6 AG                          # glyphosate
24937-79-9 PL CO EL                   # PVDF
1333-86-4 RU PL CO                    # carbon black
7440-44-0 RU MM EL                    # carbon
1335-25-7 AU EL                       # lead oxide
68476-34-6 EN                         # diesel
8008-20-6 EN                          # kerosine
64741-79-3 EN MM                      # petroleum coke
"""
cas = {}
for line in T.strip().splitlines():
    code = line.split("#")[0].split()
    if code:
        cas[code[0]] = [I[k] for k in code[1:]]
out = {"_note": "Industries that use each chemical, in Tomich LLC's own words from general industry knowledge; not from a third-party database. Company-page rows add their own category at build time.",
       "industries": list(I.values()), "cas": cas}
(ROOT / "data" / "enduse.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(cas), "chemicals tagged")
