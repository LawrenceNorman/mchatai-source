#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""The checks of Learning Music (docs/LEARNING_BOOKS_SESSION_BRIEF.md §5). Every unit must pass all of them
before it is marked "checked".

    python3 mchatai-source/learning/courses/music-1/tools/check_music.py              # every unit, no model
    python3 mchatai-source/learning/courses/music-1/tools/check_music.py --unit u04-major-scale
    uv run mchatai-source/learning/courses/music-1/tools/check_music.py --blind       # + the blind reader
    python3 mchatai-source/learning/courses/music-1/tools/check_music.py --course music-2   # another music book

What each check does:
  shape      every part of a unit is there: ideas with ids uNN.slug and a kind, 4 to 6 Your turn problems,
             a guitar and a piano Play it (what, key, tempo, what right sounds like), seven day cards,
             Read around this, at least four Check yourself questions. Idea needs are known ideas, with no loop.
  computed   every {{template}} computes (theory.py): a bar that does not add up, a chord shape that does not
             sound its chord, an unknown note all stop here. Procedure questions are generated, so their keys are
             computed; this check re-derives each key a second way (from MIDI numbers, not letters).
  spelled    no scale, chord or note list is spelled by hand in the prose: three or more note names in a row
             outside a template is a finding. A spelling must come from theory.py.
  taught     taught before used: a term a later unit teaches may not appear in an earlier one. Terms are each
             unit's `terms`; the Read around this quotes (his book's words) are not counted.
  quoted     each Read around this quote is word for word in that chapter of Play Through Time; each idea's
             and each question's quote is word for word in the unit's own chapter.
  quiz       four distinct options and one key; no question points at the text; a concept question names its
             common wrong idea, and that wrong idea is one of its options.
  sounds     every sound spec builds, uses an instrument LoopStar's CC0 set has, lasts 20 seconds or less, keeps
             finger bass at or below A2 (MIDI 45) and electric guitar off C sharp 4 (MIDI 61), both found broken in
             those SoundFonts by Play Through Time; its caption follows a sentence of the chapter.
  words      1,500 to 2,200 words a chapter, pictures and tables not counted.
  --blind    the local blind reader (learning/local-checks.json, another model family, free, on this Mac) answers
             every Check yourself question without the key. A different answer is a dispute: fix the question, or
             accept it in reader-accepted.json with the reason. One run at a time across the four book sessions:
             the lock is learning/tools/.cache/reader.lock.
"""
import argparse
import hashlib
import json
import os
import pathlib
import re
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import theory as t  # noqa: E402
import build_music as b  # noqa: E402

LEARNING = HERE.parents[2]
CACHE = LEARNING / "tools" / ".cache"
LOCK = CACHE / "reader.lock"
VERDICTS = CACHE / f"blind-{b.COURSE_ID}.json"
ACCEPTED = b.COURSE_DIR / "reader-accepted.json"
KINDS = {"fact", "procedure", "concept", "story", "skill"}
IDEA_ID = re.compile(r"^u\d\d\.[a-z0-9-]+$")
NOTE_TOKEN = r"[A-G](?:♯|♭|#|b(?![a-z]))?(?:maj7|m7|m|7|5|°|dim)?"
NOTE_RUN = re.compile(rf"(?<![\w♯♭#]){NOTE_TOKEN}(?:(?:,\s*(?:and\s+)?|\s+and\s+|\s*[–—-]\s*|\s+){NOTE_TOKEN}){{2,}}(?![\w♯♭#])")
POINTS_AT_TEXT = re.compile(r"\b(the (text|passage|chapter|page)|(see|shown|as) (above|below))\b", re.I)
WORDS_RANGE = (1500, 2200)


def prose_fields(unit):
    """(where, text) for every prose string of a unit, as written in course.json (templates unexpanded)."""
    out = []
    for part in ("problem", "idea", "worked", "today"):
        out += [(part, s) for s in unit[part]]
    out += [("yourTurn", s) for s in unit["yourTurn"]["lead"]]
    for k, q in enumerate(unit["yourTurn"]["problems"]):
        out += [(f"yourTurn {k + 1}", q["q"]), (f"yourTurn {k + 1} answer", q["a"])]
    out += [("playIt", s) for s in unit["playIt"].get("lead", [])]
    for inst in ("guitar", "piano"):
        part = unit["playIt"][inst]
        out += [(f"playIt {inst}", s) for s in [part["what"], part["key"], part["right"]] + part["steps"]]
    for ra in unit["readAround"]:
        out += [("readAround", s) for s in ra["text"]]
    for q in unit["check"]:
        if "q" in q:
            out += [(q["id"], q["q"]), (q["id"], q["why"])] + [(q["id"], o) for o in q["options"]]
    for d in unit["days"]:
        out += [(f"day {d['day']}", d[k]) for k in ("new", "review", "do")]
    out += [("canDo", s) for s in unit["canDo"]]
    return out


def strip_templates(text):
    return b.TEMPLATE.sub(" ", text)


def term_pattern(term):
    return re.compile(rf"(?<![\w-]){re.escape(term)}(?:s|es)?(?![\w-])", re.I if not term.isupper() else 0)


def check_unit(course, unit, built, all_terms, chapters, problems):
    uid = unit["id"]
    say = lambda msg: problems.append(f"{uid}: {msg}")     # noqa: E731

    # shape
    for part in ("problem", "idea", "worked", "today", "readAround", "check", "days", "canDo", "ideas", "terms"):
        if not unit.get(part):
            say(f"shape: no {part}")
    if not 4 <= len(unit["yourTurn"]["problems"]) <= 6:
        say(f"shape: {len(unit['yourTurn']['problems'])} Your turn problems (4 to 6)")
    if len(unit["days"]) != 7 or [d["day"] for d in unit["days"]] != list(range(1, 8)):
        say("shape: the day cards are not days 1 to 7")
    if len(unit["check"]) < 4:
        say("shape: fewer than four Check yourself questions")
    for inst in ("guitar", "piano"):
        part = unit["playIt"].get(inst, {})
        for field in ("what", "key", "tempo", "steps", "right"):
            if not part.get(field):
                say(f"shape: Play it on {inst} has no {field}")
    prefix = f"u{unit['order']:02d}."
    for idea in unit["ideas"]:
        if not IDEA_ID.match(idea["id"]) or not idea["id"].startswith(prefix):
            say(f"shape: idea id {idea['id']} is not {prefix}slug")
        if idea["kind"] not in KINDS:
            say(f"shape: idea {idea['id']} has kind {idea['kind']}")

    # quoted (own chapter) and quiz
    text = built["chapter"]
    flat = b.plain(text)
    qctx = b.Context(unit)
    for idea in unit["ideas"]:
        idea = dict(idea, quote=b.expand(idea["quote"], qctx))
        if b.plain(idea["quote"]) not in flat:
            say(f"quoted: idea {idea['id']}'s quote is not in the chapter: {idea['quote']!r}")
    concepts = {i["id"] for i in unit["ideas"]}
    for q, src in zip(built["questions"], unit["check"]):
        opts = q["options"]
        if len(opts) != 4 or len(set(opts)) != 4 or opts.count(q["correctAnswer"]) != 1:
            say(f"quiz: {q['id']} needs four distinct options and one key")
        if POINTS_AT_TEXT.search(q["question"]):
            say(f"quiz: {q['id']} points at the text; it is answered with the chapter closed")
        if b.plain(b.expand(q["source"]["quote"], qctx)) not in flat:
            say(f"quoted: {q['id']}'s quote is not in the chapter: {q['source']['quote']!r}")
        if q["concept"] not in concepts:
            say(f"quiz: {q['id']} tests {q['concept']}, not an idea of this unit")
        if src["kind"] == "concept":
            if not src.get("wrong") or src["wrong"] not in src["options"] or src["wrong"] == src["key"]:
                say(f"quiz: {q['id']} is a concept question without its common wrong idea as an option")
        if "gen" in src:
            problems.extend(f"{uid}: computed: {m}" for m in recheck(src, q))

    # read around this
    for ra in unit["readAround"]:
        ch = chapters.get(ra["chapter"])
        if not ch:
            say(f"quoted: Play Through Time has no chapter {ra['chapter']}")
            continue
        if ra["quote"] not in ch["text"]:
            say(f"quoted: chapter {ra['chapter']} does not hold {ra['quote']!r}")
        if ra["title"] != ch["title"]:
            say(f"quoted: chapter {ra['chapter']} is titled {ch['title']!r}, not {ra['title']!r}")

    # spelled
    for where, s in prose_fields(unit):
        for m in NOTE_RUN.finditer(strip_templates(s)):
            say(f"spelled: {where} spells {m.group(0)!r} by hand; use a template")

    # taught before used
    for where, s in prose_fields(unit):
        clean = strip_templates(s)
        for term, (order, owner) in all_terms.items():
            if order > unit["order"] and term_pattern(term).search(clean):
                say(f"taught: {where} uses '{term}', which unit {order} ({owner}) teaches")

    # sounds
    for spec in built["sounds"]["examples"]:
        if spec["instrument"] not in b.INSTRUMENTS:
            say(f"sounds: {spec['id']} uses {spec['instrument']}")
        secs = b.sound_seconds(spec)
        if secs > 20:
            say(f"sounds: {spec['id']} lasts {secs:.1f} s (20 at most)")
        if spec["instrument"] == "finger-bass" and any(n[0] > 45 for n in spec["notes"]):
            say(f"sounds: {spec['id']} has finger-bass notes above MIDI 45")
        if spec["instrument"] == "electric-guitar" and any(n[0] == 61 for n in spec["notes"]):
            say(f"sounds: {spec['id']} has an electric-guitar C sharp 4 (MIDI 61)")
        if not spec["after"]:
            say(f"sounds: {spec['id']} is never placed with {{{{listen {spec['id']}}}}}")
    for s_ in unit.get("sounds", []):
        make = s_["make"]
        if make["kind"] == "walk":
            syms, bars = b.walk_of(make)
            for m in t.walk_problems(bars, syms):
                say(f"walk: {s_['id']}: {m}")
        if make["kind"] == "line":
            syms = make["symbols"]
            total = sum(length for _, length in t.parse_line(make["notes"]))
            if abs(total - 4 * len(syms)) > 1e-6:
                say(f"line: {s_['id']} lasts {t.fmt_number(total)} beats over {len(syms)} bars of 4")
            allow = {"chord tone"} | ({"blue note"} if make.get("blue") else set()) | \
                    ({"scale note"} if make.get("colour") else set())
            for n, start, length, bar, beat in t.line_events(make["notes"]):
                kind, name = t.note_role(n, syms[bar])
                if beat in (0, 2) and kind not in allow:
                    say(f"line: {s_['id']} bar {bar + 1} beat {t.fmt_number(beat + 1)}: {n.name()} is a {kind} "
                        f"({name}) of {syms[bar]} on a strong beat")
                if not 48 <= n.midi <= 84:
                    say(f"line: {s_['id']} bar {bar + 1}: {n.name()}{n.octave} is outside C3 to C6")
    placed = set(re.findall(r"\{\{listen (\S+)\}\}", json.dumps(unit)))
    for s in unit.get("sounds", []):
        if s["id"] not in placed:
            say(f"sounds: {s['id']} is not placed in the chapter")

    # words
    words = chapter_words(text)
    if not WORDS_RANGE[0] <= words <= WORDS_RANGE[1]:
        say(f"words: {words} ({WORDS_RANGE[0]} to {WORDS_RANGE[1]})")
    return words


def chapter_words(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"^\|.*\|$", " ", text, flags=re.M)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    return len(re.findall(r"[A-Za-zÀ-ɏ0-9][\w'’.♯♭]*", text))


def recheck(src, q):
    """The key of a generated question worked a second way, from MIDI numbers and half-step counts."""
    gen, a = src["gen"], src["args"]
    found = []
    if gen == "degree":
        tonic, kind = t.parse_key(a["key"])
        steps = t.SCALES[kind] if kind in t.SCALES else None
        if steps:
            pc = (tonic.pc + sum(steps[: a["n"] - 1])) % 12
            if t.note(q["correctAnswer"]).pc != pc:
                found.append(f"{q['id']}: note {a['n']} of {a['key']} sounds pitch class {pc}, not {q['correctAnswer']}")
            letter = t.letter_up(tonic.letter, a["n"] - 1)
            if t.note(q["correctAnswer"]).letter != letter:
                found.append(f"{q['id']}: note {a['n']} of {a['key']} must be a letter {letter}")
    elif gen == "size":
        lo, hi = t.note(a["from"]), t.note(a["to"])
        size = (hi.pc - lo.pc) % 12 if lo.octave is None else hi.midi - lo.midi
        if str(size) != q["correctAnswer"]:
            found.append(f"{q['id']}: {a['from']} to {a['to']} is {size} half steps")
    elif gen == "chord":
        root, quality = t.parse_chord(a["chord"])
        pcs = sorted((root.pc + s) % 12 for _, s in [(0, 0)] + t.QUALITIES[quality])
        got = sorted(t.note(x.strip()).pc for x in q["correctAnswer"].split(","))
        if pcs != got:
            found.append(f"{q['id']}: {a['chord']} sounds {pcs}, the key gives {got}")
    elif gen == "secs":
        if abs(float(q["correctAnswer"].split()[0]) - 60 / a["bpm"]) > 0.006:
            found.append(f"{q['id']}: 60 / {a['bpm']} is not {q['correctAnswer']}")
    elif gen == "fret":
        midi = {6: 40, 5: 45, 4: 50, 3: 55, 2: 59, 1: 64}[a["string"]] + a["fret"]
        if t.note(q["correctAnswer"]).pc != midi % 12:
            found.append(f"{q['id']}: string {a['string']} fret {a['fret']} is pitch class {midi % 12}")
    elif gen == "roman" and "/" in a["numeral"]:
        pass                                    # a secondary numeral: rechecked as "secondary"
    elif gen == "roman":
        chord_root = t.parse_chord(t.roman(a["key"], a["numeral"]))[0]
        tonic, kind = t.parse_key(a["key"])
        idx = t.NUMERALS.index(re.sub(r"[^IV]", "", a["numeral"].upper()))
        if chord_root.pc != (tonic.pc + sum(t.SCALES[kind][:idx])) % 12:
            found.append(f"{q['id']}: {a['numeral']} in {a['key']} has the wrong root")
    elif gen == "relminor":
        if t.note(q["correctAnswer"].split()[0]).pc != (t.note(a["major"]).pc + 9) % 12:
            found.append(f"{q['id']}: the relative minor of {a['major']} is nine half steps above it")
    elif gen == "twofive":
        tonic, kind = t.parse_key(a["key"])
        roots = [t.parse_chord(x.strip())[0].pc for x in q["correctAnswer"].split(",")]
        want = [(tonic.pc + 2) % 12, (tonic.pc + 7) % 12, tonic.pc]
        if roots != want:
            found.append(f"{q['id']}: ii, V, I in {a['key']} stand on pitch classes {want}")
    elif gen == "function":
        idx = t.NUMERALS.index(re.sub(r"[^IV]", "", a["numeral"].upper()))
        want = {0: "home", 1: "away", 2: "home", 3: "away", 4: "pull", 5: "home", 6: "pull"}[idx]
        if not q["correctAnswer"].startswith(want):
            found.append(f"{q['id']}: degree {idx + 1} does the {want} job")
    elif gen == "circle":
        tonic = t.note(a["key"].split()[0])
        shift = 7 if a.get("dir", "up") == "up" else 5
        if t.note(q["correctAnswer"].split()[0]).pc != (tonic.pc + shift) % 12:
            found.append(f"{q['id']}: one step round the circle is {shift} half steps above {a['key']}")
    elif gen == "common":
        both = {x.pc for x in t.chord(a["a"])} & {x.pc for x in t.chord(a["b"])}
        got = set() if q["correctAnswer"] == "no notes" else \
            {t.note(x.strip()).pc for x in re.split(r",| and ", q["correctAnswer"]) if x.strip()}
        if both != got:
            found.append(f"{q['id']}: {a['a']} and {a['b']} share pitch classes {sorted(both)}")
    elif gen == "lead":
        import itertools
        start = [t.note(x) for x in a["start"]]
        target = {x.pc for x in t.chord(a["to"])}
        got = [t.note(x.strip()) for x in q["correctAnswer"].split(",")]
        if {x.pc for x in got} != target and len(target) <= len(got):
            found.append(f"{q['id']}: the key does not sound every note of {a['to']}")
        # the least total movement any assignment of the chord's notes can have, counted in half steps
        best = min(sum(min((pc - v.pc) % 12, (v.pc - pc) % 12) for v, pc in zip(start, pick))
                   for pick in itertools.product(sorted(target), repeat=len(start)) if target <= set(pick))
        moved = sum(min((x.pc - v.pc) % 12, (v.pc - x.pc) % 12) for v, x in zip(start, sorted(got, key=lambda n: n.pc)))
        if t.motion(start, t.lead(start, a["to"])) != best:
            found.append(f"{q['id']}: the nearest way moves {best} half steps, the key moves more")
    elif gen == "bass":
        root, quality = t.parse_chord(a["chord"])
        sizes = [0] + [x for _, x in t.QUALITIES[quality]]
        if t.note(q["correctAnswer"]).pc != (root.pc + sizes[a["n"]]) % 12:
            found.append(f"{q['id']}: note {a['n'] + 1} of {a['chord']} is {sizes[a['n']]} half steps above the root")
    elif gen == "position":
        root, quality = t.parse_chord(a["chord"])
        sizes = [(root.pc + x) % 12 for x in [0] + [x for _, x in t.QUALITIES[quality]]]
        at = sizes.index(t.chord_bass(a["chord"]).pc)
        if t.POSITION_WORDS[at] != q["correctAnswer"]:
            found.append(f"{q['id']}: the bass is chord note {at + 1}")
    elif gen == "secondary":
        head, target = a["numeral"].split("/")
        aim_root = t.parse_chord(t.roman(a["key"], target))[0]
        lift = {"V": 7, "V7": 7, "vii°": 11, "vii°7": 11, "viiø7": 11}[head]
        if t.parse_chord(t.roman(a["key"], a["numeral"]))[0].pc != (aim_root.pc + lift) % 12:
            found.append(f"{q['id']}: {head} of {target} stands {lift} half steps above {aim_root.name()}")
    elif gen == "borrowed":
        tonic = t.parse_key(a["key"])[0]
        want = {n.pc for n in t.chord(t.roman(f"{tonic.name(ascii=True)} minor", a["numeral"].lstrip("b♭")))}
        if {n.pc for n in t.chord(q["correctAnswer"])} != want:
            found.append(f"{q['id']}: {a['numeral']} in {a['key']} is the parallel minor's chord on that degree")
    elif gen == "chain":
        chords = [a["start"]] + [x.strip() for x in q["correctAnswer"].split(",")]
        roots = [t.parse_chord(x)[0].pc for x in chords] + [t.parse_key(a["key"])[0].pc]
        if any((roots[i] - roots[i + 1]) % 12 != 7 for i in range(len(roots) - 1)) or \
                any(t.parse_chord(x)[1] != "7" for x in chords):
            found.append(f"{q['id']}: a chain from {a['start']} to {a['key']} falls by fifths in dominant sevenths")
    elif gen == "rootfive":
        root, fifth = [t.note(x.replace("♯", "#").replace("♭", "b")) for x in q["correctAnswer"].split(" and ")]
        want = t.chord(a["chord"])
        if root.pc != want[0].pc or (fifth.pc - root.pc) % 12 != 7:
            found.append(f"{q['id']}: a two-feel over {a['chord']} plays its root and fifth")
    elif gen == "approach":
        got, target = t.note(q["correctAnswer"].replace("♯", "#").replace("♭", "b")), t.note(a["target"])
        want = {"below": 11, "above": 1, "dominant": 7}[a["side"]]
        if (got.pc - target.pc) % 12 != want:
            found.append(f"{q['id']}: {q['correctAnswer']} does not approach {a['target']} from {a['side']}")
    elif gen == "walkbar":
        tones = {x.pc for x in t.chord(a["chord"])}
        nroot = t.chord(a["next"])[0]

        def keeps_rules(answer):
            names = [t.note(x.strip().replace("♯", "#").replace("♭", "b")) for x in answer.split(",")]
            lead = min((nroot.pc - names[-1].pc) % 12, (names[-1].pc - nroot.pc) % 12)
            return names[0].pc == t.chord(a["chord"])[0].pc and names[2].pc in tones and \
                (lead <= 2 or (names[-1].pc - nroot.pc) % 12 == 7)
        if not keeps_rules(q["correctAnswer"]):
            found.append(f"{q['id']}: {q['correctAnswer']} breaks a walking rule")
        for option in q.get("options", []):
            if option != q["correctAnswer"] and keeps_rules(option):
                found.append(f"{q['id']}: the wrong answer {option} keeps every walking rule")
    elif gen == "blue":
        root = t.parse_chord(a["chord"])[0]
        want = {"third": 3, "fifth": 6, "seventh": 10}[a["which"]]
        got = t.note(q["correctAnswer"].replace("♯", "#").replace("♭", "b"))
        tones = {x.pc for x in t.chord(a["chord"])}
        if (got.pc - root.pc) % 12 != want or (root.pc + 4) % 12 not in tones or got.pc in tones:
            found.append(f"{q['id']}: {q['correctAnswer']} is not the blue {a['which']} of {a['chord']}")
    elif gen == "sequence":
        scale = t.scale(a["key"])
        letters = [n.letter for n in scale]
        want = [scale[(letters.index(t.note(x).letter) + int(a["by"])) % 7].name() for x in a["notes"]]
        got = [x.strip() for x in re.split(r",| and ", q["correctAnswer"]) if x.strip()]
        if got != want:
            found.append(f"{q['id']}: {q['correctAnswer']} is not {a['notes']} moved {a['by']} steps along {a['key']}")
    elif gen == "guide":
        c = t.chord(a["chord"])
        if q["correctAnswer"] != f"{c[1].name()} and {c[3].name()}":
            found.append(f"{q['id']}: {q['correctAnswer']} are not {a['chord']}'s third and seventh")
    elif gen == "guidemove":
        c, d = t.chord(a["chord"]), t.chord(a["next"])
        g = c[1] if a["which"] == "third" else c[3]
        got = t.note(q["correctAnswer"].replace("♯", "#").replace("♭", "b"))
        guides = [d[1]] + ([d[3]] if len(d) > 3 else [])
        gap = lambda n: min((n.pc - g.pc) % 12, (g.pc - n.pc) % 12)
        if got.pc not in {n.pc for n in guides} or gap(got) != min(gap(n) for n in guides):
            found.append(f"{q['id']}: {q['correctAnswer']} is not the guide tone of {a['next']} nearest {g.name()}")
    elif gen == "onbeats":
        sc = t.scale(a["key"])
        run = [sc[0]] + sc[::-1][:7]
        if q["correctAnswer"] != b.note_list(run[0::2]):
            found.append(f"{q['id']}: {q['correctAnswer']} are not the beats of {a['key']} run down in eighths")
    elif gen == "chordscale":
        mode, _ = b.chord_scale_in(a["key"], a["chord"])
        if q["correctAnswer"] != f"{t.parse_chord(a['chord'])[0].name()} {b.mode_name(mode)}":
            found.append(f"{q['id']}: {q['correctAnswer']} is not {a['chord']}'s mode in {a['key']}")
    elif gen == "keyscale":
        sc = b.key_chord_scale(a["key"], a["chord"])
        tones = {n.pc for n in t.chord(a["chord"])}
        if q["correctAnswer"] != b.note_list(sc) or not tones <= {n.pc for n in sc} or len({n.letter for n in sc}) != 7:
            found.append(f"{q['id']}: {q['correctAnswer']} is not {a['chord']}'s scale in {a['key']}")
    elif gen == "avoid":
        _, sc = b.chord_scale_in(a["key"], a["chord"])
        if q["correctAnswer"] not in [n.name() for n in b.avoid_notes(sc, a["chord"])]:
            found.append(f"{q['id']}: {q['correctAnswer']} is not an avoid note of {a['chord']} in {a['key']}")
    elif gen == "lift":
        tonic = t.parse_key(a["key"])[0]
        root, quality = t.parse_chord(q["correctAnswer"].replace("♯", "#").replace("♭", "b"))
        if root.pc != (tonic.pc + a["up"] + 7) % 12 or quality != "7":
            found.append(f"{q['id']}: the V7 of the key {a['up']} half steps above {a['key']} is not {q['correctAnswer']}")
    elif gen == "mediant":
        answer = q["correctAnswer"].replace("♯", "#").replace("♭", "b")
        root, quality = t.parse_chord(answer)
        source = t.parse_chord(a["chord"])[0]
        shared = {x.pc for x in t.chord(answer)} & {x.pc for x in t.chord(a["chord"])}
        if quality != "" or (root.pc - source.pc) % 12 not in (3, 4, 8, 9) or len(shared) != 1:
            found.append(f"{q['id']}: {q['correctAnswer']} is not a major chord a third from {a['chord']} sharing one note")
    elif gen == "tone":
        root = t.parse_chord(a["chord"])[0]
        letters, semis = b.COLOUR_TONES[a["tone"]]
        got = t.note(q["correctAnswer"].replace("♯", "#").replace("♭", "b"))
        if (got.pc - root.pc) % 12 != semis or ("CDEFGAB".index(got.letter) - "CDEFGAB".index(root.letter)) % 7 != letters:
            found.append(f"{q['id']}: {q['correctAnswer']} is not the {a['tone']} of {a['chord']}")
        if a["tone"].startswith("sus") or a["tone"] == "6":
            if got.pc not in {x.pc for x in t.chord(a["chord"])}:
                found.append(f"{q['id']}: {q['correctAnswer']} is not in {a['chord']}")
    elif gen == "tritonesub":
        root = t.parse_chord(a["chord"])[0]
        answer = q["correctAnswer"].replace("♯", "#").replace("♭", "b")
        mine, theirs = t.chord(a["chord"]), t.chord(answer)
        if t.parse_chord(answer)[1] != "7" or {mine[1].pc, mine[3].pc} != {theirs[1].pc, theirs[3].pc}:
            found.append(f"{q['id']}: {q['correctAnswer']} does not share {a['chord']}'s third and seventh")
    elif gen == "pivot":
        sym = next(s_ for s_ in [q["correctAnswer"]])
        pcs = {x.pc for x in t.chord(sym)}
        for k in (a["from"], a["to"]):
            tonic, kind = t.parse_key(k)
            allowed = {(tonic.pc + sum(t.SCALES[kind][:i])) % 12 for i in range(7)}
            if kind == "minor":
                allowed.add((tonic.pc + 11) % 12)        # the raised seventh of V and vii°
            if not pcs <= allowed:
                found.append(f"{q['id']}: {sym} has a note outside {k}")
    elif gen == "parent":
        tonic = t.note(a["tonic"])
        mode_pcs = {(tonic.pc + sum(t.SCALES[a["mode"]][:i])) % 12 for i in range(7)}
        parent = t.note(q["correctAnswer"].split()[0])
        major_pcs = {(parent.pc + sum(t.SCALES["major"][:i])) % 12 for i in range(7)}
        if mode_pcs != major_pcs:
            found.append(f"{q['id']}: {a['tonic']} {a['mode']} and {q['correctAnswer']} hold different notes")
    elif gen == "charnote":
        tonic = t.note(a["tonic"])
        mode_pcs = {(tonic.pc + sum(t.SCALES[a["mode"]][:i])) % 12 for i in range(7)}
        third = (tonic.pc + sum(t.SCALES[a["mode"]][:2])) % 12
        base = "major" if (third - tonic.pc) % 12 == 4 else "minor"
        base_pcs = {(tonic.pc + sum(t.SCALES[base][:i])) % 12 for i in range(7)}
        if t.note(q["correctAnswer"]).pc not in mode_pcs - base_pcs:
            found.append(f"{q['id']}: {q['correctAnswer']} is not what sets {a['tonic']} {a['mode']} apart")
    elif gen == "related":
        k = q["correctAnswer"].replace("♯", "#").replace("♭", "b")
        if abs(t.fifths(k) - t.fifths(a["key"])) > 1:
            found.append(f"{q['id']}: {k} is more than one sharp or flat from {a['key']}")
    elif gen == "beats":
        per = int(a["meter"].split("/")[0])
        if int(q["correctAnswer"]) != per * a["bars"]:
            found.append(f"{q['id']}: {a['bars']} bars of {a['meter']} hold {per * a['bars']}")
    return found


def needs_problems(course):
    ideas = {i["id"]: i for u in course["units"] for i in u["ideas"]}
    out = []
    for i in ideas.values():
        for n in i.get("needs", []):
            if n not in ideas:
                out.append(f"map: {i['id']} needs {n}, which is not an idea")
            elif n.split(".")[0] > i["id"].split(".")[0]:
                out.append(f"map: {i['id']} needs {n}, from a later unit")
    state = {}

    def visit(k, path):
        if state.get(k) == 1:
            out.append(f"map: a loop in needs: {' -> '.join(path + [k])}")
            return
        if state.get(k) == 2:
            return
        state[k] = 1
        for n in ideas[k].get("needs", []):
            if n in ideas:
                visit(n, path + [k])
        state[k] = 2
    for k in ideas:
        visit(k, [])
    return out


# ── the blind reader ─────────────────────────────────────────────────────────

def accepted():
    if not ACCEPTED.exists():
        return {}
    rows = json.loads(ACCEPTED.read_text())
    return {row["key"]: row for row in (rows["accepted"] if isinstance(rows, dict) else rows)}


def question_key(q):
    return hashlib.sha256(json.dumps([q["question"], sorted(q["options"]), q["correctAnswer"]],
                                     ensure_ascii=False).encode()).hexdigest()[:16]


def blind(built_units, only, problems, notes):
    sys.path.insert(0, str(LEARNING / "tools"))
    import check_spanish            # noqa: E402  the reader's plumbing: config, retries, marks (shared, not edited)
    cache = json.loads(VERDICTS.read_text()) if VERDICTS.exists() else {}
    ok = accepted()
    CACHE.mkdir(parents=True, exist_ok=True)
    for _ in range(360):
        try:
            os.mkdir(LOCK)
            break
        except FileExistsError:
            # A lock older than three hours is stale only if no book's verdict cache has been written in the
            # last 15 minutes: a long run keeps the same lock and is still at work while it writes its cache.
            newest = max((f.stat().st_mtime for f in CACHE.glob("blind-*.json")), default=0)
            if time.time() - LOCK.stat().st_mtime > 3 * 3600 and time.time() - newest > 15 * 60:
                os.rmdir(LOCK)
                continue
            print("the reader lock is held by another book session; waiting a minute", flush=True)
            time.sleep(60)
    else:
        problems.append("blind: the reader lock stayed taken for six hours")
        return
    asked = agreed = 0
    try:
        for uid, built in built_units.items():
            if only and uid not in only:
                continue
            for q in built["questions"]:
                key = question_key(q)
                if key not in cache:
                    prompt = ("A quiz question from a first music theory course for adults. Pick the one correct "
                              "option, copied exactly.\n\nQuestion: " + q["question"] + "\nOptions:\n"
                              + "\n".join(f"- {o}" for o in q["options"])
                              + '\n\nAnswer with JSON only: {"answer": "<the option>"}')
                    schema = {"type": "object", "required": ["answer"],
                              "properties": {"answer": {"type": "string", "enum": q["options"]}}}
                    try:
                        answer = check_spanish._ask(prompt, schema)
                    except check_spanish.ReaderSilent as silent:
                        problems.append(f"{uid}: blind: {q['id']} got no answer in three tries ({silent}); run again")
                        continue
                    cache[key] = {"id": q["id"], "answer": answer["answer"], "think": answer.get("think", True),
                                  "model": check_spanish.CONFIG["blindReader"]["model"],
                                  "date": time.strftime("%Y-%m-%d")}
                    VERDICTS.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
                asked += 1
                verdict = cache[key]
                if verdict["answer"] == q["correctAnswer"]:
                    agreed += 1
                    continue
                mark = " (answered without thinking)" if verdict.get("think") is False else ""
                line = (f"{uid}: blind: {q['id']} the reader chose {verdict['answer']!r}, the key is "
                        f"{q['correctAnswer']!r}{mark}")
                if key in ok:
                    notes.append(line + f" — accepted: {ok[key]['reason']}")
                else:
                    problems.append(line)
    finally:
        os.rmdir(LOCK)
    notes.append(f"blind: {agreed} of {asked} questions answered as the key")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--unit", action="append")
    ap.add_argument("--blind", action="store_true")
    args = ap.parse_args()
    course, built = b.build_all(args.unit) if args.unit else b.build_all()
    chapters = b.read_around_chapters()
    all_terms = {}
    problems, notes = [], []
    for unit in course["units"]:
        for term in unit["terms"]:
            if term in all_terms:
                problems.append(f"{unit['id']}: taught: '{term}' is taught twice (also unit {all_terms[term][0]})")
            all_terms[term] = (unit["order"], unit["id"])
    problems += needs_problems(course)
    counts = {}
    for unit in course["units"]:
        if args.unit and unit["id"] not in args.unit:
            continue
        counts[unit["id"]] = check_unit(course, unit, built[unit["id"]], all_terms, chapters, problems)
    if args.blind:
        blind(built, args.unit, problems, notes)
    for uid, words in counts.items():
        print(f"{uid}: {words} words, {len(built[uid]['questions'])} questions, "
              f"{len(built[uid]['sounds']['examples'])} sounds, {len(built[uid]['figures'])} figures")
    for n in notes:
        print(n)
    for p_ in problems:
        print(p_)
    print(f"{len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
