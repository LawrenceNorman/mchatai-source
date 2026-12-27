#!/usr/bin/env python3
"""The music theory of Learning Music, computed from pitch classes. Nothing here is looked up from a table of
answers: a scale is its step pattern walked from a note, a chord is its intervals stacked on a root, an interval
is a letter distance and a half-step count, a fret is the open string plus one half step a fret.

Spelling follows the letters. A seven-note scale uses each letter once, so G major has F sharp and never
G flat; a chord's third sits two letters above its root and its fifth four, so A minor is A, C, E. The
pentatonic scales are taken from the seven-note scale they come from, so they keep its spelling.

    from theory import Note, scale, chord, interval_name, fret_note
"""
import re

LETTERS = "CDEFGAB"
LETTER_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SHARP, FLAT = "♯", "♭"

# Steps of each scale in half steps, from its first note. Five-note scales are named by the degrees they keep.
SCALES = {
    "major": [2, 2, 1, 2, 2, 2, 1],
    "minor": [2, 1, 2, 2, 1, 2, 2],            # the natural minor
    "harmonic minor": [2, 1, 2, 2, 1, 3, 1],
    "melodic minor": [2, 1, 2, 2, 2, 2, 1],    # rising; jazz uses it both ways, classical falls by the natural minor
    "ionian": [2, 2, 1, 2, 2, 2, 1],
    "dorian": [2, 1, 2, 2, 2, 1, 2],
    "phrygian": [1, 2, 2, 2, 1, 2, 2],
    "lydian": [2, 2, 2, 1, 2, 2, 1],
    "mixolydian": [2, 2, 1, 2, 2, 1, 2],
    "aeolian": [2, 1, 2, 2, 1, 2, 2],
    "locrian": [1, 2, 2, 1, 2, 2, 2],
    "phrygian dominant": [1, 3, 1, 2, 1, 2, 2],   # the harmonic minor from its fifth note
}
MODES = ["ionian", "dorian", "phrygian", "lydian", "mixolydian", "aeolian", "locrian"]     # from degrees 1 … 7 of major
BRIGHTNESS = ["lydian", "ionian", "mixolydian", "dorian", "aeolian", "phrygian", "locrian"]  # brightest first
# Scales of other than seven notes, as degrees of a parent scale with a shift in half steps: the spelling follows
# the parent (A blues is A, C, D, E flat, E, G: the flat fifth is spelled as a fifth).
BUILT = {
    "blues": ("minor", [(1, 0), (3, 0), (4, 0), (5, -1), (5, 0), (7, 0)]),
    "major blues": ("major", [(1, 0), (2, 0), (3, -1), (3, 0), (5, 0), (6, 0)]),
    "whole tone": ("major", [(1, 0), (2, 0), (3, 0), (4, 1), (5, 1), (6, 1)]),
    "half-whole diminished": ("major", [(1, 0), (2, -1), (3, -1), (3, 0), (4, 1), (5, 0), (6, 0), (7, -1)]),
    "whole-half diminished": ("major", [(1, 0), (2, 0), (3, -1), (4, 0), (5, -1), (6, -1), (6, 0), (7, 0)]),
    # the dominant bebop scale: Mixolydian with a passing note between the seventh and the root
    "bebop": ("major", [(1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, -1), (7, 0)]),
}
PENTATONIC = {"major pentatonic": ("major", [1, 2, 3, 5, 6]),
              "minor pentatonic": ("minor", [1, 3, 4, 5, 7])}

# Chord qualities: intervals above the root, by letter distance (2 = a third) and half steps.
QUALITIES = {
    "": [(2, 4), (4, 7)],                      # major triad
    "m": [(2, 3), (4, 7)],                     # minor triad
    "dim": [(2, 3), (4, 6)],                   # diminished triad
    "aug": [(2, 4), (4, 8)],
    "7": [(2, 4), (4, 7), (6, 10)],            # dominant seventh
    "maj7": [(2, 4), (4, 7), (6, 11)],
    "m7": [(2, 3), (4, 7), (6, 10)],
    "m7b5": [(2, 3), (4, 6), (6, 10)],
    "5": [(4, 7)],                             # power chord: root and fifth
    "dim7": [(2, 3), (4, 6), (6, 9)],          # diminished seventh: minor thirds all the way up
    "aug7": [(2, 4), (4, 8), (6, 10)],
    "augmaj7": [(2, 4), (4, 8), (6, 11)],
    "mmaj7": [(2, 3), (4, 7), (6, 11)],
    "6": [(2, 4), (4, 7), (5, 9)],
    "m6": [(2, 3), (4, 7), (5, 9)],
    "sus2": [(1, 2), (4, 7)],
    "sus4": [(3, 5), (4, 7)],
    "7sus4": [(3, 5), (4, 7), (6, 10)],
    "add9": [(2, 4), (4, 7), (8, 14)],
    "9": [(2, 4), (4, 7), (6, 10), (8, 14)],
    "maj9": [(2, 4), (4, 7), (6, 11), (8, 14)],
    "m9": [(2, 3), (4, 7), (6, 10), (8, 14)],
    "7b9": [(2, 4), (4, 7), (6, 10), (8, 13)],
    "11": [(2, 4), (4, 7), (6, 10), (8, 14), (10, 17)],
    "m11": [(2, 3), (4, 7), (6, 10), (8, 14), (10, 17)],
    "13": [(2, 4), (4, 7), (6, 10), (8, 14), (12, 21)],   # the eleventh left out, as players do
}
QUALITY_WORDS = {"": "major", "m": "minor", "dim": "diminished", "aug": "augmented", "7": "dominant seventh",
                 "maj7": "major seventh", "m7": "minor seventh", "m7b5": "half-diminished seventh",
                 "5": "power chord", "dim7": "diminished seventh", "aug7": "augmented seventh",
                 "augmaj7": "augmented major seventh", "mmaj7": "minor-major seventh", "6": "six", "m6": "minor six",
                 "sus2": "suspended second", "sus4": "suspended fourth", "7sus4": "seventh, suspended fourth",
                 "add9": "added ninth", "9": "ninth", "maj9": "major ninth", "m9": "minor ninth",
                 "7b9": "seventh, flat nine", "11": "eleventh", "m11": "minor eleventh", "13": "thirteenth"}
PRINTED = {"dim": "°", "dim7": "°7", "m7b5": "m7♭5", "aug": "+", "aug7": "+7", "augmaj7": "+maj7", "7b9": "7♭9"}

# Interval names by letter distance (0 = unison … 7 = octave) and half steps.
INTERVALS = {
    (0, 0): "unison", (1, 1): "minor second", (1, 2): "major second", (2, 3): "minor third",
    (2, 4): "major third", (3, 5): "perfect fourth", (3, 6): "augmented fourth", (4, 6): "diminished fifth",
    (4, 7): "perfect fifth", (4, 8): "augmented fifth", (5, 8): "minor sixth", (5, 9): "major sixth",
    (6, 10): "minor seventh", (6, 11): "major seventh", (7, 12): "octave",
}
# The plain name for a half-step count, when the letters are not known (sounds, frets).
SIZE_NAMES = {0: "unison", 1: "minor second", 2: "major second", 3: "minor third", 4: "major third",
              5: "perfect fourth", 6: "tritone", 7: "perfect fifth", 8: "minor sixth", 9: "major sixth",
              10: "minor seventh", 11: "major seventh", 12: "octave"}

TUNING = {6: "E2", 5: "A2", 4: "D3", 3: "G3", 2: "B3", 1: "E4"}   # standard tuning, string 6 is the lowest


class Note:
    """A spelled note: a letter, an accidental (-2 … +2 half steps) and, optionally, an octave (C4 = middle C)."""
    PATTERN = re.compile(r"^([A-Ga-g])(##|bb|#|b|♯|♭|x)?(-?\d)?$")

    def __init__(self, letter, acc=0, octave=None):
        self.letter, self.acc, self.octave = letter.upper(), acc, octave

    @classmethod
    def parse(cls, text):
        m = cls.PATTERN.match(text.strip())
        if not m:
            raise ValueError(f"not a note: {text!r}")
        acc = {None: 0, "#": 1, SHARP: 1, "b": -1, FLAT: -1, "##": 2, "x": 2, "bb": -2}[m.group(2)]
        return cls(m.group(1), acc, int(m.group(3)) if m.group(3) else None)

    @property
    def pc(self):
        return (LETTER_PC[self.letter] + self.acc) % 12

    @property
    def midi(self):
        if self.octave is None:
            raise ValueError(f"{self} has no octave")
        return 12 * (self.octave + 1) + LETTER_PC[self.letter] + self.acc

    def name(self, ascii=False):
        marks = {0: "", 1: "#" if ascii else SHARP, -1: "b" if ascii else FLAT,
                 2: "##" if ascii else SHARP * 2, -2: "bb" if ascii else FLAT * 2}
        return self.letter + marks[self.acc]

    def spoken(self):
        return self.letter + {0: "", 1: " sharp", -1: " flat", 2: " double sharp", -2: " double flat"}[self.acc]

    def __str__(self):
        return self.name() + ("" if self.octave is None else str(self.octave))

    def __eq__(self, other):
        return isinstance(other, Note) and (self.letter, self.acc, self.octave) == (other.letter, other.acc, other.octave)

    def __hash__(self):
        return hash((self.letter, self.acc, self.octave))


def note(text):
    return text if isinstance(text, Note) else Note.parse(text)


def spell(letter, pc, octave_hint=None):
    """The note with this letter that sounds pitch class pc."""
    acc = (pc - LETTER_PC[letter] + 6) % 12 - 6
    if abs(acc) > 2:
        raise ValueError(f"{letter} cannot spell pitch class {pc}")
    return Note(letter, acc, octave_hint)


def letter_up(letter, steps):
    return LETTERS[(LETTERS.index(letter) + steps) % 7]


def above(root, letters, semitones):
    """The note `letters` letter-steps and `semitones` half steps above root, spelled by its letter."""
    root = note(root)
    target_letter = letter_up(root.letter, letters)
    n = spell(target_letter, (root.pc + semitones) % 12)
    if root.octave is not None:
        # The octave follows the sound: count the half steps from the root's MIDI number.
        midi = root.midi + semitones
        n.octave = (midi - LETTER_PC[n.letter] - n.acc) // 12 - 1
    return n


# ── scales ────────────────────────────────────────────────────────────────────

def parse_key(text):
    """'G major' / 'A minor' / 'D harmonic minor' / 'C major pentatonic' → (tonic Note, kind)."""
    parts = text.split(None, 1)
    return note(parts[0]), (parts[1] if len(parts) > 1 else "major")


def scale(text, octave=False):
    """The notes of a scale from its first note, letter-spelled. octave=True repeats the first note on top."""
    tonic, kind = parse_key(text)
    if kind in PENTATONIC:
        parent, degrees = PENTATONIC[kind]
        seven = scale(f"{tonic.name(ascii=True)} {parent}")
        notes = [seven[d - 1] for d in degrees]
        return notes + [notes[0]] if octave else notes
    if kind in BUILT:
        parent, degrees = BUILT[kind]
        seven = scale(f"{tonic.name(ascii=True)} {parent}")
        notes = [spell(seven[d - 1].letter, (seven[d - 1].pc + shift) % 12) for d, shift in degrees]
        return notes + [notes[0]] if octave else notes
    steps = SCALES[kind]
    notes, total = [Note(tonic.letter, tonic.acc)], 0
    for i, step in enumerate(steps[:-1]):
        total += step
        notes.append(above(Note(tonic.letter, tonic.acc), i + 1, total))
    return notes + [Note(tonic.letter, tonic.acc)] if octave else notes


def scale_steps(text):
    """The steps between neighbouring notes of the scale, in half steps, up to the octave."""
    tonic, kind = parse_key(text)
    notes = scale(text, octave=True)
    return [(b.pc - a.pc) % 12 for a, b in zip(notes, notes[1:])]


def step_words(steps):
    return ["whole" if s == 2 else "half" if s == 1 else f"{s} half steps" for s in steps]


def degree(text, n):
    """Degree n (1 … 7) of a scale."""
    return scale(text)[(n - 1) % len(scale(text))]


def key_signature(text):
    """The sharps or flats of a major or natural minor key, in order of the scale."""
    notes = scale(text)
    sharps = [n for n in notes if n.acc > 0]
    flats = [n for n in notes if n.acc < 0]
    return sharps, flats


def relative_minor(major_tonic):
    return degree(f"{note(major_tonic).name(ascii=True)} major", 6)


def relative_major(minor_tonic):
    return degree(f"{note(minor_tonic).name(ascii=True)} minor", 3)


# ── intervals ────────────────────────────────────────────────────────────────

def semitones(low, high):
    """Half steps from low up to high (pitch classes: 0 … 11; with octaves: the real distance)."""
    low, high = note(low), note(high)
    if low.octave is not None and high.octave is not None:
        return high.midi - low.midi
    return (high.pc - low.pc) % 12


def interval_name(low, high):
    """The letter-aware name: C up to E is a major third, C up to F flat would be a diminished fourth."""
    low, high = note(low), note(high)
    size = semitones(low, high)
    letters = (LETTERS.index(high.letter) - LETTERS.index(low.letter)) % 7
    if low.octave is not None and high.octave is not None and size >= 12 and letters == 0:
        letters = 7
    key = (letters, size % 12 if size != 12 else 12)
    if key not in INTERVALS:
        raise ValueError(f"no simple name for {low} to {high} ({letters} letters, {size} half steps)")
    return INTERVALS[key]


# ── chords ───────────────────────────────────────────────────────────────────

CHORD = re.compile(r"^([A-G](?:#|b)?)(mmaj7|augmaj7|maj9|maj7|m7b5|m11|m9|m7|m6|dim7|dim|aug7|aug|7sus4|sus2|sus4|"
                   r"add9|7b9|13|11|9|7|6|m|5)?(?:/([A-G](?:#|b)?))?$")


def _chord_match(symbol):
    text = (symbol.replace("°7", "dim7").replace("°", "dim").replace("ø7", "m7b5").replace("ø", "m7b5")
            .replace("+maj7", "augmaj7").replace("+7", "aug7").replace("+", "aug").replace(SHARP, "#").replace(FLAT, "b"))
    m = CHORD.match(text)
    if not m:
        raise ValueError(f"not a chord symbol: {symbol!r}")
    return m


def parse_chord(symbol):
    """(root, quality) of a symbol; a bass note after a slash (C/E) is chord_bass's."""
    m = _chord_match(symbol)
    return note(m.group(1)), m.group(2) or ""


def chord_bass(symbol):
    """The bass note a slash chord names (C/E → E), else None."""
    m = _chord_match(symbol)
    return note(m.group(3)) if m.group(3) else None


def chord(symbol):
    """The notes of a chord, root first, letter-spelled: Am → A, C, E; G7 → G, B, D, F."""
    root, quality = parse_chord(symbol)
    root = Note(root.letter, root.acc)
    return [root] + [above(root, letters, size) for letters, size in QUALITIES[quality]]


def chord_name(symbol):
    root, quality = parse_chord(symbol)
    return f"{root.name()} {QUALITY_WORDS[quality]}"


def chord_symbol(symbol):
    """The printed symbol: Bdim is shown as B°, sharps and flats as ♯ and ♭."""
    root, quality = parse_chord(symbol)
    bass = chord_bass(symbol)
    return root.name() + PRINTED.get(quality, quality) + (f"/{bass.name()}" if bass else "")


def voicing(symbol, octave=3):
    """A root-position chord as Notes with octaves, from the root in the given octave. A slash chord's bass
    comes first, in the octave below."""
    root, _ = parse_chord(symbol)
    root = Note(root.letter, root.acc, octave)
    _, quality = parse_chord(symbol)
    tones = [root] + [above(root, letters, size) for letters, size in QUALITIES[quality]]
    bass = chord_bass(symbol)
    return ([Note(bass.letter, bass.acc, octave - 1)] if bass else []) + tones


# ── keys and Roman numerals ──────────────────────────────────────────────────

NUMERALS = ["I", "II", "III", "IV", "V", "VI", "VII"]
ROMAN = re.compile(r"^(b|♭|#|♯)?(VII|VI|V|IV|III|II|I|vii|vi|v|iv|iii|ii|i)(°|dim|ø|\+)?(maj7|7)?(?:/(.+))?$")


def triad_quality(notes):
    third, fifth = semitones(notes[0], notes[1]), semitones(notes[0], notes[2])
    return {(4, 7): "", (3, 7): "m", (3, 6): "dim", (4, 8): "aug"}[(third, fifth)]


def diatonic(text, sevenths=False):
    """The chords built on each degree of a key, by stacking every other scale note: [(numeral, symbol)]."""
    notes = scale(text)
    out = []
    for i in range(7):
        stack = [notes[(i + k) % 7] for k in (0, 2, 4, 6)]
        q = triad_quality(stack[:3])
        if sevenths:
            seventh = semitones(stack[0], stack[3])
            q = {("", 11): "maj7", ("", 10): "7", ("m", 10): "m7", ("dim", 10): "m7b5", ("dim", 9): "dim7",
                 ("m", 11): "mmaj7", ("aug", 11): "augmaj7"}[(q, seventh)]
        numeral = NUMERALS[i] if q in ("", "7", "maj7", "aug", "augmaj7") else NUMERALS[i].lower()
        numeral += "°" if q in ("dim", "dim7") else "+" if q in ("aug", "augmaj7") else ""
        numeral += {"maj7": "maj7", "7": "7", "m7": "7", "m7b5": "ø7", "dim7": "7", "mmaj7": "maj7",
                    "augmaj7": "maj7"}.get(q, "")
        out.append((numeral, stack[0].name(ascii=True) + q))
    return out


def roman(text, numeral):
    """The chord a Roman numeral names in a key. Case gives the third (upper major, lower minor), ° diminished,
    7 a seventh (upper: dominant seventh, lower: minor seventh), maj7 a major seventh. The root is the key's
    scale degree; in a minor key that is the natural minor, so V in A minor is E major (its third, G sharp,
    is the raised seventh of the harmonic minor)."""
    m = ROMAN.match(numeral)
    if not m:
        raise ValueError(f"not a Roman numeral: {numeral!r}")
    flat, body, dim, seventh, target = m.groups()
    if target:
        # A secondary chord: the numeral read in the key of the chord it leads to (V/V in C: V of G, D).
        aim = roman(text, target)
        aim_root, aim_q = parse_chord(aim)
        aim_key = f"{aim_root.name(ascii=True)} {'minor' if aim_q in ('m', 'm7', 'm6', 'm9', 'm11', 'mmaj7') else 'major'}"
        return roman(aim_key, numeral.split("/", 1)[0])
    root = degree(text, NUMERALS.index(body.upper()) + 1)
    if flat in ("b", FLAT):
        root = spell(root.letter, (root.pc - 1) % 12)
    elif flat in ("#", SHARP):
        root = spell(root.letter, (root.pc + 1) % 12)
    elif body == "vii" and dim and parse_key(text)[1] == "minor":
        root = spell(root.letter, (root.pc + 1) % 12)       # minor's vii° stands on the raised seventh, the leading note
    upper = body.isupper()
    if dim == "ø":
        q = "m7b5"
    elif dim == "+":
        q = "aug7" if seventh == "7" else "augmaj7" if seventh == "maj7" else "aug"
    elif dim:
        q = "dim7" if seventh == "7" else "dim"
    elif seventh == "maj7":
        q = "maj7"
    elif seventh == "7":
        q = "7" if upper else "m7"
    else:
        q = "" if upper else "m"
    return root.name(ascii=True) + q


# ── the guitar ───────────────────────────────────────────────────────────────

def fret_note(string, fret, prefer="sharp"):
    """The note at a fret of a string in standard tuning (string 6 is the low E), with its octave."""
    midi = note(TUNING[string]).midi + fret
    return from_midi(midi, prefer)


def from_midi(midi, prefer="sharp"):
    pc = midi % 12
    names = {"sharp": ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"],
             "flat": ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]}[prefer]
    n = Note.parse(names[pc])
    n.octave = midi // 12 - 1
    return n


# Open-position shapes, low E string first; x = not played. Each is checked by shape_problems().
SHAPES = {
    "C": "x32010", "G": "320003", "D": "xx0232", "A": "x02220", "E": "022100", "F": "xx3211",
    "Am": "x02210", "Em": "022000", "Dm": "xx0231", "Bm": "x24432",
    "E7": "020100", "A7": "x02020", "D7": "xx0212", "G7": "320001", "C7": "x32310", "B7": "x21202",
    "Cmaj7": "x32000", "Fmaj7": "xx3210", "Gmaj7": "320002", "Am7": "x02010", "Em7": "022030", "Dm7": "xx0211",
    "E5": "022xxx", "A5": "x022xx", "D5": "xx023x", "G5": "355xxx",
    # Book 2: barre shapes, a chord over another bass note, and the colours past the triad
    "Bb": "x13331", "Eb": "x68886", "Ab": "466544", "Db": "x46664", "F#": "244322", "B": "x24442",
    "Fm": "133111", "Bbm": "x13321", "Cm": "x35543", "Gm": "355333", "F#m": "244222", "C#m": "x46654",
    "Ebm": "x68876", "Abm": "466444",
    "Bb7": "x13131", "F7": "131211", "C#7": "x46464", "F#7": "242322", "Ab7": "464544", "Eb7": "x68686",
    "Bbmaj7": "x13231", "Dmaj7": "xx0222", "Amaj7": "x02120", "Emaj7": "021100", "Ebmaj7": "x65333",
    "Gm7": "353333", "Bm7": "x20202", "F#m7": "242222", "Cm7": "x35343", "C#m7": "x46454", "Bbm7": "x13121",
    "Bm7b5": "x20201", "F#m7b5": "2x221x", "Em7b5": "xx2333", "Am7b5": "x0101x", "Dm7b5": "xx0111",
    "C/E": "032010", "G/B": "x20003", "D/F#": "200232", "C/G": "332010", "Am/G": "302210", "Am/E": "002210",
    "F/C": "x33211", "G/D": "xx0003", "Am/C": "x32210", "Dm/F": "1x0231", "G7/B": "x20031", "Em/B": "x22000",
    "Bdim7": "x2313x", "C#dim7": "x4535x", "G#dim7": "4x343x", "F#dim7": "2x121x",
    "Caug": "x3211x", "Eaug": "032110", "Gaug": "321003", "Faug": "xx3221", "Daug": "xx0332", "Aaug": "x03221",
    "Csus2": "x30033", "Csus4": "x33011", "Dsus2": "xx0230", "Dsus4": "xx0233", "Asus2": "x02200",
    "Asus4": "x02230", "Esus4": "022200", "Gsus4": "330013", "D7sus4": "xx0213", "G7sus4": "330011",
    "C6": "x32210", "G6": "320000", "D6": "xx0202", "Am6": "x02212", "Dm6": "xx0201", "Gm6": "3x2333",
    "Cadd9": "x32033", "Gadd9": "300203",
    "C9": "x3233x", "G9": "320201", "E9": "020102", "A9": "x02423", "B9": "x2122x",
    "Cmaj9": "x30000", "Am9": "x05557", "Em9": "022032",
    "E7b9": "0x0101", "A7b9": "x02323", "G13": "3x3455", "C13": "x3x355",
    "Dm7/C": "x30231", "D7/C": "x30212", "A/C#": "x4222x", "F#m/A": "x0422x", "Fmaj7/E": "0x3210",
    "Am7/G": "302010", "D7/F#": "200212", "E7/G#": "4x2430", "B7/D#": "x6x475",
}


def shape_notes(shape):
    """[(string, fret, Note)] for a shape string such as 'x32010' (low E first)."""
    out = []
    for i, ch in enumerate(shape):
        if ch == "x":
            continue
        string = 6 - i
        out.append((string, int(ch, 36), fret_note(string, int(ch, 36))))
    return out


def shape_problems(symbol, shape=None):
    """Every sounded note must be a chord tone, the lowest must be the root, and every chord tone must sound
    (a seventh chord may leave out its perfect fifth). An empty list means the shape is right."""
    shape = shape or SHAPES[symbol]
    tones = chord(symbol)
    bass = chord_bass(symbol)
    pcs = [t.pc for t in tones] + ([bass.pc] if bass else [])
    sounded = shape_notes(shape)
    problems = []
    for string, fret, n in sounded:
        if n.pc not in pcs:
            problems.append(f"{symbol} {shape}: string {string} fret {fret} sounds {n.name()}, not a chord tone")
    lowest = bass or tones[0]
    if sounded and sounded[0][2].pc != lowest.pc:
        problems.append(f"{symbol} {shape}: the lowest note is {sounded[0][2].name()}, not {lowest.name()}")
    heard = {n.pc for _, _, n in sounded}
    for i, t in enumerate(tones):
        # A chord of four or more notes may leave out its perfect fifth; an eleventh chord its third too, which
        # clashes with the eleventh; a thirteenth its ninth.
        quality = parse_chord(symbol)[1]
        optional = (len(tones) >= 4 and i == 2 and semitones(tones[0], t) == 7) or \
                   (quality in ("11", "m11") and i == 1) or (quality == "13" and i == 4)
        if t.pc not in heard and not optional:
            problems.append(f"{symbol} {shape}: {t.name()} does not sound")
    return problems


def sounding_name(n, symbol):
    """A sounded note named as the chord spells it (the D7 shape's F sharp, not G flat)."""
    for t in chord(symbol):
        if t.pc == n.pc:
            return t.name()
    return n.name()


def first_position(n):
    """(string, fret) for a note in first position: the highest string that reaches it at frets 0 to 3, else fret 4."""
    n = note(n)
    for limit in (3, 4):
        for string in (1, 2, 3, 4, 5, 6):
            fret = n.midi - note(TUNING[string]).midi
            if 0 <= fret <= limit:
                return string, fret
    raise ValueError(f"{n} is out of first position")


# ── time ─────────────────────────────────────────────────────────────────────

DURATIONS = {"w": 4.0, "h.": 3.0, "h": 2.0, "q.": 1.5, "q": 1.0, "e.": 0.75, "e": 0.5, "s": 0.25,
             "qt": 2 / 3, "et": 1 / 3}     # triplets: three in the time of two
DURATION_WORDS = {"w": "whole note", "h.": "dotted half note", "h": "half note", "q.": "dotted quarter note",
                  "q": "quarter note", "e.": "dotted eighth note", "e": "eighth note", "s": "sixteenth note",
                  "qt": "quarter-note triplet", "et": "eighth-note triplet"}


def meter_beats(meter):
    """Quarter-note beats in one bar: 4/4 → 4, 3/4 → 3, 6/8 → 3 (six eighths)."""
    top, bottom = (int(x) for x in meter.split("/"))
    return top * 4 / bottom


def seconds_per_beat(bpm):
    return 60.0 / bpm


def fmt_number(x):
    """3.0 → '3', 0.5 → '0.5', 0.6666 → '0.67'."""
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.2f}".rstrip("0").rstrip(".")


# ── the Song Book ────────────────────────────────────────────────────────────

MODE_STEPS = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10]}


def pulse_quarters(meter):
    """How many quarter notes one Song Book beat lasts. The Song Book counts x/8 meters in eighths (SPEC.md:
    a 6/8 bar is six beats), x/4 meters in quarters; these tools count every meter in quarters."""
    return 4 / int(meter.split("/")[1])


def song_events(song, section, octave=4):
    """[(beat, length, Note)] of a Song Book section's tune, letter-spelled in the song's key. Beats are quarter
    notes, as in song_chords, whatever pulse the Song Book counts in."""
    q = pulse_quarters(song.get("meter", "4/4"))
    key = song["key"][:-1] if song["key"].endswith("m") and len(song["key"]) > 1 else song["key"]
    mode = song.get("mode", "major")
    names = scale(f"{key} {mode}")
    tonic = note(key + str(octave))
    sec = next(s for s in song["sections"] if s["id"] == section)
    out = []
    for e in sec.get("melody", {}).get("events", []):
        deg = e["deg"]
        base = names[deg - 1]
        midi = tonic.midi + MODE_STEPS[mode][deg - 1] + e.get("acc", 0) + 12 * e.get("oct", 0)
        n = spell(base.letter, (base.pc + e.get("acc", 0)) % 12)
        n.octave = (midi - LETTER_PC[n.letter] - n.acc) // 12 - 1
        out.append((e["b"] * q, e["d"] * q, n))
    return out


def song_chords(song, section):
    """[(start beat, length in beats, symbol)] of a section's chord chart."""
    beats = meter_beats(song.get("meter", "4/4"))
    sec = next(s for s in song["sections"] if s["id"] == section)
    t, out = 0.0, []
    for c in sec["chords"]:
        out.append((t, c["bars"] * beats, c["symbol"]))
        t += c["bars"] * beats
    return out


# ── Book 2: inversions, arpeggios, voice leading ─────────────────────────────

POSITION_WORDS = ["root position", "first inversion", "second inversion", "third inversion"]


def inversion(symbol, n, octave=3):
    """The chord with its nth note lowest (0 root position, 1 first inversion …), rising from that note."""
    tones = chord(symbol)
    order = tones[n:] + tones[:n]
    first = Note(order[0].letter, order[0].acc, octave)
    out, midi = [first], first.midi
    for x in order[1:]:
        up = (x.pc - midi) % 12 or 12
        midi += up
        out.append(Note(x.letter, x.acc, (midi - LETTER_PC[x.letter] - x.acc) // 12 - 1))
    return out


def position(symbol, bass=None):
    """Which inversion a chord is in, from the note in its bass: 'first inversion'. A bass that is no chord tone: None."""
    bass = note(bass) if bass is not None else (chord_bass(symbol) or chord(symbol)[0])
    for i, x in enumerate(chord(symbol)):
        if x.pc == bass.pc:
            return POSITION_WORDS[i] if i < len(POSITION_WORDS) else None
    return None


def arpeggio(symbol, octave=3, octaves=1, top=True):
    """A chord's notes rising through `octaves` octaves from the root, with the root again on top."""
    tones = chord(symbol)
    root = Note(tones[0].letter, tones[0].acc, octave)
    out = [root]
    for k in range(octaves):
        for letters, size in [(0, 0)] + QUALITIES[parse_chord(symbol)[1]]:
            if k == 0 and size == 0:
                continue
            out.append(above(root, letters, size + 12 * k))
    if top:
        out.append(Note(root.letter, root.acc, octave + octaves))
    return out


def common_tones(a, b):
    """The notes two chords share, spelled as the first chord has them."""
    pcs = {x.pc for x in chord(b)}
    return [x for x in chord(a) if x.pc in pcs]


def lead(voices, symbol):
    """Move each voice of a voicing to a note of the next chord by the smallest total distance, every chord tone
    sounding (a chord of more notes than voices may lose its fifth). Returns the new voicing, lowest first."""
    import itertools
    tones = chord(symbol)
    need = {x.pc for x in tones}
    if len(tones) > len(voices):
        need.discard(tones[2].pc)
    best = None
    for pick in itertools.product(tones, repeat=len(voices)):
        if not need <= {x.pc for x in pick}:
            continue
        moved, cost = [], 0
        for v, x in zip(voices, pick):
            up = (x.pc - v.pc) % 12
            step = up if up <= 6 else up - 12
            midi = v.midi + step
            moved.append(Note(x.letter, x.acc, (midi - LETTER_PC[x.letter] - x.acc) // 12 - 1))
            cost += abs(step)
        if best is None or cost < best[0]:
            best = (cost, moved)
    return sorted(best[1], key=lambda x: x.midi)


def motion(a, b):
    """Total half steps the voices move from voicing a to voicing b, voice by voice (both lowest first)."""
    return sum(abs(y.midi - x.midi) for x, y in zip(a, b))


# ── Book 2: keys and modes ───────────────────────────────────────────────────

MAJOR_OFFSETS = [0, 2, 4, 5, 7, 9, 11]


def fifths(text):
    """A key's place on the circle of fifths: sharps counted up, flats counted down (C major and A minor: 0)."""
    sharps, flats = key_signature(text)
    return len(sharps) - len(flats)


def is_minor(symbol):
    return parse_chord(symbol)[1] in ("m", "m7", "m6", "m9", "m11", "mmaj7")


def closely_related(text):
    """The keys one sharp or flat away: the keys of the major and minor chords of this key (not its own)."""
    out = []
    for numeral, sym in diatonic(text)[1:]:
        root, q = parse_chord(sym)
        if q in ("", "m"):
            out.append(f"{root.name(ascii=True)} {'minor' if q == 'm' else 'major'}")
    return out


def key_chords(text):
    """The triads that belong to a key, [(numeral, symbol)]: in a minor key the natural minor's, with V and vii°
    from the harmonic minor added, as composers used them."""
    rows = diatonic(text)
    if parse_key(text)[1] == "minor":
        rows = rows + [("V", roman(text, "V")), ("vii°", roman(text, "vii°"))]
    return rows


def pivots(a, b):
    """Chords both keys own: [(symbol, numeral in a, numeral in b)]."""
    in_b = {}
    for numeral, sym in key_chords(b):
        in_b.setdefault(sym, numeral)
    seen, out = set(), []
    for numeral, sym in key_chords(a):
        if sym in in_b and sym not in seen:
            seen.add(sym)
            out.append((sym, numeral, in_b[sym]))
    return out


def mode_parent(tonic, mode):
    """The major key whose notes a mode uses: D dorian → C major."""
    k = MODES.index(mode)
    tonic = note(tonic)
    return spell(letter_up(tonic.letter, -k), (tonic.pc - MAJOR_OFFSETS[k]) % 12)


def characteristic(tonic, mode):
    """The notes that set a mode apart from the plain major (modes with a major third) or natural minor (minor
    third): [(degree, note, 'raised'|'lowered')]."""
    tonic = note(tonic)
    own = scale(f"{tonic.name(ascii=True)} {mode}")
    base = "major" if semitones(own[0], own[2]) == 4 else "minor"
    plain = scale(f"{tonic.name(ascii=True)} {base}")
    out = []
    for i, (x, y) in enumerate(zip(own, plain)):
        if x.pc != y.pc:
            out.append((i + 1, x, "raised" if (x.pc - y.pc) % 12 == 1 else "lowered"))
    return base, out


# ── Book 3: bass lines and solo lines ────────────────────────────────────────

BASS_LOW, BASS_HIGH = 28, 45     # E1, a bass guitar's open E string, to A2, the top of LoopStar's CC0 finger-bass

# The scale a chord's own notes come from, as jazz players name it
CHORD_SCALES = {"": "major", "maj7": "major", "6": "major", "maj9": "major", "add9": "major", "5": "major",
                "m": "dorian", "m7": "dorian", "m6": "dorian", "m9": "dorian", "m11": "dorian",
                "7": "mixolydian", "9": "mixolydian", "11": "mixolydian", "13": "mixolydian", "sus2": "mixolydian",
                "sus4": "mixolydian", "7sus4": "mixolydian", "7b9": "phrygian dominant", "m7b5": "locrian",
                "dim": "locrian", "dim7": "locrian", "aug": "whole tone", "aug7": "whole tone",
                "augmaj7": "lydian", "mmaj7": "melodic minor"}


def chord_scale(symbol):
    """The chord's own scale from its root: C7 → C Mixolydian, Dm7 → D Dorian, Cmaj7 → C major."""
    root, quality = parse_chord(symbol)
    if quality == "7b9":
        # the fifth mode of the harmonic minor a fifth below: C7♭9 takes F harmonic minor's notes from C
        return scale(f"{root.name(ascii=True)} phrygian dominant")
    return scale(f"{root.name(ascii=True)} {CHORD_SCALES[quality]}")


def place(n, near, low=BASS_LOW, high=BASS_HIGH):
    """Note n, in whatever octave lies nearest the MIDI number `near`, inside [low, high]."""
    options = [Note(n.letter, n.acc, o) for o in range(0, 9)]
    options = [x for x in options if low <= x.midi <= high]
    return min(options, key=lambda x: (abs(x.midi - near), x.midi))


def _walk_cost(seq, low=BASS_LOW, high=BASS_HIGH):
    """How awkward a run of bass notes (MIDI numbers) is to walk: the distance travelled, a repeated note, a leap
    past a fifth, and time spent at the very top or bottom of the range."""
    cost = 0.0
    for x, y in zip(seq, seq[1:]):
        d = abs(y - x)
        cost += d + (20 if d == 0 else 0) + (2 * (d - 7) if d > 7 else 0)
    return cost + sum(0.7 * max(0, m - (high - 2)) + 0.7 * max(0, low + 3 - m) for m in seq)


def walk_line(symbols, pattern=("R", "3", "5", "A"), start=36, then=None, low=BASS_LOW, high=BASS_HIGH):
    """A bass line, one bar per chord symbol, the bar split evenly among the pattern's notes. `pattern` may also be
    a list of patterns, taken in turn bar by bar.

    Roles: R the root; 3, 5, 7 the chord's third, fifth and seventh (the 7 of a triad is its root again);
    2, 4, 6 the second, fourth and sixth of the chord's scale; A a note a half step from the next bar's root,
    above or below, whichever walks better; A- a half step below it, A+ a half step above; S a note of this
    chord's scale a step from the next root; D the next root's fifth, its dominant.
    The octaves are chosen bar by bar, with the next bar's root, to walk the shortest way while keeping off the
    edges of the range where it can; the first root sits nearest `start` (C2 by default). `then` is the chord after the
    last (the first chord again by default). Returns a list of bars, each a list of (Note, role)."""
    import itertools

    def octaves(n):
        return [Note(n.letter, n.acc, o) for o in range(0, 9) if low <= Note(n.letter, n.acc, o).midi <= high]

    patterns = [tuple(x) for x in pattern] if pattern and not isinstance(pattern[0], str) else [tuple(pattern)]
    bars = []
    root_now = place(chord(symbols[0])[0], start, low, high)
    for i, sym in enumerate(symbols):
        pattern = patterns[i % len(patterns)]
        tones, own = chord(sym), chord_scale(sym)
        nxt = symbols[i + 1] if i + 1 < len(symbols) else (then or symbols[0])
        nroot = chord(nxt)[0]
        best = None
        for target in octaves(nroot):
            fixed = []
            for role in pattern[1:]:
                if role in ("3", "5"):
                    fixed.append(octaves(tones[1 if role == "3" else 2]))
                elif role == "7":
                    fixed.append(octaves(tones[3] if len(tones) > 3 else tones[0]))
                elif role in ("2", "4", "6"):
                    fixed.append(octaves(own[int(role) - 1]))
                elif role == "R":
                    fixed.append(octaves(tones[0]))
                elif role == "D":
                    fixed.append(octaves(above(nroot, 4, 7)))
                elif role in ("A", "A-", "A+"):
                    sides = {"A-": [-1], "A+": [1]}.get(role, [-1, 1])
                    fixed.append([from_midi(target.midi + d, prefer="flat" if d > 0 else "sharp") for d in sides
                                  if low <= target.midi + d <= high])
                elif role == "S":
                    steps = [Note(x.letter, x.acc, o) for x in own if x.pc != nroot.pc for o in range(0, 9)]
                    fixed.append([m for m in steps if low <= m.midi <= high and 1 <= abs(m.midi - target.midi) <= 2])
                else:
                    raise ValueError(f"unknown bass role {role!r}")
            for pick in itertools.product(*fixed):
                notes = [root_now] + list(pick)
                cost = _walk_cost([x.midi for x in notes] + [target.midi], low, high)
                if best is None or cost < best[0]:
                    best = (cost, notes, target)
        bars.append(list(zip(best[1], pattern)))
        root_now = best[2]
    return bars


def walk_problems(bars, symbols, then=None, low=BASS_LOW, high=BASS_HIGH):
    """What breaks the walking rules: beat 1 off the chord's root, a note on the bar's middle beat outside the chord,
    a bar's last note more than two half steps from the next bar's first unless it is that note's fifth, a leap of
    more than an octave, a note out of the bass's range."""
    found, prev = [], None
    for i, (bar, sym) in enumerate(zip(bars, symbols)):
        tones = {x.pc for x in chord(sym)}
        if bar[0][0].pc != chord(sym)[0].pc:
            found.append(f"bar {i + 1}: beat 1 is {bar[0][0].name()}, not the root of {sym}")
        if len(bar) == 4 and bar[2][0].pc not in tones:
            found.append(f"bar {i + 1}: beat 3 is {bar[2][0].name()}, not a note of {sym}")
        for n, _ in bar:
            if not low <= n.midi <= high:
                found.append(f"bar {i + 1}: {n.name()}{n.octave} is outside the bass's range")
            if prev is not None and abs(n.midi - prev) > 12:
                found.append(f"bar {i + 1}: a leap of {abs(n.midi - prev)} half steps")
            prev = n.midi
        nxt = bars[i + 1][0][0] if i + 1 < len(bars) else None
        if nxt is not None and len(bar) == 4:
            gap = abs(bar[3][0].midi - nxt.midi)
            fifth = (bar[3][0].pc - nxt.pc) % 12 == 7
            if gap > 2 and not fifth:
                found.append(f"bar {i + 1}: beat 4, {bar[3][0].name()}, does not lead to {nxt.name()}")
    return found


ROLE_NAMES = {0: "root", 1: "flat ninth", 2: "ninth", 3: "third", 4: "third", 5: "fourth", 6: "flat fifth",
              7: "fifth", 8: "flat sixth", 9: "sixth", 10: "seventh", 11: "major seventh"}


def note_role(n, symbol):
    """What a melody note is against a chord: a chord tone (root, third, fifth, seventh), a colour note of the
    chord's scale (ninth, fourth, sixth), a blue note (the minor third or flat fifth over a major-third chord, the
    flat seventh over a chord without one) or a note outside, with the half steps above the root."""
    tones = chord(symbol)
    root = tones[0]
    up = (n.pc - root.pc) % 12
    pcs = {x.pc for x in tones}
    major_third = (root.pc + 4) % 12 in pcs
    if n.pc in pcs:
        kind = "chord tone"
        name = {0: "root", 3: "third", 4: "third", 6: "fifth", 7: "fifth", 8: "fifth", 9: "seventh" if len(tones) > 3 and
                tones[3].pc == n.pc else "sixth", 10: "seventh", 11: "seventh", 2: "ninth", 5: "fourth", 1: "flat ninth"}[up]
    elif major_third and up in (3, 6):
        kind, name = "blue note", "blue third" if up == 3 else "blue fifth"
    elif up == 10 and major_third:
        kind, name = "blue note", "blue seventh"
    elif n.pc in {x.pc for x in chord_scale(symbol)}:
        kind, name = "scale note", ROLE_NAMES[up]
    else:
        kind, name = "outside", ROLE_NAMES[up]
    return kind, name


def parse_line(text):
    """'E4/1 G4/0.5 r/0.5 …' → [(Note or None, beats)]: a solo line, each note with its length in beats, r a rest."""
    out = []
    for tok in text.split():
        pitch, length = tok.split("/")
        # "1t" and "0.5t": a triplet, two thirds of the written length, three in the time of two
        beats = float(length[:-1]) * 2 / 3 if length.endswith("t") else float(length)
        out.append((None if pitch == "r" else note(pitch), beats))
    return out


def line_events(text, per_bar=4):
    """A line's notes with their start beat, bar (from 0) and beat in the bar (from 0)."""
    from fractions import Fraction
    pos, out = Fraction(0), []             # exact, so three triplets end on a whole beat
    for n, length in parse_line(text):
        if n is not None:
            out.append((n, float(pos), length, int(pos // per_bar), float(pos % per_bar)))
        pos += Fraction(length).limit_denominator(96)
    return out
