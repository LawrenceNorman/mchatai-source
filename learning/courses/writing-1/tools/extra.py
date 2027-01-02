"""This book's own counts: words, sentences, the longest sentence, and minutes at a stated pace.

How they count (state counts the same way in the book):
  a word      any run of characters between spaces that holds a letter or a digit. "6:00", "don't",
              "early-morning" and "$40" are one word each. A lone dash or bullet is none.
  a sentence  ends at . ? or ! followed by a space or the end of a line. The periods in a.m., p.m., Mr.,
              Mrs., Ms. and Dr. do not end one (so never end a sentence on a.m. or p.m.), and neither does a
              decimal point. A line with no end mark
              (a greeting, a sign-off, a subject line) adds its words but is not a sentence.
  longest     the words in the longest stretch between sentence ends; a line break also ends a stretch.
  minutes     words divided by the words a minute you state.
Markdown quote marks (> at the start of a line) and * are ignored.
"""
import re

_ABBREVIATIONS = re.compile(r"\b(a\.m\.|p\.m\.|Mr\.|Mrs\.|Ms\.|Dr\.)")
_SENTENCE = re.compile(r"\s*(.+?)(?:([.!?])[\"'”’)]*(?=\s|$)|$)")


def _clean(text):
    text = re.sub(r"(?m)^\s*>\s?", "", text).replace("*", "")
    # keep the abbreviation's letters and hide its periods, so that it does not end a sentence
    return _ABBREVIATIONS.sub(lambda m: m.group(1).replace(".", "\u2024"), text)


def _stretches(text):
    """(stretch, ends with an end mark) for every sentence or unmarked line."""
    return [(m.group(0).strip(), bool(m.group(2))) for line in _clean(text).split("\n")
            for m in _SENTENCE.finditer(line.strip()) if words(m.group(0))]


def words(text):
    return sum(1 for t in re.sub(r"(?m)^\s*>\s?", "", text).split() if re.search(r"[A-Za-z0-9]", t))


def sentences(text):
    return sum(1 for _, ended in _stretches(text) if ended)


def longest_sentence(text):
    return max((words(s) for s, _ in _stretches(text)), default=0)


def speaking_minutes(text, words_a_minute):
    """`text` is the words to be said, or their number."""
    count = text if isinstance(text, (int, float)) else words(text)
    return count / words_a_minute
