#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""Rate how hard a Spanish text is to read, for the reading ladder of a course.

    uv run learning/tools/rate_book_level.py ~/mystuff/mchatai-library/*-es-en
    uv run learning/tools/rate_book_level.py <folders> --json learning/courses/spanish-1/reading-ladder.json

Each folder is a dual-language Library build (`book.json`, or `book-text.json` before the audio is made).

The measure. A reader who knows the N most common Spanish words can read a sentence when at most one of
its words is new to them. Words are counted by dictionary form (quiero and quieres are one word, querer),
and names of people and places are left out. For each book the tool reports:

  readable at N    the share of sentences such a reader can read, for N = 1,000, 2,000 and 5,000
  words to know    the smallest N at which two sentences in three are readable: the book's level

The level is a count of words, so it means the same thing whichever books are rated together, and it sits
on the same scale as a course ("book 1 teaches about 400 words"). It measures vocabulary and sentence
length together: a long sentence has more chances to hold two new words. It does not see idiom, old
spellings or hard grammar, so read it as a first sort, not a verdict.

How common a word is comes from the list named in `sources.json` (film and television speech).
"""
import argparse
import datetime
import json
import math
import pathlib
import statistics
import sys

import spanish_words as sw

NEW_WORDS_ALLOWED = 1      # a sentence is readable with at most this many new words
SHARE_READABLE = 2 / 3     # a book is at a reader's level when this share of its sentences is readable
MARKS = (1000, 2000, 5000)


def read_sentences(folder):
    """(title, Spanish sentences) from a Library build folder or a book file."""
    path = pathlib.Path(folder).expanduser()
    if path.is_dir():
        found = [path / name for name in ("book.json", "book-text.json") if (path / name).exists()]
        if not found:
            sys.exit(f"{path}: no book.json or book-text.json")
        path = found[0]
    book = json.loads(path.read_text())
    sentences = [s["es"] for chapter in book["chapters"] for track in chapter["tracks"]
                 for s in track["sentences"] if s.get("es")]
    title = book.get("title", {})
    return book.get("id", path.parent.name), title.get("es") or title.get("en") or "", sentences


def sentence_need(sentence, names):
    """The number of common words a reader must know to read this sentence: the rank of its rarest word
    once the allowed new words are set aside. math.inf when a word that counts is not in the list."""
    ranks = sorted({sw.lemma(w): sw.rank(w) or math.inf
                    for w in sw.words(sentence) if w.lower() not in names}.values(), reverse=True)
    return ranks[NEW_WORDS_ALLOWED] if len(ranks) > NEW_WORDS_ALLOWED else 0


def rate(folder):
    book_id, title, sentences = read_sentences(folder)
    names = sw.find_names(sentences)
    lengths = [len(sw.words(s)) for s in sentences]
    needs = sorted(sentence_need(s, names) for s in sentences if sw.words(s))
    level = needs[math.ceil(SHARE_READABLE * len(needs)) - 1]
    return {
        "id": book_id,
        "title": title,
        "words": sum(lengths),
        "sentences": len(needs),
        "medianSentenceWords": statistics.median(lengths),
        "readableAt": {str(n): round(100 * sum(1 for need in needs if need <= n) / len(needs), 1)
                       for n in MARKS},
        "wordsToKnow": None if level == math.inf else level,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folders", nargs="+", help="Library build folders (or book.json files)")
    parser.add_argument("--json", dest="out", help="also write the rows to this file")
    args = parser.parse_args()

    rows = sorted((rate(folder) for folder in args.folders),
                  key=lambda row: (row["wordsToKnow"] is None, row["wordsToKnow"] or 0))
    for rung, row in enumerate(rows, 1):
        row["rung"] = rung

    print(f"A sentence is readable with at most {NEW_WORDS_ALLOWED} new word. "
          f"Words to know: where {SHARE_READABLE:.0%} of sentences are readable.\n")
    print(f"{'rung':>4}  {'book':34} {'words':>7} {'median':>6} "
          + " ".join(f"{f'at {n:,}':>9}" for n in MARKS) + f"  {'words to know':>15}")
    for row in rows:
        shares = " ".join(f"{row['readableAt'][str(n)]:>8.1f}%" for n in MARKS)
        level = f"{row['wordsToKnow']:,}" if row["wordsToKnow"] else "beyond the list"
        print(f"{row['rung']:>4}  {row['id']:34} {row['words']:>7,} {row['medianSentenceWords']:>6g} "
              f"{shares}  {level:>15}")

    if args.out:
        source = sw.SOURCES["spanishFrequency"]
        pathlib.Path(args.out).write_text(json.dumps({
            "_comment": "Made by learning/tools/rate_book_level.py. Do not edit by hand; run the tool again.",
            "measuredOn": datetime.date.today().isoformat(),
            "method": {
                "newWordsAllowedPerSentence": NEW_WORDS_ALLOWED,
                "shareOfSentencesReadable": round(SHARE_READABLE, 3),
                "frequencyList": source["name"],
                "frequencyListSha256": source["sha256"],
            },
            "titles": rows,
        }, ensure_ascii=False, indent=2) + "\n")
        print(f"\nwrote {args.out}")

    levels = [row["wordsToKnow"] for row in rows]
    if len(set(levels)) != len(levels):
        sys.exit("Two books came out at the same level; the measure did not separate them.")


if __name__ == "__main__":
    main()
