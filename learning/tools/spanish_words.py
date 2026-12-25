"""Spanish word tools shared by the course tools: words in a sentence, dictionary forms, and how common a
word is.

The frequency list is not in this repo. `sources.json` names it; it is downloaded once into
`learning/tools/.cache/` (git-ignored) and refused if its SHA-256 differs from the pin.

Needs `simplemma` (see `sources.json`). Run a tool that imports this with `uv run`, which reads the
dependency from the tool's header.
"""
import collections
import functools
import hashlib
import json
import pathlib
import re
import sys
import urllib.request

try:
    import simplemma
except ImportError:  # plain python3 without the package
    sys.exit("This tool needs simplemma. Run it with uv:  uv run " + " ".join(sys.argv))

TOOLS = pathlib.Path(__file__).resolve().parent
CACHE = TOOLS / ".cache"
SOURCES = json.loads((TOOLS / "sources.json").read_text())

WORD = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+")
# A capital after one of these is the start of a sentence or a line of speech, not evidence of a name.
OPENERS = ".!?¿¡—–-\"«“”‘'(:;…"

# Short forms simplemma leaves apart from their full word (buen día / día bueno are one word to a learner).
SHORT_FORMS = {"buen": "bueno", "gran": "grande", "primer": "primero", "tercer": "tercero",
               "algún": "alguno", "ningún": "ninguno", "san": "santo"}


def words(text):
    """The words of a sentence as printed, in order."""
    return WORD.findall(text)


@functools.lru_cache(maxsize=None)
def lemma(word):
    """The dictionary form of one word, lower case."""
    form = simplemma.lemmatize(word.lower(), lang="es").lower()
    return SHORT_FORMS.get(form, form)


def find_names(sentences):
    """Words a text only ever prints with a capital in the middle of a sentence: people and places.
    A reader does not have to know them, so the level measures leave them out. A dictionary word seen
    that way only once (a word in a title, say) is kept as a word."""
    lower, capital = collections.Counter(), collections.Counter()
    for sentence in sentences:
        for match in WORD.finditer(sentence):
            word = match.group()
            if not word[0].isupper():
                lower[word.lower()] += 1
                continue
            before = sentence[:match.start()].rstrip()
            if before and before[-1] not in OPENERS:
                capital[word.lower()] += 1
    return {word for word in capital if lower[word] == 0
            and (capital[word] >= 2 or not simplemma.is_known(word, lang="es"))}


def _fetch(source):
    """Download a pinned file into the cache, or reuse it. Stops if the bytes are not the pinned ones."""
    path = CACHE / source["cacheFile"]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        request = urllib.request.Request(source["url"], headers={"User-Agent": "python-urllib"})
        with urllib.request.urlopen(request, timeout=60) as response:
            path.write_bytes(response.read())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != source["sha256"]:
        sys.exit(f"{path.name}: SHA-256 {digest} is not the pinned {source['sha256']}. "
                 f"Delete {path} and run again, or update learning/tools/sources.json.")
    return path


@functools.lru_cache(maxsize=None)
def lemma_ranks():
    """{dictionary form: rank}, 1 = the most common. Made from the pinned frequency list by adding up the
    counts of every printed form of a word (quiero + quieres + quiere … → querer).

    Nothing is filtered out. The list is subtitles, so a few names and English words sit in it (john, the);
    they cost a Spanish word a place or two and no more. Dropping every form the dictionary does not know
    was tried and was worse: it also dropped antes, tan and hacerlo, and made common sentences look hard."""
    source = SOURCES["spanishFrequency"]
    table = CACHE / f"es-lemma-ranks-v2-{source['sha256'][:12]}.tsv"
    if table.exists():
        rows = (line.split("\t") for line in table.read_text().splitlines()[1:])
        return {form: int(rank) for rank, form, _count in rows}
    counts = collections.Counter()
    for line in _fetch(source).read_text().splitlines():
        form, _, count = line.partition(" ")
        if WORD.fullmatch(form):
            counts[lemma(form)] += int(count)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    table.write_text("rank\tlemma\tcount\n" + "".join(
        f"{rank}\t{form}\t{count}\n" for rank, (form, count) in enumerate(ranked, 1)))
    return {form: rank for rank, (form, _count) in enumerate(ranked, 1)}


def rank(word):
    """How common a printed word is, by its dictionary form: 1 is the most common, None is not in the list."""
    return lemma_ranks().get(lemma(word))
