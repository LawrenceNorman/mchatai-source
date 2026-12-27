#!/usr/bin/env python3
"""Put Learning Music in StoryMaker, one chapter per unit, in order, over mChatAI+'s debug tunnel.

    python3 tools/storymaker.py            # create the book if needed; add missing chapters; replace changed ones
    python3 tools/storymaker.py --dry-run  # say what it would send, send nothing
    python3 tools/storymaker.py --read u06-chords   # read one chapter back and compare it with units/<id>/chapter.md

The chapter text is units/<id>/chapter.md without its first line (the "made by" comment), as the Spanish
course sends its chapters. What was sent is recorded, per Mac, in learning/tools/.cache/storymaker-music-1.json
(git-ignored): the project id, each chapter's id and the sha256 of the text sent. A unit whose text is unchanged
is not sent again. replaceChapter refuses a chapter the author has edited; this script then stops and says so.

Shares the machine politely: before every write it waits while DebugTunnel/health.json says isBusy (an AI Harness
build is running), and every request id starts with lu-.
"""
import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_music  # noqa: E402  takes --course off argv: the book to send

COURSE_DIR = build_music.COURSE_DIR
SOURCE = build_music.SOURCE                                        # mchatai-source
PLATFORM = SOURCE.parent
HELPER = PLATFORM / "mchatai_macOS/scripts/tunnel_helper.sh"
RECORD = SOURCE / f"learning/tools/.cache/storymaker-{build_music.COURSE_ID}.json"
TUNNEL = Path.home() / "Library/Containers/com.sevenhillsstudio.mChatAImac/Data/Library/Application Support/mChatAI/DebugTunnel"
OUT = Path("/tmp/tunnel-out")
_BOOK = int(build_music.COURSE_ID.rsplit("-", 1)[1])
TITLE = "Learning Music" if _BOOK == 1 else f"Learning Music · Book {_BOOK}"


def chapter_text(unit_id):
    lines = (COURSE_DIR / "units" / unit_id / "chapter.md").read_text().split("\n")
    if lines and lines[0].startswith("<!--"):
        lines = lines[1:]
    return "\n".join(lines).strip() + "\n"


def wait_until_idle(limit=3600):
    """Writes wait while an AI Harness build runs (health.json isBusy)."""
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


def send(verb, args, write=True, timeout=300):
    if write:
        wait_until_idle()
    rid = f"lu-sm-{verb.lower()}-{datetime.datetime.now().strftime('%H%M%S%f')}"
    payload = {"command": "applet", "applet": "storymaker", "verb": verb, "args": args, "requestID": rid}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(payload, f, ensure_ascii=False)
        path = f.name
    try:
        subprocess.run(["bash", "-c", 'source "$0" >/dev/null 2>&1; tunnel_send "$1" "$(cat "$2")" "$3" >/dev/null',
                        str(HELPER), rid, path, str(timeout)], check=False)
    finally:
        os.unlink(path)
    # tunnel_send copies the reply to /tmp/tunnel-out; where that copy cannot be written, read the app's own
    reply_path = OUT / f"{rid}.json"
    if not reply_path.exists():
        reply_path = TUNNEL / "responses" / f"{rid}.json"
    reply = json.loads(reply_path.read_text())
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
    rec = load_record()
    if not rec["project"]:
        listed = send("listProjects", {"limit": 1000}, write=False)
        rows = listed.get("projects") or listed.get("rows") or []
        same = [r for r in rows if r.get("title") == TITLE]
        if same:
            sys.exit(f"a StoryMaker book called {TITLE!r} already exists ({same[0].get('id')}) but this Mac's record "
                     f"does not name it; check it in StoryMaker before sending anything")
        if dry_run:
            print(f"would create the book {TITLE!r}")
        else:
            rec["project"] = send("createProject", {"title": TITLE})["id"]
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
    sent = chapter_text(uid)
    same = (got.get("text") or "").strip() == sent.strip()
    print(f"{got.get('title')}: {got.get('words')} words; stored text {'matches' if same else 'DIFFERS FROM'} "
          f"units/{uid}/chapter.md; agentWritten={got.get('agentWritten')} authorEdited={got.get('authorEdited')}")
    return same


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--read", metavar="UNIT_ID")
    a = ap.parse_args()
    if a.read:
        sys.exit(0 if read_back(a.read) else 1)
    rec = sync(a.dry_run)
    if rec.get("project"):
        print(f"project {rec['project']}, {len(rec['chapters'])} chapters recorded")


if __name__ == "__main__":
    main()
