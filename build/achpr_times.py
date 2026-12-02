import csv,re,json,datetime as dt,collections
A='/home/claude/achpr-sources'
MON={m:i+1 for i,m in enumerate('january february march april may june july august september october november december'.split())}
MON.update({m:i+1 for i,m in enumerate('janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split())}); MON.update({'fevrier':2,'aout':8,'decembre':12})
DE=re.compile(r'(\d{1,2})(?:st|nd|rd|th|er)?\s+(?:of\s+)?(January|February|March|April|May|June|July|August|September|October|November|December|janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[uû]t|septembre|octobre|novembre|d[ée]cembre),?\s+(\d{4})',re.I)
DEN=re.compile(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),?\s+(\d{4})',re.I)
def d1(s):
    m=DE.search(s)
    if m:
        try: return dt.date(int(m.group(3)),MON[m.group(2).lower()],int(m.group(1))),m
        except ValueError: pass
    m=DEN.search(s)
    if m:
        try: return dt.date(int(m.group(3)),MON[m.group(1).lower()],int(m.group(2))),m
        except ValueError: pass
    return None,None
def sents(s): return re.split(r'(?<=[a-z0-9\)])\.\s+(?=[A-Z0-9])',s)
REC=re.compile(r'(received|receipt|seized|seised|was submitted to the|lodged with|a re[çc]u|re[çc]ue? (?:la|le|une|par)|saisie?)',re.I)
RECX=re.compile(r'acknowledg|reminder|response|reply|observations|submissions on|brief|note verbale|letter dated|forwarded|transmitted|request',re.I)
VIOL=re.compile(r"(\b(the (African )?Commission|it|the Commissions)\b[^.;]{0,40}?\b(therefore |thus |hence |accordingly |also |, )*(finds|holds|concludes|declares)\b[^.;]{0,90}?(a violation|violations? of|violated|in violation|been violated)|^\s*(\d+\.\s*)?(Declares|D[ée]clare)\b[^.;]{0,120}?(a viol[ée]|has violated|have violated|violated|violation)|Commission[^.;]{0,40}?\b(conclut|constate)\b[^.;]{0,80}?(a viol[ée]|à la violation|la violation|en violation))",re.I)
NOVIOL=re.compile(r"has held|had held|has previously|in its decision in|jurisprudence|prima facie|demandent|demande |disturbing|referred to|noted that|not find|does not|declines|potential|pray|request|urge|submit|argu|alleg|whether|if a State|national courts|ne constate pas|n.a pas|not been violated|no violation|not in violation|not violate|would have to|in order to",re.I)
DONE=re.compile(r'(Done|Adopted|Decided|Decision taken|Meeting at its|Fait|Adopt[ée]e?)[^.]{0,40}?(?:at|during|in|its|à|lors|au cours)?[^.]{0,160}?(\d{1,3})\s*(?:st|nd|rd|th|e|ème|eme)?\s*(Ordinary|Extra-?\s?[Oo]rdinary|Session (?:ordinaire|extraordinaire))[^.]{0,220}',re.I)
SES={}
for r in csv.DictReader(open(f'{A}/sessions.csv')):
    SES[(r['kind'][:5].lower(),int(r['number']))]=r['dates']
def sess_end(kind,num):
    k=('extra' if 'xtra' in kind.lower() else 'ordin',int(num)); s=SES.get(k)
    if not s: return None
    ds=list(DE.finditer(s))
    if ds: return d1(ds[-1].group(0))[0]
    m=re.search(r'(\d{4})',s); return None
out=[]
for r in csv.DictReader(open(f'{A}/index.csv')):
    if r['type']!='Decisions on Communications': continue
    s=re.sub(r'\s+',' ',open(f"{A}/{r['file']}").read())
    body=s.split('---\n',1)[-1] if s.startswith('title:') else s
    ss=sents(body)
    rec=rq=None
    for st in ss[:len(ss)//2+5]:
        if REC.search(st) and not RECX.search(st[:REC.search(st).start()]) and re.search(r'communication|complaint|secretariat|commission|plainte|secr[ée]tariat',st,re.I) and len(st)<500:
            k=REC.search(st).start()
            d,m=d1(st[k:])
            if not d: d,m=d1(st)
            if d: rec,rq=d,st.strip(); break
    vq=None
    for st in ss[int(len(ss)*0.5):]:
        if VIOL.search(st) and not NOVIOL.search(st) and re.search(r'articles?\s+\d|l.article\s+\d',st,re.I) and len(st)<900: vq=st.strip(); break
    dec=dq=None; m=list(DONE.finditer(body))
    if m:
        g=m[-1]; dq=g.group(0)[:300]; ds=list(DE.finditer(g.group(0)))
        ad=re.search(r'(?:Adopted|Adopt[ée]e?|Done|Fait|Decided)\s+(?:on|le)\s+(?:the\s+)?'+DE.pattern,g.group(0),re.I)
        dec=d1(ad.group(0))[0] if ad else (d1(ds[-1].group(0))[0] if ds else sess_end(g.group(3),g.group(2)))
    out.append(dict(title=r['title'],file=r['file'],states=r['states'],year=r['year'],page=r['page_url'],received=rec,quote_received=rq,violation_quote=vq,decided=dec,quote_decided=dq))
c=collections.Counter((bool(o['received']),bool(o['decided']),bool(o['violation_quote'])) for o in out); print(c)
ok=[o for o in out if o['received'] and o['decided'] and o['violation_quote'] and o['decided']>o['received']]
print('merits with both dates',len(ok))
json.dump(out,open('/home/claude/iachr/achpr_times.json','w'),default=str,ensure_ascii=False)
