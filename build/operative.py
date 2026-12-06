"""Shared reader for operative findings of the Inter-American system (Court judgments and Commission
merits reports): which articles of the American Convention a finding names, and whether a
paragraph declares a violation. Used by ia_rights.py and iachr_rights.py."""
import re

START = re.compile(r'(?im)^\s*(?:\d{1,3}\s*\.\s*)?(?:por tanto,?|puntos resolutivos)\s*:?\s*$')
DECL = re.compile(r'(?m)^\s*(?:LA CORTE,?\s*)?(?:DECLARA|Declara|DECIDE|Decide)\s*[,:]?\s*$')
VOTO = re.compile(r'(?m)^\s*VOTO\s+(?:CONCURRENTE|DISIDENTE|RAZONADO|PARCIALMENTE|JUR[ÍI]DICO|SEPARADO|CONJUNTO)')
END = re.compile(r'(?m)^\s*Y\s*,?\s*(?:DISPONE|Dispone)|^\s*DISPONE|\bRedactad[ao]\b|Comun[íi]quese|Le[íi]da en sesi[óo]n|Hecha? en San Jos[ée]')
POINT = re.compile(r'(?m)^\s*(\d{1,2})\s*\.\s+(?=\S)')
VIOL = re.compile(r'\b(?:viol[óo]|vulner[óo]|incumpli[óo]|violar|vulnerar|ha(?:n)? violado)\b'
                  r'|\bresponsable\b[^;]{0,240}?\b(?:violaci|vulneraci|incumplimiento|puesto (?:gravemente )?en riesgo)'
                  r'|\bexisti[óo]\s+(?:una\s+)?(?:violaci|vulneraci)'
                  r'|\bcorrespondiente a la\s+(?:\d+\s+)?violaci'
                  r'|\breconocimiento\b[^;]{0,240}?\b(?:violaci|vulneraci)', re.I)
NEG = re.compile(r'\bno existen pruebas|\bno corresponde|\bno ha sido (?:demostrado|probado|acreditado)|\bno ser[íi]a|\bno violar[íi]a|\b(?:no|ni)\s+(?:se\s+)?(?:viol[óo]|ha violado|han violado|es (?:internacionalmente )?responsable|puede atribuir|incumpli[óo]|se ha (?:demostrado|probado|acreditado|comprobado))', re.I)
LIST = re.compile(r'art[íi]culos?\s*:?\s+((?:\d{1,2}(?:\.\d{1,2})*(?:\.?\s?[a-h]\)?(?![a-z]))?(?:\s*literal\s+[a-h])?(?:\s*,?\s*\([^)]{0,90}\))?(?:\s*(?:,|;|\by\b|\be\b|así como|\bo\b))*\s*)+)', re.I)
OTHER = re.compile(r'^[\s,]*(?:(?:de|del|of)\s+(?:la\s+|the\s+)?(?:Convenci[óo]n\s+(?:Interamericana|de Bel|Bel[ée]m|sobre Desaparici|para Prevenir)|Inter-American Convention|Convention of Bel|Protocolo|Protocol|Estatuto|Reglamento|Carta|Charter|Declaraci[óo]n|Declaration|CIPST|CIDFP|IACPPT|IACFDP)|(?:de|del|of)\s+(?:la\s+|the\s+)?(?:CIPST|CIDFP|IACPPT|IACFDP))', re.I)
SAME = re.compile(r'^[\s,]*(?:de|del)\s+(?:la misma|el mismo|dicho|dicha|ese|esa|este|esta|del tratado|tratado|ese instrumento|dicho instrumento|la Convenci[óo]n)', re.I)
EQUAL = re.compile(r'discrimina|derecho a la igualdad|igualdad ante la ley', re.I)


def operative(t):
    v = [m.start() for m in VOTO.finditer(t) if m.start() > len(t) * 0.3]
    t = t[: v[0]] if v else t                       # separate opinions follow the judgment
    ms = list(START.finditer(t)) or list(DECL.finditer(t))
    a = ms[-1].start() if ms else None
    if a is None: return None
    m = END.search(t, a + 20)
    return t[a: m.start() if m else a + 20000]


def points(op):
    idx = [m.start() for m in POINT.finditer(op)]
    if not idx: return [op]
    return [op[i:j] for i, j in zip(idx, idx[1:] + [len(op)])]


def articles(clause):
    """Convention articles named in the clause, skipping lists that belong to other treaties."""
    out = []
    for m in LIST.finditer(clause):
        after = clause[m.end(): m.end() + 90]
        if OTHER.search(after): continue
        before = clause[max(0, m.start() - 4): m.start()]
        out += [int(n) for n, _ in re.findall(r'(?<![\d.])(\d{1,2})((?:\.\d{1,2})*)', re.sub(r'\([^)]*\)', ' ', m.group(1)))]
    # "los siguientes artículos de la Convención Americana ...: a) 4.1 (Derecho a la Vida) ..."
    if re.search(r'siguientes art[íi]culos', clause, re.I):
        for item in re.findall(r'\b[a-z]\)\s*([\d.,\sy]{1,40}?)\s*\(', clause):
            out += [int(n) for n in re.findall(r'(?<![\d.])(\d{1,2})', item)]
    return sorted({a for a in out if 1 <= a <= 26})


