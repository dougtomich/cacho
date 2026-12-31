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
"""
cas = {}
for line in T.strip().splitlines():
    code = line.split("#")[0].split()
    if code:
        assert code[0] not in cas, code[0]
        cas[code[0]] = [I[k] for k in code[1:]]
out = {"_note": "Industries that use each chemical, in Tomich LLC's own words from general industry knowledge; not from a third-party database. Company-page rows add their own category at build time.",
       "industries": list(I.values()), "cas": cas}
(ROOT / "data" / "enduse.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(cas), "chemicals tagged")
