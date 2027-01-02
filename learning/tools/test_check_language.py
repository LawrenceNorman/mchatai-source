#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""A writer's way through the tools for a French and a Portuguese course, on the two-unit fixtures: checks 1 and 2,
every format, the audio inputs and the daily guide. No model is called.

    uv run learning/tools/test_check_language.py
"""
import contextlib
import copy
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import build_unit  # noqa: E402
import check_course  # noqa: E402
import check_language  # noqa: E402
import make_guide  # noqa: E402

FIXTURES = TOOLS / "fixtures"
PLANTED = {   # the fixture, a wrong form (check 2), an untaught word (check 1)
    "french": ("fr", "Je allé au café.", "J'ai un chien."),
    "portuguese": ("pt", "Um café em o copo.", "Um café com leite."),
}


def fixture(name):
    return check_course.load(str(FIXTURES / f"{name}-course.json"))


class WriterTests(unittest.TestCase):
    def test_checks_1_and_2_pass_on_the_fixtures(self):
        for name in PLANTED:
            course = fixture(name)
            knowledge = check_language.Knowledge(course)
            for unit in course["units"]:
                problems, _ = check_language.check_unit(knowledge, None, unit)
                self.assertEqual(problems, [], f"{name} {unit['id']}")

    def test_a_planted_wrong_form_and_untaught_word_are_refused_for_their_reason(self):
        for name, (code, form, word) in PLANTED.items():
            course = copy.deepcopy(fixture(name))
            course["units"][1]["sayIt"][0][code] = form
            course["units"][1]["story"]["sentences"][0][code] = word
            problems, _ = check_language.check_unit(check_language.Knowledge(course), None, course["units"][1])
            by_line = {}
            for number, where, _, message in problems:
                by_line.setdefault(where, []).append((number, message))
            self.assertIn(2, [n for n, _ in by_line["say it 1"]], f"{name}: {by_line}")
            self.assertIn(1, [n for n, _ in by_line["story 1"]], f"{name}: {by_line}")
        self.assertTrue(any("is written no" in m for _, _, _, m in problems), problems)

    def test_a_verb_form_opens_with_its_key(self):
        course = copy.deepcopy(fixture("french"))
        course["units"][1]["words"].append({"fr": "manger", "en": "to eat", "kind": "verb"})
        closed = check_language.Knowledge(course)
        self.assertEqual([n for n, _ in closed.problems("Tu manges ?", 1)], [1, 2])     # tu is not taught here
        course["units"][1]["grammar"] = ["present:regular-er"]
        self.assertEqual([n for n, _ in check_language.Knowledge(course).problems("Manges ?", 1)], [])
        course["units"][1]["grammar"] = ["past:je"]
        past = check_language.Knowledge(course)
        self.assertNotIn("past", str(past.problems("J'ai mangé.", 1)))
        self.assertIn("takes avoir", str(past.problems("Je suis mangé.", 1)))
        self.assertIn("for je only", str(past.problems("Tu as mangé.", 1)))

    def test_build_unit_makes_every_format_and_audio_inputs_that_obey_the_contract(self):
        for name, (code, _, _) in PLANTED.items():
            course = fixture(name)
            path = str(FIXTURES / f"{name}-course.json")
            with tempfile.TemporaryDirectory() as scratch:
                out = pathlib.Path(scratch)
                for unit in ("u00-sons", "u01-cafe"):
                    done = subprocess.run([sys.executable, str(TOOLS / "build_unit.py"), path, unit, "--out", scratch],
                                          capture_output=True, text=True)
                    self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                    for made in ("chapter.md", "quiz.json", "touchlanguage-persona.json"):
                        self.assertTrue((out / unit / made).exists(), made)
                chapter = (out / "u01-cafe" / "chapter.md").read_text()
                self.assertIn(f"| {'French' if code == 'fr' else 'Portuguese'} | English |", chapter)
                quiz = json.loads((out / "u01-cafe" / "quiz.json").read_text())
                keys = [q["correctAnswer"] for q in quiz["questions"] if q["tags"][-1] == "article"]
                self.assertTrue(keys)
                self.assertTrue(all(k.split()[0] in ("un", "une", "um", "uma") for k in keys), keys)
                persona = json.loads((out / "u01-cafe" / "touchlanguage-persona.json").read_text())
                self.assertEqual((persona["language"], persona["locale"], persona["region"]),
                                 (code, course["variety"], course["region"]))

                with contextlib.redirect_stdout(io.StringIO()):
                    config = json.loads(build_unit.audio_source(course, course["units"], out / "book").read_text())
                rows = json.loads((out / "book" / "source" / "translations.json").read_text())
                self.assertEqual((config["languages"], config["pattern"]), ([code, "en"], [code, "en", code]))
                self.assertEqual(config["source"]["language"], code)
                for row in rows:
                    self.assertTrue(row[code] and row["en"])
                    self.assertNotIn("spanish", row)
                for chapter_row in config["chapters"]:
                    self.assertTrue(chapter_row[code] and chapter_row["en"] and chapter_row["start"])
                for key in (code, f"{code}Part"):
                    self.assertRegex(config["headings"][key], r"^\w+ \{n\}\. \{title\}\.$")
                for kind in ("numbers", "parts"):
                    self.assertEqual(len(config["headings"][kind][code]), 40)
                for part in ("opening", "closing"):
                    self.assertTrue(config["credits"][part][code] and config["credits"][part]["en"])
                voices = config["tts"]["voices"]
                self.assertEqual(config["tts"]["envFile"], "/dev/null")
                self.assertIn(code, voices)
                self.assertIn("en", voices)
                for row in rows:
                    if "speaker" in row:
                        self.assertTrue(voices.get(f"{code}:{row['speaker']}") or voices[code])

    def test_the_guide_is_made_and_speaks_the_variety(self):
        for name, (code, _, _) in PLANTED.items():
            course = fixture(name)
            with tempfile.TemporaryDirectory() as scratch:
                for unit in course["units"]:
                    folder = pathlib.Path(scratch) / unit["id"]
                    folder.mkdir()
                    (folder / "chapter.md").write_text(build_unit.chapter_markdown(course, unit))
                    (folder / "quiz.json").write_text(json.dumps(build_unit.quiz_set(course, unit), ensure_ascii=False))
                    (folder / "touchlanguage-persona.json").write_text(json.dumps(build_unit.persona(course, unit)))
                guide, materials, program = make_guide.language_guide(course, pathlib.Path(scratch))
            self.assertEqual(guide["id"], name)
            self.assertTrue(guide["ideas"] and materials["materials"])
            said = {card["do"]["hear"]["lang"] for u in program["units"] for card in u["days"]
                    if card.get("do") and "hear" in card["do"]}
            self.assertEqual(said, {course["variety"]})

    def test_building_again_keeps_the_stamps_of_a_question_that_did_not_change(self):
        course = fixture("french")
        old = build_unit.quiz_set(course, course["units"][1])
        stamp = {"checks": ["derived_from_course", "french_checks", "blind_open_book"], "date": "2000-01-01",
                 "checker": check_language.CONFIG["blindReader"]["model"]}
        for q in old["questions"]:
            q["validation"] = dict(stamp)
        old["createdAt"] = "2000-01-01"
        new = build_unit.quiz_set(course, course["units"][1])
        new["questions"][0]["question"] += " (changed)"
        build_unit.keep_stamps(old, new)
        self.assertNotIn("validation", new["questions"][0])
        self.assertEqual(new["questions"][1]["validation"], stamp)
        self.assertNotEqual(new["createdAt"], "2000-01-01")


if __name__ == "__main__":
    unittest.main()
