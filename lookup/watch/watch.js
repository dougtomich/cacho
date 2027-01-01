// Force majeure watch page: reads /data/fm/notices.json (written weekly by fm-watch.yml).
// Each notice shows the date the company posted it, newest first, split into the last 90 days and earlier.
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const safeUrl = (u) => (/^https:\/\//.test(u || '') ? u : '#');
const day = (iso) => (iso ? new Date(iso + 'T12:00:00Z').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : '');
const RECENT_DAYS = 90;

let all = [];
function fill(sel, vals) {
  for (const v of [...new Set(vals)].sort()) sel.insertAdjacentHTML('beforeend', `<option>${esc(v)}</option>`);
}
function postedLabel(n) {
  if (n.posted) return esc(day(n.posted));
  if (!('posted' in n)) return 'Date being checked';
  return 'Date not stated';
}
function table(rows, empty) {
  return rows.length
    ? '<tr><th>Posted</th><th>Company</th><th>Kind</th><th>Plant named</th><th>Source</th></tr>' +
      rows.map((n) => `<tr><td>${postedLabel(n)}</td><td>${esc(n.co)}</td><td class="wt-kind">${esc(n.kind)}</td><td>${esc((n.plants || []).join('; ') || 'Not named')}</td><td><a href="${esc(safeUrl(n.url))}" rel="nofollow noopener" target="_blank">Company news</a></td></tr>`).join('')
    : `<tr><td>${empty}</td></tr>`;
}
function render() {
  const k = $('w-kind').value, c = $('w-co').value;
  const cutoff = new Date(Date.now() - RECENT_DAYS * 864e5).toISOString().slice(0, 10);
  const rows = all.filter((n) => (!k || n.kind === k) && (!c || n.co === c))
    .sort((a, b) => (b.posted || '0000').localeCompare(a.posted || '0000') || (b.firstSeen || '').localeCompare(a.firstSeen || ''));
  const recent = rows.filter((n) => n.posted && n.posted >= cutoff);
  const earlier = rows.filter((n) => !(n.posted && n.posted >= cutoff));
  $('w-recent').innerHTML = table(recent, 'No notices posted in the last 90 days.');
  $('w-earlier').innerHTML = table(earlier, 'No earlier notices.');
}
fetch('/data/fm/notices.json').then((r) => r.json()).then((d) => {
  all = d.notices || [];
  fill($('w-kind'), all.map((n) => n.kind));
  fill($('w-co'), all.map((n) => n.co));
  $('w-status').textContent = d.updated ? `Last checked ${day(d.updated)}.` : 'The first weekly check has not run yet.';
  render();
}).catch(() => { $('w-status').textContent = 'Could not load the watch list.'; });
$('w-kind').addEventListener('change', render);
$('w-co').addEventListener('change', render);
