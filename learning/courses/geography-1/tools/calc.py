"""Recompute every worked line of a chapter (geography-1, check "worked").

A worked line lives in a plain fenced block (``` with no language) and reads the way a person writes it:

    total = 45 min + 20 min + 10 min = 75 min
    low = 166 × 64% = 106 bpm
    lights out = 6:30 am − 8 h = 10:30 pm

The line is cut at " = " and " ≈ ". A first piece that begins with a letter is the line's label and is not compared. Every
other piece is computed and must agree with the one before it, to the decimals the second is printed with ("≈"
doubles the allowance). Units (min, g, mg, kg, lb, bpm, steps …) are dropped; "%" divides by 100; "1,700" is one
number. "$" and "°" are dropped, "^" is a power, "π" is pi and "cos(64°)" is worked in degrees. A line that holds a clock time ("6:30 am") is worked in minutes round a 24-hour day, exactly.
A line that has nothing to compare is reported as unchecked, so the coverage is visible.
"""
import math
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
    s = piece.split("←")[0].strip().replace("π", "3.14159265")
    s = re.sub(r"cos\(([\d.]+)°?\)", lambda m: f"({math.cos(math.radians(float(m.group(1)))):.10f})", s).replace("°", "")
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    if clock:
        s = CLOCK.sub(clock_minutes, s)
        s = re.sub(r"(\d+(?:\.\d+)?) h (\d+) min", r"(\1*60+\2)", s)
        s = re.sub(r"(\d+(?:\.\d+)?) h\b", r"(\1*60)", s)
        s = re.sub(r"(\d+(?:\.\d+)?) min\b", r"\1", s)
    s = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", s.replace("$", "")).replace("^", "**")
    for a, b in (("×", "*"), ("−", "-"), ("–", "-"), ("÷", "/")):
        s = s.replace(a, b)
    s = re.sub(r"[A-Za-z][A-Za-zø²³]*(?: [A-Za-z][A-Za-zø²³]*)*", " ", s)      # units and words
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
    if CLOCK.search(printed):
        return abs((computed - clock(printed) + 720) % 1440 - 720) < 1e-6
    shown = NUMBER.search(re.sub(r"(?<=\d),(?=\d{3}\b)", "", printed.replace("−", "-").replace("$", "")))
    if not shown:
        return False
    v = float(shown.group(0)) / (100 if "%" in printed else 1)
    return abs(computed - v) <= allowance(printed)
