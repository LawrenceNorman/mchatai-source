#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pint==0.24.4", "simplemma==2.0.0", "pytest", "jsonschema"]
# ///
"""Tests for Learning Physics: the units engine, the built files and the shared shapes, for one book of the series.

    uv run --script learning/courses/physics-1/tools/test_physics.py                  # Book 1
    PHYSICS_BOOK=3 uv run --script learning/courses/physics-1/tools/test_physics.py   # Book 3

No model is called. The blind reader is check.py --blind.
"""
import json
import pathlib
import subprocess
import sys

import pytest

import build
import qty

COURSE = build.load_course()
UNITS = [u for u in COURSE["units"] if u.get("status") == "written"]
SCHEMAS = build.LEARNING / "schemas"
BOOK = build.BOOK
TOOLS = pathlib.Path(__file__).resolve().parent


def calc_of(givens, calcs):
    return qty.Calc({}, givens, calcs, "test")


# ── the units engine ─────────────────────────────────────────────────────────

def test_rounds_half_up_like_a_calculator():
    assert qty.round_half_up(2.25, 1) == 2.3
    assert qty.round_half_up(0.125, 2) == 0.13


def test_float_noise_does_not_change_a_rounding():
    assert qty.fmt_number(0.145 * 3000, 2) == "440"


def test_big_and_small_numbers_print_in_powers_of_ten():
    assert qty.fmt_number(5.0e5, 2) == "5.0 × 10⁵"
    assert qty.fmt_number(2.8e-7, 2) == "2.8 × 10⁻⁷"
    assert qty.fmt_number(12000, 2) == "12,000"
    assert qty.fmt_number(0.00271, 3) == "0.00271"


def test_a_unit_that_comes_out_wrong_is_caught():
    c = calc_of({"m": {"v": "2.0 kg"}, "a": {"v": "3.0 m/s^2"}}, [{"let": "F", "be": "m*a", "unit": "J", "sig": 2}])
    assert any("comes out in" in p for p in c.problems), c.problems


def test_too_many_figures_are_caught():
    c = calc_of({"d": {"v": "12 m"}, "t": {"v": "7.0 s"}}, [{"let": "v", "be": "d/t", "unit": "m/s", "sig": 4}])
    assert c.problems, "keeping 4 figures from 2-figure inputs should be refused"


def test_too_few_figures_are_caught():
    c = calc_of({"d": {"v": "12.00 m"}, "t": {"v": "7.000 s"}}, [{"let": "v", "be": "d/t", "unit": "m/s", "sig": 1}])
    assert c.problems


def test_later_steps_use_the_printed_value():
    c = calc_of({"d": {"v": "10 m", "sig": 2}, "t": {"v": "3.0 s"}},
                [{"let": "v", "be": "d/t", "unit": "m/s", "sig": 2}, {"let": "back", "be": "v*t", "unit": "m", "sig": 2}])
    assert c.text("v", "") == "3.3 m/s"
    assert c.text("back", "") == "9.9 m"     # 3.3 × 3.0, as the learner works it, not the unrounded 10


def test_a_slip_is_worked_on_the_bare_printed_numbers():
    c = calc_of({"v": {"v": "54 km/h"}}, [{"let": "ms", "be": "v", "unit": "m/s", "sig": 2}])
    assert c.text("ms", "") == "15 m/s"
    assert c.slip("v*3.6", "ms") == "190 m/s"


def test_cube_root_prints_as_a_cube_root():
    c = calc_of({"V": {"v": "8.0 m^3"}}, [{"let": "L", "be": "V**(1/3)", "unit": "m", "sig": 2}])
    assert "∛(8.0 m³)" in c.lines["L"] and c.text("L", "") == "2.0 m"


def test_no_doubled_brackets():
    c = calc_of({"R": {"v": "6.371e6 m"}, "M": {"v": "5.972e24 kg"}},
                [{"let": "x", "be": "M/R**2", "unit": "kg/m^2", "sig": 3}])
    assert "((" not in c.lines["x"]


# ── the course ───────────────────────────────────────────────────────────────

def test_thirteen_units_are_written():
    first = 13 * (BOOK - 1) + 1
    assert len(UNITS) == 13
    assert [u["order"] for u in UNITS] == list(range(first, first + 13))


def test_course_file_matches_its_schema():
    jsonschema = pytest.importorskip("jsonschema")
    jsonschema.validate(build.raw_course(build.COURSE_ID), json.loads((TOOLS.parent / "schema.json").read_text()))


def test_the_schema_lists_every_figure_kind():
    import figures
    schema = json.loads((TOOLS.parent / "schema.json").read_text())
    kinds = schema["properties"]["units"]["items"]["properties"]["figures"]["additionalProperties"]["properties"]["kind"]["enum"]
    assert sorted(kinds) == sorted(figures.KINDS)


def test_every_constant_has_a_source():
    for name, spec in COURSE["constants"].items():
        src = spec.get("source") or {}
        assert src.get("title") and src.get("url", "").startswith("https://"), name


def test_heat_volume_is_never_linked():
    for u in UNITS:
        for r in u.get("readAround", []) + u.get("facts", []):
            assert r["volume"] != "heat", u["id"]


@pytest.mark.parametrize("unit", UNITS, ids=lambda u: u["id"])
def test_built_files_match_the_course_file(unit):
    made, calc = build.build_unit(COURSE, unit, write=False)
    assert not calc.problems, calc.problems
    folder = build.COURSE_DIR / "units" / unit["id"]
    assert (folder / "chapter.md").read_text() == made["chapter"], "run build.py: chapter.md is stale"
    assert json.loads((folder / "quiz.json").read_text()) == made["quiz"], "run build.py: quiz.json is stale"
    assert json.loads((folder / "days.json").read_text()) == made["days"], "run build.py: days.json is stale"
    for fid, svg in made["svgs"].items():
        assert (folder / "figures" / f"{fid}.svg").read_text() == svg


@pytest.mark.parametrize("unit", UNITS, ids=lambda u: u["id"])
def test_predict_first_with_a_named_wrong_idea(unit):
    made, calc = build.build_unit(COURSE, unit, write=False)
    q1, text = made["questions"][0], made["chapter"]
    wrong = qty.fill(unit["predict"]["wrong"]["option"], calc)
    assert q1["key"] in q1["options"] and wrong in q1["options"] and wrong != q1["key"]
    assert text.index(q1["ask"]) < text.index("\n> "), "the prediction must come before the first working"


@pytest.mark.parametrize("unit", UNITS, ids=lambda u: u["id"])
def test_quiz_matches_the_shared_shape(unit):
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((SCHEMAS / "quiz-set.v2.schema.json").read_text())
    quiz = json.loads((build.COURSE_DIR / "units" / unit["id"] / "quiz.json").read_text())
    jsonschema.validate(quiz, schema)


@pytest.mark.parametrize("name,schema", [("guide.json", "guide.v1.schema.json"), ("materials.json", "materials.v1.schema.json")])
def test_guide_files_match_the_shared_shapes(name, schema):
    jsonschema = pytest.importorskip("jsonschema")
    data = json.loads((build.GUIDE_DIR / name).read_text())
    jsonschema.validate(data, json.loads((SCHEMAS / schema).read_text()))


def test_every_guide_check_names_a_real_question():
    g = json.loads((build.GUIDE_DIR / "guide.json").read_text())
    ids = set()    # the guide spans the series, so its checks may name any book's questions
    for course_id in build.SERIES:
        for quiz_file in (build.LEARNING / "courses" / course_id / "units").glob("*/quiz.json"):
            quiz = json.loads(quiz_file.read_text())
            ids |= {f"{quiz['id']}/{q['id']}" for q in quiz["questions"]}
    for idea in g["ideas"]:
        assert idea["checks"], idea["id"]
        assert set(idea["checks"]) <= ids, idea["id"]


def test_the_checks_find_nothing():
    run = subprocess.run([sys.executable, str(TOOLS / "check.py"), "--book", str(BOOK)], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout[-2000:]
    assert run.stdout.strip().endswith("0 problems")


# ── the listening edition (audiobook.py) ─────────────────────────────────────

import audiobook  # noqa: E402


@pytest.mark.parametrize("page, ear", [
    ("9.81 m/s²", "9.81 metres per second squared"),
    ("6.77 × 10⁶ m", "6.77 times ten to the sixth metres"),
    ("2.8 × 10⁻⁷ N", "2.8 times ten to the minus seventh newtons"),
    ("1 m", "1 metre"),
    ("22°", "22 degrees"),
    ("f = μFₙ", "f equals mu F n"),
    ("v = u + at", "v equals u plus a t"),
    ("v = √(μₛgr)", "v equals the square root of mu s g r"),
    ("Fₙ = m(g + a)", "F n equals m times the sum of g and a"),
    ("v = Δx/Δt", "v equals delta x over delta t"),
    ("Set ρgh = p₀", "Set rho g h equals p nought"),
    ("20 °C", "20 degrees Celsius"),
    ("3.4 eV", "3.4 electronvolts"),
    ("200 MeV", "200 million electronvolts"),
    ("6.6 × 10⁻³⁵ N", "6.6 times ten to the minus thirty-fifth newtons"),
    ("8.95 × 10³⁷ W", "8.95 times ten to the thirty-seventh watts"),
    ("0.841 fm", "0.841 femtometres"),
    ("E = mc²", "E equals m c squared"),
    ("γ = 1/√(1 − β²)", "gamma equals 1 over the square root of 1 minus beta squared"),
    ("(γ − 1)mc²", "gamma minus 1, all times m c squared"),
])
def test_the_ear_hears_words_not_symbols(page, ear):
    assert audiobook.listen(page) == ear


def test_the_voice_says_a_lone_m_or_c_by_name():
    # Easton blurred "m c squared" into "me squared"; only the voice's text changes, never the reader's
    assert audiobook.voiced("E equals m c squared, and G M over c. I'm sure it's a cm.") == \
        "E equals em see squared, and G em over see. I'm sure it's a cm."


@pytest.mark.skipif(BOOK != 1, reason="worked from Book 1's unit 7")
def test_a_worked_line_is_its_rule_then_its_answer():
    unit = next(u for u in UNITS if u["id"].startswith("u07"))
    calc = build.unit_calc(COURSE, unit)
    missing = set()
    line = audiobook.calc_line(unit, calc, "N_box", unit["hear"], missing)
    assert line == ("The normal force is the mass times g: 5.0 kilograms times 9.81 metres per second squared, "
                    "which comes to 49 newtons.")
    # a square root of three products: the rule and the answer, not the arithmetic
    line = audiobook.calc_line(unit, calc, "v_dry", unit["hear"], missing)
    assert line == "The speed is the square root of mu s times g times the radius, which comes to 20 metres per second."
    assert not missing


def test_the_listening_edition_leaves_the_voice_no_symbol(tmp_path):
    run = subprocess.run([sys.executable, str(TOOLS / "audiobook.py"), str(tmp_path), "--check", "--book", str(BOOK)],
                         capture_output=True, text=True)
    assert run.returncode == 0, run.stdout[-2000:]


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
