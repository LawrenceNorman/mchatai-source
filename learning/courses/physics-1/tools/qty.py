"""Numbers with units for Learning Physics (physics-1): every number a chapter prints comes from here.

A unit's givens (`vars`) and the course's `constants` are measured quantities, written as a person would
write them ("0.15 m", "9.81 m/s^2"). Its `calc` list works new quantities from them, in order. Each calc
names the unit its answer is given in and how many figures it keeps. The working a chapter prints is made
from the same expression the code evaluates, so the arithmetic on the page is the arithmetic that was checked.

Rules the code enforces (check.py reports them):
- The answer's unit must have the dimensions of the expression (pint refuses a conversion that does not).
- A result keeps no more figures than the least precise measured quantity it rests on (one more when the
  calc says `guard`, for a step whose answer is used again). Exact numbers (a count, the 2 in ½gt²) are free.
- A later step uses an earlier result as printed (rounded), so every printed line comes out on a calculator.
"""
import ast
import decimal
import math
import re

import pint

U = pint.UnitRegistry()
Q = U.Quantity

SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
SUP_LETTERS = {"n": "ⁿ"}
MINUS = "−"


def pretty_unit(unit):
    """'m/s^2' → 'm/s²', 'kg*m/s' → 'kg·m/s', 'deg' → '°'."""
    if not unit:
        return ""
    whole = {"year": "years", "day": "days", "hour": "hours", "minute": "minutes", "1/min": "a minute", "1/s": "a second",
             "month": "months", "light_year": "light-years", "us/day": "μs a day", "ns/day": "ns a day"}
    if unit in whole:
        return whole[unit]
    for long, short in (("kW*h", "kWh"), ("mA*h", "mAh"), ("W*h", "Wh")):
        unit = unit.replace(long, short)
    text = unit.replace("delta_deg", "deg").replace("deg", "°").replace("*", "·").replace("year", "yr")
    text = text.replace("ohm", "Ω")
    text = re.sub(r"(?<![A-Za-z])u(?=[A-Za-zΩ])", "μ", text)          # uT → μT, us → μs
    return re.sub(r"\^(-?\d+)", lambda m: m.group(1).translate(SUP), text)


def joined(number, unit):
    """A number and its unit as printed: '0.15 m', '30°', '12' (no unit)."""
    shown = pretty_unit(unit)
    if not shown:
        return number
    if number == "1" and shown in ("years", "days", "hours", "minutes", "months", "light-years"):
        shown = shown[:-1]          # 1 year, not 1 years
    return number + ("" if shown == "°" else " ") + shown


def count_sig(text):
    """Significant figures of a number as written. Trailing zeros of a whole number count (write 1.5e3 or
    give `sig` when they do not)."""
    mantissa = text.lower().lstrip("+-−").split("e")[0].replace(",", "")
    digits = mantissa.replace(".", "").lstrip("0")
    return max(1, len(digits))


def round_half_up(x, ndigits):
    """Round as a calculator does: 2.25 → 2.3 (Python's round() gives 2.2)."""
    step = decimal.Decimal(1).scaleb(-ndigits)
    return float(decimal.Decimal(repr(x)).quantize(step, rounding=decimal.ROUND_HALF_UP))


def fmt_number(x, sig):
    """x to `sig` significant figures, as printed: plain from 0.001 to under 100,000, else a × 10ⁿ."""
    if x == 0:
        return "0"
    sign = MINUS if x < 0 else ""
    # drop float noise before rounding: 0.145 × 3000 is stored as 434.99999999999994 and must round as 435
    x = float(f"{abs(x):.12g}")
    e = math.floor(math.log10(x))
    # rounding can carry into the next power of ten (9.96 → 10.0)
    r = round_half_up(x, sig - 1 - e)
    if r != 0:
        e = math.floor(math.log10(r))
    if -3 <= e < 5:
        decimals = max(0, sig - 1 - e)
        r = round_half_up(x, sig - 1 - e)
        text = f"{r:.{decimals}f}"
        if decimals == 0:
            whole = int(round(r))
            text = f"{whole:,}" if whole >= 10000 else str(whole)
        return sign + text
    mant = round_half_up(x / 10 ** e, sig - 1)
    if mant >= 10:
        mant /= 10
        e += 1
    return f"{sign}{mant:.{sig - 1}f} × 10{str(e).translate(SUP)}"


def number_value(text):
    """The float a printed number stands for: '3.8 × 10¹²' → 3.8e12, '−2.5' → -2.5, '12,000' → 12000."""
    back = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
    t = text.replace(MINUS, "-").replace(",", "")
    if "×" in t:
        mant, power = t.split("×")
        return float(mant) * 10 ** int(power.strip()[2:].translate(back))
    return float(t)


class Value:
    """A quantity as the book prints it: the number shown, its unit, its figures, and what it rests on."""

    def __init__(self, name, q, shown, unit, sig, sym, exact=False, rests_on=(), kind="given"):
        self.name, self.q, self.shown, self.unit, self.sig = name, q, shown, unit, sig
        self.sym, self.exact, self.rests_on, self.kind = sym, exact, set(rests_on), kind

    @property
    def text(self):
        return joined(self.shown, self.unit)


def parse_given(name, spec, kind="given"):
    """'0.15 m' or {"v": "0.15 m", "sym": "d", "sig": 2, "exact": false} → Value."""
    if isinstance(spec, str):
        spec = {"v": spec}
    raw = spec["v"].strip()
    m = re.match(r"^([-+−]?[\d.,]+(?:e[-+]?\d+)?)\s*(.*)$", raw)
    if not m:
        raise ValueError(f"{name}: cannot read the number in {raw!r}")
    num, unit = m.group(1), m.group(2).strip()
    x = float(num.replace("−", "-").replace(",", ""))
    sig = spec.get("sig") or count_sig(num)
    q = Q(x, unit) if unit else Q(x)
    # a given prints as it was written (12 stays 12 even when it is good to one figure)
    if spec.get("shown"):
        shown = spec["shown"]
    elif "e" in num.lower():
        shown = fmt_number(x, count_sig(num))
    else:
        plain = num.replace(",", "").replace("−", "-")
        whole = plain.lstrip("-").split(".")[0]
        shown = (f"{int(float(plain)):,}" if "." not in plain and len(whole) >= 5 else plain).replace("-", MINUS)
    exact = bool(spec.get("exact"))
    return Value(name, q, shown, unit, sig, spec.get("sym", name), exact,
                 rests_on=() if exact else {name}, kind=kind)


# ── the expression: evaluated by code, printed from the same tree ─────────────

FUNCS = {"sqrt", "sin", "cos", "tan", "asin", "acos", "atan", "abs"}
PREC = {ast.Add: 1, ast.Sub: 1, ast.Mult: 2, ast.Div: 2, ast.Pow: 4}


def _angle(q):
    if isinstance(q, pint.Quantity):
        return q.to("radian").magnitude
    return float(q)


def evaluate(node, env):
    if isinstance(node, ast.Expression):
        return evaluate(node.body, env)
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        if node.id == "pi":
            return math.pi
        return env[node.id].q
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -evaluate(node.operand, env)
    if isinstance(node, ast.BinOp):
        a, b = evaluate(node.left, env), evaluate(node.right, env)
        op = type(node.op)
        if op is ast.Add:
            return a + b
        if op is ast.Sub:
            return a - b
        if op is ast.Mult:
            return a * b
        if op is ast.Div:
            return a / b
        if op is ast.Pow:
            return a ** b
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCS:
        x = evaluate(node.args[0], env)
        f = node.func.id
        if f == "sqrt":
            return x ** 0.5
        if f == "abs":
            return abs(x)
        if f in ("sin", "cos", "tan"):
            return getattr(math, f)(_angle(x))
        # inverse functions answer in degrees
        x = x.to("dimensionless").magnitude if isinstance(x, pint.Quantity) else x
        return Q(math.degrees(getattr(math, f)(x)), "degree")
    raise ValueError(f"not allowed in a calc: {ast.dump(node)}")


def names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and n.id != "pi"} - FUNCS


def _bracketed(text):
    """True when one pair of brackets encloses the whole text, as in (6.371 × 10⁶ m)."""
    if not (text.startswith("(") and text.endswith(")")):
        return False
    depth = 0
    for i, ch in enumerate(text):
        depth += ch == "("
        depth -= ch == ")"
        if depth == 0 and i < len(text) - 1:
            return False
    return True


def _wrap(text, need):
    return f"({text})" if need and not _bracketed(text) else text


def _is_third(node):
    return (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)
            and isinstance(node.left, ast.Constant) and isinstance(node.right, ast.Constant)
            and node.left.value == 1 and node.right.value == 3)


def _is_half(node):
    return (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)
            and isinstance(node.left, ast.Constant) and node.left.value == 1
            and isinstance(node.right, ast.Constant) and node.right.value == 2)


def render(node, env, mode):
    """mode 'sym': 2d/g with the symbols; 'num': 2 × 0.15 m ÷ 9.81 m/s² with the printed values.
    Returns (text, precedence, starts_with_digit, has_unit)."""
    if isinstance(node, ast.Expression):
        return render(node.body, env, mode)
    if _is_half(node):
        return "½", 5, True, False
    if isinstance(node, ast.Constant):
        v = node.value
        text = str(int(v)) if float(v).is_integer() else str(v)
        return text, 5, True, False
    if isinstance(node, ast.Name):
        if node.id == "pi":
            return "π", 5, False, False
        val = env[node.id]
        if mode == "sym":
            return val.sym, 5, False, False
        has_unit = bool(pretty_unit(val.unit)) and pretty_unit(val.unit) != "°"
        text = val.text
        wrap = text.startswith(MINUS) or "×" in text
        return (f"({text})" if wrap else text), (5 if not has_unit else 3), True, has_unit
    if isinstance(node, ast.UnaryOp):
        t, p, _, u = render(node.operand, env, mode)
        return MINUS + _wrap(t, p < 3), 3, False, u
    if isinstance(node, ast.Call):
        f = node.func.id
        t, p, d, u = render(node.args[0], env, mode)
        if f == "sqrt":
            return f"√({t})", 5, False, False
        if f == "abs":
            return f"|{t}|", 5, False, u
        name = {"asin": "sin⁻¹", "acos": "cos⁻¹", "atan": "tan⁻¹"}.get(f, f)
        if mode == "sym" and p == 5 and f in ("sin", "cos", "tan"):
            return f"{name} {t}", 4, False, False
        return f"{name}({t})", 5, False, False
    if isinstance(node, ast.BinOp):
        op = type(node.op)
        prec = PREC[op]
        lt, lp, ld, lu = render(node.left, env, mode)
        rt, rp, rd, ru = render(node.right, env, mode)
        if op is ast.Pow:
            if _is_third(node.right):
                inner = lt[1:-1] if _bracketed(lt) else lt
                return f"∛({inner})", 5, False, False
            # a half raised to a power reads (1/2)ⁿ, as the text writes it
            base = "(1/2)" if _is_half(node.left) else None
            if isinstance(node.right, ast.Constant) and float(node.right.value).is_integer():
                power = str(int(node.right.value)).translate(SUP)
                return (base or _wrap(lt, lp < 5 or lu)) + power, 4, False, False
            if isinstance(node.right, ast.Name):
                # a count used as a power: n as ⁿ, and its printed value as a superscript when it is whole (3.0 half-lives)
                if mode == "sym" and rt in SUP_LETTERS:
                    return (base or _wrap(lt, lp < 5)) + SUP_LETTERS[rt], 4, False, False
                if mode == "num" and not ru:
                    try:
                        whole = float(rt.replace(",", ""))
                    except ValueError:
                        whole = None
                    if whole is not None and whole.is_integer():
                        return (base or _wrap(lt, lp < 5)) + str(int(whole)).translate(SUP), 4, False, False
            return f"{base or _wrap(lt, lp < 5)}^{_wrap(rt, rp < 5)}", 4, False, False
        if op in (ast.Add, ast.Sub):
            sign = " + " if op is ast.Add else f" {MINUS} "
            return lt + sign + _wrap(rt, rp <= 1), 1, ld, lu or ru
        if op is ast.Mult:
            left = _wrap(lt, lp < 2)
            right_div = isinstance(node.right, ast.BinOp) and isinstance(node.right.op, ast.Div) and not _is_half(node.right)
            right = _wrap(rt, rp < 2 or right_div)
            if mode == "sym" and not rd:
                gap = " " if right.startswith(("sin", "cos", "tan")) else ""
                return left + gap + right, 2, ld, False
            return f"{left} × {right}", 2, ld, lu or ru
        if op is ast.Div:
            left = _wrap(lt, lp < 2)
            right = _wrap(rt, rp <= 2)
            if mode == "sym":
                return f"{left}/{right}", 2, ld, False
            return f"{left} ÷ {right}", 2, ld, lu or ru
    raise ValueError(f"cannot print {ast.dump(node)}")


class Calc:
    """One unit's numbers: constants, givens and the calc list, worked in order."""

    def __init__(self, constants, givens, calcs, where=""):
        self.env = {}
        self.where = where
        self.problems = []
        self.lines = {}          # name → the printed working line
        for name, spec in constants.items():
            self.env[name] = parse_given(name, spec, kind="constant")
        for name, spec in givens.items():
            if name in self.env:
                self.problems.append(f"{where}: given '{name}' hides a constant of the same name")
            self.env[name] = parse_given(name, spec)
        for spec in calcs:
            self.work(spec)

    def work(self, spec):
        name = spec["let"]
        where = f"{self.where} calc {name}"
        if name in self.env:
            self.problems.append(f"{where}: the name is used twice")
            return
        try:
            tree = ast.parse(spec["be"], mode="eval")
            missing = names_in(tree) - set(self.env)
            if missing:
                self.problems.append(f"{where}: unknown {sorted(missing)}")
                return
            raw = evaluate(tree, self.env)
            unit = spec.get("unit", "")
            q = raw if isinstance(raw, pint.Quantity) else Q(raw)
            try:
                q = q.to(unit) if unit else q.to("dimensionless")
            except pint.DimensionalityError:
                self.problems.append(f"{where}: comes out in {q.units:~P}, not {unit or 'a pure number'}")
                return
            x = float(q.magnitude)
            sig = spec["sig"]
            shown = fmt_number(x, sig)
            rounded = number_value(shown)
            rests_on = set()
            for n in names_in(tree):
                rests_on |= self.env[n].rests_on
            value = Value(name, Q(rounded, unit) if unit else Q(rounded), shown, unit, sig,
                          spec.get("sym", name), exact=bool(spec.get("exact")), rests_on=rests_on, kind="calc")
            # figures: no more than the least precise measured quantity it rests on (+1 for a guard step)
            measured = [self.env[n] for n in rests_on if not self.env[n].exact]
            if measured and not spec.get("exact"):
                least = min(v.sig for v in measured)
                allowed = least + (1 if spec.get("guard") else 0)
                if sig > allowed:
                    weakest = min(measured, key=lambda v: v.sig)
                    self.problems.append(
                        f"{where}: keeps {sig} figures; {weakest.name} ({weakest.text}) has only {least}")
                # `cancels`: a difference of two nearly equal numbers, which loses its leading figures honestly
                if sig < least - 1 and not spec.get("cancels"):
                    self.problems.append(f"{where}: keeps {sig} figures where its data allow {least}: too rough")
            self.env[name] = value
            sym = value.sym
            symbolic = render(tree, self.env, "sym")[0]
            numeric = render(tree, self.env, "num")[0]
            parts = [sym]
            if not isinstance(tree.body, ast.Name) and spec.get("symbolic", True):
                parts.append(symbolic)
            if numeric != symbolic and numeric != value.text:
                parts.append(numeric)
            parts.append(value.text)
            self.lines[name] = " = ".join(parts)
        except (SyntaxError, ValueError, ZeroDivisionError, TypeError, pint.errors.PintError) as error:
            self.problems.append(f"{where}: {error}")

    def text(self, name, how=""):
        v = self.env[name]
        if how == "n":
            return v.shown
        if how == "u":
            return pretty_unit(v.unit)
        if how == "sym":
            return v.sym
        if how == "line":
            return self.lines.get(name, v.text)
        return v.text

    def slip(self, expr, key):
        """A wrong answer, worked as a learner slips: on the printed numbers alone, with no units to catch it
        (54 km/h × 3.6 = 194.4, written "190 m/s"). Printed in the key's unit and figures."""
        tree = ast.parse(expr, mode="eval")
        bare = {n: Value(n, number_value(v.shown), v.shown, "", v.sig, v.sym) for n, v in self.env.items()}
        x = evaluate(tree, bare)
        x = float(x.magnitude) if hasattr(x, "magnitude") else float(x)
        k = self.env[key]
        return joined(fmt_number(x, k.sig), k.unit)


PLACE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*(?:\|\s*(\w+)\s*)?\}\}")


def fill(text, calc, where=""):
    """Replace {{name}}, {{name|n}}, {{name|u}}, {{name|sym}}, {{name|line}} with what the code worked."""
    def one(m):
        name, how = m.group(1), m.group(2) or ""
        if name not in calc.env:
            calc.problems.append(f"{where}: {{{{{name}}}}} names nothing")
            return m.group(0)
        return calc.text(name, how)
    return PLACE.sub(one, text)
