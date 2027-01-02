#!/usr/bin/env node
// Static, crawlable pages for search engines and AI assistants, built from lookup/data at
// build time (npm run build), so the monthly data refresh regenerates them on its own.
//
//   /chemical/<CAS or EPA no.>/   one page per chemical (CDR, plus pesticide-only chemicals)
//   /company/<slug>/              one page per company (CDR parent companies and EPA registrants)
//   /chemicals/<letter>/, /companies/<letter>/   A to Z index pages
//   /sitemap.xml, /robots.txt, /llms.txt
//
// Same rules as the rest of the site: plain facts from EPA's data, a red flag for a sole US
// source, no risk ratings. Usage: node tools/build_pages.mjs dist
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { shellHeader, shellFooter, shellFonts, reshell } from './site_shell.mjs';

const OUT = path.resolve(process.argv[2] || 'dist');
const DATA = path.resolve('lookup/data');
const SITE = 'https://cacho55.com';
const read = f => JSON.parse(fs.readFileSync(path.join(DATA, f), 'utf8'));
const exists = f => fs.existsSync(path.join(DATA, f));

const idx = read('index.json');
const META = idx.meta;
const cos = read('companies.json');
const pest = exists('pesticides.json') ? read('pesticides.json') : null;
const pnames = exists('pestnames.json') ? read('pestnames.json').names : {};
const shards = {};
const shardOfExact = k => Number(BigInt('0x' + crypto.createHash('sha1').update(k, 'utf8').digest('hex')) % 32n);
const chemData = id => {
  const n = shardOfExact(id);
  if (!shards[n]) shards[n] = read(`s/${String(n).padStart(2, '0')}.json`);
  return shards[n][id];
};

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const slug = s => String(s).toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 80) || 'company';
const fmtDate = iso => new Date(iso + 'T12:00:00Z').toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric', timeZone: 'UTC' });
const pct = x => Math.round(x * 100) + '%';
const pctTxt = v => (v >= 10 ? v.toFixed(0) : v >= 1 ? v.toFixed(1) : v.toPrecision(2)) + '%';
const FLAG = '<svg class="cl-flag" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M3 1.5v13" stroke="#444" stroke-width="1.4" stroke-linecap="round"/><path d="M3.7 2h9.1l-2.3 3.2 2.3 3.2H3.7z" fill="#d62828"/></svg>';
const TREND = { up: 'Up', flat: 'No clear change', down: 'Down' };
const isMfg = a => !a || /manufact|^both$/i.test(a);
const KEEP = new Set(['LLC', 'AG', 'SA', 'BV', 'NV', 'USA', 'US', 'ICL-IP', 'OSP', 'SPA', 'LP', 'LTD', 'II', 'III', 'BASF', '3M', 'PPG', 'CBI']);
const coName = n => String(n).split(/\s+/).map((w, i) => {
  const core = w.replace(/[,.]+$/, ''), tail = w.slice(core.length), U = core.toUpperCase();
  if (KEEP.has(U)) return U + tail;
  if (U === 'GMBH') return 'GmbH' + tail;
  if (i > 0 && (U === 'OF' || U === 'AND')) return core.toLowerCase() + tail;
  return core === U || core === core.toLowerCase() ? core.charAt(0).toUpperCase() + core.slice(1).toLowerCase() + tail : w;
}).join(' ');

const SOURCE = `Source: <b>US EPA Chemical Data Reporting, ${esc(META.cycle)} cycle</b> (published ${esc(fmtDate(META.published))})${pest ? ` and <b>EPA pesticide product registrations</b>${pest.epaDate ? ` (downloaded ${esc(fmtDate(pest.epaDate))})` : ''}` : ''}`;

let written = 0;
const urls = [];
function writePage(rel, html, priority) {
  const file = path.join(OUT, rel, 'index.html');
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, html);
  written++;
  urls.push([`${SITE}/${rel}/`, priority]);
}

function page({ title, desc, canonical, h1, eyebrow, body, jsonld, crumbs = [], current = '', sub = '', payhip = false }) {
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(title)}</title>
  <meta name="description" content="${esc(desc)}">
  <link rel="canonical" href="${esc(canonical)}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="${esc(title)}">
  <meta property="og:description" content="${esc(desc)}">
  <meta property="og:url" content="${esc(canonical)}">
  ${shellFonts}
  <link rel="stylesheet" href="/lookup.css">
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-FSLYPCP9PD"></script>
  <script>window.dataLayer = window.dataLayer || []; function gtag(){dataLayer.push(arguments);} gtag('js', new Date()); gtag('config', 'G-FSLYPCP9PD');</script>
  ${jsonld ? `<script type="application/ld+json">${JSON.stringify(jsonld).replace(/</g, '\\u003c')}</script>` : ''}
</head>
<body class="cl-page">
  ${shellHeader({ current, source: SOURCE })}
  <main>
    <div class="cl">
      <section class="cl-hero">
        ${crumbs.length ? `<p class="cl-crumbs">${[['/', 'Home']].concat(crumbs).map(([u, t]) => u ? `<a href="${u}">${esc(t)}</a>` : esc(t)).join(' › ')}</p>` : ''}
        <p class="eyebrow">${eyebrow}</p>
        <h1>${h1}</h1>
        ${sub ? `<p class="cl-id">${sub}</p>` : ''}
      </section>
      ${body}
      <section class="cl-cta">
        <h2>Free monthly supply brief</h2>
        <p>US chemical supply signals once a month &mdash; force majeure, plant outages, and producers added or dropped. <a href="https://dougtomich.beehiiv.com/?utm_source=cacho55" target="_blank" rel="noopener noreferrer">Subscribe free</a> or <a href="/report/">read this month's report</a>.</p>
        <p class="cl-small">Coatings or adhesives maker? <a href="/reports/">Segment supply risk reports</a>, $129 each, instant PDF.</p>
      </section>
    </div>
  </main>
  ${shellFooter()}
  ${payhip ? '<script src="https://payhip.com/payhip.js" async></script>' : ''}
</body>
</html>
`;
}

// ---------- companies first, so chemical pages can link to them ----------
const coPages = new Map();       // slug -> { name, cdr: [site indexes], epa: registrant index }
const slugTaken = new Map();     // normalized name -> slug
function coSlug(name) {
  const key = name.toUpperCase().replace(/[^A-Z0-9]+/g, ' ').trim();
  if (slugTaken.has(key)) return slugTaken.get(key);
  let s = slug(name), n = 2;
  while ([...slugTaken.values()].includes(s)) s = slug(name) + '-' + n++;
  slugTaken.set(key, s);
  coPages.set(s, { name, cdr: [], epa: null });
  return s;
}
const siteRecs = {};
for (const [si, ci, ai] of cos.cdr.recs) (siteRecs[si] = siteRecs[si] || []).push([ci, cos.cdr.acts[ai]]);
const cdrCoSlug = {};
cos.cdr.sites.forEach(([co], i) => { const s = coSlug(co); coPages.get(s).cdr.push(i); cdrCoSlug[co] = s; });
const epaSlug = [];
(pest ? pest.registrants : []).forEach(([name], i) => { const s = coSlug(name); coPages.get(s).epa = i; epaSlug[i] = s; });
const epaCos = cos.epa ? cos.epa.companies : [];

// ---------- chemical pages ----------
// syn: extra names and synonyms that tools/merge_sources.py adds from open sources (index field 9).
const chems = idx.chems.map(([id, name, sites, mfg, shard, aliases, sole, countries, syn]) => ({ id, name, mfg, aliases: aliases || [], syn: syn || [], sole: sole === 1, oneConfirmed: sole === 2 }));
const display = c => c.aliases[0] || c.name;
// Group names such as ISO point at several chemicals; keep them off any one chemical's page as a synonym.
const aliasUse = {};
for (const c of chems) for (const a of c.aliases) aliasUse[a] = (aliasUse[a] || 0) + 1;
for (const c of chems) c.aliases = c.aliases.filter((a, i) => i === 0 || aliasUse[a] === 1);
const chemUrl = id => `/chemical/${encodeURIComponent(id)}/`;
const inIdx = new Set(chems.map(c => c.id));

function pestSection(cas) {
  const rows = pest && pest.cas[cas];
  if (!rows || !rows.length) return '';
  const by = new Map();
  for (const [pi, p] of rows) {
    const [reg, name, ri] = pest.products[pi];
    if (!by.has(ri)) by.set(ri, { ri, prods: [], top: 0 });
    const g = by.get(ri); g.prods.push([reg, name, p]); g.top = Math.max(g.top, p);
  }
  const gs = [...by.values()].sort((a, b) => b.top - a.top || b.prods.length - a.prods.length);
  const tech = gs.filter(g => g.top >= 90).length;
  return `<section class="cl-rsec"><h2>EPA-registered pesticide products</h2>
<p><b>${rows.length}</b> active product${rows.length === 1 ? '' : 's'} from <b>${gs.length}</b> registrant${gs.length === 1 ? '' : 's'} contain this ingredient${tech ? `; <b>${tech}</b> hold${tech === 1 ? 's' : ''} a technical grade (90% or more)` : ''}. Registrants are listed by their strongest registration. A registrant isn't always the maker, and EPA doesn't say which plant makes each product.</p>
<div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Registrant</th><th scope="col">Strongest registration</th><th scope="col">Products</th><th scope="col">Registered pesticide plants</th></tr></thead><tbody>
${gs.map(g => { const r = pest.registrants[g.ri]; const pl = (pest.plants && pest.plants[g.ri]) || [];
    return `<tr><td><a href="/company/${epaSlug[g.ri]}/">${esc(coName(r[0]))}</a>${r[1] ? `<br><span class="cl-muted">Office: ${esc([r[1], r[2]].filter(Boolean).join(', '))}</span>` : ''}</td><td>${pctTxt(g.top)}${g.top >= 90 ? ' <span class="cl-tag">Technical grade</span>' : ''}</td><td>${g.prods.length}</td><td>${pl.length || '<span class="cl-muted">None on file</span>'}</td></tr>`; }).join('\n')}
</tbody></table></div></section>`;
}

function factsList(f, d, biocide) {
  const yrs = f.trendYears || [], rows = [];
  if (biocide) rows.push(`${f.mfg ? `<b>${f.producers}</b> US producer${f.producers === 1 ? '' : 's'} reported it to CDR for non-pesticide uses.` : 'No US plant reported it to CDR for non-pesticide uses.'} Production for biocide use is registered with EPA's pesticide office instead, so it gets no sole-source flag here.`);
  else if (d.globalOnly) rows.push('This chemical isn\'t in EPA\'s CDR data. The other sources below say who makes or sells it.');
  else if (!f.mfg) rows.push('No US manufacturing site is on record in CDR. That can mean imports only, a site EPA keeps confidential, or a pesticide use.');
  else {
    rows.push(`<b>${f.producers}</b> US producer${f.producers === 1 ? '' : 's'} on record, at ${f.mfg} manufacturing site${f.mfg === 1 ? '' : 's'}.`);
    if (f.topState && f.sig > 1) rows.push(`Most in one state: <b>${esc(f.topState)}</b>, ${pct(f.topShare)} of the larger sites${f.gulfShare >= 0.5 ? `; ${pct(f.gulfShare)} are on the Gulf Coast (TX, LA, MS, AL)` : ''}.`);
  }
  if (yrs.length === 2) rows.push(`US volume ${esc(yrs[0])} to ${esc(yrs[1])}: <b>${TREND[f.trend] || 'Not comparable'}</b>${d.nat[yrs[0]] && d.nat[yrs[1]] ? ` (${esc(d.nat[yrs[0]])} to ${esc(d.nat[yrs[1]])})` : ''}.`);
  if (f.mfg) rows.push(`Kept confidential: ${f.withheld} of ${f.mfg} manufacturing sites withheld their volume or identity.`);
  return '<ul class="cl-why">' + rows.map(r => `<li>${r}</li>`).join('') + '</ul>';
}

// Producer records from other sources (tools/merge_sources.py), each linked to its page.
const CC_NAME = { US: 'United States', CA: 'Canada', MX: 'Mexico', AR: 'Argentina', CL: 'Chile', TT: 'Trinidad and Tobago', NZ: 'New Zealand', EG: 'Egypt', BR: 'Brazil', DE: 'Germany', NL: 'Netherlands', BE: 'Belgium', FR: 'France', GB: 'United Kingdom', SE: 'Sweden', CN: 'China', JP: 'Japan', KR: 'South Korea', IN: 'India', SA: 'Saudi Arabia', SG: 'Singapore', PT: 'Portugal', IT: 'Italy', ES: 'Spain', AT: 'Austria', TW: 'Taiwan', MY: 'Malaysia', TH: 'Thailand', AE: 'United Arab Emirates', QA: 'Qatar', AU: 'Australia', ZA: 'South Africa', ID: 'Indonesia', VN: 'Vietnam', PL: 'Poland', CH: 'Switzerland', FI: 'Finland', NO: 'Norway', ZZ: '' };
function globalSection(d) {
  const g = d.global || [];
  if (!g.length) return '';
  const srcName = id => ((META.globalSources || []).find(x => x.id === id) || {}).name || id;
  const xref = r => r.plantSource ? `<br><span class="cl-muted">Plant from ${esc(r.plantSource)}</span>` : r.cdrSites ? '<br><span class="cl-muted">Also reported to EPA CDR at this plant</span>' : r.triSites ? '<br><span class="cl-muted">Same company reports this chemical here to EPA TRI</span>' : '';
  const where = r => r.plant ? `${esc(r.plant)}${xref(r)}${r.plantNote && !r.plantSource ? `<br><span class="cl-muted">${esc(r.plantNote)}</span>` : ''}`
    : esc([r.city, r.region, CC_NAME[r.cc] ?? r.cc].filter(Boolean).join(', ')) + xref(r);
  const sub = t => t ? `<br><span class="cl-muted">${esc(t)}</span>` : '';
  return `<section class="cl-rsec"><h2>Other sources: who says they make or sell it</h2><p>What each company's own website or another open source says, in our words. These aren't EPA reports, and they give no volume.</p><div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Company and site</th><th scope="col">Plant or location</th><th scope="col">Trade name</th><th scope="col">Use</th><th scope="col">Source</th></tr></thead><tbody>
${g.map(r => `<tr><td>${esc(r.co)}${r.site && r.site.toLowerCase() !== r.co.toLowerCase() ? sub(r.site) : ''}${r.act && r.act !== 'Manufacture' ? sub(r.act) : ''}</td><td>${where(r)}</td><td>${esc(r.trade || '')}</td><td>${esc(r.cat || '')}${sub(r.desc)}${r.soldIn ? sub('Sold in: ' + r.soldIn) : ''}</td><td>${r.url ? `<a href="${esc(r.url)}" rel="nofollow noopener">${esc(srcName(r.src))}</a>` : esc(srcName(r.src))}${r.year ? ` <span class="cl-muted">(${esc(r.year)})</span>` : ''}</td></tr>`).join('\n')}
</tbody></table></div></section>`;
}

function latest(obj) { const ys = Object.keys(obj || {}).sort(); return ys.length ? [ys.at(-1), obj[ys.at(-1)]] : [null, null]; }

for (const c of chems) {
  const d = chemData(c.id);
  if (!d) continue;
  const f = d.facts || {};
  const accession = /accession/i.test(d.idType || '');
  const shown = display(c);
  const idLabel = accession ? `EPA accession no. ${c.id}` : `CAS ${c.id}`;
  const mfgSites = d.sites.filter(s => isMfg(s.act));
  const other = d.sites.length - mfgSites.length;
  const [ny, nv] = latest(d.nat);
  const yr = META.latestYear;
  const siteRow = s => {
    const [py, pv] = s.pv && s.pv[yr] ? [yr, s.pv[yr]] : latest(s.pv);
    const co = s.co.startsWith('Company withheld') ? esc(s.co) : `<a href="/company/${cdrCoSlug[s.co]}/">${esc(coName(s.co))}</a>`;
    return `<tr><td>${co}${s.site && s.site.toLowerCase() !== s.co.toLowerCase() ? `<br><span class="cl-muted">${esc(s.site)}</span>` : ''}</td><td>${esc([s.city, s.st].filter(Boolean).join(', '))}</td><td>${esc(s.act || '')}</td><td>${pv ? esc(pv) + (py !== yr ? ` (${esc(py)})` : '') : '<span class="cl-muted">Not reported</span>'}</td></tr>`;
  };
  const otherNames = c.aliases.slice(1).concat(pnames[c.id] || [], c.syn).filter((n, i, a) => n && a.indexOf(n) === i && n !== shown && n !== d.name).slice(0, 12);
  const descr = d.biocide
    ? `${shown} (${idLabel}): US sites reported to EPA's Chemical Data Reporting, and EPA-registered biocide products and registrants. Free from cacho55.`
    : f.mfg
      ? `${shown} (${idLabel}): ${f.producers} US producer${f.producers === 1 ? '' : 's'} at ${f.mfg} manufacturing site${f.mfg === 1 ? '' : 's'} reported to EPA${f.sole ? ', a sole US source' : c.oneConfirmed ? ', one confirmed and others undisclosed' : ''}. Plant city, state and reported volume band, free.`
      : `${shown} (${idLabel}): no US manufacturing site on record with EPA's Chemical Data Reporting. Importers and EPA's national volume, free.`;
  const body = `
      <section class="cl-rsec">
        ${shown !== d.name ? `<p class="cl-muted">EPA inventory name: ${esc(d.name)}</p>` : ''}
        ${otherNames.length ? `<p class="cl-muted">Also known as: ${otherNames.map(esc).join(', ')}</p>` : ''}
        ${f.sole ? `<p class="cl-sole">${FLAG} <b>Sole US source</b>: only one company reported making it in the US, and no other site kept its activity confidential.</p>` : c.oneConfirmed ? `<p class="cl-undis"><b>One confirmed maker, others undisclosed</b>: one company reported making it in the US, but ${f.actWithheld} other site${f.actWithheld === 1 ? '' : 's'} withheld whether ${f.actWithheld === 1 ? 'it makes' : 'they make'} it, so a second US maker may exist.</p>` : ''}
        ${d.biocide ? '<p class="cl-note">This is a biocide active ingredient. Plants that make it for biocide use register with EPA\'s pesticide office instead of reporting to CDR, so the CDR sites below are only part of the picture.</p>' : ''}
        <h2>US supply at a glance</h2>
        ${factsList(f, d, d.biocide)}
        <dl class="cl-facts">
          <div><dt>US manufacturing sites on record</dt><dd>${c.mfg}</dd></div>
          <div><dt>US production + imports, ${esc(ny || yr)}</dt><dd>${nv ? esc(nv) : '<span class="cl-muted">Not published</span>'}</dd></div>
          <div><dt>Last verified</dt><dd>Reported to EPA for ${esc(yr)} · ${esc(META.cycle)} CDR, published ${esc(fmtDate(META.published))}</dd></div>
        </dl>
      </section>
      ${mfgSites.length ? `<section class="cl-rsec"><h2>US manufacturers of ${esc(shown)}</h2><div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Company and site</th><th scope="col">Location</th><th scope="col">Activity</th><th scope="col">Reported volume, ${esc(yr)}</th></tr></thead><tbody>
${mfgSites.map(siteRow).join('\n')}
</tbody></table></div></section>` : ''}
      ${other ? `<section class="cl-rsec"><h2>Other sites that reported it</h2><p>Import only, or activity withheld or not reported.</p><div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Company and site</th><th scope="col">Location</th><th scope="col">Activity</th><th scope="col">Reported volume, ${esc(yr)}</th></tr></thead><tbody>
${d.sites.filter(s => !isMfg(s.act)).map(siteRow).join('\n')}
</tbody></table></div></section>` : ''}
      ${globalSection(d)}
      ${accession ? '' : pestSection(c.id)}
      <section class="cl-rsec"><p><a href="/?q=${encodeURIComponent(c.id)}">Open ${esc(shown)} in the interactive lookup</a> · <a href="/chemicals/">All chemicals</a></p>
      <p class="cl-small">Source: US EPA Chemical Data Reporting. Volume is the site's domestic production in pounds, grouped into a band. Sites below EPA's 25,000 lb reporting threshold aren't listed. These are facts, not a forecast.</p></section>`;
  const jsonld = {
    '@context': 'https://schema.org', '@type': 'Dataset',
    name: `US manufacturers of ${shown} (${idLabel})`,
    description: descr, url: `${SITE}${chemUrl(c.id)}`,
    isBasedOn: 'https://www.epa.gov/chemical-data-reporting',
    creator: { '@type': 'Organization', name: 'cacho55' },
    dateModified: META.built, temporalCoverage: `${META.years[0]}/${META.latestYear}`, spatialCoverage: 'United States',
    about: { '@type': 'ChemicalSubstance', name: d.name, alternateName: [shown].concat(otherNames).filter(n => n !== d.name), ...(accession ? {} : { identifier: c.id }) },
  };
  writePage(`chemical/${encodeURIComponent(c.id)}`, page({
    title: `${shown} (${idLabel}): US manufacturers and plants`,
    desc: descr, canonical: `${SITE}${chemUrl(c.id)}`, eyebrow: 'Chemical profile',
    h1: esc(shown), sub: esc(idLabel), crumbs: [['/chemicals/', 'Chemicals']].concat([[null, shown]]), current: 'chemicals', body, jsonld,
  }), f.sole || f.mfg > 0 ? '0.7' : '0.5');
}

// pesticide-only chemicals (in EPA pesticide data, not in CDR)
const pestOnly = pest ? Object.keys(pest.cas).filter(cas => !inIdx.has(cas)) : [];
const pestTitle = names => (names.find(n => n.length <= 60) || names.slice().sort((a, b) => a.length - b.length)[0] || '');
for (const cas of pestOnly) {
  const names = pnames[cas] || [];
  const shown = pestTitle(names) || `CAS ${cas}`;
  const descr = `${shown} (CAS ${cas}): EPA-registered pesticide and biocide products and registrants. Not in EPA's Chemical Data Reporting, which leaves out pesticide uses.`;
  const body = `<section class="cl-rsec">
    ${names.length > 1 ? `<p class="cl-muted">Also known as: ${names.filter(n => n !== shown).slice(0, 12).map(esc).join(', ')}</p>` : ''}
    <p class="cl-note">This chemical isn't in EPA's Chemical Data Reporting, which leaves out pesticide and biocide active ingredients made for that use. EPA's pesticide office lists these registered products for it.</p></section>
    ${pestSection(cas)}
    <section class="cl-rsec"><p><a href="/?q=${encodeURIComponent(cas)}">Open it in the interactive lookup</a> · <a href="/chemicals/">All chemicals</a></p></section>`;
  writePage(`chemical/${encodeURIComponent(cas)}`, page({
    title: `${shown} (CAS ${cas}): EPA-registered products and registrants`, desc: descr,
    canonical: `${SITE}${chemUrl(cas)}`, eyebrow: 'Pesticide ingredient profile',
    h1: esc(shown), sub: `CAS ${esc(cas)}`, crumbs: [['/chemicals/', 'Chemicals'], [null, shown]], current: 'chemicals', body,
    jsonld: { '@context': 'https://schema.org', '@type': 'Dataset', name: `EPA registrations for ${shown} (CAS ${cas})`, description: descr, url: `${SITE}${chemUrl(cas)}`,
      isBasedOn: 'https://www.epa.gov/pesticides', creator: { '@type': 'Organization', name: 'cacho55' }, spatialCoverage: 'United States',
      about: { '@type': 'ChemicalSubstance', name: shown, identifier: cas, alternateName: names.filter(n => n !== shown).slice(0, 12) } },
  }), '0.5');
}

// ---------- company pages ----------
const chemByIdx = idx.chems;
for (const [s, co] of coPages) {
  const parts = [];
  let n = 0;
  if (co.cdr.length) {
    const sites = co.cdr.map(i => ({ site: cos.cdr.sites[i][1], city: cos.cdr.sites[i][2], st: cos.cdr.sites[i][3], chems: siteRecs[i] || [] }))
      .sort((a, b) => (a.st + a.city).localeCompare(b.st + b.city));
    n += sites.reduce((t, x) => t + x.chems.length, 0);
    parts.push(`<section class="cl-rsec"><h2>US sites reported to EPA's Chemical Data Reporting</h2>
${sites.map(x => `<h3>${esc(x.site)} <span class="cl-muted">${esc([x.city, x.st].filter(Boolean).join(', '))}</span></h3>
<ul class="cl-prods">${x.chems.map(([ci, act]) => { const r = chemByIdx[ci]; const nm = (r[5] && r[5][0]) || r[1];
      return `<li>${r[6] === 1 ? FLAG + ' ' : ''}<a href="${chemUrl(r[0])}">${esc(nm)}</a> <span class="cl-muted">${esc(r[0])} · ${esc(act)}</span></li>`; }).join('')}</ul>`).join('\n')}
</section>`);
  }
  if (co.epa != null && pest) {
    const e = epaCos[co.epa] || [];
    const prods = e[4] || [];
    n += prods.length;
    const pl = (pest.plants && pest.plants[co.epa]) || [];
    parts.push(`<section class="cl-rsec"><h2>EPA pesticide registrations</h2>
<p>${prods.length} active registered product${prods.length === 1 ? '' : 's'}${e[2] ? `. Registrant office: ${esc([e[2], e[3]].filter(Boolean).join(', '))}` : ''}.</p>
<ul class="cl-prods">${prods.slice(0, 400).map(([reg, name]) => `<li>${esc(name)} <span class="cl-muted">EPA Reg. No. ${esc(reg)}</span></li>`).join('')}</ul>
${prods.length > 400 ? `<p class="cl-muted">And ${prods.length - 400} more.</p>` : ''}
${pl.length ? `<h3>Registered pesticide plants</h3><p>Plants this company has registered with EPA to make pesticides. EPA doesn't say which products each one makes.</p>
<ul class="cl-prods">${pl.map(([est, name, city, st, ctry]) => `<li>${esc(name || est)} <span class="cl-muted">${esc([city, st, ctry && ctry !== 'USA' ? ctry : ''].filter(Boolean).join(', '))} · EPA Est. No. ${esc(est)}</span></li>`).join('')}</ul>` : ''}
</section>`);
  }
  const nm = coName(co.name);
  const descr = `${nm}: ${co.cdr.length ? `${co.cdr.length} US site${co.cdr.length === 1 ? '' : 's'} and the chemicals reported to EPA's Chemical Data Reporting` : ''}${co.cdr.length && co.epa != null ? ', and ' : ''}${co.epa != null ? 'EPA pesticide product registrations' : ''}. Free from cacho55.`;
  writePage(`company/${s}`, page({
    title: `${nm}: US chemical sites and EPA registrations`, desc: descr, canonical: `${SITE}/company/${s}/`,
    eyebrow: 'Company profile', h1: esc(nm), crumbs: [['/companies/', 'Companies'], [null, nm]], current: 'companies',
    body: parts.join('\n') + `<section class="cl-rsec"><p><a href="/companies/">All companies</a></p></section>`,
    jsonld: { '@context': 'https://schema.org', '@type': 'Organization', name: nm, url: `${SITE}/company/${s}/`, description: descr },
  }), n > 20 ? '0.6' : '0.4');
}

// ---------- A to Z indexes ----------
function letterOf(name) { const ch = name.trim().charAt(0).toUpperCase(); return /[A-Z]/.test(ch) ? ch : '0-9'; }
function azIndex(kind, items, title) {   // items: [label, url, note]
  const groups = {};
  for (const it of items) (groups[letterOf(it[0])] = groups[letterOf(it[0])] || []).push(it);
  const letters = Object.keys(groups).sort((a, b) => (a === '0-9') - (b === '0-9') || a.localeCompare(b));
  const nav = `<nav class="cl-rnav" aria-label="Letters">${letters.map(l => `<a href="/${kind}/${l.toLowerCase()}/">${l}</a>`).join(' · ')}</nav>`;
  writePage(kind, page({ title: `${title} A to Z | cacho55`, desc: `${title} in EPA's Chemical Data Reporting and pesticide registrations, A to Z.`,
    canonical: `${SITE}/${kind}/`, eyebrow: 'Index', h1: `${title}, A to Z`, current: kind, crumbs: [[null, title]],
    body: `<section class="cl-rsec"><p>${items.length.toLocaleString('en-US')} ${kind}. Pick a letter.</p>${nav}</section>` }), '0.6');
  for (const l of letters) {
    const list = groups[l].sort((a, b) => a[0].localeCompare(b[0]));
    writePage(`${kind}/${l.toLowerCase()}`, page({ title: `${title}: ${l} | cacho55`, desc: `${title} starting with ${l}, from EPA data.`,
      canonical: `${SITE}/${kind}/${l.toLowerCase()}/`, eyebrow: 'Index', h1: `${title}: ${l}`, current: kind, crumbs: [[`/${kind}/`, title], [null, l]],
      body: `<section class="cl-rsec">${nav}<ul class="cl-prods">${list.map(([lab, url, note]) => `<li><a href="${url}">${esc(lab)}</a>${note ? ` <span class="cl-muted">${note}</span>` : ''}</li>`).join('')}</ul></section>` }), '0.5');
  }
}
azIndex('chemicals', chems.map(c => [display(c), chemUrl(c.id), esc(c.id) + (c.sole ? ' ' + FLAG : '')])
  .concat(pestOnly.map(cas => [pestTitle(pnames[cas] || []) || `CAS ${cas}`, chemUrl(cas), esc(cas) + ' · EPA pesticide registrations'])), 'Chemicals');
azIndex('companies', [...coPages].map(([s, co]) => [coName(co.name), `/company/${s}/`, '']), 'Companies');

// ---------- industries and supply risk reports ----------
// Industry hubs come from data/enduse.json (cacho55's own end-use tags); report cards from data/reports.json
// (the Payhip catalog). Both feed the home page too, so counts and products stay in step with the data.
const REP = JSON.parse(fs.readFileSync(path.resolve('data/reports.json'), 'utf8'));
const ENDUSE = fs.existsSync(path.resolve('data/enduse.json')) ? JSON.parse(fs.readFileSync(path.resolve('data/enduse.json'), 'utf8')) : { industries: [], cas: {} };
const fmt = n => Number(n).toLocaleString('en-US');
const buyBtn = (r, label) => `<a href="https://payhip.com/b/${esc(r.code)}" class="payhip-buy-button cl-buy" data-theme="none" data-method="overlay" data-product="${esc(r.code)}" data-success-url="${SITE}/thanks/">${label}</a>`;
const reportCard = r => `<article class="cl-rep" id="r-${esc(r.code)}"><p class="cl-rep-kind">Supply risk report &middot; ${esc(REP.edition)}</p><h3>${esc(r.title)}</h3><p class="cl-rep-price">${esc(r.price)}</p>${buyBtn(r, 'Buy &middot; instant PDF')}</article>`;
const freeCard = big => `<article class="cl-rep cl-rep-free${big ? ' cl-rep-big' : ''}"><p class="cl-rep-kind">Start here &middot; free</p><h3>${esc(REP.free.title)}</h3><p>${esc(REP.free.blurb)}</p>${buyBtn(REP.free, 'Get it free')}</article>`;
const repsFor = ind => REP.reports.filter(r => r.industries.includes(ind));
const REPORT_CARDS = `<div class="cl-repgrid">${freeCard(false)}${REP.reports.map(reportCard).join('')}</div>
        <p class="cl-small cl-repnote">Checkout runs on Payhip under our report store's name, ${esc(REP.storeName)}. The PDF is yours to download right after payment.</p>`;

const chemById = new Map(chems.map(c => [c.id, c]));
const indRows = Object.fromEntries((ENDUSE.industries || []).map(i => [i, []]));
for (const [cas, inds] of Object.entries(ENDUSE.cas || {})) {
  const c = chemById.get(cas); if (!c) continue;
  const d = chemData(cas) || {}; const f = d.facts || {};
  const row = { c, producers: f.producers ?? null, mfg: f.mfg || 0, sole: !!f.sole && !d.biocide, oneConfirmed: c.oneConfirmed, biocide: !!d.biocide };
  for (const ind of inds) if (indRows[ind]) indRows[ind].push(row);
}
const indInfo = ind => { const rows = indRows[ind] || []; return { ind, slug: slug(ind), n: rows.length, sole: rows.filter(r => r.sole).length, reps: repsFor(ind).length }; };
const FEATURED = ['Coatings, inks and adhesives', 'Personal care', 'Construction'].filter(i => (indRows[i] || []).length);
const allInd = (ENDUSE.industries || []).filter(i => (indRows[i] || []).length).map(indInfo);
const tile = (i, big) => `<a class="cl-ind${big ? ' cl-ind-big' : ''}" href="/industries/${i.slug}/"><b>${esc(i.ind)}</b><span>${fmt(i.n)} chemicals${i.sole ? ` &middot; <em>${fmt(i.sole)} single-source</em>` : ''}${i.reps ? ` &middot; ${i.reps} report${i.reps === 1 ? '' : 's'}` : ''}</span></a>`;
const INDUSTRY_TILES = `<div class="cl-indgrid">${FEATURED.map(i => tile(indInfo(i), true)).join('')}</div>
        <p class="cl-indmore"><span>More industries:</span> ${allInd.filter(i => !FEATURED.includes(i.ind)).map(i => `<a href="/industries/${i.slug}/">${esc(i.ind)}</a>`).join(' ')}</p>`;

const indTable = rows => `<div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Chemical</th><th scope="col">CAS or EPA no.</th><th scope="col">US makers on record</th><th scope="col">US manufacturing sites</th></tr></thead><tbody>
${rows.map(r => `<tr><td><a href="${chemUrl(r.c.id)}">${esc(display(r.c))}</a>${r.sole ? ' ' + FLAG : ''}${r.oneConfirmed ? ' <span class="cl-tag">others undisclosed</span>' : ''}${r.biocide ? ' <span class="cl-tag">biocide</span>' : ''}</td><td class="m-cas">${esc(r.c.id)}</td><td>${r.producers == null ? '&mdash;' : fmt(r.producers)}</td><td>${fmt(r.mfg)}</td></tr>`).join('\n')}
</tbody></table></div>`;
for (const i of allInd) {
  const rows = indRows[i.ind];
  const byName = (a, b) => display(a.c).localeCompare(display(b.c));
  const sole = rows.filter(r => r.sole).sort(byName);
  const none = rows.filter(r => !r.sole && !r.mfg).sort(byName);
  const rest = rows.filter(r => !r.sole && r.mfg).sort((a, b) => ((a.producers ?? 1e9) - (b.producers ?? 1e9)) || byName(a, b));
  const reps = repsFor(i.ind);
  const body = `<section class="cl-rsec cl-indintro"><p class="cl-lede">The raw materials cacho55 has tagged for ${esc(i.ind.toLowerCase())}, with how many US makers reported each one to EPA. Single-source materials come first.</p></section>
      <section class="cl-stats" aria-label="Key figures">
        <div><b>${fmt(rows.length)}</b><span>chemicals tagged for this industry</span></div>
        <div><b>${fmt(sole.length)}</b><span>with one US maker on record ${FLAG}</span></div>
        <div><b>${fmt(none.length)}</b><span>with no US manufacturing site on record</span></div>
        <div><b>${reps.length || '&mdash;'}</b><span>${reps.length ? 'supply risk reports for this industry' : 'no supply risk report for it yet'}</span></div>
      </section>
      ${i.slug === 'coatings-inks-and-adhesives' ? `<section class="cl-rsec"><p><b>Buying for a coatings plant?</b> Paste your whole raw material list into the <a href="/checker/">supply risk checker</a> to see which materials have one US maker, a few, or none. Your list never leaves your browser.</p></section>` : ''}
      ${reps.length ? `<section class="cl-block"><div class="cl-blockhead"><h2>Supply risk reports for this industry</h2><a href="/reports/">What's inside &rarr;</a></div><div class="cl-repgrid">${freeCard(false)}${reps.map(reportCard).join('')}</div></section>` : ''}
      ${sole.length ? `<section class="cl-rsec"><h2>Single US source</h2><p>Only one company reported making these in the US. If that maker stops, there is no second US plant on record.</p>${indTable(sole)}</section>` : ''}
      ${rest.length ? `<section class="cl-rsec"><h2>Other chemicals made in the US</h2><p>From fewest US makers to most.</p>${indTable(rest)}</section>` : ''}
      ${none.length ? `<section class="cl-rsec"><h2>No US manufacturing site on record</h2><p>Reported only as imports, or the activity was withheld, or US output is below EPA's reporting threshold.</p>${indTable(none)}</section>` : ''}
      <section class="cl-rsec"><p class="cl-small">Industry tags are cacho55's own, from general industry knowledge and makers' published facts, and are still being filled in. A chemical missing here may still be used in this industry: <a href="/">search it in the lookup</a> or slice everything in <a href="/explore/">Explore</a>. US makers and sites come from EPA Chemical Data Reporting, ${esc(META.cycle)} cycle.</p></section>`;
  writePage(`industries/${i.slug}`, page({
    title: `${i.ind}: who makes the raw materials | cacho55`,
    desc: `${fmt(rows.length)} chemicals used in ${i.ind.toLowerCase()}, with how many US makers reported each one to EPA. ${fmt(sole.length)} have a single US source.`,
    canonical: `${SITE}/industries/${i.slug}/`, eyebrow: 'Industry', h1: esc(i.ind),
    crumbs: [['/industries/', 'Industries'], [null, i.ind]], current: 'industries', body, payhip: reps.length > 0,
  }), '0.8');
}
writePage('industries', page({
  title: 'Chemical supply by industry | cacho55',
  desc: 'Pick your industry to see its raw materials, single-source ones first, with the number of US makers behind each.',
  canonical: `${SITE}/industries/`, eyebrow: 'Industries', h1: 'Chemical supply by industry', current: 'industries',
  body: `<section class="cl-rsec cl-indintro"><p class="cl-lede">Pick the industry you buy for. Each page lists the raw materials we have tagged for it, single-source ones first, with the number of US makers behind each.</p></section>
      <section class="cl-block"><div class="cl-indgrid">${FEATURED.map(i => tile(indInfo(i), true)).join('')}</div></section>
      <section class="cl-block"><h2>All industries</h2><div class="cl-indgrid cl-indgrid-sm">${allInd.filter(i => !FEATURED.includes(i.ind)).map(i => tile(i, false)).join('')}</div></section>`,
}), '0.8');
writePage('reports', page({
  title: 'Supply risk reports for coatings and adhesives makers | cacho55',
  desc: `Quarterly supply risk reports for ${REP.reports.length} coatings and adhesives segments: where each input is made, how concentrated supply is, and what may move in the next 90 days. Instant PDF.`,
  canonical: `${SITE}/reports/`, eyebrow: `Supply risk reports &middot; ${esc(REP.edition)}`, h1: 'Know your supply risk before it finds you', current: 'reports', payhip: true,
  jsonld: { '@context': 'https://schema.org', '@type': 'ItemList', name: 'cacho55 supply risk reports', itemListElement: REP.reports.map((r, n) => ({ '@type': 'ListItem', position: n + 1, item: { '@type': 'Product', name: `${r.title} Supply Risk Report, ${REP.edition}`, url: `https://payhip.com/b/${r.code}`, offers: { '@type': 'Offer', price: r.price.replace(/[^0-9.]/g, ''), priceCurrency: 'USD', availability: 'https://schema.org/InStock' } } })) },
  body: `<section class="cl-rsec cl-indintro"><p class="cl-lede">The lookup is free, forever. Reports go deeper: for each coatings and adhesives segment, where every input is made, who makes it, how concentrated production is, and what is likely to move in the next 90 days.</p></section>
      <section class="cl-block"><div class="cl-blockhead"><h2>1. Start free</h2></div><div class="cl-repgrid cl-repgrid-one">${freeCard(true)}</div></section>
      <section class="cl-block"><div class="cl-blockhead"><h2>2. Get the report for your segment</h2></div><div class="cl-repgrid">${REP.reports.map(reportCard).join('')}</div></section>
      <section class="cl-block cl-showcase"><div class="cl-showgrid"><div class="cl-showcopy"><p class="eyebrow">3. For your own plant</p><h2>Want it watched continuously?</h2><p>We build a live supply risk dashboard on your own materials and suppliers, free for the first version, before you commit a dollar.</p><p class="cl-cta-go"><a class="cl-demo-btn" href="/demo/">See the live demo &rarr;</a> <a href="https://tally.so/r/laRPMv?utm_source=reports" target="_blank" rel="noopener noreferrer">Talk to us</a></p></div><a class="cl-showshot" href="/demo/" aria-label="Open the live demo"><img src="/img/demo-preview.jpg" alt="Demo supply risk dashboard for a sample coatings plant" width="1200" height="769" loading="lazy"></a></div></section>
      <section class="cl-rsec"><h2>What's in every report</h2><ul class="cl-why">${REP.contents.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
        <dl class="cl-facts"><div><dt>Format</dt><dd>PDF, instant download</dd></div><div><dt>Edition</dt><dd>${esc(REP.edition)}</dd></div><div><dt>Price</dt><dd>${esc(REP.reports[0].price)} per segment</dd></div><div><dt>Sources</dt><dd>Public producer filings, trade-remedy dockets, regulatory registers</dd></div></dl></section>
      <section class="cl-rsec"><h2>Questions</h2>
        <h3>Which report do I need?</h3><p>Take the free diagnostic first. It points at the segment where your supply is most exposed.</p>
        <h3>How do I get it?</h3><p>Checkout runs on Payhip under our report store's name, ${esc(REP.storeName)}. The PDF is yours to download right after payment.</p>
        <h3>Is this procurement advice?</h3><p>No. It is market intelligence from public sources, with a confidence grade on each claim. Confirm current supply with a producer before you act on it.</p>
        <h3>Don't see your segment?</h3><p>Tell us at <a href="mailto:doug@tomich.co">doug@tomich.co</a>, and <a href="https://dougtomich.beehiiv.com/?utm_source=cacho55" target="_blank" rel="noopener noreferrer">subscribe to the monthly brief</a> to hear when new reports go up.</p></section>`,
}), '0.9');

// ---------- supply risk checker data (/data/checker.json) ----------
// One file, loaded whole by /checker/ so the visitor's list is checked in their browser and never sent.
// Row: [cas, name, makers, US making sites, large sites, top state, share %, other reporting sites, biocide,
//       makers' sites (when 3 or fewer makers), aliases, sites with their activity withheld]. CAS-numbered CDR chemicals only.
{
  const CAS_RE = /^\d{2,7}-\d{2}-\d$/;
  const rows = [];
  for (const r of idx.chems) {
    const [id, , , , , aliases, , , syn] = r;
    if (!CAS_RE.test(id)) continue;
    const d = chemData(id);
    if (!d || d.globalOnly || !d.facts) continue;
    const f = d.facts, sites = d.sites || [];
    const mfg = sites.filter(s => isMfg(s.act));
    const where = f.producers > 0 && f.producers <= 3
      ? mfg.map(s => s.site.startsWith('Site withheld') ? 'Maker withheld by EPA' : [s.site, [s.city, s.st].filter(Boolean).join(' ')].filter(Boolean).join(', ')) : [];
    if (where.length > 4) where.splice(4, where.length, `and ${where.length - 4} more site${where.length - 4 === 1 ? '' : 's'}`);
    const names = [...new Set([...(aliases || []), ...(syn || [])])];
    rows.push([id, d.name.length > 100 ? d.name.slice(0, 99) + '…' : d.name, f.producers || 0, f.mfg || 0, f.sig || 0, f.topState || '', f.topShare != null ? Math.round(f.topShare * 100) : 0,
      sites.length - mfg.length, d.biocide ? 1 : 0, where, names,
      f.actWithheld != null ? f.actWithheld : sites.filter(s => s.act === 'Withheld').length]);
  }
  fs.mkdirSync(path.join(OUT, 'data'), { recursive: true });
  fs.writeFileSync(path.join(OUT, 'data', 'checker.json'), JSON.stringify({ meta: { source: META.source, cycle: META.cycle, years: META.years, built: today0() }, rows }));
  console.log(`checker data: ${rows.length} chemicals`);
}
function today0() { return new Date().toISOString().slice(0, 10); }

// ---------- sitemap, robots, llms.txt ----------
const today = new Date().toISOString().slice(0, 10);
const top = [[`${SITE}/`, '1.0'], [`${SITE}/checker/`, '0.9'], [`${SITE}/map/`, '0.8'], [`${SITE}/report/`, '0.9'], [`${SITE}/about/`, '0.5']];
fs.writeFileSync(path.join(OUT, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${top.concat(urls).map(([u, p]) => `<url><loc>${esc(u)}</loc><lastmod>${today}</lastmod><priority>${p}</priority></url>`).join('\n')}
</urlset>
`);
fs.writeFileSync(path.join(OUT, 'robots.txt'), `# Search engines and AI assistants are welcome to read and cite this site.
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: ${SITE}/sitemap.xml
`);
const soleCount = chems.filter(c => c.sole).length;
fs.writeFileSync(path.join(OUT, 'llms.txt'), `# cacho55

> Free lookup of who makes a chemical in the United States: every US site that reported it to EPA's Chemical Data Reporting (CDR), the plant's city and state, its reported production volume band, and EPA-registered pesticide and biocide products and registrants. Run by cacho55. Plain facts from public EPA data; no risk ratings. A US plant map (/map/) shows chemical manufacturing sites and pesticide-producing plants by state.

Data: US EPA Chemical Data Reporting, ${META.cycle} cycle (published ${META.published}; production years ${META.years[0]} to ${META.latestYear}), ${chems.length.toLocaleString('en-US')} chemicals, ${chems.filter(c => c.mfg > 0).length.toLocaleString('en-US')} with at least one US manufacturing site and ${soleCount.toLocaleString('en-US')} with a single US producer on record ("sole US source"). EPA pesticide product registrations (PPIS)${pest && pest.epaDate ? `, downloaded ${pest.epaDate}` : ''}, refreshed monthly: ${pest ? Object.keys(pest.cas).length.toLocaleString('en-US') : 0} active ingredients and ${pest ? pest.registrants.length.toLocaleString('en-US') : 0} registrants.

How to read it: "Sole US source" means only one company reported making the chemical at a US site and no site that reported it kept its activity confidential; a site whose company EPA keeps confidential counts as its own producer. Where one company reported making it but another site withheld its activity, the page says "One confirmed maker, others undisclosed" and shows no flag, because that site may make it too (${chems.filter(c => c.oneConfirmed).length.toLocaleString('en-US')} chemicals). Biocide active ingredients made for pesticide use are not reported to CDR, so they carry no sole-source flag; their pages list EPA registrants by each one's strongest registration. A registrant is not always the maker. Sites below EPA's 25,000 lb reporting threshold are not listed. These are facts, not a forecast.

## Pages

- [Lookup](${SITE}/): search by CAS number, chemical name, trade name or company
- [US plant map](${SITE}/map/): chemical manufacturing sites (EPA CDR) and pesticide-producing plants by US state, with the top companies in each state
- [Interactive supply-risk demo](${SITE}/demo/): sample dashboard of inventory, lead-time, customer exposure and disruptions
- [Free US Chemical Supply Report](${SITE}/report/): sole-source and thin-supply raw materials for coatings, adhesives, personal care, and biocides
- [All chemicals A to Z](${SITE}/chemicals/): one page per chemical at ${SITE}/chemical/<CAS number>/
- [All companies A to Z](${SITE}/companies/): one page per company at ${SITE}/company/<name>/
- [Sitemap](${SITE}/sitemap.xml)

## Cite as

cacho55, from US EPA Chemical Data Reporting ${META.cycle} and EPA pesticide registrations. ${SITE}/
`);
// ---------- home page key figures and charts, and the shared shell on the copied pages ----------
const nf = n => n.toLocaleString('en-US');
const mfgSiteIdx = new Set();
for (const [si, , ai] of cos.cdr.recs) if (isMfg(cos.cdr.acts[ai])) mfgSiteIdx.add(si);
const byState = {};
let siteWithheld = 0;
for (const si of mfgSiteIdx) { const st = cos.cdr.sites[si][3]; if (st) byState[st] = (byState[st] || 0) + 1; else siteWithheld++; }
const buckets = [['1 (sole US source)', 0, 'red'], ['2', 0], ['3 to 5', 0], ['6 to 10', 0], ['11 or more', 0]];
const soleByState = {};
let withMfg = 0;
for (const c of chems) {
  const d = chemData(c.id); if (!d || d.biocide) continue;
  const f = d.facts || {}; if (!f.mfg) continue;
  withMfg++;
  const p = f.producers;
  buckets[p <= 1 ? 0 : p === 2 ? 1 : p <= 5 ? 2 : p <= 10 ? 3 : 4][1]++;
  if (f.sole) for (const st of new Set(d.sites.filter(x => isMfg(x.act) && x.st).map(x => x.st))) soleByState[st] = (soleByState[st] || 0) + 1;
}
const bars = (rows, unit) => { const max = Math.max(...rows.map(r => r[1])) || 1;
  return `<div class="cl-bars" role="img" aria-label="${esc(rows.map(r => `${r[0]}: ${nf(r[1])} ${unit}`).join('; '))}">${rows.map(([lab, v, cls]) =>
    `<span class="lab" aria-hidden="true">${esc(lab)}</span><span class="trk" aria-hidden="true"><span class="bar${cls ? ' ' + cls : ''}" style="width:${(v / max * 100).toFixed(1)}%"></span></span><span class="val" aria-hidden="true">${nf(v)}</span>`).join('')}</div>`; };
const top10 = o => Object.entries(o).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, 10);
const soleTotal = chems.filter(c => c.sole).length;
const MASTER = fs.existsSync(path.join(DATA, 'master/core.json')) ? read('master/core.json') : null;
const worldPl = MASTER ? MASTER.pl.filter(p => p[3] && p[3] !== 'US' && p[3] !== 'ZZ') : [];
const worldCc = new Set(worldPl.map(p => p[3]));
const STATS = `<section class="cl-stats" aria-label="Key figures">
        <div><b>${nf(chems.length)}</b><span>chemicals in EPA's ${esc(META.cycle)} CDR public data</span></div>
        <div><b>${nf(mfgSiteIdx.size)}</b><span>US sites that reported manufacturing</span></div>
        <div><b>${nf(soleTotal)}</b><span>chemicals with one US producer on record ${FLAG}</span></div>
        ${worldPl.length ? `<div><b>${nf(worldPl.length)}</b><span>plants in ${nf(worldCc.size)} other countries, from makers' own pages</span></div>` : ''}
      </section>`;
const CHARTS = `<section class="cl-charts" aria-labelledby="charts-h">
        <h2 id="charts-h">US supply at a glance</h2>
        <div class="cl-chartgrid">
          <div class="cl-chart"><h3>Chemicals by number of US producers</h3><p class="cl-small">${nf(withMfg)} chemicals with a US manufacturing site on record. Biocides are left out.</p>${bars(buckets, 'chemicals')}</div>
          <div class="cl-chart"><h3>US manufacturing sites by state</h3><p class="cl-small">Top 10 states. ${nf(siteWithheld)} sites kept their location confidential.</p>${bars(top10(byState).map(([k, v]) => [k, v]), 'sites')}</div>
          <div class="cl-chart"><h3>Sole-source chemicals by state</h3><p class="cl-small">Top 10 states where a chemical's only US producer has a site.</p>${bars(top10(soleByState).map(([k, v]) => [k, v, 'red']), 'chemicals')}</div>
        </div>
        <p class="cl-small">Source: US EPA Chemical Data Reporting, ${esc(META.cycle)} cycle. Counts are of reports to EPA, not of current capacity.</p>
      </section>`;
for (const [rel, current] of [['index.html', 'lookup'], ['report/index.html', 'report'], ['explore/index.html', 'explore'], ['watch/index.html', 'watch'], ['about/index.html', 'about'], ['checker/index.html', ''], ['map/index.html', 'map'], ['thanks/index.html', ''], ['404.html', '']]) {
  const f = path.join(OUT, rel);
  if (!fs.existsSync(f)) continue;
  let html = reshell(fs.readFileSync(f, 'utf8'), { current, source: SOURCE });
  // The checker page carries no personal names: drop the footer's personal contact and newsletter links there.
  if (rel === 'checker/index.html') html = html.replace(/<a href="mailto:[^"]*">Contact<\/a>/, '').replace(/<a href="https:\/\/dougtomich\.beehiiv\.com[^"]*"[^>]*>Monthly newsletter<\/a>/, '');
  if (rel === 'index.html') html = html.replace('<!--STATS-->', STATS).replace('<!--INDUSTRIES-->', INDUSTRY_TILES).replace('<!--REPORTS-->', REPORT_CARDS);
  if (rel === 'about/index.html') html = html.replace('<!--CHARTS-->', CHARTS)
    .replace('<p id="vintage">Data vintage loads with the lookup.</p>', `<p id="vintage">This lookup uses the <strong>${esc(META.cycle)} CDR</strong> cycle, which EPA published on ${esc(fmtDate(META.published))}. It covers production years ${esc(META.years[0])} to ${esc(META.latestYear)} and ${nf(META.chemicals)} chemicals. Last rebuilt from EPA's files on ${esc(fmtDate(META.built))}.</p>`);
  fs.writeFileSync(f, html);
}
console.log(`pages: ${written} (chemicals ${chems.length + pestOnly.length}, companies ${coPages.size}); sitemap ${urls.length + top.length} URLs`);
