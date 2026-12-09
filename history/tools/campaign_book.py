#!/usr/bin/env python3
"""A campaign's seasons as one book, in episode order (campaign.md §5).

  campaign_book.py status <stories-dir> <campaign-id>     every season: landed or not, and what waits
                                                          on the author (editor suggestions in StoryMaker)
  campaign_book.py narration <stories-dir> <campaign-id> <out.json> [--files]
                                                          the book as it is read aloud: one track per
                                                          season's introduction (with its Who's who),
                                                          chapter and afterword, each a list of lines

The text is each season's narration (narration.py): read back from StoryMaker, so the author's edits
are what is read, with the domain's pronunciation list. --files reads each season's book/ instead.
What the book changes, it takes from the campaign file's `book` block, never from here:

  - `skip`: {"<slug>": ["<chapter title>", ...]}: chapters a published episode carries that the book
    tells in full elsewhere (Alesia's chapter 1 sums up the 52 BC rising, which season 7 tells). The
    published episode is not changed.
  - Each season's spoken sources line is said once for the whole book, at its end: the campaign
    file's `book.sourcesLine` when it has one, else the publishers the seasons cite.

Seasons not yet landed are listed under `missing`; `narration` refuses to write a book with any.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _hw import Project, load_json, save_json, words  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
NUMBERS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
           "fifteen sixteen seventeen eighteen nineteen twenty").split()


def campaign(cid):
    path = os.path.join(HERE, "..", "domains", "pivotal-history", "campaigns", f"{cid}.json")
    data = load_json(path, None)
    if not data:
        raise SystemExit(f"no campaign file {os.path.normpath(path)}")
    return data


def seasons(stories, camp):
    """[(season, Project, landed)] in episode order. A season the author held (`"held": true` in the
    campaign file, as the mathematics book's season 16 on 2026-11-22) is not part of the book: it is left
    out here, so a book binds without it and `status` does not count it as missing."""
    out = []
    for s in sorted(camp["seasons"], key=lambda s: s["episode"]):
        if s.get("held"):
            continue
        slug = s.get("story") or s["slug"]
        p = Project(os.path.join(stories, slug))
        meta = load_json(p.path("project.json"), {}) or {}
        landed = bool(meta.get("storymakerProject")) and os.path.exists(p.path("book", "manifest.json"))
        out.append((s, p, landed))
    return out


def short_title(camp, season):
    """“Caesar in Gaul, 58 BC: the Helvetii and Ariovistus” → “58 BC: The Helvetii and Ariovistus”."""
    subject = season.get("subject") or ""
    when = season.get("when") or ""
    rest = subject
    prefix = f"{camp['title']}, {when}: "
    if subject.startswith(prefix):
        rest = subject[len(prefix):]
    elif subject.startswith(f"{camp['title']}, ") and ": " in subject:
        # the subject dates the season differently from `when` ("…, 1843: Ada Lovelace's Notes" in a season
        # of "1842 to 1843"): drop the campaign title and the subject's own date, keep `when`
        rest = subject.split(": ", 1)[1]
    rest = rest[:1].upper() + rest[1:]
    return f"{when}: {rest}" if when and not rest.startswith(when) else rest


def said(text):
    """What the local voice should read: a range of years with “to”, never a dash it may skip."""
    return re.sub(r"(\d+)\s*[–—-]\s*(\d+)", r"\1 to \2", text)


TENS = "zero ten twenty thirty forty fifty sixty seventy eighty ninety".split()


def number_words(n):
    """1–99 in words; a year past 999 as two pairs (“fifteen eighty-eight”), as it is read aloud."""
    if n >= 1000:
        hi, lo = divmod(n, 100)
        return number_words(hi) + " " + ("hundred" if lo == 0 else ("oh " if lo < 10 else "") + number_words(lo))
    if n >= 100:
        hi, lo = divmod(n, 100)
        return f"{NUMBERS[hi]} hundred" + (f" and {number_words(lo)}" if lo else "")
    if n <= 20:
        return NUMBERS[n]
    tens, ones = divmod(n, 10)
    return TENS[tens] + (f"-{NUMBERS[ones]}" if ones else "")


def spoken_heading(word, title):
    """“Part five. Fifty-four BC. Britain again, …”. Easton read a numeral before “BC” at the head of a
    line as “By 4 Porn BC” and voiced a colon as a pause it then lost its place in; spelled out, a
    year reads cleanly (the Caesar in Gaul audiobook, 2026-10-29)."""
    m = re.match(r"(\d+)(?:\s*[–—-]\s*(\d+))?\s*(BC|AD|BCE|CE)?\s*:\s*(.*)", title)
    if not m:
        return said(f"Part {word}. {title}.")
    a, b, era, rest = m.groups()
    years = number_words(int(a)) + (f" to {number_words(int(b))}" if b else "")
    years = years[:1].upper() + years[1:]
    return f"Part {word}. {years}{' ' + era if era else ''}. {rest}."


def cmd_status(stories, cid):
    import cite
    import series_book
    camp = campaign(cid)
    rows = seasons(stories, camp)
    for s, p, landed in rows:
        line = f"{s['episode']:>2}. {os.path.basename(p.root):18s} {'landed' if landed else 'not landed':11s} {s.get('subject')}"
        if landed:
            shim = cite.find_shim(p)
            got, origin, info = series_book.story_parts(p, shim, not shim)
            if got is None:
                line += f"  (cannot read it back: {origin})"
            elif info.get("pendingSuggestions"):
                line += f"  ({info['pendingSuggestions']} editor suggestions wait in StoryMaker)"
        print(line)
    left = [os.path.basename(p.root) for _, p, landed in rows if not landed]
    print(f"{len(rows) - len(left)} of {len(rows)} landed" + (f"; waiting: {', '.join(left)}" if left else ""))
    return 0 if not left else 1


def cmd_narration(stories, cid, out_path, use_files):
    import narration
    camp = campaign(cid)
    book = camp.get("book") or {}
    skip = book.get("skip") or {}
    rows = seasons(stories, camp)
    missing = [os.path.basename(p.root) for _, p, landed in rows if not landed]
    if missing:
        print(f"not every season has landed: {', '.join(missing)}")
        return 1
    tracks, names, skipped, say = [], [], [], {}
    for part, (s, p, _) in enumerate(rows, start=1):
        slug = os.path.basename(p.root)
        data = narration.build(p, use_files, credit=False)
        title = short_title(camp, s)
        word = NUMBERS[part] if part < len(NUMBERS) else str(part)
        for i, ep in enumerate(data["episodes"]):
            if ep["title"] in skip.get(slug, []):
                skipped.append(f"{slug}: {ep['title']}")
                continue
            lines = [dict(x, text=said(x["text"])) for x in ep["lines"][1:]]   # the first is the heading
            if i == 0:
                track = {"title": f"{title} · {ep['title']}", "spoken": spoken_heading(word, title),
                         "partStart": True}
            else:
                track = {"title": ep["title"], "spoken": said(f"{ep['title']}.")}
            track.update({"part": part, "season": slug, "lines": lines,
                          "words": sum(words(x["text"]) for x in lines)})
            tracks.append(track)
        for n in narration.source_names(p):
            if n not in names:
                names.append(n)
        say.update(narration.cfg(p)["say"])
        print(f"  part {part}: {slug} — {len(data['episodes'])} tracks, read from {data['origin']}")
    unknown = [f"{k}: {t}" for k, ts in skip.items() for t in ts if f"{k}: {t}" not in skipped]
    if unknown:
        print("the campaign file's book.skip names chapters no season has: " + "; ".join(unknown))
        return 1
    out = {"campaign": cid, "title": camp["title"], "subtitle": camp.get("subtitle", ""),
           "question": camp.get("question", ""), "tracks": tracks, "skipped": skipped,
           # The campaign file's own line wins: a world fact's source names a website as its publisher.
           "sourcesLine": said(narration.spoken(book.get("sourcesLine") or narration.sources_line(names), say))
           if (book.get("sourcesLine") or names) else "",
           "words": sum(t["words"] for t in tracks)}
    save_json(out_path, out)
    print(f"{len(tracks)} tracks, {out['words']:,} words (~{out['words'] / 150 / 60:.1f} h at 150 a minute)"
          + (f"; left out: {'; '.join(skipped)}" if skipped else ""))
    return 0


def main(argv):
    if len(argv) >= 4 and argv[1] == "status":
        return cmd_status(argv[2], argv[3])
    if len(argv) >= 5 and argv[1] == "narration":
        return cmd_narration(argv[2], argv[3], argv[4], "--files" in argv)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
