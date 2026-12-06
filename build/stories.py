"""Story pages for africamericas.org: home, Africa, Americas, Compared, Accountability.
Every number is computed here from analysis/ and the SUMMA / ACHPR source repos, and every count
has a CSV beside the page it appears on."""
import json, csv, re, collections, unicodedata, os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import page, write, e, SITE
from paths import S, A, ANALYSIS as D
from iadata import IA, IA_LEFT_OUT, ia_has, af_states, EQUALITY
def norm(s): return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower().strip()
def pct(a, b): return 100 * a / b if b else 0

# ---------------------------------------------------------------- data
AF = [r for r in json.load(open(f'{D}/african_findings.json')) if r['arts']]
MEAS = json.load(open(f'{D}/compliance_measures.json'))
IACITE = json.load(open(f'{D}/ia_citations.json'))
idx = [r for r in csv.DictReader(open(f'{A}/index.csv')) if r['type'] == 'Decisions on Communications']
byrec = {r['record']: r for r in idx}
recs = {x['sharedId']: x for x in csv.DictReader(open(f'{S}/index.csv'))}
CJ = json.load(open(f'{S}/records/court_judgment.json'))
files = collections.defaultdict(list)
for f in csv.DictReader(open(f'{S}/files.csv')):
    files[(f['kind'], f['record'])].append(f)

CAT = [('Life', [4], [4]), ('Torture and dignity', [5], [5]), ('Personal liberty', [6], [7]),
       ('Fair trial and judicial protection', [7], [8, 25]), ('Equality and non-discrimination', [2, 3], [24]),
       ('Expression and information', [9], [13]), ('Association and assembly', [10, 11], [15, 16]),
       ('Movement, residence, expulsion', [12], [22]), ('Political participation', [13], [23]),
       ('Property and land', [14], [21]), ('Work, health, education', [15, 16, 17], [26]),
       ('Family and children', [18], [17, 19]), ('Religion and conscience', [8], [12]),
       ('Peoples’ rights (land, resources, development)', [19, 20, 21, 22, 23, 24], []),
       ('Independence of the courts', [26], []), ('Name, nationality, legal personality', [], [3, 18, 20]),
       ('Honour and privacy', [], [11])]
NA, NI = len(AF), len(IA)
RIGHTS = []
for lab, a, b in CAT:
    na = sum(1 for r in AF if set(r['arts']) & set(a)); ni = sum(1 for r in IA if ia_has(r, lab, b))
    RIGHTS.append(dict(label=lab, af=na, am=ni, afp=pct(na, NA), amp=pct(ni, NI), afa=a, ama=b))

def states(r): return af_states(r)
AFC = collections.Counter(s for r in AF for s in states(r))
IAC = collections.Counter(r['country'] for r in IA)

# periods
def period(y, cuts):
    for a, b in cuts:
        if y and a <= y <= b: return (a, b)
CUT_AF = [(1990, 1999), (2000, 2009), (2010, 2017), (2018, 2026)]
CUT_IA = [(1986, 1999), (2000, 2009), (2010, 2017), (2018, 2026)]
def plabel(p): return f'{p[0]}–{str(p[1])[2:]}'

AF_GROUPS = [('Life', [4]), ('Torture and dignity', [5]), ('Arbitrary detention', [6]), ('Fair trial', [7]),
             ('Independence of the courts', [26]), ('Expression', [9]), ('Association and assembly', [10, 11]),
             ('Political participation', [13]), ('Expulsion and movement', [12]), ('Equality', [2, 3]),
             ('Property and land', [14]), ('Work, health, education', [15, 16, 17]), ('Family', [18]),
             ('Peoples’ rights', [19, 20, 21, 22, 23, 24])]
IA_GROUPS = [('Disappearances', ['Forced disappearance']),
             ('Killings by state agents', ['Extrajudicial execution', 'Use of force']),
             ('Torture and detention', ['Torture and cruel, inhuman or degrading treatment', 'Detention conditions', 'Deprivation of liberty', 'Pretrial detention']),
             ('Military courts, anti-terror laws', ['Military jurisdiction', 'Antiterrorism law', 'State of emergency', 'Special jurisdiction']),
             ('Amnesty laws', ['Amnesty']),
             ('Fair process, judges, dismissals', ['Right to appeal the judgment   ', 'Effective judicial protection', 'Administrative process', 'Technical defense', 'Judges', 'Public official dismission']),
             ('Expression and defenders', ['Freedom of expression', 'Journalists', 'Access to public information', 'Human rights defenders', 'Threats and harassment', 'Acceso a informacion']),
             ('Women and gender', ['Gender violence', 'Stereotypes', 'Reproductive rights']),
             ('Children', ['Childhood']),
             ('Indigenous peoples and land', ['Indigenous peoples', 'Property', 'Right to consultation', 'Environment']),
             ('Work, health, social rights', ['Labour rights', 'Health', 'Trade union', 'Seguridad social', 'Education', 'Poverty']),
             ('Discrimination, sexual orientation', ['Discrimination', 'Sexual orientation', 'Afrodescendents', 'Disability']),
             ('Migrants, nationality, displacement', ['Migrants', 'Nationality', 'Consular assistance', 'Extradiction', 'Forced displacement'])]

def heat_af():
    cols = []
    for p in CUT_AF:
        R = [r for r in AF if period(r['year'], CUT_AF) == p]
        cols.append((p, R))
    rows = [(g, [pct(sum(1 for r in R if set(r['arts']) & set(a)), len(R)) for p, R in cols]) for g, a in AF_GROUPS]
    return cols, rows
IA_D = [r for r in IA if r['desc']]
def heat_ia():
    cols = []
    for p in CUT_IA:
        R = [r for r in IA_D if period(r['sub'], CUT_IA) == p]
        cols.append((p, R))
    rows = [(g, [pct(sum(1 for r in R if set(r['desc']) & set(a)), len(R)) for p, R in cols]) for g, a in IA_GROUPS]
    return cols, rows

# citations inside each system
AFCITE = collections.Counter(); AFCITERS = collections.defaultdict(list); num = {}
for r in idx:
    for a, b in re.findall(r'\b(\d{1,3})\s*/\s*(\d{2,4})\b', r['title']):
        num.setdefault((int(a), int(b[-2:])), r)
seen = set()
for r in idx:
    key = tuple(sorted(set(re.findall(r'\b\d{1,3}/\d{2,4}\b', r['title'])))) or (r['record'],)
    if key in seen: continue
    seen.add(key)
    own = {(int(a), int(b[-2:])) for a, b in re.findall(r'\b(\d{1,3})\s*/\s*(\d{2,4})\b', r['title'])}
    tx = open(f"{A}/{r['file']}", errors='ignore').read()
    found = {(int(a), int(b[-2:])) for a, b in re.findall(r'\b(\d{1,3})\s*/\s*(\d{2,4})\b', tx)}
    cited = set()
    for k in (found & set(num)) - own:
        cited.add(num[k]['record'])
    for c in cited: AFCITE[c] += 1; AFCITERS[c].append(r)
N_AF_DECISIONS = len(seen)

# Inter-American judgments: count, links, dates
def judgments():
    out = {}
    for (k, rid), fs in files.items():
        if k != 'court_judgment': continue
        fs.sort(key=lambda f: f['language'] != 'spa'); out[rid] = fs[0]
    return out
JF = judgments(); N_IA_J = len(JF)
FILEREC = {f['filename']: f['record'] for fs in files.values() for f in fs}
def ia_case(key):
    k = norm(key)
    return next((c for c in IA if norm(c['title']) == k), None) or next((c for c in IA if norm(c['title']).startswith(k[:14]) or k[:14] in norm(c['title'])), None)
def merits(key):
    """Date and page of the first merits judgment of the case, from the judgments the rights were read from."""
    c = ia_case(key)
    if not c or not c['judgments']: return None, None
    got = []
    for j in c['judgments']:
        rid = FILEREC.get(j['file'])
        if rid and rid in JF: got.append((recs[rid]['date'] or '9999', '/doc/' + JF[rid]['filename'][:-4] + '/'))
    return sorted(got)[0] if got else (None, None)

# cross-citation (computed in the exploration and re-checked here)
IA_TXT_AFRICAN = 0; IA_TXT_AFRICAN_COMM = 0
for rid, f in JF.items():
    p = f"{S}/texts/court_judgment/{f['filename'][:-4]}.txt"
    if not os.path.exists(p): continue
    t = open(p, errors='ignore').read()
    if re.search(r'Comisi[óo]n Africana de Derechos Humanos|African Commission on Human', t): IA_TXT_AFRICAN_COMM += 1
    if re.search(r'Comisi[óo]n Africana|African Commission|Carta Africana|African Charter|Corte Africana|African Court', t): IA_TXT_AFRICAN += 1
AF_TXT_IA = 0; seen2 = set()
for r in idx:
    key = tuple(sorted(set(re.findall(r'\b\d{1,3}/\d{2,4}\b', r['title'])))) or (r['record'],)
    if key in seen2: continue
    seen2.add(key)
    t = open(f"{A}/{r['file']}", errors='ignore').read()
    if re.search(r"Inter-?American (Court|Commission)|Cour interam[ée]ricaine|Commission interam[ée]ricaine|Velásquez Rodr[ií]guez|Velasquez Rodriguez", t, re.I): AF_TXT_IA += 1

# one definition of cross-citation for the whole site: the counts of Finding 5 (who-cites-whom)
FM = json.load(open(f'{D}/findings_more_numbers.json'))
CITE_AF_IA, CITE_AF_N, CITE_IA_AF, CITE_IA_N, CITE_IA_COMM = FM['afIA'], FM['nA'], FM['iaAF'], FM['nI'], FM['ia_comm']

# compliance
MT = ['Pay compensation and costs', 'Publish the judgment', 'Restore rights (land, job, record)', 'Public apology or act',
      'Memorial, scholarship, other symbolic', 'Training of officials', 'Change laws or practices',
      'Medical and psychological care', 'Search for the missing', 'Investigate, prosecute, punish']
done = collections.Counter(t for *_, t in MEAS['done']); pend = collections.Counter(t for *_, t in MEAS['pend'])
CLOSED = MEAS['closed']

def ia_match(title):
    k = norm(title).split(' y ')[0].split(' and ')[0].split(' et ')[0]
    for c in IA:
        if norm(c['title']).startswith(k[:12]): return c
CL_MATCH = [(t, ia_match(t)) for t, _ in CLOSED]
CL_LIFE = [t for t, c in CL_MATCH if c and 4 in c['arts']]
CL_DISAP = [t for t, c in CL_MATCH if c and set(c['desc']) & {'Forced disappearance'}]
CL_MASS = [t for t, c in CL_MATCH if c and re.search('masacre', norm(t))]
IA_LIFE_SHARE = pct(sum(1 for c in IA if 4 in c['arts']), NI)
IA_Y0, IA_Y1 = min(c['sub'] for c in IA if c['sub']), max(c['sub'] for c in IA if c['sub'])
CL_UNMATCHED = [t for t, c in CL_MATCH if not c]

json.dump(dict(rights=RIGHTS, na=NA, ni=NI, afc=AFC.most_common(), iac=IAC.most_common(), afcite=AFCITE.most_common(40),
               ia_cite_top=sorted(IACITE.items(), key=lambda x: -x[1])[:40], n_af_decisions=N_AF_DECISIONS, n_ia_j=N_IA_J,
               ia_txt_african=IA_TXT_AFRICAN, ia_txt_african_comm=IA_TXT_AFRICAN_COMM, af_txt_ia=AF_TXT_IA,
               measures={m: [done[m], pend[m]] for m in MT}, ia_y0=min(c['sub'] for c in IA if c['sub']), ia_y1=max(c['sub'] for c in IA if c['sub']), closed=CLOSED, closed_life=CL_LIFE, closed_disappearance=CL_DISAP),
          open(f'{D}/stories_numbers.json', 'w'), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- html helpers
def paired(rows, a_lab='African Commission', b_lab='Inter-American Court'):
    h = f'<div class="legend"><span><i style="background:var(--afc)"></i>{e(a_lab)} ({NA} decisions)</span><span><i style="background:var(--amc)"></i>{e(b_lab)} ({NI} cases)</span></div>'
    for r in rows:
        h += (f'<div class="pb"><div class="pb-l">{e(r["label"])}</div>'
              f'<div class="pb-r"><span class="bar af" style="width:{r["afp"]*0.85:.1f}%"></span><b>{r["afp"]:.0f}%</b></div>'
              f'<div class="pb-r"><span class="bar am" style="width:{r["amp"]*0.85:.1f}%"></span><b>{r["amp"]:.0f}%</b></div></div>')
    return h
def hbars(items, cls, maxv=None, fmt=lambda v: str(v)):
    maxv = maxv or max(v for _, v in items)
    return ''.join(f'<div class="hb"><span>{e(k)}</span><div class="pb-r"><span class="bar {cls}" style="width:{80*v/maxv:.1f}%"></span><b>{fmt(v)}</b></div></div>' for k, v in items)
def heat(cols, rows, rgb):
    head = '<tr><th scope="col">Share of cases finding&hellip;</th>' + ''.join(f'<th scope="col">{plabel(p)}<br><span class="sm">{len(R)} cases</span></th>' for p, R in cols) + '</tr>'
    body = ''
    for g, vals in rows:
        body += f'<tr><td>{e(g)}</td>' + ''.join(f'<td class="h" style="background:rgba({rgb},{min(v,100)/100*0.85+0.03:.2f});{"color:#fff" if v>=55 else ""}">{v:.0f}%</td>' for v in vals) + '</tr>'
    return f'<div class="tw"><table class="heat"><thead>{head}</thead><tbody>{body}</tbody></table></div>'
def afcase(title_pat):
    r = next(r for r in idx if re.search(title_pat, r['title'], re.I))
    return r
def era(y, t, body): return f'<div class="era"><div class="y">{y}</div><div>{f"<h3>{t}</h3>" if t else ""}{body}</div></div>'
def link_af(r, text=None): return f'<a href="{e(r["page_url"])}">{e(text or r["title"])}</a>'

R = {r['label']: r for r in RIGHTS}
def rp(label, side): return f"{R[label][side + 'p']:.0f}%"

# ---------------------------------------------------------------- AFRICA
cols, rows = heat_af()
afper = {p: collections.Counter(s for r in Rr for s in states(r)).most_common(4) for p, Rr in cols}
def stl(p): return ', '.join(f'{s} ({n})' for s, n in afper[p])
top_af_cited = []
for rec, c in AFCITE.most_common(60):
    r = byrec[rec]
    if any(norm(r['title'])[:25] == norm(x[0]['title'])[:25] for x in top_af_cited): continue
    top_af_cited.append((r, c))
    if len(top_af_cited) == 8: break
AF_LAND_NOTE = {
    'Jawara': 'After the 1994 military coup in The Gambia: decrees that suspended the Bill of Rights and barred the courts from reviewing them. Much cited on when remedies at home are "available".',
    'Housing Rights': 'Darfur: killings, rape and the burning of villages by government forces and the Janjaweed militia, and the forced eviction of whole communities.',
    'Comité Loosli': 'Sudan in the early 1990s: detention without trial, torture and executions after the 1989 coup.',
    'Free Legal Assistance': 'Zaire (now DR Congo): torture, executions, detention and the closure of universities and schools.',
    'Malawi Africa': 'Mauritania, 1989 to 1992: Black Mauritanians arrested, tortured, killed, and almost 50,000 people expelled to Senegal and Mali.',
    'SERAC': 'Oil production in Ogoniland by the state oil company and Shell: pollution, attacks on Ogoni villages, and the first full ruling on the rights to health, housing and food under the Charter.',
    'Article 19 / Eritrea': 'Journalists and political opponents held incommunicado in Eritrea since 2001, never charged or tried.',
    'Institute for Human Rights and Development in Africa / Angola': 'Mass expulsion of West African migrants from Angola, with detention in degrading conditions.',
    'Kenneth Good': 'An Australian professor expelled from Botswana after writing about the presidential succession, with no way to challenge it in court.',
    'RADDHO': 'Zambia’s mass deportation of West Africans in 1992 without a hearing.',
    'Constitutional Rights Project': 'Nigeria under military rule: special tribunals with no appeal and decrees that ousted the courts.',
}
def note_af(r):
    for k, v in AF_LAND_NOTE.items():
        if k.lower() in r['title'].lower(): return v
    return ''
af_land = ''.join(f'<div class="case"><h3>{link_af(r, re.sub(r"\s*[-–]\s*[\d/ -]+$", "", r["title"])[:140])}</h3><p class="meta">{e(", ".join(states(r)))}, {r["year"]}. Cited in <b>{c}</b> later decisions of the Commission.</p><p>{e(note_af(r))}</p></div>' for r, c in top_af_cited)

AFCASES = [
    (r'International PEN, Constitutional', 'Ken Saro-Wiwa and the Ogoni Nine',
     'Ken Saro-Wiwa and eight other Ogoni activists were tried by a special military tribunal and executed in secret in November 1995. The Commission had asked Nigeria to suspend the executions. It found that ignoring that request was itself a breach of the Charter.',
     'Holds that in ignoring its obligations to institute provisional measures, Nigeria has violated Article 1.'),
    (r'Sir Dawda K. Jawara', 'A coup and the courts',
     'After the 1994 coup in The Gambia, military decrees suspended the Bill of Rights and barred the courts from questioning them.',
     None),
    (r'Malawi Africa Association, Amnesty International, Ms Sarr Diop', 'Mauritania’s expulsions',
     'Between 1989 and 1992, Black Mauritanians were arrested, tortured and killed, and almost 50,000 people were expelled to Senegal and Mali, their identity cards torn up.',
     None),
    (r'Social and Economic Rights Action Center \(SERAC\)', 'Oil in Ogoniland',
     'The state oil company, in a consortium with Shell, polluted the land and water of the Ogoni people while security forces attacked their villages. The Commission found violations of the rights to health, housing and food, and of the Ogoni people’s right to their natural resources and to a satisfactory environment.',
     None),
    (r'Purohit and Moore', 'Mental health and dignity',
     'The Gambia’s Lunatics Detention Act let people be locked up with no review. The Commission found violations of dignity, equality, health and the right to a hearing.',
     None),
    (r'Zegveld', 'The prisoners of Eritrea',
     'Eleven of fifteen senior ruling-party officials who had openly criticised the government were arrested in September 2001 and held incommunicado, never charged or tried.',
     None),
    (r'Centre on Housing Rights and Evictions', 'Darfur',
     'Government forces and the Janjaweed militia killed and raped civilians and burned villages, forcing whole communities from their land.',
     None),
    (r'Endorois', 'The Endorois and Lake Bogoria',
     'Kenya evicted the Endorois from their ancestral land around Lake Bogoria to create a game reserve in the 1970s. The Commission recognised them as an indigenous people with collective rights to land, culture, religion and development.',
     None),
    (r'Gunme', 'Southern Cameroons',
     'Fourteen people complained, for themselves and the people of Southern Cameroons, of discrimination against the English-speaking regions. The Commission found violations including Article 19, the equality of peoples, and no violation of the right to self-determination in Article 20.',
     None),
    (r'Egyptian Initiative for Personal Rights and Interights v Arab Republic of Egypt', 'Death sentences after torture',
     'Three men were sentenced to death by an emergency state security court for bombings in Sinai in 2004 and 2005, on confessions they said were extracted by torture. The Commission called on Egypt not to carry out the sentences.',
     None),
    (r'Nubian Community in Kenya', 'The Nubians of Kenya',
     'Descendants of Sudanese soldiers conscripted into the British King\u2019s African Rifles more than a century ago were denied identity cards and passports, leaving many in effect stateless.',
     None),
    (r'588/15', 'The Batwa of Kahuzi-Biega',
     'The Batwa were driven out of the forest that became the Kahuzi-Biega National Park in DR Congo. The Commission found violations of their rights to life, property, culture, natural resources and development.',
     None),
]
AFOP = {r['id']: r for r in json.load(open(f'{D}/african_findings.json'))}
def art_list(a): return ', '.join(map(str, a))
af_cases_html = ''
for pat, t, txt, q in AFCASES:
    r = afcase(pat); ar = AFOP.get(r['record'], {}).get('arts')
    if 'Endorois' in pat: ar = [1, 8, 14, 17, 21, 22]
    if 'Gunme' in pat: ar = [1, 2, 4, 5, 6, 7, 10, 11, 19, 26]
    if 'Malawi Africa' in pat: ar = [2, 4, 5, 6, 7, 9, 10, 11, 12, 14, 16, 18, 26]
    find = f'Articles found violated: {art_list(ar)}.' if ar else ''
    af_cases_html += era(r['year'], e(t), f'<p>{e(txt)}</p>' + (f'<blockquote class="af">{e(q)}</blockquote>' if q else '') + f'<p class="sm">{e("Mauritania" if "Malawi Africa" in pat else r["states"])}. {find} {link_af(r, "Read the decision")}</p>')

afbody = f'''<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › Africa</nav>
<p class="tag af">Africa</p>
<h1>Africa: the record of repression, and the rights of peoples</h1>
<p class="lede">The African Commission on Human and Peoples’ Rights has decided complaints against states since 1988. Read together, its decisions trace who held power and how they used it: military decrees, special tribunals, jailed journalists and expelled minorities. They also show a Charter that protects peoples as well as individuals, and rights to health, housing and land that other systems leave to politics.</p>

<div class="grid">
<div class="card af"><p class="sm">Decisions finding a violation</p><p class="kpi af">{NA}</p><p>Read from the operative part of each decision, 1990 to 2026.</p></div>
<div class="card af"><p class="sm">Find a violation of equality</p><p class="kpi af">{rp("Equality and non-discrimination","af")}</p><p>Against {rp("Equality and non-discrimination","am")} at the Inter-American Court.</p></div>
<div class="card af"><p class="sm">Find a violation of social rights</p><p class="kpi af">{rp("Work, health, education","af")}</p><p>Work, health or education. {rp("Work, health, education","am")} in the Americas.</p></div>
</div>

<h2>How the cases changed</h2>
<p>The share of decisions that find each right violated, by the period in which the Commission decided them. Darker means more often.</p>
<figure>{heat(cols, rows, "192,82,43")}<figcaption>Source: operative paragraphs of {NA} decisions of the African Commission that find at least one violation. A decision can find several rights violated, so columns add up to more than 100%.</figcaption></figure>

{era("1990s", "Military rule and its tribunals", f"<p>Most early decisions concern Nigeria under military rule: special tribunals with no appeal, decrees that ousted the courts, detention without charge and the execution of the Ogoni Nine. Fair trial is found violated in almost every decision of the decade. Most decisions: {e(stl(cols[0][0]))}.</p>")}
{era("2000s", "Coups, expulsions and Darfur", f"<p>The Commission turns to what governments do to whole groups: Mauritania’s expulsions, Angola’s and Zambia’s mass deportations, Zimbabwe’s laws against the press, Darfur. Equality and the right not to be expelled rise; so do property and the rights of peoples. Most decisions: {e(stl(cols[1][0]))}.</p>")}
{era("2010–17", "Indigenous peoples and social rights", f"<p>Endorois, the Nubians of Kenya and the people of Southern Cameroons. Social rights and property are now found violated in a quarter of decisions. Most decisions: {e(stl(cols[2][0]))}.</p>")}
{era("2018–26", "Repression, again", f"<p>The largest group of decisions so far. Torture is found in about half, arbitrary detention and discrimination in more than four in ten, the right to life in nearly a third: killings by security forces, deaths in custody, rape in conflict. Expression and association rise again. Most decisions: {e(stl(cols[3][0]))}.</p>")}

<h2>Where the cases come from</h2>
<p>States with the most decisions finding a violation. A decision can concern more than one state.</p>
<figure>{hbars(AFC.most_common(12), "af")}<figcaption>Number of decisions finding at least one violation, 1990 to 2026.</figcaption></figure>

<h2>Cases that tell the story</h2>
{af_cases_html}

<h2>The landmarks, by the Commission’s own count</h2>
<p>Which decisions does the Commission rely on most? We counted, for each decision, how many later decisions cite its communication number. Some are cited for their findings, others for what they say about admissibility. <a href="landmarks.csv">Every citing decision (CSV)</a>.</p>
{af_land}

<h2>What makes the African Charter different</h2>
<ul>
<li><b>Peoples have rights,</b> not only individuals: to exist, to dispose of their natural resources, to development and to a satisfactory environment (Articles 19 to 24). The Commission found these violated in {R["Peoples’ rights (land, resources, development)"]["af"]} decisions, from Ogoniland to the Batwa.</li>
<li><b>Social rights are rights.</b> Health, work and education sit in the same Charter as free speech, and the Commission rules on them directly.</li>
<li><b>The state must protect the courts.</b> Article 26 obliges states to guarantee the independence of the courts. It is found violated in {R["Independence of the courts"]["af"]} decisions, mostly where decrees removed cases from the courts.</li>
</ul>
<p class="sm">The decisions behind every number on this page: <a href="/compared/african-decisions-rights.csv">rights found violated, decision by decision (CSV)</a>, with the finding quoted. How we counted: <a href="/method/#africa">method</a>. Compare with <a href="/americas/">the Americas</a> or see <a href="/compared/">both side by side</a>.</p>'''
write('/africa/', page('/africa/', 'Africa’s human rights story, from its Commission’s decisions | Africamericas',
      f'What {NA} decisions of the African Commission on Human and Peoples’ Rights show: military rule, expulsions, Darfur, indigenous land, and how the cases changed since 1990.',
      afbody, og_image='/og-africa.jpg', og_alt='Africa: the record of repression, and the rights of peoples', current='/africa/', og_type='article'))

# ---------------------------------------------------------------- AMERICAS
cols, rows = heat_ia()
iaper = {p: collections.Counter(r['country'] for r in Rr).most_common(4) for p, Rr in cols}
def stl2(p): return ', '.join(f'{s} ({n})' for s, n in iaper[p])
IACASES = [
    ('Velásquez Rodríguez', 'The first judgment', 'A student, Manfredo Velásquez, was abducted by state agents in Honduras and never seen again. In its first judgment on the merits, the Court held that states must prevent, investigate and punish violations, and that a disappearance violates the rights to life, integrity and liberty at once.'),
    ('Loayza Tamayo', 'Anti-terror justice in Peru', 'A teacher arrested as a suspected member of Shining Path was held incommunicado, tortured and tried by military and then faceless civilian courts.'),
    ('Niños de la Calle', 'The Street Children', 'Five young people living on the streets of Guatemala City, three of them children, were abducted, tortured and killed by police officers. The Court set out what the right to life requires for children.'),
    ('Barrios Altos', 'Amnesty laws', 'Fifteen people were killed at a party in Lima in 1991 by a death squad of military intelligence. Peru’s amnesty laws blocked any trial. The Court held such laws have no legal effect.'),
    ('Awas Tingni', 'Indigenous land', 'Nicaragua granted a logging concession on the ancestral land of the Mayagna community without asking them. The Court recognised collective indigenous property under the Convention.'),
    ('Campo Algodonero', 'Femicide in Ciudad Juárez', 'Three young women, two of them minors, disappeared and were found murdered in a cotton field. The Court tied the case to a pattern of violence against women and to the authorities’ failure to search for them.'),
    ('Gelman', 'Amnesty, even by referendum', 'A woman disappeared under Uruguay’s dictatorship and her daughter was born in captivity and given to another family. The Court held that an amnesty law approved twice by voters still could not block investigations.'),
    ('Atala Riffo', 'Sexual orientation', 'A Chilean judge lost custody of her daughters because she lived with a woman. The Court found discrimination based on sexual orientation.'),
    ('Hacienda Brasil Verde', 'Slavery today', 'Workers on a cattle ranch in Pará were held in debt bondage. The Court\u2019s first judgment on slavery and forced labour.'),
    ('Lagos del Campo', 'Social rights become enforceable', 'A worker representative was fired after criticising his employer in a magazine interview. For the first time the Court found a violation of Article 26 on its own, opening the way to cases on health, work and the environment.'),
    ('Lhaka Honhat', 'Environment, food and water', 'Indigenous communities in Salta, Argentina, lost the use of their land to settlers and cattle. The Court ruled for the first time on the rights to a healthy environment, food, water and cultural identity.'),
]
ia_cases_html = ''
for key, t, txt in IACASES:
    d, href = merits(key)
    c = ia_case(key)
    meta = f'{e(c["country"]) if c else ""}. Articles of the American Convention found violated: {art_list(c["arts"])}.' if c else ''
    ia_cases_html += era(d[:4] if d else '', e(t), f'<p>{e(txt)}</p><p class="sm">{meta} {f"<a href={chr(34)}{href}{chr(34)}>Read the judgment</a>" if href else ""}</p>')
IA_LAND_NOTE = {
    'Velásquez Rodríguez': 'The first merits judgment (1988): the duty to prevent, investigate and punish.',
    'Loayza Tamayo': 'Torture, faceless courts, and reparations for a person’s life plan.',
    'Bámaca Velásquez': 'Disappearance of a guerrilla commander in Guatemala; the right of relatives to the truth.',
    'Cantoral Benavides': 'Torture and anti-terror trials in Peru.',
    'Niños de la Calle (Villagrán Morales y otros)': 'Police killings of street children in Guatemala.',
    'Chaparro Álvarez y Lapo Íñiguez': 'Arbitrary and pre-trial detention in Ecuador.',
    'Suárez Rosero': 'Incommunicado and pre-trial detention in Ecuador.',
    'Ticona Estrada y otros': 'Disappearance under Bolivia’s dictatorship.',
}
# Landmarks: recount, for the eight most cited cases, which judgments cite them, so the count on the
# page comes with its list (americas/landmarks.csv). A judgment cites a case when it names it as
# "Caso X" or "X vs." (for Niños de la Calle, its party name Villagrán Morales); the case's own judgments are not counted.
JTXT = {}
for rid, f in JF.items():
    pth = f"{S}/texts/court_judgment/{f['filename'][:-4]}.txt"
    if os.path.exists(pth): JTXT[rid] = re.sub(r'\s+', ' ', norm(open(pth, errors='ignore').read()))
def citing(name):
    n = 'ninos de la calle' if name.startswith('Niños') else norm(name.split(' (')[0])
    own = 'villagran morales' if name.startswith('Niños') else n
    # "niños de la calle" is also an ordinary phrase (street children): match the case's party name instead
    rx = re.compile(r'villagran morales' if name.startswith('Niños') else r'caso ' + re.escape(n) + r'|' + re.escape(n) + r' vs')
    return sorted((recs[rid]['date'], recs[rid]['title'], rid) for rid, t in JTXT.items()
                  if rx.search(t) and own not in norm(recs[rid]['title']) and n not in norm(recs[rid]['title']))
LANDMARKS = [(name, citing(name)) for name, _ in sorted(IACITE.items(), key=lambda x: -x[1])[:8]]
LANDMARKS.sort(key=lambda x: -len(x[1]))
ia_land = ''
for name, cites in LANDMARKS:
    c = len(cites)
    d, href = merits(name.split(' (')[0] if not name.startswith('Niños') else 'Niños de la Calle')
    ia_land += f'<div class="case"><h3>{f"<a href={chr(34)}{href}{chr(34)}>{e(name)}</a>" if href else e(name)}</h3><p class="meta">{d[:4] if d else ""}. Cited in <b>{c}</b> of the Court’s {N_IA_J} judgments.</p><p>{e(IA_LAND_NOTE.get(name, ""))}</p></div>'

ambody = f'''<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › Americas</nav>
<p class="tag am">Americas</p>
<h1>The Americas: from the disappeared to everyday justice</h1>
<p class="lede">The Inter-American Court began with the crimes of dictatorships and civil wars: people taken by soldiers and never seen again, massacres, torture. Those cases still come, often decades late. But since 2010 its docket has changed: due process, dismissed judges and officials, women, children, indigenous land, and social rights the Court now enforces directly.</p>

<div class="grid">
<div class="card am"><p class="sm">Cases with rights found violated</p><p class="kpi am">{NI}</p><p>Read from the operative paragraphs of the Court’s merits judgments, cases sent to the Court {IA_Y0} to {IA_Y1}.</p></div>
<div class="card am"><p class="sm">Find a violation of the right to life</p><p class="kpi am">{rp("Life","am")}</p><p>Against {rp("Life","af")} at the African Commission.</p></div>
<div class="card am"><p class="sm">Find fair trial or judicial protection violated</p><p class="kpi am">{rp("Fair trial and judicial protection","am")}</p><p>Almost every case is also about a state that did not investigate or judge.</p></div>
</div>

<h2>How the cases changed</h2>
<p>The share of cases with each subject, by the period in which the Commission sent them to the Court. Subjects are CEJIL’s descriptors in SUMMA, grouped.</p>
<figure>{heat(cols, rows, "43,76,155")}<figcaption>Source: SUMMA (CEJIL with HURIDOCS), {len(IA_D)} cases with subject descriptors. A case can have several subjects. Coverage of the most recent period is still partial.</figcaption></figure>

{era("1986–99", "Dictatorships and dirty wars", f"<p>Disappearances, executions and torture by armies and police, and civilians tried by military courts under anti-terror laws. Most cases: {e(stl2(cols[0][0]))}.</p>")}
{era("2000s", "Massacres and impunity", f"<p>Massacres from Guatemala’s and Colombia’s conflicts reach the Court, along with amnesty laws, children and the first indigenous land cases. Most cases: {e(stl2(cols[1][0]))}.</p>")}
{era("2010–17", "Democracies on trial", f"<p>Still many disappearances, but now also fair process and dismissed officials, children, women and discrimination. The countries change too. Most cases: {e(stl2(cols[2][0]))}.</p>")}
{era("Since 2018", "Everyday justice", f"<p>The largest subjects are detention, the right to appeal, dismissed officials, labour rights and stereotypes. Argentina now sends the most cases, then Ecuador. Most cases: {e(stl2(cols[3][0]))}.</p>")}

<h2>Where the cases come from</h2>
<figure>{hbars(IAC.most_common(12), "am")}<figcaption>Number of cases in which the Court’s merits judgment finds at least one right violated.</figcaption></figure>

<h2>Cases that tell the story</h2>
{ia_cases_html}

<h2>The landmarks, by the Court’s own count</h2>
<p>For each case, the number of the Court’s {N_IA_J} judgments that cite it by name (“Caso X” or “X vs.”), not counting the case’s own judgments. <a href="landmarks.csv">Every citing judgment (CSV)</a>.</p>
{ia_land}
<p class="sm">The cases behind every number on this page: <a href="/compared/inter-american-cases-rights.csv">rights found violated, case by case (CSV)</a>, with the operative paragraphs quoted. How we counted: <a href="/method/#americas">method</a>. Compare with <a href="/africa/">Africa</a> or see <a href="/compared/">both side by side</a>.</p>'''
write('/americas/', page('/americas/', 'The Americas’ human rights story, from the Court’s cases | Africamericas',
      f'What {NI} Inter-American Court cases show: disappearances, massacres and amnesty laws, then due process, women, children, indigenous land and social rights.',
      ambody, og_image='/og-americas.jpg', og_alt='The Americas: from the disappeared to everyday justice', current='/americas/', og_type='article'))

# ---------------------------------------------------------------- COMPARED
shared = [r for r in RIGHTS if r['afa'] and r['ama']]
only = [r for r in RIGHTS if not (r['afa'] and r['ama'])]
cmpbody = f'''<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › Compared</nav>
<p class="tag">Compared</p>
<h1>Two continents, side by side</h1>
<p class="lede">In both systems, the most common findings are unfair trials, torture and arbitrary detention. They part ways on the rest. The Americas’ cases are about killings and the failure to punish them. Africa’s are about how power is held: equality, speech, association, elections, the courts, and the rights of whole peoples.</p>

<h2>What each system finds states responsible for</h2>
<p>Share of decisions finding each right violated. African Commission: {NA} decisions finding a violation. Inter-American Court: {NI} cases.</p>
<figure>{paired(shared)}<figcaption>Rights are matched between the African Charter and the American Convention (for example, fair trial is Article 7 of the Charter and Articles 8 and 25 of the Convention). The general obligation articles (Charter 1, Convention 1 and 2) are left out, except that a finding of discrimination under Article 1.1 of the Convention counts as a finding on equality, as Article 2 of the Charter does. Inter-American findings are read from the operative paragraphs of the Court’s judgments. <a href="/method/#rights">Full mapping</a>. Every decision and case behind these shares: <a href="african-decisions-rights.csv">African Commission (CSV)</a>, <a href="inter-american-cases-rights.csv">Inter-American Court (CSV)</a>.</figcaption></figure>

<h3>Rights only one treaty has</h3>
<div class="two">
<div><p class="af-t"><b>Only in the African Charter</b></p>{''.join(f'<p>{e(r["label"])}: found violated in <b>{r["af"]}</b> decisions ({r["afp"]:.0f}%).</p>' for r in only if r["afa"])}</div>
<div><p class="am-t"><b>Only in the American Convention</b></p>{''.join(f'<p>{e(r["label"])}: found violated in <b>{r["am"]}</b> cases ({r["amp"]:.0f}%).</p>' for r in only if r["ama"])}</div>
</div>

<h2>What is shared</h2>
<ul>
<li><b>Torture and detention.</b> Torture and dignity: {rp("Torture and dignity","af")} in Africa, {rp("Torture and dignity","am")} in the Americas. Personal liberty: {rp("Personal liberty","af")} and {rp("Personal liberty","am")}.</li>
<li><b>Unfair justice.</b> Fair trial is the most frequent finding in both: {rp("Fair trial and judicial protection","af")} and {rp("Fair trial and judicial protection","am")}.</li>
<li><b>Families and children.</b> About one decision in five in both systems.</li>
<li><b>Indigenous land.</b> Endorois in Kenya and Saramaka in Suriname were decided two years apart, on the same idea: a people’s collective right to its ancestral land.</li>
</ul>

<h2>What is different</h2>
<ul>
<li><b>Life.</b> {rp("Life","am")} of Inter-American cases find the right to life violated, against {rp("Life","af")} in Africa. Disappearances and massacres define the American docket.</li>
<li><b>Equality.</b> {rp("Equality and non-discrimination","af")} of African decisions that find a violation find discrimination, against {rp("Equality and non-discrimination","am")} at the Inter-American Court. Ethnic, political and national exclusion runs through the African cases, from Mauritania to the Nubians of Kenya.</li>
<li><b>Political freedoms.</b> Expression ({rp("Expression and information","af")} against {rp("Expression and information","am")}) and association ({rp("Association and assembly","af")} against {rp("Association and assembly","am")}) are found more than twice as often in Africa, where many cases concern journalists, opposition parties and elections.</li>
<li><b>Social rights.</b> Work, health and education: {rp("Work, health, education","af")} against {rp("Work, health, education","am")}. The Inter-American Court only began enforcing them directly in 2017.</li>
</ul>

<h2>Where the cases come from</h2>
<div class="two">
<figure><p class="af-t"><b>African Commission</b></p>{hbars(AFC.most_common(10), "af")}</figure>
<figure><p class="am-t"><b>Inter-American Court</b></p>{hbars(IAC.most_common(10), "am")}</figure>
</div>

<h2 id="conversation">A one-way conversation</h2>
<div class="grid2">
<div class="card af"><p class="kpi af">{CITE_AF_IA} of {CITE_AF_N}</p><p>Reasoned African Commission decisions (over 3,000 words, 2000 to 2026) that refer to the Inter-American Commission or Court, or to Velásquez Rodríguez: {pct(CITE_AF_IA, CITE_AF_N):.0f}%.</p></div>
<div class="card am"><p class="kpi am">{CITE_IA_AF} of {CITE_IA_N}</p><p>Inter-American Court judgments that refer to the African Commission or the African Court: {pct(CITE_IA_AF, CITE_IA_N):.0f}%. {CITE_IA_COMM} of them name the African Commission.</p></div>
</div>
<p>The African Commission borrows from the Americas far more than the reverse. The Inter-American case it cites most is Velásquez Rodríguez, on the duty to investigate. The Inter-American Court has cited Endorois and the Ogoni decision in a handful of indigenous land and environment cases.</p>
<p class="sm">Same counts and definitions as <a href="/findings/who-cites-whom/">Who cites whom</a>, which lists every Inter-American judgment that cites the African Commission.</p>
<p class="note">These two samples are built differently. The Inter-American side counts cases that reached the Court; the African side counts decisions of the Commission. Both show which rights each system ends up ruling on, not how often violations happen. <a href="/method/">Method</a>.</p>'''
write('/compared/', page('/compared/', 'African and Inter-American human rights cases compared | Africamericas',
      'Which rights the African Commission and the Inter-American Court find violated, side by side: life, torture, fair trial, equality, expression, social and peoples’ rights.',
      cmpbody, og_image='/og-compared.jpg', og_alt='Two continents, side by side: which rights each system finds violated', current='/compared/', og_type='article'))

# ---------------------------------------------------------------- ACCOUNTABILITY
mrows = [(m, done[m], pend[m]) for m in MT]
mhtml = '<div class="legend"><span><i style="background:var(--amc)"></i>Declared complied</span><span><i style="background:#d9d4ca"></i>Still pending at the last order</span></div>'
for m, d, p in sorted(mrows, key=lambda x: -pct(x[1], x[1] + x[2])):
    sh = pct(d, d + p)
    mhtml += f'<div class="pb"><div class="pb-l">{e(m)}<br><span class="sm">{d} complied, {p} pending</span></div><div class="pb-r" style="grid-row:span 2"><span style="display:flex;width:80%;height:16px;border-radius:3px;overflow:hidden;flex:none"><span style="width:{sh:.1f}%;background:var(--amc)"></span><span style="width:{100-sh:.1f}%;background:#d9d4ca"></span></span><b>{sh:.0f}%</b></div></div>'
A65 = {'Venezuela': 'Venezuela', 'Nicaragua': 'Nicaragua', 'Haiti': 'Haiti', 'Peru': 'Peru', 'Trinidad and Tobago': 'Trinidad and Tobago'}
silent = [('Lower Omo', 'Indigenous Peoples of the Lower Omo v. Ethiopia (2022)', 'Ethiopia never answered on the merits; the Commission adopted a default decision.'),
          ('452/13', 'Ali Askouri and Abdel-Hakeem Nasr v. Sudan (2026)', 'Sudan filed nothing on the merits despite several reminders; the Commission said it showed disregard for the Charter system.'),
          ('INTERIGHTS, Institute for Human Rights and Development in Africa, and Association Mauritan', 'INTERIGHTS and others v. Mauritania (2010)', 'Mauritania sent no response to a request to review a decision, despite numerous reminders.')]
acbody = f'''<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › Accountability</nav>
<p class="tag">Accountability</p>
<h1>States pay. They rarely prosecute.</h1>
<p class="lede">A judgment is only a step. The Inter-American Court supervises every judgment until the state has done everything it ordered, and publishes an order each time it checks. Reading {len(set(tuple(x[:2]) for x in MEAS["done"]+MEAS["pend"]))} cases’ compliance orders shows a clear line: states do what costs money or words. They rarely do what would put their own officials in the dock.</p>

<div class="grid">
<div class="card am"><p class="sm">Compensation paid, where ordered</p><p class="kpi am">{pct(done["Pay compensation and costs"], done["Pay compensation and costs"]+pend["Pay compensation and costs"]):.0f}%</p><p>of cases where the Court has ruled on it.</p></div>
<div class="card am"><p class="sm">Orders to investigate and punish fulfilled</p><p class="kpi am">{pct(done["Investigate, prosecute, punish"], done["Investigate, prosecute, punish"]+pend["Investigate, prosecute, punish"]):.0f}%</p><p>{done["Investigate, prosecute, punish"]} cases complied, {pend["Investigate, prosecute, punish"]} still pending.</p></div>
<div class="card am"><p class="sm">Cases closed for full compliance</p><p class="kpi am">{len(CLOSED)}</p><p>None of them a disappearance or a massacre.</p></div>
</div>

<h2>What states comply with</h2>
<p>For each kind of order, the number of cases where the Court has declared it complied, against the cases where it was still pending at the latest supervision order.</p>
<figure>{mhtml}<figcaption>Source: the operative paragraphs of the Court’s orders on monitoring compliance in SUMMA. Each kind of order is counted once per case. <a href="/method/#compliance">How the orders are classified</a>.</figcaption></figure>

<h2>The cases that close</h2>
<p>The Court has closed {len(CLOSED)} cases because the state complied with everything. Only {len(CL_LIFE)} of the {sum(1 for _, c in CL_MATCH if c)} we could match involve a violation of the right to life, against {IA_LIFE_SHARE:.0f}% of all cases. None concerns a disappearance or a massacre. The closed cases are mostly about trials, property, expression and dismissals, in Argentina, Ecuador and Costa Rica.</p>
<details><summary>All {len(CLOSED)} closed cases</summary><p>{e("; ".join(f"{t} ({c})" for t, c in CLOSED))}.</p></details>

<h2>When a state stops complying</h2>
<p>When a state ignores a judgment, the Court can report it to the OAS General Assembly under Article 65 of the Convention. In the orders we read, it did so most often for Venezuela and Nicaragua, then Haiti, Peru and Trinidad and Tobago.</p>

<h2>And in Africa?</h2>
<p>The African Commission has no comparable system of public compliance orders, so the same count cannot be made from its decisions. What the decisions do record is states that do not take part at all:</p>
<ul>{''.join(f'<li>{link_af(afcase(re.escape(p) if not p.startswith("INTER") else p), lab)}: {e(t)}</li>' for p, lab, t in silent)}</ul>
<p class="sm">Every case and order behind these numbers: <a href="compliance-by-case.csv">compliance, case by case (CSV)</a>. See also: <a href="/findings/waiting-for-the-court/">how long victims wait for the Inter-American Court</a>.</p>'''
write('/accountability/', page('/accountability/', 'What states comply with after human rights judgments | Africamericas',
      'States pay compensation and publish judgments, but rarely investigate and punish: compliance with Inter-American Court orders, case by case, and silent states in Africa.',
      acbody, og_image='/og-accountability.jpg', og_alt='States pay. They rarely prosecute.', current='/accountability/', og_type='article'))
# ---------------------------------------------------------------- case lists behind the numbers
def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(SITE + path), exist_ok=True)
    with open(SITE + path, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(rows)
def groups_af(arts): return '; '.join(lab for lab, a, b in CAT if set(arts) & set(a))
def groups_ia(c): return '; '.join(lab for lab, a, b in CAT if ia_has(c, lab, b))
write_csv('/compared/african-decisions-rights.csv',
          ['decision', 'states', 'year', 'articles_found_violated', 'rights', 'finding_sentences', 'decision_page'],
          [[r['title'], '; '.join(states(r)), r['year'], ' '.join(map(str, r['arts'])), groups_af(r['arts']),
            ' | '.join(r.get('clauses') or []), (byrec.get(r['id']) or {}).get('page_url', '')] for r in sorted(AF, key=lambda r: r['year'])])
JUDG = {f['filename']: rid for rid, f in JF.items()}
write_csv('/compared/inter-american-cases-rights.csv',
          ['case', 'country', 'year_sent_to_court', 'articles_found_violated', 'discrimination_finding', 'rights',
           'operative_paragraphs', 'judgment_pages', 'cejil_summa_articles', 'status'],
          [[c['title'], c['country'], c['sub'], ' '.join(map(str, c['arts'])), 'yes' if (c['eq'] or 24 in c['arts']) else 'no', groups_ia(c),
            ' | '.join(p['text'] for p in c['points']),
            ' '.join(f"https://africamericas.org/doc/{j['file'][:-4]}/" for j in c['judgments']),
            ' '.join(str(a) for a in c['cejil'] if 3 <= a <= 26), 'counted'] for c in sorted(IA, key=lambda c: (c['sub'] or 0, c['title']))]
          + [[r['title'], r['country'], r['sub'], '', '', '', '', ' '.join(f"https://africamericas.org/doc/{j['file'][:-4]}/" for j in r['judgments']),
              ' '.join(str(a) for a in r['cejil'] if 3 <= a <= 26), 'left out: ' + r['status']] for r in IA_LEFT_OUT])
CLOSEDSET = {tuple(x) for x in CLOSED}
comp = collections.defaultdict(dict)
for t, c, m in MEAS['done']: comp[(t, c)][m] = 'complied'
for t, c, m in MEAS['pend']: comp[(t, c)].setdefault(m, 'pending at the latest order')
write_csv('/accountability/compliance-by-case.csv', ['case', 'country', 'kind_of_order', 'status', 'case_closed_for_full_compliance'],
          [[t, c, m, st, 'yes' if (t, c) in CLOSEDSET else 'no'] for (t, c), ms in sorted(comp.items()) for m, st in sorted(ms.items())]
          + [[t, c, '', '', 'yes'] for t, c in CLOSED if (t, c) not in comp])
write_csv('/americas/landmarks.csv', ['landmark_case', 'citing_judgment', 'date', 'page'],
          [[name, t, d, '/doc/' + JF[rid]['filename'][:-4] + '/'] for name, cites in LANDMARKS for d, t, rid in cites])
write_csv('/africa/landmarks.csv', ['landmark_decision', 'citing_decision', 'year', 'page'],
          [[r['title'], x['title'], x['year'], x['page_url']] for r, _ in top_af_cited for x in sorted(AFCITERS[r['record']], key=lambda x: x['year'])])
print('ok', NA, NI, N_AF_DECISIONS, N_IA_J, AF_TXT_IA, IA_TXT_AFRICAN_COMM, IA_TXT_AFRICAN, len(CLOSED), len(CL_LIFE), CL_DISAP, CL_MASS)
