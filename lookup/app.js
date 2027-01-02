/* Made in America Chemicals lookup. Static: reads /data/*.json built by tools/build_chem_lookup.py.
   No accounts. The only third-party piece is the Tally sign-up form embedded at #alerts. */
(() => {
  'use strict';
  const BASE = '/data/';
  const $ = id => document.getElementById(id);
  const form = $('search-form'), q = $('q'), status = $('status'), matches = $('matches'), result = $('result');
  let IDX = null, META = null;
  const shards = {};

  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const norm = s => String(s || '').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const casDigits = s => String(s || '').replace(/[^0-9]/g, '');
  const looksCas = s => /^\s*\d{2,7}\s*-?\s*\d{2}\s*-?\s*\d\s*$/.test(s);
  const fmtDate = iso => { try { return new Date(iso + 'T12:00:00').toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' }); } catch (_) { return iso; } };

  async function loadIndex() {
    if (IDX) return IDX;
    status.textContent = 'Loading the chemical list…';
    const r = await fetch(BASE + 'index.json', { cache: 'no-cache' });
    if (!r.ok) throw new Error('no data');
    const d = await r.json();
    META = d.meta;
    // Row: [id, name, sites, mfg, shard, aliases, sole, countries?, synonyms?]. Synonyms come from
    // tools/merge_sources.py and are searched like names, but never replace the display title.
    IDX = d.chems.map(([id, name, sites, mfg, shard, aliases, sole, countries, syn]) => {
      const names = [name].concat(aliases || [], syn || []);
      return {
        id, name, sites, mfg, shard, aliases: aliases || [], syn: syn || [], cc: countries || [], sole: sole === 1, oneConfirmed: sole === 2,
        digits: casDigits(id), key: norm(names.concat(id).join(' | ')),
        names, fields: names.map(norm).concat(norm(id))
      };
    });
    status.textContent = '';
    const v = $('vintage');
    if (v && META) v.innerHTML = 'This lookup uses the <strong>' + esc(META.cycle) + ' CDR</strong> cycle, which EPA published on ' + esc(fmtDate(META.published)) +
      '. It covers production years ' + esc(META.years[0]) + ' to ' + esc(META.latestYear) + ' and ' + Number(META.chemicals).toLocaleString() + ' chemicals. Last rebuilt from EPA\'s files on ' + esc(fmtDate(META.built)) + '.';
    return IDX;
  }

  async function loadShard(n) {
    if (!shards[n]) {
      const r = await fetch(BASE + 's/' + String(n).padStart(2, '0') + '.json');
      if (!r.ok) throw new Error('no shard');
      shards[n] = await r.json();
    }
    return shards[n];
  }

  // A full CAS number has a check digit: the last digit = sum of the other digits, each times its place from the right, mod 10.
  const casValid = d => d.length >= 5 && d.length <= 10 && [...d.slice(0, -1)].reverse().reduce((t, x, i) => t + x * (i + 1), 0) % 10 === Number(d.slice(-1));
  const fmtCas = d => d.slice(0, -3) + '-' + d.slice(-3, -1) + '-' + d.slice(-1);
  const reEsc = x => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const hasWild = s => /[*?]/.test(s);
  // Turn "iso*one" or "2682-*" into a regular expression: * is any run of characters, ? is one character.
  const wildRe = (s, any, one) => s.split(/([*?])/).map(p => p === '*' ? any : p === '?' ? one : reEsc(p)).join('');
  let lastMiss = null;

  function search(raw) {
    const s = raw.trim();
    lastMiss = null;
    if (!s) return [];
    if (/^[\d\s*?-]+$/.test(s) && /\d/.test(s)) {           // a CAS number, whole or in part
      const compact = s.replace(/\s+/g, '');
      if (hasWild(compact)) {
        const dashed = new RegExp('^' + wildRe(compact, '[0-9-]*', '[0-9]') + '$');
        const plain = new RegExp('^' + wildRe(compact.replace(/-/g, ''), '[0-9]*', '[0-9]') + '$');
        return IDX.filter(c => c.id.includes('-') && (dashed.test(c.id) || plain.test(c.digits))).slice(0, 30);
      }
      const d = casDigits(compact);
      const exact = IDX.filter(c => c.digits === d);
      if (exact.length) return exact;
      const whole = d.length >= 5 && casValid(d);
      if (whole && looksCas(compact) && compact.includes('-')) { lastMiss = { cas: fmtCas(d), valid: true }; return []; }
      if (d.length >= 3) {                                    // part of a number: show the CAS numbers that start with it
        const part = IDX.filter(c => c.id.startsWith(compact) || c.digits.startsWith(d)).slice(0, 30);
        if (part.length) return part;
      }
      lastMiss = whole ? { cas: fmtCas(d), valid: true } : { cas: compact, valid: false };
      return [];
    }
    if (hasWild(s)) {
      const parts = wildParts(s);
      if (parts.replace(/[*?\s]/g, '').length < 2) return [];
      // e.g. "benz* methyl*" also finds "Benzene, methyl-": words in any order count too
      return blend(rankWild(new RegExp(wildRe(parts, '.*', '.'))), allTerms(s));
    }
    const t = norm(s);
    if (t.length < 2) return [];
    const hits = [];
    for (const c of IDX) {
      const i = c.key.indexOf(t);
      if (i === -1) continue;
      const viaAlias = c.aliases.some(a => norm(a) === t);
      const viaSyn = !viaAlias && c.syn.some(a => norm(a) === t);
      const rank = viaAlias ? -1 : norm(c.name) === t || viaSyn ? 0 : i === 0 ? 1 : c.key.includes(' ' + t) ? 2 : 3;
      hits.push([rank, c.name.length, c]);
    }
    hits.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const common = hits.filter(h => h[0] === -1);
    if (common.length === 1) return [common[0][2]];  // a common name typed in full (e.g. toluene) opens straight away
    if (common.length > 1) return common.map(h => h[2]);  // a group name (e.g. ISO) lists just its members
    // Words in any order count too: "methyl benzene" finds EPA's inverted "Benzene, methyl-".
    return blend(hits.map(h => [h[0] <= 1 ? 0 : 2, h[2]]), allTerms(s));
  }

  // Normalise a wildcard query but keep its * and ? ("1,2-Benz*" becomes "1 2 benz*").
  const wildParts = s => s.split(/([*?])/).map(p => (p === '*' || p === '?') ? p : norm(p)).join('').replace(/^[*?\s]+$/, '');

  // Rank wildcard hits: a whole name matching first, then a name starting with the pattern, then the
  // pattern at the start of a word, then anywhere. Among equals, more US manufacturing sites first.
  function rankWild(re) {
    const whole = new RegExp('^(?:' + re.source + ')$'), start = new RegExp('^(?:' + re.source + ')'), word = new RegExp('(^| )(?:' + re.source + ')');
    const hits = [];
    for (const c of IDX) {
      if (!c.fields.some(f => re.test(f))) continue;
      const rank = c.fields.some(f => whole.test(f)) ? 0 : c.fields.some(f => start.test(f)) ? 1 : c.fields.some(f => word.test(f)) ? 2 : 3;
      hits.push([rank, c]);
    }
    hits.sort((a, b) => a[0] - b[0] || b[1].mfg - a[1].mfg || a[1].name.length - b[1].name.length);
    return hits.map(h => [h[0] <= 1 ? 0 : 2, h[1]]);
  }

  // Merge phrase hits [tier, chem] with any-order word hits: strong phrase hits (tier 0) first, then
  // chemicals with every word as a whole word, then weaker phrase hits, then the rest. 30 at most.
  function blend(phrase, words) {
    const order = [], seen = new Set(), put = c => { if (!seen.has(c.id)) { seen.add(c.id); order.push(c); } };
    phrase.filter(h => h[0] === 0).forEach(h => put(h[1]));
    words.filter(h => h[0] === 0).forEach(h => put(h[1]));
    phrase.filter(h => h[0] !== 0).forEach(h => put(h[1]));
    words.filter(h => h[0] !== 0).forEach(h => put(h[1]));
    return order.slice(0, 30);
  }

  // Every word (each may hold * or ?) must be in one of the chemical's names, in any order.
  function allTerms(s) {
    const terms = wildParts(s).split(' ').filter(w => w.replace(/[*?]/g, '').length >= 2);
    if (terms.length < 2) return [];
    const res = terms.map(w => new RegExp('(^| )' + wildRe(w, '[a-z0-9]*', '[a-z0-9]') + '( |$)'));
    const loose = terms.map(w => new RegExp(wildRe(w, '[a-z0-9]*', '[a-z0-9]')));
    const hits = [];
    for (const c of IDX) {
      const exact = c.fields.some(f => res.every(r => r.test(f)));
      if (exact || c.fields.some(f => loose.every(r => r.test(f)))) hits.push([exact ? 0 : 1, c]);
    }
    hits.sort((a, b) => a[0] - b[0] || b[1].mfg - a[1].mfg || a[1].name.length - b[1].name.length);
    return hits;
  }

  // When a hit came in through a name that isn't on screen, say which one.
  function viaName(c) {
    const raw = q.value.trim();
    if (!raw || /^[\d\s*?-]+$/.test(raw)) return '';
    const shown = norm(c.aliases[0] ? c.aliases[0] + ' ' + c.name : c.name);
    const re = hasWild(raw) ? new RegExp(wildRe(wildParts(raw), '.*', '.')) : null, t = norm(raw);
    const hit = (c.names || []).find(n => { const k = norm(n); return re ? re.test(k) : k.includes(t); });
    return hit && !shown.includes(norm(hit)) ? hit : '';
  }

  // "Did you mean": when a name finds nothing, swap each misspelled word for the closest word in any
  // chemical name or synonym (1 letter off for short words, up to 3 for long ones) and search again.
  let VOCAB = null;
  function editDist(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    let prev = Array.from({ length: b.length + 1 }, (_, j) => j);
    for (let i = 1; i <= a.length; i++) {
      const cur = [i]; let low = i;
      for (let j = 1; j <= b.length; j++) {
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (cur[j] < low) low = cur[j];
      }
      if (low > max) return max + 1;
      prev = cur;
    }
    return prev[b.length];
  }
  function didYouMean(raw) {
    if (!IDX || hasWild(raw) || /^[\d\s-]+$/.test(raw)) return null;
    const words = norm(raw).split(' ').filter(Boolean);
    if (!words.length || !words.some(w => w.length >= 4)) return null;
    if (!VOCAB) {
      const cnt = new Map();
      for (const c of IDX) for (const f of c.fields) for (const w of f.split(' ')) if (w.length >= 3 && !/^\d+$/.test(w)) cnt.set(w, (cnt.get(w) || 0) + 1);
      VOCAB = cnt;
    }
    let changed = false;
    const fixed = words.map(w => {
      if (w.length < 4 || VOCAB.has(w)) return w;
      const max = w.length <= 5 ? 1 : w.length <= 9 ? 2 : 3;
      let best = null, bd = max + 1, bn = 0;
      for (const [v, n] of VOCAB) {
        const d = editDist(w, v, max);
        if (d < bd || (d === bd && n > bn)) { best = v; bd = d; bn = n; }
      }
      if (best && bd <= max) { changed = true; return best; }
      return w;
    });
    if (!changed) return null;
    const text = fixed.join(' '), hits = search(text);
    return hits.length ? { text, hits: hits.slice(0, 5) } : null;
  }

  // Shown when nothing matches, so a visitor knows why a chemical can be missing from CDR.
  function missHtml(query) {
    const m = lastMiss;
    const dym = m && m.cas ? null : didYouMean(query);
    const sugg = dym ? '<p class="cl-dym">Did you mean <b>' + esc(dym.text) + '</b>?</p><ul class="cl-dym-list">' +
      dym.hits.map(c => '<li><button type="button" class="cl-link" data-id="' + esc(c.id) + '">' + esc(c.aliases[0] || c.name) + '</button> <span class="cl-muted">' + esc(c.id) + '</span></li>').join('') + '</ul>' : '';
    const head = m && m.cas
      ? (m.valid ? '<h2>CAS ' + esc(m.cas) + ' isn\'t in EPA\'s CDR data</h2>' : '<h2>No CAS number in the CDR data matches ' + esc(m.cas) + '</h2><p>Its check digit doesn\'t add up, so there may be a typo. You can put * in place of digits you\'re not sure of, like 2682-*.</p>')
      : '<h2>No match for “' + esc(query) + '”</h2><p>CDR lists chemicals by EPA\'s inventory name, which often puts words in a different order (\u201cBenzene, methyl-\u201d). Try the CAS number, part of the name with *, like isothiaz*, or a few words, like methyl benzene.</p>';
    return head + sugg +
      '<p>A real chemical can be missing from CDR for a few reasons:</p><ul class="cl-why">' +
      '<li><b>It\'s a pesticide or biocide active ingredient.</b> When it\'s made for that use, EPA\'s pesticide office registers it under a different law (FIFRA), and it isn\'t reported to CDR.</li>' +
      '<li><b>Each US site makes or imports under 25,000 lb a year</b> (2,500 lb for some chemicals EPA regulates more closely). CDR doesn\'t collect smaller amounts.</li>' +
      '<li><b>It\'s a type CDR leaves out</b>, such as a polymer or a naturally occurring substance, or it\'s made only for food, drug or cosmetic use, which falls under FDA.</li>' +
      '<li><b>No one makes or imports it in the US.</b></li></ul>' +
      '<p class="cl-small"><a href="#alerts">Ask about it in your free supply report</a>, and we\'ll check other sources.</p>';
  }

  function showMatches(list) {
    matches.innerHTML = list.map(c => '<li><button type="button" data-id="' + esc(c.id) + '"><span class="m-name">' + esc(c.aliases[0] ? c.aliases[0] + ' (' + c.name + ')' : c.name) +
      (viaName(c) ? ' <span class="m-via">also called ' + esc(viaName(c)) + '</span>' : '') +
      '</span> <span class="m-cas">' + esc(c.id) + '</span> <span class="m-n">' + (c.pestOnly ? 'EPA pesticide registrations' + (c.label && c.label !== c.name ? ' · ' + esc(c.label) : '') : c.mfg + ' US manufacturing site' + (c.mfg === 1 ? '' : 's')) + (c.sole ? ' ' + FLAG + '<span class="sr-only"> Sole US source</span>' : c.oneConfirmed ? ' · <span class="m-undis">one confirmed maker, others undisclosed</span>' : '') + '</span></button></li>').join('');
    matches.hidden = list.length === 0;
  }

  const latestOf = obj => { const ys = Object.keys(obj || {}).sort(); return ys.length ? [ys[ys.length - 1], obj[ys[ys.length - 1]]] : [null, null]; };
  const isMfg = s => !s.act || /manufact|^both$/i.test(s.act);


  const pct = x => Math.round(x * 100) + '%';
  const TREND = { up: 'Up', flat: 'No clear change', down: 'Down' };
  const FLAG = '<svg class="cl-flag" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M3 1.5v13" stroke="#444" stroke-width="1.4" stroke-linecap="round"/><path d="M3.7 2h9.1l-2.3 3.2 2.3 3.2H3.7z" fill="#d62828"/></svg>';
  function factsHtml(f, d) {
    if (!f) return '';
    const yrs = f.trendYears || [], rows = [];
    if (d.biocide) rows.push(f.mfg ? '<b>' + f.producers + '</b> US producer' + (f.producers === 1 ? '' : 's') + ' reported it to CDR for non-pesticide uses. Production for biocide use is registered with EPA\'s pesticide office instead: see the registrations below.' : 'No US plant reported it to CDR for non-pesticide uses. Production for biocide use is registered with EPA\'s pesticide office instead: see the registrations below.');
    else if (f.mfg === 0) rows.push('No US manufacturing site is on record. US supply depends on imports or on sites EPA keeps confidential.');
    else if (!d.biocide) {
      rows.push('<b>' + f.producers + '</b> US producer' + (f.producers === 1 ? '' : 's') + ' on record, at ' + f.mfg + ' manufacturing site' + (f.mfg === 1 ? '' : 's') + (f.sig && f.sig !== f.mfg ? ' (' + f.sig + ' reported 1 million lb or more, or kept their volume confidential)' : '') + '.');
      if (f.topState && f.sig > 1) rows.push('Most in one state: <b>' + esc(f.topState) + '</b>, ' + pct(f.topShare) + ' of those sites' + (f.gulfShare >= 0.5 ? '; ' + pct(f.gulfShare) + ' are on the Gulf Coast (TX, LA, MS, AL).' : '.'));
    }
    rows.push('US volume ' + esc(yrs[0]) + ' to ' + esc(yrs[1]) + ': <b>' + (TREND[f.trend] || 'Not comparable') + '</b>' + (d.nat[yrs[0]] && d.nat[yrs[1]] ? ' (' + esc(d.nat[yrs[0]]) + ' to ' + esc(d.nat[yrs[1]]) + ')' : '') + '.');
    if (f.importShare != null) rows.push('Import-only sites: ' + pct(f.importShare) + ' of sites that reported their activity.');
    if (f.mfg) rows.push('Kept confidential: ' + f.withheld + ' of ' + f.mfg + ' manufacturing sites withheld their volume or identity.');
    const one = !f.sole && !d.biocide && f.producers === 1 && f.actWithheld > 0;
    return '<div class="cl-supply">' + (f.sole ? '<p class="cl-sole">' + FLAG + ' <b>Sole US source</b></p>' : one ? '<p class="cl-undis"><b>One confirmed maker, others undisclosed</b>: ' + f.actWithheld + ' other site' + (f.actWithheld === 1 ? '' : 's') + ' withheld whether ' + (f.actWithheld === 1 ? 'it makes' : 'they make') + ' it, so a second US maker may exist.</p>' : '') +
      '<p class="cl-supply-head">US supply at a glance <a href="/about/#method">How we count</a></p>' +
      '<ul>' + rows.map(r => '<li>' + r + '</li>').join('') + '</ul></div>';
  }

  // Producer records from other sources (tools/merge_sources.py): company websites, and later other
  // countries' open data. Each row links to the page it came from.
  const CC_NAME = { US: 'United States', CA: 'Canada', MX: 'Mexico', AR: 'Argentina', CL: 'Chile', TT: 'Trinidad and Tobago', NZ: 'New Zealand', EG: 'Egypt', BR: 'Brazil', DE: 'Germany', NL: 'Netherlands', BE: 'Belgium', FR: 'France', GB: 'United Kingdom', SE: 'Sweden', CN: 'China', JP: 'Japan', KR: 'South Korea', IN: 'India', SA: 'Saudi Arabia', SG: 'Singapore', PT: 'Portugal', IT: 'Italy', ES: 'Spain', AT: 'Austria', TW: 'Taiwan', MY: 'Malaysia', TH: 'Thailand', AE: 'United Arab Emirates', QA: 'Qatar', AU: 'Australia', ZA: 'South Africa', ID: 'Indonesia', VN: 'Vietnam', PL: 'Poland', CH: 'Switzerland', FI: 'Finland', NO: 'Norway', ZZ: '' };
  function globalHtml(d) {
    const g = d.global || [];
    if (!g.length) return '';
    const srcName = id => ((META.globalSources || []).find(x => x.id === id) || {}).name || id;
    const xref = r => r.plantSource ? '<span class="cl-site">Plant from ' + esc(r.plantSource) + '</span>' : r.cdrSites ? '<span class="cl-site">Also reported to EPA CDR at this plant</span>' : r.triSites ? '<span class="cl-site">Same company reports this chemical here to EPA TRI</span>' : '';
    const where = r => r.plant ? esc(r.plant) + xref(r) + (r.plantNote && !r.plantSource ? '<span class="cl-site">' + esc(r.plantNote) + '</span>' : '')
      : esc([r.city, r.region, CC_NAME[r.cc] != null ? CC_NAME[r.cc] : r.cc].filter(Boolean).join(', ')) + xref(r);
    return '<h3 class="cl-gh">Other sources: who says they make or sell it</h3>' +
      '<p class="cl-small">What each company\'s own website or another open source says, in our words. These aren\'t EPA reports, and they give no volume.</p>' +
      '<div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Company and site</th><th scope="col">Plant or location</th><th scope="col">Trade name</th><th scope="col">Use</th><th scope="col">Source</th></tr></thead><tbody>' +
      g.map(r => '<tr><td>' + esc(r.co) + (r.site && r.site.toLowerCase() !== r.co.toLowerCase() ? '<span class="cl-site">' + esc(r.site) + '</span>' : '') +
        (r.act && r.act !== 'Manufacture' ? '<span class="cl-site">' + esc(r.act) + '</span>' : '') + '</td><td>' + where(r) + '</td><td>' + esc(r.trade || '') + '</td><td>' +
        esc(r.cat || '') + (r.desc ? '<span class="cl-site">' + esc(r.desc) + '</span>' : '') + (r.soldIn ? '<span class="cl-site">Sold in: ' + esc(r.soldIn) + '</span>' : '') + '</td><td>' +
        (r.url ? '<a href="' + esc(r.url) + '" rel="nofollow noopener" target="_blank">' + esc(srcName(r.src)) + '</a>' : esc(srcName(r.src))) + (r.year ? ' <span class="cl-yr">(' + esc(r.year) + ')</span>' : '') + '</td></tr>').join('') +
      '</tbody></table></div>';
  }

  async function open(id, push) {
    const c = IDX.find(x => x.id === id);
    if (!c) { try { await loadPest(); if (PEST.cas[id]) openPestOnly(id); } catch (_) {} return; }
    matches.hidden = true;
    status.textContent = 'Loading sites for ' + c.name + '…';
    let d;
    try { d = (await loadShard(c.shard))[id]; } catch (_) { status.textContent = 'Sorry, that record didn\'t load. Please try again.'; return; }
    status.textContent = '';
    setTallyChem(id + ' ' + (c.aliases[0] || d.name));
    const accession = /accession/i.test(d.idType || '');
    const [ny, nv] = latestOf(d.nat);
    const yr = META.latestYear;
    const showImp = result.dataset.imports === '1';
    const sites = d.sites.filter(s => showImp || isMfg(s));
    const nImp = d.sites.length - d.sites.filter(isMfg).length;
    const rows = sites.map(s => {
      const [py, pv] = s.pv && s.pv[yr] ? [yr, s.pv[yr]] : latestOf(s.pv);
      const vol = pv ? esc(pv) + (py && py !== yr ? ' <span class="cl-yr">(' + esc(py) + ')</span>' : '') : '<span class="cl-muted">Not reported</span>';
      const co = esc(s.co) + (s.site && s.site.toLowerCase() !== s.co.toLowerCase() ? '<span class="cl-site">' + esc(s.site) + '</span>' : '');
      return '<tr><td>' + co + '</td><td>' + esc([s.city, s.st].filter(Boolean).join(', ')) + '</td><td>' + esc(s.act || '') + (s.never ? ' <span class="cl-muted">(never on site)</span>' : '') + '</td><td>' + vol + '</td></tr>';
    }).join('');
    result.innerHTML =
      '<h2>' + esc(c.aliases[0] || d.name) + '</h2>' +
      (c.aliases[0] ? '<p class="cl-epaname">EPA inventory name: ' + esc(d.name) + '</p>' : '') +
      '<p class="cl-id">' + (accession ? 'EPA accession no. ' : 'CAS ') + esc(id) + (accession ? ' <span class="cl-muted">(exact identity is confidential)</span>' : '') + '</p>' +
      (d.biocide ? '<p class="cl-note">This is a biocide active ingredient. Plants that make it for biocide use register with EPA\'s pesticide office instead of reporting to CDR, so the CDR sites below are only part of the picture, and we don\'t give it a sole-source flag. The EPA registrations further down show who is registered to sell it.</p>' : '') +
      factsHtml(d.facts, d) +
      '<dl class="cl-facts">' +
      '<div><dt>US manufacturing sites on record</dt><dd>' + c.mfg + '</dd></div>' +
      '<div><dt>US production + imports, ' + esc(ny || yr) + '</dt><dd>' + (nv ? esc(nv) : '<span class="cl-muted">Not published</span>') + '</dd></div>' +
      '<div><dt>Last verified</dt><dd>Reported to EPA for ' + esc(yr) + ' · ' + esc(META.cycle) + ' CDR, published ' + esc(fmtDate(META.published)) + '</dd></div>' +
      '</dl>' +
      (nImp ? '<p><label class="cl-toggle"><input type="checkbox" id="imp-toggle"' + (showImp ? ' checked' : '') + '> Also show ' + nImp + ' other site' + (nImp === 1 ? '' : 's') + ' (import only, or activity withheld or not reported)</label></p>' : '') +
      (rows ? '<div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Company and site</th><th scope="col">Location</th><th scope="col">Activity</th><th scope="col">Reported volume, ' + esc(yr) + '</th></tr></thead><tbody>' + rows + '</tbody></table></div>'
        : d.globalOnly ? '<p>This chemical isn\'t in EPA\'s CDR data. The sources below say who makes or sells it.</p>'
        : '<p>No US manufacturing site is on record for this chemical in the public data' + (nImp ? '. Tick the box above to see the sites that reported it another way.' : '. EPA publishes only its national volume.') + '</p>') +
      globalHtml(d) +
      '<p class="cl-small">Source: EPA Chemical Data Reporting. Volume is the site\'s domestic production in pounds, grouped into a band. ' + (accession ? '' : '<a href="/chemical/' + encodeURIComponent(id) + '/">Full profile page</a> · ') + '<a href="#alerts">Free supply report on this chemical</a>.</p>' +
      '<div id="pest-slot"></div>';
    result.hidden = false;
    if (!accession) addPest(id);
    const t = $('imp-toggle');
    if (t) t.addEventListener('change', () => { result.dataset.imports = t.checked ? '1' : ''; open(id, false); });
    if (push) { try { history.replaceState(null, '', location.pathname + '?q=' + encodeURIComponent(id)); } catch (_) {} }
    if (typeof gtag === 'function') gtag('event', 'chem_lookup', { chem_id: id });
  }


  // ---- Search by company: CDR parent companies and site names, plus EPA pesticide registrants ----
  let COS = null;
  const isCoMode = () => !!($('mode-co') && $('mode-co').checked);
  async function loadCos() {
    if (COS) return COS;
    status.textContent = 'Loading the company list…';
    const r = await fetch(BASE + 'companies.json', { cache: 'no-cache' });
    if (!r.ok) throw new Error('no companies');
    const d = await r.json();
    const groups = new Map();
    d.cdr.sites.forEach((st, i) => {
      const [co] = st;
      if (!groups.has(co)) groups.set(co, { kind: 'cdr', name: co, sites: [], recs: {} });
      groups.get(co).sites.push(i);
    });
    const siteRecs = {};
    for (const [si, ci, ai] of d.cdr.recs) (siteRecs[si] = siteRecs[si] || []).push([ci, d.cdr.acts[ai]]);
    const list = [];
    for (const g of groups.values()) {
      g.siteRows = g.sites.map(i => ({ site: d.cdr.sites[i][1], city: d.cdr.sites[i][2], st: d.cdr.sites[i][3], chems: siteRecs[i] || [] }));
      g.n = g.siteRows.reduce((t, x) => t + x.chems.length, 0);
      g.fields = [norm(g.name)].concat(g.siteRows.map(x => norm(x.site)));
      list.push(g);
    }
    for (const [name, name2, city, st, prods] of (d.epa ? d.epa.companies : [])) {
      list.push({ kind: 'epa', ei: list.filter(x => x.kind === 'epa').length, name, name2, city, st, prods, n: prods.length, fields: [norm(name), norm(name2)] });
    }
    COS = { list, epaSource: d.epa && d.epa.source };
    status.textContent = '';
    return COS;
  }

  function searchCos(raw) {
    const s = raw.trim();
    if (!s) return [];
    let test;
    if (hasWild(s)) {
      const parts = s.split(/([*?])/).map(p => (p === '*' || p === '?') ? p : norm(p)).join('');
      if (parts.replace(/[*?\s]/g, '').length < 2) return [];
      const re = new RegExp('(^| )' + wildRe(parts, '.*', '.'));
      test = f => re.test(f) ? 2 : -1;
    } else {
      const t = norm(s);
      if (t.length < 2) return [];
      test = f => f === t ? 0 : f.startsWith(t) ? 1 : (' ' + f).includes(' ' + t) ? 2 : -1;
    }
    const hits = [];
    for (const c of COS.list) {
      const rn = test(c.fields[0]);
      const rs = rn === -1 ? (c.fields.slice(1).some(f => test(f) !== -1) ? 3 : -1) : rn;
      if (rs !== -1) hits.push([rs, -c.n, c]);
    }
    hits.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    return hits.slice(0, 40).map(h => h[2]);
  }

  const coLabel = c => c.kind === 'cdr' ? 'Reported to CDR · ' + c.siteRows.length + ' site' + (c.siteRows.length === 1 ? '' : 's') + ', ' + c.n + ' chemical record' + (c.n === 1 ? '' : 's')
    : 'EPA pesticide registrant' + (c.city ? ', ' + c.city + (c.st ? ', ' + c.st : '') : '') + ' · ' + c.n + ' active product' + (c.n === 1 ? '' : 's');
  let coShown = [];
  function showCoMatches(list) {
    coShown = list;
    matches.innerHTML = list.map((c, i) => '<li><button type="button" data-co="' + i + '"><span class="m-name">' + esc(c.name) + '</span> <span class="m-n">' + esc(coLabel(c)) + '</span></button></li>').join('');
    matches.hidden = list.length === 0;
  }

  const chemName = ci => { const c = IDX[ci]; return c ? (c.aliases[0] || c.name) : ''; };
  function openCo(c) {
    matches.hidden = true;
    let body;
    if (c.kind === 'cdr') {
      const many = c.siteRows.length > 3;
      body = '<p class="cl-id">Parent company in EPA\'s Chemical Data Reporting · ' + c.siteRows.length + ' named site' + (c.siteRows.length === 1 ? '' : 's') + '</p>' +
        c.siteRows.slice().sort((a, b) => (a.st + a.city).localeCompare(b.st + b.city)).map(x =>
          '<details class="cl-cosite"' + (many ? '' : ' open') + '><summary><b>' + esc(x.site) + '</b> <span class="cl-muted">' + esc([x.city, x.st].filter(Boolean).join(', ')) + ' · ' + x.chems.length + ' chemical' + (x.chems.length === 1 ? '' : 's') + '</span></summary>' +
          '<div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Chemical</th><th scope="col">CAS or EPA no.</th><th scope="col">Activity</th></tr></thead><tbody>' +
          x.chems.map(([ci, act]) => '<tr><td><button type="button" class="cl-link" data-id="' + esc(IDX[ci].id) + '">' + esc(chemName(ci)) + '</button>' + (IDX[ci].sole ? ' ' + FLAG : '') + '</td><td>' + esc(IDX[ci].id) + '</td><td>' + esc(act) + '</td></tr>').join('') +
          '</tbody></table></div></details>').join('') +
        '<p class="cl-small">Source: EPA Chemical Data Reporting, ' + esc(META.cycle) + ' cycle. Sites whose company EPA keeps confidential can\'t be searched by company.</p>';
    } else {
      body = '<p class="cl-id">EPA pesticide registrant' + (c.name2 ? ' · ' + esc(c.name2) : '') + (c.city ? ' · ' + esc(c.city + (c.st ? ', ' + c.st : '')) : '') + '</p>' +
        '<p class="cl-note">These are the company\'s registered pesticide products. The address is the registrant\'s office, not a plant. EPA doesn\'t publish which plant makes each product.</p>' +
        '<div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">EPA Reg. No.</th><th scope="col">Product</th></tr></thead><tbody>' +
        c.prods.map(([r, n]) => '<tr><td>' + esc(r) + '</td><td>' + esc(n) + '</td></tr>').join('') + '</tbody></table></div>' +
        '<div id="plant-slot"></div>' +
        '<p class="cl-small">Source: ' + esc(COS.epaSource || 'US EPA pesticide product data') + '.</p>';
    }
    result.innerHTML = '<h2>' + esc(c.name) + '</h2>' + body;
    result.hidden = false;
    if (c.kind === 'epa') loadPest().then(() => {
      const ps = plantsOf(c.ei), slot = $('plant-slot');
      if (slot && ps.length) slot.innerHTML = '<h3>Registered pesticide plants</h3><p>Plants this company has registered with EPA to make pesticides. EPA doesn\'t say which products each one makes.</p>' + plantList(ps);
    }).catch(() => {});
    setTallyChem('Company: ' + c.name);
    if (typeof gtag === 'function') gtag('event', 'company_lookup', { company: c.name });
  }

  async function runCo(push) {
    try { await loadIndex(); await loadCos(); } catch (_) { status.textContent = 'The company list isn\'t loaded yet. Please check back soon.'; return; }
    const list = searchCos(q.value);
    result.hidden = true;
    if (!q.value.trim()) { matches.hidden = true; status.textContent = ''; return; }
    if (push) { try { history.replaceState(null, '', location.pathname + '?co=' + encodeURIComponent(q.value.trim())); } catch (_) {} }
    if (list.length === 0) { matches.hidden = true; status.textContent = 'No company by that name in the CDR or EPA pesticide data. Try part of the name, or * like dow*.'; return; }
    if (list.length === 1) { status.textContent = ''; return openCo(list[0]); }
    status.textContent = list.length + (list.length === 40 ? '+' : '') + ' companies. Pick one:';
    showCoMatches(list);
  }

  function setMode() {
    const co = isCoMode();
    const l = $('q-label');
    if (l) l.textContent = co ? 'Company name' : 'CAS number or chemical name';
    q.placeholder = co ? 'e.g. Lanxess or dow*' : 'e.g. 108-88-3 or toluene';
  }


  // ---- EPA pesticide registrations for a CAS number (lookup/data/pesticides.json) ----
  let PEST = null;
  async function loadPest() {
    if (PEST) return PEST;
    const r = await fetch(BASE + 'pesticides.json');
    if (!r.ok) throw new Error('no pesticides');
    PEST = await r.json();
    return PEST;
  }
  const pctTxt = v => (v >= 10 ? v.toFixed(1) : v >= 1 ? v.toFixed(2) : v.toPrecision(2)).replace(/\.?0+$/, '') + '%';
  const plantsOf = ri => (PEST && PEST.plants && PEST.plants[ri]) || [];
  const plantList = ps => '<ul class="cl-prods">' + ps.map(([est, name, city, st, ctry]) => '<li>' + esc(name || est) + ' <span class="cl-muted">' + esc([city, st, ctry && ctry !== 'USA' ? ctry : ''].filter(Boolean).join(', ')) + ' · EPA Est. No. ' + esc(est) + '</span></li>').join('') + '</ul>';
  function pestHtml(cas) {
    const rows = PEST && PEST.cas[cas];
    if (!rows || !rows.length) return '';
    const by = new Map();
    for (const [pi, pct] of rows) {
      const [reg, name, ri] = PEST.products[pi];
      if (!by.has(ri)) by.set(ri, { ri, r: PEST.registrants[ri], prods: [], top: 0 });
      const g = by.get(ri); g.prods.push([reg, name, pct]); g.top = Math.max(g.top, pct);
    }
    const gs = [...by.values()].sort((a, b) => b.top - a.top || b.prods.length - a.prods.length);
    const tech = gs.filter(g => g.top >= 90).length;
    gs.forEach(g => g.prods.sort((a, b) => b[2] - a[2]));
    return '<section class="cl-pest"><h3>EPA-registered pesticide products</h3>' +
      '<p><b>' + rows.length + '</b> active product' + (rows.length === 1 ? '' : 's') + ' from <b>' + gs.length + '</b> registrant' + (gs.length === 1 ? '' : 's') + ' contain this ingredient' +
      '. Registrants are listed by their strongest registration, the highest share of this ingredient in any of their products' + (tech ? '; <b>' + tech + '</b> hold' + (tech === 1 ? 's' : '') + ' a technical grade (90% or more)' : '') + '.</p>' +
      '<div class="cl-tablewrap"><table class="cl-table"><thead><tr><th scope="col">Registrant</th><th scope="col">Strongest registration</th><th scope="col">Office</th><th scope="col">Products</th><th scope="col">Registered plants</th></tr></thead><tbody>' +
      gs.map(g => '<tr><td>' + esc(g.r[0]) + (g.top >= 90 ? ' <span class="cl-tag">Technical grade</span>' : '') + '</td><td>' + pctTxt(g.top) + '</td><td>' + esc([g.r[1], g.r[2]].filter(Boolean).join(', ')) + '</td><td><details><summary>' + g.prods.length + ' product' + (g.prods.length === 1 ? '' : 's') + '</summary><ul class="cl-prods">' +
        g.prods.map(([reg, name, pct]) => '<li>' + esc(name) + ' <span class="cl-muted">EPA Reg. No. ' + esc(reg) + ' · ' + pctTxt(pct) + '</span></li>').join('') + '</ul></details></td><td>' +
        (plantsOf(g.ri).length ? '<details><summary>' + plantsOf(g.ri).length + ' plant' + (plantsOf(g.ri).length === 1 ? '' : 's') + '</summary>' + plantList(plantsOf(g.ri)) + '</details>' : '<span class="cl-muted">None on file</span>') + '</td></tr>').join('') +
      '</tbody></table></div><p class="cl-small">Source: ' + esc(PEST.source) + (PEST.epaDate ? ', downloaded ' + esc(fmtDate(PEST.epaDate)) : '') + (PEST.plantsSource ? '; ' + esc(PEST.plantsSource) : '') + '. The office is the registrant\'s address. Registered plants are every plant the company has registered with EPA to make pesticides, not just this product, since EPA doesn\'t publish which plant makes each product.</p></section>';
  }
  let PNAMES = null;
  async function loadPestNames() {
    if (PNAMES) return PNAMES;
    const r = await fetch(BASE + 'pestnames.json');
    if (!r.ok) throw new Error('no names');
    const d = await r.json();
    PNAMES = Object.entries(d.names).map(([cas, names]) => ({ cas, names, fields: names.map(norm) }));
    return PNAMES;
  }
  const pestTitle = names => (names.find(n => n.length <= 60) || names.slice().sort((a, b) => a.length - b.length)[0] || '');
  // EPA pesticide names (common, systematic and trade) matching a name search, as extra matches
  function pestNameHits(raw) {
    const s = raw.trim();
    let test;
    if (hasWild(s)) {
      const parts = s.split(/([*?])/).map(p => (p === '*' || p === '?') ? p : norm(p)).join('');
      if (parts.replace(/[*?\s]/g, '').length < 2) return [];
      const re = new RegExp(wildRe(parts, '.*', '.'));
      test = f => re.test(f) ? 2 : -1;
    } else {
      const t = norm(s);
      if (t.length < 2) return [];
      test = f => f === t ? 0 : f.startsWith(t) ? 1 : (' ' + f).includes(' ' + t) ? 2 : -1;
    }
    const out = [];
    for (const p of PNAMES) {
      let best = -1, at = -1;
      p.fields.forEach((f, i) => { const r = test(f); if (r !== -1 && (best === -1 || r < best)) { best = r; at = i; } });
      if (best !== -1) out.push([best, p, p.names[at]]);
    }
    out.sort((a, b) => a[0] - b[0]);
    return out;
  }
  async function addPest(cas) {
    try { await loadPest(); } catch (_) { return; }
    const h = pestHtml(cas), slot = $('pest-slot');
    if (h && slot) slot.innerHTML = h;
  }
  function openPestOnly(cas) {
    matches.hidden = true;
    const nm = PNAMES && (PNAMES.find(p => p.cas === cas) || {}).names;
    result.innerHTML = (nm && nm.length ? '<h2>' + esc(pestTitle(nm)) + '</h2><p class="cl-id">CAS ' + esc(cas) + '</p>' : '<h2>CAS ' + esc(cas) + '</h2>') +
      '<p class="cl-note">This chemical isn\'t in EPA\'s CDR data, which leaves out pesticide and biocide active ingredients made for that use. EPA\'s pesticide office lists these registered products for it.</p>' + pestHtml(cas);
    result.hidden = false;
    setTallyChem(cas);
  }

  async function run(push) {
    if (isCoMode()) return runCo(push);
    try { await loadIndex(); } catch (_) { status.textContent = 'The chemical data isn\'t loaded yet. Please check back soon.'; return; }
    let list = search(q.value);
    result.hidden = true;
    if (!q.value.trim()) { matches.hidden = true; status.textContent = ''; return; }
    if (!lastMiss && !/^[\d\s*?-]+$/.test(q.value.trim()) && !(list.length && list.every(c => c.aliases.some(a => norm(a) === norm(q.value))))) {
      try {
        await loadPestNames();
        const seen = new Set(list.map(c => c.id)), extra = [];
        for (const [rank, p, label] of pestNameHits(q.value)) {
          if (seen.has(p.cas)) continue;
          seen.add(p.cas);
          const inCdr = IDX.find(c => c.id === p.cas);
          extra.push([rank, inCdr || { id: p.cas, name: pestTitle(p.names), aliases: [], mfg: 0, pestOnly: true, label }]);
        }
        if (extra.length) {
          const exact = extra.filter(e => e[0] === 0);
          list = (list.length === 0 && exact.length === 1) ? [exact[0][1]] : list.concat(extra.map(e => e[1])).slice(0, 40);
        }
      } catch (_) {}
    }
    if (list.length === 0) {
      matches.hidden = true; status.textContent = '';
      if (lastMiss && lastMiss.valid) { try { await loadPest(); if (PEST.cas[lastMiss.cas]) return openPestOnly(lastMiss.cas); } catch (_) {} }
      result.innerHTML = missHtml(q.value.trim()); result.hidden = false; setTallyChem(q.value.trim()); return;
    }
    if (list.length === 1) { status.textContent = ''; return open(list[0].id, push); }
    status.textContent = list.length + (list.length === 30 ? '+' : '') + ' matches. Pick one:';
    showMatches(list);
  }

  form.addEventListener('submit', e => { e.preventDefault(); run(true); });
  matches.addEventListener('click', e => {
    const b = e.target.closest('button[data-id]'); if (b) return open(b.dataset.id, true);
    const c = e.target.closest('button[data-co]'); if (c) openCo(coShown[Number(c.dataset.co)]);
  });
  result.addEventListener('click', e => { const b = e.target.closest('button[data-id]'); if (b) { open(b.dataset.id, true); window.scrollTo && window.scrollTo(0, result.offsetTop || 0); } });
  ['mode-chem', 'mode-co'].forEach(id => { const r = $(id); if (r) r.addEventListener('change', () => { setMode(); if (q.value.trim()) run(true); }); });
  q.addEventListener('focus', () => { loadIndex().catch(() => {}); }, { once: true });
  const p = new URLSearchParams(location.search).get('q');
  const pc = new URLSearchParams(location.search).get('co');
  if (pc) { const r = $('mode-co'); if (r) r.checked = true; setMode(); q.value = pc; run(false); }
  else if (p) { q.value = p; run(false); }

  // Free report sign-up: a Tally form (BEByPK). The chemical a visitor opens is passed in as the "cas" hidden field,
  // which pre-fills the "Which raw materials" answer.
  const TALLY = 'https://tally.so/embed/BEByPK?alignLeft=1&hideTitle=1&transparentBackground=1&dynamicHeight=1&utm_source=lookup';
  function setTallyChem(label) {
    const f = $('tally-form');
    if (!f) return;
    const src = TALLY + '&cas=' + encodeURIComponent(label);
    f.dataset.tallySrc = src;
    if (f.src) f.src = src;
    if (window.Tally && typeof Tally.loadEmbeds === 'function') Tally.loadEmbeds();
  }
  window.addEventListener('message', e => {
    if (e.origin === 'https://tally.so' && typeof e.data === 'string' && e.data.includes('Tally.FormSubmitted') && typeof gtag === 'function') gtag('event', 'report_signup');
  });
})();
