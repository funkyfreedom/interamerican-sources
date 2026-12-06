"""Rebuild only the Who cites whom page from analysis/citations_v2.py's output, and carry its figures
to the home card, the Compared page, llms.txt, the Method page's change list and findings_more_numbers.json.

    python3 analysis/citations_v2.py
    python3 build/who_cites_whom_v2.py <site repository>

findings_more.py holds the page itself; this script runs just that part of it, so the other findings
(which need the map files) are left as they are."""
import sys, os, re, json, csv
HERE = os.path.dirname(os.path.abspath(__file__))
site = os.path.abspath(sys.argv[1]); os.environ['SITE_PUBLIC'] = os.path.join(site, 'public')
sys.path.insert(0, HERE)
from common import page, write, e, SITE
from paths import S, ANALYSIS as D
def pct(a, b): return 100 * a / b if b else 0
ld = lambda t: [{"@type": "Article", "headline": t, "author": {"@id": "https://africamericas.org/#author"}, "datePublished": "2026-12-02", "dateModified": "2026-12-06", "inLanguage": "en"}]
src = open(os.path.join(HERE, 'findings_more.py'), encoding='utf-8').read()
block = src[src.index('# ---------------------------------------------------------------- citations'):src.index("json.dump(dict(rights=rows, agree=[tot, ag, added_all]")]
exec(compile(block, 'findings_more.py (citations)', 'exec'))

N = json.load(open(f'{D}/findings_more_numbers.json'))
old = dict(afIA=N['afIA'], nA=N['nA'], iaAF=N['iaAF'], nI=N['nI'], ia_comm=N['ia_comm'])
N.update(afIA=afIA, nA=nA, iaAF=iaAF, iaEU=iaEU, nI=nI, ia_comm=len(iacomm), ia_opinion_only=len(iaop))
json.dump(N, open(f'{D}/findings_more_numbers.json', 'w'), ensure_ascii=False, indent=1)
pa, pi = f'{pct(afIA, nA):.0f}%', f'{pct(iaAF, nI):.0f}%'
opa = f"{pct(old['afIA'], old['nA']):.0f}%"

def patch(rel, pairs):
    p = os.path.join(SITE, rel); s = open(p, encoding='utf-8').read(); n = 0
    for a, b in pairs:
        if a in s: s = s.replace(a, b); n += 1
        elif b not in s: raise SystemExit(f'{rel}: expected text not found: {a[:70]}')
    open(p, 'w', encoding='utf-8').write(s); print(rel, n, 'changes')

A0, I0 = f"{old['afIA']} of {old['nA']}", f"{old['iaAF']} of {old['nI']}"
A1, I1 = f'{afIA} of {nA}', f'{iaAF} of {nI}'
patch('index.html', [(f'<p class="kpi">{opa} vs 7%</p>', f'<p class="kpi">{pa} vs {pi}</p>'), (f'({A0})', f'({A1})'), (f'({I0})', f'({I1})')])
patch('compared/index.html', [(f'<p class="kpi af">{A0}</p>', f'<p class="kpi af">{A1}</p>'), (f'Velásquez Rodríguez: {opa}.', f'Velásquez Rodríguez: {pa}.'),
      (f'<p class="kpi am">{I0}</p>', f'<p class="kpi am">{I1}</p>'),
      (f"the African Court: 7%. {old['ia_comm']} of them name the African Commission.", f'the African Court: {pi}. {len(iacomm)} of them name the African Commission.')])
patch('llms.txt', [(f'the African Commission cites the Inter-American system in {opa} of reasoned decisions, and the European Court and UN Human Rights Committee as often',
                    f'the African Commission cites the Inter-American system in {pa} of reasoned decisions, and the European Court and UN Human Rights Committee more often')])
chg = (f'<li><strong>6 December 2026.</strong> Who cites whom was recounted from the texts. The first count missed short citation forms and some language versions, and mixed in judges’ separate opinions. '
       f'African decisions that cite the Inter-American system go from {A0} to {A1}. Inter-American judgments that cite the African Commission or Court go from {I0} to {I1}, '
       f'counting the judgment itself; {len(iaop)} more cite it only in a separate opinion. Every decision and judgment is now listed in a file on the page.</li>')
p = os.path.join(SITE, 'method/index.html'); s = open(p, encoding='utf-8').read()
if 'Who cites whom was recounted' not in s:
    i = s.index('Changes</h2>'); i = s.index('<li>', i); s = s[:i] + chg + s[i:]; open(p, 'w', encoding='utf-8').write(s); print('method/index.html change entry added')
print('African', A1, pa, '| Inter-American', I1, pi, '| Commission by name', len(iacomm), '| Court only', len(iacourt_only), '| opinion only', len(iaop))
