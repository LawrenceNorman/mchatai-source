#!/usr/bin/env python3
"""Put Learning Cooking, Book 1, in StoryMaker: one chapter per unit, in order, over mChatAI+'s debug tunnel.

    python3 learning/courses/cooking-1/tools/storymaker.py              # create the book if needed, add or replace chapters
    python3 learning/courses/cooking-1/tools/storymaker.py --recipes    # the same for the second book, The Recipes
    python3 learning/courses/cooking-1/tools/storymaker.py --dry-run    # say what it would send; send nothing
    python3 learning/courses/cooking-1/tools/storymaker.py --read u08-spices   # read one chapter back and compare

The text sent is units/<id>/chapter.md without its "made by" comment. Its pictures point at figures/uNN-fN.svg;
StoryMaker cannot see this folder, so the SVGs are copied into mChatAI+'s own Application Support
(LearningBooks/cooking-1/figures/) and the chapter names them with file:// URLs there. On a Mac that loads them; on
another device they stay captioned links until the figures are uploaded, which is publishing and waits for his word.

What was sent is kept, per Mac, in learning/tools/.cache/storymaker-cooking-1.json (git-ignored): the project id, and
each chapter's id and the sha256 of the text sent. An unchanged unit is not sent again. replaceChapter refuses a
chapter the author has edited; the script then stops and says so.

It shares the machine: before every write it waits while DebugTunnel/health.json says isBusy (an AI Harness build
is running), and every request id starts with lck-.
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

COURSE_DIR = Path(__file__).resolve().parent.parent              # Book 1 unless --course names another
SOURCE = COURSE_DIR.parents[2]                                     # mchatai-source
HELPER = SOURCE.parent / "mchatai_macOS/scripts/tunnel_helper.sh"
RECORD = SOURCE / "learning/tools/.cache/storymaker-cooking-1.json"
APP_SUPPORT = Path.home() / "Library/Containers/com.sevenhillsstudio.mChatAImac/Data/Library/Application Support/mChatAI"
TUNNEL = APP_SUPPORT / "DebugTunnel"
FIGURES = APP_SUPPORT / "LearningBooks/cooking-1/figures"
OUT = Path("/tmp/tunnel-out")
TITLE = "Learning Cooking"
POSITION, PAGE = 1, "chapter.md"                                 # --recipes: the second book, from units/<id>/recipes.md


def use(course_id, recipe_book=False):
    """Point the script at one book: its course folder, its record, its figures folder and its StoryMaker title."""
    global COURSE_DIR, RECORD, FIGURES, TITLE, POSITION, PAGE
    COURSE_DIR = SOURCE / "learning/courses" / course_id
    RECORD = SOURCE / f"learning/tools/.cache/storymaker-{course_id}.json"
    FIGURES = APP_SUPPORT / f"LearningBooks/{course_id}/figures"
    course = json.loads((COURSE_DIR / "course.json").read_text())
    TITLE, POSITION = course["title"], course["position"]
    if recipe_book:
        RECORD = SOURCE / f"learning/tools/.cache/storymaker-{course_id}-recipes.json"
        TITLE, POSITION, PAGE = course["recipeBook"]["title"], course["recipeBook"]["position"], "recipes.md"


def chapter_text(unit_id):
    lines = (COURSE_DIR / "units" / unit_id / PAGE).read_text().split("\n")
    if lines and lines[0].startswith("<!--"):
        lines = lines[1:]
    text = "\n".join(lines).strip() + "\n"
    return text.replace("](figures/", "](" + FIGURES.as_uri() + "/")


def copy_figures(units, dry_run):
    n = 0
    for u in units:
        for svg in sorted((COURSE_DIR / "units" / u["id"] / "figures").glob("*.svg")):
            n += 1
            if not dry_run:
                FIGURES.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(svg, FIGURES / svg.name)
    print(f"{'would copy' if dry_run else 'copied'} {n} figures to {FIGURES}")


def wait_until_idle(limit=3600):
    """A write waits while an AI Harness build runs (health.json isBusy)."""
    start = time.time()
    while True:
        try:
            busy = json.loads((TUNNEL / "health.json").read_text()).get("isBusy")
        except (OSError, ValueError):
            busy = False
        if not busy:
            return
        if time.time() - start > limit:
            sys.exit("mChatAI+ has been busy for an hour; nothing more was sent")
        print("  mChatAI+ is busy (an AI Harness build); waiting a minute")
        time.sleep(60)


def send(verb, args, write=True, timeout=60):
    if write:
        wait_until_idle()
    rid = f"lck-sm-{verb.lower()}-{datetime.datetime.now().strftime('%H%M%S%f')}"
    payload = {"command": "applet", "applet": "storymaker", "verb": verb, "args": args, "requestID": rid}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(payload, f, ensure_ascii=False)
        path = f.name
    try:
        subprocess.run(["bash", "-c", 'source "$0" >/dev/null 2>&1; tunnel_send "$1" "$(cat "$2")" "$3" >/dev/null',
                        str(HELPER), rid, path, str(timeout)], check=False)
    finally:
        os.unlink(path)
    out = OUT / f"{rid}.json"
    late = TUNNEL / "responses" / f"{rid}.json"
    # A write can land after the helper stops waiting (the app was slow). Never send it twice: wait for its reply.
    for _ in range(120 if write else 0):
        if out.exists() or late.exists():
            break
        time.sleep(5)
    if not out.exists() and late.exists():
        out = late
    if not out.exists():
        sys.exit(f"{verb}: no reply from mChatAI+ within {timeout}s (is it running?)")
    reply = json.loads(out.read_text())
    if reply.get("status") != "ok":
        sys.exit(f"{verb} failed: {reply.get('error') or reply.get('output')}")
    for w in reply.get("warnings") or []:
        print(f"  warning: {w}")
    return reply.get("result") or {}


def load_record():
    return json.loads(RECORD.read_text()) if RECORD.exists() else {"project": None, "chapters": {}}


def save_record(rec):
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")


def sync(dry_run):
    course = json.loads((COURSE_DIR / "course.json").read_text())
    units = sorted(course["units"], key=lambda u: u["order"])
    copy_figures(units, dry_run)
    rec = load_record()
    if not rec["project"]:
        listed = send("listProjects", {"limit": 1000}, write=False)
        rows = listed.get("projects") or listed.get("rows") or []
        same = [r for r in rows if r.get("title") == TITLE]
        if same:
            sys.exit(f"a StoryMaker book called {TITLE!r} already exists ({same[0].get('id')}) but this Mac's record "
                     f"does not name it; look at it in StoryMaker before sending anything")
        if dry_run:
            print(f"would create the book {TITLE!r}")
        else:
            rec["project"] = send("createProject", {"title": TITLE, "name": TITLE, "collection": course["collection"], "position": POSITION})["id"]
            save_record(rec)
            print(f"created {TITLE!r}: {rec['project']}")
    previous = None
    for u in units:
        uid = u["id"]
        title = f"Unit {u['order']} · {u['title']}"
        text = chapter_text(uid)
        digest = hashlib.sha256(text.encode()).hexdigest()
        have = rec["chapters"].get(uid)
        if have and have["sha256"] == digest:
            previous = have["chapterID"]
            continue
        if dry_run:
            print(f"would {'replace' if have else 'add'} {title} ({len(text.split())} words)")
            previous = have["chapterID"] if have else previous
            continue
        if have:
            result = send("replaceChapter", {"project": rec["project"], "chapter": have["chapterID"], "text": text,
                                             "title": title, "reason": "checks and fixes after the first draft"})
            print(f"replaced {title}: {result.get('words')} words")
        else:
            args = {"project": rec["project"], "title": title, "text": text}
            if previous:
                args["after"] = previous
            result = send("createChapter", args)
            print(f"added {title}: {result.get('words')} words")
        rec["chapters"][uid] = {"chapterID": result["chapterID"], "sha256": digest, "title": title}
        save_record(rec)
        previous = result["chapterID"]
    return rec


def read_back(uid):
    rec = load_record()
    have = rec["chapters"].get(uid)
    if not have:
        sys.exit(f"{uid} has not been sent")
    got = send("getChapter", {"project": rec["project"], "chapter": have["chapterID"]}, write=False)
    text = got.get("text") or got.get("content") or ""
    want = chapter_text(uid)
    same = text.strip() == want.strip()
    print(f"{have['title']}: {len(text.split())} words back, "
          f"{'the same as' if same else 'DIFFERENT from'} the text sent")
    if not same:
        a, b = text.strip().split("\n"), want.strip().split("\n")
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                print(f"  first difference at line {i + 1}:\n    back: {x[:160]}\n    sent: {y[:160]}")
                break
        else:
            print(f"  lengths differ: {len(a)} lines back, {len(b)} sent")
    return same


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--read", metavar="UNIT", help="read one chapter back and compare it with what was sent")
    parser.add_argument("--course", default="cooking-1", help="which course (default cooking-1)")
    parser.add_argument("--recipes", action="store_true", help="the second book: the two other recipes of every unit")
    a = parser.parse_args()
    use(a.course, a.recipes)
    if a.read:
        sys.exit(0 if read_back(a.read) else 1)
    rec = sync(a.dry_run)
    if rec.get("project"):
        print(f"project {rec['project']}: {len(rec['chapters'])} chapters")


if __name__ == "__main__":
    main()
