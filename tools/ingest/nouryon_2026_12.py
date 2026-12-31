#!/usr/bin/env python3
"""Nouryon catalog, first batch (Dec 31 2026), hand-collected from nouryon.com pages.

Facts only, in our own words, each record linked to the Nouryon page it came from (licence key
company-facts). Writes data/sources/company-nouryon.json. One row per active chemical; grades,
solutions and brand names are folded into "trade" and "synonyms". Nouryon's product pages don't
tie a product to a plant, so "plant" says so and "plantNote" carries what Nouryon does say.
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
P = "https://www.nouryon.com/product/"
ALKYL_BROCHURE = "https://www.nouryon.com/globalassets/inriver/resources/brochure-metal-alkyls-en_us.pdf"
PVC_BROCHURE = "https://www.nouryon.com/globalassets/inriver/resources/brochure-essential-ingredients-for-pvc-production-glo-en_us.pdf"
NOT_STATED = "Plant not stated"
ALKYL_NOTE = "Nouryon says its Battleground, Texas site makes metal alkyls (news, Oct 2019), but not which ones."
PEROX_NOTE = "Nouryon's Pasadena, Texas plant is listed under polymerization chemicals; product pages don't name a plant."

def rec(cas, name, desc, cat, url, trade="", syn=(), sold="", note=""):
    return {"cas": cas, "name": name, "synonyms": list(syn), "co": "Nouryon", "cc": "ZZ",
            "act": "Sells (catalog)", "plant": NOT_STATED, "plantNote": note, "trade": trade,
            "cat": cat, "desc": desc, "soldIn": sold, "hs": "", "year": "2026", "url": url}

AL = "Plastics and polymers"
R = []
# Metal alkyls (product pages where fetched, otherwise the metal alkyls brochure)
R += [
 rec("97-93-8", "Triethylaluminum", "Pyrophoric aluminum alkyl used as a co-catalyst for polyolefins and rubber, and as a reagent in drug synthesis.",
     AL + "; Rubber; Pharmaceuticals", P + "teal-triethylaluminum-cas-97-93-8", "TEAL", ["TEAL", "TEA"], "Asia, Europe, Latin America, Middle East, North America", ALKYL_NOTE),
 rec("75-24-1", "Trimethylaluminum", "Aluminum alkyl used as a polyethylene co-catalyst and as a methylating reagent in fine chemicals.",
     AL + "; Pharmaceuticals", P + "tmal-trimethylaluminum-cas-75-24-1", "TMAL", ["TMAL", "TMA"], "North America", ALKYL_NOTE),
 rec("100-99-2", "Triisobutylaluminum", "Aluminum alkyl co-catalyst for Ziegler-Natta polymerization of polyethylene and rubber.",
     AL + "; Rubber", P + "tibal-triisobutylaluminum-cas-100-99-2", "TIBAL", ["TIBAL", "TIBA"], "Asia, Europe, North America", ALKYL_NOTE),
 rec("12075-68-2", "Ethylaluminum sesquichloride", "Chlorinated aluminum alkyl co-catalyst for alpha olefins, rubber and polyethylene.",
     AL + "; Rubber", P + "easc-ethylaluminum-sesquichloride-cas-12075-68-2", "EASC", ["EASC"], "Europe, North America", ALKYL_NOTE),
 rec("557-20-0", "Diethylzinc", "Zinc alkyl; Nouryon's high-purity grade is a precursor for thin films in solar cells and displays.",
     "Electronics; " + AL, P + "dezn-tco-diethylzinc-cas-557-20-0", "DEZn TCO", ["DEZ", "DEZn", "Zinc diethyl"], "", ALKYL_NOTE),
]
for cas, name, ac in [("1116-73-0", "Tri-n-hexylaluminum", "TNHAL"), ("1070-00-4", "Tri-n-octylaluminum", "TNOAL"),
                      ("1586-92-1", "Diethylaluminum ethoxide", "DEAL-E"), ("1191-15-7", "Diisobutylaluminum hydride", "DIBAL-H"),
                      ("70024-64-5", "Isoprenylaluminum", "ISOPRENYL"), ("96-10-6", "Diethylaluminum chloride", "DEAC"),
                      ("563-43-9", "Ethylaluminum dichloride", "EADC"), ("1779-25-5", "Diisobutylaluminum chloride", "DIBAC"),
                      ("1888-87-5", "Isobutylaluminum dichloride", "MONIBAC")]:
    desc = ("Aluminum alkyl reducing agent used in organic and drug synthesis." if ac == "DIBAL-H"
            else "Aluminum alkyl used in Ziegler-Natta catalyst systems for polyolefins and synthetic rubber.")
    R.append(rec(cas, name, desc, AL + "; Rubber" + ("; Pharmaceuticals" if ac == "DIBAL-H" else ""), ALKYL_BROCHURE, ac, [ac], "", ALKYL_NOTE))
R += [
 rec("62202-86-2", "n-Butylethylmagnesium", "Magnesium alkyl used to make polyolefin catalysts.", AL, ALKYL_BROCHURE, "MAGALA", ["BEM", "MAGALA"], "", ALKYL_NOTE),
 rec("97-94-9", "Triethylborane", "Boron alkyl used as a radical initiator and in catalyst and chemical synthesis.", AL + "; Chemical intermediates", ALKYL_BROCHURE, "TEB", ["TEB"], "", ALKYL_NOTE),
]
# Organic peroxides and initiators for PVC (PVC brochure)
PX = [("3437-84-1", "Diisobutyryl peroxide", "Trigonox 187"), ("26748-47-0", "Cumyl peroxyneodecanoate", "Trigonox 99"),
      ("51240-95-0", "1,1,3,3-Tetramethylbutyl peroxyneodecanoate", "Trigonox 423"), ("95718-78-8", "3-Hydroxy-1,1-dimethylbutyl peroxyneodecanoate", "Trigonox 193"),
      ("68299-16-1", "tert-Amyl peroxyneodecanoate", "Trigonox 123"), ("19910-65-7", "Di-sec-butyl peroxydicarbonate", "Trigonox SBP; Trigonox SBPS"),
      ("15520-11-3", "Di(4-tert-butylcyclohexyl) peroxydicarbonate", "Perkadox 16"), ("16111-62-9", "Di(2-ethylhexyl) peroxydicarbonate", "Trigonox EHP; Trigonox EHPS"),
      ("26748-41-4", "tert-Butyl peroxyneodecanoate", "Trigonox 23"), ("26322-14-5", "Dicetyl peroxydicarbonate", "Perkadox 24"),
      ("53220-22-7", "Dimyristyl peroxydicarbonate", "Perkadox 26"), ("22288-41-1", "1,1,3,3-Tetramethylbutyl peroxypivalate", "Trigonox 425"),
      ("29240-17-3", "tert-Amyl peroxypivalate", "Trigonox 125"), ("927-07-1", "tert-Butyl peroxypivalate", "Trigonox 25"),
      ("3851-87-4", "Di(3,5,5-trimethylhexanoyl) peroxide", "Trigonox 36"), ("105-74-8", "Dilauroyl peroxide", "Laurox")]
for cas, name, trade in PX:
    R.append(rec(cas, name, "Organic peroxide that starts the polymerization of vinyl chloride into PVC.", AL, PVC_BROCHURE,
                 trade, trade.split("; "), "", PEROX_NOTE))
R += [
 rec("78-67-1", "2,2'-Azobis(2-methylpropionitrile)", "Azo initiator for polymers such as PVC, polystyrene, acrylics and polymer polyols.",
     AL + "; Pharmaceuticals", P + "perkadox-aibn-22-azodiisobutyronitrile-cas-78-67-1", "Perkadox AIBN", ["AIBN", "Azobisisobutyronitrile", "2,2'-Azodi(isobutyronitrile)"], "Global"),
 rec("25213-24-5", "Poly(vinyl acetate), partially hydrolyzed", "Secondary suspending agent that controls PVC particle size in suspension polymerization.",
     AL, PVC_BROCHURE, "Active 45; Ethapol; DCloud", ["Partially hydrolyzed polyvinyl acetate"], ""),
 rec("79-11-8", "Chloroacetic acid", "Building block for carboxymethyl cellulose, herbicides, surfactants, thioglycolic acid and many other chemicals.",
     "Chemical intermediates; Agriculture; Food and feed", P + "mca-flakes-monochloroacetic-acid-cas-79-11-8/", "MCA", ["Monochloroacetic acid", "MCA"], "Global"),
 rec("3811-04-9", "Potassium chlorate", "Oxidizer used to make matches and fireworks.", "Other", P + "potassium-chlorate-potassium-chlorate-cas-3811-04-9", "", ["KClO3"], "Global"),
 rec("7631-86-9", "Silicon dioxide (colloidal silica)", "Colloidal silica; this grade strengthens oil well cement and speeds its setting.",
     "Oil and gas", P + "levasil-of30-colloidal-silica-cas-7631-86-9/", "Levasil", ["Colloidal silica", "Silica sol"], "Global"),
 rec("6381-92-6", "Disodium ethylenediaminetetraacetate dihydrate", "Chelating agent that ties up metal ions in detergents, cosmetics, pulp bleaching and textiles.",
     "Personal care; Cleaning and home care; Pulp and paper; Textiles", P + "dissolvine-na2", "Dissolvine NA2", ["Disodium EDTA", "EDTA disodium salt dihydrate"], ""),
]
# Batch 2 (Dec 31, daily run): crosslinking peroxides (North America crosslinking brochure),
# Butanox MEKP and Dissolvine GL (product pages)
XL_BROCHURE = "https://www.nouryon.com/globalassets/inriver/resources/brochure-crosslinking-nar-en_us.pdf"
XL = "Organic peroxide that crosslinks rubber and plastics such as EPDM, silicone and polyethylene."
for cas, name, trade, desc in [
        ("215877-64-8", "3,3,5,7,7-Pentamethyl-1,2,4-trioxepane", "Trigonox 311", XL),
        ("1068-27-5", "2,5-Dimethyl-2,5-di(tert-butylperoxy)hex-3-yne", "Trigonox 145", XL),
        ("110-05-4", "Di-tert-butyl peroxide", "Trigonox B", "Organic peroxide used to crosslink polymers and to start polymerization at high temperature."),
        ("78-63-7", "2,5-Dimethyl-2,5-di(tert-butylperoxy)hexane", "Trigonox 101", "Organic peroxide used to crosslink rubber and to modify polypropylene."),
        ("3457-61-2", "tert-Butyl cumyl peroxide", "Trigonox T", XL),
        ("25155-25-3", "Di(tert-butylperoxyisopropyl)benzene", "Perkadox 14", XL),
        ("80-43-3", "Dicumyl peroxide", "Perkadox BC", XL),
        ("995-33-5", "Butyl 4,4-di(tert-butylperoxy)valerate", "Trigonox 17", XL),
        ("34443-12-4", "tert-Butylperoxy 2-ethylhexyl carbonate", "Trigonox 117", XL),
        ("6731-36-8", "1,1-Di(tert-butylperoxy)-3,3,5-trimethylcyclohexane", "Trigonox 29", XL),
        ("895-85-2", "Di(4-methylbenzoyl) peroxide", "Perkadox PM", "Organic peroxide used to cure silicone rubber."),
        ("94-36-0", "Dibenzoyl peroxide", "Perkadox L", "Organic peroxide used to cure silicone rubber and to start polymerization."),
        ("133-14-2", "Di(2,4-dichlorobenzoyl) peroxide", "Perkadox PD", "Organic peroxide used to cure silicone rubber.")]:
    R.append(rec(cas, name, desc, "Rubber; Plastics and polymers", XL_BROCHURE, trade, [trade], "", PEROX_NOTE))
R += [
 rec("614-45-9", "tert-Butyl peroxybenzoate", "Organic peroxide used to crosslink silicone rubber, cure composites and make LDPE, polystyrene and acrylics.",
     "Rubber; Plastics and polymers", P + "trigonox-c-tert-butyl-peroxybenzoate-cas-614-45-9/", "Trigonox C", ["Trigonox C", "TBPB"], "Global", PEROX_NOTE),
 rec("1338-23-4", "Methyl ethyl ketone peroxide", "Organic peroxide that cures polyester and vinylester resins in composites, gelcoats and engineered stone.",
     "Plastics and polymers; Construction", P + "butanox-m-50a-methyl-ethyl-ketone-peroxide-cas-1338-23-4/", "Butanox", ["MEKP", "Butanox M-50A"], "China (Butanox M-50A grade)", PEROX_NOTE),
 rec("51981-21-6", "Tetrasodium N,N-bis(carboxymethyl)-L-glutamate", "Biodegradable chelating agent that ties up metal ions in cleaners, personal care products and oilfield treatments.",
     "Cleaning and home care; Personal care; Oil and gas", P + "dissolvine-gl-47-s--glutamic-acid-nn--diacetic-acid-tetrasodium-salt-cas-51981-21-6",
     "Dissolvine GL", ["GLDA", "Glutamic acid, N,N-diacetic acid, tetrasodium salt", "Dissolvine GL-47-S"], "Global"),
]
for r in R:
    r["region"] = r["city"] = ""
src = {"source": {"id": "company-nouryon", "name": "Nouryon website (product catalog)", "url": "https://www.nouryon.com/product-search/",
       "license": "company-facts", "licenseUrl": "https://github.com/dougtomich/cacho/blob/data-expansion/PROGRESS.md", "retrieved": "2026-12-31",
       "note": "Batches 1-2: metal alkyls, PVC initiators, crosslinking and curing peroxides, chelates and a few others. Nouryon lists about 1,500 products.",
       "companyPlants": ["Augusta, GA", "Axis, AL (Le Moyne)", "Chattanooga, TN", "Columbus, MS", "Fort Worth, TX", "Green Bay, WI",
                         "Houston, TX (Almeda Rd)", "La Porte, TX", "Lima, OH", "Morris, IL", "Moses Lake, WA", "Pasadena, TX", "Salisbury, NC"]},
       "records": R}
(ROOT / "data/sources/company-nouryon.json").write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "records")
