"""Recompute every worked line of a chapter, and the camera arithmetic (photo-1). The line reader is bio-1's calc.py.

A worked line lives in a plain fenced block (``` with no language): `label = 4 × 25 = 100 cm ≈ 1 m`. It is cut at " = "
and " ≈ "; every piece is computed and must agree with the one before it, to the decimals printed. Units are dropped.

Camera settings are read from words: "1/60 s, f/2.8, ISO 100". Shutter times, f-numbers and ISO values must be marks
of the usual whole-stop scales. The marks are rounded (1/60 to 1/125 is called one stop), so stops are counted between
marks and must land within 0.1 of a whole number.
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
    one_in = re.fullmatch(r"1/(\d+)", printed)
    if one_in:
        return abs(computed - 1 / int(one_in.group(1))) < 1e-9
    if CLOCK.search(printed):
        return abs((computed - clock(printed) + 720) % 1440 - 720) < 1e-6
    shown = NUMBER.search(re.sub(r"(?<=\d),(?=\d{3}\b)", "", printed.replace("−", "-")))
    if not shown:
        return False
    v = float(shown.group(0)) / (100 if "%" in printed else 1)
    return abs(computed - v) <= allowance(printed)


TIMES = ["1/4000", "1/2000", "1/1000", "1/500", "1/250", "1/125", "1/60", "1/30", "1/15", "1/8", "1/4", "1/2", "1", "2", "4", "8"]
OPENINGS = ["1", "1.4", "2", "2.8", "4", "5.6", "8", "11", "16", "22"]          # each lets in half the light of the last
ISOS = [50, 100, 200, 400, 800, 1600, 3200, 6400, 12800]
SETTING = re.compile(r"(1/\d+|\d+) s,? f/([\d.]+),? ISO ([\d,]+)")
ROW = re.compile(r"^\|\s*(1/\d+|\d+) s\s*\|\s*f/([\d.]+)\s*\|\s*([\d,]+)\s*\|\s*([^|]+?)\s*\|", re.M)


def seconds(mark):
    top, _, under = mark.partition("/")
    return float(top) / float(under or 1)


def marks(settings):
    """'1/60 s, f/2.8, ISO 100' as places on the three scales, counted in stops of light."""
    m = settings if isinstance(settings, tuple) else SETTING.search(settings).groups()
    return TIMES.index(m[0]) - OPENINGS.index(m[1]) + ISOS.index(int(m[2].replace(",", "")))


def light(settings):
    """The true relative light, from the numbers themselves."""
    m = settings if isinstance(settings, tuple) else SETTING.search(settings).groups()
    return seconds(m[0]) * int(m[2].replace(",", "")) / float(m[1]) ** 2


def compare(first, second):
    """'the same', '1 stop brighter', '2 stops darker': the second beside the first."""
    n = marks(second) - marks(first)
    if abs(math.log2(light(second) / light(first)) - n) > 0.1:
        raise ValueError(f"{first} and {second} are not a whole number of stops apart")
    return "the same" if n == 0 else f"{abs(n)} stop{'s' if abs(n) > 1 else ''} {'brighter' if n > 0 else 'darker'}"


def table_rows(markdown):
    """Every table of settings: its first row is the start, and each other row says how it compares with it."""
    problems, n = [], 0
    for table in re.findall(r"(?:^\|.*\|[ \t]*\n)+", markdown + "\n", flags=re.M):
        rows = ROW.findall(table)
        for r in rows[1:]:
            n += 1
            got = compare(rows[0][:3], r[:3])
            if got != r[3]:
                problems.append(f"{' '.join(r[:3])} is {got}, printed {r[3]}")
    return n, problems


def stops(ratio):
    """How many doublings a ratio of light is."""
    return math.log2(ratio)


def slowest(focal):
    """The slowest whole-stop shutter mark that is at least as short as one over the focal length (24 mm: '1/30 s')."""
    return max((t for t in TIMES if seconds(t) <= 1 / focal + 1e-9), key=seconds) + " s"


def disc(opening, subject, behind):
    """How wide a point `behind` metres past the subject is smeared, measured at the subject, in the opening's unit."""
    return opening * behind / (subject + behind)


def size_ratio(near, far):
    """How many times taller the near one of two equal things looks."""
    return far / near


def shadow(height, sun):
    """The length of a shadow for the sun `sun` degrees up."""
    return height / math.tan(math.radians(sun))


def width(focal, distance):
    """How wide a view is at a distance, for a focal length given as on a 36 mm wide frame."""
    return 36 / focal * distance


NAMES = {"__builtins__": {}, "clock": clock, "stops": stops, "slowest": slowest, "disc": disc, "size_ratio": size_ratio, "shadow": shadow,
         "width": width, "compare": compare, "seconds": seconds, "round": round}


def compute(expression):
    """The value of a `check`, `compute` or `verify` expression."""
    return eval(expression, NAMES)
