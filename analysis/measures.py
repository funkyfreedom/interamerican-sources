"""Classifies the operative points of the Court's orders on monitoring compliance into kinds of order
and writes analysis/compliance_measures.json (used by build/stories.py for the Accountability page)."""
import json,csv,re,collections,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'build'))
from paths import S,ANALYSIS
recs={x['sharedId']:x for x in csv.DictReader(open(f'{S}/index.csv'))}
files=collections.defaultdict(list)
for f in csv.DictReader(open(f'{S}/files.csv')): files[(f['kind'],f['record'])].append(f)
MT=[('Pay compensation and costs',r'pag(ar|o)\b|indemniz|compensaci|costas y gastos|reintegr'),
('Publish the judgment',r'public(ar|aci[óo]n)|difundir|difusi[óo]n'),
('Public apology or act',r'acto p[úu]blico|reconocimiento (p[úu]blico )?de (su )?responsabilidad|disculpa'),
('Investigate, prosecute, punish',r'investiga|juzgar|sancionar|enjuiciar|procesar|responsables'),
('Search for the missing',r'b[úu]squeda|paradero|restos|identificar los restos|exhum'),
('Change laws or practices',r'adecu(ar|e)|reform|legislaci|ley |normativ|tipificar|derogar|protocolo'),
('Medical and psychological care',r'tratamiento|atenci[óo]n (m[ée]dica|psicol)|rehabilitaci'),
('Training of officials',r'capacitaci|formaci[óo]n|curso|programa de (educaci|formaci)'),
('Memorial, scholarship, other symbolic',r'monumento|placa|memorial|beca|nombre de|calle|plaza'),
('Restore rights (land, job, record)',r'reincorpor|restitu|titula|demarca|delimit|territorio|tierras|anular|dejar sin efecto|antecedentes'),
]
MR=[(a,re.compile(b,re.I)) for a,b in MT]
def types(s): return {a for a,r in MR if r.search(s)}
CO=json.load(open(f'{S}/records/court_order.json'))
case_orders=collections.defaultdict(list)
for o in CO:
    fs=files.get(('court_order',o['sharedId']),[]); fs.sort(key=lambda f:f['language']!='spa')
    if not fs or fs[0]['language']!='spa': continue
    p=f'{S}/texts/court_order/{fs[0]["filename"][:-4]}.txt'
    if not os.path.exists(p): continue
    t=open(p,errors='ignore').read()
    if not re.search(r'Supervisi[óo]n de Cumplimiento',t[:3000],re.I): continue
    r=recs.get(o['sharedId'],{}); case=re.split(r'\.\s|Resoluci',o['title'])[0].strip()
    m=list(re.finditer(r'\n\s*(DECLARA|RESUELVE)\s*:?',t))
    op=t[m[0].start():] if m else t[int(len(t)*.75):]
    case_orders[(case,r.get('country',''))].append((r.get('date',''),op))
done=collections.Counter(); pend=collections.Counter(); closed=set()
for k,L in case_orders.items():
    L.sort()
    for d,op in L:
        for cl in re.split(r'\n\s*\d+\.\s',op):
            if re.search(r'cumplimiento total|totalmente',cl,re.I) and not re.search(r'pendiente',cl,re.I):
                for ty in types(cl): done[(k,ty)]=1
    last=L[-1][1]
    if re.search(r'(dar por conclu|archivar el expediente)',last,re.I): closed.add(k)
    m=re.search(r'(pendientes? de cumplimiento|mantener abierto el procedimiento de supervisi[óo]n)[\s\S]{0,4000}',last,re.I)
    if m and k not in closed:
        for ty in types(m.group()[:3000]): pend[(k,ty)]=1
print('cases with supervision orders',len(case_orders),'closed',len(closed))
D=collections.Counter(ty for (k,ty) in done); P=collections.Counter(ty for (k,ty) in pend)
print(f"{'measure':42s} complied(cases) still pending(cases) share complied")
for a,_ in MT:
    d,p=D[a],P[a]; print(f"{a:42s} {d:5d} {p:5d}   {100*d/(d+p) if d+p else 0:5.0f}%")
json.dump({'closed':sorted(map(list,closed)),'done':sorted(list(k)+[t] for (k,t) in done),'pend':sorted(list(k)+[t] for (k,t) in pend)},open(f'{ANALYSIS}/compliance_measures.json','w'),ensure_ascii=False)
