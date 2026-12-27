#!/usr/bin/env python3
"""The pictures of Learning Music, drawn as text from the theory in theory.py: a keyboard, a chord box, tab, a
staff, a count grid, a chord chart, and the worked steps of a scale or chord. Every one is computed; none is
drawn by hand. They are plain ASCII on purpose: StoryMaker shows a fenced block in a monospace font, and a
sharp sign or a bullet from another font would push the columns out of line.

Each function returns the text of one picture. block() wraps it in a fence for a chapter.
"""
import theory as t


def block(text):
    return "```\n" + text.rstrip("\n") + "\n```"


def _ascii(n):
    return n.name(ascii=True)


# ── the keyboard ─────────────────────────────────────────────────────────────

WHITE = "CDEFGAB"
BLACK_AFTER = {"C": "C#", "D": "D#", "F": "F#", "G": "G#", "A": "A#"}   # the black key right of each white key


def keyboard(marks=(), octaves=None, start=4, names=None):
    """Keys from C of octave `start`, `octaves` octaves wide (enough for every mark), each marked key a '*'.
    marks: notes with octaves ('C4'), or without (marked in every octave shown). Black keys that are marked
    are named above the keyboard, by their spelling in `marks` (B flat stays B flat)."""
    marks = [t.note(m) for m in marks]
    if octaves is None:
        top = max([m.octave for m in marks if m.octave is not None] + [start])
        octaves = max(1, top - start + 1 - (1 if top > start and all(
            m.octave is None or m.octave < top or (m.letter == "C" and m.acc == 0) for m in marks) else 0))
    # A mark on the C just above the last octave gets one extra white key.
    extra_c = any(m.octave == start + octaves and m.pc == 0 and m.letter == "C" for m in marks)
    whites = [(letter, start + o) for o in range(octaves) for letter in WHITE] + ([("C", start + octaves)] if extra_c else [])
    width = 4 * len(whites) + 1
    rows = [[" "] * width for _ in range(5)]
    top_names = [" "] * width

    def marked(pc, octave):
        return [m for m in marks if m.pc == pc and (m.octave is None or m.octave == octave)]

    for i, (letter, octave) in enumerate(whites):
        x = 4 * i
        for r in range(4):
            rows[r][x] = "|"
        rows[3][x + 1:x + 4] = list("___")
        rows[4][x + 2] = letter
        if marked(t.LETTER_PC[letter], octave):
            rows[2][x + 2] = "*"
    rows[0][width - 1] = rows[1][width - 1] = rows[2][width - 1] = rows[3][width - 1] = "|"
    for i, (letter, octave) in enumerate(whites[:-1] if not extra_c else whites[:-1]):
        if letter not in BLACK_AFTER:
            continue
        c = 4 * (i + 1)
        rows[0][c - 1], rows[0][c], rows[0][c + 1] = "|", " ", "|"
        rows[1][c - 1], rows[1][c], rows[1][c + 1] = "|", "_", "|"
        pc = (t.LETTER_PC[letter] + 1) % 12
        hit = marked(pc, octave)
        if hit:
            rows[0][c] = "*"
            label = _ascii(hit[0]) if names is None else names
            for k, ch in enumerate(label):
                if c - 1 + k < width:
                    top_names[c - 1 + k] = ch
    lines = ["".join(top_names).rstrip()] if any(ch != " " for ch in top_names) else []
    lines += ["".join(r).rstrip() for r in rows]
    return "\n".join(lines)


# ── the guitar ───────────────────────────────────────────────────────────────

STRING_NAMES = ["E", "A", "D", "G", "B", "E"]


def box_window(shape):
    """The frets a chord box shows: (lowest, highest). A shape within the first four frets starts at the nut."""
    played = [int(c, 36) for c in shape if c != "x" and c != "0"]
    low = 1 if not played or max(played) <= 4 else min(played)
    return low, max([low + 2] + played)


def chord_box(symbol, shape=None, rows=None):
    """A chord box: strings low E to high E across, frets down, '*' a finger, 'o' open, 'x' not played; under
    it, the note each string sounds, named as the chord spells it. `rows` shows at least that many frets, so
    boxes set side by side line up."""
    shape = shape or t.SHAPES[symbol]
    problems = t.shape_problems(symbol, shape)
    if problems:
        raise ValueError("; ".join(problems))
    frets = [None if c == "x" else int(c, 36) for c in shape]
    low, high = box_window(shape)
    if rows:
        high = max(high, low + rows - 1)
    col = 3
    lines = [f"{t.chord_symbol(symbol).replace(t.SHARP, '#').replace(t.FLAT, 'b')}  ({shape})", ""]
    lines.append("".join(("x" if f is None else "o" if f == 0 else " ").ljust(col) for f in frets).rstrip())
    lines.append(("=" if low == 1 else "-") * (col * 5 + 1))
    for fret in range(low, high + 1):
        row = "".join(("*" if f == fret else "|").ljust(col) for f in frets).rstrip()
        lines.append(row.ljust(col * 5 + 1) + f"   fret {fret}")
    lines.append("".join(n.ljust(col) for n in STRING_NAMES).rstrip() + "   strings")
    sounds = []
    for i, f in enumerate(frets):
        if f is None:
            sounds.append("-")
        else:
            n = t.fret_note(6 - i, f)
            sounds.append(t.sounding_name(n, symbol).replace(t.SHARP, "#").replace(t.FLAT, "b"))
    lines.append("".join(s.ljust(col) for s in sounds).rstrip() + "   sounds")
    return "\n".join(lines)


def tab(events, per_line=16):
    """Guitar tab. events: '6:0' (string 6, fret 0), '6:0+4:2' (together), '|' (a bar line)."""
    out_lines = []
    columns = []
    for e in events:
        if e == "|":
            columns.append({s: "|" for s in range(1, 7)})
            continue
        col = {}
        for part in e.split("+"):
            s, f = part.split(":")
            col[int(s)] = f
        columns.append(col)
    chunks = [columns[i:i + per_line] for i in range(0, len(columns), per_line)] or [[]]
    for chunk in chunks:
        rows = {s: f"{name}|-" for s, name in zip(range(1, 7), ["e", "B", "G", "D", "A", "E"])}
        for col in chunk:
            bar = all(v == "|" for v in col.values()) and len(col) == 6
            for s in range(1, 7):
                if bar:
                    rows[s] += "|-"
                else:
                    cell = col.get(s, "")
                    rows[s] += cell.ljust(2, "-") + "-"
        for s in range(1, 7):
            rows[s] += "|"
        out_lines.append("\n".join(rows[s] for s in range(1, 7)))
    return "\n\n".join(out_lines)


def tab_notes(notes, bars=None, per_line=16):
    """Tab for a run of notes in first position (theory.first_position). bars: notes per bar, for bar lines.
    per_line: columns to a row, bar lines included."""
    events, count = [], 0
    for n in notes:
        s, f = t.first_position(n)
        events.append(f"{s}:{f}")
        count += 1
        if bars and count % bars == 0 and count < len(notes):
            events.append("|")
    return tab(events, per_line=per_line)


# ── the staff ────────────────────────────────────────────────────────────────

def _step(n):
    """Diatonic position on the treble staff: E4 (bottom line) is 0, F4 is 1, … F5 (top line) is 8."""
    return (n.octave - 4) * 7 + t.LETTERS.index(n.letter) - t.LETTERS.index("E")


def staff(notes, labels=True):
    """A treble staff in text: the five lines (E G B D F, bottom to top), each note an 'o' in its line or
    space, a sharp or flat written before it, a short ledger line for notes above or below. Names beneath."""
    notes = [t.note(n) for n in notes]
    steps = [_step(n) for n in notes]
    lo, hi = min(steps + [-1]), max(steps + [9])
    lo -= lo % 2 if lo < 0 else 0
    width = 4 * len(notes) + 4
    rows = []
    for pos in range(hi, lo - 1, -1):
        line = pos % 2 == 0 and 0 <= pos <= 8
        name = t.LETTERS[(pos + 2) % 7] + str(4 + (pos + 2) // 7)
        cells = ["-" if line else " "] * width
        for i, (n, s) in enumerate(zip(notes, steps)):
            x = 4 * i + 3
            if s == pos:
                if n.acc:
                    cells[x - 1] = "#" if n.acc > 0 else "b"
                cells[x] = "o"
                if (pos < 0 or pos > 8) and pos % 2 == 0:
                    cells[x - 1] = cells[x - 1] if n.acc else "-"
                    cells[x + 1] = "-"
            elif (pos < 0 and s <= pos or pos > 8 and s >= pos) and pos % 2 == 0:
                cells[x - 1:x + 2] = list("---")      # a ledger line the note stands beyond
        rows.append((name.ljust(4) if labels else "") + "".join(cells).rstrip())
    if labels:
        under = [" "] * (width + 4)
        for i, n in enumerate(notes):
            for k, ch in enumerate(_ascii(n)):
                under[4 + 4 * i + 3 + k] = ch
        rows.append("".join(under).rstrip())
    return "\n".join(rows)


# ── time ─────────────────────────────────────────────────────────────────────

def rhythm(meter, text, label="Play"):
    """A count grid. text: bars split by '|', each a run of duration:label (q:E, h.:G, e:clap, q:r for a rest).
    Refuses a bar whose lengths do not add up to the meter (theory.meter_beats)."""
    beats = t.meter_beats(meter)
    bars = []
    for bar_text in text.split("|"):
        events = []
        for token in bar_text.split():
            dur, _, what = token.partition(":")
            if dur not in t.DURATIONS:
                raise ValueError(f"unknown length {dur!r}")
            events.append((t.DURATIONS[dur], what or "*"))
        total = sum(d for d, _ in events)
        if abs(total - beats) > 1e-9:
            raise ValueError(f"a bar of {meter} holds {t.fmt_number(beats)} beats; this one holds "
                             f"{t.fmt_number(total)}: {bar_text.strip()}")
        bars.append(events)
    smallest = min(d for bar in bars for d, _ in bar)
    eighth_meter = meter.endswith("/8")
    unit = 0.25 if smallest < 0.5 else 0.5 if (smallest < 1 or eighth_meter) else 1.0
    if any(abs(d * 4 - round(d * 4)) > 1e-9 for bar in bars for d, _ in bar):
        return triplet_rhythm(beats, bars, label)
    cell = 3
    slots = int(round(beats / unit))
    if eighth_meter:
        counts = [str(i + 1) for i in range(slots)]
    elif unit == 1.0:
        counts = [str(i + 1) for i in range(slots)]
    elif unit == 0.5:
        counts = [x for i in range(int(beats)) for x in (str(i + 1), "+")]
    else:
        counts = [x for i in range(int(beats)) for x in (str(i + 1), "e", "+", "a")]
    count_row, play_row = [], []
    for bar in bars:
        cells = [" "] * slots
        pos = 0.0
        for dur, what in bar:
            i = int(round(pos / unit))
            n = int(round(dur / unit))
            if what == "r":
                cells[i] = "."
                for k in range(1, n):
                    cells[i + k] = " "
            else:
                cells[i] = what
                for k in range(1, n):
                    cells[i + k] = "-"
            pos += dur
        count_row.append("".join(c.ljust(cell) for c in counts))
        play_row.append("".join(c.ljust(cell) for c in cells))
    per_line = max(1, 48 // (slots * cell))
    out = []
    for i in range(0, len(bars), per_line):
        head = "Count | " + "| ".join(count_row[i:i + per_line]) + "|"
        body = label[:5].ljust(5) + " | " + "| ".join(play_row[i:i + per_line]) + "|"
        out.append(head + "\n" + body)
    return "\n\n".join(out)


def triplet_rhythm(beats, bars, label):
    """A count grid with triplets in it, one bar a line: a bar with triplets counted in thirds of a beat (1 tri let),
    any other bar in eighths or sixteenths, so each bar is drawn on its own grid."""
    out = []
    for bar in bars:
        if any(abs(d * 4 - round(d * 4)) > 1e-9 for d, _ in bar):
            if any(abs(d * 3 - round(d * 3)) > 1e-9 for d, _ in bar):
                raise ValueError("triplets and sixteenths or eighths in one bar")
            unit, counts = 1 / 3, [x for i in range(int(beats)) for x in (str(i + 1), "tri", "let")]
        elif min(d for d, _ in bar) < 0.5:
            unit, counts = 0.25, [x for i in range(int(beats)) for x in (str(i + 1), "e", "+", "a")]
        else:
            unit, counts = 0.5, [x for i in range(int(beats)) for x in (str(i + 1), "+")]
        cells, pos = [" "] * len(counts), 0.0
        for dur, what in bar:
            i, n = int(round(pos / unit)), int(round(dur / unit))
            cells[i] = "." if what == "r" else what
            for k in range(1, n):
                cells[i + k] = " " if what == "r" else "-"
            pos += dur
        out.append("Count | " + "".join(c.ljust(4) for c in counts) + "|\n" +
                   label[:5].ljust(5) + " | " + "".join(c.ljust(4) for c in cells) + "|")
    return "\n\n".join(out)


def rhythm_beats(meter, text):
    """Total beats of a rhythm text, after rhythm() has checked every bar."""
    rhythm(meter, text)
    return sum(t.DURATIONS[tok.split(":")[0]] for tok in text.replace("|", " ").split())


# ── charts and tables (Markdown, not fenced) ─────────────────────────────────

def chart(key, numerals, per_line=4):
    """A chord chart, one bar a cell: each cell the chord and, under it, its Roman numeral in the key."""
    cells = [(t.chord_symbol(t.roman(key, n)), n) for n in numerals]
    lines = ["| | " + " | ".join(f"Bar {i + 1}" for i in range(per_line)) + " |",
             "|---|" + "---|" * per_line]
    for row in range(0, len(cells), per_line):
        part = cells[row:row + per_line]
        lines.append(f"| Line {row // per_line + 1} | " + " | ".join(f"**{c}** ({n})" for c, n in part) + " |")
    return "\n".join(lines)


def diatonic_table(key, sevenths=False):
    rows = ["| Degree | Numeral | Chord | Notes |", "|---|---|---|---|"]
    for i, (numeral, symbol) in enumerate(t.diatonic(key, sevenths)):
        notes = ", ".join(n.name() for n in t.chord(symbol))
        rows.append(f"| {i + 1} | {numeral} | {t.chord_symbol(symbol)} | {notes} |")
    return "\n".join(rows)


def interval_table(root="C"):
    """Every interval from a root up to its octave: half steps, name, the note above, spelled by its letter."""
    rows = ["| Half steps | Interval | From " + root + " up to |", "|---|---|---|"]
    picks = [(0, 0), (1, 1), (1, 2), (2, 3), (2, 4), (3, 5), (3, 6), (4, 7), (5, 8), (5, 9), (6, 10), (6, 11), (7, 12)]
    base = t.note(root)
    for letters, size in picks:
        top = t.above(t.Note(base.letter, base.acc, 4), letters, size)
        name = "tritone (augmented fourth)" if size == 6 else t.INTERVALS[(letters, size)]
        rows.append(f"| {size} | {name} | {top.name()} |")
    return "\n".join(rows)


# ── worked steps ─────────────────────────────────────────────────────────────

def scale_steps_worked(key):
    """The worked lines of building a scale from its step pattern, one line a step."""
    notes = t.scale(key, octave=True)
    steps = t.scale_steps(key)
    tonic = notes[0]
    lines = [f"1. Start on {tonic.name()}."]
    for i, (a, b, s) in enumerate(zip(notes, notes[1:], steps)):
        word = {1: "A half step", 2: "A whole step", 3: "Three half steps"}[s]
        plain = t.Note(b.letter, 0)
        natural_gap = (plain.pc - a.pc) % 12
        why = ""
        if b.acc and i < len(steps) - 1:
            sign = "sharp" if b.acc > 0 else "flat"
            why = (f" The plain letter {b.letter} is only {natural_gap} half step{'s' if natural_gap != 1 else ''} "
                   f"above {a.name()}, so it takes a {sign}." if natural_gap != s else "")
        end = f": home again, an octave above where you started." if i == len(steps) - 1 else "."
        lines.append(f"{i + 2}. {word} up from {a.name()} is {b.name()}{end}{why}")
    return "\n".join(lines)


def chord_steps_worked(symbol):
    """The worked lines of building a chord from its root by counting half steps."""
    root, quality = t.parse_chord(symbol)
    tones = t.chord(symbol)
    names = {2: "third", 4: "fifth", 6: "seventh"}
    lines = [f"1. Start on the root, {tones[0].name()}."]
    prev = tones[0]
    for k, ((letters, size), n) in enumerate(zip(t.QUALITIES[quality], tones[1:])):
        gap = t.semitones(prev, n)
        walk = []
        x = t.Note(prev.letter, prev.acc, 4)
        for step in range(1, gap + 1):
            walk.append(t.from_midi(x.midi + step).name())
        walk[-1] = n.name()
        lines.append(f"{k + 2}. Count {gap} half steps up from {prev.name()} ({', '.join(walk)}): "
                     f"the {names[letters]} is {n.name()}. That gap is a {t.SIZE_NAMES[gap]}.")
        prev = n
    lines.append(f"{len(tones) + 1}. {t.chord_name(symbol)} is " + ", ".join(n.name() for n in tones) + ".")
    return "\n".join(lines)
