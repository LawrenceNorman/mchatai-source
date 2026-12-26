#!/usr/bin/env python3
"""A series' landed stories as one book: a small static site, in the order the subjects arrived.

The History Writer lands each story in StoryMaker on its own. This gathers a series into a
companion book for the place's landmark guide (2026-10-05, "Black Seattle"): a contents page
in parts by era, each story's chapters as pages, its notes and sources, a timeline of every
chapter, the guide's landmarks each story names, linked both ways, and a map of the places
the chapters name (book_map.py: landmarks, addresses, corners, parks and cemeteries).

  series_book.py build <stories-dir> <series-id> <out-dir> [--files] [--publish | --review [--drafts]]
                       [--archive <dir> | --archive-url <url>]   a transcribed archive (see below)
                       [--export <book.json>]   also the book's data as JSON, with each picture's file
                                                under <out-dir>, for an ebook or print edition
                                                (mchatai_macOS scripts/library/build_history_ebook.py)
  series_book.py archive <archive-dir> <out-dir> [--book <url> <title>] [--publish] [--front <dir> [--look <id>]]
  series_book.py narration <stories-dir> <series-id> <out.json> [--files]
                       the whole book read aloud, as tracks for the Library's audiobook builder
                       (mchatai_macOS scripts/library/history_book_source.py): every story in the
                       book's order, read back from StoryMaker, a track per introduction and chapter
                                                        the archive as a site of its own
  series_book.py order <stories-dir> <series-id>        the stories in book order, and why
  series_book.py status <stories-dir> <series-id>       what is left to review: each story's waiting
                                                        suggestions (from StoryMaker) and sign-offs

The text is the author's. Each chapter is read from StoryMaker through ./mchatai, so what they
changed there is what the book shows; a chapter they added is in it, one they deleted is not.
--files reads book/ instead: no app needed, but it is what was landed, not what the author has
since changed. Every picture and map is copied next to the page, because a hosted page may load
images only from its own site; a picture with no record in images/index.json is a problem.

Order: each story is placed by the year its subject arrived in the place: the dossier's
earliest `arrival` event that names the place, else its earliest `arrival`, else its first
event. The series' `book` block in series.json holds the title, the introduction, the parts
(year ranges, so a new story files itself) and the companion guide. A year before the first
part's start files into the first part (a life that began before the book's span), and a part
may say where its people arrived (`arrivedIn`, "on Puget Sound") when it is not the series' place.

Publishing (PLAYBOOK §6): without --publish every landed story is built, each marked as a draft,
for the author to read. --publish leaves a story out until project.json records the author's
review (`review.author`), and the community reader's (`review.community`) when
dossier.communityReview is true (unless the series' book records the author's waiver,
`communityReviewWaived`, as Black Seattle's does from 2026-10-11); it also refuses a story with editor suggestions still waiting
in StoryMaker, and any picture the page could not show once hosted.

--review builds the copy community readers are sent: only stories the author has signed off,
with nothing waiting, every page marked as a review copy, kept out of search engines, and
never linked from the landmark guide (its places.json says published: false). With --drafts it
also carries the stories still waiting for the author, each marked as a draft with what it
waits on: the author's "update it with our latest" (2026-10-09), to read new stories there.

--archive <dir> carries a partner archive's transcribed pages as the book's #/archive section
(2026-10-28, the Griot's Archive demo): <dir>/archive.json (its title, credit, method, issues,
each page's agreement score, every name and where it appears) and the issue-<n>.json files it
names (each page's transcript, the words to check, its index), copied to resources/archive/
and fetched only when a reader opens the section. Its wording is the archive's own, in
archive.json; the section is in the top bar only when archive.json says "nav": true.

`archive` builds the same section as a site of its own (2026-10-28: the 1909–1930 publications
outgrew the book's 16 MB deploy), its home the archive's front page, --book linking back to the
book, kept out of search engines without --publish. A book built with --archive-url <url> puts
"Archive ↗" in its top bar and sends its old #/archive/... addresses there, so links already
shared keep working. An issue's id is its place in the archive's order, which only grows.

A quiz under each chapter (Phase QL.4, opt-in): with project.json "quizOnPage": true, or the series'
book "quizOnPage": true, a chapter whose quiz/NN.json is a quiz set v2 (quiz.py) shows it under its
text, headed "Check yourself", as the quiz-block web component (frameworks/web-components/ui/learning/
QuizBlock.js). Without the flag or the files the page is unchanged, byte for byte.

Writes <out-dir>/index.html, <out-dir>/resources/ (pictures, maps) and
<out-dir>/resources/places.json (each landmark id, the stories and chapters that name it: what
the landmark guide reads to link back).
"""
import datetime
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _hw import DOMAINS, HISTORY, Project, load_json, save_json, words  # noqa: E402
from cite import find_shim, sentences, storymaker  # noqa: E402
import book_map  # noqa: E402

READING_WPM = 230
PICTURE_BOX = (1100, 1300)       # fits a 40rem column at twice its width; a tall document stays legible
PORTRAIT_BOX = (480, 600)
JPEG_QUALITY = 72
# A hosted page (mchatai.com) is deployed as TEXT: MiniAppDeploySkill skips binary files, and caps
# a deploy at 200 files, 2 MB each and 16 MB in all. So for --publish and --review each picture
# also goes out as a data: URI in a bundle, resources/pic/<story>.json, fetched when the reader
# nears one of its pictures (the hosted CSP allows data: images). Smaller than the local copies.
HOSTED_BOX = (820, 980)          # 880×1040 until 2026-10-10, when 17 stories reached 13.9 of the 16 MB
HOSTED_QUALITY = 60
# AVIF where sips writes it (macOS 13 on): about half a JPEG's bytes for the same picture (2026-10-09:
# the review copy's 103 pictures, 12.2 MB as JPEG text). Every current browser shows it: Safari 16.4,
# Chrome 85, Firefox 93, Edge 121.
HOSTED_AVIF_QUALITY = 40        # 45 until 2026-10-10 (same reason); newspaper type stays legible at 40
# Matched to sRGB first: sips writes a black-and-white picture as a one-channel AVIF, which Chromium
# will not decode (2026-10-09: three portraits blank in Chromium 145; the same pictures in RGB show).
SRGB = "/System/Library/ColorSync/Profiles/sRGB Profile.icc"
# The pictures travel in bundles: one per story (its pictures and portrait) and one for the map's
# pictures of places, each split before the deploy's 2 MB a file. Fifteen stories carry over 200
# pictures, and the deploy takes 200 files.
BUNDLE_BYTES = 1_800_000
HOSTED_CAPS = {"files": 200, "fileBytes": 2_097_152, "totalBytes": 16_777_216}
YEAR = re.compile(r"\b(1[6-9]\d\d|20\d\d)\b")
SPAN = re.compile(r"(?:,\s*|\s+)(1[6-9]\d\d|20\d\d)(?:(?:\s*[-–]\s*|\s+to\s+)(1[6-9]\d\d|20\d\d))?\s*$")
# A link target may hold one level of parentheses: Wikipedia's "William_Grose_(pioneer)".
TARGET = r"((?:[^()\s]|\([^()\s]*\))+)"
# A picture may carry a size word as its Markdown title, set in StoryMaker: ![caption](url "small").
TITLE = r'(?:\s+"([^"]*)")?'
INLINE = re.compile(r"(!?)\[([^\]]*)\]\(" + TARGET + TITLE + r"\)")
LINKED_IMAGE = re.compile(r"^\[!\[([^\]]*)\]\(" + TARGET + TITLE + r"\)\]\(" + TARGET + r"\)$")
IMAGE = re.compile(r"^!\[([^\]]*)\]\(" + TARGET + TITLE + r"\)$")
SIZES = ("small", "medium", "large", "full")
NOTE = re.compile(r"^[“\"](.+?)[”\"]\s*:\s*([\d,\s]+)\.?\s*$")
SOURCE = re.compile(r"^(\d+)\.\s+(.*)$")
BARE_URL = re.compile(r"https?://[^\s<]+")
LANDMARK = re.compile(r"#/l/(SL-\d+)")
WORD = re.compile(r"[A-Za-z0-9’']+")


# ── text ─────────────────────────────────────────────────────────────────────

def esc(s):
    return html.escape(s or "", quote=True)


def plain(md):
    """Markdown → the words a reader sees: links keep their text, pictures and marks go."""
    md = re.sub(r"!\[[^\]]*\]\(" + TARGET + TITLE + r"\)", "", md)
    md = re.sub(r"\[([^\]]*)\]\(" + TARGET + TITLE + r"\)", r"\1", md)
    return re.sub(r"[*_`#>]", "", md).strip()


def key(text):
    """Comparable form of a paragraph's opening: lower case, plain quotes, single spaces."""
    t = text.lower().translate(str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-"}))
    return " ".join(t.replace('"', " ").split())


def count_words(md):
    return len(WORD.findall(plain(md)))


def blocks(md):
    return [b.strip() for b in re.split(r"\n\s*\n", md.replace("\r\n", "\n")) if b.strip()]


def emphasis(s):
    s = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", s)


def link_attrs(url, ctx, words=True):
    """External and landmark links open beside the book; an in-book link stays. A landmark link
    is counted for the Places page, and marked with a pin when it is words, not a picture."""
    m = LANDMARK.search(url)
    if m and ctx is not None:
        ctx.setdefault("places", []).append(m.group(1))
        cls = ' class="lm"' if words else ""
        return f'{cls} data-l="{esc(m.group(1))}" target="_blank" rel="noopener"'
    if url.startswith("#"):
        return ""
    return ' target="_blank" rel="noopener"'


def safe_url(url):
    """Only addresses a reader's browser should follow: the web, mail, and the book's own routes."""
    return url.startswith(("https://", "http://", "mailto:", "#", "resources/", "file://"))


def inline(text, ctx=None):
    out, pos = [], 0
    for m in INLINE.finditer(text):
        out.append(emphasis(esc(text[pos:m.start()])))
        bang, label, url, _title = m.groups()
        if not safe_url(url):
            out.append(emphasis(esc(label)))       # the words stay; an address like javascript: does not
        elif bang:
            src = ctx["picture"](url, label) if ctx else url
            out.append(img_tag(src, label))
        else:
            out.append(f'<a href="{esc(url)}"{link_attrs(url, ctx)}>{emphasis(esc(label))}</a>')
        pos = m.end()
    out.append(emphasis(esc(text[pos:])))
    return "".join(out)


def img_tag(src, alt):
    """A copied picture is named by data-src and filled in by the page, so a hosted copy can load
    it from its text form; a remote one (a draft's) keeps its src."""
    attr = "data-src" if src.startswith("resources/") else "src"
    return f'<img {attr}="{esc(src)}" alt="{esc(alt)}" loading="lazy">'


def figure(alt, src, href, ctx, size=None):
    if not safe_url(src):
        return f"<p>{inline(alt)}</p>"
    if href and not safe_url(href):
        href = None
    shown = ctx["picture"](src, alt) if ctx else src
    img = img_tag(shown, alt)
    if href:
        img = f'<a href="{esc(href)}"{link_attrs(href, ctx, words=False)}>{img}</a>'
    cls = f' class="size-{size}"' if size in SIZES else ""
    return f'<figure{cls}>{img}<figcaption>{inline(alt)}</figcaption></figure>'


def markers(nums, slug):
    links = ",".join(f'<a href="#/p/{esc(slug)}/sources/{n}">{n}</a>' for n in nums)
    return f'<sup class="src" title="Sources">{links}</sup>'


def render(md, ctx=None, notes=None, slug=""):
    """One part's Markdown as HTML. `notes` [(opening words, [source numbers])] puts each
    paragraph's sources after it, matched on its opening words as the Notes key them."""
    notes = [(key(k), nums) for k, nums in (notes or [])]
    out = []
    for b in blocks(md):
        one = " ".join(b.split("\n"))
        m = LINKED_IMAGE.match(one)
        if m:
            out.append(figure(m.group(1), m.group(2), m.group(4), ctx, (m.group(3) or "").lower()))
            continue
        m = IMAGE.match(one)
        if m:
            if ctx and ctx.get("skip") and urllib.parse.unquote(m.group(2)).split("?")[0] == \
                    urllib.parse.unquote(ctx["skip"]).split("?")[0]:
                ctx["skip"] = None                # the portrait, shown in the page's header instead
                continue
            out.append(figure(m.group(1), m.group(2), None, ctx, (m.group(3) or "").lower()))
            continue
        if one.startswith("#"):
            level = min(len(one) - len(one.lstrip("#")) + 1, 4)
            out.append(f"<h{level}>{inline(one.lstrip('#').strip(), ctx)}</h{level}>")
            continue
        lines = b.split("\n")
        if all(l.lstrip().startswith(">") for l in lines):
            inner = " ".join(l.lstrip()[1:].strip() for l in lines)
            out.append(f"<blockquote><p>{inline(inner, ctx)}</p></blockquote>")
            continue
        if all(re.match(r"^\s*[-*]\s+", l) for l in lines):
            items = "".join(f"<li>{inline(re.sub(r'^\s*[-*]\s+', '', l), ctx)}</li>" for l in lines)
            out.append(f"<ul>{items}</ul>")
            continue
        body = inline(one, ctx)
        opening = key(plain(one))
        for k, nums in notes:
            if k and opening.startswith(k):
                body += markers(nums, slug)
                break
        out.append(f"<p>{body}</p>")
    return "\n".join(out)


def parse_notes(text):
    """The Notes part → [(section title, [(opening words, [numbers])])], in order."""
    sections = []
    for line in [l.strip() for l in text.split("\n")]:
        if not line:
            continue
        m = NOTE.match(line)
        if m:
            nums = [int(n) for n in re.findall(r"\d+", m.group(2))]
            if not sections:
                sections.append(("", []))
            sections[-1][1].append((m.group(1), nums))
        elif line.lower() != "notes" and not line.endswith("."):
            sections.append((line, []))
    return [s for s in sections if s[1]]


def render_notes(sections, slug):
    out = []
    for title, rows in sections:
        out.append(f"<h3>{esc(title)}</h3>" if title else "")
        out.append("<ul class=\"notes\">" + "".join(
            f"<li><span class=\"open\">“{esc(words_)}”</span> {markers(nums, slug)}</li>" for words_, nums in rows)
            + "</ul>")
    return "\n".join(out)


def parse_sources(text):
    rows = []
    for b in blocks(text):
        m = SOURCE.match(" ".join(b.split()))
        if m:
            rows.append((int(m.group(1)), m.group(2)))
    return rows


def render_sources(rows):
    def linkify(s):
        out, pos = [], 0
        for m in BARE_URL.finditer(s):
            url = m.group(0).rstrip(".,;")
            out.append(esc(s[pos:m.start()]))
            out.append(f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(url)}</a>')
            pos = m.start() + len(url)
        out.append(esc(s[pos:]))
        return "".join(out)
    return "<ol class=\"sources\">" + "".join(
        f'<li id="s{n}" value="{n}">{linkify(body)}</li>' for n, body in rows) + "</ol>"


def span(title):
    """'Pioneer Square, 1859-1882' → ('Pioneer Square', 1859, 1882); no years → (title, None, None)."""
    m = SPAN.search(title or "")
    if not m:
        return title, None, None
    start = int(m.group(1))
    end = int(m.group(2)) if m.group(2) else start
    return title[:m.start()].strip(" ,"), start, end


def first_sentence(md, limit=240):
    for b in blocks(md):
        one = " ".join(b.split())
        if one.startswith(("#", ">")) or IMAGE.match(one) or LINKED_IMAGE.match(one):
            continue
        text = plain(one)
        spans = sentences(text)
        s = text[spans[0][0]:spans[0][1]].strip() if spans else text
        return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0] + "…"
    return ""


# ── a story ──────────────────────────────────────────────────────────────────

def year_of(value):
    """A year from a date or a number. BC years read negative ("52 BC" → -52), as richness.py reads
    them, so a book of episodes sorts from the ancient world forward (Pivotal Histories, 2026-10-18)."""
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    from richness import year_of as dated
    y = dated(value)
    if y is not None:
        return y
    m = YEAR.search(str(value or ""))
    return int(m.group(1)) if m else None


def when_label(year):
    return f"{-year} BC" if isinstance(year, int) and year < 0 else (str(year) if year is not None else "")


def arrival(project, place):
    """(year, why) for the year the subject arrived in the place, or, for an episode (a dossier with
    a `when`), the year it happened: a book of episodes runs in the order they happened."""
    d = project.dossier or {}
    if d.get("when"):
        y = year_of(d["when"])
        if y is None:
            y = year_of((d.get("computed") or {}).get("firstEventYear"))
        return y, f"the episode's date ({d['when']})"
    events = [e for e in d.get("events", []) if year_of(e.get("date"))]
    arrivals = sorted((e for e in events if e.get("lifeStage") == "arrival"), key=lambda e: year_of(e["date"]))
    here = [e for e in arrivals if place and place.lower() in (e.get("what") or "").lower()]
    # Born in the place: an event of the birth year that names it. Marjorie Pitter King, born in Seattle in
    # 1921, had been filed under 1944, her return from the Pentagon (2026-10-11).
    born = year_of((d.get("lifespan") or {}).get("born"))
    birth = [e for e in events if born and year_of(e.get("date")) == born and place
             and place.lower() in (e.get("what") or "").lower()]
    if birth and (not here or born < year_of(here[0]["date"])):
        return born, f"born in {place} ({birth[0].get('id')})"
    for pick, why in ((here, f"earliest arrival event naming {place}"), (arrivals, "earliest arrival event")):
        if pick:
            return year_of(pick[0]["date"]), f"{why} ({pick[0].get('id')})"
    first = year_of((d.get("computed") or {}).get("firstEventYear")) or year_of((d.get("lifespan") or {}).get("born"))
    return first, "no arrival event: the dossier's first year"


def story_parts(project, shim, use_files):
    """[{kind, title, text, edited}] in the book's order, and where the text came from."""
    meta = load_json(project.path("project.json"), {}) or {}
    man = load_json(project.path("book", "manifest.json"), {}) or {}
    pid = meta.get("storymakerProject")
    if not use_files and shim and pid:
        got = storymaker(shim, "getProject", projectID=pid)
        if got.get("status") == "ok":
            res = got.get("result") or {}
            intro_ids = {meta.get("introChapterID")} | {
                (c.get("storymaker") or {}).get("chapterID") for c in man.get("chapters", []) if c.get("n") == 0}
            parts = []
            for c in sorted(res.get("chapters", []), key=lambda c: c.get("index", 0)):
                cur = storymaker(shim, "getChapter", projectID=pid, chapterID=c["id"])
                text = (cur.get("result") or {}).get("text")
                if cur.get("status") != "ok" or text is None:
                    return None, f"StoryMaker getChapter {c.get('title')!r}: {cur.get('error')}", {}
                title = c.get("title") or ""
                kind = ("notes" if c["id"] == meta.get("notesChapterID") or title == "Notes" else
                        "sources" if c["id"] == meta.get("sourcesChapterID") or title == "Sources" else
                        "intro" if c["id"] in intro_ids else "chapter")
                parts.append({"kind": kind, "title": title, "text": text, "edited": bool(c.get("authorEdited"))})
            return parts, "StoryMaker", {"pendingSuggestions": res.get("pendingAgentSuggestions") or 0}
        if not use_files:
            return None, f"StoryMaker getProject: {got.get('error')}", {}
    parts = []
    front = man.get("frontmatter") or []          # an episode's Who's who, after the introduction
    for c in man.get("chapters", []):
        with open(project.path(c["file"]), encoding="utf-8") as fh:
            parts.append({"kind": "intro" if c.get("n") == 0 else "chapter", "title": c.get("title") or "",
                          "text": fh.read(), "edited": False})
        if c.get("n") == 0:
            for f in front:
                with open(project.path(f["file"]), encoding="utf-8") as fh:
                    parts.append({"kind": "chapter", "title": f.get("title") or "", "text": fh.read(), "edited": False})
            front = []
    for f in front:
        with open(project.path(f["file"]), encoding="utf-8") as fh:
            parts.insert(0, {"kind": "chapter", "title": f.get("title") or "", "text": fh.read(), "edited": False})
    for a in man.get("appendices", []):
        with open(project.path(a["file"]), encoding="utf-8") as fh:
            parts.append({"kind": (a.get("title") or "").lower(), "title": a.get("title") or "",
                          "text": fh.read(), "edited": False})
    return parts, "book/ (as landed)", {}


def is_portrait(caption, names):
    """True when a caption's first clause is the subject's name, after at most a title:
    "William Grose, the second Black settler", "Seattle City Councilmember Sam Smith, June 1990".
    Not "Powell Barnett (second from left) shown…" (a group), not "Carver Gayton, …" (a grandson),
    not a building that carries the name. A caption that merely mentions the surname is not
    enough: on an identity series a wrong face is worse than none (2026-10-05)."""
    first = re.split(r",|;| — | – ", caption or "", maxsplit=1)[0].strip().rstrip(".")
    for n in names:
        if first == n:
            return True
        if first.endswith(" " + n):
            title = first[:-len(n)].split()
            if title and all(w[:1].isupper() for w in title):
                return True
    return False


def portrait_names(subject, dossier):
    """The subject's names of two words or more that carry the surname."""
    surname = subject.replace('"', " ").split()[-1].lower()
    names = [subject] + [a for a in dossier.get("aliases", []) if isinstance(a, str)]
    return sorted({n for n in names if len(n.split()) >= 2 and surname in n.lower()}, key=len, reverse=True)


def split_title_block(md):
    """The introduction opens with '# Name' and '*years · series*'. The page shows both in its
    own header, so they come off the body; the years line is kept for the contents."""
    bs = blocks(md)
    years = ""
    if bs and bs[0].startswith("# "):
        bs = bs[1:]
    if bs and re.fullmatch(r"\*[^*]+\*", bs[0]):
        years = bs[0].strip("*").split(" · ")[0].strip()
        bs = bs[1:]
    return "\n\n".join(bs), years


class Assets:
    """Copies what a story's text shows into resources/, and maps each URL to its copy."""

    def __init__(self, out, project, slug, problems, pool):
        self.out, self.project, self.slug, self.problems = out, project, slug, problems
        self.pool = pool          # {content hash: published path}: a picture two stories use is stored once
        rows = load_json(project.path("images", "index.json"), []) or []
        self.by_url = {}
        for r in rows:
            for u in (r.get("url"), (r.get("url") or "").split("?")[0], r.get("pageUrl")):
                if u:
                    self.by_url.setdefault(u, r)
        self.done = {}
        self.copied = []          # (images/index.json record, published path), in reading order

    def picture(self, url, alt):
        if url in self.done:
            return self.done[url]
        if url.startswith("file://"):
            path = urllib.parse.unquote(url[len("file://"):])
            maps = self.project.path("images", "maps")
            if os.path.abspath(path).startswith(os.path.abspath(maps) + os.sep) and os.path.isfile(path):
                rel = f"resources/maps/{self.slug}-{os.path.basename(path)}"
                os.makedirs(os.path.join(self.out, "resources", "maps"), exist_ok=True)
                shutil.copyfile(path, os.path.join(self.out, rel))
                self.done[url] = rel
                return rel
            # An approved illustration (domain voice §6) is a recorded picture with a local file.
            if not (self.by_url.get(url) or {}).get("generated"):
                self.problems.append(f"{self.slug}: a picture points at a file outside the story's maps: {url[:120]}")
                return url
        rec = self.by_url.get(url) or self.by_url.get(url.split("?")[0])
        src = self.project.path(rec["file"]) if rec and rec.get("file") else None
        if not src or not os.path.isfile(src):
            self.problems.append(f"{self.slug}: no local copy of the picture “{alt[:60]}” (not in images/index.json); "
                                 "a hosted page cannot show it")
            return url
        with open(src, "rb") as fh:
            digest = hashlib.sha1(fh.read()).hexdigest()
        rel = self.pool.get(digest)
        if rel is None:
            ext = os.path.splitext(src)[1].lower() or ".jpg"
            rel = f"resources/img/{self.slug}/{rec.get('id') or len(self.done)}{ext}"
            shrink(src, os.path.join(self.out, rel), PICTURE_BOX)
            self.pool[digest] = rel
        self.done[url] = rel
        self.copied.append((rec, rel))
        return rel

    def portrait(self, rid):
        """(record, published path) for a picture recorded only as the story's portrait
        (images.py portrait), or None when it has no local copy."""
        rec = next((r for r in load_json(self.project.path("images", "index.json"), []) or []
                    if r.get("id") == rid), None)
        src = self.project.path(rec["file"]) if rec and rec.get("file") else None
        if not src or not os.path.isfile(src):
            self.problems.append(f"{self.slug}: the portrait {rid} has no local copy (images.py portrait records one)")
            return None
        rel = f"resources/img/{self.slug}/{rid}{os.path.splitext(src)[1].lower() or '.jpg'}"
        os.makedirs(os.path.dirname(os.path.join(self.out, rel)), exist_ok=True)
        shutil.copyfile(src, os.path.join(self.out, rel))
        return rec, rel


def dims(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
    w, h = re.search(r"pixelWidth:\s*(\d+)", out), re.search(r"pixelHeight:\s*(\d+)", out)
    return (int(w.group(1)), int(h.group(1))) if w and h else (None, None)


def shrink(src, dst, box, quality=JPEG_QUALITY, crop=None):
    """A copy that fits the box, re-encoded for a reader on a phone, with macOS sips when it is
    there (the tools are standard library only); elsewhere an exact copy. Never enlarged: sips
    scales a small picture UP to a -Z or --resampleWidth size (checked 2026-10-05). `crop` is
    [left, top, width, height] as fractions of the picture: one person out of a group photograph."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not shutil.which("sips"):
        shutil.copyfile(src, dst)
        return
    if crop:
        w, h = dims(src)
        if w and h:
            cut = dst + ".crop" + (os.path.splitext(src)[1] or ".jpg")
            r = subprocess.run(["sips", "--cropToHeightWidth", str(max(1, round(crop[3] * h))),
                                str(max(1, round(crop[2] * w))), "--cropOffset", str(round(crop[1] * h)),
                                str(round(crop[0] * w)), src, "--out", cut], capture_output=True, text=True)
            if r.returncode == 0 and os.path.isfile(cut):
                try:
                    shrink(cut, dst, box, quality)
                finally:
                    os.remove(cut)
                return
    w, h = dims(src)
    args, resized = ["sips"], False
    if w and h:
        scale = min(box[0] / w, box[1] / h)
        if scale < 1:
            args += ["--resampleHeightWidth", str(max(1, round(h * scale))), str(max(1, round(w * scale)))]
            resized = True
    ext = os.path.splitext(dst)[1].lower()
    if ext in (".jpg", ".jpeg"):
        args += ["-s", "formatOptions", str(quality)]
    elif ext == ".avif":
        args += ["-s", "format", "avif", "-s", "formatOptions", str(quality), "--matchTo", SRGB]
    r = subprocess.run(args + [src, "--out", dst], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.isfile(dst) or (not resized and os.path.getsize(dst) >= os.path.getsize(src)):
        shutil.copyfile(src, dst)


MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".gif": "image/gif",
        ".webp": "image/webp"}


def hosted_bytes(src, ext, tmp):
    """(mime, bytes) of a picture as a hosted copy carries it: AVIF when sips wrote one and it came
    out smaller, else the page's own format, shrunk. A GIF that moves keeps its frames."""
    small = os.path.join(tmp, "p" + ext)
    shrink(src, small, HOSTED_BOX, HOSTED_QUALITY)
    with open(small, "rb") as fh:
        best = (MIME[ext], fh.read())
    if ext == ".gif" and best[1].count(b"\x21\xf9\x04") > 1:      # one control block per frame
        return best
    if not os.path.isfile(SRGB):
        return best
    avif = os.path.join(tmp, "p.avif")
    shrink(src, avif, HOSTED_BOX, HOSTED_AVIF_QUALITY)
    if os.path.isfile(avif):
        with open(avif, "rb") as fh:
            data = fh.read()
        # shrink copies the original when sips fails, so the bytes must really be AVIF
        if data[4:12] in (b"ftypavif", b"ftypavis") and len(data) < len(best[1]):
            best = ("image/avif", data)
    return best


def hosted_pictures(out, groups, problems):
    """The copied pictures as data: URIs in text bundles, resources/pic/<group>.json, one per group
    ((name, picture paths): a story's, the map's), split before BUNDLE_BYTES; a picture two groups
    share goes in the first. {picture path: [bundle path, key]}."""
    import base64
    import tempfile
    os.makedirs(os.path.join(out, "resources", "pic"), exist_ok=True)
    pics, done = {}, set()
    for group, rels in groups:
        bundles, cur, size = [], {}, 0
        for rel in sorted(rels):
            if rel in done:
                continue
            done.add(rel)
            src = os.path.join(out, rel)
            ext = os.path.splitext(rel)[1].lower()
            if not os.path.isfile(src) or ext not in MIME:
                problems.append(f"a picture the hosted page cannot carry: {rel}")
                continue
            with tempfile.TemporaryDirectory() as tmp:
                mime, raw = hosted_bytes(src, ext, tmp)
            uri = f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")
            if cur and size + len(uri) > BUNDLE_BYTES:
                bundles.append(cur)
                cur, size = {}, 0
            cur[hashlib.sha1(rel.encode()).hexdigest()[:16]] = (rel, uri)
            size += len(uri) + 24
        if cur:
            bundles.append(cur)
        for i, bundle in enumerate(bundles, 1):
            name = f"resources/pic/{group}" + (f"-{i}" if len(bundles) > 1 else "") + ".json"
            with open(os.path.join(out, name), "w", encoding="ascii") as fh:
                json.dump({key: uri for key, (_, uri) in bundle.items()}, fh, separators=(",", ":"))
            for key, (rel, _) in bundle.items():
                pics[rel] = [name, key]
    return pics


def hosted_caps(out):
    """What the deploy would refuse or drop: the text files under resources/ against its caps."""
    files, total, over = 0, 0, []
    for root, _, names in os.walk(os.path.join(out, "resources")):
        if os.sep + "img" in root:                       # binaries: the deploy skips them anyway
            continue
        for n in names:
            size = os.path.getsize(os.path.join(root, n))
            files += 1
            total += size
            if size > HOSTED_CAPS["fileBytes"]:
                over.append(f"{os.path.relpath(os.path.join(root, n), out)} is {size:,} bytes")
    if files > HOSTED_CAPS["files"]:
        over.append(f"{files} files (the deploy takes {HOSTED_CAPS['files']})")
    if total > HOSTED_CAPS["totalBytes"]:
        over.append(f"{total:,} bytes in all (the deploy takes {HOSTED_CAPS['totalBytes']:,})")
    return files, total, over


# ── a quiz under each chapter ────────────────────────────────────────────────
# Phase QL.4 (mchatai_macOS/docs/QUIZNECT_LEARNING_LAYER_PLAN.md §5 item 1): a chapter with a quiz set v2
# at quiz/NN.json (quiz.py) shows it under its text, headed "Check yourself", as the quiz-block web
# component (frameworks/web-components/ui/learning/QuizBlock.js, inlined into the page). Opt-in: the
# story's project.json "quizOnPage": true, or the series' book block "quizOnPage": true (a story's own
# false then leaves it out). Without the flag, or without quiz files, the page is byte for byte as before.
QUIZ_TYPES = {"mc", "tf", "short", "essay", "spoken"}
QUIZ_PAGE_FIELDS = ("id", "type", "question", "options", "correctAnswer", "explanation", "concept", "level",
                    "difficulty", "source", "rubric", "modelAnswer")     # what the block reads; not the gates' record
QUIZ_BLOCK = os.path.join("ui", "learning", "QuizBlock.js")


def quiz_on_page(meta, book):
    own = (meta or {}).get("quizOnPage")
    return own if isinstance(own, bool) else (book or {}).get("quizOnPage") is True


def quiz_block_source():
    """The component's file: beside history/ in mchatai-source (a Workbench's history link resolved to
    it), else the Workbench's own web-components link."""
    source = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
    for base in (os.path.join(source, "frameworks", "web-components"),
                 os.path.join(os.path.dirname(HISTORY), "frameworks", "web-components"),
                 os.path.join(os.path.dirname(HISTORY), "web-components")):
        if os.path.isfile(os.path.join(base, QUIZ_BLOCK)):
            return os.path.join(base, QUIZ_BLOCK)
    return None


def chapter_numbers(project, rows):
    """Each page chapter's number in the project (chapters/NN.json, quiz/NN.json): the one its title has
    in book/manifest.json, else its place when the page has as many chapters as the manifest (a chapter
    the author renamed in StoryMaker). A Who's who, or a chapter the author added, has none."""
    man = load_json(project.path("book", "manifest.json"), {}) or {}
    numbered = [c for c in man.get("chapters", []) if isinstance(c.get("n"), int) and c["n"] > 0]
    by_title = {key(c.get("title") or ""): c["n"] for c in numbered}
    got = [by_title.get(key(r["title"])) for r in rows]
    if len(rows) == len(numbered):
        got = [n if n is not None or numbered[i]["n"] in got else numbered[i]["n"] for i, n in enumerate(got)]
    return got


def page_quiz(project, n, slug, problems):
    """quiz/NN.json as the page carries it: the set (or the service's whole reply, its `set`), with only
    the questions a reader can answer here and only the fields the block reads. None when there is none."""
    rel = f"quiz/{int(n):02d}.json"
    path = project.path("quiz", f"{int(n):02d}.json")
    if not os.path.isfile(path):
        return None
    try:
        raw = load_json(path)
    except (OSError, ValueError) as e:
        problems.append(f"{slug}: {rel} cannot be read ({type(e).__name__})")
        return None
    qs = raw.get("set") if isinstance(raw, dict) and isinstance(raw.get("set"), dict) else raw
    if not isinstance(qs, dict) or qs.get("schema") != "quiz-set.v2" or not isinstance(qs.get("questions"), list):
        problems.append(f"{slug}: {rel} is not a quiz-set.v2 set")
        return None
    questions = [{k: q[k] for k in QUIZ_PAGE_FIELDS if k in q} for q in qs["questions"]
                 if isinstance(q, dict) and q.get("type") in QUIZ_TYPES and q.get("question")]
    if not questions:
        return None
    # The learner record keys each answer by set id (web-api: letters, digits and hyphens, at most 80).
    sid = str(qs.get("id") or "")
    if not re.fullmatch(r"[A-Za-z0-9-]{1,80}", sid):
        sid = re.sub(r"[^A-Za-z0-9-]+", "-", f"{slug}-ch{int(n):02d}").strip("-")[:80]
    return {"schema": "quiz-set.v2", "id": sid, "title": qs.get("title") or "", "work": qs.get("work") or slug,
            "chapter": qs.get("chapter", int(n)), "questions": questions}


# ── the chapter as a podcast ─────────────────────────────────────────────────
# Phase ED.8 (mchatai_macOS/docs/EDUCATION_CLOUD_SERVICES.md): a chapter with a CHECKED two-voice script at
# podcast/NN.json (the service's podcast-script.v1, or its whole reply) shows "Listen to this chapter" under its
# text, as the podcast-player web component (frameworks/web-components/ui/learning/PodcastPlayer.js, inlined): the
# reader's own browser voices read it, free. Opt-in like the quiz: project.json "podcastOnPage": true, or the
# series' book block. A script that did not pass the service's line check is refused, never shown.
PODCAST_PLAYER = os.path.join("ui", "learning", "PodcastPlayer.js")
PODCAST_SPEAKERS = {"teacher", "learner"}


def podcast_on_page(meta, book):
    own = (meta or {}).get("podcastOnPage")
    return own if isinstance(own, bool) else (book or {}).get("podcastOnPage") is True


def podcast_player_source():
    quiz = quiz_block_source()
    if quiz:
        path = os.path.join(os.path.dirname(quiz), os.path.basename(PODCAST_PLAYER))
        if os.path.isfile(path):
            return path
    return None


def page_podcast(project, n, slug, problems):
    """podcast/NN.json as the page carries it: title and the spoken lines, only from a checked script."""
    rel = f"podcast/{int(n):02d}.json"
    path = project.path("podcast", f"{int(n):02d}.json")
    if not os.path.isfile(path):
        return None
    try:
        raw = load_json(path)
    except (OSError, ValueError) as e:
        problems.append(f"{slug}: {rel} cannot be read ({type(e).__name__})")
        return None
    sc = raw.get("script") if isinstance(raw, dict) and isinstance(raw.get("script"), dict) else raw
    checks = ((sc or {}).get("validation") or {}).get("checks") or [] if isinstance(sc, dict) else []
    if not isinstance(sc, dict) or sc.get("schema") != "podcast-script.v1" or "lines_supported" not in checks:
        problems.append(f"{slug}: {rel} is not a checked podcast-script.v1 (the service's line check must have passed)")
        return None
    sections = []
    for sec in sc.get("sections") or []:
        lines = [{"speaker": l["speaker"], "text": l["text"]} for l in (sec or {}).get("lines") or []
                 if isinstance(l, dict) and l.get("speaker") in PODCAST_SPEAKERS and isinstance(l.get("text"), str) and l["text"].strip()]
        if lines:
            sections.append({"heading": str(sec.get("heading") or ""), "lines": lines})
    if not sections:
        return None
    return {"schema": "podcast-script.v1", "title": str(sc.get("title") or ""), "sections": sections}


def build_story(project, shim, use_files, out, place, problems, pool, lens=None, book=None):
    meta = load_json(project.path("project.json"), {}) or {}
    dossier = project.dossier or {}
    life = dossier.get("lifespan") or {}
    born, died = year_of(life.get("born")), year_of(life.get("died"))
    slug = meta.get("slug") or os.path.basename(project.root)
    parts, origin, extra = story_parts(project, shim, use_files)
    if parts is None:
        problems.append(f"{slug}: {origin}")
        return None
    assets = Assets(out, project, slug, problems, pool)
    ctx = {"picture": assets.picture}
    notes_sections = []
    for p in parts:
        if p["kind"] == "notes":
            notes_sections = parse_notes(p["text"])
    body = [p for p in parts if p["kind"] in ("intro", "chapter")]
    by_title = {key(t): rows for t, rows in notes_sections}

    def notes_for(i, title):
        rows = by_title.get(key(title))
        if rows is None and i < len(notes_sections) and len(notes_sections) == len(body):
            rows = notes_sections[i][1]          # a chapter the author renamed: the same place in order
        return rows or []

    # The portrait opens the introduction in StoryMaker (images.py open). The page shows it beside the
    # story's title already, so the introduction's copy of it is not drawn a second time.
    from images import index as image_index, portrait_pick
    pick0 = portrait_pick(project)[0]
    prow = next((r for r in image_index(project) if r.get("id") == pick0), None) if pick0 else None
    intro, chapters, years, words_total, places, map_places = None, [], "", 0, {}, []
    for i, p in enumerate(body):
        text = p["text"]
        if p["kind"] == "intro":
            text, years = split_title_block(text)
        ctx["skip"] = (prow or {}).get("url") if p["kind"] == "intro" else None
        ctx["places"] = []
        rendered = render(text, ctx, notes_for(i, "Introduction" if p["kind"] == "intro" else p["title"]), slug)
        w = count_words(text)
        words_total += w
        name, start, end = span(p["title"])
        row = {"title": p["title"], "name": name, "start": start, "end": end, "html": rendered, "words": w,
               "edited": p["edited"]}
        if p["kind"] == "intro" and intro is None:
            row["summary"] = first_sentence(text)
            intro = row
        else:
            chapters.append(row)
        n = 0 if row is intro else len(chapters)
        for lid in dict.fromkeys(ctx["places"]):
            places.setdefault(lid, []).append(n)
        # Every place the chapter's words name, for the map (the author's text, as the page shows it).
        map_places += [(n, x) for x in book_map.chapter_places(plain(text), place, lens, born, died)]
    if quiz_on_page(meta, book):
        for row, n in zip(chapters, chapter_numbers(project, chapters)):
            quiz = page_quiz(project, n, slug, problems) if n else None
            if quiz:
                row["quiz"] = quiz
    if podcast_on_page(meta, book):
        for row, n in zip(chapters, chapter_numbers(project, chapters)):
            pod = page_podcast(project, n, slug, problems) if n else None
            if pod:
                row["podcast"] = pod
    sources = next((parse_sources(p["text"]) for p in parts if p["kind"] == "sources"), [])
    subject = meta.get("subject") or meta.get("name") or dossier.get("subject") or slug
    # The author's pick (project.json "portrait": an image id, {"image": id, "crop": [left, top,
    # width, height]}, or null for none), else the first picture in the story whose caption names
    # the subject as its subject. A picture recorded only as the portrait (images.py portrait) is
    # in no chapter: it is copied here, and the story's first page carries its credit.
    pick, crop = meta.get("portrait"), None
    if isinstance(pick, dict):
        pick, crop = pick.get("image"), pick.get("crop")
    if "portrait" in meta:
        hit = next(((rec, rel) for rec, rel in assets.copied if rec.get("id") == pick), None)
        if hit is None and pick:
            hit = assets.portrait(pick)
    else:
        names = portrait_names(subject, dossier)
        hit = next(((rec, rel) for rec, rel in assets.copied if is_portrait(rec.get("caption"), names)), None)
    prec, portrait = hit if hit else (None, None)
    portrait_credit, portrait_permission = "", False
    if portrait:
        from images import credit_line
        small = portrait.rsplit(".", 1)[0] + "-portrait." + portrait.rsplit(".", 1)[1]
        shrink(os.path.join(out, portrait), os.path.join(out, small), PORTRAIT_BOX, crop=crop)
        portrait = small
        portrait_credit = credit_line(prec) + (", cropped" if crop else "")
    portrait_permission = bool(prec and (prec.get("permission") or {}).get("holder")) or any(
        (rec.get("permission") or {}).get("holder") for rec, _ in assets.copied)   # pictures used by permission too
    if not years:
        b, d = year_of(life.get("born")), year_of(life.get("died"))
        years = f"{b or ''}–{d or ''}".strip("–") if (b or d) else ""
    arrived, why = arrival(project, place)
    review = meta.get("review") or {}
    return {
        "slug": slug, "name": subject, "years": years, "arrived": arrived, "arrivedWhy": why,
        "when": str(dossier.get("when") or ""),
        "bornHere": why.startswith("born in"),
        "born": year_of(life.get("born")),
        "summary": (intro or {}).get("summary", ""), "portrait": portrait, "portraitCredit": portrait_credit,
        "portraitPermission": portrait_permission,
        "intro": intro, "chapters": chapters,
        "notes": render_notes(notes_sections, slug), "sources": render_sources(sources), "sourceCount": len(sources),
        "places": places, "mapPlaces": map_places, "mapPictures": list(assets.copied), "words": words_total, "minutes": max(1, round(words_total / READING_WPM)),
        "origin": origin, "edited": sum(1 for p in parts if p["edited"]),
        "pendingSuggestions": extra.get("pendingSuggestions", 0),
        "review": {"author": review.get("author"), "community": review.get("community"),
                   "asStands": bool(review.get("asStands")),
                   "needsCommunity": bool(dossier.get("communityReview"))},
    }


def story_media(project):
    """The parts of a story that went out as a video or a podcast episode, in order: each one's title,
    length and pages, from the story's publishing record (publish.py). Only what is out: a video with
    no upload or an episode not published (or taken down) is left off."""
    meta = load_json(project.path("project.json"), {}) or {}
    pub = meta.get("publishing") or {}
    eps = (load_json(project.path("podcast", "episodes.json"), {}) or {}).get("episodes") or []
    out = []
    for ep in eps:
        r = pub.get(str(ep.get("n"))) or {}
        v, a = r.get("video") or {}, r.get("podcast") or {}
        video = v.get("url", "") if v.get("uploaded") and safe_url(v.get("url", "")) else ""
        # The episode on Spotify when it is there (2026-10-30, the author: the feed "is just an rss xml
        # file and not playable … publish on spotify and then link to those episodes").
        page = a.get("spotify") if safe_url(a.get("spotify", "")) else a.get("url", "")
        audio = page if a.get("published") and not a.get("unpublished") and safe_url(page) else ""
        if video or audio:
            out.append({"n": ep.get("n"), "title": ep.get("title", ""), "minutes": round(ep.get("minutes") or 0),
                        "video": video, "audio": audio})
    return out


def publishable(story, community=True):
    """Why a story may not be published yet ([] when it may). `community=False` asks only what a
    review copy needs: the author's sign-off, with nothing waiting."""
    why = []
    rv = story["review"]
    if not rv.get("author"):
        why.append("the author signs it off (review.author in project.json)")
    if community and rv.get("needsCommunity") and not rv.get("community"):
        why.append("a reader from the community has read it (review.community in project.json)")
    # `review.asStands` (2026-10-21): the author published the text as it stands, the one his podcast
    # and videos read, and left the book editor's suggestions for later. They are still reported.
    if story.get("pendingSuggestions") and not rv.get("asStands"):
        n = story["pendingSuggestions"]
        why.append(f"the {n} editor suggestion{'s' if n != 1 else ''} waiting in StoryMaker are settled")
    return why


# ── the book ─────────────────────────────────────────────────────────────────

def series_entry(series_id):
    from _hw import series_entry as find
    return find(series_id)


def landed_projects(stories_dir, series_id):
    out = []
    for name in sorted(os.listdir(stories_dir)):
        root = os.path.join(stories_dir, name)
        meta = load_json(os.path.join(root, "project.json"), None)
        # project.json `alsoIn` puts a story in a second book too (2026-11-05: George Bush and Nettie Asberry
        # open Black Washington as well as telling their part of Black Seattle)
        if isinstance(meta, dict) and (meta.get("series") == series_id or series_id in (meta.get("alsoIn") or [])) and \
                os.path.isfile(os.path.join(root, "book", "manifest.json")):
            out.append(Project(root))
    # A story told again (project.json `tellingOf`: Alesia's second telling, 2026-10-19) stands in
    # the book in place of the telling it names, which stays in its folder and in StoryMaker.
    retold = {(load_json(p.path("project.json"), {}) or {}).get("tellingOf") for p in out}
    return [p for p in out if os.path.basename(p.root) not in retold]


def part_for(year, parts):
    for i, p in enumerate(parts):
        lo, hi = p.get("from"), p.get("to")
        if year is not None and (lo is None or year >= lo) and (hi is None or year <= hi):
            return i
    # Before the first part: the first part. The Bush family settled on Puget Sound in 1845, and a
    # dossier with no arrival event dates its story from a birth year, which fell into the LAST
    # part (2026-10-08).
    if year is not None and parts and parts[0].get("from") is not None and year < parts[0]["from"]:
        return 0
    return len(parts) - 1 if parts else 0


def order_key(story, campaigns=None):
    """A story by the year its subject arrived; a campaign's season at its campaign's first year,
    then in episode order, so the war reads as one run of the book."""
    c = (campaigns or {}).get(story.get("campaign"))
    if c:
        return (c["start"] if c["start"] is not None else 9999, 9999, c["title"], story["episode"])
    return (story["arrived"] if story["arrived"] is not None else 9999, story["born"] or 9999, story["name"], 0)


def campaigns_of(series_id):
    """{story folder: (campaign, season)} from every campaign file of the series (a domain's
    campaigns/<id>.json, domains/pivotal-history/campaign.md): one war told as a book of seasons. A
    season names its folder by `story` (a telling already published: Alesia's) or by `slug`."""
    out = {}
    if not os.path.isdir(DOMAINS):
        return out
    for dom in sorted(os.listdir(DOMAINS)):
        folder = os.path.join(DOMAINS, dom, "campaigns")
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            camp = load_json(os.path.join(folder, name), None) if name.endswith(".json") else None
            if not isinstance(camp, dict) or camp.get("series") != series_id:
                continue
            for season in camp.get("seasons", []):
                out[season.get("story") or season["slug"]] = (camp, season)
    return out


def companion_names(book):
    """{landmark id: (name, address)} from the companion guide's place pack (`companion.pack`, a
    path inside mchatai-source), so the Places page uses the guide's own names."""
    rel = (book.get("companion") or {}).get("pack") or ""
    data = load_json(os.path.join(os.path.dirname(HISTORY), rel), None) if rel else None
    rows = data.get("places", []) if isinstance(data, dict) else []
    return {r["id"]: (r.get("name") or r["id"], r.get("address") or "") for r in rows if r.get("id")}


def cmd_order(stories_dir, series_id):
    entry, place = series_entry(series_id)
    if not entry:
        print(f"no series {series_id!r} in series.json")
        return 2
    rows = []
    for project in landed_projects(stories_dir, series_id):
        meta = load_json(project.path("project.json"), {}) or {}
        year, why = arrival(project, place)
        life = (project.dossier or {}).get("lifespan") or {}
        name = meta.get("subject") or meta.get("name") or (project.dossier or {}).get("subject") or os.path.basename(project.root)
        rows.append((year if year is not None else 9999, year_of(life.get("born")) or 9999, name, why))
    parts = (entry.get("book") or {}).get("parts", [])
    for year, _, name, why in sorted(rows):
        part = parts[part_for(year, parts)]["title"] if parts else ""
        print(f"{when_label(year) if year != 9999 else '????':>7}  {name:<28} {part:<28} {why}")
    return 0


def cmd_narration(stories_dir, series_id, out_path, use_files=False):
    """The book as one audiobook (2026-10-30, Black Seattle Vol 1: "an audio book version at the end with
    my Ollama Easton voice reading it"): the stories in the book's order (cmd_order), each read back
    from StoryMaker by narration.py, so the author's edits are what is heard. A track per introduction
    and chapter; a story's first track says its name, and the first story of a part says the part
    first. The Notes and Sources are not read: one line at the end says where they are."""
    import narration
    from campaign_book import NUMBERS, said
    entry, place = series_entry(series_id)
    if not entry or not entry.get("book"):
        print(f"series.json has no `book` block for {series_id!r}")
        return 2
    book = entry["book"]
    parts = book.get("parts", [])
    rows = []
    for project in landed_projects(stories_dir, series_id):
        meta = load_json(project.path("project.json"), {}) or {}
        year, _ = arrival(project, place)
        life = (project.dossier or {}).get("lifespan") or {}
        name = meta.get("subject") or meta.get("name") or (project.dossier or {}).get("subject") or os.path.basename(project.root)
        rows.append((year if year is not None else 9999, year_of(life.get("born")) or 9999, name, project))
    rows.sort(key=lambda r: r[:3])
    tracks, last_part = [], None
    for year, _, name, project in rows:
        slug = os.path.basename(project.root)
        data = narration.build(project, use_files, credit=False)
        i = part_for(year if year != 9999 else None, parts) if parts else 0
        opens_part = parts and i != last_part
        word = NUMBERS[i + 1] if i + 1 < len(NUMBERS) else str(i + 1)
        for k, ep in enumerate(data["episodes"]):
            lines = [dict(x, text=said(x["text"])) for x in ep["lines"][1:]]   # the first is the heading
            if k == 0:
                head = (f"Part {word}. {parts[i]['title']}. " if opens_part else "") + f"{name}."
                track = {"title": f"{name} · {ep['title']}", "spoken": said(head), "partStart": bool(opens_part)}
            else:
                # A colon in a heading is said as a stop: Easton voiced one as a pause it then lost its
                # place in (Caesar in Gaul, 2026-10-29); "Clay County to the Columbia: why he went north".
                track = {"title": ep["title"], "spoken": said(f"{ep['title']}.").replace(": ", ". ")}
            track.update({"part": i + 1, "story": slug, "lines": lines, "words": sum(words(x["text"]) for x in lines)})
            tracks.append(track)
        last_part = i
        print(f"  {when_label(year) if year != 9999 else '????':>7}  {name:<28} {len(data['episodes'])} tracks, read from {data['origin']}")
    out = {"series": series_id, "title": book.get("title") or entry.get("title"), "subtitle": book.get("subtitle", ""),
           "tracks": tracks,
           "sourcesLine": "The sources for every life in this book are listed after it in the written edition.",
           "words": sum(t["words"] for t in tracks)}
    save_json(out_path, out)
    print(f"{len(tracks)} tracks, {out['words']:,} words (~{out['words'] / 150 / 60:.1f} h at 150 a minute) → {out_path}")
    return 0


def cmd_status(stories_dir, series_id):
    """One line per landed story: suggestions waiting in StoryMaker, parts the author edited, and
    the sign-offs project.json records. "Is everything reviewed?" without opening each project
    (Lawrence, 2026-10-05: "there is no global way of knowing if all of the review items have
    been completed")."""
    projects = landed_projects(stories_dir, series_id)
    if not projects:
        print(f"no landed stories of {series_id!r} under {stories_dir}")
        return 2
    shim = find_shim(projects[0])
    waiting_total = 0
    for project in projects:
        meta = load_json(project.path("project.json"), {}) or {}
        name = meta.get("subject") or meta.get("name") or os.path.basename(project.root)
        waiting = edited = parts = "?"
        if shim and meta.get("storymakerProject"):
            got = storymaker(shim, "getProject", projectID=meta["storymakerProject"])
            res = got.get("result") or {}
            if got.get("status") == "ok":
                waiting = res.get("pendingAgentSuggestions") or 0
                chapters = res.get("chapters", [])
                edited, parts = sum(1 for c in chapters if c.get("authorEdited")), len(chapters)
                waiting_total += waiting
        rv = meta.get("review") or {}
        needs = bool((project.dossier or {}).get("communityReview"))
        signs = [f"author {rv['author']}" if rv.get("author") else "author: not yet"]
        if needs:
            signs.append(f"community {rv['community'].get('date', '')}".strip() if isinstance(rv.get("community"), dict)
                         else "community reader: not yet")
        print(f"{name:<30} {str(waiting):>3} waiting   edited {edited}/{parts}   " + " · ".join(signs))
    print("\nnothing waiting in StoryMaker" if waiting_total == 0 else f"\n{waiting_total} suggestion(s) waiting in all")
    return 0


def copy_archive(src, out, problems):
    """The archive's JSON files into resources/archive/; what the page needs to find them."""
    try:
        meta = load_json(os.path.join(src, "archive.json"), None)
    except ValueError:
        meta = None
    if not meta or not meta.get("issues"):
        problems.append(f"--archive {src}: no archive.json with issues")
        return None
    dst = os.path.join(out, "resources", "archive")
    os.makedirs(dst, exist_ok=True)
    files = [f for i in meta["issues"] if i for f in (i.get("files") or [i["file"]])] + (meta.get("nameFiles") or [])
    # Lists of people drawn from the archive and the book's research (archive.json `lists`, 2026-11-02:
    # the Quarter Century Club of 1917 and the long list, for the archive's partner to see)
    lists = [x for x in meta.get("lists") or [] if isinstance(x, dict) and x.get("id") and x.get("file")]
    files += [x["file"] for x in lists]
    # files that live in companion pages (archive.json `dataFiles`, 2026-12-20) are fetched from there, not copied
    elsewhere = set(((meta.get("dataFiles") or {}).get("where") or {}))
    for name in ["archive.json"] + files:
        if not os.path.isfile(os.path.join(src, name)):
            problems.append(f"--archive {src}: {name} is missing")
            continue
        if name not in elsewhere:
            shutil.copyfile(os.path.join(src, name), os.path.join(dst, name))
    return {"title": meta.get("title") or "Archive", "nav": bool(meta.get("nav")),
            "lists": [{"id": x["id"], "nav": x.get("nav") or x.get("title") or x["id"]} for x in lists],
            "src": "resources/archive/archive.json", "credit": meta.get("credit", ""),
            "creditUrl": meta.get("creditUrl", "") if safe_url(meta.get("creditUrl", "")) else ""}


def cmd_archive(src, out, book_url=None, book_title=None, publish=False, front=None, look=None):
    """The archive as a site of its own: its front page is the archive's, linking back to the book.
    With `front` (archive_front.py) it opens on the partner's own page, in one of its looks."""
    res = os.path.join(out, "resources")
    if os.path.isdir(res):
        if set(os.listdir(res)) - {"archive", "img", "pic"}:
            print(f"{res} holds more than an archive: choose another out-dir")
            return 2
        shutil.rmtree(res)
    problems = []
    arc = copy_archive(src, out, problems)
    if not arc:
        print("\n".join(problems))
        return 2
    meta = load_json(os.path.join(src, "archive.json"), {})
    arc["standalone"] = True
    if book_url and safe_url(book_url):
        arc["book"] = {"url": book_url, "title": book_title or "The book"}
    data = {"pics": {}, "parts": [], "stories": {}, "order": [], "places": {}, "map": None, "archive": arc,
            "book": {"title": arc["title"], "subtitle": meta.get("kicker", ""), "noun": ["life", "lives"],
                     "channels": {}, "place": "", "intro": " ".join(meta.get("about") or [])[:300], "companion": {},
                     "canonical": "", "generated": datetime.date.today().isoformat(), "publish": publish,
                     "reviewCopy": False}}
    mount = ""
    if front:
        import archive_front
        try:
            arc["front"], data["pics"], mount = archive_front.build(
                front, look, src, os.path.join(os.path.dirname(os.path.abspath(src)), "issues"), out,
                shrink, hosted_pictures, problems)
        except ValueError as e:
            print(e)
            return 2
        data["book"].update(title=arc["front"].get("title") or arc["title"], intro="",
                            subtitle=arc["front"].get("description") or data["book"]["subtitle"])
    html_ = page(data)
    if mount:
        head, _, tail = html_.rpartition("</body>")
        html_ = head + mount + "</body>" + tail
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(html_)
    files, total, over = hosted_caps(out)
    c = meta.get("counts") or {}
    print(f"archive: {c.get('publications', len(meta.get('issues') or []))} publications, {c.get('pages', '?')} pages, "
          f"{c.get('people', '?')} people → {out}; hosted copy: {files} text files, {total:,} bytes")
    problems += [f"over the deploy's cap: {o}" for o in over]
    for p in problems:
        print(f"  problem: {p}")
    return 1 if problems else 0


def cmd_build(stories_dir, series_id, out, use_files=False, publish=False, review=False, drafts=False, archive=None,
              archive_url=None, export=None):
    entry, place = series_entry(series_id)
    if not entry or not entry.get("book"):
        print(f"series.json has no `book` block for {series_id!r}")
        return 2
    book = entry["book"]
    projects = landed_projects(stories_dir, series_id)
    if not projects:
        print(f"no landed stories of {series_id!r} under {stories_dir}")
        return 2
    shim = None if use_files else find_shim(projects[0])
    if not use_files and not shim:
        print("no ./mchatai shim above the stories (run with --files to build from book/)")
        return 2
    res = os.path.join(out, "resources")
    if os.path.isdir(res):
        if not os.path.isfile(os.path.join(res, "places.json")):
            print(f"{res} exists and is not a book's (no places.json): choose another out-dir")
            return 2
        shutil.rmtree(res)
    os.makedirs(os.path.join(out, "resources"), exist_ok=True)
    problems, stories, held, pool = [], [], [], {}
    # A war told in seasons (campaign.md) is one entry of the contents, its seasons in episode order and
    # filed into the part its first season falls in: "Caesar in Gaul", Alesia's telling its eighth part.
    from campaign_book import short_title
    seasons, campaigns = campaigns_of(series_id), {}
    for project in projects:
        story = build_story(project, shim, use_files, out, place, problems, pool, entry.get("survey") or {}, book)
        if story is None:
            continue
        story["media"] = story_media(project)
        hit = seasons.get(os.path.basename(project.root))
        if hit:
            camp, season = hit
            story.update(campaign=camp["id"], episode=season["episode"], label=short_title(camp, season))
        # The author may publish on his own review (book.communityReviewWaived, 2026-10-11).
        why = publishable(story, community=not review and not book.get("communityReviewWaived"))
        if (publish or review) and why and not (review and drafts):
            held.append((story["name"], why))
            continue
        story["draft"] = bool(why)
        # A review copy's readers need what it waits on, not where that is recorded.
        story["draftWhy"] = [re.sub(r"\s*\([^)]*\)", "", w) for w in why] if review else why
        stories.append(story)
    files = {camp["id"]: camp for camp, _ in seasons.values()}
    for st in stories:
        if st.get("campaign"):
            camp = files[st["campaign"]]
            c = campaigns.setdefault(st["campaign"], {
                "title": camp.get("title", ""), "subtitle": camp.get("subtitle", ""), "span": camp.get("span", ""),
                "question": camp.get("question", ""), "seasons": len(camp.get("seasons", [])), "stories": [],
                "start": None})
            if st["arrived"] is not None and (c["start"] is None or st["arrived"] < c["start"]):
                c["start"] = st["arrived"]
    stories.sort(key=lambda st: order_key(st, campaigns))
    for st in stories:
        if st.get("campaign"):
            campaigns[st["campaign"]]["stories"].append(st["slug"])
    parts_cfg = book.get("parts", [])
    parts = [{"title": p.get("title", ""), "from": p.get("from"), "to": p.get("to"), "stories": []} for p in parts_cfg]
    if not parts:
        parts = [{"title": "", "from": None, "to": None, "stories": []}]
    for s in stories:
        i = part_for(campaigns[s["campaign"]]["start"] if s.get("campaign") else s["arrived"], parts_cfg)
        parts[i]["stories"].append(s["slug"])
        # Where this part's people arrived, when it is not the series' place: the Bushes arrived
        # "on Puget Sound" in 1845, six years before Seattle began.
        if i < len(parts_cfg) and parts_cfg[i].get("arrivedIn"):
            s["arrivedIn"] = parts_cfg[i]["arrivedIn"]
    names = companion_names(book)
    places = {}
    for s in stories:
        for lid, chapter_ns in s["places"].items():
            for n in chapter_ns:
                places.setdefault(lid, {"name": names.get(lid, (lid, ""))[0], "address": names.get(lid, ("", ""))[1],
                                        "refs": []})
                ref = [s["slug"], n]
                if ref not in places[lid]["refs"]:
                    places[lid]["refs"].append(ref)
    notes = []
    # Pictures used by the holders' permission, non-commercially (images.json `permission`): only in a
    # book that says it is non-commercial, and always listed, so a paid edition knows what to clear.
    by_permission = [s["name"] for s in stories if s.get("portraitPermission")]
    if by_permission and not book.get("nonCommercial"):
        problems.append("pictures used by permission (non-commercial) in a book not marked nonCommercial: "
                        + ", ".join(by_permission))
    elif by_permission:
        notes.append(f"{len(by_permission)} stories with pictures used by permission, non-commercially: {', '.join(by_permission)}")
    # A book whose places are not the landmark guide's (Pivotal Histories: Alesia, Midway) has no
    # places map: book_map draws on the guide's Seattle basemap (`placesMap: false`).
    the_map = book_map.build(stories, projects[0], out, notes) if book.get("placesMap", True) else None
    place_photos = the_map.pop("_photosUsed", []) if the_map else []
    generated = datetime.date.today().isoformat()
    pics = {}
    if publish or review:
        # Only what the copy shows, a bundle per story (its pictures and portrait) and one for the map's
        # pictures of places: a held story's pictures were copied while it was built, and counted
        # against the deploy's cap (2026-10-09).
        groups = [(s["slug"], {rel for _, rel in s.get("mapPictures") or []}
                   | ({s["portrait"]} if s.get("portrait") else set())) for s in stories]
        pics = hosted_pictures(out, groups + [("places", set(place_photos))], problems)
        # A hosted page shows its pictures from their text copies, so the binary copies leave the folder:
        # the deploy is text only, and its security scan refused a JPEG whose bytes happened to read as
        # text with a script-like pattern in them (2026-10-09, resources/places/SL-0094-guide.jpg).
        for sub in ("img", "places"):
            shutil.rmtree(os.path.join(out, "resources", sub), ignore_errors=True)
    quiz_js, quizzed = None, sum(1 for s in stories for c in s["chapters"] if c.get("quiz"))
    if quizzed:
        src = quiz_block_source()
        if src:
            with open(src, encoding="utf-8") as fh:
                quiz_js = fh.read()
        else:
            problems.append(f"quizOnPage: the quiz-block component is missing (frameworks/web-components/{QUIZ_BLOCK}), "
                            "so no chapter shows its quiz")
            for s in stories:
                for c in s["chapters"]:
                    c.pop("quiz", None)
    podcast_js, voiced = None, sum(1 for s in stories for c in s["chapters"] if c.get("podcast"))
    if voiced:
        src = podcast_player_source()
        if src:
            with open(src, encoding="utf-8") as fh:
                podcast_js = fh.read()
        else:
            problems.append(f"podcastOnPage: the podcast-player component is missing (frameworks/web-components/{PODCAST_PLAYER}), "
                            "so no chapter shows its podcast")
            for s in stories:
                for c in s["chapters"]:
                    c.pop("podcast", None)
    client = load_json(os.path.join(os.path.dirname(os.path.abspath(out)), "client.json"), {}) or {}
    channels = {k: v for k, v in (client.get("media") or {}).items() if isinstance(v, str) and safe_url(v)}
    data = {
        "pics": pics,
        "book": {"title": book.get("title") or entry.get("title"), "subtitle": book.get("subtitle", ""),
                 "noun": book.get("storyNoun") or ["life", "lives"], "channels": channels,
                 "place": place,
                 "intro": book.get("intro", ""), "companion": book.get("companion") or {},
                 "links": [x for x in book.get("links") or [] if isinstance(x, dict) and x.get("title") and safe_url(x.get("url") or "")],
                 "canonical": book.get("canonical", "") if publish else "", "generated": generated,
                 "publish": publish, "reviewCopy": review},
        "parts": [p for p in parts if p["stories"]],
        "stories": {s["slug"]: {k: v for k, v in s.items()
                                if k not in ("review", "arrivedWhy", "origin", "born", "mapPlaces", "mapPictures",
                                             "portraitPermission")}
                    for s in stories},
        "order": [s["slug"] for s in stories],
        "campaigns": {k: {f: v for f, v in c.items() if f != "start"} for k, c in campaigns.items()},
        "places": places,
        "map": the_map,
    }
    if archive:
        data["archive"] = copy_archive(archive, out, problems)
    elif archive_url:
        if safe_url(archive_url):
            data["archive"] = {"title": "Archive", "nav": True, "url": archive_url}
        else:
            problems.append(f"--archive-url {archive_url!r} is not a web address")
    base = (book.get("canonical") or "").rstrip("/") + "/" if book.get("canonical") else ""
    index = {lid: {"name": p["name"], "stories": [
        {"name": data["stories"][slug]["name"], "slug": slug, "chapter": n,
         "title": (data["stories"][slug]["intro"] or {}).get("title", "Introduction") if n == 0
         else data["stories"][slug]["chapters"][n - 1]["title"],
         "url": f"{base}#/p/{slug}" + (f"/{n}" if n else "")} for slug, n in p["refs"]]}
        for lid, p in places.items()}
    with open(os.path.join(out, "resources", "places.json"), "w", encoding="utf-8") as fh:
        json.dump({"book": data["book"]["title"], "url": base, "generated": generated, "published": publish,
                   "places": index},
                  fh, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page(data, quiz_js, podcast_js))
    if quiz_js:
        print(f"quizzes: {quizzed} chapter(s) show a quiz under their text (\"Check yourself\")")
    if podcast_js:
        print(f"podcasts: {voiced} chapter(s) can be listened to under their text (\"Listen to this chapter\")")
    if export:
        # The same book as data, for an ebook or a print edition (2026-10-30, Black Seattle Vol 1): the
        # stories as the page shows them, their parts in order, and the series' own settings.
        with open(export, "w", encoding="utf-8") as fh:
            json.dump(dict(data, out=os.path.abspath(out), series=series_id,
                           nonCommercial=bool(book.get("nonCommercial")), permissionPictures=by_permission),
                      fh, ensure_ascii=False, indent=1)
        print(f"export: {export}")
    if publish or review:
        files, total, over = hosted_caps(out)
        print(f"hosted copy: {files} text files, {total:,} bytes ({len(pics)} pictures as text)")
        problems += [f"over the deploy's cap: {o}" for o in over]
    print(f"{len(stories)} stories, {sum(len(s['chapters']) for s in stories)} chapters, "
          f"{sum(s['words'] for s in stories):,} words, {len(places)} landmarks → {out}")
    if the_map:
        print(f"map: {len(the_map['pins'])} places pinned ({sum(1 for p in the_map['pins'] if p.get('p'))} with pictures), "
              f"{len(the_map['unplaced'])} listed without a pin")
    for n in notes:
        print(f"  note: {n}")
    for s in stories:
        flag = "draft" if s["draft"] else "ready"
        extra = []
        if s["edited"]:
            extra.append(f"{s['edited']} part(s) edited by the author")
        if s["pendingSuggestions"]:
            extra.append(f"{s['pendingSuggestions']} suggestion(s) waiting")
        print(f"  {when_label(s['arrived']) or '????':>7}  {s['name']:<28} {flag:<6} {s['origin']}"
              + (f"; {', '.join(extra)}" if extra else ""))
    for name, why in held:
        print(f"  held   {name}: {'; '.join(why)}")
    for p in problems:
        print(f"  problem: {p}")
    if (publish or review) and problems:
        print("refused: a published book or a review copy cannot carry these problems")
        return 1
    return 0


# ── the page ─────────────────────────────────────────────────────────────────

def page(data, quiz_js=None, podcast_js=None):
    book = data["book"]
    desc = book.get("subtitle") or book.get("intro", "")[:160]
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    canonical = book.get("canonical") or ""
    html_ = (TEMPLATE.replace("__TITLE__", esc(book["title"]))
             .replace("__DESC__", esc(desc))
             .replace("__CANONICAL__", f'<link rel="canonical" href="{esc(canonical)}">' if canonical else "")
             .replace("__ROBOTS__", "" if book.get("publish") else '<meta name="robots" content="noindex">')
             .replace("__DATA__", payload))
    if not quiz_js and not podcast_js:
        return html_
    # Only a book with a chapter quiz (or podcast) carries the component: after the page's own script, so route()
    # has drawn the chapter before it mounts under it. The podcast mounts after the quiz, so it sits between the
    # text and "Check yourself".
    head, _, tail = html_.rpartition("</body>")
    mounts = QUIZ_MOUNT.replace("__QUIZJS__", quiz_js.replace("</", "<\\/")) if quiz_js else ""
    if podcast_js:
        mounts += PODCAST_MOUNT.replace("__PODJS__", podcast_js.replace("</", "<\\/"))
    return head + mounts + "</body>" + tail


QUIZ_MOUNT = r"""<style>
.quiz-sec{margin-top:34px}
.quiz-sec h2{margin:0 0 12px;font:600 22px/1.3 var(--serif)}
quiz-block{--quiz-accent:var(--accent);--quiz-bg:var(--panel);--quiz-text:var(--ink);--quiz-muted:var(--muted);
  --quiz-line:var(--line);--quiz-ok:var(--ok);--quiz-ok-soft:var(--ok-soft);--quiz-bad:var(--bad);--quiz-bad-soft:var(--bad-soft);
  --quiz-on-accent:var(--ground);--quiz-radius:12px;--quiz-font:16px/1.5 var(--sans)}
</style>
<script>__QUIZJS__</script>
<script>
// A chapter's quiz under its text (series_book.py, Phase QL.4). Runs after route() on every page change.
function quizMount(){
  const parts = (location.hash || "#/").replace(/^#\/?/, "").split("/").filter(Boolean);
  if (parts[0] !== "p" || !/^\d+$/.test(parts[2] || "") || +parts[2] === 0) return;
  const s = S[parts[1]], c = s && s.chapters[+parts[2] - 1];
  const prose = document.querySelector("#view article.story > .prose");
  if (!c || !c.quiz || !prose || !window.customElements || !customElements.get("quiz-block")) return;
  const sec = document.createElement("section"), h = document.createElement("h2"), qb = document.createElement("quiz-block");
  sec.className = "quiz-sec";
  sec.setAttribute("aria-labelledby", "quiz-h");
  h.id = "quiz-h";
  h.textContent = "Check yourself";
  qb.quizSet = c.quiz;
  sec.append(h, qb);
  prose.after(sec);
}
window.addEventListener("hashchange", quizMount);
quizMount();
</script>
"""


PODCAST_MOUNT = r"""<style>
.pod-sec{margin-top:34px}
.pod-sec h2{margin:0 0 12px;font:600 22px/1.3 var(--serif)}
podcast-player{--pod-accent:var(--accent);--pod-bg:var(--panel);--pod-text:var(--ink);--pod-muted:var(--muted);
  --pod-line:var(--line);--pod-on-accent:var(--ground);--pod-radius:12px;--pod-font:16px/1.5 var(--sans)}
</style>
<script>__PODJS__</script>
<script>
// A chapter's podcast under its text (series_book.py, Phase ED.8). Runs after route() on every page change.
function podcastMount(){
  const parts = (location.hash || "#/").replace(/^#\/?/, "").split("/").filter(Boolean);
  if (parts[0] !== "p" || !/^\d+$/.test(parts[2] || "") || +parts[2] === 0) return;
  const s = S[parts[1]], c = s && s.chapters[+parts[2] - 1];
  const prose = document.querySelector("#view article.story > .prose");
  if (!c || !c.podcast || !prose || !window.customElements || !customElements.get("podcast-player")) return;
  const sec = document.createElement("section"), h = document.createElement("h2"), pp = document.createElement("podcast-player");
  sec.className = "pod-sec";
  sec.setAttribute("aria-labelledby", "pod-h");
  h.id = "pod-h";
  h.textContent = "Listen to this chapter";
  pp.script = c.podcast;
  sec.append(h, pp);
  prose.after(sec);
}
window.addEventListener("hashchange", podcastMount);
podcastMount();
</script>
"""


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
__CANONICAL__
__ROBOTS__
<meta property="og:type" content="book">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__DESC__">
<meta name="color-scheme" content="light dark">
<style>
:root{
  --ground:#f6f4ee; --panel:#fffdf8; --ink:#1c2227; --muted:#5d6970; --line:#e3ddd0;
  --accent:#0b6e8c; --accent-soft:#e3eff3; --mark:#8a6a1f; --draft:#f4eeda;
  --ok:#2f7a4f; --ok-soft:#dcefe3; --warn:#9a6b00; --warn-soft:#f6e7bf; --bad:#a3402e; --bad-soft:#f6ddd6;
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,Roboto,"Helvetica Neue",Arial,sans-serif;
}
@media (prefers-color-scheme:dark){
  :root:not([data-theme=light]){
    --ground:#12161a; --panel:#181d22; --ink:#e7e5df; --muted:#9aa5ac; --line:#2a3239;
    --accent:#5cb8d6; --accent-soft:#15303b; --mark:#d8b55e; --draft:#2a2415;
    --ok:#7cc79c; --ok-soft:#17301f; --warn:#e2b84e; --warn-soft:#352a10; --bad:#ec8b78; --bad-soft:#3a1d17;
  }
}
:root[data-theme=dark]{
  --ground:#12161a; --panel:#181d22; --ink:#e7e5df; --muted:#9aa5ac; --line:#2a3239;
  --accent:#5cb8d6; --accent-soft:#15303b; --mark:#d8b55e; --draft:#2a2415;
  --ok:#7cc79c; --ok-soft:#17301f; --warn:#e2b84e; --warn-soft:#352a10; --bad:#ec8b78; --bad-soft:#3a1d17;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:var(--ground);color:var(--ink);font:16px/1.5 var(--sans);-webkit-text-size-adjust:100%}
a{color:var(--accent)}
.top{position:sticky;top:0;z-index:5;background:var(--ground);background:color-mix(in srgb,var(--ground) 92%,transparent);
  backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.top .in{max-width:62rem;margin:0 auto;padding:10px 16px;display:flex;gap:6px 18px;align-items:baseline;flex-wrap:wrap}
.brand{font:600 18px/1.2 var(--serif);color:var(--ink);text-decoration:none;margin-right:auto}
.top nav{display:flex;gap:4px 16px;flex-wrap:wrap;font-size:14px}
.top nav a{text-decoration:none;color:var(--muted)}
.top nav a[aria-current=page]{color:var(--ink);font-weight:600}
.top nav a:hover{color:var(--accent)}
main{max-width:62rem;margin:0 auto;padding:28px 16px 64px}
.kicker{margin:0 0 10px;font-size:12.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.kicker a{color:inherit;text-decoration:none}.kicker a:hover{color:var(--accent)}
h1{font:600 clamp(30px,5vw,44px)/1.1 var(--serif);margin:0;letter-spacing:-.01em}
.years{margin:8px 0 0;color:var(--muted);font:italic 17px/1.4 var(--serif)}
.cover{padding:14px 0 26px;border-bottom:1px solid var(--line);margin-bottom:8px}
.cover h1{font-size:clamp(40px,8vw,64px)}
.cover .sub{margin:10px 0 0;font:italic 20px/1.4 var(--serif);color:var(--muted);max-width:40rem}
.cover .lede{margin:18px 0 0;font:18px/1.6 var(--serif);max-width:40rem}
.cover .meta{margin:14px 0 0;font-size:13.5px;color:var(--muted)}
.part{margin-top:30px}
.part h2{display:flex;gap:4px 12px;align-items:baseline;flex-wrap:wrap;margin:0 0 6px;font:600 23px/1.25 var(--serif)}
.part h2 .pn{font:600 12px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--mark)}
.part h2 .yrs{font:italic 400 17px/1 var(--serif);color:var(--muted)}
.people{list-style:none;margin:0;padding:0;display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(min(100%,27rem),1fr))}
.person{display:grid;grid-template-columns:92px 1fr;gap:14px;padding:14px;background:var(--panel);border:1px solid var(--line);
  border-radius:12px;text-decoration:none;color:inherit;height:100%}
.person:hover{border-color:var(--accent)}
.person h3{margin:0;font:600 20px/1.2 var(--serif)}
.person .when{margin:3px 0 0;font-size:13px;color:var(--muted)}
.person .sum{margin:8px 0 0;font:15.5px/1.5 var(--serif)}
.person .len{margin:8px 0 0;font-size:12.5px;color:var(--muted)}
.people .campaign{grid-column:1/-1;background:var(--panel);border:1px solid var(--line);border-radius:12px}
.campaign>.person{border:0;background:none;height:auto}
.seasons{list-style:none;margin:0;padding:0 14px 10px;columns:2 22rem;column-gap:22px}
.seasons li{break-inside:avoid}
.seasons a{display:grid;grid-template-columns:1.4em minmax(0,1fr) auto;gap:10px;align-items:baseline;padding:8px 0;
  border-top:1px solid var(--line);text-decoration:none;color:var(--ink)}
.seasons a:hover .st{color:var(--accent)}
.seasons .sn{font:600 12.5px/1 var(--sans);color:var(--mark);font-variant-numeric:tabular-nums}
.seasons .st{font:16.5px/1.35 var(--serif)}
.seasons small{font-size:12.5px;color:var(--muted);white-space:nowrap}
.ph{width:92px;height:112px;border-radius:8px;object-fit:cover;object-position:center 22%;background:var(--accent-soft);display:block}
.mono{width:92px;height:112px;border-radius:8px;background:var(--accent-soft);color:var(--accent);display:grid;place-items:center;
  font:600 30px/1 var(--serif)}
.story{max-width:40rem;margin:0 auto}
.story header{margin-bottom:26px}
.draft{margin:16px 0 0;padding:9px 12px;border-radius:8px;background:var(--draft);font-size:13.5px;color:var(--ink)}
.draft ul{margin:4px 0 0;padding-left:1.2em}
.review{max-width:40rem;margin:0 auto 22px;padding:10px 14px;border-radius:10px;background:var(--accent-soft);font-size:14px;line-height:1.5}
.prose{font:19px/1.68 var(--serif)}
.prose p{margin:0 0 1.05em}
.prose h2,.prose h3{font:600 22px/1.3 var(--serif);margin:1.6em 0 .6em}
.prose blockquote{margin:1.2em 0;padding:0 0 0 1em;border-left:3px solid var(--line);color:var(--muted)}
.prose figure{margin:1.6em 0}
.prose figure img{display:block;max-width:100%;max-height:min(70vh,520px);width:auto;height:auto;margin:0 auto;border-radius:6px;background:var(--panel)}
/* The author's size (StoryMaker's Picture size, the image's Markdown title): a share of the column
   whatever the picture's own resolution, then no taller than that size allows; the same rule as
   StoryMaker's reader, so the book shows what the author set. */
.prose figure[class^="size-"] img{height:auto;object-fit:contain}
.prose figure.size-small img{width:35%;max-height:260px}
.prose figure.size-medium img{width:55%;max-height:420px}
.prose figure.size-large img{width:80%;max-height:640px}
.prose figure.size-full img{width:100%;max-height:860px}
.story header.lead{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 22px;align-items:end}
.story header.lead .hero{grid-row:1/span 4;grid-column:2;width:150px;height:184px;object-fit:cover;object-position:center 22%;border-radius:12px;background:var(--accent-soft)}
.prose figcaption{margin-top:8px;font:13.5px/1.45 var(--sans);color:var(--muted)}
.prose figcaption a{color:inherit}
.prose a.lm{text-decoration:none;border-bottom:1px dotted var(--accent);color:var(--ink)}
.prose a.lm::after{content:"";display:inline-block;width:.62em;height:.62em;margin:0 0 0 .18em;background:var(--accent);
  -webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'%3E%3Cpath d='M5 0C3 0 1.5 1.5 1.5 3.4 1.5 6 5 10 5 10S8.5 6 8.5 3.4C8.5 1.5 7 0 5 0zm0 4.8a1.4 1.4 0 110-2.8 1.4 1.4 0 010 2.8z'/%3E%3C/svg%3E") center/contain no-repeat;
  mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'%3E%3Cpath d='M5 0C3 0 1.5 1.5 1.5 3.4 1.5 6 5 10 5 10S8.5 6 8.5 3.4C8.5 1.5 7 0 5 0zm0 4.8a1.4 1.4 0 110-2.8 1.4 1.4 0 010 2.8z'/%3E%3C/svg%3E") center/contain no-repeat}
.prose a.lm:hover{color:var(--accent)}
sup.src{font:11px/1 var(--sans);margin-left:3px;white-space:nowrap}
sup.src a{color:var(--muted);text-decoration:none;padding:0 1px}
sup.src a:hover{color:var(--accent)}
.toc{margin-top:28px;padding-top:18px;border-top:1px solid var(--line)}
.toc h2,.side h2{margin:0 0 10px;font:600 12px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.toc ol{margin:0;padding:0;list-style:none;counter-reset:ch}
.toc li{counter-increment:ch;border-bottom:1px solid var(--line)}
.toc li a{display:flex;gap:12px;padding:11px 2px;text-decoration:none;color:var(--ink);font:17px/1.35 var(--serif)}
.toc li a::before{content:counter(ch);min-width:1.4em;color:var(--mark);font:600 14px/1.6 var(--sans)}
.toc li a span{margin-left:auto;color:var(--muted);font:italic 15px/1.5 var(--serif);white-space:nowrap}
.toc li a:hover{color:var(--accent)}
.toc .more{margin:12px 0 0;font-size:14px}
.watch{margin:22px 0 6px;padding:14px 16px;border:1px solid var(--line);border-radius:10px}
.watch h2{margin:0 0 8px;font:600 12px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.watch ol{margin:0;padding:0;list-style:none}
.watch li{display:flex;flex-wrap:wrap;gap:4px 12px;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--line)}
.watch li:last-child{border-bottom:0}
.watch .wt{font:16px/1.4 var(--serif)}
.watch .wt small{color:var(--muted);font:italic 14px var(--serif)}
.watch .wl{font:600 14px/1.6 var(--sans);white-space:nowrap}
.channels,.partlinks{margin:10px 0 0;font:600 14px/1.6 var(--sans)}
.btn{display:inline-block;margin-top:22px;padding:10px 16px;border-radius:999px;background:var(--accent);color:#fff;text-decoration:none;font-weight:600;font-size:14.5px}
:root[data-theme=dark] .btn{color:#0e161c}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .btn{color:#0e161c}}
.pager{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:34px;padding-top:18px;border-top:1px solid var(--line)}
.pager a{display:block;padding:12px 14px;border:1px solid var(--line);border-radius:10px;background:var(--panel);text-decoration:none;color:var(--ink)}
.pager a:hover{border-color:var(--accent)}
.pager small{display:block;font-size:12px;color:var(--muted);letter-spacing:.04em;text-transform:uppercase}
.pager b{display:block;margin-top:3px;font:600 16px/1.3 var(--serif)}
.pager .nx{text-align:right;grid-column:2}
.side{margin-top:30px}
.pmap{margin:18px 0 8px}
.pmap .chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}
@media (max-width:560px){.pmap .chips{flex-wrap:nowrap;overflow-x:auto;margin:0 -16px 10px;padding:0 16px 2px;scrollbar-width:none}.pmap .chips::-webkit-scrollbar{display:none}.pmap .chip{flex:0 0 auto}}
.chip{font:13px/1.2 var(--sans);padding:7px 11px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
.chip[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:#fff}
:root[data-theme=dark] .chip[aria-pressed=true]{color:#0e161c}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .chip[aria-pressed=true]{color:#0e161c}}
.pmap .yrs{margin:0 0 10px;font:14px/1.4 var(--sans);color:var(--muted);display:flex;gap:8px 16px;flex-wrap:wrap}
.pmap .yrs input{width:5.6em;margin-left:6px;padding:5px 7px;border:1px solid var(--line);border-radius:7px;background:var(--panel);color:var(--ink);font:14px var(--sans)}
.mstage{display:grid;gap:12px}
@media (min-width:900px){.mstage{grid-template-columns:minmax(0,1.6fr) minmax(280px,1fr);align-items:start}.mpop{max-height:450px;overflow:auto;margin:0}}
.mwrap{position:relative;height:450px;border-radius:12px;overflow:hidden;border:1px solid var(--line);background:#12181a}
@media (max-width:560px){.mwrap{height:340px}}
.mpop .ph{display:block;width:100%;height:200px;object-fit:cover;border-radius:9px;background:var(--accent-soft);margin:12px 0 0}
.mpop .thumbs{display:flex;gap:6px;margin:6px 0 0}
.mpop .thumbs button{padding:0;border:2px solid transparent;border-radius:7px;background:none;cursor:pointer}
.mpop .thumbs button[aria-pressed=true]{border-color:var(--accent)}
.mpop .thumbs img{display:block;width:58px;height:44px;object-fit:cover;border-radius:5px}
.mpop .phcap{margin:5px 0 0;font:12.5px/1.45 var(--sans);color:var(--muted)}
.mpop .back{margin:10px 0 0;font:13px var(--sans)}.mpop .back a{color:var(--accent)}
.mpop .plist{list-style:none;margin:6px 0 0;padding:0}
.mpop .plist button{display:block;width:100%;text-align:left;padding:8px 0;border:0;border-top:1px solid var(--line);background:none;color:var(--ink);font:15px/1.4 var(--serif);cursor:pointer}
.mpop .plist button:hover{color:var(--accent)}.mpop .plist small{display:block;font:12px var(--sans);color:var(--muted)}
.mpop .lead{margin:12px 0 0;font:13px/1.5 var(--sans);color:var(--muted)}
.mwrap canvas{display:block;width:100%;height:100%;touch-action:none;cursor:grab}
.mwrap .zoom{position:absolute;right:10px;top:10px;display:flex;flex-direction:column;gap:6px}
.mwrap .zoom button{min-width:38px;height:38px;padding:0 9px;border-radius:9px;border:1px solid #2a3239;background:rgba(24,29,34,.92);color:#e7e5df;font:15px/1 var(--sans);cursor:pointer}
.mhint,.mnote{margin:8px 0 0;font:13px/1.55 var(--sans);color:var(--muted);max-width:46rem}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin:0 5px 0 0}
.dot.lm{background:#e0b25a}.dot.pl{background:#5cb8d6;margin-left:4px}
.mpop{margin:12px 0 0;padding:2px 16px 12px;border:1px solid var(--line);border-radius:12px;background:var(--panel)}
.mpop section+section{border-top:2px solid var(--line);margin-top:8px}
.mpop h3{margin:12px 0 0;font:600 18px/1.3 var(--serif)}
.mpop .basis{margin:3px 0 6px;font:13px/1.5 var(--sans);color:var(--muted)}
.mpop ol{list-style:none;margin:0;padding:0}
.mpop li{padding:8px 0;border-top:1px solid var(--line);font:15.5px/1.5 var(--serif)}
.mpop q{font-style:italic;color:var(--muted)}
.mpop .go{margin:6px 0 4px;font:14px var(--sans)}
.sec{margin:30px 0 4px;font:600 22px/1.2 var(--serif)}
.unpl{margin:22px 0 0}.unpl summary{cursor:pointer;font:600 15px/1.4 var(--sans);color:var(--accent)}
.pcredit{grid-column:1;margin:8px 0 0;font:12px/1.45 var(--sans);color:var(--muted)}
.places{list-style:none;margin:0;padding:0}
.places li{padding:12px 0;border-bottom:1px solid var(--line)}
.places h3{margin:0;font:600 18px/1.3 var(--serif)}
.places p{margin:3px 0 0;font-size:14px;color:var(--muted)}
.places .refs{margin:6px 0 0;font:15.5px/1.5 var(--serif);color:var(--ink)}
.notes{list-style:none;margin:0 0 1em;padding:0;font:16px/1.5 var(--serif)}
.notes li{padding:4px 0}
.notes .open{color:var(--ink)}
.sources{padding-left:1.6em;font:15.5px/1.5 var(--serif)}
.sources li{margin:0 0 .7em;overflow-wrap:anywhere;scroll-margin-top:80px}
.sources li.hit{background:var(--accent-soft);border-radius:6px;padding:2px 6px;margin-left:-6px}
.tl{list-style:none;margin:0;padding:0}
.tl h2{margin:26px 0 6px;font:600 22px/1.2 var(--serif);color:var(--mark)}
.tl li.row a{display:grid;grid-template-columns:7.2em 1fr;gap:12px;padding:9px 0;border-bottom:1px solid var(--line);text-decoration:none;color:var(--ink)}
.tl .when{color:var(--muted);font:italic 15px/1.5 var(--serif);font-variant-numeric:tabular-nums}
.tl .what{font:17px/1.4 var(--serif)}
.tl .who{display:block;font:13px/1.4 var(--sans);color:var(--muted)}
.tl li.row a:hover .what{color:var(--accent)}
.lede-s{max-width:40rem;font:17px/1.6 var(--serif);color:var(--muted);margin:10px 0 0}
.arq{display:flex;gap:8px;margin:18px 0 6px;max-width:40rem}
.arq input{flex:1;min-width:0;font:16px var(--sans);padding:9px 12px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink)}
.arq button{font:600 15px var(--sans);padding:9px 16px;border-radius:8px;border:1px solid var(--accent);background:var(--accent);color:var(--panel);cursor:pointer}
.conf{display:inline-block;font:600 12.5px/1.4 var(--sans);padding:0 7px;border-radius:999px;font-variant-numeric:tabular-nums}
.conf.hi{background:var(--ok-soft);color:var(--ok)}.conf.mid{background:var(--warn-soft);color:var(--warn)}.conf.lo{background:var(--bad-soft);color:var(--bad)}
.ar-issue{padding:16px 0;border-bottom:1px solid var(--line)}
.ar-issue h3{font:600 21px/1.25 var(--serif);margin:0}
.ar-issue>p{margin:6px 0 0;max-width:44rem}
.ar-pages{list-style:none;margin:12px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:5px}
.ar-pages a{display:block;min-width:2.4em;text-align:center;font:12.5px/2 var(--sans);font-variant-numeric:tabular-nums;border-radius:5px;text-decoration:none;padding:0 5px}
.ar-pages a.hi{background:var(--ok-soft);color:var(--ok)}.ar-pages a.mid{background:var(--warn-soft);color:var(--warn)}.ar-pages a.lo{background:var(--bad-soft);color:var(--bad)}
.ar-pages a:focus-visible,.ar-tx mark:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.ar-legend{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13.5px;color:var(--muted);margin:8px 0 0}
.ar-chips{list-style:none;margin:8px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:6px}
.ar-chips a{display:block;font-size:14px;padding:3px 10px;border:1px solid var(--line);border-radius:999px;background:var(--panel);text-decoration:none;color:var(--ink)}
.ar-chips a small{color:var(--muted);margin-left:4px;font-variant-numeric:tabular-nums}
.ar-lists{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:10px}
.ar-lists a{display:block;padding:12px 14px;border:1px solid var(--line);border-radius:10px;background:var(--panel);text-decoration:none;color:var(--ink)}
.ar-lists b{font:600 18px/1.3 var(--serif)}.ar-lists span{display:block;color:var(--muted);font-size:14.5px;margin-top:2px}
.ar-row{padding:12px 0;border-bottom:1px solid var(--line);max-width:46rem}
.ar-row h3{font:600 18px/1.3 var(--serif);margin:0}.ar-row h3 small{font:400 14px var(--sans);color:var(--muted);margin-left:6px}
.ar-row p{margin:5px 0 0}.ar-row q{font-style:italic}.ar-row .lbl{font-size:13px;color:var(--muted);margin-right:6px}
.ar-row .tags{font-size:13.5px;color:var(--muted)}.ar-row .links{font-size:14px;display:flex;flex-wrap:wrap;gap:4px 14px}
.ar-cols{display:grid;grid-template-columns:minmax(0,1fr) 17rem;gap:28px;margin-top:18px}
.ar-cols>*{min-width:0}
.ar-tx{font:17px/1.6 var(--serif)}
.ar-tx p{margin:0 0 12px}
.ar-tx mark{background:var(--warn-soft);color:inherit;border-bottom:2px solid var(--warn);cursor:pointer;border-radius:2px}
.ar-tx .alt{display:inline-block;font:13px/1.4 var(--sans);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:1px 8px;margin:0 4px;color:var(--muted)}
.ar-ix h4{margin:0 0 6px;font:600 12px var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.ar-ix ul{list-style:none;margin:0 0 18px;padding:0;display:grid;gap:7px;font-size:14px}
.ar-ix li small{display:block;color:var(--muted);font-size:12.5px;line-height:1.4}
/* The page reader (12-17, after dangerouspress.org): the scan on a dark stage over about three quarters of the
   screen, the text in a panel on the right, one slim bar of buttons. Zoom and drag the scan; click a section and it
   zooms to it and centres it; hovering outlines what a click would pick. The outlines live inside the zoomed picture,
   so they cannot drift off the type. Pale blue marks the paragraph (blue reads best under a highlight; tint + edge). */
main:has(>.ar-read){max-width:none;padding:0}
body:has(.ar-read) #foot{display:none}
.ar-read{display:grid;grid-template-columns:minmax(0,3fr) minmax(300px,1fr);grid-template-rows:auto minmax(0,1fr);height:calc(100vh - var(--artop,0px));height:calc(100dvh - var(--artop,0px));font-family:var(--sans)}
.ar-read>*{min-width:0}
.ar-read.notext{grid-template-columns:minmax(0,1fr) 0}
.ar-read.notext .ar-side{display:none}
.ar-bar{grid-column:1/-1;display:flex;align-items:center;gap:4px;padding:6px 10px;border-bottom:1px solid var(--line);background:var(--ground);font:13.5px/1 var(--sans);color:var(--ink);overflow-x:auto;scrollbar-width:none}
.ar-bar::-webkit-scrollbar{display:none}
.ar-bar h1{font:600 14px/1.3 var(--sans);margin:0 8px 0 2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:6em;flex:0 1 auto}
.ar-bar h1 a{color:inherit;text-decoration:none}
.ar-bar h1 a:hover{text-decoration:underline}
.ar-bar h1 span{color:var(--muted);font-weight:400}
.ar-bar .sp{flex:1 1 0;min-width:4px}
.ar-bar .b{font:inherit;color:inherit;background:transparent;border:1px solid var(--line);border-radius:6px;height:30px;min-width:30px;padding:0 9px;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;text-decoration:none;white-space:nowrap;flex:none}
.ar-bar .b:hover{background:var(--accent-soft)}
.ar-bar .b[aria-disabled=true]{opacity:.3;pointer-events:none}
.ar-bar .b[aria-pressed=true]{background:var(--accent-soft);border-color:var(--accent)}
.ar-bar .n{min-width:52px;text-align:center;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap;flex:none}
.ar-bar .g{display:inline-flex;gap:4px;align-items:center;margin-left:10px;flex:none}
.ar-stage{position:relative;overflow:hidden;background:#2b2c2f;cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none;outline:none}
.ar-stage.drag{cursor:grabbing}
.ar-stage.over{cursor:pointer}
.ar-canvas{position:absolute;left:0;top:0;box-shadow:0 2px 18px rgba(0,0,0,.45);background:#efeae0}
.ar-canvas.anim{transition:width .3s ease,height .3s ease,transform .3s ease}
.ar-canvas img{display:block;width:100%;height:100%;-webkit-user-drag:none;user-select:none;pointer-events:none}
.ar-hl{position:absolute;inset:0;pointer-events:none}
.ar-hl i{position:absolute;border-radius:4px}
.ar-hl i.hov{outline:1.5px dashed rgba(26,115,232,.5);outline-offset:-.75px}
.ar-hl i.on{background:rgba(66,133,244,.08);box-shadow:0 0 0 .75px rgba(26,115,232,.32),inset 0 0 0 .75px rgba(26,115,232,.32),0 0 12px 3px rgba(66,133,244,.16)}
.ar-hl i.on.hov{outline:none}
.ar-msg{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);color:#ddd;font:14px/1.5 var(--sans);text-align:center}
.ar-msg a{color:#9cc3ff}
.ar-side{overflow-y:auto;overscroll-behavior:contain;border-left:1px solid var(--line);background:var(--ground);padding:14px 14px 48px}
.ar-stat{font:13px/1.45 var(--sans);color:var(--muted);margin:2px 0 12px}
.ar-rtx,.ar-side .ar-tx{font:16.5px/1.62 var(--read,Charter,"Bitstream Charter","Sitka Text",Cambria,Georgia,serif);color:var(--ink)}
.ar-rtx p{margin:0 0 4px;padding:6px 10px}
.ar-side [data-k]{margin:0 0 4px;padding:6px 10px;border-left:3px solid transparent;border-radius:4px;cursor:pointer;scroll-margin-top:20px}
.ar-side [data-k]:hover{background:rgba(66,133,244,.06)}
.ar-side [data-k].on{background:rgba(66,133,244,.12);border-left-color:rgb(26,115,232)}
.ar-solo [data-k]{border-left:3px solid transparent}
.ar-solo{max-width:44rem;margin-top:16px}
.ar-names{margin-top:22px}.ar-names summary{cursor:pointer;font:600 14px/1.4 var(--sans);color:var(--muted)}.ar-names .ar-ix{margin-top:12px}
.ar-side .refs{font-size:13px}
.ar-side .ar-ph{display:none}
.ar-mode{margin-top:18px}
@media (max-width:820px){.ar-read{grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1.1fr) minmax(0,1fr)}.ar-read.notext{grid-template-rows:auto minmax(0,1fr) 0}.ar-side{border-left:0;border-top:1px solid var(--line)}.ar-bar .wide{display:none}.ar-side .ar-ph{display:block}.ar-bar h1{min-width:4em}.ar-bar .g{margin-left:4px}}
.ar-hits{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:14px}
.ar-hits li{max-width:46rem}
.ar-hits .src{font-size:13.5px;color:var(--muted)}
.ar-hits q{display:block;font:16px/1.5 var(--serif);quotes:none;margin-top:2px}
.ar-hits b{background:var(--accent-soft);font-weight:600}
@media (max-width:760px){.ar-cols{grid-template-columns:1fr}}
footer{max-width:62rem;margin:0 auto;padding:22px 16px 40px;color:var(--muted);font-size:13px;border-top:1px solid var(--line)}
footer p{margin:0 0 6px;max-width:44rem}
@media (max-width:560px){
  .prose{font-size:18px}
  .story header.lead .hero{width:96px;height:118px}
  .person{grid-template-columns:72px 1fr;gap:12px}
  .ph,.mono{width:72px;height:88px}
  .tl li.row a{grid-template-columns:5.6em 1fr}
  .pager{grid-template-columns:1fr}.pager .nx{grid-column:1}
}
</style>
</head>
<body>
<header class="top"><div class="in">
  <a class="brand" href="#/" id="brand"></a>
  <nav id="nav"></nav>
</div></header>
<main id="view" tabindex="-1"></main>
<footer id="foot"></footer>
<script id="data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById("data").textContent);
const B = D.book, S = D.stories, ORDER = D.order, C = D.campaigns || {};
const el = id => document.getElementById(id);
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const ORD = ["One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten"];
const COMP = B.companion || {};
const compHref = id => (COMP.url || "") + (id ? "#/l/" + id : "");

el("brand").textContent = B.title;
const REVIEW_NOTE = B.reviewCopy
  ? `<p class="review"><b>Review copy.</b> These stories are shared for review before they are published. If you see an error, or know a source that belongs here, please tell the person who sent you this link.</p>`
  : "";
document.title = B.title;
const AR = D.archive || null;
// The archive: in the book (AR.src), on a site of its own (AR.standalone), or elsewhere (AR.url).
const ARSOLO = !!(AR && AR.standalone);
function nav(cur){
  if (ARSOLO){
    el("nav").innerHTML = `<a href="#/"${cur==="archive"?' aria-current="page"':""}>Publications</a><a href="#/archive/search">Search</a>`
      + (AR.lists || []).map(l => `<a href="#/archive/${esc(l.id)}"${cur==="list:"+l.id?' aria-current="page"':""}>${esc(l.nav)}</a>`).join("")
      + (AR.book ? `<a href="${esc(AR.book.url)}" target="_blank" rel="noopener">${esc(AR.book.title)} ↗</a>` : "");
    return;
  }
  const items = [["#/","Contents","home"],["#/timeline","Timeline","timeline"],["#/places","Places","places"]]
    .concat(AR && AR.nav && !AR.url ? [["#/archive","Archive","archive"]] : []);
  el("nav").innerHTML = items.map(([h,t,k]) => `<a href="${h}"${k===cur?' aria-current="page"':""}>${t}</a>`).join("")
    + (AR && AR.nav && AR.url ? `<a href="${esc(AR.url)}" target="_blank" rel="noopener">${esc(AR.title || "Archive")} ↗</a>` : "")
    + (COMP.url ? `<a href="${esc(COMP.url)}" target="_blank" rel="noopener">${esc(COMP.title || "Landmarks")} ↗</a>` : "")
    + (B.links || []).map(x => `<a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.title)} ↗</a>`).join("");
}
el("foot").innerHTML = ARSOLO
  ? (AR.credit ? `<p>${AR.creditUrl ? `<a href="${esc(AR.creditUrl)}" target="_blank" rel="noopener">${esc(AR.credit)}</a>` : esc(AR.credit)}</p>` : "")
    + (AR.book ? `<p>A companion to <a href="${esc(AR.book.url)}" target="_blank" rel="noopener">${esc(AR.book.title)}</a>.</p>` : "")
    + `<p>Built ${esc(B.generated)}.</p>`
  : `<p>Every story here is told from the public record. Each paragraph's sources are numbered after it and listed with the story, and every picture is credited in its caption.</p>`
  + (COMP.url ? `<p>Places named in the stories link to <a href="${esc(COMP.url)}" target="_blank" rel="noopener">${esc(COMP.title || "the landmark guide")}</a>.</p>` : "")
  + ((B.links || []).length ? `<p>See also ${(B.links).map(x => `<a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.title)}</a>`).join(", ")}.</p>` : "")
  + `<p>Built ${esc(B.generated)}.</p>`;

function partOf(slug){ return D.parts.findIndex(p => p.stories.includes(slug)); }
function portrait(s){
  if (s.portrait) return `<img class="ph" data-src="${esc(s.portrait)}" alt="" loading="lazy">`;
  const ini = s.name.replace(/["“”]/g,"").split(/\s+/).filter(w => /^[A-Z]/.test(w));
  return `<div class="mono" aria-hidden="true">${esc((ini[0]||"")[0] || "")}${esc((ini[ini.length-1]||"")[0] || "")}</div>`;
}
function draftNote(s){
  if (!s.draft) return "";
  const why = (s.draftWhy || []).map(w => `<li>${esc(w)}</li>`).join("");
  return `<div class="draft"><b>Draft for the author's review.</b> Not published until:<ul>${why}</ul></div>`;
}
function partLabel(i){
  const p = D.parts[i]; if (!p) return "";
  const yrs = p.from && p.to ? `${p.from}–${p.to}` : p.from ? `${p.from} on` : "";
  return {n: D.parts.length > 1 ? `Part ${ORD[i] || i+1}` : "", t: p.title, y: yrs};
}
function chapLink(slug, n){ return `#/p/${slug}` + (n ? `/${n}` : ""); }
function chapName(s, n){ return n === 0 ? "Introduction" : (s.chapters[n-1] || {}).title || ""; }

function reading(mins){ return mins >= 90 ? `about ${Math.round(mins/60)} hours of reading` : `${mins} minutes of reading`; }
// A war told in seasons (campaign.md): one entry, its seasons listed under it in episode order.
function campaignEntry(id){
  const c = C[id], ks = c.stories, first = S[ks[0]];
  const nCh = ks.reduce((a,k) => a + S[k].chapters.length, 0), mins = ks.reduce((a,k) => a + S[k].minutes, 0);
  const n = ks.length < c.seasons ? `${ks.length} of ${c.seasons} parts` : `${ks.length} parts`;
  return `<li class="campaign"><a class="person" href="#/p/${ks[0]}">${portrait(first.portrait ? first : {name: c.title})}<div>
      <h3>${esc(c.title)}</h3>
      <p class="when">${c.span ? esc(c.span) + " · " : ""}a book in ${n}</p>
      ${c.subtitle ? `<p class="sum">${esc(c.subtitle)}.${c.question ? " " + esc(c.question) : ""}</p>` : ""}
      <p class="len">${nCh} chapters · ${reading(mins)}</p>
    </div></a>
    <ol class="seasons">${ks.map(k => { const s = S[k]; return `<li><a href="#/p/${k}"><span class="sn">${s.episode}</span><span class="st">${esc(s.label || s.name)}</span><small>${s.minutes} min${s.draft ? " · draft" : ""}</small></a></li>`; }).join("")}</ol></li>`;
}

function home(){
  nav("home");
  const nStories = ORDER.length, nCh = ORDER.reduce((a,k) => a + S[k].chapters.length, 0);
  const mins = ORDER.reduce((a,k) => a + S[k].minutes, 0);
  const entries = new Set(ORDER.map(k => S[k].campaign || k)).size;
  const what = entries === 1 && S[ORDER[0]].campaign ? `${nStories} parts`
    : `${entries} ${entries === 1 ? B.noun[0] : B.noun[1]}`;
  let h = `<section class="cover">
    ${COMP.title ? `<p class="kicker">A companion to ${esc(COMP.title)}</p>` : ""}
    <h1>${esc(B.title)}</h1>
    ${B.subtitle ? `<p class="sub">${esc(B.subtitle)}</p>` : ""}
    ${B.intro ? `<p class="lede">${esc(B.intro)}</p>` : ""}
    <p class="meta">${what} · ${nCh} chapters · ${reading(mins)}</p>
    ${channelLinks()}
  </section>`;
  D.parts.forEach((p, i) => {
    const L = partLabel(i), seen = new Set();
    h += `<section class="part"><h2>${L.n ? `<span class="pn">${L.n}</span>` : ""}${esc(L.t)}${L.y ? `<span class="yrs">${L.y}</span>` : ""}</h2>
      <ol class="people">${p.stories.map(k => { const s = S[k];
        if (s.campaign && C[s.campaign]){ if (seen.has(s.campaign)) return ""; seen.add(s.campaign); return campaignEntry(s.campaign); }
        return `<li><a class="person" href="#/p/${k}">${portrait(s)}<div>
        <h3>${esc(s.name)}</h3>
        <p class="when">${s.when ? esc(s.when) : `${s.bornHere ? `Born in ${esc(B.place || "the city")}` : s.arrived ? `Arrived ${s.arrived}` : ""}${s.arrived && s.years ? " · " : ""}${esc(s.years)}`}</p>
        ${s.summary ? `<p class="sum">${esc(s.summary)}</p>` : ""}
        <p class="len">${s.chapters.length} chapters · ${s.minutes} min${s.draft ? " · draft" : ""}</p>
      </div></a></li>`; }).join("")}</ol></section>`;
  });
  return h;
}

function person(slug){
  const s = S[slug]; if (!s) return notFound();
  nav("");
  const i = partOf(slug), L = partLabel(i);
  const toc = s.chapters.map((c, n) => `<li><a href="${chapLink(slug, n+1)}">${esc(c.name || c.title)}${c.start ? `<span>${c.start}${c.end && c.end !== c.start ? "–" + c.end : ""}</span>` : ""}</a></li>`).join("");
  return `<article class="story"><header${s.portrait ? ' class="lead"' : ""}>
    ${s.portrait ? `<img class="hero" data-src="${esc(s.portrait)}" alt="${esc(s.name)}">` : ""}
    <p class="kicker"><a href="#/">${esc(B.title)}</a>${s.campaign && C[s.campaign] ? ` · ${esc(C[s.campaign].title)}, part ${s.episode} of ${C[s.campaign].seasons}`
      : L.t ? ` · ${esc(L.n ? L.n + ": " : "")}${esc(L.t)}` : ""}</p>
    <h1>${esc(s.name)}</h1>
    <p class="years">${s.when ? esc(s.when) : ""}${s.when ? "" : esc(s.years)}${s.when ? "" : s.bornHere ? `${s.years ? " · " : ""}born in ${esc(B.place || "the city")}` : s.arrived ? `${s.years ? " · " : ""}arrived ${esc(s.arrivedIn || "in " + (B.place || "the city"))} ${s.arrived}` : ""}</p>
    ${draftNote(s)}
    ${s.portrait && s.portraitCredit ? `<p class="pcredit">Portrait: ${esc(s.portraitCredit)}</p>` : ""}
  </header>
  ${watchList(s)}
  <div class="prose">${s.intro ? s.intro.html : ""}</div>
  <nav class="toc" aria-label="Chapters"><h2>Chapters</h2><ol>${toc}</ol>
    <p class="more"><a href="#/p/${slug}/notes">Notes</a> · <a href="#/p/${slug}/sources">Sources (${s.sourceCount})</a>${placesLine(s)}</p></nav>
  ${s.chapters.length ? `<a class="btn" href="${chapLink(slug, 1)}">Begin: ${esc(s.chapters[0].name || s.chapters[0].title)} →</a>` : ""}
  ${neighbours(slug)}
  </article>`;
}
// The story told aloud and on screen (2026-10-21, the author: the site links "the podcasts, the
// videos"): each part's video and podcast episode, and the series' channels.
function ext(url, label){ return `<a href="${esc(url)}" target="_blank" rel="noopener">${label}</a>`; }
function channelLinks(){
  const c = B.channels || {}, l = [];
  if (c.youtube) l.push(ext(c.youtube, "Watch on YouTube"));
  if (c.spotify) l.push(ext(c.spotify, "Listen on Spotify"));
  if (c.podcast) l.push(ext(c.podcast, "Listen to the podcast"));
  // A feed is for podcast apps, not for reading: shown only when there is nowhere to listen.
  if (c.podcastFeed && !c.spotify && !c.podcast) l.push(ext(c.podcastFeed, "Podcast feed (RSS)"));
  return l.length ? `<p class="channels">${l.join(" · ")}</p>` : "";
}
function watchList(s){
  if (!s.media || !s.media.length) return "";
  return `<section class="watch"><h2>Watch and listen</h2><ol>${s.media.map(m => `<li><span class="wt">${esc(m.title)}${m.minutes ? ` <small>${m.minutes} min</small>` : ""}</span><span class="wl">${[m.video ? ext(m.video, "Video") : "", m.audio ? ext(m.audio, "Podcast") : ""].filter(Boolean).join(" · ")}</span></li>`).join("")}</ol>${channelLinks()}</section>`;
}
function partLinks(s, c){
  const m = (s.media || []).find(x => x.title === (c.name || c.title) || x.title === c.title);
  if (!m) return "";
  return `<p class="partlinks">${[m.video ? ext(m.video, "Watch this part") : "", m.audio ? ext(m.audio, "Listen to this part") : ""].filter(Boolean).join(" · ")}</p>`;
}
function placesLine(s){
  const pins = D.map ? (D.map.pins || []).filter(p => p.r.some(r => r[0] === s.slug)).length : 0;
  if (pins) return ` · <a href="#/places/${s.slug}">${pins} ${pins === 1 ? "place" : "places"} on the map</a>`;
  const n = Object.keys(s.places).length;
  return n ? ` · <a href="#/places/${s.slug}">${n} ${n === 1 ? "place" : "places"} in ${esc(COMP.title || "the guide")}</a>` : "";
}
function neighbours(slug){
  const k = ORDER.indexOf(slug), prev = ORDER[k-1], next = ORDER[k+1];
  if (!prev && !next) return "";
  return `<nav class="pager" aria-label="Lives">${prev ? `<a href="#/p/${prev}"><small>← Earlier</small><b>${esc(S[prev].name)}</b></a>` : ""}${next ? `<a class="nx" href="#/p/${next}"><small>Later →</small><b>${esc(S[next].name)}</b></a>` : ""}</nav>`;
}

function chapter(slug, n){
  const s = S[slug]; if (!s || !s.chapters[n-1]) return notFound();
  nav("");
  const c = s.chapters[n-1];
  const prev = n > 1 ? [chapLink(slug, n-1), `Chapter ${n-1}`, chapName(s, n-1)] : [chapLink(slug, 0), "Introduction", s.name];
  const next = n < s.chapters.length ? [chapLink(slug, n+1), `Chapter ${n+1}`, chapName(s, n+1)]
    : [`#/p/${slug}/notes`, "Notes and sources", s.name];
  return `<article class="story"><header>
    <p class="kicker"><a href="#/p/${slug}">${esc(s.name)}</a> · Chapter ${n} of ${s.chapters.length}</p>
    <h1>${esc(c.name || c.title)}</h1>
    ${c.start ? `<p class="years">${c.start}${c.end && c.end !== c.start ? "–" + c.end : ""}</p>` : ""}
    ${partLinks(s, c)}
    ${draftNote(s)}
  </header>
  <div class="prose">${c.html}</div>
  <nav class="pager" aria-label="Chapters"><a href="${prev[0]}"><small>← ${esc(prev[1])}</small><b>${esc(prev[2])}</b></a><a class="nx" href="${next[0]}"><small>${esc(next[1])} →</small><b>${esc(next[2])}</b></a></nav>
  </article>`;
}

function apparatus(slug, which, hit){
  const s = S[slug]; if (!s) return notFound();
  nav("");
  const k = ORDER.indexOf(slug), later = ORDER[k+1];
  const body = which === "notes"
    ? `<p class="lede-s">Each note is keyed to the opening words of a paragraph. The numbers are the sources that paragraph rests on.</p><div class="prose">${s.notes}</div>`
    : `<div class="prose">${s.sources}</div>`;
  return `<article class="story"><header>
    <p class="kicker"><a href="#/p/${slug}">${esc(s.name)}</a></p>
    <h1>${which === "notes" ? "Notes" : "Sources"}</h1>
    <p class="years">${which === "notes" ? `<a href="#/p/${slug}/sources">Sources</a>` : `<a href="#/p/${slug}/notes">Notes</a>`}</p>
  </header>${body}
  <nav class="pager" aria-label="Lives"><a href="#/p/${slug}"><small>← Back to</small><b>${esc(s.name)}</b></a>${later ? `<a class="nx" href="#/p/${later}"><small>Later in the book →</small><b>${esc(S[later].name)}</b></a>` : ""}</nav>
  </article>`;
}

function timeline(){
  nav("timeline");
  const rows = [];
  ORDER.forEach(k => S[k].chapters.forEach((c, i) => { if (c.start) rows.push({k, n: i+1, c}); }));
  rows.sort((a, b) => a.c.start - b.c.start || (a.c.end || 0) - (b.c.end || 0));
  let h = `<header class="story" style="max-width:none"><p class="kicker">${esc(B.title)}</p><h1>Timeline</h1>
    <p class="lede-s">Every chapter in the book, by the years it covers. Lives overlap: the city each person knew was the same city.</p></header><ol class="tl">`;
  let dec = null;
  rows.forEach(r => {
    const d = Math.floor(r.c.start / 10) * 10;
    if (d !== dec){ dec = d; h += `<li><h2>${d}s</h2></li>`; }
    h += `<li class="row"><a href="${chapLink(r.k, r.n)}"><span class="when">${r.c.start}${r.c.end && r.c.end !== r.c.start ? "–" + r.c.end : ""}</span>
      <span class="what">${esc(r.c.name || r.c.title)}<span class="who">${esc(S[r.k].name)} · Chapter ${r.n}</span></span></a></li>`;
  });
  return h + `</ol>`;
}

// ── The places map (book_map.py, 2026-10-08) ─────────────────────────────────
// The places these chapters name, on the landmark guide's own street map, drawn the way the guide
// draws it (build_web_html.py `draw`): a canvas, no tiles, the basemap fetched once from beside the page.
const MAP = D.map || null;
let GEO = null, GEOWAIT = null, WATER = [], STREETS = [], HOODS = [], SPOTS = [];
let MV = {cx: 0, cy: 0, s: 60000}, MSEL = null, MHOT = [], MWHO = null, MY = [null, null];
function mercY(lat){ const p = lat * Math.PI / 180; return Math.log(Math.tan(Math.PI / 4 + p / 2)); }
function mercX(lon){ return lon * Math.PI / 180; }
function unpack(g){
  const out = []; let la = g[0], lo = g[1];
  out.push([mercX(lo / 1e5), mercY(la / 1e5)]);
  for (let i = 2; i < g.length; i += 2){ la += g[i]; lo += g[i + 1]; out.push([mercX(lo / 1e5), mercY(la / 1e5)]); }
  return out;
}
function bbox(o){
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  o.pts.forEach(q => { if (q[0] < x0) x0 = q[0]; if (q[0] > x1) x1 = q[0]; if (q[1] < y0) y0 = q[1]; if (q[1] > y1) y1 = q[1]; });
  o.bb = [x0, y0, x1, y1]; return o;
}
function prepGeo(){
  WATER = (GEO.water || []).map(w => bbox({cl: w.c || 0, pts: unpack(w.g)}));
  STREETS = (GEO.streets || []).map(t => bbox({cl: t.c, n: t.n || "", pts: unpack(t.g)}));
  // The guide's own names: the City's Mann, Minor and Atlantic are one label, the Central District.
  const RN = MAP.hoods || {}, merged = {};
  HOODS = [];
  (GEO.hoods || []).forEach(h => {
    const own = Object.prototype.hasOwnProperty.call(RN, h.n), n = own ? RN[h.n] : h.n;
    const ring = (h.r && h.r[0] || []).map(c => [mercX(c[0]), mercY(c[1])]);
    if (own && merged[n]){ merged[n].ring = merged[n].ring.concat(ring); return; }
    const o = {n, ring}; if (own) merged[n] = o; HOODS.push(o);
  });
}
function drawMap(cv){
  const r = cv.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2.5);
  const W = Math.max(1, Math.round(r.width * d)), H = Math.max(1, Math.round(r.height * d));
  if (cv.width !== W || cv.height !== H){ cv.width = W; cv.height = H; }
  const ctx = cv.getContext("2d");
  ctx.setTransform(d, 0, 0, d, 0, 0);
  const w = r.width, h = r.height;
  ctx.fillStyle = "#12181a"; ctx.fillRect(0, 0, w, h);
  const s = MV.s, cx = MV.cx, cy = MV.cy, hw = w / 2, hh = h / 2;
  const X = x => (x - cx) * s + hw, Y = y => hh - (y - cy) * s;
  const vx0 = cx - (hw + 40) / s, vx1 = cx + (hw + 40) / s, vy0 = cy - (hh + 40) / s, vy1 = cy + (hh + 40) / s;
  const near = b => !(b[2] < vx0 || b[0] > vx1 || b[3] < vy0 || b[1] > vy1);
  if (!GEO){
    ctx.fillStyle = "#5b6f7c"; ctx.font = "12px system-ui,sans-serif"; ctx.textAlign = "center";
    ctx.fillText("Loading the street map…", w / 2, 22);
  } else {
    ctx.fillStyle = "#1a3d4b";
    WATER.forEach(o => {
      if (o.cl === 1 || o.pts.length < 3 || !near(o.bb)) return;
      ctx.beginPath(); o.pts.forEach((q, i) => i ? ctx.lineTo(X(q[0]), Y(q[1])) : ctx.moveTo(X(q[0]), Y(q[1])));
      ctx.closePath(); ctx.fill();
    });
    ctx.strokeStyle = "#1a3d4b"; ctx.lineWidth = Math.min(9, 2.2 + s / 420000);
    ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.beginPath();
    WATER.forEach(o => {
      if (o.cl !== 1 || !near(o.bb)) return;
      o.pts.forEach((q, i) => i ? ctx.lineTo(X(q[0]), Y(q[1])) : ctx.moveTo(X(q[0]), Y(q[1])));
    });
    ctx.stroke();
    if (s < 620000 && w > 420){
      ctx.font = "500 11px system-ui,-apple-system,sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      const used = [];
      HOODS.forEach(o => {
        if (!o.ring.length) return;
        let ax = 0, ay = 0; o.ring.forEach(q => { ax += q[0]; ay += q[1]; });
        const hx = X(ax / o.ring.length), hy = Y(ay / o.ring.length);
        if (hx < 40 || hx > w - 40 || hy < 14 || hy > h - 14) return;
        const spread = w < 700 ? 110 : 70;
        if (used.some(u => Math.abs(u[0] - hx) < spread && Math.abs(u[1] - hy) < 18)) return;
        used.push([hx, hy]);
        ctx.strokeStyle = "rgba(18,24,26,.85)"; ctx.lineWidth = 3; ctx.lineJoin = "round"; ctx.strokeText(o.n, hx, hy);
        ctx.fillStyle = "rgba(150,165,158,.6)"; ctx.fillText(o.n, hx, hy);
      });
    }
    [3, 2, 1].forEach(cl => {
      if (cl === 3 && s < 620000) return;
      if (cl === 2 && s < 190000) return;
      ctx.strokeStyle = cl === 1 ? "#616b65" : (cl === 2 ? "#4a544f" : "#333c39");
      ctx.lineWidth = cl === 1 ? Math.min(5, 1.1 + s / 620000) : (cl === 2 ? Math.min(3.2, .85 + s / 900000) : Math.min(2.2, .55 + s / 1400000));
      ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.beginPath();
      for (const t of STREETS){
        if (t.cl !== cl || !near(t.bb)) continue;
        const q = t.pts; ctx.moveTo(X(q[0][0]), Y(q[0][1]));
        for (let j = 1; j < q.length; j++) ctx.lineTo(X(q[j][0]), Y(q[j][1]));
      }
      ctx.stroke();
    });
    if (s > 260000){
      ctx.font = "500 10.5px system-ui,-apple-system,sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      const lu = [], seen = {}; let cap = 0;
      const taken = (x, y, ww) => lu.some(u => Math.abs(u[0] - x) < (u[2] + ww) / 2 + 14 && Math.abs(u[1] - y) < 15);
      for (let i = 0; i < STREETS.length && cap < 40; i++){
        const t = STREETS[i];
        if (!t.n || !near(t.bb)) continue;
        if (t.cl === 3 && s < 1000000) continue;
        if (t.cl === 2 && s < 380000) continue;
        if (seen[t.n] > 1) continue;
        const q = t.pts; let best = -1, bl = 0;
        for (let j = 0; j < q.length - 1; j++){
          const ax2 = X(q[j][0]), ay2 = Y(q[j][1]), bx2 = X(q[j + 1][0]), by2 = Y(q[j + 1][1]);
          if ((ax2 < 0 && bx2 < 0) || (ax2 > w && bx2 > w) || (ay2 < 0 && by2 < 0) || (ay2 > h && by2 > h)) continue;
          const L = Math.hypot(bx2 - ax2, by2 - ay2); if (L > bl){ bl = L; best = j; }
        }
        if (best < 0 || bl < 58) continue;
        const px1 = X(q[best][0]), py1 = Y(q[best][1]), px2 = X(q[best + 1][0]), py2 = Y(q[best + 1][1]);
        const mx = (px1 + px2) / 2, my = (py1 + py2) / 2;
        if (mx < 24 || mx > w - 24 || my < 14 || my > h - 14) continue;
        const tw = ctx.measureText(t.n).width;
        if (tw > bl - 10 || taken(mx, my, tw)) continue;
        let ang = Math.atan2(py2 - py1, px2 - px1);
        if (ang > Math.PI / 2) ang -= Math.PI; if (ang < -Math.PI / 2) ang += Math.PI;
        ctx.save(); ctx.translate(mx, my); ctx.rotate(ang);
        ctx.strokeStyle = "rgba(18,24,26,.9)"; ctx.lineWidth = 3; ctx.lineJoin = "round"; ctx.strokeText(t.n, 0, 0);
        ctx.fillStyle = "#97a09a"; ctx.fillText(t.n, 0, 0); ctx.restore();
        lu.push([mx, my, tw]); seen[t.n] = (seen[t.n] || 0) + 1; cap++;
      }
    }
  }
  const hot = [], dim = [];
  SPOTS.forEach((q, i) => {
    const x = X(mercX(q.x)), y = Y(mercY(q.y));
    if (x < -20 || x > w + 20 || y < -20 || y > h + 20) return;
    (spotOn(q) ? hot : dim).push([x, y, i]);
  });
  ctx.fillStyle = "rgba(150,165,158,.3)";
  dim.forEach(o => { ctx.beginPath(); ctx.arc(o[0], o[1], 2.4, 0, 6.284); ctx.fill(); });
  hot.forEach(o => {
    const q = SPOTS[o[2]], sel = MSEL === o[2], lm = q.places.some(p => p.k === "landmark"), rr = sel ? 7 : (lm ? 5 : 4.2);
    ctx.beginPath(); ctx.arc(o[0], o[1], rr, 0, 6.284);
    ctx.fillStyle = sel ? "#d98a70" : (lm ? "#e0b25a" : "#5cb8d6"); ctx.fill();
    ctx.lineWidth = sel ? 2.4 : 1.6; ctx.strokeStyle = "rgba(18,24,26,.85)"; ctx.stroke();
    if (sel){
      ctx.beginPath(); ctx.arc(o[0], o[1], 12, 0, 6.284); ctx.strokeStyle = "#d98a70"; ctx.lineWidth = 1.6;
      ctx.globalAlpha = .55; ctx.stroke(); ctx.globalAlpha = 1;
    }
  });
  ctx.font = "10px system-ui,-apple-system,sans-serif"; ctx.textAlign = "right"; ctx.textBaseline = "bottom";
  ctx.fillStyle = "rgba(150,165,158,.8)"; ctx.fillText(MAP.credit || "© OpenStreetMap contributors", w - 8, h - 6);
  MHOT = hot;
}
// Places a few metres apart are one pin (an address and the landmark that stands at it).
function makeSpots(){
  SPOTS = [];
  ((MAP && MAP.pins) || []).forEach(p => {
    const s = SPOTS.find(q => Math.abs(q.y - p.y) < 0.00025 && Math.abs(q.x - p.x) < 0.00035);
    if (s) s.places.push(p); else SPOTS.push({y: p.y, x: p.x, places: [p]});
  });
}
// A reference's years: the year its sentence gives, else its chapter's span (the story's, for the introduction).
function spanOf(slug, n){
  const s = S[slug]; if (!s) return [null, null];
  if (n){ const c = s.chapters[n - 1] || {}; return [c.start || null, c.end || c.start || null]; }
  const m = String(s.years || "").match(/(\d{4})\D+(\d{4})/); return m ? [+m[1], +m[2]] : [null, null];
}
function refOn(r){
  if (MWHO && r[0] !== MWHO) return false;
  if (MY[0] == null) return true;
  const [a, b] = r[2] ? [r[2], r[2]] : spanOf(r[0], r[1]);
  return a != null && a <= MY[1] && (b || a) >= MY[0];
}
const placeOn = p => p.r.some(refOn);
const spotOn = q => q.places.some(placeOn);
function mapYears(){
  let lo = 9999, hi = 0;
  ((MAP && MAP.pins) || []).forEach(p => p.r.forEach(r => {
    const [a, b] = r[2] ? [r[2], r[2]] : spanOf(r[0], r[1]);
    if (a){ lo = Math.min(lo, a); hi = Math.max(hi, b || a); }
  }));
  return lo <= hi ? [lo, hi] : [1850, new Date().getFullYear()];
}
function mapPaint(){ const cv = el("mcv"); if (cv) drawMap(cv); }
function clampS(v){ return Math.max(20000, Math.min(9000000, v)); }
function mapFit(){
  const cv = el("mcv"); if (!cv) return;
  const r = cv.getBoundingClientRect(), on = SPOTS.filter(spotOn), use = on.length ? on : SPOTS;
  if (!use.length || r.width < 2){ mapPaint(); return; }
  const xs = use.map(p => mercX(p.x)), ys = use.map(p => mercY(p.y));
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const sc = Math.min((r.width - 60) / Math.max(x1 - x0, 1e-6), (r.height - 60) / Math.max(y1 - y0, 1e-6));
  MV = {cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, s: clampS(Math.min(sc, 2400000))};
  mapPaint();
}
function mapZoom(f, clx, cly){
  const cv = el("mcv"); if (!cv) return;
  const r = cv.getBoundingClientRect();
  const px = clx == null ? 0 : clx - r.left - r.width / 2, py = cly == null ? 0 : cly - r.top - r.height / 2;
  const s0 = MV.s, s1 = clampS(s0 / f);
  MV.cx = MV.cx + px / s0 - px / s1; MV.cy = MV.cy - py / s0 + py / s1; MV.s = s1;
  mapPaint();
}
function wireMap(cv){
  if (cv.dataset.wired) return; cv.dataset.wired = "1";
  const pts = new Map(); let last = null, moved = false;
  cv.addEventListener("pointerdown", e => {
    cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, {x: e.clientX, y: e.clientY});
    last = {a: [...pts.values()], v: Object.assign({}, MV)}; moved = false;
  });
  cv.addEventListener("pointermove", e => {
    if (!pts.has(e.pointerId) || !last) return;
    pts.set(e.pointerId, {x: e.clientX, y: e.clientY});
    const a = [...pts.values()];
    if (a.length === 1 && last.a.length === 1){
      const dx = a[0].x - last.a[0].x, dy = a[0].y - last.a[0].y;
      if (Math.abs(dx) + Math.abs(dy) > 4) moved = true;
      MV.cx = last.v.cx - dx / last.v.s; MV.cy = last.v.cy + dy / last.v.s; MV.s = last.v.s; mapPaint();
    } else if (a.length >= 2 && last.a.length >= 2){
      moved = true;
      const d0 = Math.hypot(last.a[0].x - last.a[1].x, last.a[0].y - last.a[1].y) || 1;
      const d1 = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) || 1;
      MV.cx = last.v.cx; MV.cy = last.v.cy; MV.s = clampS(last.v.s * (d1 / d0)); mapPaint();
    }
  });
  ["pointerup", "pointercancel", "pointerleave"].forEach(t => cv.addEventListener(t, e => {
    pts.delete(e.pointerId); last = {a: [...pts.values()], v: Object.assign({}, MV)};
  }));
  cv.addEventListener("wheel", e => { e.preventDefault(); mapZoom(e.deltaY > 0 ? 1.18 : 1 / 1.18, e.clientX, e.clientY); },
                      {passive: false});
  cv.addEventListener("click", e => {
    if (moved) return;
    const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    let best = null, bd = 22 * 22;
    MHOT.forEach(o => { const dd = (o[0] - x) ** 2 + (o[1] - y) ** 2; if (dd < bd){ bd = dd; best = o[2]; } });
    MSEL = best; if (best == null) mapList(); else mapPop(best); mapPaint();
  });
}
function mapPop(i){
  const box = el("mpop"); if (!box) return;
  if (i == null){ mapList(); return; }
  const guide = esc(COMP.title || "the guide");
  const basis = p => p.k === "landmark" ? `A designated landmark, at its point in ${guide}.`
    : p.k === "corner" ? "Where the two streets cross today."
    : p.k === "address" ? "Where this address is today. Some streets have been renamed since, so trust the chapter over the pin."
    : "Where OpenStreetMap places it today.";
  // A landmark first. An address that only repeats the landmark's sentences is named under it, not told twice.
  const here = SPOTS[i].places.filter(placeOn).slice().sort((a, b) => (b.k === "landmark") - (a.k === "landmark"));
  const told = new Set(), aka = [];
  const keyOf = r => r[0] + "/" + r[1] + "/" + r[3];
  const parts = here.map((p, j) => {
    const refs = p.r.filter(refOn).filter(r => !told.has(keyOf(r))).sort((a, b) => (a[2] || 9999) - (b[2] || 9999));
    if (j && !refs.length){ aka.push(p.n); return ""; }
    refs.forEach(r => told.add(keyOf(r)));
    const items = refs.map(r => `<li><b>${esc(S[r[0]].name)}</b>${r[2] ? ` · ${r[2]}` : ""}${r[3] ? `<br><q>${esc(r[3])}</q>` : ""}
        <br><a href="${chapLink(r[0], r[1])}">${esc(chapName(S[r[0]], r[1]) || "Read")} →</a></li>`).join("");
    const lot = p.lot ? `<p class="basis">${p.lot.corner ? "A building at this corner today" : "On this lot today"}: ${p.lot.name
      ? (p.lot.landmark ? (COMP.url ? `<a href="${esc(compHref(p.lot.landmark))}" target="_blank" rel="noopener">${esc(p.lot.name)}</a>` : esc(p.lot.name)) + ", a designated landmark"
                       : esc(p.lot.name) + ", built " + p.lot.yearBuilt)
      : "a building built in " + p.lot.yearBuilt} (<a href="${esc(p.lot.page)}" target="_blank" rel="noopener">King County Assessor</a>).${p.lot.card && p.lot.card.url
      ? ` Its 1937–72 <a href="${esc(p.lot.card.url)}" target="_blank" rel="noopener">record card</a> is in the Washington State Archives.` : ""}</p>` : "";
    return `<section><h3>${esc(p.n)}</h3><p class="basis">${basis(p)}__AKA${j}__</p>${lot}<ol>${items}</ol>${p.l && COMP.url
      ? `<p class="go"><a href="${esc(compHref(p.l))}" target="_blank" rel="noopener">Open in ${guide} ↗</a></p>` : ""}</section>`;
  });
  // Pictures of the place, as it was or is: the stories' own, then free photographs (book_map.py).
  const seen = new Set(), photos = [];
  here.forEach(p => (p.p || []).forEach(ph => { if (!seen.has(ph.src)){ seen.add(ph.src); photos.push(ph); } }));
  MPHOTOS = photos;
  box.innerHTML = (photos.length ? photoBlock(0) : "")
    + parts.join("").replace("__AKA0__", aka.length ? ` The chapters also give it as ${aka.map(esc).join(" and ")}.` : "").replace(/__AKA\d+__/g, "")
    + `<p class="back"><a href="#" data-back="1">← Every place on the map</a></p>`;
  box.scrollTop = 0;                     // a place opens at its pictures, not where the list was scrolled
  pictures(box);
  if (!window.matchMedia("(min-width:900px)").matches) box.scrollIntoView({block: "nearest", behavior: "smooth"});
}
let MPHOTOS = [];
function photoBlock(k){
  const ph = MPHOTOS[k];
  const thumbs = MPHOTOS.length > 1 ? `<div class="thumbs">${MPHOTOS.map((p, j) =>
    `<button type="button" data-ph="${j}" aria-pressed="${j === k}" aria-label="Picture ${j + 1}"><img data-src="${esc(p.src)}" alt=""></button>`).join("")}</div>` : "";
  return `<div class="phbox"><img class="ph" data-src="${esc(ph.src)}" alt="${esc(ph.cap)}">${thumbs}
    <p class="phcap">${esc(ph.cap)}${ph.credit ? ` · ${ph.href ? `<a href="${esc(ph.href)}" target="_blank" rel="noopener">${esc(ph.credit)}</a>` : esc(ph.credit)}` : ""}</p></div>`;
}
// With nothing chosen, the card lists the places shown, so a pin is never the only way in.
function mapList(){
  const box = el("mpop"); if (!box) return;
  const rows = SPOTS.map((q, i) => ({q, i})).filter(o => spotOn(o.q))
    .sort((a, b) => a.q.places[0].n.localeCompare(b.q.places[0].n));
  box.innerHTML = `<p class="lead">Tap a pin, or a place here.</p><ul class="plist">${rows.map(o => {
    const p = o.q.places.find(x => x.k === "landmark") || o.q.places[0];
    const who = [...new Set(o.q.places.flatMap(x => x.r.filter(refOn).map(r => S[r[0]].name)))];
    return `<li><button type="button" data-i="${o.i}">${esc(p.n)}<small>${esc(who.join(", "))}${o.q.places.some(x => (x.p || []).length) ? " · pictures" : ""}</small></button></li>`;
  }).join("")}</ul>`;
  box.scrollTop = 0;
}
function mapCardClick(e){
  const pick = e.target.closest("[data-i]"), ph = e.target.closest("[data-ph]"), back = e.target.closest("[data-back]");
  if (pick){
    MSEL = +pick.dataset.i; const q = SPOTS[MSEL];
    MV.cx = mercX(q.x); MV.cy = mercY(q.y); MV.s = Math.max(MV.s, 700000);
    mapPop(MSEL); mapPaint();
  } else if (ph){
    const k = +ph.dataset.ph, block = el("mpop").querySelector(".phbox");
    if (block){ block.outerHTML = photoBlock(k); pictures(el("mpop")); }
  } else if (back){
    e.preventDefault(); MSEL = null; mapList(); mapPaint();
  }
}
function mapHint(){
  const h = el("mhint"); if (!h) return;
  const on = SPOTS.filter(spotOn).length;
  h.textContent = on === SPOTS.length ? `${SPOTS.length} places on the map.` : `${on} of ${SPOTS.length} places shown.`;
}
function mapSection(only){
  if (!MAP || !(MAP.pins || []).length) return "";
  const who = ORDER.filter(k => MAP.pins.some(p => p.r.some(r => r[0] === k)));
  const [y0, y1] = mapYears();
  const chips = [`<button type="button" class="chip" data-who="" aria-pressed="${!only}">Everyone</button>`]
    .concat(who.map(k => `<button type="button" class="chip" data-who="${esc(k)}" aria-pressed="${only === k}">${esc(S[k].name)}</button>`)).join("");
  return `<section class="pmap" aria-label="Map of the places these chapters name">
    <div class="chips" role="group" aria-label="Whose places">${chips}</div>
    <p class="yrs"><label>From <input id="my0" type="number" inputmode="numeric" min="${y0}" max="${y1}" value="${y0}"></label><label>to <input id="my1" type="number" inputmode="numeric" min="${y0}" max="${y1}" value="${y1}"></label></p>
    <div class="mstage"><div class="mwrap"><canvas id="mcv" role="img" aria-label="Street map with a pin for each place"></canvas>
      <div class="zoom"><button type="button" id="mzin" aria-label="Zoom in">+</button><button type="button" id="mzout" aria-label="Zoom out">−</button><button type="button" id="mzfit">Fit</button></div></div>
    <div class="mpop" id="mpop" aria-live="polite"></div></div>
    <p class="mhint" id="mhint"></p>
    <p class="mnote"><span class="dot lm"></span>Designated landmarks, at their points in ${esc(COMP.title || "the guide")}. <span class="dot pl"></span>Street addresses, street corners, parks and cemeteries, where they are today. Tap a pin for the people and the chapters. Places without a reliable point are listed further down.</p>
  </section>`;
}
function mapStart(only, focus){
  const cv = el("mcv"); if (!cv || !MAP) return;
  if (!SPOTS.length) makeSpots();
  MWHO = only || null; MY = [null, null]; MSEL = null;
  wireMap(cv);
  el("mzin").onclick = () => mapZoom(1 / 1.5);
  el("mzout").onclick = () => mapZoom(1.5);
  el("mzfit").onclick = mapFit;
  document.querySelectorAll(".pmap .chip").forEach(b => b.onclick = () => {
    MWHO = b.dataset.who || null;
    document.querySelectorAll(".pmap .chip").forEach(c => c.setAttribute("aria-pressed", String(c === b)));
    MSEL = null; mapList(); mapHint(); mapFit();
  });
  const years = () => {
    const [lo, hi] = mapYears();
    let a = parseInt(el("my0").value, 10), b = parseInt(el("my1").value, 10);
    if (isNaN(a)) a = lo; if (isNaN(b)) b = hi; if (a > b) [a, b] = [b, a];
    MY = (a <= lo && b >= hi) ? [null, null] : [a, b];
    if (MSEL == null || !spotOn(SPOTS[MSEL])){ MSEL = null; mapList(); }
    mapHint(); mapPaint();
  };
  el("my0").onchange = years; el("my1").onchange = years;
  const row = document.querySelector(".pmap .chips"), pressed = row && row.querySelector('[aria-pressed="true"]');
  if (row && pressed && row.scrollWidth > row.clientWidth) row.scrollLeft = pressed.offsetLeft - 16;   // a phone's one row
  el("mpop").onclick = mapCardClick;
  mapList();
  if (focus){ const i = SPOTS.findIndex(q => q.places.some(p => p.l === focus)); if (i >= 0){ MSEL = i; mapPop(i); } }
  mapHint(); mapFit();
  if (MSEL != null){ const q = SPOTS[MSEL]; MV = {cx: mercX(q.x), cy: mercY(q.y), s: 1200000}; mapPaint(); }
  loadGeo();
}
function loadGeo(){
  if (GEO){ mapPaint(); return; }
  if (!GEOWAIT) GEOWAIT = fetch(MAP.basemap).then(r => r.ok ? r.json() : Promise.reject(r.status))
    .then(g => { GEO = g; prepGeo(); mapPaint(); })
    .catch(() => { GEOWAIT = null; const h = el("mhint"); if (h) h.textContent = "The street map could not load. The pins and the lists below still work."; });
}
window.addEventListener("resize", () => { if (el("mcv")) mapPaint(); });
function unplacedList(only){
  const rows = ((MAP && MAP.unplaced) || []).filter(p => !only || p.r.some(r => r[0] === only));
  if (!rows.length) return "";
  const why = w => esc(String(w || "").replace(/\s*\([^)]*\)\s*$/, ""));
  const refs = p => [...new Map(p.r.filter(r => !only || r[0] === only).map(r => [r[0] + "/" + r[1], r])).values()]
    .map(r => `<a href="${chapLink(r[0], r[1])}">${esc(S[r[0]].name)}: ${esc(chapName(S[r[0]], r[1]))}</a>`).join("<br>");
  return `<details class="unpl"><summary>${rows.length} more ${rows.length === 1 ? "place" : "places"} the chapters name, not on the map</summary>
    <ul class="places">${rows.map(p => `<li><h3>${esc(p.n)}</h3><p>${why(p.why)}</p><p class="refs">${refs(p)}</p></li>`).join("")}</ul></details>`;
}

function places(only, focus){
  nav("places");
  const ids = Object.keys(D.places).filter(id => !only || D.places[id].refs.some(r => r[0] === only))
    .sort((a, b) => D.places[a].name.localeCompare(D.places[b].name));
  const who = only && S[only] ? S[only].name : "";
  let h = `<header class="story" style="max-width:none"><p class="kicker">${esc(B.title)}${who ? ` · <a href="#/p/${only}">${esc(who)}</a>` : ""}</p>
    <h1>${focus && D.places[focus] ? esc(D.places[focus].name) : "Places"}</h1>
    <p class="lede-s">${focus ? "The chapters that name this place." : MAP && (MAP.pins || []).length
      ? `Where these lives happened: the landmarks, addresses and street corners the chapters name${who ? " in " + esc(who) + "'s story" : ""}. Choose a person or a span of years, and tap a pin.`
      : `Landmarks ${who ? "in " + esc(who) + "'s story" : "named in these stories"}, each with its page in ${esc(COMP.title || "the landmark guide")}.`}</p></header>`;
  h += mapSection(only);
  if (!focus && ids.length && MAP && (MAP.pins || []).length)
    h += `<h2 class="sec">Landmarks ${who ? "in " + esc(who) + "'s story" : "in these stories"}</h2>`;
  h += `<ul class="places">`;
  (focus ? [focus].filter(id => D.places[id]) : ids).forEach(id => {
    const p = D.places[id];
    const refs = p.refs.map(([k, n]) => `<a href="${chapLink(k, n)}">${esc(S[k].name)}: ${esc(chapName(S[k], n))}</a>`).join("<br>");
    h += `<li><h3>${esc(p.name)}</h3>${p.address ? `<p>${esc(p.address)}</p>` : ""}<p class="refs">${refs}</p>
      ${COMP.url ? `<p><a href="${esc(compHref(id))}" target="_blank" rel="noopener">Open in ${esc(COMP.title || "the guide")} ↗</a></p>` : ""}</li>`;
  });
  if (focus && !D.places[focus]) h += `<li><p>None of these stories names that place yet.</p></li>`;
  h += `</ul>`;
  return focus ? h : h + unplacedList(only);
}

// ── the archive (--archive): a partner archive's transcribed pages, fetched when opened ──
let ARC = null, ARN = null;
const ARI = {};
// dataFiles (archive.json): {"base": "/u/<owner>/", "where": {file: companion slug}}: data past one deploy's 16 MB lives in
// companion hosted pages on the same site, at <base><slug>/resources/archive/<file> (Griot's Archive, 2026-12-20).
const arWhere = f => { const D = ARC && ARC.dataFiles, s = D && D.where && D.where[f];
  return s && /^[a-z0-9-]+$/.test(s) && /^\/u\/[A-Za-z0-9_-]+\/$/.test(D.base) ? D.base + s + "/resources/archive/" + f : AR.src.replace(/[^/]+$/, f); };
const arGet = f => fetch(arWhere(f)).then(r => r.ok ? r.json() : Promise.reject(r.status));
// One fetch per file even when two draws ask at once (a front look draws twice at load: 12-21, every file came twice);
// a failed fetch is forgotten, so the next ask tries again.
const AROnce = {};
const arOnce = (k, make) => AROnce[k] || (AROnce[k] = make().catch(e => { delete AROnce[k]; throw e; }));
const arLoad = () => ARC ? Promise.resolve(ARC) : arOnce("archive", () => arGet("archive.json").then(j => (ARC = j)));
// A large issue, and the list of names, come in parts (a hosted file is at most 2 MB).
const arIssue = id => ARI[id] ? Promise.resolve(ARI[id])
  : arOnce("issue" + id, () => Promise.all((ARC.issues[id].files || [ARC.issues[id].file]).map(arGet)).then(fs => (ARI[id] = {slug: fs[0].slug, pages: fs.flatMap(f => f.pages)})));
const arNames = () => ARN ? Promise.resolve(ARN)
  : ARC.nameFiles ? arOnce("names", () => Promise.all(ARC.nameFiles.map(arGet)).then(fs => (ARN = fs.flat()))) : Promise.resolve(ARN = ARC.names || []);
const arIssues = () => ARC.issues.filter(Boolean);
const arTier = a => ARC.tiers.find(t => a >= t[0]) || ARC.tiers[ARC.tiers.length - 1];
const arBadge = a => `<span class="conf ${arTier(a)[2]}">${a.toFixed(a === 100 ? 0 : 1)}%</span>`;
const arShort = l => { const m = /(\d+)$/.exec(l || ""); return m ? m[1] : (l || "").split(/\s+/).map(w => w[0]).join(""); };
const arNorm = s => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
// "Grosse" finds "Grose": every letter may repeat, so a doubled or single letter matches either.
const arRe = q => new RegExp(arNorm(q).trim().split(/\s+/).map(w => [...w.replace(/(.)\1+/g, "$1")].map(c => c.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "+").join("")).join("[\\s\\W]+"), "i");
// An issue's name, with its date unless the title already carries its year ("…November 1909", "…August 25th, 1917").
const arName = i => { const x = ARC.issues[i], y = /\d{4}/.exec(x.date || ""); return x.date && !(y && x.title.includes(y[0])) ? `${x.title}, ${x.date}` : x.title; };
const arCite = (i, s, l) => `<a href="#/archive/${i}/${s}">${esc(arName(i))}, ${esc(l)}</a>`;
const arNote = () => ARC.contentNote ? `<p class="refs">${esc(ARC.contentNote)}</p>` : "";
const arLabel = (i, s) => ((ARC.issues[i].pages.find(p => p.s === s) || {}).l) || `Sheet ${s}`;
// Two ways to read a page (2026-12-17). The reader, the default: the scan beside clean text, the paragraph being read
// outlined on the scan. The editor view (?editor in the address): how far the two readings agree and the spots to check.
const arEd = () => /[?&]editor\b/.test(location.search);
// pageImages (about.json): {"base": "/u/<owner>/", "where": {issue id: [[first sheet, last sheet, companion slug]]}}
const arImg = (id, s) => { const P = ARC.pageImages, r = P && P.where && (P.where[id] || []).find(([a, b]) => s >= a && s <= b); return r ? P.base + r[2] + "/resources/pg/" + id + "-" + s + ".json" : null; };
const arMode = () => `<p class="refs ar-mode">${arEd()
  ? `Editor view: how far the two readings agree, and the spots to check. <a href="${esc(location.pathname + location.hash)}" data-mode="reader">Reader view</a>`
  : `<a href="${esc(location.pathname + "?editor" + location.hash)}" data-mode="editor">Editor view</a>`}</p>`;
const arClean = p => p.t.split(/\n{2,}/).map((par, k) => `<p data-k="${k}">${arStyle(esc(par)).replace(/\n/g, "<br>")}</p>`).join("");
const arHi = (text, re) => { const m = re.exec(text); return m ? esc(text.slice(0, m.index)) + `<b>${esc(m[0])}</b>` + esc(text.slice(m.index + m[0].length)) : esc(text); };

// Only the latest call draws: a front look re-runs route() at load (12-17: the reader was drawn twice, 0.7 s apart,
// wiping a reader's first click and zoom), and quick page turns would otherwise land out of order.
let arTurn = 0;
function archive(parts){
  const list = (AR.lists || []).find(l => l.id === parts[0]);
  nav(list ? "list:" + list.id : "archive");
  const want = location.hash, turn = ++arTurn;
  arLoad().then(() => list ? arList(list.id) : parts[0] === "search" ? arSearch(decodeURIComponent(parts.slice(1).join("/")))
                    : /^\d+$/.test(parts[0] || "") && /^\d+$/.test(parts[1] || "") ? arPage(+parts[0], +parts[1])
                    : arHome())
    .then(h => { if (location.hash !== want || turn !== arTurn) return; el("view").innerHTML = h; arWire(); document.title = ARSOLO ? ARC.title : `${ARC.title} · ${B.title}`; })
    .catch(() => { if (location.hash === want && turn === arTurn) el("view").innerHTML = `<p>The archive could not be loaded. <a href="#/archive">Try again</a>.</p>`; });
  return `<p class="lede-s">Opening the archive…</p>`;
}
function arHead(kicker, title){
  return `<header class="story" style="max-width:none"><p class="kicker">${kicker}</p><h1>${esc(title)}</h1></header>`;
}
function arForm(q){
  return `<form class="arq" id="arq" role="search"><input type="search" id="arqi" value="${esc(q || "")}" placeholder="Search a name, a place or any word" aria-label="Search the archive"><button type="submit">Search</button></form>`;
}
function arHome(){
  const people = ARC.top || ARC.names.filter(n => n.k === "p" && n.m.length > 1).slice(0, 24).map(n => ({n: n.n, c: n.m.length}));
  let h = arHead(esc(ARC.kicker || ""), ARC.title) + (ARC.about || []).map(p => `<p class="lede-s">${esc(p)}</p>`).join("") + arNote() + arForm("");
  if ((ARC.lists || []).length) h += `<h2 class="sec">People</h2><ul class="ar-lists">${ARC.lists.map(l => `<li><a href="#/archive/${esc(l.id)}"><b>${esc(l.title)}</b>${l.blurb ? `<span>${esc(l.blurb)}</span>` : ""}</a></li>`).join("")}</ul>`;
  h += `<h2 class="sec">Publications</h2>`;
  (ARC.shown || arIssues().map(i => i.id)).map(id => ARC.issues[id]).forEach(i => {
    h += `<section class="ar-issue"><h3>${esc(i.title)}</h3>
      <p class="when">${esc(i.date)} · ${i.pages.length} pages${arEd() ? ` · ${arBadge(i.mean)} of words confirmed by both readings` : ""}</p>
      ${i.note ? `<p>${esc(i.note)}</p>` : ""}
      <ol class="ar-pages" aria-label="Pages">${i.pages.map(p => `<li><a ${arEd() ? `class="${arTier(p.a)[2]}" ` : ""}href="#/archive/${i.id}/${p.s}" title="${esc(p.l)}${arEd() ? `: ${p.a}%` : ""}">${esc(arShort(p.l))}</a></li>`).join("")}</ol>
      <p class="refs"><a href="${esc(i.hub)}" target="_blank" rel="noopener">${esc(i.hubLabel || "This item in the Griot's Archive")} ↗</a></p></section>`;
  });
  if (arEd()) h += `<div class="ar-legend">${ARC.tiers.map(t => `<span><span class="conf ${t[2]}">${t[0] ? t[0] + "%+" : "below"}</span> ${esc(t[1])}</span>`).join("")}</div>`;
  if (people.length) h += `<h2 class="sec">Named most often</h2><ul class="ar-chips">${people.map(n => `<li><a href="#/archive/search/${encodeURIComponent(n.n)}">${esc(n.n)}<small>${n.c}</small></a></li>`).join("")}</ul>`;
  h += `<h2 class="sec">How this was made</h2>` + (ARC.method || []).map(p => `<p class="lede-s">${esc(p)}</p>`).join("");
  if (ARC.credit) h += `<p class="refs" style="margin-top:14px">${ARC.creditUrl ? `<a href="${esc(ARC.creditUrl)}" target="_blank" rel="noopener">${esc(ARC.credit)}</a>` : esc(ARC.credit)}</p>`;
  return h + arMode();
}
// A list of people (archive.json `lists`): groups of rows, each a name, its quotes or one plain line, tags and links.
function arList(id){
  const meta = ARC.lists.find(l => l.id === id);
  return arGet(meta.file).then(L => {
    const back = `<a href="#/archive">${esc(ARC.title)}</a>`;
    const link = ([t, u]) => /^#\//.test(u) ? `<a href="${esc(u)}">${esc(t)}</a>`
      : /^https:\/\//.test(u) ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>` : "";
    const row = r => `<article class="ar-row" data-q="${esc([r.name, r.aka].concat(r.quotes.map(q => q[1]), r.tags).join(" ").toLowerCase())}">
      <h3>${esc(r.name)}${r.aka ? `<small>${esc(r.aka)}</small>` : ""}</h3>
      ${r.quotes.map(([l, t]) => r.plain ? `<p>${esc(t)}</p>` : `<p>${l ? `<span class="lbl">${esc(l)}</span>` : ""}<q>${esc(t)}</q></p>`).join("")}
      ${r.tags.length ? `<p class="tags">${r.tags.map(esc).join(" · ")}</p>` : ""}
      ${r.links.length ? `<p class="links">${r.links.map(link).join("")}</p>` : ""}</article>`;
    const n = L.groups.reduce((a, g) => a + g.rows.length, 0);
    return arHead(back, L.title) + (L.intro || []).map(p => `<p class="lede-s">${esc(p)}</p>`).join("") + arNote()
      + `<form class="arq" id="arlf" role="search"><input type="search" id="arlq" placeholder="Find a name or a word in these ${n}" aria-label="Find in this list"></form>`
      + L.groups.map(g => `<section class="ar-grp"><h2 class="sec">${esc(g.title)}</h2>${g.note ? `<p class="lede-s">${esc(g.note)}</p>` : ""}${g.rows.map(row).join("")}</section>`).join("")
      + `<p class="refs" id="arlnone" hidden>No one in this list matches.</p>`;
  });
}
function arSearch(q){
  const back = `<a href="#/archive">${esc(ARC.title)}</a>`;
  if (!q.trim()) return Promise.resolve(arHead(back, "Search") + arForm(""));
  const re = arRe(q), KIND = {p: "Person", o: "Organization", l: "Place", a: "Address"}, want = location.hash;
  // The names come first; the pages' full text (every transcript, several MB) fills in after.
  return arNames().then(NM => {
    const names = NM.filter(n => re.test(arNorm(n.n))).sort((a, b) => "pola".indexOf(a.k) - "pola".indexOf(b.k) || b.m.length - a.m.length).slice(0, 40);
    let h = arHead(back, `“${q}”`) + arForm(q) + arNote();
    if (names.length){
      h += `<h2 class="sec">${names.length} ${names.length === 1 ? "name" : "names"} in the index</h2><ul class="ar-hits">`;
      names.forEach(n => {
        h += `<li><h3 style="margin:0;font:600 19px/1.3 var(--serif)">${esc(n.n)} <small class="src">${KIND[n.k]} · ${n.m.length} ${n.m.length === 1 ? "mention" : "mentions"}</small></h3>`
          + n.m.slice(0, 8).map(([i, s, c]) => `<p class="src" style="margin:6px 0 0">${arCite(i, s, arLabel(i, s))}</p>${c ? `<q>${arHi(arPlain(c), re)}</q>` : ""}`).join("")
          + (n.m.length > 8 ? `<p class="src">and ${n.m.length - 8} more</p>` : "") + `</li>`;
      });
      h += `</ul>`;
    }
    h += `<div id="arhits"><p class="lede-s">Searching the pages…</p></div>`;
    const all = arIssues();
    let got = 0;
    Promise.all(all.map(i => arIssue(i.id).then(() => { got++;
      const box = el("arhits"), p = box && box.querySelector(".lede-s");
      if (p && location.hash === want && got < all.length) p.textContent = `Searching the pages… ${got} of ${all.length} publications`; })))
      // Wait for the results page to be drawn: with every page already loaded (a second search), the hits were ready
      // before it was, found no place to go, and "Searching the pages…" stayed for good (12-21, "Dusanne").
      .then(() => new Promise(r => setTimeout(r)))
      .then(() => {
      const hits = [];
      (ARC.shown || arIssues().map(i => i.id)).map(id => ARC.issues[id]).forEach(i => ARI[i.id].pages.forEach(p => {
        const m = re.exec(p.t); if (!m) return;
        const a = Math.max(0, p.t.lastIndexOf("\n", m.index) + 1, m.index - 160), b = Math.min(p.t.length, m.index + m[0].length + 200);
        hits.push({i: i.id, s: p.s, l: p.l, snip: (a > 0 ? "…" : "") + arPlain(p.t.slice(a, b)).replace(/\s+/g, " ") + (b < p.t.length ? "…" : "")});
      }));
      const box = el("arhits");
      if (!box || location.hash !== want) return;
      box.innerHTML = hits.length
        ? `<h2 class="sec">${hits.length} ${hits.length === 1 ? "page" : "pages"} with these words</h2><ul class="ar-hits">`
          + hits.slice(0, 60).map(x => `<li><p class="src" style="margin:0">${arCite(x.i, x.s, x.l)}</p><q>${arHi(x.snip, re)}</q></li>`).join("") + `</ul>`
          + (hits.length > 60 ? `<p class="src">The first 60 pages are shown. Add a word to narrow the search.</p>` : "")
        : names.length ? "" : `<p class="lede-s">Nothing in these pages matches. Try part of a name, or another spelling.</p>`;
    }).catch(() => { const box = el("arhits"); if (box) box.innerHTML = `<p class="src">The pages could not be searched just now.</p>`; });
    return h;
  });
}
// A transcript marks bold and italic print as **bold** and *italic*; a lone * (a footnote, a row of stars) stays as printed.
function arStyle(html){
  const held = [], whole = x => (x.match(/<mark/g) || []).length === (x.match(/<\/mark/g) || []).length;
  return html.replace(/<[^>]*>/g, t => `\u0001${held.push(t) - 1}\u0002`)
    .replace(/(^|[^*])\*{2,3}(?=[^\s*])([^*]{1,400}?)\*{2,3}(?!\*)/g, (m, a, x) => balanced(x) ? `${a}<strong>${x}</strong>` : a + x)
    .replace(/(^|[^*\w])\*(?=[^\s*])([^*\n]{0,300}?[^\s*])\*(?![*\w])/g, (m, a, x) => balanced(x) ? `${a}<em>${x}</em>` : a + x)
    .replace(/\u0001(\d+)\u0002/g, (m, k) => held[k]);
  function balanced(x){ return whole(x.replace(/\u0001(\d+)\u0002/g, (m, k) => held[k])); }
}
const arPlain = s => String(s || "").replace(/\*{2,3}/g, "").replace(/(^|[^*\w])\*(?=[^\s*])([^*\n]{0,300}?[^\s*])\*(?![*\w])/g, "$1$2");
function arText(p){
  // The transcript with the words the second reading did not confirm marked; a mark never spans a line break.
  let out = "", at = 0;
  const marks = [...p.fl].sort((a, b) => a[0] - b[0]);
  marks.forEach(([s, e, other]) => {
    if (s < at) return;
    out += esc(p.t.slice(at, s));
    out += p.t.slice(s, e).split("\n").map(seg => seg ? `<mark tabindex="0" data-alt="${esc(other)}" title="Second reading: ${esc(other)}">${esc(seg)}</mark>` : "").join("\n");
    at = e;
  });
  out += esc(p.t.slice(at));
  return out.split(/\n{2,}/).map((par, k) => `<p data-k="${k}">${arStyle(par).replace(/\n/g, "<br>")}</p>`).join("");
}
function arPage(id, s){
  const i = ARC.issues[id];
  if (!i) return Promise.resolve(notFound());
  return arIssue(id).then(f => {
    const k = f.pages.findIndex(p => p.s === s);
    if (k < 0) return notFound();
    const p = f.pages[k], prev = f.pages[k - 1], next = f.pages[k + 1], t = arTier(p.a);
    const IX = [["p", "People"], ["o", "Organizations"], ["l", "Places"], ["a", "Addresses"]];
    const side = IX.filter(([c]) => (p.ix[c] || []).length).map(([c, label]) => `<h4>${label}</h4><ul>${p.ix[c].map(([n, ctx]) =>
      `<li><a href="#/archive/search/${encodeURIComponent(n)}">${esc(n)}</a>${ctx && c === "p" ? `<small>${esc((x => x.length > 140 ? x.slice(0, 140) + "…" : x)(arPlain(ctx)))}</small>` : ""}</li>`).join("")}</ul>`).join("");
    const ed = arEd(), img = p.bx && arImg(id, s);
    const text = ed ? `<div class="ar-tx">${arText(p)}</div>` : `<div class="ar-rtx">${arClean(p)}</div>`;
    const stat = `${arBadge(p.a)} ${esc(t[1])}. The second reading confirms ${p.a}% of this page's ${p.w} words.${p.fl.length ? ` ${p.fl.length} highlighted ${p.fl.length === 1 ? "spot" : "spots"} to check: tap one to see the other reading.` : ""}${p.u ? ` ${p.u} ${p.u === 1 ? "word" : "words"} marked uncertain in brackets.` : ""}`;
    const second = ed && (p.so || []).length ? `<details style="margin-top:14px"><summary>Text only the second reading has (${p.so.length})</summary><ul>${p.so.map(x => `<li>${esc(x)}</li>`).join("")}</ul><p class="src">Often a description of a picture, or the same words in another order. Worth a look against the scan.</p></details>` : "";
    if (img){
      const go = q => q ? `href="#/archive/${id}/${q.s}"` : `aria-disabled="true"`;
      const mode = ed ? location.pathname + location.hash : location.pathname + "?editor" + location.hash;
      const links = `<a href="${esc(p.scan)}" target="_blank" rel="noopener">See the scan ↗</a> · <a href="${esc(p.h || i.hub)}" target="_blank" rel="noopener">${esc(i.hubLabel || "This item in the Griot's Archive")} ↗</a>`;
      return `<div class="ar-read${localStorage.getItem("ar-notext") ? " notext" : ""}" id="arread" data-id="${id}" data-s="${s}" data-img="${esc(img)}">`
        + `<div class="ar-bar"><h1><a href="#/archive" title="All of ${esc(ARC.title)}">${esc(arName(id))}</a> <span>· ${esc(p.l)}</span></h1>`
        + `<a class="b" ${go(prev)} title="Previous page (←)" aria-label="Previous page" id="arprev">‹</a><span class="n">${k + 1} / ${f.pages.length}</span><a class="b" ${go(next)} title="Next page (→)" aria-label="Next page" id="arnext">›</a>`
        + `<span class="sp"></span><span class="g"><button type="button" class="b" id="arzout" title="Zoom out (−)" aria-label="Zoom out">−</button><span class="n" id="arzv">100%</span><button type="button" class="b" id="arzin" title="Zoom in (+)" aria-label="Zoom in">+</button><button type="button" class="b" id="arfit" title="See the whole page (0)">Fit</button></span>`
        + `<span class="g wide"><a class="b" href="${esc(p.scan)}" target="_blank" rel="noopener" title="The scan itself">Scan ↗</a><a class="b" href="${esc(p.h || i.hub)}" target="_blank" rel="noopener" title="${esc(i.hubLabel || "This item in the Griot's Archive")}">Archive ↗</a></span>`
        + `<span class="g"><a class="b" href="${esc(mode)}" data-mode="${ed ? "reader" : "editor"}" aria-pressed="${ed}" title="${ed ? "Back to the reader" : "The editor view: how far the two readings agree, and the spots to check"}">Editor</a><button type="button" class="b" id="artext" aria-pressed="true" title="Show or hide the text">Text</button></span></div>`
        + `<div class="ar-stage" id="arstage" tabindex="0" aria-label="The scan of ${esc(arName(id))}, ${esc(p.l)}. Drag to move it, pinch or Ctrl-scroll to zoom, click a section to read it."><div class="ar-canvas" id="arcanvas"><img id="arpic" alt=""><div class="ar-hl" id="arhl"></div></div><p class="ar-msg" id="armsg">Loading the scan…</p></div>`
        + `<div class="ar-side">${ed ? `<p class="ar-stat">${stat}</p>` : ""}${text}${side ? (ed ? `<div class="ar-names"><div class="ar-ix">${side}</div></div>` : `<details class="ar-names"><summary>Names on this page</summary><div class="ar-ix">${side}</div></details>`) : ""}${second}${arNote()}<p class="refs ar-ph">${links}</p></div></div>`;
    }
    const names = ed ? `<aside class="ar-ix">${side || `<p class="src">No names on this page.</p>`}</aside>`
      : side ? `<details class="ar-names"><summary>Names on this page</summary><div class="ar-ix">${side}</div></details>` : "";
    let h = arHead(`<a href="#/archive">${esc(ARC.title)}</a> · ${esc(arName(id))}`, p.l);
    if (ed) h += `<p class="lede-s">${stat}</p>`;
    h += `<p class="refs"><a href="${esc(p.scan)}" target="_blank" rel="noopener">See the scan ↗</a> · <a href="${esc(p.h || i.hub)}" target="_blank" rel="noopener">${esc(i.hubLabel || "This item in the Griot's Archive")} ↗</a></p>`;
    h += ed ? `<div class="ar-cols">${text}${names}</div>` : `<div class="ar-solo">${text}${names}</div>`;
    h += arNote() + second;
    h += `<nav class="pager" aria-label="Pages">${prev ? `<a href="#/archive/${id}/${prev.s}"><small>← Previous page</small><b>${esc(prev.l)}</b></a>` : `<a href="#/archive"><small>← Back to</small><b>${esc(ARC.title)}</b></a>`}${next ? `<a class="nx" href="#/archive/${id}/${next.s}"><small>Next page →</small><b>${esc(next.l)}</b></a>` : ""}</nav>`;
    return h + arMode();
  });
}
// The reader: the page picture comes from the archive's companion page. S = screen pixels per pixel of the page as the
// outlines measure it (p.iw x p.ih); tx, ty = where the page's corner sits on the stage. The canvas is resized, not
// scaled, so the browser draws the sharp picture at each zoom.
function arReader(rd){
  const stage = el("arstage"), cv = el("arcanvas"), pic = el("arpic"), hl = el("arhl"), zv = el("arzv"), msg = el("armsg");
  const side = rd.querySelector(".ar-side"), p = ARI[+rd.dataset.id].pages.find(x => x.s === +rd.dataset.s), bx = p.bx || [];
  const IW = p.iw, IH = p.ih;
  const paras = [...side.querySelectorAll("[data-k]")].filter(x => (bx[+x.dataset.k] || []).length);
  const bar = document.querySelector(".top");
  const fitTop = () => rd.style.setProperty("--artop", (bar && /sticky|fixed/.test(getComputedStyle(bar).position) ? bar.offsetHeight : 0) + "px");
  fitTop();
  hl.innerHTML = bx.map((rs, k) => (rs || []).map(([x, y, w, h]) => `<i data-k="${k}" style="left:${x / 10}%;top:${y / 10}%;width:${w / 10}%;height:${h / 10}%"></i>`).join("")).join("");
  const mark = (cls, k) => { hl.querySelectorAll("i." + cls).forEach(i => i.classList.remove(cls)); if (k >= 0) hl.querySelectorAll(`i[data-k="${k}"]`).forEach(i => i.classList.add(cls)); };
  let S = 1, tx = 0, ty = 0, fitS = 1, on = -1, hov = -1, quiet = 0;
  const maxS = () => Math.max(fitS * 2, Math.min(fitS * 8, (pic.naturalWidth || IW * 1.5) / IW * 2.5));
  const apply = anim => {
    cv.classList.toggle("anim", !!anim);
    cv.style.width = IW * S + "px"; cv.style.height = IH * S + "px";
    cv.style.transform = `translate(${tx}px,${ty}px)`;
    zv.textContent = Math.round(S / fitS * 100) + "%";
  };
  const clamp = () => {            // a page smaller than the stage sits centred; a bigger one may not leave the stage
    const W = stage.clientWidth, H = stage.clientHeight, w = IW * S, h = IH * S, m = 40;
    tx = w <= W ? (W - w) / 2 : Math.min(m, Math.max(W - w - m, tx));
    ty = h <= H ? (H - h) / 2 : Math.min(m, Math.max(H - h - m, ty));
  };
  const measure = () => { fitS = Math.min((stage.clientWidth - 24) / IW, (stage.clientHeight - 24) / IH) || 1; };
  const fit = anim => { measure(); S = fitS; clamp(); apply(anim); };
  const zoomAt = (ns, cx, cy, anim) => {            // keep the point of the page under (cx, cy) where it is
    ns = Math.min(maxS(), Math.max(fitS, ns));
    const ix = (cx - tx) / S, iy = (cy - ty) / S;
    S = ns; tx = cx - ix * S; ty = cy - iy * S; clamp(); apply(anim);
  };
  const zoomBy = f => zoomAt(S * f, stage.clientWidth / 2, stage.clientHeight / 2, true);
  const region = k => {
    let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
    (bx[k] || []).forEach(([x, y, w, h]) => { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x + w); y1 = Math.max(y1, y + h); });
    return [x0 * IW / 1000, y0 * IH / 1000, x1 * IW / 1000, y1 * IH / 1000];
  };
  // Centre a section. From the whole-page view, first zoom to a comfortable size (the section about half the stage
  // wide, the whole width on a phone); once zoomed, the reader's own zoom stays (as on Dangerous Press: 12-17, his
  // 249% kept, not our 377%). A section taller than the stage shows its top.
  const focus = k => {
    const [x0, y0, x1, y1] = region(k), W = stage.clientWidth, H = stage.clientHeight, rw = x1 - x0, rh = y1 - y0;
    if (S <= fitS * 1.05) S = Math.min(maxS(), fitS * (W < 600 ? 4 : 2.6), Math.max(fitS * 1.4, (W < 600 ? 0.94 : 0.52) * W / rw));
    tx = rw * S <= 0.94 * W ? W / 2 - (x0 + rw / 2) * S : 0.03 * W - x0 * S;
    ty = rh * S <= 0.86 * H ? H / 2 - (y0 + rh / 2) * S : 0.06 * H - y0 * S;
    clamp(); apply(true);
  };
  // Bring a section into view without changing the zoom (the text is scrolling past it).
  const reveal = k => {
    if (S <= fitS * 1.02) return;
    const [x0, y0, x1, y1] = region(k), W = stage.clientWidth, H = stage.clientHeight;
    const sx0 = tx + x0 * S, sx1 = tx + x1 * S, sy0 = ty + y0 * S, sy1 = ty + y1 * S;
    if (sx0 >= 0 && sx1 <= W && sy0 >= 0 && sy0 <= H * 0.7) return;
    if (sx0 < 0 || sx1 > W) tx = (x1 - x0) * S <= W ? W / 2 - (x0 + x1) / 2 * S : 20 - x0 * S;
    if (sy0 < 0 || sy0 > H * 0.7) ty = (y1 - y0) * S <= 0.86 * H ? H / 2 - (y0 + y1) / 2 * S : 0.06 * H - y0 * S;
    clamp(); apply(true);
  };
  const select = (k, from) => {
    if (k < 0) return;
    on = k; mark("on", k);
    side.querySelectorAll("[data-k].on").forEach(x => x.classList.remove("on"));
    const q = side.querySelector(`[data-k="${k}"]`);
    if (q) q.classList.add("on");
    if (from === "scroll"){ reveal(k); return; }
    focus(k);
    if (from === "scan" && q){ quiet = Date.now() + 900; q.scrollIntoView({block: "nearest", behavior: "smooth"}); if (q.getBoundingClientRect().top > side.getBoundingClientRect().bottom - 60 || q.getBoundingClientRect().bottom < side.getBoundingClientRect().top + 30) q.scrollIntoView({block: "start", behavior: "smooth"}); }
  };
  // Which section is at a point of the page (thousandths); a near miss counts when slack is given.
  const hit = (x, y, slack) => {
    let best = -1, bd = 1e9, ba = 1e12;
    bx.forEach((rs, k) => (rs || []).forEach(([a, b, w, h]) => {
      const d = Math.hypot(Math.max(a - x, 0, x - a - w), Math.max(b - y, 0, y - b - h));
      if (d < bd || (d === bd && w * h < ba)){ bd = d; ba = w * h; best = k; }
    }));
    return bd <= slack ? best : -1;
  };
  const at = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * 1000, (e.clientY - r.top) / r.height * 1000]; };
  // Drag to move, two fingers to pinch, a click (no drag) picks a section; with no mouse button down, hovering outlines it.
  const pts = new Map();
  let drag = null, moved = false, pinch = null;
  stage.addEventListener("pointerdown", e => {
    if (e.button > 0 || e.target.closest("a")) return;
    stage.setPointerCapture(e.pointerId);
    pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pts.size === 1){ drag = {x: e.clientX, y: e.clientY, tx, ty}; moved = false; }
    else if (pts.size === 2){ const [a, b] = [...pts.values()]; pinch = {d: Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, S}; drag = null; moved = true; }
  });
  stage.addEventListener("pointermove", e => {
    if (!pts.has(e.pointerId)){
      if (e.pointerType !== "mouse") return;
      const [x, y] = at(e), k = x >= 0 && x <= 1000 && y >= 0 && y <= 1000 ? hit(x, y, 0) : -1;
      if (k !== hov){ hov = k; mark("hov", k); stage.classList.toggle("over", k >= 0); }
      return;
    }
    pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pinch && pts.size === 2){
      const [a, b] = [...pts.values()], r = stage.getBoundingClientRect();
      zoomAt(pinch.S * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch.d, (a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top);
      return;
    }
    if (drag){
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (!moved && Math.hypot(dx, dy) > 5){ moved = true; stage.classList.add("drag"); if (hov >= 0){ hov = -1; mark("hov", -1); } }
      if (moved){ tx = drag.tx + dx; ty = drag.ty + dy; clamp(); apply(); }
    }
  });
  const up = e => {
    if (!pts.has(e.pointerId)) return;
    pts.delete(e.pointerId);
    stage.classList.remove("drag");
    if (pinch){ if (pts.size < 2) pinch = null; if (pts.size === 1){ const [a] = [...pts.values()]; drag = {x: a[0], y: a[1], tx, ty}; } return; }
    if (drag && !moved && e.type === "pointerup"){
      const [x, y] = at(e);
      const k = hit(x, y, 0) >= 0 ? hit(x, y, 0) : hit(x, y, 14);
      if (k >= 0) select(k, "scan");
    }
    drag = null;
  };
  stage.addEventListener("pointerup", up);
  stage.addEventListener("pointercancel", up);
  stage.addEventListener("pointerleave", () => { if (hov >= 0){ hov = -1; mark("hov", -1); stage.classList.remove("over"); } });
  // A trackpad pinch arrives as a wheel with Ctrl held. Otherwise the wheel moves a zoomed page, and zooms a whole one.
  stage.addEventListener("wheel", e => {
    e.preventDefault();
    const r = stage.getBoundingClientRect(), big = S > fitS * 1.01;
    const dy = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY, dx = e.deltaMode === 1 ? e.deltaX * 16 : e.deltaX;
    if (e.ctrlKey || e.metaKey || !big) zoomAt(S * Math.exp(-dy * (e.ctrlKey ? 0.01 : 0.002)), e.clientX - r.left, e.clientY - r.top);
    else { tx -= dx; ty -= dy; clamp(); apply(); }
  }, {passive: false});
  el("arzin").addEventListener("click", () => zoomBy(1.4));
  el("arzout").addEventListener("click", () => zoomBy(1 / 1.4));
  el("arfit").addEventListener("click", () => fit(true));
  const tb = el("artext");
  tb.setAttribute("aria-pressed", !rd.classList.contains("notext"));
  tb.addEventListener("click", () => {
    const off = rd.classList.toggle("notext");
    tb.setAttribute("aria-pressed", !off);
    try { off ? localStorage.setItem("ar-notext", "1") : localStorage.removeItem("ar-notext"); } catch (e) {}
    const was = S <= fitS * 1.02;
    requestAnimationFrame(() => { measure(); if (was) fit(); else { clamp(); apply(); } });
  });
  const key = e => {
    if (!rd.isConnected){ removeEventListener("keydown", key); return; }
    if (e.metaKey || e.ctrlKey || e.altKey || (e.target.closest && e.target.closest("input,textarea,select,[contenteditable]"))) return;
    const pv = el("arprev"), nx = el("arnext");
    if (e.key === "+" || e.key === "=") zoomBy(1.4);
    else if (e.key === "-" || e.key === "_") zoomBy(1 / 1.4);
    else if (e.key === "0" || e.key === "Escape") fit(true);
    else if (e.key === "ArrowLeft" && pv && pv.getAttribute("href")) location.hash = pv.getAttribute("href");
    else if (e.key === "ArrowRight" && nx && nx.getAttribute("href")) location.hash = nx.getAttribute("href");
    else return;
    e.preventDefault();
  };
  addEventListener("keydown", key);
  const onResize = () => {
    if (!rd.isConnected){ removeEventListener("resize", onResize); return; }
    fitTop();
    const was = S <= fitS * 1.02;
    requestAnimationFrame(() => { measure(); if (was) fit(); else { S = Math.max(S, fitS); clamp(); apply(); } });
  };
  addEventListener("resize", onResize);
  // Clicking a paragraph zooms the scan to it; scrolling the text marks the paragraph a third of the way down.
  // A click wins over a scroll still settling (trackpad coast, or the panel scrolled to show the paragraph).
  paras.forEach(x => x.addEventListener("click", e => { if (!e.target.closest("mark,a")){ quiet = Date.now() + 700; select(+x.dataset.k, "text"); } }));
  let tick = 0;
  side.addEventListener("scroll", () => {
    if (tick || Date.now() < quiet) return;
    tick = requestAnimationFrame(() => {
      tick = 0;
      if (Date.now() < quiet) return;
      const line = side.getBoundingClientRect().top + side.clientHeight * 0.3;
      let best = -1;
      for (const x of paras){ if (x.getBoundingClientRect().top <= line) best = +x.dataset.k; else break; }
      if (best >= 0 && best !== on) select(best, "scroll");
    });
  }, {passive: true});
  fit();
  fetch(rd.dataset.img).then(r => r.ok ? r.json() : Promise.reject(r.status)).then(j => {
    pic.onload = () => { msg.remove(); };
    pic.onerror = () => { msg.innerHTML = `The scan did not load. <a href="${esc(p.scan)}" target="_blank" rel="noopener">See it in the archive ↗</a>`; };
    pic.src = j.src;
  }).catch(() => { msg.innerHTML = `The scan did not load. <a href="${esc(p.scan)}" target="_blank" rel="noopener">See it in the archive ↗</a>`; });
}
function arWire(){
  const rd = el("arread");
  if (rd) arReader(rd);
  el("view").querySelectorAll("a[data-mode]").forEach(a => a.addEventListener("click", e => {
    e.preventDefault();
    history.replaceState(null, "", location.pathname + (a.dataset.mode === "editor" ? "?editor" : "") + location.hash);
    route();
  }));
  const lf = el("arlf"), lq = el("arlq");
  if (lf) lf.addEventListener("submit", e => e.preventDefault());
  if (lq) lq.addEventListener("input", () => {
    const t = lq.value.trim().toLowerCase();
    let shown = 0;
    el("view").querySelectorAll(".ar-grp").forEach(g => {
      let any = 0;
      g.querySelectorAll(".ar-row").forEach(r => { const ok = !t || r.dataset.q.includes(t); r.hidden = !ok; if (ok) any++; });
      g.hidden = !any; shown += any;
    });
    el("arlnone").hidden = shown > 0;
  });
  const f = el("arq");
  if (f) f.addEventListener("submit", e => { e.preventDefault(); const q = el("arqi").value.trim(); location.hash = q ? "#/archive/search/" + encodeURIComponent(q) : "#/archive"; });
  el("view").querySelectorAll(".ar-tx mark").forEach(m => {
    const show = () => {
      const n = m.nextElementSibling;
      if (n && n.classList.contains("alt")){ n.remove(); return; }
      m.insertAdjacentHTML("afterend", `<span class="alt">Second reading: ${esc(m.dataset.alt)}</span>`);
    };
    m.addEventListener("click", show);
    m.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " "){ e.preventDefault(); show(); } });
  });
}

function notFound(){ nav(""); return `<p>That page is not in this book. <a href="#/">Back to the contents</a>.</p>`; }

function route(){
  const parts = (location.hash || "#/").replace(/^#\/?/, "").split("/").filter(Boolean);
  let html, hit = null;
  // The archive moved to a site of its own: an address shared before then opens the same page there.
  if (AR && AR.url && parts[0] === "archive"){ location.replace(AR.url.replace(/#.*$/, "") + location.hash); return; }
  if (ARSOLO) html = !parts.length ? archive([]) : parts[0] === "archive" ? archive(parts.slice(1)) : notFound();
  else if (!parts.length) html = home();
  else if (parts[0] === "timeline") html = timeline();
  else if (parts[0] === "places") html = places(parts[1] || null, null);
  else if (parts[0] === "l" && parts[1]) html = places(null, parts[1]);
  else if (parts[0] === "archive" && AR) html = archive(parts.slice(1));
  else if (parts[0] === "p" && parts[1]){
    const slug = parts[1], sub = parts[2];
    if (!sub) html = person(slug);
    else if (sub === "notes" || sub === "sources"){ html = apparatus(slug, sub); hit = sub === "sources" ? parts[3] : null; }
    else if (/^\d+$/.test(sub)) html = +sub === 0 ? person(slug) : chapter(slug, +sub);
    else html = notFound();
  } else html = notFound();
  el("view").innerHTML = REVIEW_NOTE + html;
  pictures(el("view"));
  if (parts[0] === "places" || parts[0] === "l") mapStart(parts[0] === "places" ? (parts[1] || null) : null, parts[0] === "l" ? parts[1] : null);
  const s = parts[0] === "p" ? S[parts[1]] : null;
  document.title = s ? `${s.name} · ${B.title}` : B.title;
  if (hit){
    const li = document.getElementById("s" + hit);
    if (li){ li.classList.add("hit"); li.scrollIntoView({block: "center"}); return; }
  }
  window.scrollTo(0, 0);
}
// A copied picture: from its text form on a hosted copy (the deploy carries no binary files),
// else the file beside the page. Loaded when it comes near the screen.
const PICS = D.pics || {};
const BUNDLES = {};
const bundle = f => BUNDLES[f] || (BUNDLES[f] = fetch(f).then(r => r.ok ? r.json() : Promise.reject(r.status)));
const fill = img => {
  const src = img.getAttribute("data-src"); img.removeAttribute("data-src");
  const pic = PICS[src];
  if (!pic){ img.src = src; return; }
  (Array.isArray(pic) ? bundle(pic[0]).then(b => b[pic[1]] || Promise.reject(404))
                      : fetch(pic).then(r => r.ok ? r.text() : Promise.reject(r.status)))
    .then(uri => { img.src = uri; }).catch(() => { img.src = src; });
};
const near = "IntersectionObserver" in window
  ? new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting){ near.unobserve(e.target); fill(e.target); } }),
                             {rootMargin: "800px 0px"})
  : null;
function pictures(root){ root.querySelectorAll("img[data-src]").forEach(img => near ? near.observe(img) : fill(img)); }
window.addEventListener("hashchange", route);
route();
</script>
</body>
</html>
"""


def main(argv):
    if len(argv) >= 4 and argv[1] == "order":
        return cmd_order(argv[2], argv[3])
    if len(argv) >= 4 and argv[1] == "status":
        return cmd_status(argv[2], argv[3])
    if len(argv) >= 5 and argv[1] == "build":
        if "--publish" in argv and "--review" in argv:
            print("--publish or --review, not both")
            return 2
        if "--drafts" in argv and "--review" not in argv:
            print("--drafts goes with --review: a published book carries no drafts")
            return 2
        archive = argv[argv.index("--archive") + 1] if "--archive" in argv[:-1] else None
        archive_url = argv[argv.index("--archive-url") + 1] if "--archive-url" in argv[:-1] else None
        if archive and archive_url:
            print("--archive or --archive-url, not both")
            return 2
        export = argv[argv.index("--export") + 1] if "--export" in argv[:-1] else None
        return cmd_build(argv[2], argv[3], argv[4], use_files="--files" in argv, publish="--publish" in argv,
                         review="--review" in argv, drafts="--drafts" in argv, archive=archive, archive_url=archive_url,
                         export=export)
    if len(argv) >= 5 and argv[1] == "narration":
        return cmd_narration(argv[2], argv[3], argv[4], use_files="--files" in argv)
    if len(argv) >= 4 and argv[1] == "archive":
        book = argv[argv.index("--book") + 1:argv.index("--book") + 3] if "--book" in argv[:-2] else [None, None]
        front = argv[argv.index("--front") + 1] if "--front" in argv[:-1] else None
        look = argv[argv.index("--look") + 1] if "--look" in argv[:-1] else None
        return cmd_archive(argv[2], argv[3], book[0], book[1], publish="--publish" in argv, front=front, look=look)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
