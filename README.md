# Inter-American sources

Sources, figures and build code for [africamericas.org](https://africamericas.org), which compares the African and Inter-American human rights systems. Every figure the site shows traces back to a document in this repository or in the official record. The built site itself lives in [funkyfreedom/africamericas](https://github.com/funkyfreedom/africamericas), which Cloudflare publishes on every push.

## What is here

`summa/` holds a complete pull of [SUMMA](https://summa.cejil.org), CEJIL's database of Inter-American Commission and Court decisions, built on HURIDOCS' Uwazi. It was taken from SUMMA's public API on 1 December 2026.

| File | Records |
|---|---|
| `records/case.json` | 423 cases |
| `records/cidh_admissibility.json` | 315 Commission admissibility reports |
| `records/cidh_merits.json` | 195 Commission merits reports |
| `records/cidh_adm_merits.json` | 32 joint admissibility and merits reports |
| `records/cidh_resolution.json` | 29 Commission resolutions |
| `records/cidh_submission_letter.json` | 263 letters sending cases to the Court |
| `records/court_judgment.json` | 506 Court judgments |
| `records/court_order.json` | 1,329 Court orders |
| `records/court_president_order.json` | 585 orders of the Court's President |
| `records/separate_opinion.json` | 588 separate opinions |
| `records/provisional_measure.json` | 175 provisional measures |
| `records/hearing.json` | 354 hearings |
| `records/judge_commissioner.json` | 143 judges and commissioners |

Each count matches SUMMA's own total for that type. The records list 6,113 attached files (3,844 in Spanish, 1,996 in English, 257 in Portuguese). `index.csv` has one line per record with its country, date, files and SUMMA link.

- `analysis/` holds the data behind each chart on the site, with the scripts that compute it.
- `build/` holds the scripts that write the site.

## Full texts and originals

`summa/texts/<type>/` holds the text of all 6,113 attached files, one file each, extracted with pdftotext from the PDFs as SUMMA serves them. Each file starts with a short header giving the source PDF, the SUMMA record, the original file name, the language and the page count. 6,102 files have a text layer. 11 are scans with no text yet; they are marked `none` in `summa/files.csv` and still need OCR.

The original PDFs (1.92 GB, 125,300 pages) are kept in the project's Cloudflare R2 storage under `interamerican/summa/pdf/`, under the same file names. Every one matched the size SUMMA records for it.

## Checks

`summa/checks/` holds every figure computed so far, with one row per case so each number can be followed back to its record:

- `rights_commission_vs_court.csv`: rights found violated by the Commission and by the Court, for the 152 cases where SUMMA codes both.
- `time_petition_to_court.csv`: time from petition to the Commission to submission to the Court, for 367 cases.
- `summary.json`: the totals.

These figures use SUMMA's coding only. They have not yet been checked against the text of the decisions and must not be published until they are.

## Limits

SUMMA is CEJIL's selection of cases, mostly those that reached the Inter-American Court. It is not the full output of the Commission. Pages built on it must say so.

## Rights

The decisions belong to the Inter-American Commission and Court of Human Rights. The SUMMA records, summaries and coding are CEJIL's work and are credited to CEJIL and HURIDOCS. The files written for this project (checks, index, build code, this README) are free to read and quote with credit. Please ask before reusing them as a whole: https://africamericas.org/method/#using-this-site. Before 12 December 2026 they were released under CC0; copies taken then keep those terms.
