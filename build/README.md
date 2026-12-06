# Build scripts

## Layout

Put the repositories side by side (paths are set in `paths.py`, and each can be overridden with an environment variable):

```
<parent>/interamerican-sources   this repository
<parent>/achpr-sources           funkyfreedom/achpr-sources (African Commission texts and session list)
<parent>/africamericas           funkyfreedom/africamericas (the site; scripts write into its public/)
<parent>/africanstandards        funkyfreedom/africanstandards (only africa.json, the Africa map)
<parent>/geo/ne110.geojson       Natural Earth 1:110m countries (nvkelso/natural-earth-vector)
<parent>/iachr                   scratch folder for intermediate files (WORK)
```

## Rebuilding the analysis pages, in order

1. `af_findings.py`: reads the operative part of every African Commission decision and writes `analysis/african_findings.json` (which Charter articles each decision finds violated, with the clauses quoted).
2. `ia_rights.py`: reads the operative paragraphs of the Inter-American Court's merits judgments and writes `analysis/ia_rights_operative.json` (which articles the Court found violated, with the points quoted). Prints how often this agrees with CEJIL's coding in SUMMA.
3. `iachr_rights.py`: reads the conclusions of the Inter-American Commission's merits reports and writes `analysis/iachr_merits_operative.json` (Finding 3). `operative.py` holds the reading rules both Inter-American readers share.
4. `verify_dates.py`, then `merits_dates.py`: petition, submission and merits-report dates for Inter-American cases, each checked against a second source.
5. `achpr_times.py`: African dates of receipt and decision, with a second check for each (communication number, session list); every decision gets a reason when it is left out.
6. `finding2.py`: the page Two Commissions, two clocks, and its CSVs.
7. `findings_more.py`: Findings 3, 4 and 5 (needs the two map files).
8. `stories.py`: Africa, Americas, Compared and Accountability, and the CSVs behind them (rights by decision and by case, compliance by case, landmarks).
9. `pages.py`, `sitefiles.py`, then `../analysis/og.py`: home, findings index, method, contact, sitemap, llms.txt and share images.
10. `../analysis/compliance_v2.py`, then `accountability_v2.py <site repository>`: reads compliance measure by measure and rewrites the Accountability page, its CSVs, the home card, the Method section and the share image. It replaces the compliance figures that `stories.py` and `og.py` write, so it must run after them. It stops if a hand-checked case (Radilla Pacheco, El Mozote, Castillo Páez...) comes out wrong.
11. `checks.py`: regression checks. It pins facts read from the documents (for example, Loayza Tamayo: Articles 5, 7, 8 and 25) and checks that pages agree with each other and that every linked CSV exists. Do not publish if it fails.

12. `../analysis/citations_v2.py`, then `who_cites_whom_v2.py <site repository>`: recounts who cites whom from the texts (all language versions, the judgment itself, separate opinions apart), writes `analysis/who_cites_whom.csv` with the passage behind every hit, and rebuilds the Who cites whom page with its figures on the home card, Compared, llms.txt and the Method change list.
Then commit and push the site repository; Cloudflare publishes it.

## Other scripts

- `dl.py`: downloads every SUMMA attachment listed in `files.json` (made from `summa/records`).
- `ext2.py`: extracts text with pdftotext and records page counts.
- `docpages.py`, `library.py`: the 6,113 document pages and the library index (page counts come from `summa/files.csv`).
- `finding1.py`: Waiting for the Court, from `summa/checks/finding1_waiting_time.json`.
- `../analysis/measures.py`: classifies the Court's compliance orders into kinds of order and writes `analysis/compliance_measures.json`; run it before `stories.py`.

All scripts read their locations from `paths.py`; none depends on a particular machine.
