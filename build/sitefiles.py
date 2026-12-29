import json,os,sys,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import SITE,CHECKS,WORK,ANALYSIS
D=datetime.date.today().isoformat()
F1=json.load(open(f'{CHECKS}/finding1_waiting_time.json')); F2=json.load(open(f'{WORK}/finding2.json')); FM=json.load(open(f'{ANALYSIS}/findings_more_numbers.json'))
main=['/','/africa/','/americas/','/compared/','/accountability/','/findings/','/findings/waiting-for-the-court/','/findings/two-commissions-two-clocks/','/findings/what-the-commissions-find/','/findings/where-the-cases-come-from/','/findings/who-cites-whom/','/library/','/method/','/contact/']
docs=sorted(os.listdir(f'{SITE}/doc'))
# No lastmod on purpose: we do not record when each page really changed, and one date for all pages tells Google every page is fresh when it is not.
u=''.join(f'<url><loc>https://africamericas.org{p}</loc></url>' for p in main+[f'/doc/{d}/' for d in docs])
open(f'{SITE}/sitemap.xml','w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{u}</urlset>\n')
r=F1['rows']
open(f'{SITE}/llms.txt','w').write(f"""# Africamericas

> The African and Inter-American human rights systems (Commissions and Courts) compared from their own decisions. Every figure links to the documents it comes from, each page has a spreadsheet of the decisions behind its numbers, and every date is checked against a second source. Sources: the African Commission on Human and Peoples' Rights via africanstandards.org, and the Inter-American Commission and Court via CEJIL's SUMMA database (6,113 documents). By Daniel D'Esposito.

## Stories
- [Africa](https://africamericas.org/africa/): what the African Commission's decisions show, from military rule and expulsions to Darfur and indigenous land, 1990 to 2026
- [The Americas](https://africamericas.org/americas/): from disappearances and amnesty laws to due process, women, children and social rights
- [Compared](https://africamericas.org/compared/): which rights each system finds violated, side by side, and how little they cite each other
- [Accountability](https://africamericas.org/accountability/): states pay compensation and publish judgments but rarely investigate and punish

## Findings
- [Waiting for the Court](https://africamericas.org/findings/waiting-for-the-court/): median time from petition to the Inter-American Court rose from {r[0][3]:.1f} years (cases sent {r[0][0]} to {r[0][1]}) to {r[-1][3]:.1f} years ({r[-1][0]} to {r[-1][1]}); {F1['n']} cases verified; the Court noted the delay in 83 judgments since 2019
- [Two Commissions, two clocks](https://africamericas.org/findings/two-commissions-two-clocks/): from complaint to a decision on the merits, a median {F2['ma']:.1f} years at the African Commission ({F2['na']} decisions) and {F2['mi']:.1f} years at the Inter-American Commission ({F2['ni']} cases)

- [What the two Commissions find](https://africamericas.org/findings/what-the-commissions-find/): rights found violated by each Commission since 2010; the Inter-American Court confirmed {100*FM['agree'][1]/FM['agree'][0]:.0f}% of its Commission's findings
- [Where the cases come from](https://africamericas.org/findings/where-the-cases-come-from/): every state, by period and per person, with maps
- [Who cites whom](https://africamericas.org/findings/who-cites-whom/): the African Commission cites the Inter-American system in 46% of reasoned decisions, and the European Court and UN Human Rights Committee more often; the Inter-American Court cites Europe in half its judgments and Africa in 7%

## Pages
- [Home](https://africamericas.org/): what the record shows
- [Library](https://africamericas.org/library/): 6,113 Inter-American decisions as readable pages, filter by type, country, language and decade
- [Method](https://africamericas.org/method/): sources, verification rules, known limits
- [Contact](https://africamericas.org/contact/): report an error
""")
print(len(docs))
