#!/usr/bin/env python3
"""Tests for the History Writer's deterministic tools.

    python3 history/tools/test_tools.py        (or: python3 -m unittest discover history/tools)

Every gate is proven by a planted defect it must catch AND a clean chapter it must pass — a
gate that only ever passes, or only ever fails, proves nothing. The fixture project
(fixtures/demo-project) is fictional; each test works on a fresh temporary copy.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _hw  # noqa: E402
import checks  # noqa: E402
import cite  # noqa: E402
import gate  # noqa: E402
import products  # noqa: E402
import quiz  # noqa: E402
import quotes  # noqa: E402
import richness  # noqa: E402
import voice_lint  # noqa: E402

FIXTURE = os.path.join(_hw.HISTORY, "fixtures", "demo-project")


class Promotion(unittest.TestCase):
    """An episode's posts held to the episode's own words before they reach the author's post queue
    (promo.py, history/jobs/promo.md). The author, 2026-10-21: promote mChatAI through Pivotal
    Histories; he approves each row, and nothing here posts."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hw-promo-")
        self.work = os.path.join(self.tmp, "work")
        self.story = os.path.join(self.work, "stories", "alesia-52bc-2")
        os.makedirs(os.path.join(self.story, "podcast"))
        os.makedirs(os.path.join(self.story, "promo", "1"))
        os.makedirs(os.path.join(self.story, "video"))
        self.pics = os.path.join(self.tmp, "social")
        _hw.save_json(os.path.join(self.story, "podcast", "episodes.json"), {"episodes": [
            {"n": 1, "title": "Part 1 of 2: The Rampart", "lines": [
                {"text": "Caesar's men dug two ditches, each fifteen feet wide."},
                {"text": "He wrote that the rampart ran for eleven miles."},
                {"text": "\u201cThe enemy came at midnight,\u201d he wrote."}]},
            {"n": 2, "title": "Part 2 of 2", "lines": [{"text": "The end."}]}]})
        _hw.save_json(os.path.join(self.story, "project.json"), {"title": "The Siege of Alesia", "publishing": {
            "1": {"video": {"url": "https://youtu.be/AAA", "uploaded": "2026-10-21"},
                  "podcast": {"url": "https://mchatai.com/u/x/alesia-1/", "published": "2026-10-21"}}}})
        _hw.save_json(os.path.join(self.work, "client.json"), {
            "media": {"youtube": "https://www.youtube.com/@Channel"},
            "promo": {"queue": "Queue", "pictureFolder": self.pics, "filePrefix": "ph", "idPrefix": "PH",
                      "site": "https://example.com/book/",
                      "destinations": {"x": {"platform": "X", "destination": "brand", "limit": 280, "urlLength": 23,
                                             "mustSay": "mChatAI"},
                                       "bsky": {"platform": "Bluesky", "destination": "brand", "limit": 300}}}})
        with open(os.path.join(self.story, "promo", "1", "card-3.png"), "wb") as fh:
            fh.write(b"png")
        self.project = _hw.Project(self.story)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def posts(self, *posts):
        _hw.save_json(os.path.join(self.story, "promo", "posts-1.json"), {"episode": 1, "posts": list(posts)})

    def problems(self):
        import promo
        return [p for _, p in promo.check(self.project, 1)[1]]

    def good(self, **kw):
        post = {"to": "x", "copy": "Caesar's men dug two ditches, each fifteen feet wide, and a rampart eleven "
                                   "miles long. Part 1 of 2, made with mChatAI+: https://youtu.be/AAA?utm_source=x",
                "media": [{"file": "promo/1/card-3.png", "shows": "Alesia part 1: the ditches card"}]}
        post.update(kw)
        return post

    def test_a_post_in_the_episodes_own_words_is_clean(self):
        self.posts(self.good(), {"to": "bsky", "copy": "\u201cThe enemy came at midnight.\u201d "
                                                      "https://mchatai.com/u/x/alesia-1/"})
        self.assertEqual(self.problems(), [])

    def test_a_number_the_episode_never_says_is_refused(self):
        self.posts(self.good(copy="Twelve miles of rampart, made with mChatAI+. https://youtu.be/AAA"))
        self.assertTrue(any("12" in p and "never says" in p for p in self.problems()), self.problems())

    def test_a_number_counts_what_the_episode_counts(self):
        """Alesia part 3 says "a twenty-foot trench"; "twenty miles of works" passed on the number
        alone (2026-10-21)."""
        self.posts(self.good(copy="Fifteen miles of ditches, made with mChatAI+. https://youtu.be/AAA"))
        self.assertTrue(any("fifteen" in p.lower() or "15 mile" in p for p in self.problems()), self.problems())
        self.posts(self.good(copy="Two ditches, each fifteen feet wide. Made with mChatAI+. https://youtu.be/AAA"))
        self.assertEqual(self.problems(), [], "feet is the episode's foot")

    def test_a_quotation_must_be_the_episodes_words(self):
        self.posts(self.good(copy="\u201cThe enemy came at dawn.\u201d Made with mChatAI+."))
        self.assertTrue(any("not the episode's words" in p for p in self.problems()), self.problems())

    def test_a_link_must_be_one_of_its_own_addresses(self):
        self.posts(self.good(copy="Made with mChatAI+: https://example.org/elsewhere"))
        self.assertTrue(any("not this episode's" in p for p in self.problems()), self.problems())

    def test_a_url_counts_as_x_counts_it(self):
        import promo
        self.assertEqual(promo.x_length("ab https://youtu.be/" + "A" * 200, 23), 3 + 23)
        self.posts(self.good(copy="Made with mChatAI+. " + "word " * 60))
        self.assertTrue(any("X takes 280" in p for p in self.problems()))

    def test_every_picture_says_what_it_shows_and_the_account_says_its_line(self):
        self.posts(self.good(copy="Eleven miles. https://youtu.be/AAA", media=["promo/1/card-3.png", "promo/1/gone.png"]))
        ps = self.problems()
        self.assertTrue(any("must say" in p for p in ps))
        self.assertTrue(any("needs `shows`" in p for p in ps))
        self.assertTrue(any("not in the story folder" in p for p in ps))
        with open(os.path.join(self.story, "promo", "1", "big.png"), "wb") as fh:
            fh.write(b"0" * 5_000_001)
        self.posts(self.good(media=[{"file": "promo/1/big.png", "shows": "a card"}]))
        self.assertTrue(any("over what X takes" in p for p in self.problems()), "X refuses a picture over 5 MB")

    def test_a_clip_window_ends_where_a_line_ends(self):
        import promo
        beats = [{"lines": [0], "start": 0, "seconds": 20, "text": "a"},
                 {"lines": [1], "start": 20, "seconds": 8, "text": "b"},
                 {"lines": [1], "start": 28, "seconds": 9, "text": "b2"},
                 {"lines": [2], "start": 37, "seconds": 30, "text": "c"}]
        _hw.save_json(os.path.join(self.story, "video", "beats-1.json"), {"beats": beats})
        ws = promo.windows(self.project, 1, 30, 60)
        self.assertEqual([(s, e) for s, e, _ in ws], [(0, 37), (20, 67), (37, 67)],
                         "never 0-28 (line 1 goes on) and never from 28 (mid-line)")

    def test_queue_copies_indexes_and_never_rewrites_an_approved_row(self):
        import promo
        self.posts(self.good(), {"to": "bsky", "copy": "Eleven miles of rampart. https://youtu.be/AAA"})
        log = os.path.join(self.tmp, "calls.jsonl")
        shim = os.path.join(self.work, "mchatai")
        with open(shim, "w") as fh:
            fh.write("#!/usr/bin/env python3\nimport json,sys\n"
                     f"open({log!r},'a').write(sys.argv[2]+'\\n')\n"
                     "req=json.loads(sys.argv[2])\n"
                     "if req['verb']=='getRows':\n"
                     "    print(json.dumps({'ok':True,'result':{'rows':[{'ID':'PH-alesia-1-bsky','Approval':'Approved','Status':'Queued'}]}}))\n"
                     "else:\n    print(json.dumps({'ok':True,'result':{'appended':1}}))\n")
        os.chmod(shim, 0o755)
        import cite
        with mock.patch.object(cite, "find_shim", return_value=shim):
            self.assertEqual(promo.cmd_queue(self.project, 1), 0)
        calls = [json.loads(l) for l in read(log).splitlines()]
        append = next(c for c in calls if c["verb"] == "appendRows")
        self.assertEqual(append["args"]["matchOn"], "ID")
        self.assertIn("PH-alesia-1-x", append["args"]["csv"])
        self.assertNotIn("PH-alesia-1-bsky", append["args"]["csv"], "an approved row is the author's")
        self.assertIn(",Pending,", append["args"]["csv"])
        self.assertTrue(os.path.isfile(os.path.join(self.pics, "ph-alesia-1-card-3.png")))
        self.assertEqual(_hw.load_json(os.path.join(self.pics, "index.json"))["ph-alesia-1-card-3.png"],
                         "Alesia part 1: the ditches card")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class SuggestChanges(unittest.TestCase):
    """cite.py suggest: a pass's changes to an author-edited chapter, a paragraph at a time, each
    `find` the author's own words (2026-10-30)."""

    def test_changed_and_added_paragraphs(self):
        old = "A one.\n\nB two.\n\nC three."
        self.assertEqual(cite.paragraph_changes(old, "A one.\n\nB two, and a neighbour.\n\nNew.\n\nC three."),
                         [("B two.", "B two, and a neighbour.\n\nNew.")])

    def test_added_at_the_start_and_nothing_when_equal(self):
        old = "A one.\n\nB two."
        self.assertEqual(cite.paragraph_changes(old, "First.\n\n" + old), [("A one.", "First.\n\nA one.")])
        self.assertEqual(cite.paragraph_changes(old, old + "\n"), [])

    def test_a_run_of_changed_paragraphs_is_one_change_each(self):
        """The Archimedes smoothing pass (2026-12-04) changed five paragraphs in a row and the author was
        offered all five as one suggestion: nothing to accept without accepting the rest."""
        old = "A one.\n\nB two.\n\nC three.\n\nD four."
        self.assertEqual(cite.paragraph_changes(old, "A one.\n\nB too.\n\nC tree.\n\nD four."),
                         [("B two.", "B too."), ("C three.", "C tree.")])
        # a run that loses a paragraph cannot be paired, so it stays one change
        self.assertEqual(cite.paragraph_changes(old, "A one.\n\nB and C together.\n\nD four."),
                         [("B two.\n\nC three.", "B and C together.")])


class FixtureCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hw-test-")
        self.root = os.path.join(self.tmp, "project")
        shutil.copytree(FIXTURE, self.root)
        self.project = _hw.Project(self.root)
        # Chapter ceilings come from the plan, which needs the dossier's ceiling.
        self.assertEqual(richness.validate_plan(self.project, write=True), [])

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def rules(self, findings, hard_only=True):
        return {f["rule"] for f in findings if not hard_only or f["severity"] == "hard"}


class CleanChapter(FixtureCase):
    def test_clean_chapter_passes_every_gate(self):
        found = [f for f in gate.chapter_findings(self.project, 1) if f["severity"] == "hard"]
        self.assertEqual(found, [], f"chapter 1 is written to pass; got {found}")

    def test_gate_command_exit_codes(self):
        ok = subprocess.run([sys.executable, os.path.join(HERE, "gate.py"), "chapter", self.root, "1"],
                            capture_output=True, text=True)
        bad = subprocess.run([sys.executable, os.path.join(HERE, "gate.py"), "chapter", self.root, "2"],
                             capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stdout)
        self.assertEqual(bad.returncode, 1, bad.stdout)


class PlantedDefects(FixtureCase):
    """Chapter 2 carries one planted defect per gate."""

    def test_quote_gates(self):
        found = self.rules(quotes.claim_findings(self.project, 2))
        self.assertTrue({"source_clue_only", "quote_unverified", "source_unknown"} <= found, found)

    def test_facts_only_prose_is_not_copied(self):
        self.assertIn("verbatim_copy", self.rules(quotes.copy_findings(self.project, 2)))
        self.assertEqual(self.rules(quotes.copy_findings(self.project, 1)), set())

    def test_a_copy_with_other_punctuation_is_still_a_copy(self):
        # Sam Smith's chapter 3 copied 24 words of HistoryLink with commas where it had semicolons.
        src = ("His first proposals included a youth patrol for the police department; a study of hiring "
               "practices in every city department; and a fund for summer jobs in the Central District.")
        with open(self.project.path("sources", "s2.txt"), "a", encoding="utf-8") as fh:
            fh.write("\n\n" + src)
        rec = self.project.sources["s2"]
        self.assertEqual((rec.get("license") or "facts-only").lower(), "facts-only")
        ch = self.project.chapter(1)
        ch["text"] += ("\n\nHis first proposals included a youth patrol for the police department, a study of hiring "
                       "practices in every city department, and a fund for summer jobs in the Central District.")
        _hw.save_json(self.project.chapter_path(1), ch)
        self.assertIn("verbatim_copy", self.rules(quotes.copy_findings(self.project, 1)))

    def test_invented_dialogue_is_caught(self):
        self.assertIn("dialogue_unsourced", self.rules(voice_lint.chapter_findings(self.project, 2)))

    def test_punctuation_at_a_quotations_ends_is_not_a_misquote(self):
        ch = self.project.chapter(1)
        quote = "“I have bought the lot on Water Street and mean to build before the rains.”"
        for written, ok in (("“I have bought the lot on Water Street,” she wrote.", True),
                            ("“…mean to build before the rains.”", True),
                            ("“I have bought the lot on Front Street,” she wrote.", False)):
            ch2 = dict(ch, text=ch["text"].replace(quote, written))
            _hw.save_json(self.project.chapter_path(1), ch2)
            found = self.rules(voice_lint.chapter_findings(self.project, 1))
            self.assertEqual("dialogue_unsourced" not in found, ok, written)
        # A claim's evidence may end on a comma where the source has a full stop.
        ch["claims"][2]["evidence"] = "I have bought the lot on Water Street and mean to build before the rains,"
        _hw.save_json(self.project.chapter_path(1), ch)
        self.assertNotIn("quote_unverified", self.rules(quotes.claim_findings(self.project, 1)))

    def test_ocr_damage_in_a_quotation_is_a_note(self):
        import voice_lint as vl
        self.assertTrue(vl.OCR_DAMAGE.search("the editor, and Susie Revels Cayton. his as sociate"))
        self.assertTrue(vl.OCR_DAMAGE.search("printed in 1S96 by the company"))
        for clean in ("Mrs. Cayton spoke", "on the 4th of July", "in 1896, at 2 p.m.", "the B-17 plant"):
            self.assertFalse(vl.OCR_DAMAGE.search(clean), clean)

    def test_narrating_the_record_and_now_are_caught(self):
        found = self.rules(voice_lint.chapter_findings(self.project, 2))
        self.assertIn("impersonal_absence", found)
        self.assertIn("present_tense_now", found)

    def test_unsourced_number_is_caught(self):
        msgs = [f["message"] for f in checks.number_findings(self.project, 2)]
        self.assertTrue(any("'1905'" in m for m in msgs), msgs)
        self.assertFalse(any("'1901'" in m for m in msgs), "1901 is in a claim's evidence")

    def test_a_cited_sources_publication_year_counts_as_evidence(self):
        ch = self.project.chapter(1)
        ch["text"] += " Her letter was dated 1893."      # 1893 is in c2's evidence anyway
        ch["text"] += " The Gazette reported the vote in 1901."
        ch["claims"].append({"id": "c6", "text": "The Gazette reported the vote.", "source": "s1",
                             "evidence": "elected president of the Ladies' Library Association at its meeting", "kind": "fact"})
        _hw.save_json(self.project.chapter_path(1), ch)
        msgs = [f["message"] for f in checks.number_findings(self.project, 1)]
        self.assertFalse(any("'1901'" in m for m in msgs), "s1 is dated 1901-05-02 and is cited")

    def test_a_pdfs_page_furniture_and_cp1252_quotes_do_not_break_a_quote(self):
        # Sam Smith's oral history: "weren" + chr(0x92) + "t", and "PROLOGUE" mid-sentence at a page break.
        raw = ("They just weren" + chr(0x92) + "t allowed to vote,\n\n\fPROLOGUE\nthat was it. \f2\n\nCHAPTER 1\n\n"
               "Teachers were paid poorly. \fCHAPTER 1\nTHE SMITH ELEMENT\n\nI\n\nfreely admit I was spoiled.")
        clean = _hw.clean_source_text(raw)
        self.assertNotIn("PROLOGUE", clean)
        self.assertNotIn("CHAPTER", clean)
        self.assertIn("weren’t", clean)
        self.assertIn("i freely admit i was spoiled", _hw.norm(clean), "a drop cap is a word, not a heading")
        with open(self.project.path("sources", "s3.txt"), "a", encoding="utf-8") as fh:
            fh.write("\n\n" + raw)
        ch = self.project.chapter(1)
        ch["claims"].append({"id": "c9", "text": "They could not vote.", "source": "s3", "kind": "fact",
                             "evidence": "They just weren't allowed to vote, that was it."})
        _hw.save_json(self.project.chapter_path(1), ch)
        self.assertNotIn("quote_unverified", self.rules(quotes.claim_findings(self.project, 1)))

    def test_a_run_on_ocr_date_is_a_day_and_a_year(self):
        self.assertEqual(_hw.numbers("first issue May 19,1894, price 1,250 or 3,5 and 1,234.50"),
                         ["19", "1894", "1,250", "3", "5", "1,234.50"])
        ch = self.project.chapter(1)
        ch["text"] += " The first issue came out on May 19, 1894."
        ch["claims"].append({"id": "c8", "text": "The first issue came out on May 19, 1894.", "source": "s1",
                             "kind": "fact", "evidence": "the first issue appeared May 19,1894"})
        _hw.save_json(self.project.chapter_path(1), ch)
        msgs = [f["message"] for f in checks.number_findings(self.project, 1)]
        self.assertFalse(any("'19'" in m or "'1894'" in m for m in msgs), msgs)

    def test_numbers_in_words_are_numbers(self):
        self.assertEqual(_hw.spelled_numbers("at twenty-three, Forty years later, six, four hundred, the fourth"),
                         [("twenty-three", 23), ("Forty", 40), ("six", 6), ("four hundred", 400)])
        ch = self.project.chapter(1)
        ch["text"] += " Forty years later she wrote about it. She had nine boarders."
        _hw.save_json(self.project.chapter_path(1), ch)
        msgs = [f["message"] for f in checks.number_findings(self.project, 1)]
        self.assertTrue(any("'Forty' (40)" in m for m in msgs), msgs)
        self.assertTrue(any("'nine' (9)" in m for m in msgs), msgs)
        # Sourced by value: "eleven of the fourteen votes" in the evidence sources the prose's words.
        ch["text"] += " She won eleven of fourteen votes."
        ch["claims"].append({"id": "c7", "text": "She won eleven of fourteen votes.", "source": "s1", "kind": "fact",
                             "evidence": "receiving eleven of the fourteen votes cast"})
        _hw.save_json(self.project.chapter_path(1), ch)
        msgs = [f["message"] for f in checks.number_findings(self.project, 1)]
        self.assertFalse(any("'eleven'" in m or "'fourteen'" in m for m in msgs), msgs)

    def test_unshown_growth_is_caught(self):
        msgs = [f["message"] for f in checks.growth_findings(self.project, 2) if f["rule"] == "growth_unshown"]
        self.assertEqual(len(msgs), 1, msgs)
        self.assertIn("library founder", msgs[0])

    def test_correction_is_enforced(self):
        self.assertIn("correction_failed", self.rules(checks.correction_findings(self.project, 2)))
        self.assertEqual(self.rules(checks.correction_findings(self.project, 1)), set())


class Structure(FixtureCase):
    def test_era_share_cap(self):
        ch = self.project.chapter(1)
        ch["claims"].append({"id": "e1", "text": " ".join(["era"] * 60), "source": "s1",
                             "evidence": "The Association will open its reading room in the old bank building",
                             "kind": "era"})
        _hw.save_json(self.project.chapter_path(1), ch)
        self.assertIn("era_share", self.rules(voice_lint.chapter_findings(self.project, 1)))

    def test_ceiling_and_starved_floor(self):
        plan = self.project.plan
        plan["chapters"][0]["ceilingWords"] = 20
        _hw.save_json(self.project.path("plan.json"), plan)
        self.assertIn("over_ceiling", self.rules(voice_lint.chapter_findings(self.project, 1)))
        # A plan written before floors existed: the floor is a share of the ceiling.
        plan["chapters"][0]["ceilingWords"] = 1000
        plan["chapters"][0].pop("floorWords", None)
        _hw.save_json(self.project.path("plan.json"), plan)
        self.assertIn("starved", self.rules(voice_lint.chapter_findings(self.project, 1)))
        # The plan's own floor wins when it has one.
        plan["chapters"][0]["floorWords"] = 1
        _hw.save_json(self.project.path("plan.json"), plan)
        self.assertNotIn("starved", self.rules(voice_lint.chapter_findings(self.project, 1)))

    def test_a_shorter_target_lowers_the_floor_and_never_the_ceiling(self):
        story = self.project.dossier["computed"]["ceilingWords"]
        before = {c["n"]: (c["ceilingWords"], c["floorWords"]) for c in self.project.plan["chapters"]}
        plan = self.project.plan
        plan["targetWords"] = story // 3
        _hw.save_json(self.project.path("plan.json"), plan)
        self.assertEqual(richness.validate_plan(self.project, write=True), [])
        for c in self.project.plan["chapters"]:
            self.assertEqual(c["ceilingWords"], before[c["n"]][0], "the ceiling is earned by the dossier, not chosen")
            self.assertLess(c["floorWords"], before[c["n"]][1], "a shorter story owes less per chapter")

    def test_each_chapter_gets_its_share_of_the_target_and_a_note_when_well_past_it(self):
        import voice_lint
        plan = self.project.plan
        plan["targetWords"] = 120
        _hw.save_json(self.project.path("plan.json"), plan)
        richness.validate_plan(self.project, write=True)
        shares = [c.get("targetWords") for c in self.project.plan["chapters"]]
        self.assertTrue(all(shares) and abs(sum(shares) - 120) <= len(shares), shares)
        n = self.project.plan["chapters"][0]["n"]
        rules = {f["rule"]: f for f in voice_lint.chapter_findings(self.project, n)}
        words = len(self.project.chapter(n)["text"].split())
        if words > 1.3 * shares[0]:
            self.assertEqual(rules["over_target"]["severity"], "soft")
        plan["targetWords"] = None
        plan.pop("targetWords")
        _hw.save_json(self.project.path("plan.json"), plan)
        richness.validate_plan(self.project, write=True)
        self.assertFalse(any(c.get("targetWords") for c in self.project.plan["chapters"]), "no target, no share")

    def test_a_target_above_the_ceiling_is_refused(self):
        plan = self.project.plan
        plan["targetWords"] = self.project.dossier["computed"]["ceilingWords"] + 1
        _hw.save_json(self.project.path("plan.json"), plan)
        self.assertIn("target_over_ceiling", self.rules(richness.validate_plan(self.project, write=False)))

    def test_story_may_not_end_before_the_record(self):
        plan = self.project.plan
        plan["chapters"][1]["span"]["to"] = "1904"
        _hw.save_json(self.project.path("plan.json"), plan)
        found = self.rules(richness.validate_plan(self.project, write=False))
        self.assertIn("story_end_before_record", found)
        plan["endNote"] = "fixture: the story ends with the library vote"
        _hw.save_json(self.project.path("plan.json"), plan)
        self.assertNotIn("story_end_before_record", self.rules(richness.validate_plan(self.project, write=False)))

    def test_ledger_row_needs_verbatim_evidence(self):
        plan = self.project.plan
        plan["ledger"][0]["evidence"]["quote"] = "she ran a boarding house that cost a great deal of money"
        _hw.save_json(self.project.path("plan.json"), plan)
        self.assertIn("ledger_quote_unverified", self.rules(richness.validate_plan(self.project, write=False)))


class EraContext(FixtureCase):
    """voice §9 (2026-10-28): a few era facts the person's life touches, and none another story of
    the series already tells. Both are notes; era_share stays the hard cap."""

    FIRE = "The Great Harbor Fire of 1889 had burned the waterfront the year before she arrived."

    def setUp(self):
        super().setUp()
        import era
        self.era = era
        self.other = os.path.join(self.tmp, "other")
        shutil.copytree(FIXTURE, self.other)
        meta = _hw.load_json(os.path.join(self.other, "project.json"))
        meta["slug"] = "other-fixture"
        _hw.save_json(os.path.join(self.other, "project.json"), meta)
        other = _hw.Project(self.other)
        ch = other.chapter(1)
        ch["claims"].append({"id": "e1", "kind": "era", "source": "s1", "text": self.FIRE,
                             "evidence": "the Great Harbor Fire of 1889 burned the whole of the waterfront"})
        ch["claims"].append({"id": "e2", "kind": "era", "source": "s1",
                             "text": "Between 1889 and 1891 the Madison Street cable line was laid to the lake.",
                             "evidence": "the Madison Street cable line was laid between 1889 and 1891"})
        _hw.save_json(other.chapter_path(1), ch)

    def add_era(self, text, anchor=None, n=1):
        ch = self.project.chapter(n)
        ch["text"] += " " + text
        ch["claims"].append({"id": f"e{len(ch['claims'])}", "kind": "era", "source": "s1", "text": text,
                             "anchor": anchor or " ".join(text.split()[:5]), "evidence": text})
        _hw.save_json(self.project.chapter_path(n), ch)

    def era_rules(self, n=1):
        return [f for f in voice_lint.chapter_findings(self.project, n) if f["rule"].startswith("era_")]

    def test_told_lists_the_other_stories_era_facts_not_this_ones(self):
        rows = self.era.told(self.project)
        self.assertEqual({r["story"] for r in rows}, {"other-fixture"})
        self.assertIn(self.FIRE, [r["text"] for r in rows])

    def test_a_fact_another_story_tells_is_a_note(self):
        self.add_era("Harbor Town was rebuilding after the Great Harbor Fire of 1889 when she came.")
        found = self.era_rules()
        self.assertEqual([f["rule"] for f in found], ["era_repeat"])
        self.assertEqual(found[0]["severity"], "soft")
        self.assertIn("other-fixture, chapter 1", found[0]["message"])

    def test_a_different_fact_that_shares_a_year_is_not_a_repeat(self):
        # Measured on the Black Seattle book: two different cable lines, one year in common.
        self.add_era("A cable line up South Eleventh Street was built in 1891.")
        self.assertEqual(self.era_rules(), [])

    def test_more_than_a_few_era_sentences_is_a_note_not_a_failure(self):
        for k in range(5):
            self.add_era(f"In 190{k} the town council paved {k + 2} more blocks of Front Street.", f"the town council paved {k + 2}")
        found = self.era_rules()
        self.assertIn("era_nuggets", [f["rule"] for f in found])
        self.assertNotIn("era_nuggets", self.rules(voice_lint.chapter_findings(self.project, 1)))

    def test_a_domain_can_leave_era_sentences_uncounted(self):
        for k in range(5):
            self.add_era(f"In 190{k} the town council paved {k + 2} more blocks of Front Street.", f"the town council paved {k + 2}")
        t = dict(_hw.thresholds(self.project), eraSentencesMax=None)
        real = self.era.thresholds
        self.era.thresholds = lambda project=None: t
        try:
            self.assertNotIn("era_nuggets", [f["rule"] for f in self.era.chapter_findings(self.project, 1)])
        finally:
            self.era.thresholds = real


class Richness(FixtureCase):
    def test_counts_come_from_fetched_sources(self):
        computed, problems = richness.compute(self.project)
        c = computed["counts"]
        self.assertEqual(c["independentSources"], 3, "three publishers; the clue-only page never counts")
        self.assertEqual(c["datedEvents"], 6)
        self.assertEqual(c["lifeStages"], 5)
        self.assertEqual(c["ownWords"], 1)
        self.assertEqual(computed["mode"], "biography")
        self.assertIsNone(computed["tier"], "a few hundred words about her cannot carry even a portrait")

    def test_unfetched_source_does_not_count(self):
        os.remove(self.project.path("sources", "s2.txt"))
        computed, problems = richness.compute(self.project)
        self.assertEqual(computed["counts"]["independentSources"], 2)
        self.assertIn("source_missing", self.rules(problems))

    def test_a_reprint_is_not_a_second_source(self):
        # A newspaper reprinting the encyclopedia entry word for word is one source, not two.
        import shutil as _sh
        _sh.copy(self.project.path("sources", "s2.txt"), self.project.path("sources", "s5.txt"))
        rows = _hw.load_json(self.project.path("sources", "index.json"))
        rows.append({"id": "s5", "url": "https://example.invalid/reprint", "publisher": "Fixture Weekly",
                     "kind": "news", "license": "facts-only", "file": "sources/s5.txt"})
        _hw.save_json(self.project.path("sources", "index.json"), rows)
        computed, _ = richness.compute(self.project)
        self.assertEqual(computed["counts"]["independentSources"], 3, "the reprint must join its original")
        self.assertEqual(computed["sameContent"], [["s2", "s5"]])

    def test_different_articles_from_one_paper_all_count_as_words(self):
        # Two different pieces from the same publisher: one independent source, but both texts'
        # words about the subject count.
        rows = _hw.load_json(self.project.path("sources", "index.json"))
        base = richness.compute(self.project)[0]["counts"]
        with open(self.project.path("sources", "s6.txt"), "w") as fh:
            fh.write("Mrs. Edith Fixture spoke at the Harbor Town council in 1903 about the reading room, "
                     "and the council heard her out for an hour before it adjourned without a vote.")
        rows.append({"id": "s6", "url": "https://example.invalid/g2", "publisher": "Fixture Gazette",
                     "kind": "news", "license": "pd", "file": "sources/s6.txt", "date": "1903-01-01"})
        _hw.save_json(self.project.path("sources", "index.json"), rows)
        after = richness.compute(self.project)[0]["counts"]
        self.assertEqual(after["independentSources"], base["independentSources"], "same publisher, same independence")
        self.assertGreater(after["wordsAboutSubject"], base["wordsAboutSubject"], "a different article adds its words")

    def test_tier_and_mode_thresholds(self):
        t = _hw.thresholds()
        # Every tier's word floor must cover its own minimum length at the source ratio,
        # or a story could qualify for a tier whose minimum it cannot reach.
        for tier in t["tiers"]:
            self.assertGreaterEqual(t["sourceRatio"] * tier["requires"]["wordsAboutSubject"], tier["words"][0], tier["id"])
        self.assertEqual([x["id"] for x in t["tiers"]], ["A", "B", "C"], "tiers are checked in order")


class ThinChapters(FixtureCase):
    def test_many_short_chapters_are_noted(self):
        # Each chapter costs a writer and an auditor whatever its length (the tier-B stories, 2026-10-05).
        plan = _hw.load_json(self.project.path("plan.json"))
        plan["targetWords"] = 300
        _hw.save_json(self.project.path("plan.json"), plan)
        self.assertNotIn("chapters_thin", self.rules(richness.validate_plan(self.project, write=False), hard_only=False),
                         "two chapters are not 'many'")
        e = plan["chapters"][0]["events"] + plan["chapters"][1]["events"]
        plan["chapters"] = [dict(plan["chapters"][0], n=1, events=e[:2]), dict(plan["chapters"][0], n=2, events=e[2:4]),
                            dict(plan["chapters"][1], n=3, events=e[4:])]
        _hw.save_json(self.project.path("plan.json"), plan)
        self.assertIn("chapters_thin", self.rules(richness.validate_plan(self.project, write=False), hard_only=False))


class OwnWords(FixtureCase):
    """An own-words source counts whole only for the part that is theirs (2026-10-02: forty
    newspaper pages an editor ran were counted whole, ads and all)."""

    def test_span_rules(self):
        text = "Caption from the archive. I have bought the lot on Water Street. We shall see. Filed 1893."
        self.assertEqual(richness.own_words_count(text, "all"), len(text.split()))
        self.assertEqual(richness.own_words_count(text, {"from": "I have bought", "to": "We shall see."}), 11)
        self.assertIsNone(richness.own_words_count(text, {"from": "not in it", "to": "We shall see."}))
        self.assertIsNone(richness.own_words_count(text, None))

    def test_an_unmarked_own_words_source_counts_only_its_passages(self):
        marked = richness.compute(self.project)[0]["counts"]
        rows = _hw.load_json(self.project.path("sources", "index.json"))
        for r in rows:
            r.pop("ownWordsSpan", None)
        _hw.save_json(self.project.path("sources", "index.json"), rows)
        unmarked = richness.compute(self.project)[0]["counts"]
        self.assertEqual(unmarked["ownWords"], marked["ownWords"], "still her own words for the tally")
        self.assertLessEqual(unmarked["wordsAboutSubject"], marked["wordsAboutSubject"])

    def test_with_no_repeats_the_count_is_unchanged(self):
        aliases = ["Edith Fixture", "Mrs. Fixture"]
        for sid in [sid for sid in self.project.sources if self.project.source_text(sid)]:
            alone = richness.fresh_words(self.project, [sid], aliases)[sid]
            self.assertEqual(alone, richness.words_about(self.project.source_text(sid), aliases), sid)

    def test_repeated_passages_count_once(self):
        masthead = "THE FIXTURE GAZETTE published weekly by Edith Fixture, Editor, at Water Street, Harbor Town, rates one dollar a year"
        rows = _hw.load_json(self.project.path("sources", "index.json"))
        for i in (7, 8, 9):
            with open(self.project.path("sources", f"s{i}.txt"), "w") as fh:
                fh.write(masthead + " " + " ".join(f"issue{i}word{j}" for j in range(400)))
            rows.append({"id": f"s{i}", "publisher": "Fixture Gazette", "kind": "news", "license": "pd", "file": f"sources/s{i}.txt"})
        _hw.save_json(self.project.path("sources", "index.json"), rows)
        fresh = richness.fresh_words(self.project, ["s7", "s8", "s9"], ["Edith Fixture"])
        self.assertGreater(fresh["s7"], 0)
        self.assertEqual((fresh["s8"], fresh["s9"]), (0, 0), "the same masthead in every issue is one passage")


class EventEvidence(FixtureCase):
    """The dated-event count sets a story's length, so an event's quote is checked like a claim's."""

    def set_event(self, **fields):
        d = self.project.dossier
        d["events"][1].update(fields)          # e02, arrived in Harbor Town, sources s1 + s2
        _hw.save_json(self.project.path("dossier.json"), d)

    def test_a_verbatim_quote_counts_and_a_wrong_one_does_not(self):
        base = richness.compute(self.project)[0]["counts"]["datedEvents"]
        self.set_event(evidence="Mrs. Fixture came to Harbor Town from Ohio in 1890")
        computed, problems = richness.compute(self.project)
        self.assertEqual(computed["counts"]["datedEvents"], base)
        self.assertNotIn("event_unverified", self.rules(problems, hard_only=False))
        self.set_event(evidence="Mrs. Fixture came to Harbor Town from Kansas in the spring of 1890")
        computed, problems = richness.compute(self.project)
        self.assertEqual(computed["counts"]["datedEvents"], base - 1, "a quote no source holds does not count")
        self.assertIn("event_unverified", self.rules(problems, hard_only=False))
        self.assertEqual(len(computed["eventsNotCounted"]), 1)

    def test_required_evidence_stops_bare_events_counting(self):
        real = richness.thresholds
        try:
            richness.thresholds = lambda *a: dict(real(*a), eventEvidenceRequired=True)
            self.set_event(evidence="Mrs. Fixture came to Harbor Town from Ohio in 1890")
            computed, _ = richness.compute(self.project)
            self.assertEqual(computed["counts"]["datedEvents"], 1, "only the event with a checked quote counts")
        finally:
            richness.thresholds = real


class Reading(FixtureCase):
    """What a scout reads is what the tier counts (the read-economy fix, 2026-10-02)."""

    def test_count_is_the_union_of_the_mention_windows(self):
        text = " ".join(f"w{i}" for i in range(400))
        text = text.replace("w100", "Edith").replace("w140", "Edith").replace("w390", "Edith")
        toks, spans = richness.mention_spans(text, ["Edith"])
        self.assertEqual([(a, b) for a, b, _ in spans], [(25, 215), (315, 399)], "overlapping windows merge; the end clips")
        self.assertEqual(spans[0][2], 2, "the merged window holds two mentions")
        self.assertEqual(richness.words_about(text, ["Edith"]), (215 - 25 + 1) + (399 - 315 + 1))

    def run_mentions(self, *args):
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = richness.cmd_mentions(self.project, ["richness.py", "mentions", self.root, *args])
        return code, out.getvalue()

    def test_mentions_prints_windows_a_quote_can_be_taken_from(self):
        code, out = self.run_mentions()
        self.assertEqual(code, 0)
        passages = [line.split("] ", 1)[1] for line in out.splitlines() if line.startswith("[words ")]
        self.assertTrue(passages)
        corpus = " ".join(_hw.norm(self.project.source_text(sid)) for sid in self.project.sources
                          if self.project.source_text(sid))
        for p in passages:
            self.assertIn(_hw.norm(" ".join(p.split()[:12])), corpus, "a window is verbatim source text")

    def test_budget_holds_back_in_order_and_says_how_to_read_the_rest(self):
        code, out = self.run_mentions("--max-words", "1")
        self.assertEqual(code, 0)
        self.assertEqual(sum(1 for line in out.splitlines() if line.startswith("[words ")), 1, "one passage, then stop")
        self.assertIn("held back", out)
        self.assertIn("Read them by id", out)

    def test_terms_and_ids_narrow_the_reading(self):
        code, out = self.run_mentions("s1", "--terms", "reading room")
        self.assertEqual(code, 0)
        headers = [line for line in out.splitlines() if line.startswith("== ")]
        self.assertEqual(len(headers), 1, out)
        self.assertTrue(headers[0].startswith("== s1 "), headers[0])
        code, out = self.run_mentions("nope")
        self.assertEqual(code, 2, "an unknown source id is refused, not ignored")


class Citations(FixtureCase):
    """Notes and Sources rendered from the claims (voice.md v2, 2026-10-03)."""

    def test_sentences_respect_abbreviations_and_initials(self):
        p = "Mrs. Fixture spoke first. H. R. Fixture listened. Then they left for St. Louis."
        self.assertEqual([p[a:b] for a, b in cite.sentences(p)],
                         ["Mrs. Fixture spoke first.", "H. R. Fixture listened.", "Then they left for St. Louis."])

    def test_a_name_suffix_before_a_capital_ends_the_sentence(self):
        p = ("In 1903 their son was named Horace Jr. The family called him Horace Jr. until he left. "
             "The parade on Martin Luther King Jr. Day passed the house. It was built by the Puget Sound Co. Seattle grew.")
        self.assertEqual([p[a:b] for a, b in cite.sentences(p)],
                         ["In 1903 their son was named Horace Jr.", "The family called him Horace Jr. until he left.",
                          "The parade on Martin Luther King Jr. Day passed the house.",
                          "It was built by the Puget Sound Co.", "Seattle grew."])
        self.assertEqual(cite.key_phrase("Their son was named Horace Jr. The family called him that."),
                         "Their son was named Horace Jr")

    def test_notes_follow_their_sentences_and_runs_share_one(self):
        text, notes, problems = cite.chapter_notes(self.project, 1)
        self.assertEqual(problems, [])
        self.assertIn("in 1890.¹", text)
        self.assertIn("twenty boarders.²", text, "the letter and the mill both cite s3: one note after the run")
        self.assertNotIn("sister:²", text)
        self.assertIn("dollars.³", text)
        self.assertEqual(len(notes), 3)
        self.assertTrue(notes[1].startswith("2. ") and "Letter" in notes[1], notes)

    def test_stripping_the_notes_gives_back_the_gated_prose(self):
        landed, _ = cite.landed_text(self.project, 1)
        self.assertIn("\n\nNotes\n\n1. ", landed)
        flat = lambda t: " ".join(t.split())
        self.assertEqual(flat(cite.strip_notes(landed)), flat(self.project.chapter(1)["text"]))

    def test_an_anchor_must_name_exactly_one_sentence(self):
        ch = self.project.chapter(1)
        ch["claims"][0]["anchor"] = "a sentence that is not in the chapter at all"
        ch["claims"][1]["anchor"] = "Water Street"            # in two sentences
        _hw.save_json(self.project.chapter_path(1), ch)
        hard = [f["message"] for f in cite.anchor_findings(self.project, 1) if f["severity"] == "hard"]
        self.assertEqual(len(hard), 2, hard)
        self.assertIn("anchor_unresolved", self.rules(gate.chapter_findings(self.project, 1)))

    def test_a_missing_anchor_is_a_note_for_the_gate_and_a_refusal_for_the_book(self):
        ch = self.project.chapter(1)
        ch["claims"][0].pop("anchor")
        _hw.save_json(self.project.chapter_path(1), ch)
        self.assertIn("claim_unanchored", self.rules(cite.anchor_findings(self.project, 1), hard_only=False))
        self.assertNotIn("claim_unanchored", self.rules(cite.anchor_findings(self.project, 1)))
        self.assertIn("claim_unanchored", self.rules(cite.check_findings(self.project, [1])), "the book refuses it")

    def test_anchors_write_only_the_certain_ones(self):
        ch = self.project.chapter(1)
        for c in ch["claims"]:
            c.pop("anchor")
        _hw.save_json(self.project.chapter_path(1), ch)
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            cite.cmd_anchors(self.project, [1], write=True)
        sents = cite.flat_sentences(self.project.chapter(1)["text"])
        for c in self.project.chapter(1)["claims"]:
            if c.get("anchor"):
                self.assertEqual(len(cite.resolve(c["anchor"], sents)), 1, c["id"])

    def test_newspaper_pages_cite_the_page_a_reader_can_open(self):
        rec = {"id": "x", "title": "The Seattle Republican, 1905-12-22, page 1", "publisher": "The Seattle Republican",
               "kind": "primary", "date": "1905-12-22",
               "url": "https://tile.loc.gov/text-services/word-coordinates-service?segment=/service/ndnp/wa/batch_wa_alder_ver01/data/sn84025811/00211100515/1905122201/1266.xml&format=alto_xml&full_text=1"}
        paper, date, page, url = cite.newspaper_page(rec)
        self.assertEqual((paper, date, page), ("The Seattle Republican", "1905-12-22", 1))
        self.assertEqual(url, "https://chroniclingamerica.loc.gov/lccn/sn84025811/1905-12-22/ed-1/seq-1/")
        self.assertEqual(cite.short_cite(rec), "The Seattle Republican, 22 December 1905, p. 1")

    def test_notes_are_short_and_never_ambiguous(self):
        nom = {"title": "Cayton House Nomination, 518 14th Avenue East", "publisher": "City of Harbor Town",
               "cite": {"author": "Ann B. Fixture", "date": "2021-01-22"}, "url": "u"}
        self.assertEqual(cite.short_cite(nom), "Fixture, “Cayton House Nomination, 518 14th Avenue East”",
                         "an author's surname stands for the work; the Sources list has the rest")
        a = {"title": "Report", "publisher": "City", "date": "1990", "url": "u1"}
        b = {"title": "Report", "publisher": "City", "date": "2001", "url": "u2"}
        forms = cite.note_forms({"a": a, "b": b}, ["a", "b"])
        self.assertNotEqual(forms["a"], forms["b"], "two sources must never read the same in a note")

    def test_web_titles_lose_their_site_names(self):
        self.assertEqual(cite.clean_title("Cayton, Susie Sumner Revels | Encyclopedia.com", "Encyclopedia.com"),
                         "Cayton, Susie Sumner Revels")
        self.assertEqual(cite.clean_title('Susie Revels Cayton:\n  "The Part She Played"\n - \n Seattle Civil Rights and Labor History Project',
                                          "Seattle Civil Rights and Labor History Project"),
                         "Susie Revels Cayton: ‘The Part She Played’")

    def test_the_story_needs_an_introduction_and_it_has_a_length(self):
        self.assertIn("intro_missing", self.rules(gate.story_findings(self.project)))
        intro = dict(self.project.chapter(1), chapter=0, title="Introduction")
        _hw.save_json(self.project.chapter_path(0), intro)
        real = gate.thresholds
        try:
            gate.thresholds = lambda *a: dict(real(*a), introWords=[5, 20])
            self.assertIn("over_ceiling", self.rules(gate.intro_findings(self.project)))
            gate.thresholds = lambda *a: dict(real(*a), introWords=[5, 600])
            self.assertEqual(self.rules(gate.intro_findings(self.project)), set())
        finally:
            gate.thresholds = real
        self.assertNotIn("intro_missing", self.rules(gate.story_findings(self.project)))

    def test_the_book_lands_in_order_and_round_trips(self):
        import contextlib
        import io
        _hw.save_json(self.project.chapter_path(0), dict(self.project.chapter(1), chapter=0, title="Introduction"))
        ch2 = self.project.chapter(2)
        for c in ch2["claims"]:
            c["anchor"] = " ".join(cite.flat_sentences(ch2["text"])[0][2].split()[:6])
        _hw.save_json(self.project.chapter_path(2), ch2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_book(self.project), 1, "a claim citing a source that does not exist is refused")
        ch2["claims"] = [c for c in ch2["claims"] if c["source"] in self.project.sources]   # the planted defect
        _hw.save_json(self.project.chapter_path(2), ch2)
        with contextlib.redirect_stdout(io.StringIO()):
            code = cite.cmd_book(self.project)
        self.assertEqual(code, 0)
        m = _hw.load_json(self.project.path("book", "manifest.json"))
        self.assertEqual([c["n"] for c in m["chapters"]], [0, 1, 2])
        self.assertTrue(all(c["stripsToGatedText"] for c in m["chapters"]))
        with open(self.project.path("book", "sources.txt")) as fh:
            self.assertTrue(fh.read().startswith("Sources"))


class AppendixNotes(FixtureCase):
    """The default style since the author's second review (2026-10-03): clean chapters, one Notes
    appendix keyed by paragraph, numbered Sources, each source once."""

    def test_one_note_per_paragraph_with_unique_numbered_sources(self):
        notes = cite.notes_appendix(self.project, [1])
        lines = [l for l in notes.splitlines() if l.startswith("“")]
        self.assertEqual(len(lines), 2, "chapter 1 has two paragraphs, both cited")
        self.assertTrue(lines[0].startswith("“Edith Fixture came to Harbor Town from Ohio"), lines[0])
        nums = cite.source_numbers(self.project, [1])
        self.assertEqual(sorted(nums.values()), list(range(1, len(nums) + 1)), "numbered 1..n, no gaps")
        self.assertEqual(nums["s1"], 1, "numbered in the order the story first cites them")
        for line in lines:
            refs = [int(x) for x in line.split(": ")[1].rstrip(".").split(", ")]
            self.assertEqual(len(refs), len(set(refs)), "a source appears once in a note")

    def test_sources_list_each_source_once_with_its_link(self):
        text = cite.numbered_sources(self.project, [1])
        entries = [l for l in text.splitlines() if re.match(r"\d+\. ", l)]
        self.assertEqual(len(entries), len(cite.source_numbers(self.project, [1])))
        self.assertTrue(all("http" in e for e in entries), entries)

    def test_keys_end_on_a_word_that_carries_meaning(self):
        self.assertEqual(cite.key_phrase("In 1900 a second line appeared on the masthead of the paper."),
                         "In 1900 a second line appeared")
        self.assertEqual(cite.key_phrase('On 3 June 1900 her short story "Sally the Egg-Woman" appeared.'),
                         "On 3 June 1900 her short story", "a key never splits a quotation")
        self.assertEqual(cite.key_phrase('She published a piece called "Black Baby Dolls" warning of harm.'),
                         "She published a piece called ‘Black Baby Dolls’", "a whole quotation may stay")
        self.assertEqual(cite.key_phrase("In 1909 Booker T. Washington came to Seattle for the exposition."),
                         "In 1909 Booker T. Washington came to Seattle", "an initial is not a sentence end")

    def test_the_appendix_book_lands_clean_chapters(self):
        import contextlib
        import io
        self.assertEqual(cite.notes_style(), "appendix", "the default style")
        ch2 = self.project.chapter(2)                      # the planted-defect chapter, made citable
        ch2["claims"] = [c for c in ch2["claims"] if c["source"] in self.project.sources]
        for c in ch2["claims"]:
            c["anchor"] = " ".join(cite.flat_sentences(ch2["text"])[0][2].split()[:6])
        _hw.save_json(self.project.chapter_path(2), ch2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_book(self.project), 0)
        m = _hw.load_json(self.project.path("book", "manifest.json"))
        self.assertEqual([a["title"] for a in m["appendices"]], ["Notes", "Sources"])
        with open(self.project.path("book", "01.txt")) as fh:
            landed = fh.read()
        self.assertFalse(cite.MARK.search(landed), "no note numbers in the prose")
        # Clean: the gated prose exactly, under the book's title (the first page carries it).
        self.assertEqual(landed, cite.title_block(self.project) + "\n\n" + self.project.chapter(1)["text"])


class Pictures(FixtureCase):
    """Pictures gathered while researching (images.json, voice.md §14, 2026-10-03)."""

    def add_picture(self, **over):
        import images
        os.makedirs(self.project.path("images"), exist_ok=True)
        with open(self.project.path("images", "img1.description.txt"), "w") as fh:
            fh.write("The boarding house on Water Street in Harbor Town, photographed about 1895 by the Fixture studio.\n")
        rec = {"id": "img1", "title": "File:Fixture boarding house.jpg", "url": "https://upload.wikimedia.org/x/Fixture_(house).jpg",
               "pageUrl": "https://commons.wikimedia.org/wiki/File:Fixture_boarding_house.jpg", "license": "Public domain",
               "artist": "Fixture studio", "caption": "The boarding house on Water Street, about 1895",
               "evidence": "The boarding house on Water Street in Harbor Town, photographed about 1895",
               "evidenceSource": "description", "chapter": 1, "after": "That year she opened her boarding house"}
        rec.update(over)
        _hw.save_json(self.project.path("images", "index.json"), [rec])
        return images

    def test_searches_add_to_the_candidates_instead_of_replacing_them(self):
        import images
        images.merge_candidates(self.project, [{"title": "File:A.jpg", "allowed": True}])
        held = images.merge_candidates(self.project, [{"title": "File:B.jpg", "allowed": False},
                                                      {"title": "File:A.jpg", "allowed": True, "note": "newer"}])
        self.assertEqual([r["title"] for r in held], ["File:A.jpg", "File:B.jpg"])
        self.assertEqual(held[0].get("note"), "newer", "a title found again takes the newer record")

    def test_licences_a_paid_story_may_use(self):
        import images
        for ok in ("Public domain", "PD-US", "CC0", "CC BY 4.0", "CC BY-SA 4.0"):
            self.assertTrue(images.licence_verdict(ok)[0], ok)
        for bad in ("CC BY-NC-SA 4.0", "CC BY-ND 2.0", "CC BY-NC 3.0", "Fair use", "", "All rights reserved"):
            self.assertFalse(images.licence_verdict(bad)[0], bad)

    def test_a_placed_picture_is_checked_like_a_claim(self):
        images = self.add_picture()
        self.assertEqual([f["rule"] for f in images.image_findings(self.project) if f["severity"] == "hard"], [])
        self.add_picture(evidence="The boarding house on Water Street, photographed in 1902 by a stranger")
        self.assertIn("image_caption_unverified", {f["rule"] for f in images.image_findings(self.project)})
        self.add_picture(after="Water Street")      # in both paragraphs
        self.assertIn("image_unplaced", {f["rule"] for f in images.image_findings(self.project)})
        self.add_picture(license="CC BY-NC 4.0")
        self.assertIn("image_licence", {f["rule"] for f in images.image_findings(self.project)})
        self.add_picture(caption="A remarkable boarding house on Water Street")
        self.assertTrue(any(f["rule"].startswith("image_caption_") for f in images.image_findings(self.project)))

    def test_a_picture_from_a_host_the_reader_will_not_fetch_is_refused(self):
        # 2026-10-04: Commons began serving scaled copies from thumb.wikimedia.org, a host the
        # Read view did not list, and four of six pictures in the pilot showed as links.
        images = self.add_picture(url="https://thumb.wikimedia.org/wikipedia/commons/thumb/x/Fixture.jpg/1280px-Fixture.jpg")
        self.assertNotIn("image_host_unlisted", {f["rule"] for f in images.image_findings(self.project)})
        for url in ("https://example.org/house.jpg", "http://upload.wikimedia.org/x/Fixture.jpg"):
            self.add_picture(url=url)
            self.assertIn("image_host_unlisted", {f["rule"] for f in images.image_findings(self.project)}, url)

    def test_the_book_shows_the_picture_after_its_paragraph_and_still_round_trips(self):
        import contextlib
        import io
        self.add_picture()
        ch2 = self.project.chapter(2)
        ch2["claims"] = [c for c in ch2["claims"] if c["source"] in self.project.sources]
        for c in ch2["claims"]:
            c["anchor"] = " ".join(cite.flat_sentences(ch2["text"])[0][2].split()[:6])
        _hw.save_json(self.project.chapter_path(2), ch2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_book(self.project), 0)
        with open(self.project.path("book", "01.txt")) as fh:
            landed = fh.read()
        paras = landed.split("\n\n")
        self.assertTrue(paras[-1].startswith("![The boarding house on Water Street, about 1895. Fixture studio, Public domain.]("), paras[-1])
        self.assertIn("Fixture_%28house%29.jpg", paras[-1], "parentheses in the URL cannot end the Markdown link")
        self.assertEqual(" ".join(cite.strip_additions(landed).split()), " ".join(self.project.chapter(1)["text"].split()))
        with open(self.project.path("book", "sources.txt")) as fh:
            self.assertIn("\nPictures\n", fh.read())

    # Diagrams the author drew (images.py diagram, How AI Works, 2026-11-18): hosted in mChatAI's books folder.
    BOOKS = "https://storage.googleapis.com/mchatai-downloads/books/fixture/"
    AFTER = "That year she opened her boarding house"

    def place_diagram(self, url, caption="The boarding house and the mill on Water Street", alt="Two boxes joined by a line"):
        import contextlib
        import io
        import images
        with mock.patch.object(images, "head_size", return_value=(200, 48000, "image/png")) as head, \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                return images.cmd_diagram(self.project, url, 1, self.AFTER, caption, "Diagram by the author", alt)
            finally:
                self.head_calls = head.call_count

    def test_a_diagram_the_author_drew_is_placed_rendered_and_checked_clean(self):
        import images
        url = self.BOOKS + "fig-01.png"
        self.assertEqual(self.place_diagram(url), 0)
        self.assertEqual(self.head_calls, 1, "one HEAD request, nothing downloaded")
        rec = images.index(self.project)[0]
        self.assertEqual((rec["kind"], rec["id"], rec["alt"], rec["file"]), ("diagram", "img1", "Two boxes joined by a line", ""))
        self.assertEqual([f for f in images.image_findings(self.project) if f["severity"] == "hard"], [], "check is clean")
        self.assertEqual(images.credit_line(rec), "Diagram by the author")
        text, problems = cite.landed_text(self.project, 1, pictures=True)
        self.assertEqual(problems, [])
        paras = text.split("\n\n")
        at = next(i for i, p in enumerate(paras) if self.AFTER in p)
        self.assertEqual(paras[at + 1], f"![The boarding house and the mill on Water Street. Diagram by the author.]({url})")
        self.assertNotIn("![", cite.landed_text(self.project, 1)[0], "the picture lines only when asked")
        self.assertEqual(" ".join(cite.strip_additions(text).split()),
                         " ".join(cite.strip_additions(cite.landed_text(self.project, 1)[0]).split()),
                         "the pictures are all the render adds")
        self.assertEqual(self.place_diagram(url, caption="The boarding house on Water Street"), 0)
        self.assertEqual([(r["id"], r["caption"]) for r in images.index(self.project)],
                         [("img1", "The boarding house on Water Street")], "the same url again moves it and keeps its id")
        rec.update(creditOverride="")
        _hw.save_json(self.project.path("images", "index.json"), [rec])
        self.assertIn("image_uncredited", self.rules(images.image_findings(self.project)))

    def test_the_authors_diagrams_do_not_count_against_the_picture_cap(self):
        """A lesson's drawings are its working, not gathered pictures to pick the strongest of (the
        Archimedes lesson drew seven, 2026-12-04)."""
        import images
        for i in range(1, 6):
            self.assertEqual(self.place_diagram(self.BOOKS + f"fig-0{i}.png",
                                                caption=f"The boarding house and the mill on Water Street, step {i}"), 0)
        self.assertEqual(len(images.index(self.project)), 5)
        self.assertNotIn("too_many_images", [f["rule"] for f in images.image_findings(self.project)])

    def test_a_diagram_from_a_host_the_readers_will_not_fetch_is_refused(self):
        import images
        for url in ("https://storage.googleapis.com/someone-else/fig.png",      # the shared host, another bucket
                    "https://storage.googleapis.com/mchatai-downloads/booksX/fig.png",
                    "https://example.org/fig.png",
                    "http://storage.googleapis.com/mchatai-downloads/books/fig.png",
                    "https://storage.googleapis.com:8443/mchatai-downloads/books/fig.png",
                    "https://someone@storage.googleapis.com/mchatai-downloads/books/fig.png"):
            with self.assertRaises(images.Refused, msg=url):
                self.place_diagram(url)
            self.assertEqual(self.head_calls, 0, f"refused before any request: {url}")
        self.assertEqual(images.index(self.project), [])
        rules = images.reader_rules()
        self.assertTrue(images.host_allowed(self.BOOKS + "fig-01.png", rules))
        self.assertTrue(images.host_allowed("https://upload.wikimedia.org/wikipedia/commons/2/20/X.jpg", rules))
        self.assertFalse(images.host_allowed("https://storage.googleapis.com/mchatai-downloads/books/", ["storage.googleapis.com/mchatai-downloads/books"]),
                         "a folder entry must end in a slash")

    def test_a_diagram_path_that_climbs_out_of_the_folder_is_refused(self):
        import images
        for url in ("https://storage.googleapis.com/mchatai-downloads/books/../other/fig.png",
                    "https://storage.googleapis.com/mchatai-downloads/books/%2E%2E/other/fig.png",
                    "https://storage.googleapis.com/mchatai-downloads/books/%252e%252E/other/fig.png",
                    "https://storage.googleapis.com/mchatai-downloads/books/./fig.png",
                    "https://storage.googleapis.com/mchatai-downloads/books/x%5C..%5Cfig.png",
                    "https://storage.googleapis.com/mchatai-downloads/books/%zz.png"):
            with self.assertRaises(images.Refused, msg=url):
                self.place_diagram(url)
            self.assertEqual(self.head_calls, 0, url)
        self.assertEqual(images.index(self.project), [])

    def test_an_ordinal_in_a_landmark_name_matches_as_a_numeral_or_a_word(self):
        # The pack files it as "1st African Methodist Episcopal Church"; the second story wrote it out.
        name = r"[\s\-–]+".join(cite.word_pattern(w) for w in "1st African Methodist Episcopal Church".split())
        rx = re.compile(r"\b(?:" + name + r")(?![\w-])", re.I)
        self.assertTrue(rx.search("It became First African Methodist Episcopal Church, the oldest"))
        self.assertTrue(rx.search("the 1st African Methodist Episcopal Church"))
        addr = re.compile(r"\b(?:" + cite.address_pattern("1522 14th Ave") + r")(?![\w-])", re.I)
        self.assertTrue(addr.search("the parsonage at 1522 Fourteenth Avenue"))
        self.assertFalse(addr.search("at 1522 15th Ave"))
        self.assertEqual([cite.ordinal_word(n) for n in (1, 12, 21, 40)], ["first", "twelfth", "twenty-first", "fortieth"])

    def test_the_book_names_a_landmark_the_way_its_prose_does(self):
        place = {"id": "SL-0094", "name": "1st African Methodist Episcopal Church", "address": "1522 14th Ave"}
        self.assertEqual(cite.name_as_written(place, "First African Methodist Episcopal Church"),
                         "First African Methodist Episcopal Church")
        self.assertEqual(cite.name_as_written(place, "1522 Fourteenth Avenue"), place["name"],
                         "an address mention keeps the pack's name")

    def test_landmark_addresses_match_their_spellings_and_link_once(self):
        rx = re.compile(r"\b(?:" + cite.address_pattern("518 14th Ave E") + r")(?![\w-])", re.I)
        for spelled in ("518 14th Avenue East", "518 14th Ave. E.", "518 14th Ave E"):
            self.assertTrue(rx.search(f"the house at {spelled}, sold"), spelled)
        self.assertFalse(rx.search("the house at 5180 14th Avenue East"))
        self.assertIsNone(cite.address_pattern("Volunteer Park"), "only street addresses")
        place = {"id": "FX-1", "name": "Fixture House", "address": "518 14th Ave E"}
        pats = [("FX-1", place, rx)]
        used = {}
        out = cite.link_landmarks("At 518 14th Avenue East she lived. 518 14th Avenue East again.", used, pats)
        self.assertEqual(out.count("](https://mchatai.com/seattle-landmarks/#/l/FX-1)"), 1, "first mention only")
        self.assertIn("FX-1", used)



class ParagraphOpenings(unittest.TestCase):
    """A paragraph opens with the person's name, never a pronoun (Lawrence, 2026-10-06: after Isaac
    Stevens's paragraph and portrait, "He came to Seattle" read as Stevens)."""

    def rules(self, text):
        return [f["rule"] for f in voice_lint.phrase_findings(text) if f["rule"] == "pronoun_opens_paragraph"]

    def test_a_paragraph_opening_on_a_pronoun_is_caught(self):
        self.assertEqual(len(self.rules("Stevens urged him to settle.\n\nHe came to Seattle in 1859.\n\n"
                                        "His restaurant was called Our House.\n\nShe taught for nine years.")), 3)

    def test_a_named_opening_and_a_pronoun_inside_pass(self):
        self.assertEqual(self.rules("Grose came to Seattle in 1859, and he found work as a cook.\n\n"
                                    "Seattle was then a village of 300 people. \"He was kind,\" Moran wrote."), [])


class OneNameRule(unittest.TestCase):
    """The subject goes by their surname, a woman exactly as a man (Lawrence, 2026-10-06: Susie
    Revels Cayton's book called her "Susie")."""

    def test_the_first_name_alone_is_noted_and_the_full_name_and_quotes_are_not(self):
        text = ('Susie wrote short stories. Susie Revels Cayton edited the paper. Cayton taught. '
                '"Susie," her mother said. Susie\'s house stood on Fourteenth Avenue.')
        found = voice_lint.first_name_findings(text, "Susie Sumner Revels Cayton")
        self.assertEqual(len(found), 2)
        self.assertTrue(all(f["severity"] == "soft" for f in found))

    def test_a_one_word_subject_has_no_first_name_to_check(self):
        self.assertEqual(voice_lint.first_name_findings("York went west.", "York"), [])


class PictureCredits(unittest.TestCase):
    """A caption credits the artist once, and leaves an unknown one out (2026-10-05: six captions
    read "Unknown author Unknown author, Public domain.")."""

    def test_an_unknown_author_is_left_out_however_it_is_repeated(self):
        import images
        for who in ("Unknown author Unknown author", "Unknown author", "unknown", "Unknown photographer"):
            self.assertEqual(images.credit_line({"artist": who, "license": "Public domain"}), "Public domain", who)

    def test_an_unknown_author_beside_a_real_credit_leaves_the_real_one(self):
        import images
        self.assertEqual(images.credit_line({"artist": "Unknown author Unknown author , reprinted by Asahel Curtis",
                                             "license": "Public domain"}),
                         "Reprinted by Asahel Curtis, Public domain")

    def test_a_name_said_twice_is_said_once(self):
        import images
        self.assertEqual(images.credit_line({"artist": "Joe Mabel Joe Mabel", "license": "CC BY-SA 4.0"}),
                         "Joe Mabel, CC BY-SA 4.0")
        self.assertEqual(images.credit_line({"artist": "A. Roe Anderson", "license": "Public domain"}),
                         "A. Roe Anderson, Public domain")


class CatalogueCredits(unittest.TestCase):
    """Picture credits carry a library catalogue's punctuation in from Commons (Hampton Roads'
    editor, 2026-10-19)."""

    def test_catalogue_punctuation_is_cleaned(self):
        import images
        self.assertEqual(images.credit_name("Robert Underwood Johnson and Clarence Clough Buel (Book authors).,"),
                         "Robert Underwood Johnson and Clarence Clough Buel")
        self.assertEqual(images.credit_name("From Harper's weekly : a journal of civilization. (New York : Harper' s Weekly Co.,,"),
                         "From Harper's weekly: a journal of civilization. New York: Harper's Weekly Co.")

    def test_a_clean_credit_is_unchanged(self):
        import images
        for name in ("Joe Mabel", "Mathew Brady (1822-1896)", "Harper's Weekly Co.", "Asahel Curtis"):
            self.assertEqual(images.credit_name(name), name)


class PictureRemoval(FixtureCase):
    def test_a_placed_picture_comes_out_whole(self):
        os.makedirs(self.project.path("images"), exist_ok=True)
        for name, data in (("img1.jpg", b"jpg"), ("img1.description.txt", b"desc")):
            with open(self.project.path("images", name), "wb") as fh:
                fh.write(data)
        _hw.save_json(self.project.path("images", "index.json"),
                      [{"id": "img1", "title": "File:X.jpg", "file": "images/img1.jpg", "chapter": 1},
                       {"id": "img2", "title": "File:Y.jpg", "file": "", "chapter": 2}])
        import contextlib
        import io
        import images
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(images.cmd_remove(self.project, "img1"), 0)
            self.assertEqual(images.cmd_remove(self.project, "img9"), 2)
        self.assertEqual([r["id"] for r in images.index(self.project)], ["img2"])
        self.assertFalse(os.path.exists(self.project.path("images", "img1.jpg")))
        self.assertFalse(os.path.exists(self.project.path("images", "img1.description.txt")))


class Maps(FixtureCase):
    """A small street map for each landmark a story names, linked to its page (maps.py, 2026-10-04)."""

    def setUp(self):
        super().setUp()
        import maps
        self.maps = maps
        self.place = {"id": "FX-1", "name": "Fixture Boarding House", "address": "12 Water St",
                      "neighborhood": "Harbor Town", "lat": 47.6237, "lon": -122.3143}
        rx = re.compile(r"\bWater Street(?![\w-])", re.I)
        self.real = (cite.landmark_patterns, maps.places)
        cite.landmark_patterns = lambda: [("FX-1", self.place, rx)]
        maps.places = lambda: {"FX-1": self.place}

        def enc(pts):                      # [(lat, lon)] in the page's delta encoding
            la, lo = round(pts[0][0] * 1e5), round(pts[0][1] * 1e5)
            g = [la, lo]
            for lat, lon in pts[1:]:
                a, b = round(lat * 1e5), round(lon * 1e5)
                g += [a - la, b - lo]
                la, lo = a, b
            return g
        geo = {"b": [], "hoods": [],
               "streets": [{"c": 1, "n": "Water Street", "g": enc([(47.6237, -122.330), (47.6237, -122.300)])},
                           {"c": 2, "n": "Fourteenth Avenue", "g": enc([(47.615, -122.3143), (47.632, -122.3143)])}],
               "water": [{"c": 0, "g": enc([(47.619, -122.325), (47.619, -122.320), (47.617, -122.320), (47.617, -122.325)])}]}
        self.basemap = os.path.join(self.tmp, "geo.json")
        _hw.save_json(self.basemap, geo)

    def tearDown(self):
        cite.landmark_patterns, self.maps.places = self.real
        super().tearDown()

    def render(self):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.maps.cmd_render(self.project, [], self.basemap), 0)

    def test_a_named_landmark_gets_a_map_that_carries_its_credit(self):
        import xml.dom.minidom
        self.render()
        rows = self.maps.index(self.project)
        self.assertEqual([r["id"] for r in rows], ["FX-1"])
        self.assertEqual(rows[0]["url"], "https://mchatai.com/seattle-landmarks/#/l/FX-1")
        with open(self.project.path(rows[0]["file"])) as fh:
            svg = fh.read()
        xml.dom.minidom.parseString(svg)                 # well formed, so AppKit and browsers draw it
        self.assertIn('width="640" height="240"', svg)
        self.assertIn("© OpenStreetMap contributors", svg, "the basemap's licence travels with the map")
        self.assertIn(">Water Street</text>", svg, "streets are named as on the landmark's page")
        self.assertIn('r="12"', svg, "the ring that marks the place")

    def test_the_book_puts_the_map_after_the_paragraph_that_first_names_the_place(self):
        import contextlib
        import io
        self.render()
        ch2 = self.project.chapter(2)
        ch2["claims"] = [c for c in ch2["claims"] if c["source"] in self.project.sources]
        for c in ch2["claims"]:
            c["anchor"] = " ".join(cite.flat_sentences(ch2["text"])[0][2].split()[:6])
        _hw.save_json(self.project.chapter_path(2), ch2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_book(self.project), 0)
        with open(self.project.path("book", "01.txt")) as fh:
            landed = fh.read()
        paras = cite.TITLE_BLOCK.sub("", landed).split("\n\n")     # the first page also carries the title
        self.assertTrue(paras[1].startswith("[![Fixture Boarding House, 12 Water St, Harbor Town. "
                                            "Click the map for its page in Seattle Landmarks."), paras[1])
        self.assertIn("](file://", paras[1])
        self.assertTrue(paras[1].endswith("](https://mchatai.com/seattle-landmarks/#/l/FX-1)"), paras[1])
        self.assertEqual(landed.count("[!["), 1, "one map per landmark, however often it is named")
        with open(self.project.path("book", "02.txt")) as fh:
            self.assertNotIn("[![", fh.read(), "the map goes where the place is written about")
        self.assertEqual(" ".join(cite.strip_additions(landed).split()), " ".join(self.project.chapter(1)["text"].split()))
        with open(self.project.path("book", "sources.txt")) as fh:
            self.assertIn("Maps: Streets and water © OpenStreetMap contributors (ODbL), from the basemap of Seattle Landmarks.", fh.read())
        self.assertEqual(_hw.load_json(self.project.path("book", "manifest.json"))["maps"], ["FX-1"])

    def test_an_address_names_a_landmark_only_beside_its_name(self):
        # Horace Cayton's 1917 cafeteria at 815 Second Avenue is not the bank built there later.
        place = {"id": "FX-2", "name": "Harbor Savings Bank", "address": "815 2nd Ave"}
        m = cite.LandmarkMatcher(place, None, cite.address_pattern(place["address"]))
        text = ("In 1917 he sued the owner of the cafeteria at 815 Second Avenue.\n\n"
                "Years later Harbor Savings put up its bank at 815 2nd Avenue.")
        self.assertEqual([h.group(0) for h in m.finditer(text)], ["815 2nd Avenue"])
        self.assertEqual([h.group(0) for h in m.unconfirmed(text)], ["815 Second Avenue"])
        named = cite.LandmarkMatcher(place, r"Harbor\s+Savings\s+Bank", cite.address_pattern(place["address"]))
        self.assertTrue(named.search("He kept his money in the Harbor Savings Bank."), "a name needs no help")
        cite.landmark_patterns = lambda: [("FX-2", place, m)]
        ch = self.project.chapter(1)
        ch["text"] += "\n\nIn 1917 she ate at the cafeteria at 815 Second Avenue."
        _hw.save_json(self.project.chapter_path(1), ch)
        self.assertIn("landmark_address_unconfirmed", self.rules(cite.check_findings(self.project, [1]), hard_only=False))
        self.assertNotIn("](https://", cite.link_landmarks(ch["text"].split("\n\n")[-1], {}, cite.landmark_patterns()))

    def test_a_landmark_name_keeps_its_capitals(self):
        # Seattle has a landmark called "Black Property"; William Grose was "the first Black property owner".
        place = {"id": "FX-3", "name": "Black Property", "address": "1319 12th Ave S"}
        m = cite.LandmarkMatcher(place, r"[\s\-–]+".join(cite.cased_word_pattern(w) for w in place["name"].split()),
                                 cite.address_pattern(place["address"]))
        self.assertIsNone(m.search("Grose was the first Black property owner in the district."))
        self.assertTrue(m.search("They restored the Black Property in 1990."))
        self.assertTrue(m.search("It stands at 1319 12th avenue south, near the Black family's garden."))

    def test_a_full_render_drops_maps_the_story_no_longer_names(self):
        self.render()
        drawn = self.project.path(self.maps.index(self.project)[0]["file"])
        self.assertTrue(os.path.exists(drawn))
        for n in cite.book_numbers(self.project):
            ch = self.project.chapter(n)
            if ch:
                ch["text"] = ch["text"].replace("Water Street", "the waterfront")
                _hw.save_json(self.project.chapter_path(n), ch)
        self.render()
        self.assertEqual(self.maps.index(self.project), [])
        self.assertFalse(os.path.exists(drawn))



class TitleBlock(FixtureCase):
    """The book names who it is about before anything else (2026-10-04: "in the introduction there
    is no title in it so it takes a little bit to understand who we are talking about")."""

    def book(self):
        import contextlib
        import io
        ch2 = self.project.chapter(2)
        ch2["claims"] = [c for c in ch2["claims"] if c["source"] in self.project.sources]
        for c in ch2["claims"]:
            c["anchor"] = " ".join(cite.flat_sentences(ch2["text"])[0][2].split()[:6])
        _hw.save_json(self.project.chapter_path(2), ch2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_book(self.project), 0)
        return [open(self.project.path("book", f"{n:02d}.txt")).read() for n in (1, 2)]

    def test_the_first_page_opens_with_the_name_and_years(self):
        first, second = self.book()
        # The fixture's series is not in series.json, so the line carries the years alone.
        self.assertTrue(first.startswith("# Edith Fixture\n\n*1870–1934*\n\n"), first[:80])
        self.assertFalse(second.startswith("#"), "only the first page carries the title")
        self.assertEqual(" ".join(cite.strip_additions(first).split()), " ".join(self.project.chapter(1)["text"].split()),
                         "the title is apparatus: the landed page still strips back to the gated prose")
        self.assertEqual(_hw.load_json(self.project.path("book", "manifest.json"))["title"], "Edith Fixture")

    def test_the_series_is_named_when_series_json_knows_it(self):
        meta = _hw.load_json(self.project.path("project.json"))
        meta["series"] = "black-seattle"
        _hw.save_json(self.project.path("project.json"), meta)
        self.assertEqual(cite.title_block(self.project), "# Edith Fixture\n\n*1870–1934 · Black Seattle*")



class BookEditor(FixtureCase):
    """The book read once as a whole, and a fresh reader's suggestions gated before the author sees
    them (editor.py, 2026-10-04: "an overall editor … to look at consistency and overall flow and tone")."""

    def land_book(self):
        import contextlib
        import io
        ch2 = self.project.chapter(2)
        ch2["claims"] = [c for c in ch2["claims"] if c["source"] in self.project.sources]
        for c in ch2["claims"]:
            c["anchor"] = " ".join(cite.flat_sentences(ch2["text"])[0][2].split()[:6])
        _hw.save_json(self.project.chapter_path(2), ch2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_book(self.project), 0)

    def add_to_chapter_2(self, sentence):
        ch2 = self.project.chapter(2)
        ch2["text"] += " " + sentence
        _hw.save_json(self.project.chapter_path(2), ch2)

    def test_what_a_reader_meets_twice_and_numbers_that_conflict(self):
        import editor
        self.add_to_chapter_2("Edith Fixture came to Harbor Town from Ohio in 1891.")
        found = {f["rule"]: f for f in editor.check_findings(self.project)}
        self.assertIn("edith fixture came to harbor town from ohio in", found["told_twice"]["message"])
        self.assertIn("A reader meets them one after the other", found["told_twice"]["message"])
        self.assertIn("(1890 against 1891)", found["numbers_disagree"]["message"])

    def test_one_more_detail_is_not_a_disagreement(self):
        import editor
        self.add_to_chapter_2("In 1890, aged 24, Edith Fixture came to Harbor Town from Ohio.")
        self.assertNotIn("numbers_disagree", {f["rule"] for f in editor.check_findings(self.project)})

    def test_a_specific_the_chapters_own_evidence_quotes_is_not_new(self):
        import contextlib
        import io
        import editor
        self.land_book()
        ch1 = self.project.chapter(1)
        ch1["claims"][0]["evidence"] = ch1["claims"][0].get("evidence", "") + " the lot at 12 Water Street"
        _hw.save_json(self.project.chapter_path(1), ch1)
        self.assertEqual(editor.new_specifics("the lot at 12 Water Street", ch1["text"]), ["12"])
        evidence = " ".join(c.get("evidence", "") for c in ch1["claims"])
        self.assertEqual(editor.new_specifics("the lot at 12 Water Street", ch1["text"] + " " + evidence), [])

    def test_a_chapter_out_of_scale_and_a_drifting_voice(self):
        import editor
        k = editor.cfg()
        short, long_ = "She wrote it down. " * 30, ("She wrote it down in the long ledger that she kept on the "
                                                   "shelf by the stove in the kitchen of the house. ") * 60
        chapters = [{"n": 1, "title": "One", "prose": short}, {"n": 2, "title": "Two", "prose": short},
                    {"n": 3, "title": "Three", "prose": long_}]
        self.assertEqual([f["rule"] for f in editor.balance_findings(chapters, k)], ["chapter_out_of_scale"])
        self.assertIn("Three", editor.balance_findings(chapters, k)[0]["message"])
        self.assertEqual([f["rule"] for f in editor.drift_findings(chapters, k)], ["voice_drift"])

    def test_suggestions_change_words_never_facts(self):
        import contextlib
        import io
        import editor
        self.land_book()
        mill = "The men at the mill told her that a woman could not keep a house of twenty boarders."
        notes = [
            {"chapter": 1, "kind": "clarity", "quote": mill, "note": "Tighter.",
             "replacement": "The men at the mill told her a woman could not keep a house of twenty boarders."},
            {"chapter": 1, "kind": "consistency", "quote": "That year she opened her boarding house on Water Street.",
             "replacement": "In 1894 she opened her boarding house on Water Street.", "note": "Date it."},
            {"chapter": 1, "kind": "tone", "note": "Smoother.",
             "quote": "she wrote to her sister: “I have bought the lot on Water Street and mean to build before the rains.”",
             "replacement": "she wrote to her sister that she had bought the lot on Water Street and meant to build before the rains."},
            {"chapter": 1, "kind": "flow", "quote": "She sailed to Alaska.", "replacement": "She sailed.", "note": "Cut."},
            {"chapter": 1, "kind": "clarity", "quote": "The men at the mill told her", "note": "Name him.",
             "replacement": "John Smith at the mill told her"},
            {"chapter": 1, "kind": "tone", "quote": "It cost four hundred dollars.", "note": "Lift it.",
             "replacement": "It cost a remarkable four hundred dollars."},
            {"chapter": 1, "kind": "flow", "quote": "That year she opened her boarding house on Water Street.",
             "note": "The reader has to look back to know which year."},
            {"chapter": 9, "kind": "flow", "quote": "x", "replacement": "y", "note": "z"},
            {"chapter": 1, "kind": "praise", "quote": mill, "replacement": "A line.", "note": "z"},
        ]
        _hw.save_json(self.project.path("editor", "notes.json"), notes)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(editor.cmd_verify(self.project), 0)
        kept = _hw.load_json(self.project.path("editor", "suggestions.json"))
        self.assertEqual([s["index"] for s in kept], [0])
        self.assertEqual((kept[0]["find"], kept[0]["label"]), (mill, "Editor: clarity"))
        self.assertEqual([n["index"] for n in _hw.load_json(self.project.path("editor", "letter.json"))], [6])
        why = {d["index"]: d["reason"] for d in _hw.load_json(self.project.path("editor", "dropped.json"))}
        self.assertIn("adds 1894", why[1])
        self.assertIn("neither the chapter nor its sources' quotes", why[1])
        self.assertIn("alters quoted words", why[2])
        self.assertIn("not in the chapter as landed", why[3])
        self.assertIn("adds John, Smith", why[4])
        self.assertIn("fails praise_label", why[5])
        self.assertIn("not in the book", why[7])
        self.assertIn("kind must be", why[8])



class AdoptReview(FixtureCase):
    """After the author's review their text becomes the story's, and the notes follow it
    (cite.py adopt, 2026-10-04: "the Notes need rebuilding before the book is final")."""

    def land_book(self):
        import contextlib
        import io
        ch2 = self.project.chapter(2)
        ch2["claims"] = [c for c in ch2["claims"] if c["source"] in self.project.sources]
        for c in ch2["claims"]:
            c["anchor"] = " ".join(cite.flat_sentences(ch2["text"])[0][2].split()[:6])
        _hw.save_json(self.project.chapter_path(2), ch2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_book(self.project), 0)
        with open(self.project.path("book", "01.txt")) as fh:
            return fh.read()

    def review(self, text):
        os.makedirs(self.project.path("review"), exist_ok=True)
        with open(self.project.path("review", "01.txt"), "w") as fh:
            fh.write(text)

    def adopt(self):
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cite.cmd_adopt(self.project)
        return code, out.getvalue()

    def test_an_accepted_edit_becomes_the_text_and_the_book_rebuilds(self):
        import contextlib
        import io
        landed = self.land_book()
        before = self.project.chapter(1)["text"]
        self.review(landed.replace("That year she opened her boarding house", "That year she opened a boarding house"))
        code, out = self.adopt()
        self.assertEqual(code, 0, out)
        ch = self.project.chapter(1)
        self.assertIn("That year she opened a boarding house", ch["text"])
        self.assertNotIn("# Edith Fixture", ch["text"], "the title is apparatus, not the author's prose")
        self.assertEqual(ch["revisions"][-1]["before"], before.strip())
        self.assertEqual(cite.anchor_findings(self.project, 1), [], "every anchor still points at one sentence")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_book(self.project), 0)

    def test_a_cut_fact_leaves_its_claim_to_settle_and_retiring_it_lands(self):
        import contextlib
        import io
        landed = self.land_book()
        self.review(landed.replace(" It cost four hundred dollars.", ""))
        code, out = self.adopt()
        self.assertEqual(code, 1, "a claim whose sentence is gone must be settled")
        self.assertIn("to settle", out)
        ch = self.project.chapter(1)
        for c in ch["claims"]:
            if c.get("anchor") is None:
                c["retired"] = "cut by the author"
        _hw.save_json(self.project.chapter_path(1), ch)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_book(self.project), 0, "with the claim retired the book lands again")

    def test_a_number_the_author_adds_is_a_question_never_a_fix(self):
        landed = self.land_book()
        self.review(landed.replace("It cost four hundred dollars.", "It cost four hundred dollars, and she had 31 boarders by 1896."))
        code, out = self.adopt()
        self.assertIn("? number_unsourced", out)
        self.assertIn("31 boarders", self.project.chapter(1)["text"], "the author's text is kept as they wrote it")

    def test_an_unchanged_chapter_is_left_alone(self):
        landed = self.land_book()
        self.review(landed)
        code, out = self.adopt()
        self.assertEqual(code, 0)
        self.assertIn("chapter 1: unchanged", out)
        self.assertNotIn("revisions", self.project.chapter(1))



class MentionMatching(FixtureCase):
    """Who counts as the subject (2026-10-04, the second story's run: an OCR line break hid a
    source, and his sons were counted as him)."""

    def test_an_alias_matches_across_an_ocr_line_break(self):
        text = "the Rainier Club, with John T.\nGayton as steward and Will Taylor as head waiter"
        self.assertEqual(len(richness.alias_matches(text, ["John T. Gayton"])), 1)

    def test_an_alias_ending_in_a_full_stop_matches(self):
        self.assertEqual(len(richness.alias_matches("the club and J. T. Gayton Jr. sang", ["Gayton Jr."])), 1)
        self.assertEqual(richness.alias_matches("Gaytonville", ["Gayton"]), [], "a word edge, not part of a longer word")

    def test_his_sons_are_not_him(self):
        text = "John Gayton Jr. sang a tenor solo. Later John Gayton spoke for the club."
        found = richness.alias_matches(text, ["John Gayton"], ["John Gayton Jr."])
        self.assertEqual(len(found), 1)
        self.assertTrue(text[found[0][0]:].startswith("John Gayton spoke"))

    def test_a_dossier_counted_by_an_older_tool_is_noted(self):
        d = self.project.dossier
        d["computed"]["countVersion"] = "2026-10-02"
        _hw.save_json(self.project.path("dossier.json"), d)
        self.assertIn("dossier_counted_by_older_tool", {f["rule"] for f in richness.validate_plan(self.project, write=False)})



FAKE_SHIM = """#!/usr/bin/env python3
import json, os, sys, uuid
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake-storymaker.json")
st = json.load(open(path)) if os.path.exists(path) else {"chapters": [], "edited": []}
req = json.loads(sys.argv[2])
verb, a = req["verb"], req.get("args", {})
def out(status="ok", result=None, error=None):
    json.dump(st, open(path, "w"))
    print(json.dumps({"status": status, "result": result or {}, "error": error}))
    sys.exit(0)
find = lambda cid: next((c for c in st["chapters"] if c["id"] == cid), None)
if verb == "getProject":
    out(result={"chapters": [{"id": c["id"], "title": c["title"]} for c in st["chapters"]]})
if verb == "getChapter":
    c = find(a.get("chapterID"))
    out(result={"text": c["text"]}) if c else out("error", error="no chapter")
if verb == "createChapter":
    c = {"id": str(uuid.uuid4()).upper(), "title": a["title"], "text": a["text"]}
    ids = [x["id"] for x in st["chapters"]]
    st["chapters"].insert(ids.index(a["before"]), c) if a.get("before") in ids else st["chapters"].append(c)
    out(result={"chapterID": c["id"]})
if verb == "getOutline":
    out(result={"chapters": st.get("outline", [])})
if verb == "setOutline":
    if st.get("outlineEdited"):
        out("error", error="the author edited the outline")
    st["outline"] = a["chapters"]
    out(result={"chapters": len(a["chapters"]), "linked": sum(1 for r in a["chapters"] if r.get("linkedChapterID"))})
if verb == "proposeSuggestion":
    st.setdefault("suggestions", []).append({"chapterID": a.get("chapter"), "label": a.get("label", ""),
                                             "replacementPreview": a["replacement"][:60], "status": "pending"})
    out()
if verb == "listSuggestions":
    out(result={"suggestions": st.get("suggestions", [])})
if verb == "replaceChapter":
    if a["chapter"] in st["edited"]:
        out("error", error="the author edited this chapter")
    find(a["chapter"])["text"] = a["text"]
    out()
if verb == "setCollection":
    st["collection"] = {"name": a["collection"], "position": a.get("position")}
    out()
out("error", error="unknown verb " + verb)
"""


def built_book_and_fake_storymaker(case):
    """The fixture's book built, and a fake StoryMaker shim beside it (LandBook, SeriesBook)."""
    import contextlib
    import io
    shim = os.path.join(case.tmp, "mchatai")
    with open(shim, "w") as fh:
        fh.write(FAKE_SHIM)
    os.chmod(shim, 0o755)
    case.state = os.path.join(case.tmp, "fake-storymaker.json")
    meta = _hw.load_json(case.project.path("project.json"))
    meta["storymakerProject"] = "P1"
    _hw.save_json(case.project.path("project.json"), meta)
    ch2 = case.project.chapter(2)
    ch2["claims"] = [c for c in ch2["claims"] if c["source"] in case.project.sources]
    for c in ch2["claims"]:
        c["anchor"] = " ".join(cite.flat_sentences(ch2["text"])[0][2].split()[:6])
    _hw.save_json(case.project.chapter_path(2), ch2)
    with contextlib.redirect_stdout(io.StringIO()):
        case.assertEqual(cite.cmd_book(case.project), 0)


class SeasonJoinsItsCollection(FixtureCase):
    """cite.py land: a season of a campaign is put with the other seasons of its book, in its
    place, from the campaign file (StoryMaker's Books tab, 2026-12-13)."""

    def setUp(self):
        super().setUp()
        built_book_and_fake_storymaker(self)
        self.history = cite.HISTORY
        self.addCleanup(lambda: setattr(cite, "HISTORY", self.history))

    def land(self):
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cite.cmd_land(self.project)
        return code, out.getvalue()

    def test_a_story_that_stands_alone_is_put_in_no_collection(self):
        code, out = self.land()
        self.assertEqual(code, 0, out)
        self.assertNotIn("collection", _hw.load_json(self.state))
        self.assertNotIn("collection:", out)

    def test_a_season_takes_its_campaigns_title_and_its_own_number(self):
        cite.HISTORY = os.path.join(self.tmp, "hist")
        folder = os.path.join(cite.HISTORY, "domains", "pivotal-history", "campaigns")
        os.makedirs(folder)
        slug = os.path.basename(os.path.normpath(self.project.root))
        _hw.save_json(os.path.join(folder, "a-history-of-tides.json"),
                      {"title": "A History of Tides", "seasons": [{"episode": 1, "slug": "other"}, {"episode": 3, "slug": slug}]})
        meta = _hw.load_json(self.project.path("project.json"))
        meta["campaign"] = "a-history-of-tides"
        _hw.save_json(self.project.path("project.json"), meta)
        self.assertEqual(cite.collection_of(self.project), ("A History of Tides", 3))
        code, out = self.land()
        self.assertEqual(code, 0, out)
        self.assertEqual(_hw.load_json(self.state)["collection"], {"name": "A History of Tides", "position": 3})
        self.assertIn("collection: “A History of Tides”, book 3", out)


class InsertChapter(FixtureCase):
    """cite.py insert: a chapter written after the season landed (a lesson, campaign.md §7) goes in
    its place, not after the Notes, and nothing the author holds is replaced (2026-12-04)."""

    def setUp(self):
        super().setUp()
        built_book_and_fake_storymaker(self)
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_land(self.project), 0)

    def unland(self, n):
        """As if chapter n had been written after the season landed."""
        st = _hw.load_json(self.state)
        cid = self.project.chapter(n)["storymaker"]["chapterID"]
        st["chapters"] = [c for c in st["chapters"] if c["id"] != cid]
        st["outline"] = [r for r in st["outline"] if r["linkedChapterID"] != cid]
        _hw.save_json(self.state, st)
        man = _hw.load_json(self.project.path("book", "manifest.json"))
        for c in man["chapters"]:
            if c.get("n") == n:
                c.pop("storymaker", None)
        _hw.save_json(self.project.path("book", "manifest.json"), man)
        ch = self.project.chapter(n)
        ch.pop("storymaker", None)
        _hw.save_json(self.project.chapter_path(n), ch)

    def insert(self, n, dry=False):
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cite.cmd_insert(self.project, n, dry=dry)
        return code, out.getvalue()

    def test_a_new_chapter_goes_in_before_the_next_one_and_reads_back(self):
        before = [c["title"] for c in _hw.load_json(self.state)["chapters"]]
        self.unland(1)
        code, out = self.insert(1, dry=True)
        self.assertEqual(code, 0, out)
        self.assertNotIn(before[0], [c["title"] for c in _hw.load_json(self.state)["chapters"]], "--dry creates nothing")
        code, out = self.insert(1)
        self.assertEqual(code, 0, out)
        st = _hw.load_json(self.state)
        self.assertEqual([c["title"] for c in st["chapters"]], before, "back in its place, not after the Sources")
        cid = self.project.chapter(1)["storymaker"]["chapterID"]
        self.assertEqual(st["chapters"][0]["id"], cid)
        self.assertEqual([r["linkedChapterID"] for r in st["outline"]], [c["id"] for c in st["chapters"]], "outline row in order")
        code, out = self.insert(1)
        self.assertEqual(code, 2, "a chapter that has landed is offered with suggest, never inserted twice")

    def test_the_notes_the_author_edited_are_listed_not_replaced(self):
        self.unland(1)
        st = _hw.load_json(self.state)
        notes = _hw.load_json(self.project.path("project.json"))["notesChapterID"]
        next(c for c in st["chapters"] if c["id"] == notes)["text"] = "His own notes."
        st["edited"].append(notes)
        _hw.save_json(self.state, st)
        code, out = self.insert(1)
        self.assertEqual(code, 0, out)
        self.assertIn("Notes: NOT REPLACED, the author's", out)
        self.assertEqual(next(c for c in _hw.load_json(self.state)["chapters"] if c["id"] == notes)["text"], "His own notes.")


class LandBook(FixtureCase):
    """cite.py land: the book goes into StoryMaker without passing through a model (2026-10-04:
    the second story pasted 5,235 words as shell arguments, and apostrophes broke the quoting)."""

    def setUp(self):
        super().setUp()
        built_book_and_fake_storymaker(self)

    def land(self):
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cite.cmd_land(self.project)
        return code, out.getvalue()

    def test_an_empty_project_gets_every_chapter_in_order_and_reads_back(self):
        code, out = self.land()
        self.assertEqual(code, 0, out)
        held = _hw.load_json(self.state)["chapters"]
        self.assertEqual([c["title"] for c in held][-2:], ["Notes", "Sources"])
        with open(self.project.path("book", "01.txt")) as fh:
            self.assertEqual(held[0]["text"].strip(), fh.read().strip())
        meta = _hw.load_json(self.project.path("project.json"))
        self.assertTrue(meta.get("notesChapterID") and meta.get("sourcesChapterID"))
        self.assertEqual(self.project.chapter(1)["storymaker"]["chapterID"], held[0]["id"])
        outline = _hw.load_json(self.state)["outline"]
        self.assertEqual([r["linkedChapterID"] for r in outline], [c["id"] for c in held], "every row linked to its chapter, in order")
        self.assertIn("outline: set, 4 rows, 4 linked", out)
        code, out = self.land()
        self.assertEqual(code, 0)
        self.assertEqual(out.count(": unchanged"), 4, out)

    def test_landing_keeps_the_outline_summaries_a_plan_never_stored(self):
        # Horace Cayton's plan held no summaries, and landing blanked his outline (2026-10-05).
        plan = _hw.load_json(self.project.path("plan.json"))
        for c in plan["chapters"]:
            c.pop("summary", None)
        _hw.save_json(self.project.path("plan.json"), plan)
        st = _hw.load_json(self.state) if os.path.exists(self.state) else {"chapters": [], "edited": []}
        st["outline"] = [{"title": c["title"], "summary": f"What happens in {c['title']}.", "linkedChapterID": ""}
                         for c in plan["chapters"]]
        _hw.save_json(self.state, st)
        code, out = self.land()
        self.assertEqual(code, 0, out)
        rows = {r["title"]: r for r in _hw.load_json(self.state)["outline"]}
        for c in plan["chapters"]:
            title = (self.project.chapter(c["n"]) or {}).get("title") or c["title"]
            self.assertEqual(rows[title]["summary"], f"What happens in {c['title']}.", title)
        intro = [r for r in rows.values() if r["title"] == "Introduction"]
        if intro:
            self.assertNotIn("he or she", intro[0]["summary"])

    def test_the_outline_command_sets_the_plans_summaries_with_no_shell(self):
        import contextlib
        import io
        plan = _hw.load_json(self.project.path("plan.json"))
        plan["chapters"][0]["summary"] = "She buys the lot on Water Street, and the mill's men doubt her."
        for c in plan["chapters"][1:]:
            c.pop("summary", None)
        _hw.save_json(self.project.path("plan.json"), plan)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cite.cmd_outline(self.project), 0)
        rows = _hw.load_json(self.state)["outline"]
        self.assertEqual(rows[0]["summary"], "She buys the lot on Water Street, and the mill's men doubt her.")
        self.assertEqual(len(rows), len(plan["chapters"]))
        self.assertIn("no `summary` for chapter(s)", out.getvalue())
        plan["intro"] = {"title": "The whole map, once", "summary": "Walk the map once."}   # an explainer's introduction
        _hw.save_json(self.project.path("plan.json"), plan)
        self.project = _hw.Project(self.project.root)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cite.cmd_outline(self.project), 0)
        rows = _hw.load_json(self.state)["outline"]
        self.assertEqual((len(rows), rows[0]["title"], rows[0]["summary"]),
                         (len(plan["chapters"]) + 1, "The whole map, once", "Walk the map once."))

    def test_the_editors_suggestions_land_once(self):
        import contextlib
        import io
        import editor
        os.makedirs(self.project.path("editor"), exist_ok=True)
        _hw.save_json(self.project.path("editor", "suggestions.json"), [
            {"chapter": 1, "chapterID": "C1", "find": "Edith Fixture came to Harbor Town", "label": "Editor: flow",
             "replacement": "In 1890 Edith Fixture came to Harbor Town, from Ohio, and stayed.", "rationale": ["why"]},
            {"chapter": 2, "chapterID": "C2", "find": "That year she opened", "label": "Editor: clarity",
             "replacement": "That year she opened her boarding house; it's on Water Street.", "rationale": ["why"]}])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(editor.cmd_land(self.project), 0)
            self.assertEqual(editor.cmd_land(self.project), 0)
        self.assertIn("land: 2 sent, 0 already in StoryMaker, 0 not sent; 2 waiting", out.getvalue())
        self.assertIn("land: 0 sent, 2 already in StoryMaker, 0 not sent; 2 waiting", out.getvalue())

    def test_a_part_landed_by_hand_is_found_by_title_not_duplicated(self):
        _hw.save_json(self.state, {"chapters": [{"id": "HAND-NOTES", "title": "Notes", "text": "old notes"}], "edited": []})
        code, out = self.land()
        self.assertEqual(code, 0, out)
        titles = [c["title"] for c in _hw.load_json(self.state)["chapters"]]
        self.assertEqual(titles.count("Notes"), 1, titles)
        self.assertEqual(_hw.load_json(self.project.path("project.json"))["notesChapterID"], "HAND-NOTES")
        self.assertIn("Notes: replaced", out)

    def test_a_chapter_the_author_edited_is_never_replaced(self):
        self.land()
        st = _hw.load_json(self.state)
        st["edited"] = [st["chapters"][0]["id"]]
        st["chapters"][0]["text"] = "The author's own version."
        _hw.save_json(self.state, st)
        code, out = self.land()
        self.assertEqual(code, 1)
        self.assertIn("REFUSED", out)
        self.assertIn("proposeSuggestion", out)
        self.assertEqual(_hw.load_json(self.state)["chapters"][0]["text"], "The author's own version.")

    def test_a_chapter_with_quotes_and_apostrophes_lands_exactly(self):
        ch1 = self.project.chapter(1)
        self.assertIn("“", ch1["text"], "the fixture's chapter 1 carries a curly-quoted letter")
        code, out = self.land()
        self.assertEqual(code, 0, out)
        with open(self.project.path("book", "01.txt")) as fh:
            self.assertEqual(_hw.load_json(self.state)["chapters"][0]["text"].strip(), fh.read().strip())


def tiny_png(path, w, h):
    """A plain w×h PNG, written with the standard library."""
    import struct
    import zlib
    raw = b"".join(b"\x00" + bytes([200, 120, 40]) * w for _ in range(h))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class Portraits(FixtureCase):
    """images.py portrait: a story's portrait that is never placed in a chapter, so it reaches a
    story the author has already edited (2026-10-08, "we need photos for everyone")."""

    def test_a_portrait_only_picture_is_checked_but_never_placed(self):
        import images
        os.makedirs(self.project.path("images"), exist_ok=True)
        with open(self.project.path("images", "img1.description.txt"), "w") as fh:
            fh.write("Edith Fixture at her door in 1902, photographed by the Fixture Archive.\n")
        _hw.save_json(self.project.path("images", "index.json"), [{
            "id": "img1", "title": "File:Edith Fixture.jpg", "url": "https://upload.wikimedia.org/edith.jpg",
            "license": "CC BY 2.0", "artist": "Fixture Archive", "caption": "Edith Fixture in 1902.",
            "evidence": "Edith Fixture at her door in 1902", "evidenceSource": "description",
            "chapter": -1, "after": "", "portraitOnly": True}])
        rules = {f["rule"] for f in images.image_findings(self.project)}
        self.assertFalse(rules & {"image_chapter_missing", "image_unplaced"}, rules)
        self.assertEqual(cite.chapter_images(self.project, 1), {})          # never in the text

    def test_a_public_domain_portrait_must_be_old_enough_and_backed_by_a_source(self):
        import images
        args = dict(url="https://archive.example/plate.jpg", page="https://archive.example/book", credit="A Book (1926)",
                    caption="Edith Fixture, 1926.", evidence="Edith Fixture at her door in 1902", evidence_source="s1",
                    crop=None)
        with self.assertRaises(images.Refused):               # 95 years have not passed
            images.cmd_portrait_pd(self.project, published="1990", **args)
        with self.assertRaises(images.Refused):               # the page must be a fetched source
            images.cmd_portrait_pd(self.project, published="1926", **dict(args, evidence_source="no-such-source"))

    def test_a_picture_used_by_permission_carries_its_grant(self):
        import images
        rec = {"license": images.PERMISSION, "permission": {"holder": "Courtesy MOHAI", "scope": "non-commercial",
                                                             "statedBy": "the author", "date": "2026-10-09"}}
        self.assertTrue(images.permission_ok(rec))
        self.assertFalse(images.permission_ok({"license": images.PERMISSION}))      # no grant recorded: refused
        self.assertFalse(images.licence_verdict(images.PERMISSION)[0])              # never passes as an open licence

    def test_a_crop_must_lie_inside_the_picture(self):
        import images
        self.assertEqual(images.parse_crop("0.2,0.1,0.3,0.6"), [0.2, 0.1, 0.3, 0.6])
        for bad in ("0.8,0,0.3,0.5", "0,0,0,1", "a,b", "0.1,0.1,0.2"):
            with self.assertRaises(images.Refused):
                images.parse_crop(bad)


class GlossarySurnames(unittest.TestCase):
    """An explainer's glossary term does not lend its last word as a surname (cast.surnames: false)."""

    def test_last_word_is_not_a_key_in_the_explainer(self):
        tmp = tempfile.mkdtemp(prefix="hw-surname-")
        try:
            _hw.save_json(os.path.join(tmp, "project.json"), {"slug": "x", "domain": "explainer"})
            _hw.save_json(os.path.join(tmp, "dossier.json"), {"people": [{"name": "Foundation Models", "aliases": [], "who": "a framework"}]})
            import storytelling
            keys = storytelling.cast_entries(_hw.Project(tmp))[0]["keys"]
            self.assertEqual(keys, ["Foundation Models"])
            _hw.save_json(os.path.join(tmp, "project.json"), {"slug": "x"})
            self.assertIn("Models", storytelling.cast_entries(_hw.Project(tmp))[0]["keys"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class NestedCastNames(unittest.TestCase):
    """A glossary term inside a longer term ("credit" in "credit union") is not a mention of its own."""

    def test_shorter_term_inside_longer_term_is_not_before_intro(self):
        tmp = tempfile.mkdtemp(prefix="hw-nested-")
        try:
            _hw.save_json(os.path.join(tmp, "project.json"), {"slug": "x", "domain": "explainer", "voice": 2})
            _hw.save_json(os.path.join(tmp, "dossier.json"), {"people": [
                {"name": "credit union", "aliases": [], "who": "a bank owned by its members"},
                {"name": "credit", "aliases": [], "who": "borrowing now, paying later"}]})
            _hw.save_json(os.path.join(tmp, "plan.json"), {"chapters": [
                {"n": 3, "title": "Banks", "introduces": ["credit union"], "plannedWords": 1000},
                {"n": 4, "title": "Credit", "introduces": ["credit"], "plannedWords": 1000}]})
            import storytelling
            ch = {"text": "A credit union is a bank its members own. Your credit union insures deposits too.", "claims": []}
            rules = [f["message"] for f in storytelling.cast_findings(_hw.Project(tmp), 3, ch) if f["rule"] == "cast_before_intro"]
            self.assertEqual(rules, [])
            ch2 = {"text": "A credit union is a bank. Credit is borrowing now.", "claims": []}
            rules = [f["message"] for f in storytelling.cast_findings(_hw.Project(tmp), 3, ch2) if f["rule"] == "cast_before_intro"]
            self.assertEqual(len(rules), 1)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class ProductsCheck(unittest.TestCase):
    """products.py: podcast and slide requests from a chapter, and the offline check that keeps them true to it."""

    TEXT = "A 1% yearly fee on $100,000 grows over 20 years. The first step is to read the fee table."

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hw-products-")
        for d in ("chapters", "podcast", "slides"):
            os.makedirs(os.path.join(self.tmp, d))
        _hw.save_json(os.path.join(self.tmp, "project.json"), {"slug": "demo-book"})
        _hw.save_json(os.path.join(self.tmp, "chapters", "01.json"), {"text": self.TEXT})
        self.script = {"schema": "podcast-script.v1", "title": "Fees", "mustSay": ["Education, not advice, as of 2026."],
                       "sections": [{"heading": "Fees", "lines": [
                           {"id": "L1", "speaker": "teacher", "text": "A 1% yearly fee on 100,000 dollars grows over 20 years."},
                           {"id": "L2", "speaker": "teacher", "text": "Education, not advice, as of 2026."}]}],
                       "validation": {"checks": ["speakers", "numbers", "lines_supported"]}}
        self.deck = {"schema": "slide-deck.v1", "title": "Fees", "slides": [
            {"id": "S1", "heading": "Fees compound", "bullets": [{"id": "S1.b1", "text": "1% a year"}], "notes": "",
             "diagram": 'flowchart LR\n  a["Read the fee table"] --> b["20 years"]'}],
                     "validation": {"checks": ["structure", "numbers", "items_supported"]}}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def rules(self):
        return [f["rule"] for f in products.product_findings(_hw.Project(self.tmp), 1) if f["severity"] == "hard"]

    def test_the_number_rule_matches_the_service(self):
        src = "A 1% fee on $100,000 over 20 years. Ranges of 6-12 months. About 0.5 of it. Costs €5. Fell to -3. Three thousand."
        got = lambda s: [t for _, t in products.numbers_not_in_source([("x", s)], src)]  # noqa: E731
        self.assertEqual(got("A 1% fee on 100,000 dollars, 6-12 months, 0.5, €5, -3, three thousand"), [])
        self.assertEqual(got("$100k"), ["$100"])
        self.assertEqual(got(".5 of it, or -20"), [".5", "-20"])
        self.assertEqual(got("£5 or $5"), ["£5", "$5"])
        self.assertEqual(got("hundreds of thousands, the fortieth, twofold, ½"), ["½", "hundreds", "thousands", "fortieth", "twofold"])

    def test_requests_carry_the_chapter_and_the_authors_sentences(self):
        body = products.request_payload(_hw.Project(self.tmp), 1, "podcast", 5, ["Education, not advice."])
        self.assertEqual((body["minutes"], body["mustSay"], body["source"]["text"]), (5, ["Education, not advice."], self.TEXT))
        self.assertEqual(products.request_payload(_hw.Project(self.tmp), 1, "slides")["slides"], 10)

    def test_a_saved_product_is_held_to_the_chapter(self):
        self.assertEqual(self.rules(), [], "nothing saved is a soft note only")
        _hw.save_json(os.path.join(self.tmp, "podcast", "01.json"), {"ok": True, "script": self.script})
        _hw.save_json(os.path.join(self.tmp, "slides", "01.json"), self.deck)
        self.assertEqual(self.rules(), [], "2026 is in the author's own sentence, not the chapter's")
        _hw.save_json(os.path.join(self.tmp, "chapters", "01.json"), {"text": self.TEXT.replace("20 years", "a lifetime")})
        self.assertEqual(sorted(set(self.rules())), ["podcast_number_gone", "slides_number_gone"],
                         "the chapter dropped 20 years: the script and the deck's diagram still say it")
        unchecked = dict(self.script, validation={"checks": ["speakers"]})
        _hw.save_json(os.path.join(self.tmp, "chapters", "01.json"), {"text": self.TEXT})
        _hw.save_json(os.path.join(self.tmp, "podcast", "01.json"), unchecked)
        self.assertEqual(self.rules(), ["podcast_unchecked"])
        self.assertEqual(gate.main(["gate.py", "products", self.tmp, "1"]), 1)


class QuizCheck(unittest.TestCase):
    """quiz.py: the request carries the chapter's claims; the offline check holds a saved set to the chapter."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hw-quiz-")
        for d in ("chapters", "sources", "quiz"):
            os.makedirs(os.path.join(self.tmp, d))
        evidence = "the cache keeps the keys and values computed for earlier tokens"
        self.text = "The KV cache keeps the keys and values of every earlier token, so the model does not recompute them for each new token."
        _hw.save_json(os.path.join(self.tmp, "project.json"), {"slug": "demo-book", "subject": "Demo Book"})
        _hw.save_json(os.path.join(self.tmp, "chapters", "01.json"), {"text": self.text, "claims": [
            {"id": "c1", "text": self.text, "source": "s1", "evidence": evidence, "kind": "fact"}]})
        _hw.save_json(os.path.join(self.tmp, "sources", "index.json"), [{"id": "s1", "file": "sources/s1.txt"}])
        with open(os.path.join(self.tmp, "sources", "s1.txt"), "w") as fh:
            fh.write(f"In practice {evidence}, which saves work.")
        self.q = {"id": "q1", "type": "mc", "question": "What does the KV cache save?",
                  "options": ["Recomputing earlier keys and values", "Reading weights", "Tokenizing", "Sampling"],
                  "correctAnswer": "Recomputing earlier keys and values",
                  "source": {"claimId": "c1", "quote": "keeps the keys and values of every earlier token"},
                  "validation": {"checks": ["structure", "grounded", "blind_open_book", "claim"]}}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def save(self, *questions):
        _hw.save_json(os.path.join(self.tmp, "quiz", "01.json"), {"schema": "quiz-set.v2", "id": "qs-1", "title": "t", "questions": list(questions)})
        return [f["rule"] for f in quiz.quiz_findings(_hw.Project(self.tmp), 1) if f["severity"] == "hard"]

    def test_request_carries_claims(self):
        body = quiz.request_payload(_hw.Project(self.tmp), 1, count=5, types=("mc",), require_claim=True)
        self.assertEqual(body["source"]["claims"][0]["id"], "c1")
        self.assertTrue(body["source"]["requireClaim"])
        self.assertEqual(body["work"], "demo-book")

    def test_clean_set_passes_and_each_defect_is_named(self):
        self.assertEqual(self.save(self.q), [])
        moved = json.loads(json.dumps(self.q)); moved["source"]["quote"] = "a sentence the chapter no longer has in it"
        self.assertEqual(self.save(moved), ["quiz_quote_unverified"])
        stray = json.loads(json.dumps(self.q)); stray["source"]["claimId"] = "c9"
        self.assertEqual(self.save(stray), ["quiz_claim_unknown"])
        unchecked = json.loads(json.dumps(self.q)); unchecked["validation"]["checks"] = ["structure"]
        self.assertEqual(self.save(unchecked), ["quiz_unchecked"])
        with open(os.path.join(self.tmp, "sources", "s1.txt"), "w") as fh:
            fh.write("The source was replaced by something else entirely.")
        self.assertEqual(self.save(self.q), ["quiz_claim_source_changed"])

    def test_a_question_that_needs_the_text_open_is_refused(self):
        # Money, Plainly's chapter 1 set (2026-11-16): fine open-book, nonsense on a phone.
        for stem in ("In the classroom exercise, why do students pick their wants at the very end?",
                     "Why can the bathtub picture mislead someone whose month balances on paper?",
                     "According to the chapter, what makes it possible for a bank to pay you interest?",
                     "Maya has $1,000 and a card at 18 percent. Following the chapter's order, where does it go first?",
                     "In the SEC's 1929 example, why did steady savers do better?"):
            q = dict(self.q, question=stem)
            self.assertEqual(self.save(q), ["quiz_not_standalone"], stem)
        # A question that tells its picture first, or never needs one, stands on its own.
        for stem in ("Picture a month's money as a bathtub: income fills it and expenses drain it. Why can that picture mislead?",
                     "Jordan has $200,000 in checking and $100,000 in savings at one insured bank. How much is guaranteed?"):
            self.assertEqual(self.save(dict(self.q, question=stem)), [], stem)


class PodcastOnThePlan(unittest.TestCase):
    """podcast_cli.py: an episode script on the author's Claude Code plan (2026-11-17). No model is called here."""

    def script(self, lines, heading="Check yourself"):
        return {"title": "Fees", "sections": [{"heading": "Hook", "lines": lines}, {"heading": heading, "lines": [
            {"speaker": "teacher", "text": "What does a fee take?"}, {"speaker": "teacher", "text": "Money from the return."}]}]}

    def test_the_code_checks(self):
        import podcast_cli
        chapter = "A fee of 1.00% cost about $179,000 in one example. Three costs matter."
        must = podcast_cli.MUST_SAY
        good = [{"speaker": "teacher", "text": f"A 1.00% fee is not small. {must} It cost about $179,000 in the example."},
                {"speaker": "learner", "text": "That much? From one fee?"},
                {"speaker": "teacher", "text": "Yes. Three costs matter."}]
        problems, words = podcast_cli.code_problems(self.script(good), chapter)
        self.assertEqual(problems, [])
        self.assertGreater(words["teacher"], words["learner"])
        bad = [dict(good[0], text=good[0]["text"].replace("$179,000", "$180,000")), good[1],
               {"speaker": "teacher", "text": "Four costs matter."}]
        problems, _ = podcast_cli.code_problems(self.script(bad), chapter)
        self.assertTrue(any('"$180,000"' in p for p in problems), problems)
        self.assertTrue(any('"four"' in p for p in problems), problems)
        twice = [dict(good[0], text=good[0]["text"] + " " + must), good[1], good[2]]
        self.assertTrue(any("exactly once" in p for p in podcast_cli.code_problems(self.script(twice), chapter)[0]))
        self.assertTrue(any("Check yourself" in p for p in podcast_cli.code_problems(self.script(good, "Quiz"), chapter)[0]))

    def test_the_render_text_pauses_after_a_check_question(self):
        import podcast_cli
        text = podcast_cli.render_text(self.script([{"speaker": "teacher", "text": "Hello."}]), 7, "Money, Plainly")
        self.assertIn("TEACHER: What does a fee take? [pause 2.5]", text)
        self.assertIn("TEACHER: Money from the return.\n", text)
        self.assertIn("## Hook", text)


class QuizOnThePlan(unittest.TestCase):
    """quiz_cli.py: the service's steps on the author's Claude Code plan (2026-11-16). No model is called here."""

    def test_reply_parsing_and_the_service_checks(self):
        import quiz_cli
        self.assertEqual(quiz_cli.json_in('Here:\n```json\n{"questions": [1]}\n```'), {"questions": [1]})
        self.assertEqual(quiz_cli.json_in('{"results": []}'), {"results": []})
        # A note after the JSON, braces and all, must not break the read (ch 12's blind check, 2026-11-17).
        self.assertEqual(quiz_cli.json_in('{"results": [{"id": "q1"}]}\n\nNote: q3 leans on {context}.'),
                         {"results": [{"id": "q1"}]})
        self.assertEqual(quiz_cli.json_in('```json\n{"a": 1}\n```\nthen ```json\n{"b": 2}\n```'), {"a": 1})
        self.assertEqual(quiz_cli.json_in('I read {the chapter}. {"results": []}'), {"results": []})
        with self.assertRaises(ValueError):
            quiz_cli.json_in("no object here")
        mc = {"type": "mc", "question": "Q?", "options": ["a", "b", "c", "d"], "correctAnswer": "b"}
        self.assertIsNone(quiz_cli.structure_problem(mc))
        self.assertEqual(quiz_cli.structure_problem(dict(mc, correctAnswer="e")), "structure")
        self.assertEqual(quiz_cli.structure_problem(dict(mc, options=["a", "a", "b", "c"])), "structure")
        text = "the cache keeps the keys and values of every earlier token so nothing is computed twice"
        self.assertTrue(quiz_cli.grounded({"source": {"quote": "keeps the keys and values of every earlier token"}}, text))
        self.assertFalse(quiz_cli.grounded({"source": {"quote": "keeps the keys"}}, text), "under eight words")
        claim = {"id": "c1", "text": "The cache keeps the keys and values of every earlier token.", "evidence": "", "source": "s1"}
        self.assertEqual(quiz_cli.claim_for("keeps the keys and values of every earlier token", [claim])["id"], "c1")


class BookMap(unittest.TestCase):
    """book_map.py: the places a book's chapters name, pinned where the record allows (2026-10-08,
    "a places POI map that relates to each person")."""

    def setUp(self):
        import book_map
        self.bm = book_map

    @staticmethod
    def enc(pts):
        la, lo = round(pts[0][0] * 1e5), round(pts[0][1] * 1e5)
        g = [la, lo]
        for lat, lon in pts[1:]:
            a, b = round(lat * 1e5), round(lon * 1e5)
            g += [a - la, b - lo]
            la, lo = a, b
        return g

    def streets(self, *lines):
        return self.bm.Streets({"streets": [{"c": 2, "n": n, "g": self.enc(pts)} for n, pts in lines]})

    def corner_map(self):
        return self.streets(("29th Ave E", [(47.615, -122.295), (47.625, -122.295)]),
                            ("E John St", [(47.6195, -122.30), (47.6195, -122.29)]))

    def test_a_corner_is_where_the_two_streets_cross_on_todays_map(self):
        at, why = self.bm.corner(self.corner_map(), "29th Avenue and John Street")
        self.assertIsNone(why)
        self.assertAlmostEqual(at[0], 47.6195, places=3)
        self.assertAlmostEqual(at[1], -122.295, places=3)
        self.assertIsNone(self.bm.corner(self.corner_map(), "29th Avenue and Pine Street")[0])

    def test_two_streets_that_meet_in_two_places_get_no_pin(self):
        st = self.streets(("Main St", [(47.60, -122.40), (47.60, -122.30)]),
                          ("Lake Ave", [(47.59, -122.39), (47.61, -122.39)]),
                          ("Lake Ave", [(47.59, -122.31), (47.61, -122.31)]))
        at, why = self.bm.corner(st, "Lake Avenue and Main Street")
        self.assertIsNone(at)
        self.assertIn("2 places", why)

    def test_an_address_needs_its_number_its_street_and_its_quarter_in_the_city(self):
        row = lambda n, road, lat=47.611, lon=-122.33: {"lat": lat, "lon": lon, "number": n, "road": road}  # noqa: E731
        self.assertIsNotNone(self.bm.decide("1223 Seventh Avenue", [row("1223", "7th Avenue")])[0])
        # Queen Anne's 7th Avenue West is another street: the quarter is part of a Seattle address.
        self.assertIsNone(self.bm.decide("1223 Seventh Avenue", [row("1223", "7th Avenue West", 47.63, -122.367)])[0])
        self.assertIsNone(self.bm.decide("1223 Seventh Avenue", [row("1225", "7th Avenue")])[0])
        self.assertIsNone(self.bm.decide("1223 Seventh Avenue", [row("1223", "7th Avenue", 47.25, -122.44)])[0])
        two = [row("410", "22nd Avenue"), row("410", "22nd Avenue", 47.64, -122.30)]
        self.assertIn("more than one", self.bm.decide("410 22nd Avenue", two)[1])
        self.assertEqual(self.bm.query_form("1223 Seventh Avenue"), "1223 7th Avenue")

    def test_the_map_pins_what_the_record_places_and_lists_the_rest(self):
        said = lambda name, kind, **kw: dict({"name": name, "kind": kind, "s": f"They were at {name}.", "year": 1902}, **kw)  # noqa: E731
        story = {"slug": "edith", "mapPlaces": [
            (1, said("Fixture House", "landmark", landmark="FX-1")),
            (1, said("29th Avenue and John Street", "corner")),
            (2, said("1223 Seventh Avenue", "address")),
            (2, said("Seward Park", "named")),
            (3, said("Madison Street", "street")),
            (3, said("Denny Hotel", "named")),
            (3, said("214 Columbia Street", "address"))]}
        cache = {"1223 seventh avenue": {"rows": [{"lat": 47.611, "lon": -122.33, "number": "1223", "road": "7th Avenue"}]},
                 "name:seward park": {"rows": [{"lat": 47.555, "lon": -122.251, "name": "Seward Park", "type": "park"}]}}
        data = self.bm.map_data([story], {"FX-1": {"name": "Fixture House", "lat": 47.6237, "lon": -122.3143}},
                                self.corner_map(), cache)
        self.assertEqual(sorted(p["n"] for p in data["pins"]),
                         ["1223 Seventh Avenue", "29th Avenue and John Street", "Fixture House", "Seward Park"])
        why = {p["n"]: p["why"] for p in data["unplaced"]}
        self.assertIn("a street", why["Madison Street"])
        self.assertIn("may have moved or gone", why["Denny Hotel"])     # an old building's name is never guessed at
        self.assertIn("not looked up yet", why["214 Columbia Street"])
        house = next(p for p in data["pins"] if p["l"] == "FX-1")
        self.assertEqual(house["r"], [["edith", 1, 1902, "They were at Fixture House."]])

    def test_a_photo_is_of_the_place_only_when_its_title_opens_with_it_and_names_it(self):
        row = lambda n, k="named": {"name": n, "kind": k, "landmark": ""}  # noqa: E731
        ok = lambda r, title: self.bm.leads_with(r, title) and self.bm.names_place(r, title)  # noqa: E731
        self.assertTrue(ok(row("Mount Pleasant Cemetery"), "Seattle - Mount Pleasant Cemetery - Typographical Union"))
        self.assertTrue(ok(row("Mount Zion Baptist Church", "landmark"), "Mt. Zion Baptist Church, 1950"))
        self.assertTrue(ok(row("Washington Athletic Club", "landmark"), "Washington Athletic Club, southwest corner of 6th Ave"))
        # Something AT the place, or near it, is not a picture of it.
        self.assertFalse(ok(row("Lake View Cemetery"), "William F. Burris grave, Lake View Cemetery, Seattle"))
        self.assertFalse(ok(row("Seward Park"), "Lake Washington Villas, a residence near Seward Park"))
        self.assertFalse(ok(row("Garfield High School", "landmark"), "Medgar Evers Pool, circa 1973"))

    def test_an_address_is_named_by_its_number_and_its_street(self):
        row = {"name": "1729 24th Avenue", "kind": "address", "landmark": ""}
        self.assertTrue(self.bm.names_place(row, "The house at 1729 24th Avenue, about 1920"))
        self.assertFalse(self.bm.names_place(row, "24th Avenue looking north"))
        self.assertFalse(self.bm.names_place(row, "1729 25th Avenue"))

    def test_only_an_image_is_kept_as_a_picture_of_a_place(self):
        self.assertTrue(self.bm.is_image(b"\xff\xd8\xff\xe0" + b"\0" * 20))
        self.assertTrue(self.bm.is_image(b"\x89PNG\r\n\x1a\n" + b"\0" * 20))
        # A site that turns a script away answers with a web page (seattle.gov, 2026-10-09).
        self.assertFalse(self.bm.is_image(b'<html xmlns="http://www.w3.org/1999/xhtml"><script src="x.js">'))

    def test_an_addresss_cross_street_is_the_one_that_meets_it_there(self):
        st = self.streets(("2nd Ave", [(47.600, -122.334), (47.608, -122.334)]),
                          ("Columbia St", [(47.6038, -122.340), (47.6038, -122.330)]),
                          ("9th Ave", [(47.600, -122.320), (47.608, -122.320)]))
        cross = self.bm.cross_streets(st, {"name": "214 Columbia Street", "kind": "address"}, 47.6038, -122.3336)
        self.assertEqual(cross, [["second"]])      # Second Avenue, never the distant Ninth, never Columbia itself

    def test_the_lot_today_is_read_from_the_assessors_page(self):
        self.assertEqual(self.bm.parse_lot("Site Address 720 2ND AVE 98104 Property Name FOSTER &amp; MARSHALL BUILDING "
                                           "Jurisdiction SEATTLE Year Built 1921"),
                         {"yearBuilt": 1921, "name": "Foster & Marshall Building", "site": "720 2Nd Ave"})
        self.assertEqual(self.bm.parse_lot("<td>Property Name</td><td></td><td>Jurisdiction</td> Year Built 1977")["name"], "")

    def test_a_lot_that_holds_a_landmark_is_named_as_the_guide_names_it(self):
        landmarks = {"SL-0094": {"name": "1st African Methodist Episcopal Church", "address": "1522 14th Ave"}}
        # The Assessor writes the quarter the guide leaves off.
        self.assertEqual(self.bm.landmark_of_lot({"site": "1522 14Th Ave E"}, landmarks), "SL-0094")
        self.assertIsNone(self.bm.landmark_of_lot({"site": "1524 14Th Ave E"}, landmarks))
        # A lot of several buildings is dated by its oldest.
        self.assertEqual(self.bm.parse_lot("Year Built 1988 … Year Built 1912 Property Name X Jurisdiction")["yearBuilt"], 1912)

    def test_a_commons_file_name_reads_as_a_caption(self):
        self.assertEqual(self.bm.tidy_title("File:Mount Zion Baptist Church2 HRHP100002407 King County, WA.jpg"),
                         "Mount Zion Baptist Church")
        self.assertEqual(self.bm.tidy_title("File:Seattle - Garfield High School, circa 1965 (50019290713).jpg"),
                         "Garfield High School, circa 1965")

    def test_a_storys_own_picture_of_a_place_goes_on_its_pin(self):
        pictures = [({"caption": "The Cayton family on the porch of their home at 518 14th Avenue East, 1904.",
                      "license": "Public domain", "pageUrl": "https://commons.example/porch"}, "resources/img/a/img4.jpg"),
                    ({"caption": "Downtown Seattle from the water, 1910.", "license": "Public domain"}, "resources/img/a/img5.jpg")]
        landmarks = {"FX-9": {"name": "Cayton Revels House", "address": "518 14th Ave E"}}
        got = self.bm.story_photos({"name": "Cayton Revels House", "kind": "landmark", "landmark": "FX-9"}, landmarks, pictures)
        self.assertEqual([p["src"] for p in got], ["resources/img/a/img4.jpg"])   # by the landmark's address
        self.assertEqual(got[0]["credit"], "Public domain")

    def test_a_chapter_gives_its_addresses_and_corners_with_their_sentences(self):
        text = ("In 1902 they bought a house at 1729 24th Avenue.\n\n"
                "She taught music at the corner of 23rd Avenue and Olive Street until 1910.")
        got = {(p["kind"], p["name"]): p for p in self.bm.chapter_places(text, "Seattle")}
        self.assertEqual(got[("address", "1729 24th Avenue")]["year"], 1902)
        self.assertIn("Olive Street", got[("corner", "23rd Avenue and Olive Street")]["s"])


class SeriesBook(FixtureCase):
    """series_book.py: a series' landed stories as one book, read back from StoryMaker so the
    author's text wins, in the order the subjects arrived (2026-10-05, "Black Seattle").
    Borrows LandBook's fixture (a built book and a fake StoryMaker) without rerunning its tests."""

    land = LandBook.land

    ENTRY = {"id": "fixture", "title": "Fixture Lives", "book": {
        "title": "Fixture Lives", "intro": "Test lives.",
        "parts": [{"title": "Early", "from": 1800, "to": 1899}, {"title": "Later", "from": 1900}],
        "companion": {"title": "Guide", "url": "https://example.org/guide/"}}}

    def setUp(self):
        super().setUp()
        built_book_and_fake_storymaker(self)
        import series_book
        self.sb = series_book
        self._entry = series_book.series_entry
        series_book.series_entry = lambda sid: (self.ENTRY if sid == "fixture" else None, "Seattle")
        self.out = os.path.join(self.tmp, "web")
        import maps
        self._basemap = maps.basemap
        maps.basemap = lambda project, source=None: ({"streets": [], "water": [], "hoods": []}, "fixture")

    def tearDown(self):
        import maps
        maps.basemap = self._basemap
        self.sb.series_entry = self._entry
        super().tearDown()

    def build(self, publish=False, files=False, review=False, drafts=False):
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.sb.cmd_build(self.tmp, "fixture", self.out, use_files=files, publish=publish, review=review,
                                     drafts=drafts)
        return code, buf.getvalue()

    def data(self):
        page = read(os.path.join(self.out, "index.html"))
        raw = re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S).group(1)
        return json.loads(raw.replace("<\\/", "</"))

    def test_a_portrait_only_picture_is_the_storys_portrait_cropped_and_credited(self):
        if not shutil.which("sips"):
            self.skipTest("the crop uses macOS sips")
        code, out = self.land()
        self.assertEqual(code, 0, out)
        tiny_png(os.path.join(self.root, "images", "img9.png"), 200, 100)
        rows = _hw.load_json(os.path.join(self.root, "images", "index.json"), []) or []
        rows.append({"id": "img9", "title": "File:Edith Fixture.png", "url": "https://upload.wikimedia.org/edith.png",
                     "license": "CC BY 2.0", "artist": "Fixture Archive", "caption": "Edith Fixture in 1902.",
                     "evidence": "Edith Fixture at her door in 1902", "evidenceSource": "description",
                     "chapter": -1, "after": "", "portraitOnly": True, "file": "images/img9.png"})
        _hw.save_json(os.path.join(self.root, "images", "index.json"), rows)
        meta = _hw.load_json(os.path.join(self.root, "project.json"))
        meta["portrait"] = {"image": "img9", "crop": [0.5, 0, 0.5, 1]}     # the right half: a square
        _hw.save_json(os.path.join(self.root, "project.json"), meta)
        code, out = self.build(files=True)
        self.assertEqual(code, 0, out)
        story = self.data()["stories"]["edith-fixture"]
        self.assertTrue(story["portrait"].endswith("-portrait.png"), story["portrait"])
        self.assertEqual(story["portraitCredit"], "Fixture Archive, CC BY 2.0, cropped")
        self.assertEqual(self.sb.dims(os.path.join(self.out, story["portrait"])), (100, 100))
        self.assertNotIn("img9", read(os.path.join(self.out, "index.html")).split('"chapters"')[1][:4000])

    def intro_id(self):
        man = _hw.load_json(self.project.path("book", "manifest.json"))
        return next(c["storymaker"]["chapterID"] for c in man["chapters"] if c.get("n") == 0)

    def add_intro(self):
        """The fixture lands chapters only; a real story opens with an introduction (voice.md §13)."""
        body = "Edith Fixture opened a reading room on Water Street in 1901."
        text = "# Edith Fixture\n\n*1870–1950 · Fixture*\n\n" + body
        st = _hw.load_json(self.state)
        st["chapters"].insert(0, {"id": "INTRO", "title": "Introduction", "text": text})
        _hw.save_json(self.state, st)
        man = _hw.load_json(self.project.path("book", "manifest.json"))
        man["chapters"].insert(0, {"n": 0, "title": "Introduction", "file": "book/00.txt",
                                   "storymaker": {"project": "P1", "chapterID": "INTRO"}})
        _hw.save_json(self.project.path("book", "manifest.json"), man)
        with open(self.project.path("book", "00.txt"), "w", encoding="utf-8") as fh:
            fh.write(text)
        _hw.save_json(self.project.path("chapters", "00.json"), {"n": 0, "title": "Introduction", "text": body,
                                                                  "status": "gated", "claims": []})

    def portrait_only(self):
        """A picture recorded only as the story's portrait, as images.py portrait leaves it."""
        tiny_png(os.path.join(self.root, "images", "img9.png"), 60, 80)
        rows = _hw.load_json(os.path.join(self.root, "images", "index.json"), []) or []
        rows.append({"id": "img9", "title": "File:Edith Fixture.png", "url": "https://upload.wikimedia.org/edith.png",
                     "license": "CC BY 2.0", "artist": "Fixture Archive", "caption": "Edith Fixture in 1902.",
                     "evidence": "Edith Fixture at her door in 1902", "evidenceSource": "description",
                     "chapter": -1, "after": "", "portraitOnly": True, "file": "images/img9.png"})
        _hw.save_json(os.path.join(self.root, "images", "index.json"), rows)
        meta = _hw.load_json(os.path.join(self.root, "project.json"))
        meta["portrait"] = {"image": "img9"}
        _hw.save_json(os.path.join(self.root, "project.json"), meta)

    def test_every_history_opens_with_its_portrait_and_the_gate_says_so(self):
        import contextlib
        import io
        import images as im
        code, out = self.land()
        self.assertEqual(code, 0, out)
        self.add_intro()
        self.assertEqual([f["rule"] for f in im.portrait_findings(self.project)], ["portrait_missing"])
        meta = _hw.load_json(os.path.join(self.root, "project.json"))
        meta["portraitNone"] = {"why": "no photograph of her is known", "confirmedBy": "the author"}
        _hw.save_json(os.path.join(self.root, "project.json"), meta)
        self.assertEqual(im.portrait_findings(self.project), [], "only the author may say no photograph exists")
        del meta["portraitNone"]
        _hw.save_json(os.path.join(self.root, "project.json"), meta)
        self.portrait_only()
        self.assertEqual([f["rule"] for f in im.portrait_findings(self.project)], ["portrait_not_opening"])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(im.cmd_open(self.project), 0)
        self.assertEqual(im.portrait_findings(self.project), [])
        intro = next(c for c in _hw.load_json(self.state)["chapters"] if c["id"] == self.intro_id())["text"]
        head = intro.split("\n\n")
        self.assertTrue(head[0].startswith("# ") and head[1].startswith("*"), intro[:120])
        self.assertTrue(head[2].startswith("![Edith Fixture in 1902. Fixture Archive, CC BY 2.0.]"), head[2])
        self.assertIn("![Edith Fixture in 1902.", read(self.project.path("book", "00.txt")).split("\n\n")[2])
        with contextlib.redirect_stdout(io.StringIO()):
            im.cmd_open(self.project)                     # once only
        intro2 = next(c for c in _hw.load_json(self.state)["chapters"] if c["id"] == self.intro_id())["text"]
        self.assertEqual(intro2.count("edith.png"), 1)
        self.assertEqual(cite.with_pictures_and_links(self.project, 0, "First words.\n\nMore.", {}).split("\n\n")[0][:2], "![")
        code, out = self.build()                          # the page shows it once, in its header
        self.assertEqual(code, 0, out)
        story = self.data()["stories"]["edith-fixture"]
        self.assertTrue(story["portrait"].endswith("-portrait.png"))
        self.assertNotIn("edith", story["intro"]["html"])

    def test_an_introduction_the_author_edited_gets_the_portrait_as_a_suggestion(self):
        import contextlib
        import io
        import images as im
        self.assertEqual(self.land()[0], 0)
        self.add_intro()
        self.portrait_only()
        st = _hw.load_json(self.state)
        st["edited"].append(self.intro_id())
        _hw.save_json(self.state, st)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(im.cmd_open(self.project), 0)
        st = _hw.load_json(self.state)
        self.assertEqual([x["label"] for x in st.get("suggestions", [])], ["Portrait"])
        intro = next(c for c in st["chapters"] if c["id"] == self.intro_id())["text"]
        self.assertNotIn("edith.png", intro, "the author's text is never replaced")

    def test_settle_puts_a_claim_on_a_numbered_sentence_or_retires_it(self):
        import contextlib
        import io
        self.assertEqual(self.land()[0], 0)
        ch = _hw.load_json(self.project.chapter_path(1))
        live = [c for c in ch["claims"] if c.get("anchor")]
        a, b = live[0], live[1]
        a["anchor"], b["anchor"] = None, None
        _hw.save_json(self.project.chapter_path(1), ch)
        todo = cite.unanchored(self.project)["1"]
        self.assertEqual({c["id"] for c in todo["claims"]} >= {a["id"], b["id"]}, True)
        path = os.path.join(self.tmp, "decisions.json")
        _hw.save_json(path, [{"chapter": 1, "claim": a["id"], "sentence": 0},
                             {"chapter": 1, "claim": b["id"], "retired": "cut by the author"},
                             {"chapter": 1, "claim": "nope", "sentence": 0}])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = cite.cmd_settle(self.project, path)
        self.assertEqual(code, 1, "a refused decision is reported")
        self.assertIn("no claim 'nope'", out.getvalue())
        ch = _hw.load_json(self.project.chapter_path(1))
        got = {c["id"]: c for c in ch["claims"]}
        sents = cite.flat_sentences(ch["text"])
        self.assertEqual(cite.resolve(got[a["id"]]["anchor"], sents), [0])
        self.assertEqual(got[b["id"]]["retired"], "cut by the author")

    def test_follow_moves_a_picture_to_the_paragraph_it_sits_under_in_the_authors_text(self):
        import contextlib
        import io
        import images as im
        self.assertEqual(self.land()[0], 0)
        ch = _hw.load_json(self.project.chapter_path(1))
        paras = [p for p in ch["text"].split("\n\n") if p.strip()]
        tiny_png(os.path.join(self.root, "images", "img9.png"), 40, 30)
        rows = _hw.load_json(os.path.join(self.root, "images", "index.json"), []) or []
        rows.append({"id": "img9", "title": "File:Door.png", "url": "https://upload.wikimedia.org/door.png", "license": "PD",
                     "caption": "A door.", "chapter": 1, "after": paras[0][:40], "file": "images/img9.png"})
        _hw.save_json(os.path.join(self.root, "images", "index.json"), rows)
        edited = "The author rewrote this opening paragraph entirely."
        ch["text"] = "\n\n".join([edited] + paras[1:])            # what cite.py adopt leaves
        _hw.save_json(self.project.chapter_path(1), ch)
        os.makedirs(self.project.path("review"), exist_ok=True)
        with open(self.project.path("review", "01.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n\n".join([edited, "![A door.](https://upload.wikimedia.org/door.png)"] + paras[1:]))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(im.cmd_follow(self.project), 0)
        rec = next(r for r in im.index(self.project) if r["id"] == "img9")
        self.assertEqual(im.placed_at(self.project, rec), 0)

    def test_the_book_maps_the_places_its_chapters_name_and_keeps_the_guides_file(self):
        code, out = self.land()
        self.assertEqual(code, 0, out)
        st = _hw.load_json(self.state)
        st["chapters"][0]["text"] += "\n\nIn 1902 she lived at 1729 24th Avenue."
        _hw.save_json(self.state, st)
        code, out = self.build()
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["map"]["basemap"], "resources/basemap.json")
        self.assertTrue(os.path.isfile(os.path.join(self.out, "resources", "basemap.json")))
        spot = next(p for p in data["map"]["unplaced"] if p["n"] == "1729 24th Avenue")
        self.assertIn("not looked up yet", spot["why"])            # a build never asks the network
        self.assertEqual(spot["r"][0][:3], ["edith-fixture", 1, 1902])
        self.assertNotIn("mapPlaces", data["stories"]["edith-fixture"])
        guide = _hw.load_json(os.path.join(self.out, "resources", "places.json"))
        self.assertEqual(sorted(guide), ["book", "generated", "places", "published", "url"])   # what the guide reads

    def test_the_book_is_read_back_from_storymaker_so_the_authors_edit_wins(self):
        code, out = self.land()
        self.assertEqual(code, 0, out)
        st = _hw.load_json(self.state)
        st["chapters"][0]["text"] += "\n\nA paragraph the author added in StoryMaker."
        _hw.save_json(self.state, st)
        code, out = self.build()
        self.assertEqual(code, 0, out)
        story = self.data()["stories"]["edith-fixture"]
        self.assertIn("A paragraph the author added in StoryMaker.", story["chapters"][0]["html"])
        self.assertTrue(story["draft"])

    def test_publishing_waits_for_the_authors_and_the_communitys_review(self):
        self.assertEqual(self.land()[0], 0)
        code, out = self.build(publish=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.data()["order"], [], "an unreviewed story must not be published")
        self.assertIn("held", out)
        meta = _hw.load_json(self.project.path("project.json"))
        meta["review"] = {"author": "2026-10-05", "community": {"reader": "a reader", "date": "2026-10-05"}}
        _hw.save_json(self.project.path("project.json"), meta)
        code, out = self.build(publish=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.data()["order"], ["edith-fixture"])
        self.assertFalse(self.data()["stories"]["edith-fixture"]["draft"])

    def test_a_held_storys_pictures_are_not_carried_by_a_review_copy(self):
        if not shutil.which("sips"):
            self.skipTest("the hosted pictures use macOS sips")
        self.assertEqual(self.land()[0], 0)
        tiny_png(os.path.join(self.root, "images", "img9.png"), 40, 30)
        rows = _hw.load_json(os.path.join(self.root, "images", "index.json"), []) or []
        rows.append({"id": "img9", "title": "File:Door.png", "url": "https://upload.wikimedia.org/door.png", "license": "PD",
                     "caption": "A door.", "chapter": 1, "file": "images/img9.png"})
        _hw.save_json(os.path.join(self.root, "images", "index.json"), rows)
        st = _hw.load_json(self.state)
        st["chapters"][0]["text"] += "\n\n![A door.](https://upload.wikimedia.org/door.png)"
        _hw.save_json(self.state, st)
        code, out = self.build(review=True)                  # unsigned: the story is held
        self.assertEqual(self.data()["order"], [])
        self.assertEqual(self.data()["pics"], {}, "a held story's pictures count against the deploy's cap")

    def test_a_review_copy_with_drafts_carries_the_unsigned_story_and_bundles_its_pictures(self):
        if not shutil.which("sips"):
            self.skipTest("the hosted pictures use macOS sips")
        self.assertEqual(self.land()[0], 0)
        tiny_png(os.path.join(self.root, "images", "img9.png"), 40, 30)
        rows = _hw.load_json(os.path.join(self.root, "images", "index.json"), []) or []
        rows.append({"id": "img9", "title": "File:Door.png", "url": "https://upload.wikimedia.org/door.png", "license": "PD",
                     "caption": "A door.", "chapter": 1, "file": "images/img9.png"})
        _hw.save_json(os.path.join(self.root, "images", "index.json"), rows)
        st = _hw.load_json(self.state)
        st["chapters"][0]["text"] += "\n\n![A door.](https://upload.wikimedia.org/door.png)"
        _hw.save_json(self.state, st)
        code, out = self.build(review=True, drafts=True)
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["order"], ["edith-fixture"])
        story = data["stories"]["edith-fixture"]
        self.assertTrue(story["draft"])
        self.assertEqual(story["draftWhy"], ["the author signs it off"], "readers see what it waits on, not where")
        (rel, (bundle, key)), = data["pics"].items()
        self.assertEqual(bundle, "resources/pic/edith-fixture.json")
        uri = _hw.load_json(os.path.join(self.out, bundle))[key]
        self.assertRegex(uri, r"^data:image/(png|avif);base64,")
        self.assertFalse(os.path.isdir(os.path.join(self.out, "resources", "img")), "the deploy carries text only")

    def test_a_black_and_white_picture_goes_out_as_an_rgb_avif_that_chromium_decodes(self):
        if not shutil.which("sips"):
            self.skipTest("the hosted pictures use macOS sips")
        import random
        import struct
        import zlib
        random.seed(7)
        w, h = 240, 180                              # noise, so the AVIF comes out smaller than the PNG
        raw = b"".join(b"\x00" + bytes(random.randrange(256) for _ in range(w)) for _ in range(h))
        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        path = os.path.join(self.out, "gray.png")
        os.makedirs(self.out, exist_ok=True)
        with open(path, "wb") as fh:                 # colour type 0: one gray channel
            fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
        with tempfile.TemporaryDirectory() as tmp:
            mime, data = self.sb.hosted_bytes(path, ".png", tmp)
            if mime != "image/avif":
                self.skipTest("this Mac's sips writes no AVIF")
            out = os.path.join(tmp, "x.avif")
            with open(out, "wb") as fh:
                fh.write(data)
            space = subprocess.run(["sips", "-g", "space", out], capture_output=True, text=True).stdout
        self.assertIn("RGB", space)

    def test_a_bundle_splits_before_the_deploys_size_for_a_file(self):
        if not shutil.which("sips"):
            self.skipTest("the hosted pictures use macOS sips")
        os.makedirs(os.path.join(self.out, "resources", "img"), exist_ok=True)
        for n in ("a", "b"):
            tiny_png(os.path.join(self.out, "resources", "img", n + ".png"), 30, 20)
        keep, self.sb.BUNDLE_BYTES = self.sb.BUNDLE_BYTES, 10
        try:
            pics = self.sb.hosted_pictures(self.out, [("someone", {"resources/img/a.png", "resources/img/b.png"})], [])
        finally:
            self.sb.BUNDLE_BYTES = keep
        self.assertEqual(sorted(b for b, _ in pics.values()),
                         ["resources/pic/someone-1.json", "resources/pic/someone-2.json"])

    def test_a_review_copy_needs_only_the_authors_sign_off(self):
        self.assertEqual(self.land()[0], 0)
        code, out = self.build(review=True)
        self.assertEqual(self.data()["order"], [], "an unsigned story is not sent to reviewers")
        meta = _hw.load_json(self.project.path("project.json"))
        meta["review"] = {"author": "2026-10-05"}
        _hw.save_json(self.project.path("project.json"), meta)
        code, out = self.build(review=True)
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["order"], ["edith-fixture"])
        self.assertTrue(data["book"]["reviewCopy"])
        self.assertEqual(data["book"]["canonical"], "")
        self.assertIn('content="noindex"', read(os.path.join(self.out, "index.html")))
        places = _hw.load_json(os.path.join(self.out, "resources", "places.json"))
        self.assertFalse(places["published"], "the landmark guide never links a review copy")

    def test_a_picture_the_hosted_page_cannot_show_refuses_a_published_book(self):
        meta = _hw.load_json(self.project.path("project.json"))
        meta["review"] = {"author": "2026-10-05", "community": {"reader": "a reader", "date": "2026-10-05"}}
        _hw.save_json(self.project.path("project.json"), meta)
        with open(self.project.path("book", "01.txt"), "a", encoding="utf-8") as fh:
            fh.write("\n\n![A picture with no record. Someone, Public domain.](https://example.org/x.jpg)\n")
        code, out = self.build(publish=True, files=True)
        self.assertEqual(code, 1, out)
        self.assertIn("no local copy of the picture", out)
        code, out = self.build(files=True)
        self.assertEqual(code, 0, "a draft for the author still builds, and says so")
        self.assertIn("problem:", out)

    def test_a_folder_the_tool_did_not_make_is_never_emptied(self):
        os.makedirs(os.path.join(self.out, "resources"))
        with open(os.path.join(self.out, "resources", "keep.txt"), "w") as fh:
            fh.write("someone else's")
        code, out = self.build(files=True)
        self.assertEqual(code, 2, out)
        self.assertTrue(os.path.exists(os.path.join(self.out, "resources", "keep.txt")))

    def archive_dir(self):
        """A partner archive as build_web.py writes it: an issue in two parts, the names apart."""
        d = os.path.join(self.tmp, "archive-src")
        os.makedirs(d)
        page = {"s": 1, "l": "Page 1", "a": 99.0, "w": 3, "u": 0, "t": "Mrs. Edith Fixture", "fl": [], "so": [], "ix": {}}
        _hw.save_json(os.path.join(d, "issue-0-1.json"), {"slug": "x", "pages": [page]})
        _hw.save_json(os.path.join(d, "issue-0-2.json"), {"slug": "x", "pages": [dict(page, s=2)]})
        _hw.save_json(os.path.join(d, "names-1.json"), [{"n": "Edith Fixture", "k": "p", "m": [[0, 1, "Mrs. Edith Fixture"]]}])
        _hw.save_json(os.path.join(d, "archive.json"), {
            "title": "Fixture Archive", "credit": "Scans: Fixture Society", "creditUrl": "https://example.org/society",
            "tiers": [[98, "Agree", "hi"], [0, "Check", "lo"]],
            "issues": [{"id": 0, "title": "Fixture Weekly", "date": "1901", "files": ["issue-0-1.json", "issue-0-2.json"],
                        "pages": [{"s": 1, "l": "Page 1", "a": 99.0}]}],
            "shown": [0], "top": [], "nameFiles": ["names-1.json"]})
        return d

    def test_the_archive_is_a_site_of_its_own_that_links_back_to_the_book(self):
        import contextlib
        import io
        out = os.path.join(self.tmp, "archive-web")
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            code = self.sb.cmd_archive(self.archive_dir(), out, "https://example.org/book/", "Fixture Lives")
        self.assertEqual(code, 0, buf.getvalue())
        self.assertEqual(sorted(os.listdir(os.path.join(out, "resources", "archive"))),
                         ["archive.json", "issue-0-1.json", "issue-0-2.json", "names-1.json"])
        page = read(os.path.join(out, "index.html"))
        data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S)
                          .group(1).replace("<\\/", "</"))
        self.assertTrue(data["archive"]["standalone"])
        self.assertEqual(data["archive"]["book"], {"url": "https://example.org/book/", "title": "Fixture Lives"})
        self.assertEqual(data["stories"], {})
        self.assertIn('<meta name="robots" content="noindex">', page)      # unproofread: out of search engines

    def front_dir(self):
        """A partner's front page: one look, one portrait, one list by decade."""
        d = os.path.join(self.tmp, "front")
        for sub in ("looks", "fonts"):
            os.makedirs(os.path.join(d, sub), exist_ok=True)
        with open(os.path.join(d, "looks", "plain.css"), "w") as fh:
            fh.write(".plain-look{color:#111}")
        with open(os.path.join(d, "face.jpg"), "wb") as fh:
            fh.write(b"\xff\xd8\xff\xd9")
        _hw.save_json(os.path.join(d, "faces.json"), [{"k": "0:001-1", "i": 0, "s": 1, "n": "Ada Example", "c": "Seattle.", "src": "face.jpg"}])
        _hw.save_json(os.path.join(d, "front.json"), {
            "look": "plain", "title": "The Example Archive", "brand": "Example", "nav": [], "hero": {}, "search": {},
            "looks": {"plain": {"css": "plain.css", "hero": "wall", "sections": ["follow"], "fonts": []}},
            "wall": ["0:001-1", "0:999-9"], "follow": {"title": "Follow", "steps": []}, "footer": {"text": [], "links": []}})
        return d

    def test_an_archive_with_a_front_opens_on_it_and_one_without_is_unchanged(self):
        import contextlib
        import io
        src = self.archive_dir()
        plain, fronted = os.path.join(self.tmp, "aw-plain"), os.path.join(self.tmp, "aw-front")
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(self.sb.cmd_archive(src, plain), 0)
            self.sb.cmd_archive(src, fronted, front=self.front_dir())
        self.assertNotIn("AR.front", read(os.path.join(plain, "index.html")))
        html = read(os.path.join(fronted, "index.html"))
        self.assertIn("AR.front", html)
        self.assertIn(".plain-look", html)
        self.assertIn("<title>The Example Archive</title>", html)
        # a portrait the front names but faces.json lacks is reported, never shown as a blank tile
        self.assertIn("not in faces.json: 0:999-9", said.getvalue())
        data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1))
        self.assertEqual([w["n"] for w in data["archive"]["front"]["wall"]], ["Ada Example"])

    def test_an_archive_front_refuses_a_look_it_does_not_have(self):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(self.sb.cmd_archive(self.archive_dir(), os.path.join(self.tmp, "aw-x"), front=self.front_dir(), look="neon"), 2)
        self.assertIn('no look "neon"', said.getvalue())

    def test_a_book_sends_its_old_archive_addresses_to_the_archives_own_site(self):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            code = self.sb.cmd_build(self.tmp, "fixture", self.out, use_files=True,
                                     archive_url="https://example.org/archive/")
        self.assertEqual(code, 0, buf.getvalue())
        self.assertEqual(self.data()["archive"], {"title": "Archive", "nav": True, "url": "https://example.org/archive/"})
        self.assertFalse(os.path.exists(os.path.join(self.out, "resources", "archive")))
        self.assertIn('if (AR && AR.url && parts[0] === "archive"){ location.replace(', read(os.path.join(self.out, "index.html")))
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            self.sb.cmd_build(self.tmp, "fixture", self.out, use_files=True, archive_url="javascript:alert(1)")
        self.assertIn("is not a web address", buf.getvalue())

    def test_render_pictures_landmarks_and_each_paragraphs_sources(self):
        ctx = {"picture": lambda url, alt: "resources/img/x.jpg"}
        md = ("The house at [518 14th Avenue East](https://mchatai.com/seattle-landmarks/#/l/SL-0648) stood.\n\n"
              "![A house. Someone, Public domain.](https://example.org/a.jpg)\n\n"
              "[![A map.](file:///tmp/m.svg)](https://mchatai.com/seattle-landmarks/#/l/SL-0284)\n\n"
              "He came to Seattle in 1859 or soon after.")
        html_ = self.sb.render(md, ctx, [("He came to Seattle in 1859", [3, 12])], "w")
        self.assertIn('class="lm" data-l="SL-0648"', html_)
        self.assertIn('<figure><img data-src="resources/img/x.jpg"', html_,
                      "a copied picture is filled in by the page: from text on a hosted copy")
        self.assertIn('data-l="SL-0284"', html_)
        self.assertNotIn('class="lm" data-l="SL-0284"', html_, "a linked map is a picture, not a pinned phrase")
        self.assertIn('<a href="#/p/w/sources/3">3</a>,<a href="#/p/w/sources/12">12</a>', html_)
        self.assertEqual(ctx["places"], ["SL-0648", "SL-0284"])
        self.assertNotIn("javascript:", self.sb.render("Click [here](javascript:alert(1)).", {"picture": str}))
        self.assertIn('href="https://en.wikipedia.org/wiki/William_Grose_(pioneer)"',
                      self.sb.render("See [it](https://en.wikipedia.org/wiki/William_Grose_(pioneer)).", {"picture": str}))

    def test_a_part_says_where_its_people_arrived_and_takes_the_years_before_it(self):
        # The Bush family settled on Puget Sound in 1845, six years before Seattle began; the
        # author opened a part for them (2026-10-08). A dossier with no arrival event dates its
        # story from a birth year, which used to fall into the LAST part.
        parts = [{"title": "North of the Columbia", "from": 1844, "to": 1850, "arrivedIn": "on Puget Sound"},
                 {"title": "The settler town", "from": 1851, "to": 1888}, {"title": "Later", "from": 1889}]
        self.assertEqual(self.sb.part_for(1832, parts), 0, "a year before every part files into the first")
        self.assertEqual(self.sb.part_for(1845, parts), 0)
        self.assertEqual(self.sb.part_for(1859, parts), 1)
        self.assertEqual(self.sb.part_for(None, parts), 2, "no year at all still goes last")
        year, _ = self.sb.arrival(self.project, "Seattle")
        default = self.ENTRY
        try:
            type(self).ENTRY = json.loads(json.dumps(default))
            self.ENTRY["book"]["parts"] = [{"title": "First", "from": year, "to": year, "arrivedIn": "on Puget Sound"},
                                           {"title": "After", "from": year + 1}]
            code, out = self.build(files=True)
            self.assertEqual(code, 0, out)
            self.assertEqual(self.data()["stories"]["edith-fixture"]["arrivedIn"], "on Puget Sound")
        finally:
            type(self).ENTRY = default
        code, out = self.build(files=True)
        self.assertNotIn("arrivedIn", self.data()["stories"]["edith-fixture"], "a part that names no place adds nothing")

    def test_a_size_word_sizes_the_figure_and_never_shows_as_text(self):
        html_ = self.sb.render('![Moran. Public domain.](https://x.org/m.jpg "small")\n\nPlain [link](https://x.org "a title").',
                               {"picture": lambda url, alt: "resources/img/m.jpg"})
        self.assertIn('<figure class="size-small">', html_)
        self.assertNotIn("small", self.sb.plain('![a](https://x.org/a.jpg "small") words'))
        self.assertEqual(self.sb.render("![x](https://x.org/x.jpg \"huge\")", {"picture": lambda u, a: u}).count("size-"), 0,
                         "only the four size words are sizes")

    def test_years_portraits_and_first_sentences(self):
        self.assertEqual(self.sb.span("The Rainier Club, 1889 to 1904"), ("The Rainier Club", 1889, 1904))
        self.assertEqual(self.sb.span("Pioneer Square, 1859-1882"), ("Pioneer Square", 1859, 1882))
        self.assertEqual(self.sb.span("The 1909 election"), ("The 1909 election", None, None))
        names = ["Powell Barnett", "Powell S. Barnett"]
        self.assertTrue(self.sb.is_portrait("Powell Barnett, about 1950.", names))
        self.assertTrue(self.sb.is_portrait("Seattle City Councilmember Powell Barnett, June 1960", names))
        self.assertFalse(self.sb.is_portrait("Powell Barnett (second from left) shown the plans", names))
        self.assertFalse(self.sb.is_portrait("Powell Barnett Park, in Leschi.", names))
        self.assertFalse(self.sb.is_portrait("Carver Barnett, his grandson, 2001.", names))
        self.assertEqual(self.sb.first_sentence("In 1947 she began teaching at Frank B. Cooper School. Then more."),
                         "In 1947 she began teaching at Frank B. Cooper School.")

    def test_arrival_is_the_earliest_arrival_that_names_the_place(self):
        d = _hw.load_json(self.project.path("dossier.json"))
        d["events"] = [{"id": "a", "date": "1885", "what": "Moved to Kansas.", "lifeStage": "arrival"},
                       {"id": "b", "date": "1890", "what": "Arrived in Seattle.", "lifeStage": "arrival"},
                       {"id": "c", "date": "1870", "what": "Born.", "lifeStage": "birth"}]
        _hw.save_json(self.project.path("dossier.json"), d)
        self.assertEqual(self.sb.arrival(self.project, "Seattle")[0], 1890)
        d["events"] = [e for e in d["events"] if e["id"] == "a"]
        _hw.save_json(self.project.path("dossier.json"), d)
        self.assertEqual(self.sb.arrival(self.project, "Seattle")[0], 1885)

    def test_someone_born_in_the_place_arrived_at_birth(self):
        d = _hw.load_json(self.project.path("dossier.json"))
        d["lifespan"] = {"born": "1921-03-08"}
        d["events"] = [{"id": "e1", "date": "1921-03-08", "what": "Born in Seattle to a pioneer family.", "lifeStage": "youth"},
                       {"id": "e30", "date": "1944", "what": "Came back to Seattle from Washington, D.C.", "lifeStage": "arrival"},
                       {"id": "e2", "date": "1930", "what": "A Seattle school.", "lifeStage": "youth"}]
        _hw.save_json(self.project.path("dossier.json"), d)
        self.assertEqual(self.sb.arrival(self.project, "Seattle"), (1921, "born in Seattle (e1)"))
        d["events"][0]["what"] = "Born in Washington, D.C."      # born elsewhere: the arrival stands
        _hw.save_json(self.project.path("dossier.json"), d)
        self.assertEqual(self.sb.arrival(self.project, "Seattle")[0], 1944)


class QuizOnPage(FixtureCase):
    """series_book.py: a chapter's quiz/NN.json (a quiz set v2) under its text as the quiz-block component,
    only when the story or the book opts in (Phase QL.4). Without the flag or the files, the page is byte
    for byte what it was. The fixture is SeriesBook's, set up here without rerunning its tests."""

    ENTRY = SeriesBook.ENTRY
    SET = {"schema": "quiz-set.v2", "id": "qs-fixture-1", "title": "Edith Fixture · Water Street", "chapter": 1,
           "questions": [
               {"id": "q1", "type": "mc", "question": "Where did Edith Fixture buy her lot in 1893?",
                "options": ["On Water Street", "On Mill Street", "Beside the church", "In Ohio"],
                "correctAnswer": "On Water Street", "explanation": "Her letter to her sister says so.",
                "concept": "the Water Street lot", "source": {"chapter": 1, "quote": "I have bought the lot on Water Street"},
                "validation": {"checks": ["structure", "grounded", "blind_open_book"]}, "tags": ["lot"]},
               {"id": "q2", "type": "short", "question": "What did the men at the mill tell her?",
                "rubric": [{"point": "That a woman could not keep a house of twenty boarders."}],
                "modelAnswer": "They said a woman could not keep a house of twenty boarders.", "concept": "the doubters"},
               {"id": "q3", "type": "order", "question": "A kind of question the page cannot play yet."}]}

    def setUp(self):
        super().setUp()
        built_book_and_fake_storymaker(self)
        import maps
        import series_book
        self.sb = series_book
        self.entry = json.loads(json.dumps(self.ENTRY))
        self._entry = series_book.series_entry
        series_book.series_entry = lambda sid: (self.entry if sid == "fixture" else None, "Seattle")
        self.out = os.path.join(self.tmp, "web")
        self._basemap = maps.basemap
        maps.basemap = lambda project, source=None: ({"streets": [], "water": [], "hoods": []}, "fixture")

    def tearDown(self):
        import maps
        maps.basemap = self._basemap
        self.sb.series_entry = self._entry
        super().tearDown()

    build = SeriesBook.build
    data = SeriesBook.data

    def page(self):
        return read(os.path.join(self.out, "index.html"))

    def flag(self, value):
        meta = _hw.load_json(self.project.path("project.json"))
        if value is None:
            meta.pop("quizOnPage", None)
        else:
            meta["quizOnPage"] = value
        _hw.save_json(self.project.path("project.json"), meta)

    def save_quiz(self, n, body):
        path = self.project.path("quiz", f"{n:02d}.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body if isinstance(body, str) else json.dumps(body))

    def chapters(self):
        return self.data()["stories"]["edith-fixture"]["chapters"]

    def test_without_the_flag_or_the_files_the_page_is_unchanged(self):
        code, out = self.build(files=True)
        self.assertEqual(code, 0, out)
        before = self.page()
        self.assertNotIn("quiz-block", before)
        self.save_quiz(1, self.SET)                     # a quiz file, no flag
        self.assertEqual(self.build(files=True)[0], 0)
        self.assertEqual(self.page(), before)
        os.remove(self.project.path("quiz", "01.json"))
        self.flag(True)                                 # the flag, no quiz file
        self.assertEqual(self.build(files=True)[0], 0)
        self.assertEqual(self.page(), before)

    def test_opted_in_a_chapter_shows_its_quiz_under_its_text(self):
        self.save_quiz(1, {"ok": True, "set": self.SET, "report": {}})    # the service's whole reply reads too
        self.flag(True)
        code, out = self.build(files=True)
        self.assertEqual(code, 0, out)
        self.assertIn("quizzes: 1 chapter(s)", out)
        chs = self.chapters()
        quiz = chs[0]["quiz"]
        self.assertEqual((quiz["schema"], quiz["id"]), ("quiz-set.v2", "qs-fixture-1"))
        self.assertEqual([q["id"] for q in quiz["questions"]], ["q1", "q2"], "a type the block cannot play stays off")
        self.assertNotIn("validation", quiz["questions"][0])
        self.assertEqual(quiz["questions"][0]["source"]["quote"], "I have bought the lot on Water Street")
        self.assertNotIn("quiz", chs[1], "chapter 2 has no quiz file")
        page = self.page()
        self.assertIn('customElements.define("quiz-block"', page)
        self.assertIn("Check yourself", page)
        # The component's own comments mention </script>: inlined, they must not close the page's script,
        # so the whole component is one script element, after the page's own.
        from html.parser import HTMLParser

        class Scripts(HTMLParser):
            def __init__(self):
                super().__init__()
                self.bodies, self.inside = [], False

            def handle_starttag(self, tag, attrs):
                if tag == "script":
                    self.inside = True
                    self.bodies.append("")

            def handle_endtag(self, tag):
                if tag == "script":
                    self.inside = False

            def handle_data(self, data):
                if self.inside:
                    self.bodies[-1] += data
        parsed = Scripts()
        parsed.feed(page)
        whole = [i for i, b in enumerate(parsed.bodies)
                 if 'customElements.define("quiz-block"' in b and "// END mchatai-web-components: ui.quiz-block" in b]
        self.assertEqual(len(parsed.bodies), 4, "data, the page's script, the component, its mount")
        self.assertEqual(whole, [2])

    def test_the_book_opts_in_and_a_story_may_opt_out(self):
        self.save_quiz(2, dict(self.SET, id=None, chapter=2))
        self.entry["book"]["quizOnPage"] = True
        self.assertEqual(self.build(files=True)[0], 0)
        quiz = self.chapters()[1]["quiz"]
        self.assertEqual(quiz["id"], "edith-fixture-ch02", "a set without a usable id gets the chapter's")
        self.flag(False)
        self.assertEqual(self.build(files=True)[0], 0)
        self.assertNotIn("quiz", self.chapters()[1])
        self.assertNotIn("quiz-block", self.page())

    def test_a_broken_quiz_file_or_a_missing_component_is_a_problem(self):
        self.flag(True)
        self.save_quiz(1, "{not json")
        self.save_quiz(2, {"title": "a v1 quiz", "questions": []})
        code, out = self.build(files=True)
        self.assertEqual(code, 0, "a draft still builds, and says so")
        self.assertIn("quiz/01.json cannot be read", out)
        self.assertIn("quiz/02.json is not a quiz-set.v2 set", out)
        self.assertNotIn("quiz-block", self.page())
        self.save_quiz(1, self.SET)
        with mock.patch.object(self.sb, "quiz_block_source", return_value=None):
            code, out = self.build(files=True)
        self.assertIn("the quiz-block component is missing", out)
        self.assertNotIn("quiz", self.chapters()[0])
        self.assertNotIn("quiz-block", self.page())

    def test_a_chapter_is_matched_by_its_title_then_by_its_place(self):
        titles = [c["title"] for c in _hw.load_json(self.project.path("book", "manifest.json"))["chapters"] if c.get("n")]
        self.assertEqual(self.sb.chapter_numbers(self.project, [{"title": t} for t in titles]), [1, 2])
        self.assertEqual(self.sb.chapter_numbers(self.project, [{"title": "Renamed by the author"}, {"title": titles[1]}]),
                         [1, 2])
        self.assertEqual(self.sb.chapter_numbers(self.project, [{"title": "Who's who"}, {"title": titles[0]},
                                                                {"title": titles[1]}]), [None, 1, 2])


class PodcastOnPage(QuizOnPage):
    """ED.8: a chapter's checked podcast script under its text, read by the reader's own browser voices."""
    # The quiz tests run once, in QuizOnPage; this class reuses only its fixture and helpers.
    test_opted_in_a_chapter_shows_its_quiz_under_its_text = None
    test_the_book_opts_in_and_a_story_may_opt_out = None
    test_a_broken_quiz_file_or_a_missing_component_is_a_problem = None
    test_a_chapter_is_matched_by_its_title_then_by_its_place = None
    SCRIPT = {"schema": "podcast-script.v1", "id": "pod-1", "title": "Water Street",
              "sections": [{"heading": "Hook", "lines": [
                  {"id": "L1", "speaker": "teacher", "text": "She bought the lot on Water Street."},
                  {"id": "L2", "speaker": "learner", "text": "Why there?"},
                  {"id": "L3", "speaker": "narrator", "text": "A speaker the player does not voice."}]}],
              "text": "TEACHER: …", "validation": {"checks": ["speakers", "numbers", "lines_supported"]}}

    def pflag(self, value):
        meta = _hw.load_json(self.project.path("project.json"))
        meta["podcastOnPage"] = value
        _hw.save_json(self.project.path("project.json"), meta)

    def save_podcast(self, n, body):
        path = self.project.path("podcast", f"{n:02d}.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body if isinstance(body, str) else json.dumps(body))

    def scripts(self):
        from html.parser import HTMLParser

        class Scripts(HTMLParser):
            def __init__(self):
                super().__init__()
                self.bodies, self.inside = [], False

            def handle_starttag(self, tag, attrs):
                if tag == "script":
                    self.inside = True
                    self.bodies.append("")

            def handle_endtag(self, tag):
                if tag == "script":
                    self.inside = False

            def handle_data(self, data):
                if self.inside:
                    self.bodies[-1] += data
        parsed = Scripts()
        parsed.feed(self.page())
        return parsed.bodies

    def test_without_the_flag_or_the_files_the_page_is_unchanged(self):
        code, out = self.build(files=True)
        self.assertEqual(code, 0, out)
        before = self.page()
        self.save_podcast(1, self.SCRIPT)               # a podcast file, no flag
        self.assertEqual(self.build(files=True)[0], 0)
        self.assertEqual(self.page(), before)
        self.assertNotIn("podcast-player", before)

    def test_opted_in_a_chapter_can_be_listened_to(self):
        self.save_podcast(1, {"ok": True, "script": self.SCRIPT, "report": {}})   # the service's whole reply reads too
        self.pflag(True)
        code, out = self.build(files=True)
        self.assertEqual(code, 0, out)
        self.assertIn("podcasts: 1 chapter(s)", out)
        pod = self.chapters()[0]["podcast"]
        self.assertEqual([l["speaker"] for l in pod["sections"][0]["lines"]], ["teacher", "learner"], "only the two voices")
        self.assertNotIn("validation", pod)
        self.assertNotIn("podcast", self.chapters()[1])
        page = self.page()
        self.assertIn("Listen to this chapter", page)
        bodies = self.scripts()
        self.assertEqual(len(bodies), 4, "data, the page's script, the component, its mount")
        self.assertIn('customElements.define("podcast-player"', bodies[2])
        self.assertIn("// END mchatai-web-components: ui.podcast-player", bodies[2])

    def test_an_unchecked_script_is_refused_and_both_mount_in_order(self):
        self.pflag(True)
        self.flag(True)
        self.save_podcast(1, dict(self.SCRIPT, validation={"checks": ["speakers"]}))
        code, out = self.build(files=True)
        self.assertIn("is not a checked podcast-script.v1", out)
        self.assertNotIn("podcast-player", self.page())
        self.save_podcast(1, self.SCRIPT)
        self.save_quiz(1, self.SET)
        self.assertEqual(self.build(files=True)[0], 0)
        bodies = self.scripts()
        self.assertEqual(len(bodies), 6, "data, page, quiz component + mount, podcast component + mount")
        self.assertIn('customElements.define("quiz-block"', bodies[2])
        self.assertIn('customElements.define("podcast-player"', bodies[4])
        with mock.patch.object(self.sb, "podcast_player_source", return_value=None):
            code, out = self.build(files=True)
        self.assertIn("the podcast-player component is missing", out)
        self.assertNotIn("podcast", self.chapters()[0])


class Survey(unittest.TestCase):
    """survey.py: the long list's pure parts. Leads, not members (2026-10-05)."""

    def setUp(self):
        import survey
        self.sv = survey

    def test_an_archive_adds_its_pages_to_people_on_the_list_and_never_adds_a_person(self):
        d = tempfile.mkdtemp()
        try:
            reg = os.path.join(d, "register")
            os.makedirs(reg)
            page = {"issue": 0, "sheet": 9, "year": 1909, "title": "Fixture Weekly", "date": "1909", "label": "Page 9",
                    "context": "12. NETTIE J. ASBERRY. Teacher of Piano Forte."}
            _hw.save_json(os.path.join(reg, "people.json"), [
                {"pid": "p1", "spellings": ["NETTIE J. ASBERRY"], "publishers": ["Cayton"], "mentions": [page]},
                {"pid": "p2", "spellings": ["H. Harris"], "publishers": ["Cayton"], "mentions": [dict(page, sheet=11)]},
                {"pid": "p3", "spellings": ["B. F. Tutt"], "publishers": ["Cayton"], "mentions": [dict(page, sheet=15)]}])
            _hw.save_json(os.path.join(reg, "matches.json"), [
                {"pid": "p1", "longList": "Nettie Craig Asberry", "same": "yes"},
                {"pid": "p2", "longList": "Homer Harris", "same": "no"}])      # born 1916: a name alone is not him
            _hw.save_json(os.path.join(d, "survey.json"), {"people": [{"name": "Nettie Craig Asberry"}, {"name": "Homer Harris"}]})
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(self.sv.cmd_archive(d, reg, "https://example.org/archive"), 0)
            people = _hw.load_json(os.path.join(d, "survey.json"))["people"]
            self.assertEqual([p["name"] for p in people], ["Nettie Craig Asberry", "Homer Harris"])   # Tutt is not added
            self.assertEqual(people[0]["archive"]["pages"][0]["url"], "https://example.org/archive/#/archive/0/9")
            self.assertEqual(people[0]["archive"]["pages"][0]["quote"], page["context"])
            self.assertNotIn("archive", people[1])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_place_lens_tells_a_life_here_from_a_visit(self):
        # Lawrence, 2026-10-08: "people who lived and worked in Seattle (not just people who passed
        # through) and the significant places that they lived and worked."
        lens = self.sv.place_lens(["Edith Fixture came to Seattle in 1902. She opened a barbershop at 1520 Jackson "
                                   "Street. In 1912 she moved to Fixtureville, Oregon. She opened a bank at 40 Main Street."],
                                  ["Seattle"], born=1880, died=1950)
        self.assertEqual(self.sv.life_of(lens), "lived and worked")
        self.assertEqual(lens["from"], 1902)
        names = [x["name"] for x in lens["places"]]
        self.assertIn("1520 Jackson Street", names)
        self.assertNotIn("40 Main Street", names, "after the move away, the places are not Seattle's")
        visit = self.sv.place_lens(["Della Visitor performed in Seattle in 1950 on a national tour."], ["Seattle"])
        self.assertEqual(self.sv.life_of(visit), "passed through")
        chief = self.sv.place_lens(["Bush befriended Chief Seattle and lived among the Nisqually."], ["Seattle"])
        self.assertEqual(self.sv.life_of(chief), "", "the chief is not the city")
        org = self.sv.place_lens(["In Seattle she founded the Fixture Charity Club and taught at the Fixture School."], ["Seattle"])
        self.assertEqual([x["name"] for x in org["places"]], ["Fixture School"], "a club she founded is an organisation, a school she taught AT a place")

    def test_the_landmark_guide_names_its_black_residents_and_takes_the_authors_seeds(self):
        text = ("Richard and Mildred Fixture met at the plant in 1962. He was a Black engineer from Mississippi. "
                "The Fixtures ran their company out of unit 9 and lived in the next apartment. Matthew Hudson, a Black teacher, "
                "was vice president. "
                "The building faces the Black Ball Line dock.")
        found, _ = self.sv.guide_people(text)
        self.assertEqual(set(found), {"Matthew Hudson"}, "a couple named together leaves 'He' unresolved; a line is not a person")
        rows = self.sv.guide_rows({"id": "SL-9999", "name": "Fixture Hall", "text": text}, lambda lid: "https://x.org/#/l/" + lid,
                                  ["Richard Fixture"])
        richard = next(r for r in rows if r["name"] == "Richard Fixture")
        self.assertEqual(self.sv.life_of(richard["lens"]), "lived and worked",
                         "'a Black engineer from Mississippi' says where he came from; it does not take him away from the landmark")
        self.assertEqual(richard["lens"]["places"][0]["landmark"], "SL-9999")
        self.assertEqual(richard["source"]["site"], "Seattle Landmarks")

    def test_a_guide_spelling_joins_the_story_it_names(self):
        stories = os.path.join(tempfile.mkdtemp(), "stories")
        os.makedirs(os.path.join(stories, "william-grose"))
        with open(os.path.join(stories, "william-grose", "dossier.json"), "w") as fh:
            json.dump({"subject": "William Grose", "aliases": ["William Gross", "Grose"]}, fh)
        self.assertEqual(self.sv.canonical_names(stories), {"william gross": "William Grose"})

    def test_life_dates_read_every_form_the_encyclopedias_use(self):
        self.assertEqual(self.sv.life_dates("1883-1971"), (1883, 1971, False))
        self.assertEqual(self.sv.life_dates("b. 1946"), (1946, None, True))
        self.assertEqual(self.sv.life_dates("1986-  "), (1986, None, True))
        self.assertEqual(self.sv.life_dates("1812-?"), (1812, None, False))
        self.assertEqual(self.sv.life_dates("1835?-1860?"), (1835, 1860, False))

    def test_one_person_under_two_spellings_is_one_row(self):
        rows = [
            {"name": "Norman B. Rice", "born": 1943, "died": None, "living": True, "summary": "a",
             "source": {"site": "HistoryLink", "url": "u1", "title": "Rice, Norman B. (b. 1943)"}},
            {"name": "Norm Rice", "born": 1943, "died": None, "living": True, "summary": "b",
             "source": {"site": "BlackPast", "url": "u2", "title": "Norm Rice (1943-  )"}},
            {"name": "Emanuel Lopes", "born": 1812, "died": 1895, "living": False,
             "source": {"site": "BlackPast", "url": "u3", "title": "Emanuel Lopes (1812-1895)"}},
            {"name": "Manuel Lopes", "born": 1812, "died": None, "living": False,
             "source": {"site": "HistoryLink", "url": "u4", "title": "Lopes, Manuel (1812-?)"}},
            {"name": "Horace Roscoe Cayton Sr.", "born": 1859, "died": 1940, "living": False,
             "source": {"site": "HistoryLink", "url": "u5", "title": "x"}},
            {"name": "Horace R. Cayton Jr.", "born": 1903, "died": 1970, "living": False,
             "source": {"site": "HistoryLink", "url": "u6", "title": "y"}},
            {"name": "Zoe Dusanne", "born": 1884, "died": 1972, "living": False,
             "source": {"site": "HistoryLink", "url": "u7", "title": "Dusanne, Zoe (1884-1972)"}},
            {"name": "Zoë Dusanne", "born": 1884, "died": 1972, "living": False,
             "source": {"site": "BlackPast", "url": "u8", "title": "Zoë Dusanne (1884-1972)"}},
        ]
        people = self.sv.merge(rows)
        self.assertEqual(len(people), 5, [p["names"] for p in people])
        lopes = next(p for p in people if "Manuel Lopes" in p["names"])
        self.assertEqual(lopes["died"], 1895)

    def test_a_son_or_grandson_with_the_same_name_is_not_our_story(self):
        tmp = tempfile.mkdtemp(prefix="hw-survey-")
        try:
            root = os.path.join(tmp, "john-t-gayton")
            os.makedirs(os.path.join(root, "book"))
            _hw.save_json(os.path.join(root, "project.json"), {"slug": "john-t-gayton", "subject": "John Thomas Gayton"})
            _hw.save_json(os.path.join(root, "dossier.json"), {"subject": "John Thomas Gayton",
                          "aliases": ["John T. Gayton"], "lifespan": {"born": "", "died": "1954"}})
            _hw.save_json(os.path.join(root, "book", "manifest.json"), {"chapters": []})
            people = [{"name": n, "names": [n], "born": b} for n, b in
                      (("John T. Gayton", 1866), ("John Jacob Gayton", 1899), ("John Cyrus Gayton", 1931))]
            self.sv.status_of(people, tmp, [])
            self.assertEqual([p.get("status") for p in people], ["written", None, None])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_a_nickname_merges_only_with_the_same_birth_year(self):
        row = lambda n, b: {"name": n, "born": b, "died": None, "living": False,
                            "source": {"site": "x", "url": n, "title": n}}
        self.assertEqual(len(self.sv.merge([row("Sam Smith", 1922), row("Samuel J. Smith", 1922)])), 1)
        self.assertEqual(len(self.sv.merge([row("Sam Smith", 1922), row("Samuel Smith", 1950)])), 2)

    def test_notable_from_is_a_role_or_arrival_in_the_place_never_a_birth(self):
        text = ("Bruce Harrell was born in Seattle in 1958. He graduated from Garfield High School in 1976. "
                "In 2007 he was elected to the Seattle City Council. He became mayor of Seattle in 2022.")
        self.assertEqual(self.sv.notable_from(text, 1958, ["Seattle"])[0], 2007)
        self.assertEqual(self.sv.notable_from("Lopes arrived in Seattle in 1852 and opened a barbershop.", 1812,
                                              ["Seattle"])[0], 1852)
        self.assertIsNone(self.sv.notable_from("She was born in Seattle in 1957.", 1957, ["Seattle"]))

    def test_fields_come_from_the_summary(self):
        self.assertEqual(self.sv.field_of("a jazz pianist and bandleader"), "music")
        self.assertEqual(self.sv.field_of("the first Black mayor of Seattle"), "government & law")
        self.assertEqual(self.sv.field_of("pastor of Mount Zion Baptist Church"), "faith")


class Fetching(FixtureCase):
    def test_html_to_text_keeps_inline_words_together(self):
        import fetch
        title, text = fetch.html_to_text("<html><head><title>T &amp; U</title><script>var x=1</script></head>"
                                         "<body><p>He was <em>elected</em> wreck&shy;master in <b>1892</b>.</p>"
                                         "<p>Second&nbsp;paragraph.</p></body></html>")
        self.assertEqual(title, "T & U")
        self.assertIn("He was elected wreck\u00admaster in 1892.", text)
        self.assertIn("\n\nSecond paragraph.", text)
        self.assertNotIn("var x", text)

    def test_page_furniture_is_not_the_document(self):
        import fetch
        body = "She wrote for the paper every week, and the paper printed her stories. " * 6
        page = ("<html><head><title>T</title></head><body><header><nav>Home About Donate</nav>Banner</header>"
                "<div role='navigation'>Law Justice Watchdog</div><main><article><header><h1>Edith Fixture</h1></header>"
                f"<p>{body}</p><aside>Related people</aside></article></main><footer>Copyright Privacy</footer>"
                "<form><button>Subscribe</button></form></body></html>")
        _, text = fetch.html_to_text(page)
        for junk in ("Donate", "Banner", "Watchdog", "Related", "Copyright", "Subscribe"):
            self.assertNotIn(junk, text)
        self.assertTrue(text.startswith("Edith Fixture"), "an article's own header is its title")
        # No <main>/<article>: the whole page, minus the furniture.
        _, text = fetch.html_to_text(f"<html><body><nav>Menu</nav><div><p>{body}</p></div></body></html>")
        self.assertNotIn("Menu", text)
        self.assertIn("She wrote for the paper", text)

    def test_text_mode_reads_an_aiweb_reply_and_refuses_a_stub(self):
        import io
        import fetch
        reply = json.dumps({"status": "ok", "result": {"title": "A page", "text": " ".join(["word"] * 80)}})
        old = sys.stdin
        try:
            sys.stdin = io.StringIO(reply)
            rc = fetch.main(["fetch.py", "text", self.root, "--url", "https://example.invalid/a",
                             "--publisher", "Example", "--kind", "archive", "--license", "facts-only", "--id", "s20"])
            self.assertEqual(rc, 0)
            rec = self.project.sources["s20"]
            self.assertEqual((rec["via"], rec["title"], rec["words"]), ("aiweb", "A page", 80))
            sys.stdin = io.StringIO("Access denied.")
            rc = fetch.main(["fetch.py", "text", self.root, "--url", "https://example.invalid/b",
                             "--publisher", "Example", "--kind", "archive", "--license", "facts-only", "--id", "s21"])
            self.assertEqual(rc, 3, "a blocked page must never become a source")
            self.assertNotIn("s21", self.project.sources)
        finally:
            sys.stdin = old

    def test_plain_text_is_kept_whole_not_read_as_a_page(self):
        # archive.org serves a book's OCR as text/plain; read as HTML, a stray "<" in it swallowed
        # 70% of a volume (the George Bush scout, 2026-10-08).
        import email.message
        import fetch
        import urllib.request
        ocr = ("Bush settled on the prairie. " * 40) + "the sum <ere was paid " + ("The claim was confirmed at last. " * 40)
        self.assertTrue(fetch.is_plain_text("text/plain; charset=utf-8", "https://archive.org/download/x/x_djvu.txt", ocr))
        self.assertTrue(fetch.is_plain_text("", "https://archive.org/stream/x/x_djvu.txt", ocr))
        self.assertFalse(fetch.is_plain_text("text/plain", "https://x.org/a.txt", "<!DOCTYPE html><html><body>x</body></html>"))
        self.assertFalse(fetch.is_plain_text("text/html", "https://x.org/a", ocr))

        class Resp:
            def __init__(self):
                self.headers = email.message.Message()
                self.headers["Content-Type"] = "text/plain; charset=utf-8"

            def read(self, n=-1):
                return ocr.encode()

            def geturl(self):
                return "https://archive.org/download/x/x_djvu.txt"

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        real = urllib.request.urlopen
        urllib.request.urlopen = lambda req, timeout=None: Resp()
        try:
            rc = fetch.main(["fetch.py", "fetch", self.root, "https://archive.org/download/x/x_djvu.txt",
                             "--publisher", "Archive", "--kind", "book", "--license", "pd", "--id", "s30"])
        finally:
            urllib.request.urlopen = real
        self.assertEqual(rc, 0)
        self.assertTrue(read(self.project.path("sources", "s30.txt")).rstrip().endswith("The claim was confirmed at last."),
                        "every word after the stray '<' is kept")
        self.assertTrue(os.path.exists(self.project.path("sources", "s30.raw.txt")))

    def test_json_reply_yields_its_document_text(self):
        import fetch
        body = json.dumps({"/service/ndnp/x/0002.xml": {"full_text": "The Seattle Republican\nH. R. Cayton, Editor\nSusie Revels Cayton, Associate"}})
        self.assertEqual(fetch.json_text(body), "The Seattle Republican\nH. R. Cayton, Editor\nSusie Revels Cayton, Associate")
        self.assertIsNone(fetch.json_text(json.dumps({"results": [{"id": "x", "count": 3}]})))

    def test_meta_refresh_stub_names_its_target(self):
        import fetch
        stub = '<html><head><meta http-equiv="refresh" content="0; url=segregated.shtml"></head><body>Moved.</body></html>'
        self.assertEqual(fetch.meta_refresh_target(stub, "https://depts.washington.edu/civilr/segregated.htm"),
                         "https://depts.washington.edu/civilr/segregated.shtml")
        self.assertIsNone(fetch.meta_refresh_target("<html><body><p>A real page.</p></body></html>", "https://x.org/"))

    def test_bot_checks_are_recognised(self):
        import fetch
        self.assertTrue(fetch.is_challenge("<html><title>Just a moment...</title><div id=cf_chl_opt></div></html>"))
        self.assertFalse(fetch.is_challenge("<html><p>John T. Gayton waited tables at the Rainier Club.</p></html>"))

    def test_the_clock_is_shared_not_per_agent(self):
        import fetch
        self.assertNotIn("claude-501", fetch.clock_dir(), "a per-agent temp folder is not a shared clock")

    def test_requests_to_one_host_are_spaced(self):
        import fetch, time as _t, uuid as _u
        host = "test-" + _u.uuid4().hex[:8] + ".invalid"
        t0 = _t.time()
        fetch.throttle(host, 0.3)
        fetch.throttle(host, 0.3)
        self.assertGreaterEqual(_t.time() - t0, 0.29)

    def test_catalogue_record_fields_become_text(self):
        import fetch
        rec = json.dumps({"fields": [{"label": "Title", "value": "Thelma Dewitty, teacher"},
                                     {"label": "Date", "value": "1947"}, {"label": "Notes", "value": ""}]})
        self.assertEqual(fetch.json_text(rec), "Title: Thelma Dewitty, teacher\nDate: 1947")

    def test_quoted_titles_are_not_dialogue(self):
        self.assertTrue(voice_lint.is_title("The Seattle Republican"))
        self.assertTrue(voice_lint.is_title("Up From Slavery"))
        self.assertFalse(voice_lint.is_title("We will have a library in this town"))


class Offspin(unittest.TestCase):
    """fame.py: famous lives tied to places. Fictional people and places; no network."""

    ARTICLE = ("FIXTURE — fictional. Della Fixture was an American singer. Fixture was the first African-American "
               "woman to lead the Harbor Town Choral Society, which she did from 1931. She studied at Harbor Town "
               "High School from 1924 to 1928, and she sang every Saturday at the Blue Lantern Club on Water Street "
               "through the 1930s. She is buried at Hillside Cemetery in Far Valley.")

    def setUp(self):
        import fame
        self.fame = fame
        self.real = (fame.config, fame.landmarks)
        cfg = {"caps": {"people": 2, "candidatesToRead": 5, "sourcesPerPerson": 3, "tiesPerPerson": 8,
                        "vignetteWords": [10, 80], "pageviewMonths": 12},
               "tieKinds": ["studied", "performed", "buried", "lived"],
               "runs": [{"id": "fx-run", "identityTerms": ["African American", "African-American", "Black"],
                         "localTerms": ["Harbor Town"], "placeTerms": ["Water Street"], "landmarkPack": "fx",
                         "region": {"anchorLat": 47.6, "anchorLon": -122.3, "radiusKm": 40}}]}
        fame.config = lambda: cfg
        fame.landmarks = lambda run: {"FX-1": {"id": "FX-1", "name": "Harbor Town High School", "lat": 47.61,
                                               "lon": -122.31, "address": "1 School St"}}
        self.tmp = tempfile.mkdtemp(prefix="hw-fame-")
        self.run_dir = os.path.join(self.tmp, "run")
        root = os.path.join(self.run_dir, "della-fixture")
        os.makedirs(os.path.join(root, "sources"))
        _hw.save_json(os.path.join(self.run_dir, "candidates.json"), {"run": "fx-run", "candidates": []})
        with open(os.path.join(root, "sources", "wp.txt"), "w") as fh:
            fh.write(self.ARTICLE)
        _hw.save_json(os.path.join(root, "sources", "index.json"),
                      [{"id": "wp", "publisher": "Wikipedia", "kind": "encyclopedia", "license": "facts-only", "file": "sources/wp.txt"}])
        _hw.save_json(os.path.join(root, "project.json"),
                      {"slug": "della-fixture", "subject": "Della Fixture", "run": "fx-run", "identitySource": "wp",
                       "identityEvidence": "Fixture was the first African-American woman to lead the Harbor Town Choral Society"})
        self.ties = [
            {"id": "t1", "place": "Harbor Town High School", "landmark": "FX-1", "kind": "studied", "date": "1924-1928",
             "what": "studied at Harbor Town High School", "source": "wp",
             "evidence": "She studied at Harbor Town High School from 1924 to 1928"},
            {"id": "t2", "place": "Blue Lantern Club", "address": "Water Street", "kind": "performed", "date": "1930s",
             "what": "sang every Saturday", "source": "wp", "wikipedia": "Blue Lantern Club",
             "evidence": "she sang every Saturday at the Blue Lantern Club on Water Street"},
            {"id": "t3", "place": "Hillside Cemetery", "kind": "buried", "date": "", "source": "wp",
             "wikipedia": "Hillside Cemetery", "evidence": "She is buried at Hillside Cemetery in Far Valley"}]
        self.project = _hw.Project(root)
        self.write_ties()

    def tearDown(self):
        self.fame.config, self.fame.landmarks = self.real
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_ties(self):
        _hw.save_json(self.project.path("ties.json"), {"ties": self.ties})

    def rules(self):
        return {f["rule"] for f in self.fame.tie_findings(self.project) if f["severity"] == "hard"}

    def test_checked_ties_pass_and_an_undated_one_is_a_note(self):
        found = self.fame.tie_findings(self.project)
        self.assertEqual([f["rule"] for f in found if f["severity"] == "hard"], [])
        self.assertIn("tie_undated", {f["rule"] for f in found})

    def test_a_tie_needs_a_quote_that_names_its_place(self):
        self.ties[1]["evidence"] = "She is buried at Hillside Cemetery in Far Valley"
        self.write_ties()
        self.assertIn("tie_place_unnamed", self.rules())

    def test_a_tie_quote_must_be_verbatim_and_its_landmark_real(self):
        self.ties[0]["evidence"] = "She studied at Harbor Town High School from 1925 to 1928"
        self.ties[1]["landmark"] = "FX-404"
        self.write_ties()
        self.assertTrue({"quote_not_found", "landmark_unknown"} <= self.rules())

    def test_identity_needs_a_statement_of_identity(self):
        pj = _hw.load_json(self.project.path("project.json"))
        pj["identityEvidence"] = "She studied at Harbor Town High School from 1924 to 1928"
        _hw.save_json(self.project.path("project.json"), pj)
        self.assertIn("identity_term_missing", self.rules())

    def test_identity_may_come_from_another_fetched_source(self):
        with open(self.project.path("sources", "s2.txt"), "w") as fh:
            fh.write("FIXTURE. The Harbor Town Clarion profiled Della Fixture, an African American singer and "
                     "choir leader, in its spring issue of 1931, praising her Saturday performances at length.")
        rows = _hw.load_json(self.project.path("sources", "index.json"))
        rows.append({"id": "s2", "publisher": "Harbor Town Clarion", "kind": "news", "license": "pd", "file": "sources/s2.txt"})
        _hw.save_json(self.project.path("sources", "index.json"), rows)
        pj = _hw.load_json(self.project.path("project.json"))
        pj.update(identityEvidence="Della Fixture, an African American singer and choir leader, in its spring issue",
                  identitySource="s2")
        _hw.save_json(self.project.path("project.json"), pj)
        self.assertEqual(self.rules() & {"identity_missing", "identity_not_verbatim", "identity_term_missing"}, set())
        pj.pop("identityEvidence")
        _hw.save_json(self.project.path("project.json"), pj)
        self.assertIn("identity_missing", self.rules(), "a person with no recorded statement never passes")

    def test_identity_terms_respect_capitals(self):
        self.assertEqual(list(self.fame.term_hits("a black coat", ["Black"])), [])
        self.assertEqual(list(self.fame.term_hits("a Black newspaper", ["Black"])), ["Black"])
        self.assertEqual(list(self.fame.term_hits("an african-american choir", ["African-American"])), ["African-American"])

    def test_places_lists_landmarks_terms_and_named_places(self):
        found = self.fame.place_mentions(self.project, self.fame.run_config("fx-run"), self.fame.landmarks(None))
        kinds = {r["name"]: r["kind"] for r in found.values()}
        self.assertEqual(kinds.get("Harbor Town High School"), "landmark")
        self.assertEqual(kinds.get("Water Street"), "term")
        self.assertIn("Blue Lantern Club", kinds)
        self.assertIn("Hillside Cemetery", kinds)

    def test_merge_places_landmarks_and_articles_and_drops_far_places(self):
        import contextlib
        import io
        stub = {"Blue Lantern Club": (47.60, -122.33), "Hillside Cemetery": (46.5, -120.0)}   # ~170 km away
        with contextlib.redirect_stdout(io.StringIO()):
            self.fame.cmd_merge(self.run_dir, lookup=lambda titles: {t: stub[t] for t in titles if t in stub})
        out = _hw.load_json(os.path.join(self.run_dir, "places.json"))
        names = {p["name"]: p for p in out["places"]}
        self.assertEqual(names["Harbor Town High School"]["category"], "Landmark")
        self.assertEqual(names["Harbor Town High School"]["lat"], 47.61, "a landmark's coordinates come from the pack")
        self.assertEqual(names["Blue Lantern Club"]["category"], "Not a landmark")
        self.assertEqual([p["name"] for p in out["elsewhere"]], ["Hillside Cemetery"])
        with open(os.path.join(self.run_dir, "places.csv")) as fh:
            header = fh.readline().strip().split(",")
        self.assertEqual(header[:4], ["id", "name", "lat", "lon"], "the Ledger place-pack exporter reads these names")

    def test_merge_leaves_out_a_person_whose_ties_fail(self):
        import contextlib
        import io
        self.ties[0]["evidence"] = "nothing like this is in the article at all, not one word"
        self.write_ties()
        with contextlib.redirect_stdout(io.StringIO()):
            self.fame.cmd_merge(self.run_dir, lookup=lambda titles: {})
        out = _hw.load_json(os.path.join(self.run_dir, "places.json"))
        self.assertEqual(out["places"], [])
        self.assertEqual(len(out["skipped"]), 1)

    def test_sub_story_gate_has_a_ceiling_and_no_plan(self):
        _hw.save_json(self.project.chapter_path(1), {"chapter": 1, "title": "Della Fixture's Harbor Town",
                      "text": "She studied at Harbor Town High School from 1924 to 1928. " * 12,
                      "claims": [{"id": "c1", "kind": "fact", "source": "wp", "text": "studied",
                                  "evidence": "She studied at Harbor Town High School from 1924 to 1928"}]})
        rules = {f["rule"] for f in self.fame.vignette_findings(self.project, 1) if f["severity"] == "hard"}
        self.assertIn("over_ceiling", rules)
        self.assertNotIn("plan_chapter_missing", rules, "a sub-story has no plan and needs none")

    def test_sentences_drop_headings_and_split_paragraphs(self):
        self.assertEqual(self.fame.sentences("He sang. She played.\n\n== Early life ==\n\nHe was born in 1942"),
                         ["He sang.", "She played.", "He was born in 1942"])

    def test_place_names_stay_in_their_sentence(self):
        text = ("Her London flat at 23 Brook Street, London, has a plaque. The Charles H. Wright Museum honored her.\n"
                "It was rebranded as Handel Fixture House.\nThe Electric Lady Studio opened. "
                "In Seattle she sang at the Blue Lantern Club every week.")
        names = [self.fame.clean_name(m.group(1)) for rx in (self.fame.GENERIC, self.fame.STREET) for m in rx.finditer(text)]
        self.assertEqual(self.fame.clean_name("Central District Jimi Fixture Park", ["Central District"]), "Jimi Fixture Park")
        self.assertIn("Charles H. Wright Museum", names)
        self.assertFalse([n for n in names if "\n" in n or "House. The" in n], names)
        i = text.index("23 Brook Street")
        self.assertNotIn("Seattle", self.fame.sentence_of(text, i, i + 15))
        j = text.index("Blue Lantern Club")
        self.assertIn("Seattle", self.fame.sentence_of(text, j, j + 17))

    def test_month_window_is_whole_months(self):
        import datetime
        start, end, label = self.fame.month_window(12, today=datetime.date(2026, 10, 2))
        self.assertEqual(label, "2025-10..2026-09")
        self.assertEqual((start, end), ("2025100100", "2026093000"))


class ContentContracts(unittest.TestCase):
    def test_lint_rules_compile_and_landmark_rules_are_carried(self):
        rules = _hw.lint_rules()
        for r in rules:
            re.compile(r["pattern"], re.I)
            self.assertIn(r["severity"], ("hard", "soft"), r["id"])
        self.assertEqual(sum(1 for r in rules if r["origin"] == "landmark-v8"), 13)

    def test_every_rule_named_in_the_voice_is_enforced_somewhere(self):
        voice = read(os.path.join(_hw.HISTORY, "voice.md"))
        named = set()
        for bracket in re.findall(r"\[([a-z_, A-Za-z.0-9]+)\]", voice):
            named |= set(re.findall(r"\b[a-z]+(?:_[a-z]+)+\b", bracket))
        rule_ids = {r["id"] for r in _hw.lint_rules()}
        tools = "".join(read(os.path.join(HERE, f))
                        for f in os.listdir(HERE) if f.endswith(".py") and f != "test_tools.py")
        missing = sorted(n for n in named if n not in rule_ids and f'"{n}"' not in tools)
        self.assertEqual(missing, [], "voice.md names rules no tool enforces — a rule the lint does not encode is not proven by a clean lint")

    def test_content_files_parse(self):
        for name in ("thresholds.json", "series.json", "lint-rules.json"):
            json.loads(read(os.path.join(_hw.HISTORY, name)))
        for name in os.listdir(os.path.join(_hw.HISTORY, "schemas")):
            json.loads(read(os.path.join(_hw.HISTORY, "schemas", name)))

    def test_no_machine_paths_in_tools(self):
        for f in os.listdir(HERE):
            if f.endswith(".py") and f != "test_tools.py":
                self.assertNotIn("/Users/", read(os.path.join(HERE, f)), f)


# ── domains (history/domains/, 2026-10-16) ───────────────────────────────────

PIVOTAL = os.path.join(_hw.DOMAINS, "pivotal-history")


class DomainCase(FixtureCase):
    """The demo project, joined to the pivotal-history domain."""

    def setUp(self):
        super().setUp()
        self.set_domain("pivotal-history")

    def set_domain(self, domain):
        p = self.project.path("project.json")
        meta = json.loads(read(p))
        if domain:
            meta["domain"] = domain
        else:
            meta.pop("domain", None)
        _hw.save_json(p, meta)

    def set_pov(self, pov):
        d = self.project.dossier
        d.setdefault("computed", {})["pov"] = pov
        _hw.save_json(self.project.path("dossier.json"), d)

    def chapter(self, text, passages=(), anchors=()):
        """Chapter 3: `text`, with one claim anchored on each of `anchors`."""
        claims = [{"id": f"p{i}", "text": a, "source": "s1", "kind": "fact", "anchor": a,
                   "evidence": "Mrs. Fixture came to Harbor Town from Ohio in 1890 and opened her boarding house"}
                  for i, a in enumerate(anchors, 1)]
        _hw.save_json(self.project.chapter_path(3), {"chapter": 3, "text": text, "claims": claims,
                                                     "passages": list(passages)})

    def voice(self):
        return voice_lint.chapter_findings(self.project, 3)


L1_TEXT = ("Edith Fixture reached Harbor Town in 1890.\n\n"
           "Had you stood on Water Street that spring, the mill whistle would have reached you from the river. "
           "In front of you stands the lot she bought.\n\n"
           "Fixture opened her house in 1893. It cost four hundred dollars, and it lodged twenty-two men from the "
           "mills. In 1901 Fixture was elected president of the Ladies' Library Association, with eleven of the "
           "fourteen votes cast. She promised one hundred books from her own shelves for its reading room in the "
           "old bank building, which opened on the first of June.")
L1_PASSAGE = {"mode": "L1", "from": "Had you stood on Water Street", "to": "the lot she bought."}
L1_ANCHORS = ["reached Harbor Town in 1890", "the mill whistle would have reached you",
              "In front of you stands the lot", "Fixture opened her house in 1893"]


class DomainOverlay(DomainCase):
    def test_a_domain_project_reads_the_overlay_and_a_plain_one_the_base(self):
        t = _hw.thresholds(self.project)
        self.assertTrue(t["eventEvidenceRequired"])
        self.assertIn("pov", t)
        self.assertEqual(t["minQuoteWords"], _hw.thresholds()["minQuoteWords"])   # a base key holds
        self.set_domain(None)
        self.assertEqual(_hw.thresholds(self.project), _hw.thresholds())
        self.assertEqual(_hw.lint_rules(self.project), _hw.lint_rules())

    def test_a_domain_adds_rules_and_removes_none(self):
        base = {r["id"] for r in _hw.lint_rules()}
        mine = {r["id"] for r in _hw.lint_rules(self.project)}
        self.assertTrue(base < mine)
        self.assertIn("undeclared_immersive", mine)

    def test_an_unknown_domain_is_an_error_not_the_base(self):
        self.set_domain("no-such-domain")
        with self.assertRaises(SystemExit):
            _hw.thresholds(self.project)


EXPLAINER = os.path.join(_hw.DOMAINS, "explainer")


class ExplainerDomain(DomainCase):
    """domains/explainer: the engine's fact sentences unchanged, the explanation the writer's own."""

    def setUp(self):
        super().setUp()
        self.set_domain("explainer")
        p = self.project.path("project.json")
        meta = json.loads(read(p))
        meta["voice"] = 2
        _hw.save_json(p, meta)

    def found(self, text, hard_only=True):
        return self.rules(voice_lint.phrase_findings(text, voice_lint.compiled_rules(project=self.project)), hard_only)

    def test_it_reads_its_overlay_and_keeps_every_base_rule(self):
        t = _hw.thresholds(self.project)
        self.assertEqual(t["pov"]["modes"], ["L0"])
        self.assertEqual(t["writer"]["maxShare"], 0.8)
        self.assertEqual(t["minQuoteWords"], _hw.thresholds()["minQuoteWords"])
        base = {r["id"] for r in _hw.lint_rules()}
        mine = {r["id"] for r in _hw.lint_rules(self.project)}
        self.assertTrue(base < mine)
        self.assertNotIn("reader_address", mine)            # an explainer talks to its reader

    def test_hype_is_hard_and_shorthand_for_a_mind_is_a_note(self):
        self.assertIn("hype_label", self.found("Attention was a game-changer for translation."))
        self.assertIn("hype_label", self.found("The Neural Engine is magic."))
        self.assertIn("dismissive_easy", self.found("Obviously the kernel is reused.", hard_only=False))
        self.assertIn("model_mind", self.found("The model knows what a leaf is.", hard_only=False))
        self.assertEqual(self.found("The model computes a score for each class."), set())

    def test_a_writers_sentence_may_teach_but_adds_no_number(self):
        anchor = "Mrs. Fixture came to Harbor Town"
        self.chapter("Mrs. Fixture came to Harbor Town from Ohio in 1890.\n\n"
                     "Think of a stencil sliding over the photo. You draw a box for each step.",
                     anchors=[anchor])
        self.assertEqual({f["rule"] for f in self.voice() if f["severity"] == "hard"}, set())
        self.chapter("Mrs. Fixture came to Harbor Town from Ohio in 1890.\n\n"
                     "Think of a stencil sliding over the photo, about 33 times a second.",
                     anchors=[anchor])
        self.assertIn("writer_specific", {f["rule"] for f in self.voice()})

    def test_its_own_measurements_are_a_source_kind_and_a_clean_licence(self):
        import fetch
        self.assertIn("measurement", fetch.KINDS)
        self.assertIn("paper", fetch.KINDS)
        self.assertIn("own", fetch.LICENSES)
        self.assertIn("own", _hw.thresholds(self.project)["licenceCleanClasses"])
        self.assertIn("Our own measurements", [g[0] for g in cite.GROUPS])

    def test_apples_documentation_is_read_from_its_render_json_as_whole_sentences(self):
        import fetch
        data = {"metadata": {"title": "alwaysDiscardsLateVideoFrames"}, "identifier": {"url": "doc://x"},
                "abstract": [{"type": "text", "text": "Indicates whether to drop video frames if they arrive late."}],
                "primaryContentSections": [
                    {"kind": "declarations", "declarations": [{"tokens": [{"text": "var "}, {"text": "alwaysDiscardsLateVideoFrames"},
                                                                          {"text": ": Bool"}]}]},
                    {"kind": "content", "content": [
                        {"type": "heading", "text": "Discussion"},
                        {"type": "paragraph", "inlineContent": [
                            {"type": "text", "text": "When the value of this property is "}, {"type": "codeVoice", "code": "true"},
                            {"type": "text", "text": ", the "}, {"type": "reference", "identifier": "doc://out"},
                            {"type": "text", "text": " immediately discards frames that arrive while the dispatch queue is busy."}]},
                        {"type": "aside", "style": "note", "content": [{"type": "paragraph", "inlineContent": [
                            {"type": "text", "text": "The default value is true."}]}]}]}],
                "references": {"doc://out": {"title": "AVCaptureVideoDataOutput"}}}
        text = fetch.json_text(json.dumps(data))
        self.assertIn("When the value of this property is true, the AVCaptureVideoDataOutput immediately discards", text)
        self.assertIn("var alwaysDiscardsLateVideoFrames: Bool", text)
        self.assertIn("Note: The default value is true.", text)
        self.assertEqual(text.split("\n", 1)[0], "alwaysDiscardsLateVideoFrames")
        self.assertEqual(fetch.docc_page_url("https://developer.apple.com/tutorials/data/documentation/coreai/model.json"),
                         "https://developer.apple.com/documentation/coreai/model")
        self.assertIsNone(fetch.docc_page_url("https://example.org/data.json"))

    def glossary(self, terms, assign, allow=()):
        d = self.project.dossier
        d["people"] = terms
        _hw.save_json(self.project.path("dossier.json"), d)
        plan = self.project.plan
        for c in plan.get("chapters", []):
            c["introduces"] = [name for name, n in assign.items() if int(c.get("n")) == n]
        plan["glossaryAllow"] = list(allow)
        _hw.save_json(self.project.path("plan.json"), plan)
        self.project = _hw.Project(self.project.root)

    def test_every_technical_name_is_a_glossary_entry(self):
        import explainer
        self.glossary([{"name": "graphics processing unit", "aliases": ["GPU"], "who": "a chip of many small cores"}],
                      {"graphics processing unit": 3}, allow=["iPhone"])
        text = "The GPU and the other GPUs on an iPhone run the ViT and the NPU's kernels."
        found = [f["message"] for f in explainer.term_findings(self.project, 3, {"text": text})]
        self.assertEqual(len(found), 2)
        self.assertTrue(any("'ViT'" in m for m in found) and any("'NPU'" in m for m in found))

    def test_a_diagram_caption_naming_a_later_chapter_term_is_held_like_the_text(self):
        import images
        self.glossary([{"name": "kernel", "who": "a small grid of weights"}], {"kernel": 2})
        rec = {"id": "img1", "kind": "diagram", "url": "https://storage.googleapis.com/mchatai-downloads/books/x/fig.png",
               "caption": "A kernel slides over the photo", "creditOverride": "Diagram by the author", "chapter": 1,
               "after": self.project.chapter(1)["text"].split("\n\n")[0].split(".")[0]}
        os.makedirs(self.project.path("images"), exist_ok=True)
        _hw.save_json(self.project.path("images", "index.json"), [rec])
        self.assertEqual([(f["rule"], f["severity"]) for f in images.image_findings(self.project) if f["rule"].endswith("later_term")],
                         [("image_caption_later_term", "hard")])
        rec["chapter"], rec["after"] = 2, self.project.chapter(2)["text"].split("\n\n")[0].split(".")[0]
        _hw.save_json(self.project.path("images", "index.json"), [rec])
        self.assertNotIn("image_caption_later_term", self.rules(images.image_findings(self.project), hard_only=False))

    def test_a_term_used_before_the_chapter_that_defines_it_is_hard(self):
        import storytelling
        self.glossary([{"name": "kernel", "who": "a small grid of weights"}], {"kernel": 2})
        found = storytelling.cast_findings(self.project, 1, {"text": "A kernel slides over the photo."})
        self.assertEqual([(f["rule"], f["severity"]) for f in found], [("cast_before_intro", "hard")])

    def test_the_introduction_may_name_the_map_pieces_and_nothing_else_early(self):
        # Plan §19.8: the introduction walks the whole map once by its real names before any chapter
        # teaches them. Only a map piece's own name (plan.route) is let through, and only in chapter 0.
        import storytelling
        self.glossary([{"name": "token", "aliases": ["tokens"], "who": "a piece of text"},
                       {"name": "transformer", "who": "a network built on attention"},
                       {"name": "DRAM", "aliases": ["memory"], "who": "off-chip main memory"},
                       {"name": "CUDA", "who": "NVIDIA's platform for its GPUs"}],
                      {"token": 2, "transformer": 1, "DRAM": 2, "CUDA": 2})
        plan = self.project.plan
        plan["route"] = {"inside": ["input", "tokens or patches", "transformer blocks"],
                         "under": ["kernels and drivers", "memory"], "keys": {"kernels and drivers": ["CUDA"]}}
        _hw.save_json(self.project.path("plan.json"), plan)
        self.project = _hw.Project(self.project.root)

        def early(n, text):
            return sorted(f["message"].split(" is named")[0] for f in storytelling.cast_findings(self.project, n, {"text": text})
                          if f["rule"] == "cast_before_intro")

        walk = "A photo becomes Tokens, the transformer blocks read them, and the kernels wait on memory."
        self.assertEqual(early(0, walk), [])
        self.assertEqual(early(0, walk + " The transformer is fed from DRAM by CUDA."), ["CUDA", "DRAM", "transformer"])
        self.assertEqual(early(1, "A photo becomes tokens in memory."), ["DRAM", "token"])

    def test_the_introduction_may_spell_out_a_map_pieces_acronym(self):
        # A piece named with an acronym (the KV cache) may be spelled out in the introduction, through its glossary
        # entry's aliases; the words inside it (key, value) stay its mention. A piece without one gains no aliases.
        import storytelling
        self.glossary([{"name": "KV cache", "aliases": ["key-value cache"], "who": "the stored keys and values"},
                       {"name": "key", "aliases": ["keys"], "who": "what a token offers"},
                       {"name": "kernel", "aliases": ["filter"], "who": "a small grid of weights"}],
                      {"KV cache": 2, "key": 2, "kernel": 2})
        plan = self.project.plan
        plan["route"] = {"inside": ["the loop and the KV cache"], "under": ["kernels and drivers"]}
        _hw.save_json(self.project.path("plan.json"), plan)
        self.project = _hw.Project(self.project.root)

        def early(n, text):
            return sorted(f["message"].split(" is named")[0] for f in storytelling.cast_findings(self.project, n, {"text": text})
                          if f["rule"] == "cast_before_intro")

        self.assertEqual(early(0, "The KV cache, short for key-value cache, waits on the kernels."), [])
        self.assertEqual(early(0, "The KV cache holds the keys. A filter slides."), ["kernel", "key"])
        self.assertEqual(early(1, "The key-value cache waits."), ["KV cache"])

    def test_every_chapter_carries_its_boxes(self):
        import explainer
        spoken = " ".join(["word"] * 70)
        good = ("Prose first.\n\nThe picture\n\nA stencil.\n\nSay it out loud\n\n" + spoken + "\n\nDraw it\n\nA box.\n\n"
                "From my platform\n\nOn my iPad, a number.\n\nCheck yourself\n\nWhat is a kernel? A grid of weights.\n\n"
                "Why is it cheap? It is reused.\n\nWhat slides? The kernel.")
        self.assertEqual(explainer.box_findings(self.project, 3, {"text": good}), [])
        short = good.replace(spoken, "Too short to say.")
        self.assertEqual([f["rule"] for f in explainer.box_findings(self.project, 3, {"text": short})], ["box_spoken_length"])
        rules = [f["rule"] for f in explainer.box_findings(self.project, 3, {"text": good.replace("Draw it\n\nA box.\n\n", "")
                                                                                     .replace(" The kernel.", "")})]
        self.assertEqual(rules, ["box_missing", "box_questions"])

    def test_the_map_box_names_a_piece_and_its_neighbour_in_any_ring(self):
        import explainer
        plan = self.project.plan
        plan["route"] = {"inside": ["input", "tokens or patches", "embeddings", "logits"],
                         "around": ["the person", "the app", "the harness", "the model", "tools and data"],
                         "under": ["framework and runtime", "chips", "memory"],
                         "loops": ["around"],
                         "keys": {"tokens or patches": ["token", "tokens", "patches"], "the harness": ["harness"],
                                  "tools and data": ["tool", "tools"], "the person": ["the person", "user"],
                                  "chips": ["GPU", "chips"]}}
        plan["boxes"] = {"required": ["Where we are", "Say it out loud", "Draw it", "From my platform", "Check yourself"],
                         "whereBox": "Where we are"}
        _hw.save_json(self.project.path("plan.json"), plan)
        self.project = _hw.Project(self.project.root)
        spoken = " ".join(["word"] * 70)

        def chapter(where):
            return ("Prose first.\n\nWhere we are\n\n" + where + "\n\nSay it out loud\n\n" + spoken + "\n\nDraw it\n\nA box.\n\n"
                    "From my platform\n\nOn my iPad, a number.\n\nCheck yourself\n\nWhat is a kernel? A grid of weights.\n\n"
                    "Why is it cheap? It is reused.\n\nWhat slides? The kernel.")

        def rules(where, n=3):
            return [f["rule"] for f in explainer.box_findings(self.project, n, {"text": chapter(where)})]

        self.assertEqual(rules("The text became tokens; now each gets embeddings."), [])          # inside
        self.assertEqual(rules("The harness hands the model its tool list."), [])                  # around
        self.assertEqual(rules("The GPU waits on memory."), [])                                    # under
        self.assertEqual(rules("The user starts it; the tools answer last."), [])                   # around's ends meet
        self.assertEqual(rules("The harness is everything around the call."), ["where_we_are"])    # no neighbour
        self.assertEqual(rules("A chapter about nothing on the map."), ["where_we_are"])
        self.assertEqual(rules("Logits and memory, unrelated."), ["where_we_are"])                  # different rings
        # The box is its first paragraph, not the chapter that follows it to the next box title.
        self.assertEqual(rules("A chapter about nothing on the map.\n\nLater prose: tokens, then embeddings."),
                         ["where_we_are"])
        # A chapter whose plan entry lights a piece must name that piece.
        plan["chapters"][0]["lights"] = ["the harness"]
        _hw.save_json(self.project.path("plan.json"), plan)
        self.project = _hw.Project(self.project.root)
        n = plan["chapters"][0]["n"]
        self.assertEqual(rules("The text became tokens; now each gets embeddings.", n), ["where_we_are"])
        self.assertEqual(rules("The harness hands the model its tool list.", n), [])

    def test_the_books_ceiling_is_shared_by_planned_length_not_by_facts(self):
        plan = self.project.plan
        for c, words_ in zip(plan["chapters"], (3000, 1000)):
            c["plannedWords"] = words_
        _hw.save_json(self.project.path("plan.json"), plan)
        self.project = _hw.Project(self.project.root)
        story = (self.project.dossier.get("computed") or {}).get("ceilingWords")
        if not story:
            self.skipTest("the fixture dossier has no computed ceiling")
        richness.validate_plan(self.project, write=True)
        got = [c["ceilingWords"] for c in _hw.Project(self.project.root).plan["chapters"]]
        self.assertEqual(got, [round(story * 0.75), round(story * 0.25)])
        del plan["chapters"][0]["plannedWords"]
        _hw.save_json(self.project.path("plan.json"), plan)
        rules = {f["rule"] for f in richness.validate_plan(_hw.Project(self.project.root), write=False)}
        self.assertIn("planned_words_missing", rules)

    def test_every_rule_the_domain_voice_names_is_enforced(self):
        voice = read(os.path.join(EXPLAINER, "voice.md"))
        named = set()
        for bracket in re.findall(r"\[([a-z_, A-Za-z.0-9]+)\]", voice):
            named |= set(re.findall(r"\b[a-z0-9]+(?:_[a-z0-9]+)+\b", bracket))
        named.add("readability")
        rule_ids = {r["id"] for r in _hw.lint_rules(self.project)}
        tools = "".join(read(os.path.join(HERE, f))
                        for f in os.listdir(HERE) if f.endswith(".py") and f != "test_tools.py")
        missing = sorted(n for n in named if n not in rule_ids and f'"{n}"' not in tools)
        self.assertEqual(missing, [])


class OldDates(unittest.TestCase):
    def test_years_before_1500_and_bc(self):
        cases = {"52 BC": -52, "c. 332 BCE": -332, "AD 9": 9, "9 AD": 9, "1223": 1223, "1223-05-31": 1223,
                 "31 May 1223": 1223, "4 June 1942": 1942, "1890s": 1890, "1892-11-08": 1892, "": None, "spring": None}
        for date, year in cases.items():
            self.assertEqual(richness.year_of(date), year, date)

    def test_bc_years_sort_in_order(self):
        self.assertLess(richness.year_of("52 BC"), richness.year_of("51 BC"))


class PointOfView(DomainCase):
    def test_a_declared_earned_anchored_passage_passes(self):
        self.set_pov("L0+L1")
        self.chapter(L1_TEXT, [L1_PASSAGE], L1_ANCHORS)
        found = self.rules(self.voice())
        self.assertFalse(found & {"undeclared_immersive", "l1_undeclared", "l1_unanchored", "l1_interior",
                                  "l1_not_earned", "l1_share", "stage_direction", "pov_mode_unknown"}, found)

    def test_stage_direction_is_exempt_only_inside_the_passage(self):
        # Outside the passage, in a sentence that carries a sourced fact. (A sentence that anchors no
        # claim is the writer's own since voice v2, where stage_direction is relaxed by name: see
        # WritersSentences.)
        self.set_pov("L0+L1")
        self.chapter(L1_TEXT + " In front of you stands the bank.", [L1_PASSAGE], L1_ANCHORS + ["In front of you stands the bank"])
        self.assertIn("stage_direction", self.rules(self.voice()))

    def test_second_person_outside_a_passage_fails(self):
        self.chapter("Edith Fixture reached Harbor Town in 1890. You would have seen the mill.",
                     anchors=["reached Harbor Town in 1890"])
        self.assertIn("undeclared_immersive", self.rules(self.voice()))

    def test_a_passage_must_open_on_its_declaration(self):
        self.set_pov("L0+L1")
        text = L1_TEXT.replace("Had you stood on Water Street that spring, the", "On Water Street that spring, the")
        self.chapter(text, [dict(L1_PASSAGE, **{"from": "On Water Street that spring"})], L1_ANCHORS)
        self.assertIn("l1_undeclared", self.rules(self.voice()))

    def test_every_sentence_of_a_passage_carries_a_claim(self):
        self.set_pov("L0+L1")
        self.chapter(L1_TEXT, [L1_PASSAGE], [a for a in L1_ANCHORS if not a.startswith("In front")])
        self.assertIn("l1_unanchored", self.rules(self.voice()))

    def test_no_feelings_inside_a_passage(self):
        self.set_pov("L0+L1")
        text = L1_TEXT.replace("In front of you stands the lot she bought.",
                               "In front of you stands the lot she bought, and you feel the cold.")
        self.chapter(text, [dict(L1_PASSAGE, to="you feel the cold.")], L1_ANCHORS)
        self.assertIn("l1_interior", self.rules(self.voice()))

    def test_a_passage_the_dossier_did_not_earn_fails(self):
        self.set_pov("L0")
        self.chapter(L1_TEXT, [L1_PASSAGE], L1_ANCHORS)
        self.assertIn("l1_not_earned", self.rules(self.voice()))

    def test_a_long_passage_fails_its_share(self):
        self.set_pov("L0+L1")
        self.chapter(L1_TEXT.split("Fixture opened")[0], [L1_PASSAGE], L1_ANCHORS)
        self.assertIn("l1_share", self.rules(self.voice()))

    def test_fiction_is_not_a_mode(self):
        self.set_pov("L0+L1")
        self.chapter(L1_TEXT, [dict(L1_PASSAGE, mode="L2")], L1_ANCHORS)
        self.assertIn("pov_mode_unknown", self.rules(self.voice()))

    def test_an_episode_subject_has_no_first_name(self):
        d = self.project.dossier
        d["subject"] = "The Battle of Fixture Ford"
        _hw.save_json(self.project.path("dossier.json"), d)
        self.chapter("The frigate came up the river in 1890. The battery opened fire.", anchors=[])
        self.assertNotIn("first_name_for_subject", self.rules(self.voice(), hard_only=False))
        self.set_domain(None)                                   # a life keeps the rule
        d["subject"] = "Edith Fixture"
        _hw.save_json(self.project.path("dossier.json"), d)
        self.chapter("Edith came to Harbor Town in 1890.", anchors=[])
        self.assertIn("first_name_for_subject", self.rules(self.voice(), hard_only=False))

    def test_a_history_writer_story_has_no_passages_at_all(self):
        self.set_domain(None)
        self.set_pov("L0+L1")
        self.chapter(L1_TEXT, [L1_PASSAGE], L1_ANCHORS)
        found = self.rules(self.voice())
        self.assertIn("pov_mode_unsupported", found)
        self.assertIn("stage_direction", found)   # nothing is exempt without a domain


class DomainPhraseRules(DomainCase):
    def found(self, text):
        return self.rules(voice_lint.phrase_findings(text, voice_lint.compiled_rules(project=self.project)))

    def test_labels_and_documents_as_witnesses(self):
        self.assertIn("edge_label", self.found("The longbow was decisive."))
        self.assertIn("othering_label", self.found("The barbarians crossed the river."))
        self.assertIn("othering_label", self.found("The Mongol horde crossed the river."))
        self.assertIn("chronicle_testifies", self.found("The chronicle says ten thousand fell."))

    def test_what_they_leave_alone(self):
        self.assertEqual(self.found("Batu's Golden Horde ruled the steppe."), set())
        self.assertEqual(self.found("The Novgorod chronicler wrote that ten thousand fell."), set())
        self.assertNotIn("othering_label", self.found('The abbot called them "the barbarians from the east."'))

    def test_every_rule_the_domain_voice_names_is_enforced(self):
        voice = read(os.path.join(PIVOTAL, "voice.md"))
        named = set()
        for bracket in re.findall(r"\[([a-z_, A-Za-z.0-9]+)\]", voice):
            named |= set(re.findall(r"\b[a-z0-9]+(?:_[a-z0-9]+)+\b", bracket))
        rule_ids = {r["id"] for r in _hw.lint_rules(self.project)}
        tools = "".join(read(os.path.join(HERE, f))
                        for f in os.listdir(HERE) if f.endswith(".py") and f != "test_tools.py")
        missing = sorted(n for n in named if n not in rule_ids and f'"{n}"' not in tools)
        self.assertEqual(missing, [])


class DomainRichness(DomainCase):
    def test_licence_counts_phases_and_point_of_view(self):
        d = self.project.dossier
        evidence = {"e02": "Mrs. Fixture came to Harbor Town from Ohio in 1890 and opened her boarding house",
                    "e04": "Mrs. Edith Fixture was elected president of the Ladies' Library Association at its meeting"}
        for e in d["events"]:
            e["phase"] = e.pop("lifeStage", None) or "prelude"
            if e["id"] in evidence:                      # the domain counts only events with a checked quote
                e["evidence"] = evidence[e["id"]]
        _hw.save_json(self.project.path("dossier.json"), d)
        computed, _ = richness.compute(self.project)
        n = computed["counts"]
        self.assertIn("licenceClean", n)
        self.assertGreaterEqual(n["licenceClean"], 1)          # s1 and s3 are pd
        self.assertGreaterEqual(n["lifeStages"], 2)           # phases count as stages
        self.assertNotEqual(computed["mode"], "biography")    # an episode is never a life
        self.assertIn(computed["pov"], ("L0", "L0+L1"))

    def test_edge_quotes_are_checked_like_evidence(self):
        d = self.project.dossier
        d["edgeEvidence"] = {"for": [{"source": "s1", "quote": "Mrs. Fixture came to Harbor Town from Ohio in 1890"}],
                             "against": [{"source": "s1", "quote": "a sentence that the fixture gazette never printed anywhere"}]}
        _hw.save_json(self.project.path("dossier.json"), d)
        _, problems = richness.compute(self.project)
        bad = [f for f in problems if f["rule"] == "edge_evidence_unverified"]
        self.assertEqual(len(bad), 1)
        self.assertIn("1 edgeEvidence", bad[0]["message"])

    def test_an_own_words_source_no_event_cites_is_named(self):
        d = self.project.dossier
        for e in d["events"]:
            e["sources"] = [x for x in e.get("sources", []) if x != "s3"] or ["s1"]
        _hw.save_json(self.project.path("dossier.json"), d)
        _, problems = richness.compute(self.project)
        self.assertIn("own_words_uncited", {f["rule"] for f in problems})

    def test_a_shows_phrase_copied_from_a_facts_only_source_is_named(self):
        plan = self.project.plan
        row = {"id": "lx", "entity": "person:edith", "field": "bio.standing", "value": "owner", "chapter": 1,
               "evidence": {"source": "s2", "quote": "Born in Ohio in 1870, she arrived in 1890 and within three years"},
               "shows": ["within three years had become one of the few women", "owned her building"]}
        plan.setdefault("ledger", []).append(row)
        _hw.save_json(self.project.path("plan.json"), plan)
        found = [f for f in richness.validate_plan(self.project, write=False) if f["rule"] == "shows_copies_source"]
        self.assertEqual(len(found), 1, found)            # the copied phrase, not the paraphrase
        self.assertIn("within three years", found[0]["message"])

    def test_a_shows_phrase_with_an_ellipsis_is_refused(self):
        plan = self.project.plan
        plan.setdefault("ledger", []).append({"id": "ly", "entity": "person:edith", "field": "bio.standing", "value": "owner",
                                             "chapter": 1, "shows": ["awarded ... on 4 October"],
                                             "evidence": {"source": "s1", "quote": "Mrs. Fixture came to Harbor Town from Ohio in 1890"}})
        _hw.save_json(self.project.path("plan.json"), plan)
        rules = {f["rule"] for f in richness.validate_plan(self.project, write=False) if f["severity"] == "hard"}
        self.assertIn("shows_unmatchable", rules)

    def test_a_plain_project_counts_as_before(self):
        self.set_domain(None)
        computed, _ = richness.compute(self.project)
        self.assertNotIn("licenceClean", computed["counts"])
        self.assertNotIn("pov", computed)

    def test_the_table_reads_the_dossiers(self):
        computed, _ = richness.compute(self.project)
        d = self.project.dossier
        d["computed"], d["edgeCheck"] = computed, {"verdict": "holds", "why": "fixture"}
        _hw.save_json(self.project.path("dossier.json"), d)
        rows = richness.table_rows(self.tmp)
        self.assertEqual([r["slug"] for r in rows], ["project"])
        self.assertEqual(rows[0]["edgeCheck"], "holds")


class EpisodeOpening(DomainCase):
    """voice.md §6 of the pivotal-history domain (the author, 2026-10-18): an episode opens with
    its ground, in the portrait's slot, and the caption names the place."""

    def opening(self, caption):
        import images
        d = self.project.dossier
        d["place"] = ["Harbor Town", "Water Street"]
        _hw.save_json(self.project.path("dossier.json"), d)
        _hw.save_json(self.project.path("images", "index.json"), [{
            "id": "img1", "title": "File:Plan.jpg", "url": "https://upload.wikimedia.org/plan.jpg",
            "license": "Public domain", "caption": caption, "chapter": 0, "at": "start", "after": ""}])
        meta = json.loads(read(self.project.path("project.json")))
        meta["portrait"] = "img1"
        _hw.save_json(self.project.path("project.json"), meta)
        return self.rules(images.portrait_findings(self.project))

    def test_no_opening_is_named_for_an_episode(self):
        import images
        self.assertEqual(images.opening_rule(self.project), "ground")
        self.assertIn("opening_missing", self.rules(images.portrait_findings(self.project)))

    def test_the_ground_named_in_the_caption_passes_and_a_face_fails(self):
        os.makedirs(self.project.path("images"), exist_ok=True)
        self.assertEqual(self.opening("A plan of Harbor Town and its wharves, 1895."), set())
        self.assertIn("opening_not_ground", self.opening("Edith Fixture at her door, 1902."))

    def test_a_life_still_opens_with_a_portrait(self):
        import images
        self.set_domain(None)
        self.assertEqual(images.opening_rule(self.project), "portrait")
        self.assertIn("portrait_missing", self.rules(images.portrait_findings(self.project)))


class EpisodeSeries(DomainCase):
    """A domain's series is a book like any other (the author, 2026-10-18: 'keep going so we can
    eventually make a complete book'): its title block, its order, its date."""

    def test_a_domain_series_is_found_with_its_book(self):
        entry, _ = _hw.series_entry("pivotal-histories")
        self.assertEqual(entry["title"], "Pivotal Histories")
        self.assertFalse(entry["book"]["placesMap"])
        self.assertEqual(_hw.series_entry("no-such-series")[0], None)

    def test_an_episode_title_block_carries_its_date_and_series(self):
        meta = json.loads(read(self.project.path("project.json")))
        meta.update(subject="The Siege of Fixture Ford", series="pivotal-histories")
        _hw.save_json(self.project.path("project.json"), meta)
        d = self.project.dossier
        d.pop("lifespan", None)
        d["when"] = "52 BC"
        _hw.save_json(self.project.path("dossier.json"), d)
        self.assertEqual(cite.title_block(self.project), "# The Siege of Fixture Ford\n\n*52 BC · Pivotal Histories*")

    def test_episodes_order_by_their_date_bc_first(self):
        import series_book
        self.assertEqual(series_book.year_of("52 BC"), -52)
        self.assertEqual(series_book.year_of(-52), -52)
        self.assertEqual(series_book.when_label(-52), "52 BC")
        d = self.project.dossier
        d["when"] = "214–212 BC"
        _hw.save_json(self.project.path("dossier.json"), d)
        year, why = series_book.arrival(self.project, "")
        self.assertEqual(year, -214)
        self.assertIn("episode", why)
        parts = _hw.series_entry("pivotal-histories")[0]["book"]["parts"]
        self.assertEqual(parts[series_book.part_for(-214, parts)]["title"], "The ancient world")
        self.assertEqual(parts[series_book.part_for(1942, parts)]["title"], "The twentieth century")

    def test_a_campaign_is_one_run_of_the_book(self):
        import series_book
        seasons = series_book.campaigns_of("pivotal-histories")
        self.assertEqual(seasons["alesia-52bc-2"][1]["episode"], 8, "a published telling joins its war by `story`")
        self.assertEqual(seasons["gaul-58bc"][0]["id"], "caesar-in-gaul")
        camps = {"caesar-in-gaul": {"start": -58, "title": "Caesar in Gaul"}}
        alesia = {"arrived": -52, "born": None, "name": "The Siege of Alesia", "campaign": "caesar-in-gaul", "episode": 8}
        rising = {"arrived": -52, "born": None, "name": "Vercingetorix's rising", "campaign": "caesar-in-gaul", "episode": 7}
        end = {"arrived": -51, "born": None, "name": "Uxellodunum", "campaign": "caesar-in-gaul", "episode": 9}
        syracuse = {"arrived": -214, "born": None, "name": "The Siege of Syracuse"}
        midway = {"arrived": 1942, "born": None, "name": "The Battle of Midway"}
        got = sorted([midway, end, alesia, syracuse, rising], key=lambda s: series_book.order_key(s, camps))
        self.assertEqual([s["name"] for s in got], ["The Siege of Syracuse", "Vercingetorix's rising", "The Siege of Alesia",
                                                    "Uxellodunum", "The Battle of Midway"])

    def test_a_life_keeps_its_arrival(self):
        import series_book
        self.set_domain(None)
        year, why = series_book.arrival(self.project, "Harbor Town")
        self.assertNotIn("episode", why)


class SourceQuirks(unittest.TestCase):
    """What the first pivotal-history scout's old sources taught the generic tools (2026-10-16)."""

    def test_an_unterminated_meta_does_not_hide_the_page(self):
        import fetch
        body = " ".join(["The Japanese plan for Midway was read in advance."] * 12)
        raw = ('<html><head><title>Part Two</title>\n<meta name="keyword" content="Midway"\n</head>\n'
               f'<body><h3>Part Two</h3><p>{body}</p></body></html>')
        title, text = fetch.html_to_text(raw)
        self.assertEqual(title, "Part Two")
        self.assertGreater(_hw.words(text), 50)

    def test_footnote_markers_are_not_words(self):
        self.assertEqual(_hw.norm("sunk by Dauntlesses,[156] while Mogami survived"),
                         _hw.norm("sunk by Dauntlesses, while Mogami survived"))
        self.assertIn("1890", _hw.norm("the [1890] directory"))     # an editor's bracketed year is a word

    def test_ligatures_compare_as_letters(self):
        self.assertEqual(_hw.norm("the Cæsar of Œdipus"), _hw.norm("the Caesar of Oedipus"))


class DomainContent(unittest.TestCase):
    def test_domain_files_parse_and_every_source_has_a_licence(self):
        for name in ("thresholds.json", "lint-rules.json", "series.json", "sources.json"):
            json.loads(read(os.path.join(PIVOTAL, name)))
        sources = json.loads(read(os.path.join(PIVOTAL, "sources.json")))["sources"]
        self.assertEqual(len({s["id"] for s in sources}), len(sources))
        for s in sources:
            self.assertIn(s.get("licence"), ("pd", "cc-by", "facts-only", "clue-only"), s["id"])
            self.assertTrue(s.get("basis"), s["id"])
        wiki = next(s for s in sources if s["id"] == "wikipedia")
        self.assertEqual(wiki["licence"], "facts-only")      # CC BY-SA: the fact, never the passage

    def test_domain_rules_compile(self):
        for r in json.loads(read(os.path.join(PIVOTAL, "lint-rules.json")))["rules"]:
            re.compile(r["pattern"], re.I)
            self.assertIn(r.get("scope", "all"), ("all", "outsideL1", "insideL1"), r["id"])

    def test_candidates_are_leads_with_an_edge(self):
        path = os.path.join(PIVOTAL, "candidates.json")
        if not os.path.exists(path):
            self.skipTest("no long list yet")
        for c in json.loads(read(path))["candidates"]:
            for key in ("slug", "subject", "edge", "edgeKind", "aliases", "start"):
                self.assertTrue(c.get(key), (c.get("slug"), key))


class StoriesStatus(unittest.TestCase):
    """stories_status.py: "what's going on" read from the files, never from a running job."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.stories = os.path.join(self.tmp, "stories")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write(self, rel, data=None):
        path = os.path.join(self.stories, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(data if isinstance(data, str) else json.dumps(data or {}))

    def test_each_stage_is_read_from_its_files(self):
        import stories_status
        self.write("scouted-one/dossier.json")
        self.write("planned-one/plan.json", {"chapters": [{"n": 1}, {"n": 2}]})
        self.write("writing-one/plan.json", {"chapters": [{"n": 1}, {"n": 2}, {"n": 3}]})
        self.write("writing-one/chapters/00.json")
        self.write("writing-one/chapters/01.json")
        self.write("writing-one/chapters/03.json")
        self.write("built-one/plan.json", {"chapters": [{"n": 1}]})
        self.write("built-one/chapters/01.json")
        self.write("built-one/book/manifest.json")
        for rel in ("plan.json", "chapters/01.json", "book/manifest.json", "editor/letter.json"):
            self.write("done-one/" + rel, {"chapters": [{"n": 1}]} if rel == "plan.json" else None)
        self.write("_SCOUT_BRIEF.md", "not a story")
        self.write("_issues.md", "# Issues\n\n## 2026-10-10 — writing-one (chapters)\n\nslow fetch\n\n"
                                  "## 2026-10-11 — coordinating thread: tools\n\n"
                                  "## 2026-10-12 — writing-one, done-one (finish)\n")
        report = stories_status.status(self.stories)
        rows = {r["slug"]: r for r in report["stories"]}
        self.assertEqual(set(rows), {"scouted-one", "planned-one", "writing-one", "built-one", "done-one"})
        self.assertEqual({s: r["stage"] for s, r in rows.items()},
                         {"scouted-one": "scouted", "planned-one": "planned", "writing-one": "chapters",
                          "built-one": "built", "done-one": "finished"})
        w = rows["writing-one"]
        self.assertEqual((w["chaptersWritten"], w["chaptersPlanned"], w["introduction"]), (2, 3, True))
        self.assertEqual(w["missingChapters"], [2])
        self.assertEqual(w["issueNotes"], 2)
        self.assertEqual(w["latestIssue"], "2026-10-12 writing-one, done-one (finish)")
        self.assertEqual(rows["done-one"]["issueNotes"], 1)
        self.assertEqual(rows["scouted-one"]["issueNotes"], 0)
        self.assertEqual((report["notes"]["count"], report["notes"]["aboutNoStory"]), (3, 1))
        self.assertEqual(report["notes"]["latest"][0], "2026-10-12 writing-one, done-one (finish)")
        # A slug inside a longer one is not a mention of it.
        self.assertEqual(stories_status.issue_notes(self.stories, ["one"])[0][2], [])

    def test_the_table_and_json_run_without_the_app(self):
        self.write("planned-one/plan.json", {"chapters": [{"n": 1}]})
        tool = os.path.join(HERE, "stories_status.py")
        out = subprocess.run([sys.executable, tool, self.stories], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("planned-one", out.stdout)
        data = json.loads(subprocess.run([sys.executable, tool, self.stories, "--json"],
                                         capture_output=True, text=True).stdout)
        self.assertEqual(data["stories"][0]["stage"], "planned")
        missing = subprocess.run([sys.executable, tool, os.path.join(self.tmp, "nope")], capture_output=True, text=True)
        self.assertEqual(missing.returncode, 2)


# ── voice v2 for an episode: the writer's own sentences, the cold open, the cast (2026-10-19) ──
# The author on the first Alesia: "very stale and nearly unengaging". 222 of its 222 sentences
# anchored a claim. docs/PIVOTAL_HISTORY_STORYTELLING_PLAN.md; domains/pivotal-history/voice.md v2.

E_ARRIVE = "Mrs. Fixture came to Harbor Town from Ohio in 1890 and opened her boarding house"
E_ELECT = "Mrs. Edith Fixture was elected president of the Ladies' Library Association at its meeting"
E_COST = "opened her boarding house on Water Street in 1893, at a cost of four hundred dollars"
ARRIVAL = "Edith Fixture came to Harbor Town from Ohio in 1890."
COST = "Her boarding house on Water Street cost four hundred dollars in 1893."
ASSOC = "Ladies' Library Association"


class VoiceTwoCase(DomainCase):
    """A pivotal-history story told in voice v2 (project.json "voice": 2)."""

    def setUp(self):
        super().setUp()
        self.set_voice(2)

    def set_voice(self, v):
        p = self.project.path("project.json")
        meta = json.loads(read(p))
        if v:
            meta["voice"] = v
        else:
            meta.pop("voice", None)
        _hw.save_json(p, meta)

    def write(self, n, text, claims=(), passages=()):
        """chapters/NN.json: `claims` are (anchor, evidence[, kind[, about]]), every one from s1."""
        rows = []
        for i, c in enumerate(claims, 1):
            row = {"id": f"v{i}", "text": c[0], "source": "s1", "evidence": c[1], "anchor": c[0],
                   "kind": c[2] if len(c) > 2 else "fact"}
            if len(c) > 3:
                row["about"] = c[3]
            rows.append(row)
        _hw.save_json(self.project.chapter_path(n), {"chapter": n, "title": f"Chapter {n}", "text": text,
                                                     "claims": rows, "passages": list(passages)})

    def found(self, n=3, hard_only=True):
        return self.rules(voice_lint.chapter_findings(self.project, n), hard_only)

    def edit_dossier(self, **kw):
        d = self.project.dossier
        d.update(kw)
        _hw.save_json(self.project.path("dossier.json"), d)

    def edit_plan(self, fn):
        plan = self.project.plan
        fn(plan)
        _hw.save_json(self.project.path("plan.json"), plan)


FACTS = [("came to Harbor Town from Ohio in 1890", E_ARRIVE), ("cost four hundred dollars in 1893", E_COST)]


class WritersSentences(VoiceTwoCase):
    def test_a_sentence_with_no_claim_is_the_writers_and_its_rules_relax(self):
        text = (f"{ARRIVAL} {COST} In 1901 she was elected president of the Ladies' Library Association at its "
                "meeting. Today, how would you build a house for four hundred dollars?")
        self.write(3, text, FACTS + [("In 1901 she was elected president", E_ELECT)])
        import storytelling
        _, writer, _ = storytelling.classify(self.project.chapter(3))
        self.assertEqual(len(writer), 1)
        found = self.found(hard_only=False)
        self.assertFalse(found & {"reader_address", "present_tense_now", "writer_specific", "writer_absent",
                                  "writer_share", "flourish", "stage_direction"}, found)

    def test_a_writers_sentence_adds_no_specifics(self):
        # A name in mid-sentence. (A capital that opens a sentence counts as a name only when the
        # chapter also capitalises it inside one: with no dictionary, "Armies have …" must not fail.)
        for extra, why in [("It took her nine weeks.", "number"), ("She had never seen Chicago.", "name"),
                           ("In June she rested.", "month"), ('She called it "a house of my own making."', "quotation")]:
            self.write(3, f"{ARRIVAL} {COST} {extra}", FACTS)
            self.assertIn("writer_specific", self.found(), why)
        self.write(3, f"{ARRIVAL} {COST} Ohio was a long way from the house, and four hundred dollars was a lot.", FACTS)
        self.assertNotIn("writer_specific", self.found())        # stated in the anchored sentences

    def test_no_feelings_for_anyone_who_was_there(self):
        for extra in ("Fixture was terrified.", "They feared the rains.", "She must have felt alone."):
            self.write(3, f"{ARRIVAL} {COST} {extra}", FACTS)
            self.assertTrue({"writer_feeling", "speculation"} & self.found(), extra)
        self.write(3, f"{ARRIVAL} {COST} The better reading is that the house was a wager.", FACTS)
        self.assertNotIn("writer_feeling", self.found())

    def test_the_writers_share_is_capped_and_its_absence_noted(self):
        self.write(3, f"{ARRIVAL} {COST}", FACTS)
        self.assertIn("writer_absent", self.found(hard_only=False))
        long_take = " ".join(["Think of what four hundred dollars meant to a house on Water Street, and what a house meant."] * 3)
        self.write(3, f"{ARRIVAL} {COST} {long_take}", FACTS)
        self.assertIn("writer_share", self.found())

    def test_the_afterword_may_be_mostly_the_writer(self):
        self.edit_plan(lambda p: p["chapters"].append({"n": 3, "title": "Afterword", "role": "afterword", "events": []}))
        take = " ".join(["Think of what four hundred dollars meant to a house on Water Street, and what a house meant."] * 2)
        self.write(3, f"{ARRIVAL} {COST} {take}", FACTS)
        self.assertNotIn("writer_share", self.found())

    def test_a_sentence_that_states_a_fact_does_not_address_the_reader(self):
        self.write(3, f"You can see that {ARRIVAL[0].lower() + ARRIVAL[1:]} {COST}",
                   [("came to Harbor Town from Ohio in 1890", E_ARRIVE), FACTS[1]])
        self.assertIn("reader_address", self.found())

    def test_never_i(self):
        self.write(3, f"{ARRIVAL} {COST} I think the house was a wager.", FACTS)
        self.assertIn("writer_first_person", self.found())
        self.write(3, f"{ARRIVAL} {COST} We have only her letter for this.", FACTS)
        self.assertNotIn("writer_first_person", self.found())

    def test_a_sourced_comparison_is_relaxed_like_the_writers_own(self):
        text = f"{ARRIVAL} Today you would pay that for a week in a hotel, at four hundred dollars."
        self.write(3, text, [FACTS[0], ("you would pay that for a week", E_COST, "scale")])
        self.assertFalse(self.found() & {"reader_address", "present_tense_now"}, self.found())
        self.write(3, text, [FACTS[0], ("you would pay that for a week", E_COST, "fact")])
        self.assertTrue(self.found() & {"reader_address", "present_tense_now"})

    def test_a_history_writer_story_has_no_writers_sentences(self):
        self.set_domain(None)
        self.write(3, f"{ARRIVAL} {COST} Imagine you were there.", FACTS)
        found = self.found(hard_only=False)
        self.assertIn("stage_direction", found)                  # nothing relaxed in a life
        self.assertFalse({f for f in found if f.startswith("writer_")}, found)


class Retelling(unittest.TestCase):
    def test_a_second_telling_stands_in_the_book_in_place_of_the_first(self):
        import series_book
        tmp = tempfile.mkdtemp(prefix="hw-retell-")
        try:
            for slug, extra in (("story-a", {}), ("story-a-2", {"tellingOf": "story-a"}), ("other", {})):
                os.makedirs(os.path.join(tmp, slug, "book"))
                _hw.save_json(os.path.join(tmp, slug, "project.json"), {"slug": slug, "series": "s", **extra})
                _hw.save_json(os.path.join(tmp, slug, "book", "manifest.json"), {"chapters": []})
            self.assertEqual(sorted(os.path.basename(p.root) for p in series_book.landed_projects(tmp, "s")),
                             ["other", "story-a-2"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class EpisodeMaps(VoiceTwoCase):
    """Where it happened, today (geomap.py; the author, 2026-10-20: "snippets of maps so the reader can
    see where things exist in modern times")."""

    def setUp(self):
        super().setUp()
        self.edit_dossier(places=[{"id": "ht", "name": "Harbor Town", "today": "Harbor Town", "source": "s1",
                                   "evidence": E_ARRIVE, "lat": 47.5, "lon": 4.5}])
        self.edit_plan(lambda p: p.update(maps=[{"id": "map-ht", "scale": "local", "title": "Harbor Town today",
                                                 "places": ["ht"], "chapter": 1}]))

    def test_a_place_is_sourced_like_a_claim(self):
        import geomap
        self.assertEqual(self.rules(geomap.place_findings(self.project)), set())
        self.edit_dossier(places=[{"id": "ht", "name": "Harbor Town", "source": "s1", "evidence": "words the gazette never printed"}])
        self.assertTrue({"place_unsourced", "place_unpinned"} <= self.rules(geomap.place_findings(self.project)))

    def test_labels_never_land_on_each_other(self):
        import geomap
        taken = geomap.Labels()
        self.assertTrue(taken.place(100, 100, "Alesia", 15))
        self.assertEqual(taken.place(104, 102, "Avaricum", 15), "")
        self.assertTrue(taken.place(100, 160, "Avaricum", 15))

    def test_the_book_places_an_episode_map_in_its_chapter_and_credits_it(self):
        import maps
        os.makedirs(self.project.path("images", "maps"), exist_ok=True)
        with open(self.project.path("images", "maps", "map-ht.svg"), "w") as fh:
            fh.write('<svg xmlns="http://www.w3.org/2000/svg"/>')
        _hw.save_json(self.project.path("images", "maps", "index.json"), [
            {"id": "map-ht", "kind": "geo", "name": "Harbor Town today: Harbor Town", "names": ["Harbor Town"], "chapter": 1,
             "file": "images/maps/map-ht.svg", "url": "https://www.openstreetmap.org/?mlat=47.5&mlon=4.5#map=13/47.5/4.5",
             "label": "OpenStreetMap", "credit": "© OpenStreetMap contributors (ODbL)"}])
        self.write(2, f"In 1901 the {ASSOC} elected Fixture.", [("In 1901 the", E_ELECT)])
        self.assertEqual(cite.cmd_book(self.project), 0)
        one = read(self.project.path("book", "01.txt"))
        paras = one.split("\n\n")
        at = next(i for i, p in enumerate(paras) if "map-ht.svg" in p)
        self.assertIn("Harbor Town", paras[at - 1])                       # after the paragraph naming the place
        self.assertIn("openstreetmap.org", paras[at])                     # taps through to the live map
        self.assertIn("Harbor Town today", read(self.project.path("book", "sources.txt")))
        maps.prune(self.project, set())                                   # a landmark render keeps it
        self.assertTrue(any(r["id"] == "map-ht" for r in maps.index(self.project)))


class Narration(VoiceTwoCase):
    """A landed story as podcast lines (narration.py, PP.2): the gated prose only, a line a sentence."""

    def test_episodes_read_the_gated_prose_a_line_a_sentence(self):
        import narration
        self.write(2, f"In 1901 the {ASSOC} elected Fixture. It was the women's society that ran the reading room.",
                   [("In 1901 the", E_ELECT), ("the women's society that ran", E_ELECT, "cast", ASSOC)])
        self.assertEqual(cite.cmd_book(self.project), 0)
        data = narration.build(self.project, use_files=True)
        texts = [l["text"] for e in data["episodes"] for l in e["lines"]]
        self.assertTrue(all("](" not in t and "http" not in t for t in texts), texts[:5])
        self.assertIn("Chapter 2.", texts)                                               # each chapter opens on its title
        self.assertEqual(data["episodes"][0]["lines"][0]["text"], "Edith Fixture.")      # no introduction: the title opens episode 1
        self.assertEqual(len(data["episodes"]), 2)
        self.assertIn("In 1901 the Ladies' Library Association elected Fixture.", texts)
        self.assertGreater(data["characters"], 0)
        self.assertEqual(data["voice"], "onyx")

    def test_the_video_says_the_podcasts_words_in_order(self):
        import deck
        import narration
        self.write(2, f"In 1901 the {ASSOC} elected Fixture. It was the women's society that ran the reading room.",
                   [("In 1901 the", E_ELECT), ("the women's society that ran", E_ELECT, "cast", ASSOC)])
        self.assertEqual(cite.cmd_book(self.project), 0)
        os.makedirs(self.project.path("podcast"), exist_ok=True)
        data = narration.build(self.project, use_files=True)
        _hw.save_json(self.project.path("podcast", "episodes.json"), data)
        for ep in data["episodes"]:
            d = deck.plan(self.project, ep["n"])
            spoken = " ".join(l["text"] for l in ep["lines"])
            shown = " ".join(s["notes"] for s in d["slides"])
            self.assertEqual(re.sub(r"\s+", " ", shown).strip(), re.sub(r"\s+", " ", spoken).strip())

    def test_the_pronunciation_list_applies_to_whole_words(self):
        import narration
        say = {"Napoleon III": "Napoleon the Third"}
        self.assertEqual(narration.spoken("Napoleon III paid for the digs.", say), "Napoleon the Third paid for the digs.")
        self.assertEqual(narration.spoken("Napoleon IIIrd", say), "Napoleon IIIrd")


class VisualBeats(VoiceTwoCase):
    """What a narrated episode shows, line by line (visuals.py, VB.3; docs/VISUAL_BEATS_ARCHITECTURE.md §4).
    The author, 2026-10-20: "we need a process for identifying visual elements in the text and pull
    the correct corresponding image materials"."""

    def episode(self):
        import narration
        self.write(2, f"In 1901 the {ASSOC} elected Fixture. It was the women's society that ran the reading room.",
                   [("In 1901 the", E_ELECT), ("the women's society that ran", E_ELECT, "cast", ASSOC)])
        self.assertEqual(cite.cmd_book(self.project), 0)
        os.makedirs(self.project.path("podcast"), exist_ok=True)
        data = narration.build(self.project, use_files=True)
        _hw.save_json(self.project.path("podcast", "episodes.json"), data)
        return data

    def test_every_line_is_shown_once_in_order(self):
        import visuals
        data = self.episode()
        for ep in data["episodes"]:
            d = visuals.plan_beats(self.project, ep["n"])
            said = " ".join(l["text"] for l in ep["lines"])
            shown = " ".join(b["text"] for b in d["beats"] if not b.get("extra"))
            self.assertEqual(re.sub(r"\s+", " ", shown).strip(), re.sub(r"\s+", " ", said).strip())
            extra = [b for b in d["beats"] if b.get("extra")]
            self.assertEqual(len(extra), 1, "one end card, after every line")
            self.assertIs(d["beats"][-1], extra[0])
            if ep["n"] < len(data["episodes"]):
                self.assertIn(data["episodes"][ep["n"]]["title"], extra[0]["text"], "the end card names the next part")
            order = [i for b in d["beats"] for i in b["lines"]]
            self.assertEqual(order, list(range(len(order))), "every line in exactly one beat, in order")
            hold = visuals.cfg(self.project)["holdMax"]
            for b in d["beats"]:
                self.assertTrue(len(b["lines"]) == 1 or b["seconds"] <= hold, b)
            # The picture just up is never shown again as the next beat while it has room: one longer
            # showing (the author, 2026-11-04, of Nimitz on four beats in a row).
            for a, b in zip(d["beats"], d["beats"][1:]):
                f = a["material"].get("file")
                if f and f == b["material"].get("file") and "title" not in a["material"]:
                    self.assertGreater(a["seconds"] + b["seconds"], hold, (a, b))

    def test_a_person_has_more_than_one_picture_and_never_a_poster(self):
        """2026-11-04, Midway episode 1: one photograph of Nimitz on nine beats. The caption reader cut
        "Edwin T. Layton, who…" at the initial; a picture held back for a later episode still counted as
        the person's picture, so Commons was never asked; and a person's search came back with posters,
        a grave and his remains, or 1951 photographs for a 1942 story."""
        import visuals
        self.edit_dossier(people=[{"name": "Edith T. Fixture", "who": "The first president.", "aliases": ["Fixture"]}])
        os.makedirs(self.project.path("images"), exist_ok=True)
        with open(self.project.path("images", "img1.jpg"), "wb") as fh:
            fh.write(b"jpg")
        _hw.save_json(self.project.path("images", "index.json"), [{
            "id": "img1", "file": "images/img1.jpg", "chapter": 1, "title": "File:Fixture.jpg",
            "caption": "Edith T. Fixture, who ran the reading room, about 1901."}])
        self.assertEqual((visuals.likeness(self.project, "Edith T. Fixture") or {}).get("id"), "img1",
                         "an initial's full stop does not end what the picture is")
        for bad in ("What do You Say, America? A poster with the admiral's photograph",
                    "Yamamoto's ashes on Musashi", "Raymond A. Spruance headstone", "with the remains of the admiral"):
            self.assertRegex(bad, visuals.NOT_A_LIKENESS)
        self.assertNotRegex("Admiral Chester W. Nimitz pins the Navy Cross on Doris Miller", visuals.NOT_A_LIKENESS)
        rec = {"title": "File:Adm Nimitz.jpg", "description": "Admiral Nimitz", "artist": "USN", "date": "1942"}
        later = dict(rec, date="1951")
        self.assertEqual(visuals.relevance(rec, ["Nimitz"], years=(1942, 1942))
                         - visuals.relevance(later, ["Nimitz"], years=(1942, 1942)), 3,
                         "a picture from the story's own years ranks first")
        self.assertEqual(visuals.relevance(rec, ["Nimitz"]), visuals.relevance(later, ["Nimitz"]),
                         "a story with no dated events ranks as before")

    def test_a_line_is_read_for_what_it_could_show(self):
        import visuals
        self.edit_dossier(places=[{"id": "harbor", "name": "Harbor Town", "lat": 1, "lon": 2}],
                          people=[{"name": "Edith Fixture", "who": "The first president.", "aliases": ["Fixture"]}])
        ms = visuals.mentions(self.project, "In 1890 Fixture reached Harbor Town and paid “four hundred dollars” for the house.")
        kinds = {m["type"] for m in ms}
        self.assertEqual(kinds & {"quote", "place", "person", "fact"}, {"quote", "place", "person", "fact"})
        fact = next(m for m in ms if m["type"] == "fact" and m["value"] == "400")
        self.assertEqual((fact["value"], fact["label"]), ("400", "dollars"), "read whole, shown as numerals")
        self.assertEqual([m for m in visuals.facts("The tenth legion held, and no one ran.")], [],
                         "an ordinal and a pronoun are not numbers")

    def test_a_commons_caption_says_only_what_its_record_says(self):
        import visuals
        rec = {"title": "File:Lionel Royer - Vercingetorix throws down his arms - 1899.jpg", "objectName": "",
               "description": "Vercingetorix throws down his arms at the feet of Julius Caesar",
               "artist": "Lionel Royer", "date": "1899"}
        cap = visuals.caption_from_record(rec)
        self.assertEqual(visuals.caption_problems(cap, rec), [], cap)
        self.assertIn("1899", cap, "a painting says when it was made")
        self.assertEqual(cap.count("Royer"), 1, "the maker is not said twice")
        self.assertIn("Alesia", visuals.caption_problems("Vercingetorix at Alesia in 52 BC", rec),
                      "a word the record does not have is refused")

    def test_the_deck_from_beats_says_the_podcasts_words_in_order(self):
        import deck
        import visuals
        data = self.episode()
        for ep in data["episodes"]:
            visuals.plan_beats(self.project, ep["n"])
            d = deck.plan_from_beats(self.project, ep["n"])
            said = " ".join(l["text"] for l in ep["lines"])
            shown = " ".join(s["notes"] for s in d["slides"][:-1])           # the last is the end card
            self.assertEqual(d["slides"][-1]["layout"], "title")
            self.assertTrue(all(s.get("words_at") == "top" for s in d["slides"] if s["layout"] == "fullBleed"),
                            "a picture's words sit at the top, clear of the captions")
            self.assertEqual(re.sub(r"\s+", " ", shown).strip(), re.sub(r"\s+", " ", said).strip())
            for s in d["slides"]:
                if s["layout"] == "quote":
                    # The card carries the narration's sentence around the quotation (2026-10-21, the
                    # author: a quote alone did not stand on its own). Every marked span is a quotation
                    # the narration reads, and everything else on the card is the narration's own words.
                    marked = re.findall(r"\*\*“([^”]+)”\*\*", s["quote"])
                    self.assertTrue(marked, s["quote"])
                    for q in marked:
                        self.assertRegex(s["notes"], "[“\"]" + re.escape(q), "a marked span is a quotation it reads")
                    rest = re.sub(r"\*\*“[^”]+”\*\*", "|", s["quote"]).replace("…", "|")
                    for chunk in (c.strip(" ,.;:") for c in rest.split("|")):
                        if chunk:
                            self.assertIn(chunk, said, "the words around it are the narration's")

    def test_a_found_picture_must_be_of_the_thing_and_of_this_story(self):
        import visuals
        ctx = {visuals.stem(w) for w in ("Roman", "Gaul", "Alesia", "siege")}
        fire = {"title": "File:Mrs Midnight's Animal Comedians.jpg", "description": "Animals climbing ladders, a print",
                "artist": "", "date": "1753"}
        ladders = visuals.subject_words("scaling ladders", "siege ladder engraving")
        self.assertFalse(visuals.relevant(fire, ladders, ctx, need_context=True),
                         "a 1753 print of ladders is not a Roman siege (2026-10-20's first run)")
        siege = dict(fire, description="Roman soldiers climb scaling ladders at a siege, engraving")
        self.assertTrue(visuals.relevant(siege, ladders, ctx, need_context=True))
        carnyx = {"title": "File:Ancient Celt with Carnyx Trumpet.jpg", "description": "reenactor", "artist": "", "date": "2011"}
        self.assertTrue(visuals.relevant(carnyx, visuals.subject_words("a trumpet call", "Category:Carnyx"), ctx,
                                         need_context=False), "a curated category's file need only name its subject")
        ship = {"title": "File:StateLibQld 1 148911 Gaul (ship).jpg", "description": "The ship Gaul", "artist": "", "date": ""}
        self.assertFalse(visuals.relevant(ship, visuals.subject_words("a council of all Gaul", "Gauls council engraving",
                                                                      context=ctx), ctx, need_context=True),
                         "a ship named Gaul is not a council: the story's own word proves nothing")
        legionary = {"title": "File:Legio Abritus 01.jpg", "description": "Roman legionary reenactor", "artist": "", "date": "2015"}
        self.assertTrue(visuals.relevant(legionary, visuals.subject_words("each Roman soldier", match=["legio", "soldier"],
                                                                          context=ctx), ctx, need_context=True),
                        "the model's match words carry the meaning: a legionary is a Roman soldier")
        soup = {"title": "File:Melchior Feselen - Belagerung der Stadt Alesia (1533).jpg",
                "objectName": "German: Belagerung der Stadt Alesia The anachronistic Siege title QS:P1476,de", "artist": "Melchior Feselen",
                "date": "1533", "description": ""}
        self.assertNotIn("QS:", visuals.caption_from_record(soup), "Commons' label soup never reaches a caption")

    def test_the_ending_is_not_shown_before_its_episode(self):
        import visuals
        royer = {"title": "File:Lionel Royer - Vercingetorix Throwing down His Weapons.jpg", "chapter": 4,
                 "caption": "Vercingetorix throwing down his weapons at the feet of Julius Caesar, an 1899 painting"}
        spoils = [visuals.fold(w) for w in ("surrender", "throwing down")]
        self.assertTrue(visuals.too_early(royer, 0, {4, 5}, spoils), "the introduction keeps the ending back")
        self.assertFalse(visuals.too_early(royer, 4, {4, 5}, spoils), "its own episode shows it")
        statue = {"title": "File:Vercingetorix Alesia.jpg", "caption": "A statue of Vercingetorix", "chapter": 3}
        self.assertFalse(visuals.too_early(statue, 0, {4, 5}, spoils), "a picture that does not show the end is free")
        found = {"title": "File:La reddition de Vercingetorix.jpg", "description": "La reddition de Vercingetorix"}
        self.assertTrue(visuals.too_early(found, 0, {4, 5}, [visuals.fold("reddition")]),
                        "a Commons picture of the ending waits too")
        # Inside the ending's own episode every book picture sits in an ending chapter, so what a picture
        # SHOWS decides (2026-10-20, episode 5: Royer's painting held as the ground ten minutes early;
        # plan_beats keeps it to its own place, checked on Alesia's six episodes, only episode 5 changed).
        self.assertTrue(visuals.shows_ending(royer, spoils))
        works = {"title": "File:Reconstruction of the contravallation.jpg", "chapter": 4,
                 "caption": "The modern reconstruction of the Roman works at Alesia"}
        self.assertFalse(visuals.shows_ending(works, spoils), "a picture in the ending's chapter need not show it")

    def test_things_must_be_words_of_their_line(self):
        import visuals
        self.episode()
        os.makedirs(self.project.path("video"), exist_ok=True)
        _hw.save_json(visuals.things_path(self.project, 1),
                      {"episode": 1, "lines": {"0": [{"thing": "a golden throne", "queries": ["Category:Thrones"]}]}})
        probs = visuals.check_things(self.project, 1)
        self.assertTrue(any("not words of the line" in p for _, p in probs), probs)
        self.assertEqual(visuals.things_for(self.project, 1).get(0), None, "an unchecked pass is not used")


class ToldBeforeVoiceTwo(VoiceTwoCase):
    """The six episodes landed before v2, and the Armada in flight, keep the rules they were gated under
    (the author, 2026-10-19: one story until it is good). Only the measures reach them."""

    def setUp(self):
        super().setUp()
        self.set_voice(None)

    def test_only_the_measures_reach_a_story_told_before_v2(self):
        import storytelling
        self.write(3, f"{ARRIVAL} {COST} She had never seen Chicago, and today it would cost a fortune.", FACTS)
        found = self.found(hard_only=False)
        self.assertFalse(found & {"writer_specific", "writer_share", "writer_feeling"}, found)
        self.assertIn("present_tense_now", found)                # nothing relaxed in an unanchored sentence
        self.write(3, f"{ARRIVAL} {COST}", FACTS)
        self.assertIn("writer_absent", self.found(hard_only=False))      # the measure still reads it
        self.edit_dossier(people=[{"name": "Edith Fixture"}])
        self.assertNotIn("cast_unassigned", {f["rule"] for f in richness.validate_plan(self.project, write=False)})
        self.assertEqual(storytelling.picture_floor_findings(self.project), [])
        self.assertEqual(storytelling.era_book_findings(self.project), [])


class ColdOpen(VoiceTwoCase):
    def setUp(self):
        super().setUp()
        d = self.project.dossier
        for e in d["events"]:
            if e["id"] == "e04":
                e["evidence"] = E_ELECT
        d["outcome"] = {"events": ["e04"], "phrases": ["elected president", "won the vote"]}
        _hw.save_json(self.project.path("dossier.json"), d)

    def intro(self, text, claims):
        self.write(0, text, claims)
        return self.rules(gate.intro_findings(self.project), hard_only=False)

    def test_an_introduction_that_tells_the_ending_fails(self):
        found = self.intro(f"{ARRIVAL} In 1901 she was elected president of a society. How did she do it?",
                           [FACTS[0], ("In 1901 she was elected president", E_ELECT)])
        self.assertIn("intro_spoils_outcome", found)
        found = self.intro(f"{ARRIVAL} In 1901 she led a society of readers. How did she do it?",
                           [FACTS[0], ("In 1901 she led a society of readers", E_ELECT)])
        self.assertIn("intro_spoils_outcome", found)              # the claim quotes the outcome's evidence

    def test_a_cold_open_that_keeps_the_ending_passes(self):
        found = self.intro(f"{ARRIVAL} {COST} What could a boarding house buy a woman in Harbor Town?", FACTS)
        self.assertFalse(found & {"intro_spoils_outcome", "intro_question_missing", "outcome_unmarked"}, found)

    def test_the_question_and_the_outcome_are_asked_for(self):
        self.assertIn("intro_question_missing", self.intro(f"{ARRIVAL} {COST}", FACTS))
        self.edit_dossier(outcome=None)
        self.assertIn("outcome_unmarked", self.intro(f"{ARRIVAL} {COST} Why Water Street?", FACTS))

    def test_a_life_keeps_its_introduction_rules(self):
        self.set_domain(None)
        found = self.intro(f"{ARRIVAL} In 1901 she was elected president of a society.",
                           [FACTS[0], ("In 1901 she was elected president", E_ELECT)])
        self.assertFalse(found & {"intro_spoils_outcome", "intro_question_missing", "outcome_unmarked"}, found)


class Cast(VoiceTwoCase):
    def setUp(self):
        super().setUp()
        self.edit_dossier(peoples=[{"name": ASSOC, "who": "the women's society that ran the town's reading room",
                                    "source": "s1", "evidence": E_ELECT}])

    def plan_rules(self):
        return {f["rule"] for f in richness.validate_plan(self.project, write=False) if f["severity"] == "hard"}

    def assign(self, *chapters):
        def fn(p):
            for c in p["chapters"]:
                c["introduces"] = [ASSOC] if c["n"] in chapters else []
        self.edit_plan(fn)

    def test_every_entry_is_introduced_once_and_sourced(self):
        self.assertIn("cast_unassigned", self.plan_rules())
        self.assign(2)
        self.assertFalse(self.plan_rules() & {"cast_unassigned", "cast_assigned_twice", "cast_quote_unverified"})
        self.assign(1, 2)
        self.assertIn("cast_assigned_twice", self.plan_rules())
        self.assign(2)
        self.edit_plan(lambda p: p["chapters"][0].update(introduces=["Nobody At All"]))
        self.assertIn("plan_unknown_cast", self.plan_rules())
        self.edit_dossier(peoples=[{"name": ASSOC, "who": "a society", "source": "s1", "evidence": "words no source printed anywhere at all"}])
        self.assertIn("cast_quote_unverified", self.plan_rules())

    def test_the_introducing_chapter_says_who_they_were(self):
        import storytelling
        self.assign(2)
        first = f"In 1901 the {ASSOC} elected Fixture."
        self.write(2, first, [("In 1901 the", E_ELECT)])
        self.assertIn("cast_unintroduced", self.rules(storytelling.cast_findings(self.project, 2, self.project.chapter(2))))
        self.write(2, first + " It was the women's society that ran the reading room.",
                   [("In 1901 the", E_ELECT), ("the women's society that ran", E_ELECT, "cast", ASSOC)])
        self.assertEqual(self.rules(storytelling.cast_findings(self.project, 2, self.project.chapter(2)), False), set())
        self.write(1, f"{ARRIVAL} The {ASSOC} met on Tuesdays.", [FACTS[0]])
        self.assertIn("cast_before_intro", self.rules(storytelling.cast_findings(self.project, 1, self.project.chapter(1)), False))

    def clean_chapter_two(self):
        self.write(2, f"In 1901 the {ASSOC} elected Fixture. It was the women's society that ran the reading room.",
                   [("In 1901 the", E_ELECT), ("the women's society that ran", E_ELECT, "cast", ASSOC)])

    def test_the_book_has_a_whos_who_after_the_introduction(self):
        self.assign(2)
        self.clean_chapter_two()
        self.assertEqual(cite.cmd_book(self.project), 0)
        man = json.loads(read(self.project.path("book", "manifest.json")))
        self.assertEqual([f["part"] for f in man["frontmatter"]], ["whoswho"])
        self.assertEqual(read(self.project.path("book", "whoswho.txt")).strip(),
                         f"{ASSOC}: the women's society that ran the town's reading room.")
        meta = json.loads(read(self.project.path("project.json")))           # landed once: its id is kept as a record
        meta["whoswhoChapterID"] = "W-1"
        _hw.save_json(self.project.path("project.json"), meta)
        self.assertEqual(cite.cmd_book(self.project), 0)
        man = json.loads(read(self.project.path("book", "manifest.json")))
        self.assertEqual(man["frontmatter"][0]["storymaker"], {"chapterID": "W-1"})
        notes = read(self.project.path("book", "notes.txt"))
        self.assertIn("Who's who", notes)
        self.assertLess(notes.index("Who's who"), notes.index("Water Street, 1893"))

    def test_the_whos_who_keeps_the_ending(self):
        import storytelling
        self.edit_dossier(outcome={"events": [], "phrases": ["won the vote"]})
        self.assertEqual(storytelling.whoswho_outcome_findings(self.project), [])
        self.edit_dossier(peoples=[{"name": ASSOC, "who": "the society whose president won the vote in 1901",
                                    "source": "s1", "evidence": E_ELECT}])
        self.assertIn("whoswho_spoils_outcome", self.rules(storytelling.whoswho_outcome_findings(self.project)))

    def test_a_people_named_with_the_is_met_however_a_sentence_opens(self):
        import storytelling
        self.edit_dossier(peoples=[{"name": "the Millhands", "who": "The men who worked the Harbor Town mills",
                                    "source": "s1", "evidence": "The house lodges twenty-two men from the mills."}])
        rx = storytelling.key_pattern(storytelling.cast_entries(self.project)[0]["keys"])
        for text in ("The Millhands struck.", "and the Millhands struck", "Millhands struck"):
            self.assertTrue(rx.search(text), text)
        self.assertEqual(cite.whoswho_line(storytelling.cast_entries(self.project)[0]),
                         "The Millhands: the men who worked the Harbor Town mills.")

    def test_a_life_has_no_cast_rules_and_no_whos_who(self):
        self.set_domain(None)
        self.assertNotIn("cast_unassigned", self.plan_rules())
        self.clean_chapter_two()
        self.assertEqual(cite.cmd_book(self.project), 0)
        self.assertFalse(os.path.exists(self.project.path("book", "whoswho.txt")))


class EpisodeBook(VoiceTwoCase):
    def test_the_afterword_has_its_own_length_and_no_share_of_the_events(self):
        before = {c["n"]: c["ceilingWords"] for c in self.project.plan["chapters"]}
        self.edit_plan(lambda p: p["chapters"].append({"n": 3, "title": "Afterword", "role": "afterword", "events": []}))
        richness.validate_plan(self.project, write=True)
        after = {c["n"]: c.get("ceilingWords") for c in self.project.plan["chapters"]}
        self.assertEqual({k: after[k] for k in before}, before)
        self.assertEqual(after[3], _hw.thresholds(self.project)["afterword"]["words"][1])
        self.edit_plan(lambda p: p["chapters"].insert(0, p["chapters"].pop()))
        self.assertIn("afterword_not_last", {f["rule"] for f in richness.validate_plan(self.project, write=False)})

    def test_every_chapter_has_a_picture(self):
        import storytelling
        self.assertEqual(self.rules(storytelling.picture_floor_findings(self.project)), {"picture_floor"})
        os.makedirs(self.project.path("images"), exist_ok=True)
        _hw.save_json(self.project.path("images", "index.json"), [{"id": "img1", "chapter": 1}, {"id": "img2", "chapter": 2}])
        self.assertEqual(storytelling.picture_floor_findings(self.project), [])
        self.edit_plan(lambda p: p["chapters"].append({"n": 3, "title": "Afterword", "role": "afterword", "events": []}))
        self.assertEqual(storytelling.picture_floor_findings(self.project), [])        # the afterword needs none

    def test_era_context_is_capped_over_the_book(self):
        import storytelling
        era = "Harbor Town had four hundred dollars of trade in 1893 and a mill that lodged men from Ohio."
        self.write(1, f"{ARRIVAL} {era}", [FACTS[0], (era, E_COST, "era")])
        self.assertNotIn("era_share", self.found(1))                             # not per chapter
        self.write(2, era, [(era, E_COST, "era")])
        self.assertIn("era_share", self.rules(storytelling.era_book_findings(self.project)))
        self.set_domain(None)
        self.assertIn("era_share", self.found(1))                                # a life: per chapter, as before
        self.assertEqual(storytelling.era_book_findings(self.project), [])

    def test_the_plan_names_its_question_turns_and_observations(self):
        notes = {f["rule"] for f in richness.validate_plan(self.project, write=False)}
        self.assertTrue({"question_missing", "turn_missing", "observations_count"} <= notes, notes)

        def fill(p):
            p["question"] = "What could a boarding house buy a woman in Harbor Town?"
            for c in p["chapters"]:
                c["turn"] = "what she will do with the house"
            p["observations"] = [{"text": "a house was a vote", "chapter": 2, "shows": ["reading room"]},
                                 {"text": "Water Street was the town", "chapter": 1, "shows": ["Water Street"]}]
        self.edit_plan(fill)
        notes = {f["rule"] for f in richness.validate_plan(self.project, write=False)}
        self.assertFalse(notes & {"question_missing", "turn_missing", "observations_count", "observation_incomplete",
                                  "question_long"}, notes)

        def wordy(p):
            p["question"] = ("How did one Roman proconsul take all of Gaul in eight years, and in each year how much of the "
                             "winning was his edge, how much was fortune, and how much was the Gauls' own divisions?")
        self.edit_plan(wordy)
        notes = {f["rule"] for f in richness.validate_plan(self.project, write=False)}
        self.assertIn("question_long", notes)

    def test_the_editor_reads_for_plain_words_and_landed_observations(self):
        import editor
        self.edit_plan(lambda p: p.update(observations=[{"text": "the library was a fight", "chapter": 2,
                                                         "shows": ["a phrase no chapter holds"]}]))
        found = {f["rule"] for f in editor.check_findings(self.project)}
        self.assertIn("observation_unlanded", found)
        self.assertIn("readability", found)              # the fixture's chapters run long and plain
        self.set_domain(None)
        found = {f["rule"] for f in editor.check_findings(self.project)}
        self.assertFalse(found & {"readability", "observation_unlanded"}, found)



class Illustrations(VoiceTwoCase):
    """Declared illustrations (domain voice §6; the author, 2026-10-19: "under $3 for some images and
    then I can review")."""

    def spec(self, **kw):
        s = {"title": "The boarding house", "view": "a cut-away of a two-storey boarding house on a muddy street",
             "details": [{"detail": "four hundred dollars", "source": "s1", "evidence": E_COST}],
             "caption": "The boarding house on Water Street, drawn in section.",
             "captionEvidence": {"source": "s1", "quote": "opened her boarding house on Water Street in 1893"},
             "sources": "the Fixture Gazette, 2 May 1901", "chapter": 1, "after": "That year she opened"}
        s.update(kw)
        path = os.path.join(self.tmp, "spec.json")
        _hw.save_json(path, s)
        return path

    def run_tool(self, *args):
        return subprocess.run([sys.executable, os.path.join(HERE, "images.py"), *args], capture_output=True, text=True)

    def test_a_dry_run_prints_the_prompt_and_cost_and_calls_nothing(self):
        r = self.run_tool("illustrate", self.root, self.spec(), "--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("four hundred dollars", r.stdout)                  # the prompt, from the spec
        self.assertIn("call nothing", r.stdout)
        self.assertFalse(os.path.exists(self.project.path("images", "illustrations.json")))

    def test_a_spec_must_be_quoted_and_never_a_face(self):
        bad = self.run_tool("illustrate", self.root, self.spec(details=[{"detail": "nine rooms", "source": "s1",
                                                                         "evidence": E_COST}]), "--dry-run")
        self.assertEqual(bad.returncode, 3)
        self.assertIn("illustration_spec_unverified", bad.stdout)
        face = self.run_tool("illustrate", self.root, self.spec(view="a portrait of the landlady at her door"), "--dry-run")
        self.assertEqual(face.returncode, 3)
        self.assertIn("illustration_person", face.stdout)

    def test_the_budget_trips_at_the_cap(self):
        import images
        cap = _hw.thresholds(self.project)["illustrations"]
        price = cap["usdPerImage"][cap["model"]]
        n = min(cap["maxCount"], int(cap["maxUSD"] // price))         # whichever cap binds first
        os.makedirs(self.project.path("images"), exist_ok=True)
        _hw.save_json(self.project.path("images", "illustrations.json"),
                      [{"id": f"ill{i}", "usd": price, "status": "rejected"} for i in range(1, n + 1)])
        self.assertEqual(images.budget_problems(self.project), [])
        self.assertIn("illustration_budget", {r for r, _ in images.budget_problems(self.project, price, 1)})
        r = self.run_tool("illustrate", self.root, self.spec(), "--dry-run")
        self.assertEqual(r.returncode, 3)
        self.assertIn("illustration_budget", r.stdout)

    def test_only_the_authors_approval_places_it(self):
        import images
        os.makedirs(self.project.path("images"), exist_ok=True)
        with open(self.project.path("images", "ill1.jpg"), "wb") as fh:
            fh.write(b"\xff\xd8\xff\xd9")
        spec = json.loads(read(self.spec()))
        _hw.save_json(self.project.path("images", "illustrations.json"),
                      [{"id": "ill1", "status": "pending", "spec": spec, "usd": 0.134, "file": "images/ill1.jpg",
                        "label": images.ill_label(self.project, spec), "prompt": "…", "model": "m"}])
        # Placed by hand without approval: refused.
        rec = {"id": "ill1", "generated": True, "url": "file:///x/ill1.jpg", "file": "images/ill1.jpg", "spec": spec,
               "creditOverride": images.ill_label(self.project, spec), "caption": spec["caption"],
               "evidence": spec["captionEvidence"]["quote"], "evidenceSource": "s1", "chapter": 1, "after": "That year she opened"}
        _hw.save_json(self.project.path("images", "index.json"), [rec])
        self.assertIn("illustration_unapproved", self.rules(images.image_findings(self.project)))
        _hw.save_json(self.project.path("images", "index.json"), [])
        with self.assertRaises(images.Refused):
            images.cmd_approve(self.project, "ill1", None)                 # no name, no approval
        self.assertEqual(images.cmd_approve(self.project, "ill1", "the author"), 0)
        placed = images.index(self.project)[0]
        self.assertTrue(placed["approved"] and placed["generated"])
        self.assertEqual(self.rules(images.image_findings(self.project)), set())
        self.assertIn("not a photograph", cite.image_markdown(placed))

    def test_a_life_has_no_illustrations(self):
        self.set_domain(None)
        r = self.run_tool("illustrate", self.root, self.spec(), "--dry-run")
        self.assertEqual(r.returncode, 3)
        self.assertIn("real pictures only", r.stdout)

class Publishing(VoiceTwoCase):
    """Where each episode stands on its way out (publish.py, PLAYBOOK §7). The author, 2026-10-20: he
    drives the pipeline by talking to the assistant, which answers "where is it?" from the files."""

    def episodes(self):
        import narration
        self.write(2, f"In 1901 the {ASSOC} elected Fixture. It was the women's society that ran the reading room.",
                   [("In 1901 the", E_ELECT), ("the women's society that ran", E_ELECT, "cast", ASSOC)])
        self.assertEqual(cite.cmd_book(self.project), 0)
        os.makedirs(self.project.path("podcast"), exist_ok=True)
        data = narration.build(self.project, use_files=True)
        _hw.save_json(self.project.path("podcast", "episodes.json"), data)
        return data

    def test_the_book_links_what_went_out(self):
        """2026-10-21: the site links each part's video and podcast episode, only once they are out."""
        import publish
        import series_book
        self.episodes()
        self.assertEqual(series_book.story_media(self.project), [], "nothing out, nothing linked")
        publish.record(self.project, 1, "video", ["url=https://youtu.be/x1"])
        self.assertEqual(series_book.story_media(self.project), [], "a video not uploaded is not linked")
        publish.record(self.project, 1, "video", ["uploaded=2026-10-21"])
        publish.record(self.project, 1, "podcast", ["url=https://mchatai.com/u/a/ep1/", "published=2026-10-21"])
        m = series_book.story_media(self.project)
        self.assertEqual((m[0]["video"], m[0]["audio"]), ("https://youtu.be/x1", "https://mchatai.com/u/a/ep1/"))
        publish.record(self.project, 1, "podcast", ["spotify=https://open.spotify.com/episode/x1"])
        self.assertEqual(series_book.story_media(self.project)[0]["audio"], "https://open.spotify.com/episode/x1",
                         "the episode on Spotify, a player anyone can open, before its feed file")
        publish.record(self.project, 1, "podcast", ["unpublished=2026-10-22"])
        self.assertEqual(series_book.story_media(self.project)[0]["audio"], "", "a taken-down episode is not linked")

    def test_the_author_may_publish_a_story_as_it_stands(self):
        import series_book
        story = {"review": {"author": "2026-10-21"}, "pendingSuggestions": 12}
        self.assertTrue(series_book.publishable(story), "suggestions waiting hold a story")
        story["review"]["asStands"] = True
        self.assertEqual(series_book.publishable(story), [], "unless the author published it as it stands")
        self.assertTrue(series_book.publishable({"review": {"asStands": True}, "pendingSuggestions": 0}),
                        "never without his sign-off")

    def test_record_refuses_what_it_does_not_know(self):
        import publish
        self.assertTrue(publish.record(self.project, 1, "radio", ["voiced=2026-10-20"]))
        self.assertTrue(publish.record(self.project, 1, "video", ["aproved=2026-10-20"]), "a typo is not a new key")
        self.assertTrue(publish.record(self.project, 1, "podcast", ["published"]), "not key=value")
        self.assertTrue(publish.record(self.project, 1, "podcast", []))
        meta = _hw.load_json(self.project.path("project.json"), {})
        self.assertNotIn("publishing", meta, "nothing refused was written")

    def test_status_follows_the_record_and_the_files(self):
        import publish
        self.assertEqual(publish.status_rows(self.project), [], "no episodes before narration.py episodes")
        data = self.episodes()
        self.assertEqual(publish.record(self.project, 1, "podcast", ["project=ABC", "voiced=2026-10-20"]), [])
        self.assertEqual(publish.record(self.project, 1, "podcast", ["published=2026-10-21"]), [])
        rows = {r["n"]: r for r in publish.status_rows(self.project)}
        self.assertEqual(len(rows), len(data["episodes"]))
        self.assertEqual(rows[1]["podcast"], {"project": "ABC", "voiced": "2026-10-20", "published": "2026-10-21"},
                         "a second record adds to the first")
        self.assertEqual(publish.podcast_cell(rows[1]["podcast"]), "published 2026-10-21")
        self.assertEqual(publish.video_cell(rows[1]["video"], rows[1]["files"], rows[1]["deck"]), "-")
        # The video's own files, then the record.
        os.makedirs(self.project.path("video"), exist_ok=True)
        _hw.save_json(self.project.path("video", "things-1.json"), {"episode": 1, "lines": {}})
        _hw.save_json(self.project.path("video", "beats-1.json"), {"beats": [{}, {}, {}], "seconds": 30})
        with open(self.project.path("video", "sheet-1.html"), "w") as fh:
            fh.write("<p>sheet</p>")
        meta = _hw.load_json(self.project.path("project.json"), {})
        meta["video"] = {"1": {"deck": "D1", "slides": 3}}
        _hw.save_json(self.project.path("project.json"), meta)
        self.assertEqual(publish.record(self.project, 1, "video", ["recorder=R1", f"export={self.project.path('nope.mp4')}"]), [])
        r = {r["n"]: r for r in publish.status_rows(self.project)}[1]
        self.assertEqual(publish.video_cell(r["video"], r["files"], r["deck"]),
                         "things · 3 beats · sheet · deck 3 slides · video · export missing")
        self.assertEqual(publish.record(self.project, 1, "video", ["approved=2026-10-22"]), [])
        r = {r["n"]: r for r in publish.status_rows(self.project)}[1]
        self.assertEqual(publish.video_cell(r["video"], r["files"], r["deck"]), "approved 2026-10-22")

    def test_two_jobs_finding_pictures_never_share_an_id_or_lose_a_find(self):
        """Episodes 2 and 3's video jobs ran at once (2026-10-20): both read broll.json, so both would
        take the next id, and the later save would drop the earlier one's pictures."""
        import threading
        import visuals
        os.makedirs(self.project.path("video", "broll"), exist_ok=True)
        _hw.save_json(self.project.path("video", "broll.json"), [{"id": "b3", "key": "k", "title": "File:A"}])
        rows = visuals.broll(self.project)
        ids = []
        threads = [threading.Thread(target=lambda: ids.extend(visuals.reserve_id(self.project, rows) for _ in range(10)))
                   for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len(ids), len(set(ids)), "every run claims its own ids")
        self.assertTrue(all(int(i[1:]) > 3 for i in ids))
        # Job A saves, then job B, which read the file before A saved.
        visuals.save_found(self.project, [{"id": "b4", "key": "x", "title": "File:X"}], {"x": {"found": 1}}, ["b4"])
        merged = visuals.save_found(self.project, [{"id": "b5", "key": "x", "title": "File:X"},
                                                   {"id": "b6", "key": "y", "title": "File:Y"}], {"y": {"found": 1}}, [])
        self.assertEqual([r["id"] for r in merged], ["b3", "b4", "b6"], "A's find kept, B's duplicate of it dropped")
        asked = _hw.load_json(self.project.path("video", "commons-asked.json"), {})
        self.assertEqual(set(asked), {"x", "y"})
        self.assertFalse(os.path.exists(self.project.path("video", "broll", "b4.reserved")), "a saved id's marker goes")
        # Ids stay unique at the save, whatever a run claimed.
        clash = visuals.save_found(self.project, [{"id": "b6", "key": "z", "title": "File:Z"}], {}, [])
        ids = [r["id"] for r in clash]
        self.assertEqual(len(ids), len(set(ids)), ids)
        # A run that read the list before those saves still claims above them: the disk is read again.
        stale = [{"id": "b3", "key": "k", "title": "File:A"}]
        self.assertGreater(int(visuals.reserve_id(self.project, stale)[1:]), 6)

    def test_a_picture_titled_after_another_event_is_not_this_story(self):
        """2026-10-20: a Battle of Magnesia relief, a Battle of Issus mosaic and the Gauls' sack of Rome
        were picked for Alesia's cavalry fights. A title naming another event's place is refused."""
        import visuals
        story = {visuals.stem(w) for w in ["Alesia", "Gergovia"]}
        for title in ["File:Battle of Magnesia.jpg", "File:battle of Issus mosaic.jpg",
                      "File:The First Invasion of Rome by the Gauls, Insult to Papirius.jpg"]:
            self.assertTrue(visuals.other_event({"title": title}, story), title)
        for title in ["File:Siege of Alesia.jpg", "File:The Battle at Gergovia.jpg", "File:Siege of the town walls.jpg",
                      "File:Grave monument of a cavalry soldier.jpg"]:
            self.assertIsNone(visuals.other_event({"title": title}, story), title)

    def test_numbers_are_read_whole(self):
        """2026-10-21, the author: "Thousand / foot" and "Twenty / Kilometers" meant nothing on a slide."""
        import visuals
        val = lambda t: [v for _, _, v in visuals.number_spans(t)]
        self.assertEqual(val("two hundred and forty thousand foot and eight thousand horse"), [240000, 8000])
        self.assertEqual(val("a mound three hundred and thirty feet broad"), [330])
        self.assertEqual(val("forty-six centurions"), [46])
        self.assertEqual(val("a Roman mile was a thousand paces"), [1000])
        self.assertEqual(val("two and three days"), [2, 3], "'and' joins only after a hundred or a thousand")
        self.assertEqual(val("11,000 paces"), [11000])
        fs = visuals.facts("Most modern historians put it at fifty thousand to a hundred thousand men.")
        self.assertEqual(fs[0]["text"], "50,000–100,000 men")
        fs = visuals.facts("Plutarch made it three hundred thousand. Most modern historians disagree.")
        self.assertEqual(fs[0]["label"], "", "a unit never runs past the sentence")
        self.assertEqual(visuals.facts("so his eleven miles come to about ten of ours")[0]["text"], "11 miles")
        self.assertEqual(visuals.facts("the outer ring ran fourteen Roman miles")[0]["text"], "14 Roman miles")
        self.assertEqual(visuals.with_numerals('he said "eighty thousand chosen men would perish" and twenty more'),
                         'he said "eighty thousand chosen men would perish" and 20 more', "a quotation is never changed")

    def test_a_number_card_says_what_it_counts(self):
        import visuals
        line = ("Caesar counted the relief army at about two hundred and forty thousand foot and eight thousand "
                "horse, and Plutarch made it three hundred thousand.")
        f = visuals.facts(line)[0]
        card = visuals.fact_card(line, f, "Most modern historians put it at fifty thousand to a hundred thousand men.")
        self.assertEqual(card["fact"], "About 240,000 foot")
        self.assertIn("relief army", card["label"])
        self.assertIn("300,000", card["label"])
        self.assertEqual(card["caption"], "Most modern historians put it at 50,000 to 100,000 men.",
                         "the next line, when it carries numbers too")
        line = "The outer line came to about twenty kilometres, a fair match, Napoleon the Third wrote, for Caesar's fourteen miles."
        card = visuals.fact_card(line, visuals.facts(line)[0], "The spade makes a better witness.")
        self.assertEqual(card["fact"], "About 20 kilometres")
        self.assertIn("outer line", card["label"])
        self.assertNotIn("caption", card, "a next line with no numbers stays off the card")

    def test_a_quote_card_carries_its_context_and_its_source(self):
        import visuals
        caesar = {"publisher": "Caesar (McDevitte & Bohn)", "title": "The Gallic Wars (De Bello Gallico), McDevitte & Bohn translation"}
        self.assertEqual(visuals.card_source(caesar), "Caesar, *The Gallic Wars*")
        line = ('The Mandubii, whose town it was, were sent out with their wives and children, and at the Roman '
                'rampart, "weeping, they begged" to be taken as slaves. In Caesar\'s telling, the besieged decided it.')
        card = visuals.quote_card(line, "weeping, they begged", caesar)
        self.assertIn("**“weeping, they begged”**", card["quote"], "the source's words marked, the narration around them")
        self.assertTrue(card["quote"].startswith("The Mandubii"))
        self.assertNotIn("assembly", card["quote"], "only the sentence that holds the quotation")
        self.assertEqual(card["attribution"], "Caesar, *The Gallic Wars*")
        # Whose words they are is in the sentence before: the card carries it, never a guessed name.
        card = visuals.quote_card('The Romans, he told them, "should be prevented from foraging."',
                                  "should be prevented from foraging.", caesar,
                                  previous="Vercingetorix called a council after these losses.", names=["Vercingetorix"])
        self.assertTrue(card["quote"].startswith("Vercingetorix called a council"), card["quote"])
        card = visuals.quote_card('But he wrote that "we are not allowed to deplore his defeat," for it was so.',
                                  "we are not allowed to deplore his defeat,", None,
                                  previous="Napoleon the Third admired him.", names=["Napoleon the Third"])
        self.assertTrue(card["quote"].startswith("Napoleon the Third admired him. He wrote"), card["quote"])

    def test_a_story_adds_its_own_context_words(self):
        """The domain spans every era, so "carnyx" belongs to Alesia's video/context.json, not to
        every pivotal history's searches (2026-10-20)."""
        import visuals
        before = visuals.context_words(self.project)
        self.assertNotIn(visuals.stem("carnyx"), before)
        os.makedirs(self.project.path("video"), exist_ok=True)
        _hw.save_json(self.project.path("video", "context.json"), ["carnyx", "oppidum", 7])
        after = visuals.context_words(self.project)
        self.assertIn(visuals.stem("carnyx"), after)
        self.assertIn(visuals.stem("oppidum"), after)
        self.assertTrue(before <= after, "the story's words add to the rest")


class WorldPool(FixtureCase):
    """The world around the story (voice.md §9): a pool of sourced period facts, picked by the plan,
    told once, checked at the chapter (the author, 2026-10-28)."""
    QUOTE = "In that decade the city printed more newspapers than any town of its size in the West"

    def setUp(self):
        super().setUp()
        import world
        self.world = world
        self.pool_dir = os.path.join(self.tmp, "_world", "demo")
        os.makedirs(os.path.join(self.pool_dir, "sources"))
        _hw.save_json(os.path.join(self.pool_dir, "project.json"), {"pool": True})
        with open(os.path.join(self.pool_dir, "sources", "s1.txt"), "w", encoding="utf-8") as fh:
            fh.write("A history of the press. " + self.QUOTE + ", and most of them were small.\n")
        _hw.save_json(os.path.join(self.pool_dir, "sources", "index.json"), [
            {"id": "s1", "url": "https://example.org/press", "title": "The press", "publisher": "Example",
             "kind": "book", "license": "pd", "file": "sources/s1.txt"}])
        _hw.save_json(os.path.join(self.pool_dir, "world.json"), {"id": "demo", "facts": [
            {"id": "w1", "topic": "news and records", "what": "The city printed many newspapers.",
             "when": "the 1890s", "source": "s1", "evidence": self.QUOTE, "fits": ["an editor's desk"]}]})
        self.pool = _hw.Project(self.pool_dir)
        meta = _hw.load_json(self.project.path("project.json"))
        meta["world"] = "demo"
        _hw.save_json(self.project.path("project.json"), meta)

    def set_picks(self, picks_by_chapter):
        plan = self.project.plan
        for ch in plan["chapters"]:
            ch["context"] = picks_by_chapter.get(ch["n"], [])
        _hw.save_json(self.project.path("plan.json"), plan)

    def plan_rules(self):
        t = _hw.thresholds(self.project)
        return self.rules(self.world.plan_findings(self.project, self.project.plan["chapters"], t))

    def test_check_refuses_a_fact_its_quote_does_not_carry(self):
        self.assertEqual(self.world.cmd_check(self.pool), 0)
        data = _hw.load_json(self.pool.path("world.json"))
        data["facts"].append({"id": "w2", "topic": "news and records", "what": "x", "when": "",
                              "source": "s1", "evidence": "words that the source never printed anywhere at all"})
        _hw.save_json(self.pool.path("world.json"), data)
        self.assertEqual(self.world.cmd_check(self.pool), 1)

    def test_adopt_copies_a_source_once_and_the_plan_accepts_the_pick(self):
        self.set_picks({1: [{"fact": "w1", "at": "the editor's desk"}]})
        self.assertIn("context_not_adopted", self.plan_rules())
        got = self.world.adopt(self.pool, self.project, ["w1"])
        again = self.world.adopt(self.pool, self.project, ["w1"])
        self.assertEqual(got[0][1], again[0][1], "a source the story has, by url, is reused")
        self.assertIn(self.QUOTE, self.project.source_text(got[0][1]))
        self.assertEqual(self.plan_rules(), set())

    def test_a_fact_is_told_once_in_a_book_and_once_across_a_pool(self):
        self.world.adopt(self.pool, self.project, ["w1"])
        self.set_picks({1: [{"fact": "w1", "at": "x"}], 2: [{"fact": "w1", "at": "y"}]})
        self.assertIn("context_twice", self.plan_rules())
        self.set_picks({1: [{"fact": "w9", "at": "x"}]})
        self.assertIn("context_unknown", self.plan_rules())
        other = os.path.join(self.tmp, "other-story")
        shutil.copytree(self.root, other)
        o = _hw.Project(other)
        ch = o.chapter(1)
        ch["claims"][0] = dict(ch["claims"][0], kind="era", about="w1")
        _hw.save_json(o.chapter_path(1), ch)
        self.set_picks({1: [{"fact": "w1", "at": "x"}]})
        self.assertIn("context_repeat", self.plan_rules())

    def test_the_chapter_must_tell_its_pick(self):
        self.world.adopt(self.pool, self.project, ["w1"])
        self.set_picks({1: [{"fact": "w1", "at": "x"}]})
        t = _hw.thresholds(self.project)
        claims = self.project.chapter(1)["claims"]
        self.assertIn("context_missing", self.rules(self.world.chapter_findings(self.project, 1, claims, t)))
        told = claims + [{"id": "cw1", "kind": "era", "about": "w1", "text": "The city printed many papers.",
                          "source": "s1", "evidence": self.QUOTE}]
        self.assertNotIn("context_missing", self.rules(self.world.chapter_findings(self.project, 1, told, t)))
        self.set_picks({})
        self.assertIn("context_unplanned",
                      self.rules(self.world.chapter_findings(self.project, 1, told, t), hard_only=False))

    def test_a_season_never_tells_a_later_seasons_event(self):
        """2026-10-29: the 57 BC pass told 54 BC's siege of Quintus Cicero's camp; no check caught it."""
        season_root = os.path.join(self.tmp, "gaul-57bc")
        shutil.copytree(self.root, season_root)
        self.project = _hw.Project(season_root)
        meta = _hw.load_json(self.project.path("project.json"))
        meta["campaign"] = "caesar-in-gaul"
        _hw.save_json(self.project.path("project.json"), meta)
        data = _hw.load_json(self.pool.path("world.json"))
        data["facts"][0]["tells"] = "54 BC"
        _hw.save_json(self.pool.path("world.json"), data)
        self.world.adopt(self.pool, self.project, ["w1"])
        self.set_picks({1: [{"fact": "w1", "at": "x"}]})
        self.assertIn("context_later_season", self.plan_rules())
        t = _hw.thresholds(self.project)
        told = self.project.chapter(1)["claims"] + [{"id": "cw1", "kind": "era", "about": "w1", "text": "x",
                                                     "source": "s1", "evidence": self.QUOTE}]
        self.assertIn("context_later_season", self.rules(self.world.chapter_findings(self.project, 1, told, t)))
        data["facts"][0]["tells"] = "58 BC"          # an earlier season's event is a callback, welcome
        _hw.save_json(self.pool.path("world.json"), data)
        self.assertNotIn("context_later_season", self.plan_rules())
        data["facts"][0]["tells"] = None             # a custom any season may tell
        _hw.save_json(self.pool.path("world.json"), data)
        self.assertNotIn("context_later_season", self.plan_rules())

    def test_a_story_without_a_pool_is_untouched(self):
        meta = _hw.load_json(self.project.path("project.json"))
        meta.pop("world")
        _hw.save_json(self.project.path("project.json"), meta)
        self.assertEqual(self.plan_rules(), set())


LESSON_BOXES = ["The idea", "As it was written", "How it works", "Worked example", "Try it", "Today",
                "Where it stopped"]


def lesson_text(boxes=LESSON_BOXES, questions=6):
    idea = ("A logarithm turns a long multiplication into an addition. You look up each number's logarithm in a "
            "table, add the two, and look the sum back up. The answer is the product. Napier spent years "
            "computing his table by hand so that anyone could do this in a minute, and Briggs made the table "
            "easier still by building it on ten.")
    body = {
        "The idea": idea,
        "As it was written": "Napier wrote his preface for the calculators who spent their days on long sums.",
        "How it works": "Each logarithm is an exponent, and adding exponents multiplies the numbers they stand for.",
        "Worked example": "Take two numbers, find their logarithms, add them, and read the answer back.",
        "Try it": " ".join(["What do you add to multiply? You add the logarithms."] * questions),
        "Today": "The decibel and the pH scale are both logarithms, so a logarithm is on every sound meter.",
        "Where it stopped": "Logarithms only compute. What is a speed at one instant?",
    }
    return "\n\n".join(f"{b}\n\n{body[b]}" for b in boxes)


class MathLessons(VoiceTwoCase):
    """Every season teaches its mathematics (campaign.md §7; the author, 2026-11-27: "I want to be sure
    that there are mathematical useful concepts with each point in history")."""

    SLUG = "math-1614-logarithms"

    def setUp(self):
        super().setUp()
        import lesson
        self.lesson = lesson
        season_root = os.path.join(self.tmp, self.SLUG)
        shutil.copytree(self.root, season_root)
        self.project = _hw.Project(season_root)
        meta = _hw.load_json(self.project.path("project.json"))
        meta["campaign"] = "history-of-mathematics"
        _hw.save_json(self.project.path("project.json"), meta)
        self.camp, self.season = lesson.season_of(self.project)
        self.ids = [c["id"] for c in lesson.concepts(self.season)]

    def plan_rules(self, hard_only=False):
        return {r for r in self.rules(richness.validate_plan(self.project, write=False), hard_only) if r.startswith("lesson")}

    def add_lesson(self, n=3, **kw):
        self.edit_plan(lambda p: p["chapters"].append({"n": n, "title": "The mathematics", "role": "lesson",
                                                       "events": [], "concepts": list(self.ids), **kw}))

    def test_the_campaign_files_ladder_never_reaches_forward(self):
        self.assertEqual(self.rules(self.lesson.check_findings(self.camp)), set())
        camp = json.loads(json.dumps(self.camp))
        camp["seasons"][0]["mathematics"]["concepts"][0]["buildsOn"] = ["derivative"]
        self.assertIn("builds_forward", self.rules(self.lesson.check_findings(camp)))
        self.assertEqual(len(camp["seasons"]), 15, "the outline approved 2026-11-22, Lovelace as episode 14")
        self.assertEqual([s["episode"] for s in camp["seasons"]], list(range(1, 16)))

    def test_a_math_season_plans_one_lesson_after_its_story(self):
        self.assertEqual(self.plan_rules(hard_only=True), {"lesson_missing"})
        self.add_lesson()
        self.assertEqual(self.plan_rules(), set())
        richness.validate_plan(self.project, write=True)
        planned = self.project.plan_chapter(3)
        self.assertEqual(planned["ceilingWords"], self.season["mathematics"]["lessonWords"][1])
        self.assertNotIn("floorWords", planned)
        self.edit_plan(lambda p: p["chapters"].append({"n": 4, "title": "Afterword", "role": "afterword", "events": []}))
        self.assertEqual(self.plan_rules(), set())                       # lesson, then the afterword
        self.edit_plan(lambda p: p["chapters"].insert(0, p["chapters"].pop(2)))
        self.assertIn("lesson_misplaced", self.plan_rules())              # before the story's chapters

    def test_a_lesson_takes_no_events_and_never_reaches_forward(self):
        self.add_lesson(concepts=self.ids + ["orders-of-magnitude"])     # an earlier season's concept: welcome
        self.assertEqual(self.plan_rules(), set())
        self.edit_plan(lambda p: p["chapters"][-1].update(concepts=self.ids + ["derivative"], events=["e01"]))
        self.assertTrue({"lesson_concepts_unknown", "lesson_has_events"} <= self.plan_rules(hard_only=True))
        self.edit_plan(lambda p: p["chapters"][-1].update(concepts=self.ids[:1], events=[]))
        self.assertEqual(self.plan_rules(), {"lesson_concepts_missing"})  # soft: the season's others

    def test_the_lesson_carries_its_six_boxes_in_order(self):
        import explainer
        self.add_lesson()
        self.write(3, lesson_text())
        self.assertEqual(self.rules(explainer.box_findings(self.project, 3, self.project.chapter(3))), set())
        self.write(3, lesson_text(boxes=[b for b in LESSON_BOXES if b != "Try it"]))
        self.assertIn("box_missing", self.rules(explainer.box_findings(self.project, 3, self.project.chapter(3))))
        swapped = LESSON_BOXES[:2] + [LESSON_BOXES[3], LESSON_BOXES[2]] + LESSON_BOXES[4:]
        self.write(3, lesson_text(boxes=swapped))
        self.assertIn("box_order", self.rules(explainer.box_findings(self.project, 3, self.project.chapter(3))))
        self.write(3, lesson_text(questions=4))                          # the season asks tryIt = 6
        self.assertEqual(self.season["mathematics"]["tryIt"], 6)
        self.assertIn("box_questions", self.rules(explainer.box_findings(self.project, 3, self.project.chapter(3))))
        self.assertEqual(explainer.box_findings(self.project, 1, self.project.chapter(1)), [])   # a story chapter

    def test_the_lesson_is_mostly_the_writers_and_names_its_concepts(self):
        self.add_lesson()
        take = " ".join(["Think of what four hundred dollars meant to a house on Water Street, and what a house meant."] * 4)
        self.write(3, f"{ARRIVAL} {COST} {take}", FACTS)
        self.assertNotIn("writer_share", self.found())
        unnamed = self.rules(self.lesson.chapter_findings(self.project, 3, self.project.chapter(3)), hard_only=False)
        self.assertIn("lesson_concept_unnamed", unnamed)
        self.write(3, lesson_text())
        notes = [f for f in self.lesson.chapter_findings(self.project, 3, self.project.chapter(3))
                 if f["rule"] == "lesson_concept_unnamed"]
        unnamed = {f["message"].split()[3] for f in notes}                  # "the lesson lists <id> and …"
        self.assertNotIn("logarithms", unnamed)                            # it says "logarithm"
        self.assertIn("log-tables", unnamed)                               # it never says "log table"

    def test_a_later_seasons_idea_is_noted_and_an_earlier_ones_welcome(self):
        self.write(1, f"{ARRIVAL} {COST} The myriad of earlier sums was nothing like the derivative.", FACTS)
        found = self.lesson.chapter_findings(self.project, 1, self.project.chapter(1))
        self.assertEqual({f["rule"] for f in found}, {"later_idea"})
        self.assertTrue(all(f["severity"] == "soft" for f in found))
        self.assertTrue(any("'derivative'" in f["message"] for f in found))
        self.assertFalse(any("myriad" in f["message"] for f in found))   # season 4's word, a callback
        self.write(1, f'{ARRIVAL} {COST} A later reader called it "the derivative of the table" in print.', FACTS)
        self.assertEqual(self.lesson.chapter_findings(self.project, 1, self.project.chapter(1)), [])

    # The author, 2026-12-09, on the physics book's first season (campaign.md §6): "I don't want very many
    # paragraphs devoted to who came up with what when", "bring back to the modern day with examples of
    # technological or engineering processes", and an introduction that brings the reader in.

    def focus_rules(self):
        return {r for r in self.rules(richness.validate_plan(self.project, write=False), True)
                if r.startswith(("focus", "today"))}

    def body(self):
        return [c for c in self.project.plan["chapters"] if c.get("role") not in ("lesson", "afterword")]

    def test_each_body_chapter_has_a_focus_and_enough_carry_today(self):
        self.add_lesson(n=9)
        self.assertEqual(self.focus_rules(), {"focus_missing", "today_missing"})
        today = [{"use": "a ship's load line", "at": "the crown sinks"}]
        self.edit_plan(lambda p: [c.update(focus="method", today=today) for c in p["chapters"] if c.get("role") != "lesson"])
        self.assertEqual(self.focus_rules(), set())
        self.edit_plan(lambda p: p["chapters"][0].update(focus="priority"))
        self.assertEqual(self.focus_rules(), {"focus_unknown"}, "no chapter is about who was first")
        self.edit_plan(lambda p: p["chapters"][0].update(focus="period", today=[{"use": "a hydrometer"}]))
        self.assertIn("today_malformed", self.focus_rules())
        self.edit_plan(lambda p: [c.pop("today", None) for c in p["chapters"][1:]])
        self.edit_plan(lambda p: p["chapters"][0].update(today=today))
        need = max(2, -(-len(self.body()) // 2))
        self.assertEqual("today_missing" in self.focus_rules(), min(need, len(self.body())) > 1)

    def test_who_was_first_is_told_in_passing(self):
        def chapter(text, n=1):
            self.write(n, text, FACTS)
            return self.rules(self.lesson.chapter_findings(self.project, n, self.project.chapter(n)), True)
        passing = f"{ARRIVAL} {COST} She was the first to open one there."
        self.assertEqual(chapter(passing), set())
        heavy = ("Heath wrote that she had no predecessors. In his 1920 edition he put it more softly. "
                 "The manuscript was lost for a century. Scholars printed it again in 1906.")
        self.assertEqual(chapter(f"{passing}\n\n{heavy}"), {"priority_dense", "priority_paragraphs"})
        n1 = int(self.project.plan["chapters"][0]["n"])
        self.assertEqual(n1, 1)
        self.edit_plan(lambda p: p["chapters"][0].update(compare="her house beside the hotel's"))
        self.assertEqual(chapter(f"{passing}\n\n{heavy}"), {"priority_dense"}, "two approaches compared: one paragraph")
        self.assertEqual(chapter(f"{heavy}\n\n{ARRIVAL}\n\n{heavy}"), {"priority_dense", "priority_paragraphs"})
        self.assertEqual(chapter(f'{ARRIVAL} {COST} "The first to open a house, the earliest edition says," she wrote.'),
                         set(), "a quotation is the speaker's, not the book's emphasis")
        self.add_lesson(n=9)
        self.assertEqual(chapter(f"{heavy}\n\n{heavy}", n=9), set(), "the lesson's As it was written names its author")

    def test_the_introduction_opens_on_the_place_not_a_teller(self):
        def intro(text):
            self.write(0, text, FACTS)
            return self.rules(self.lesson.chapter_findings(self.project, 0, self.project.chapter(0)), True)
        self.assertEqual(intro(f"Heath wrote that the story was told late. {ARRIVAL}\n\n{COST}"), {"intro_opens_on_teller"})
        self.assertEqual(intro(f"{ARRIVAL}\n\n{COST} Heath wrote that the story was told late."), set())
        self.assertIn("priority_paragraphs",
                      intro(f"{ARRIVAL}\n\nHeath wrote that she had no predecessors. Scholars doubt it.\n\n{COST}"),
                      "an introduction spends no paragraph on who was first")

    def test_a_planned_today_is_told_as_a_today_claim(self):
        self.edit_plan(lambda p: p["chapters"][0].update(today=[{"use": "a ship's load line", "at": "the end"}]))
        n = int(self.project.plan["chapters"][0]["n"])
        self.write(n, f"{ARRIVAL} {COST}", FACTS)
        found = self.lesson.chapter_findings(self.project, n, self.project.chapter(n))
        self.assertEqual(self.rules(found, True), {"today_untold"})
        self.write(n, f"{ARRIVAL} {COST}", [FACTS[0], FACTS[1] + ("today",)])
        self.assertEqual(self.rules(self.lesson.chapter_findings(self.project, n, self.project.chapter(n)), True), set())

    def test_a_story_outside_a_teaching_campaign_is_untouched(self):
        self.project = _hw.Project(self.root)
        self.assertEqual(self.plan_rules(), set())
        self.write(1, f"{ARRIVAL} {COST} The derivative of it all.", FACTS)
        self.assertEqual(self.lesson.chapter_findings(self.project, 1, self.project.chapter(1)), [])


class CampaignBook(unittest.TestCase):
    """A war told as a book reads its seasons in order under short part titles (campaign.md §5)."""

    def test_part_titles_and_spoken_ranges(self):
        import campaign_book
        camp = {"title": "Caesar in Gaul"}
        self.assertEqual(campaign_book.short_title(camp, {"when": "58 BC",
                         "subject": "Caesar in Gaul, 58 BC: the Helvetii and Ariovistus"}),
                         "58 BC: The Helvetii and Ariovistus")
        self.assertEqual(campaign_book.short_title(camp, {"when": "52 BC", "subject": "The Siege of Alesia"}),
                         "52 BC: The Siege of Alesia", "a landed story keeps its own title, after the year")
        self.assertEqual(campaign_book.said("Part nine. 51–50 BC: Uxellodunum."), "Part nine. 51 to 50 BC: Uxellodunum.")
        # Easton garbled "Part five. 54 BC." as "By 4 Porn BC"; a heading spells its years out.
        self.assertEqual(campaign_book.spoken_heading("five", "54 BC: Britain again"),
                         "Part five. Fifty-four BC. Britain again.")
        self.assertEqual(campaign_book.spoken_heading("nine", "51–50 BC: Uxellodunum and the end of the war"),
                         "Part nine. Fifty-one to fifty BC. Uxellodunum and the end of the war.")
        self.assertEqual(campaign_book.spoken_heading("two", "1588: The Armada"), "Part two. Fifteen eighty-eight. The Armada.")
        self.assertEqual(campaign_book.spoken_heading("one", "The Siege"), "Part one. The Siege.")

    def test_the_campaign_file_reads_in_episode_order(self):
        import campaign_book
        camp = campaign_book.campaign("caesar-in-gaul")
        eps = [s["episode"] for s in camp["seasons"]]
        self.assertEqual(eps, sorted(eps))
        slugs = [s.get("story") or s.get("slug") for s in camp["seasons"]]
        self.assertEqual(len(slugs), len(set(slugs)))
        for slug, titles in (camp.get("book") or {}).get("skip", {}).items():
            self.assertIn(slug, slugs, "book.skip names a season of this campaign")


class Epub(FixtureCase):
    """epub.py: a private EPUB 3 of a project, for Apple Books (the author, 2026-11-18: "bound the audiobook & ebook
    for this so I can read it on my iphone")."""

    def setUp(self):
        super().setUp()
        import epub
        with self.assertRaises(epub.Refused, msg="an unanchored claim refuses the book, as cite.py render does"):
            epub.build(self.root, os.path.join(self.tmp, "refused.epub"))
        ch2 = self.project.chapter(2)
        ch2["claims"] = [c for c in ch2["claims"] if c["source"] in self.project.sources]
        for c in ch2["claims"]:
            c["anchor"] = " ".join(cite.flat_sentences(ch2["text"])[0][2].split()[:6])
        _hw.save_json(self.project.chapter_path(2), ch2)

    def build(self):
        import epub
        path, info = epub.build(self.root, os.path.join(self.tmp, "book.epub"))
        import zipfile
        return zipfile.ZipFile(path), info

    def add_box(self):
        ch = _hw.load_json(self.project.chapter_path(1))
        ch["text"] += "\n\nCheck yourself\n\nWhat did she open?\n\nA boarding house on Water Street.\n\nThe next part is the war."
        _hw.save_json(self.project.chapter_path(1), ch)

    def test_a_tiny_project_builds(self):
        z, info = self.build()
        self.assertEqual(info["chapters"], len(cite.book_numbers(self.project)))
        self.assertGreater(info["words"], 0)
        self.assertEqual(info["warnings"], [])
        self.assertIn("OEBPS/ch01.xhtml", z.namelist())

    def test_the_first_entry_is_the_uncompressed_mimetype(self):
        import zipfile
        z, _ = self.build()
        first = z.infolist()[0]
        self.assertEqual(first.filename, "mimetype")
        self.assertEqual(first.compress_type, zipfile.ZIP_STORED)
        self.assertEqual(z.read("mimetype"), b"application/epub+zip")
        with open(z.filename, "rb") as fh:
            self.assertEqual(fh.read(58)[30:58], b"mimetypeapplication/epub+zip", "readers sniff the bytes at offset 30")

    def test_every_xhtml_and_the_package_parse_as_xml(self):
        from xml.etree import ElementTree
        self.add_box()
        z, _ = self.build()
        docs = [n for n in z.namelist() if n.endswith((".xhtml", ".opf", ".xml"))]
        self.assertGreaterEqual(len(docs), 4)
        for name in docs:
            ElementTree.fromstring(z.read(name))

    def test_the_nav_lists_every_chapter(self):
        z, _ = self.build()
        nav = z.read("OEBPS/nav.xhtml").decode()
        chapters = [n for n in z.namelist() if re.fullmatch(r"OEBPS/ch\d\d\.xhtml", n)]
        self.assertEqual(len(chapters), len(cite.book_numbers(self.project)))
        for name in chapters:
            self.assertIn(f'href="{name[6:]}"', nav)
        for n in cite.book_numbers(self.project):
            self.assertIn(html_escape(self.project.chapter(n)["title"]), nav)

    def test_markers_link_to_the_chapters_notes_and_boxes_are_boxes(self):
        self.add_box()
        z, _ = self.build()
        doc = z.read("OEBPS/ch01.xhtml").decode()
        self.assertIn('href="#n1"', doc)
        self.assertIn('<li id="n1"', doc)
        self.assertIn('<section class="box box-check-yourself"', doc)
        self.assertIn('<p class="q">What did she open?</p>', doc)
        box = doc[doc.index("box-check-yourself"):]
        self.assertLess(box.index("</section>"), box.index("The next part is the war."),
                        "the chapter's last paragraph is its turn, outside the last box")

    def test_a_picture_lands_after_the_paragraph_its_after_names(self):
        from xml.etree import ElementTree
        tiny_png(self.project.path("images", "img1.png"), 4, 3)
        _hw.save_json(self.project.path("images", "index.json"), [{
            "id": "img1", "chapter": 1, "after": "That year she opened her boarding house", "file": "images/img1.png",
            "caption": "The boarding house on Water Street, about 1895", "artist": "Fixture studio",
            "license": "Public domain"}])
        os.makedirs(self.project.path("diagrams"))
        with open(self.project.path("diagrams", "d1.svg"), "w") as fh:
            fh.write('<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"><rect width="10" height="10"/></svg>')
        _hw.save_json(self.project.path("diagrams", "index.json"),
                      [{"chapter": 1, "file": "diagrams/d1.svg", "after": "came to Harbor Town from Ohio", "caption": "A map"}])
        z, info = self.build()
        self.assertEqual(info["pictures"], 2)
        self.assertIn("OEBPS/pictures/img1.png", z.namelist())
        self.assertIn("OEBPS/diagrams/d1.svg", z.namelist())
        ns = {"x": "http://www.w3.org/1999/xhtml"}
        section = ElementTree.fromstring(z.read("OEBPS/ch01.xhtml")).find("x:body/x:section", ns)
        kids = list(section)
        for src, after in (("pictures/img1.png", "That year she opened her boarding house"),
                           ("diagrams/d1.svg", "came to Harbor Town from Ohio")):
            at = next(i for i, el in enumerate(kids) if el.tag.endswith("figure") and el.find("x:img", ns).get("src") == src)
            self.assertIn(after, "".join(kids[at - 1].itertext()), f"{src} follows the paragraph its `after` names")
        opf = z.read("OEBPS/content.opf").decode()
        self.assertIn('href="pictures/img1.png" media-type="image/png"', opf)
        doc = z.read("OEBPS/ch01.xhtml").decode()
        self.assertIn("The boarding house on Water Street, about 1895.", doc)
        self.assertIn('<span class="credit">Fixture studio, Public domain.</span>', doc)


def html_escape(text):
    import html
    return html.escape(text, quote=True)



class WhoTells(VoiceTwoCase):
    """campaign.md §6, "Tell it; do not report who told it" (the author, 2026-12-04: the book "focus[es] a
    lot on who did what first and who said what … it kind of bogs down the reading")."""

    def tellers(self, text):
        import storytelling
        return [w for w, _ in storytelling.tellers(text, storytelling.telling_config(self.project))]

    def test_one_teller_crowding_a_chapter_is_a_soft_note(self):
        self.write(3, " ".join(f"Heath writes that the polygon of {n} sides lies inside the circle."
                               for n in ("six", "twelve", "twenty-four", "forty-eight", "ninety-six")))
        soft = self.found(3, hard_only=False)
        self.assertIn("teller_crowds", soft)
        self.assertIn("telling_dense", soft)
        self.assertNotIn("teller_crowds", self.found(3))               # a note for the editor, never a failed gate
        self.assertNotIn("telling_dense", self.found(3))

    def test_a_chapter_that_tells_it_plainly_gets_no_note(self):
        self.write(3, "Archimedes began with two hexagons. He doubled their sides four times. "
                      "Sir Thomas Heath writes that the working fills a page. The rim lay between two fractions.")
        self.assertFalse({"teller_crowds", "telling_dense"} & self.found(3, hard_only=False))

    def test_who_counts_as_telling(self):
        self.assertEqual(self.tellers(
            "Archimedes began with two hexagons. Later Heath wrote that the proof is lost. He added that Eudoxus "
            "found it. According to Plutarch, a soldier killed him. In Livy's account, the soldier did not know him. "
            "Rouse Ball notes how late the table came. The Greeks held that a curve was not a line. "
            "By the account of Rao, he sailed in March. By a modern account his ship was the Nevasa."),
            ["Heath", "Heath", "Plutarch", "Livy", "Ball", "Rao", "(an account)"])

    def test_words_inside_a_quotation_are_not_the_books_telling(self):
        self.assertEqual(self.tellers('A letter of that year reads "Heath writes that nothing here is certain." '
                                      'Hieron gave him the crown to weigh.'), [])

    def test_measure_shows_who_tells_most(self):
        import storytelling
        self.write(3, "Heath writes that it is so. Heath notes that it was so. Plutarch says that he died. Then he died.")
        row = next(r for r in storytelling.measure(self.project)[0] if r["n"] == 3)
        self.assertEqual((row["told"], row["topTeller"], row["topTold"]), (3, "Heath", 2))

    def test_a_domain_without_the_block_is_left_alone(self):
        import storytelling
        saved = storytelling.telling_config
        storytelling.telling_config = lambda project: None
        try:
            self.write(3, "Heath writes that it is so. " * 6)
            self.assertEqual(storytelling.telling_findings(self.project, 3, self.project.chapter(3)), [])
        finally:
            storytelling.telling_config = saved


if __name__ == "__main__":
    unittest.main(verbosity=1)
