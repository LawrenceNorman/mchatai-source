# Connect Claude Code (or Codex) to mChatAI+

Once connected, you can talk to your coding assistant in plain English and it
will drive mChatAI+ for you — build mini-apps and games, fix them, write skills
and pipelines, and add content to applets like LoopStar and ToonStudio.

Everything you need is already on your Mac: mChatAI+ keeps this folder in sync
automatically. Setup is three short steps and takes about a minute.

---

## Before you start

- **mChatAI+ installed and open.**
- **A coding assistant installed** — [Claude Code](https://claude.com/claude-code)
  or OpenAI Codex CLI.
- **Which version of mChatAI+ do you have?** If you downloaded it from
  mchatai.com, all of this works. If you installed it from the Mac App Store,
  skip to [Mac App Store users](#mac-app-store-users) — App Store rules mean
  that version connects a different way.

Throughout, `<CACHE>` means this folder:

```
~/Library/Containers/com.sevenhillsstudio.mChatAImac/Data/Library/Application Support/mChatAI/source-cache/mchatai-source
```

---

## Step 1 — Turn on the portal

mChatAI+ only listens for commands when you ask it to. In mChatAI+, open
Settings → Coding Assistant and turn on **Allow terminal commands**, or click
**Allow** when a Workbench conversation asks. It starts listening right away and
stays on. (Older versions need you to quit and reopen mChatAI+ once after
turning it on.)

You can also turn it on for one run from Terminal:

```bash
open -a mChatAI --args --mchatai-tunnel
```

Either way the app looks and works exactly as usual; it just also accepts
commands now.

## Step 2 — Add the `mchatai` command

```bash
mkdir -p ~/bin
ln -s "$HOME/Library/Containers/com.sevenhillsstudio.mChatAImac/Data/Library/Application Support/mChatAI/source-cache/mchatai-source/portal/bin/mchatai" ~/bin/mchatai
```

If `~/bin` isn't on your PATH yet, add this line to `~/.zshrc`:

```bash
export PATH="$HOME/bin:$PATH"
```

Open a new terminal, then check everything at once:

```bash
mchatai doctor
```

It prints a checklist and tells you exactly how to fix anything that isn't
ready. Re-run it any time something feels off — it is the one command to
remember.

## Step 3 — Teach your assistant about mChatAI+

**Claude Code:**

```bash
mkdir -p ~/.claude/skills
ln -s "$HOME/Library/Containers/com.sevenhillsstudio.mChatAImac/Data/Library/Application Support/mChatAI/source-cache/mchatai-source/portal/skills/mchatai-portal" ~/.claude/skills/
```

Because that's a link into the synced folder, it updates itself whenever
mChatAI+ syncs — you never reinstall it.

**Codex (or any assistant that reads `AGENTS.md`):** link the guide into
whatever project you're working in:

```bash
ln -sfn "$HOME/Library/Containers/com.sevenhillsstudio.mChatAImac/Data/Library/Application Support/mChatAI/source-cache/mchatai-source/portal/AGENTS.md" ./AGENTS.md
```

Use a **link, not a copy**. The guide changes when mChatAI+ syncs, and a stale
copy is worse than none — it makes your assistant answer from an out-of-date
file instead of asking the running app.

---

## Optional — Add mChatAI+ as tools (MCP)

With this, your assistant reads and writes your mChatAI+ data directly: AI Write
documents, Ledger tables, the Community Hub and the AI Web browser, plus every
other applet's actions. It can also open what it made in mChatAI+ for you, so
you don't need links. One command adds it to Claude Code and Codex:

```bash
mchatai mcp install
```

That runs `claude mcp add` and `codex mcp add` for whichever is installed.
`mchatai mcp` prints the two commands if you'd rather run them yourself or use
another MCP client. It needs Step 1, and uses the Mac's own Python
(`/usr/bin/python3`). If macOS asks whether your editor or terminal may use
data from other apps, allow it; that is how the tools reach mChatAI+.

Then ask in plain English: *"What's in my Ledger?"*, *"Add these notes to my
Research doc in AI Write"*, *"Open the doc you just made."*

---

## Try it

Start your assistant and just ask for something:

> "What can mChatAI+ do? List the skills."

> "Build me a dice game in mChatAI+."

> "The chess mini-app has a bug where castling is allowed through check — fix it."

> "Add a swing feel to the boombap LoopStar pack."

You don't need to know any commands. The assistant discovers what's available,
runs it, checks the result, and iterates.

If you're curious what it's doing, these are the same commands it uses:

```bash
mchatai manifest          # everything the assistant is allowed to do
mchatai skills            # skills installed in your app
mchatai extension-points  # which applets you can add content to
mchatai status            # what the app is working on right now
```

---

## When something goes wrong

**Run `mchatai doctor` first.** It checks each piece and gives you the fix.

| What you see | What it means |
|---|---|
| `mChatAI+ is not running` | Open the app. |
| `app is not listening` | Turn on Settings → Coding Assistant → Allow terminal commands (Step 1). |
| `portal content missing` | Open mChatAI+ and let it sync, or run `mchatai raw '{"command":"refreshMchataisourceCache"}'`. |
| `no response after Ns` | The app is busy building something. Wait, or pass a longer `--wait 300`. |
| A build says it failed but the app looks fine | Sometimes true — the checker is stricter on tool-style apps than game-style ones. Open it and judge for yourself. |

**Content you edited isn't showing up?** mChatAI+ syncs content from GitHub. If
you edited files locally without publishing them, run
`mchatai raw '{"command":"invalidateMchataisourceCaches"}'` instead — that
re-reads what's on disk without fetching.

---

## Mac App Store users

The App Store version can't take commands from the terminal, so Steps 1 and 2
need the version from mchatai.com. The MCP tools work on both, from version
1.09: mChatAI+ serves them itself.

1. In mChatAI+, open **Settings → AI Tools (MCP)** and turn on
   **Let AI tools on this Mac use mChatAI+**.
2. Press **Copy** and paste the line into Terminal once. It looks like this:

```bash
claude mcp add --transport http mchatai http://127.0.0.1:17880/mcp --header "Authorization: Bearer <your token>"
```

Any other MCP client that speaks HTTP uses the same address and header. Only
programs on this Mac can connect, and only with the token. **New token** in
the same place cuts off every client set up with the old one. Publishing,
sending and deleting stay in the app on every version.

Its actions are also in the **Shortcuts** app (search for mChatAI). To run one
from Terminal, first make a shortcut with it in the Shortcuts app, then run it
by that shortcut's name: `shortcuts run "<your shortcut's name>"`.

---

## What your assistant can actually do

- **Build and fix** mini-apps, games, and documents, then check its own work.
- **Add content to applets** — LoopStar packs and phrases, ToonStudio puppets
  and backdrops, StoryMaker prompts, and more. Run `mchatai extension-points`
  to see the full list with an example file for each.
- **Write skills and pipelines** that become part of your app.
- **Publish** what you make to the Community Hub.

It cannot recompile mChatAI+ itself, and it won't install anything on your
machine without you asking.

---

*Reference: `portal/AGENTS.md` is the technical version of this page, written
for the assistant rather than for you.*
