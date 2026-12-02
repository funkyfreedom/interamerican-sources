# Build scripts

- `dl.py`: downloads every SUMMA attachment listed in `files.json` (made from `summa/records`).
- `ext2.py`: extracts text with pdftotext and records page counts.
- `verify_dates.py`: finds petition and submission dates in the Court's judgments and compares them with SUMMA and the Commission's letters of submission.
- `docpages.py`: builds one HTML page per document under `public/doc/` in the site repository, with a side contents list from SUMMA's table of contents, paragraph anchors and in-page search.
- `pages.py`, `stories.py`, `findings_more.py`, `finding1.py`, `finding2.py`, `library.py`, `sitefiles.py`: write the rest of the site, using `common.py` for the page shell.

The scripts write into `public/` of a local clone of [funkyfreedom/africamericas](https://github.com/funkyfreedom/africamericas) (set `SITE` in `common.py`). Commit and push that repository and Cloudflare publishes the site.
