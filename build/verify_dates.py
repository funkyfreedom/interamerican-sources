import json,re,os,datetime,collections,csv,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import S,WORK
C=json.load(open(f'{S}/records/case.json')); J={x['sharedId']:x for x in json.load(open(f'{S}/records/court_judgment.json'))}
MES={m:i+1 for i,m in enumerate('enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split())}; MES['setiembre']=9
MON={m:i+1 for i,m in enumerate('january february march april may june july august september october november december'.split())}
DES=r'(\d{1,2})(?:º|°|o)?\s+de\s+(%s)\s+(?:de|del)\s+(\d{4})'%'|'.join(MES)
DEN=r'(%s)\s+(\d{1,2}),?\s+(\d{4})'%'|'.join(m.capitalize() for m in MON)
def dates(s):
    out=[]
    for m in re.finditer(DES,s,re.I): 
        try: out.append((m.start(),datetime.date(int(m.group(3)),MES[m.group(2).lower()],int(m.group(1))),m.group(0)))
        except ValueError: pass
    for m in re.finditer(DEN,s):
        try: out.append((m.start(),datetime.date(int(m.group(3)),MON[m.group(1).lower()],int(m.group(2))),m.group(0)))
        except ValueError: pass
    return sorted(out)
SUB0=re.compile(r'(somet\w+[^.]{0,200}?(jurisdicci[oó]n|conocimiento) de la Corte|present\w+[^.]{0,80}?ante la Corte[^.]{0,60}?(demanda|caso)|submitted[^.]{0,200}?(jurisdiction|to the (Inter-American )?Court))',re.I)
PET0=re.compile(r'(petici[oó]n inicial|presentaron? (la|una) petici[oó]n|petici[oó]n (fue )?presentada|denuncia (fue )?presentada|initial petition|lodged (a|the) petition|petition was (lodged|filed|submitted)|filed (a|the) petition|presented (a|the) petition)',re.I)
def text(fn):
    p=f"{S}/texts/court_judgment/{fn[:-4]}.txt"
    if not os.path.exists(p): return ''
    s=open(p).read(); s=s.split('---\n',1)[1] if '---\n' in s else s
    return re.sub(r'\s+',' ',s)[:40000]
SUB=re.compile(r'(somet\w+ a la jurisdicci[oó]n|somet\w+[^.]{0,120}?(caso|demanda)[^.]{0,80}?Corte|present\w+[^.]{0,150}?(demanda|caso)[^.]{0,60}?Corte|art[ií]culos? 51 y 61|Articles 51 and 61|submitted[^.]{0,160}?(jurisdiction|to the (Inter-American )?Court|application|the case))',re.I)
PET=re.compile(r'(petici[oó]n|denuncia|petition|complaint)',re.I)
PETV=re.compile(r'(present\w+|recib\w+|interpus\w+|lodged|received|filed|submitted|presented)',re.I)
XS=re.compile(r'medidas provisionales|provisional measures|solicitud de medidas',re.I)
XP=re.compile(r'adher|Estado Parte|State Party|aceptó la competencia|accepted the|informe de admisibilidad|admissibility report|amicus',re.I)
BAD=re.compile(r'contestaci|answer|escrito de solicitudes|brief|informe de admisibilidad|admissibility report|informe de fondo|merits report|notific|audiencia|hearing|asesinad|murder|detenid|arrest',re.I)
def near(s,rx,maxgap=None):
    sents=re.split(r'(?<=[a-záéíóú\)\]”"])\.\s+(?=[A-ZÁÉÍÓÚ0-9(“"])',s)
    for st in sents:
        if len(st)>900 or not rx.search(st): continue
        if rx is SUB and XS.search(st): continue
        if rx is PET and (XP.search(st) or not PETV.search(st)): continue
        ds=dates(st)
        if not ds or ds[0][0]>160: continue
        if BAD.search(st[:ds[0][0]]): continue
        return ds[0][1], st[:400]
    return None,None
DASH=r'\s*\.?\s*[-–—]+\s*'
DATE_ES=r'(\d{1,2}(?:º|°|o)?\s+de\s+[a-zA-Záéíóú]+\s+(?:de|del)\s+\d{4})'
DATE_EN=r'([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})'
SP=[re.compile(r'(?:[a-e]\)\s*)?Petici[oó]n(?:es)?(?: inicial)?'+DASH+r'(?:El|el)\s+'+DATE_ES),
    re.compile(r'(?:[a-e]\)\s*)?Petitions?'+DASH+r'On\s+'+DATE_EN),
    re.compile(r'(?:petici[oó]n|denuncia)(?: inicial)? (?:No\.?|número|N[°º]) ?[\d.,]+[^.;]{0,40}?(?:presentada|recibida|interpuesta)[^.;]{0,120}?el\s+'+DATE_ES,re.I),
    re.compile(r'(?:petition|complaint) (?:No\.?|number) ?[\d.,]+[^.;]{0,40}?(?:lodged|received|filed|presented|submitted)[^.;]{0,120}?on\s+'+DATE_EN,re.I)]
SS=[re.compile(r'(?:Sometimiento (?:del caso )?(?:a|ante) la Corte|El caso sometido a la Corte)'+DASH+r'(?:[^.]{0,60}?,\s*)?(?:[Ee]l)\s+'+DATE_ES),
    re.compile(r'(?:Submission (?:of the case )?to the Court|The case submitted to the Court)'+DASH+r'(?:[^.]{0,60}?,\s*)?On\s+'+DATE_EN)]
def struct(s,rxs):
    for rx in rxs:
        m=rx.search(s)
        if m:
            d=dates(m.group(1))
            if d: return d[0][1], s[max(0,m.start()-20):m.end()+200]
    return None,None
def ts(x,f):
    v=(x['metadata'].get(f) or [{}])[0].get('value'); return datetime.datetime.fromtimestamp(v,datetime.UTC).date() if isinstance(v,(int,float)) else None
NL={x['sharedId']:x for x in json.load(open(f'{S}/records/cidh_submission_letter.json'))}
rows=[]
for x in C:
    sp,ss=ts(x,'denuncia_ante_la_cidh'),ts(x,'presentación_ante_la_corteidh')
    if not(sp and ss): continue
    js=[J[v['value']] for v in x['metadata'].get('documentos_de_la_corteidh') or [] if v['value'] in J]
    js=sorted(js,key=lambda j:(not any(t['label'].startswith(('Merits','Preliminary')) for t in j['metadata'].get('tipo') or []), (j['metadata'].get('fecha') or [{'value':9e12}])[0]['value']))
    fp=fs=None; qp=qs=''; src=''
    for j in js:
        for f in sorted(j.get('documents') or [],key=lambda f:f.get('language')!='spa'):
            s=text(f['filename'])
            if not s: continue
            if not fs:
                fs,qs=struct(s,SS)
                if not fs: fs,qs=near(s,SUB)
                src=src or f['filename']
            if not fp:
                fp,qp=struct(s,SP)
                if not fp: fp,qp=near(s,PET)
            if fp and fs: break
        if fp and fs: break
    lets=[NL[v['value']] for v in x['metadata'].get('documentos_de_la_cidh') or [] if v['value'] in NL]
    ld=sorted({ts(l,'fecha') for l in lets if ts(l,'fecha')})
    rows.append(dict(letter_dates=ld,case=x['title'],sid=x['sharedId'],summa_petition=sp,doc_petition=fp,summa_submission=ss,doc_submission=fs,judgment_file=src,quote_petition=qp,quote_submission=qs))
cnt=collections.Counter()
for r in rows:
    for k in ('petition','submission'):
        pass
    for k in ('petition','submission'):
        d,sm=r['doc_'+k],r['summa_'+k]
        cnt[k+(':nodoc' if not d else (':match' if d==sm else (':near' if abs((d-sm).days)<=31 else ':differs')))]+=1
print(len(rows),sorted(cnt.items()))
# verified petition date: the judgment's date, when SUMMA's record agrees within 3 days
for r in rows:
    d,sm=r['doc_petition'],r['summa_petition']
    r['ver_pet']=d if d and sm and abs((d-sm).days)<=3 else None
print('petition verified',sum(1 for r in rows if r['ver_pet']))
json.dump(rows,open(f'{WORK}/date_check.json','w'),default=str,ensure_ascii=False)
