"""Dates for Finding 2, African side: when each complaint reached the Commission and when the
merits decision was adopted, both quoted from the decision and each checked against a second source.

Rules (a decision is left out when any of them fails; nothing is estimated):
- Received: a sentence saying that the Secretariat or the Commission received the complaint or
  communication. Sentences about other filings (briefs, observations, replies, letters,
  acknowledgements) and about complaints lodged at home (police, prosecutors, national courts) do
  not count. A decision to be seized is not a date of receipt. Where a sentence gives a receipt date
  and a later acknowledgement date, the receipt date is used.
  Second source: the year of receipt must agree with the communication number (NNN/YY), which the
  Secretariat assigns on registration: the same year or the year before.
- Decided: the closing line of the decision ("Done at / Adopted at the Nth Ordinary Session ...").
  The date used is the last day of that session in the Commission's own session table
  (achpr-sources/sessions.csv). If the closing line also states a date, it must fall within that
  session. A line about deferring a decision is not a decision.
- Merits: the decision must contain a sentence in which the Commission finds or declares a
  violation of a numbered article (same test as the rights count).
- One row per communication: when the Commission's site holds several versions of the same
  decision, the first version that passes every rule is kept.
Writes WORK/achpr_times.json (every decision, with the reason it was kept or left out) and
summa/checks/achpr_merits_times.json (the same file, kept with the sources)."""
import csv, re, json, datetime as dt, collections, sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import A, WORK, CHECKS

MONTHS = 'january february march april may june july august september october november december'.split()
MON = {m: i + 1 for i, m in enumerate(MONTHS)}
MON.update({m: i + 1 for i, m in enumerate('janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split())})
MON.update({'fevrier': 2, 'aout': 8, 'decembre': 12})
MN = r'(January|February|March|April|May|June|July|August|September|October|November|December|janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[uû]t|septembre|octobre|novembre|d[ée]cembre)'
DE = re.compile(r'(?<!\d)(\d{1,2})\s?(?:st|nd|rd|th|er|ème)?\s*(?:of\s+)?' + MN + r',?\s+(\d{4})', re.I)
DEN = re.compile(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),?\s+(\d{4})', re.I)
# "10 January and 23 September 2003": the first date borrows the year of the second
DPAIR = re.compile(r'(?<!\d)(\d{1,2})\s?(?:st|nd|rd|th|er)?\s*' + MN + r'\s+(?:and|et)\s+\d{1,2}\s?(?:st|nd|rd|th|er)?\s*' + MN + r',?\s+(\d{4})', re.I)


def mk(y, m, d):
    try: return dt.date(int(y), MON[m.lower()], int(d))
    except (ValueError, KeyError): return None


def first_date(s):
    """Earliest-positioned full date in s."""
    best = None
    for rx, f in ((DPAIR, lambda m: mk(m.group(4), m.group(2), m.group(1))),
                  (DE, lambda m: mk(m.group(3), m.group(2), m.group(1))),
                  (DEN, lambda m: mk(m.group(3), m.group(1), m.group(2)))):
        m = rx.search(s)
        if m and f(m) and (best is None or m.start() < best[0]): best = (m.start(), f(m))
    return best[1] if best else None


def sents(s): return re.split(r'(?<=[a-z0-9\)])\.\s+(?=[A-Z0-9])', s)


# -------------------------------------------------------------- received
RECV = re.compile(r'(complaint|communication)s?\b[^.]{0,80}?\b(was|were|had been)\s+(?:\w+\s+){0,3}received'
                  r'|(complaint|communication)s?\b[^.]{0,60}?\band received'
                  r'|received[^.]{0,90}?\b(complaints?|communications?)\b'
                  r'|\bre[çc]u\b[^.]{0,200}?\b(communication|plainte|requ[êe]te)'
                  r'|(communication|plainte|requ[êe]te)[^.]{0,60}?(a|ont) [ée]t[ée] re[çc]ue?', re.I)
WHO = re.compile(r'secretariat|secr[ée]tariat|the (african )?commission|la commission', re.I)
NOT_RECEIPT = re.compile(r'supplementary|brief|observations|submissions?|response|reply|r[ée]ponse|note verbale|reminder|rappel|'
                         r'amended|additional|further|informations? compl|evidence|annex|not received|had not|n.a pas re[çc]u|'
                         r'arguments?|copy|copie|letter|lettre|documents|correspondence|request|written|decision on|admissibility|merits|'
                         r'respondent state (informed|received|acknowledged)|police|prosecut|parquet|procureur|PPO|national court|high court', re.I)


DATED = re.compile(r'\b(dated|dat[ée]e? du)\s+(?:the\s+)?\d{1,2}\s?(?:st|nd|rd|th|er)?\s*' + MN + r',?\s+\d{4}', re.I)


def receipt(ss):
    """First qualifying sentence; None when two sentences give different dates for the same complaint."""
    found = []
    for st in ss[: len(ss) // 2 + 5]:
        if len(st) > 500: continue
        m = RECV.search(st)
        if not m or not WHO.search(st) or NOT_RECEIPT.search(st): continue
        clean = DATED.sub('', st)                      # "the Complaint dated 30 April 2010" is not a receipt date
        m = RECV.search(clean) or m
        k = re.search(r'\b(received|re[çc]ue?)\b', clean[m.start():], re.I)
        tail = clean[m.start() + (k.start() if k else 0):]
        acc = re.search(r'acknowledg|accus[ée] r[ée]ception', tail, re.I)
        d = first_date(tail[:acc.start()] if acc else tail) or first_date(clean[:m.start()])
        if d: found.append((d, st.strip()))
    if not found: return None, None, None
    d, q = found[0]
    joined = any(re.search(r'separately|two complaints|deux (plaintes|communications)|joined|jointe', x, re.I) for _, x in found)
    other = [x for x, _ in found if abs((x - d).days) > 3]
    if other and not joined:
        return None, q, f'the decision gives two dates of receipt ({d} and {other[0]})'
    return d, q, None


# -------------------------------------------------------------- decided
SESS = {}
for r in csv.DictReader(open(f'{A}/sessions.csv')):
    ds = r['dates']
    yr = re.findall(r'\d{4}', ds)
    end = first_date(re.split(r'[–-]', ds)[-1].strip())
    st = re.split(r'[–-]', ds)[0].strip()
    if not re.search(r'\d{4}', st): st = st + ' ' + (re.search(MN, ds, re.I).group(0) if not re.search(MN, st, re.I) else '') + ' ' + yr[-1]
    start = first_date(re.sub(r'\s+', ' ', st)) or end
    SESS[('extra' if r['kind'].startswith('Extra') else 'ordin', int(r['number']))] = (start, end, r['session'])
DONE = re.compile(r'(Done|Adopted|Decided|Fait|Adopt[ée]e?)\b[^.]{0,160}?\b(\d{1,3})\s*(?:st|nd|rd|th|e|ème|eme|°)?\s*'
                  r'((?:Private\s+)?(?:Ordinary|Extra-?\s?[Oo]rdinary)|Session\s+(?:ordinaire|extraordinaire))[^.]{0,220}', re.I)
DEFER = re.compile(r'defer|report|postpone|ajourn', re.I)


def decided(body):
    ms = [m for m in DONE.finditer(body) if not DEFER.search(m.group(0)[:60])]
    if not ms: return None, None, 'no closing line naming a session'
    m = ms[-1]
    kind = 'extra' if re.search(r'extra', m.group(3), re.I) else 'ordin'
    s = SESS.get((kind, int(m.group(2))))
    if not s or not s[1]: return None, m.group(0), 'session not in the session table'
    line = m.group(0)
    stated = [d for d in (first_date(line[x.start():]) for x in DE.finditer(line)) if d]
    lo, hi = (s[0] or s[1]) - dt.timedelta(days=3), s[1] + dt.timedelta(days=3)
    if stated and not all(lo <= d <= hi for d in stated):
        return None, line, f'the date in the closing line falls outside the session it names ({max(stated)}; {s[2]}, {s[0]} to {s[1]})'
    adopted_on = re.search(r'(?:Adopted|Adopt[ée]e?|Done|Fait|Decided)\s+(?:on|le)\s+(?:the\s+)?' + DE.pattern, line, re.I)
    when = first_date(adopted_on.group(0)) if adopted_on else (max(stated) if stated else s[1])
    return when, line.strip()[:300], None


# -------------------------------------------------------------- merits test (same as the rights count)
VIOL = re.compile(r"(\b(the (African )?Commission|it|the Commissions)\b[^.;]{0,40}?\b(therefore |thus |hence |accordingly |also |, )*(finds|holds|concludes|declares)\b[^.;]{0,90}?(a violation|violations? of|violated|in violation|been violated)|^\s*(\d+\.\s*)?(Declares|D[ée]clare)\b[^.;]{0,120}?(a viol[ée]|has violated|have violated|violated|violation)|Commission[^.;]{0,40}?\b(conclut|constate)\b[^.;]{0,80}?(a viol[ée]|à la violation|la violation|en violation))", re.I)
NOVIOL = re.compile(r"has held|had held|has previously|in its decision in|jurisprudence|prima facie|demandent|demande |disturbing|referred to|noted that|not find|does not|declines|potential|pray|request|urge|submit|argu|alleg|whether|if a State|national courts|ne constate pas|n.a pas|not been violated|no violation|not in violation|not violate|would have to|in order to", re.I)

NUM = re.compile(r'(?<![\d/])(\d{2,3})\s*[/–-]\s*(\d{2}|(?:19|20)\d{2})(?![\d/])')


def numbers(title): return sorted({(int(a), int(b[-2:])) for a, b in NUM.findall(title.replace('_', '/'))})


out = []
for r in csv.DictReader(open(f'{A}/index.csv')):
    if r['type'] != 'Decisions on Communications': continue
    s = re.sub(r'\s+', ' ', open(f"{A}/{r['file']}", errors='ignore').read())
    body = s.split('---', 1)[-1] if s.startswith('title:') else s
    ss = sents(body)
    rec, rq, why_r = receipt(ss)
    vq = None
    for st in ss[int(len(ss) * 0.5):]:
        if VIOL.search(st) and not NOVIOL.search(st) and re.search(r'articles?\s+\d|l.article\s+\d', st, re.I) and len(st) < 900:
            vq = st.strip(); break
    dec, dq, why_d = decided(body)
    nums = numbers(r['title'])
    why = None
    if not vq: why = 'no finding of a violation'
    elif not rec: why = why_r or 'no sentence stating when the complaint was received'
    elif not dec: why = why_d
    elif not nums: why = 'no communication number to check the date of receipt against'
    elif not any(rec.year % 100 in (yy, (yy - 1) % 100) for _, yy in nums):
        why = f'date of receipt ({rec}) does not agree with the communication number ' + ', '.join(f'{a}/{b:02d}' for a, b in nums)
    elif dec <= rec: why = 'decision date is not after the date of receipt'
    out.append(dict(title=r['title'], file=r['file'], states=r['states'], year=r['year'], page=r['page_url'], numbers=nums,
                    received=rec, quote_received=rq, violation_quote=vq, decided=dec, quote_decided=dq, kept=why is None, reason=why))

# one row per communication
seen = set()
for o in out:
    key = tuple(o['numbers']) or (o['file'],)
    if o['kept']:
        if key in seen: o['kept'] = False; o['reason'] = 'another version of the same decision is used'
        else: seen.add(key)
c = collections.Counter(o['reason'] or 'kept' for o in out if o['violation_quote'])
for k, v in c.most_common(): print(f'{v:4d}  {k}')
print('kept', sum(o['kept'] for o in out))
json.dump(out, open(f'{WORK}/achpr_times.json', 'w'), default=str, ensure_ascii=False, indent=0)
shutil.copy(f'{WORK}/achpr_times.json', f'{CHECKS}/achpr_merits_times.json')
