# Experiences: what a request can land on

`_index.json` lists everything in mChatAI a request can open: applets, persona packs, Community Hub apps and walking
tours, published pages on mchatai.com. Siri (Open in mChatAI, Find in mChatAI), Spotlight and the in-app agent
(`findExperience`) all read it. The binary knows only the kinds of destination and how to match words, so a new
experience, a new way of asking, or a fix for a request that lands wrong is a change here, with no app release.

## Files

| File | Who edits it | What it holds |
|---|---|---|
| `sources.json` | people | What the catalog is built from, the example requests each kind of entry gets, and the matching knobs |
| `overrides.json` | people | Corrections for one entry: extra example requests (`asksAdd`) or words (`keywordsAdd`), a new title, `hide` |
| `_index.json` | the generator only | The catalog the apps fetch (about 90 KB) |

Build it from the workspace root (reads only public addresses; never commits or pushes):

```
python3 mchatai_macOS/scripts/experiences/build_experience_catalog.py           # rebuild
python3 mchatai_macOS/scripts/experiences/build_experience_catalog.py --check   # exit 1 if it would change
```

## An entry

```json
{
  "id": "page:seattle/snow",
  "title": "Seattle Snow Report",
  "summary": "Powder days and bluebird days coming up at Crystal Mountain, …",
  "keywords": ["seattle", "snow"],
  "asks": ["Show me Seattle Snow Report", "What does Seattle snow look like?"],
  "opens": { "url": "https://mchatai.com/seattle/snow/" }
}
```

`opens` names exactly one destination: `applet` (a home-grid id), `url` (opened inside mChatAI), `hub` (a Hub product
slug), `pack` (a persona pack; the iPhone opens these once Chat has the route, and skips them until then). `requires`
names an entitlement (`touchlanguage`); `platforms` limits an entry to `ios` or `mac`. The iPhone adds the person's own
daily series ("Daily Update") on the device; they are never in this file.

`live: true` (set in `overrides.json`, only for a page with a `url`) marks a page of ours that is kept up to date. When Home's
chat on the Mac looks something up, it reads the live pages that fit before it searches the web. Leave it off a page nobody
refreshes.

## Matching, and when the person chooses

Each request is scored against an entry's title, keywords, summary and example requests (weights in `sources.json`
→ `matching`). The entries within `choiceShare` of the best score, at most `maximumChoices`, are offered: one opens, a
few are offered to pick from (Siri's choice prompt; links to tap in the chat). "Teach me about money" today offers both
Money Calculators and Money Check-In.

Home's chat on the Mac also shows the model the closest few entries with every message (`home/lookups.json` → `own`). The model
links one only when it is better than its own words, and the link is drawn as a card. So a good `summary` matters as much as the
keywords: it is what the model judges by.

## Content packs (`packs/<id>.json`)

A content pack bundles our own material around one situation, across applets: "Spanish for getting around" points at
Lucía's café chat, a Spanish space game and the language tutor. After a reply in Home's chat on the Mac, when the
request contains one of a pack's `when` phrases (whole words, accents ignored) and none of its `unless` phrases, a
"More in mChatAI" strip shows the pack's pieces that app can open (at most three, one per title, each with its `why`)
and its `makes`: one-tap requests that make something from the reply (a quiz, a phrase sheet), sent as `via` says
(`agent`, `agent:<id>`, `chat`). The agent's `experience.find` step on the Mac lists a fitting pack's pieces first.

```json
{
  "id": "spanish-for-getting-around",
  "title": "Spanish for getting around",
  "about": "for people reading this file; not published",
  "when": ["learn spanish", "spanish phrases", "español"],
  "unless": ["armada"],
  "pieces": [{"opens": "pack:cafe-spanish", "why": "Practice out loud with Lucía at her café"}],
  "makes": [{"label": "Quiz me on these phrases", "say": "Make me a Quiznect quiz on the Spanish phrases in your last reply", "via": "agent"}]
}
```

- Every `opens` must be an `id` in `_index.json`: the generator refuses the pack otherwise, so a pack names only what
  ships. A course or a set joins a pack when it is in the catalog.
- Packs are public. Nothing about one person goes in a pack.
- The id is the file's name. The generator folds the packs into `_index.json` (`packs`), so the apps fetch one file.

## Testing requests

Every entry's `asks` are test prompts. The iOS test `ExperienceCorpusTests` runs each one against this catalog and
fails, naming the request, when it doesn't reach its entry. To add a test prompt, add an ask (in `sources.json` for a
whole kind, in `overrides.json` for one entry), rebuild, and run the test. A miss is fixed by words, not code.
