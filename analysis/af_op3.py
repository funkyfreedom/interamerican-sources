import csv,json,re,os,collections
idx={r['record']:r for r in csv.DictReader(open('achpr-sources/index.csv'))}
R=json.load(open('/tmp/af_arts.json'))
OP=re.compile(r'(For (these|the (fore)?going|the above|all the above|all these) reasons|Based on the (above|foregoing)|In (view|light) of the (above|foregoing)|Par ces motifs|Pour ces raisons|Au vu de ce qui pr[ée]c[èe]de|Decision (of the (African )?Commission )?on (the )?Merits?|D[ée]cision de la Commission (africaine )?sur le fond|Accordingly,? the (African )?Commission:)',re.I)
NEG=re.compile(r'\bno violation|not (been )?violated|not in violation|is not in breach|did not violate|has not violated|does not find|no need to (rule|pronounce|consider)|not necessary to|n.a pas viol|pas de violation|aucune violation|ne constate pas|pas lieu de|not established|has not been established',re.I)
POS=re.compile(r'\bviolat|\bbreach|in contravention|\bviol[ée]|la violation',re.I)
DIR=re.compile(r'^\W*(\d+\.\s*)?(urges|requests|recommends|calls|appeals|invites|exhorte|demande|recommande|invite)',re.I)
ART=re.compile(r'(?:Articles?|articles?|l.article|les articles|art\.)\s+((?:\d{1,2}(?:\s*\(\s*\d\s*\)|\.\d)?(?:\s*\([a-d]\))*[\s,etand&]*)+)')
FIND=re.compile(r'\b(finds?|holds?|declares?|decides?|observes?|concludes?|dit|d[ée]clare|constate|conclut|ont [ée]t[ée] viol|a viol[ée]|have been violated|has violated|have violated|violated|is in violation|are in violation|there (has|have) been (a )?violations?)\b',re.I)
ALLEG=re.compile(r'Summary of Procedure|pray|alleg|requests? that|Complainants? (states?|asks?|requests?)|submit|argu|contend|claim|aver|called upon|examine|request(ed)? the Commission|prays|soutien|all[èe]gu|whether|if the',re.I)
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
        for it in items:
            if POS.search(it) and not NEG.search(it) and not DIR.search(it):
                if re.search(r'Maputo|Children.s Charter|Covenant|Convention',it) and not re.search(r'African Charter|Charte africaine|the Charter|la Charte',it): continue
                if not FIND.search(it) or ALLEG.search(it): continue
                a=artset(it)
                if a: hits.append((sorted(a),re.sub(r'\s+',' ',it)[:220]))
        if hits: best=hits   # keep the last block that has violation clauses
    return best or []
out=[]
seen={}
for r in R:
    if r['outcome'] not in ('Decided on merits','Review on merits',''): continue
    t=open('achpr-sources/'+idx[r['id']]['file'],errors='ignore').read().split('---',1)[-1]
    h=parse(t); a=sorted({x for s,_ in h for x in s})
    key=tuple(sorted(set(re.findall(r'\b\d{1,3}/\d{2,4}\b',r['title'])))) or (r['id'],)
    rec=dict(id=r['id'],title=r['title'],states=r['states'],year=r['year'],outcome=r['outcome'],arts=a,clauses=[c for _,c in h])
    if key in seen:
        old=seen[key]
        if len(rec['arts'])>len(old['arts']): out[out.index(old)]=rec; seen[key]=rec
        continue
    seen[key]=rec; out.append(rec)
json.dump(out,open('/tmp/af_op.json','w'),ensure_ascii=False)
print('merits',len(out),'with arts',sum(1 for o in out if o['arts']))
for i,o in enumerate(out):
    print(f"\n[{i}] {o['title'][:70]} ({o['year']}) -> {o['arts']}")
    for c in o['clauses'][:3]: print('    ·',c[:200])
