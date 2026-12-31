// Explore page: loads the master table (lookup/data/master/core.json, built by tools/build_master.py)
// and lets the reader filter and pivot it in the browser. TRI-only rows load on demand.
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const nf = (n) => n.toLocaleString('en-US');
const CC = { US: 'United States', CA: 'Canada', MX: 'Mexico', AR: 'Argentina', CL: 'Chile', TT: 'Trinidad and Tobago', NZ: 'New Zealand', EG: 'Egypt', ZZ: 'Not stated', '': 'Not stated' };
const DEFAULT_ROLES = [0, 1, 2, 3, 7]; // Makes, Makes and imports, Makes (company page), Sells (catalog), Reported, activity withheld

let D = null, TRI = null, triLoading = null, syn = null;
const st = { cas: '', co: '', ind: '', cc: '', st: '', roles: new Set(DEFAULT_ROLES), by: 'co' };

function readUrl() {
  const p = new URLSearchParams(location.search);
  st.cas = p.get('cas') || ''; st.co = p.get('co') || ''; st.ind = p.get('ind') || ''; st.cc = p.get('cc') || ''; st.st = p.get('st') || '';
  st.by = p.get('by') || 'co';
  if (p.get('roles') !== null) st.roles = new Set(p.get('roles').split(',').filter(Boolean).map(Number));
}
function writeUrl() {
  const p = new URLSearchParams();
  for (const k of ['cas', 'co', 'ind', 'cc', 'st']) if (st[k]) p.set(k, st[k]);
  if (st.by !== 'co') p.set('by', st.by);
  const r = [...st.roles].sort((a, b) => a - b).join(',');
  if (r !== DEFAULT_ROLES.join(',')) p.set('roles', r);
  history.replaceState(null, '', p.toString() ? `?${p}` : location.pathname);
}

async function load() {
  const res = await fetch('/data/master/core.json');
  D = await res.json();
  D.casIx = new Map(D.chem.map((c, i) => [c[0], i]));
  D.indSet = D.chem.map((c) => new Set(c[2]));
  // add each company row's category to its chemical's industries
  for (const r of D.rows) if (r[6] >= 0) for (const x of (D.ext[r[6]][1] || '').split(';')) {
    const i = D.meta.industries.indexOf(x.trim()); if (i >= 0) D.indSet[r[0]].add(i);
  }
  fetch('/data/index.json').then((r) => r.json()).then((ix) => { syn = new Map(ix.chems.map((c) => [c[0], [...(c[5] || []), ...(c[8] || [])].join(' | ')])); }).catch(() => {});
}
function loadTri() {
  if (TRI || triLoading) return triLoading;
  triLoading = fetch('/data/master/tri.json').then((r) => r.json()).then((t) => { TRI = t.rows; render(); });
  return triLoading;
}

function setupControls() {
  const ind = $('#f-ind');
  D.meta.industries.forEach((n, i) => ind.insertAdjacentHTML('beforeend', `<option value="${i}">${esc(n)}</option>`));
  const roles = $('#f-roles');
  D.meta.roles.forEach((n, i) => roles.insertAdjacentHTML('beforeend', `<label><input type="checkbox" value="${i}"> ${esc(n)}</label>`));
  roles.addEventListener('change', (e) => {
    const v = Number(e.target.value);
    e.target.checked ? st.roles.add(v) : st.roles.delete(v);
    if (v === D.meta.roles.indexOf('Handles or releases (TRI)') && e.target.checked) loadTri();
    render();
  });
  const ccs = new Set(D.pl.map((p) => p[3]));
  [...ccs].sort((a, b) => (CC[a] || a).localeCompare(CC[b] || b)).forEach((c) => $('#f-cc').insertAdjacentHTML('beforeend', `<option value="${esc(c)}">${esc(CC[c] || c)}</option>`));
  const sts = new Set(D.pl.map((p) => p[2]).filter(Boolean));
  [...sts].sort().forEach((s) => $('#f-st').insertAdjacentHTML('beforeend', `<option value="${esc(s)}">${esc(s)}</option>`));
  for (const [id, k] of [['#f-ind', 'ind'], ['#f-cc', 'cc'], ['#f-st', 'st'], ['#p-by', 'by']]) $(id).addEventListener('change', (e) => { st[k] = e.target.value; render(); });
  let t; $('#f-co').addEventListener('input', (e) => { clearTimeout(t); t = setTimeout(() => { st.co = e.target.value.trim(); render(); }, 200); });
  $('#f-clear').addEventListener('click', () => { Object.assign(st, { cas: '', co: '', ind: '', cc: '', st: '' }); st.roles = new Set(DEFAULT_ROLES); syncControls(); render(); });
  $('#r-csv').addEventListener('click', downloadCsv);
  setupSearch();
}
function syncControls() {
  $('#f-chem').value = st.cas ? `${D.chem[D.casIx.get(st.cas)]?.[1] || ''} (${st.cas})` : '';
  $('#f-co').value = st.co; $('#f-ind').value = st.ind; $('#f-cc').value = st.cc; $('#f-st').value = st.st; $('#p-by').value = st.by;
  document.querySelectorAll('#f-roles input').forEach((c) => { c.checked = st.roles.has(Number(c.value)); });
  if (st.roles.has(D.meta.roles.indexOf('Handles or releases (TRI)'))) loadTri();
}

function setupSearch() {
  const inp = $('#f-chem'), ul = $('#f-sug');
  let hits = [], on = -1;
  const pick = (i) => { st.cas = D.chem[i][0]; ul.hidden = true; syncControls(); render(); };
  inp.addEventListener('input', () => {
    const q = inp.value.trim().toLowerCase();
    if (!q) { ul.hidden = true; if (st.cas) { st.cas = ''; render(); } return; }
    const re = new RegExp('^' + q.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*'));
    const wild = q.includes('*');
    hits = [];
    for (let i = 0; i < D.chem.length && hits.length < 40; i++) {
      const [cas, name] = D.chem[i];
      const n = name.toLowerCase(), s = (syn?.get(cas) || '').toLowerCase();
      if (cas.startsWith(q) || (wild ? re.test(n) || s.split(' | ').some((x) => re.test(x)) : n.includes(q) || s.includes(q))) hits.push(i);
    }
    hits.sort((a, b) => (D.chem[a][1].toLowerCase().startsWith(q) ? 0 : 1) - (D.chem[b][1].toLowerCase().startsWith(q) ? 0 : 1));
    on = -1;
    ul.innerHTML = hits.slice(0, 25).map((i, k) => `<li data-i="${i}">${esc(D.chem[i][1])} <span class="ex-note">${esc(D.chem[i][0])}</span></li>`).join('') || '<li>No match</li>';
    ul.hidden = false;
  });
  ul.addEventListener('mousedown', (e) => { const li = e.target.closest('li[data-i]'); if (li) pick(Number(li.dataset.i)); });
  inp.addEventListener('keydown', (e) => {
    const lis = ul.querySelectorAll('li[data-i]');
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); on = Math.max(0, Math.min(lis.length - 1, on + (e.key === 'ArrowDown' ? 1 : -1))); lis.forEach((l, k) => l.classList.toggle('on', k === on)); }
    if (e.key === 'Enter' && lis.length) { e.preventDefault(); pick(Number(lis[Math.max(on, 0)].dataset.i)); }
    if (e.key === 'Escape') ul.hidden = true;
  });
  inp.addEventListener('blur', () => setTimeout(() => { ul.hidden = true; }, 150));
}

function filtered() {
  const ci = st.cas ? D.casIx.get(st.cas) : -1;
  const ind = st.ind === '' ? -1 : Number(st.ind);
  const co = st.co.toLowerCase();
  const out = [];
  const scan = (rows) => {
    for (const r of rows) {
      if (ci >= 0 && r[0] !== ci) continue;
      if (!st.roles.has(r[3])) continue;
      const p = D.pl[r[2]];
      if (st.cc && p[3] !== st.cc) continue;
      if (st.st && p[2] !== st.st) continue;
      if (ind >= 0 && !D.indSet[r[0]].has(ind)) continue;
      if (co && !D.co[r[1]].toLowerCase().includes(co) && !p[0].toLowerCase().includes(co)) continue;
      out.push(r);
    }
  };
  scan(D.rows);
  if (TRI && st.roles.has(D.meta.roles.indexOf('Handles or releases (TRI)'))) scan(TRI);
  return out;
}

function chemPanel() {
  const el = $('#ex-chem');
  if (!st.cas || !D.casIx.has(st.cas)) { el.hidden = true; return; }
  const i = D.casIx.get(st.cas), c = D.chem[i];
  const trades = new Set(), descs = new Set();
  for (const r of D.rows) if (r[0] === i && r[6] >= 0) { const e = D.ext[r[6]]; e[0] && trades.add(e[0]); e[2] && descs.add(e[2]); }
  const inds = [...D.indSet[i]].map((k) => D.meta.industries[k]);
  el.hidden = false;
  el.innerHTML = `<h2>${esc(c[1])} <span class="ex-note">CAS ${esc(c[0])}</span></h2>
    ${descs.size ? `<p style="margin:.2rem 0 .6rem">${esc([...descs][0])}</p>` : ''}
    <p class="ex-note" style="margin:0">Industries that use it${inds.length ? '' : ': not tagged yet'}</p>
    <div class="ex-chips">${inds.map((n) => `<span class="ex-chip">${esc(n)}</span>`).join('')}</div>
    ${trades.size ? `<p class="ex-note" style="margin:.7rem 0 0">Trade names</p><div class="ex-chips">${[...trades].map((t) => `<span class="ex-chip">${esc(t)}</span>`).join('')}</div>` : ''}
    <p style="margin:.7rem 0 0"><a href="/chemical/${encodeURIComponent(c[0])}/">Full EPA page for ${esc(c[1])} &rarr;</a></p>`;
}

function keyOf(r, by) {
  const p = D.pl[r[2]];
  if (by === 'co') return [D.co[r[1]]];
  if (by === 'chem') return [D.chem[r[0]][0]];
  if (by === 'st') return [p[2] || 'Not stated'];
  if (by === 'cc') return [CC[p[3]] || p[3]];
  if (by === 'role') return [D.meta.roles[r[3]]];
  if (by === 'ind') { const s = [...D.indSet[r[0]]]; return s.length ? s.map((k) => D.meta.industries[k]) : ['Not tagged yet']; }
}
function render() {
  if (!D) return;
  writeUrl(); chemPanel();
  const rows = filtered();
  const plants = new Set(), cos = new Set(), chems = new Set();
  for (const r of rows) { const p = D.pl[r[2]]; if (!p[0].startsWith('Site withheld') && !p[0].startsWith('Registrant') && p[0] !== 'Plant not stated') plants.add(r[2]); cos.add(r[1]); chems.add(r[0]); }
  $('#ex-cards').innerHTML = [[rows.length, 'rows'], [plants.size, 'named plants'], [cos.size, 'companies'], [chems.size, 'chemicals']]
    .map(([n, l]) => `<div class="ex-card"><b>${nf(n)}</b><span>${l}</span></div>`).join('');
  $('#ex-status').textContent = `Master table: ${nf(D.meta.counts.rows)} rows from ${D.meta.sources.join(', ')}. Built ${D.meta.built}.${TRI === null && triLoading ? ' Loading TRI sites…' : ''}`;
  // pivot
  const g = new Map();
  for (const r of rows) for (const k of keyOf(r, st.by)) {
    let o = g.get(k); if (!o) g.set(k, o = { n: 0, pl: new Set(), co: new Set(), ch: new Set() });
    o.n++; o.pl.add(r[2]); o.co.add(r[1]); o.ch.add(r[0]);
  }
  const lab = { co: 'Company', chem: 'Chemical', st: 'State or region', cc: 'Country', ind: 'Industry', role: 'Role' }[st.by];
  const top = [...g.entries()].sort((a, b) => b[1].pl.size - a[1].pl.size || b[1].n - a[1].n).slice(0, 300);
  $('#p-tbl').innerHTML = `<thead><tr><th>${lab}</th><th class="n">Plants</th><th class="n">Companies</th><th class="n">Chemicals</th><th class="n">Rows</th></tr></thead><tbody>` +
    top.map(([k, o]) => `<tr class="click" data-k="${esc(k)}"><td>${esc(st.by === 'chem' ? `${D.chem[D.casIx.get(k)][1]} (${k})` : k)}</td><td class="n">${nf(o.pl.size)}</td><td class="n">${nf(o.co.size)}</td><td class="n">${nf(o.ch.size)}</td><td class="n">${nf(o.n)}</td></tr>`).join('') +
    (g.size > 300 ? `<tr><td colspan="5" class="ex-note">${nf(g.size - 300)} more groups. Narrow the filters to see them.</td></tr>` : '') + '</tbody>';
  // rows
  const sorted = rows.slice().sort((a, b) => a[3] - b[3] || D.co[a[1]].localeCompare(D.co[b[1]]));
  $('#r-count').textContent = `${nf(rows.length)} rows`;
  $('#r-tbl').innerHTML = '<thead><tr><th>Chemical</th><th>Company</th><th>Plant</th><th>City</th><th>State</th><th>Country</th><th>Role</th><th>Volume</th><th>Trade name</th><th>Source</th></tr></thead><tbody>' +
    sorted.slice(0, 500).map((r) => {
      const p = D.pl[r[2]], c = D.chem[r[0]], e = r[6] >= 0 ? D.ext[r[6]] : null;
      const src = D.meta.sources.filter((_, k) => r[4] & (1 << k)).join('; ');
      const link = e && e[3] ? `<a href="${esc(e[3])}" rel="nofollow noopener" target="_blank">${esc(src)}</a>` : `<a href="/chemical/${encodeURIComponent(c[0])}/">${esc(src)}</a>`;
      return `<tr><td>${esc(c[1])}<br><span class="ex-note">${esc(c[0])}</span></td><td>${esc(D.co[r[1]])}</td><td>${esc(p[0])}</td><td>${esc(p[1])}</td><td>${esc(p[2])}</td><td>${esc(CC[p[3]] || p[3])}</td><td>${esc(D.meta.roles[r[3]])}</td><td>${esc(D.vol[r[5]])}</td><td>${esc(e ? e[0] : '')}</td><td>${link}</td></tr>`;
    }).join('') + '</tbody>';
}

$('#p-tbl')?.addEventListener('click', (e) => {
  const tr = e.target.closest('tr[data-k]'); if (!tr) return;
  const k = tr.dataset.k;
  if (st.by === 'co') st.co = k;
  else if (st.by === 'chem') st.cas = k;
  else if (st.by === 'st') st.st = k === 'Not stated' ? '' : k;
  else if (st.by === 'cc') st.cc = Object.keys(CC).find((c) => CC[c] === k) ?? k;
  else if (st.by === 'ind') st.ind = String(D.meta.industries.indexOf(k));
  else if (st.by === 'role') st.roles = new Set([D.meta.roles.indexOf(k)]);
  syncControls(); render();
});

function downloadCsv() {
  const q = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
  const lines = [['Chemical', 'CAS', 'Company', 'Plant', 'City', 'State or region', 'Country', 'Role', 'Volume', 'Trade name', 'Category', 'End-use industries', 'Description', 'Sources', 'Source link'].map(q).join(',')];
  for (const r of filtered()) {
    const p = D.pl[r[2]], c = D.chem[r[0]], e = r[6] >= 0 ? D.ext[r[6]] : ['', '', '', '', '', '', ''];
    lines.push([c[1], c[0], D.co[r[1]], p[0], p[1], p[2], CC[p[3]] || p[3], D.meta.roles[r[3]], D.vol[r[5]], e[0], e[1],
      [...D.indSet[r[0]]].map((k) => D.meta.industries[k]).join('; '), e[2], D.meta.sources.filter((_, k) => r[4] & (1 << k)).join('; '), e[3]].map(q).join(','));
  }
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob(['\ufeff' + lines.join('\r\n')], { type: 'text/csv' }));
  a.download = `cacho55-master${st.cas ? '-' + st.cas : ''}.csv`;
  a.click();
}

readUrl();
load().then(() => { setupControls(); syncControls(); render(); })
  .catch((err) => { $('#ex-status').textContent = 'Could not load the master table. Please refresh.'; console.error(err); });
