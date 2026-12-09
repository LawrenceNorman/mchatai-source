#!/usr/bin/env python3
"""The template's profile rules (profileClean, profileNext, profileBlock, profileRecall) over the shared fixture, in JavaScriptCore
(osascript), the engine of the app's web views.

    python3 tools/test_profile.py

Phase PP: a pack asks a few questions and the answers stay on the device. The app's Chat applies the same rules in Swift
(PackProfileRules); mChatAITests/PackProfileTests runs the same file, personas/_tests/profile-fixture.json.
"""
import json, os, re, subprocess, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
source_root = os.path.abspath(os.path.join(here, "..", "..", ".."))
html = open(os.path.join(here, "..", "index.html"), encoding="utf-8").read()
script = re.findall(r"<script>(.*?)</script>", html, flags=re.S)[-1]
fixture = json.load(open(os.path.join(source_root, "personas", "_tests", "profile-fixture.json"), encoding="utf-8"))


def block(name):
    m = re.search(r"^(?:const|let|function)\s+" + name + r"\b.*?(?=^\s*$|^(?:const|let|function|async function)\s)", script, flags=re.M | re.S)
    if not m:
        sys.exit(f"could not find {name} in the template")
    return m.group(0)


js = "\n".join(block(n) for n in ("PROFILE_HEADER", "profileClean", "profileRows", "profileNext", "profileBlock",
                                  "PROFILE_LEAD", "PROFILE_NONE", "profileSpoken", "profileRecall")) + """
var F = %s;
JSON.stringify({
  header: PROFILE_HEADER, lead: PROFILE_LEAD, none: PROFILE_NONE,
  recall: F.recall.map(function (c) { return profileRecall(c.profile || F.profile, c.state, c.say); }),
  clean: F.clean.map(function (c) { return profileClean(c["in"]); }),
  cases: F.cases.map(function (c) {
    var profile = c.profile || F.profile, next = profileNext(profile, c.state);
    return { next: next ? next.id : null, block: profileBlock(profile, c.state), kept: profileRows(profile, c.state).length > 0 };
  })
});
""" % json.dumps(fixture)
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(js)
    path = f.name
try:
    out = subprocess.run(["osascript", "-l", "JavaScript", path], capture_output=True, text=True)
finally:
    os.unlink(path)
if out.returncode != 0:
    sys.exit("JavaScript failed:\n" + out.stderr)
got = json.loads(out.stdout.strip())
failures = []
if got["header"] != fixture["defaultHeader"]:
    failures.append(f"default header:\n  want {fixture['defaultHeader']!r}\n  got  {got['header']!r}")
for key, name in (("lead", "defaultLead"), ("none", "defaultNone")):
    if got[key] != fixture[name]:
        failures.append(f"{name}:\n  want {fixture[name]!r}\n  got  {got[key]!r}")
for case, have in zip(fixture["recall"], got["recall"]):
    if have != case["reply"]:
        failures.append(f"recall, {case['name']}:\n  want {case['reply']!r}\n  got  {have!r}")
for case, have in zip(fixture["clean"], got["clean"]):
    if have != case["out"]:
        failures.append(f"clean {case['in'][:40]!r}:\n  want {case['out']!r}\n  got  {have!r}")
for case, have in zip(fixture["cases"], got["cases"]):
    want = {"next": case["next"], "block": case["block"], "kept": case["kept"]}
    if have != want:
        failures.append(f"{case['name']}:\n  want {want!r}\n  got  {have!r}")
if failures:
    sys.exit("FAILED\n" + "\n".join(failures))
print(f"ok: {len(fixture['clean'])} clean cases, {len(fixture['cases'])} profile cases and {len(fixture['recall'])} recall cases match the fixture")
