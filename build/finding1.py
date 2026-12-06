import sys as _s, os as _os; _s.path.insert(0,_os.path.dirname(_os.path.abspath(__file__))); from common import qclean
from paths import SITE, CHECKS
"""Build /findings/waiting-for-the-court/ from summa/checks/finding1_waiting_time.json and summa/checks/court_delay_statements.json."""
import json, html, datetime as dt, csv, os, re

OUTD = f'{SITE}/findings/waiting-for-the-court'
F = json.load(open(f'{CHECKS}/finding1_waiting_time.json'))
QD = json.load(open(f'{CHECKS}/court_delay_statements.json'))
C = sorted(F['cases'], key=lambda r: r['ver_sub'])
D = dt.date.fromisoformat
e = html.escape
ROWS = F['rows']
N = F['n']
first, last = ROWS[0], ROWS[-1]
LAST_YEAR = last[1]
ratio = last[3] / first[3]


def fd(s):
    d = D(s)
    return f"{d.day} {d.strftime('%B')} {d.year}"


def yrs(v):
    return f"{v:.1f}"


# ---- chart -------------------------------------------------------------
W, H, L, B, T, Rr = 720, 360, 52, 40, 16, 16
x0, x1, y1 = 1986, LAST_YEAR + 1, 26
X = lambda yr: L + (yr - x0) / (x1 - x0) * (W - L - Rr)
Y = lambda v: T + (1 - v / y1) * (H - T - B)
g = []
for v in range(0, 27, 5):
    g.append(f'<line x1="{L}" x2="{W-Rr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="gl"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end" class="ax">{v}</text>')
for yr in range(1990, x1, 5):
    g.append(f'<text x="{X(yr):.1f}" y="{H-B+20}" text-anchor="middle" class="ax">{yr}</text>')
for a, b, n, med, mn, mx in ROWS:
    xa, xb = X(a), X(b + 1)
    g.append(f'<line x1="{xa:.1f}" x2="{xb:.1f}" y1="{Y(med):.1f}" y2="{Y(med):.1f}" class="med"/>'
             f'<text x="{(xa+xb)/2:.1f}" y="{Y(med)-9:.1f}" text-anchor="middle" class="ml">{yrs(med)} yrs</text>')
for r in C:
    d = D(r['ver_sub'])
    fx = d.year + (d.timetuple().tm_yday - 1) / 366
    g.append(f'<circle cx="{X(fx):.1f}" cy="{Y(r["y"]):.1f}" r="4" class="pt"><title>{e(r["case"])}: {r["y"]:.1f} years</title></circle>')
desc = '; '.join(f'{yrs(m)} years for cases sent {a} to {b}' for a, b, n, m, _, _ in ROWS)
svg = (f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="ct cd"><title id="ct">Years from petition to the Court, '
       f'by year the case reached the Court</title><desc id="cd">Each dot is one of {N} cases. Median wait: {desc}.</desc>'
       f'{"".join(g)}<text x="{L}" y="{T-4}" class="ax">years waited</text>'
       f'<text x="{W-Rr}" y="{H-6}" text-anchor="end" class="ax">year the Commission sent the case to the Court</text></svg>')

med_rows = ''.join(f'<tr><td>{a}–{b}</td><td>{n}</td><td><strong>{yrs(m)} years</strong></td><td>{mn:.1f} to {mx:.1f}</td></tr>'
                   for a, b, n, m, mn, mx in ROWS)

# ---- the Court's own words ---------------------------------------------
ST = re.compile(r'^(The Court|This Court|The Tribunal|This Tribunal|La Corte|Este Tribunal|El Tribunal|Esta Corte)\b')
QD.sort(key=lambda o: o['d'])
clean = [o for o in QD if ST.match(o['quote'])]
n_concern = sum(1 for o in QD if o['concern'])
first_q = QD[0]
def qli(o):
    lang = {'eng': 'en', 'spa': 'es', 'por': 'pt'}.get(o['lang'], '')
    t = re.sub(r'\.\s*Judgment\..*$', '', o['title'])
    return (f'<li><blockquote lang="{lang}">“{e(o["quote"])}”</blockquote>'
            f'<p class="sm"><a href="/doc/{o["stem"]}/">{e(t)}</a>, judgment of {fd(o["d"])}</p></li>')
showcase = [o for o in clean if o['concern']][-4:]
rest = [o for o in QD if o not in showcase]
rest_html = ''.join(qli(o) if ST.match(o['quote']) else
                    f'<li><p class="sm"><a href="/doc/{o["stem"]}/">{e(re.sub(r"[.] *Judgment[.].*$", "", o["title"]))}</a>, judgment of {fd(o["d"])}</p></li>'
                    for o in rest)

# ---- cases table -------------------------------------------------------
case_rows = []
for r in C:
    stem = r['judgment_file'][:-4]
    case_rows.append(
        f'<tr><td><a href="https://summa.cejil.org/en/entity/{r["sid"]}">{e(r["case"])}</a><br><span class="sm">{e(r["country"])}</span></td>'
        f'<td>{fd(r["ver_pet"])}</td><td>{fd(r["ver_sub"])}</td><td class="num">{r["y"]:.1f}</td>'
        f'<td><details><summary>Show</summary><p><b>Petition:</b> “{e(qclean(r["quote_petition"]))}”</p>'
        f'<p><b>Submission:</b> “{e(qclean(r["quote_submission"]))}”</p>'
        f'<p><a href="/doc/{stem}/#petition">Petition sentence in the judgment</a> · <a href="/doc/{stem}/#submission">submission sentence</a> · '
        f'<a href="https://summa.cejil.org/api/files/{r["judgment_file"]}">original PDF</a></p></details></td></tr>')

os.makedirs(OUTD, exist_ok=True)
with open(f'{OUTD}/cases.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['case', 'country', 'petition_to_commission', 'submitted_to_court', 'years', 'judgment_page', 'judgment_pdf',
                'sentence_petition', 'sentence_submission', 'summa_record'])
    for r in C:
        w.writerow([r['case'], r['country'], r['ver_pet'], r['ver_sub'], round(r['y'], 1),
                    f"https://africamericas.org/doc/{r['judgment_file'][:-4]}/", f"https://summa.cejil.org/api/files/{r['judgment_file']}",
                    r['quote_petition'], r['quote_submission'], f"https://summa.cejil.org/en/entity/{r['sid']}"])
with open(f'{OUTD}/court-statements.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['judgment', 'date', 'language', 'sentence', 'page'])
    for o in QD:
        w.writerow([o['title'], o['d'], o['lang'], o['quote'], f"https://africamericas.org/doc/{o['stem']}/"])

URL = 'https://africamericas.org/findings/waiting-for-the-court/'
T = 'Waiting for the Inter-American Court: from 3½ years to nearly 17'
DS = (f'Cases now take a median {yrs(last[3])} years from petition to the Inter-American Court, up from {yrs(first[3])} '
      f'for cases sent before 2000. {N} cases verified from the judgments.')
OGALT = f'Median wait from petition to the Inter-American Court: {yrs(first[3])} years for cases sent {first[0]} to {first[1]}, {yrs(last[3])} years for {last[0]} to {last[1]}'
style = open(f'{SITE}/index.html').read().split('<style>')[1].split('</style>')[0]
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "Article", "headline": T, "description": DS, "url": URL, "datePublished": "2026-12-01", "dateModified": "2026-12-01",
     "inLanguage": "en", "author": {"@type": "Person", "name": "Daniel D'Esposito"}, "isPartOf": {"@id": "https://africamericas.org/#site"}},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Africamericas", "item": "https://africamericas.org/"},
        {"@type": "ListItem", "position": 2, "name": "Waiting for the Court", "item": URL}]},
    {"@type": "Dataset", "name": f"Petition and submission dates of {N} Inter-American cases",
     "description": "Dates read from the Court's judgments and confirmed against SUMMA and the Commission's letters of submission.",
     "url": URL, "license": "https://creativecommons.org/publicdomain/zero/1.0/",
     "creator": {"@type": "Person", "name": "Daniel D'Esposito"},
     "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": URL + "cases.csv"},
                      {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": URL + "court-statements.csv"}]}]}

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(T)} | Africamericas</title>
<meta name="description" content="{e(DS)}">
<link rel="canonical" href="{URL}"><meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="article"><meta property="og:site_name" content="Africamericas"><meta property="og:locale" content="en_GB">
<meta property="og:url" content="{URL}"><meta property="og:title" content="{e(T)}"><meta property="og:description" content="{e(DS)}">
<meta property="og:image" content="{URL}og.jpg"><meta property="og:image:secure_url" content="{URL}og.jpg"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(OGALT)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(T)}"><meta name="twitter:description" content="{e(DS)}"><meta name="twitter:image" content="{URL}og.jpg"><meta name="twitter:image:alt" content="{e(OGALT)}">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#0b6e4f">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{style}
main,header,footer{{max-width:1000px}}
.crumb{{font:14px system-ui,sans-serif;margin-top:1.4em}}
.big{{font:700 clamp(2.4rem,8vw,4rem)/1 system-ui,sans-serif;color:var(--acc);margin:.2em 0}}
figure{{margin:1.5em 0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}}
svg{{width:100%;height:auto;display:block}} .gl{{stroke:var(--line)}} .ax{{font:12px system-ui,sans-serif;fill:var(--muted)}}
.pt{{fill:var(--am);fill-opacity:.5}} .med{{stroke:var(--ink);stroke-width:2.5}} .ml{{font:700 13px system-ui,sans-serif;fill:var(--ink);paint-order:stroke;stroke:var(--card);stroke-width:4px}}
figcaption{{font:14px/1.5 system-ui,sans-serif;color:var(--muted);margin-top:.6em}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font:15px/1.45 system-ui,sans-serif}}
th,td{{text-align:left;padding:.55em .6em;border-bottom:1px solid var(--line);vertical-align:top}} th{{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}}
td.num{{text-align:right;font-variant-numeric:tabular-nums}} .sm{{font:14px/1.5 system-ui,sans-serif;color:var(--muted)}}
details summary{{cursor:pointer;color:var(--acc);min-height:24px}} details p{{margin:.5em 0;font-size:14px}}
.quotes{{list-style:none;padding:0}} .quotes li{{margin:1.2em 0}}
blockquote{{margin:0;padding:.2em 0 .2em 1em;border-left:4px solid var(--acc);font-size:1.08rem}}
.quotes .sm{{margin:.3em 0 0 1.25em}}
</style></head><body>
<a class="skip" href="#main">Skip to content</a>
<header><svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#0b6e4f"/><path d="M20 46 32 16l12 30M24.5 36h15" fill="none" stroke="#fbfaf7" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/></svg><a href="/" style="color:inherit;text-decoration:none">Africamericas</a></header>
<main id="main">
<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › Findings</nav>
<p class="tag">Finding 1 · Inter-American system</p>
<h1>Waiting for the Court: from 3½ years to nearly 17.</h1>
<p class="lede">The road from a petition to the Inter-American Commission to the case reaching the Inter-American Court has become almost five times longer. Cases the Commission sent to the Court between {last[0]} and {last[1]} had waited a median of {yrs(last[3])} years since the petition was filed. For cases sent between {first[0]} and {first[1]}, it was {yrs(first[3])} years.</p>
<p class="big">{yrs(last[3])} years</p>
<p class="sm">Median time from petition to submission to the Court, cases sent {last[0]} to {last[1]} ({last[2]} cases).</p>
<figure>{svg}<figcaption>Each dot is a case. Black lines mark the median for each period. Hover a dot to see the case.</figcaption></figure>
<div class="tw"><table><caption class="sm" style="text-align:left;padding-bottom:.4em">Median wait by the year the case reached the Court</caption><thead><tr><th scope="col">Sent to the Court</th><th scope="col">Cases</th><th scope="col">Median wait</th><th scope="col">Range (years)</th></tr></thead><tbody>{med_rows}</tbody></table></div>

<h2 id="court-words">The Court has said so itself</h2>
<p>Since {fd(first_q["d"])}, the Inter-American Court has recorded the length of the wait in its own judgments. We found the statement in {len(QD)} judgments, and in {n_concern} of them the Court says it notes the delay with concern. The most recent:</p>
<ul class="quotes">{''.join(qli(o) for o in reversed(showcase))}</ul>
<details><summary>All {len(QD)} judgments that record the delay</summary><ul class="quotes">{rest_html}</ul></details>
<p><a href="court-statements.csv">Download the statements (CSV)</a></p>

<h2>How we know</h2>
<ul>
<li>Each date comes from the Court's own judgment, quoted below for every case. The judgment states when the petition reached the Commission and when the Commission sent the case to the Court.</li>
<li>A case counts only when both dates are confirmed by a second source. For the petition, that's the date recorded in <a href="https://summa.cejil.org">SUMMA</a>, CEJIL's case law database. For the submission, it's SUMMA's date or the date of the Commission's own letter sending the case to the Court. Each match is within 3 days.</li>
<li>{N} cases pass both checks. SUMMA lists both dates for 369 cases. For the rest we could not yet confirm both dates from the text, so we left them out.</li>
<li>Using SUMMA's dates alone, for all 367 cases where they are in order, gives the same trend: 2.9, 5.7, 11.0 and 17.5 years.</li>
</ul>

<h2>Limits</h2>
<ul>
<li>SUMMA is CEJIL's selection of cases, mostly cases that reached the Court. It does not include every petition the Commission received.</li>
<li>The time measured runs from the petition to the case reaching the Court. It leaves out the time the Court then takes to rule, and the years of compliance that follow.</li>
<li>The most recent verified case reached the Court in {LAST_YEAR}.</li>
<li>Reading the judgments also showed two dates in SUMMA that differ from the primary documents. For the Dos Erres massacre case, SUMMA gives 30 July 1998 for the submission; the judgment gives 30 July 2008. For Granier and others (Radio Caracas TV), SUMMA gives 28 February 2012; the judgment and the Commission's letter both give 28 February 2013. We use the primary documents.</li>
</ul>

<h2>All {N} cases</h2>
<p><a href="cases.csv">Download the cases as a spreadsheet (CSV)</a>, with every date, quoted sentence and source link.</p>
<div class="tw"><table><thead><tr><th scope="col">Case</th><th scope="col">Petition to the Commission</th><th scope="col">Sent to the Court</th><th scope="col">Years</th><th scope="col">Evidence</th></tr></thead><tbody>{"".join(case_rows)}</tbody></table></div>
</main>
<footer>
<p>Made by Daniel D'Esposito, with Claude. Decisions belong to the African and Inter-American Commissions and Courts. SUMMA records are credited to CEJIL and HURIDOCS. Data and method: <a href="https://github.com/funkyfreedom/interamerican-sources">github.com/funkyfreedom/interamerican-sources</a>.</p>
<p><strong>Accessibility.</strong> I built this site to work with a keyboard, screen readers, phone screens and 200% zoom, with high-contrast text, and I aim for WCAG 2.2 AA. If anything gets in your way, <a href="https://github.com/funkyfreedom/interamerican-sources/issues">tell me</a> and I'll fix it.</p>
</footer></body></html>'''
from common import page as cpage, write as cwrite
_body=page.split('<main id="main">',1)[1].split('</main>',1)[0]
_body=_body.replace('<p class="tag">','<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/findings/">Findings</a></nav>\n<p class="tag">',1) if 'crumb' not in _body else _body.replace('<a href="/">Home</a> › Findings','<a href="/">Home</a> › <a href="/findings/">Findings</a>')
_css='.pt{fill:var(--am);fill-opacity:.5}.med{stroke:var(--ink);stroke-width:2.5}.ml{font:700 13px system-ui,sans-serif;fill:var(--ink);paint-order:stroke;stroke:var(--card);stroke-width:4px}.quotes{list-style:none;padding:0}.quotes li{margin:1.2em 0}.quotes .sm{margin:.3em 0 0 1.25em}'
open(f'{OUTD}/index.html','w').write(cpage('/findings/waiting-for-the-court/', T+' | Africamericas', DS, _body, og_image='/findings/waiting-for-the-court/og.jpg', og_alt=OGALT, og_type='article', ld=ld['@graph'], css=_css, current='/findings/'))
json.loads(re.search(r'ld\+json">(.*?)</script>', page, re.S).group(1))
print('ok', N, len(QD), n_concern, [(a, b, n, round(m, 1)) for a, b, n, m, _, _ in ROWS], round(ratio, 2))
