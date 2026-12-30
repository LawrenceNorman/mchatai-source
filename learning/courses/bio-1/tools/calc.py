"""Recompute every worked line of a chapter (bio-1, check "worked"). Grown from body-1/tools/calc.py; genes and crosses added.

A worked line lives in a plain fenced block (``` with no language) and reads the way a person writes it:

    total = 45 min + 20 min + 10 min = 75 min
    low = 166 × 64% = 106 bpm
    lights out = 6:30 am − 8 h = 10:30 pm

The line is cut at " = " and " ≈ ". A first piece that begins with a letter is the line's label and is not compared. Every
other piece is computed and must agree with the one before it, to the decimals the second is printed with ("≈"
doubles the allowance). Units (min, g, mg, kg, lb, bpm, steps …) are dropped; "%" divides by 100; "1,700" is one
number. A line that holds a clock time ("6:30 am") is worked in minutes round a 24-hour day, exactly.
A line that has nothing to compare is reported as unchecked, so the coverage is visible.
"""
import re

FENCE = re.compile(r"^```([A-Za-z]*)[ \t]*\n(.*?)^```[ \t]*$", re.M | re.S)
SPLIT = re.compile(r"\s+(=|≈)\s+")
CLOCK = re.compile(r"\b(\d{1,2}):(\d\d) (am|pm)\b")
NUMBER = re.compile(r"-?\d+(?:\.(\d+))?")


def calc_blocks(markdown):
    return [body for lang, body in FENCE.findall(markdown) if lang == ""]


def clock_minutes(match):
    h, m, half = int(match.group(1)) % 12, int(match.group(2)), match.group(3)
    return str((h + (12 if half == "pm" else 0)) * 60 + m)


def to_python(piece, clock=False):
    s = piece.split("←")[0].strip()
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    if clock:
        s = CLOCK.sub(clock_minutes, s)
        s = re.sub(r"(\d+(?:\.\d+)?) h (\d+) min", r"(\1*60+\2)", s)
        s = re.sub(r"(\d+(?:\.\d+)?) h\b", r"(\1*60)", s)
    s = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", s)
    for a, b in (("^", "**"), ("×", "*"), ("−", "-"), ("–", "-"), ("÷", "/")):
        s = s.replace(a, b)
    s = re.sub(r"[A-Za-zµ][A-Za-zµ²]*(?: [A-Za-zµ][A-Za-zµ²]*)*", " ", s)      # units and words
    return s.strip()


def value(piece, clock=False):
    s = to_python(piece, clock)
    if not re.search(r"\d", s) or not re.fullmatch(r"[\d.\s()+*/-]+", s):
        return None
    try:
        return float(eval(s, {"__builtins__": {}}))
    except Exception:
        return None


def allowance(piece):
    """Half of the last decimal the printed number shows."""
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", piece.split("←")[0])
    m = NUMBER.search(text)
    places = len(m.group(1) or "") if m else 0
    step = 0.5 * 10 ** -places
    return (step / 100 if "%" in piece else step) + 1e-9


def is_literal(piece):
    return not re.search(r"[×÷+*/−(^]", piece.split("←")[0].strip().lstrip("−"))


class Calc:
    def __init__(self):
        self.checked, self.unchecked, self.problems = 0, [], []

    def line(self, text, where=""):
        if "=" not in text and "≈" not in text:
            return
        parts = SPLIT.split(text.strip())
        pieces, seps = parts[0::2], parts[1::2]
        clock = bool(CLOCK.search(text))
        if re.match(r"[A-Za-z]", pieces[0]) or value(pieces[0], clock) is None:
            pieces, seps = pieces[1:], seps[1:]
        done = False
        for i in range(1, len(pieces)):
            a, b = value(pieces[i - 1], clock), value(pieces[i], clock)
            if a is None or b is None:
                continue
            if clock:
                ok = abs((a - b) % 1440) < 1e-6 or abs((a - b) % 1440 - 1440) < 1e-6
            else:
                allow = allowance(pieces[i]) if is_literal(pieces[i]) else 1e-6 * max(1, abs(a))
                ok = abs(a - b) <= allow * (2 if seps[i - 1] == "≈" else 1)
            done = True
            if not ok:
                self.problems.append(f"{where}: '{pieces[i-1].strip()}' is {a:.6g}, not '{pieces[i].strip()}' ({b:.6g})")
        if done:
            self.checked += 1
        else:
            self.unchecked.append(f"{where}: {text.strip()}")

    def markdown(self, text, where=""):
        for n, body in enumerate(calc_blocks(text), 1):
            for row in body.splitlines():
                self.line(row, f"{where} block {n}")


def clock(text):
    """'10:30 pm' as minutes past midnight, for a `check` or `compute` expression."""
    return int(clock_minutes(CLOCK.search(text)))


def matches(computed, printed):
    """Does a computed value agree with an answer as printed? A clock answer is compared in minutes round the day."""
    if isinstance(computed, str):
        return computed == printed
    one_in = re.fullmatch(r"1 in (\d+)", printed)
    if one_in:
        return abs(computed - 1 / int(one_in.group(1))) < 1e-9
    if CLOCK.search(printed):
        return abs((computed - clock(printed) + 720) % 1440 - 720) < 1e-6
    shown = NUMBER.search(re.sub(r"(?<=\d),(?=\d{3}\b)", "", printed.replace("−", "-")))
    if not shown:
        return False
    v = float(shown.group(0)) / (100 if "%" in printed else 1)
    return abs(computed - v) <= allowance(printed)


# Genes. The whole standard genetic code, in the usual order of the bases U, C, A, G.
BASES = "UCAG"
ONE = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
THREE = dict(zip("FLSYCWPHQRIMTNKVADEG*", "Phe Leu Ser Tyr Cys Trp Pro His Gln Arg Ile Met Thr Asn Lys Val Ala Asp Glu Gly stop".split()))
CODE = {a + b + c: THREE[ONE[16 * i + 4 * j + k]] for i, a in enumerate(BASES) for j, b in enumerate(BASES) for k, c in enumerate(BASES)}


def copy(dna):
    """The message copied from a strand of DNA, letter for letter: 'TAC ACA' gives 'AUG UGU'."""
    return "".join({"A": "U", "T": "A", "U": "A", "C": "G", "G": "C", " ": " "}[x] for x in dna)


def codon(three):
    return CODE[three]


def protein(message):
    """The chain read from the first AUG to a stop: 'Met-Cys-stop'."""
    letters = message.replace(" ", "")
    start, chain = letters.index("AUG"), []
    for i in range(start, len(letters) - 2, 3):
        chain.append(CODE[letters[i:i + 3]])
        if chain[-1] == "stop":
            break
    return "-".join(chain)


def boxes(one, other):
    """The four boxes of a cross: boxes('AO', 'BO') gives AB, AO, BO, OO, letters in order."""
    return ["".join(sorted(a + b)) for a in one for b in other]


def cross(one, other, wanted):
    """The share of the four boxes for which wanted(box) is true."""
    got = [bool(wanted(b)) for b in boxes(one, other)]
    return sum(got) / len(got)


NAMES = {"__builtins__": {}, "clock": clock, "copy": copy, "codon": codon, "protein": protein, "cross": cross}


def compute(expression):
    """The value of a `check`, `compute` or `verify` expression."""
    return eval(expression, NAMES)
