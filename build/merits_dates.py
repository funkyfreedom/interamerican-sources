import json,re,datetime as dt,collections,sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from paths import WORK
exec(open(os.path.join(HERE,'verify_dates.py')).read().split('rows=[]')[0])  # reuse dates(), text(), C, J, ts
FM=[re.compile(r'(?:[a-f]\)\s*)?Informe de (?:Admisibilidad y )?Fondo(?:\s*No\.?\s*[\d/]+)?'+DASH+r'(?:[Ee]l)\s+'+DATE_ES),
    re.compile(r'(?:[a-f]\)\s*)?(?:Admissibility and )?Merits Report(?:\s*No\.?\s*[\d/]+)?'+DASH+r'On\s+'+DATE_EN),
    re.compile(r'(?:El|el)\s+'+DATE_ES+r'[^.]{0,40}?(?:la Comisi[oó]n )?aprob[oó] el Informe de (?:Admisibilidad y )?Fondo'),
    re.compile(r'On\s+'+DATE_EN+r'[^.]{0,40}?(?:the Commission )?(?:approved|adopted) (?:the )?(?:Admissibility and )?Merits Report')]
M={x['sharedId']:x for x in json.load(open(f'{S}/records/cidh_merits.json'))+json.load(open(f'{S}/records/cidh_adm_merits.json'))}
dc={r['sid']:r for r in json.load(open(f'{WORK}/date_check.json'))}
out=[]
for x in C:
    js=[J[v['value']] for v in x['metadata'].get('documentos_de_la_corteidh') or [] if v['value'] in J]
    js=sorted(js,key=lambda j:(not any(t['label'].startswith(('Merits','Preliminary')) for t in j['metadata'].get('tipo') or []),(j['metadata'].get('fecha') or [{'value':9e12}])[0]['value']))
    fm=qm=None;src=None
    for j in js:
        for f in sorted(j.get('documents') or [],key=lambda f:f.get('language')!='spa'):
            s=text(f['filename'])
            if s: fm,qm=struct(s,FM)
            if fm: src=f['filename'];break
        if fm: break
    sm=sorted({ts(M[v['value']],'fecha') for v in x['metadata'].get('documentos_de_la_cidh') or [] if v['value'] in M and ts(M[v['value']],'fecha')})
    out.append(dict(sid=x['sharedId'],case=x['title'],doc_merits=fm,quote_merits=qm,merits_file=src,summa_merits=sm,ver_pet=(dc.get(x['sharedId']) or {}).get('ver_pet')))
for o in out:
    o['ver_merits']=o['doc_merits'] if o['doc_merits'] and any(abs((o['doc_merits']-d).days)<=3 for d in o['summa_merits']) else None
c=collections.Counter((bool(o['doc_merits']),bool(o['summa_merits']),bool(o['ver_merits'])) for o in out); print(c)
both=[o for o in out if o['ver_merits'] and o['ver_pet']]; print('petition+merits verified',len(both))
json.dump(out,open(f'{WORK}/merits_check.json','w'),default=str,ensure_ascii=False)
