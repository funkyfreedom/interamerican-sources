"""Who cites whom, recounted from the texts with every hit traceable.

African side: every decision on a communication in funkyfreedom/achpr-sources, second copies of the
same text removed, kept if its text runs over 3,000 words and it dates from 2000 or later.
Inter-American side: every Court judgment in summa/, all language versions read, the judgment itself
only: anything after the closing line ("Done in Spanish...", "Redactada en español...") is a separate
opinion by a judge and is counted apart.

Writes analysis/citations_by_system.json and analysis/ia_cites_african.json in the shape the build reads,
and analysis/who_cites_whom.csv with one line per decision or judgment and the passage found.
Run: python3 analysis/citations_v2.py   (ACHPR_SOURCES=<path> if the repositories are not side by side)
"""
import csv, json, os, re, sys, collections, difflib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build'))
from paths import S, A, ANALYSIS as D

BODIES = {
    'Inter-American system': r'Inter[\s\-]*American\s+(?:Human\s+Rights\s+)?(?:Commission|Court)|(?:Cour|Commission)\s+inter[\s\-]*am[eé]ricaine|Vel[aá]squez[\s\-]+Rodr[ií]guez|\bIACHR\b|\bIACtHR\b|\bIACmHR\b|Inter[\s\-]*Am\.\s*(?:Ct|Court|C\.|Comm)|I/A\s+(?:Court|Comm)',
    'African system': r'(?:Comisi[oó]n|Corte)\s+Africana|African\s+(?:Commission|Court)|Comiss[aã]o\s+Africana|(?:Tribunal|Corte)\s+Africano|\bACHPR\b|\bCADHP\b|\bACmHPR\b|\bAfCHPR\b|\bACtHPR\b',
    'European Court': r'European\s+Court|Eur\.\s*C(?:our)?t\.?\s*H\.?\s*R|(?:Corte|Tribunal)\s+Europe[ao]|(?:Corte|Tribunal)\s+Europe(?:ia|u)|Cour\s+europ[eé]enne|\bECtHR\b|\bTEDH\b|Corte\s+EDH',
    'UN Human Rights Committee': r'Human\s+Rights\s+Committee|Comit[eé]\s+de\s+Derechos\s+Humanos|Comit[eêé]\s+d[eo]s?\s+Direitos\s+Humanos|Comit[eé]\s+des\s+droits\s+de\s+l.homme',
}
AFC = r'(?:Comisi[oó]n)\s+Africana|African\s+Commission|Comiss[aã]o\s+Africana'
def sp(t): return re.sub(r'\s+', ' ', t)
def passage(t, pat):
    m = re.search(pat, t, re.I)
    return t[max(0, m.start() - 160):m.end() + 200].strip() if m else ''

# ---------------- African Commission decisions
rows = [r for r in csv.DictReader(open(os.path.join(A, 'index.csv'), encoding='utf-8')) if r['type'] == 'Decisions on Communications']
docs = []
for r in rows:
    t = open(os.path.join(A, r['file']), encoding='utf-8', errors='replace').read()
    body = sp(t.split('-' * 40, 1)[-1])
    num = re.search(r'(\d{1,3})\s*/\s*(\d{2,4})', r['title'])
    docs.append(dict(r, body=body, words=len(body.split()), num=f"{int(num.group(1))}/{num.group(2)[-2:]}" if num else ''))
# second copies of the same text: same communication number and near-identical text
keep, dropped = [], []
bynum = collections.defaultdict(list)
for d in docs: bynum[d['num'] or d['file']].append(d)
for num, grp in bynum.items():
    grp.sort(key=lambda d: -d['words'])
    kept = []
    for d in grp:
        if any(difflib.SequenceMatcher(None, d['body'][:6000], k['body'][:6000], autojunk=False).ratio() > 0.8 for k in kept):
            dropped.append((d['title'], num)); continue
        kept.append(d)
    keep += kept
Aout, lines = [], []
for d in keep:
    y = int(d['year']) if d['year'].isdigit() else 0
    hits = {k: bool(re.search(p, d['body'], re.I)) for k, p in BODIES.items()}
    Aout.append(dict(year=y, words=d['words'], hits=hits, title=d['title'], file=d['file'], url=d['page_url']))
    lines.append(dict(side='African Commission', date=str(y), title=d['title'], words=d['words'], counted='yes' if d['words'] > 3000 and y >= 2000 else 'no',
                      cites_other_system='yes' if hits['Inter-American system'] else 'no', cites_european_court='yes' if hits['European Court'] else 'no',
                      cites_un_human_rights_committee='yes' if hits['UN Human Rights Committee'] else 'no', only_in_separate_opinion='',
                      passage=passage(d['body'], BODIES['Inter-American system']), source=d['page_url']))

# ---------------- Inter-American Court judgments
idx = {r['sharedId']: r for r in csv.DictReader(open(f'{S}/index.csv', encoding='utf-8')) if r['kind'] == 'court_judgment'}
files = collections.defaultdict(list)
for f in csv.DictReader(open(f'{S}/files.csv', encoding='utf-8')):
    if f['kind'] == 'court_judgment': files[f['record']].append(f)
CLOSE = r'(Redactad[ao]\s+en\s+(?:espa[nñ]ol|ingl[eé]s|portugu[eé]s)|Done\s+(?:in|at)\s+(?:Spanish|English|Portuguese|San\s+Jos)|Redigid[ao]\s+em\s+(?:espanhol|portugu[eê]s|ingl[eê]s)|Feit[ao]\s+em\s+(?:espanhol|portugu[eê]s)|So\s+ordered)'
OPIN = r'(VOTO\s+(?:CONCORDANTE|RAZONADO|CONCURRENTE|DISIDENTE|PARCIALMENTE|INDIVIDUAL|SEPARADO|CONJUNTO|FUNDAMENTADO|DISSIDENTE|EM\s+SEPARADO|DEL\s+JUEZ|DE\s+LA\s+JUEZA?|DO\s+JUIZ|DA\s+JU[IÍ]ZA)|(?:SEPARATE|CONCURRING|DISSENTING|REASONED|JOINT|PARTIALLY\s+DISSENTING|PARTLY\s+DISSENTING|INDIVIDUAL)\s+(?:CONCURRING\s+|DISSENTING\s+)?OPINION|OPINION\s+OF\s+JUDGE)'
def split(body):
    """The judgment itself, and whatever follows its closing line (separate opinions)."""
    third = len(body) // 3
    m = None
    for m in re.finditer(CLOSE, body[third:]): break
    if m:
        cut = third + m.start() + 1200           # keep the closing line and the signatures
        o = re.search(OPIN, body[third + m.start():])
        if o: cut = min(cut, third + m.start() + o.start()) if o.start() > 0 else cut
        return body[:cut], body[cut:]
    o = re.search(OPIN, body[third:])
    if o: return body[:third + o.start()], body[third + o.start():]
    return body, ''
JFILE = {}
for f in csv.DictReader(open(f'{S}/files.csv', encoding='utf-8')):
    if f['kind'] == 'court_judgment' and (f['record'] not in JFILE or f['language'] == 'spa'): JFILE[f['record']] = f
# African decisions we can name inside a judgment. A name counts only when it stands within 600 characters
# after a mention of the African Commission or Court, so that a party, a witness or an amicus with the same
# name is not taken for a cited decision.
KNOWN = [('Malawi Africa Association', r'Malawi\s+Africa'), ('Endorois', r'Endorois'),
         ('SERAC (Ogoni)', r'SERAC|Social\s+and\s+Economic\s+Rights\s+Action|Acci[oó]n\s+por\s+los\s+Derechos\s+Sociales|155/96|Ogoni'),
         ('Kenya (Nubian)', r'Nubian|Nubios|Nubia\b.{0,40}Kenia'), ('Constitutional Rights Project', r'Constitutional\s+Rights\s+Project'),
         ('Egyptian Initiative', r'Egyptian\s+Initiative'), ('Ghazi Suleiman', r'Ghazi\s+Suleiman'), ('Free Legal Assistance Group', r'Free\s+Legal\s+Assistance'),
         ('Media Rights Agenda', r'Media\s+Rights\s+Agenda'), ('Zimbabwe Human Rights NGO Forum', r'Zimbabwe\s+Human\s+Rights\s+NGO'),
         ('Purohit and Moore', r'Purohit'), ('Darfur (COHRE)', r'COHRE|Centre\s+on\s+Housing\s+Rights|Sudan\s+Human\s+Rights\s+Organi[sz]ation'),
         ('Good v Botswana', r'Kenneth\s+Good|Good\s+v(?:s?\.?)\s+(?:Republic\s+of\s+)?Botsuana|Good\s+v(?:s?\.?)\s+(?:Republic\s+of\s+)?Botswana'),
         ('Ogiek (African Court)', r'Ogiek'), ('Zongo (African Court)', r'Zongo'), ('Lohé Issa Konaté (African Court)', r'Konat[eé]'),
         ('IHRDA v. Angola', r'Institute\s+for\s+Human\s+Rights\s+and\s+Development\s+in\s+Africa'),
         ('Amnesty International v. Sudan', r'Amnesty\s+International\s+(?:and\s+Others\s+|y\s+otros\s+)?v(?:s?\.?)\s+Sud[aá]n'),
         ('Article 19 v. Eritrea', r'Article\s+19\s+v(?:s?\.?)\s+Eritrea'), ('Huri-Laws', r'Huri[\s\-]*Laws'), ('Doebbler v. Sudan', r'Doebbler'),
         ('Jawara v. The Gambia', r'Jawara'), ('Democratic Republic of the Congo v. Burundi, Rwanda and Uganda', r'Congo\s+v(?:s?\.?)\s+Burundi'),
         ('Mouvement burkinabé', r'Mouvement\s+[Bb]urkinab'), ('Civil Liberties Organisation', r'Civil\s+Liberties\s+Organi[sz]ation'),
         ('Law Office of Ghazi Suleiman', r'Law\s+Office\s+of\s+Ghazi'), ('Zegveld and Ephrem', r'Zegveld'), ('Achuthan (Banda) v. Malawi', r'Achuthan'),
         ('Avocats Sans Frontières (Bwampamye) v. Burundi', r'Avocats\s+Sans\s+Fronti'), ('Bissangou v. Congo', r'Bissangou'), ('Marcel Wetsh’okonda Koso', r'Wetsh'),
         ('Curtis Doebbler', r'Curtis\s+Francis'), ('Interights (Bosch) v. Botswana', r'Bosch'), ('Scanlen and Holderness', r'Scanlen')]
def named(main):
    out = []
    for m in re.finditer(BODIES['African system'], main, re.I):
        win = main[m.start():m.end() + 600]
        for n, p in KNOWN:
            if n not in out and re.search(p, win, re.I): out.append(n)
    # or the name stands next to a communication or application number (a footnote citing the decision)
    for n, p in KNOWN:
        if n in out: continue
        for m in re.finditer(p, main, re.I):
            if re.search(r'Comunicaci[oó]n|Communication|Comunica[cç][aã]o|Communications?\s+Nos?|Application\s+No|Demanda\s+No|Solicitud\s+No', main[max(0, m.start() - 250):m.end() + 250], re.I):
                out.append(n); break
    return ['Ghazi Suleiman' if n == 'Law Office of Ghazi Suleiman' else n for n in out if not (n == 'Law Office of Ghazi Suleiman' and 'Ghazi Suleiman' in out)]
Iout, cites = [], []
for rec, fs in files.items():
    main, ops = '', ''
    for f in fs:
        p = f"{S}/texts/court_judgment/{os.path.splitext(f['filename'])[0]}.txt"
        if not os.path.exists(p): continue
        t = open(p, encoding='utf-8', errors='replace').read()
        a, b = split(sp(t.split('\n---', 1)[-1]))
        main += a + '\n'; ops += b + '\n'
    r = idx[rec]; y = int(r['date'][:4]) if r['date'][:4].isdigit() else 0
    hits = {k: bool(re.search(p, main, re.I)) for k, p in BODIES.items()}
    op_only = bool(re.search(BODIES['African system'], ops, re.I)) and not hits['African system']
    Iout.append(dict(year=y, words=len(main.split()), hits=hits, title=r['title'], record=rec, opinion_only=op_only))
    doc = '/doc/' + os.path.splitext(JFILE[rec]['filename'])[0] + '/' if rec in JFILE else ''
    if hits['African system'] or op_only:
        names = named(main) if hits['African system'] else []
        cites.append([r['date'], r['title'], r['country'], bool(re.search(AFC, main, re.I)), names, doc, op_only])
    lines.append(dict(side='Inter-American Court', date=r['date'], title=r['title'], words=len(main.split()), counted='yes',
                      cites_other_system='yes' if hits['African system'] else 'no', cites_european_court='yes' if hits['European Court'] else 'no',
                      cites_un_human_rights_committee='yes' if hits['UN Human Rights Committee'] else 'no', only_in_separate_opinion='yes' if op_only else '',
                      passage=passage(main, BODIES['African system']) or (passage(ops, BODIES['African system']) if op_only else ''), source=r['summa_url']))
cites.sort()
json.dump({'A': Aout, 'I': Iout}, open(f'{D}/citations_by_system.json', 'w'), ensure_ascii=False)
json.dump(cites, open(f'{D}/ia_cites_african.json', 'w'), ensure_ascii=False)
w = csv.DictWriter(open(f'{D}/who_cites_whom.csv', 'w', newline='', encoding='utf-8'), fieldnames=list(lines[0].keys())); w.writeheader(); w.writerows(lines)
AR = [a for a in Aout if a['words'] > 3000 and a['year'] >= 2000]
print('African decisions read', len(docs), '| second copies dropped', len(dropped), '| reasoned, 2000 on', len(AR))
for k in BODIES: print('   ', k, sum(a['hits'][k] for a in AR))
print('Inter-American judgments', len(Iout))
for k in BODIES: print('   ', k, sum(a['hits'][k] for a in Iout))
print('    African Commission by name', sum(1 for c in cites if c[3]), '| only in a separate opinion', sum(a['opinion_only'] for a in Iout))
