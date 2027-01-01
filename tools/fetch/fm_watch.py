#!/usr/bin/env python3
"""Force majeure watch (runs in GitHub Actions, fm-watch.yml). For each company in
data/fm/sources.json it reads the headlines linked from the company's own news or press page and
flags the ones that point to a force majeure, outage or shutdown, plant closure, restart or plant
incident. It keeps only facts: company, kind of notice, the date the company posted it (read from the
notice page's own date markup, or "not stated"), date first seen, the plant named (matched to the
company's plants in our master table) and the link. No page text is copied.
Writes lookup/data/fm/notices.json (merged with earlier runs, one entry per link) and
data/fm/last-run.md (which sources worked).
"""
import datetime as dt, html, json, pathlib, re, sys, time, urllib.parse, urllib.request
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[2]
UA = "Mozilla/5.0 (compatible; cacho55-watch; +https://cacho55.com/watch/)"
KINDS = [  # order matters: the first match names the kind shown on the page
    ("Force majeure lifted", re.compile(r"\b(lift(s|ed|ing)?|end(s|ed)?|withdr[ae]w\w*)\b.{0,40}force majeure|force majeure.{0,40}\b(lifted|ended|withdrawn)\b", re.I)),
    ("Force majeure", re.compile(r"force majeure", re.I)),
    ("Plant closure", re.compile(r"\b(clos(e|es|ing|ure)|permanent(ly)?\s+(shut|clos)\w*|shutter\w*|decommission\w*|exit(s|ing)?)\b.{0,40}\b(plants?|sites?|facility|facilities|units?|operations|complex|assets?|refinery|cracker|mill|lines?)\b|\b(plant|site|facility|unit|refinery|cracker)\b.{0,30}\b(closure|to close|will close)\b", re.I)),
    ("Outage or shutdown", re.compile(r"\b(outage|shut\s?-?down|shut-in|unplanned|curtail\w*|idl(e|ed|ing)|halt(s|ed)?|suspend\w*)\b", re.I)),
    ("Restart", re.compile(r"\b(restart\w*|resum(e|es|ed|ption)|back online|return(s|ed)? to (service|operation))\b", re.I)),
    ("Plant incident", re.compile(r"\b(fire|explosion|blast|leak|evacuat\w*|shelter[- ]in[- ]place)\b", re.I)),
]
NOT_EVENT = re.compile(r"\b(construction|expansion|brownfield|project|acquisition|acquires|results|earnings|dividend|webcast|conference call)\b", re.I)

MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"], 1)}
DATE_META = re.compile(r'<meta[^>]+(?:property|name|itemprop)=["\'](?:article:published_time|og:published_time|datePublished|date|pubdate|publishdate|dc\.date|dcterms\.date|parsely-pub-date)["\'][^>]*>', re.I)
ISO = re.compile(r"(20\d\d)-(\d\d)-(\d\d)")
TEXT_DATE = re.compile(r"\b(?:(\d{1,2})\s+(%s)|(%s)\.?\s+(\d{1,2}),?)\s+(20\d\d)\b" % ("|".join(MONTHS), "|".join(MONTHS)), re.I)

def _ok(y, m, d):
    try:
        v = dt.date(int(y), int(m), int(d))
    except ValueError:
        return None
    return v.isoformat() if dt.date(2000, 1, 1) <= v <= dt.date.today() else None

def posted_date(page):
    """The date the notice page says it was published, from its own markup; None when not stated."""
    for m in DATE_META.finditer(page):
        c = re.search(r'content=["\']([^"\']+)', m.group(0), re.I)
        iso = c and ISO.search(c.group(1))
        if iso and _ok(*iso.groups()): return _ok(*iso.groups())
    m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', page)
    iso = m and ISO.search(m.group(1))
    if iso and _ok(*iso.groups()): return _ok(*iso.groups())
    m = re.search(r"<time[^>]+datetime=[\"']([^\"']+)", page, re.I)
    iso = m and ISO.search(m.group(1))
    if iso and _ok(*iso.groups()): return _ok(*iso.groups())
    h1 = re.search(r"<h1\b", page, re.I)
    if h1:
        text = re.sub(r"<[^>]+>", " ", page[h1.start():h1.start() + 6000])
        m = TEXT_DATE.search(text)
        if m:
            d1, mo1, mo2, d2, y = m.groups()
            return _ok(y, MONTHS[(mo1 or mo2).lower()], d1 or d2)
    return None

URL_DATE = [re.compile(r"(20\d\d)[_/-]?(\d\d)(\d\d)(?!\d)"), re.compile(r"/e(\d\d)(\d\d)(\d\d)(?:\.html)?$")]
BACKFILL_FROM = "2024-01-01"  # the one-time look back covers notices posted from this date on

def url_date(u):
    """A full date written into the notice's own address (like 2024_0404 or 20241029), used only when the page states none."""
    path = urllib.parse.urlsplit(u).path
    for m in URL_DATE[0].finditer(path):
        if _ok(*m.groups()): return _ok(*m.groups())
    m = URL_DATE[1].search(path)
    return _ok("20" + m.group(1), m.group(2), m.group(3)) if m else None

def merge_seed(known, today):
    """Adds the one-time look back (data/fm/seed.json): links to each company's own notice pages."""
    f = ROOT / "data/fm/seed.json"
    if not f.exists(): return 0
    added = 0
    for s in json.loads(f.read_text())["notices"]:
        u = s["url"]
        if not u.startswith("https://"): continue
        if u in known:
            known[u]["backfill"] = True
            if s.get("posted"): known[u]["posted"] = s["posted"]
            continue
        known[u] = {"co": s["co"], "kind": s["kind"], "firstSeen": today, "lastSeen": today, "plants": [s["place"]] if s.get("place") else [], "url": u, "source": "backfill", "baseline": False, "backfill": True}
        if s.get("posted"): known[u]["posted"] = s["posted"]  # date read from the notice page by hand
        added += 1
    return added

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.out, self._href, self._txt = [], None, []
    def handle_starttag(self, tag, a):
        if tag == "a":
            self._href = dict(a).get("href"); self._txt = []
    def handle_data(self, d):
        if self._href is not None: self._txt.append(d)
    def handle_endtag(self, tag):
        if tag == "a" and self._href is not None:
            self.out.append((self._href, re.sub(r"\s+", " ", "".join(self._txt)).strip())); self._href = None

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.geturl(), r.read(3_000_000).decode("utf-8", "replace")

def links(base, page):
    p = Links()
    try: p.feed(page)
    except Exception: pass
    seen, out = set(), []
    for href, txt in p.out:
        if not href or href.startswith(("#", "mailto:", "javascript:", "tel:")): continue
        u = urllib.parse.urljoin(base, html.unescape(href)).split("#")[0]
        if u in seen or not u.startswith("https://"): continue
        seen.add(u); out.append((u, txt))
    return out

def site(u):
    h = urllib.parse.urlsplit(u).netloc.lower().split(":")[0]
    parts = h.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else h

def find_news(home, page):
    best = None
    for u, t in links(home, page):
        if site(u) != site(home): continue
        path = urllib.parse.urlsplit(u).path.lower()
        score = (3 if re.search(r"news|press", t, re.I) else 0) + (2 if re.search(r"/(news|press|newsroom|media)", path) else 0)
        if score and (best is None or score > best[0] or (score == best[0] and len(path) < len(urllib.parse.urlsplit(best[1]).path))):
            best = (score, u)
    return best[1] if best else None

def plants_by_company():
    core = json.loads((ROOT / "lookup/data/master/core.json").read_text())
    cos, pls = core["co"], core["pl"]
    out = {}
    for r in core["rows"]:
        name = cos[r[1]]
        nm, city, st = (pls[r[2]] + ["", "", ""])[:3]
        if city:
            out.setdefault(name, set()).add((nm, city, st))
    return out

def main():
    seed_only = "--seed-only" in sys.argv  # local run: add the look back, fetch nothing
    src = json.loads((ROOT / "data/fm/sources.json").read_text())["companies"]
    nf = ROOT / "lookup/data/fm/notices.json"
    prev = json.loads(nf.read_text()) if nf.exists() else {"notices": []}
    known = {n["url"]: n for n in prev.get("notices", [])}
    baseline = not prev.get("updated")  # first run: what is already on the pages is the starting point, not news
    try: plants = plants_by_company()
    except Exception as e: print("master table not read:", e); plants = {}
    today = dt.date.today().isoformat()
    log, new = [], 0
    seeded = merge_seed(known, today)
    if seeded: log.append(f"- look back: added {seeded} notices from company press releases")
    for c in ([] if seed_only else src):
        co = c["co"]
        try:
            news = c.get("news")
            if not news:
                base, page = fetch(c["home"]); news = find_news(base, page)
                if not news: log.append(f"- {co}: no news page found on {c['home']}"); continue
            base, page = fetch(news)
            ls = [(u, t) for u, t in links(base, page) if site(u) == site(c["home"]) and len(t) > 25]
            hits = 0
            for u, t in ls:
                kind = next((k for k, rx in KINDS if rx.search(t)), None)
                if not kind or (kind in ("Restart", "Outage or shutdown", "Plant closure") and NOT_EVENT.search(t)): continue
                hits += 1
                pl = sorted({f"{nm.title()}, {city}, {st}" for nm, city, st in plants.get(co, ()) if len(city) > 3 and re.search(r"\b" + re.escape(city) + r"\b", t, re.I)})
                if u in known:
                    known[u]["lastSeen"] = today
                else:
                    known[u] = {"co": co, "kind": kind, "firstSeen": today, "lastSeen": today, "plants": pl[:5], "url": u, "source": news, "baseline": baseline}
                    new += 1
            log.append(f"- {co}: read {len(ls)} headlines on {news}; {hits} flagged")
        except Exception as e:
            log.append(f"- {co}: could not read ({type(e).__name__}: {str(e)[:80]})")
        time.sleep(2)
    dated = 0
    for n in ([] if seed_only else known.values()):  # read each notice's own page once for the date it was posted
        if "posted" in n and not (n.get("backfill") and n["posted"] is None and not n.get("urlDate")): continue
        try:
            _, pg = fetch(n["url"]); n["posted"] = posted_date(pg)
        except Exception as e:
            n["posted"] = None; log.append(f"- date not read for {n['url']} ({type(e).__name__})")
        dated += 1 if n["posted"] else 0
        time.sleep(1)
    for n in known.values():
        if n.get("backfill") and not n.get("posted") and "posted" in n and url_date(n["url"]):
            n["posted"] = url_date(n["url"]); n["urlDate"] = True  # page states no date; the address does
    dropped = [u for u, n in known.items() if n.get("backfill") and n.get("posted") and n["posted"] < BACKFILL_FROM]
    for u in dropped: del known[u]
    if dropped: log.append(f"- look back: left out {len(dropped)} notices posted before {BACKFILL_FROM}")
    notices = sorted(known.values(), key=lambda n: (n.get("posted") or "0000", n["firstSeen"], n["co"]), reverse=True)
    nf.parent.mkdir(parents=True, exist_ok=True)
    nf.write_text(json.dumps({"updated": today, "started": prev.get("started") or today, "note": "Headlines on each company's own news page that point to a force majeure, outage, closure, restart or incident. Kind is matched from the headline words; posted is the date on the notice page itself, or null when the page states none. Open the link for the facts.", "notices": notices}, indent=1, ensure_ascii=False) + "\n")
    ok = sum(1 for l in log if "headlines" in l)
    (ROOT / "data/fm/last-run.md").write_text(f"# Force majeure watch, last run {today}\n\n{ok} of {len(src)} company news pages read; {new} new notices; {len(notices)} kept.\n\n" + "\n".join(log) + "\n")
    print(f"{ok}/{len(src)} sources read, {new} new, {len(notices)} total")

if __name__ == "__main__":
    sys.exit(main())
