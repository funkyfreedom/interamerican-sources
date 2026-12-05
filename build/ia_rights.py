"""Which Convention articles the Inter-American Court found violated in each case, read from the
operative paragraphs ("puntos resolutivos") of its judgments on the merits.

Why: CEJIL's coding in SUMMA is a useful index, but checked against the judgments it sometimes lists
articles the Court did not declare violated (Loayza Tamayo v. Peru, 1997: SUMMA lists Article 4;
the operative part finds Articles 5, 7 and 8). The site's rights counts now use the judgments.

Rules:
- Judgments: every judgment in the case that SUMMA types as "Merits", Spanish version (the
  authentic text), as extracted to summa/texts/court_judgment/.
- Operative part: from the last "POR TANTO" / "PUNTOS RESOLUTIVOS" (else the last "DECLARA") to
  "DISPONE" or the signatures. It is split into its numbered points.
- A point counts when it declares a violation: "violó", "vulneró", "incumplió", "ha violado", "es
  (internacionalmente) responsable por la violación / vulneración / el incumplimiento", "por
  violar", or, where the State acknowledged responsibility, "acepta el reconocimiento ... de la
  violación" / "existió violación". Text from a negation onwards ("no violó", "no es responsable",
  "no puede atribuir") is dropped.
- Articles: every article of the American Convention named in a counting point, including those
  cited "en relación con" another article (the same rule as for the African Charter, where every
  article in a finding counts). Articles 1 and 2 are general obligations and are not mapped to a
  right. Articles of other treaties (Belém do Pará, the Convention against Torture, the
  Convention on Forced Disappearance, the Protocol of San Salvador) are left out.
- Non-discrimination: a point that names Article 24, or that declares a violation of the right to
  equality or of the duty to respect rights without discrimination, counts as a finding of
  discrimination.
- A case with no merits judgment text, or no counting point, is left out and listed.
Writes analysis/ia_rights_operative.json."""
import json, re, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import S, ANALYSIS

CASES = {x['title']: x for x in json.load(open(f'{S}/records/case.json'))}
J = {x['sharedId']: x for x in json.load(open(f'{S}/records/court_judgment.json'))}
IA = json.load(open(f'{ANALYSIS}/ia_cases_curated.json'))

START = re.compile(r'(?im)^\s*(?:\d{1,3}\s*\.\s*)?(?:por tanto,?|puntos resolutivos)\s*:?\s*$')
DECL = re.compile(r'(?m)^\s*(?:LA CORTE,?\s*)?(?:DECLARA|Declara|DECIDE|Decide)\s*[,:]?\s*$')
VOTO = re.compile(r'(?m)^\s*VOTO\s+(?:CONCURRENTE|DISIDENTE|RAZONADO|PARCIALMENTE|JUR[ÍI]DICO|SEPARADO|CONJUNTO)')
END = re.compile(r'(?m)^\s*Y\s*,?\s*(?:DISPONE|Dispone)|^\s*DISPONE|\bRedactad[ao]\b|Comun[íi]quese|Le[íi]da en sesi[óo]n|Hecha? en San Jos[ée]')
POINT = re.compile(r'(?m)^\s*(\d{1,2})\s*\.\s+(?=\S)')
VIOL = re.compile(r'\b(?:viol[óo]|vulner[óo]|incumpli[óo]|violar|vulnerar|ha(?:n)? violado)\b'
                  r'|\bresponsable\b[^;]{0,240}?\b(?:violaci|vulneraci|incumplimiento|puesto (?:gravemente )?en riesgo)'
                  r'|\bexisti[óo]\s+(?:una\s+)?(?:violaci|vulneraci)'
                  r'|\bcorrespondiente a la\s+(?:\d+\s+)?violaci'
                  r'|\breconocimiento\b[^;]{0,240}?\b(?:violaci|vulneraci)', re.I)
NEG = re.compile(r'\bno existen pruebas|\bno corresponde|\bno ha sido (?:demostrado|probado|acreditado)|\bno ser[íi]a|\bno violar[íi]a|\b(?:no|ni)\s+(?:se\s+)?(?:viol[óo]|ha violado|han violado|es (?:internacionalmente )?responsable|puede atribuir|incumpli[óo]|se ha (?:demostrado|probado|acreditado|comprobado))', re.I)
LIST = re.compile(r'art[íi]culos?\s+((?:\d{1,2}(?:\.\d{1,2})*(?:\.?\s?[a-h]\)?(?![a-z]))?(?:\s*literal\s+[a-h])?(?:\s*\([^)]{0,70}\))?\s*(?:,|;|\by\b|\be\b|así como|\bo\b)?\s*)+)', re.I)
OTHER = re.compile(r'^[\s,]*(?:de|del)\s+(?:la\s+)?(?:Convenci[óo]n\s+(?:Interamericana|de Bel|Bel[ée]m|sobre Desaparici|para Prevenir)|Protocolo|Estatuto|Reglamento|Carta)', re.I)
SAME = re.compile(r'^[\s,]*(?:de|del)\s+(?:la misma|el mismo|dicho|dicha|ese|esa|este|esta|del tratado|tratado|ese instrumento|dicho instrumento|la Convenci[óo]n)', re.I)
EQUAL = re.compile(r'discrimina|derecho a la igualdad|igualdad ante la ley', re.I)


def text_of(fn):
    p = f'{S}/texts/court_judgment/{fn[:-4]}.txt'
    return open(p, errors='ignore').read() if os.path.exists(p) else None


def operative(t):
    v = [m.start() for m in VOTO.finditer(t) if m.start() > len(t) * 0.3]
    t = t[: v[0]] if v else t                       # separate opinions follow the judgment
    ms = list(START.finditer(t)) or list(DECL.finditer(t))
    a = ms[-1].start() if ms else None
    if a is None: return None
    m = END.search(t, a + 20)
    return t[a: m.start() if m else a + 20000]


def points(op):
    idx = [m.start() for m in POINT.finditer(op)]
    if not idx: return [op]
    return [op[i:j] for i, j in zip(idx, idx[1:] + [len(op)])]


def articles(clause):
    """Convention articles named in the clause, skipping lists that belong to other treaties."""
    out = []
    for m in LIST.finditer(clause):
        after = clause[m.end(): m.end() + 90]
        if OTHER.search(after): continue
        before = clause[max(0, m.start() - 4): m.start()]
        out += [int(n) for n, _ in re.findall(r'(?<![\d.])(\d{1,2})((?:\.\d{1,2})*)', re.sub(r'\([^)]*\)', ' ', m.group(1)))]
    # "los siguientes artículos de la Convención Americana ...: a) 4.1 (Derecho a la Vida) ..."
    if re.search(r'siguientes art[íi]culos', clause, re.I):
        for item in re.findall(r'\b[a-z]\)\s*([\d.,\sy]{1,40}?)\s*\(', clause):
            out += [int(n) for n in re.findall(r'(?<![\d.])(\d{1,2})', item)]
    return sorted({a for a in out if 1 <= a <= 26})


rows = []
for c in IA:
    rec = CASES.get(c['title'])
    js = [J[v['value']] for v in (rec['metadata'].get('documentos_de_la_corteidh') or []) if v['value'] in J] if rec else []
    js = [j for j in js if any(t['label'] == 'Merits' for t in j['metadata'].get('tipo') or [])]
    found, quotes, used, equal = set(), [], [], False
    for j in js:
        docs = sorted(j.get('documents') or [], key=lambda d: d.get('language') != 'spa')
        t = next((text_of(d['filename']) for d in docs if text_of(d['filename'])), None)
        if not t: continue
        op = operative(t)
        if not op: continue
        used.append(dict(title=j['title'], file=next(d['filename'] for d in docs if text_of(d['filename']))))
        for p in points(op):
            p1 = re.sub(r'\s+', ' ', p).strip()
            n = NEG.search(p1)
            head = p1[: n.start()] if n else p1
            if not VIOL.search(head): continue
            arts = articles(head)
            if not arts: continue
            found |= set(arts)
            if 24 in arts or EQUAL.search(head): equal = True
            quotes.append(dict(arts=arts, text=head[:900]))
    rows.append(dict(title=c['title'], country=c['country'], sub=c['sub'], cejil=sorted(c['arts']), arts=sorted(found),
                     equality=equal, judgments=used, points=quotes,
                     status='ok' if found else ('no merits judgment text' if not used else 'no point declaring a violation')))

ok = [r for r in rows if r['arts']]
print('cases', len(rows), 'read', len(ok), collections.Counter(r['status'] for r in rows))
core = lambda s: {a for a in s if a not in (1, 2) and a <= 26}
same = sum(1 for r in ok if core(r['arts']) == core(r['cejil']))
print('same article set as CEJIL (arts 3-26):', same, 'of', len(ok))
extra = collections.Counter(a for r in ok for a in core(r['cejil']) - core(r['arts']))
miss = collections.Counter(a for r in ok for a in core(r['arts']) - core(r['cejil']))
print('in CEJIL, not in operative part:', extra.most_common(12))
print('in operative part, not in CEJIL:', miss.most_common(12))
json.dump(rows, open(f'{ANALYSIS}/ia_rights_operative.json', 'w'), ensure_ascii=False, indent=0)
