"""Compliance with Inter-American Court judgments, read measure by measure.

Reads the operative part of every order on monitoring compliance in SUMMA (Spanish text),
splits it into the individual measures the Court lists, takes the Court's own status for each
(fully complied / partly complied / still pending), and sorts each measure into a kind.
Orders are tied to cases through SUMMA's own case records, so a case is counted once
whatever the spelling of its name.

Writes analysis/compliance_v2.json and analysis/compliance_v2_measures.csv (one row per measure
per order, with the Court's words, so every status can be checked against its source)."""
import json, csv, re, collections, os, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(os.path.dirname(HERE), 'summa')

files = collections.defaultdict(list)
for f in csv.DictReader(open(f'{S}/files.csv')): files[f['record']].append(f)
ORDERS = [o for o in json.load(open(f'{S}/records/court_order.json'))
          if o['metadata'].get('tipo') and o['metadata']['tipo'][0]['label'].startswith('Monitoring')]
CASES = {c['sharedId']: c for c in json.load(open(f'{S}/records/case.json'))}
o2c = collections.defaultdict(set)
for c in CASES.values():
    for d in c['metadata'].get('documentos_de_la_corteidh', []): o2c[d['value']].add(c['sharedId'])
def country(c): return (c['metadata'].get('país') or [{}])[0].get('label', '')
def odate(o):
    v = (o['metadata'].get('fecha') or [{}])[0].get('value')
    import datetime
    return datetime.datetime.fromtimestamp(v, datetime.timezone.utc).strftime('%Y-%m-%d') if v else ''

# ---- kinds: the keyword that appears first in the measure decides
KINDS = [
 ('Pay compensation and costs', r'\bpag(ar|o|ue|ados?)\b|indemniz|compensaci[óo]n|costas|reintegr(ar|o) (de |al |las |los )?(costas|gastos|cantidad|fondo|suma)|da[ñn]os? (material|inmaterial|moral)|cantidad(es)? fijad|fondo de asistencia|intereses moratorios|entregar? (la|las) (suma|cantidad)'),
 ('Training of officials', r'capacit|\bcursos?\b|programas? (permanentes? )?(o cursos |y cursos )?(de |en )?(educaci|formaci|capacit)|formaci[óo]n (y|de|en|sobre|a|dirigid)|educaci[óo]n en derechos humanos|sensibiliz|campa[ñn]a'),
 ('Publish the judgment', r'resumen oficial|publi(car|que|caci[óo]n|caciones)|difundir|difusi[óo]n|radiodifus|radial|radio |traducir|traducci[óo]n'),
 ('Public apology or act', r'acto p[úu]blico|reconocimiento (p[úu]blico )?de (su |la )?responsabilidad|disculpa|desagravio|ceremonia'),
 ('Medical and psychological care', r'tratamientos?\b|atenci[óo]n (m[ée]dica|psicol|psiqui|en salud|sanitaria|de salud)|asistencia (m[ée]dica|psicol)|rehabilitaci|medicamentos|servicios? de salud'),
 ('Search for the missing', r'b[úu]squeda|paradero|restos|localiz(ar|aci[óo]n) (y |e )?(hacer entrega|identific|inmediata|de (la|las|los|el|del) (v[íi]ctima|desaparecid|se[ñn]or|restos|paradero))|inhumaci|exhum|banco gen[ée]tico|informaci[óo]n gen[ée]tica'),
 ('Investigate, prosecute, punish', r'investiga(r|ci[óo]n|ciones|ndo)\b|juzgar|sancionar|procedimientos? penal|diligencias necesarias para proveer justicia|sanci[óo]n a los|enjuici|procesos? penal|persecuci[óo]n penal|impunidad|determinar (las )?(correspondientes )?responsabilidades|identificar(,| y) (juzgar|procesar)'),
 ('Memorial, scholarship, other symbolic', r'honrar|monumento|placa|memorial|\bbecas?\b|nombre de|\bcalle\b|\bplaza\b|museo|semblanza|documental|conmemor|d[ií]a nacional|busto|parque'),
 ('Restore rights (land, job, record)', r'nuevo enjuiciamiento|eliminaci[óo]n d|embargos|c[ée]dula de retiro|levantamiento de las medidas cautelares|situaci[óo]n jur[íi]dica|reincorpor|reinstal|restitu|titula|demarca|delimit|territorio|tierras|anular|dejar sin efecto|antecedentes|nulidad|eliminar|suprimir|vivienda|restablec|devol(ver|uci[óo]n)|entregar? (el|los|las) (inmueble|bienes|tierras)|nuevo (juicio|proceso)|revisar (la|las) (sentencia|condena)|liberta|pensi[óo]n|registro civil|partida de'),
 ('Change laws or practices', r'adecu|reform|legisla|\bley\b|\bleyes\b|normativ|tipific|derogar|protocolo|derecho interno|ordenamiento|pol[ií]tica p[úu]blica|sistema de (informaci|registro)|base de datos|medidas legislativas|archivos|condiciones (de detenci|carcelarias)|centros? penitenciari|garant[ií]as de no repetici|registro (de|[úu]nico)|mecanismo'),
]
KR = [(k, re.compile(r, re.I)) for k, r in KINDS]
def kind_of(item):
    best = None
    for i, (k, r) in enumerate(KR):
        m = r.search(item)
        if m and (best is None or m.start() < best[0]): best = (m.start(), i, k)
    return best[2] if best else 'Other'

COMPLIED = re.compile(r'cumplimiento total|cumplido totalmente|totalmente cumplid|ha cumplido (con|totalmente|[íi]ntegramente)|ha dado (pleno |cabal )?cumplimiento (a|al|con)\b|dio cumplimiento (a|al|con)\b|cumpli[óo] (totalmente |[íi]ntegramente )?con|han sido cumplid|se encuentran? cumplid|cumplimiento (cabal|[íi]ntegro|pleno)|ha[n]? sido (totalmente |cabalmente )?(cumplid|acatad)', re.I)
PARTIAL = re.compile(r'cumplimiento parcial|parcialmente|ha venido (dando )?cumpl|debe continuar implementando|avance', re.I)
PENDING = re.compile(r'manten(er|dr[áa]) abierto|pendientes? de (cumplimiento|acatamiento)|continuar[áa]? supervisando|seguir[áa]? supervisando|no ha (dado )?cumpl|ha incumplido|contin[úu]an? pendiente|sigue[n]? pendiente|quedan? pendiente|no ha sido cumplid|supervisar[áa] en una (posterior|pr[óo]xima)', re.I)
NEG = re.compile(r'no (se )?ha (dado |podido )?(cumpl|constat)|a[úu]n no|no dio cumpl|no cuenta con informaci|incumpl|sin cumplir', re.I)
CLOSE = re.compile(r'dar por (concluido|terminado|finalizado) (el|este|el presente) (caso|proceso)|archivar el expediente|da por concluido el (presente )?caso', re.I)
ENDED = re.compile(r'(conclu(ir|ida|ido|ye)|finaliz(ar|ada)|dar por terminad[ao]|cerrar)[^.;]{0,80}supervisi[óo]n|no continuar[áa]? supervisando|dejar de supervisar', re.I)

PROC = re.compile(r'(Que |De conformidad[^,]*, )?(Solicitar|Disponer|Requerir|Reiterar|Instar|Convocar|Incorporar|Notificar|Que la Secretar|Exhortar|Recordar|Establecer|Hacer constar|Tomar nota|Valorar|Comisionar|Autorizar|Delegar|Otorgar|Expresar|Ordenar|En invocaci|Incluir|Aplicar el art)', re.I)
def operative(t):
    t = t.replace('\x0c', '\n')
    ms = list(re.finditer(r'\n[ \t]*(?:[Yy]\s+)?(DECLARA|RESUELVE|DECIDE|Declara|Resuelve|Decide)\b[^\n]{0,14}\n', t))
    if not ms: return None
    op = t[ms[0].start():]
    # cut signatures
    m = re.search(r'\n\s*(Comun[íi]quese y ejec[úu]tese|Resoluci[óo]n de la Corte Interamericana de Derechos Humanos\.|Corte IDH\. )', op)
    return op[:m.start()] if m else op

def clean(s): return re.sub(r'\s+', ' ', re.sub(r'\n\s*-?\s*\d{1,3}\s*-?\s*\n', '\n', s)).strip()

def points(op):
    parts = re.split(r'\n[ \t]*(\d{1,2})\.[ \t]+(?=[A-ZÁÉÍÓÚ¿“"(])', '\n' + op)
    out = []
    for i in range(1, len(parts) - 1, 2): out.append((int(parts[i]), parts[i + 1]))
    return out

def items(body):
    """split a point into its lead phrase and its lettered measures"""
    sp = re.split(r'(?:\n|;|:|,)\s*(?:y\s+)?\(?([a-z]|[ivx]{1,4})\)[ \t]+', '\n' + body)
    lead = sp[0]
    its = [clean(sp[i + 1]) for i in range(1, len(sp) - 1, 2)]
    its = [x for x in its if len(x) > 12]
    return clean(lead), its

def status_of(lead):
    if CLOSE.search(lead): return 'case closed'
    c, p, pa = COMPLIED.search(lead), PENDING.search(lead), PARTIAL.search(lead)
    if c and not NEG.search(lead[:c.end()]) and not pa and not (p and p.start() < c.start()): return 'complied'
    if pa and not (p and p.start() < pa.start()): return 'partly complied'
    if p or NEG.search(lead): return 'pending'
    if ENDED.search(lead): return 'supervision ended'
    return None

# measures read by hand and put in the right kind
OVERRIDES = [('Suárez Rosero', 'a los pagos ordenados', 'Pay compensation and costs'),
             ('I.V.', 'tratamiento médi', 'Medical and psychological care'),
             ('Guachalá', 'video informativo', 'Training of officials'),
             ('Hernández', 'mejoramiento de las condiciones del Sistema Penitenciario', 'Change laws or practices'),
             ('Andrade Salmón', 'proceso penal', 'Restore rights (land, job, record)')]
rows = []; skipped = []
for o in ORDERS:
    cs = sorted(o2c.get(o['sharedId'], []))
    fs = sorted(files.get(o['sharedId'], []), key=lambda f: f['language'] != 'spa')
    if not cs or not fs or fs[0]['language'] != 'spa': skipped.append((o['title'], 'no case link' if not cs else 'no Spanish text')); continue
    p = f"{S}/texts/court_order/{fs[0]['filename'][:-4]}.txt"
    t = open(p, errors='ignore').read() if os.path.exists(p) else ''
    op = operative(t)
    if not op: skipped.append((o['title'], 'no operative part found')); continue
    for n, body in points(op):
        lead, its = items(body)
        if PROC.match(lead): continue
        st = status_of(lead[:700])
        if not st: continue
        if st in ('case closed',): its2 = ['']
        else: its2 = its or [lead]
        for j, it in enumerate(its2):
            k = kind_of(it) if it else ''
            if it and not its:
                m = re.search(r'(obligaci[óo]n de|deber de|medidas? (de reparaci[óo]n )?(relativas?|correspondientes?|consistentes?|ordenadas? en el punto)( a| en)?|cumplimiento (total |parcial )?(a|al|de|con) (su |la |las |el |los )?)(.*)', it, re.I | re.S)
                tail = m.group(m.lastindex) if m else ''
                generic = re.match(r'\s*(todas |las |sus |)(medidas|reparaciones|puntos|extremos|obligaciones|sentencia|informar)', tail, re.I) or not tail
                k = '' if generic else kind_of(tail)
            elif it and k == 'Other' and j > 0 and re.match(r'(a|al|por|respecto|en relaci[óo]n|la cantidad|las cantidades|los|las) ', it, re.I):
                k = prevk
            for a, b, kk in OVERRIDES:
                if any(a in CASES[c]['title'] for c in cs) and b in it: k = kk
            prevk = k
            rows.append(dict(order=o['sharedId'], date=odate(o), order_title=o['title'], file=fs[0]['filename'], cases=cs,
                             joint=len(cs) > 1, point=n, status=st, itemised=bool(its), kind=k,
                             measure=it[:600], lead=lead[:700]))

json.dump(dict(rows=rows, skipped=skipped), open(f'{HERE}/compliance_v2_raw.json', 'w'), ensure_ascii=False)
print('orders', len(ORDERS), 'skipped', len(skipped), collections.Counter(s[1] for s in skipped))
print('measure rows', len(rows), collections.Counter(r['status'] for r in rows))
print('orders with rows', len({r['order'] for r in rows}))

# ---------------- one status per case and kind
def norm(x):
    x = unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', x)
STOP = set('caso casos otros otras otro otra familia familiares miembros comunidad comunidades indigena indigenas masacre masacres pueblo pueblos hermanos personas trabajadores et al and y de la las los el del sus vs'.split())
def tokens(title): return [w for w in norm(title).split() if w not in STOP and len(w) > 3][:2]
TOK = {cid: tokens(c['title']) for cid, c in CASES.items()}
per = collections.defaultdict(list)
for r in rows:
    cs = r['cases']
    if len(cs) > 1:
        txt = norm(r['measure'] + ' ' + r['lead'])
        hit = [c for c in cs if TOK[c] and all(w in txt for w in TOK[c][:1])]
        if hit: cs = hit
    for c in cs: per[c].append(r)
KN = [k for k, _ in KINDS]
out = {}
for cid, L in per.items():
    L.sort(key=lambda r: (r['date'], r['point']))
    dates = sorted({r['date'] for r in L}); last = dates[-1]
    closed = any(r['status'] == 'case closed' and r['date'] == last for r in L)
    # latest order that lists pending measures one by one
    lists = sorted({r['date'] for r in L if r['status'] in ('pending', 'partly complied') and r['kind']})
    dl = lists[-1] if lists else ''
    allpend = any(r['status'] == 'pending' and not r['kind'] and r['date'] == last for r in L) and not dl
    st = {}
    for k in KN:
        comp = [r for r in L if r['kind'] == k and r['status'] == 'complied']
        pend_ever = [r for r in L if r['kind'] == k and r['status'] in ('pending', 'partly complied')]
        dlk = max([r['date'] for r in pend_ever], default='')
        pend_last = [r for r in pend_ever if r['date'] == dlk]
        comp_after = [r for r in comp if r['date'] > dlk]
        closing = ' '.join(r['lead'] for r in L if r['status'] == 'case closed')
        if closed and not comp and pend_ever and re.search(r'cierre de la supervisi|conclu[^.]{0,30}supervisi[óo]n del? (punto|la medida)|dejar de supervisar', closing, re.I): st[k] = 'supervision closed without a finding of compliance'
        elif closed and (comp or pend_ever): st[k] = 'complied'
        elif not pend_ever and comp: st[k] = 'complied'
        elif pend_ever and len(comp_after) >= len(pend_last): st[k] = 'complied'
        elif pend_ever and comp: st[k] = 'part complied, part pending'
        elif pend_ever: st[k] = 'pending'
    out[cid] = dict(case=CASES[cid]['title'], country=country(CASES[cid]), last_order=last, closed=closed, kinds=st,
                    orders=len(dates), all_pending_not_itemised=allpend)
json.dump(dict(cases=out, rows=rows, skipped=skipped), open(f'{HERE}/compliance_v2.json', 'w'), ensure_ascii=False)
with open(f'{HERE}/compliance_v2_measures.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['case', 'country', 'order_date', 'point', 'status_in_order', 'kind', 'measure_as_listed_by_the_court', 'summa_file'])
    for cid, L in sorted(per.items(), key=lambda x: CASES[x[0]]['title']):
        for r in L: w.writerow([CASES[cid]['title'], country(CASES[cid]), r['date'], r['point'], r['status'], r['kind'], r['measure'], r['file']])
print('cases', len(out), 'closed', sum(c['closed'] for c in out.values()), 'all pending not itemised', sum(c['all_pending_not_itemised'] for c in out.values()))
T = collections.Counter((k, v) for c in out.values() for k, v in c['kinds'].items())
print(f"{'kind':40s} {'compl':>5s} {'mixed':>5s} {'pend':>5s} {'uncl':>5s}  full%  full+mixed%")
for k in KN:
    a, m, p, u = T[(k, 'complied')], T[(k, 'part complied, part pending')], T[(k, 'pending')], T[(k, 'supervision closed without a finding of compliance')]
    n = a + m + p
    print(f"{k:40s} {a:5d} {m:5d} {p:5d} {u:5d}  {100*a/n:4.0f}%  {100*(a+m)/n:4.0f}%")
