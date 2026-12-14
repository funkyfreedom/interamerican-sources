"""Three findings: rights the two Commissions find violated; where the cases come from; who cites whom."""
import json, csv, re, collections, math, sys, unicodedata
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import page, write, e, SITE
from paths import S, A, ANALYSIS as D, PARENT
from iadata import IA, ia_has, af_states
GEO = os.environ.get('NE110', os.path.join(PARENT, 'geo', 'ne110.geojson'))          # Natural Earth 1:110m countries
AFMAP = os.environ.get('AFRICA_MAP', os.path.join(PARENT, 'africanstandards', 'africa.json'))  # from funkyfreedom/africanstandards
def pct(a, b): return 100 * a / b if b else 0
def norm(s): return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower().strip()

AF = [r for r in json.load(open(f'{D}/african_findings.json')) if r['arts']]
# Inter-American Commission: rights read from the conclusions of its merits reports (iachr_rights.py)
_ICOP = json.load(open(f'{D}/iachr_merits_operative.json'))
IC = [dict(r, arts=[a for a in r['arts'] if 3 <= a <= 26], eq=r['equality']) for r in _ICOP if r['arts']]
IC_LEFT_OUT = [r for r in _ICOP if not r['arts']]
CT = {c['title']: c for c in IA}   # Court: rights read from the operative paragraphs

def _often(r):
    """How many times as often, in words, rounded to the nearest whole ratio (audit of 6 December 2026)."""
    k = round(r['afp'] / r['amp']) if r['amp'] else 0
    return {2: 'about twice as often', 3: 'about three times as often', 4: 'about four times as often'}.get(k, 'more often')

CAT = [('Life', [4], [4]), ('Torture and dignity', [5], [5]), ('Personal liberty', [6], [7]),
       ('Fair trial and judicial protection', [7], [8, 25]), ('Equality and non-discrimination', [2, 3], [24]),
       ('Expression and information', [9], [13]), ('Association and assembly', [10, 11], [15, 16]),
       ('Movement, residence, expulsion', [12], [22]), ('Political participation', [13], [23]),
       ('Property and land', [14], [21]), ('Work, health, education', [15, 16, 17], [26]),
       ('Family and children', [18], [17, 19])]
AF10 = [r for r in AF if r['year'] >= 2010]
both = [(c, CT[c['title']]) for c in IC if c['title'] in CT]
rows = []
for lab, a, b in CAT:
    na = sum(1 for r in AF10 if set(r['arts']) & set(a)); ni = sum(1 for r in IC if ia_has(r, lab, b))
    com = [(c, t) for c, t in both if ia_has(c, lab, b)]
    agree = sum(1 for c, t in com if ia_has(t, lab, b))
    added = sum(1 for c, t in both if ia_has(t, lab, b) and not ia_has(c, lab, b))
    rows.append(dict(label=lab, afp=pct(na, len(AF10)), amp=pct(ni, len(IC)), af=na, am=ni, com=len(com), agree=agree, added=added))
def core(a): return {x for x in a if 3 <= x <= 26}
tot = sum(len(core(c['arts'])) for c, t in both); ag = sum(len(core(c['arts']) & core(t['arts'])) for c, t in both)
added_all = sum(len(core(t['arts']) - core(c['arts'])) for c, t in both)
R = {r['label']: r for r in rows}
yrs = sorted(c['sub'] for c in IC if c['sub'])

def paired(rows, la, lb, na, nb):
    h = f'<div class="legend"><span><i style="background:var(--afc)"></i>{e(la)} ({na})</span><span><i style="background:var(--amc)"></i>{e(lb)} ({nb})</span></div>'
    for r in rows:
        h += (f'<div class="pb"><div class="pb-l">{e(r["label"])}</div>'
              f'<div class="pb-r"><span class="bar af" style="width:{r["afp"]*0.85:.1f}%"></span><b>{r["afp"]:.0f}%</b></div>'
              f'<div class="pb-r"><span class="bar am" style="width:{r["amp"]*0.85:.1f}%"></span><b>{r["amp"]:.0f}%</b></div></div>')
    return h

agree_rows = sorted([r for r in rows if r['com'] >= 6], key=lambda r: -r['agree'] / r['com'])
agree_html = '<div class="legend"><span><i style="background:var(--amc)"></i>Court also found it</span><span><i style="background:#d9d4ca"></i>Court did not</span></div>'
for r in agree_rows:
    sh = pct(r['agree'], r['com'])
    agree_html += f'<div class="pb"><div class="pb-l">{e(r["label"])}<br><span class="sm">{r["agree"]} of {r["com"]} cases</span></div><div class="pb-r" style="grid-row:span 2"><span style="display:flex;width:80%;height:16px;border-radius:3px;overflow:hidden;flex:none"><span style="width:{sh:.1f}%;background:var(--amc)"></span><span style="width:{100-sh:.1f}%;background:#d9d4ca"></span></span><b>{sh:.0f}%</b></div></div>'

rated = sorted([r for r in rows if r['com'] >= 6], key=lambda r: r['agree'] / r['com'])
low = rated[0]; sure = [r for r in rated if r['agree'] / r['com'] >= 0.95]
SHORT = {'Movement, residence, expulsion': 'movement and expulsion', 'Family and children': 'family and children',
         'Fair trial and judicial protection': 'fair trial', 'Personal liberty': 'liberty', 'Torture and dignity': 'torture'}
def low1(t): return SHORT.get(t, t[0].lower() + t[1:])
def and_list(xs): return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]
EQ, WK = R["Equality and non-discrimination"], R["Work, health, education"]
BULLETS = (f'<li><b>{e(low["label"])} is where they part most.</b> The Court confirmed the Commission’s finding in {low["agree"]} of {low["com"]} cases, the lowest rate of any right.</li>'
           f'<li><b>The Court also finds discrimination on its own.</b> The Court found discrimination in {EQ["added"]} cases where its Commission had not, and confirmed {EQ["agree"]} of the Commission’s {EQ["com"]} findings.</li>'
           f'<li><b>Social rights are where the Court leads.</b> The Court found work, health or education rights violated in {WK["added"]} cases where its Commission had not, after it began applying Article 26 directly in 2017.</li>'
           + (f'<li><b>{e(and_list([low1(r["label"]) for r in sure]).capitalize())} are near certain.</b> When the Commission finds them, the Court agrees in 95% of cases or more.</li>' if sure else ''))
ld = lambda t: [{"@type": "Article", "headline": t, "author": {"@id": "https://africamericas.org/#author"}, "datePublished": "2026-12-02", "inLanguage": "en"}]
b1 = f'''<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/findings/">Findings</a></nav>
<p class="tag">Finding 3 · Both Commissions</p>
<h1>What the two Commissions find</h1>
<p class="lede">Since 2010 the African Commission and the Inter-American Commission have ruled on the same core rights: fair trial, torture, liberty, life. Beyond that, their findings diverge. The African Commission finds discrimination {_often(R["Equality and non-discrimination"])} ({R["Equality and non-discrimination"]["afp"]:.0f}% against {R["Equality and non-discrimination"]["amp"]:.0f}%), property violations {_often(R["Property and land"])} ({R["Property and land"]["afp"]:.0f}% against {R["Property and land"]["amp"]:.0f}%) and violations of social rights {_often(R["Work, health, education"])} ({R["Work, health, education"]["afp"]:.0f}% against {R["Work, health, education"]["amp"]:.0f}%). The Inter-American Commission finds a denial of justice in nearly every case.</p>
<div class="grid">
<div class="card af"><p class="sm">Discrimination found</p><p class="kpi af">{R["Equality and non-discrimination"]["afp"]:.0f}% vs {R["Equality and non-discrimination"]["amp"]:.0f}%</p><p>African Commission against Inter-American Commission.</p></div>
<div class="card af"><p class="sm">Work, health or education</p><p class="kpi af">{R["Work, health, education"]["afp"]:.0f}% vs {R["Work, health, education"]["amp"]:.0f}%</p><p>Social rights are part of the African Charter from the start.</p></div>
<div class="card am"><p class="sm">Fair trial or judicial protection</p><p class="kpi am">{R["Fair trial and judicial protection"]["amp"]:.0f}%</p><p>of Inter-American merits reports, against {R["Fair trial and judicial protection"]["afp"]:.0f}% in Africa.</p></div>
</div>

<h2>Rights found violated, Commission by Commission</h2>
<p>Share of decisions finding each right violated. African Commission: {len(AF10)} decisions since 2010 that find a violation. Inter-American Commission: {len(IC)} merits reports in cases it sent to the Court between {yrs[0]} and {yrs[-1]}.</p>
<figure>{paired(rows, "African Commission, since 2010", "Inter-American Commission, merits reports", len(AF10), len(IC))}<figcaption>African Commission: rights in the operative part of each decision. Inter-American Commission: rights found violated in the conclusions of its merits report, read with the same rules as the Court's judgments, so a finding of discrimination under Article 1.1 counts as equality. {len(IC_LEFT_OUT)} reports whose conclusions could not be read are left out. The general obligation articles are not counted. <a href="inter-american-commission-reports.csv">Every report, with its conclusions quoted (CSV)</a>. <a href="/method/#rights">How rights are matched</a>.</figcaption></figure>

<h2>Does the Court agree with its Commission?</h2>
<p>In {len(both)} cases we have both the Inter-American Commission’s findings (read from the conclusions of its merits report) and the Court’s (read from the operative paragraphs of its judgment). Of the {tot} article findings the Commission made, the Court confirmed <b>{ag}</b> ({pct(ag, tot):.0f}%), and found {added_all} violations the Commission had not.</p>
<figure>{agree_html}<figcaption>For each right the Commission found violated, the share of cases in which the Court also found it. Rights the Commission found in fewer than six of these cases are left out.</figcaption></figure>
<ul>
{BULLETS}
</ul>
<p class="note">The samples cover different years and different filters. The Inter-American figures cover only cases that reached the Court, because most merits reports are confidential until then. The African figures cover every published decision that finds a violation. Read them as what each Commission ends up deciding, not as how often violations occur.</p>'''
write('/findings/what-the-commissions-find/', page('/findings/what-the-commissions-find/', 'What the African and Inter-American Commissions find violated | Africamericas',
      'Rights the African Commission and the Inter-American Commission find violated since 2010, side by side, and how often the Inter-American Court agrees with its Commission.',
      b1, og_type='article', ld=ld('What the two Commissions find'), current='/findings/'))

# ---------------------------------------------------------------- countries
ne = json.load(open(GEO))['features']
NE = {}
for f in ne:
    p = f['properties']; NE[p['ISO_A2_EH']] = p
AFNAME = {'Democratic Republic of the Congo': 'CD', 'Republic of the Congo': 'CG', 'The Gambia': 'GM', "Côte d'Ivoire": 'CI', 'Eswatini': 'SZ', 'Cabo Verde': 'CV', 'Tanzania': 'TZ'}
for k, p in NE.items():
    for nm in (p['NAME'], p['ADMIN'], p['NAME_LONG']):
        AFNAME.setdefault(nm, k)
idx = [r for r in csv.DictReader(open(f'{A}/index.csv')) if r['type'] == 'Decisions on Communications']
DL = {r['sharedId']: r for r in json.load(open(f'{A}/digital_library_records.json'))}
seen = set(); dec = collections.defaultdict(lambda: collections.Counter())
for r in idx:
    key = tuple(sorted(set(re.findall(r'\b\d{1,3}/\d{2,4}\b', r['title'])))) or (r['record'],)
    if key in seen: continue
    seen.add(key)
    for s in [s.strip() for s in r['states'].split(';') if s.strip()]:
        if r['title'].startswith('Malawi Africa Association') and s == 'Malawi': continue
        dec[s]['decided'] += 1
for r in AF:
    for s in [s.strip() for s in r['states'].split(';') if s.strip()]:
        if r['title'].startswith('Malawi Africa Association') and s == 'Malawi': continue
        dec[s]['violation'] += 1
        dec[s]['v' + str((r['year'] // 10) * 10 if r['year'] < 2010 else (2010 if r['year'] < 2018 else 2018))] += 1
cases = json.load(open(f'{S}/records/case.json'))
ia = collections.defaultdict(collections.Counter)
for c in cases:
    ctry = (c['metadata'].get('país') or [{}])[0].get('label', '')
    if ctry: ia[ctry]['court_cases'] += 1
for c in CT.values(): ia[c['country']]['violation'] += 1
for c in _ICOP: ia[c['country']]['merits_report'] += 1
IANAME = {'Dominican Republic': 'DO', 'Trinidad and Tobago': 'TT', 'Barbados': 'BB', 'Haiti': 'HT', 'Suriname': 'SR'}
for k, p in NE.items():
    for nm in (p['NAME'], p['ADMIN']): IANAME.setdefault(nm, k)
afmap = json.load(open(AFMAP))

def scale(v, mx, rgb):
    if not v: return '#ece8e1'
    t = 0.18 + 0.82 * math.sqrt(v / mx)
    r, g, b = rgb
    return f'rgb({int(255-(255-r)*t)},{int(255-(255-g)*t)},{int(255-(255-b)*t)})'
def bbox_paths(ds):
    xs, ys = [], []
    for d in ds:
        nums = list(map(float, re.findall(r'-?\d+\.?\d*', d)))
        xs += nums[0::2]; ys += nums[1::2]
    return min(xs), min(ys), max(xs), max(ys)
# Africa map
afv = {AFNAME.get(s): c['violation'] for s, c in dec.items() if AFNAME.get(s)}
mx = max(afv.values())
x0, y0, x1, y1 = bbox_paths([v['d'] for v in afmap.values()])
iso2name = {v: k for k, v in AFNAME.items() if len(v) == 2}
paths = ''
for k, v in afmap.items():
    nm = {'CD': 'Democratic Republic of the Congo', 'CG': 'Republic of the Congo', 'GM': 'The Gambia', 'CI': "Côte d'Ivoire", 'SZ': 'Eswatini', 'TZ': 'Tanzania', 'EH': 'Western Sahara'}.get(k) or (NE.get(k, {}).get('NAME') or k)
    n = afv.get(k, 0)
    paths += f'<path d="{v["d"]}" fill="{scale(n, mx, (192,82,43))}" stroke="#fff" stroke-width="0.8"><title>{e(nm)}: {n} decision{"s" if n != 1 else ""} finding a violation</title></path>'
afsvg = f'<svg viewBox="{x0-5:.0f} {y0-5:.0f} {x1-x0+10:.0f} {y1-y0+10:.0f}" role="img" aria-label="Map of Africa shaded by the number of African Commission decisions finding a violation by each state">{paths}</svg>'
# Americas map from Natural Earth
def proj(lon, lat): return ((lon + 118) * 6.2, (33.5 - lat) * 6.4)
def geom_path(g):
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    out = ''
    for poly in polys:
        for ring in poly[:1]:
            pts = [proj(x, y) for x, y in ring]
            if all(p[0] < 0 or p[0] > 540 or p[1] < 0 or p[1] > 590 for p in pts): continue
            out += 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'
    return out
iav = {IANAME.get(s): c['court_cases'] for s, c in ia.items() if IANAME.get(s)}
mx2 = max(iav.values())
ampaths = ''
for f in ne:
    p = f['properties']
    if p['CONTINENT'] not in ('South America', 'North America') or p['ISO_A2_EH'] in ('US', 'CA', 'GL'): continue
    d = geom_path(f['geometry'])
    if not d: continue
    n = iav.get(p['ISO_A2_EH'], 0)
    ampaths += f'<path d="{d}" fill="{scale(n, mx2, (43,76,155))}" stroke="#fff" stroke-width="0.8"><title>{e(p["NAME"])}: {n} case{"s" if n != 1 else ""} at the Court</title></path>'
amsvg = f'<svg viewBox="0 0 540 590" role="img" aria-label="Map of Latin America and the Caribbean shaded by the number of cases at the Inter-American Court">{ampaths}</svg>'

def pop(nm, table):
    k = table.get(nm); p = NE.get(k, {}).get('POP_EST')
    return p if p and p > 1_000_000 else None
aftab = sorted(((s, c) for s, c in dec.items()), key=lambda x: (-x[1]['violation'], -x[1]['decided']))
iatab = sorted(((s, c) for s, c in ia.items()), key=lambda x: -x[1]['court_cases'])
def tr_af(s, c):
    p = pop(s, AFNAME); per = f'{c["violation"]/p*1e7:.1f}' if p and c['violation'] else ''
    return f'<tr><td>{e(s)}</td><td class="num">{c["decided"]}</td><td class="num">{c["violation"]}</td><td class="num">{c["v1990"] or ""}</td><td class="num">{c["v2000"] or ""}</td><td class="num">{c["v2010"] or ""}</td><td class="num">{c["v2018"] or ""}</td><td class="num">{per}</td></tr>'
def tr_ia(s, c):
    p = pop(s, IANAME); per = f'{c["court_cases"]/p*1e7:.1f}' if p else ''
    return f'<tr><td>{e(s)}</td><td class="num">{c["court_cases"]}</td><td class="num">{c["violation"] or ""}</td><td class="num">{c["merits_report"] or ""}</td><td class="num">{per}</td></tr>'
af_per = sorted(((s, c['violation'] / pop(s, AFNAME) * 1e7) for s, c in dec.items() if pop(s, AFNAME) and c['violation'] >= 3), key=lambda x: -x[1])[:5]
ia_per = sorted(((s, c['court_cases'] / pop(s, IANAME) * 1e7) for s, c in ia.items() if pop(s, IANAME) and c['court_cases'] >= 3), key=lambda x: -x[1])[:5]
au_none = sorted(iso2name.get(k) or NE.get(k, {}).get('NAME', k) for k in afmap if k not in afv and k != 'EH')
au_never = sorted(nm for nm in (NE.get(k, {}).get('NAME') for k in afmap if k != 'EH') if nm and nm not in dec and AFNAME.get(nm) not in {AFNAME.get(s) for s in dec})
nAFstates = len([s for s, c in dec.items() if c['violation']])
b2 = f'''<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/findings/">Findings</a></nav>
<p class="tag">Finding 4 · Country by country</p>
<h1>Where the cases come from</h1>
<p class="lede">In both systems a handful of states account for most of the cases. In Africa they are states of long conflicts and long rule: Nigeria, Sudan, DR Congo, Burundi, Egypt and Cameroon. In the Americas, Peru leads, followed by Ecuador, Guatemala, Argentina, Venezuela and Colombia. Brazil and Mexico, the two largest countries, have about one case per 10 million people; Peru has twenty.</p>
<div class="two">
<figure><p class="af-t"><b>African Commission</b>: decisions finding a violation, by state</p>{afsvg}<figcaption>Darker means more decisions. Nigeria has the most ({dec["Nigeria"]["violation"]}). Hover or tap a state for its number.</figcaption></figure>
<figure><p class="am-t"><b>Inter-American Court</b>: cases, by state</p>{amsvg}<figcaption>Darker means more cases. Peru has the most ({ia["Peru"]["court_cases"]}). The United States and Canada are not parties to the American Convention.</figcaption></figure>
</div>

<h2>Concentration</h2>
<div class="grid2">
<div class="card af"><p class="kpi af">{pct(sum(c["violation"] for s, c in aftab[:5]), sum(c["violation"] for s, c in aftab)):.0f}%</p><p>of the state findings of the African Commission concern five states: {e(", ".join(s for s, c in aftab[:5]))}. {nAFstates} states have at least one decision finding a violation.</p></div>
<div class="card am"><p class="kpi am">{pct(sum(c["court_cases"] for s, c in iatab[:5]), sum(c["court_cases"] for s, c in iatab)):.0f}%</p><p>of Inter-American Court cases concern five states: {e(", ".join(s for s, c in iatab[:5]))}.</p></div>
</div>

<h2>Per person</h2>
<p>Raw counts favour large countries. Per 10 million people (states over one million, at least three cases), the ranking changes:</p>
<div class="two">
<div><p class="af-t"><b>African Commission</b></p>{"".join(f'<div class="hb"><span>{e(s)}</span><div class="pb-r"><span class="bar af" style="width:{70*v/af_per[0][1]:.1f}%"></span><b>{v:.1f}</b></div></div>' for s, v in af_per)}</div>
<div><p class="am-t"><b>Inter-American Court</b></p>{"".join(f'<div class="hb"><span>{e(s)}</span><div class="pb-r"><span class="bar am" style="width:{70*v/ia_per[0][1]:.1f}%"></span><b>{v:.1f}</b></div></div>' for s, v in ia_per)}</div>
</div>
<p class="sm">Population: Natural Earth estimates. Decisions finding a violation per 10 million people (Africa); Court cases per 10 million people (Americas).</p>

<h2>Every state</h2>
<details open><summary>African Commission, by state</summary>
<div class="tw"><table><thead><tr><th scope="col">State</th><th scope="col">Decisions</th><th scope="col">Violation found</th><th scope="col">1990s</th><th scope="col">2000s</th><th scope="col">2010–17</th><th scope="col">2018–26</th><th scope="col">Per 10M people</th></tr></thead><tbody>{"".join(tr_af(s, c) for s, c in aftab)}</tbody></table></div>
<p class="sm">Decisions: all decisions on communications, after merging duplicate versions, including inadmissible ones. Violation found: decisions whose operative part finds a violation. African Union states with no decision on a communication in our data: {e(", ".join(au_never) or "none")}.</p></details>
<details><summary>Inter-American Court, by state</summary>
<div class="tw"><table><thead><tr><th scope="col">State</th><th scope="col">Cases at the Court</th><th scope="col">Rights coded as violated</th><th scope="col">Commission merits report coded</th><th scope="col">Cases per 10M people</th></tr></thead><tbody>{"".join(tr_ia(s, c) for s, c in iatab)}</tbody></table></div>
<p class="sm">Cases at the Court: SUMMA case records by state. The other two columns count cases where CEJIL has coded the rights found violated by the Court or by the Commission’s merits report.</p></details>
<p class="sm">Read the country stories in <a href="/africa/">Africa</a> and <a href="/americas/">the Americas</a>.</p>'''
write('/findings/where-the-cases-come-from/', page('/findings/where-the-cases-come-from/', 'Where African and Inter-American human rights cases come from | Africamericas',
      'Country by country: which states the African Commission and the Inter-American Court rule against most, how that changed, and the ranking per person.',
      b2, og_type='article', ld=ld('Where the cases come from'), current='/findings/'))

# ---------------------------------------------------------------- citations
# Data from analysis/citations_v2.py: every decision and judgment named, the passage kept in who_cites_whom.csv.
CB = json.load(open(f'{D}/citations_by_system.json'))
AR = [a for a in CB['A'] if a['words'] > 3000 and a['year'] >= 2000]; IR = CB['I']
CITES = json.load(open(f'{D}/ia_cites_african.json'))
inmain = [r for r in CITES if not r[6]]            # cited in the judgment itself
iacomm = [r for r in inmain if r[3]]               # ... and naming the African Commission
iacourt_only = [r for r in inmain if not r[3]]     # ... naming only the African Court
iaop = [r for r in CITES if r[6]]                  # cited only in a judge's separate opinion
def per(y, cuts):
    for a, b in cuts:
        if a <= y <= b: return (a, b)
cuts = [(2000, 2009), (2010, 2017), (2018, 2026)]
def grid(rows, keys, colors):
    h = ''
    for p in cuts:
        Rr = [r for r in rows if per(r['year'], cuts) == p]
        if not Rr: continue
        h += f'<div class="pb"><div class="pb-l" style="grid-row:auto"><b>{p[0]}–{str(p[1])[2:]}</b><br><span class="sm">{len(Rr)} decisions</span></div><div>'
        for k, col in zip(keys, colors):
            v = pct(sum(r['hits'][k] for r in Rr), len(Rr))
            h += f'<div class="pb-r" style="margin:3px 0"><span class="bar" style="background:{col};width:{v*0.6:.1f}%"></span><b>{v:.0f}%</b> <span>{e(k)}</span></div>'
        h += '</div></div>'
    return h
keys = ['European Court', 'UN Human Rights Committee']
af_g = grid(AR, ['Inter-American system'] + keys, ['var(--amc)', '#7a756c', '#b5afa4'])
ia_g = grid(IR, ['African system'] + keys, ['var(--afc)', '#7a756c', '#b5afa4'])
nA = len(AR); nI = len(IR)
afIA = sum(a['hits']['Inter-American system'] for a in AR); afEU = sum(a['hits']['European Court'] for a in AR); afUN = sum(a['hits']['UN Human Rights Committee'] for a in AR)
iaAF = sum(a['hits']['African system'] for a in IR); iaEU = sum(a['hits']['European Court'] for a in IR)
iaUN = sum(a['hits']['UN Human Rights Committee'] for a in IR)
# One table for the whole finding: who cites (rows) and whom (columns), over all years. The periods follow below.
def wc_cell(v, n):
    sh = pct(v, n)
    return (f'<td style="background:rgba(168,68,31,{sh / 100 * .55:.2f})"><b style="display:block;font-size:1.5rem;line-height:1.15;color:var(--ink)">{sh:.0f}%</b>'
            f'<span style="font-size:13px;color:var(--ink)">{v} of {n}</span></td>')
WC_OWN = '<td style="color:var(--muted);font-size:13px;background:#f6f5f1">its own system</td>'
wc_table = f"""<h2>Who cites whom, at a glance</h2>
<p>Read across a row to see whom a body draws on. Each cell is the share of that body’s decisions that name the other, over all years.</p>
<table class="heat wcw" aria-label="Share of decisions that cite each body. Rows cite, columns are cited.">
<thead><tr><th scope="col">Who cites</th><th scope="col">African system</th><th scope="col">Inter-American system</th><th scope="col">European Court</th><th scope="col">UN Human Rights Committee</th></tr></thead>
<tbody>
<tr><th scope="row"><a href="#african-commission">African Commission</a><br><span class="sm">{nA} reasoned decisions, 2000 to 2026</span></th>{WC_OWN}{wc_cell(afIA, nA)}{wc_cell(afEU, nA)}{wc_cell(afUN, nA)}</tr>
<tr><th scope="row"><a href="#inter-american-court">Inter-American Court</a><br><span class="sm">{nI} judgments</span></th>{wc_cell(iaAF, nI)}{WC_OWN}{wc_cell(iaEU, nI)}{wc_cell(iaUN, nI)}</tr>
</tbody></table>
<p class="sm">A darker cell means a body is cited more often. <a href="#court-cites-africa">See the {iaAF} Inter-American judgments that cite the African system</a>.</p>"""
short = lambda t: re.split(r"\.\s*(?:IACourt\s+)?[Jj]udg[e]?ment|[Jj]udg[e]?ment", t)[0].strip()
lst = ''.join(f'<li><a href="{h}">{e(short(t))}</a> ({e(c)}, {d[:4]}){": cites " + e(", ".join(x)) if x else ""}</li>' for d, t, c, _, x, h, _o in iacomm)
lst_court = ', '.join(f'<a href="{h}">{e(short(t))}</a> ({d[:4]})' for d, t, c, _, x, h, _o in iacourt_only)
lst_op = ', '.join(f'<a href="{h}">{e(short(t))}</a> ({d[:4]})' for d, t, c, _, x, h, _o in iaop)
import shutil
os.makedirs(f'{SITE}/findings/who-cites-whom', exist_ok=True)
shutil.copy(f'{D}/who_cites_whom.csv', f'{SITE}/findings/who-cites-whom/who-cites-whom.csv')
b3 = f"""<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/findings/">Findings</a></nav>
<p class="tag">Finding 5 · Dialogue</p>
<h1>Who cites whom</h1>
<p class="lede">The African Commission draws on all its peers. The European Court appears in {pct(afEU, nA):.0f}% of its reasoned decisions, the UN Human Rights Committee in {pct(afUN, nA):.0f}% and the Inter-American system in {pct(afIA, nA):.0f}%. The Inter-American Court draws on Europe and the UN, and rarely on Africa: it cites the European Court of Human Rights in {pct(iaEU, nI):.0f}% of its judgments and the African Commission or Court in {pct(iaAF, nI):.0f}%.</p>
{wc_table}

<h2 id="african-commission">Whom the African Commission cites</h2>
<p>Share of its reasoned decisions that refer to each body, by period.</p>
<figure>{af_g}<figcaption>A decision counts if it names the body or, for the Inter-American system, Velásquez Rodríguez. Decisions under 3,000 words, mostly short rulings from the 1990s, are left out.</figcaption></figure>

<h2 id="inter-american-court">Whom the Inter-American Court cites</h2>
<figure>{ia_g}<figcaption>All {nI} judgments in SUMMA, by year of judgment. The African system means the African Commission or the African Court on Human and Peoples’ Rights. Only the judgment itself is counted, in every language version SUMMA holds.</figcaption></figure>

<h2 id="court-cites-africa">When the Court does cite Africa</h2>
<p>{iaAF} judgments cite the African system in the judgment itself. Here are the {len(iacomm)} that cite the African Commission by name, and the African decisions we could identify in them. They cluster on indigenous land (Endorois, Ogoni), mass expulsions and nationality (Mauritania, the Nubians of Kenya), amnesty laws, slavery, fair trial and freedom of expression.</p>
<ul>{lst}</ul>
<p>{len(iacourt_only)} more cite the African Court and not the Commission: {lst_court}.</p>
<p>In {len(iaop)} other judgments the African system appears only in a judge’s separate opinion, and they are left out of the count: {lst_op}.</p>
<p><a href="/findings/who-cites-whom/who-cites-whom.csv">Download every decision and judgment, with the passage found (CSV)</a>.</p>
<p class="note">Counts look for names in the text, in English, French, Spanish and Portuguese. They include citations in footnotes and of general standards, and miss citations by case number alone or in badly scanned text, so each figure is a minimum. They measure attention, not agreement. Recounted on 6 December 2026: the first count missed short citation forms and some language versions.</p>"""
write('/findings/who-cites-whom/', page('/findings/who-cites-whom/', 'Who cites whom: the African and Inter-American systems | Africamericas',
      'How often the African Commission cites the Inter-American system, and the Inter-American Court cites Africa and Europe, by period, with every Court judgment that cites the African Commission.',
      b3, og_type='article', ld=ld('Who cites whom'), current='/findings/'))
json.dump(dict(rights=rows, agree=[tot, ag, added_all], af10=len(AF10), ic=len(IC), au_never=au_never, af_per=af_per, ia_per=ia_per,
               afIA=afIA, nA=nA, iaAF=iaAF, iaEU=iaEU, nI=nI, ia_comm=len(iacomm), ia_opinion_only=len(iaop)), open(f'{D}/findings_more_numbers.json', 'w'), ensure_ascii=False, indent=1)
import csv as _csv
with open(f'{SITE}/findings/what-the-commissions-find/inter-american-commission-reports.csv', 'w', newline='') as fh:
    w = _csv.writer(fh)
    w.writerow(['case', 'country', 'year_sent_to_court', 'articles_found_violated', 'discrimination_finding', 'conclusions', 'report_pages', 'cejil_summa_articles', 'status'])
    for r in sorted(_ICOP, key=lambda r: (r['sub'] or 0, r['title'])):
        w.writerow([r['title'].strip(), r['country'], r['sub'], ' '.join(str(a) for a in r['arts'] if 3 <= a <= 26),
                    'yes' if (r['equality'] or 24 in r['arts']) else 'no', ' | '.join(p['text'] for p in r['points']),
                    ' '.join(f"https://africamericas.org/doc/{x['file'][:-4]}/" for x in r['reports']),
                    ' '.join(str(a) for a in r['cejil'] if 3 <= a <= 26), 'counted' if r['arts'] else 'left out: ' + r['status']])
print('ok', len(AF10), len(IC), tot, ag, added_all, af_per, ia_per, au_never, afIA, nA, iaAF, iaEU, nI)
