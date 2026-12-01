# Build scripts

- `dl.py`: downloads every SUMMA attachment listed in `files.json` (made from `summa/records`).
- `ext2.py`: extracts text with pdftotext and records page counts.
- `verify_dates.py`: finds petition and submission dates in the Court's judgments and compares them with SUMMA and the Commission's letters of submission.
- `docpages.py`: builds one HTML page per document under `site/doc/` (not stored here; rebuild from `summa/texts`), with a side contents list from SUMMA's table of contents, paragraph anchors and in-page search.
- `deploy.py`: uploads the site to the R2 bucket `africamericas-site` (prefix `site/`), served by the Cloudflare Worker `africamericas`.
