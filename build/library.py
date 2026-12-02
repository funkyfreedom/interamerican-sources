import json,glob,re,datetime as dt,sys,collections
sys.path.insert(0,'/home/claude/iachr/build')
from common import page,write,e,SITE
from docpages import KIND
S='/home/claude/interamerican-sources/summa'
st=json.load(open('/home/claude/iachr/ext_status.json'))
L=[]
for p in glob.glob(f'{S}/records/*.json'):
    k=p.split('/')[-1][:-5]
    for x in json.load(open(p)):
        v=(x['metadata'].get('fecha') or [{}])[0].get('value')
        yr=dt.datetime.fromtimestamp(v,dt.UTC).year if isinstance(v,(int,float)) else None
        c=[c.get('label') for c in x['metadata'].get('país') or [] if isinstance(c,dict)]
        for f in x.get('documents') or []:
            t=re.sub(r'\.pdf$','',f.get('originalname') or x['title'],flags=re.I)
            L.append([f['filename'][:-4],t,k,'; '.join(c),yr,f.get('language') or '',st.get(f['filename'],{}).get('pages',0)])
L.sort(key=lambda r:(-(r[4] or 0),r[1]))
json.dump({'kinds':KIND,'docs':L},open(f'{SITE}/library/index.json','w') if False else open('/tmp/lib.json','w'),ensure_ascii=False,separators=(',',':'))
import os; os.makedirs(f'{SITE}/library',exist_ok=True)
json.dump({'kinds':KIND,'docs':L},open(f'{SITE}/library/docs.json','w'),ensure_ascii=False,separators=(',',':'))
kc=collections.Counter(r[2] for r in L); cc=collections.Counter(c for r in L for c in r[3].split('; ') if c)
yrs=[r[4] for r in L if r[4]]
kinds_opts=''.join(f'<option value="{k}">{e(KIND[k])} ({kc[k]})</option>' for k in sorted(kc,key=lambda k:-kc[k]))
ctry_opts=''.join(f'<option value="{e(c)}">{e(c)} ({n})</option>' for c,n in sorted(cc.items()))
lang_opts=''.join(f'<option value="{l}">{n}</option>' for l,n in [('spa','Español'),('eng','English'),('por','Português')])
top=''.join(f'<li><a href="/doc/{r[0]}/">{e(r[1])}</a> <span class="sm">{e(KIND[r[2]])}{", "+e(r[3]) if r[3] else ""}{", "+str(r[4]) if r[4] else ""}</span></li>' for r in [r for r in L if r[2]=='court_judgment'][:40])
body=f'''<p class="eyebrow">Library</p>
<h1>Read the decisions.</h1>
<p class="lede">{len(L):,} documents of the Inter-American Commission and Court, {min(yrs)} to {max(yrs)}, each as a readable page with a contents list, links to every paragraph and a search box. African Commission decisions are in <a href="https://africanstandards.org">African Standards</a>.</p>
<form class="filters" role="search" onsubmit="return false">
<div><label for="fq">Title contains</label><input id="fq" type="search" placeholder="e.g. Saramaka, desaparición, Brazil"></div>
<div><label for="fk">Type</label><select id="fk"><option value="">All types</option>{kinds_opts}</select></div>
<div><label for="fc">Country</label><select id="fc"><option value="">All countries</option>{ctry_opts}</select></div>
<div><label for="fl">Language</label><select id="fl"><option value="">All languages</option>{lang_opts}</select></div>
<div><label for="fd">Decade</label><select id="fd"><option value="">All years</option>{''.join(f'<option value="{d}">{d}s</option>' for d in range(2020,1970,-10))}</select></div>
</form>
<p class="sm" aria-live="polite" id="count"></p>
<ol id="res" class="res">{top}</ol>
<p><button type="button" id="more" hidden>Show more</button></p>
<noscript><p class="sm">The filters need JavaScript. Every document is also listed in the <a href="/sitemap.xml">sitemap</a>.</p></noscript>'''
css='''.filters{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin:1.5em 0 .5em;font:15px system-ui,sans-serif}
@media (max-width:900px){.filters{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:520px){.filters{grid-template-columns:minmax(0,1fr)}}
.filters label{display:block;font-weight:600;margin-bottom:.3em}.filters input,.filters select{width:100%;font:16px system-ui,sans-serif;padding:.5em .6em;min-height:44px;border:1px solid var(--muted);border-radius:6px;background:var(--card);color:var(--ink)}
.res{padding-left:1.4em}.res li{margin:.7em 0;line-height:1.4}.res .sm{display:block}
#more{font:600 15px system-ui,sans-serif;min-height:44px;padding:.5em 1.2em;border:1px solid var(--acc);border-radius:8px;background:var(--card);color:var(--acc);cursor:pointer}'''
js='''<script>
(function(){var D,K,shown=0,list=[],res=document.getElementById('res'),more=document.getElementById('more'),cnt=document.getElementById('count');
var f={q:document.getElementById('fq'),k:document.getElementById('fk'),c:document.getElementById('fc'),l:document.getElementById('fl'),d:document.getElementById('fd')};
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function norm(s){return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase()}
function run(){if(!D)return;var q=norm(f.q.value.trim()),k=f.k.value,c=f.c.value,l=f.l.value,d=f.d.value;
list=D.filter(function(r){return (!k||r[2]===k)&&(!c||(r[3]||'').split('; ').indexOf(c)>-1)&&(!l||r[5]===l)&&(!d||(r[4]&&Math.floor(r[4]/10)*10==d))&&(!q||norm(r[1]).indexOf(q)>-1)});
res.innerHTML='';shown=0;cnt.textContent=list.length.toLocaleString('en')+' documents';draw();}
function draw(){var h='';list.slice(shown,shown+100).forEach(function(r){h+='<li><a href="/doc/'+r[0]+'/">'+esc(r[1])+'</a> <span class="sm">'+esc(K[r[2]])+(r[3]?', '+esc(r[3]):'')+(r[4]?', '+r[4]:'')+(r[6]?', '+r[6]+' pages':'')+'</span></li>'});res.insertAdjacentHTML('beforeend',h);shown+=100;more.hidden=shown>=list.length;}
more.addEventListener('click',draw);var t;Object.keys(f).forEach(function(k){f[k].addEventListener(k==='q'?'input':'change',function(){clearTimeout(t);t=setTimeout(run,150)})});
fetch('/library/docs.json').then(function(r){return r.json()}).then(function(j){D=j.docs;K=j.kinds;run()});})();
</script>'''
desc=f'Read {len(L):,} decisions of the Inter-American Commission and Court as web pages, with contents lists, paragraph links and search. Filter by type, country, language and decade.'
write('/library/',page('/library/','Library of Inter-American decisions | Africamericas',desc,body,css=css,current='/library/',scripts=js))
print(len(L),kc.most_common(4))
