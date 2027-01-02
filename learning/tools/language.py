"""One language a course can teach: its data (learning/languages/<code>.json), its grammar (a module such as
french_verbs.py) and how a line of it is cut into words. The course tools ask here; none of them holds a word of
any language.

    lang = language.get("fr")
    lang.tokens("J'ai l'addition.")   → ["j'", "ai", "l'", "addition"]

Nothing here needs simplemma until a dictionary form or a frequency rank is asked for, so check_course.py runs
with plain python3.
"""
import collections
import functools
import importlib
import json
import pathlib
import re
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
DATA = TOOLS.parent / "languages"


class Language:
    def __init__(self, code):
        path = DATA / f"{code}.json"
        if not path.exists():
            have = ", ".join(sorted(p.stem for p in DATA.glob("*.json")))
            sys.exit(f"No language data for {code!r}: learning/languages/ has {have}")
        self.data = json.loads(path.read_text())
        self.code = code
        self.name = self.data["name"]
        self.grammar = importlib.import_module(self.data["grammarModule"])
        self.articles = tuple(self.data["articles"])
        self.contractions = {key: tuple(value) for key, value in self.data["contractions"].items()}
        if code == "es":
            # 21 to 29 are veinte, y and a number written as one word: taught once veinte and the number are.
            self.contractions.update({"veinti" + ending: ("veinte", "y", number) for ending, number in (
                ("uno", "uno"), ("dós", "dos"), ("trés", "tres"), ("cuatro", "cuatro"), ("cinco", "cinco"),
                ("séis", "seis"), ("siete", "siete"), ("ocho", "ocho"), ("nueve", "nueve"))})
        self.elisions = self.data.get("elisions", {})
        self.interjections = set(self.data["interjections"])
        self.number_words = set(self.data.get("numberWords", []))
        letters = self.data["letters"]
        self._letters = letters
        if code == "es":
            self._word = re.compile(f"[{letters}]+")
        else:
            self._word = re.compile(f"[{letters}]+(?:['-][{letters}]+)*'?")

    # ── a line into words ────────────────────────────────────────────────────

    def normal(self, text):
        """The typographer's apostrophe and the keyboard's are one letter to a learner."""
        return text if self.code == "es" else text.replace("\u2019", "'")

    def tokens(self, text):
        """The words of a line, lower case. French cuts l', j', qu' off their word; an inverted pronoun
        (voulez-vous, a-t-il), an attached one (chamar-se) and a number said in pieces (dix-sept) come apart."""
        found = [word.lower() for word in self._word.findall(self.normal(text))]
        if self.code == "es":
            return found
        return [part for word in found for part in self._pieces(word)]

    def _pieces(self, word):
        unsplit = self.data.get("unsplit", [])
        out = []
        while self.elisions and word not in unsplit:
            match = re.match(r"^(jusqu'|lorsqu'|puisqu'|qu'|[ldjnmtsc]')(.+)$", word)
            if not match:
                break
            out.append(match.group(1))
            word = match.group(2)
        if "-" not in word:
            return out + [word]
        parts = word.split("-")
        if all(part in self.number_words or part == self.data.get("numberJoiner") for part in parts):
            return out + parts
        tail = []
        while len(parts) > 1 and parts[-1] in self.data.get("splitAfterHyphen", []):
            tail.insert(0, parts.pop())
            if len(parts) > 1 and parts[-1] == "t":      # a-t-il: the t is only a sound
                parts.pop()
        return out + ["-".join(parts)] + tail

    # ── dictionary forms and how common a word is ────────────────────────────

    def lemma(self, word):
        if self.code == "es":
            import spanish_words
            return spanish_words.lemma(word)
        return _lemma(word.lower(), self.data["simplemma"], tuple(sorted(self.data.get("shortForms", {}).items())))

    def rank(self, word):
        """How common a printed word is, by its dictionary form: 1 is the most common, None is not in the list."""
        if self.code == "es":
            import spanish_words
            return spanish_words.rank(word)
        return self._ranks.get(self.lemma(word))

    @functools.cached_property
    def _ranks(self):
        """{dictionary form: rank} from the pinned list, made as spanish_words.lemma_ranks makes the Spanish one."""
        import spanish_words
        source = spanish_words.SOURCES[self.data["frequency"]]
        table = spanish_words.CACHE / f"{self.code}-lemma-ranks-v1-{source['sha256'][:12]}.tsv"
        if table.exists():
            rows = (line.split("\t") for line in table.read_text().splitlines()[1:])
            return {form: int(rank) for rank, form, _count in rows}
        counts = collections.Counter()
        for line in spanish_words._fetch(source).read_text().splitlines():
            form, _, count = line.partition(" ")
            if re.fullmatch(f"[{self._letters}]+", form):
                counts[self.lemma(form)] += int(count)
        ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        table.write_text("rank\tlemma\tcount\n" + "".join(
            f"{rank}\t{form}\t{count}\n" for rank, (form, count) in enumerate(ranked, 1)))
        return {form: rank for rank, (form, _count) in enumerate(ranked, 1)}


@functools.lru_cache(maxsize=None)
def _lemma(word, code, short_forms):
    try:
        import simplemma
    except ImportError:
        sys.exit("This tool needs simplemma. Run it with uv:  uv run " + " ".join(sys.argv))
    form = simplemma.lemmatize(word, lang=code).lower()
    return dict(short_forms).get(form, form)


@functools.lru_cache(maxsize=None)
def get(code):
    return Language(code)
