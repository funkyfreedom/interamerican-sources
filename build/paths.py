"""Where the build reads and writes. Defaults assume the three repositories sit side by side:

    <parent>/interamerican-sources   (this repository)
    <parent>/achpr-sources           (funkyfreedom/achpr-sources)
    <parent>/africamericas           (funkyfreedom/africamericas, the site)

and a scratch folder <parent>/iachr for intermediate files. Override any of them with the
environment variables ACHPR_SOURCES, SITE_PUBLIC and WORK."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARENT = os.path.dirname(ROOT)
S = os.path.join(ROOT, 'summa')                       # SUMMA records, texts, checks
ANALYSIS = os.path.join(ROOT, 'analysis')             # checked-in intermediate data
CHECKS = os.path.join(S, 'checks')
A = os.environ.get('ACHPR_SOURCES', os.path.join(PARENT, 'achpr-sources'))
SITE = os.environ.get('SITE_PUBLIC', os.path.join(PARENT, 'africamericas', 'public'))
WORK = os.environ.get('WORK', os.path.join(PARENT, 'iachr'))
os.makedirs(WORK, exist_ok=True)
