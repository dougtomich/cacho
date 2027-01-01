#!/usr/bin/env python3
"""Writes data/enduse.json: the industries that use each chemical, in our own words (cacho55,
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
67-68-5 PH EL CI                      # DMSO
872-50-4 EL CO PH                     # NMP
68-12-2 PL TX PH                      # DMF
109-99-9 PL PH CI                     # THF
75-09-2 PH CO CI                      # methylene chloride
127-18-4 CL CI                        # perchloroethylene
79-01-6 CI MM                         # trichloroethylene
67-66-3 CI                            # chloroform
56-23-5 CI                            # carbon tetrachloride
141-78-6 CO PH FD                     # ethyl acetate
123-86-4 CO                           # butyl acetate
108-65-6 CO EL                        # PGMEA
107-98-2 CO CL EL                     # PGME
112-34-5 CO CL                        # butyl diglycol
102-71-6 CN PC CI                     # triethanolamine
111-42-2 OG AG CI                     # diethanolamine
64-02-8 CL WT TX PC                   # tetrasodium EDTA
60-00-4 CL WT FD PH                   # EDTA
7758-29-4 CL FD                       # STPP
9004-32-4 FD PC OG PP                 # CMC
9005-25-8 FD PP TX                    # starch
77-92-9 FD CL PH                      # citric acid
50-21-5 FD PC PL                      # lactic acid
144-55-8 FD PH CL                     # sodium bicarbonate
7646-85-7 MM CI                       # zinc chloride
7757-79-1 AG FD                       # potassium nitrate
7778-80-5 AG                          # potassium sulfate
7447-40-7 AG OG FD                    # potassium chloride
13397-24-5 CN AG                      # gypsum
10101-41-4 CN                         # calcium sulfate dihydrate
1332-58-7 PP CO PL RU                 # kaolin
14807-96-6 PL CO PC PP                # talc
1302-78-9 OG FD MM                    # bentonite
7727-43-7 CO OG PL                    # barium sulfate
1309-64-4 PL TX                       # antimony trioxide
21645-51-2 PL CO RU                   # aluminium trihydrate
7726-95-6 WT OG CI                    # bromine
7664-39-3 CI EL MM                    # hydrofluoric acid
7681-49-4 WT PC                       # sodium fluoride
16961-83-4 WT                         # fluorosilicic acid
7446-09-5 FD PP CI                    # sulfur dioxide
75-15-0 RU MM AG CI                   # carbon disulfide
74-90-8 CI MM                         # hydrogen cyanide
107-02-8 CI AG WT                     # acrolein
110-91-8 OG CI RU                     # morpholine
100-41-4 CI                           # ethylbenzene
95-47-6 CI PL                         # o-xylene
100-21-0 TX PL                        # PTA
25038-59-9 PL TX                      # PET
9003-53-6 PL                          # polystyrene
9011-14-7 PL AU                       # PMMA
9003-55-8 RU AU                       # SBR
9003-18-3 RU OG                       # NBR
9010-85-9 RU AU PH                    # butyl rubber
63148-62-9 PC CO EL CN                # silicone fluid (PDMS)
556-67-2 PC CI                        # D4
541-02-6 PC                           # D5
7631-99-4 AG FD                       # sodium nitrate
7632-00-0 FD CI                       # sodium nitrite
10124-56-8 WT FD                      # sodium hexametaphosphate
7601-54-9 CL FD                       # trisodium phosphate
7722-88-5 FD CL                       # TSPP
112-80-1 PC CL CI                     # oleic acid
57-11-4 RU PC PL                      # stearic acid
143-07-7 PC CL                        # lauric acid
61790-12-3 CO OG CI                   # tall oil fatty acids
8050-09-7 CO RU PP                    # rosin
9000-01-5 FD PC                       # gum arabic
11138-66-2 FD OG PC                   # xanthan gum
9000-30-0 FD OG PC                    # guar gum
9005-65-6 PC FD PH                    # polysorbate 80
151-21-3 PC CL                        # sodium lauryl sulfate
9004-82-4 PC CL                       # sodium laureth sulfate
2682-20-4 CL PC CO                    # methylisothiazolinone
26172-55-4 CL PC CO                   # chloromethylisothiazolinone
7440-22-4 EL                          # silver
7440-57-5 EL                          # gold
7440-06-4 AU CI                       # platinum
7440-05-3 AU CI                       # palladium
7439-93-2 EL                          # lithium
554-13-2 EL                           # lithium carbonate
1310-65-2 EL                          # lithium hydroxide
7782-42-5 EL MM                       # graphite
7440-48-4 EL MM                       # cobalt
10026-24-1 EL                         # cobalt sulfate
7786-81-4 EL MM                       # nickel sulfate
12125-02-9 AG MM                      # ammonium chloride
68424-85-1 CL WT FD PH OG            # benzalkonium chloride (C12-16): disinfectant, biocide
12168-85-3 CN                         # tricalcium silicate: cement clinker
12068-35-8 CN                         # tetracalcium aluminoferrite: cement clinker
10034-77-2 CN                         # dicalcium silicate: cement clinker
12042-78-3 CN                         # tricalcium aluminate: cement clinker
5538-94-3 CL WT FD OG                 # dioctyldimethylammonium chloride: disinfectant quat
32426-11-2 CL WT FD OG                # octyldecyldimethylammonium chloride: disinfectant quat
7173-51-5 CL WT FD OG                 # didecyldimethylammonium chloride: disinfectant, wood preservative
52645-53-1 AG CL TX PH                # permethrin: insecticide
65997-01-5 PP CI                      # tall oil sodium salt (kraft soap)
79-21-0 FD CL WT PH                   # peracetic acid: sanitizer
68131-33-9 PP                         # white liquor: kraft pulping
51-03-6 AG CL                         # piperonyl butoxide: insecticide synergist
60207-90-1 AG                         # propiconazole: fungicide
105827-78-9 AG CL                     # imidacloprid
138261-41-3 AG CL                     # imidacloprid
8003-34-7 AG CL                       # pyrethrum: natural insecticide
7758-99-8 AG WT MM                    # copper sulfate pentahydrate: fungicide, algaecide
91745-58-3 OG MM                      # tallow diamine hydrochloride: corrosion inhibitor, flotation
10043-35-3 AG CN CL EL PH             # boric acid: glass fiber, micronutrient, insecticide
1317-65-3 CN AG MM                    # limestone
38641-94-0 AG                         # glyphosate isopropylamine salt: herbicide
82657-04-3 AG CL                      # bifenthrin
83322-02-5 AG CL                      # bifenthrin
53516-76-0 CL WT                      # benzalkonium chloride (C14-rich)
8002-74-2 PP CO PC FD RU              # paraffin wax: packaging, candles, coatings
77182-82-2 AG                         # glufosinate-ammonium: herbicide
107534-96-3 AG                        # tebuconazole: fungicide
80443-41-0 AG                         # tebuconazole: fungicide
85409-23-0 CL WT                      # quat ethylbenzyl ammonium chloride: disinfectant
1592-23-0 PL RU CN PH                 # calcium stearate: lubricant, stabilizer
25265-71-8 CO PC CI                   # dipropylene glycol: solvent, fragrance carrier
100-51-6 CO PC PH                     # benzyl alcohol
111-30-8 WT OG PH CL                  # glutaraldehyde: biocide
110-30-5 PL CO RU                     # ethylene bis-stearamide: slip agent, lubricant
131860-33-8 AG                        # azoxystrobin: fungicide
51580-86-0 WT CL                      # sodium dichloroisocyanurate dihydrate: pool chlorine
122836-35-5 AG                        # sulfentrazone: herbicide
2008-39-1 AG                          # 2,4-D dimethylamine salt: herbicide
6683-19-8 PL RU CO                    # antioxidant 1010
104206-82-8 AG                        # mesotrione: herbicide
1897-45-6 AG CO                       # chlorothalonil: fungicide, paint preservative
1314-23-4 CN EL MM                    # zirconia: ceramics, refractories
21087-64-9 AG                         # metribuzin: herbicide
103-23-1 PL CO                        # DEHA plasticizer
95737-68-1 AG CL                      # pyriproxyfen: insect growth regulator
1317-61-9 CO MM EL                    # magnetite: pigment, toner
128-37-0 PL FD EN RU                  # BHT: antioxidant
5329-14-6 CL MM PP                    # sulfamic acid: descaler
52918-63-5 AG CL                      # deltamethrin
66841-25-6 AG CL                      # tralomethrin
91465-08-6 AG CL                      # lambda-cyhalothrin
91745-56-1 OG MM                      # tallow amine hydrochloride
557-05-1 PL RU CO PC                  # zinc stearate
67701-03-5 RU PC CL CI                # C16-18 fatty acids
7647-15-6 OG WT PH                    # sodium bromide: completion fluid, biocide
2300-66-5 AG                          # dicamba dimethylamine salt
31570-04-4 PL                         # antioxidant 168
11113-50-1 AG CN CL                   # boric acid
133-32-4 AG                           # indolebutyric acid: rooting hormone
99129-21-2 AG                         # clethodim: herbicide
64742-16-1 CO RU                      # petroleum resins: tackifier
68333-79-9 AG CN                      # ammonium polyphosphate: fertilizer, flame retardant
1912-24-9 AG                          # atrazine
67762-38-3 EN CI                      # fatty acid methyl esters: biodiesel
36878-20-3 PL RU EN                   # dinonyldiphenylamine: antioxidant
110-54-3 FD CO CI                     # hexane: oilseed extraction, solvent
1928-43-4 AG                          # 2,4-D 2-ethylhexyl ester
7790-92-3 WT CL FD                    # hypochlorous acid: disinfectant
7439-98-7 MM EL                       # molybdenum: alloys
61789-40-0 PC CL OG                   # cocamidopropyl betaine
7778-18-9 CN FD AG                    # calcium sulfate (gypsum)
7778-54-3 WT CL                       # calcium hypochlorite
108-32-7 EL PC CO                     # propylene carbonate: battery electrolyte, solvent
31512-74-0 WT                         # polyquaternium-1 (polyquat algaecide)
2082-79-3 PL RU CO                    # antioxidant 1076
65-85-0 FD PL PH CI                   # benzoic acid: preservative, intermediate
330-54-1 AG                           # diuron: herbicide
527-07-1 CN FD CL                     # sodium gluconate: concrete retarder, chelant
120068-37-3 AG CL                     # fipronil
500008-45-7 AG                        # chlorantraniliprole
71751-41-2 AG                         # abamectin
7420-89-5 WT OG PH                    # glutaraldehyde
147-14-8 CO PL EL                     # copper phthalocyanine blue
178928-70-6 AG                        # prothioconazole
7696-12-0 CL                          # tetramethrin: household insecticide
85-00-7 AG                            # diquat dibromide
1675-54-3 CO PL EL CN                 # BADGE epoxy resin
103361-09-7 AG                        # flumioxazin
141490-50-8 AG                        # flumioxazin
87392-12-9 AG                         # S-metolachlor
616-38-6 EL CO CI                     # dimethyl carbonate: battery electrolyte, solvent
7487-88-9 AG FD PH                    # magnesium sulfate (Epsom salt)
12069-69-1 AG CO                      # basic copper carbonate
79-20-9 CO CI                         # methyl acetate
68442-68-2 RU PL                      # styrenated diphenylamine: antioxidant
8013-07-8 PL                          # epoxidized soybean oil: PVC plasticizer
98-56-6 CO CI                         # PCBTF: solvent
124-07-2 FD PC CI                     # octanoic acid
334-48-5 FD PC CI                     # decanoic acid
7757-83-7 FD PP WT PH                 # sodium sulfite
68391-01-5 CL WT                      # benzalkonium chloride (C12-18)
7723-14-0 CI AG                       # phosphorus
1314-56-3 CI FD                       # phosphorus pentoxide
13977-65-6 AG                         # potassium phosphite: fungicide
4719-04-4 OG MM CL                    # triazine biocide: H2S scavenger, metalworking
113-48-4 AG CL                        # MGK 264: insecticide synergist
29091-21-2 AG                         # prodiamine: herbicide
1317-39-1 CO AG                       # cuprous oxide: antifouling paint
111-20-6 PL PC                        # sebacic acid
79-14-1 PC CL TX                      # glycolic acid
8012-95-1 PC PH FD                    # mineral oil
7681-57-4 FD PP WT                    # sodium metabisulfite
142-82-5 CO PH CI                     # heptane
2893-78-9 WT CL                       # sodium dichloroisocyanurate
125643-61-0 PL CO                     # antioxidant 1135
13492-26-7 AG                         # dipotassium phosphite
115-77-5 CO PL CN                     # pentaerythritol: alkyd resins
13463-41-7 PC CO                      # zinc pyrithione: anti-dandruff, antifouling
64742-93-4 CN                         # oxidized asphalt: roofing
94-75-7 AG                            # 2,4-D acid
81406-37-3 AG                         # fluroxypyr-meptyl
1303-96-4 CL CN AG                    # borax
29385-43-1 MM AU WT                   # tolyltriazole: corrosion inhibitor
532-32-1 FD PC PH                     # sodium benzoate
15630-89-4 CL                         # sodium percarbonate: oxygen bleach
61790-53-2 FD WT CN                   # diatomaceous earth: filter aid
7440-62-2 MM                          # vanadium: steel alloys
7786-30-3 CN FD MM                    # magnesium chloride: de-icing, dust control
23564-05-8 AG                         # thiophanate-methyl: fungicide
42874-03-3 AG                         # oxyfluorfen: herbicide
12035-72-2 MM                         # nickel subsulfide
92704-41-1 PP CO PL                   # calcined kaolin
20427-59-2 AG                         # copper hydroxide: fungicide
74-82-8 EN CI                         # methane
78-78-4 EN CI                         # isopentane
109-66-0 EN CI PL                     # pentane: foam blowing agent
7320-34-5 FD CL                       # tetrapotassium pyrophosphate
51274-00-1 CO PL CN                   # iron oxide yellow
8001-79-4 CO PC CI PH                 # castor oil
119515-38-7 PC                        # picaridin: insect repellent
122-34-9 AG                           # simazine
1582-09-8 AG                          # trifluralin
16672-87-0 AG                         # ethephon: plant growth regulator
1910-42-5 AG                          # paraquat dichloride
30560-19-1 AG                         # acephate
65733-16-6 AG                         # methoprene
72178-02-0 AG                         # fomesafen
91-20-3 CI CL                         # naphthalene
28553-12-0 PL AU                      # DINP plasticizer
7440-70-2 MM                          # calcium metal
95-63-6 EN CO CI                      # pseudocumene
79-33-4 FD PL PC                      # L-lactic acid
5989-27-5 FD PC CL                    # d-limonene
68584-22-5 CL CI                      # alkylbenzene sulfonic acid
1308-38-9 CO CN MM                    # chromium oxide green
1338-43-8 FD PC CI                    # sorbitan oleate
1702-17-6 AG                          # clopyralid
24307-26-4 AG                         # mepiquat chloride
26002-80-2 CL                         # phenothrin
74223-64-6 AG                         # metsulfuron-methyl
84087-01-4 AG                         # quinclorac
15625-89-5 CO EL                      # TMPTA: UV-cure coatings
793-24-8 RU AU                        # 6PPD: tire antiozonant
13674-84-5 PL CN                      # TCPP flame retardant
77-99-6 CO PL                         # trimethylolpropane
1119-40-0 CO CL                       # dimethyl glutarate
546-93-0 FD PH PL                     # magnesium carbonate
77-73-6 PL CI                         # dicyclopentadiene
95-14-7 MM AU WT                      # benzotriazole: corrosion inhibitor
61790-69-0 OG CO                      # tall oil amidoamine
120962-03-0 FD EN                     # canola oil
104040-79-1 AG                        # dicamba DGA salt
97886-45-8 AG                         # dithiopyr
68140-01-2 PC CL                      # cocamidopropyl dimethylamine
67784-80-9 EN CI                      # soy methyl ester: biodiesel
7772-98-7 MM WT CI                    # sodium thiosulfate
68585-47-7 PC CL                      # sodium alkyl sulfate
1327-41-9 WT PC                       # basic aluminum chloride: coagulant, antiperspirant
7446-70-0 CI PH                       # aluminum chloride: catalyst
110-27-0 PC                           # isopropyl myristate
121-91-5 PL CO                        # isophthalic acid
57-10-3 PC FD CI                      # palmitic acid
12280-03-4 AG CL                      # disodium octaborate tetrahydrate
107-41-5 CO PC                        # hexylene glycol
6422-86-2 PL                          # DOTP plasticizer
577-11-7 CO AG PC                     # docusate sodium: wetting agent
69012-64-2 CN                         # silica fume: concrete additive
131929-60-7 AG                        # spinosad
29450-45-1 AG                         # MCPA 2-ethylhexyl ester
34256-82-1 AG                         # acetochlor
35367-38-5 AG                         # diflubenzuron
447399-55-5 AG                        # pyroxasulfone
57213-69-1 AG                         # triclopyr TEA salt
1341-49-7 EL MM CL                    # ammonium bifluoride: etching, cleaning
108-91-8 WT RU CI                     # cyclohexylamine: boiler corrosion inhibitor
68513-65-5 EN                         # butane mix
60676-86-0 EL CN                      # fused silica
84605-20-9 EN AU                      # polyisobutylene succinimide dispersant
68439-57-6 CL PC                      # sodium alpha-olefin sulfonate
1328-53-6 CO PL                       # phthalocyanine green
7440-36-0 MM PL                       # antimony
50-99-7 FD PH CI                      # glucose
68515-73-1 CL PC AG                   # alkyl polyglucoside
11141-17-6 AG                         # azadirachtin (neem)
122931-48-0 AG                        # rimsulfuron
134-62-3 PC                           # DEET: insect repellent
51218-45-2 AG                         # propazine
8018-01-7 AG                          # mancozeb
27176-87-0 CL AG                      # dodecylbenzenesulfonic acid
61789-97-7 FD CI PC                   # tallow
540-88-5 CO CL                        # tert-butyl acetate
61789-30-8 CL PC                      # potassium coconut soap
68476-85-7 EN                         # LPG
37247-91-9 CN MM                      # dolomitic lime
144-62-7 MM CL TX                     # oxalic acid
131341-86-1 AG                        # fludioxonil
81335-77-5 AG                         # imazethapyr
108-78-1 PL CO CN                     # melamine
8029-43-4 FD                          # glucose syrup
78-70-6 PC CL FD                      # linalool
8050-26-8 CO RU                       # rosin ester: tackifier
97-53-0 PC FD PH                      # eugenol
2809-21-4 WT OG CL                    # HEDP: scale inhibitor
15708-41-5 AG                         # iron EDTA: micronutrient
31566-31-1 FD PC PL                   # glyceryl monostearate
16389-88-1 CN AG MM                   # dolomite
68411-46-1 EN AU                      # octylated diphenylamine: lubricant antioxidant
16893-85-9 WT                         # sodium fluorosilicate: water fluoridation
84852-15-3 CI CL                      # nonylphenol
120-51-4 PC PH                        # benzyl benzoate
110-17-8 FD PL CI                     # fumaric acid
1313-13-9 EL MM                       # manganese dioxide: batteries
108731-70-0 AG                        # fomesafen
121-75-5 AG                           # malathion
52315-07-8 AG CL                      # cypermethrin
57837-19-1 AG                         # metalaxyl
64700-56-7 AG                         # triclopyr butotyl
90-43-7 AG CL                         # 2-phenylphenol: fungicide, disinfectant
10222-01-2 WT OG PP                   # DBNPA biocide
1344-95-2 CN FD                       # calcium silicate
123-54-6 CI PL                        # acetylacetone
68915-31-1 FD CL WT                   # sodium polyphosphate
7681-38-1 CL MM                       # sodium bisulfate
52-51-7 WT PC OG                      # bronopol
112-60-7 CI OG                        # tetraethylene glycol
55566-30-8 OG WT TX                   # THPS biocide
1643-20-5 CL PC                       # lauramine oxide
24851-98-7 PC CL                      # methyl dihydrojasmonate: fragrance
68-04-2 FD PH CL                      # sodium citrate
1333-82-0 MM                          # chromium trioxide: plating
68609-97-2 CO                         # C12-14 glycidyl ether: epoxy diluent
7733-02-0 AG FD                       # zinc sulfate
84852-53-9 PL EL                      # decabromodiphenyl ethane: flame retardant
16291-96-6 FD WT                      # charcoal
10124-37-5 AG CN WT                   # calcium nitrate
68476-55-1 EN CI                      # C5-rich hydrocarbons
39312-80-6 AG                         # paraquat dichloride
26046-85-5 CL AG                      # phenothrin
51186-88-0 CL AG                      # phenothrin (isomer)
1313-59-3 CN MM                       # sodium oxide (glass, cement)
131929-63-0 AG                        # spinetoram
168316-95-8 AG                        # spinosad
108168-76-9 AG                        # azadirachtin
23031-36-9 CL AG                      # prallethrin
84603-69-0 PC                         # juniper extract
992-20-1 AG                           # azadirachtin
68909-20-6 CO PL RU PC                # hydrophobic fumed silica
27668-52-6 TX CL                      # silane quat antimicrobial
68606-26-8 EN                         # C3 hydrocarbons
77-06-5 AG                            # triiodobenzoic acid: plant growth regulator
88-82-4 AG                            # triiodobenzoic acid
68990-48-7 OG                         # tall oil imidazoline (TEPA)
68308-27-0 EN                         # refinery fuel gas
68603-42-9 PC CL                      # cocamide DEA
134758-95-5 EN AU                     # PIB succinimide dispersant
68476-52-8 CI EN                      # C4 cracker stream
54464-57-2 PC CL                      # Iso E Super fragrance
7440-03-1 MM                          # niobium: steel alloys
1312-81-8 EL CI                       # lanthanum oxide: catalysts, optics
104-55-2 FD PC                        # cinnamaldehyde
27519-02-4 AG                         # methomyl
314-40-9 AG                           # bromacil
68911-77-3 OG MM                      # ethoxylated tallow diamine salt
67762-26-9 EN CI                      # fatty acid methyl esters
461-58-5 CI PL EL                     # dicyandiamide: epoxy hardener
42978-66-5 CO EL                      # TPGDA: UV-cure monomer
1184-64-1 AG CO                       # copper carbonate
7620-77-1 AU EN                       # lithium 12-hydroxystearate: grease
7784-30-7 CI CO                       # aluminum phosphate
108-10-1 CO CI MM                     # MIBK solvent
10377-60-3 AG                         # magnesium nitrate
95-33-0 RU                            # CBS rubber accelerator
409-21-2 MM EL AU                     # silicon carbide
141-53-7 OG CI                        # sodium formate: drilling fluid, de-icing
98-83-9 PL CI                         # alpha-methylstyrene
68081-81-2 CL                         # sodium alkylbenzene sulfonate
112-07-2 CO                           # butyl glycol acetate
106-24-1 PC CL                        # geraniol
8017-16-1 AG FD CI                    # polyphosphoric acid
143-33-9 MM CI                        # sodium cyanide: gold mining
119446-68-3 AG                        # difenoconazole
147150-35-4 AG                        # cloransulam-methyl
1689-99-2 AG                          # bromoxynil octanoate
173584-44-6 AG                        # indoxacarb
19666-30-9 AG                         # oxadiazon
51707-55-2 AG                         # thidiazuron
56634-95-8 AG                         # bromoxynil octanoate
66230-04-4 AG                         # esfenvalerate
66323-04-4 AG                         # esfenvalerate
70630-17-0 AG                         # mefenoxam
79622-59-6 AG                         # fluazinam
102-76-1 FD PC PL                     # triacetin
13048-33-4 CO EL                      # HDDA: UV-cure monomer
6915-15-7 FD PC                       # malic acid
98-54-4 PL CO CI                      # 4-tert-butylphenol
117-81-7 PL                           # DEHP plasticizer
557-04-0 PH PC PL                     # magnesium stearate
7440-67-7 MM EL                       # zirconium metal
7778-53-2 FD CL AG                    # tripotassium phosphate
77-90-7 PL PC                         # acetyl tributyl citrate
7789-75-5 MM EL                       # fluorspar
50-70-4 FD PC PH                      # sorbitol
1314-35-8 EL CI                       # tungsten oxide
55406-53-6 CO PC                      # IPBC preservative
60-12-8 PC                            # phenethyl alcohol: fragrance
14025-21-9 AG                         # zinc EDTA
64665-57-2 WT MM                      # sodium tolyltriazole
8030-30-6 CI EN                       # naphtha
84-74-2 PL CO                         # dibutyl phthalate
13598-36-2 WT CI                      # phosphorous acid
3319-31-1 PL                          # TOTM plasticizer
68611-44-9 CO RU PL                   # hydrophobic silica
7553-56-2 PH WT CI                    # iodine
57472-68-1 CO EL                      # DPGDA: UV-cure monomer
26038-87-9 MM AG                      # MEA borate: metalworking fluid
7720-78-7 WT AG                       # ferrous sulfate
5567-15-7 CO PL                       # pigment yellow 83
4259-15-8 EN AU                       # zinc dialkyldithiophosphate: antiwear
73398-61-5 FD PC                      # caprylic/capric triglyceride
67701-08-0 CI RU CL                   # fatty acids C16-18 unsaturated
14701-21-4 WT EL                      # silver ion
16079-88-2 WT                         # BCDMH: pool and spa sanitizer
50723-80-3 AG                         # sodium bentazon
66423-09-4 AG                         # mecoprop-P DMA salt
709-98-8 AG                           # propanil
95266-40-3 AG                         # trinexapac-ethyl
68953-36-6 OG                         # tall oil polyamine (TEPA)
61791-39-7 OG                         # hydroxyethyl tall oil imidazoline
7779-90-0 CO                          # zinc phosphate: anticorrosion pigment
125-12-2 PC CL                        # isobornyl acetate
30525-89-4 PL AG CI                   # paraformaldehyde
57675-44-2 EN AU                      # TMP trioleate: biodegradable lubricant
301-02-0 PL                           # oleamide: slip agent
811-97-2 AU CN PH                     # HFC-134a refrigerant
85536-14-7 CL                         # linear alkylbenzene sulfonic acid
69-72-7 PH PC CI                      # salicylic acid
12138-09-9 AU EN                      # tungsten disulfide: lubricant
1333-22-8 AG                          # basic copper sulfate
110615-47-9 CL PC                     # alkyl polyglucoside
2530-83-8 CO PL CN                    # glycidoxy silane: adhesion promoter
10028-22-5 WT                         # ferric sulfate: coagulant
68139-30-0 PC CL OG                   # cocamidopropyl hydroxysultaine
95-31-8 RU                            # TBBS rubber accelerator
127-09-3 FD TX CI                     # sodium acetate
14464-46-1 CN MM                      # cristobalite
540-72-7 TX AG CI                     # sodium thiocyanate
27813-02-1 CO PL                      # hydroxypropyl methacrylate
100784-20-1 AG                        # halosulfuron-methyl
101917-66-2 AG                        # imazapyr ammonium salt
128639-02-1 AG                        # carfentrazone-ethyl
149877-41-8 AG                        # bifenazate
57754-85-5 AG                         # clopyralid MEA salt
68359-37-5 AG CL                      # cyfluthrin
81510-83-0 AG                         # imazapyr isopropylamine salt
82027-59-6 WT AG                      # copper triethanolamine: algaecide
83-73-8 PH                            # iodoquinol
1314-98-3 EL CO                       # zinc sulfide
8023-77-6 FD PH                       # capsicum oleoresin
7447-39-4 CI AG                       # copper chloride
124-17-4 CO                           # butyl diglycol acetate
8050-31-5 CO RU FD                    # glycerol rosin ester
101-83-7 RU OG                        # dicyclohexylamine
115-95-7 PC CL                        # linalyl acetate
136-53-8 CO PL                        # zinc octoate: drier, catalyst
12765-51-4 PL EL                      # lead sulfate (basic): PVC stabilizer
5888-33-5 CO EL                       # isobornyl acrylate
65996-93-2 MM CN                      # coal tar pitch: anodes, roofing
53306-54-0 PL                         # DPHP plasticizer
94108-97-1 CO EL                      # di-TMPTA: UV-cure monomer
1306-38-3 EL AU                       # cerium oxide: polishing, catalysts
7758-94-3 WT                          # ferrous chloride
822-16-2 PC CL                        # sodium stearate
2943-75-1 CN CO                       # octyltriethoxysilane: water repellent
8001-78-3 CO PC                       # hydrogenated castor oil
67701-06-8 RU CL CI                   # fatty acids C14-18
8001-26-1 CO FD                       # linseed oil
18479-58-8 PC CL                      # dihydromyrcenol
15214-89-8 OG WT PC                   # AMPS monomer
474919-59-0 PL                        # DINCH plasticizer
6419-19-8 WT CL                       # ATMP scale inhibitor
1332-14-5 AG                          # basic copper sulfate
1344-73-6 AG                          # basic copper sulfate
135410-20-7 AG                        # acetamiprid
8011-63-0 AG                          # basic copper sulfate (Bordeaux)
90982-32-4 AG                         # chlorimuron-ethyl
1222-05-5 PC CL                       # galaxolide musk
120-78-5 RU                           # MBTS rubber accelerator
6153-56-6 MM CL                       # oxalic acid dihydrate
84-66-2 PC PL                         # diethyl phthalate
52829-07-9 PL                         # HALS 770 light stabilizer
1302-42-7 WT CN PP                    # sodium aluminate
7558-79-4 FD WT                       # disodium phosphate
1312-76-1 CN CO                       # potassium silicate
88-41-5 PC CL                         # 2-tert-butylcyclohexyl acetate
7775-14-6 TX PP                       # sodium hydrosulfite: vat dye, bleaching
354-33-6 CN                           # HFC-125 refrigerant
12179-04-3 CL CN AG                   # borax pentahydrate
61788-89-4 CO OG                      # dimer acid: polyamides, corrosion inhibitors
108-87-2 CO CI                        # methylcyclohexane
32210-23-4 PC CL                      # 4-tert-butylcyclohexyl acetate
101-86-0 PC CL                        # hexyl cinnamal
8002-43-5 FD PH PC                    # lecithin
12136-45-7 AG CN                      # potassium oxide
26836-07-7 CL                         # MEA dodecylbenzenesulfonate
544-63-8 PC CL                        # myristic acid
5281-04-9 CO PL                       # pigment red 57:1
114959-46-5 EN AU                     # calcium alkylsalicylate detergent
113706-15-3 EN AU                     # zinc dialkyldithiophosphate
107-46-0 PC EL                        # hexamethyldisiloxane
627-93-0 CO CI                        # dimethyl adipate
68476-50-6 EN CI                      # C5-6 hydrocarbons
21351-39-3 AG                         # urea sulfate
1982-69-0 AG                          # dicamba sodium salt
7758-16-9 FD                          # sodium acid pyrophosphate: leavening
999-97-3 PH EL                        # HMDS: silylating agent
1332-65-6 AG                          # copper oxychloride
67701-01-3 CL PC                      # fatty acids C12-18
10196-04-0 PP                         # ammonium sulfite
140-11-4 PC CL                        # benzyl acetate
980-26-7 CO PL                        # quinacridone red
2634-33-5 CO CL                       # BIT preservative
16470-24-9 PP TX CL                   # optical brightener
101200-48-0 AG                        # tribenuron-methyl
165252-70-0 AG                        # dinotefuran
62476-59-9 AG                         # acifluorfen sodium
76738-62-0 AG                         # paclobutrazol
79227-27-3 AG                         # thifensulfuron-methyl
79277-27-3 AG                         # thifensulfuron-methyl
88671-89-0 AG                         # myclobutanil
98967-40-9 AG                         # flumetsulam
7784-18-1 MM                          # aluminum fluoride: smelting
106-65-0 CO CI                        # dimethyl succinate
30399-84-9 PC EN                      # isostearic acid
10294-56-1 CI WT                      # phosphorous acid
7775-27-1 EL PL                       # sodium persulfate: initiator, etchant
2451-62-9 CO                          # TGIC: powder coating hardener
68526-55-6 CI                         # C8-10 olefins
104-67-6 FD PC                        # gamma-undecalactone
5468-75-7 CO PL                       # pigment yellow 14
122-62-3 PL EN                        # DOS plasticizer
112926-00-8 FD PC CO                  # precipitated silica gel
15375-84-5 AG                         # manganese EDTA
75-10-5 CN                            # HFC-32 refrigerant
115-86-6 PL EL                        # triphenyl phosphate: flame retardant
6358-31-2 CO PL                       # pigment yellow 74
68953-58-2 OG CO                      # organoclay quat
919-30-2 CO PL RU                     # aminopropyltriethoxysilane
68608-26-4 EN MM                      # sodium petroleum sulfonate
1344-43-0 AG MM                       # manganese oxide
105-95-3 PC                           # ethylene brassylate musk
1300-72-7 CL                          # sodium xylene sulfonate: hydrotrope
91-64-5 PC                            # coumarin
68308-53-2 CO CI                      # soya fatty acids
29806-73-3 PC                         # ethylhexyl palmitate
100-97-0 RU PL PH                     # hexamine
108-11-2 MM                           # MIBC: flotation frother
7023-61-2 CO PL                       # pigment red 48
61788-44-1 RU PL                      # styrenated phenol: antioxidant
5392-40-5 PC FD                       # citral
102-06-7 RU                           # DPG rubber accelerator
287-92-3 PL CN                        # cyclopentane: foam blowing agent
552-30-7 PL CO                        # trimellitic anhydride
7440-23-5 CI                          # sodium metal
118-58-1 PC                           # benzyl salicylate
1315501-18-8 AG                       # zeta-cypermethrin
148-79-8 AG FD                        # thiabendazole
153233-91-1 AG                        # etoxazole
161050-58-4 AG                        # methoxyfenozide
2039-46-5 AG                          # MCPA DMA salt
36734-19-7 AG                         # iprodione
70901-12-1 AG                         # glyphosate potassium salt
50-81-7 FD PH PC                      # vitamin C
68937-96-2 EN OG                      # TBPS: sulfiding agent
68955-19-1 PC CL                      # sodium coco sulfate
67762-77-0 EN AU                      # PIBSA dispersant intermediate
68515-49-1 PL AU                      # DIDP plasticizer
89347-09-1 EN AU                      # thiadiazole lubricant additive
134-20-3 FD PC                        # methyl anthranilate
112945-52-5 CO PC FD                  # fumed silica
112-18-5 CI CL                        # dimethyl dodecylamine
1330-43-4 CN CL                       # anhydrous borax
2163-42-0 CO PL                       # 2-methyl-1,3-propanediol
3147-75-9 PL CO                       # UV-329 absorber
96-49-1 EL CI                         # ethylene carbonate: battery electrolyte
63500-71-0 PC CL                      # florol fragrance
89-83-8 PC PH FD                      # thymol
10192-30-0 PP CI                      # ammonium bisulfite
1843-05-6 PL CO                       # UV-531 absorber
7758-23-8 FD AG                       # monocalcium phosphate
27138-31-4 CO PL                      # DPG dibenzoate plasticizer
7446-19-7 AG FD                       # zinc sulfate monohydrate
104-61-0 FD PC                        # gamma-nonalactone
26530-20-1 CO PL                      # OIT preservative
26264-06-2 AG CL                      # calcium dodecylbenzenesulfonate
7761-88-8 EL PH                       # silver nitrate
6259-76-3 PC                          # hexyl salicylate
112-84-5 PL                           # erucamide: slip agent
80-54-6 PC                            # lilial fragrance
929-06-6 EL OG CI                     # diglycolamine: gas treating, electronics
56-40-6 FD PH                         # glycine
68527-19-5 EN                         # C1-4 hydrocarbons
1332-03-2 AG                          # basic copper sulfate
68921-67-5 EN CI                      # cracker distillation residues
68038-71-1 AG                         # Bt galleriae biological insecticide
70901-20-1 AG                         # glyphosate potassium salt
67701-05-7 CL PC CI                   # fatty acids C8-18
11138-60-6 EN AU                      # TMP caprylate/caprate ester lubricant
61790-50-9 PP RU                      # potassium rosinate: sizing, emulsifier
11097-59-9 PL PH                      # hydrotalcite: PVC stabilizer, antacid
63231-60-7 PC CO RU FD                # microcrystalline wax
120-32-1 CL                           # chlorophene disinfectant
16484-77-8 AG                         # mecoprop-P
19408-84-5 PH PC                      # dihydrocapsaicin
199111-50-7 TX CL                     # silane quat antimicrobial
28789-35-7 PH AG                      # capsaicin
2921-88-2 AG                          # chlorpyrifos
33956-49-9 AG                         # codling moth pheromone
404-86-4 PH AG FD                     # capsaicin
8002-65-1 AG PC                       # neem oil
9012-76-4 AG WT PC FD                 # chitosan
62-54-4 FD CN                         # calcium acetate
78-10-4 CO CN EL                      # TEOS: silica binder
13598-37-3 CO MM                      # zinc dihydrogen phosphate: metal pretreatment
6317-18-6 WT PP                       # MBT biocide
3648-20-2 PL AU                       # DUP plasticizer
10543-57-4 CL TX                      # TAED bleach activator
10124-65-9 CL PC                      # potassium laurate
7757-93-9 FD PH                       # dicalcium phosphate
112-12-9 AG PC                        # 2-undecanone: repellent
68937-75-7 CI PC                      # C8-10 fatty acids
94-28-0 PL                            # TEG di-2-ethylhexanoate plasticizer
2425-79-8 CO EL                       # butanediol diglycidyl ether
3332-27-2 CL PC                       # myristamine oxide
127-19-5 PL TX PH                     # DMAc solvent
1317-36-8 EL AU                       # lead monoxide: batteries
12054-48-7 EL                         # nickel hydroxide: batteries
2786-76-7 CO PL                       # pigment red 170
111-82-0 PC CI                        # methyl laurate
61789-86-4 EN AU                      # calcium petroleum sulfonate detergent
10534-87-9 EL                         # copper tetraammine chloride: PCB etch
78-69-3 PC CL                         # tetrahydrolinalool
119-36-8 PC FD PH                     # methyl salicylate
1314-84-7 AG                          # zinc phosphide rodenticide
722503-68-6 EN AU                     # calcium alkyltoluene sulfonate detergent
12125-01-8 EL MM                      # ammonium fluoride: glass etch
3159-62-4 EN AU                       # calcium 12-hydroxystearate grease
1066-33-7 FD AG                       # ammonium bicarbonate
61790-44-1 CL MM                      # potassium tall oil soap
67989-23-5 PL                         # trimellitate plasticizer
1559-34-8 EN AU                       # butyl tetraglycol: brake fluid
143-18-0 CL PC                        # potassium oleate
5102-83-0 CO PL                       # pigment yellow 13
78-40-0 PL CI                         # triethyl phosphate
67762-79-2 EN AU                      # polybutenyl succinic anhydride
104-15-4 CI CO PL                     # p-toluenesulfonic acid: catalyst
7440-69-9 MM PH                       # bismuth
137-26-8 RU AG                        # thiram: accelerator, fungicide
123-11-5 PC FD                        # anisaldehyde
27178-16-1 PL                         # DIDA plasticizer
22047-49-0 PC                         # ethylhexyl stearate
64359-81-5 CO                         # DCOIT antifouling biocide
106-22-9 PC CL                        # citronellol
7727-54-0 PL EL PC                    # ammonium persulfate
68584-23-6 AG CL                      # calcium alkylbenzene sulfonate
8001-31-8 FD PC CL                    # coconut oil
627-83-8 PC                           # glycol distearate
149-30-4 RU                           # MBT rubber accelerator
7534-94-3 CO                          # isobornyl methacrylate
544-17-2 FD CN                        # calcium formate
68411-78-9 EL                         # lead oxide (battery)
68989-98-0 EN                         # vegetable oil residues
68476-46-0 EN                         # catalytic cracker distillates
2235-43-0 WT                          # ATMP sodium salt
141517-21-7 AG                        # trifloxystrobin
175013-18-0 AG                        # pyraclostrobin
203313-25-1 AG                        # spirotetramat
32289-58-0 PC WT                      # PHMB biocide
51235-04-2 AG                         # hexazinone
66215-27-8 AG                         # cyromazine
79241-46-6 AG                         # fluazifop-P-butyl
81777-89-1 AG                         # clomazone
126-58-9 CO PL                        # dipentaerythritol
124-41-4 EN CI PH                     # sodium methoxide: biodiesel catalyst
79-94-7 PL EL                         # TBBPA flame retardant
108-45-2 CO PL TX                     # m-phenylenediamine
513-77-9 CN EL                        # barium carbonate: glass, ceramics
68910-32-7 OG CL                      # MEA alkylbenzene sulfonate
8015-86-9 FD PC CO                    # carnauba wax
598-62-9 AG FD                        # manganese carbonate
1317-42-6 CI                          # cobalt sulfide catalyst
77-93-0 FD PC PL                      # triethyl citrate
73138-40-6 EN AU                      # TMP cocoate lubricant
68140-00-1 PC CL                      # cocamide MEA
1332-07-6 PL CO                       # zinc borate: flame retardant
33703-08-1 PL                         # DINA plasticizer
7722-64-7 WT CI                       # potassium permanganate
1314-62-1 CI EL                       # vanadium pentoxide catalyst
68476-40-4 EN                         # C3-4 hydrocarbons
7446-14-2 EL                          # lead sulfate: batteries
108-67-8 CO EN                        # mesitylene
75-37-6 CN PC                         # HFC-152a propellant
57-48-7 FD                            # fructose
94270-86-7 EN AU                      # tolyltriazole amine: lubricant additive
68956-68-3 FD EN                      # vegetable oils
119-61-9 CO PC                        # benzophenone: photoinitiator
8009-03-8 PC PH                       # petrolatum
4292-10-8 PC CL                       # lauramidopropyl betaine
110-43-0 PC FD                        # 2-heptanone
84605-29-8 EN AU                      # ZDDP
7452-79-1 FD PC                       # ethyl 2-methylbutyrate
111-44-4 CI                           # bis(2-chloroethyl) ether
63231-67-4 FD PC CI                   # silica gel desiccant
98-86-2 PC CI                         # acetophenone
68952-94-3 EN CI                      # vegetable oil soapstock
7446-11-9 CI CL                       # sulfur trioxide: sulfonation
142-92-7 PC FD                        # hexyl acetate
75-75-2 EL CI MM                      # methanesulfonic acid
15827-60-8 WT OG CL                   # DTPMP scale inhibitor
142-90-5 CO EN                        # lauryl methacrylate
68604-40-0 EN                         # FAME distillation residues
123-77-3 PL RU                        # azodicarbonamide blowing agent
68476-80-2 FD PH                      # deodorizer distillate (tocopherols)
41098-56-0 PP TX                      # optical brightener
67701-09-1 CL                         # potassium fatty acid soap
12645-31-7 MM OG                      # 2-ethylhexyl phosphate
8052-41-3 CO CL                       # Stoddard solvent
1760-24-3 CO PL                       # diamino silane coupling agent
100-79-8 PC CO                        # solketal
98-55-5 PC CL                         # alpha-terpineol
420-46-2 CN                           # HFC-143a refrigerant
7719-12-2 CI AG                       # phosphorus trichloride
41556-26-7 PL CO                      # HALS 292
7440-33-7 MM EL                       # tungsten
112-57-2 CO OG CI                     # TEPA: epoxy hardener
3622-84-2 PL                          # BBSA plasticizer for nylon
114370-14-8 AG                        # glyphosate ammonium salt
116714-46-6 AG                        # novaluron
127277-53-6 AG                        # prohexadione-calcium
153719-23-4 AG                        # thiamethoxam
18584-79-7 AG                         # 2,4-D TIPA salt
1942-71-8 AG                          # propargite
210631-68-8 AG                        # topramezone
2312-35-8 AG                          # propargite
26225-79-6 AG                         # phenmedipham
28079-04-1 AG                         # fruit moth pheromone
32341-80-3 AG                         # 2,4-D TIPA salt
38363-29-0 AG                         # fruit moth pheromone
40642-40-8 AG                         # fruit moth pheromone
63-25-2 AG CL                         # carbaryl
73049-75-9 CL WT                      # quat disinfectant
76-06-2 AG                            # chloropicrin fumigant
80844-07-1 AG                         # etofenprox
22984-54-9 CN CO                      # oxime silane: sealant crosslinker
10081-67-1 EN AU RU                   # dicumyl diphenylamine antioxidant
1338-41-6 FD PC                       # sorbitan stearate
7785-87-7 AG FD                       # manganese sulfate
7738-94-5 MM                          # chromic acid: plating
12001-26-2 CO PC CN                   # mica
106-14-9 EN AU PC                     # 12-hydroxystearic acid
8008-57-9 FD PC CL                    # sweet orange oil
1314-36-9 EL                          # yttrium oxide: phosphors, ceramics
3926-62-3 AG CI                       # sodium chloroacetate
7681-53-0 EL MM                       # sodium hypophosphite: electroless nickel
9016-45-9 CL OG AG                    # nonylphenol ethoxylate
1317-80-2 CO PL                       # rutile TiO2
12042-68-1 CN                         # calcium aluminate
101-84-8 PC CI                        # diphenyl ether
7440-24-6 MM EL                       # strontium
139-08-2 CL WT                        # myristalkonium chloride
16455-61-1 AG                         # iron EDDHA
96-29-7 CO                            # MEKO anti-skinning agent
57455-37-5 CO PL                      # ultramarine blue
123-92-2 PC FD CO                     # isoamyl acetate
23783-42-8 EN AU                      # methyl tetraglycol: brake fluid
27323-41-7 CL PC                      # TEA dodecylbenzenesulfonate
15096-52-3 MM                         # cryolite: aluminum smelting
1344-00-9 FD PP CO                    # sodium aluminosilicate
67485-29-4 AG CL                      # hydramethylnon bait
78-92-2 CI CO                         # 2-butanol
108-46-3 RU CO PH                     # resorcinol
67989-88-2 AG                         # copper EDTA
15245-12-2 AG                         # calcium ammonium nitrate
68081-96-9 PC CL                      # ammonium alkyl sulfate
10102-17-7 MM WT                      # sodium thiosulfate pentahydrate
127-68-4 TX MM                        # sodium nitrobenzenesulfonate
2768-02-7 PL CN                       # vinyltrimethoxysilane: cable crosslinking
24634-61-5 FD PC                      # potassium sorbate
68424-61-3 FD PC PL                   # mono/diglycerides
108-83-8 CO                           # diisobutyl ketone
7440-38-2 EL MM                       # arsenic: semiconductors
14025-15-1 AG                         # copper EDTA
7440-55-3 EL                          # gallium
631-61-8 FD CI                        # ammonium acetate
68186-90-3 CO PL                      # pigment brown 24
93-92-5 PC                            # styrallyl acetate
121-32-4 FD PC                        # ethyl vanillin
7550-45-0 CO CI                       # titanium tetrachloride: TiO2 route
25496-72-4 FD PC                      # glyceryl oleate
112-31-2 PC FD                        # decanal
30989-05-0 EN AU                      # borate ester: brake fluid
7779-88-6 CI AG                       # zinc nitrate
8000-41-7 PC CL                       # terpineol
40372-66-5 WT                         # PBTC sodium salt
77-83-8 PC FD                         # strawberry aldehyde
8000-48-4 PC PH                       # eucalyptus oil
84632-65-5 CO PL                      # pigment red 254 (DPP)
10034-99-8 AG FD PH                   # Epsom salt
37640-57-6 PL                         # melamine cyanurate: flame retardant
839-90-7 PL CO                        # THEIC
112-75-4 CI CL                        # dimethyl tetradecylamine
141-97-9 CI FD                        # ethyl acetoacetate
2855-13-2 CO CN                       # IPDA: epoxy hardener
105839-69-8 EN AU                     # neopentyl glycol ester lubricant
7789-23-3 CI MM                       # potassium fluoride
155-04-4 RU                           # ZMBT rubber accelerator
93-83-4 PC CL                         # oleamide DEA
100-52-7 FD PC CI                     # benzaldehyde
6864-37-5 CO                          # MACM: epoxy hardener
68476-42-6 EN                         # C4-5 hydrocarbons
93-04-9 PC                            # nerolin fragrance
68515-43-5 PL                         # C9-11 phthalate plasticizer
6413-10-1 PC                          # fructone fragrance
6041-94-7 CO PL                       # pigment red 2
111-84-2 CI EN                        # nonane
111-57-9 PL PC                        # stearamide MEA
6846-50-0 PL                          # TXIB plasticizer
48145-04-6 CO EL                      # phenoxyethyl acrylate
67762-27-0 PC CL                      # cetearyl alcohol
157905-74-3 CL                        # esterquat fabric softener
125401-92-5 AG                        # bispyribac-sodium
133-06-2 AG                           # captan
141776-32-1 AG                        # sulfosulfuron
14215-52-2 AG WT                      # copper ethanolamine algaecide
181274-17-9 AG                        # flucarbazone-sodium
1929-73-3 AG                          # 2,4-D butoxyethyl ester
2302-17-2 AG                          # asulam sodium
243973-20-8 AG                        # pinoxaden
25606-41-1 AG                         # propamocarb hydrochloride
3100-04-7 AG FD                       # 1-MCP: produce ripening control
34014-18-1 AG                         # tebuthiuron
55335-06-3 AG                         # triclopyr
74222-97-2 AG                         # sulfometuron-methyl
77501-63-4 AG                         # lactofen
78587-05-0 AG                         # hexythiazox
81362-49-4 AG                         # lactofen
83513-60-4 AG                         # lactofen
94-74-6 AG                            # MCPA
36888-99-0 CO PL                      # pigment yellow 139
6440-58-0 PC CL                       # DMDM hydantoin preservative
8002-75-3 FD PC EN                    # palm oil
298-07-7 MM                           # D2EHPA: metal extraction
112-24-3 CO OG CI                     # TETA: epoxy hardener
683-10-3 PC CL                        # lauryl betaine
68039-49-6 PC CL                      # triplal fragrance
23128-74-7 PL                         # antioxidant 1098
1345-25-1 MM                          # wustite
1928735-59-4 EN AU                    # molybdenum dithiocarbamate friction modifier
706-14-9 FD PC                        # gamma-decalactone
1306-19-0 EL                          # cadmium oxide
108-90-7 CI                           # chlorobenzene
151-05-3 PC                           # dimethyl benzyl carbinyl acetate
4986-89-4 CO EL                       # PETTA: UV-cure monomer
68424-16-8 PL                         # calcium fatty acid salts
1302-93-8 CN MM                       # mullite refractory
68610-51-5 RU PL                      # Wingstay L antioxidant
28629-66-5 EN AU                      # ZDDP
62125-22-8 PC                         # pentaerythrityl tetraisostearate
56539-66-3 CO CL                      # methoxymethylbutanol solvent
2235-00-9 PC CO                       # N-vinylcaprolactam
68476-25-5 CN                         # feldspar: glass, ceramics
143-24-8 EL CI                        # tetraglyme
5160-02-1 CO PL                       # pigment red 53
2216-51-5 PC FD PH                    # menthol
14726-36-4 RU                         # ZBEC rubber accelerator
74-83-9 AG                            # methyl bromide fumigant
110-94-1 CI PL                        # glutaric acid
3896-11-5 PL                          # UV-326 absorber
8001-21-6 FD PC                       # sunflower oil
68515-48-0 PL                         # DINP (C9-rich)
97503-12-3 EN AU                      # thiadiazole lubricant additive
7440-42-8 MM EL                       # boron
137-16-6 PC                           # sodium lauroyl sarcosinate
10101-50-5 EL WT                      # sodium permanganate
65997-13-9 CO PC                      # hydrogenated rosin ester
112-36-7 EL CI                        # diethylene glycol diethyl ether
3164-85-0 PL CO                       # potassium octoate: PU catalyst
68512-91-4 EN                         # C3-4 distillates
65996-89-6 CN MM                      # coal tar
112-69-6 CI PC                        # dimethyl hexadecylamine
7447-41-8 EL                          # lithium chloride
115-10-6 PC EN                        # dimethyl ether propellant
8000-29-1 AG PC                       # citronella oil
123-28-4 PL                           # DLTDP antioxidant
470-82-6 PC FD PH                     # eucalyptol
110553-27-0 RU PL                     # antioxidant 1520
1318-02-1 CI CL PL                    # zeolites
27676-62-6 PL                         # antioxidant 3114
513-35-9 CI                           # 2-methyl-2-butene
68990-47-6 OG                         # tall oil amidoamine maleic adduct
"""
cas = {}
for line in T.strip().splitlines():
    code = line.split("#")[0].split()
    if code:
        assert code[0] not in cas, code[0]
        cas[code[0]] = [I[k] for k in code[1:]]
out = {"_note": "Industries that use each chemical, in cacho55's own words from general industry knowledge; not from a third-party database. Company-page rows add their own category at build time.",
       "industries": list(I.values()), "cas": cas}
(ROOT / "data" / "enduse.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(cas), "chemicals tagged")
