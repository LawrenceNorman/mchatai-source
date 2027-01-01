#!/usr/bin/env python3
"""Read a public page, find the line you want to quote, and save it as the book's extract of that source.

    python3 learning/courses/<course id>/tools/fetch.py URL                      # fetch once; say how long the page is
    python3 learning/courses/<course id>/tools/fetch.py URL --find "regex" ...   # print the sentences that match (at most 12)
    python3 learning/courses/<course id>/tools/fetch.py URL --save KEY "exact words from the page" ...
                                                                                 # add their sentences to sources/KEY.txt

A page is fetched once and kept as text in learning/tools/.cache/pages/ (git-ignored), so finding costs nothing more.
--save refuses words that are not on the page: a quote in the book is then a quote. It keeps the whole sentence round
the words, never the whole page. Put the same words in the unit's cite (`quote`), or a number from them in `shown`.
PDFs are read with pdftotext when it is installed. A page that refuses scripts (some .gov sites do) says so: pick
another source, do not type the line from memory.
"""
import datetime
import hashlib
import html
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.request

COURSE = pathlib.Path(__file__).resolve().parents[1]
PAGES = COURSE.parents[1] / "tools" / ".cache" / "pages"
AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"


def norm(t):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("\u00a0", " "), ("\u2009", " "), ("\u202f", " ")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()


def as_text(raw, kind):
    if "pdf" in kind or raw[:5] == b"%PDF-":
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            f.write(raw)
            f.flush()
            try:
                return subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True, check=True).stdout
            except (OSError, subprocess.CalledProcessError):
                sys.exit("this is a PDF and pdftotext is not installed; pick an HTML page of the same source")
    page = raw.decode("utf-8", "replace")
    page = re.sub(r"(?is)<(script|style|noscript|svg|nav|footer|header)\b.*?</\1>", " ", page)
    page = re.sub(r"(?i)<(br|/p|/div|/li|/h\d|/tr|/td|/th)\b[^>]*>", "\n", page)
    return html.unescape(re.sub(r"(?s)<[^>]+>", " ", page))


def page_text(url):
    PAGES.mkdir(parents=True, exist_ok=True)
    kept = PAGES / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".txt")
    if kept.exists():
        return kept.read_text()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "text/html,*/*"}), timeout=40) as r:
            raw, kind = r.read(), r.headers.get("Content-Type", "")
    except Exception as e:
        sys.exit(f"could not read {url}: {e}. Pick another page or source; do not quote from memory.")
    text = "\n".join(norm(l) for l in as_text(raw, kind).split("\n") if norm(l))
    if len(text.split()) < 80:
        sys.exit(f"{url} gave only {len(text.split())} words (it may need a browser). Pick another page or source.")
    kept.write_text(text)
    return text


def sentences(text):
    return [s.strip() for line in text.split("\n") for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"(])", line) if s.strip()]


def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    url, rest = args[0], args[1:]
    text = page_text(url)
    if not rest:
        print(f"{len(text.split()):,} words kept from {url}")
        return
    if rest[0] == "--find":
        shown = 0
        for s in sentences(text):
            if any(re.search(p, s, re.I) for p in rest[1:]):
                print("-", s[:600])
                shown += 1
                if shown == 12:
                    print("(more match; narrow the pattern)")
                    break
        if not shown:
            print("nothing on the page matches")
        return
    if rest[0] == "--save" and len(rest) >= 3:
        key, flat, keep = rest[1], norm(text), []
        for words in rest[2:]:
            if norm(words) not in flat:
                sys.exit(f"not on the page, nothing saved: {words[:90]}")
            hit = [s for s in sentences(text) if norm(words) in norm(s)]
            keep.append(norm(hit[0]) if hit else norm(words))       # words that cross a sentence end are kept as they are
            if hit and norm(words) not in keep[-1]:
                keep[-1] = norm(words)
        saved = COURSE / "sources" / f"{key}.txt"
        saved.parent.mkdir(exist_ok=True)
        old = saved.read_text() if saved.exists() else f"# {url}\n# read {datetime.date.today().isoformat()}; only the lines the book quotes\n"
        new = [k for k in dict.fromkeys(keep) if k not in old]
        saved.write_text(old + "".join(k + "\n" for k in new))
        print(f"sources/{key}.txt: {len(new)} line(s) added")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
