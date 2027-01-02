// Shared page shell (fonts, header, source strip, footer) for every page on cacho55.com.
// build_pages.mjs uses it for the static pages and also writes it into the lookup home page and the
// report page after they are copied into dist, so the whole site keeps one look.
const FONTS = '<link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png">' +
  '<meta property="og:image" content="https://cacho55.com/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://cacho55.com/og.png">' +
  '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>' +
  '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">';

const MARK = '<svg class="cl-mark" viewBox="0 0 22 22" aria-hidden="true"><rect x="0.5" y="0.5" width="21" height="21" rx="2" fill="none" stroke="#6fa8e6"/>' +
  '<rect x="5" y="11" width="3" height="6" fill="#6fa8e6"/><rect x="9.5" y="7" width="3" height="10" fill="#9cc3ef"/><rect x="14" y="4.5" width="3" height="12.5" fill="#fff"/></svg>';

const NAV = [['/', 'Lookup', 'lookup'], ['/industries/', 'Industries', 'industries'], ['/reports/', 'Risk reports', 'reports'],
  ['/watch/', 'Watch', 'watch'], ['/explore/', 'Explore', 'explore'], ['/map/', 'Map', 'map'], ['/demo/', 'Live demo', 'demo']];

export function shellHeader({ current = '', source = '' } = {}) {
  return `<header class="cl-top"><div class="cl-top-in">
    <a href="/" class="cl-brand">${MARK}<span><strong>cacho55</strong></span></a>
    <nav class="cl-nav" aria-label="Main">${NAV.map(([h, t, k]) => `<a href="${h}"${k === current ? ' aria-current="page"' : ''}>${t}</a>`).join('')}</nav>
  </div></header>
  ${source ? `<div class="cl-src"><p>${source}</p></div>` : ''}`;
}

export function shellFooter() {
  return `<footer class="cl-foot"><div class="cl-foot-in">
    <div class="cl-foot-cols">
      <nav aria-label="Tools"><b>Tools</b><a href="/">Lookup</a><a href="/industries/">Industries</a><a href="/watch/">Force majeure watch</a><a href="/explore/">Explore</a><a href="/map/">Plant map</a></nav>
      <nav aria-label="Reports"><b>Reports</b><a href="/reports/">Supply risk reports</a><a href="/report/">This month's brief</a><a href="https://dougtomich.beehiiv.com/?utm_source=cacho55" target="_blank" rel="noopener noreferrer">Monthly newsletter</a></nav>
      <nav aria-label="Browse"><b>Browse</b><a href="/chemicals/">Chemicals A to Z</a><a href="/companies/">Companies A to Z</a><a href="/demo/">Live demo</a></nav>
      <nav aria-label="About"><b>About</b><a href="/about/">FAQ and data sources</a><a href="/about/#method">Methodology</a><a href="mailto:doug@tomich.co">Contact</a></nav>
    </div>
    <p class="cl-fineprint">&copy; 2026 cacho55. cacho55 is not affiliated with the US EPA, and does not recommend any supplier.</p>
  </div></footer>`;
}

export const shellFonts = FONTS;

// Swap the old shell in a copied page for the shared one.
export function reshell(html, opts) {
  return html
    .replace(/<link rel="preconnect" href="https:\/\/fonts\.googleapis\.com">\s*<link href="https:\/\/fonts\.googleapis\.com\/css2\?family=Inter[^>]*>/, FONTS)
    .replace(/<header class="cl-top">[\s\S]*?<\/header>/, shellHeader(opts))
    .replace(/<footer class="cl-foot">[\s\S]*?<\/footer>/, shellFooter());
}
