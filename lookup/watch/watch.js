// Force majeure watch page: reads /data/fm/notices.json (written weekly by fm-watch.yml).
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const safeUrl = (u) => (/^https:\/\//.test(u || '') ? u : '#');
const day = (iso) => (iso ? new Date(iso + 'T12:00:00Z').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : '');

let all = [];
function fill(sel, vals) {
  for (const v of [...new Set(vals)].sort()) sel.insertAdjacentHTML('beforeend', `<option>${esc(v)}</option>`);
}
function render() {
  const k = $('w-kind').value, c = $('w-co').value;
  const rows = all.filter((n) => (!k || n.kind === k) && (!c || n.co === c));
  $('w-tbl').innerHTML = rows.length
    ? '<tr><th>First seen</th><th>Company</th><th>Kind</th><th>Plant named</th><th>Source</th></tr>' +
      rows.map((n) => `<tr><td>${n.baseline ? 'Already posted when the watch began' : esc(day(n.firstSeen))}</td><td>${esc(n.co)}</td><td class="wt-kind">${esc(n.kind)}</td><td>${esc((n.plants || []).join('; ') || 'Not named')}</td><td><a href="${esc(safeUrl(n.url))}" rel="nofollow noopener" target="_blank">Company news</a></td></tr>`).join('')
    : '<tr><td>No notices match yet.</td></tr>';
}
fetch('/data/fm/notices.json').then((r) => r.json()).then((d) => {
  all = d.notices || [];
  fill($('w-kind'), all.map((n) => n.kind));
  fill($('w-co'), all.map((n) => n.co));
  const fresh = all.filter((n) => !n.baseline).length;
  $('w-status').textContent = d.updated ? `Last checked ${day(d.updated)}. ${fresh} new since the watch began on ${day(d.started || d.updated)}; ${all.length - fresh} older notices were already posted then.` : 'The first weekly check has not run yet.';
  render();
}).catch(() => { $('w-status').textContent = 'Could not load the watch list.'; });
$('w-kind').addEventListener('change', render);
$('w-co').addEventListener('change', render);
