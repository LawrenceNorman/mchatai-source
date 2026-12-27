#!/usr/bin/env python3
"""Learning Music, Books 1 to 3, as mChatAI Library audiobooks: each unit read by the free local voice, with its
sound examples rendered from their specs and played in place, after the sentence that says "Listen".

    V=~/mystuff/mchatai-library/.bookmaker-venv/bin/python        # numpy, scipy, mlx_whisper
    $V tools/audiobook.py --course music-2 --text      # the listening text, as said: <out>/work/script.txt
    $V tools/audiobook.py --course music-2 --render    # every sound spec -> <out>/examples/audio/<id>.wav, checked
    $V tools/audiobook.py --course music-2 --audio     # voice it, then write book.json, manifest.json, the cover
    $V tools/audiobook.py --course music-2 --verify    # Whisper hears each track; a word diff scores it

<out> is ~/mystuff/mchatai-library/learning-music-N-en (--out to change it). --audio and --verify run local models,
so they take the learning books' shared lock (learning/tools/.cache/reader.lock), and before each unit they wait
while mChatAI+ reports a build in flight. Nothing here publishes: putting a book in the Library is his call
(mchatai_macOS/scripts/library/publish_library_item.py).

Built on Play Through Time's audiobook, whose Library item plays the same kind of example
(_datasets/music-course/stories/music-course; nothing there is edited from here):
  - render_examples.py renders a spec (notes: [midi, start beat, beats, velocity]) through fluidsynth and LoopStar's
    CC0 SoundFonts to 24 kHz mono at -18 LUFS, and checks the audio against the notes (chroma, length, peak);
  - library/build_library_book.py's narration is copied here, adapted: Easton on local Ollama (phonon) through the
    money handbook's podcast/render.py, clips cached by the hash of what is said, each sentence timed in its track,
    each example leveled to its unit's narration and listed in the track's `music`;
  - audio/ai_speech.py gives the spoken form of numbers and symbols; this file says the music first (below);
  - library/verify_narration.py's scorer marks what Whisper heard against what was said.

What a track reads: the unit from its first line to "Read around this", then one line saying that the quiz, the
week's day cards and the answers are in the book. A table is read a row at a time. A drawn picture (the staff, a
keyboard, a chord box, tab, a count grid) is not read: the first in each part says "The picture is in the book."

The spoken form of music (music_say): chord symbols in words (Dm7 "D minor seven", B°7 "B diminished seven",
G7/B "G seven over B"), sharps and flats, Roman numerals as numbers, with i, iv and v said "minor" (ii–V–I "two,
five, one"; V7/V "five seven of five"; ♭VII "flat seven"), time signatures (3/4 "three four"), twelfths, primes.
The page keeps the symbols; only the voice gets words.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
COURSES = TOOLS.parents[1]
PLATFORM = TOOLS.parents[4]
PTT = PLATFORM / "_datasets" / "music-course" / "stories" / "music-course"
DEMO = PLATFORM / "_datasets" / "money-plainly" / "demo"
LIBRARY_SCRIPTS = PLATFORM / "mchatai_macOS" / "scripts" / "library"
LOCK = COURSES.parent / "tools" / ".cache" / "reader.lock"
SONGBOOK = PLATFORM / "mchatai-source" / "frameworks" / "loopstar" / "songbook" / "index.json"
HEALTH = Path.home() / ("Library/Containers/com.sevenhillsstudio.mChatAImac/Data/Library/Application Support/"
                        "mChatAI/DebugTunnel/health.json")
AUTHOR = "Seven Hills Studio"
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen twenty").split()
BOOKS = {
    "music-1": {"short": "Hear it, read it, play it", "background": "#16324f", "lift": "#24507a", "accent": "#e0b070"},
    "music-2": {"short": "Harmony and changing key", "background": "#3b1f2b", "lift": "#5c3043", "accent": "#e8b86b"},
    "music-3": {"short": "Bass lines, solos and comping", "background": "#1f3326", "lift": "#2f4f3a", "accent": "#e0b070"},
}


def load_path(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def course_info(cid):
    course = json.loads((COURSES / cid / "course.json").read_text())
    n = int(cid.split("-")[1])
    return course, n, f"{course['title']} · Book {n}"


# ── the spoken form of music ─────────────────────────────────────────────────

ACC = {"♯": " sharp", "#": " sharp", "♭": " flat", "♮": " natural"}
QUALITY = [  # longest first
    ("m7♭5", " minor seven flat five"), ("7sus4", " seven sus four"), ("maj7", " major seven"), ("maj9", " major nine"),
    ("dim7", " diminished seven"), ("7♭9", " seven flat nine"), ("7♯9", " seven sharp nine"), ("add9", " add nine"),
    ("sus2", " sus two"), ("sus4", " sus four"), ("°7", " diminished seven"), ("ø7", " half-diminished seven"),
    ("+7", " augmented seven"), ("m7", " minor seven"), ("m6", " minor six"), ("m9", " minor nine"),
    ("dim", " diminished"), ("aug", " augmented"), ("13", " thirteen"), ("°", " diminished"), ("+", " augmented"),
    ("m", " minor"), ("9", " nine"), ("7", " seven"), ("6", " six"), ("5", " five"), ("4", " four"), ("3", " three"),
    ("2", " two"), ("", ""),
]
CHORD = re.compile(r"(?<![\w♯♭#/'’])([A-G])([♯♭])?(" + "|".join(re.escape(q) for q, _ in QUALITY if q) +
                   r")?(?:/([A-G])([♯♭])?)?(?![\w♯♭°ø+])")
NUMERALS = ["vii", "vi", "iv", "v", "iii", "ii", "i"]
RN = "(?:VII|VI|IV|V|III|II|I|vii|vi|iv|v|iii|ii|i)"
ROMAN = re.compile(rf"(?<![\w♯♭#'’])([♭♯]?)({RN})([°ø+]?)(\d*)(?:/([♭♯]?)({RN}))?(?![\w'’])")
ROMAN_WORD = {"i": "one", "ii": "two", "iii": "three", "iv": "four", "v": "five", "vi": "six", "vii": "seven"}
KEEP_I = ["I Got Rhythm"]     # the pronoun, in a song's title


def chord_words(m):
    root, acc, qual, bass, bacc = m.groups()
    q = dict(QUALITY)[qual or ""]
    out = root + (ACC[acc] if acc else "") + q
    if bass:
        out += " over " + bass + (ACC[bacc] if bacc else "")
    return out


def numeral(acc, rn):
    word = ROMAN_WORD[rn.lower()]
    if rn in ("i", "iv", "v"):
        word = "minor " + word
    return (ACC[acc].strip() + " " if acc else "") + word


def roman_words(m):
    acc, rn, mark, digits, sacc, srn = m.groups()
    out = numeral(acc, rn)
    out += {"°": " diminished", "ø": " half-diminished", "+": " augmented", "": ""}[mark]
    if digits:
        out += " " + digits
    if srn:
        out += " of " + numeral(sacc, srn)
    return out


def music_say(text):
    """The words the voice is given for a line of the book (before ai_speech's numbers and symbols)."""
    keep = {}
    for i, k in enumerate(KEEP_I):
        tok = f"\u0001{i}\u0001"
        if k in text:
            keep[tok] = k
            text = text.replace(k, tok)
    text = text.replace("e.g.", "for example").replace("i.e.", "that is")
    text = re.sub(r"\bV7/x\b", "five seven of x", text)
    text = text.replace("A″", "A double prime").replace("A′", "A prime").replace("″", " double prime").replace("′", " prime")
    text = re.sub(r"(?<![\w/])(1|2|3|4|5|6|7|9|12)/(2|4|8|16)\b", lambda m: f"{m.group(1)} {m.group(2)}", text)
    text = re.sub(r"(?<![\w/])1/12\b", "one twelfth", text)
    text = re.sub(r"(?<![\w/])(\d+)/12\b", lambda m: f"{m.group(1)} twelfths", text)
    text = re.sub(r"(?<![\w])−\s?n/12\b", "minus n over twelve", text)
    text = text.replace("log₂", "log base two of")
    text = re.sub(r"(?<![\w])([ivIV]+)([°+])(\s+(?:diminished|augmented))", r"\1\3", text)   # ii° diminished
    text = re.sub(r"\bi, iv and v are minor\b", "one, four and five are minor", text)
    text = ROMAN.sub(roman_words, text)
    text = CHORD.sub(chord_words, text)
    text = re.sub(r"([♭♯])(?=\d)", lambda m: ACC[m.group(1)].strip() + " ", text)     # ♭3, ♯11
    text = re.sub(r"(?<=[A-Za-z0-9])\s?–\s?(?=[A-Za-z♭♯])", ", ", text)              # ii–V–I, C–F–G7
    text = text.replace("÷", " divided by ").replace("→", " to ").replace(" · ", ", ").replace("·", ", ")
    text = re.sub(r"(\d)½", r"\1 and a half", text)
    text = text.replace("½", "a half").replace("¼", "a quarter").replace("¾", "three quarters")
    text = re.sub(r"−\s?(?=\d)", "minus ", text)
    text = re.sub(r"\b1 \+(?: [2-6](?: \+)?)*(?=$|[.,;:)])", lambda m: m.group(0).replace("+", "and"), text)  # counted 1 + 2 +
    text = re.sub(r"\b(ONE|TWO|THREE|FOUR|FIVE|SIX|AND|DOO)\b", lambda m: m.group(1).lower(), text)   # the heavy beat, said
    text = text.replace("R&B", "R and B").replace(" ^ ", " caret ").replace("The ^ ", "The caret ")
    text = re.sub(r"(?<!\S)\*(?!\S)", "a star", text)                               # a chord box's fingertip
    text = re.sub(r"(^|[.!?:] )a star\b", r"\1A star", text)
    text = re.sub(r"(?<![\w♯♭])°", "with a small circle", text)
    text = re.sub(r"\bBPM\b", "beats a minute", text)
    text = re.sub(r"\bMIDI\b", "middy", text)
    text = re.sub(r"\bLoopStar\b", "Loop Star", text)
    for tok, k in keep.items():
        text = text.replace(tok, k)
    return re.sub(r"[ \t]{2,}", " ", text).strip()


_speech = None


def spoken(text):
    global _speech
    if _speech is None:
        _speech = load_path("ai_speech", PTT / "audio" / "ai_speech.py")
    return re.sub(r"\s+", " ", _speech.speak(music_say(text))).strip()


# ── the listening text ───────────────────────────────────────────────────────

ABBREV = re.compile(r"\b(St|Mr|Mrs|Dr|No|Op|Vol|vs|Jr|Sr|ca)\.$")
END = re.compile(r"(?:(?<=[.!?])|(?<=[.!?][”’\")]))\s+(?=[A-Z0-9“\"‘(♭♯])")
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
PICTURE = "The picture is in the book."
CLOSING = "In the book, the unit goes on with its quiz, your week of day cards and the answers."


def plain(text):
    text = LINK.sub(lambda m: m.group(1), text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"\1", text)
    text = text.replace("`", "")
    return re.sub(r"[ \t]+", " ", text).strip()


def sentences(paragraph):
    if paragraph.startswith("Listen:"):
        return [paragraph]
    out = []
    for piece in END.split(paragraph):
        piece = piece.strip()
        if not piece:
            continue
        if out and ABBREV.search(out[-1]):
            out[-1] += " " + piece
        else:
            out.append(piece)
    return out


def low(header):
    """A column's header as the start of a phrase: up to its first comma, its first letter lowered only when the
    next is lowercase (so "Its V" stays V, a chord, and is not read as v, a minor chord)."""
    h = header.split(",")[0]
    return h[0].lower() + h[1:] if len(h) > 1 and h[1].islower() else h


def table_rows(lines):
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines]
    head, body = [plain(h) for h in rows[0]], [r for r in rows[2:] if any(r)]
    out = []
    for r in body:
        r = [plain(c) for c in r]
        first = f"{head[0]} {r[0]}" if head[0] and re.fullmatch(r"[\d–-]+", r[0]) else r[0]
        rest = "; ".join((f"{low(h)}, {c}" if re.search(r"\d$", h) else f"{low(h)} {c}").strip()
                         for h, c in zip(head[1:], r[1:]) if c)
        out.append(f"{first}: {rest}." if rest else f"{first}.")
    return out


def unit_paragraphs(md):
    """(title, [(text, heading, unspoken?)], [(song id, paragraph index)]) for one built chapter.md."""
    lines = md.split("\n")
    title, paras, songs, para = None, [], [], []
    pictured = False
    section = ""

    def close():
        if para:
            text = plain(" ".join(para))
            text = text.replace(" · ", ". ")
            paras.append((text, False))
            para.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("<!--") or not line.strip():
            close()
            i += 1
            continue
        if line.startswith("# "):
            close()
            title = line[2:].strip()
            i += 1
            continue
        h = re.match(r"^(#{2,4})\s+(.*)$", line)
        if h:
            close()
            if h.group(2).strip() == "Check yourself":
                break
            paras.append((plain(h.group(2)), True))
            section = plain(h.group(2))
            pictured = False
            i += 1
            continue
        if line.startswith("```"):
            close()
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                i += 1
            i += 1
            if not pictured:
                paras.append((PICTURE, False))
                pictured = True
            continue
        if line.startswith("|"):
            close()
            tbl = []
            while i < len(lines) and lines[i].startswith("|"):
                tbl.append(lines[i])
                i += 1
            for row in table_rows(tbl):
                paras.append((row, False, "row"))
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", line):
            close()
            line = re.sub(r"^\s*[-*]\s+", "", line)
            word = "Question" if section == "Your turn" else "Step"
            line = re.sub(r"^\s*(\d+)\.\s+", lambda m: f"{word} {m.group(1)}: ", line)
        line = re.sub(r"^>\s?", "", line)
        for m in LINK.finditer(line):
            s = re.search(r"loopstar\?song=([\w-]+)", m.group(2))
            if s:
                songs.append((s.group(1), len(paras)))
        para.append(line.strip())
        i += 1
    close()
    paras.append((CLOSING, False))
    return title, paras, songs


def book_chapters(cid):
    course, _, _ = course_info(cid)
    names = {s["id"]: s["title"] for s in json.loads(SONGBOOK.read_text())["songs"]} if SONGBOOK.exists() else {}
    chapters = []
    for unit in sorted(course["units"], key=lambda u: u["order"]):
        if unit.get("status") != "written":
            continue
        md = (COURSES / cid / "units" / unit["id"] / "chapter.md").read_text()
        title, paras, songs = unit_paragraphs(md)
        n = unit["order"]
        prefix = f"u{n:02d}"
        entries, row_group = [], []
        para_last = {}
        k = 0
        for pi, p in enumerate(paras):
            text, heading = p[0], p[1]
            is_row = len(p) > 2 and p[2] == "row"
            nxt_row = pi + 1 < len(paras) and len(paras[pi + 1]) > 2 and paras[pi + 1][2] == "row"
            if is_row:
                # a table is one paragraph: its rows are its sentences
                if not row_group:
                    k += 1
                row_group.append(text)
                sid = f"{prefix}-{k:03d}-{len(row_group):02d}"
                entries.append({"id": sid, "en": text, "pe": not nxt_row})
                para_last[pi] = sid
                if not nxt_row:
                    row_group = []
                continue
            k += 1
            pieces = [text] if heading else sentences(text)
            for j, piece in enumerate(pieces):
                sid = f"{prefix}-{k:03d}" if len(pieces) == 1 else f"{prefix}-{k:03d}-{j + 1:02d}"
                e = {"id": sid, "en": piece, "pe": j == len(pieces) - 1}
                if heading:
                    e["h"] = True
                entries.append(e)
                para_last[pi] = sid
        found = {}
        for song, pi in songs:
            # the paragraph that holds the link is the one closed next; last mention wins (the piano's)
            after = next((para_last[x] for x in range(pi, len(paras)) if x in para_last), None)
            if after:
                found[song] = after
        heading = re.sub(r"^Unit (\d+) · ", r"Unit \1: ", title or unit["title"])
        chapter = {"number": n, "title": {"en": heading},
                   "tracks": [{"id": prefix, "part": 1, "sentences": entries}]}
        if found:
            chapter["loopstar"] = [{"after": a, "song": s, "title": names.get(s, s)} for s, a in found.items()]
        chapters.append(chapter)
    return chapters


def sounds(cid, unit_number):
    course, _, _ = course_info(cid)
    unit = next(u for u in course["units"] if u["order"] == unit_number)
    d = json.loads((COURSES / cid / "units" / unit["id"] / "sounds.json").read_text())
    return d.get("examples", d.get("sounds", []))


def caption_key(text):
    return re.sub(r"[^a-z0-9]+", " ", plain(text).lower()).strip()


# ── rendering the examples ───────────────────────────────────────────────────

# Keys these CC0 SoundFonts play quietly (probed 2026-12-26: a note's level over its first 0.8 s at velocity 90).
# The piano is built from sample zones of different loudness (F4 to G4 about 3 dB under C4 and B4, F5 to G5 and B5
# to C6 about 7 dB under), so each piano key 1 dB or more under the median of C3 to C6 (-29.7 dB) is raised to it;
# the guitar's few quiet keys are raised to the median of the six keys round them. The renderer raises a key's
# velocity by its difference (an SF2 note's level goes as 40 log10 of its velocity, up to 127), so a tune keeps
# the dynamics its spec gives it. The finger bass's A♯2 and up are silent or wrong, which check_music.py already
# keeps out (MIDI 45 and below).
QUIET_DB = {
    "upright-piano": {49: 2.3, 50: 2.5, 51: 2.7, 52: 2.9, 65: 1.3, 66: 1.6, 67: 1.8, 70: 1.1, 77: 7.2, 78: 7.5, 79: 7.7, 83: 6.4, 84: 6.6},
    "spanish-guitar": {55: 2.6, 60: 3.7, 70: 5.6, 72: 4.4, 75: 2.7, 76: 4.3, 83: 4.2, 84: 5.9},
}

# render_examples.py's chroma check weighs a note by how long it is held and counts no pitch under 60 Hz. A piano or
# guitar note fades after it is struck, and a bass note under 60 Hz (A1, G1) is heard by its overtones, so a tune
# with long notes or a low bass can fail it with the right notes. Such a chroma failure is checked once more
# (struck()), on the audio from 100 Hz up (lower, a half step is narrower than the analysis window, and C2 with D2
# reads as a C♯ that is not there): every pitch class among the audio's strongest must be a note of the spec in
# some octave, and either the spec's strongest pitch class is among them when each note counts for its first half
# second only, or the audio's chroma matches the spec's, overtones added, at a cosine of 0.9 or more (the first
# check asks 0.75), so the two rankings differ only inside a near tie. An example that fails only that ranking is
# listed in REVIEWED with the reason, after a look. A length, peak or range failure still fails.
CLOSE_COSINE = 0.9
LOW_HZ = 100.0
LOW_G = ("a piano solo over a left-hand bass on G2 and G3: a low piano G sounds mostly through its overtones (D, B), "
         "so G ranks fourth or fifth in the audio; every strong pitch class is a note of the spec")
REVIEWED = {"music-3/u07-2": LOW_G, "music-3/u07-3": LOW_G, "music-3/u09-4": LOW_G}
STRUCK_SECONDS = 0.5


def renderer(out):
    rx = load_path("render_examples", PTT / "render_examples.py")
    rx.EX_DIR = str(out / "examples")
    rx.MAX_SECONDS = 20.0 + rx.RELEASE     # the 20-second limit is on the notes (check_music.py); the ring is extra
    synth = rx.synth

    def evened(ex, inst, notes, tmp):
        fix = QUIET_DB.get(inst, {})
        notes = [[n[0], n[1], n[2], min(127, round((n[3] if len(n) > 3 else 90) * 10 ** (fix.get(int(n[0]), 0) / 40)))]
                 for n in notes]
        return synth(ex, inst, notes, tmp)

    rx.synth = evened
    return rx


NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def struck(rx, cid, ex, r):
    """The second look at a chroma failure (see the note above): None when it passes, else why not."""
    import numpy as np
    if r["ok"]:
        return None
    if any(not f.startswith("chroma:") for f in r["fails"]):
        return "; ".join(r["fails"])
    if r["chroma"]["cosineWithOvertones"] < rx.COSINE_MIN:
        return f"cosine {r['chroma']['cosineWithOvertones']}"
    full = rx.resolved(ex)
    weight = [0.0] * 12
    for _, notes in rx.all_parts(full):
        for m, s0, e0, v in rx.timed(full, notes):
            weight[m % 12] += v / 127 * min(e0 - s0, STRUCK_SECONDS)
    pcs = {i for i in range(12) if weight[i] > 0}
    audio, rate = rx.read_wav(str(Path(rx.EX_DIR) / "audio" / f"{ex['id']}.wav"))
    top = [int(i) for i in np.argsort(chroma_from(audio, rate, LOW_HZ))[::-1][:min(3, len(pcs))]]
    foreign = [NAMES[i] for i in top if i not in pcs]
    if foreign:
        return f"the audio's strongest include {foreign}, not notes of the spec in any octave"
    strongest = max(range(12), key=lambda i: weight[i])
    if strongest not in top and r["chroma"]["cosineWithOvertones"] < CLOSE_COSINE and f"{cid}/{ex['id']}" not in REVIEWED:
        return (f"struck, the spec's strongest is {NAMES[strongest]}, not among the audio's {[NAMES[i] for i in top]}, "
                f"and the cosine is under {CLOSE_COSINE}")
    return None


def chroma_from(audio, rate, low):
    """render_examples.chroma, from `low` Hz up."""
    import numpy as np
    n_fft, hop = 8192, 2048
    win = np.hanning(n_fft).astype(np.float32)
    freqs = np.fft.rfftfreq(n_fft, 1 / rate)
    band = (freqs >= low) & (freqs <= 2100)
    pcs = (np.round(12 * np.log2(freqs[band] / 440.0)) + 69).astype(int) % 12
    c = np.zeros(12)
    for i in range(0, max(1, len(audio) - n_fft), hop):
        np.add.at(c, pcs, np.abs(np.fft.rfft(audio[i:i + n_fft] * win))[band])
    return c / (c.sum() or 1)


def render_all(cid, out, only_check=False):
    rx = renderer(out)
    course, _, _ = course_info(cid)
    bad, n, second = [], 0, 0
    for unit in sorted(course["units"], key=lambda u: u["order"]):
        for ex in sounds(cid, unit["order"]):
            n += 1
            path = os.path.join(rx.EX_DIR, "audio", f"{ex['id']}.wav")
            if not only_check:
                path = rx.render(ex)
            r = rx.check(ex, path)
            ch, ln = r["chroma"], r["length"]
            why = struck(rx, cid, ex, r)
            ok = why is None
            r["struck"] = "pass" if ok and not r["ok"] else why
            second += 1 if r["struck"] == "pass" else 0
            Path(rx.EX_DIR, "verify", f"{ex['id']}.json").write_text(json.dumps(r, indent=1))
            print(f"{ex['id']}: {('OK  ' if r['ok'] else 'OK* ') if ok else 'FAIL'} {ln['fileSeconds']:5.2f}s peak {r['peakDbfs']:6.2f} dBFS "
                  f"{r['lufs']:6.1f} LUFS top3 {','.join(ch['audioTop3'])} cos {ch['cosineWithOvertones']}"
                  + ("  " + "; ".join(r["fails"]) if r["fails"] else "")
                  + (f"  [struck: {why}]" if r["fails"] else ""), flush=True)
            if not ok:
                bad.append(ex["id"])
    print(f"{n} examples, {n - len(bad)} pass ({second} on the second look)" + (f"; failing: {', '.join(bad)}" if bad else ""))
    return 1 if bad else 0


def unit_examples(cid, out, n):
    exs = []
    for ex in sounds(cid, n):
        wav = out / "examples" / "audio" / f"{ex['id']}.wav"
        ver = out / "examples" / "verify" / f"{ex['id']}.json"
        r = json.loads(ver.read_text()) if ver.exists() else {}
        if not (wav.exists() and (r.get("ok") or r.get("struck") == "pass")):
            sys.exit(f"example {ex['id']}: not rendered, or its check did not pass (--render)")
        exs.append(dict(ex, wav=str(wav)))
    return exs


# ── the shared lock and the app ──────────────────────────────────────────────

def take_lock():
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(360):
        try:
            os.mkdir(LOCK)
            return
        except FileExistsError:
            newest = max((f.stat().st_mtime for f in LOCK.parent.glob("blind-*.json")), default=0)
            if time.time() - LOCK.stat().st_mtime > 3 * 3600 and time.time() - newest > 15 * 60:
                os.rmdir(LOCK)
                continue
            print(f"{time.strftime('%H:%M:%S')} the reader lock is held by another book session; waiting a minute",
                  flush=True)
            time.sleep(60)
    sys.exit("the reader lock stayed taken for six hours")


def wait_idle(log):
    start = time.time()
    while True:
        try:
            h = json.loads(HEALTH.read_text())
        except Exception:  # noqa: BLE001  no app, no build to wait for
            return
        if not (h.get("isBusy") and h.get("currentRequestID")):
            return
        if time.time() - start > 4 * 3600:
            sys.exit(f"mChatAI+ busy for 4 h with {h.get('currentRequestID')}: stopped")
        log(f"  waiting: mChatAI+ is building ({h.get('currentRequestID')})")
        time.sleep(120)


# ── the narration (adapted from Play Through Time's build_library_book.py) ───

TARGET_LUFS = -18.0
GAP_SENTENCE, GAP_PARAGRAPH, GAP_HEADING, GAP_TITLE, TAIL, GAP_MUSIC = 0.35, 0.75, 0.9, 1.2, 1.5, 0.75
SECONDS_PER_WORD = (0.12, 0.80)


def narrate(cid, chapters, out, only=None):
    import numpy as np
    sys.path.insert(0, str(DEMO))
    sys.path.insert(0, str(DEMO / "podcast"))
    voice = load_path("podcast_render", DEMO / "podcast" / "render.py")
    course, n_book, name = course_info(cid)

    def log(msg):
        print(f"{time.strftime('%H:%M:%S')} {msg}", flush=True)

    rate = voice.RATE
    clips_dir, said_dir = out / "work" / "clips", out / "work" / "said"
    for d in (clips_dir, said_dir, out / "stream"):
        d.mkdir(parents=True, exist_ok=True)
    voiced = {"new": 0, "retried": 0}

    def clip(say):
        key = hashlib.sha1(f"{voice.MODEL}#Easton|{say}".encode()).hexdigest()[:16]
        path = clips_dir / f"{key}.wav"
        words = max(1, len(say.split()))
        if not path.exists():
            samples = voice.trim(voice.speak("Easton", say))
            voiced["new"] += 1
            if not SECONDS_PER_WORD[0] <= len(samples) / rate / words <= SECONDS_PER_WORD[1]:
                samples = voice.trim(voice.speak("Easton", say))
                voiced["retried"] += 1
            voice.write_wav(str(path), samples)
        samples = voice.read_wav(str(path))
        per_word = len(samples) / rate / words
        odd = None if SECONDS_PER_WORD[0] <= per_word <= SECONDS_PER_WORD[1] else {
            "clip": key, "secondsPerWord": round(per_word, 3), "spoken": say}
        return samples, odd

    credit = (f"{name}. {course['subtitle'].split(': ', 1)[-1].capitalize()}. By {AUTHOR}, narrated by a digital "
              "voice. The pictures, the quizzes and the answers are in the book; the sound examples play as you go.")
    tracks, odd = [], []
    for ci, c in enumerate(chapters):
        if only and c["number"] not in only:
            continue
        wait_idle(log)
        t0 = time.time()
        track = c["tracks"][0]
        parts, cursor = [np.zeros(int(0.6 * rate), dtype=np.float32)], 0.6
        said = []

        def put(samples, gap_after):
            nonlocal cursor
            start = cursor
            parts.append(samples)
            cursor += len(samples) / rate
            end = cursor
            parts.append(np.zeros(int(gap_after * rate), dtype=np.float32))
            cursor += int(gap_after * rate) / rate
            return round(start, 3), round(end, 3)

        exs = unit_examples(cid, out, c["number"])
        by_caption = {caption_key(x["caption"]): x for x in exs}
        slots, music = [], []
        lead = ([credit] if ci == 0 else []) + [c["title"]["en"].replace(": ", ". ", 1)]
        for line in lead:
            say = spoken(line)
            samples, o = clip(say)
            odd += [dict(o, track=track["id"], text=line)] if o else []
            put(samples, GAP_TITLE)
            said.append(say)
        entries = track["sentences"]
        for k, e in enumerate(entries):
            say = spoken(e["en"] + ("." if e.get("h") and not re.search(r"[.?!]$", e["en"]) else ""))
            samples, o = clip(say)
            odd += [dict(o, track=track["id"], entry=e["id"], text=e["en"])] if o else []
            nxt = entries[k + 1] if k + 1 < len(entries) else None
            gap = GAP_HEADING if e.get("h") or (nxt and nxt.get("h")) else GAP_PARAGRAPH if e.get("pe") else GAP_SENTENCE
            start, end = put(samples, gap)
            e["t"] = [["en", start, end]]
            said.append(say)
            ex = by_caption.get(caption_key(e["en"]))
            if ex and ex["id"] not in {m["id"] for m in music}:
                ex_samples = voice.read_wav(ex["wav"])
                slot, at = len(parts), cursor
                put(np.zeros(len(ex_samples), dtype=np.float32), GAP_MUSIC)
                slots.append((slot, ex, ex_samples))
                music.append({"id": ex["id"], "start": round(at, 3), "end": round(at + len(ex_samples) / rate, 3),
                              "after": e["id"]})
        parts.append(np.zeros(int(TAIL * rate), dtype=np.float32))
        if len(music) != len(exs):
            got = {m["id"] for m in music}
            sys.exit(f"{track['id']}: {len(exs)} sound specs, {len(music)} captions found in the text; missing: "
                     + "; ".join(f"{x['id']} {x['caption']!r}" for x in exs if x["id"] not in got))
        if slots:
            tmp = out / "work" / f"{track['id']}-narration.wav"
            voice.write_wav(str(tmp), np.concatenate(parts))
            narration_lufs = ebu_lufs(tmp)
            tmp.unlink()
            for slot, ex, ex_samples in slots:
                gain = 10 ** ((narration_lufs - ebu_lufs(ex["wav"])) / 20)
                parts[slot] = (ex_samples * gain).astype(np.float32)
        track["music"] = music
        mix = np.concatenate(parts)
        peak = float(np.max(np.abs(mix)))
        if peak > 0.98:
            mix *= 0.98 / peak
        wav = out / "work" / f"{track['id']}.wav"
        voice.write_wav(str(wav), mix)
        probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af",
                                f"loudnorm=I={TARGET_LUFS}:TP=-3:LRA=11:print_format=json", "-f", "null", "-"],
                               capture_output=True, text=True).stderr
        m = json.loads(probe[probe.rindex("{"): probe.rindex("}") + 1])
        af = (f"loudnorm=I={TARGET_LUFS}:TP=-3:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        stream = out / "stream" / f"{track['id']}.mp3"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav), "-af", af, "-ar", str(rate),
                        "-ac", "1", "-c:a", "libmp3lame", "-b:a", "64k", "-write_xing", "1",
                        "-metadata", f"title={c['title']['en']}", "-metadata", f"album={name}",
                        "-metadata", f"artist={AUTHOR}", "-metadata", f"track={c['number']}",
                        "-metadata", "genre=Audiobook", str(stream)], check=True)
        wav.unlink()
        digest = hashlib.sha256(stream.read_bytes()).hexdigest()
        (said_dir / f"{track['id']}.json").write_text(json.dumps(said, ensure_ascii=False, indent=0))
        (said_dir / f"{track['id']}.music.json").write_text(json.dumps(music, indent=0))
        duration = round(len(mix) / rate, 3)
        tracks.append({"id": track["id"], "kind": "chapter", "title": c["title"]["en"], "titleEs": None,
                       "chapter": c["number"], "part": 1, "durationSeconds": duration,
                       "stream": {"file": f"stream/{track['id']}.mp3", "sizeBytes": stream.stat().st_size,
                                  "sha256": digest}})
        log(f"{track['id']}: {duration / 60:.1f} min, {sum(1 for e in entries if 't' in e)} timed entries, "
            f"{len(music)} examples, input {m['input_i']} LUFS, clips voiced so far {voiced['new']} "
            f"(retried {voiced['retried']}) ({time.time() - t0:.0f}s)")
    (out / "work" / "flagged.json").write_text(json.dumps(odd, ensure_ascii=False, indent=1))
    if odd:
        log(f"{len(odd)} clips still out of range after their retry:\n  " +
            "\n  ".join(f"{o['track']} {o['secondsPerWord']} s/word: {o['spoken'][:90]}" for o in odd))
    return tracks, odd


def ebu_lufs(path):
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=framelog=quiet",
                            "-f", "null", "-"], capture_output=True, text=True).stderr
    return float([line for line in probe.splitlines() if line.strip().startswith("I:")][-1].split()[1])


def write_book(cid, chapters, tracks, out):
    course, n_book, name = course_info(cid)
    book_id = out.name
    book = {"schema": "mchatai.dual-language-book/1", "id": book_id, "title": {"en": name},
            "subtitle": course["subtitle"], "author": AUTHOR, "languages": ["en"], "pattern": ["en"],
            "chapters": chapters}
    (out / "book.json").write_text(json.dumps(book, ensure_ascii=False, separators=(",", ":")))
    manifest = {
        "schema": "mchatai.library-item/1", "id": book_id, "kind": "audiobook", "title": {"en": name},
        "subtitle": course["subtitle"], "author": AUTHOR, "languages": ["en"], "pattern": ["en"],
        "narration": {"type": "digital-voice", "provider": "local", "model": "phonon", "voice": "Easton",
                      "disclosure": "This audiobook is narrated by a digital voice."},
        "rights": {"status": "original-work", "textCopyright": f"2026 {AUTHOR}",
                   "source": f"mchatai-source/learning/courses/{cid}. The sound examples are rendered from the book's "
                             "own note specs and public-domain songs from LoopStar's Song Book, played on CC0 "
                             "instruments (FreePats). No lyrics are read."},
        "durationSeconds": round(sum(t["durationSeconds"] for t in tracks), 3), "reader": {"file": "book.json"},
        "tracks": tracks,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    b = BOOKS[cid]
    fonts = LIBRARY_SCRIPTS / "fonts"
    cover = {"_built": "Made by learning/courses/music-1/tools/audiobook.py.",
             "cover": {"background": b["background"], "backgroundLift": b["lift"], "ink": "#f4eee6",
                       "accent": b["accent"], "ornament": "none", "eyebrow": f"LEARNING MUSIC · BOOK {n_book}",
                       "title": ["Learning", "Music"], "subtitle": b["short"],
                       "footer": ["ON GUITAR AND ON PIANO", "NARRATED BY A DIGITAL VOICE"],
                       "fonts": {k: str(fonts / f"LibreBaskerville-{v}.ttf")
                                 for k, v in (("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"))}}}
    (out / "source").mkdir(exist_ok=True)
    (out / "source" / "cover.json").write_text(json.dumps(cover, indent=1))
    subprocess.run([sys.executable, str(LIBRARY_SCRIPTS / "make_cover.py"), str(out / "source" / "cover.json"),
                    "--out", str(out)], check=True)
    print(f"{book_id}: {len(chapters)} units, {len(tracks)} tracks, {manifest['durationSeconds'] / 3600:.2f} h -> {out}")


# ── verify ───────────────────────────────────────────────────────────────────

def verify(out, only=None):
    vn = load_path("verify_narration", PTT / "library" / "verify_narration.py")
    import mlx_whisper
    book = json.loads((out / "book.json").read_text())
    vdir = out / "work" / "verify"
    vdir.mkdir(parents=True, exist_ok=True)
    results = {}
    for c in book["chapters"]:
        for t in c["tracks"]:
            if only and c["number"] not in only:
                continue
            tid = t["id"]
            said = json.loads((out / "work" / "said" / f"{tid}.json").read_text())
            src = out / "stream" / f"{tid}.mp3"
            voice_only = vdir / f"{tid}-voice.wav"
            keep = "+".join(f"between(t,{m['start'] - 0.05:.3f},{m['end'] + 0.05:.3f})" for m in t.get("music") or [])
            af = (f"aselect='not({keep})',asetpts=N/SR/TB," if keep else "") + \
                "areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse"
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-af", af,
                            "-ar", "16000", "-ac", "1", str(voice_only)], check=True)
            heard = mlx_whisper.transcribe(str(voice_only), path_or_hf_repo=vn.MODEL, language="en")["text"]
            voice_only.unlink()
            share, n, spans = vn.score(said, heard)
            (vdir / f"{tid}.json").write_text(json.dumps({"track": tid, "matched": round(share, 4), "words": n,
                                                          "spans": spans, "heard": heard}, indent=1, ensure_ascii=False))
            results[tid] = share
            print(f"{tid}: {len(t.get('music') or [])} examples; {share:.2%} of {n} words "
                  f"{'ok' if share >= vn.TARGET else 'BELOW 99%'}", flush=True)
            for s in [x for x in spans if not x.get("folded")][:10]:
                print(f"    {s['op']}: “{s['text'][:70]}” → “{s['heard'][:70]}”", flush=True)
    if results:
        print(f"SUMMARY {len(results)} tracks, min {min(results.values()):.2%} ({min(results, key=results.get)})")


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--course", default="music-1", choices=sorted(BOOKS))
    ap.add_argument("--out")
    ap.add_argument("--units", help="only these unit numbers, comma separated")
    ap.add_argument("--text", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--check-rendered", action="store_true")
    ap.add_argument("--audio", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--allow-flagged", action="store_true")
    args = ap.parse_args()
    out = Path(os.path.expanduser(args.out or f"~/mystuff/mchatai-library/learning-{args.course}-en"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "work").mkdir(exist_ok=True)
    only = {int(x) for x in args.units.split(",")} if args.units else None
    chapters = book_chapters(args.course)
    if args.text:
        lines, words = [], 0
        for c in chapters:
            lines.append(f"\n=== {c['tracks'][0]['id']} {c['title']['en']}")
            exs = {caption_key(x["caption"]): x["id"] for x in sounds(args.course, c["number"])}
            for e in c["tracks"][0]["sentences"]:
                say = spoken(e["en"])
                words += len(say.split())
                lines.append(("## " if e.get("h") else "") + say + (f"   [♪ {exs[caption_key(e['en'])]}]"
                                                                     if caption_key(e["en"]) in exs else ""))
            for ls in c.get("loopstar", []):
                lines.append(f"   [LoopStar {ls['song']} after {ls['after']}]")
        (out / "work" / "script.txt").write_text("\n".join(lines) + "\n")
        print(f"{len(chapters)} units, {words:,} spoken words -> {out / 'work' / 'script.txt'}")
    if args.render or args.check_rendered:
        sys.exit(render_all(args.course, out, only_check=args.check_rendered))
    if args.audio:
        take_lock()
        try:
            tracks, odd = narrate(args.course, chapters, out, only)
        finally:
            os.rmdir(LOCK)
        if only:
            print("only some units (--units): book.json and manifest.json not written")
            return
        if odd and not args.allow_flagged:
            sys.exit("clips out of range after their retry (work/flagged.json): listen, fix, rerun, or --allow-flagged")
        write_book(args.course, chapters, tracks, out)
    if args.verify:
        take_lock()
        try:
            verify(out, only)
        finally:
            os.rmdir(LOCK)


if __name__ == "__main__":
    main()
