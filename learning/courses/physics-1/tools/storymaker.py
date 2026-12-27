#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pint==0.24.4"]
# ///
"""Put a Learning Physics book into StoryMaker through the mChatAI+ DebugTunnel, and read it back.
Book 1 unless --book 2 or 3 (anywhere on the line).

    uv run storymaker.py push             # make the project (once) and add any unit not yet there
    uv run storymaker.py replace u07-…    # rewrite one unit's chapter after a fix
    uv run storymaker.py readback u03-…   # fetch a chapter and compare it with the built text
    uv run storymaker.py status           # what is where

Every write first checks DebugTunnel/health.json and refuses while a build is running (isBusy).
Project and chapter ids are kept in tools/.cache/storymaker.json, which is not committed.
"""
import json
import pathlib
import subprocess
import sys
import tempfile
import time
import urllib.parse

import build

HOME = pathlib.Path.home()
TUNNEL = HOME / "Library/Containers/com.sevenhillsstudio.mChatAImac/Data/Library/Application Support/mChatAI/DebugTunnel"
HELPER = build.LEARNING.parent.parent / "mchatai_macOS/scripts/tunnel_helper.sh"
OUT = pathlib.Path("/tmp/tunnel-out")
STATE = build.HERE / ".cache" / ("storymaker.json" if build.BOOK == 1 else f"storymaker-{build.COURSE_ID}.json")
SCHEME = "com.sevenhillsstudio.mchatai://product/{id}?applet=StoryMaker"


def busy():
    try:
        h = json.loads((TUNNEL / "health.json").read_text())
    except (OSError, ValueError):
        return "health.json unreadable: is mChatAI+ running?"
    if h.get("isBusy"):
        return f"mChatAI+ is busy with {h.get('currentRequestID') or 'a build'}"
    return None


def send(verb, args, write=True, timeout=120):
    if write:
        for _ in range(30):
            why = busy()
            if not why:
                break
            print(f"waiting: {why}", file=sys.stderr)
            time.sleep(20)
        else:
            raise SystemExit(f"refused: {why}")
    rid = f"lp-{verb}-{int(time.time() * 1000)}"
    payload = {"command": "applet", "applet": "storymaker", "verb": verb, "args": args, "requestID": rid}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(payload, f, ensure_ascii=False)
        path = f.name
    subprocess.run(["bash", "-c", 'source "$1" >/dev/null; tunnel_send "$2" "$(cat "$3")" "$4" >/dev/null',
                    "_", str(HELPER), rid, path, str(timeout)], check=False)
    pathlib.Path(path).unlink(missing_ok=True)
    # A queued request can answer after tunnel_send stops waiting: read the app's own
    # responses folder for up to ten more minutes, so a re-run never adds a chapter twice.
    late = TUNNEL / "responses" / f"{rid}.json"
    for _ in range(60):
        if (OUT / f"{rid}.json").exists() or late.exists():
            break
        time.sleep(10)
    try:
        resp = json.loads(((OUT / f"{rid}.json") if (OUT / f"{rid}.json").exists() else late).read_text())
    except (OSError, ValueError):
        raise SystemExit(f"{verb}: no response for {rid}")
    if resp.get("status") not in ("success", "ok", "completed") or resp.get("error"):
        raise SystemExit(f"{verb} failed: {resp.get('error') or resp.get('output', '')[:600]}")
    if resp.get("result") is not None:
        return resp["result"]
    out = resp.get("output", "")
    try:
        return json.loads(out)
    except ValueError:
        return out


def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {"project": None, "chapters": {}}


def save_state(s):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(s, indent=1) + "\n")


def find_id(obj, keys=("id", "projectID", "projectId", "chapterID", "chapterId")):
    if isinstance(obj, dict):
        for k in keys:
            if isinstance(obj.get(k), str):
                return obj[k]
        for v in obj.values():
            found = find_id(v, keys)
            if found:
                return found
    return None


def chapter_title(unit):
    return f"Unit {unit['order']} · {unit['title']}"


def push():
    course = build.load_course()
    state = load_state()
    if not state["project"]:
        made = send("createProject", {"title": course["storymakerTitle"]})
        state["project"] = find_id(made)
        if not state["project"]:
            raise SystemExit(f"createProject: no id in {made!r:.600}")
        save_state(state)
        print("project", state["project"])
    after = None
    for unit in course["units"]:
        if unit.get("status") != "written":
            continue
        if unit["id"] in state["chapters"]:
            after = state["chapters"][unit["id"]]
            continue
        args = {"project": state["project"], "title": chapter_title(unit), "text": build.chapter_for_storymaker(course, unit)}
        if after:
            args["after"] = after
        made = send("createChapter", args, timeout=180)
        cid = find_id(made, ("chapterID", "chapterId", "id"))
        if not cid:
            raise SystemExit(f"createChapter {unit['id']}: no id in {made!r:.600}")
        state["chapters"][unit["id"]] = cid
        save_state(state)
        after = cid
        print("added", unit["id"], cid)
    print("link", open_link(state["project"]))


def replace(unit_id, reason):
    course = build.load_course()
    state = load_state()
    unit = next(u for u in course["units"] if u["id"] == unit_id)
    cid = state["chapters"][unit_id]
    send("replaceChapter", {"project": state["project"], "chapter": cid, "text": build.chapter_for_storymaker(course, unit),
                            "reason": reason}, timeout=180)
    print("replaced", unit_id)


def readback(unit_id):
    course = build.load_course()
    state = load_state()
    unit = next(u for u in course["units"] if u["id"] == unit_id)
    got = send("getChapter", {"project": state["project"], "chapter": state["chapters"][unit_id]}, write=False)
    text = got.get("text") or got.get("content") or "" if isinstance(got, dict) else str(got)
    want = build.chapter_for_storymaker(course, unit)
    same = " ".join(text.split()) == " ".join(want.split())
    print(f"{unit_id}: {len(text)} characters back, {len(want)} sent, {'identical' if same else 'DIFFERENT'}")
    if not same:
        print(json.dumps(got, ensure_ascii=False)[:1500] if isinstance(got, dict) else text[:1500])
    return same


def open_link(project):
    return "https://mchatai.com/open/?to=" + urllib.parse.quote(SCHEME.format(id=project), safe="")


if __name__ == "__main__":
    argv = [a for i, a in enumerate(sys.argv) if not (a == "--book" or a.startswith("--book=") or (i and sys.argv[i - 1] == "--book"))]
    sys.argv = argv
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "push":
        push()
    elif cmd == "replace":
        replace(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "fixed after the checks")
    elif cmd == "readback":
        readback(sys.argv[2])
    else:
        print(json.dumps(load_state(), indent=1))
