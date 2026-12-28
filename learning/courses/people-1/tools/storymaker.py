"""Put Book 1 into StoryMaker through mChatAI+'s debug tunnel, one chapter per unit.

    python3 tools/storymaker.py push               # make the project if needed, add every unit not yet in it
    python3 tools/storymaker.py replace <unit> "<reason>"   # send a changed chapter.md again
    python3 tools/storymaker.py read <unit>        # read a chapter back and compare it with chapter.md
    python3 tools/storymaker.py status             # what is in StoryMaker, and which chapters changed since

It writes requests into the tunnel's inbox (request ids start with `lpl-`), never while the app's
health.json says `isBusy`, and waits for each reply. What it made is kept in
learning/tools/.cache/storymaker-people-1.json (project id, and each unit's chapter id and the hash of the
text sent), so a second push adds only what is missing. The chapter's own '# Unit N: ...' heading
becomes the StoryMaker chapter title and is not repeated in the text.

StoryMaker refuses to replace a chapter the author has edited; that refusal is reported, not forced."""
import hashlib
import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
COURSE = HERE.parent
CACHE = COURSE.parents[1] / "tools" / ".cache" / "storymaker-people-1.json"
TUNNEL = pathlib.Path(os.environ.get("TUNNEL_DIR", pathlib.Path.home() / "Library/Containers/com.sevenhillsstudio.mChatAImac"
                                     "/Data/Library/Application Support/mChatAI/DebugTunnel"))
TITLE = "Staying Close"
COLLECTION, POSITION = "Staying Close", 1


def chapter(unit_id):
    text = (COURSE / "units" / unit_id / "chapter.md").read_text()
    while text.startswith("<!--"):                 # the "made by build.py" note is for the repo, not the reader
        text = text.partition("-->")[2].lstrip("\n")
    first, _, rest = text.partition("\n")
    if not first.startswith("# "):
        sys.exit(f"{unit_id}: chapter.md does not start with its '# ' title")
    return first[2:].strip(), rest.lstrip("\n")


def sha(text):
    return hashlib.sha1(text.encode()).hexdigest()[:12]


def wait_until_idle(limit=1800):
    start = time.time()
    while True:
        try:
            health = json.loads((TUNNEL / "health.json").read_text())
        except (OSError, ValueError):
            health = {}
        if not health.get("isBusy"):
            return
        if time.time() - start > limit:
            sys.exit("the tunnel has been busy for 30 minutes (an AI Harness build?); try later")
        time.sleep(10)


def send(verb, args, timeout=120):
    if not (TUNNEL / "ready").exists():
        sys.exit("the tunnel is not ready: is mChatAI+ running?")
    wait_until_idle()
    rid = f"lpl-{verb.lower()}-{int(time.time() * 1000) % 10**9}"
    payload = {"command": "applet", "applet": "storymaker", "verb": verb, "args": args, "requestID": rid}
    stamp = time.strftime("%Y%m%d-%H%M%S")
    tmp = TUNNEL / "inbox" / f".tmp-{stamp}-{rid}.json"
    response = TUNNEL / "responses" / f"{rid}.json"
    tmp.write_text(json.dumps(payload))
    tmp.rename(TUNNEL / "inbox" / f"{stamp}-{rid}.json")
    start = time.time()
    while not response.exists():
        if time.time() - start > timeout:
            sys.exit(f"{rid}: no reply in {timeout} s")
        time.sleep(0.5)
    time.sleep(0.2)
    reply = json.loads(response.read_text())
    if reply.get("status") != "ok":
        sys.exit(f"{rid}: {verb} failed: {reply.get('error') or reply.get('output')}")
    return reply


def result(reply):
    return reply.get("result") or {}


def load():
    return json.loads(CACHE.read_text()) if CACHE.exists() else {"title": TITLE, "chapters": {}}


def save(state):
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(state, indent=1) + "\n")


def units():
    course = json.loads((COURSE / "course.json").read_text())
    return [u["id"] for u in course["units"] if u.get("status") == "written"]


def push():
    state = load()
    if not state.get("project"):
        made = result(send("createProject", {"title": TITLE, "collection": COLLECTION, "position": POSITION}))
        state["project"] = made["id"]
        save(state)
        print("made project", state["project"], "in collection", made.get("collection"), made.get("position"))
    last = None
    for unit_id in units():
        if unit_id in state["chapters"]:
            last = state["chapters"][unit_id]["chapterID"]
            continue
        title, text = chapter(unit_id)
        args = {"project": state["project"], "title": title, "text": text}
        if last:
            args["after"] = last
        made = result(send("createChapter", args))
        state["chapters"][unit_id] = {"chapterID": made["chapterID"], "title": title, "sha": sha(text)}
        save(state)
        last = made["chapterID"]
        print(f"added {unit_id}: chapter {made.get('index')}, {made.get('words')} words")
    print(link(state))


def replace(unit_id, reason):
    state = load()
    title, text = chapter(unit_id)
    entry = state["chapters"][unit_id]
    send("replaceChapter", {"project": state["project"], "chapter": entry["chapterID"], "title": title, "text": text,
                            "reason": reason})
    entry.update(title=title, sha=sha(text))
    save(state)
    print(f"replaced {unit_id}")


def read(unit_id):
    state = load()
    got = result(send("getChapter", {"project": state["project"], "chapter": state["chapters"][unit_id]["chapterID"]}))
    _, text = chapter(unit_id)
    same = got.get("text") == text
    print(f"{unit_id}: {len(got.get('text', ''))} characters back, {'the same as' if same else 'DIFFERENT from'} chapter.md")
    return same


def status():
    state = load()
    print(link(state))
    for unit_id in units():
        entry = state["chapters"].get(unit_id)
        if not entry:
            print(f"  {unit_id}: not in StoryMaker")
            continue
        _, text = chapter(unit_id)
        print(f"  {unit_id}: {'up to date' if entry['sha'] == sha(text) else 'CHANGED since it was sent'}")


def link(state):
    from urllib.parse import quote
    app = f"com.sevenhillsstudio.mchatai://product/{state.get('project')}?applet=StoryMaker"
    return "open: https://mchatai.com/open/?to=" + quote(app, safe="")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "push":
        push()
    elif cmd == "replace":
        replace(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "the checks changed this unit")
    elif cmd == "read":
        sys.exit(0 if read(sys.argv[2]) else 1)
    else:
        status()
