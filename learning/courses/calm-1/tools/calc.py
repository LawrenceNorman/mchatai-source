"""Recompute every worked line of a chapter (check "worked"), and the helpers a `check` or `compute` expression may call.

A worked line lives in a plain fenced block (``` with no language) and reads the way a person writes it:

    total = 45 min + 20 min + 10 min = 75 min
    low = 166 × 64% = 106 bpm
    lights out = 6:30 am − 8 h = 10:30 pm

The line is cut at " = " and " ≈ ". A first piece that begins with a letter is the line's label and is not compared. Every
other piece is computed and must agree with the one before it, to the decimals the second is printed with ("≈"
doubles the allowance). Units (min, g, mg, kg, lb, bpm, steps …) are dropped; "%" divides by 100; "1,700" is one
number. "$" is dropped and "^" is a power. A line that holds a clock time ("6:30 am") is worked in minutes round a 24-hour day, exactly.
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
    s = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", s.replace("$", "")).replace("^", "**")
    for a, b in (("×", "*"), ("−", "-"), ("–", "-"), ("÷", "/")):
        s = s.replace(a, b)
    s = re.sub(r"[A-Za-z][A-Za-z²]*(?: [A-Za-z][A-Za-z²]*)*", " ", s)      # units and words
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


# ---- helpers for `check` and `compute` expressions (answers and quiz keys) ----

def pmt(principal, yearly_rate, months):
    """The level monthly payment that clears a loan: pmt(24000, 0.07, 60)."""
    r = yearly_rate / 12
    return principal / months if r == 0 else principal * r / (1 - (1 + r) ** -months)


def months_to_clear(balance, yearly_rate, payment):
    """How many monthly payments clear a balance, interest added each month before the payment."""
    r, n = yearly_rate / 12, 0
    while balance > 0.005:
        interest = balance * r
        if payment <= interest:
            raise ValueError("the payment never clears the balance")
        balance, n = balance + interest - payment, n + 1
        if n > 1200:
            raise ValueError("more than a hundred years")
    return n


def interest_paid(balance, yearly_rate, payment):
    """Total interest paid while a fixed monthly payment clears a balance."""
    r, total = yearly_rate / 12, 0.0
    while balance > 0.005:
        interest = balance * r
        total += interest
        balance = balance + interest - min(payment, balance + interest)
    return total


def grow(amount, yearly_rate, years, times=1):
    """A sum left to compound: grow(1000, 0.05, 10), or monthly with times=12."""
    return amount * (1 + yearly_rate / times) ** (years * times)


def saved(deposit, yearly_rate, years, times=12):
    """A deposit made at the end of every period, compounding: saved(200, 0.05, 30)."""
    r, n = yearly_rate / times, years * times
    return deposit * n if r == 0 else deposit * ((1 + r) ** n - 1) / r


def bracket_tax(income, brackets):
    """Tax worked bracket by bracket: brackets is [[top of bracket or None, rate], ...] from the lowest up."""
    tax, low = 0.0, 0.0
    for top, rate in brackets:
        if top is None or income <= top:
            return tax + (income - low) * rate
        tax, low = tax + (top - low) * rate, top
    return tax


def days_between(first, second):
    """Days from one date to another, each 'YYYY-MM-DD'."""
    import datetime
    return (datetime.date.fromisoformat(second) - datetime.date.fromisoformat(first)).days


def helpers():
    """Everything an expression may name. A book's own functions live in tools/extra.py (optional), each with a test."""
    import math
    out = {"clock": clock, "pmt": pmt, "months_to_clear": months_to_clear, "interest_paid": interest_paid, "grow": grow,
           "saved": saved, "bracket_tax": bracket_tax, "days_between": days_between, "round": round, "min": min, "max": max,
           "abs": abs, "sum": sum, "ceil": math.ceil, "floor": math.floor, "sqrt": math.sqrt, "pi": math.pi}
    try:
        import extra
        out.update({k: v for k, v in vars(extra).items() if callable(v) and not k.startswith("_")})
    except ImportError:
        pass
    return out
