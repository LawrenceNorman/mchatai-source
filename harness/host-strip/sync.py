#!/usr/bin/env python3
"""Copy the canonical host strip (host-strip.js) into every script that carries it.

The strip has to travel inside each injected script (a WKUserScript and an install-gate snippet are single files),
so the copies are generated, never edited by hand.

  python3 harness/host-strip/sync.py           rewrite the copies
  python3 harness/host-strip/sync.py --check   exit 1 if a copy differs from the canonical file
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CANON = os.path.join(ROOT, "harness/host-strip/host-strip.js")
TARGETS = ["harness/preview/leaderboard-preview-bridge.js", "harness/gates/audio-calm-snippet.js"]
BLOCK = re.compile(r"/\* BEGIN mchatai-host-strip v\d+ \*/.*?/\* END mchatai-host-strip v\d+ \*/", re.S)


def canonical():
    m = BLOCK.search(open(CANON).read())
    assert m, "no BEGIN/END block in " + CANON
    return m.group(0)


def main():
    check = "--check" in sys.argv
    block, bad = canonical(), []
    for rel in TARGETS:
        path = os.path.join(ROOT, rel)
        s = open(path).read()
        found = BLOCK.findall(s)
        if len(found) != 1:
            bad.append("%s: expected one host-strip block, found %d" % (rel, len(found)))
            continue
        if found[0] == block:
            print("same   ", rel)
            continue
        if check:
            bad.append(rel + ": host-strip copy differs from harness/host-strip/host-strip.js (run sync.py)")
            continue
        open(path, "w").write(BLOCK.sub(lambda _m: block, s))
        print("synced ", rel)
    for b in bad:
        print("FAIL   ", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
