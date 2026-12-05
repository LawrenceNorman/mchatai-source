"""Tests for portal/bin/mchatai-mcp.

They run the real server over stdio against a stand-in for mChatAI+: a folder
this test answers from, the way the app answers its command folder. The app on
this Mac is never touched, and nothing is opened.

    /usr/bin/python3 -m unittest portal/_tests/test_mchatai_mcp.py
"""
import json
import os
import queue
import re
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

PORTAL = Path(__file__).resolve().parent.parent
SERVER = PORTAL / "bin" / "mchatai-mcp"
CONFIG = json.loads((PORTAL / "mcp-tools.json").read_text(encoding="utf-8"))
VERBS = json.loads((PORTAL / "applet-verbs.json").read_text(encoding="utf-8"))["applets"]
# `mchatai mcp install` registers the server under the Mac's own Python.
PYTHON = "/usr/bin/python3" if os.path.exists("/usr/bin/python3") else sys.executable
GENERIC = {"mchatai_show", "mchatai_verbs", "mchatai_call", "mchatai_status"}


class FakeApp(threading.Thread):
    """Answers request files the way the app's command folder does."""

    def __init__(self, tunnel, listening=True):
        super().__init__(daemon=True)
        self.tunnel = Path(tunnel)
        self.seen = []
        self.answer = lambda payload: {"status": "ok", "output": "done"}
        self._halt = threading.Event()
        (self.tunnel / "inbox").mkdir(parents=True)
        (self.tunnel / "responses").mkdir()
        if listening:
            (self.tunnel / "ready").write_text("1")

    def run(self):
        while not self._halt.is_set():
            for request in sorted((self.tunnel / "inbox").glob("*.json")):
                payload = json.loads(request.read_text(encoding="utf-8"))
                request.unlink()
                self.seen.append(payload)
                answer = self.answer(payload)
                if answer is not None:
                    out = self.tunnel / "responses" / (payload["requestID"] + ".json")
                    part = out.with_suffix(".part")
                    part.write_text(json.dumps(answer), encoding="utf-8")
                    part.rename(out)
            time.sleep(0.03)

    def halt(self):
        self._halt.set()


class Server:
    def __init__(self, tunnel, home):
        env = dict(os.environ, TUNNEL_DIR=str(tunnel), HOME=str(home))
        env.pop("MCHATAI_TRANSPORT", None)
        env.pop("MCHATAI_WORKBENCH_SESSION", None)
        self.process = subprocess.Popen([PYTHON, str(SERVER)], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                        text=True, encoding="utf-8", env=env)
        self.lines = queue.Queue()
        threading.Thread(target=self._pump, daemon=True).start()
        self.next_id = 0

    def _pump(self):
        for line in self.process.stdout:
            self.lines.put(line)

    def write(self, text):
        self.process.stdin.write(text + "\n")
        self.process.stdin.flush()

    def read(self, timeout=20):
        return json.loads(self.lines.get(timeout=timeout))

    def post(self, method, params=None):
        self.next_id += 1
        message = {"jsonrpc": "2.0", "id": self.next_id, "method": method}
        if params is not None:
            message["params"] = params
        self.write(json.dumps(message))
        return self.next_id

    def rpc(self, method, params=None):
        mid = self.post(method, params)
        reply = self.read()
        assert reply.get("id") == mid, reply
        return reply

    def call(self, name, arguments=None):
        result = self.rpc("tools/call", {"name": name, "arguments": arguments or {}})["result"]
        return result["content"][0]["text"], result["isError"]

    def close(self):
        try:
            self.process.stdin.close()
            self.process.wait(timeout=5)
        except Exception:
            self.process.kill()
        self.process.stdout.close()


class McpServerCase(unittest.TestCase):
    listening = True

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        # A HOME with no mChatAIShell settings: the server cannot fall back to the
        # relay and reach the real app.
        (root / "home").mkdir()
        self.app = FakeApp(root / "tunnel", listening=self.listening)
        self.app.start()
        self.server = Server(root / "tunnel", root / "home")

    def tearDown(self):
        self.server.close()
        self.app.halt()
        self.app.join(timeout=2)
        self.tmp.cleanup()


class ProtocolTests(McpServerCase):
    def test_initialize_keeps_a_version_it_knows(self):
        result = self.server.rpc("initialize", {"protocolVersion": "2025-06-18"})["result"]
        self.assertEqual(result["protocolVersion"], "2025-06-18")
        self.assertEqual(result["serverInfo"]["name"], CONFIG["serverName"])
        self.assertEqual(result["instructions"], CONFIG["instructions"])
        self.assertIn("tools", result["capabilities"])

    def test_initialize_answers_an_unknown_version_with_its_newest(self):
        result = self.server.rpc("initialize", {"protocolVersion": "1999-01-01"})["result"]
        self.assertRegex(result["protocolVersion"], r"^20\d\d-\d\d-\d\d$")
        self.assertNotEqual(result["protocolVersion"], "1999-01-01")

    def test_bad_json_unknown_method_and_notifications(self):
        self.server.write("this is not json")
        self.assertEqual(self.server.read()["error"]["code"], -32700)
        self.assertEqual(self.server.rpc("resources/list")["error"]["code"], -32601)
        # A notification gets no answer: the next line out is the ping's.
        self.server.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        self.assertEqual(self.server.rpc("ping")["result"], {})

    def test_two_calls_in_flight_both_answer(self):
        first = self.server.post("tools/call", {"name": "aiwrite_listdocs", "arguments": {}})
        second = self.server.post("tools/call", {"name": "ledger_listcollections", "arguments": {}})
        got = {self.server.read()["id"], self.server.read()["id"]}
        self.assertEqual(got, {first, second})


class ToolListTests(McpServerCase):
    def setUp(self):
        super().setUp()
        self.tools = {t["name"]: t for t in self.server.rpc("tools/list")["result"]["tools"]}

    def test_every_listed_verb_becomes_a_tool(self):
        named = {"%s_%s" % (s["applet"], s["verb"]) for s in CONFIG["tools"]}
        self.assertEqual(set(self.tools), named | GENERIC)

    def test_names_and_schemas_are_ones_clients_accept(self):
        for name, tool in self.tools.items():
            self.assertRegex(name, r"^[a-zA-Z0-9_-]{1,64}$")
            self.assertTrue(tool["description"].strip(), name)
            schema = tool["inputSchema"]
            self.assertEqual(schema["type"], "object", name)
            for arg, prop in schema.get("properties", {}).items():
                self.assertIn("type", prop, "%s.%s has no type" % (name, arg))
            for arg in schema.get("required", []):
                self.assertIn(arg, schema["properties"], "%s requires %s" % (name, arg))

    def test_argument_types_match_the_verb_catalog(self):
        for spec in CONFIG["tools"]:
            entry = VERBS[spec["applet"]][spec["verb"]]
            props = self.tools["%s_%s" % (spec["applet"], spec["verb"])]["inputSchema"]["properties"]
            for arg, documented in (entry.get("args") or {}).items():
                if isinstance(documented, dict) and documented.get("type") and arg in props:
                    self.assertEqual(props[arg]["type"], documented["type"],
                                     "%s.%s argument %s" % (spec["applet"], spec["verb"], arg))

    def test_read_tools_are_marked_read_only(self):
        for spec in CONFIG["tools"]:
            kind = VERBS[spec["applet"]][spec["verb"]].get("kind")
            hints = self.tools["%s_%s" % (spec["applet"], spec["verb"])]["annotations"]
            self.assertEqual(hints["readOnlyHint"], kind == "read", spec)


class ToolCallTests(McpServerCase):
    def test_a_named_tool_reaches_the_app_with_its_arguments(self):
        text, is_error = self.server.call("aiwrite_listdocs", {"limit": 2})
        self.assertFalse(is_error, text)
        self.assertTrue(text.startswith("status: ok"), text)
        sent = self.app.seen[-1]
        self.assertEqual((sent["command"], sent["applet"], sent["verb"].lower(), sent["args"]),
                         ("applet", "aiwrite", "listdocs", {"limit": 2}))
        self.assertTrue(sent["requestID"].startswith("mcp-"))

    def test_an_error_from_the_app_is_an_error_to_the_client(self):
        self.app.answer = lambda payload: {"status": "error", "error": "No document has that id."}
        text, is_error = self.server.call("aiwrite_getdoc", {"id": "nope"})
        self.assertTrue(is_error)
        self.assertIn("No document has that id.", text)

    def test_a_long_reply_is_cut_and_says_so(self):
        limit = int(CONFIG["maxResponseChars"])
        self.app.answer = lambda payload: {"status": "ok", "output": "x" * (limit + 5000)}
        text, is_error = self.server.call("aiwrite_getdoc", {"id": "big"})
        self.assertFalse(is_error)
        self.assertLess(len(text), limit + 300)
        self.assertIn("[cut:", text)

    def test_call_runs_a_documented_verb(self):
        text, is_error = self.server.call("mchatai_call", {"applet": "aiwrite", "verb": "listfolders"})
        self.assertFalse(is_error, text)
        self.assertEqual(self.app.seen[-1]["verb"].lower(), "listfolders")

    def test_call_refuses_verbs_that_publish_or_delete(self):
        refused = set(CONFIG["callRefusesKinds"]["kinds"])
        marked = [(applet, verb) for applet, verbs in VERBS.items() if isinstance(verbs, dict)
                  for verb, entry in verbs.items()
                  if isinstance(entry, dict) and entry.get("kind") in refused]
        self.assertTrue(marked, "the catalog marks no verb as one of %s" % sorted(refused))
        for applet, verb in marked:
            text, is_error = self.server.call("mchatai_call", {"applet": applet, "verb": verb.upper()})
            self.assertTrue(is_error, "%s.%s ran: %s" % (applet, verb, text))
        self.assertEqual(self.app.seen, [])

    def test_call_refuses_a_verb_the_catalog_does_not_document(self):
        # Its kind is unknown, so it could be one that deletes or publishes.
        text, is_error = self.server.call("mchatai_call", {"applet": "aiwrite", "verb": "deleteEverything"})
        self.assertTrue(is_error, text)
        self.assertIn("mchatai_verbs", text)
        self.assertEqual(self.app.seen, [])

    def test_show_opens_only_app_links(self):
        for link in ("https://example.com/x", "file:///etc/hosts",
                     "https://mchatai.com/open/?to=https%3A%2F%2Fexample.com%2Fx"):
            text, is_error = self.server.call("mchatai_show", {"link": link})
            self.assertTrue(is_error, "%s: %s" % (link, text))
        text, is_error = self.server.call("mchatai_show", {})
        self.assertTrue(is_error, text)

    def test_verbs_adds_kinds_and_arguments_to_the_apps_list(self):
        self.app.answer = lambda payload: {
            "status": "ok", "output": "aiwrite: 2 verb(s)\nlistdocs — Documents.\neditdoc — Change one."}
        text, is_error = self.server.call("mchatai_verbs", {"applet": "aiwrite"})
        self.assertFalse(is_error, text)
        self.assertEqual(self.app.seen[-1]["command"], "portalVerbs")
        self.assertIn("listdocs — Documents.", text)
        self.assertRegex(text, r"editdoc \[modify\].*optional=\[.*'find'")
        self.assertRegex(text, r"listdocs \[read\]")

    def test_verbs_with_no_applet_lists_them_all(self):
        text, is_error = self.server.call("mchatai_verbs")
        self.assertFalse(is_error)
        for applet in ("aiwrite", "ledger", "hub"):
            self.assertRegex(text, r"(?m)^%s: \d+ verbs" % re.escape(applet))
        self.assertEqual(self.app.seen, [])


class NotListeningTests(McpServerCase):
    listening = False

    def test_tools_say_so_and_send_nothing(self):
        text, is_error = self.server.call("aiwrite_listdocs")
        self.assertTrue(is_error)
        self.assertIn("mChatAI+", text)
        text, is_error = self.server.call("mchatai_status")
        self.assertTrue(is_error)
        self.assertIn("reached through: nothing", text)
        self.assertEqual(self.app.seen, [])

    def test_verbs_still_answers_from_the_catalog(self):
        text, is_error = self.server.call("mchatai_verbs", {"applet": "aiwrite"})
        self.assertFalse(is_error, text)
        self.assertRegex(text, r"editdoc \[modify\]")


if __name__ == "__main__":
    unittest.main()
