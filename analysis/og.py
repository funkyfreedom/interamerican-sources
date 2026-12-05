import json,subprocess,os,sys,tempfile
from PIL import Image
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'build'))
from paths import ANALYSIS,SITE
N=json.load(open(f'{ANALYSIS}/stories_numbers.json')); R={r['label']:r for r in N['rights']}
logo=open(f'{SITE}/favicon.svg').read()
TMP=tempfile.mkdtemp()
def bars(rows):
    h=''
    for lab,a,b in rows:
        h+=f'<div class="r"><div class="l">{lab}</div><div class="b"><i style="width:{a*3.4}px;background:#C0522B"></i><span>{a:.0f}%</span></div><div class="b"><i style="width:{b*3.4}px;background:#2B4C9B"></i><span>{b:.0f}%</span></div></div>'
    return h
def page(title,sub,right,fn):
    html=f'''<!doctype html><html><head><style>body{{margin:0;width:1200px;height:630px;background:#fff;font-family:system-ui,sans-serif;color:#1b1b1f;position:relative;overflow:hidden}}
.top{{position:absolute;left:70px;top:56px;display:flex;align-items:center;gap:14px;font:700 28px system-ui}}
.top svg{{width:52px;height:52px}}
h1{{position:absolute;left:70px;top:140px;width:560px;font:750 54px/1.08 system-ui;letter-spacing:-.02em;margin:0}}
.s{{position:absolute;left:70px;top:420px;width:540px;font:24px/1.4 system-ui;color:#5c5a55}}
.d{{position:absolute;left:70px;bottom:46px;font:650 23px system-ui;color:#2B4C9B}}
.R{{position:absolute;right:60px;top:110px;width:470px}}
.r{{margin:0 0 16px}} .l{{font:600 19px system-ui;margin-bottom:5px}} .b{{display:flex;align-items:center;gap:8px;margin:3px 0;font:700 16px system-ui}} .b i{{display:block;height:13px;border-radius:3px}}
.k{{font:750 120px/1 system-ui;letter-spacing:-.04em}} .kl{{font:22px/1.35 system-ui;color:#5c5a55;margin-top:10px}}
.stripe{{position:absolute;left:0;top:0;width:1200px;height:10px;background:linear-gradient(90deg,#C0522B 50%,#2B4C9B 50%)}}</style></head><body>
<div class="stripe"></div><div class="top">{logo}Africamericas</div><h1>{title}</h1><div class="s">{sub}</div><div class="R">{right}</div><div class="d">africamericas.org</div></body></html>'''
    open(f'{TMP}/ogx.html','w').write(html)
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--window-size=1200,630',f'--screenshot={TMP}/ogx.png',f'file://{TMP}/ogx.html'],capture_output=True)
    Image.open(f'{TMP}/ogx.png').convert('RGB').save(f'{SITE}/'+fn,'JPEG',quality=84,optimize=True,progressive=True)
cmp=bars([(k,R[k]['afp'],R[k]['amp']) for k in ['Fair trial and judicial protection','Life','Equality and non-discrimination','Work, health, education']])
page('Two continents, two human rights stories.','The African and Inter-American systems compared from their own decisions.',cmp,'og.jpg')
page('Two continents, side by side.','Which rights each system finds violated: African Commission and Inter-American Court.',cmp,'og-compared.jpg')
page('Africa: the record of repression, and the rights of peoples.',f'What {N["na"]} decisions of the African Commission show, 1990 to 2026.',f'<div class="k" style="color:#A8441F">{R["Equality and non-discrimination"]["afp"]:.0f}%</div><div class="kl">of African decisions find discrimination, against {R["Equality and non-discrimination"]["amp"]:.0f}% at the Inter-American Court.</div>','og-africa.jpg')
page('The Americas: from the disappeared to everyday justice.',f'What {N["ni"]} Inter-American Court cases show, {N["ia_y0"]} to {N["ia_y1"]}.',f'<div class="k" style="color:#2B4C9B">{R["Life"]["amp"]:.0f}%</div><div class="kl">of Inter-American cases find a violation of the right to life, against {R["Life"]["afp"]:.0f}% in Africa.</div>','og-americas.jpg')
inv=N['measures']['Investigate, prosecute, punish']; pay=N['measures']['Pay compensation and costs']
page('States pay. They rarely prosecute.','Compliance with Inter-American Court orders, read case by case.',bars([('Pay compensation',100*pay[0]/sum(pay),0),('Investigate and punish',100*inv[0]/sum(inv),0)]).replace('<div class="b"><i style="width:0.0px;background:#2B4C9B"></i><span>0%</span></div>','').replace('#C0522B','#2B4C9B')+'<div class="kl">Share of cases where the order was declared complied.</div>','og-accountability.jpg')
print('ok')
