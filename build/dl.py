import json,os,time,urllib.request,concurrent.futures,collections
L=json.load(open('files.json'))
def get(l):
    p=f"pdf/{l['fn']}"
    if os.path.exists(p) and os.path.getsize(p)==l['size']: return 'have'
    err=''
    for a in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request("https://summa.cejil.org/api/files/"+l['fn'],headers={'User-Agent':'interamerican-sources research'}),timeout=120)
            b=r.read(); open(p,'wb').write(b); time.sleep(0.3); return 'ok' if len(b)==l['size'] else 'size'
        except Exception as e: err=str(e); time.sleep(3*(a+1))
    return 'fail:'+err[:60]
res={}
with concurrent.futures.ThreadPoolExecutor(4) as ex:
    for l,s in zip(L,ex.map(get,L)): res[l['fn']]=s
json.dump(res,open('dl_status.json','w'))
print(collections.Counter(v.split(':')[0] for v in res.values()))
