"""Shared page shell for africamericas.org: head tags, header, nav, footer, base styles."""
import json, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import SITE

e = html.escape
BASE = 'https://africamericas.org'

LOGO = '<svg viewBox="0 0 64 64" aria-hidden="true" width="34" height="34"><rect width="64" height="64" rx="14" fill="#1f2a44"/><g stroke-linejoin="round" stroke-width="1.2"><path fill="#8fb0ff" stroke="#8fb0ff" d="M11 12 L17 9.5 L24 10.5 L29 13.5 L33.5 17 L37 20.5 L35.5 25.5 L32.5 30 L30 35.5 L26.5 39.5 L24 44 L21.5 49.5 L19 55 L17 60 L15.2 58 L14.6 52 L14 45 L13 38.5 L11.5 33 L8.5 27.5 L7 22.5 L8 17 Z" transform="translate(1,9) scale(.74)"/><g transform="translate(14,7) scale(.74)"><path fill="#f08a5d" stroke="#f08a5d" d="M33 9 L40 5.5 L48 5 L55 6.5 L59 9.5 L61 13 L63 16.5 L60 19.5 L57.5 25 L56.5 31 L53.5 37 L50 43 L45.5 47.5 L42 48 L40.5 43 L39.5 36.5 L39 30.5 L36.5 26.5 L32 25.5 L28.5 23 L28 17.5 L30 12.5 Z"/><path fill="#f08a5d" d="M55.5 37 L57.5 39 L56.5 44.5 L54.8 43 Z"/></g></g></svg>'

CSS = """
*{box-sizing:border-box;min-width:0}
:root{color-scheme:light;--bg:#fff;--ink:#1b1b1f;--muted:#5c5a55;--acc:#a8441f;--af:#a8441f;--afc:#c0522b;--am:#2b4c9b;--amc:#2b4c9b;--line:#e7e3dc;--card:#fff;--soft:#f6f1e8;--sand:#f4eee3}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif;overflow-x:clip}
a{color:var(--am);text-underline-offset:2px} a:focus-visible,button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid var(--am);outline-offset:3px;border-radius:3px}
.skip{position:absolute;left:-999px;top:0;background:var(--ink);color:#fff;padding:.6em 1em;z-index:9}.skip:focus{left:1rem;top:1rem}
.wrapw{max-width:1080px;margin:0 auto;padding:0 20px}
.site{display:flex;align-items:center;gap:14px;padding:16px 0;flex-wrap:nowrap;border-bottom:1px solid var(--line)}
.brand{display:inline-flex;align-items:center;gap:10px;font:700 17px system-ui,sans-serif;color:var(--ink);text-decoration:none;flex:none;letter-spacing:-.01em}
.site nav{margin-left:auto;overflow-x:auto;white-space:nowrap;scrollbar-width:none}
.site nav a{font:500 15px system-ui,sans-serif;color:var(--ink);text-decoration:none;padding:.55em .7em;border-radius:6px;display:inline-block;min-height:44px;line-height:1.75}
.site nav a:hover{background:var(--soft)} .site nav a[aria-current]{background:var(--sand);font-weight:650}
h1{font-size:clamp(2rem,5.6vw,3.4rem);line-height:1.08;margin:.7em 0 .4em;letter-spacing:-.025em;font-weight:750}
h2{font-size:clamp(1.4rem,3.2vw,1.9rem);line-height:1.2;margin:2.2em 0 .5em;letter-spacing:-.015em;font-weight:700}
h3{font-size:1.12rem;margin:1.4em 0 .4em;font-weight:650}
p{max-width:46em}
.eyebrow{font:700 13px/1.3 system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:2.6em 0 .2em}
.lede{font-size:clamp(1.12rem,2.4vw,1.32rem);color:var(--muted);max-width:42em;line-height:1.55}
.tag{display:inline-block;font:650 12.5px/1 system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);background:var(--sand);border-radius:99px;padding:.5em .85em}
.tag.af{color:#fff;background:var(--af)} .tag.am{color:#fff;background:var(--am)}
.af-t{color:var(--af)} .am-t{color:var(--am)}
.sm{font:14px/1.55 system-ui,sans-serif;color:var(--muted)}
.big{font:750 clamp(2.4rem,8vw,4rem)/1 system-ui,sans-serif;color:var(--ink);margin:.2em 0;letter-spacing:-.03em}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.grid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
@media (max-width:860px){.grid{grid-template-columns:minmax(0,1fr)}}
@media (max-width:680px){.grid2{grid-template-columns:minmax(0,1fr)}}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:20px 22px}
.card.af{border-top:4px solid var(--afc)} .card.am{border-top:4px solid var(--amc)}
.card h3{margin:0 0 .35em;font-size:1.1rem;line-height:1.3}
.card p{margin:.4em 0;color:var(--muted);font-size:.98rem}
.card .num{font:750 2.2rem/1.05 system-ui,sans-serif;color:var(--ink);margin:.15em 0 .25em;letter-spacing:-.02em}
a.card{display:block;text-decoration:none;color:inherit} a.card:hover{border-color:#c9c3b8;box-shadow:0 2px 10px rgba(0,0,0,.05)}
.more{font:600 15px system-ui,sans-serif}
figure{margin:1.6em 0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px}
figure svg{width:100%;height:auto;display:block}
figcaption{font:14px/1.5 system-ui,sans-serif;color:var(--muted);margin-top:.7em}
.legend{display:flex;gap:18px;flex-wrap:wrap;font:14px system-ui,sans-serif;color:var(--muted);margin:.2em 0 .6em}
.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.gl{stroke:var(--line)} .ax{font:12.5px system-ui,sans-serif;fill:var(--muted)}
.tw{overflow-x:auto} table{border-collapse:collapse;width:100%;font:15px/1.45 system-ui,sans-serif}@media (max-width:640px){table{display:block;overflow-x:auto;font-size:14px}}
th,td{text-align:left;padding:.55em .6em;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)} td.num{text-align:right;font-variant-numeric:tabular-nums}
details summary{cursor:pointer;color:var(--am);min-height:24px} details p{margin:.5em 0;font-size:14px}
blockquote{margin:1em 0;padding:.3em 0 .3em 1em;border-left:4px solid var(--line);font-size:1.02rem;color:#33312d}
blockquote.af{border-color:var(--afc)} blockquote.am{border-color:var(--amc)}
.case{border-top:1px solid var(--line);padding:1.1em 0}
.case h3{margin:.1em 0 .3em}
.case .meta{font:14px system-ui,sans-serif;color:var(--muted)}
ul.clean{list-style:none;padding:0} ul.clean li{margin:1em 0}
.crumb{font:14px system-ui,sans-serif;margin-top:1.2em;color:var(--muted)}
.hero{padding:1.5em 0 .5em}
.note{background:var(--soft);border-radius:10px;padding:14px 18px;font-size:.96rem}
/* charts */
.pb{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr);gap:4px 16px;align-items:center;padding:9px 0;border-bottom:1px solid var(--line)}
.pb-l{grid-row:span 2;font-size:15px;line-height:1.3}
.pb-r{display:flex;align-items:center;gap:8px;font:13.5px system-ui,sans-serif;color:var(--muted)}
.pb-r b{color:var(--ink);font-weight:650;min-width:3.2em;font-variant-numeric:tabular-nums}
.bar{display:block;height:12px;border-radius:3px;flex:none}
.bar.af{background:var(--afc)} .bar.am{background:var(--amc)} .bar.ink{background:#55524c}
@media (max-width:620px){.pb{grid-template-columns:minmax(0,1fr)}.pb-l{grid-row:auto;font-weight:600}}
.hb{display:grid;grid-template-columns:minmax(0,11em) minmax(0,1fr);gap:10px;align-items:center;padding:5px 0;font-size:15px}
.hb .pb-r{gap:8px}
@media (max-width:520px){.hb{grid-template-columns:minmax(0,8em) minmax(0,1fr);font-size:14px}}
table.heat td,table.heat th{text-align:center;padding:.5em .4em;font-variant-numeric:tabular-nums}
table.heat td:first-child,table.heat th:first-child{text-align:left}
table.heat td.h{color:var(--ink);font-weight:600;border-left:2px solid #fff}
.era{display:grid;grid-template-columns:7.5em minmax(0,1fr);gap:16px;padding:14px 0;border-top:1px solid var(--line)}
.era .y{font:700 15px system-ui,sans-serif;color:var(--muted)}
@media (max-width:560px){.era{grid-template-columns:minmax(0,1fr);gap:4px}}
.kpi,.card .kpi{font:750 clamp(2rem,6vw,2.6rem)/1.05 system-ui,sans-serif;letter-spacing:-.03em;margin:.15em 0 .3em;color:var(--ink)}
.kpi.af,.card .kpi.af{color:var(--af)} .kpi.am,.card .kpi.am{color:var(--am)}
.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}@media (max-width:760px){.two{grid-template-columns:minmax(0,1fr)}}
footer.site-foot{margin-top:5em;padding:1.5em 0 3em;border-top:1px solid var(--line);font:15px/1.6 system-ui,sans-serif;color:var(--muted)}
footer.site-foot p{margin:.9em 0}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""

NAV = [('/africa/', 'Africa'), ('/americas/', 'Americas'), ('/compared/', 'Compared'), ('/accountability/', 'Accountability'), ('/findings/', 'Findings'), ('/library/', 'Library'), ('/method/', 'Method')]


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
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#ffffff">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)}</script>
<style>{CSS}{css}</style></head><body>
<a class="skip" href="#main">Skip to content</a>
<div class="wrapw"><header class="site"><a class="brand" href="/">{LOGO}<span>Africamericas</span></a><nav aria-label="Main">{nav}</nav></header></div>
<main id="main" class="wrapw">
{body}
</main>
<div class="wrapw"><footer class="site-foot">
<p>Made by Daniel D'Esposito, with Claude. The decisions belong to the African Commission and Court on Human and Peoples' Rights and the Inter-American Commission and Court of Human Rights. Inter-American records come from <a href="https://summa.cejil.org">SUMMA</a>, by CEJIL with HURIDOCS; African records from <a href="https://africanstandards.org">African Standards</a>. How it is built: <a href="/method/">Method</a>. Site files: <a href="https://github.com/funkyfreedom/africamericas">github.com/funkyfreedom/africamericas</a>. Data, checks and code: <a href="https://github.com/funkyfreedom/interamerican-sources">github.com/funkyfreedom/interamerican-sources</a>. Our tables and texts are public domain (CC0).</p>
<p class="pod">This website was produced by Daniel D'Esposito, as part of <a href="https://thepowerofdocumentation.org"><strong>The Power of Documentation</strong></a> project. With AI tools like Claude, anyone can now turn open documents into libraries and charts like these very quickly. It takes imagination, and it takes the raw documents. Thank you to HURIDOCS for Uwazi, which keeps collections like these open and within reach.</p>
<p class="sister">Sister sites, by the same author and also public record: <a href="https://africanstandards.org">African Standards</a>, the human rights standards of the African Commission; <a href="https://securitycouncilrecord.org">Security Council Record</a>, every UN Security Council resolution, vote and veto.</p>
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
