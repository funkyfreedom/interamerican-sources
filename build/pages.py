import json,sys,csv,collections
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import page,write,e
from paths import A as ACHPR, ANALYSIS, CHECKS, WORK
F1=json.load(open(f'{CHECKS}/finding1_waiting_time.json')); F2=json.load(open(f'{WORK}/finding2.json')); Q=json.load(open(f'{CHECKS}/court_delay_statements.json'))
r1=F1['rows']; first,last=r1[0],r1[-1]
n_concern=sum(1 for o in Q if o['concern'])
A=[r for r in csv.DictReader(open(f'{ACHPR}/index.csv'))]
na_dec=sum(1 for r in A if r['type']=='Decisions on Communications')
F=[
 dict(path='/findings/waiting-for-the-court/',tag='Finding 1 · Inter-American system',num=f'{last[3]:.1f} years',
      title='Waiting for the Court: from 3½ years to nearly 17',
      text=f'Cases the Inter-American Commission sent to the Court in {last[0]} to {last[1]} had waited a median of {last[3]:.1f} years since the petition. In {first[0]} to {first[1]} it was {first[3]:.1f}. {F1["n"]} cases verified from the judgments.'),
 dict(path='/findings/two-commissions-two-clocks/',tag='Finding 2 · Both Commissions',num=f'{F2["ma"]:.1f} vs {F2["mi"]:.1f} years',
      title='Two Commissions, two clocks',
      text=f'From complaint to a decision on the merits: a median {F2["ma"]:.1f} years at the African Commission ({F2["na"]} decisions) and {F2["mi"]:.1f} at the Inter-American Commission ({F2["ni"]} cases). Both are getting slower.'),
 dict(path='/findings/waiting-for-the-court/#court-words',tag='In the Court’s own words',num=f'{len(Q)} judgments',
      title='The Court says it is concerned',
      text=f'Since November 2019 the Inter-American Court has recorded the length of the wait in {len(Q)} of its judgments, {n_concern} of them noting it “with concern”.'),
]
cards=''.join(f'<a class="card" href="{f["path"]}"><p class="sm">{e(f["tag"])}</p><p class="num">{e(f["num"])}</p><h3>{e(f["title"])}</h3><p>{e(f["text"])}</p></a>' for f in F)
# ---------- home
N=json.load(open(f'{ANALYSIS}/stories_numbers.json')); FM=json.load(open(f'{ANALYSIS}/findings_more_numbers.json')); FM_R={r['label']:r for r in FM['rights']}
WORDS={2:'twice',3:'three times',4:'four times',5:'five times',6:'six times'}
EQ=R_eq=None
R={r['label']:r for r in N['rights']}
inv=N['measures']['Investigate, prosecute, punish']; pay=N['measures']['Pay compensation and costs']
def P(a,b): return f"{100*a/(a+b):.0f}%"
top=sorted(N['rights'],key=lambda r:-(r['afp']+r['amp']))
def pb(r): return (f'<div class="pb"><div class="pb-l">{e(r["label"])}</div>'
   f'<div class="pb-r"><span class="bar af" style="width:{r["afp"]*0.85:.1f}%"></span><b>{r["afp"]:.0f}%</b></div>'
   f'<div class="pb-r"><span class="bar am" style="width:{r["amp"]*0.85:.1f}%"></span><b>{r["amp"]:.0f}%</b></div></div>')
show=['Fair trial and judicial protection','Torture and dignity','Life','Equality and non-discrimination','Expression and information','Work, health, education']
home=f"""<div class="hero">
<p class="eyebrow" style="margin-top:1.2em">Africa and the Americas, from the record</p>
<h1>Two continents, two human rights stories.</h1>
<p class="lede">Africa and the Americas each have a Commission and a Court that hear complaints against states. We read their decisions, {N['n_af_decisions']} from the African Commission and {N['n_ia_j']} Inter-American Court judgments, to see what each continent’s cases are about, how that has changed, and what states do afterwards. Every number links back to the decisions.</p>
</div>
<div class="grid2">
<a class="card af" href="/africa/"><p class="tag af">Africa</p><h2 style="margin:.5em 0 .3em;font-size:1.45rem">The record of repression, and the rights of peoples</h2><p>Military decrees, special tribunals, expelled minorities, Darfur. And a Charter that protects peoples, land and health as well as individuals.</p><p class="more">Read the African story</p></a>
<a class="card am" href="/americas/"><p class="tag am">Americas</p><h2 style="margin:.5em 0 .3em;font-size:1.45rem">From the disappeared to everyday justice</h2><p>Disappearances, massacres and amnesty laws, then due process, women, children, indigenous land and social rights.</p><p class="more">Read the American story</p></a>
</div>

<h2>What each system finds states responsible for</h2>
<p>Share of decisions that find each right violated. <span class="af-t"><b>African Commission</b></span>, {N['na']} decisions. <span class="am-t"><b>Inter-American Court</b></span>, {N['ni']} cases.</p>
<figure>{''.join(pb(R[k]) for k in show)}<figcaption>Read from the operative part of each African Commission decision and of each Inter-American Court merits judgment. <a href="/compared/">All rights, side by side</a>, with every decision and case in a spreadsheet.</figcaption></figure>

<h2>What the record shows</h2>
<div class="grid">
<a class="card am" href="/accountability/"><p class="sm">Accountability</p><p class="kpi am">{P(*inv)}</p><h3>States pay. They rarely prosecute.</h3><p>Orders to investigate and punish fulfilled, against {P(*pay)} for compensation. None of the {len(N['closed'])} cases closed for full compliance is a disappearance or a massacre.</p></a>
<a class="card af" href="/compared/"><p class="sm">Compared</p><p class="kpi af">{R['Equality and non-discrimination']['afp']:.0f}% vs {R['Equality and non-discrimination']['amp']:.0f}%</p><h3>Africa’s cases are about exclusion</h3><p>The African Commission finds discrimination {('about ' + WORDS[round(R['Equality and non-discrimination']['afp']/R['Equality and non-discrimination']['amp'])] + ' as often as') if round(R['Equality and non-discrimination']['afp']/R['Equality and non-discrimination']['amp']) in WORDS else 'far more often than'} the Inter-American Court. The Americas find the right to life violated in {R['Life']['amp']:.0f}% of cases.</p></a>
<a class="card" href="/findings/who-cites-whom/"><p class="sm">Dialogue</p><p class="kpi">{100*FM['afIA']/FM['nA']:.0f}% vs {100*FM['iaAF']/FM['nI']:.0f}%</p><h3>A one-way conversation</h3><p>Reasoned African Commission decisions that cite the Inter-American system ({FM['afIA']} of {FM['nA']}), against Inter-American Court judgments that cite the African Commission or Court ({FM['iaAF']} of {FM['nI']}).</p></a>
<a class="card am" href="/findings/waiting-for-the-court/"><p class="sm">Delay</p><p class="kpi am">{last[3]:.1f} years</p><h3>Waiting for the Court</h3><p>Median wait from petition to the Inter-American Court for cases sent in {last[0]} to {last[1]}, up from {first[3]:.1f} years before 2000.</p></a>
<a class="card" href="/findings/two-commissions-two-clocks/"><p class="sm">Delay</p><p class="kpi">{F2['ma']:.1f} vs {F2['mi']:.1f} years</p><h3>Two Commissions, two clocks</h3><p>From complaint to a decision on the merits, at the African and Inter-American Commissions. Both are slowing down.</p></a>
<a class="card" href="/library/"><p class="sm">Library</p><p class="kpi">6,113</p><h3>Read the decisions</h3><p>Every Inter-American document in SUMMA as a readable page, with contents, paragraph links and search.</p></a>
</div>

<h2>More findings</h2>
<div class="grid">
<a class="card" href="/findings/what-the-commissions-find/"><p class="sm">Finding 3 · Both Commissions</p><h3>What the two Commissions find</h3><p>Rights found violated by the African and Inter-American Commissions since 2010, and how often the Court agrees with its Commission.</p></a>
<a class="card" href="/findings/where-the-cases-come-from/"><p class="sm">Finding 4 · Country by country</p><h3>Where the cases come from</h3><p>Maps and tables for every state, by period and per person.</p></a>
<a class="card" href="/findings/who-cites-whom/"><p class="sm">Finding 5 · Dialogue</p><h3>Who cites whom</h3><p>The African Commission draws on the Americas, Europe and the UN; the Inter-American Court rarely cites Africa.</p></a>
</div>

<h2>How it is built</h2>
<p>Every finding comes from the decisions themselves: operative paragraphs, compliance orders, dates checked against a second source. Where a source is a selection, or two samples differ, the page says so. <a href="/method/">Read the method</a>.</p>"""
ld_home=[{"@type":"Person","@id":"https://africamericas.org/#author","name":"Daniel D'Esposito","sameAs":["https://www.linkedin.com/in/ddesposito"]}]
write('/',page('/','Africa and the Americas: two human rights stories compared | Africamericas',
 'The African and Inter-American human rights systems compared from their own decisions: what each continent’s cases are about, landmarks, and what states comply with.',home,ld=ld_home,current='/'))
# ---------- findings index
fi=f'''<p class="eyebrow">Findings</p><h1>What the record shows.</h1>
<p class="lede">Each finding is computed from the decisions themselves and checked against a second source. Each page lists every case behind the numbers, with the quoted sentences and a spreadsheet to download.</p>
<div class="grid">{cards}</div>
<h2>More findings</h2>
<div class="grid">
<a class="card" href="/findings/what-the-commissions-find/"><p class="sm">Finding 3 · Both Commissions</p><h3>What the two Commissions find</h3><p>Rights found violated by the African and Inter-American Commissions since 2010, and how often the Court agrees with its Commission.</p></a>
<a class="card" href="/findings/where-the-cases-come-from/"><p class="sm">Finding 4 · Country by country</p><h3>Where the cases come from</h3><p>Maps and tables for every state, by period and per person.</p></a>
<a class="card" href="/findings/who-cites-whom/"><p class="sm">Finding 5 · Dialogue</p><h3>Who cites whom</h3><p>The African Commission draws on the Americas, Europe and the UN; the Inter-American Court rarely cites Africa.</p></a>
</div>
<h2>Stories</h2>
<p><a href="/africa/">Africa</a> · <a href="/americas/">The Americas</a> · <a href="/compared/">Compared</a> · <a href="/accountability/">Accountability</a></p>'''
write('/findings/',page('/findings/','Findings | Africamericas','Findings on the African and Inter-American human rights systems, computed from their decisions and checked against a second source.',fi,current='/findings/'))
# ---------- method
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from iadata import IA
NAGREE=sum(1 for c in IA if {a for a in c['arts']}=={a for a in c['cejil'] if 3<=a<=26})
me='''<p class="eyebrow">Method</p><h1>How we read the record.</h1>
<p class="lede">This site makes claims about two legal systems. Lawyers will check them. So the rules are strict, and they are written down here.</p>
<h2>Sources</h2>
<ul>
<li><b>Inter-American system.</b> All 4,937 records of <a href="https://summa.cejil.org">SUMMA</a>, the case law database of CEJIL built with HURIDOCS, taken from its public API on 1 December 2026, and the 6,113 PDF files attached to them (1.92 GB, 125,300 pages). Each file was checked against the size SUMMA records for it. 6,102 have a text layer; 11 scanned files still need OCR and are not used.</li>
<li><b>African system.</b> The 4,194 documents of the African Commission on Human and Peoples' Rights read for <a href="https://africanstandards.org">African Standards</a>, including 411 decisions on communications.</li>
</ul>
<h2>Rules</h2>
<ul>
<li><b>Primary documents first.</b> A date or a finding comes from the decision itself, quoted word for word.</li>
<li><b>A second source.</b> A date counts only if a second, independent source agrees. Inter-American dates must agree within 3 days with SUMMA's records, the Commission's letter sending a case to the Court, or the date of the merits report. African dates of receipt must agree with the communication number the Secretariat gave the complaint (the same year or the year before), and dates of decision with the Commission's own list of sessions (<a href="/findings/two-commissions-two-clocks/#how">details</a>).</li>
<li><b>Findings of violation are quoted.</b> A decision counts as a finding of violation only if it contains a sentence where the Commission finds or declares a violation of a named article. Requests by the parties, refusals to find a violation, admissibility reasoning and citations of other cases do not count.</li>
<li><b>Nothing filled in.</b> When we can't confirm a value, the case is left out, and the page says how many are left out.</li>
<li><b>Every count has its list.</b> Each page links to a spreadsheet (CSV) of the decisions or cases behind its numbers, with the sentence each one was read from.</li>
<li><b>Medians, not averages,</b> so one very long case does not move the result.</li>
</ul>
<h2 id="rights">Which rights each system finds violated</h2>
<ul>
<li id="africa"><b>African Commission.</b> For every decision on a communication (408 after merging duplicate versions), we read the operative part, the paragraphs after "For these reasons" or "Par ces motifs", and kept only clauses where the Commission finds, holds or declares a violation of numbered articles of the African Charter. Clauses that report a party’s allegation (including the list of what the complainant asks the Commission to declare), find no violation, decline to rule, or concern the Maputo Protocol or other treaties are left out, and so is a decision whose operative part declares the complaint inadmissible. A finding that runs over a semicolon or a line break ("...violations of human rights as proclaimed in the African Charter; and in particular of articles 2, 4, 5...") is read as one. {NAF} decisions find at least one violation this way. In a random check of 25 decisions against their text, 22 had exactly the right articles; three had one or two wrong, two of them because of scanning errors in the PDF text. The shares on this site can therefore be off by a point or two; the contrasts we report are much larger than that.</li>
<li id="iachr"><b>Inter-American Commission.</b> For Finding 3, the rights the Commission found violated are read from the conclusions of each merits report (the paragraphs under "Conclusiones", or just before the recommendations in reports without that heading), with the same rules as the Court's judgments. {NIC} of the {NICALL} reports can be read this way; the others are listed in the <a href="/findings/what-the-commissions-find/inter-american-commission-reports.csv">spreadsheet</a> with the reason. Where a page break with footnotes cuts a concluding paragraph in the PDF text, an article that CEJIL lists is kept if the conclusions name it in an article list; the spreadsheet marks these.</li>
<li id="americas"><b>Inter-American Court.</b> For each of the 299 cases SUMMA lists with rights found violated, we read the operative paragraphs ("puntos resolutivos") of the Court's judgments on the merits, Spanish version, and kept the points where the Court declares a violation: "violó", "vulneró", "incumplió", "es responsable por la violación", or, where the State acknowledged responsibility, "acepta el reconocimiento ... de la violación". Every article of the American Convention named in such a point counts, including articles cited "en relación con" another, as with the African Charter. Points that find no violation, and articles of other treaties (Belém do Pará, the conventions on torture and on forced disappearance), are left out. {NIA} cases have at least one such point; the others are listed in the spreadsheet with the reason (no merits judgment text, or the Court only took note of the State's acknowledgment, or found no violation). We first used CEJIL's coding in SUMMA; read against the judgments, it agreed on the full set of articles in {NAGREE} of {NIA} cases. In the others it sometimes lists articles the Court did not declare violated (Loayza Tamayo v. Peru, 1997: Article 4) and sometimes misses ones it did (Masacre de El Mozote v. El Salvador, 2012: Article 4). The themes over time still use CEJIL's subject descriptors, which have no equivalent in the judgments.</li>
<li><b>Matching the two treaties.</b> Life: Charter 4, Convention 4. Torture and dignity: 5 and 5. Personal liberty: 6 and 7. Fair trial and judicial protection: 7 and 8, 25. Equality: 2, 3 and 24. Expression: 9 and 13. Association and assembly: 10, 11 and 15, 16. Movement and expulsion: 12 and 22. Political participation: 13 and 23. Property: 14 and 21. Work, health, education: 15, 16, 17 and 26. Family and children: 18 and 17, 19. Religion: 8 and 12. Only in the Charter: peoples’ rights (19 to 24) and independence of the courts (26). Only in the Convention: name, nationality and legal personality (3, 18, 20) and honour and privacy (11). The general obligation articles (Charter 1, Convention 1 and 2) are not counted, with one exception: Article 1.1 of the Convention obliges states to respect rights "without any discrimination", so a point that declares the State in breach of that duty (for example "incumplió el deber de no discriminar") counts as a finding on equality, as Article 2 of the Charter would.</li>
<li><b>Periods.</b> African decisions by the year of the decision; Inter-American cases by the year the Commission sent them to the Court.</li>
</ul>
<h2 id="landmarks">Landmarks</h2>
<p>For the Inter-American Court, the number of its judgments that cite each case by name ("Caso X" or "X vs."; for the Street Children case, its party name, Villagrán Morales, since "niños de la calle" is also an ordinary phrase), not counting the case's own judgments. For the African Commission, the number of later decisions that cite a decision’s communication number. Both counts include citations of a case for any reason, including procedure. Every citing judgment and decision is in the landmarks spreadsheets on the <a href="/americas/landmarks.csv">Americas</a> and <a href="/africa/landmarks.csv">Africa</a> pages.</p>
<h2 id="citations">Who cites whom</h2>
<p>One definition across the site. An African decision cites the Inter-American system when it names the Inter-American Commission or Court, or Velásquez Rodríguez; only reasoned decisions (over 3,000 words, 2000 to 2026) are counted. An Inter-American judgment cites the African system when it names the African Commission or the African Court; mentions of the African Charter alone do not count.</p>
<h2 id="compliance">Compliance</h2>
<p>We read the operative part of every Inter-American Court order on monitoring compliance in SUMMA (Spanish versions), grouped by case. A kind of order counts as complied when an order declares it fully complied with; as pending when it is listed among the measures still open in the latest order. Kinds of order are recognised by their wording (for example "investigar", "juzgar" and "sancionar" for investigation and punishment; "pagar" and "indemnización" for compensation). A case counts as closed when its latest order concludes the case and archives the file. Coverage ends with the latest orders in SUMMA, in 2024.</p>
<h2>Known limits</h2>
<ul>
<li>SUMMA is CEJIL's selection, centred on cases that reached the Inter-American Court. It is not the full output of the Commission.</li>
<li>The Inter-American Commission's merits reports stay confidential unless the case goes to the Court or the Commission publishes them, so comparisons with the African Commission use different samples. Each page explains how.</li>
<li>Text extracted from PDFs can lose layout and footnotes. The PDF stays the authoritative version, and every page links to it.</li>
<li>Reading the documents showed some dates in SUMMA that differ from the decisions. Where the primary documents are clear, we use them and say so.</li>
</ul>
<h2 id="changes">Changes</h2>
<ul>
<li><b>6 December 2026.</b> The African findings are now read from every decision the Commission publishes, and a finding that runs over a semicolon or a line break is read whole. This adds the Mauritania expulsions decision (2000) and a 2025 decision against the Democratic Republic of the Congo, and removes an inadmissibility decision that had been counted from the complainant's list of requests. The Inter-American Commission's findings in Finding 3 are now read from the conclusions of its merits reports instead of CEJIL's coding; its equality share goes from 20% to {ICEQ}%.</li>
<li><b>5 December 2026.</b> Inter-American rights are now read from the operative paragraphs of the Court's judgments instead of CEJIL's coding (see above); the right to life share is {LIFEP}% (it was 44%), equality rises from 8% to {EQP}% with the Article 1.1 rule. The African dates in <a href="/findings/two-commissions-two-clocks/">Two Commissions, two clocks</a> now need a sentence about the complaint itself, a second check against the communication number and the session list, and a single date of receipt; several dates taken from other filings or from a decision to be seized were corrected or dropped, and the decisions left out are now listed. Counts of cross-citation now use one definition everywhere. Malawi is no longer counted as a state in the Mauritania expulsions decision.</li>
</ul>
<h2 id="using-this-site">Using this site</h2>
<p><b>Free to read.</b> Read, search, quote, copy passages, tables and charts, and link to any page. You may use them in your own work, paid work included, such as a legal brief, an article or a course. Please cite Africamericas and the original decision, and link to the page.</p>
<p><b>Not to clone.</b> Please don't copy the site or its data as a whole, mirror it, or build a product or dataset from it without our agreement. <a href="/contact/">Write to us</a> first. We say yes to many things.</p>
<p><b>The documents.</b> The decisions belong to the African Commission and Court on Human and Peoples' Rights and the Inter-American Commission and Court of Human Rights. SUMMA's records are CEJIL's work, with HURIDOCS. The tables, checks, charts and texts are our work.</p>
<p><b>Search engines and AI.</b> Search engines and AI tools may read, quote and learn from this site. Please don't download it in bulk to republish it.</p>
<h2>Corrections</h2>
<p>If you find an error, <a href="/contact/">tell us</a> and we will correct it and note the change.</p>'''
import json as _j
_AF=_j.load(open(f'{ANALYSIS}/african_findings.json')); _IC=_j.load(open(f'{ANALYSIS}/iachr_merits_operative.json'))
me=me.replace('{NAF}',str(sum(1 for r in _AF if r['arts']))).replace('{NIC}',str(sum(1 for r in _IC if r['arts']))).replace('{NICALL}',str(len(_IC))).replace('{ICEQ}',f"{FM_R['Equality and non-discrimination']['amp']:.0f}")
me=me.replace('{NIA}',str(len(IA))).replace('{NAGREE}',str(NAGREE)).replace('{EQP}',f"{R['Equality and non-discrimination']['amp']:.0f}").replace('{LIFEP}',f"{R['Life']['amp']:.0f}")
write('/method/',page('/method/','Method: how the record is read | Africamericas','The sources, verification rules and known limits behind every number on Africamericas: rights found violated, landmarks, compliance and dates.',me,current='/method/'))
# ---------- contact
co='''<p class="eyebrow">Contact</p><h1>Tell us.</h1>
<p class="lede">Found an error, a missing decision, or something in the site that gets in your way? Write here. Messages go to the editor and are not published.</p>
<form id="cf" class="cf" novalidate>
<label for="cn">Name (optional)</label><input id="cn" name="name" autocomplete="name">
<label for="ce">Email, if you'd like a reply (optional)</label><input id="ce" name="email" type="email" autocomplete="email">
<label for="cm">Message</label><textarea id="cm" name="message" rows="7" required></textarea>
<input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<button type="submit">Send</button><p id="cs" class="sm" role="status"></p></form>'''
cjs='''<script>document.getElementById('cf').addEventListener('submit',async function(ev){ev.preventDefault();var f=ev.target,s=document.getElementById('cs');
if(!f.message.value.trim()){s.textContent='Please write a message.';f.message.focus();return}
var d=new FormData(f);d.append('access_key','0cb697bf-313d-40d3-b626-92957b841922');d.append('subject','Africamericas: message from the contact form');d.append('from_name','Africamericas');s.textContent='Sending\u2026';
try{var r=await fetch('https://api.web3forms.com/submit',{method:'POST',body:d});var j=await r.json();
if(r.ok&&j.success){f.reset();s.textContent='Thank you. Your message has been sent.'}else{s.textContent='Sorry, that did not go through: '+(j.message||'please try again later.')}}
catch(e){s.textContent='Sorry, that did not go through. Please try again later.'}});</script>'''
ccss='.cf{display:grid;gap:.4em;max-width:560px;font:16px system-ui,sans-serif}.cf label{font-weight:600;margin-top:.6em}.cf input,.cf textarea{font:16px system-ui,sans-serif;padding:.6em;border:1px solid #8a867f;border-radius:6px;background:#fff;color:var(--ink);min-height:44px}.cf button{margin-top:1em;justify-self:start;font:600 16px system-ui,sans-serif;min-height:44px;padding:.5em 1.4em;border:0;border-radius:8px;background:var(--am);color:#fff;cursor:pointer}.hp{position:absolute;left:-9999px}'
write('/contact/',page('/contact/','Contact | Africamericas','Report an error, a missing decision or an accessibility problem on Africamericas.',co,css=ccss,scripts=cjs))
print('ok')
