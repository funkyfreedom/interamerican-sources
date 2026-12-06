"""After af_findings.py, stories.py and findings_more.py have been rerun with the hand-read findings
(analysis/african_findings_hand.json), this updates the places those scripts do not write:
the home page table and card, and the Method page. Usage: python3 build/african_findings_v2.py <site repository>"""
import json, os, re, sys
SITE = os.path.join(sys.argv[1], 'public')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = json.load(open(os.path.join(HERE, 'analysis', 'stories_numbers.json')))
R = {r['label']: r for r in N['rights']}; NA = N['na']
def rd(p): return open(os.path.join(SITE, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(SITE, p), 'w', encoding='utf-8').write(s)
# home: the six-row table
s = rd('index.html')
s, k = re.subn(r'(African Commission</b></span>, )\d+( decisions\.)', rf'\g<1>{NA}\g<2>', s); assert k == 1
for lab in ['Fair trial and judicial protection', 'Torture and dignity', 'Life', 'Equality and non-discrimination', 'Expression and information', 'Work, health, education']:
    r = R[lab]
    pat = re.compile(r'(<div class="pb-l">' + re.escape(lab) + r'</div><div class="pb-r"><span class="bar af" style="width:)[\d.]+(%"></span><b>)\d+(%</b>)')
    s, k = pat.subn(lambda m: f"{m.group(1)}{r['afp'] * 0.85:.1f}{m.group(2)}{round(r['afp'])}{m.group(3)}", s); assert k == 1, lab
eq = R['Equality and non-discrimination']; ratio = eq['afp'] / eq['amp']
phrase = 'about three times as often' if ratio >= 2.75 else 'more than twice as often' if ratio > 2.05 else 'about twice as often'
s, k = re.subn(r'(<p class="kpi af">)\d+% vs \d+%(</p><h3>Africa’s cases are about exclusion</h3><p>The African Commission finds discrimination )[^<]*?( as the Inter-American Court\.)',
               rf"\g<1>{round(eq['afp'])}% vs {round(eq['amp'])}%\g<2>{phrase}\g<3>", s); assert k == 1
wr('index.html', s)
# method
m = rd('method/index.html')
m, k = re.subn(r'\b\d+ decisions find at least one violation this way\.', f'{NA} decisions find at least one violation: the script reads most of them, and 37 were read by hand where the operative part is worded or scanned in a way the script misses.', m); assert k == 1
entry = ('<li><strong>6 December 2026.</strong> The findings of the African Commission were checked decision by decision. The script that reads operative parts had missed 28 decisions that find a violation '
         '(for example Gunme v. Cameroon, Article 19 v. Eritrea and Lawyers for Human Rights v. Swaziland), counted one that finds none, and had the wrong articles in eight. '
         f'Decisions finding a violation go from 124 to {NA}. The share finding discrimination goes from 39% to {round(eq["afp"])}%; other shares move by one to five points. '
         'Each hand-read finding is listed with the sentence it rests on in <a href="https://github.com/funkyfreedom/interamerican-sources/blob/main/analysis/african_findings_hand.json">african_findings_hand.json</a>.</li>')
anchor = '<h2 id="changes">Changes</h2>\n<ul>\n'; assert anchor in m and 'checked decision by decision' not in m
wr('method/index.html', m.replace(anchor, anchor + entry, 1))
print('home and method updated:', NA, 'decisions; discrimination', round(eq['afp']), 'vs', round(eq['amp']), phrase)
