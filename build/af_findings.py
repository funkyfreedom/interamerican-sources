"""What the African Commission found violated in each decision on a communication, read from the
operative part ("For these reasons" / "Par ces motifs" and similar) of every decision the
Commission publishes.

Earlier versions read only the decisions that an earlier classification had labelled as decided on
the merits; that label was missing or wrong for some decisions, which dropped them from every count
(for example the Mauritania expulsions decision of 2000). Now every decision is read, and a
decision counts when its operative part contains a clause in which the Commission finds or declares
a violation of a numbered article of the African Charter. Clauses that find no violation, that only
recommend or urge, that report a party's allegation, or that concern other treaties do not count.
When the Commission's site holds several versions of the same decision (same communication
numbers), the version with the most articles is kept. Findings the reader misses are added from
analysis/african_findings_hand.json, each read by hand with the sentence it rests on.
Writes analysis/african_findings.json."""
import csv, json, re, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import A, ANALYSIS

idx = [r for r in csv.DictReader(open(f'{A}/index.csv')) if r['type'] == 'Decisions on Communications']
OLD = {r['id']: r for r in json.load(open(f'{ANALYSIS}/african_findings.json'))}
OP = re.compile(r'(For (these|the (fore)?going|the above|all the above|all these) reasons|Based on the (above|foregoing)|In (view|light) of the (above|foregoing)|Par ces motifs|Pour ces raisons|Au vu de ce qui pr[ée]c[èe]de|Decision (of the (African )?Commission )?on (the )?Merits?|D[ée]cision de la Commission (africaine )?sur le fond|Accordingly,? the (African )?Commission:)',re.I)
NEG=re.compile(r'\bin the absence of (concrete |any )?evidence|en l.absence de preuve|\bno violation|not (been )?violated|not in violation|is not in breach|did not violate|has not violated|does not find|no need to (rule|pronounce|consider)|not necessary to|n.a pas viol|pas de violation|aucune violation|ne constate pas|pas lieu de|not established|has not been established',re.I)
POS=re.compile(r'\bviolat|\bbreach|in contravention|\bviol[ée]|la violation',re.I)
DIR=re.compile(r'^\W*(\d+\.\s*)?(urges|requests|recommends|calls|appeals|invites|exhorte|demande|recommande|invite)',re.I)
ART=re.compile(r'(?:Articles?|articles?|l.article|les articles|art\.)\s+((?:\d{1,2}(?:\s*\(\s*\d\s*\)|\.\d)?(?:\s*\([a-d]\))*[\s,etand&]*)+)')
FIND=re.compile(r'\b(finds?|holds?|declares?|decides?|observes?|concludes?|dit|d[ée]clare|constate|conclut|ont [ée]t[ée] viol|a viol[ée]|have been violated|has violated|have violated|violated|is in violation|are in violation|there (has|have) been (a )?violations?)\b',re.I)
ALLEG=re.compile(r'Summary of Procedure|Complainants?,? (adds?|added|further|also)|souhaite ici rappeler|wishes to recall|pray|alleg|requests? that|Complainants? (states?|asks?|requests?)|submit|argu|contend|\bclaim(s|ed)?\b|\baver(s|red)?\b|called upon|examine|request(ed)? the Commission|prays|soutien|all[èe]gu|whether|if the',re.I)
def artset(it):
    out=set()
    for m in re.finditer(r'(?:Articles?|articles?|l.article|les articles|art\.)\s+',it):
        seg=it[m.end():m.end()+300]
        seg=re.split(r'(of the|de la|du|of its|of this) (African )?(Charter|Charte|Protocol|Protocole|Maputo)|Protocol|Protocole|Maputo|\.\s+[A-Z]|\b(session|Session|Urges|Appeals|Requests|Recommends|Taken|Resolves|Invites|Strongly|Kigali|Banjul|Praia|Bujumbura|Cotonou|Done|paragraph|para)\b',seg)[0]
        if re.search(r'Protocol|Protocole|Maputo',it[m.end():m.end()+300][:len(seg)+40]) and not re.search(r'Charter|Charte',it[m.end():m.end()+len(seg)+40]): continue
        seg=re.sub(r'\([^)]*\)','',seg); seg=re.sub(r'(\d)\.\d+(\.\w)?',r'\1',seg)
        out|={int(n) for n in re.findall(r'\b(\d{1,2})\b',seg) if 1<=int(n)<=26}
    return out
def parse(t):
    best=None
    for m in OP.finditer(t):
        blk=t[m.start():m.start()+5000]; blk=re.split(r'\bDone (in|at)\b|Adopt[ée]e? (lors|at|during|in)|Fait [àa]\b',blk)[0]
        items=[i for i in re.split(r'(?:^|\s)(?:[ivx]{1,4}|[a-h]|\d{1,3})[\.\)]\s+|;|\n(?=\s*[A-Z])',blk) if i.strip()]
        hits=[]
        # a finding can run over a semicolon or a line break: "...violations of human rights as proclaimed
        # in the African Charter; and in particular of articles 2, 4, 5..." (Mauritania, 2000), or
        # "...has violated the provisions of" / "Articles 1, 2, 3..." (Batwa, 2022)
        items=[it + (' ' + items[k+1] if k+1 < len(items) and not artset(it) and re.match(r'\s*((and|et)\b[^.]{0,40}(particular|notamment|especially)|(Articles?|articles?|les articles|l.article)\s+\d)', items[k+1]) else '') for k, it in enumerate(items)]
        for it in items:
            if POS.search(it) and not NEG.search(it) and not DIR.search(it):
                if re.search(r'Maputo|Children.s Charter|Covenant|Convention',it) and not re.search(r'African Charter|Charte africaine|the Charter|la Charte',it): continue
                if not FIND.search(it) or ALLEG.search(it): continue
                a=artset(it)
                if a: hits.append((sorted(a),re.sub(r'\s+',' ',it)[:220]))
        if hits: best=hits   # keep the last block that has violation clauses
    # a decision whose last operative part declares the communication inadmissible has no finding
    last = list(OP.finditer(t))
    blk = t[last[-1].start(): last[-1].start() + 600] if last else ''
    if re.search(r'(declares?|d[ée]clare)[^.]{0,80}(inadmissible|irrecevable)', blk, re.I) and not re.search(r'violat|viol[ée]', blk, re.I): return []
    return best or []
out = []
seen = {}
for r in idx:
    t = open(f"{A}/{r['file']}", errors='ignore').read().split('---', 1)[-1]
    h = parse(t); a = sorted({x for s, _ in h for x in s})
    key = tuple(sorted(set(re.findall(r'\b\d{1,3}/\d{2,4}\b', r['title'])))) or (r['record'],)
    rec = dict(id=r['record'], title=r['title'], states=r['states'], year=int(r['year']) if r['year'].isdigit() else r['year'],
               outcome=(OLD.get(r['record']) or {}).get('outcome', ''), arts=a, clauses=[c for _, c in h])
    if key in seen:
        old = seen[key]
        if len(rec['arts']) > len(old['arts']): out[out.index(old)] = rec; seen[key] = rec
        continue
    seen[key] = rec; out.append(rec)
# Findings read by hand where the operative part is worded or scanned in a way the reader above misses
# (audit of 6 December 2026). Each entry quotes the sentence it rests on. Entries marked "replaces" correct a
# finding the reader got wrong, and say why.
HAND = {h['id']: h for h in json.load(open(f'{ANALYSIS}/african_findings_hand.json'))}
for o in out:
    h = HAND.pop(o['id'], None)
    if h:
        assert h.get('replaces') or not o['arts'], ('hand entry no longer needed', o['id'], o['arts'])
        o['arts'] = sorted(h['arts']); o['clauses'] = [h['clause']] if h['arts'] else []; o['hand'] = True
assert not HAND, ('hand entries with no decision', list(HAND))
json.dump(out, open(f'{ANALYSIS}/african_findings.json', 'w'), ensure_ascii=False)
print('decisions', len(out), 'with a finding of violation', sum(1 for o in out if o['arts']))
