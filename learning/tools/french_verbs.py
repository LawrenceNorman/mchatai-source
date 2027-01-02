"""The French verb forms a first course can teach, and the French rules a word-by-word check cannot see.
The same functions as spanish_verbs.py.

Made here: the present, six persons (je, tu, il/elle/on, nous, vous, ils/elles), and the past participle, which
the course uses for the passé composé with je only (j'ai mangé, je suis allée). Every other tense (the imperfect,
the future, the conditional, the subjunctive, -ant) is left out on purpose: a form this module does not make is a
form the course does not teach. `je voudrais` is taught as a phrase.

    forms("prendre")  → {"prends": {("present", "je"), ("present", "tu")}, …, "pris": {("past", "je")}}
"""
import re
import unicodedata

PERSONS = ("je", "tu", "il", "nous", "vous", "ils")

# Whole presents of the irregular verbs, in PERSONS order, and the past participle.
IRREGULAR = {
    "être": ("suis es est sommes êtes sont", "été"), "avoir": ("ai as a avons avez ont", "eu"),
    "aller": ("vais vas va allons allez vont", "allé"), "faire": ("fais fais fait faisons faites font", "fait"),
    "vouloir": ("veux veux veut voulons voulez veulent", "voulu"), "pouvoir": ("peux peux peut pouvons pouvez peuvent", "pu"),
    "devoir": ("dois dois doit devons devez doivent", "dû"), "prendre": ("prends prends prend prenons prenez prennent", "pris"),
    "apprendre": ("apprends apprends apprend apprenons apprenez apprennent", "appris"),
    "comprendre": ("comprends comprends comprend comprenons comprenez comprennent", "compris"),
    "venir": ("viens viens vient venons venez viennent", "venu"), "revenir": ("reviens reviens revient revenons revenez reviennent", "revenu"),
    "devenir": ("deviens deviens devient devenons devenez deviennent", "devenu"),
    "tenir": ("tiens tiens tient tenons tenez tiennent", "tenu"), "savoir": ("sais sais sait savons savez savent", "su"),
    "connaître": ("connais connais connaît connaissons connaissez connaissent", "connu"),
    "dire": ("dis dis dit disons dites disent", "dit"), "lire": ("lis lis lit lisons lisez lisent", "lu"),
    "écrire": ("écris écris écrit écrivons écrivez écrivent", "écrit"), "voir": ("vois vois voit voyons voyez voient", "vu"),
    "croire": ("crois crois croit croyons croyez croient", "cru"), "boire": ("bois bois boit buvons buvez boivent", "bu"),
    "mettre": ("mets mets met mettons mettez mettent", "mis"), "partir": ("pars pars part partons partez partent", "parti"),
    "sortir": ("sors sors sort sortons sortez sortent", "sorti"), "dormir": ("dors dors dort dormons dormez dorment", "dormi"),
    "sentir": ("sens sens sent sentons sentez sentent", "senti"), "servir": ("sers sers sert servons servez servent", "servi"),
    "ouvrir": ("ouvre ouvres ouvre ouvrons ouvrez ouvrent", "ouvert"), "offrir": ("offre offres offre offrons offrez offrent", "offert"),
    "suivre": ("suis suis suit suivons suivez suivent", "suivi"), "vivre": ("vis vis vit vivons vivez vivent", "vécu"),
    "recevoir": ("reçois reçois reçoit recevons recevez reçoivent", "reçu"),
    "conduire": ("conduis conduis conduit conduisons conduisez conduisent", "conduit"),
    "courir": ("cours cours court courons courez courent", "couru"),
    "plaire": ("plais plais plaît plaisons plaisez plaisent", "plu"),
    "mourir": ("meurs meurs meurt mourons mourez meurent", "mort"), "naître": ("nais nais naît naissons naissez naissent", "né"),
}
ONLY_IL = {"falloir": ("faut", "fallu"), "pleuvoir": ("pleut", "plu"), "neiger": ("neige", "neigé")}

# The verbs whose past takes être (and every verb taught with se).
ETRE = {"aller", "venir", "revenir", "devenir", "arriver", "partir", "entrer", "rentrer", "sortir", "monter", "descendre",
        "rester", "tomber", "naître", "mourir", "retourner"}

# -er verbs whose stem changes before a silent ending.
DOUBLES = {"appeler", "rappeler", "jeter", "épeler"}                    # appelle, jette
GRAVE = {"acheter", "lever", "enlever", "amener", "emmener", "mener", "promener", "peser", "geler"}   # achète
SILENT = ("e", "es", "e", "ent")


def plain(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def base(verb):
    """The verb without its pronoun: s'appeler → appeler, se lever → lever."""
    return re.sub(r"^(se |s'|s’)", "", verb.lower().strip())


def is_reflexive(verb):
    return base(verb) != verb.lower().strip()


def is_infinitive(word):
    return word.endswith(("er", "ir", "re", "oir"))


def _present_er(verb):
    stem = verb[:-2]
    forms = [stem + ending for ending in ("e", "es", "e", "ons", "ez", "ent")]
    if verb.endswith("ger"):
        forms[3] = stem + "eons"
    if verb.endswith("cer"):
        forms[3] = stem[:-1] + "çons"
    changed = None
    if verb in DOUBLES:
        changed = stem + stem[-1]
    elif verb in GRAVE:
        changed = stem[:-2] + "è" + stem[-1]
    elif "é" in stem[-3:] and stem[-1] not in "aeiouyé":
        at = stem.rindex("é")
        if all(c not in "aeiouy" for c in stem[at + 1:]):
            changed = stem[:at] + "è" + stem[at + 1:]          # préférer → préfère
    elif verb.endswith("yer"):
        changed = stem[:-1] + "i"                               # payer → paie
    if changed:
        for index, ending in zip((0, 1, 2, 5), SILENT):
            forms[index] = changed + ending
    return forms


def present(verb):
    """The present of a verb in PERSONS order, or None for a verb with no such pattern."""
    if verb in IRREGULAR:
        return IRREGULAR[verb][0].split()
    if verb.endswith("er"):
        return _present_er(verb)
    if verb.endswith("ir") and not verb.endswith("oir"):
        stem = verb[:-2]
        return [stem + e for e in ("is", "is", "it", "issons", "issez", "issent")]
    if verb.endswith("re"):
        stem = verb[:-2]
        return [stem + e for e in ("s", "s", "" if stem.endswith(("d", "t")) else "t", "ons", "ez", "ent")]
    return None


def participle(verb):
    if verb in IRREGULAR:
        return IRREGULAR[verb][1]
    if verb.endswith("er"):
        return verb[:-2] + "é"
    if verb.endswith("ir") and not verb.endswith("oir"):
        return verb[:-2] + "i"
    if verb.endswith("re"):
        return verb[:-2] + "u"
    return None


def forms(verb):
    """{printed form: {(tense, person), …}} for one verb in its dictionary form, the infinitive included."""
    reflexive, verb = is_reflexive(verb), base(verb)
    out = {verb: {("infinitive", "")}}
    if verb in ONLY_IL:
        form, part = ONLY_IL[verb]
        out.setdefault(form, set()).add(("present", "il"))
        out.setdefault(part, set()).add(("past", "je"))
        return out
    for person, form in zip(PERSONS, present(verb) or []):
        out.setdefault(form, set()).add(("present", person))
    part = participle(verb)
    if part:
        for form in [part] + ([part + "e"] if verb in ETRE or reflexive else []):     # je suis allée
            out.setdefault(form, set()).add(("past", "je"))
    return out


def _family(verb):
    if verb in IRREGULAR or verb in ONLY_IL:
        return None
    if verb.endswith("er"):
        return "regular-er"
    if verb.endswith("ir") and not verb.endswith("oir"):
        return "regular-ir"
    return "regular-re" if verb.endswith("re") else None


def scope_keys(verb, tense, person):
    """The grammar keys any of which opens this form. A unit's `grammar` list names keys."""
    verb = base(verb)
    if tense == "infinitive":
        return {"infinitive"}
    keys = {f"{tense}:{verb}"}
    if tense == "present" and _family(verb):
        keys.add(f"present:{_family(verb)}")
    if tense == "past":
        keys.add("past:je")
    return keys


def valid_key(key, verbs):
    """Is this a key of French grammar? A key that names a verb names one the course teaches (`verbs`)."""
    tense, _, what = key.partition(":")
    if tense == "present":
        return what in ("regular-er", "regular-ir", "regular-re") or what in verbs
    return tense == "past" and (what == "je" or what in verbs)


# ── what a word-by-word check cannot see ─────────────────────────────────────

AVOIR = {"ai", "as", "a", "avons", "avez", "ont"}
ETRE_FORMS = {"suis", "es", "est", "sommes", "êtes", "sont"}
BETWEEN = {"pas", "bien", "aussi", "déjà", "beaucoup", "trop", "jamais", "rien", "tout", "encore", "vraiment", "plus", "mal"}


def past_problem(words, index, verbs):
    """The passé composé, judged by the word before the participle. `verbs` is {(verb, reflexive)} of the taught
    verbs this word is the participle of. Returns (standing, message): standing False means the word is not
    standing as a past here (le lit, il fait) and the ordinary rules apply."""
    at = index - 1
    while at >= 0 and words[at] in BETWEEN:
        at -= 1
    before = words[at] if at >= 0 else ""
    if before not in AVOIR | ETRE_FORMS:
        return False, None
    word = words[index]
    if before not in ("ai", "suis"):
        return True, f"'{before} {word}': the past is taught for je only (j'ai …, je suis …)"
    near = words[max(0, at - 3):at]
    reflexive_here = "me" in near or "m'" in near
    takes_etre = any(verb in ETRE or (reflexive and reflexive_here) for verb, reflexive in verbs)
    if takes_etre and before == "ai":
        return True, f"'ai {word}': {sorted(verbs)[0][0]} takes être in the past (je suis …)"
    if not takes_etre and before == "suis":
        return True, f"'suis {word}': {sorted(verbs)[0][0]} takes avoir in the past (j'ai …)"
    return True, None


VOWEL = "aàâeéèêiîïoôuûœæ"
MUTE_H = r"h(?:eure|omme|ôte|ôtel|iver|ôpital|uile|erbe|abit|oraire|istoire|umide|eureu|orloge)"
STARTS = rf"(?=[{VOWEL}]|{MUTE_H})(?!(?:onze|onzième|oui)\b)"
UNELIDED = re.compile(rf"(?<![-'\w])(je|le|la|de|ne|me|te|se|que|ce)[ \u00a0]+{STARTS}([\w'-]+)", re.I)
SI_IL = re.compile(r"(?<![-'\w])si[ \u00a0]+(ils?)\b", re.I)
UNCONTRACTED = re.compile(r"(?<![-'\w])(à|de)[ \u00a0]+(le|les)[ \u00a0]+([\w'-]+)", re.I)


def line_problems(text, infinitives=()):
    """Rules about two words side by side: a missing elision, à le and de le not joined."""
    text = text.replace("\u2019", "'")
    found = []
    for m in UNELIDED.finditer(text):
        first, second = m.group(1), m.group(2)
        found.append(f"'{first} {second}': before a vowel this is c'est or cet" if first.lower() == "ce"
                     else f"'{first} {second}' needs its elision ({first[:-1]}'{second})")
    found += [f"'si {m.group(1)}' is written s'{m.group(1)}" for m in SI_IL.finditer(text)]
    joined = {("à", "le"): "au", ("à", "les"): "aux", ("de", "le"): "du", ("de", "les"): "des"}
    for m in UNCONTRACTED.finditer(text):
        if m.group(3).lower() not in infinitives:
            found.append(f"'{m.group(1)} {m.group(2)}' is written {joined[(m.group(1).lower(), m.group(2).lower())]}")
    return found
