"""Builds every page of The Simulation Log from data/log.txt and data/issues.txt.

Run `python build.py` after a change and commit the result: the site is served as static files.
"""
import hashlib
import html
import re
import unicodedata
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
SITE = 'https://thesimulationlog.com'
KINDS = ['Added', 'Changed', 'Fixed', 'Removed', 'Incident']
STATUSES = {'Open': 'Open', "Won't fix": 'Wontfix', 'Scheduled': 'Scheduled'}
REPO = 'https://github.com/MarcelvanDuijnDev/thesimulationlog.com'
esc = lambda s: html.escape(s, quote=True)


def slug(text):
    text = unicodedata.normalize('NFD', text.lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', text.replace("'", '')).strip('-')


def blocks(name):
    text = (ROOT / 'data' / name).read_text(encoding='utf-8')
    text = '\n'.join(line for line in text.splitlines() if not line.startswith('#'))
    return [b.strip().splitlines() for b in re.split(r'\n\s*\n', text) if b.strip()]


def wiki(page):
    return 'https://en.wikipedia.org/wiki/' + quote(page, safe="()_,:'")


def version(path):
    return hashlib.md5((ROOT / path).read_bytes().replace(b'\r\n', b'\n')).hexdigest()[:8]


def page(name, title, description, body, script='', index=True):
    here = {'index': '/', '404': '/404'}.get(name, '/' + name)
    nav = [('https://aethvion.com', '← Aethvion'), ('/', 'Log'), ('/open-issues', 'Open issues'), ('/about', 'About')]
    links = '\n'.join('        <li><a href="%s"%s>%s</a></li>' % (u, ' aria-current="page"' if u == here else '', t) for u, t in nav)
    meta = '' if index else '<meta name="robots" content="noindex">\n'
    share = '' if not index else f'''<link rel="canonical" href="{SITE}{here}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The Simulation Log">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{SITE}{here}">
<meta property="og:image" content="{SITE}/images/share.png">
<meta name="twitter:card" content="summary_large_image">
'''
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{meta}{share}<meta name="theme-color" content="#131211">
<link rel="icon" href="/images/favicon-48.png" sizes="48x48" type="image/png">
<link rel="icon" href="/images/favicon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cabin:wght@400;600;700&amp;family=Inter:wght@400;500;600;700&amp;display=swap">
<link rel="stylesheet" href="/css/site.css?v={version('css/site.css')}">
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="navbar">
  <div class="container nav-container">
    <a href="/" class="logo">The Simulation<span> Log</span></a>
    <nav aria-label="Main">
      <ul class="nav-links">
{links}
      </ul>
    </nav>
  </div>
</header>
<main id="main" tabindex="-1">
{body}
</main>
<footer class="site-footer">
  <div class="container">
    <p>© 2026 <a href="https://aethvion.com">Aethvion</a></p>
    <ul>
      <li><a href="/open-issues">Open issues</a></li>
      <li><a href="/about">About</a></li>
      <li><a href="{REPO}">GitHub</a></li>
      <li><a href="https://aethvion.com/contact">Contact</a></li>
    </ul>
  </div>
</footer>
{script}</body>
</html>
'''
    (ROOT / f'{name}.html').write_text(out, encoding='utf-8', newline='\n')


def row(cls, attrs, label, date, title, ident, line, fact, source, extra=''):
    return f'''<article class="entry {cls}" id="{ident}"{attrs}>
<p class="stamp"><b>{esc(label)}</b> <span>{esc(date)}</span>{extra}</p>
<div>
<h3><a href="#{ident}">{esc(title)}</a></h3>
<p class="line">{esc(line)}</p>
<p class="fact">{esc(fact)} <a href="{wiki(source)}">Wikipedia</a></p>
</div>
</article>'''


# The log ------------------------------------------------------------------------------
eras, seen, last, n = [], set(), None, 0
for b in blocks('log.txt'):
    head = b[0].split(' | ')
    if b[0].startswith('=='):
        eras.append({'name': head[1], 'years': head[2], 'rows': []})
        continue
    if len(b) != 3 or len(head) not in (6, 7):
        raise SystemExit(f'Entry is not complete: {b[0]}')
    year, date, kind, place, title, source = head[:6]
    day = head[6] if len(head) == 7 else ''
    ident = slug(title)
    if kind not in KINDS or ident in seen or (day and not re.fullmatch(r'\d\d-\d\d', day)):
        raise SystemExit(f'Check the kind, title and anniversary of: {title}')
    if last is not None and float(year) < last:
        raise SystemExit(f'Not in order of time: {title}')
    seen.add(ident)
    last, n = float(year), n + 1
    attrs = f' data-kind="{kind}" data-n="{n}"' + (f' data-day="{day}" data-year="{int(float(year)) if float(year) > 0 else str(-int(float(year))) + " BC"}"' if day else '')
    eras[-1]['rows'].append(row(kind, attrs, kind, date, title, ident, b[1], b[2], source, f' <span>{esc(place)}</span>'))

nav = '\n'.join(f'<a href="#era-{slug(e["name"])}">{esc(e["name"])} <span>{len(e["rows"])}</span></a>' for e in eras)
sections = '\n'.join(f'<section class="era" id="era-{slug(e["name"])}" data-n="{i}">\n<h2>{esc(e["name"])} <small>{esc(e["years"])}</small></h2>\n' + '\n'.join(e['rows']) + '\n</section>' for i, e in enumerate(eras))
buttons = '\n'.join(f'<button type="button" class="{k}" data-kind="{k}" aria-pressed="false">{k}</button>' for k in KINDS)
page('index', 'The Simulation Log: history written as a server log',
     f'The history of the universe as a changelog: {n} real events from the Big Bang until now, each with a log line, a short explanation and a source.',
     f'''<div class="intro">
<div>
<h1>History, written as a server log</h1>
<p>What if the universe were a server, and someone had kept the changelog? {n} real events, from the Big Bang until now. The log line is a joke. The explanation under it is true.</p>
</div>
<section class="today" id="today" aria-label="Anniversary" hidden><h2></h2></section>
</div>
<div class="log-page">
<nav class="eras" aria-label="Periods">
{nav}
</nav>
<div>
<div class="tools" role="search">
<input type="search" id="search" placeholder="Search the log" aria-label="Search the log" autocomplete="off">
<button type="button" class="btn" id="random">Random entry</button>
<button type="button" class="btn" id="order">Newest first</button>
<div class="kinds" role="group" aria-label="Kind of entry">
{buttons}
<label class="facts-switch"><input type="checkbox" id="facts" checked> Show what really happened</label>
</div>
</div>
<p class="count" id="count" role="status">{n} entries <button type="button" id="clear" hidden>Show all</button></p>
<div id="log">
{sections}
</div>
<p class="empty" id="empty" hidden>Nothing logged under that name. Either it never happened, or nobody filled in the form.</p>
</div>
</div>''', f'<script src="/js/log.js?v={version("js/log.js")}"></script>\n')

# Open issues ----------------------------------------------------------------------------
groups = {s: [] for s in STATUSES}
for b in blocks('issues.txt'):
    status, date, title, source = b[0].split(' | ')
    groups[status].append(row(STATUSES[status], '', status, date, title, slug(title), b[1], b[2], source))
names = {'Open': 'Open', 'Scheduled': 'Scheduled', "Won't fix": 'Closed without a fix'}
page('open-issues', 'Open issues | The Simulation Log',
     'Known problems with the universe, and what is on the calendar: climate change, dark matter, the next return of Halley\'s Comet and more.',
     '<h1>Open issues</h1>\n<p class="lead">Known problems that nobody has solved yet, and events that are already on the calendar.</p>\n'
     + '\n'.join(f'<section class="era" id="{STATUSES[s].lower()}">\n<h2>{t}</h2>\n' + '\n'.join(groups[s]) + '\n</section>' for s, t in names.items()))

# About and 404 --------------------------------------------------------------------------
page('about', 'About | The Simulation Log', 'How The Simulation Log works, where the facts come from and how to suggest an entry.', f'''<div class="prose">
<h1>About this log</h1>
<p>The Simulation Log tells the history of the world the way a system administrator would write it down: short, dry, and mostly concerned with uptime. It is a side project of <a href="https://aethvion.com">Aethvion</a>. It is free, has no ads and does not track you.</p>
<h2>How to read an entry</h2>
<p>Every entry has a real date and a real title. The first text is the log line, and it is not meant seriously. The second text says what really happened, with a link to the Wikipedia article. You can hide the explanations with the switch above the log.</p>
<ul>
<li><b>Added</b>: something new, such as fire, paper or the World Wide Web.</li>
<li><b>Changed</b>: something that already existed now works differently.</li>
<li><b>Fixed</b>: a mistake, a danger or a gap in our knowledge that was dealt with.</li>
<li><b>Removed</b>: something that is no longer there.</li>
<li><b>Incident</b>: something went wrong.</li>
</ul>
<h2>Events that are not funny</h2>
<p>Wars and disasters are part of history, so they are in the log. Where people suffered, the joke is about the systems and decisions that failed, never about the people. Sometimes there is no joke.</p>
<h2>Mistakes and missing entries</h2>
<p>Dates far back in time are estimates, and some are still being debated. If something is wrong, or an event is missing, you can suggest a change on GitHub or send a message.</p>
<p><a class="btn" href="{REPO}/issues/new/choose">Suggest an entry on GitHub</a> <a class="btn" href="https://aethvion.com/contact">Send a message</a></p>
</div>''')
page('404', 'Page not found | The Simulation Log', 'This page does not exist.', '''<div class="prose">
<h1>Page not found</h1>
<p>This address is not in the log. It may have been removed when the site was rebuilt in 2026.</p>
<p><a class="btn" href="/">Go to the log</a></p>
</div>''', index=False)

(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in ('/', '/open-issues', '/about')) + '</urlset>\n', encoding='utf-8', newline='\n')
print(f'{n} entries, {sum(map(len, groups.values()))} issues')
