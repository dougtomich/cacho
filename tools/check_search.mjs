// Checks chemical name search, * wildcards included, by running lookup/app.js in a fake page.
// Usage: node tools/check_search.mjs [site dir, default dist]   (exits 1 if a check fails)
// Run it after `npm run build`. Name search is the main way into cacho55, so every data change
// must keep these passing; add a check when a new source brings new names.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm';
const dir = path.resolve(process.argv[2] || 'dist');
const els = {};
const el = id => els[id] || (els[id] = { id, value: '', innerHTML: '', textContent: '', hidden: true, checked: false, dataset: {}, listeners: {}, addEventListener(t, f) { this.listeners[t] = f; } });
const ctx = { document: { getElementById: el }, location: { search: '' }, window: { addEventListener() {} }, URLSearchParams, console, setTimeout,
  history: { pushState() {}, replaceState() {} },
  fetch: async u => { const f = path.join(dir, u.replace(/^\//, '')); return fs.existsSync(f) ? { ok: true, json: async () => JSON.parse(fs.readFileSync(f, 'utf8')) } : { ok: false }; } };
vm.runInNewContext(fs.readFileSync(path.join(dir, 'app.js'), 'utf8'), ctx);

async function look(qv) {
  el('q').value = qv; el('result').innerHTML = ''; el('matches').innerHTML = ''; el('status').textContent = '';
  await el('search-form').listeners.submit({ preventDefault() {} });
  await new Promise(r => setTimeout(r, 30));
  const ids = [...el('matches').innerHTML.matchAll(/data-id="([^"]+)"/g)].map(m => m[1]);
  const opened = (el('result').innerHTML.match(/<h2>(.*?)<\/h2>/) || [])[1] || '';
  return { ids, opened };
}

// [query, CAS that must be the first match or the page that opens]
const CHECKS = [
  ['toluene', '108-88-3'], ['Toluene', '108-88-3'], ['tolu*', '108-88-3'],
  ['methyl benzene', '108-88-3'], ['benzene methyl', '108-88-3'], ['benz* methyl*', '108-88-3'],
  ['ethylene glycol', '107-21-1'], ['glycol ethylene', '107-21-1'], ['*glycol*', '107-21-1'],
  ['isothiaz*', '2682-20-4'], ['2682-*', '2682-20-4'], ['108-88-3', '108-88-3'],
  ['caustic soda', '1310-73-2'], ['bleach', '7681-52-9'], ['PVC', '9002-86-2'], ['propylene oxide', '75-56-9'], ['vinyl chloride monomer', '75-01-4'],
  ['triethylaluminum', '97-93-8'], ['TEAL', '97-93-8'], ['trigonox 23', '26748-41-4'], ['monochloroacetic acid', '79-11-8'], ['laurox', '105-74-8'],
  ['dicumyl peroxide', '80-43-3'], ['MEKP', '1338-23-4'], ['GLDA', '51981-21-6'],
  ['trigonox 301', '24748-23-0'], ['cumene hydroperoxide', '80-15-9'],
  ['sodium hydrox*', '1310-73-2'],
  ['butyl cellosolve', '111-76-2'], ['MEA', '141-43-5'], ['acrylic acid', '79-10-7'], ['dowanol pm', '107-98-2'],
  ['neopentyl glycol', '126-30-7'], ['NMP', '872-50-4'], ['polythf', '25190-06-1'], ['stearyl methacrylate', '32360-05-7'],
  ['MTBE', '1634-04-4'], ['tertiary butyl alcohol', '75-65-0'], ['styrene monomer', '100-42-5'],
  ['piperylene', '504-60-9'], ['isoprene', '78-79-5'], ['1-decene', '872-05-9'], ['cumene', '98-82-8'], ['petcoke', '64741-79-3'],
  ['tert-butyl mercaptan', '75-66-1'], ['DMDS', '624-92-0'], ['paraxylene', '106-42-3'], ['butyl rubber', '9010-85-9'], ['cetyl alcohol', '36653-82-4'], ['linear alkylbenzene', '67774-74-7'], ['n-tridecane', '629-50-5'],
  ['acrylonitrile', '107-13-1'], ['acetone cyanohydrin', '75-86-5'], ['maleic anhydride', '108-31-6'], ['polystyrene', '9003-53-6'],
  ['vinyl chloride', '75-01-4'], ['ethyl mercaptan', '75-08-1'], ['adiponitrile', '111-69-3'], ['carbon disulfide', '75-15-0'],
  ['ethylene dichloride', '107-06-2'], ['muriatic acid', '7647-01-0'], ['butyraldehyde', '123-72-8'], ['pelargonic acid', '112-05-0'],
  ['versene 100', '64-02-8'], ['primene 81-r', '68955-53-3'], ['caprolactam', '105-60-2'], ['n-vinylpyrrolidone', '88-12-0'], ['propylheptanol', '10042-59-8'], ['armeen t', '61790-33-8'], ['tallow amine', '61790-33-8'], ['kynar', '24937-79-9'], ['acl 90', '87-90-1'], ['dicamba', '1918-00-9'], ['revysol', '1417782-03-6'], ['nadic methyl anhydride', '25134-21-8'], ['ethylidene norbornene', '16219-75-3'], ['hdi', '822-06-0'], ['ipdi', '4098-71-9'], ['cyanuric acid', '108-80-5'], ['sodium chlorite', '7758-19-2'], ['pvdf', '24937-79-9'], ['sodium chlorate', '7775-09-9'], ['caustic potash', '1310-58-3'], ['acid acetic', '64-19-7'], ['glycer?n', '56-81-5'],
];
// Misspelled names: the "did you mean" list must offer this CAS first.
const TYPOS = [['tolune', '108-88-3'], ['ethylene glycl', '107-21-1'], ['sodium hydroxde', '1310-73-2'], ['glyserin', '56-81-5']];
let fail = 0;
const titleOf = cas => { const r = JSON.parse(fs.readFileSync(path.join(dir, 'data/index.json'), 'utf8')).chems.find(x => x[0] === cas); return r ? (r[5] && r[5][0]) || r[1] : cas; };
for (const [qv, cas] of CHECKS) {
  const { ids, opened } = await look(qv);
  const ok = ids.length ? ids[0] === cas : opened.replace(/&#39;/g, "'") === titleOf(cas);
  if (!ok) fail++;
  console.log((ok ? 'ok   ' : 'FAIL ') + JSON.stringify(qv) + ' -> ' + (ids.length ? ids.slice(0, 3).join(', ') : 'opened ' + opened));
}
for (const [qv, cas] of TYPOS) {
  const { ids, opened } = await look(qv);
  const sug = [...el('result').innerHTML.matchAll(/data-id="([^"]+)"/g)].map(m => m[1]);
  const ok = !ids.length && /Did you mean/.test(el('result').innerHTML) && sug[0] === cas;
  if (!ok) fail++;
  console.log((ok ? 'ok   ' : 'FAIL ') + JSON.stringify(qv) + ' -> did you mean ' + sug.slice(0, 3).join(', ') + (ids.length ? ' (matched ' + ids[0] + ')' : opened && !sug.length ? ' (opened ' + opened + ')' : ''));
}
const total = CHECKS.length + TYPOS.length;
console.log(fail ? fail + ' search check(s) failed' : 'all ' + total + ' search checks passed');
process.exit(fail ? 1 : 0);
