#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pint==0.24.4"]
# ///
"""Learning Physics, Book 1, as a listening edition: the inputs for the Library's audiobook builder.

    uv run learning/courses/physics-1/tools/audiobook.py ~/mystuff/mchatai-library/learning-physics-1-en
    uv run learning/courses/physics-1/tools/audiobook.py DIR --check     # what the voice is given; fails on a symbol

Writes DIR/source/rows.json (one row a sentence) and DIR/source/book.json (the builder's config: Easton on local
Ollama, never a paid voice: tts.envFile is /dev/null). Then, from mchatai_macOS/scripts/library, holding
learning/tools/.cache/reader.lock (one local-model run at a time):

    python3 build_dual_audiobook.py DIR/source/book.json --out DIR --plan
    python3 build_dual_audiobook.py DIR/source/book.json --out DIR --jobs 1
    python3 make_cover.py DIR/source/book.json --out DIR
    ~/mystuff/mchatai-library/.bookmaker-venv/bin/python verify_audiobook.py DIR/source/book.json --out DIR --engine local

Why a listening edition and not the chapter read aloud. The page says "v = √(μₛgr) = √(0.80 × 9.81 m/s² × 50 m)
= 20 m/s" and draws the forces; a listener has neither the symbols nor the drawing. So the chapter is written
again for the ear, from course.json, with nothing new in it:
- A worked line is said as its rule in words, then its answer: "The normal force is the mass times g: 5.0 kilograms
  times 9.81 metres per second squared, which comes to 49 newtons." The numbers in between are said only when they
  are short (two operations, no roots or powers); otherwise the rule and the answer are enough to follow.
  The rule's words come from the unit's `hear` table (symbol → spoken name); a symbol with no name is said as its
  letters ("F n"), and --check lists it.
- Every unit is a word ("m/s²" is metres per second squared) and a power of ten is said ("ten to the sixth").
- A formula in the prose is said in words: "v²/r" is "v squared over r", "μₛ" is "mu s", "Δx" "the change in x".
- A drawing is described: its caption, which the book writes as a description, after "Picture it."
- A table is a sentence a row. The prediction is read with its four choices and a moment to choose. Your turn is
  read with its answers after.
- The quiz, the seven day cards and the full working stay in the book; each unit's last line says so.
The numbers are the code's printed values (qty.Calc), the same as the page.
"""
import argparse
import ast
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build   # noqa: E402
import qty     # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
COURSE_DIR = HERE.parent
LIBRARY_TOOLS = COURSE_DIR.parents[3] / "mchatai_macOS" / "scripts" / "library"
FONTS = LIBRARY_TOOLS / "fonts"
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty").split()
NUMBERS = [""] + [str(n) for n in range(1, 41)]
PARTS = [""] + WORDS[1:] + [f"twenty-{w}" for w in WORDS[1:10]]
LETTERS = "ABCD"
TENS = "zero ten twenty thirty forty fifty sixty seventy eighty ninety".split()


def number_words(n):
    """Unit numbers run to 39 across the three books."""
    return WORDS[n] if n <= 20 else TENS[n // 10] + (f"-{WORDS[n % 10]}" if n % 10 else "")

# ── units ────────────────────────────────────────────────────────────────────
# printed symbol → (singular, plural). Singular only after a bare "1".
UNIT_WORDS = {
    "N·m²/kg²": ("newton metre squared per kilogram squared", "newton metres squared per kilogram squared"),
    "kg·m/s": ("kilogram metre per second", "kilogram metres per second"),
    "kg/m³": ("kilogram per cubic metre", "kilograms per cubic metre"),
    "m/s²": ("metre per second squared", "metres per second squared"),
    "km/s": ("kilometre a second", "kilometres a second"),
    "km/h": ("kilometre an hour", "kilometres an hour"),
    "L/day": ("litre a day", "litres a day"),
    "m/km": ("metres in a kilometre", "metres in a kilometre"),
    "s/min": ("seconds in a minute", "seconds in a minute"),
    "min/h": ("minutes in an hour", "minutes in an hour"),
    "s/h": ("seconds in an hour", "seconds in an hour"),
    "h/day": ("hours in a day", "hours in a day"),
    "m/s": ("metre per second", "metres per second"),
    "N·m": ("newton metre", "newton metres"),
    "N·s": ("newton second", "newton seconds"),
    "cm²": ("square centimetre", "square centimetres"),
    "cm³": ("cubic centimetre", "cubic centimetres"),
    "m²": ("square metre", "square metres"),
    "m³": ("cubic metre", "cubic metres"),
    "kPa": ("kilopascal", "kilopascals"),
    "Pa": ("pascal", "pascals"),
    "Hz": ("hertz", "hertz"),
    "mph": ("mile an hour", "miles an hour"),
    "hp": ("horsepower", "horsepower"),
    "μm": ("micrometre", "micrometres"),
    "mm": ("millimetre", "millimetres"),
    "cm": ("centimetre", "centimetres"),
    "km": ("kilometre", "kilometres"),
    "kg": ("kilogram", "kilograms"),
    "min": ("minute", "minutes"),
    "m": ("metre", "metres"),
    "s": ("second", "seconds"),
    "h": ("hour", "hours"),
    "g": ("gram", "grams"),
    "N": ("newton", "newtons"),
    "J": ("joule", "joules"),
    "W": ("watt", "watts"),
    "L": ("litre", "litres"),
    # Books 2 and 3
    "W/(m²·K⁴)": ("watt per square metre per kelvin to the fourth", "watts per square metre per kelvin to the fourth"),
    "N·m²/C²": ("newton metre squared per coulomb squared", "newton metres squared per coulomb squared"),
    "J/(kg·K)": ("joule per kilogram per kelvin", "joules per kilogram per kelvin"),
    "W/(m·K)": ("watt per metre per kelvin", "watts per metre per kelvin"),
    "1/(kWh)": ("per kilowatt-hour", "per kilowatt-hour"),
    "μs a day": ("microsecond a day", "microseconds a day"),
    "ns a day": ("nanosecond a day", "nanoseconds a day"),
    "kW/m²": ("kilowatt per square metre", "kilowatts per square metre"),
    "MJ/kg": ("megajoule per kilogram", "megajoules per kilogram"),
    "kJ/kg": ("kilojoule per kilogram", "kilojoules per kilogram"),
    "W/m²": ("watt per square metre", "watts per square metre"),
    "N/A²": ("newton per amp squared", "newtons per amp squared"),
    "eV·nm": ("electronvolt nanometre", "electronvolt nanometres"),
    "J/kg": ("joule per kilogram", "joules per kilogram"),
    "kg/s": ("kilogram a second", "kilograms a second"),
    "T·m²": ("tesla square metre", "tesla square metres"),
    "J/K": ("joule per kelvin", "joules per kelvin"),
    "1/K": ("per kelvin", "per kelvin"),
    "J·s": ("joule second", "joule seconds"),
    "Ω·m": ("ohm metre", "ohm metres"),
    "A·h": ("amp-hour", "amp-hours"),
    "GBq": ("gigabecquerel", "gigabecquerels"),
    "MBq": ("megabecquerel", "megabecquerels"),
    "MeV": ("million electronvolts", "million electronvolts"),
    "GHz": ("gigahertz", "gigahertz"),
    "MHz": ("megahertz", "megahertz"),
    "THz": ("terahertz", "terahertz"),
    "kWh": ("kilowatt-hour", "kilowatt-hours"),
    "mAh": ("milliamp-hour", "milliamp-hours"),
    "mm²": ("square millimetre", "square millimetres"),
    "°C": ("degree Celsius", "degrees Celsius"),
    "Bq": ("becquerel", "becquerels"),
    "GW": ("gigawatt", "gigawatts"),
    "MW": ("megawatt", "megawatts"),
    "kW": ("kilowatt", "kilowatts"),
    "mW": ("milliwatt", "milliwatts"),
    "Wh": ("watt-hour", "watt-hours"),
    "kV": ("kilovolt", "kilovolts"),
    "mV": ("millivolt", "millivolts"),
    "mA": ("milliamp", "milliamps"),
    "mL": ("millilitre", "millilitres"),
    "mg": ("milligram", "milligrams"),
    "ms": ("millisecond", "milliseconds"),
    "μs": ("microsecond", "microseconds"),
    "ns": ("nanosecond", "nanoseconds"),
    "nm": ("nanometre", "nanometres"),
    "fm": ("femtometre", "femtometres"),
    "nC": ("nanocoulomb", "nanocoulombs"),
    "μC": ("microcoulomb", "microcoulombs"),
    "μT": ("microtesla", "microtesla"),
    "eV": ("electronvolt", "electronvolts"),
    "Ω": ("ohm", "ohms"),
    "V": ("volt", "volts"),
    "A": ("amp", "amps"),
    "C": ("coulomb", "coulombs"),
    "K": ("kelvin", "kelvin"),
    "T": ("tesla", "tesla"),
    "u": ("atomic mass unit", "atomic mass units"),
}
UNIT_ALT = "|".join(re.escape(u) for u in sorted(UNIT_WORDS, key=len, reverse=True))
SUPER = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
ORDINAL = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh", 8: "eighth",
           9: "ninth", 10: "tenth", 11: "eleventh", 12: "twelfth", 13: "thirteenth"}
NUM = r"[−-]?\d[\d,]*(?:\.\d+)?"
QUANTITY = re.compile(rf"(?<![\w.])({NUM})(?:\s?×\s?10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+))?(?:\s({UNIT_ALT})(?![\w²³]))?")
DEGREES = re.compile(rf"({NUM})°")


def ordinal_words(n):
    """1 → first, 21 → twenty-first, 34 → thirty-fourth (powers of ten run past forty in Book 3)."""
    if n in ORDINAL:
        return ORDINAL[n]
    if n < 20:
        return {14: "fourteenth", 15: "fifteenth", 16: "sixteenth", 17: "seventeenth", 18: "eighteenth",
                19: "nineteenth"}[n]
    tens, ones = divmod(n, 10)
    if not ones:
        return TENS[tens][:-1] + "ieth"
    return f"{TENS[tens]}-{ORDINAL[ones]}"


def power_of_ten(sup):
    n = int(sup.translate(SUPER))
    return f"ten to the {'minus ' if n < 0 else ''}{ordinal_words(abs(n))}"


def quantity(m):
    number, sup, unit = m.group(1), m.group(2), m.group(3)
    if not sup and not unit:
        return m.group(0)
    text = number.replace("−", "minus ").replace("-", "minus ")
    if sup:
        text = f"{text} times {power_of_ten(sup)}"
    if unit:
        one, many = UNIT_WORDS[unit]
        text += " " + (one if number == "1" and not sup else many)
    return text


def say_units(text):
    text = DEGREES.sub(lambda m: m.group(1) + (" degree" if m.group(1) == "1" else " degrees"), text)
    text = QUANTITY.sub(quantity, text)
    return re.sub(r"(?<![\w.])10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: power_of_ten(m.group(1)), text)


# ── formulas in words ────────────────────────────────────────────────────────

MULTI = [  # longest first: whole symbols said as one thing
    ("ΣF", "the net force "), ("f(max)", "f max "), ("v(mean)", "the mean v "), ("p(water)", "p water "),
    ("p(total)", "p total "), ("W(in water)", "W in water "),
    ("(√)", "(the square root key)"),
    ("tan⁻¹(", "the angle whose tangent is "), ("sin⁻¹(", "the angle whose sine is "),
    ("cos⁻¹(", "the angle whose cosine is "), ("^(1/3)", " to the power one third"),
    ("tan⁻¹", "inverse tangent "), ("sin⁻¹", "inverse sine "), ("cos⁻¹", "inverse cosine "),
    ("sin(", "the sine of "), ("cos(", "the cosine of "), ("tan(", "the tangent of "),
    ("sin ", "sine "), ("cos ", "cosine "), ("tan ", "tangent "),
    ("√(", "the square root of "), ("∛(", "the cube root of "), ("√", "the square root of "),
    ("KE", "K E "), ("PE", "P E "), ("v_y", "v y "), ("F_y", "F y "),
    (")²", ", all squared"), (")³", ", all cubed"),
]
CHAR = {
    "μ": "mu ", "θ": "theta ", "ρ": "rho ", "λ": "lambda ", "τ": "tau ", "π": "pi ", "ω": "omega ",
    "σ": "sigma ", "γ": "gamma ", "β": "beta ", "φ": "phi ", "Φ": "phi ", "⁴": " to the fourth ", "ⁿ": " to the n ",
    "ₑ": " e ", "ₚ": " p ", "ᵢ": " i ", "ₒ": " o ", "ᵣ": " r ", "₃": " three ", "₄": " four ", "₅": " five ", "₆": " six ",
    "Σ": "the sum of ", "Δ": "delta ", "½": "half ",
    "ₙ": " n ", "ₛ": " s ", "ₖ": " k ", "ₓ": " x ", "₀": " nought ", "₁": " one ", "₂": " two ",
    "²": " squared ", "³": " cubed ", "⁻¹": " to the minus one ",
    "=": " equals ", "×": " times ", "÷": " divided by ", "/": " over ", "+": " plus ", "−": " minus ",
    "·": " ", "(": " ", ")": " ", "≈": " is about ",
}
SYMBOLIC = re.compile(r"[μθΣΔρλτπωσγβφΦ√∛=×÷²³⁴ⁿ⁻ₙₛₖₓ₀₁₂₃₄₅₆ₑₚᵢₒᵣ½·]|\^|[\w)]/[\w(]|[A-Za-z]\(")
OPERATORS = ("=", "×", "÷", "+", "−", "/")
DICT = set(w.strip().lower() for w in open("/usr/share/dict/words")) if pathlib.Path("/usr/share/dict/words").exists() else set()
ENGLISH = set("""a an at by in is it of on or so to up as be if we us me do go no the and for are but not you all
any can had her was one our out day get has him his how man new now old see two way who did its let put say she
too use per own off yet nor ago""".split())


FUNCS = {"sin": "sine", "cos": "cosine", "tan": "tangent"}


def symbolish(core):
    """A token that is letters standing for quantities ("mg", "2gh", "ut"), not an English word."""
    if core in FUNCS:
        return True
    m = re.fullmatch(r"[½\d.]*([A-Za-z]{1,3})\d*", core)
    if not m:
        bare = core.replace("(", "").replace(")", "")
        if bare == core or not re.fullmatch(r"[A-Za-z]{1,3}", bare):
            return False
        letters = bare.lower()
        return letters not in ENGLISH if len(letters) <= 2 else letters not in DICT
    letters = m.group(1).lower()
    return letters not in ENGLISH if len(letters) <= 2 else letters not in DICT


def formula_words(span):
    if span in FUNCS:
        return FUNCS[span]
    out, i = [], 0
    while i < len(span):
        run = re.match(r"[A-Za-z]{4,}", span[i:])
        if run and not any(span.startswith(k, i) for k, _ in MULTI):
            out.append(run.group(0) + " ")
            i += len(run.group(0))
            continue
        for key, words in MULTI:
            if span.startswith(key, i):
                out.append(words)
                i += len(key)
                break
        else:
            ch = span[i]
            if ch == ")" and span[i + 1:i + 2].isalpha():     # (γ − 1)mc²: the bracket multiplies
                out.append(", all times ")
            elif ch in CHAR:
                out.append(CHAR[ch])
            elif ch.isalpha():
                out.append(ch + " ")
            else:
                out.append(ch)
            i += 1
    text = "".join(out)
    text = re.sub(r"(\d) (?=\d)", r"\1", text)          # digits split by the letter rule join again
    text = re.sub(r"(?<=\d)(?=[A-Za-z])", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def say_formulas(text):
    """Find the formula spans in a sentence (runs of tokens with a symbol, an operator, or a short symbol word
    beside one) and say them in words."""
    tokens = re.split(r"(\s+)", text)
    words = tokens[0::2]
    cores = [w.rstrip(".,;:?!") for w in words]
    mathy = [bool(SYMBOLIC.search(c)) or c in OPERATORS for c in cores]
    short = [symbolish(c) for c in cores]
    # a short word right after an operator is a symbol even when it is English: "u + at"
    for k in range(1, len(words)):
        if cores[k - 1] in OPERATORS and re.fullmatch(r"[A-Za-z]{1,2}", cores[k]):
            short[k] = True
    keep = list(mathy)
    changed = True
    while changed:
        changed = False
        for k, w in enumerate(words):
            if not keep[k] and short[k] and ((k and keep[k - 1]) or (k + 1 < len(words) and keep[k + 1])):
                keep[k] = changed = True
    out = []
    for k, w in enumerate(words):
        if keep[k]:
            core = w.rstrip(".,;:?!")
            tail = w[len(core):]
            lead = re.match(r"^[“\"(]*", core).group(0) if not core.startswith(("(", "√(")) else ""
            out.append(lead + formula_words(core[len(lead):]) + tail)
        else:
            out.append(w)
    return "".join(x for pair in zip(out, tokens[1::2] + [""]) for x in pair)


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"\1", text)
    return re.sub(r"[ \t]+", " ", text.replace("`", "")).strip()


def listen(text):
    text = say_units(plain(text))
    text = re.sub(r"([ΔθμρλτΣ]) \((?:the Greek letter )?(delta|theta|mu|rho|lambda|tau|sigma)\)", r"\1", text)
    # a letter times a bracketed sum keeps its grouping: m(g + a) is "m times the sum of g and a"
    text = re.sub(r"(\w)\((\w) \+ (\w)\)", r"\1 times the sum of \2 and \3", text)
    text = re.sub(r"(\w)\((\w) − (\w)\)", r"\1 times the difference between \2 and \3", text)
    text = say_formulas(text)
    text = re.sub(r"\((?=[^()]*, all (?:squared|cubed))", "", text)
    return re.sub(r" +([,.;:])", r"\1", text)


def sentences(paragraph):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(])", paragraph)
    return [p.strip() for p in parts if p.strip()]


# ── a worked line in words ───────────────────────────────────────────────────

def words_of(node, env, names):
    """The rule of a calc, in words, from its expression tree."""
    if isinstance(node, ast.Expression):
        return words_of(node.body, env, names)
    if qty._is_half(node):
        return "a half"
    if isinstance(node, ast.Constant):
        v = node.value
        return str(int(v)) if float(v).is_integer() else str(v)
    if isinstance(node, ast.Name):
        if node.id == "pi":
            return "pi"
        sym = env[node.id].sym
        return names.get(node.id) or names.get(sym) or formula_words(say_units(sym))
    if isinstance(node, ast.UnaryOp):
        return "minus " + words_of(node.operand, env, names)
    if isinstance(node, ast.Call):
        inner = words_of(node.args[0], env, names)
        return {"sqrt": "the square root of {}", "abs": "the size of {}", "sin": "the sine of {}",
                "cos": "the cosine of {}", "tan": "the tangent of {}", "atan": "the angle whose tangent is {}",
                "asin": "the angle whose sine is {}", "acos": "the angle whose cosine is {}"}[node.func.id].format(inner)
    if isinstance(node, ast.BinOp):
        op = type(node.op)
        left, right = words_of(node.left, env, names), words_of(node.right, env, names)
        if op is ast.Pow:
            if qty._is_third(node.right):
                return f"the cube root of {left}"
            if isinstance(node.right, ast.Constant) and node.right.value == 2:
                return f"{left}, squared" if isinstance(node.left, ast.BinOp) else f"{left} squared"
            if isinstance(node.right, ast.Constant) and node.right.value == 3:
                return f"{left}, cubed" if isinstance(node.left, ast.BinOp) else f"{left} cubed"
            return f"{left} to the power {right}"
        def grouped(side, text):
            if isinstance(side, ast.BinOp) and isinstance(side.op, ast.Add):
                return "the sum of " + text.replace(" plus ", " and ", 1)
            if isinstance(side, ast.BinOp) and isinstance(side.op, ast.Sub):
                return "the difference between " + text.replace(" minus ", " and ", 1)
            return text
        if op is ast.Mult:
            if qty._is_half(node.left):
                return f"half of {grouped(node.right, right)}"
            return f"{grouped(node.left, left)} times {grouped(node.right, right)}"
        if op is ast.Div:
            if isinstance(node.left, ast.BinOp) and isinstance(node.left.op, (ast.Add, ast.Sub)):
                return f"{left}, all divided by {grouped(node.right, right)}"
            return f"{left} divided by {grouped(node.right, right)}"
        if op is ast.Add:
            return f"{left} plus {right}"
        if op is ast.Sub:
            return f"{left} minus {right}"
    raise ValueError(f"cannot say {ast.dump(node)}")


def short_numbers(numeric):
    """The numbers in between are said only when a listener can hold them: two operations at most, no roots,
    no powers, no brackets (a unit's own square, as in metres per second squared, does not count)."""
    spoken = say_units(numeric)
    ops = len(re.findall(r" [×÷+−] ", spoken))
    return ops <= 2 and not re.search(r"[√∛²³⁴⁵⁶⁷⁸⁹⁰¹⁻()]|ten to the", spoken)


def name_of(name, sym, names):
    return names.get(name) or names.get(sym)


def calc_line(unit, calc, name, names, missing):
    spec = next(c for c in unit["calc"] if c["let"] == name)
    v = calc.env[name]
    tree = ast.parse(spec["be"], mode="eval")
    result = say_units(v.text)
    who = name_of(name, v.sym, names)
    if who is None:
        missing.add(v.sym)
        who = formula_words(say_units(v.sym))
    for n in qty.names_in(tree):
        s = calc.env[n].sym
        if n not in names and s not in names and n != "pi" and calc.env[n].kind != "constant":
            missing.add(s)
    if isinstance(tree.body, ast.Name):
        return f"{cap(who)} is {result}."
    numeric = qty.render(tree, calc.env, "num")[0]
    middle = say_formulas(say_units(numeric)) if short_numbers(numeric) and numeric != v.text else ""
    if not spec.get("symbolic", True):
        return f"{cap(who)}: {middle}, which comes to {result}." if middle else f"{cap(who)} comes to {result}."
    rule = words_of(tree, calc.env, names)
    if middle:
        return f"{cap(who)} is {rule}: {middle}, which comes to {result}."
    return f"{cap(who)} is {rule}, which comes to {result}."


def answer_lines(calc, ns, names, missing):
    """A problem's answers as one sentence: the same quantity in a second unit is ", which is ..."."""
    said, last = [], (None, None)
    for n in ns:
        line = answer_line(calc, n, names, missing)
        who, _, value = line.partition(" is ")
        unit = calc.env[n].unit
        if who == last[0] and unit != last[1]:
            said[-1] += f", which is {value}"
        else:
            said.append(line)
        last = (who, unit)
    return "; ".join(said)


def answer_line(calc, name, names, missing):
    v = calc.env[name]
    who = name_of(name, v.sym, names)
    if who is None:
        missing.add(v.sym)
        who = formula_words(say_units(v.sym))
    return f"{who} is {say_units(v.text)}"


def cap(s):
    """A sentence starts with a capital, but a symbol keeps its case: "g" is not "G"."""
    if re.match(r"[A-Za-z](?![A-Za-z])", s):
        return "The value of " + s
    return s[:1].upper() + s[1:]


# ── a unit, for the ear ──────────────────────────────────────────────────────

def unit_paragraphs(course, unit, missing):
    calc = build.unit_calc(course, unit)
    if calc.problems:
        sys.exit(f"{unit['id']}: {calc.problems[0]} (run build.py)")
    names = unit.get("hear", {})
    f = lambda s: qty.fill(s, calc, unit["id"])
    L = lambda s: sentences(listen(f(s)))
    out = [[f"After this unit you can {listen(f(unit['canDo']))}"],
           ["From maths you'll use: " + "; ".join(listen(f(a)) for a in unit["assumes"]) + "."]]

    def block(b):
        if "h" in b or "h3" in b:
            return [[listen(f(b.get("h") or b.get("h3"))).rstrip(".") + "."]]
        if "p" in b:
            return [L(b["p"])]
        if "calc" in b:
            ns = b["calc"] if isinstance(b["calc"], list) else [b["calc"]]
            return [[calc_line(unit, calc, n, names, missing) for n in ns]]
        if "list" in b:
            return [[s for item in b["list"] for s in L(item)]]
        if "steps" in b:
            return [[f"Step {WORDS[i]}. " + listen(f(s)) for i, s in enumerate(b["steps"], 1)]]
        if "table" in b:
            head, rows = b["table"]["head"], b["table"]["rows"]
            lines = []
            for r in rows:
                rest = "; ".join(f"{listen(f(h)).lower()}, {listen(f(c))}" for h, c in zip(head[1:], r[1:]) if c)
                lines.append(f"{listen(f(r[0]))}: {rest}.")
            return [lines]
        if "figure" in b:
            spec = unit["figures"][b["figure"]]
            return [["Picture it."] + L(spec["caption"])]
        if "worked" in b:
            w = unit["worked"][b["worked"]]
            paras = [[f"Worked example: {listen(f(w['title']))}."]]
            for line in w["lines"]:
                paras += block(line)
            return paras
        if "predict" in b:
            p = unit["predict"]
            opts = [listen(f(o)).rstrip(".") for o in p["options"]]
            opts = [o[:1].lower() + o[1:] if o[1:2].islower() else o for o in opts]
            choices = "; ".join(f"{LETTERS[i]}, {o}" for i, o in enumerate(opts[:-1])) + f"; or {LETTERS[3]}, {opts[-1]}."
            return [["Predict first."] + L(p["ask"]) + [f"Is it {choices}"],
                    ["Pick one and keep it in mind. Pause here if you like. The rest of the unit shows which is "
                     "right, and why the others feel right."]]
        raise ValueError(f"{unit['id']}: a block of unknown shape {sorted(b)}")

    for b in unit["body"]:
        out += block(b)

    turn = unit["yourTurn"]
    out.append(["Your turn. Pause after each one and work it out; the answers follow."])
    if turn.get("intro"):
        out.append(L(turn["intro"]))
    answers = []
    if turn.get("guided"):
        g = turn["guided"]
        out.append(["With some help."] + L(g["ask"]))
        out.append([f"Step {WORDS[i]}. " + listen(f(s)) for i, s in enumerate(g["steps"], 1)])
        answers.append("With some help: " + answer_lines(calc, g["answer"], names, missing) + ".")
        out.append(["On your own."])
    for i, p in enumerate(turn["problems"], 1):
        out.append([f"{cap(WORDS[i])}."] + L(p["ask"]))
        answers.append(f"{cap(WORDS[i])}: " + answer_lines(calc, p["answer"], names, missing) + ".")
    out.append(["The answers."] + answers)

    out.append(["Today."])
    out += [L(t) for t in unit["today"]]
    if unit["readAround"]:
        out.append(["Read around this, in A Pivotal History of Physics."])
    elif unit.get("noHistory"):
        out.append(["Read around this."] + L(unit["noHistory"]))
        for a in unit.get("articles", []):
            if a.get("about"):
                out.append([f"On Wikipedia, {plain(a['title'])}."] + L(a["about"]))
    for r in unit["readAround"]:
        v = build.volume_of(course, r["volume"])
        out.append([f"{v['title']}, chapter {WORDS[r['position']] if r['position'] <= 20 else r['position']}: "
                    f"{plain(r['chapter'])}."] + L(r["about"]) + [f"It says: “{plain(r['quote'])}”"])
    if unit.get("next"):
        out.append(L(unit["next"]))
    out.append(["In the book in StoryMaker, the unit ends with the quiz, your week of day cards with their home "
                "experiments, and every line of the working."])
    return [p for p in out if p]


# ── what the voice is given, and the check ──────────────────────────────────

SAY = [
    [r"\b[Aa](?= equals\b)", "ay"],          # the symbol a, not the article
    [r"\bA,", "Ay,"],
    [r"\bA440\b", "A four forty"],
    [r"Ω \(the Greek capital omega\)", "written with the Greek capital omega"],
    [r"Ω", "ohms"],
    [r"°C\b", "degrees Celsius"],
    [r"\b(gamma|beta|phi|sigma|lambda|mu|tau|rho|theta|omega|pi|delta), \1\b,?", r"\1"],   # "the Greek letter γ, gamma"
    # Easton blurs a lone letter m or c: Whisper heard "m c squared" as "me", "mi", "min" and "meter squared", and
    # "G M" as "g min" (2026-12-28). Said by name, "em see squared" came back as "mc squared" every time.
    [r"(?<![\w'’])[mM](?![\w'’])", "em"],
    [r"(?<![\w'’])c(?![\w'’])", "see"],
]
LEFT = re.compile(r"[μθΣΔρλτπωσγβφΦΩ√∛=×÷²³⁰¹⁴⁵⁶⁷⁸⁹ⁿ⁻ₙₛₖₓ₀₁₂₃₄₅₆ₑₚᵢₒᵣ½·°/^_{}\[\]]")


def voiced(text):
    sys.path.insert(0, str(LIBRARY_TOOLS))
    import spoken_math
    text = spoken_math.speak(text)
    for a, b in SAY:
        text = re.sub(a, b, text)
    return text


def config(course, out, src, chapters):
    return {
        "id": out.name, "title": {"en": course["title"], "es": course["title"]},
        "subtitle": f"Book {course['book']}: {course['subtitle']}. The listening edition", "author": "Seven Hills Studio",
        "languages": ["en"], "pattern": ["en"],
        "rights": {"audioCopyright": "2026 Seven Hills Studio", "status": "original-work",
                   "source": f"mchatai-source/learning/courses/{course['id']}", "sourceCopyright": "2026 Seven Hills Studio"},
        "narration": {"type": "digital-voice", "provider": "Ollama", "model": "phonon:latest", "voice": "Easton",
                      "disclosure": "This audiobook is narrated by a digital voice."},
        "_built": "Made by mchatai-source/learning/courses/physics-1/tools/audiobook.py from course.json; do not edit "
                  "chapters or rows by hand. tts.envFile is /dev/null on purpose: Easton on local Ollama only, never "
                  "a paid voice.",
        "source": {"dir": str(src), "translations": "rows.json", "clip": "audio/{lang}_{id}.mp3"},
        "skipBefore": 0, "skipSegments": [], "splits": {}, "revoice": {}, "chapters": chapters,
        "headings": {"en": "Unit {n}. {title}.", "enPart": "Unit {n}, part {part}. {title}.",
                     "es": "Unit {n}. {title}.", "esPart": "Unit {n}, part {part}. {title}.",
                     "numbers": {"en": NUMBERS, "es": NUMBERS}, "parts": {"en": PARTS, "es": PARTS}},
        "credits": {"openingTitle": "Opening Credits", "closingTitle": "Closing Credits",
                    "opening": {"en": f"{course['title']}. Book {course['book']}: {course['subtitle']}. The listening edition, narrated by a "
                                      "digital voice. It is written for the ear: each rule is said in words with its "
                                      "answer, and each drawing is described. The quizzes, the day cards and every "
                                      "line of the working are in the book in StoryMaker.", "es": ""},
                    "closing": {"en": f"The End. This has been {course['title']}, Book {course['book']}: {course['subtitle']}, the listening "
                                      "edition, narrated by a digital voice. Produced by Seven Hills Studio with "
                                      "mChatAI. Production copyright 2026, Seven Hills Studio.", "es": ""}},
        "tts": {"model": "gpt-4o-mini-tts", "voice": "alloy", "envFile": "/dev/null", "instructions": {"en": "", "es": ""},
                "voices": {"en": {"provider": "ollama", "model": "phonon:latest", "voice": "Easton"}}},
        "audio": {"headSeconds": 0.75, "headingGapSeconds": 0.6, "afterHeadingSeconds": 1.2, "tailSeconds": 2.5,
                  "targetRmsDb": -20.0, "limitDb": -3.5, "rmsRangeDb": [-24.0, -14.0], "maxTrackMinutes": 40,
                  "paragraphGapSeconds": 0.8},
        "gapSeconds": 0.3, "sample": {"maxSeconds": 285}, "qa": {"transcribeModel": "local"},
        "cover": {"background": "#1d2b24", "backgroundLift": "#2f4a3c", "ink": "#eef3ee", "accent": "#e6b450",
                  "ornament": "diamonds", "eyebrow": f"LEARNING PHYSICS · BOOK {course['book']}", "title": ["Learning Physics"],
                  "subtitle": f"{course['subtitle']}: the listening edition",
                  "footer": ["EVERY NUMBER WORKED BY CODE", "NARRATED BY A DIGITAL VOICE"],
                  "fonts": {k: str(FONTS / f"LibreBaskerville-{v}.ttf")
                            for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}},
        "say": {"en": SAY},
        "spokenMath": True,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--book", type=int, default=build.BOOK)
    ap.add_argument("--check", action="store_true", help="print the voice's text for flagged rows and fail on a symbol")
    args = ap.parse_args()
    out = pathlib.Path(args.out).expanduser().resolve()
    src = out / "source"
    course = build.load_course()
    units = [u for u in course["units"] if u.get("status") == "written"]
    rows, chapters, problems = [], [], []
    for unit in units:
        missing = set()
        n = unit["order"]
        title = f"Unit {n}: {unit['title']}"
        chapters.append({"number": n, "start": len(rows) + 1, "en": title, "es": title,
                         "spoken": {"en": f"Unit {number_words(n)}. {listen(unit['title']).rstrip('.')}."}})
        if LEFT.search(voiced(chapters[-1]["spoken"]["en"])):
            problems.append(f"{unit['id']}: the spoken title still has a symbol: {chapters[-1]['spoken']['en']!r}")
        for para in unit_paragraphs(course, unit, missing):
            for k, line in enumerate(para):
                rows.append({"id": len(rows) + 1, "spanish": "", "english": line, "paragraphEnd": k == len(para) - 1})
        if missing:
            problems.append(f"{unit['id']}: no spoken name for {' '.join(sorted(missing))} (add to the unit's `hear`)")
    for r in rows:
        said = voiced(r["english"])
        left = LEFT.findall(said)
        if left:
            problems.append(f"row {r['id']}: the voice would meet {''.join(sorted(set(left)))}: {said[:160]}")
    words = sum(len(r["english"].split()) for r in rows)
    print(f"{len(rows)} rows, {words:,} words (about {words / 150:.0f} minutes), {len(chapters)} chapters")
    for p in problems:
        print("  " + p)
    if args.check:
        sys.exit(1 if problems else 0)
    src.mkdir(parents=True, exist_ok=True)
    (src / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")
    (src / "book.json").write_text(json.dumps(config(course, out, src, chapters), ensure_ascii=False, indent=1) + "\n")
    print(f"-> {src}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
