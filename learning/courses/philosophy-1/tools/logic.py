"""Does the conclusion follow? Worked out by trying every case, never by eye.

Two small languages, one per argument:
  if-then     letters with  ->  &  |  ~  and brackets:  "L -> B", "~B"
  all-some    "all A B" · "no A B" · "some A B" · "somenot A B" · "is x A" · "isnot x A"
              (capital words are kinds of thing, x is one named thing; a kind may be empty)

`holds(premises, conclusion)` is True when no case makes every premise true and the conclusion false.
`rows(premises, conclusion)` gives every line of the truth table of an if-then argument.
"""
import itertools
import re

WORDS = ("all", "no", "some", "somenot", "is", "isnot")


def _tokens(s):
    found = re.findall(r"->|[()&|~]|[A-Z]\w*", s)
    if "".join(found) != s.replace(" ", ""):
        raise ValueError(f"cannot read {s!r}")
    return found


def parse(s):
    """An if-then sentence as a function of a case {letter: bool}."""
    t = _tokens(s)

    def atom():
        x = t.pop(0)
        if x == "~":
            f = atom()
            return lambda c: not f(c)
        if x == "(":
            f = arrow()
            if t.pop(0) != ")":
                raise ValueError(f"unclosed bracket in {s!r}")
            return f
        if not x[0].isalpha():
            raise ValueError(f"cannot read {s!r}")
        return lambda c: c[x]

    def both():
        f = atom()
        while t and t[0] == "&":
            t.pop(0)
            f = (lambda a, b: lambda c: a(c) and b(c))(f, atom())
        return f

    def either():
        f = both()
        while t and t[0] == "|":
            t.pop(0)
            f = (lambda a, b: lambda c: a(c) or b(c))(f, both())
        return f

    def arrow():
        f = either()
        if t and t[0] == "->":
            t.pop(0)
            g = arrow()
            return lambda c: (not f(c)) or g(c)
        return f

    f = arrow()
    if t:
        raise ValueError(f"cannot read {s!r}")
    return f


def letters(sentences):
    seen = []
    for s in sentences:
        for w in re.findall(r"[A-Z]\w*", s):
            if w not in seen:
                seen.append(w)
    return seen


def rows(premises, conclusion):
    """[(case, [premise values], conclusion value, breaks?)] for an if-then argument, true cases first."""
    names = letters([*premises, conclusion])
    fs, g = [parse(p) for p in premises], parse(conclusion)
    out = []
    for values in itertools.product((True, False), repeat=len(names)):
        case = dict(zip(names, values))
        ps, c = [f(case) for f in fs], g(case)
        out.append((case, ps, c, all(ps) and not c))
    return out


def _all_some(sentences):
    """Every world: which mixtures of kinds exist, and which mixture each named thing is."""
    parsed = [s.split() for s in sentences]
    if any(p[0] not in WORDS or len(p) != 3 for p in parsed):
        raise ValueError(f"cannot read {sentences}")
    kinds = sorted({w for p in parsed for w in (p[1:] if p[0] not in ("is", "isnot") else p[2:])})
    things = sorted({p[1] for p in parsed if p[0] in ("is", "isnot")})
    types = [dict(zip(kinds, v)) for v in itertools.product((True, False), repeat=len(kinds))]
    for named in itertools.product(range(len(types)), repeat=len(things)):
        for extra in itertools.product((False, True), repeat=len(types)):
            there = [t for i, t in enumerate(types) if extra[i] or i in named]
            who = {x: types[i] for x, i in zip(things, named)}

            def true(p):
                how, a, b = p
                if how in ("is", "isnot"):
                    return who[a][b] == (how == "is")
                if how == "all":
                    return all(t[b] for t in there if t[a])
                if how == "no":
                    return not any(t[a] and t[b] for t in there)
                return any(t[a] and t[b] == (how == "some") for t in there)
            yield [true(p) for p in parsed]


def holds(premises, conclusion):
    if (premises or [conclusion])[0].split()[0] in WORDS:
        return not any(all(v[:-1]) and not v[-1] for v in _all_some([*premises, conclusion]))
    return not any(breaks for *_, breaks in rows(premises, conclusion))
