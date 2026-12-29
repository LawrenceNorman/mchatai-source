"""The saved texts of Learning Literature and what code can check about them: a quote, a line number, a count, a beat.

sources/<id>.txt: five lines about where it came from, a line of dashes, the passage the chapter prints, and sometimes
a second part that is quoted but not printed. The chapter never types a passage: build.py prints it from here.
sources/cmudict-words.txt: the entries of the CMU Pronouncing Dictionary for the words of the scanned lines.
"""
import pathlib
import re

SOURCES = pathlib.Path(__file__).resolve().parents[1] / "sources"
RULE = "\n-----\n"
MORE = "\n----- also quoted, not printed in the chapter -----\n"


def whole(sid):
    return (SOURCES / f"{sid}.txt").read_text().split(RULE, 1)[1].strip()


def printed(sid):
    return (whole(sid) + "\n").split(MORE, 1)[0].strip()


def lines(sid):
    return [row for row in printed(sid).split("\n") if row.strip()]


def plain(text):
    """Only quote marks, italics, dashes' spacing and line breaks are ignored. Every letter and stop must match."""
    text = re.sub(r"[“”‘’\"']", "'", text)
    text = text.replace("*", "").replace(" / ", " ")
    return re.sub(r"\s+", " ", text).strip()


def has(sid, quote):
    body = plain(whole(sid))
    return all(plain(part) in body for part in quote.split(" ... "))


def count(sid, word):
    return len(re.findall(rf"(?<![\w-]){re.escape(word)}(?![\w-])", printed(sid), re.I))


def pronunciations():
    out = {}
    for row in (SOURCES / "cmudict-words.txt").read_text().split(RULE, 1)[1].strip().split("\n"):
        word, *sounds = row.split()
        out.setdefault(re.sub(r"\(\d\)$", "", word), []).append([s[-1] for s in sounds if s[-1].isdigit()])
    return out


def endings(word):
    """The sounds of a word from its last main vowel on, one string for each way the dictionary says it."""
    out = set()
    for row in (SOURCES / "cmudict-words.txt").read_text().split(RULE, 1)[1].strip().split("\n"):
        name, *sounds = row.split()
        if re.sub(r"\(\d\)$", "", name) == word:
            strong = [i for i, s in enumerate(sounds) if s[-1] in "12"]
            out.add(" ".join(re.sub(r"\d", "", s) for s in sounds[strong[-1]:]) if strong else name)
    return out


def syllables(marked):
    """'FAS-ter than FAI-ries' -> [[('FAS', True), ('ter', False)], ...], one list a word."""
    words = [re.sub(r"[^A-Za-z'’-]", "", w) for w in marked.split()]
    return [[(s.lower(), s == s.upper() and s != "a") for s in w.strip("-").split("-")] for w in words if w.strip("-")]


def scan_problems(row, sounds):
    """The marked line against the saved text (same letters) and the dictionary (syllables; a long word's main stress)."""
    out, words = [], syllables(row["marked"])
    letters = lambda t: re.sub(r"[^a-z]", "", t.lower())
    if row.get("text") and letters(row["marked"]) != letters(lines(row["text"])[row["line"] - 1]):
        out.append(f"the marked line is not line {row['line']} of {row['text']}")
    for word in words:
        name = "".join(s for s, _ in word).replace("’", "'")
        known = sounds.get(name)
        if name in row.get("notInDictionary", []):
            continue
        if not known:
            out.append(f"'{name}' is not in cmudict-words.txt")
        elif not any(len(k) == len(word) and (len(word) == 1 or word[k.index("1")][1]) for k in known if len(k) == 1 or "1" in k):
            out.append(f"'{name}' is marked {word}; the dictionary has {known}")
    flat = [strong for word in words for _, strong in word]
    if len(flat) != row["syllables"] or sum(flat) != row["beats"]:
        out.append(f"{len(flat)} syllables and {sum(flat)} beats, not {row['syllables']} and {row['beats']}")
    return out
