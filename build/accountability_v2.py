"""Rewrites the Accountability page from analysis/compliance_v2.json (the measure-by-measure reading).

Run after stories.py, pages.py and og.py: it replaces the compliance figures they write
(Accountability page, its CSVs, the home page card, the Method section and the share image).
Usage: python3 accountability_v2.py <path to the site repository>"""
import json, csv, re, os, sys, collections, html, subprocess, tempfile, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SITE = os.path.join(sys.argv[1], 'public')
D = json.load(open(f'{ROOT}/analysis/compliance_v2.json')); C = D['cases']
e = html.escape
KINDS = ['Publish the judgment', 'Public apology or act', 'Pay compensation and costs', 'Restore rights (land, job, record)',
         'Memorial, scholarship, other symbolic', 'Training of officials', 'Change laws or practices',
         'Medical and psychological care', 'Search for the missing', 'Investigate, prosecute, punish']
# pinned facts, each read from the Court's own order
PINS = [('Radilla Pacheco', 'pending'), ('Masacre de El Mozote', 'pending'), ('Barrios Altos', 'pending'), ('Myrna Mack Chang', 'pending'),
        ('Castillo Paez', 'complied'), ('Escué Zapata', 'complied'), ('Ticona Estrada y otros', 'part complied, part pending')]
for name, want in PINS:
    got = [c['kinds'].get('Investigate, prosecute, punish') for c in C.values() if c['case'].strip() == name]
    assert got == [want], (name, got, want)
T = collections.Counter((k, v) for c in C.values() for k, v in c['kinds'].items())
def row(k): return T[(k, 'complied')], T[(k, 'part complied, part pending')], T[(k, 'pending')]
def pct(a, n): return 100 * a / n if n else 0
ncases = len(C); closed = sorted((c for c in C.values() if c['closed']), key=lambda c: unicodedata.normalize('NFKD', c['case']).lower())
norders = len({r['order'] for r in D['rows']})

# ---- chart
ch = '<div class="legend"><span><i style="background:var(--amc)"></i>Fully complied</span><span><i style="background:#9fb3df"></i>Part complied, part pending</span><span><i style="background:#d9d4ca"></i>Pending</span></div>'
for k in sorted(KINDS, key=lambda k: -pct(row(k)[0], sum(row(k)))):
    a, m, p = row(k); n = a + m + p
    ch += (f'<div class="pb"><div class="pb-l">{e(k)}<br><span class="sm">{a} complied, {m} in part, {p} pending</span></div>'
           f'<div class="pb-r" style="grid-row:span 2"><span style="display:flex;width:80%;height:16px;border-radius:3px;overflow:hidden;flex:none">'
           f'<span style="width:{pct(a,n):.1f}%;background:var(--amc)"></span><span style="width:{pct(m,n):.1f}%;background:#9fb3df"></span>'
           f'<span style="width:{pct(p,n):.1f}%;background:#d9d4ca"></span></span><b>{pct(a,n):.0f}%</b></div></div>')
pa, pm, pp = row('Pay compensation and costs'); ia, im, ip = row('Investigate, prosecute, punish')
inv_full = [c['case'] + ' (' + c['country'] + ')' for c in C.values() if c['kinds'].get('Investigate, prosecute, punish') == 'complied']
inv_part = [c['case'] + ' (' + c['country'] + ')' for c in C.values() if c['kinds'].get('Investigate, prosecute, punish') == 'part complied, part pending']
closing = collections.defaultdict(str)
for r in D['rows']:
    if r['status'] == 'case closed':
        for cid in r['cases']: closing[cid] += ' ' + r['lead']
ended = sorted(c['case'].strip() + ' (' + c['country'] + ')' for cid, c in C.items() if c['closed'] and re.search(r'cierre de la supervisi', closing[cid], re.I) and re.search(re.escape(c['case'].split()[0]), closing[cid], re.I))
cc = collections.Counter(c['country'] for c in closed).most_common(3)

p = f'{SITE}/accountability/index.html'; s = open(p).read()
i0 = s.index('<p class="lede">'); i1 = s.index('<h2>And in Africa?</h2>'); i2 = s.index('<p class="sm">Every case and order behind these numbers')
i3 = s.index('</p>', i2) + 4
africa = s[i1:i2]
new = f'''<p class="lede">A judgment is only a step. The Inter-American Court supervises every judgment until the state has done everything it ordered, and publishes an order each time it checks. We read {norders} of those orders, for {ncases} cases, measure by measure. They show a clear line: states do what costs money or words. They rarely do what would put their own officials in the dock.</p>

<div class="grid">
<div class="card am"><p class="sm">Compensation fully paid, where ordered</p><p class="kpi am">{pct(pa, pa+pm+pp):.0f}%</p><p>{pa} of {pa+pm+pp} cases. In {pm} more, some payments are made and others are pending.</p></div>
<div class="card am"><p class="sm">Orders to investigate and punish fulfilled</p><p class="kpi am">{pct(ia, ia+im+ip):.0f}%</p><p>{ia} cases complied, {im} in part, {ip} still pending.</p></div>
<div class="card am"><p class="sm">Cases closed</p><p class="kpi am">{len(closed)}</p><p>None of them a disappearance or a massacre.</p></div>
</div>

<h2>What states comply with</h2>
<p>For each kind of order, the share of cases where the Court has declared every measure of that kind fully complied. A case counts as "in part" when the Court has declared some measures of that kind complied and others are still pending, for example when the costs are paid and the compensation is not.</p>
<figure>{ch}</figure>
<p>The Court has declared the duty to investigate and punish fully complied in {ia} cases: {e("; ".join(inv_full))}. It did so in part in {e("; ".join(inv_part))}.</p>
<p class="sm">Source: the operative paragraphs of the Court’s orders on monitoring compliance in SUMMA, to 2024. Each measure the Court lists is read with the status the Court gives it. <a href="/method/#compliance">How the orders are read, and how far to trust the figures</a>.</p>

<h2>The cases that close</h2>
<p>The Court has closed {len(closed)} cases. In {len(closed)-len(ended)} it found that the state had complied with everything. In {len(ended)}, {e(" and ".join(ended))}, it closed the file after ending its supervision of one order without finding it complied. Only 6 of the 46 closed cases we could match to a judgment involve a violation of the right to life, against 44% of all cases. None concerns a disappearance or a massacre. The closed cases are mostly about fair trial, expression, dismissals and detention, and come mostly from {cc[0][0]} ({cc[0][1]}), {cc[1][0]} ({cc[1][1]}) and {cc[2][0]} ({cc[2][1]}).</p>
<details><summary>All {len(closed)} closed cases</summary><p>{e("; ".join(c["case"].strip() + " (" + c["country"] + ")" for c in closed))}.</p></details>

<h2>When a state stops complying</h2>
<p>When a state ignores a judgment, the Court can report it to the OAS General Assembly under Article 65 of the Convention. In the orders we read, it did so most often for Venezuela, then for Nicaragua and Haiti.</p>

'''
tail = '<p class="sm">Every case behind these numbers: <a href="compliance-by-case.csv">compliance, case by case (CSV)</a>. Every measure in every order, in the Court’s words: <a href="compliance-measures.csv">compliance, measure by measure (CSV)</a>. See also: <a href="/findings/waiting-for-the-court/">how long victims wait for the Inter-American Court</a>.</p>'
s = s[:i0] + new + africa + tail + s[i3:]
open(p, 'w').write(s)

# ---- CSVs
with open(f'{SITE}/accountability/compliance-by-case.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['case', 'country', 'kind_of_order', 'status', 'latest_order_read', 'case_closed'])
    for c in sorted(C.values(), key=lambda c: c['case']):
        ks = c['kinds'] or {'': 'all measures pending, not listed one by one' if c['all_pending_not_itemised'] else ''}
        for k, v in ks.items(): w.writerow([c['case'].strip(), c['country'], k, v, c['last_order'], 'yes' if c['closed'] else 'no'])
import shutil; shutil.copy(f'{ROOT}/analysis/compliance_v2_measures.csv', f'{SITE}/accountability/compliance-measures.csv')

# ---- home card
p = f'{SITE}/index.html'; s = open(p).read()
s2 = re.sub(r'(<a class="card am" href="/accountability/"><p class="sm">Accountability</p><p class="kpi am">)[^<]*(</p><h3>States pay\. They rarely prosecute\.</h3><p>)[^<]*(</p></a>)',
            lambda m: f'{m.group(1)}{pct(ia, ia+im+ip):.0f}%{m.group(2)}Orders to investigate and punish fully complied with, against {pct(pa, pa+pm+pp):.0f}% for compensation. None of the {len(closed)} closed cases is a disappearance or a massacre.{m.group(3)}', s)
assert s2 != s; open(p, 'w').write(s2)

# ---- method
p = f'{SITE}/method/index.html'; s = open(p).read()
a = s.index('Compliance</h2>'); a = s.rindex('<h2', 0, a); b = s.index('<h2', a + 4)
meth = f'''<h2 id="compliance">Compliance</h2>
<p>We read the operative part of every Inter-American Court order on monitoring compliance in SUMMA that has a Spanish text: {norders} orders for {ncases} cases, to 2024. Orders are tied to cases through SUMMA’s own case records, so a case is counted once whatever the spelling of its name.</p>
<ul>
<li><strong>Measure by measure.</strong> Each operative point is split into the measures the Court lists (a, b, c...). Each measure takes the status the Court gives it in that point: full compliance, partial compliance, or still pending.</li>
<li><strong>Kinds of order.</strong> A measure is sorted into a kind by the first telling word in it ("pagar", "publicar", "investigar", "capacitación"...). So a training course <em>about</em> investigations counts as training.</li>
<li><strong>One status per case and kind.</strong> Complied: the Court has declared every measure of that kind fully complied. In part: some declared complied, others still pending. Pending: none declared complied. Partial compliance with a single measure counts as pending.</li>
<li><strong>Closed cases.</strong> A case is closed when its latest order concludes the case and archives the file.</li>
</ul>
<p><strong>How far to trust the figures.</strong> Every measure on investigation that was not plainly pending was read by hand. So were the 153 measures declared complied in seven other kinds; about one in ten had been sorted into the wrong kind, and those were corrected or the rule was tightened. A sample of 40 complied measures on compensation, publication and apology had 38 right. The measures still pending (about 2,700) were not read one by one. The investigation figure is solid; the others should be right to within a few points. 53 cases have no order after 2014, and nine cases have only orders that keep everything pending without listing the measures. The file <a href="/accountability/compliance-measures.csv">compliance, measure by measure</a> gives every measure in the Court’s words so any line can be checked.</p>
'''
s = s[:a] + meth + s[b:]
chg = '<li><strong>6 December 2026.</strong> Compliance was read again, measure by measure. The first reading sorted whole paragraphs by keyword and counted some cases twice under different spellings; it marked the investigation in Radilla Pacheco and El Mozote as complied when the Court still holds both open. The share of cases where the duty to investigate and punish is fully complied with goes from 6% to ' + f'{pct(ia, ia+im+ip):.0f}%, compensation from 54% to {pct(pa, pa+pm+pp):.0f}%, and closed cases from 51 to {len(closed)}.</li>'
i = s.index('Changes</h2>'); i = s.index('<li>', i)
s = s[:i] + chg + s[i:]
open(p, 'w').write(s)

# ---- share image
logo = open(f'{SITE}/favicon.svg').read(); TMP = tempfile.mkdtemp()
def bar(lab, v): return f'<div class="r"><div class="l">{lab}</div><div class="b"><i style="width:{max(v,1)*3.4}px;background:#2B4C9B"></i><span>{v:.0f}%</span></div></div>'
right = bar('Pay compensation', pct(pa, pa+pm+pp)) + bar('Investigate and punish', pct(ia, ia+im+ip)) + '<div class="kl">Share of cases where the order was declared fully complied.</div>'
page = f'''<!doctype html><html><head><style>body{{margin:0;width:1200px;height:630px;background:#fff;font-family:system-ui,sans-serif;color:#1b1b1f;position:relative;overflow:hidden}}
.top{{position:absolute;left:70px;top:56px;display:flex;align-items:center;gap:14px;font:700 28px system-ui}} .top svg{{width:52px;height:52px}}
h1{{position:absolute;left:70px;top:140px;width:560px;font:750 54px/1.08 system-ui;letter-spacing:-.02em;margin:0}}
.s{{position:absolute;left:70px;top:420px;width:540px;font:24px/1.4 system-ui;color:#5c5a55}} .d{{position:absolute;left:70px;bottom:46px;font:650 23px system-ui;color:#2B4C9B}}
.R{{position:absolute;right:60px;top:110px;width:470px}} .r{{margin:0 0 16px}} .l{{font:600 19px system-ui;margin-bottom:5px}} .b{{display:flex;align-items:center;gap:8px;margin:3px 0;font:700 16px system-ui}} .b i{{display:block;height:13px;border-radius:3px}}
.kl{{font:22px/1.35 system-ui;color:#5c5a55;margin-top:10px}} .stripe{{position:absolute;left:0;top:0;width:1200px;height:10px;background:linear-gradient(90deg,#C0522B 50%,#2B4C9B 50%)}}</style></head><body>
<div class="stripe"></div><div class="top">{logo}Africamericas</div><h1>States pay. They rarely prosecute.</h1><div class="s">Compliance with Inter-American Court orders, read measure by measure.</div><div class="R">{right}</div><div class="d">africamericas.org</div></body></html>'''
open(f'{TMP}/o.html', 'w').write(page)
subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--window-size=1200,630', f'--screenshot={TMP}/o.png', f'file://{TMP}/o.html'], capture_output=True)
from PIL import Image
Image.open(f'{TMP}/o.png').convert('RGB').save(f'{SITE}/og-accountability.jpg', 'JPEG', quality=84, optimize=True, progressive=True)
print('accountability page rewritten:', ncases, 'cases,', norders, 'orders; comp', row('Pay compensation and costs'), 'investigate', row('Investigate, prosecute, punish'), 'closed', len(closed), 'ended', ended)
