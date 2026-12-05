"""Inter-American Court cases as used on the site: rights found violated read from the operative
paragraphs of the merits judgments (analysis/ia_rights_operative.json, made by ia_rights.py), with
CEJIL's subject descriptors from SUMMA (analysis/ia_cases_curated.json) for the themes over time.
African decisions: helpers for the states a decision concerns."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ANALYSIS

_OP = json.load(open(f'{ANALYSIS}/ia_rights_operative.json'))
_DESC = {c['title']: c['desc'] for c in json.load(open(f'{ANALYSIS}/ia_cases_curated.json'))}

# Articles 1 and 2 of the Convention are general obligations, not rights: they are kept in the data
# but never mapped to a right.
IA = [dict(title=r['title'], country=r['country'], sub=r['sub'], arts=[a for a in r['arts'] if 3 <= a <= 26],
           eq=r['equality'], desc=_DESC.get(r['title'], []), cejil=r['cejil'], points=r['points'], judgments=r['judgments'])
      for r in _OP if r['arts']]
IA_LEFT_OUT = [r for r in _OP if not r['arts']]
EQUALITY = 'Equality and non-discrimination'


def ia_has(case, label, arts):
    """True when the case has a finding for the right: any of its articles, or, for equality, a
    finding of discrimination worded under Article 1.1 (see ia_rights.py)."""
    return bool(set(case['arts']) & set(arts)) or (label == EQUALITY and case['eq'])


# The African Commission's site lists Malawi as a state in the Mauritania expulsions decision
# because the complainant is the Malawi Africa Association; the respondent state is Mauritania.
STATE_FIX = {'Malawi Africa Association': ('Malawi',)}


def af_states(r):
    drop = next((v for k, v in STATE_FIX.items() if r['title'].startswith(k)), ())
    return [s.strip() for s in r['states'].split(';') if s.strip() and s.strip() not in drop]
