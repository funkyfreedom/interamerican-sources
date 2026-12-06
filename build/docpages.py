import json,glob,os,re,html,unicodedata,collections,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import S,SITE,CHECKS
OUT=f'{SITE}/doc'
KIND={'case':'Case','cidh_admissibility':'Commission admissibility report','cidh_merits':'Commission merits report','cidh_adm_merits':'Commission admissibility and merits report','cidh_resolution':'Commission resolution','cidh_submission_letter':'Commission letter of submission to the Court','court_judgment':'Court judgment','court_order':'Court order','court_president_order':"Order of the Court's President",'separate_opinion':'Separate opinion','provisional_measure':'Provisional measure','judge_commissioner':'Judge or commissioner','hearing':'Hearing'}
LANG={'spa':'Español','eng':'English','por':'Português','fra':'Français'}
e=html.escape
def norm(s): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
def slug(s,used):
    b=re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())).strip('-')[:50] or 's'
    k=b;i=2
    while k in used: k=f'{b}-{i}';i+=1
    used.add(k); return k
DATE_ANY=re.compile(r'\d{1,2}(?:º|°|o)?\s+de\s+[a-záéíóú]+\s+(?:de|del)\s+\d{4}|(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}',re.I)
PAGE=re.compile(r'^\s*[-–]?\s*\d{1,3}\s*[-–]?\s*$')
def blocks(txt):
    body=txt.split('---\n',1)[1] if txt.startswith('source:') else txt
    out=[]
    for b in re.split(r'\n\s*\n',body):
        lines=[l for l in b.split('\n') if l.strip() and not PAGE.match(l)]
        if not lines: continue
        s=' '.join(l.strip() for l in lines)
        s=re.sub(r'(\w)- (\w)',r'\1\2',s) if re.search(r'\w- \w',s) and False else s
        out.append(s)
    # merge a block into the previous one when the previous ends mid-sentence and this starts lowercase
    m=[]
    for s in out:
        if m and re.match(r'^[a-záéíóúñç(“"]',s) and not re.search(r'[.:;!?]["”)]?$',m[-1]): m[-1]+=' '+s
        else: m.append(s)
    return m
def render(rec,f,kind,others,marks):
    p=f"{S}/texts/{kind}/{f['filename'][:-4]}.txt"
    txt=open(p).read() if os.path.exists(p) else ''
    bl=blocks(txt); toc=f.get('toc') or []; used=set(); nav=[]; heads={}
    tn=[(t,norm(t['label'])) for t in toc if norm(t['label'])]
    ti=0
    for i,b in enumerate(bl):
        nb=norm(b)
        if len(b)<220:
            for j in range(ti,min(ti+6,len(tn))):
                t,k=tn[j]
                if k and (nb==k or (nb.startswith(k) and len(k)>8) or (k.startswith(nb) and len(nb)>6)):
                    sid=slug(t['label'],used); heads[i]=(sid,t['indentation']); nav.append((sid,t['label'],t['indentation'])); ti=j+1; break
    paras=[]
    for i,b in enumerate(bl):
        if i in heads:
            sid,ind=heads[i]; h='h2' if ind==0 else 'h3'
            paras.append(f'<{h} id="{sid}">{e(b)}</{h}>'); continue
        m=re.match(r'^(\d{1,4})\.\s',b); pid=f' id="para-{m.group(1)}"' if m else ''
        t=e(b)
        for name,q in marks:
            if f'id="{name}"' in ''.join(paras) or f'id="{name}"' in t: continue
            q=re.sub(r'\s+',' ',q).strip()
            dm=DATE_ANY.search(q)
            core=q[dm.start():dm.start()+55] if dm else q[:55]
            core=e(core.rstrip())
            k=t.find(core) if core else -1
            if k<0 and dm: 
                core=e(dm.group(0)); k=t.find(core) if core in t and e(q[max(0,dm.start()-25):dm.start()].strip()[-15:]) in t else -1
            if k>=0:
                a=t.rfind('. ',0,k); a=0 if a<0 else a+2
                z=t.find('. ',k+len(core)); z=len(t) if z<0 else z+1
                t=t[:a]+f'<mark id="{name}">'+t[a:z]+'</mark>'+t[z:]
        cls=' class="fn"' if re.match(r'^\d{1,3}\s+\S',b) and len(b)<600 and not m else ''
        paras.append(f'<p{pid}{cls}>{t}</p>')
    meta=rec['metadata']
    country='; '.join(v.get('label','') for v in meta.get('país') or [] if isinstance(v,dict))
    date=''
    v=(meta.get('fecha') or [{}])[0].get('value')
    if isinstance(v,(int,float)):
        import datetime; d=datetime.datetime.fromtimestamp(v,datetime.UTC).date(); date=f"{d.day} {d.strftime('%B')} {d.year}"
    title=re.sub(r'\.pdf$','',f.get('originalname') or rec['title'],flags=re.I)
    lang=LANG.get(f.get('language'),f.get('language') or '')
    hl={'spa':'es','eng':'en','por':'pt','fra':'fr'}.get(f.get('language'),'')
    alt=''.join(f'<li><a href="/doc/{o["filename"][:-4]}/">{e(LANG.get(o.get("language"),o.get("language") or "other"))}</a></li>' for o in others if o['filename']!=f['filename'])
    navh=''.join(f'<li class="l{min(ind,2)}"><a href="#{sid}">{e(lab)}</a></li>' for sid,lab,ind in nav)
    desc=f"{KIND[kind]}{' on '+country if country else ''}{', '+date if date else ''}. Full text from the record, with links to every paragraph."
    return title,f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title[:70])} | Africamericas</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="https://africamericas.org/doc/{f['filename'][:-4]}/"><meta name="robots" content="index, follow">
<meta property="og:type" content="article"><meta property="og:site_name" content="Africamericas"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="https://africamericas.org/doc/{f['filename'][:-4]}/"><meta property="og:image" content="https://africamericas.org/og.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#ffffff">
<link rel="stylesheet" href="/doc.css"></head><body>
<a class="skip" href="#text">Skip to the text</a>
<header class="top"><a href="/" class="brand"><img src="/favicon.svg" width="32" height="32" alt="">Africamericas</a> <nav class="tn" aria-label="Main"><a href="/africa/">Africa</a><a href="/americas/">Americas</a><a href="/compared/">Compared</a><a href="/library/">Library</a></nav></header>
<div class="wrap">
<aside class="side" aria-label="Contents">{('<details open class="toc"><summary>Contents</summary><ol>'+navh+'</ol></details>') if navh else ''}
<div class="meta"><p><b>{e(KIND[kind])}</b></p>{f'<p>{e(country)}</p>' if country else ''}{f'<p>{date}</p>' if date else ''}<p>{e(lang)} · {f.get('_pages','')} pages</p>
{f'<p>Also in:</p><ul>{alt}</ul>' if alt else ''}
<p><a href="https://summa.cejil.org/api/files/{f['filename']}">Original PDF</a><br><a href="https://summa.cejil.org/en/entity/{rec['sharedId']}">Record in SUMMA</a></p></div></aside>
<div class="col">{'<form class="find" id="find" role="search" onsubmit="return false"><label for="q">Search this document</label><input id="q" type="search" autocomplete="off"><button type="button" class="prev" aria-label="Previous match">↑</button><button type="button" class="next" aria-label="Next match">↓</button><output aria-live="polite"></output></form>' if (f.get('_pages') or 0)>3 else ''}
<main id="text" class="doc"{f' lang="{hl}"' if hl else ''}>
<h1>{e(title)}</h1>
<p class="note" lang="en">Text extracted from the PDF published in SUMMA. Page layout and footnotes may be imperfect; the PDF is the authoritative version. Cite paragraphs with the link next to each number.</p>
{''.join(paras)}
</main></div></div>
<footer><p>Decisions belong to the Inter-American Commission and Court of Human Rights. SUMMA records are credited to CEJIL and HURIDOCS. Made by Daniel D'Esposito, with Claude.</p>
<p class="pod">This website was produced by Daniel D'Esposito, as part of <a href="https://thepowerofdocumentation.org"><strong>The Power of Documentation</strong></a> project. With AI tools like Claude, anyone can now turn open documents into libraries and charts like these very quickly. It takes imagination, and it takes the raw documents. Thank you to HURIDOCS for Uwazi, which keeps collections like these open and within reach.</p>
<p><strong>Accessibility.</strong> I built this site to work with a keyboard, screen readers, phone screens and 200% zoom, with high-contrast text, and I aim for WCAG 2.2 AA. If anything gets in your way, <a href="/contact/">tell me</a> and I'll fix it.</p></footer>
<script src="/doc.js" defer></script></body></html>'''
if __name__=='__main__':
    import sys
    st={f['filename']: {'pages': int(f['pages'] or 0)} for f in __import__('csv').DictReader(open(f'{S}/files.csv'))}   # page counts recorded at extraction
    marks=collections.defaultdict(list)
    for r in json.load(open(f'{CHECKS}/finding1_waiting_time.json'))['cases']:
        marks[r['judgment_file']]+= [('petition',r['quote_petition']),('submission',r['quote_submission'])]
    n=0;tot=0;navd=0
    for p in glob.glob(f'{S}/records/*.json'):
        kind=p.split('/')[-1][:-5]
        for rec in json.load(open(p)):
            fs=rec.get('documents') or []
            for f in fs:
                f['_pages']=st.get(f['filename'],{}).get('pages','')
                title,page=render(rec,f,kind,fs,marks.get(f['filename'],[]))
                d=f"{OUT}/{f['filename'][:-4]}"; os.makedirs(d,exist_ok=True)
                open(f'{d}/index.html','w').write(page); n+=1; tot+=len(page); navd+=('class="toc"' in page)
    print(n,'pages',round(tot/1e6),'MB','with side nav',navd)
