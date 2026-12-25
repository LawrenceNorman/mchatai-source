"""The verb forms a course can teach, so the grammar check can say which tense a printed verb is in.

Only what a beginner's course uses: the present and the preterite, five persons each (yo, tú, él/ella/usted,
nosotros, ellos/ustedes). Vosotros is left out on purpose (a Latin American course), as are every other tense,
the gerund and the participle: a form this module does not make is a form the course does not teach, and the
check says so.

    forms("tener")  → {"tengo": {("present", "yo")}, "tuve": {("preterite", "yo")}, …}
"""
import unicodedata

PERSONS = ("yo", "tú", "él", "nosotros", "ellos")

REGULAR = {
    "present": {"ar": ("o", "as", "a", "amos", "an"),
                "er": ("o", "es", "e", "emos", "en"),
                "ir": ("o", "es", "e", "imos", "en")},
    "preterite": {"ar": ("é", "aste", "ó", "amos", "aron"),
                  "er": ("í", "iste", "ió", "imos", "ieron"),
                  "ir": ("í", "iste", "ió", "imos", "ieron")},
}

# Whole paradigms for the irregular verbs, in PERSONS order. A verb missing here is regular in that tense.
IRREGULAR = {
    "present": {
        "ser": ("soy", "eres", "es", "somos", "son"),
        "estar": ("estoy", "estás", "está", "estamos", "están"),
        "ir": ("voy", "vas", "va", "vamos", "van"),
        "tener": ("tengo", "tienes", "tiene", "tenemos", "tienen"),
        "hacer": ("hago", "haces", "hace", "hacemos", "hacen"),
        "ver": ("veo", "ves", "ve", "vemos", "ven"),
        "querer": ("quiero", "quieres", "quiere", "queremos", "quieren"),
        "poder": ("puedo", "puedes", "puede", "podemos", "pueden"),
        "entender": ("entiendo", "entiendes", "entiende", "entendemos", "entienden"),
        "pedir": ("pido", "pides", "pide", "pedimos", "piden"),
        "probar": ("pruebo", "pruebas", "prueba", "probamos", "prueban"),
        "dar": ("doy", "das", "da", "damos", "dan"),
        "decir": ("digo", "dices", "dice", "decimos", "dicen"),
        "venir": ("vengo", "vienes", "viene", "venimos", "vienen"),
        "saber": ("sé", "sabes", "sabe", "sabemos", "saben"),
        "salir": ("salgo", "sales", "sale", "salimos", "salen"),
        "poner": ("pongo", "pones", "pone", "ponemos", "ponen"),
        "conocer": ("conozco", "conoces", "conoce", "conocemos", "conocen"),
        "dormir": ("duermo", "duermes", "duerme", "dormimos", "duermen"),
        "pensar": ("pienso", "piensas", "piensa", "pensamos", "piensan"),
        "volver": ("vuelvo", "vuelves", "vuelve", "volvemos", "vuelven"),
        "costar": ("cuesto", "cuestas", "cuesta", "costamos", "cuestan"),
        "doler": ("duelo", "dueles", "duele", "dolemos", "duelen"),
        "recomendar": ("recomiendo", "recomiendas", "recomienda", "recomendamos", "recomiendan"),
        "empezar": ("empiezo", "empiezas", "empieza", "empezamos", "empiezan"),
        "seguir": ("sigo", "sigues", "sigue", "seguimos", "siguen"),
        "jugar": ("juego", "juegas", "juega", "jugamos", "juegan"),
    },
    "preterite": {
        "ser": ("fui", "fuiste", "fue", "fuimos", "fueron"),
        "ir": ("fui", "fuiste", "fue", "fuimos", "fueron"),
        "estar": ("estuve", "estuviste", "estuvo", "estuvimos", "estuvieron"),
        "tener": ("tuve", "tuviste", "tuvo", "tuvimos", "tuvieron"),
        "hacer": ("hice", "hiciste", "hizo", "hicimos", "hicieron"),
        "ver": ("vi", "viste", "vio", "vimos", "vieron"),
        "querer": ("quise", "quisiste", "quiso", "quisimos", "quisieron"),
        "poder": ("pude", "pudiste", "pudo", "pudimos", "pudieron"),
        "pedir": ("pedí", "pediste", "pidió", "pedimos", "pidieron"),
        "leer": ("leí", "leíste", "leyó", "leímos", "leyeron"),
        "dar": ("di", "diste", "dio", "dimos", "dieron"),
        "decir": ("dije", "dijiste", "dijo", "dijimos", "dijeron"),
        "venir": ("vine", "viniste", "vino", "vinimos", "vinieron"),
        "saber": ("supe", "supiste", "supo", "supimos", "supieron"),
        "poner": ("puse", "pusiste", "puso", "pusimos", "pusieron"),
        "dormir": ("dormí", "dormiste", "durmió", "dormimos", "durmieron"),
    },
}

# Verbs whose present changes in the stem (e → ie, e → i, o → ue). A unit can open them as a class.
STEM_CHANGING = {"querer", "poder", "entender", "pedir", "probar", "dormir", "pensar", "volver", "costar",
                 "doler", "recomendar", "empezar", "seguir", "jugar"}

# The yo preterite keeps its sound by changing its spelling: llegué, busqué, empecé.
SPELLING = (("car", "qué"), ("gar", "gué"), ("zar", "cé"))


def plain(text):
    """Lower case without accents, for comparing a word typed without them."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def is_infinitive(word):
    return word.endswith(("ar", "er", "ir", "ír"))


def forms(verb):
    """{printed form: {(tense, person), …}} for one verb in its dictionary form, the infinitive included."""
    verb = verb.lower()
    out = {verb: {("infinitive", "")}}
    ending = verb[-2:].replace("í", "i")
    for tense in ("present", "preterite"):
        table = IRREGULAR[tense].get(verb)
        if table is None:
            stem = verb[:-2]
            table = [stem + suffix for suffix in REGULAR[tense][ending]]
            if tense == "preterite":
                for tail, yo in SPELLING:
                    if verb.endswith(tail):
                        table[0] = verb[:-len(tail)] + yo
        for person, form in zip(PERSONS, table):
            out.setdefault(form, set()).add((tense, person))
    return out


def scope_keys(verb, tense, person):
    """The grammar keys any of which opens this form. A unit's `grammar` list names keys."""
    if tense == "infinitive":
        return {"infinitive"}
    keys = {f"{tense}:{verb}"}
    irregular = verb in IRREGULAR[tense]
    if tense == "present":
        if verb in STEM_CHANGING:
            keys.add("present:stem-changing")
        elif not irregular:
            keys.add("present:regular")
    if tense == "preterite" and not irregular:
        keys.add(f"preterite:{person}")
        keys.add("preterite:regular")
    return keys
