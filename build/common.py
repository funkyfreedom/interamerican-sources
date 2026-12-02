"""Shared page shell for africamericas.org: head tags, header, nav, footer, base styles."""
import json, html

e = html.escape
SITE = '/home/claude/africamericas-site'
BASE = 'https://africamericas.org'

LOGO = ('<svg viewBox="0 0 64 64" aria-hidden="true" width="30" height="30"><rect width="64" height="64" rx="14" fill="#0b6e4f"/>'
        '<path d="M20 46 32 16l12 30M24.5 36h15" fill="none" stroke="#fbfaf7" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/></svg>')

CSS = """
*{box-sizing:border-box;min-width:0}
:root{--bg:#fbfaf7;--ink:#1b2333;--muted:#4a5263;--acc:#0b6e4f;--am:#1b2333;--line:#e3e1da;--card:#fff;--soft:#eef4f0}
@media (prefers-color-scheme:dark){:root{--bg:#121722;--ink:#e8eaf0;--muted:#a9b0bf;--acc:#5fd3a8;--am:#c9d1e4;--line:#2a3142;--card:#171d2a;--soft:#1a2a26}}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Georgia,"Iowan Old Style","Times New Roman",serif;overflow-x:clip}
a{color:var(--acc)} a:focus-visible,button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid var(--acc);outline-offset:3px;border-radius:3px}
.skip{position:absolute;left:-999px;top:0;background:var(--ink);color:var(--bg);padding:.6em 1em;z-index:9}.skip:focus{left:1rem;top:1rem}
.wrapw{max-width:1040px;margin:0 auto;padding:0 20px}
.site{display:flex;align-items:center;gap:14px;padding:18px 0;flex-wrap:nowrap}
.brand{display:inline-flex;align-items:center;gap:10px;font:600 16px system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);text-decoration:none;flex:none}
.site nav{margin-left:auto;overflow-x:auto;white-space:nowrap}
.site nav a{font:15px system-ui,sans-serif;color:var(--ink);text-decoration:none;padding:.6em .7em;border-radius:6px;display:inline-block;min-height:44px;line-height:1.6}
.site nav a:hover,.site nav a[aria-current]{background:var(--soft)}
h1{font-size:clamp(2rem,5.5vw,3.2rem);line-height:1.1;margin:.6em 0 .45em;letter-spacing:-.01em}
h2{font-size:clamp(1.35rem,3vw,1.75rem);line-height:1.25;margin:2.2em 0 .6em}
h3{font-size:1.1rem;margin:1.4em 0 .4em}
.eyebrow{font:700 13px/1.3 system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin:2.4em 0 .2em}
.lede{font-size:clamp(1.1rem,2.4vw,1.3rem);color:var(--muted);max-width:44em}
.tag{display:inline-block;font:600 13px/1 system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--acc);border:1.5px solid var(--acc);border-radius:99px;padding:.45em .8em}
.sm{font:14px/1.55 system-ui,sans-serif;color:var(--muted)}
.big{font:700 clamp(2.4rem,8vw,4rem)/1 system-ui,sans-serif;color:var(--acc);margin:.2em 0}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.grid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
@media (max-width:820px){.grid{grid-template-columns:minmax(0,1fr)}}
@media (max-width:640px){.grid2{grid-template-columns:minmax(0,1fr)}}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px 22px}
.card h3{margin:0 0 .35em;font-size:1.12rem;line-height:1.3}
.card p{margin:.4em 0;color:var(--muted);font-size:.98rem}
.card .num{font:700 2.2rem/1 system-ui,sans-serif;color:var(--acc);margin:.1em 0 .2em}
a.card{display:block;text-decoration:none;color:inherit} a.card:hover{border-color:var(--acc)}
.more{font:600 15px system-ui,sans-serif}
figure{margin:1.5em 0;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}
figure svg{width:100%;height:auto;display:block}
figcaption{font:14px/1.5 system-ui,sans-serif;color:var(--muted);margin-top:.6em}
.gl{stroke:var(--line)} .ax{font:12px system-ui,sans-serif;fill:var(--muted)}
.tw{overflow-x:auto} table{border-collapse:collapse;width:100%;font:15px/1.45 system-ui,sans-serif}@media (max-width:640px){table{display:block;overflow-x:auto;font-size:14px}}
th,td{text-align:left;padding:.55em .6em;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)} td.num{text-align:right;font-variant-numeric:tabular-nums}
details summary{cursor:pointer;color:var(--acc);min-height:24px} details p{margin:.5em 0;font-size:14px}
blockquote{margin:0;padding:.2em 0 .2em 1em;border-left:4px solid var(--acc);font-size:1.05rem}
ul.clean{list-style:none;padding:0} ul.clean li{margin:1em 0}
.crumb{font:14px system-ui,sans-serif;margin-top:1em}
footer.site-foot{margin-top:5em;padding:1.5em 0 3em;border-top:1px solid var(--line);font:15px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--muted)}
footer.site-foot p{margin:.9em 0}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""

NAV = [('/', 'Home'), ('/findings/', 'Findings'), ('/library/', 'Library'), ('/method/', 'Method')]


def page(path, title, desc, body, *, og_image='/og.jpg', og_alt='Africamericas: two human rights systems, compared from the record',
         og_type='website', ld=None, css='', current=None, scripts=''):
    url = BASE + path
    img = BASE + og_image
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{e(t)}</a>' for h, t in NAV)
    graph = [{"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": "Africamericas", "inLanguage": "en"}]
    if ld:
        graph += ld if isinstance(ld, list) else [ld]
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}"><meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Africamericas"><meta property="og:locale" content="en_GB">
<meta property="og:url" content="{url}"><meta property="og:title" content="{e(title.split(' | ')[0])}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{img}"><meta property="og:image:secure_url" content="{img}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(og_alt)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title.split(' | ')[0])}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{img}"><meta name="twitter:image:alt" content="{e(og_alt)}">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#0b6e4f">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)}</script>
<style>{CSS}{css}</style></head><body>
<a class="skip" href="#main">Skip to content</a>
<div class="wrapw"><header class="site"><a class="brand" href="/">{LOGO}<span>Africamericas</span></a><nav aria-label="Main">{nav}</nav></header></div>
<main id="main" class="wrapw">
{body}
</main>
<div class="wrapw"><footer class="site-foot">
<p>Made by Daniel D'Esposito, with Claude. The decisions belong to the African Commission and Court on Human and Peoples' Rights and the Inter-American Commission and Court of Human Rights. Inter-American records come from <a href="https://summa.cejil.org">SUMMA</a>, by CEJIL with HURIDOCS; African records from <a href="https://africanstandards.org">African Standards</a>. How it is built: <a href="/method/">Method</a>. Our tables and texts are public domain (CC0).</p>
<p><strong>Accessibility.</strong> I built this site to work with a keyboard, screen readers, phone screens and 200% zoom, with high-contrast text, and I aim for WCAG 2.2 AA. If anything gets in your way, <a href="/contact/">tell me</a> and I'll fix it.</p>
</footer></div>{scripts}
</body></html>'''


def write(path, html_text):
    import os
    d = SITE + path
    os.makedirs(d, exist_ok=True)
    open(d + 'index.html', 'w').write(html_text)

import re as _re
def qclean(q, n=500):
    """Tidy a quoted window: drop a cut-off first word and mark cuts with an ellipsis."""
    q = _re.sub(r'\s+', ' ', (q or '')).strip()
    pre = ''
    if q and q[0].islower():
        q = q.split(' ', 1)[1] if ' ' in q else q; pre = '…'
    post = ''
    if len(q) > n:
        q = q[:n].rsplit(' ', 1)[0]; post = '…'
    return pre + q + post
