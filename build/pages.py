import json,sys,csv,collections
sys.path.insert(0,'/home/claude/iachr/build')
from common import page,write,e
F1=json.load(open('/tmp/finding1.json')); F2=json.load(open('/tmp/finding2.json')); Q=json.load(open('/tmp/court_delay_quotes.json'))
r1=F1['rows']; first,last=r1[0],r1[-1]
n_concern=sum(1 for o in Q if o['concern'])
A=[r for r in csv.DictReader(open('/home/claude/achpr-sources/index.csv'))]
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
home=f'''<p class="tag" style="margin-top:2em">Read from the record</p>
<h1>Two human rights systems, compared from their own decisions.</h1>
<p class="lede">Africa and the Americas each have a Commission and a Court to protect human rights. They hear similar complaints, under different treaties, at very different speeds. This site reads their decisions, one by one, and shows what the record says. Every number links to the documents behind it.</p>
<p class="eyebrow">What the record shows</p>
<div class="grid">{cards}</div>
<p class="more"><a href="/findings/">All findings</a></p>

<p class="eyebrow">The record</p>
<h2>Two archives, read in full.</h2>
<div class="grid2">
<div class="card"><h3>Inter-American system</h3><p class="num" style="color:var(--am)">6,113</p><p>Files of the Inter-American Commission and Court (one per language version), from <a href="https://summa.cejil.org">SUMMA</a>, CEJIL's database built with HURIDOCS: 506 judgments, 1,329 Court orders, 588 separate opinions, 571 Commission reports and more. Each is a readable page here, with its contents, paragraph links and a search box.</p><p class="more"><a href="/library/">Open the library</a></p></div>
<div class="card"><h3>African system</h3><p class="num">{na_dec}</p><p>Decisions of the African Commission on communications, part of the 4,194 documents read in full for <a href="https://africanstandards.org">African Standards</a>, with the recommendations the Commission has made to states.</p><p class="more"><a href="https://africanstandards.org">Open African Standards</a></p></div>
</div>

<p class="eyebrow">How it is built</p>
<h2>Nothing estimated, everything linked.</h2>
<div class="grid">
<div class="card"><h3>Two sources for every date</h3><p>A date counts only when the decision states it and a second source agrees. What we can't confirm, we leave out.</p></div>
<div class="card"><h3>The sentence, not a summary</h3><p>Each finding shows the exact sentence it rests on, linked to the paragraph in the decision.</p></div>
<div class="card"><h3>Limits stated</h3><p>Where a source is a selection, or two samples differ, the page says so next to the number.</p></div>
</div>
<p class="more"><a href="/method/">Read the method</a></p>'''
desc_home='The African and Inter-American human rights Commissions and Courts compared from their own decisions. Findings on delay and justice, with every number linked to its source.'
ld_home=[{"@type":"Person","@id":"https://africamericas.org/#author","name":"Daniel D'Esposito","sameAs":["https://www.linkedin.com/in/ddesposito"]}]
write('/',page('/','Africamericas: African and Inter-American human rights compared',desc_home,home,ld=ld_home,current='/'))
# ---------- findings index
fi=f'''<p class="eyebrow">Findings</p><h1>What the record shows.</h1>
<p class="lede">Each finding is computed from the decisions themselves and checked against a second source. Each page lists every case behind the numbers, with the quoted sentences and a spreadsheet to download.</p>
<div class="grid">{cards}</div>
<h2>Coming next</h2>
<ul><li>Which rights the two Commissions find violated most often, read from their operative paragraphs.</li><li>Where the cases come from, country by country.</li><li>How often each system cites the other.</li></ul>'''
write('/findings/',page('/findings/','Findings | Africamericas','Findings on the African and Inter-American human rights systems, computed from their decisions and checked against a second source.',fi,current='/findings/'))
# ---------- method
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
<li><b>A second source.</b> A date counts only if a second, independent source agrees within 3 days: SUMMA's records, the Commission's letter sending a case to the Court, or the date of the merits report.</li>
<li><b>Findings of violation are quoted.</b> A decision counts as a finding of violation only if it contains a sentence where the Commission finds or declares a violation of a named article. Requests by the parties, refusals to find a violation, admissibility reasoning and citations of other cases do not count.</li>
<li><b>Nothing filled in.</b> When we can't confirm a value, the case is left out, and the page says how many are left out.</li>
<li><b>Medians, not averages,</b> so one very long case does not move the result.</li>
</ul>
<h2>Known limits</h2>
<ul>
<li>SUMMA is CEJIL's selection, centred on cases that reached the Inter-American Court. It is not the full output of the Commission.</li>
<li>The Inter-American Commission's merits reports stay confidential unless the case goes to the Court or the Commission publishes them, so comparisons with the African Commission use different samples. Each page explains how.</li>
<li>Text extracted from PDFs can lose layout and footnotes. The PDF stays the authoritative version, and every page links to it.</li>
<li>Reading the documents showed some dates in SUMMA that differ from the decisions. Where the primary documents are clear, we use them and say so.</li>
</ul>
<h2>Reuse and corrections</h2>
<p>The decisions belong to the Commissions and Courts. SUMMA's records are CEJIL's work. Our tables, checks and texts are public domain (CC0); please cite Africamericas and the original decision. If you find an error, <a href="/contact/">tell us</a> and we will correct it and note the change.</p>'''
write('/method/',page('/method/','Method: how the record is read | Africamericas','The sources, verification rules and known limits behind every number on Africamericas.',me,current='/method/'))
# ---------- contact
co='''<p class="eyebrow">Contact</p><h1>Tell us.</h1>
<p class="lede">Found an error, a missing decision, or something in the site that gets in your way? Write here. Messages go to the editor and are not published.</p>
<form id="cf" class="cf" action="/api/contact" method="post">
<label for="cn">Name (optional)</label><input id="cn" name="name" autocomplete="name">
<label for="ce">Email, if you'd like a reply (optional)</label><input id="ce" name="email" type="email" autocomplete="email">
<label for="cm">Message</label><textarea id="cm" name="message" rows="7" required></textarea>
<div class="hp" aria-hidden="true"><label for="cw">Leave empty</label><input id="cw" name="website" tabindex="-1" autocomplete="off"></div>
<button type="submit">Send</button><p id="cs" class="sm" role="status"></p></form>'''
cjs='''<script>document.getElementById('cf').addEventListener('submit',function(ev){ev.preventDefault();var f=ev.target,s=document.getElementById('cs');s.textContent='Sending…';
fetch('/api/contact',{method:'POST',body:new FormData(f)}).then(function(r){if(r.ok){f.reset();s.textContent='Thank you. Your message has been received.'}else{s.textContent='Sorry, that did not go through. Please try again later.'}}).catch(function(){s.textContent='Sorry, that did not go through. Please try again later.'})});</script>'''
ccss='.cf{display:grid;gap:.4em;max-width:560px;font:16px system-ui,sans-serif}.cf label{font-weight:600;margin-top:.6em}.cf input,.cf textarea{font:16px system-ui,sans-serif;padding:.6em;border:1px solid var(--muted);border-radius:6px;background:var(--card);color:var(--ink);min-height:44px}.cf button{margin-top:1em;justify-self:start;font:600 16px system-ui,sans-serif;min-height:44px;padding:.5em 1.4em;border:0;border-radius:8px;background:var(--acc);color:var(--bg);cursor:pointer}.hp{position:absolute;left:-9999px}'
write('/contact/',page('/contact/','Contact | Africamericas','Report an error, a missing decision or an accessibility problem on Africamericas.',co,css=ccss,scripts=cjs))
print('ok')
