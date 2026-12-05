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

1. `ia_rights.py`: reads the operative paragraphs of the Inter-American Court's merits judgments and writes `analysis/ia_rights_operative.json` (which articles the Court found violated, with the points quoted). Prints how often this agrees with CEJIL's coding in SUMMA.
2. `verify_dates.py`, then `merits_dates.py`: petition, submission and merits-report dates for Inter-American cases, each checked against a second source.
3. `achpr_times.py`: African dates of receipt and decision, with a second check for each (communication number, session list); every decision gets a reason when it is left out.
4. `finding2.py`: the page Two Commissions, two clocks, and its CSVs.
5. `findings_more.py`: Findings 3, 4 and 5 (needs the two map files).
6. `stories.py`: Africa, Americas, Compared and Accountability, and the CSVs behind them (rights by decision and by case, compliance by case, landmarks).
7. `pages.py`, `sitefiles.py`, then `../analysis/og.py`: home, findings index, method, contact, sitemap, llms.txt and share images.
8. `checks.py`: regression checks. It pins facts read from the documents (for example, Loayza Tamayo: Articles 5, 7, 8 and 25) and checks that pages agree with each other and that every linked CSV exists. Do not publish if it fails.

Then commit and push the site repository; Cloudflare publishes it.

## Other scripts

- `dl.py`: downloads every SUMMA attachment listed in `files.json` (made from `summa/records`).
- `ext2.py`: extracts text with pdftotext and records page counts.
- `docpages.py`, `library.py`: the 6,113 document pages and the library index.
- `finding1.py`: Waiting for the Court.

These four still use the absolute paths of the machine they were first run on; `paths.py` has the values to switch them to.
