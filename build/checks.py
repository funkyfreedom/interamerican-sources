"""Regression checks for the site build. Run after the build scripts; exits non-zero on failure.

Each check pins a fact read from a primary document, or a rule that must hold across pages, so a
change in the extraction code that breaks it is caught before publishing."""
import json, csv, re, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ANALYSIS, WORK, SITE

fails = []
def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok: fails.append(what)

# ---- Inter-American rights, read from the operative paragraphs (ia_rights.py)
OP = {r['title']: r for r in json.load(open(f'{ANALYSIS}/ia_rights_operative.json'))}
core = lambda t: {a for a in OP[t]['arts'] if 3 <= a <= 26}
check(core('Loayza Tamayo') == {5, 7, 8, 25}, 'Loayza Tamayo (1997): Articles 5, 7, 8 and 25, not 4 (puntos resolutivos 1 to 4)')
check(core('Velásquez Rodríguez') == {4, 5, 7}, 'Velásquez Rodríguez (1988): Articles 4, 5 and 7')
check(4 in core('Masacre de El Mozote'), 'El Mozote (2012): Article 4 found violated (punto resolutivo 1)')
check(not {4, 5} & core('Wong Ho Wing'), 'Wong Ho Wing (2015): no violation of Articles 4 or 5 (conditional finding is not a violation)')
check(OP['Palma Mendoza y otros']['arts'] == [], 'Palma Mendoza (2012): the Court found no violation')
check(4 in core('Osorio Rivera y otros') and 3 in core('Osorio Rivera y otros'), 'Osorio Rivera (2013): disappearance point counted (Articles 3, 4, 5, 7)')
check(OP['Atala Riffo e hijas']['equality'], 'Atala Riffo (2012): finding of discrimination')
check(OP['Comunidad Indígena Xakmok Kasek']['equality'], 'Xákmok Kásek (2010): "incumplió el deber de no discriminar" counts as equality')
check(not {13, 23} & core('Pueblo Indigena de Sarayaku'), 'Sarayaku (2012): Articles 13 and 23 not analysed, not counted')

# ---- African dates (achpr_times.py)
T = json.load(open(f'{WORK}/achpr_times.json'))
def row(pat): return next(o for o in T if pat in o['title'])
check(row('INTERIGHTS / Egypt - 323/06')['received'] == '2006-05-18', 'EIPR v Egypt 323/06: received 18 May 2006 (not the 2005 complaint to a prosecutor)')
check(row('Gunme')['received'] == '2003-01-09', 'Gunme v Cameroon 266/03: received 9 January 2003')
check(row('385/10')['received'] == '2010-05-11', 'ICJ Kenya 385/10: received 11 May 2010, not the date the complaint was signed')
check(not row('Atangana Mebara')['kept'], 'Mebara v Cameroon 416/12: left out, the decision gives two dates of receipt')
check(not row('573/15')['kept'], 'Migolet 573/15: left out, only a seizure date')
check(not row('270-10')['kept'], 'Access to Justice v Nigeria: left out (deferral line, two dates)')
check(row('Mbiankeu')['decided'] == '2015-05-06', 'Mbiankeu v Cameroon: adopted on 6 May 2015, as the decision states')
kept = [o for o in T if o['kept']]
check(all(o['received'] < o['decided'] for o in kept), 'every kept African decision is decided after it is received')
check(len({tuple(map(tuple, o['numbers'])) for o in kept}) == len(kept), 'one row per communication')

# ---- African findings (af_findings.py)
AFF = {r['title']: r for r in json.load(open(f'{ANALYSIS}/african_findings.json'))}
mau = next(r for t, r in AFF.items() if t.startswith('Malawi Africa Association'))
check({2, 4, 5, 6, 7, 26} <= set(mau['arts']), 'Mauritania expulsions (2000): Articles 2, 4, 5, 6, 7 and 26 among those found violated')
check(not next(r for t, r in AFF.items() if '758/21' in t)['arts'], 'Ambe 758/21: inadmissible, no finding (the requests list is not a finding)')
check({1, 2, 3, 4, 8, 14, 16, 17, 21, 22, 24} <= set(next(r for t, r in AFF.items() if '588/15' in t)['arts']), 'Batwa 588/15 (2022): finding read across a line break')
check(not next(r for t, r in AFF.items() if 'PROJUST' in t)['arts'], 'PROJUST v DRC: inadmissible, no finding')

# ---- Inter-American Commission (iachr_rights.py)
ICO = {r['title']: r for r in json.load(open(f'{ANALYSIS}/iachr_merits_operative.json'))}
check(4 in ICO['Masacre de El Mozote']['arts'], 'El Mozote merits report 177/10: Article 4 in the conclusions')
check({a for a in ICO['Muelle Flores']['arts'] if a > 2} == {8, 21, 25}, 'Muelle Flores report 3/17: Articles 8, 21 and 25')
check(ICO['AMIA']['equality'], 'AMIA report 187/20: equality (Article 24) found')

# ---- consistency across pages
def text(path):
    h = open(f'{SITE}{path}index.html').read()
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))
FM = json.load(open(f'{ANALYSIS}/findings_more_numbers.json'))
cmp_, cites = text('/compared/'), text('/findings/who-cites-whom/')
for a, b in ((FM['afIA'], FM['nA']), (FM['iaAF'], FM['nI'])):
    check(f'{a} of {b}' in cmp_ and f'{a} of {b}' in cites, f'"{a} of {b}" appears on both Compared and Who cites whom')
F2 = json.load(open(f'{WORK}/finding2.json'))
check(f"{F2['ma']:.1f} vs {F2['mi']:.1f} years" in text('/'), 'homepage delay card matches Finding 2')
check(f"({F2['na']} decisions)" in text('/findings/'), 'findings index matches Finding 2 count')
N = json.load(open(f'{ANALYSIS}/stories_numbers.json'))
af_page = text('/africa/')
check('Mauritania; Malawi' not in af_page and 'Mauritania, 2000' in af_page, 'Mauritania expulsions decision shown against Mauritania only, not Malawi')
check('<p class="meta">. ' not in open(f'{SITE}/americas/index.html').read(), 'every Inter-American landmark has a year')

# ---- every CSV a page links to exists, and its rows match the page counts
for page in ['/', '/africa/', '/americas/', '/compared/', '/accountability/', '/findings/two-commissions-two-clocks/', '/method/']:
    h = open(f'{SITE}{page}index.html').read()
    for href in re.findall(r'href="([^"]+\.csv)"', h):
        p = href if href.startswith('/') else page + href
        check(os.path.exists(SITE + p), f'{page} links to {p}')
rows = list(csv.DictReader(open(f'{SITE}/compared/inter-american-cases-rights.csv')))
check(sum(r['status'] == 'counted' for r in rows) == N['ni'], 'Inter-American CSV has one counted row per case on the pages')
rows = list(csv.DictReader(open(f'{SITE}/compared/african-decisions-rights.csv')))
check(len(rows) == N['na'], 'African CSV has one row per decision on the pages')
rows = list(csv.DictReader(open(f'{SITE}/findings/two-commissions-two-clocks/african-decisions.csv')))
check(sum(r['used'] == 'yes' for r in rows) == F2['na'], 'Finding 2 CSV marks the same decisions as used')

print(f'\n{len(fails)} failed' if fails else '\nall checks passed')
sys.exit(1 if fails else 0)
