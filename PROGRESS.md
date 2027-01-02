# cacho55 data expansion: progress log

cacho55.com is a free chemical manufacturer lookup run by Tomich LLC. This file is the
hand-off between runs: each run reads it, does ONE bounded chunk, and updates it.

## Vision (from Doug, 2026-12-31)

A site with every chemical, searchable by **CAS**, by **country** and by **supplier**, with
**volume**, and with **trade flows**: trace where a chemical is shipped, for example China to
the US to Mexico, shown on a flow ("spiderweb") map of how chemicals move through the world.

**Top priority (Doug, 2026-12-31): chemical NAME search with `*` wildcards is the main way in,
ahead of CAS and HS.** In his words: "I trust chemical name more than I do HS and CAS." So:
- Every new source must feed its chemical names, synonyms and trade names into the search index
  (`index.json` row field 5, aliases), not only its CAS numbers. `merge_sources.py` doesn't do
  this yet; adding it (tracked so a re-run can remove what it added) comes before more sources.
- Wildcard search already exists in `lookup/app.js` (`*` any run, `?` one character, PR 3);
  keep it working for names, synonyms and new chemicals, and check it after each merge.

**Data model (Doug, 2026-12-31): the chemical NAME is the identity.** His words: the IUPAC or
standard nomenclature comes "first, and then CAS is like a... description. HS code's a
description. And then manufacturer is a description. Volume is a description. Country is a
description." He finds CAS somewhat open to interpretation and HS codes very much so. So:
- Pages and search lead with the name (IUPAC or the common name people use) and its synonyms.
- CAS stays (it's what goes on the SDS) but is a descriptor, like HS code, manufacturer,
  volume and country. Internally the shards are still keyed by CAS for now, because every
  source we can merge carries one; a record without a CAS can't be merged yet (see Next).
- Every source must feed every name it has into search.

**Catalog layout (Doug, 2026-12-31), for records from now on (no backfill):** one row per active
chemical; grades, solutions and brand names go in as trade names and synonyms, not extra rows.
Fields in `data/sources/*.json` records: `name` (chemical name, IUPAC or standard), `cas`, `hs`,
`co` (manufacturer), `plant` (the actual plant; "Plant not stated" when the source doesn't tie the
product to a plant, never a guess; the company's plants go in the source's `companyPlants`),
`plantNote`, `trade` (blank if none), `vol`, `cat` (one or more from the fixed `CATEGORIES` list in
`merge_sources.py`, separated by "; "; map each company's market labels onto it), `desc` (one line
in our own words), `soldIn` (regions the company says it's available in, never the plant), `url`.
`cc` is "ZZ" when the plant's country isn't stated. `python3 -I tools/export_xlsx.py OUT.xlsx`
exports every source record in this column order as an Excel Table.
Which companies next: `data/gulf-top-producers.md` (from `tools/rank_gulf_producers.py`) ranks TX
and LA producers in EPA CDR by number of chemicals and by reported volume.

Planning notes for that vision:
- Open trade data is by HS code, not CAS. One HS code (usually 6-digit) covers a group of
  chemicals, so flows need a CAS-to-HS mapping and must be labelled as HS-level trade
  ("trade in HS 2902.20, benzene"), never as one chemical's shipments.
- Producer data (who makes it, where) and trade data (what moves between countries) are
  separate layers. Producers go in the shards' `global` records (see below); flows will need
  their own files (planned: `lookup/data/flows/`).

## Rules every run follows

- Work only on branch `data-expansion`, one rolling PR. Never push or merge to `master`
  (master auto-deploys cacho55.com through `.github/workflows/pages.yml`). Don't touch secrets,
  GA or deploy config, or `refresh-epa-pesticides.yml`.
- Only public-domain or explicitly open-licensed data. Never bulk-copy ECHA/REACH or paid or
  terms-restricted trade sites (Volza, ImportGenius, Panjiva). Linking out is fine.
- If a source's licence is unclear: don't ingest it, add it to "Licences for Doug to review"
  below, and move on to the next source.
- `tools/merge_sources.py` enforces the licence list (`OPEN_LICENSES`) and refuses blocked hosts.

## How the data fits together

1. `tools/build_chem_lookup.py` builds the US base data from EPA CDR into
   `lookup/data/index.json` and `lookup/data/s/NN.json` (32 shards, by sha1(CAS) % 32).
   CDR data is implicitly country `US`, source EPA CDR 2024. It rewrites the shards from scratch.
2. Each new source gets an ingester `tools/ingest_<source>.py` that writes ONE normalised file,
   `data/sources/<source-id>.json` (format in the docstring of `tools/merge_sources.py`):
   source description with licence + licence URL, and records `{cas, name, co, site, city,
   region, cc (ISO 3166-1 alpha-2), act, vol, year}`.
3. `python3 -I tools/merge_sources.py` merges every `data/sources/*.json` into the shards by CAS:
   - shard entry gets `"global": [{co, site, city, region, cc, act, vol, year, src}]`;
     chemicals not in CDR are created with `"globalOnly": true` and empty `sites`
   - index row gets an 8th field: the sorted country codes on record; new chemicals are
     appended at the END of the index so company-index positions don't move
   - `index.json` meta gets `globalSources` (attribution, licence, counts)
   - it's idempotent: it strips what it added before and re-applies. Always run it AFTER
     `build_chem_lookup.py`, and before `build_company_index.py`.
   - `--check` validates the source files without writing.
4. `npm run build` (vite + copy `lookup/` + `tools/build_pages.mjs`) makes `dist/`.
5. `node tools/check_search.mjs` checks name, wildcard and CAS search in `dist/`.

US-only parts (supply facts, company index, US map, report) read only `sites`, so the
`global` records don't change them.

## Done

### Run 1 (2026-12-31)
- Added the country/source dimension: `tools/merge_sources.py` (schema above, licence guard,
  idempotent merge). Tested on a copy of the data with a throwaway fixture: a run with no
  source files leaves `lookup/data` byte-identical, two runs in a row give identical output,
  removing the sources restores the original, and an ECHA address is refused.
- No data ingested: this workspace's network blocks every candidate source host (see Blockers).
- Checked licences (see the two lists below).
- `npm run build` passes with the unchanged data.

### Run 2 (2026-12-31, 03:00 UTC): name and synonym search
Hosts still blocked (see Blockers), so this run did the no-download chunk: Next item 0.
- `tools/merge_sources.py`: source records can carry `synonyms`, and a source file can carry a
  top-level `names` list (`{cas, synonyms}`) for names with no producer record. They go into a
  new 9th index field (field 8 is now always present, `[]` when no country records) and never
  replace CDR's curated aliases, which set the display title. Re-runs strip and re-add them;
  tested on a copy: two runs give identical output, and a run with no sources restores
  `lookup/data` byte for byte. Name-only CAS numbers not in the lookup are counted and skipped.
- `lookup/app.js` search:
  - synonyms are searched like names (plain and `*`/`?`), and a full synonym opens the chemical
  - words in any order: "methyl benzene", "acid acetic", "glycol ethylene" now find EPA's
    inverted names ("Benzene, methyl-"); this blends with phrase hits, never replaces them
  - wildcard results ranked: whole name, then name starting with the pattern, then word start,
    then anywhere (before: by site count only)
  - a match found through a name that isn't on screen shows "also called <name>"
  - the no-match message suggests trying a few words
- `tools/build_pages.mjs`: chemical pages list source synonyms under "Also known as".
- New `tools/check_search.mjs`: 15 name/CAS/wildcard checks run against `dist/` (all pass; the
  previous app.js fails 3 of them). Run it after every `npm run build`.
- `npm run build` passes; no data files changed in this run.

### Run 3 (2026-12-31, 04:45 UTC): "did you mean" for misspelled names
Hosts still blocked (pubchem.ncbi.nlm.nih.gov, api.census.gov, www.cepii.fr all 403 from this
session), so this run did the no-download name-search step.
- `lookup/app.js`: when a name search finds nothing, each misspelled word is swapped for the
  closest word in any chemical name or synonym (1 letter off for words up to 5 letters, 2 up to
  9, 3 beyond; ties go to the more common word) and the search runs again; up to 5 hits show
  under "Did you mean ...?" above the usual "why it may be missing" text. CAS and wildcard
  searches are left alone.
- `tools/check_search.mjs`: 4 typo checks added (tolune, ethylene glycl, sodium hydroxde,
  glyserin); all 19 checks pass after `npm run build`.
- `tools/merge_sources.py`: prints a note when one name is given for 4 or more CAS numbers
  (group names like "ISO"), in `--check` and in a normal run. Tested on a copy; a run with no
  sources still restores `lookup/data` byte for byte.

### Run 4 (2026-12-31, 05:50 UTC): Freeport, Texas plants from company websites
Doug asked for plants in Freeport from the companies' own websites (he named Dow, DuPont,
Momentive, "Monument" and "Norion"). New source `data/sources/company-sites-freeport-tx.json`,
licence key `company-facts` (new in `merge_sources.py`): facts a company states about its own
plant, restated in our words, every record linked to the page (`url` required). No page text,
tables or images are copied. 4 plants, 14 chemicals:
- **Dow, Dow Texas Operations:** MDI (Dow release, Sep 19 2023); propylene oxide and propylene
  glycol (Dow release, Jan 22 2024). Polyols and prepolymers are named too but have no single CAS,
  so they're left out for now. Dow's own Freeport location page names no products.
- **BASF, Freeport site (602 Copper Road):** ammonia. Its page lists end uses (diapers, paint,
  carpets) rather than chemicals, so only ammonia is recorded.
- **Olin, Freeport:** chlorine, caustic soda, bleach (sodium hypochlorite), ethylene dichloride,
  hydrochloric acid, hydrogen, sulfuric acid, vinyl chloride monomer, salt.
- **Shintech, Freeport (5618 E Hwy 332):** PVC resin (three PVC plants).
Not confirmed, left out: **DuPont** (no Freeport plant found on its sites; older "DowDuPont"
news is about Dow's plants), **Momentive** (its Texas site on its own pages is Texas City),
**"Norion"** (maybe Nouryon, but Nouryon's Texas sites are Battleground, Deer Park and Houston,
not Freeport), **"Monument"** (no match found), **INEOS Stratton Ridge** near Freeport (salt-dome
storage, not production).
Pages: chemical pages and the lookup now show an "Other sources: who says they make it" table
with company, site, location, activity and a link to the source page. Search checks: 24, all
pass (5 new: caustic soda, bleach, PVC, propylene oxide, vinyl chloride monomer).

### Run 5 (2026-12-31, 14:30 UTC): Nouryon catalog, first batch, in the new layout
Doug said yes to starting with Nouryon (he sent nouryon.com; his "Norion" was Nouryon).
- `data/sources/company-nouryon.json`, built by `tools/ingest/nouryon_2026_12.py` (hand-collected
  facts from Nouryon product pages and two Nouryon brochures, each record linked): 38 chemicals.
  16 metal alkyls (TEAL, TMAL, TIBAL, EASC, DEZ, DIBAL-H, MAGALA BEM, TEB and others), 16 PVC
  initiators (Trigonox, Perkadox, Laurox organic peroxides), plus AIBN, the PVAc suspending agent,
  monochloroacetic acid, potassium chlorate, Levasil colloidal silica and Dissolvine disodium EDTA.
  5 of them weren't in CDR and are new chemicals in the lookup.
- Gaps: no plant on any Nouryon product page, so every row says "Plant not stated" with a note
  (Nouryon says Battleground, TX makes metal alkyls, but not which ones; its Pasadena, TX plant is
  listed under polymerization chemicals). HS code blank (no open CAS-to-HS mapping yet). Volume
  blank (Nouryon doesn't publish it). "Sold in" filled only where the product page was read
  (7 of 38). Nouryon lists about 1,500 products; this is a first batch.
- Merge layer: new record fields (hs, trade, cat, desc, soldIn, plant, plantNote), fixed category
  list, "Sells (catalog)" activity, "ZZ" for unstated plant country. Pages show trade name, use,
  description, sold-in and the plant note; chemicals not in CDR say so.
- `tools/export_xlsx.py` (Excel Table export) and `tools/rank_gulf_producers.py` with its output
  `data/gulf-top-producers.json` / `.md`. By chemicals made: Shell, Dow, BASF, LyondellBasell,
  Marathon, PDVSA (Citgo), Chevron Phillips, Phillips 66, ExxonMobil, Delek lead. By volume,
  refiners lead because most chemical makers withhold volumes.
- 29 search checks pass (5 new: triethylaluminum, TEAL, trigonox 23, monochloroacetic acid, laurox).

### Run 6 (2026-12-31, 14:45 UTC, daily run): Nouryon batch 2
- 16 more Nouryon chemicals in `company-nouryon.json` (54 in all): 13 crosslinking and curing
  peroxides from Nouryon's North America crosslinking brochure (Trigonox 311/145/B/101/T/17/117/29,
  Perkadox 14/BC/PM/L/PD), plus Trigonox C, Butanox MEKP and Dissolvine GL (GLDA) from product
  pages. One new chemical not in CDR. Same gaps: plant not stated, HS and volume blank.
- 32 search checks pass (new: dicumyl peroxide, MEKP, GLDA).

### Run 7 (2026-12-31, 15:10 UTC): Nouryon polymer batch, EPA CDR cross-reference
Doug's order (Dec 31): more Nouryon polymer chemistry, then Dow, then down the TX/LA list
(BASF, LyondellBasell, Shell, Marathon), at our discretion, in daily runs; report per company.
- 21 more Nouryon chemicals (75 in all) from its thermoplastics-initiator and polymer-modification
  brochures: Trigonox 21/41/42/121/122/127/131/141/421/22/D/F/BPIC initiators, Perkadox AMBN and
  ACCN azo initiators, Trigonox 301 and 501 (controlled-rheology PP, recycled polyolefins), and
  Trigonox A/K/TAHP/TMBH hydroperoxides. 11 of all Nouryon rows are chemicals not in CDR.
- `merge_sources.py` now cross-references every record with EPA CDR (`CDR_PARENTS` maps company
  names to CDR parent names): if CDR ties the same CAS to a named manufacturing site of the same
  company, the record gets `cdrSites`, and a "Plant not stated" record gets its plant from CDR
  (`plantSource`). Result: 10 of 89 rows confirmed (all the Freeport rows for Dow, BASF, Olin and
  Shintech except a few), 0 Nouryon rows filled. Nouryon doesn't appear under its own name in
  CDR 2024: the same chemicals show Albemarle, Lanxess, other named makers, or "Company withheld",
  so Nouryon's US reports are probably confidential. (The "AkzoNobel" CDR rows are AkzoNobel
  coatings, a separate company now, so they are not matched.)
- Pages say "Plant from EPA CDR..." or "Also reported to EPA CDR at this plant"; the Excel export
  now reads the merged data and adds "Plant source" and "EPA CDR sites" columns.
- 34 search checks pass (new: trigonox 301, cumene hydroperoxide).
- How the EPA pesticide data gets in although EPA is blocked here: the monthly GitHub Actions
  workflow downloads it on GitHub's own servers. The same route could fetch BACI, TRI and Census
  data, but a new workflow needs Doug's OK first.

### Run 8 (2026-12-31, 15:20 UTC): open-data fetch job in GitHub Actions
Doug said yes (Dec 31) to a job on GitHub's servers that fetches what the workspace can't reach.
- `.github/workflows/fetch-open-data.yml` runs on pushes to data-expansion that touch it,
  `tools/fetch/**` or `data/fetch-request.txt` (edit that file to re-run), or by hand. It runs
  `tools/fetch/tri.py` (EPA TRI basic data, newest year, whole US -> `data/tri/tri-<year>.json`)
  and `tools/fetch/baci.py` (CEPII BACI HS22, chapters 28, 29, 32-34, 38, 39, top 60 flows and
  top 30 exporters per HS6 code for the newest year -> `data/baci/`), writes `data/fetch-log.md`,
  and commits to data-expansion only (`git push origin HEAD:data-expansion`; it never touches
  master). Both fetchers were tested here on fake files; the real downloads only run there.
- `merge_sources.py` uses the newest TRI file in the cross-check: when CDR has no same-company
  site, a TRI facility of the same company that reported the CAS fills the plant (labelled as
  TRI, which tracks releases, not production) or confirms it (`triSites`).

- First run (15:06 UTC): both worked. TRI 2025 (newest year): 53,775 facility-chemical rows with
  a CAS number, in `data/tri/tri-2025.json` (6 MB). BACI: the fetcher picked a legacy link, so it
  got version 202401, whose newest year is 2022: 1.36 million chemical-chapter flows reduced to
  927 HS6 codes in `data/baci/flows-2022.json` (2 MB). Fixed the fetcher to prefer the newest
  non-legacy version; the second run (15:09 UTC) got HTTP 403 from cepii.fr on every try, so the
  2022 files stay. Don't re-run BACI in a loop: try once in a later run; if cepii.fr keeps refusing
  GitHub's servers, note it and use the 2022 data.
- TRI in the cross-check: plant filled for 3 Nouryon rows (cumene hydroperoxide at Pasadena, TX;
  monochloroacetic acid at Axis, AL; dibenzoyl peroxide at Salisbury, NC), confirmed 1 Olin row.
  TRI lists 10 Nouryon facilities (Pasadena, La Porte, Houston, Fort Worth TX; Axis AL; Columbus
  MS; Chattanooga TN; Morris IL; Salisbury NC; Green Bay WI).

### Run 9 (2026-12-31, 15:40 UTC): Dow, 57 chemicals from Dow's own pages
- `tools/ingest/dow_2026_12.py` -> `data/sources/company-dow.json`, 57 rows in the catalog layout:
  21 glycol ethers, 13 esters and acetates, 9 alcohols and acids from Dow's oxygenated solvents
  selection guide (PDF on dow.com), and 14 from Dow product pages: acrylic and methacrylic acid,
  MMA, butyl and 2-ethylhexyl acrylate, the ethanolamines (MEA, DEA, TEA, MIPA), the
  ethyleneamines (EDA, DETA, AEP, piperazine) and triethylene glycol. Trade names (DOWANOL,
  CELLOSOLVE, CARBITOL and so on) go in as synonyms, so "butyl cellosolve" or "dowanol pm" finds
  the chemical. MDI, PO and PG stay in the Freeport source and are not repeated.
- EPA cross-check: Dow's plant pages don't say which plant makes which chemical, so every row
  starts as "Plant not stated". CDR filled the plant on 40 of 57 (Dow and its Union Carbide
  subsidiary: St. Charles/Hahnville LA 14, Seadrift TX 13, Texas City TX 11, Deer Park TX 4,
  Freeport TX 3, Plaquemine LA 2; a row can list more than one plant). 17 stay "Plant not stated" (mostly propylene glycol ethers and the ester
  solvents, which CDR shows withheld or under another company).
- Search checks 34 -> 38 (butyl cellosolve, MEA, acrylic acid, dowanol pm). Excel export: 146 rows.

### Run 10 (2026-12-31, 16:00 UTC): BASF, 42 chemicals from BASF's own pages
- `tools/ingest/basf_2026_12.py` -> `data/sources/company-basf.json`, 42 rows: 24 acrylic and
  methacrylic monomers from BASF's monomer brochure (03/2026, single-CAS grades only; blends of
  several chain lengths left out), 13 intermediates from BASF's Intermediates factbook page (NPG,
  1,6-hexanediol, formic and propionic acid, 2-ethylhexanoic acid, BDO, NMP, THF, PolyTHF,
  glyoxal, 2-mercaptoethanol, triphenylphosphine, DMAPA), and 5 where a BASF page names the
  plant: MDI and aniline at Geismar LA (Nov 2026 release), dinitrotoluene at North Geismar LA
  (site fact sheet), ammonium sulfate and polyamide 6 at Freeport TX (site fact sheet).
- EPA cross-check: plant filled on 14 (CDR 12, TRI 2): Freeport TX 7, Geismar LA 5, plus BASF
  plants outside the Gulf (Monaca PA, Wyandotte MI, McIntosh AL). 4 of the 5 page-stated plants
  confirmed by EPA. 23 stay "Plant not stated", mostly specialty long-chain methacrylates that
  BASF likely makes outside the US.
- Left out for now: TDI, polyetheramines (Baxxodur) and amine catalysts (Lupragen) at Geismar,
  because the BASF pages read so far name the product line but not a CAS; superabsorbent polymers
  and dispersions at Freeport for the same reason. EPA CDR already lists TDI at BASF Geismar.
- Search checks 38 -> 42. Excel export: 188 rows.

### Run 11 (2026-12-31, 16:20 UTC): LyondellBasell, 21 chemicals at 7 Gulf plants
- `tools/ingest/lyondellbasell_2026_12.py` -> `data/sources/company-lyondellbasell.json`: 31 rows
  (21 chemicals), one per chemical per plant, each linked to that plant's own LyondellBasell fact
  sheet, which names the plant, so no row is "Plant not stated". Plants: Channelview (14 products),
  Bayport Choate in Pasadena (7), La Porte (5), Corpus Christi (2), Matagorda in Bay City (HDPE),
  Victoria (HDPE), Lake Charles (Catalloy polypropylene).
- EPA CDR confirms 26 of 31. The 5 it can't confirm are polyethylene, polypropylene and alkylate,
  which CDR doesn't cover (polymers are exempt).
- Left out: Bayport Underwood (ethylene oxide, glycols and ethylene glycol ethers, sold to INEOS
  in 2024; CDR 2024 still lists it as Equistar), synthesis gas, and La Porte's acetic acid and
  vinyl acetate (the fact sheet lists them under end uses; CDR lists both at LyondellBasell
  Acetyls, La Porte). Houston Refining (refinery, being closed) not added.
- Search checks 42 -> 45. Excel export: 219 rows.

### Run 12 (2026-12-31, 16:45 UTC): Shell, 25 chemicals at Geismar, Deer Park and Norco
- `tools/ingest/shell_2026_12.py` -> `data/sources/company-shell.json`: 28 rows (25 chemicals),
  each linked to Shell's own US plant page (shell.us, last updated Mar 2026), which names the
  plant. Geismar LA 17 (linear alpha olefins, ethylene glycol, ethylene oxide, ethoxylates,
  detergent alcohols), Deer Park TX 8 (ethylene, propylene, butylenes, isoprene, butadiene,
  piperylene, phenol, acetone), Norco LA 3 (ethylene, propylene, butadiene).
- Where Shell names a group (alpha olefins, ethoxylates, detergent alcohol), the CAS numbers are
  the ones Shell itself reported to EPA CDR 2024 at that plant; each such row says so in
  `plantNote`. EPA CDR confirms 27 of 28 (piperylene is in CDR only as a piperylene-rich cut).
- shell.us pages only render in a browser, so they were read with the cloud browser.
- Watch: press reports (Aug 2026) say Shell wants to sell its US chemical plants; no sale agreed
  as of Dec 31. If one closes, update the company on these rows.
- Refinery products (fuels, LPG, coke) left out. Search checks 45 -> 48. Excel export: 247 rows.

### Run 13 (2026-12-31, 17:00 UTC): Marathon, 9 chemicals (refiner, short list)
- `tools/ingest/marathon_2026_12.py` -> `data/sources/company-marathon.json`: 10 rows. Marathon's
  Industrial Products page names propylene, xylene, butane, benzene, toluene, cumene and asphalt
  but says availability varies by refinery, so EPA CDR fills those plants (Texas City TX on 5,
  plus El Paso TX and Marathon refineries in KY, IL, MI, OH). The same page names the refineries
  that make fuel-grade petroleum coke (Garyville LA, Galveston Bay in Texas City TX), and the
  Galveston Bay page names propane, so those rows carry the plant. Fuels are left out.
- Every row has a plant. Search checks 48 -> 50. Excel export: 257 rows.
- The five companies Doug named (Dow, BASF, LyondellBasell, Shell, Marathon) are done. Next is
  the TX/LA list in `data/gulf-top-producers.md`, in order: PDVSA (Citgo), Chevron Phillips,
  Phillips 66, ExxonMobil, Delek, Sasol, Ecolab, ... Refiners get short batches like Marathon.

### Run 14 (2026-12-31, 17:20 UTC): TX/LA list, Citgo and Phillips 66 skipped for now
- PDVSA (Citgo, rank 6): citgo.com wouldn't serve pages to the fetcher (robots.txt unreadable)
  and search found no Citgo page that lists chemicals by refinery. Phillips 66 (rank 8): no
  product-by-plant page found; its chemicals business is Chevron Phillips (done below). Both are
  refiners whose CDR rows are mostly fuels; come back with the cloud browser if worth it.

### Run 15 (2026-12-31, 17:30 UTC): Chevron Phillips, 28 chemicals at 5 Texas plants
- `tools/ingest/cpchem_2026_12.py` -> `data/sources/company-cpchem.json`: 34 rows from cpchem.com
  plant pages and the Cedar Bayou 2026 fact sheet: Cedar Bayou in Baytown 13 (ethylene,
  propylene, polyethylene, 1-hexene, normal alpha olefins, polyalphaolefins), Port Arthur 3
  (ethylene, propylene, cyclohexane), Sweeny 2, Old Ocean 2 (polyethylene, 1-hexene), Borger 14
  (organosulfur chemicals: mercaptans, sulfides, sulfolane; isooctane as a reference fuel).
  Group names mapped to the CAS numbers CPChem reported to EPA CDR at the same plant
  (`plantNote` says so). EPA CDR confirms 32 of 34 (the 2 are polyethylene, which CDR doesn't cover).

### Run 16 (2026-12-31, 17:45 UTC): ExxonMobil, 16 chemicals at 7 plants
- `tools/ingest/exxonmobil_2026_12.py` -> `data/sources/company-exxonmobil.json`: 25 rows from
  ExxonMobil plant fact sheets: Baytown Chemical 9 (propylene, paraxylene, benzene, orthoxylene,
  butene-1, isobutylene, polypropylene, butyl rubber, Vistamaxx), Baytown Olefins 3, Mont Belvieu
  Plastics (polyethylene), Baton Rouge Chemical (isopropyl alcohol), Baton Rouge Plastics (LDPE,
  Vistamaxx), Beaumont Chemical 8 (olefins, aromatics, PAO base stocks), Beaumont Polyethylene.
- EPA cross-check confirms 14 of 25 (CDR 12, TRI 2). Most of the rest are polymers or Baytown
  Chemical rows that CDR lists without a site. Left out: Baytown linear alpha olefins and
  metallocene PAO, Exact, EXXPRO, Escorez, adhesives, solvents (no clear CAS on the sheets).
- Search checks 50 -> 54. Excel export: 316 rows.

### Run 17 (2026-12-31, 18:00 UTC): Sasol, 22 chemicals, all confirmed by EPA
- `tools/ingest/sasol_2026_12.py` -> `data/sources/company-sasol.json`: 25 rows. Lake Charles
  complex (Westlake, LA) 15: Ziegler alcohols C6-C20, alumina and boehmite from the Ziegler unit,
  Guerbet alcohols C12-C20, ethylene oxide and ethylene glycol (units named in Sasol's 2020 LCCP
  releases). Houston TX 7 and Winnie TX 2: phenol, cresols and xylenols (Sasol's US page ties
  phenolics to both). Tucson AZ: alumina. Group names mapped to Sasol's own CDR CAS numbers
  at the same plant. EPA CDR confirms all 25.
- Left out: ethoxylates (no CAS at the site in CDR), LAB (US page doesn't tie it to a site), and
  the cracker and polyethylene units now in the Louisiana Integrated Polyethylene JV.
- Delek (rank 10) skipped for now: refiner, fuels only in CDR. Next: Ecolab (12), then INDORAMA,
  INEOS, Huntsman, TotalEnergies (chemical makers before the remaining refiners).
- Search checks 54 -> 56. Excel export: 341 rows.

### Run 18 (2026-12-31, 18:30 UTC): Indorama, INEOS, Huntsman, TotalEnergies
- Ecolab (rank 12) held: it overlaps Doug's employer's market (SLB/ChampionX); asked Doug
  whether to include it. Don't add Ecolab or Nalco rows until he answers.
- Indorama (`company-indorama.json`, 13 rows): Port Neches TX (ethylene, EO, MEG, DEG, MEA,
  DEA, TEA, MTBE, propylene, PG, PO), Chocolate Bayou in Alvin TX (linear alkylbenzene),
  Westlake LA (ethylene). EPA CDR confirms all 13 (CDR still lists Port Neches as Huntsman's site
  name under the Indorama parent). Dayton TX surfactant and alkoxylate lines left out (no CAS).
- INEOS (`company-ineos.json`, 27 rows): Green Lake in Port Lavaca TX (acrylonitrile,
  acetonitrile, acetone cyanohydrin, HCN), Chocolate Bayou TX (olefins, polypropylene, linear
  alpha olefins, PAO), Plaquemine LA (MEA, DEA, TEA), Bayport Underwood in Pasadena TX (EO,
  glycols, glycol ethers; bought from LyondellBasell in 2024, so CDR 2024 lists it as Equistar).
  INEOS Acetyls Texas City and INEOS Phenol Pasadena not read yet.
- Huntsman (`company-huntsman.json`, 2 rows): MDI and maleic anhydride at Geismar LA, from its
  2025 10-K on huntsman.com. Amines at Freeport and Port Neches named without products.
- TotalEnergies (`company-totalenergies.json`, 5 rows): ethylene at Port Arthur TX, polypropylene
  at La Porte TX, polyethylene at Bayport TX (Baystar JV with Borealis), styrene and polystyrene
  at Carville LA.
- `CDR_PARENTS` now also maps Chevron Phillips, Sasol, Indorama, INEOS, Huntsman, TotalEnergies.
- Search checks 56 -> 60. Excel export: 388 rows, 15 companies.

### Run 19 (2026-12-31, 19:00 UTC): OxyChem, Arkema, GCGV, INVISTA (ranks 21-30)
- OxyChem (`company-oxychem.json`, 11 rows), from its TX and LA fast-facts sheets (Aug 2025):
  VCM and PVC at Deer Park TX, ethylene and PVC at Ingleside (Gregory TX), chlorine and caustic
  soda at Battleground (La Porte TX), EDC at Convent LA, ACL tablets at Luling LA; KOH and sodium
  silicates listed state-wide, plants filled from CDR. Berkshire Hathaway bought OxyChem from
  Occidental on Jan 2, 2026; CDR files it under Occidental (`CDR_PARENTS` maps both).
- Arkema (`company-arkema.json`, 13 rows), from its US site fact sheets: Beaumont TX (methyl and
  ethyl mercaptan, DMS, MMP), Houston TX (linear and tertiary mercaptans, carbon disulfide),
  Clear Lake in Pasadena TX (acrylic acid, butyl and methyl acrylate), Bayport TX (2-EHA).
- Gulf Coast Growth Ventures (`company-gcgv.json`, 2 rows): MEG and polyethylene at Gregory TX
  (ExxonMobil-SABIC JV, from SABIC's location page).
- INVISTA (Koch, `company-invista.json`, 2 rows): adiponitrile at Victoria TX, HMD at Orange TX
  (INVISTA releases; Oct 2024 release reverses the planned Orange HMD shutdown).
- Held: Baker Hughes (rank 29), same reason as Ecolab (Doug's employer's market). Skipped:
  Placid, Chevron, WRB, Calumet refiners (fuels), Tri-Chem (no page found yet), Koch Methanol.
- All rows have a plant; EPA CDR confirms all but GCGV polyethylene. Search checks 60 -> 64.
  Excel export: 416 rows, 20 companies.

### Run 20 (2026-12-31, 19:30 UTC): Formosa, Westlake, OQ Chemicals (ranks 31-60)
- `data/gulf-top-producers.*` re-run with `--top 60`.
- Formosa Plastics (`company-formosa.json`, 12 rows), from fpcusa.com Our Operations: Point Comfort
  TX (VCM, PVC, ethylene, propylene, polyethylene, polypropylene, chlorine, caustic soda, EDC,
  ethylene glycol), Baton Rouge LA (PVC, VCM).
- Westlake (`company-westlake.json`, 3 rows): chlorine at Geismar LA and Calvert City KY,
  muriatic acid at Lake Charles LA (westlake.com chlor-alkali page). Its Dec 2025 release says the
  Lake Charles VCM plant, one chlor-alkali unit and the styrene plant stopped, so none are listed.
- OQ Chemicals (`company-oq.json`, 13 rows): Bay City TX aldehydes, alcohols, carboxylic acids and
  acetate esters (June 2024 release), mapped to OQ's own CDR CAS numbers there.
- Skipped for now: Olin and Shin-Etsu (Freeport rows already in), RPM and Solvchem (blenders),
  Goodyear (chemical business sold to Gemspring Capital in 2025, no product list), Covestro
  (US sites page names no products), ANGUS (no page of its own found), Calumet (refiner).
- Held: Halliburton (rank 59), same reason as Ecolab and Baker Hughes.
- Search checks 64 -> 68. Excel export: 444 rows, 23 companies.

### Run 21 (2026-12-31, 19:45 UTC): W. R. Grace; the list's tail thins out
- W. R. Grace (`company-grace.json`, 1 row): sodium silicate at Lake Charles LA (its location
  page; the catalysts it also lists have no single CAS).
- Checked and not added: Arkema Crosby (page calls it a peroxide storage depot), Pilot Chemical,
  Pergan, Galata (no page of their own that ties products to a plant). From rank ~40 down, the
  TX/LA list is mostly small specialty makers, blenders and service companies whose sites don't
  list products by plant, so each company now takes a lot of looking for one or two rows. Asked
  Doug whether to keep going down it or switch to a higher-yield step.

### Run 22 (2026-12-31, 19:10 UTC): Doug picked "More from current ones"; Dow and BASF batch 2
- Doug's pick (Dec 31): more product lines for the companies already in, biggest gaps first.
  Ecolab, Baker Hughes and Halliburton stay out.
- Dow batch 2 (+15, now 72 rows): VERSENE chelants (EDTA acid, Na4, Na2, K4, CaNa2), PRIMENE
  amines (81-R, JM-T, TOA, MD), ROCRYL HEA and HEMA, GMA, TIPA, DIPA, MDEA, each from its Dow
  product page. EPA CDR filled the plant on 14 of 15 (Freeport, Deer Park, Plaquemine, Bayport).
- BASF batch 2 (+31, now 73 rows): Geismar products from the March 2026 site fact sheet (EO, MEG,
  TDI, HCl, GBL, 2-pyrrolidone, NVP, PVP, acetylene, PolyTHF, methylamines, alkylethanolamines,
  specialty amines), Freeport products from BASF's Freeport Verbund sheet (caprolactam,
  cyclohexanone, hydroxylamine sulfate, butanols, 2-ethylhexanol, caprolactone), and oxo alcohols
  and aldehydes from BASF's alcohols page. Group names mapped to BASF's own CDR CAS at the plant.
- Search checks 68 -> 73. Excel export: 491 rows.

### Run 23 (2026-12-31, 19:40 UTC): INEOS batch 2, Nouryon fatty amines
- INEOS (+3, now 30 rows): acetic acid at Texas City TX (Dec 2023 release on buying the Eastman
  site), cumene at Pasadena TX and phenol at Mobile AL (INEOS Phenol sites page).
- Nouryon batch 4 (+6, now 81 rows): Armeen CD, Armeen T, Armeen OD, Duomeen T, Arquad 2HT-75,
  Ethomeen T/25 from Nouryon product pages. Plant left "not stated" (pages name none); plantNote
  says Nouryon calls Morris IL the world's largest fatty amines plant.
- Checked, nothing new: LyondellBasell product pages (no CAS or sites beyond what's in), Huntsman
  product pages (render only in a browser), ExxonMobil (no CAS for its remaining lines).
- Search checks 73 -> 75. Excel export: 500 rows.

### Run 24 (2026-12-31, 20:00 UTC): Chevron Phillips and Olin batch 2
- Chevron Phillips (+2, now 36 rows): methyl 3-mercaptopropionate and n-decyl mercaptan from its
  product pages (plant not stated, CDR has none); trade names Sulfole 120 (tert-dodecyl
  mercaptan) and Sulfolane-W added to the Borger rows so they're searchable.
- Olin (`company-olin.json`, 35 rows), from Olin Chlor Alkali's locations page: Plaquemine and
  St. Gabriel LA, McIntosh AL, Niagara Falls NY, Charleston TN, bleach plants in CA, GA, IL and
  NV, and Becancour, Quebec (first Canadian rows). Freeport stays in the Freeport source.
- Excel export: 537 rows.

### Run 25 (2026-12-31, 20:20 UTC): Nouryon plants from its Americas ISO certificate
- Nouryon batch 5 (+16, now 97 rows): Nouryon's Americas ISO 9001 multi-site certificate (May
  2026) states each plant's products. Added: sodium chlorate and hydrogen peroxide at Columbus MS,
  sodium chlorate at Moses Lake WA and Magog, Quebec, colloidal silica at Green Bay WI and Augusta
  GA, carbon disulfide, sulfuric acid, sulfur chlorides, sodium hydrosulfide and MCA at Axis AL,
  and sulfuric acid, carbon disulfide, sodium sulfide and sodium hydrosulfide at San Lorenzo,
  Argentina (first South American rows). Group scopes (surfactants, initiators, Mexico's
  peroxides) left out for lack of a CAS.
- Front end: country names for non-US rows (Canada, Mexico, Argentina, Brazil, Germany, China and
  others) in `CC_NAME` in `lookup/app.js` and `tools/build_pages.mjs`; non-US plant strings end
  with the country.
- Excel export: 553 rows.

### Run 26 (2026-12-31, 20:40 UTC): Shintech and Westlake
- Shintech (`company-shintech.json`, 5 rows) from its facility pages: PVC, VCM, chlorine and caustic
  soda at Plaquemine LA; PVC at Addis LA (1.3 billion lb/yr design, from its page). Freeport stays
  in the Freeport source.
- Westlake (`company-westlake-10k.json`, 23 rows) from its Feb 2026 Form 10-K capacity table, which
  names the principal sites per product: ethylene, chlor-alkali, VCM, PVC and polyethylene across
  Calvert City KY, Lake Charles, Geismar and Plaquemine LA, Natrium WV, Longview WA and TX, and
  Beauharnois, Quebec. Plants closed in Dec 2025 left out; company-wide capacities not copied.
  EPA CDR confirms 18 of the 23.
- Excel export: 581 rows.

### Run 27 (2026-12-31, 20:55 UTC): Arkema batch 2
- Arkema (`company-arkema-b2.json`, 5 rows) from Arkema USA plant pages: Kynar PVDF and
  hydrochloric acid at Calvert City KY, 2-ethylhexyl acrylate at Bayport TX, hydrogen peroxide at
  Memphis TN, benzoyl peroxide (Luperox) at Geneseo NY. Skipped: Forane refrigerants, acrylic
  impact modifiers, fertilizer coatings (no single CAS) and Crosby (a depot per its page).
- Search checks: 79 (added kynar, pvdf, sodium chlorate, caustic potash).
- Excel export: 586 rows.

### Run 28 (2026-12-31, 21:10 UTC): Sasol batch 2
- Sasol (now 28 rows): its June 2026 business overview names LAB, n-paraffin and hexene/octene
  comonomers at Lake Charles (Westlake LA). Added 3 LAB CAS, 7 n-paraffin CAS and 1-hexene and
  1-octene, using the CAS Sasol reported to EPA CDR 2024 there (plantNote says so).
- Removed Sasol's Houston and Winnie phenolics rows (9): the same document says Sasol exited
  phenolics and production at both sites stopped in Q4 2025. Search check "meta-cresol" swapped
  for "linear alkylbenzene" and "n-tridecane" (80 checks).
- Excel export: 589 rows.

### Run 29 (2026-12-31, 21:25 UTC): Shell and Formosa batch 2
- Shell (+1, 29 rows): polyethylene (HDPE and LLDPE) at Shell Polymers Monaca PA, from its page
  (needs a browser to render).
- Formosa (+2, 14 rows): hydrochloric acid and bleach at Point Comfort. Its chlor-alkali page lists
  them without a plant; its operations page names chlor-alkali only at Point Comfort (plantNote).
- Excel export: 592 rows.

### Run 30 (2026-12-31, 21:45 UTC): OxyChem batch 2
- OxyChem (`company-oxychem-b2.json`, 42 rows) from its manufacturing sites page, checked against
  its ISO 9001 multi-site certificate: chlor-alkali at Wichita, Convent, Geismar, Taft, New
  Johnsonville and Ingleside; sodium chlorite and six chlorinated solvents at Wichita (CAS from EPA
  CDR, plantNote); cyanuric acid at Luling; ACL 90 (TCCA) at Sauget; calcium chloride at Ludington;
  PVC at Pedricktown, Pasadena and Niagara Falls, Ontario; caustic potash at Deer Park and Taft;
  sodium silicate at five plants; potassium carbonate and bicarbonate at Armand Products, Muscle
  Shoals; and six products at Talcahuano, Chile. EPA CDR confirms 34 of the 42.
- Front end: Chile added to country names. Search checks: 83.
- Excel export: 634 rows.

### Run 31 (2026-12-31, 22:00 UTC): Huntsman and INVISTA batch 2
- Huntsman (+3, 5 rows): aniline, diphenylamine (made for LANXESS) and 2,4'-MDI at Geismar, from
  its polyurethanes management-system certificate scopes; 2,4'-MDI CAS from EPA CDR (plantNote).
  Port Neches propylene glycol skipped (2012 release; that business went to Indorama in 2020).
  Houston "terols" skipped (no single CAS).
- INVISTA (+2, 4 rows): adipic acid and HMD at Victoria, from its ISCC PLUS recertification release.
- Excel export: 639 rows.

### Run 32 (2026-12-31, 22:20 UTC): LyondellBasell batch 2
- LyondellBasell (+8, 39 rows): acetic acid and vinyl acetate at La Porte (its site page names the
  acetyls), ethylene, propylene and polyethylene at Morris IL (site page) and Clinton IA (fact sheet).
- Plant gaps checked: Nouryon (78 rows without a plant) files every EPA CDR site as confidential and
  its pages don't map products to plants; Dow's 18 and BASF's 27 unplaced rows are glycol ethers and
  specialty acrylates that EPA CDR doesn't tie to a Dow or BASF plant. No public source found yet.
- Excel export: 647 rows.

### Run 33 (2026-12-31, 22:40 UTC): Dow location pages, ExxonMobil Baton Rouge
- Dow batch 3 (+12, 84 rows) from Dow's own location pages: vinyl acetate, four aldehydes and three
  organic acids at Texas City (group names mapped to the CAS Dow/Union Carbide reported to EPA CDR
  there); polyethylene and ethylene glycol at Seadrift; ethyl acrylate and butyl methacrylate at
  Deer Park ("various acrylates", CDR CAS). St. Charles and Louisiana fact sheets name no products.
- ExxonMobil (+1, 26 rows): polypropylene at the Baton Rouge polyolefins plant (facilities page).
  Baytown chemical plant names mostly product groups and brands; EPA CDR sites are confidential.
- Excel export: 660 rows.

### Run 34 (2026-12-31, 22:55 UTC): BASF agricultural sites
- BASF batch 3 (+8, 81 rows) from its US site fact sheets: dicamba and dimethenamid at Beaumont TX;
  saflufenacil (Kixor), pendimethalin (Prowl H2O), imazamox (Raptor), imazapyr (Arsenal), imazapic
  (Cadre) and mefentrifluconazole (Revysol) at Hannibal MO. Hannibal names brands, so rows carry the
  brand's active ingredient with a plantNote; Liberty Ultra left out (active form not checked).
  Wyandotte names only product groups. Pesticide actives are outside EPA CDR, so no CDR check.
- Search checks: 85 (dicamba, revysol). Excel export: 668 rows.

### Run 35 (2026-12-31, 23:10 UTC): INEOS and Indorama batch 2
- INEOS (+6, 36 rows): polyethylene and polypropylene at Battleground (La Porte), polypropylene at
  Carson CA (O&P USA sites page), and acrylonitrile, acetonitrile and hydrogen cyanide at Lima OH
  (Lima site page).
- Indorama (+2, 15 rows): propylene glycol and diethylene glycol at Dayton TX. Its US ISO 14001
  certificate names glycols there; CAS from EPA CDR (plantNote). Pasadena's surfactant scope has no
  single CAS and is left out.
- Excel export: 676 rows.

### Run 36 (2026-12-31, 23:20 UTC): Chevron Phillips batch 3
- Chevron Phillips (+3, 39 rows): HDPE at the Pasadena Plastics Complex and the STCC Polyethylene
  plant in Orange TX, and benzene at Pascagoula MS, from its location pages. Americas Styrenics
  plants (a joint venture) and Performance Pipe (finished pipe) left out.
- Excel export: 679 rows.

### Run 37 (2026-12-31, 23:30 UTC): Grace batch 2; current companies mostly exhausted
- W. R. Grace (+1, 2 rows): silica at Curtis Bay (Baltimore) MD, from its location page (EPA CDR
  confirms). Catalysts and adsorbents left out (groups).
- Pass over all 26 current companies is done. Remaining gaps: Nouryon (78 rows, all EPA sites
  confidential), Dow glycol ethers (18) and BASF specialty acrylates (27) with no public plant.
- Excel export: 680 rows.

### Run 38 (2026-12-31, 23:45 UTC): Methanex; EPA cross-check limited to US rows
- Methanex (`company-methanex.json`, 9 rows), rank 58 on the list by site but the largest methanol
  maker, from its 2025 Annual Information Form: methanol at Geismar (4,000 kt/yr), Beaumont,
  Natgasoline (50%), Medicine Hat, Trinidad, New Zealand, Chile and Egypt (50%), and ammonia at
  Beaumont, each with the stated operating capacity in the volume column. `CDR_PARENTS` gets
  Methanex. Country names added for Trinidad and Tobago, New Zealand and Egypt.
- Fix: `tools/merge_sources.py` no longer cross-checks non-US rows against EPA CDR and TRI (they
  were picking up the same company's US plants as "confirmed"; 15 rows affected).
- Held from the list: Verdant (oilfield flow assurance via ParaFlow) and Lamberti (oilfield
  segment), same reason as Baker Hughes. Angus, Pergan, Pilot, Galata, Covestro skipped earlier.
- Excel export: 689 rows.

### Run 39 (2026-12-31, 23:55 UTC): TPC Group
- TPC Group (`company-tpc.json`, 6 rows). Correction (Run 41): the ENEOS entry on the Texas list
  (rank 48) is Nippon Chemical Texas in Pasadena, not TPC; TPC was added on its own. From TPC's product pages: di-isobutylene, polyisobutylene
  and MTBE at Houston; butadiene, butene-1 and isobutylene from its Houston C4 plant (EPA CDR lists
  TPC making them there, plantNote). `CDR_PARENTS` gets TPC Group.
- Excel export: 695 rows.

### Run 40 (2026-12-31, 20:00 UTC): master table and Explore page (Doug's steps 1 and 2)
- `tools/build_master.py` merges every source into one master table, one row per chemical, company
  and plant, duplicates merged, each row keeping its sources: EPA CDR 2024 sites (with the latest
  site volume band), company-page rows, EPA TRI 2025 facilities and EPA pesticide registrants.
  Company names are normalized through `CDR_PARENTS` (Berkshire and Koch decided by facility name).
  Result: 105,607 rows (54,905 core, 50,702 TRI-only), 9,540 chemicals, 20,534 plants; 457 of the
  734 company rows merged onto their EPA CDR plant.
- Roles: Makes, Makes and imports, Makes (company page), Sells (company catalog), Imports,
  Pesticide registrant, Reported (activity not stated or withheld), Handles or releases (TRI).
- End-use industries: `data/enduse.json` (written by `tools/enduse_seed.py`), our own tags for 227
  of the most widely made and most-used chemicals including TiO2 (solvents, monomers, minerals, surfactants, battery metals), plus each company row's category and a rule for
  petroleum streams. 18 industries (the 16 categories plus Energy and fuels, Automotive).
- Outputs: `lookup/data/master/core.json` (3.4 MB, 0.9 MB gzipped) and `tri.json` (1.3 MB, loaded
  only when the TRI box is ticked); Excel `cacho55-producers.xlsx` now has the full master table as
  the native Table "Master" (105,607 rows) plus an About sheet.
- New page `/explore/` (`lookup/explore/`): chemical search (name, CAS, synonyms, * wildcards),
  filters for company, end-use industry, country, state and role; counts of rows, named plants,
  companies and chemicals; a pivot by company, chemical, state, country, industry or role (click to
  filter); a row table with source links; CSV download; filters kept in the URL. Added to the nav.
- Run order after any data change: `merge_sources.py`, then `build_master.py --xlsx ...`, then build.
- HS codes: still blank except where a company page gives one (no open CAS-to-HS map yet).


### Run 41 (2026-12-31, 20:40 UTC): back to the Texas list (Doug: "Back to the list")
- Dixie Chemical (`company-dixie.json`, 8 rows): its one plant in the Bayport complex, Pasadena TX.
  Epoxy-curing anhydrides (NMA, THPA, HHPA, MTHPA, MHHPA, DDSA) and paper-sizing ASA/ODSA, CAS as
  the product pages list them. All 8 confirmed by EPA CDR at the Bayport plant.
- Nippon Chemical Texas (`company-ncti.json`, 5 rows; rank 48, owned by ENEOS): ENB and VNB named on
  its site; three specialty aromatic solvents (diisopropylbiphenyl, 1,1-diphenylethane as SAS-60E,
  benzyltoluene) by the CAS it reported to EPA CDR at Pasadena (plantNote).
- Topsoe (`company-topsoe.json`, 5 rows): Bayport TK hydroprocessing catalyst plant (15,000 t/yr
  design, July 2021 release); catalyst ingredients by CDR CAS (plantNote).
- Skipped: Angus (now Advancion) lists Sterlington, Davis and Ibbenbüren but ties no product to a
  plant; Arlanxeo Orange brochure URL is too long to fetch, retry next run. Held for Doug: Complex
  Chemical (Tallulah LA, oilfield amides and imidazolines) and MacDermid Pasadena, both close to
  SLB's production chemicals business.
- `CDR_PARENTS` gets Dixie Chemical, Nippon Chemical Texas, Topsoe. Master table 105,604 rows.

### Run 42 (2026-12-31, 21:15 UTC): Covestro Baytown, Wilbur-Ellis; end of the Texas list
- Covestro (`company-covestro.json`, 12 rows): the 2024 Baytown fact sheet says the site makes raw
  materials for polyurethanes, polycarbonates, coatings and adhesives; MDI, TDI, HDI, IPDI, H12MDI,
  bisphenol A and their on-site intermediates by the CAS Covestro reported to EPA CDR at Baytown
  (plantNote). All 12 confirmed by CDR. Read via the remote browser (PDF link too long to fetch).
- Wilbur-Ellis (`company-wilburellis.json`, 7 rows): Nachurs Alpine Solutions liquid fertilizer plant
  at St. Gabriel LA (2014 news report); ammonium and potassium phosphates, potassium salts and zinc
  and manganese EDTA chelates by CDR CAS (plantNote). All 7 confirmed.
- The list ends at rank 60. Not added: Hempel (paints are mixtures, no single products); Lone Star
  Specialty Products, Minerals Technologies and Arlanxeo Orange (no company page ties products to
  the plant; arlanxeo.com is not reachable from this session); Verdant, Lamberti, Halliburton, Veolia
  held as SLB competitors; Complex Chemical and MacDermid held for Doug's call; Pergan, Pilot,
  Galata, Angus as before.
- Search checks 89/89 (NMA, ENB, HDI, IPDI added). `CDR_PARENTS` gets Covestro, Wilbur-Ellis.

### Run 43 (2026-12-31, 20:35 UTC): more end-use tags (Doug: "More end-use tags")
- `tools/enduse_seed.py`: 256 more chemicals tagged (483 in all), picked by most rows in the master
  table: disinfectant quats, cement clinker phases, crop protection actives, antioxidants,
  plasticizers, biocides, fertilizer salts, pigments, surfactants. Waste and slag streams left
  untagged. Our own words from general industry knowledge; the seed now refuses duplicate CAS.
- With company-page categories, 1,095 chemicals carry industries and 52% of the main table's rows
  (28,643 of 54,905) can be filtered by industry on the Explore page.

### Run 44 (2026-12-31, 20:45 UTC): cacho55 branding; held makers added (Doug's call)
- Doug's words: take Tomich LLC off the site "and just have it be" cacho55, and put in MacDermid,
  Complex Chemical, Halliburton, Baker Hughes and Ecolab "and have it be like a true database".
- Branding: footers, fine print, structured data (publisher/creator), llms text, the Excel About sheet
  and the alias and end-use notes now say cacho55. No "Tomich" left in the built site (`dist/`).
  The report page's contact link is still doug@tomich.co; the report email draft keeps Doug's name.
- Company-page rows, each plant tied by the company's or a news source plus EPA CDR CAS (plantNote),
  all 28 confirmed by CDR: Ecolab Nalco Water Garyville LA (10, water treatment monomers, coagulants,
  scale inhibitors); Halliburton Multi-Chem Bayport TX (7, imidazolines, quats, surfactants);
  MacDermid Offshore Solutions Pasadena TX (5, control-fluid additives); Complex Chemical Tallulah LA
  (6, lube oil additives). Baker Hughes: no page ties products to a plant; its EPA rows (Baker
  Petrolite Bayport, Kilgore, Rayne, Bakersfield) are in the master table.
- `CDR_PARENTS` gets Ecolab, Halliburton (incl. Multi-Chem), Baker Hughes (incl. Baker Petrolite),
  MacDermid, Complex Chemical, which merges their name variants in the master table. Verdant,
  Lamberti, Veolia, SLB/ChampionX and Clariant unchanged (not named by Doug).

### Run 45 (2026-12-31, 20:45 UTC): end-use tags batch 3 (Doug: "Keep tagging")
- `tools/enduse_seed.py`: 266 more chemicals tagged (749 in all), next by row count: crop protection
  actives and salts, UV-cure monomers, rubber accelerators, plasticizers, lubricant additives,
  fragrance materials, pigments, refrigerants, water treatment salts. Waste, slag, dross, coke and
  refinery by-product streams left untagged.
- 1,384 chemicals now carry industries; 61% of the main table's rows (33,223 of 54,905) filter by
  industry on the Explore page (was 52%).

### Run 46 (2027-01-01, 14:15 UTC): end-use tags batch 4 (Doug: "More industry tags")
- `tools/enduse_seed.py`: 298 more chemicals tagged (1,047 in all): crop protection actives,
  pheromones and biologicals, lubricant and grease additives, plasticizers, UV-cure monomers,
  epoxy hardeners, pigments, fragrance materials, surfactants, battery and electronics materials.
- 1,682 chemicals now carry industries; 66% of the main table's rows (36,409 of 54,905) filter by
  industry (was 61%).

### Run 47 (2027-01-01, 14:30 UTC): force majeure watch (Doug: "Force majeure watch")
- `tools/fetch/fm_watch.py` + `.github/workflows/fm-watch.yml`: for the 32 companies in
  `data/fm/sources.json` (each one's own website), finds the news or press page from the home page
  (or uses the one given), reads the linked headlines and flags force majeure (and lifted), outage
  or shutdown, plant closure, restart and plant incident. Keeps only company, kind, date first/last
  seen, plants named (city match against that company's plants in the master table) and the link;
  no page text copied. Results in `lookup/data/fm/notices.json` (merged run to run, one per link);
  which sources worked in `data/fm/last-run.md`.
- Runs when its files change on data-expansion, by hand, and every Monday 12:00 UTC once the
  workflow is on master (GitHub only runs schedules from the default branch). Commits to
  data-expansion only.
- New page `/watch/` (nav: Watch) lists the notices with kind and company filters.

### Run 48 (2027-01-01, 14:55 UTC): big makers worldwide, batch 1 (Doug: "Big makers worldwide")
- `tools/ingest/world_2027_01.py` -> `company-world-*.json`, each from the company's own pages:
  Covestro Germany (9: Leverkusen HDI; Dormagen TDI 300,000 t/yr, TDA, nitric acid; Krefeld-Uerdingen
  MDA, polycarbonate, chlorine, caustic; Brunsbüttel MDI); Dow (8: Stade chlorine, caustic,
  hydrogen, propylene oxide, propylene glycol, crude MDI; Delfzijl NL MDI distillation; Estarreja PT
  crude MDI); INEOS Köln (3: ethylene, polyethylene, acrylonitrile site 320,000 t/yr nitriles); BASF
  Ludwigshafen (5: ethylene, propylene, acrylic acid, acetylene 90,000 t/yr, butanediol).
- Country names added for PT, IT, ES, AT, TW, MY, TH, AE, QA, AU, ZA, ID, VN, PL, CH, FI, NO.
- BASF's Verbund sites page names no products for Antwerp, Kuantan, Nanjing or Zhanjiang, so those
  wait for site pages that do.

### Run 49 (2027-01-01, 15:10 UTC): big makers worldwide, batch 2
- Evonik Marl DE (4: isotridecanol, acrylic acid, butyl acrylate, superabsorbent; the Marl park's
  PVC is not Evonik's, left out); Wanhua Chemical (4: Ningbo MDI 160,000 + 300,000 t/yr, Yantai MDI
  600,000 t/yr, Yantai ethylene 1 Mt/yr project and polycarbonate, from its profile page); LG Chem
  (16: Daesan, Yeosu, Naju in Korea; Tianjin, Ningbo, Huizhou in China; ethylene, SSBR, PVC, ABS,
  SAP, PE, acrylic acid, 2-ethylhexanol, butanol, VCM, EDC; only company-wide capacities, so no
  volume per plant); SABIC (1: Jubail United MEG plant 3, 700,000 t/yr, 2021 release).
- `CDR_PARENTS` gets Evonik, Wanhua Chemical, LG Chem. Wanhua's locations page and SABIC's
  corporate overview could not be read.

### Run 50 (2027-01-01, 15:20 UTC): big makers worldwide, batch 3
- Reliance Industries (7, from ril.com aromatics and fibre intermediates pages): Jamnagar MEG
  1.0 Mt/yr; paraxylene at Jamnagar and Patalganga (4.6 Mt/yr combined); benzene at Jamnagar,
  Hazira, Vadodara (1.4 Mt/yr combined); ortho-xylene at Jamnagar 525 kt/yr.
- Formosa Chemicals & Fibre's locations page names Taiwan branches but no products; skipped.
- Totals for the worldwide pass so far: 9 companies, 57 rows in Germany, Netherlands, Portugal,
  China, South Korea, Saudi Arabia and India.

### Run 51 (2027-01-01, 15:15 UTC): big makers worldwide, batch 4 (after PR #10 merged)
- PR #10 merged at 14:52 UTC and published; `data-expansion` fast-forwarded to master, new PR opened.
- Borealis (9, locations page): Schwechat PP and PE; Porvoo ethylene, phenol, PP, PE (Borstar);
  Burghausen PP about 560,000 t/yr; Monza PP compounds; Stenungsund PE.
- Braskem (20, around-the-world page, non-US units only; US plants already come from EPA): Maceió
  DCE; Marechal Deodoro PVC; Camaçari PP, PE, EVA, UTEC UHMWPE, PVC, chlorine, caustic; Duque de
  Caxias and Triunfo PP and PE (Triunfo includes sugarcane PE); Cubatão PE; Paulínia and Mauá PP;
  Wesseling PP 225,000 t/yr and Schkopau PP 320,000 t/yr in Germany; Braskem Idesa Nanchital MX
  ethylene and PE.
- Solvay (4): soda ash and sodium bicarbonate at Rosignano IT and Dombasle FR.
- Lotte Chemical (3): Yeosu advanced materials ABS, polystyrene, polycarbonate. Daesan left out: it
  was spun off in 2026 to merge into a joint company with HD Hyundai (hydrocarbonprocessing.com).
- Skipped: Mitsubishi Chemical's plant page lists sites with no products; Sinopec's pages would not
  load. Both stay on the list for a later try (annual reports).
- `CDR_PARENTS` gets Borealis, Braskem, Solvay, Lotte Chemical. Master table 105,685 rows.

### Run 52 (2027-01-01, 15:35 UTC): big makers worldwide, batch 5
- Sumitomo Chemical (14, virtual plant tour page): Ehime Niihama methionine, acrylonitrile,
  sulfuric and nitric acid, MMA, aniline; Kikumoto high-purity alumina, PES; Chiba Anesaki PE,
  acetaldehyde; Sodegaura resorcinol, propylene oxide; Oita fenitrothion (Sumithion), flumioxazin.
- Wacker Nünchritz (3): silicones, fumed silica, polysilicon. Burghausen's page names no products.
- Arkema France (2): Saint-Auban 1,1,1-trichloroethane; Pierre-Bénite PVDF (Kynar). The France
  production-centers page names 16 sites but no products; only these two site pages did.
- LANXESS Krefeld-Uerdingen (1): iron oxide pigment (Jun 2026 release; its 300,000 t/yr is
  group-wide, so no plant volume).
- Mitsui Chemicals (2): phenol at Takaishi JP and Shanghai CN; Ichihara phenol left out (closing
  by fiscal 2026, per its Apr 2024 release).
- `CDR_PARENTS` gets Wacker Chemie, Lanxess, Sumitomo Chemical, Mitsui Chemicals. Master 105,700 rows.

### Run 53 (2027-01-01, 15:40 UTC): big makers worldwide, batch 6
- Toray (20, production capacity page as of end of March 2026): ABS Chiba 72,000 and Malaysia
  425,000 t/yr (TOYOLAC); nylon resin Nagoya 52,000 (AMILAN); PBT Ehime 23,000 and Malaysia 63,000
  (TORAYCON); PPS Tokai 19,000 and Korea 13,800 (TORELINA); PET resin Indonesia 80,000; carbon
  fiber Ehime, France, Korea and Zoltek Hungary/Mexico (TORAYCA); PET film Mishima, Gifu, France,
  Korea, Malaysia (LUMIRROR); PP film Tsuchiura and France (TORAYFAN). Textiles left out. Plants the
  page names only by company code show no city.
- Nouryon Europe (23, ISO 9001 certificate appendix, 2022): sodium chlorate Oulu, Ambès, Alby,
  Sundsvall; hydrogen peroxide Rjukan, Bohus, Alby; colloidal silica Leverkusen, Wurzen, Bohus;
  CS2 and NaSH Köln; caustic soda and potash Bohus; potassium chlorate Alby; EO, MEA, EDA, MEG
  Stenungsund; CMC Arnhem and Äänekoski; MCA Delfzijl; DME Rotterdam.
- Sinopec (2, 2025 annual report): ethylene at Maoming and Qilu, named as project sites; only
  company-wide output (15.28 Mt in 2025) is given.
- Skipped: Mitsubishi Chemical (no product-per-plant page; the only capacity found is a 2016 joint
  cracker release); Air Liquide Normand'Hy (200 MW electrolyzer, still under construction).
- `CDR_PARENTS` gets Toray, Sinopec. Master 105,744 rows.

### Run 54 (2027-01-01, 15:50 UTC): big makers worldwide, batch 7
- Shin-Etsu Chemical (11, plants page): silicones at Naoetsu, Takefu, Isobe, Matsuida; synthetic
  quartz at Naoetsu and Kashima; semiconductor silicon at Takefu and Isobe; caustic soda Naoetsu;
  PBN Isobe; PVC Kashima (Kamisu).
- Asahi Kasei Mizushima (3, May 2026 release): styrene 370,000 t/yr, LDPE and HDPE 120,000 t/yr
  each, acrylonitrile; each row notes the plan to stop or shrink by fiscal 2030.
- Yara (4): ammonia at Sluiskil (Sep 2026 release); ammonia, nitric acid, calcium nitrate at
  Porsgrunn (Oct 2014 release). Yara's 2020 capacity table could not be read column by column.
- Celanese (1): polyacetal at Frankfurt Höchst (Oct 2018 release, +20 kt debottleneck).
- Skipped: Tosoh (its site and PDFs refused the fetch); Hanwha Solutions (company deck names no
  plants or products).
- `CDR_PARENTS` gets Asahi Kasei, Shin-Etsu Chemical, Celanese, Yara. Master 105,762 rows.

### Run 55 (2027-01-01, 16:00 UTC): homepage rewrite for supplier buyers (Doug: "Do the rewrite")
- Homepage headline is now "Find and vet chemical suppliers" (title, meta, Open Graph and JSON-LD
  match); the lede says US EPA sites plus plants worldwide from makers' own pages, without claiming
  worldwide coverage it doesn't have (about 20,500 US plants versus about 100 elsewhere).
- Three tool cards under the hero: Explore, Force majeure watch, Lookup.
- Sign-up reframed as "Watch your raw materials": free supply report, then a note on force
  majeure, outage, closure or producer changes for the listed raw materials (beta, starting with
  the Watch page's makers). Same Tally form.
- New key figure: plants in other countries from makers' pages (104 in 25 countries at build).
- FAQ gains the force majeure watch; data sources and methodology mention makers' pages and point
  plant news to Watch. Header brand on every page now reads cacho55; page title suffixes on other
  pages still say Made in America Chemicals (left for search continuity).

### Run 56 (2027-01-01, 16:10 UTC): lighter homepage (Doug: homepage "kind of clunky")
- FAQ, data sources, methodology and the US charts moved to a new page, /about/ ("FAQ and
  sources" in the nav and footer, replacing the old /#method link); FAQ JSON-LD moved with them;
  /about/ added to the sitemap. The lookup's "How we count" link points there.
- The embedded Tally form (it sizes itself to the form, about 620 px) is replaced by one button,
  "Get my free report", that opens the same form as a popup, plus a new-tab link.
- Homepage is now hero, three tool cards, lookup, key figures, a one-line link to FAQ and sources,
  and the short sign-up: about 9 KB of HTML, down from about 25 KB.
- Old links to /#method now forward to /about/#method (there was never a /methodology/ page).

### Run 57 (2027-01-01, 16:20 UTC): dated Watch page (Doug: a listed notice was from 2024)
- `fm_watch.py` now reads each notice page once for the date the company posted it (meta
  published time, JSON-LD datePublished, a time tag, or a written date under the headline) and
  stores it as `posted`, or null when the page states none. Notices sort by posted date.
- Watch page: a beta note at the top (began January 2027, weekly, public notices only, can miss
  some); each row shows the posted date or "Date not stated"; two tables, "Recent (last 90 days)"
  and "Earlier notices", the second marked as history.

### Run 58 (2027-01-01, 16:20 UTC): Map page on the shared shell (Doug: it looked different)
- Map and 404 pages now get the shared cacho55 header, nav and footer at build time like the
  other pages; no page in dist still shows the old "Made in America Chemicals" header.
- Map text cut to one line; the figures are four stat boxes per dataset (sites, states,
  chemicals or overseas plants, top state), switched with the dataset toggle. The sentence listing
  the top five states is gone, since the map colors and the table show it.
### Run 59 (2027-01-01, 22:30 UTC): Watch page beyond Methanex (Doug: "It's all Methonex")
- Weekly check now reads 48 company news pages (was 29): added Evonik, Wanhua, LG Chem, SABIC, Reliance, Braskem, Borealis, Solvay, Lotte, Sumitomo, Wacker, Lanxess, Mitsui, Toray, Shin-Etsu, Asahi Kasei, Yara, Celanese, Trinseo. BASF now reads the global news page.
- Fixed the 6 missed pages: Shell (shell.com newsroom), Indorama (other releases), Marathon (IR news releases) and Westlake (westlake.com/news) now read. TotalEnergies and MacDermid (tried Element Solutions) still refuse the job (403); SABIC timed out; Solvay 403; Lotte has no news page the job can find.
- One-time look back: data/fm/seed.json lists 30 notices from 20 companies' own press releases, posted 2024 to 2026, each with kind, place named and link. fm_watch.py merges it, reads each page's posted date, falls back to a full date in the address, and drops anything posted before 2024. Dates the job could not read, or read wrong, were read by hand (10). 20 candidates left out: posted before 2024 (17) or no readable date (3).
- Watch page: beta note now says earlier notices come from the look back. Recent (last 90 days) holds 1 notice (Sasol, Sasolburg VCM and PVC closure, Nov 20 2026); Earlier holds 37.
- Most notices are closures (27 of 30); force majeures are often sent to customers privately and never posted.
- Build 12,679 pages; check_search 89/89.

### Run 60 (2027-01-01, 23:50 UTC): grades and products (Doug: "keep building out the grades and the products")
- On data-expansion / PR #12 (Doug's one-branch, one-PR rule), in tools/ingest/grades_2027_01.py, sources company-grades-<co>.json.
- Batch 1 (69 rows): Mitsui Chemicals 27 (Works page, 7 plants), Arkema 12 (France production-center pages: Rilsan, Rilsamid, Pebax, Orgasol, Graphistrength, bio ethyl acrylate), Wacker 10 (sites overview: VINNAPAS VAE at Köln, Calvert City, Nanjing, Ulsan; polysilicon Charleston), Evonik 7 (crosslinkers network: VESTASOL IP, VESTAMIN IPD; Antwerp butene-1 and MTBE), Asahi Kasei 7 (Mizushima and Nobeoka only; Ceolus), Celanese 3 (technical acetic acid at Clear Lake, Nanjing, Singapore), Solvay 3 (Torrelavega soda ash 420 kt from Q3 2026; BICAR Food grades).
- Batch 2 (37 rows): Eastman Chemical 36 solvent grades (Eastman MIBK, MAK, EEP, EB, DB, Texanol and more; plant not stated, EPA cross-reference fills some; added Eastman to CDR_PARENTS), Huntsman JEFFAMINE D-230/D-400/D-2000/D-4000.
- Left out on purpose: silane rows (page names silanes as a group only), guessed trade names, Ichihara phenol (closing), Asahi Kasei sites the report lists unclearly, Nouryon location pages (products only in page keywords, not stated).
- Could not read: SABIC, Lotte, Yara plant pages; Huntsman 10-K properties table (SEC blocked here; PDF cut short).
- Known gaps unchanged: Nouryon 78 rows, Dow glycol ethers 18, BASF acrylates 27 have no public plant.
- Batch 3 (13 rows): INEOS Oxide Köln, Antwerp, Lavera (EO, PO, glycols, ENB, ethanolamines); Reliance Jamnagar polyethylene; Wanhua Yantai PO.
- Batch 4, catalog grades (Doug: "Add catalog grades"; 41 rows, plant not stated): BASF 15 metalworking-fluid amines, LyondellBasell 22 solvent grades (Glycol Ether PM, DPM, PNB, Tebol 99 TBA, TBAc and more), ExxonMobil 4 oxygenated solvents. EPA CDR filled 16 more plants. ExxonMobil hydrocarbon fluids (Isopar, Exxsol, Varsol, Aromatic) left out: mixtures with no CAS on the page.
- Batch 5, catalog grades (23 rows): Chevron Phillips 14 AlphaPlus alpha olefins (1-butene to C30+ HA), Sasol 9 NACOL linear alcohols (C6 to C22). NAFOL blends and mixture-only olefins left out. EPA CDR filled 19 more plants; most of these grades land on rows already in the table, so they add trade names and synonyms more than new rows.
- Master 105,903 rows; build 12,691 pages; check_search 89/89.

### Run 61 (2027-01-02, 02:30 UTC): catalog grades round 2 (Doug sent "Add catalog grades" again after PR #12 merged)
- New rolling PR off data-expansion. Nouryon: 66 grade records from three brochures (crosslinking peroxides 14, initiators for thermoplastics 36, metal alkyls 16), every CAS already in the table from the Dec 31 Nouryon pass, so they add grade names only.
- Braskem: 77 North American polypropylene grade names (30 homopolymer, 47 impact and random copolymer) on two rows; the brochure lists 5 US units without tying grades to them.
- OxyChem: 13 grade records from its other-essentials page (calcium chloride brands at Ludington, food-grade caustic soda at Taft, Wichita and New Johnsonville, muriatic acid and Textone sodium chlorite at Wichita, food-grade caustic potash at Taft, ACL chlorinated isocyanurates, sodium silicate grades).
- Shell: 5 ShellSol solvent grades (A100, A150, T/TD, D60, D90) from its datasheets, plus NEODOL alcohol and ethoxylate grade names on the 7 Geismar rows already in the table.
- Dow: every solvent in its oxygenated solvents guide was already in the table except DOWANOL EPh6-M, now added.
- Olin: D.E.R. epoxy resins, 18 liquid and solid bisphenol A grades plus D.E.R. 332 (Olin names the chemistry but prints no CAS, so the CAS is the one for that chemical; modified and novolac grades left out).
- Borealis: 60 grade names (Bormed healthcare PP and PE, Queo plastomers, EVA) on 5 rows, CAS by polymer type.
- Evonik: VESTANAT IPDI and H12MDI and VESTAMIN PACM (CAS for the chemical named; isomer mixtures left out).
- Could not read: Covestro brochures, Westlake epoxy pages, SABIC product pages, the Olin stewardship manual has no CAS.
- build_master.py now keeps every grade name when several sources describe the same chemical, company and plant (it used to keep only the first), so grade lists like "Trigonox 101; 101-50D-PD; 101-45B-GR" show on one row. 77 rows now carry more than one grade name. Master table: 105,920 rows (was 105,903).
- Next: Covestro, Westlake epoxy and SABIC need their pages opened another way (Doug's Chrome or a file he downloads); Huntsman, Celanese and Solvay product pages are JavaScript-only.

### Run 62 (2027-01-02, 03:10 UTC): catalog grades round 3 (Doug: "Can you try again? I want to expand the grade.")
- Retries: Covestro (corrosion protection brochure opened: HDI trimer and HDI biuret Desmodur grades), SABIC (Americas 2026 polyolefin catalogue: ~125 PE, PP, EVA, EPDM and BR grades), Lotte (datasheet list pages 35 to 41: PE, PP, EVA, PC grades plus glycol ethers, glycols and MMA). Westlake epoxy pages still won't open; LG Chem product pages name no grades.
- New makers: LANXESS (19 plasticizers, flame retardants and additives by trade name), Kraton (SBS, SIS and SEBS grade lists), Ashland (26: Klucel, Benecel, Natrosol, Aqualon, Plasdone, Cavamax cyclodextrins, pyrrolidone solvents), Mitsubishi Chemical (22 methacrylic esters and MAA).
- Could not read: Westlake epoxy, Wanhua product pages, Sumitomo (no product list found), LG Chem pages name no grades, Clariant has one page per product (left for a later pass).
- Master table: 105,993 rows (was 105,920); 103 rows now carry several grade names.
- Where the maker names the chemical but prints no CAS, the CAS is the one for that chemical and each source note says so; isomer mixtures and blends are left out.

## Blockers

**Network (now worked around by `fetch-open-data.yml` for TRI and BACI):** the cloud workspace's network settings refuse these hosts (HTTP 403 from the
proxy, 2026-12-31), so no source can be downloaded until Doug allows them:
- `pubchem.ncbi.nlm.nih.gov` (PubChem)
- `comtradeapi.un.org` (UN Comtrade)
- `data.epa.gov`, `www.epa.gov` (EPA TRI / Envirofacts / ChemView)
- likely also `www.cepii.fr` (BACI) and `api.census.gov` (US Census trade); not tested, since
  the proxy asks not to probe hosts

Update 2026-12-31 03:00 UTC (run 2, a fresh session): all five still refused with HTTP 403
("this session's network settings don't allow this host"): pubchem.ncbi.nlm.nih.gov,
data.epa.gov, www.epa.gov, www.cepii.fr, api.census.gov. The allow list may need saving again
in the environment's Network access settings, or may need a custom network setting rather
than the default.

If a host is still blocked, the run should note it here and move to the next task, not try
workarounds.

Update 2026-12-31 02:49 UTC: Doug says he allowed these sites. Run 1's session still got 403
(network settings seem to apply only to new sessions), so the next run, in a fresh session,
should start on Next item 1 (BACI) and record here whether the hosts now work.

## Licences for Doug to review (not ingested)

| Source | Terms page | What's unclear |
|---|---|---|
| PubChem (supplier / manufacturer / vendor sections) | https://catalog.data.gov/dataset/pubchem (lists ODbL 1.0) and NCBI's policy page | PubChem's own data is open (data.gov lists ODbL, which is share-alike), but vendor and manufacturer listings come from depositors who can set their own terms, so each section's licence would need checking. NCBI-computed identity data (names, formula, CID) looks fine. |
| Nordic SPIN | https://kemi.se/en/databases (links to spin2000.net) | No licence or terms of reuse found on the page. |
| UN Comtrade | https://comtrade.un.org/licenseagreement.html | Not unclear: Section 5 bars redistributing, publishing and automated downloading without the UN's prior written permission (comtrade@un.org). Ingest only with written permission; otherwise use BACI below. |

## Next (in order)

000. **Current companies filled (runs 22-37); TX/LA list next (Doug, Dec 31; his five companies done in runs 9-13)**: work down
    `data/gulf-top-producers.md`; ranks 6-38 done, skipped or held (runs 14-20); next ranks 39-60
    (Topsoe, Verdant, Lamberti, W R Grace, Pergan, ENEOS, Pilot, Galata, OQ done, Covestro...)., from each company's own pages, in the catalog layout. Add each company to `CDR_PARENTS` if
    its CDR name differs. Report to Doug when each company is done, not every run. Nouryon's
    remaining lines (surfactants, amines, cellulose ethers, more chelates) can wait.
00. **More Freeport plants from company sites** (no download needed): Dow's other Freeport
    products (ethylene, chlor-alkali derivatives, glycols, amines) from Dow's own product or
    news pages; BASF's chemicals at Freeport if a BASF page names them; other Brazoria County
    plants (Chemours? Kuraray? Phillips 66 Sweeny is not Freeport). Then a Texas Gulf Coast pass.
    Allow name-only records (no CAS) so polyols, prepolymers and resin grades can be listed.
0. ~~Names into search~~ done in run 2; ~~shared-name note and "did you mean"~~ done in run 3.
   Next no-download step, if hosts are still blocked: show `global` records and synonyms on
   chemical pages (item 5), tested with a throwaway fixture, never committed data.
1. **BACI (CEPII) world trade flows**, the best open path to the flow map: bilateral
   exporter-importer flows at HS 6-digit, values (USD thousands) and quantities (tonnes),
   ~200 countries, 1995-2024. Licence: Etalab Open Licence 2.0, "any use is authorized, provided
   the source is mentioned" (https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html,
   read 2026-12-31). BACI is built from UN Comtrade data, but CEPII publishes it under Etalab.
   Needs `www.cepii.fr` allowed. Ingest only the chemical chapters (HS 28, 29, 38, plus 32-34,
   39 as useful) into `lookup/data/flows/` (new file layout, keyed by HS6), and attribute it.
2. **CAS-to-HS mapping** (open source needed; check licence first) so a chemical page can link
   to its HS-level flows.
3. **US EPA TRI** producer records (public domain; TRI facilities that report "produce" or
   "import" activity for a chemical) via `ingest_epa_tri.py` -> `data/sources/epa-tri-<year>.json`,
   once `data.epa.gov` is allowed.
4. **US Census international trade API** (US imports/exports by HS10 and partner country,
   US government, public domain) for the US leg of flows, once `api.census.gov` is allowed.
5. Front end: show `global` records on chemical pages (country column, source note), a country
   filter in search, and later the flow map (`/flows/`).

## Noticed, not yet checked

- `dist/chemical/` has page folders named with encoded slashes (`1%2F2%2F3637`, from
  ids like "1/2/3637"), present on master too. Check whether those pages resolve on
  GitHub Pages before relying on them.

## Overnight log (Dec 30 to 31)

- 2026-12-31 02:47 UTC, run 1: country/source merge layer; no data (hosts blocked).
- 2026-12-31 02:57 UTC, scheduled run: skipped (run 1's commit was under 30 minutes old).
- 2026-12-31 03:00 UTC, run 2 (on demand): hosts still blocked; built synonym search,
  any-order word search and wildcard ranking, plus `tools/check_search.mjs`.
- 2026-12-31 04:45 UTC, run 3 (scheduled): hosts still blocked; added "did you mean" for
  misspelled names and a shared-name note in `merge_sources.py`; 19 search checks pass.
- 2026-12-31 05:50 UTC, run 4 (on demand): Freeport company-website plants, 4 plants and
  14 chemicals, with an "Other sources" table on pages; 24 search checks pass. Doug says once a
  day is enough for these runs unless he asks for more.
- 2026-12-31 14:30 UTC, run 5 (on demand): Nouryon first batch, 38 chemicals in the new layout,
  Excel export, Gulf producer ranking; 29 search checks pass.
- 2026-12-31 14:45 UTC, run 6 (daily): Nouryon batch 2, 16 more chemicals (54 Nouryon in all);
  32 search checks pass.
- 2026-12-31 15:10 UTC, run 7 (on demand): Nouryon polymer batch (75 Nouryon in all), EPA CDR
  cross-reference (10 of 89 rows confirmed); 34 search checks pass. Next: Dow.
- 2026-12-31 15:20 UTC, run 8 (on demand): GitHub Actions open-data fetch job (TRI, BACI); TRI in
  the cross-check.
