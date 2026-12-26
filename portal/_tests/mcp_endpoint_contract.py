#!/usr/bin/env python3
"""Contract check, Phase MCP.5 (2026-12-26): the tool list mChatAI+ serves itself (its MCP
endpoint, Settings -> AI Tools) must be the tool list the stdio server portal/bin/mchatai-mcp
serves, read from the same content. A client sees one set of tools whichever server it uses.

Needs a running mChatAI+ with the endpoint on. Not a unit test (it talks to the app), so it
is not named test_*.py.

    python3 portal/_tests/mcp_endpoint_contract.py --token <token>
    MCHATAI_MCP_TOKEN=<token> python3 portal/_tests/mcp_endpoint_contract.py --server <cache>/portal/bin/mchatai-mcp

--server: compare against the copy of the stdio server inside the app's own content cache,
so both sides read the same content files. Exit 0 when they match, 1 with each difference.
"""
import argparse, json, os, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SERVER = os.path.join(os.path.dirname(HERE), "bin", "mchatai-mcp")


def stdio_tools(server):
    proc = subprocess.Popen([sys.executable, server], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True)
    lines = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    ]
    out, _ = proc.communicate("\n".join(json.dumps(m) for m in lines) + "\n", timeout=30)
    for raw in out.splitlines():
        msg = json.loads(raw)
        if msg.get("id") == 2:
            return msg["result"]["tools"]
    raise SystemExit("the stdio server gave no tools/list answer")


def http_tools(url, token):
    body = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Authorization": "Bearer " + token, "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))["result"]["tools"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:17880/mcp")
    ap.add_argument("--token", default=os.environ.get("MCHATAI_MCP_TOKEN", ""))
    ap.add_argument("--server", default=DEFAULT_SERVER)
    a = ap.parse_args()
    if not a.token:
        raise SystemExit("pass --token or set MCHATAI_MCP_TOKEN (Settings -> AI Tools shows it in the command)")
    want, got = stdio_tools(a.server), http_tools(a.url, a.token)
    problems = []
    if [t["name"] for t in want] != [t["name"] for t in got]:
        problems.append("names differ:\n  stdio: %s\n  app:   %s" % ([t["name"] for t in want], [t["name"] for t in got]))
    by_name = {t["name"]: t for t in got}
    for tool in want:
        other = by_name.get(tool["name"])
        if not other:
            continue
        for key in ("description", "inputSchema", "annotations"):
            if tool.get(key) != other.get(key):
                problems.append("%s.%s differs:\n  stdio: %s\n  app:   %s" % (
                    tool["name"], key, json.dumps(tool.get(key), sort_keys=True)[:600],
                    json.dumps(other.get(key), sort_keys=True)[:600]))
    if problems:
        print("\n".join(problems))
        print("\n%d difference(s) across %d tools" % (len(problems), len(want)))
        return 1
    print("same %d tools from both servers" % len(want))
    return 0


if __name__ == "__main__":
    sys.exit(main())
