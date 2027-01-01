import json
import pathlib
import re
import unittest

from extra import chance_better, practice_minutes

COURSE = pathlib.Path(__file__).resolve().parents[1] / "course"
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
PAUSE = re.compile(r"\*Wait (\d+) seconds?\.\*")


def script(path):
    """The guided script of a unit: (its words, its pauses in seconds, the minutes its heading promises), or None.
    It stands under `### The script: N minute(s)`, one `- ` line at a time, each pause written *Wait N seconds.*"""
    m = re.search(r"^### The script: (\w+) minutes?\n(.*?)(?=^#|^```|\Z)", path.read_text(), re.S | re.M)
    if not m:
        return None
    names = "zero one two three four five six seven eight nine ten eleven twelve".split()
    minutes = names.index(m.group(1)) if m.group(1) in names else int(m.group(1))
    lines = [l for l in m.group(2).splitlines() if l.startswith("- ")]
    said = " ".join(PAUSE.sub("", l[2:]) for l in lines)
    return len(WORD.findall(said)), sum(int(n) for l in lines for n in PAUSE.findall(l)), minutes, said


class Extra(unittest.TestCase):
    def test_practice_minutes(self):
        self.assertEqual(practice_minutes(150, 100, 210), 5.0)
        self.assertEqual(practice_minutes(0, 100, 60), 1.0)
        with self.assertRaises(ValueError):
            practice_minutes(10, 0, 10)

    def test_chance_better(self):
        self.assertEqual(chance_better(0), 50.0)
        self.assertEqual(chance_better(0.38), 60.6)   # unit 3 says about 61
        self.assertEqual(chance_better(0.22), 56.2)   # and about 56

    def test_every_script_lasts_what_it_says(self):
        """Words at 100 a minute, plus the pauses, come to the label; the chapter prints the same word count and the
        same pauses; and the script says he can stop."""
        for path in sorted(COURSE.glob("u*.md")):
            found = script(path)
            if found is None:
                continue
            words, pauses, minutes, said = found
            with self.subTest(unit=path.stem, words=words, pauses=pauses):
                self.assertEqual(practice_minutes(words, 100, pauses), minutes)
                self.assertIn(f"{words} ÷ 100", path.read_text())
                self.assertIn(f"{pauses} s", path.read_text())
                self.assertRegex(said, r"\bstop\b")


    def test_the_gate_catches_what_it_is_for(self):
        rules = json.loads((COURSE / "book.json").read_text())["x"]["gate"]

        def caught(line):
            return any(re.search(g["pattern"], line) and not (g.get("unless") and re.search(g["unless"], line)) for g in rules)

        for line in ("Hold your breath for four seconds.", "Take ten fast breaths.", "Do this in the bath.", "Try it while driving to work.",
                     "Now close your eyes.", "Push through the discomfort.", "Meditation cures anxiety.", "You can stop taking your medicine.",
                     "This is a step toward enlightenment."):
            self.assertTrue(caught(line), line)
        for line in ("Never hold your breath in this practice.", "Do not do this while driving.", "Close your eyes or leave them open.",
                     "You can stop at any time.", "It is not a treatment for anything."):
            self.assertFalse(caught(line), line)


if __name__ == "__main__":
    unittest.main()
