#!/usr/bin/env python3
"""Tests of the music theory and the pictures, against facts any music teacher would check.

    python3 -m unittest mchatai-source/learning/courses/music-1/tools/test_music.py
"""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import theory as t  # noqa: E402
import pictures as p  # noqa: E402

SONGS = pathlib.Path(__file__).resolve().parents[4] / "frameworks/loopstar/songbook/songs"


def names(notes):
    return " ".join(n.name(ascii=True) for n in notes)


class Scales(unittest.TestCase):
    def test_major(self):
        self.assertEqual(names(t.scale("C major")), "C D E F G A B")
        self.assertEqual(names(t.scale("G major")), "G A B C D E F#")
        self.assertEqual(names(t.scale("F major")), "F G A Bb C D E")
        self.assertEqual(names(t.scale("D major")), "D E F# G A B C#")
        self.assertEqual(names(t.scale("Bb major")), "Bb C D Eb F G A")
        self.assertEqual(names(t.scale("E major")), "E F# G# A B C# D#")
        self.assertEqual(names(t.scale("Db major")), "Db Eb F Gb Ab Bb C")

    def test_minor(self):
        self.assertEqual(names(t.scale("A minor")), "A B C D E F G")
        self.assertEqual(names(t.scale("E minor")), "E F# G A B C D")
        self.assertEqual(names(t.scale("D minor")), "D E F G A Bb C")
        self.assertEqual(names(t.scale("A harmonic minor")), "A B C D E F G#")

    def test_pentatonic(self):
        self.assertEqual(names(t.scale("C major pentatonic")), "C D E G A")
        self.assertEqual(names(t.scale("G major pentatonic")), "G A B D E")
        self.assertEqual(names(t.scale("A minor pentatonic")), "A C D E G")
        self.assertEqual(names(t.scale("E minor pentatonic")), "E G A B D")

    def test_steps(self):
        self.assertEqual(t.scale_steps("C major"), [2, 2, 1, 2, 2, 2, 1])
        self.assertEqual(t.scale_steps("A minor"), [2, 1, 2, 2, 1, 2, 2])
        self.assertEqual(t.scale_steps("C major pentatonic"), [2, 2, 3, 2, 3])

    def test_relatives_and_signatures(self):
        self.assertEqual(t.relative_minor("C").name(), "A")
        self.assertEqual(t.relative_minor("G").name(ascii=True), "E")
        self.assertEqual(t.relative_major("D").name(ascii=True), "F")
        sharps, flats = t.key_signature("D major")
        self.assertEqual(names(sharps), "F# C#")
        sharps, flats = t.key_signature("F major")
        self.assertEqual(names(flats), "Bb")


class Intervals(unittest.TestCase):
    def test_sizes_and_names(self):
        for low, high, size, name in [("C", "E", 4, "major third"), ("C", "Eb", 3, "minor third"),
                                      ("C", "G", 7, "perfect fifth"), ("D", "G", 5, "perfect fourth"),
                                      ("C", "F#", 6, "augmented fourth"), ("C", "Gb", 6, "diminished fifth"),
                                      ("E", "F", 1, "minor second"), ("C", "A", 9, "major sixth"),
                                      ("G", "F", 10, "minor seventh"), ("C", "B", 11, "major seventh"),
                                      ("C4", "C5", 12, "octave"), ("A", "C", 3, "minor third")]:
            self.assertEqual(t.semitones(low, high), size, (low, high))
            self.assertEqual(t.interval_name(low, high), name, (low, high))

    def test_above(self):
        self.assertEqual(t.above("C", 2, 4).name(), "E")
        self.assertEqual(t.above("A", 2, 3).name(), "C")
        self.assertEqual(str(t.above("D4", 3, 5)), "G4")
        self.assertEqual(str(t.above("B3", 1, 1)), "C4")


class Chords(unittest.TestCase):
    def test_spellings(self):
        self.assertEqual(names(t.chord("C")), "C E G")
        self.assertEqual(names(t.chord("Am")), "A C E")
        self.assertEqual(names(t.chord("D")), "D F# A")
        self.assertEqual(names(t.chord("F#m")), "F# A C#")
        self.assertEqual(names(t.chord("Bb")), "Bb D F")
        self.assertEqual(names(t.chord("Bdim")), "B D F")
        self.assertEqual(names(t.chord("G7")), "G B D F")
        self.assertEqual(names(t.chord("Cmaj7")), "C E G B")
        self.assertEqual(names(t.chord("Dm7")), "D F A C")
        self.assertEqual(names(t.chord("E7")), "E G# B D")
        self.assertEqual(names(t.chord("E5")), "E B")

    def test_diatonic(self):
        self.assertEqual([s for _, s in t.diatonic("C major")], ["C", "Dm", "Em", "F", "G", "Am", "Bdim"])
        self.assertEqual([n for n, _ in t.diatonic("C major")], ["I", "ii", "iii", "IV", "V", "vi", "vii°"])
        self.assertEqual([s for _, s in t.diatonic("A minor")], ["Am", "Bdim", "C", "Dm", "Em", "F", "G"])
        self.assertEqual([s for _, s in t.diatonic("C major", sevenths=True)][:5],
                         ["Cmaj7", "Dm7", "Em7", "Fmaj7", "G7"])

    def test_roman(self):
        self.assertEqual(t.roman("G major", "IV"), "C")
        self.assertEqual(t.roman("D major", "V"), "A")
        self.assertEqual(t.roman("A minor", "V"), "E")
        self.assertEqual(t.roman("A minor", "iv"), "Dm")
        self.assertEqual(t.roman("C major", "V7"), "G7")
        self.assertEqual(t.roman("C major", "ii7"), "Dm7")
        self.assertEqual(t.roman("A major", "I7"), "A7")


class Guitar(unittest.TestCase):
    def test_frets(self):
        self.assertEqual(str(t.fret_note(6, 0)), "E2")
        self.assertEqual(str(t.fret_note(6, 5)), "A2")
        self.assertEqual(str(t.fret_note(5, 3)), "C3")
        self.assertEqual(str(t.fret_note(2, 1)), "C4")
        self.assertEqual(str(t.fret_note(1, 12)), "E5")

    def test_every_shape_sounds_its_chord(self):
        for symbol in t.SHAPES:
            self.assertEqual(t.shape_problems(symbol), [], symbol)

    def test_a_wrong_shape_is_caught(self):
        self.assertTrue(t.shape_problems("C", "x32000"))      # leaves out the C on string 2
        self.assertTrue(t.shape_problems("Am", "x02220"))     # that is A major

    def test_first_position(self):
        self.assertEqual(t.first_position("C4"), (2, 1))
        self.assertEqual(t.first_position("E4"), (1, 0))
        self.assertEqual(t.first_position("B3"), (2, 0))
        self.assertEqual(t.first_position("C3"), (5, 3))


class SongBook(unittest.TestCase):
    def test_ode_to_joy(self):
        song = json.loads((SONGS / "ode-to-joy.json").read_text())
        tune = [n.name(ascii=True) for _, _, n in t.song_events(song, "theme-a")][:15]
        self.assertEqual(" ".join(tune), "E E F G G F E D C C D E E D D")

    def test_amazing_grace_pickup(self):
        song = json.loads((SONGS / "amazing-grace.json").read_text())
        intro = t.song_events(song, "intro")
        self.assertEqual(str(intro[-1][2]), "D4")


class Time(unittest.TestCase):
    def test_meters_and_tempo(self):
        self.assertEqual(t.meter_beats("4/4"), 4)
        self.assertEqual(t.meter_beats("3/4"), 3)
        self.assertEqual(t.meter_beats("6/8"), 3)
        self.assertEqual(t.seconds_per_beat(120), 0.5)
        self.assertEqual(t.fmt_number(0.75), "0.75")


class Pictures(unittest.TestCase):
    def test_rhythm_refuses_a_bar_that_does_not_add_up(self):
        with self.assertRaises(ValueError):
            p.rhythm("4/4", "q:C q:C h:C q:C")

    def test_chord_box_names_its_notes(self):
        box = p.chord_box("C")
        self.assertIn("C", box)
        self.assertIn("x32010", box)

    def test_keyboard_marks(self):
        kb = p.keyboard(["C4", "E4", "G4"])
        self.assertEqual(kb.count("*"), 3)


if __name__ == "__main__":
    unittest.main()
