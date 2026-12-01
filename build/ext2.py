import json,os,subprocess,collections,concurrent.futures
L=json.load(open('files.json'))
def one(l):
    p=f"pdf/{l['fn']}"; t=f"txt/{l['fn'][:-4]}.txt"
    if not os.path.exists(t):
        try: subprocess.run(['pdftotext','-layout','-enc','UTF-8',p,t],capture_output=True,timeout=300)
        except Exception: pass
    n=len(open(t,errors='ignore').read().strip()) if os.path.exists(t) else 0
    pages=0
    try:
        o=subprocess.run(['pdfinfo',p],capture_output=True,text=True,timeout=60).stdout
        pages=int([x for x in o.splitlines() if x.startswith('Pages:')][0].split()[1])
    except Exception: pass
    return l['fn'],{'chars':n,'pages':pages,'state':'text' if n>=200*max(1,min(pages,3)) else ('little' if n else 'none')}
st={}
with concurrent.futures.ThreadPoolExecutor(8) as ex:
    for fn,s in ex.map(one,L): st[fn]=s
json.dump(st,open('ext_status.json','w'))
print(collections.Counter(s['state'] for s in st.values()), sum(s['pages'] for s in st.values()),'pages')
