"""The Brazilian Portuguese verb forms a first course can teach, and the rules a word-by-word check cannot see.
The same functions as spanish_verbs.py.

Made here: the present for eu, você/ele/ela (and a gente), nós, vocês/eles/elas, and the pretérito perfeito for
eu only. No tu and no vós, no imperfect, no future, no subjunctive, no gerund: a form this module does not make is
a form the course does not teach. `eu queria` is taught as a phrase.

    forms("ter")  → {"tenho": {("present", "eu")}, …, "tive": {("past", "eu")}}
"""
import re
import unicodedata

PERSONS = ("eu", "você", "nós", "vocês")

IRREGULAR = {
    "present": {
        "ser": "sou é somos são", "estar": "estou está estamos estão", "ter": "tenho tem temos têm",
        "ir": "vou vai vamos vão", "querer": "quero quer queremos querem", "poder": "posso pode podemos podem",
        "fazer": "faço faz fazemos fazem", "dizer": "digo diz dizemos dizem", "trazer": "trago traz trazemos trazem",
        "ver": "vejo vê vemos veem", "vir": "venho vem vimos vêm", "dar": "dou dá damos dão",
        "saber": "sei sabe sabemos sabem", "pôr": "ponho põe pomos põem", "ler": "leio lê lemos leem",
        "crer": "creio crê cremos creem", "rir": "rio ri rimos riem", "sorrir": "sorrio sorri sorrimos sorriem",
        "sair": "saio sai saímos saem", "cair": "caio cai caímos caem", "dormir": "durmo dorme dormimos dormem",
        "cobrir": "cubro cobre cobrimos cobrem", "descobrir": "descubro descobre descobrimos descobrem",
        "preferir": "prefiro prefere preferimos preferem", "sentir": "sinto sente sentimos sentem",
        "mentir": "minto mente mentimos mentem", "servir": "sirvo serve servimos servem",
        "vestir": "visto veste vestimos vestem", "repetir": "repito repete repetimos repetem",
        "seguir": "sigo segue seguimos seguem", "conseguir": "consigo consegue conseguimos conseguem",
        "pedir": "peço pede pedimos pedem", "ouvir": "ouço ouve ouvimos ouvem", "perder": "perco perde perdemos perdem",
        "subir": "subo sobe subimos sobem", "construir": "construo constrói construímos constroem",
        "odiar": "odeio odeia odiamos odeiam",
    },
    "past": {
        "ser": "fui", "ir": "fui", "estar": "estive", "ter": "tive", "fazer": "fiz", "dizer": "disse", "trazer": "trouxe",
        "ver": "vi", "vir": "vim", "dar": "dei", "querer": "quis", "poder": "pude", "saber": "soube", "pôr": "pus",
        "sair": "saí", "cair": "caí", "construir": "construí",
    },
}
# há is the one form of haver a first month uses (há dois dias).
ONLY_ONE = {"haver": "há"}


def plain(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def base(verb):
    """The verb without its pronoun: chamar-se, se chamar → chamar."""
    return re.sub(r"^se |-se$", "", verb.lower().strip())


def is_reflexive(verb):
    return base(verb) != verb.lower().strip()


def is_infinitive(word):
    return word.endswith(("ar", "er", "ir", "or", "ôr", "ír"))


def present(verb):
    if verb in IRREGULAR["present"]:
        return IRREGULAR["present"][verb].split()
    stem, ending = verb[:-2], verb[-2:]
    if ending == "ar":
        forms = [stem + e for e in ("o", "a", "amos", "am")]
        if verb.endswith("ear"):                                  # passear → passeio, passeamos
            for index, e in ((0, "io"), (1, "ia"), (3, "iam")):
                forms[index] = stem[:-1] + "e" + e
        return forms
    if ending == "er":
        forms = [stem + e for e in ("o", "e", "emos", "em")]
        if verb.endswith("cer"):
            forms[0] = stem[:-1] + "ço"                           # conhecer → conheço
        elif verb.endswith("ger"):
            forms[0] = stem[:-1] + "jo"
        return forms
    if ending == "ir":
        forms = [stem + e for e in ("o", "e", "imos", "em")]
        if verb.endswith("gir"):
            forms[0] = stem[:-1] + "jo"
        return forms
    return None


def past(verb):
    """The eu form of the pretérito perfeito."""
    if verb in IRREGULAR["past"]:
        return IRREGULAR["past"][verb]
    stem, ending = verb[:-2], verb[-2:]
    if ending == "ar":
        for tail, new in (("car", "quei"), ("gar", "guei"), ("çar", "cei")):
            if verb.endswith(tail):
                return verb[:-len(tail)] + new
        return stem + "ei"
    return stem + "i" if ending in ("er", "ir") else None


def forms(verb):
    """{printed form: {(tense, person), …}} for one verb in its dictionary form, the infinitive included."""
    verb = base(verb)
    out = {verb: {("infinitive", "")}}
    if verb in ONLY_ONE:
        out[ONLY_ONE[verb]] = {("present", "você")}
        return out
    for person, form in zip(PERSONS, present(verb) or []):
        out.setdefault(form, set()).add(("present", person))
    if past(verb):
        out.setdefault(past(verb), set()).add(("past", "eu"))
    return out


def scope_keys(verb, tense, person):
    """The grammar keys any of which opens this form. A unit's `grammar` list names keys."""
    verb = base(verb)
    if tense == "infinitive":
        return {"infinitive"}
    keys = {f"{tense}:{verb}"}
    if tense == "past":
        keys.add("past:eu")
    elif verb not in IRREGULAR["present"] and verb not in ONLY_ONE:
        keys.add(f"present:regular-{verb[-2:]}")
    return keys


def valid_key(key, verbs):
    """Is this a key of Portuguese grammar? A key that names a verb names one the course teaches (`verbs`)."""
    tense, _, what = key.partition(":")
    if tense == "present":
        return what in ("regular-ar", "regular-er", "regular-ir") or what in verbs
    return tense == "past" and (what == "eu" or what in verbs)


# ── what a word-by-word check cannot see ─────────────────────────────────────

PLACES = r"(?:o|a|os|as|ele|ela|eles|elas|este|esta|estes|estas|esse|essa|esses|essas|isto|isso|aquele|aquela|aquilo)"
MISSING = re.compile(rf"(?<![-\w])(em|de|por|a)[ \u00a0]+({PLACES})(?![-\w])", re.I)


def line_problems(text, infinitives=()):
    """A preposition and the word after it that Portuguese writes as one (em o → no)."""
    found = []
    for m in MISSING.finditer(text):
        prep, word = m.group(1).lower(), m.group(2).lower()
        after = text[m.end():].split()
        following = after[0].strip(".,!?;:").lower() if after else ""
        if following == "gente" or following in infinitives or (word in ("ele", "ela", "eles", "elas")
                                                               and following.endswith(("ar", "er", "ir"))):
            continue                       # antes de a gente sair; antes de ele chegar
        if prep in ("em", "de"):
            joined = {"em": "n", "de": "d"}[prep] + word
        elif prep == "a" and word in ("o", "os", "a", "as"):
            joined = {"o": "ao", "os": "aos", "a": "à", "as": "às"}[word]
        elif prep == "por" and word in ("o", "os", "a", "as"):
            joined = "pel" + word
        else:
            continue
        found.append(f"'{m.group(1)} {m.group(2)}' is written {joined}")
    return found
