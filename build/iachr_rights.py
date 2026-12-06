"""Which Convention articles the Inter-American Commission found violated in each merits report,
read from the report's own conclusions (from the "CONCLUSIONES" / "CONCLUSIONS" heading, or in
reports without one the paragraphs just before, up to the recommendations), with the same rules as the Court (operative.py):
- a paragraph counts when it concludes that the State is responsible for a violation ("concluye
  que el Estado es responsable por la violación", "considera que", "concludes that");
- every article of the American Convention it names counts, including those cited "en relación
  con" another; Articles 1 and 2 are general obligations; other treaties are left out;
- a finding of discrimination counts as equality, whether under Article 24 or Article 1.1;
- where a page break with footnotes cuts a concluding paragraph in the PDF text, an article that
  CEJIL lists is kept if the conclusions name it in an article list (marked in the data).
Which reports: the 222 merits reports used on the site until now (CEJIL's coding in SUMMA), found
through each case's documents in SUMMA. A report whose text or conclusions cannot be read is left
out and listed. Writes analysis/iachr_merits_operative.json."""
import json, re, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import S, ANALYSIS
from operative import NEG, articles, EQUAL
from operative import VIOL as VIOL_ES

IC = json.load(open(f'{ANALYSIS}/iachr_merits_rights.json'))
CASES = {x['title']: x for x in json.load(open(f'{S}/records/case.json'))}
REC = {}
for kind in ('cidh_merits', 'cidh_adm_merits'):
    for x in json.load(open(f'{S}/records/{kind}.json')): REC[x['sharedId']] = (kind, x)

HEAD_C = re.compile(r'(?im)^\s*(?:[IVX]+\s*[\.\-]\s*)?(?:conclusi[óo]n(?:es)?|conclusions?)(?:\s+(?:y|and)\s+(?:recomendaciones|recommendations))?\s*\.?\s*$')
RECO = re.compile(r'(?m)^\s*(?:[IVX]+\s*[\.\-]\s*)?(?:RECOMENDACIONES|RECOMMENDATIONS)\b|LA COMISI[ÓO]N INTERAMERICANA[^.]{0,40}RECOMIENDA|THE INTER-AMERICAN COMMISSION[^.]{0,40}RECOMMENDS')
CONCL = re.compile(r'conclu(?:ye|yó|ir|ido|sion|sión|des|ded)|ratifica|reitera|considera que el Estado|finds that the State|declara que el Estado', re.I)
PARA = re.compile(r'(?m)^\s*(\d{1,4})\s*\.\s+(?=\S)')
VIOL_EN = re.compile(r'\bresponsible\b[^;]{0,240}?\bviolat|\bviolated\b|\bin violation of\b', re.I)
NEG_EN = re.compile(r'\b(?:did not|does not|has not|have not|was not|were not|is not|no)\s+(?:violate|violated|violation|responsible|breach)', re.I)
# English reports name articles as "Articles 4, 5 and 8": put them in the Spanish form the shared reader parses
EN2ES = [(re.compile(r'\bArticles?\b'), 'artículos'), (re.compile(r'\b(and)\b(?=\s+\d)'), 'y'),
         (re.compile(r'\bof the American Convention\b'), 'de la Convención Americana'),
         (re.compile(r'\bin (?:relation|connection|conjunction) with\b'), 'en relación con')]


import csv
FILES = collections.defaultdict(list)
for f in csv.DictReader(open(f'{S}/files.csv')):
    if f['kind'] in ('cidh_merits', 'cidh_adm_merits'): FILES[f['record']].append(dict(filename=f['filename'], language=f['language']))


def text_of(kind, rec):
    docs = (rec.get('documents') or []) + FILES.get(rec['sharedId'], [])
    for d in sorted(docs, key=lambda d: d.get('language') != 'spa'):
        p = f"{S}/texts/{kind}/{d['filename'][:-4]}.txt"
        if os.path.exists(p): return open(p, errors='ignore').read(), d['filename'], d.get('language')
    return None, None, None


def conclusions(t):
    """The report's conclusions: from its CONCLUSIONES heading (or, in reports without one, the
    last 6,000 characters) up to the recommendations."""
    recos = [m.start() for m in RECO.finditer(t) if m.start() > len(t) * 0.4]
    if not recos: return None
    end = recos[0]
    hs = [m.end() for m in HEAD_C.finditer(t, 0, end) if end - m.end() < 25000]
    return t[hs[-1] if hs else max(0, end - 6000): end]


# Some conclusions name the rights without article numbers ("la violación de los derechos a la
# integridad, garantías judiciales, vida privada ..."). Each right named this way is mapped to its
# article of the Convention, using the Convention's own headings.
NAMES = [(r'personalidad jur', 3), (r'\bvida\b(?! privada)', 4), (r'integridad', 5), (r'libertad personal', 7),
         (r'garant[íi]as judiciales|debido proceso', 8), (r'legalidad', 9), (r'honra|vida privada|dignidad', 11),
         (r'conciencia|religi[óo]n', 12), (r'expresi[óo]n|pensamiento', 13), (r'reuni[óo]n', 15), (r'asociaci[óo]n', 16),
         (r'familia', 17), (r'\bnombre\b', 18), (r'ni[ñn]ez|ni[ñn]os?\b|ni[ñn]as?\b', 19), (r'nacionalidad', 20),
         (r'propiedad', 21), (r'circulaci[óo]n|residencia', 22), (r'derechos pol[íi]ticos', 23),
         (r'igualdad', 24), (r'protecci[óo]n judicial', 25)]
def named(head):
    m = re.search(r'violaci[óo]n de los derechos (?:a|al|de)\b(.{0,400}?)(?:,? en (?:relaci[óo]n|conexi[óo]n|perjuicio)|\.\s|$)', head, re.I)
    return sorted({a for rx, a in NAMES if re.search(rx, m.group(1), re.I)}) if m else []


rows = []
for c in IC:
    case = CASES.get(c['title'])
    ids = [v['value'] for v in (case['metadata'].get('documentos_de_la_cidh') or [])] if case else []
    reps = [REC[i] for i in ids if i in REC]
    found, quotes, used, equal = set(), [], [], False
    for kind, rec in reps:
        t, fn, lang = text_of(kind, rec)
        if not t: continue
        op = conclusions(t)
        if not op: continue
        used.append(dict(title=rec['title'], file=fn, kind=kind, language=lang))
        # footnotes at a page break interrupt a paragraph: drop footnote lines, keep the paragraph whole
        op = re.sub(r'(?m)^\s*\d{1,4}\s+(?:Corte IDH|CIDH|Caso|Ver|V[ée]ase|Cfr|I/A Court|IACHR|See|Informe|Report|Comisi[óo]n Interamericana)\b.*$', '', op)
        op = re.sub(r'(?m)^.*(?:Serie [AC]\b|p[áa]rrs?\.\s*\d|OEA/Ser|Series [AC]\b|paras?\.\s*\d).*$', '', op)   # footnote continuation lines
        op = re.sub(r'(?m)^\s*\d{1,3}\s*$', '', op)                                                   # page numbers
        idx = [m.start() for m in PARA.finditer(op)] or [0]
        for i, j in zip(idx, idx[1:] + [len(op)]):
            p = re.sub(r'\s+', ' ', op[i:j]).strip()
            es = p
            if lang != 'spa':
                for rx, sub in EN2ES: es = rx.sub(sub, es)
            n = NEG.search(es) or NEG_EN.search(p)
            head = es[: n.start()] if n else es
            if not (VIOL_ES.search(head) or VIOL_EN.search(head)) or not CONCL.search(head): continue
            arts = articles(head)
            if not arts and re.search(r'violaci[óo]n de los derechos (a|al|de)', head, re.I):
                arts = named(head)
            if not arts: continue
            found |= set(arts)
            if 24 in arts or EQUAL.search(head) or re.search(r'discriminat|equality before the law', head, re.I): equal = True
            quotes.append(dict(arts=arts, text=p[:900]))
        if found:
            # A page break with footnotes can cut a concluding paragraph in the PDF text. An article that
            # CEJIL lists and that the conclusions name in an article list is kept, and marked.
            named_in_text = set(articles(re.sub(r'\s+', ' ', op)))
            confirmed = sorted(a for a in set(c['arts']) - found if 3 <= a <= 26 and a in named_in_text)
            if confirmed:
                found |= set(confirmed)
                quotes.append(dict(arts=confirmed, text='(listed by CEJIL and named in an article list of the conclusions; the paragraph is split in the PDF text)'))
            break                            # one merits report per case: the first that can be read
    rows.append(dict(title=c['title'], country=c['country'], pet=c['pet'], sub=c['sub'], cejil=sorted(c['arts']),
                     arts=sorted(found), equality=equal, reports=used, points=quotes,
                     status='ok' if found else ('no merits report text' if not used else 'no conclusion declaring a violation')))

# Readings corrected by hand (audit of 6 December 2026). Each entry quotes the sentence it rests on and
# says why the reader above got it wrong. The hand reading replaces the reader's for that case.
HAND = {h['title']: h for h in json.load(open(f'{ANALYSIS}/iachr_findings_hand.json'))}
for r in rows:
    h = HAND.pop(r['title'], None)
    if h:
        r['arts'] = sorted(h['arts']); r['equality'] = h['equality']; r['hand'] = True
        r['points'] = [dict(arts=sorted(h['arts']), text=h['sentence'], hand=h['replaces'])] + r['points']
        r['status'] = 'ok' if h['arts'] else 'no conclusion declaring a violation'
assert not HAND, ('hand entries with no case', list(HAND))

ok = [r for r in rows if r['arts']]
core = lambda s: {a for a in s if 3 <= a <= 26}
print('reports', len(rows), 'read', len(ok), collections.Counter(r['status'] for r in rows))
print('same article set as CEJIL (arts 3-26):', sum(1 for r in ok if core(r['arts']) == core(r['cejil'])), 'of', len(ok))
print('in CEJIL, not in conclusions:', collections.Counter(a for r in ok for a in core(r['cejil']) - core(r['arts'])).most_common(8))
print('in conclusions, not in CEJIL:', collections.Counter(a for r in ok for a in core(r['arts']) - core(r['cejil'])).most_common(8))
json.dump(rows, open(f'{ANALYSIS}/iachr_merits_operative.json', 'w'), ensure_ascii=False, indent=0)
