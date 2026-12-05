"""Finding 2: time from complaint to each Commission's decision on the merits."""
import json, csv, datetime as dt, statistics, sys, re
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import qclean, page, write, e, SITE
from paths import WORK

D = dt.date.fromisoformat
PATH = '/findings/two-commissions-two-clocks/'
ALL_A = json.load(open(f'{WORK}/achpr_times.json'))
A = [o for o in ALL_A if o['kept']]
OUT_A = [o for o in ALL_A if o['violation_quote'] and not o['kept'] and o['reason'] != 'another version of the same decision is used']
I = [o for o in json.load(open(f'{WORK}/merits_check.json'))
     if o['ver_merits'] and o['ver_pet'] and o['ver_merits'] > o['ver_pet']]
DC = {r['sid']: r for r in json.load(open(f'{WORK}/date_check.json'))}
for o in A:
    o['y'] = (D(o['decided']) - D(o['received'])).days / 365.25
for o in I:
    o['y'] = (D(o['ver_merits']) - D(o['ver_pet'])).days / 365.25
P = [(2000, 2009), (2010, 2017), (2018, 2026)]


def per(rows, key):
    out = []
    for a, b in P:
        v = [o['y'] for o in rows if a <= D(o[key]).year <= b]
        out.append((a, b, len(v), statistics.median(v) if v else None))
    return out


pa, pi = per(A, 'decided'), per(I, 'ver_merits')
ma, mi = statistics.median([o['y'] for o in A]), statistics.median([o['y'] for o in I])
last_a = max(D(o['decided']).year for o in A)
last_i = max(D(o['ver_merits']).year for o in I)


def fd(s):
    d = D(s)
    return f"{d.day} {d.strftime('%B')} {d.year}"


# ---- grouped bar chart -------------------------------------------------
W, H, L, B, T = 720, 330, 50, 46, 20
ymax = 18
Y = lambda v: T + (1 - v / ymax) * (H - T - B)
gw = (W - L - 20) / 3
g = []
for v in range(0, 19, 3):
    g.append(f'<line x1="{L}" x2="{W-10}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="gl"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end" class="ax">{v}</text>')
for i, ((a, b, na, va), (_, _, ni, vi)) in enumerate(zip(pa, pi)):
    x = L + i * gw + gw * 0.18
    bw = gw * 0.3
    lab = f'{a}–{min(b, max(last_a, last_i))}'
    g.append(f'<text x="{L + i*gw + gw/2:.1f}" y="{H-B+20}" text-anchor="middle" class="ax">{lab}</text>')
    for j, (n, v, cls, who) in enumerate([(na, va, 'ba', 'African'), (ni, vi, 'bi', 'Inter-American')]):
        bx = x + j * (bw + 6)
        if v is None:
            g.append(f'<text x="{bx+bw/2:.1f}" y="{Y(0)-6:.1f}" text-anchor="middle" class="ax">none</text>')
            continue
        g.append(f'<rect x="{bx:.1f}" y="{Y(v):.1f}" width="{bw:.1f}" height="{Y(0)-Y(v):.1f}" rx="4" class="{cls}"><title>{who} Commission, {lab}: {v:.1f} years ({n} decisions)</title></rect>'
                 f'<text x="{bx+bw/2:.1f}" y="{Y(v)-6:.1f}" text-anchor="middle" class="bl">{v:.1f}</text>'
                 f'<text x="{bx+bw/2:.1f}" y="{H-B+36}" text-anchor="middle" class="ax">n={n}</text>')
desc = ('; '.join(f'{a}–{b}: African {va:.1f} years' + (f', Inter-American {vi:.1f}' if vi else ', Inter-American none')
                  for (a, b, na, va), (_, _, ni, vi) in zip(pa, pi) if va))
svg = (f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="c2t c2d"><title id="c2t">Median years from complaint to merits decision, '
       f'by Commission and period of decision</title><desc id="c2d">{e(desc)}</desc>{"".join(g)}'
       f'<text x="{L}" y="{T-6}" class="ax">years</text></svg>')

tbl = ''.join(f'<tr><td>{a}–{min(b, max(last_a, last_i))}</td><td>{na}</td><td>{f"{va:.1f} years" if va else "none"}</td>'
              f'<td>{ni}</td><td>{f"{vi:.1f} years" if vi else "none"}</td></tr>'
              for (a, b, na, va), (_, _, ni, vi) in zip(pa, pi))

# ---- case lists ---------------------------------------------------------
arows = []
for o in sorted(A, key=lambda o: o['decided']):
    gh = f"https://achpr.au.int" if not o['page'] else o['page']
    arows.append(f'<tr><td><a href="{e(gh)}">{e(o["title"])}</a><br><span class="sm">{e(o["states"])}</span></td>'
                 f'<td>{fd(o["received"])}</td><td>{fd(o["decided"])}</td><td class="num">{o["y"]:.1f}</td>'
                 f'<td><details><summary>Show</summary><p><b>Received:</b> “{e(o["quote_received"][:600])}”</p>'
                 f'<p><b>Decided:</b> “{e((o["quote_decided"] or "")[:400])}”</p><p><b>Finding:</b> “{e(o["violation_quote"][:600])}”</p></details></td></tr>')
irows = []
for o in sorted(I, key=lambda o: o['ver_merits']):
    stem = o['merits_file'][:-4]
    qp = DC[o['sid']]['quote_petition'] or ''
    irows.append(f'<tr><td><a href="https://summa.cejil.org/en/entity/{o["sid"]}">{e(o["case"])}</a></td>'
                 f'<td>{fd(o["ver_pet"])}</td><td>{fd(o["ver_merits"])}</td><td class="num">{o["y"]:.1f}</td>'
                 f'<td><details><summary>Show</summary><p><b>Petition:</b> “{e(qclean(qp))}”</p>'
                 f'<p><b>Merits report:</b> “{e(qclean(o["quote_merits"]))}”</p>'
                 f'<p><a href="/doc/{stem}/">Read the judgment</a></p></details></td></tr>')

os.makedirs(SITE + PATH, exist_ok=True)
with open(f'{SITE}{PATH}african-decisions.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['decision', 'states', 'communication_numbers', 'received', 'decided', 'years', 'used', 'reason_left_out', 'sentence_received', 'sentence_decided', 'sentence_finding', 'source_page', 'text_file'])
    for o in sorted(A, key=lambda o: o['decided']) + OUT_A:
        w.writerow([o['title'], o['states'], ' '.join(f'{a}/{b:02d}' for a, b in o['numbers']), o['received'] or '', o['decided'] or '',
                    round(o['y'], 1) if o.get('y') else '', 'yes' if o['kept'] else 'no', o['reason'] or '',
                    o['quote_received'] or '', o['quote_decided'] or '', o['violation_quote'], o['page'], o['file']])
with open(f'{SITE}{PATH}inter-american-cases.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['case', 'petition', 'merits_report', 'years', 'sentence_petition', 'sentence_merits_report', 'judgment_page', 'summa_record'])
    for o in I:
        w.writerow([o['case'], o['ver_pet'], o['ver_merits'], round(o['y'], 1), DC[o['sid']]['quote_petition'], o['quote_merits'],
                    f"https://africamericas.org/doc/{o['merits_file'][:-4]}/", f"https://summa.cejil.org/en/entity/{o['sid']}"])

import collections
def _reason(r): return re.sub(r'\s*\(.*$', '', r)
OUT_REASONS = collections.Counter(_reason(o['reason'][0].upper() + o['reason'][1:]) for o in OUT_A).most_common()
T = 'Two Commissions, two clocks'
DS = (f'From complaint to a decision on the merits: a median {ma:.1f} years at the African Commission ({len(A)} decisions) '
      f'and {mi:.1f} years at the Inter-American Commission ({len(I)} cases). Both are getting slower.')
body = f'''<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/findings/">Findings</a></nav>
<p class="tag">Finding 2 · Both Commissions</p>
<h1>Two Commissions, two clocks.</h1>
<p class="lede">How long does it take a Commission to decide, on the merits, whether a state violated someone's rights? At the African Commission, a median of {ma:.1f} years from the day the complaint arrived. At the Inter-American Commission, for the cases it later sent to the Court, {mi:.1f} years. Both clocks are running slower than they used to.</p>
<div class="grid2">
<div class="card"><p class="sm">African Commission</p><p class="num">{ma:.1f} years</p><p>Median from receipt of the complaint to the merits decision. {len(A)} decisions.</p></div>
<div class="card"><p class="sm">Inter-American Commission</p><p class="num" style="color:var(--am)">{mi:.1f} years</p><p>Median from the petition to the merits report. {len(I)} cases later sent to the Court.</p></div>
</div>
<figure>{svg}<figcaption>Median years from complaint to merits decision, grouped by the period in which the decision was adopted. Orange: African Commission. Blue: Inter-American Commission. n is the number of decisions behind each bar.</figcaption></figure>
<div class="tw"><table><thead><tr><th scope="col">Decided</th><th scope="col">African decisions</th><th scope="col">African median</th><th scope="col">Inter-American cases</th><th scope="col">Inter-American median</th></tr></thead><tbody>{tbl}</tbody></table></div>

<h2>What this does and doesn't show</h2>
<ul>
<li>Both samples are selected, in different ways. The Inter-American merits reports are confidential unless the case goes to the Court or the Commission decides to publish them, so we can only time the ones that reached the Court. The African sample is every published merits decision where the decision itself states when the complaint arrived and when it was adopted.</li>
<li>So the comparison says how long these cases took. It does not say that one Commission is faster on every case.</li>
<li>The trend inside each system is the stronger result: decisions adopted since 2018 took longer than those adopted before, in both.</li>
</ul>

<h2 id="how">How we know</h2>
<ul>
<li><b>African Commission.</b> Each date is quoted from the decision: the sentence saying when the Secretariat received the complaint, and the closing line saying at which session the decision was adopted. A sentence about another filing (a brief, a reply, a letter), about a complaint lodged at home, or about the Commission deciding to be seized does not count as receipt. Each date has a second check. The year of receipt must agree with the communication number, which the Secretariat gives a complaint when it registers it (receipt in the same year or the year before). The session named in the closing line must be in the Commission’s own list of sessions, and any date the line states must fall within that session; where the line gives no date, we use the session’s last day. When a decision gives two different dates of receipt, it is left out. A decision counts as a merits decision only when it contains a sentence in which the Commission finds or declares a violation of a named article; that sentence is quoted too.</li>
<li><b>Inter-American Commission.</b> Both dates are quoted from the Court's judgment, which recounts when the petition was filed and when the Commission adopted its merits report. Each date must also match a second source within 3 days: SUMMA's petition date, and the date of the merits report recorded in SUMMA.</li>
<li>Decisions or cases we could not date this way are left out, not estimated.</li>
</ul>

<h2>All {len(A)} African decisions</h2>
<p><a href="african-decisions.csv">Download as a spreadsheet (CSV)</a>, with the decisions left out and why.</p>
<div class="tw"><table><thead><tr><th scope="col">Decision</th><th scope="col">Complaint received</th><th scope="col">Decided</th><th scope="col">Years</th><th scope="col">Evidence</th></tr></thead><tbody>{"".join(arows)}</tbody></table></div>

<h2>African decisions left out</h2>
<p>{len(OUT_A)} merits decisions could not be dated under these rules. They are listed in the spreadsheet with the reason, and here by reason:</p>
<ul>{"".join(f"<li>{e(r)}: {n}</li>" for r, n in OUT_REASONS)}</ul>

<h2>All {len(I)} Inter-American cases</h2>
<p><a href="inter-american-cases.csv">Download as a spreadsheet (CSV)</a></p>
<div class="tw"><table><thead><tr><th scope="col">Case</th><th scope="col">Petition</th><th scope="col">Merits report</th><th scope="col">Years</th><th scope="col">Evidence</th></tr></thead><tbody>{"".join(irows)}</tbody></table></div>'''
css = '.ba{fill:var(--afc)}.bi{fill:var(--am)}.bl{font:700 13px system-ui,sans-serif;fill:var(--ink)}'
ld = {"@type": "Article", "headline": T, "description": DS, "url": "https://africamericas.org" + PATH, "datePublished": "2026-12-02",
      "author": {"@type": "Person", "name": "Daniel D'Esposito"}, "isPartOf": {"@id": "https://africamericas.org/#site"}}
write(PATH, page(PATH, f'{T}: time to a merits decision | Africamericas', DS, body, og_image=PATH + 'og.jpg',
                 og_alt=f'Median years from complaint to merits decision: African Commission {ma:.1f}, Inter-American Commission {mi:.1f}',
                 og_type='article', ld=ld, css=css, current='/findings/'))
json.dump({'ma': ma, 'mi': mi, 'na': len(A), 'ni': len(I), 'pa': pa, 'pi': pi}, open(f'{WORK}/finding2.json', 'w'))
import shutil; from paths import CHECKS; shutil.copy(f'{WORK}/finding2.json', f'{CHECKS}/finding2_two_clocks.json')
print('ok', len(A), len(I), round(ma, 1), round(mi, 1), pa, pi)
