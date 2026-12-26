#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""Tests for check_spanish.py's blind-reader plumbing, with a stand-in reader: no model is called.

    uv run learning/tools/test_check_spanish.py
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_course  # noqa: E402
import check_spanish  # noqa: E402


class BlindReaderSceneTests(unittest.TestCase):
    """check_spanish.py's reader plumbing, with a stand-in reader: no model is called."""

    class Reader:
        """Disputes every line it is asked about; remembers what it was shown."""
        def __init__(self):
            self.asked = {}

        def judge(self, es, en=None, before=()):
            self.asked[es] = list(before)
            return False, {"verdict": "ok", "translation": "something else", "why": "stand-in"}

        describe = staticmethod(lambda answer: "disputed")

    @classmethod
    def setUpClass(cls):
        cls.cs = check_spanish
        cls.course = check_course.load("spanish-1")
        cls.unit = next(unit for unit in cls.course["units"] if unit["id"] == "u09-preguntas")
        cls.knowledge = check_spanish.Knowledge(cls.course)

    def test_a_story_line_carries_the_three_lines_before_it_and_a_say_it_line_none(self):
        lines = {where: before for where, _, _, _, _, before in self.cs.unit_lines(self.unit)}
        told = [line["es"] for line in self.unit["story"]["sentences"]]
        self.assertEqual(lines["story 1"], [])
        self.assertEqual(lines["story 5"], told[1:4])
        self.assertEqual(lines["say it 1"], [])
        first = self.unit["dialogue"][0]
        self.assertEqual(lines["dialogue 2"], [f"{first['speaker']}: {first['es']}"])

    def test_an_accepted_dispute_is_listed_not_counted_until_its_line_changes(self):
        line = self.unit["story"]["sentences"][4]
        accepted = {(line["es"], line["en"]): "a person looked"}
        problems, kept = self.cs.check_unit(self.knowledge, self.Reader(), self.unit, accepted)
        self.assertIn(line["es"], [es for _, es, _, _ in kept])
        self.assertNotIn(line["es"], [es for _, _, es, _ in problems])
        edited = {(line["es"], line["en"] + " (edited)"): "a person looked"}
        problems, kept = self.cs.check_unit(self.knowledge, self.Reader(), self.unit, edited)
        self.assertIn(line["es"], [es for _, _, es, _ in problems])


class ReaderRetryTests(unittest.TestCase):
    """_ask's retries, with a stand-in for the HTTP call: no model is called."""

    def ask(self, replies, retries):
        """Run _ask against scripted replies (an exception, or the reader's JSON text); return (answer, request bodies)."""
        import contextlib
        import io
        import json
        from unittest import mock
        sent = []

        def urlopen(request, timeout=None):
            sent.append(json.loads(request.data))
            reply = replies[len(sent) - 1]
            if isinstance(reply, Exception):
                raise reply
            return contextlib.closing(io.BytesIO(json.dumps({"message": {"content": reply}}).encode()))

        reader = {**check_spanish.CONFIG["blindReader"], "retries": retries}
        reader.pop("think", None)
        with mock.patch.dict(check_spanish.CONFIG, {"blindReader": reader}), \
                mock.patch.object(check_spanish.urllib.request, "urlopen", urlopen):
            return check_spanish._ask("a question", {}), sent

    def test_a_retry_changes_what_the_config_says_and_a_verdict_without_thinking_says_so(self):
        retries = [{"options": {"temperature": 0.3}}, {"think": False}]
        answer, sent = self.ask([TimeoutError("timed out"), "", '{"verdict": "ok"}'], retries)
        self.assertEqual(answer, {"verdict": "ok", "think": False})
        self.assertNotIn("think", sent[0])                       # the first try is the configured reader
        self.assertEqual(sent[1]["options"]["temperature"], 0.3)
        self.assertNotIn("think", sent[1])
        self.assertIs(sent[2]["think"], False)
        self.assertEqual(sent[2]["options"], sent[0]["options"])

    def test_a_first_try_answer_carries_no_mark_and_three_silences_say_why(self):
        answer, sent = self.ask(['{"verdict": "ok"}'], [{"think": False}, {"think": False}])
        self.assertEqual((answer, len(sent)), ({"verdict": "ok"}, 1))
        with self.assertRaises(check_spanish.ReaderSilent) as silent:
            self.ask([TimeoutError("timed out"), "", TimeoutError("timed out")], [{}, {}])
        self.assertEqual(str(silent.exception), "timed out, no usable answer, timed out")


if __name__ == "__main__":
    unittest.main()
