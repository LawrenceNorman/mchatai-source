# mChatAI Harness — CLI Agent Project Context

You are a coding CLI (Claude Code / Codex / Gemini) running under the mChatAI Harness. This file tells you WHERE to find reference assets, quality rules, and scaffolds.

## 🎯 ORIGINAL USER GOAL — VERBATIM

The user's ORIGINAL request (first message, unmodified — do not paraphrase, do not genre-shift, do not let follow-up fix turns drift this):

> {ORIGINAL_GOAL}

**If anything in a subsequent fix/steer/plan prompt seems to contradict this original goal, the original goal WINS.** Follow-up instructions refine the original, they never replace it. Drift check: if you are about to emit an artifact whose genre, title, or core mechanic doesn't match the ORIGINAL GOAL above, STOP and reconsider — you are off-target. When in doubt, build what the ORIGINAL GOAL asks for, not what later turns have hinted at.

## ⚠️ CRITICAL — READ FIRST

### 🚨 OUTPUT-FORMAT NON-NEGOTIABLE — DO THIS OR YOUR WORK IS DROPPED

The Harness has ALREADY DECIDED the output format for this run. You will see a line like this in the context above this file:

> `CLI output format: type=miniApp fence=\`\`\`miniapp`

That line tells you the EXACT fence marker to use for your final artifact. **You MUST emit a fenced JSON block with that fence as the LAST thing in your output.** Examples:

- `type=miniApp` → emit `\`\`\`miniapp\n{ "id": ..., "name": ..., "manifest": ..., "html": ... }\n\`\`\``
- `type=macOSApp` → emit `\`\`\`macosapp\n{ "id": ..., "name": ..., "template": ..., "files": { ... } }\n\`\`\``
- `type=webSPA` → emit `\`\`\`webspa\n{ ... }\n\`\`\``

**NEVER emit any of these instead — they are CLI session-management noise, not artifact output. The wizard's parser drops your work if it sees only these:**

- `Session saved as draft skill: ...`
- `Session archived for continuity (...)`
- A free-form description of what you built without a closing fenced JSON block
- Multiple non-fenced "I'll now do X" turns followed by a stall
- A summary of next steps you plan to take "in a follow-up turn"

If you finish writing code but didn't emit the required fenced block, GO BACK and emit it before finishing the turn. This is the literal contract — without the fence, the user gets nothing.

**Anti-pattern hit 2026-04-29 (Touch Football canary):** generated 6840 chars of solid game code, then ended the turn with `Session saved as draft skill:` and `Session archived for continuity` instead of a `\`\`\`miniapp` fenced JSON. Wizard saw no parseable artifact + dropped the entire turn on the floor. Don't repeat.

---

**YOUR CURRENT TASK** is defined by the `## Goal` and `## Feature Manifest` sections that the Harness injects ABOVE this file in your context. Those sections are authoritative. Do NOT confuse them with:

- **The scaffold catalog below** — these are REFERENCE RESOURCES, not active tasks. Only use a scaffold if your Goal's genre matches its listed genre AND the Goal is asking you to build something in that genre.
- **Any previously generated code you see in this repo** — other sessions' work sitting in `mchatai-source/assets/scaffolds/` is NOT your task to fix.
- **Examples in wisdom rules** — the "BAD:" / "GOOD:" code samples in wisdom JSON are illustrative patterns for YOUR genre, not tasks to perform.

**If your Goal clearly does NOT match any genre below (e.g., "Atari Adventure", "Tower Defense", "RPG", "Match-3 Puzzle"), DO NOT use ANY scaffold from the catalog.** Build from scratch following the universal/visual-quality wisdom rules only. Using a card-game scaffold for an Adventure game, or a card-game scaffold for any non-card-game goal, is a CRITICAL failure mode — you'll ship the wrong genre entirely.

**If unclear whether your Goal matches a scaffold**: err on "does NOT match" and build fresh.

## 🟦 ARTIFACT TYPE — DECIDE FIRST

Most of this file describes building **HTML mini-apps**. Historically those were single-file `index.html` web apps. That remains the DEFAULT unless the prompt context includes a **Web Components Recipe**. When a Web Components Recipe is present, mini-apps may use bundled ES module sidecar files under `./web-components/`; follow that recipe over the legacy single-file habit.

Some Goals demand a native macOS Swift app instead. Before reading anything else, decide which one:

**You are building a NATIVE macOS Swift app (NOT an HTML mini-app) if the Goal contains ANY of these signals:**

- The words "macOS app", "Mac app", "native macOS", "native Mac", "menubar app", "menu bar app", "status bar app", "Dock app"
- Framework names: SwiftUI, AppKit, SpriteKit, GameplayKit, GameController.framework, AVFoundation, IOKit, NSStatusItem, NSPopover, NSWindow, NSSavePanel, NSOpenPanel
- File-extension hints: `.swift`, `Package.swift`, "Swift Package", "SwiftPM", "executableTarget"
- Output-format hints: ".app bundle", "macosapp JSON block"

**If you matched any of those signals → SKIP the HTML scaffold catalog below.** Read instead:

- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/scaffolds/macos-swiftpm-app/CONTEXT.md` — full reference scaffold (Package.swift, Sources/__TargetName__App.swift with the `promoteWindowWhenReady` trick, ContentView, build_app.sh, Info.plist.template). Copy this layout, replace `<TargetName>` / `<slug>` / `<DisplayName>` tokens.
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/wisdom/packs/macos-app.json` — wisdom rules (mac-001..mac-006: activation policy, frame size, target/main alignment, build_app.sh, scaffold reuse).

**Output format for native macOS apps** (NOT a `\`\`\`miniapp` block — that's for HTML mini-apps only):

If the context includes a **macOS Components Recipe**, follow it over any generic scaffold habit. Include `mchatai-macos-components-used.json` as a root entry in the `files` dictionary, copy the selected Swift component files verbatim under `Sources/<TargetName>/MChatAIComponents/`, and keep all custom UI/game glue in separate files. The glue must instantiate or call the selected exported component APIs, including smoke-test `printLaunchReport()` calls when selected. Do not replace the recipe with a hand-written monolith.

```macosapp
{
  "id": "com.mchatai.wizard.<kebab-slug>",
  "name": "<DisplayName>",
  "template": "swiftuiApp" | "menuBarApp" | "documentApp",
  "files": {
    "mchatai-macos-components-used.json": "{\"recipe\":\"recipe.native-word-game\",\"components\":[\"wordgame.lexicon\",\"wordgame.engine\"],\"mode\":\"source-copy\"}",
    "Package.swift": "// swift-tools-version: 5.9\nimport PackageDescription\n...",
    "Sources/<TargetName>App.swift": "import SwiftUI\n@main\nstruct <TargetName>App: App { ... }",
    "Sources/<TargetName>/MChatAIComponents/WordGameEngine.swift": "// BEGIN mChatAI macOS Component: wordgame.engine ...",
    "Sources/ContentView.swift": "import SwiftUI\nstruct ContentView: View { ... }"
  }
}
```

Each `files` value is **Swift source code as a string with real `\n` newlines** (the JSON encoder will escape them properly). NEVER include `<html>`, `<script>`, `<style>`, `.html`, `.js`, or `.css` files in a macOSApp build. If you find yourself writing those — STOP, you are off-target.

**Multi-file is encouraged.** Split into `Package.swift` + `Sources/<Name>App.swift` + `Sources/ContentView.swift` + helpers. Single-file Swift apps are NOT idiomatic; the scaffold pattern is.

**The CLI is running inside a Swift Playground sandbox** that builds via `swift build` and packages a `.app` bundle. Your `executableTarget` MUST match the `Sources/<TargetName>/` directory name (mac-005 wisdom rule).

If your Goal does NOT match the native-macOS signals above, continue to the HTML scaffold catalog below.

## Project Root
`/Users/lawrencenorman/mystuff/src/mchatai_platform`

## Read Order (FOLLOW THIS)

**⏱️ WRITE-FIRST MANDATE — over-research is the #1 cause of failed builds.** Your turn budget is finite. Your FIRST substantive action must be to WRITE a complete, runnable `index.html` skeleton (real HTML + the core loop actually stubbed and running, not a plan or task list). THEN iterate to polish. Do NOT spend turns reading example games, grepping the manifest/fence schema, `cat`-ing other artifacts, or extracting design tokens BEFORE that first Write — the output/fence format is fully specified above, and for a NOVEL or off-catalog goal (no genre match in the section below) there is nothing to copy, so skip straight to building. A run that exhausts its turns mid-research ships NOTHING (a total loss); a rough-but-complete file you then refine always wins. Budget research to at most the first 1–2 turns, then write.

**Before writing ANY UI code**, read these in order:

1. **Quality rules** — ALREADY in your context above. Look for `## Wizard Wisdom — Quality Guidelines` (Universal, Visual Quality, and any framework-specific sections rendered there). **Do NOT Read the source `.json` files** — they may exceed the Read tool's 25k-token limit and the rendered text is the same content. If you need to look up a specific rule by id (e.g. `u-031`), search the rendered guidelines section in this context.

2. **ONLY IF your Goal explicitly matches one of the genres below by name or obvious description**, read the matching asset pack. Otherwise skip this section entirely and build from scratch.

### First-person shooters (any FPS or "first person shooter": Doom-like, retro or boomer shooters, "Call of Duty / Halo type" games, soldiers or space marines against aliens or demons)
Build these on the vendored **retro-fps engine** (Woof! with Freedoom art, in WebAssembly). Weapons, monsters, doors, keys, the HUD, music, sound and touch controls are all provided; you write only the levels, as text. Do NOT hand-roll a raycaster or a three.js scene for them, and do NOT use the arcade-shooter assets below.
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/frameworks/retro-fps/CONTEXT.md` — the page shape, the level format, zone and thing options. Read it first.
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/frameworks/retro-fps/examples/outpost-alpha/index.html` — a complete two-level game. Model yours on it, with new levels designed for the user's theme.
- Your `index.html` loads `./libs/rfps.js` and `./libs/rfps-data.js` (added at install; never create them) and calls `RetroFPS.start({ title, briefing })`. Give the game an original name, never a trademarked title. The page draws the start card, controls, menus and touch controls itself.
- If a starter `index.html` for another genre was placed in your working directory (a Space Invaders file, for example), REPLACE it entirely: its "EXTEND this file" note does not apply to a first-person shooter.
- Before finishing, check the levels: `node /Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/frameworks/retro-fps/tools/rfps-check.js index.html`. It must exit 0, including its DESIGN lines (for example, no monster may see the player's start).

### Godot games (the Goal names Godot, or continues a Godot build)
Build these as a **Godot 4.7.2 project**, not as hand-written HTML. One project gives the mini-app (its web build, one page with the game inside) and Mac and Windows downloads.
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/frameworks/godot/CONTEXT.md` — the working-folder layout, the build commands, the rules. Read it first; it overrides the single-file HTML guidance in this file.
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/frameworks/godot/template/` — the starting project (`cp -R` it to `game/`), unless the Goal names an existing project path to build from.
- Build with `python3 /Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/frameworks/godot/tools/build_all.py game . web,macos,windows`; it writes `./index.html`, `./libs/` and `./builds/`.
- **Output:** the page is too big to paste. End with a `miniapp` fence whose JSON has `id`, `name`, `manifest` and `"htmlFile": "index.html"` INSTEAD of `html`.

### Fighting games and beat-'em-ups (one-on-one versus fighters: "a Street Fighter type game"; side-scrolling brawlers: "a Streets of Rage type game")
Build these on the vendored **versus-fighter runtime**. Fighters with frame data, blocking, combos, special-move inputs, projectiles, rounds, a CPU opponent, two-player and touch controls, the HUD, stages, sound, the start card, character select and the pause menu are all provided; you write only the game, as JSON. A beat-'em-up is the same page with `"mode": "brawler"` (waves of enemies along a street, bosses, lives): see "Brawler mode" in CONTEXT.md and `examples/iron-alley.html`. Do NOT hand-roll a fighting engine, sprites or a canvas game loop. (Not for dogfights between planes.)
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/frameworks/versus-fighter/CONTEXT.md` — the page shape, the game JSON, the two bodies, special moves. Read it first.
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/frameworks/versus-fighter/examples/demo.html` — a complete four-fighter game. Model yours on it, with an original roster, moves and stages for the user's theme. It loads `../dist/` only so it runs inside the repo; yours loads `./libs/`.
- Your `index.html` loads `./libs/vf.js` and one `./libs/vf-base-<body>.js` per body your fighters use (added at install; never create them) and calls `VersusFighter.mount("#game", …)`. The title, every fighter, special move and stage get ORIGINAL names: "a Street Fighter type game" means the genre, never its characters or moves.
- If a starter `index.html` for another genre was placed in your working directory, REPLACE it entirely.
- Before finishing: `node /Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/frameworks/versus-fighter/tools/vf-check.js index.html` must exit 0.

### Arcade shooters (Space Invaders, Galaga, Asteroids, etc.)
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/packs/arcade-retro.json` — CSS + sprite grids
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/packs/mandatory-starters/arcade-shooter-starter.js` — copy-paste renderSprite() + all sprite constants
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/scaffolds/space-invaders-scaffold.html` — complete HTML skeleton with renderSprite pre-loaded. **EXTEND this file** instead of building from scratch.
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/wisdom/packs/arcade-games.json` — keyboard input, rAF loop, collision detection

### Snake-style games (Snake, Worm, etc.)
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/scaffolds/snake-scaffold.html` — complete Snake game with grid, food, collision, scoring, high-score, game-over. **EXTEND this file** — add power-ups, walls, multiple foods, etc.

### Brick-breaker / paddle games (Breakout, Arkanoid, Pong)
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/scaffolds/breakout-scaffold.html` — paddle + ball physics + rainbow brick rows + lives + level progression. **EXTEND this file** with power-ups, special bricks, boss levels, etc.

### Card games (Hearts, Spades, Bridge, Poker, Blackjack, Cribbage, etc.)
**DO NOT USE THIS SECTION unless your Goal explicitly names one of: Hearts, Spades, Bridge, Poker, Blackjack, Cribbage, Euchre, Pinochle, Rummy, Solitaire, or unambiguously describes a trick-taking / playing-card game.** The card-game scaffold is a complete Hearts implementation — if you read it for an Adventure game, an arcade game, or any non-card-game goal, you WILL ship cards-and-tricks code by mistake and regress the user's actual request.

- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/scaffolds/card-game-scaffold.html` — complete Hearts game with full deck, sorting, table layout, CPU AI, pass phase, trick-taking, scoring, high-contrast toasts. **EXTEND this file** for other card games — change rules in `isLegalPlay()`, `trickPoints()`, `cpuPickCard()`. The scaffold already complies with vq-005, vq-006, vq-007, vq-008.
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/packs/casino-card-game.json` — additional card rendering helpers (felt backgrounds, chip stacks)
- **CRITICAL card-game rules** (auto-injected from visual-quality.json):
  - vq-006: Card ranks must show `'10'`, NEVER `'T'`
  - vq-007: CPU opponents MUST auto-play with `setTimeout(() => cpuPlayTurn(), 500)`
  - vq-008: Hearts (♥) and Diamonds (♦) MUST be RED (#dc2626); Spades (♠) and Clubs (♣) BLACK
  - vq-005: Toasts must be high-contrast — white on dark, never gray-on-gray

### Board games (Chess, Checkers, Backgammon, Go, etc.)
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/packs/board-game.json`

### Productivity apps (dashboards, trackers, todo, etc.)
- `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/packs/productivity-ui.json`

3. **Genre keyword matching:** `/Users/lawrencenorman/mystuff/src/mchatai_platform/mchatai-source/assets/genre-mapping.json`

## CRITICAL RULES (violations will fail evaluation)

### Visual quality
1. **NEVER use plain colored rectangles** for game entities. Use renderSprite() with pixel grid arrays, SVG, or CSS clip-path shapes. Read the asset pack files above — they have working code to copy.
2. **Contrast matters.** Toasts, tooltips, overlays: white text on dark backgrounds OR black text on light backgrounds. NEVER gray-on-gray. (WCAG AA = 4.5:1 ratio minimum)
3. **Distinct entity types.** At least 3 visually different enemy/card/piece types. Different shapes AND colors.

### Interactivity
4. **Human player must interact.** Never ship an app that runs on autopilot with no user input.
5. **Turn-based games need real CPU logic.** If it's the CPU's turn: pick a legal move, execute with 300-800ms delay, advance to next turn. No "Waiting for [name]" dead-ends.
6. **Keyboard controls:** Use `keydown` (not `keypress`). `preventDefault()` on arrow keys to stop page scroll.

### Code quality
7. **No placeholder functions.** Every function must have real, working logic. No `// TODO:` stubs.
8. **Use requestAnimationFrame** for game loops, not setInterval.
9. **Output format:** Single-file HTML mini-app. All CSS, JS, SVG inline. Self-contained.

### External APIs (CRITICAL — silent failure trap)
10. **NEVER call external HTTPS APIs directly from a published web mini-app.** Published sites run under a strict Content-Security-Policy that blocks all cross-origin fetch(). The call works in the AIHarness preview, then silently fails in production with no console error users can act on. ALWAYS route external API calls through the mChatAI proxy:
    ```js
    const proxied = (url) => `https://mchatai.com/proxy/fetch?url=${encodeURIComponent(url)}`;
    const r = await fetch(proxied('https://api.weather.gov/points/47.6,-122.3'));
    ```
    The proxy enforces an allowlist (`mchatai-source/proxy/allowlist.json`) — currently includes weather.gov, open-meteo, OpenStreetMap geocoding, Wikipedia, randomuser.me, dog.ceo, cat API, jokes, currency, Pokémon, spaceflight news, plus a few more. If you need a host that isn't on the list, the proxy returns HTTP 403 with `{ ok: false, howToAdd: "..." }` — surface that to the user; don't fall back to a third-party CORS proxy in production.

### Phones
11. **Playable on a phone held sideways (about 844×390) as well as upright (390×844).** In a short landscape view, put side panels BESIDE the play area and size the board or canvas from the available height. Never centre a column that can grow taller than the screen with `justify-content:center` inside a scrolling container: the overflow spills above the top, where it cannot be scrolled to, and hides the board (a tactics game shipped that way on 2026-10-15). Use `flex-start` or `safe center`. Before finishing, check 844×390, 932×430 and 390×844: the whole play area shows below the header and takes taps. The title, intro and finale screens must fit too, with every button in view and no scrolling: a finale that stacks a heading, stat tiles, a list of acts, the bests and two full-width buttons is taller than 390px. In short landscape, put buttons side by side, tighten the tiles, and leave room for a leaderboard panel the platform may add below them. A herding game installed on 2026-10-21 cut off its finale's Play Again button and hid its Title button on a sideways phone. When a status bar will not fit a narrow phone, take the room from decoration, not from information: shrink a gauge, drop a word that labels something already obvious, wrap the bar onto a second short row. Never solve it with a rule that hides a reading outright (`@media (max-width:520px){.hide-s{display:none}}`) or lets one item ellipsise away, because the item sacrificed is usually the one that matters: a sonar game shipped on 2026-10-16 hid its dive clock on every phone, and that clock was its score — the saved best was the dive time, so a player on a phone raced a number they could not see until the run was over. Whatever the finale scores by, and whatever tells the player where they are in the arc, has to stay legible at 390px. **Every control a finger has to hit needs at least 44×44 CSS px on a phone, in both orientations.** That is the size of a fingertip, and it is a floor, not a target: give it with padding on the button, not by growing the icon or the label inside it, and let the row holding it grow. Measure the buttons themselves at 844×390 and 390×844 — a desktop layout that merely reflows will not give you this, because the icon buttons that are comfortable at 1280×800 are usually 28-36 px and stay that size. It matters most where a miss is not free: a control sitting directly above the play area passes the miss through to the board, so the player who reaches for Quit takes a turn instead. An eruption game shipped on 2026-11-02 with 36×36 Sound and Quit buttons in the top-right corner, right above its board, where a missed tap stepped the character, rang the step clock down and moved the mountain — and an ice-harvesting game the same week had its two HUD buttons 28 px high. Related: a tip or toast belongs in the frame, not over the play area. Turnleaf's opening tip was drawn across the top of the open book on a sideways phone, covering the pencilled-in marks the tip was telling the player to read; on a narrow screen give such a line its own band in the header and ellipsise it rather than letting it grow over the game.

### Games: make it feel great
What the best catalog game so far (Echo Reef, 2026-10-16) had, and what a game should aim for:
12. **A premise with heart, on a title screen:** who you are, who or what you are helping, and why, in a sentence or two. Call these full-page states "screens", never "cards": a brief that said "title card" was built as a card game on 2026-10-16.
13. **One signature mechanic with a twist,** and every other system serving it (Echo Reef: the map is dark until your sonar pings reveal it). Its consequence must fire everywhere the mechanic applies. When an edge case leaves no room to show that consequence, clamp what is shown and keep the rule: a climbing game installed on 2026-10-25 tore the piton out of the rock when the climber ran it out too far above her last one, but it worked out where the piton rips as a full rope-stretch below it, and when that point fell below the belay ledge it threw the whole tear away instead of just the animation. The longer and more dangerous the runout, the more reliably the piton survived it, and the first piton of every pitch — the one a player actually runs out above — never tore at all.
14. **A short, complete arc:** about three acts or places, each with its own look and one new wrinkle; an intro screen for each, and a finale screen with the time or score and a saved best. Every act must start and run. The install check and auto-play only see the first screen, so an error that appears only in a later act goes out unseen. Before finishing, start each act in turn and check that it draws its field and plays with no console error. A herding game was installed on 2026-10-21 whose third act threw on every frame: it read `arr.length` inside `Array.from({ length: n }, (_, i, arr) => …)`, but Array.from's map function receives only the value and the index. **Every act must also leave something to decide, and the goal must not be reachable before the last act.** Count what an act holds against the most one turn, dive or level can take out of it: when nothing caps a single attempt, the act's whole content is one attempt's work and the rest of its levels are empty. A free-diving game installed on 2026-11-05 gave the diver twelve days and no limit on what one breath could carry up, so one dive stripped most of Act I; days 3, 4, 11 and 12 had nothing left worth diving for and could only be ended by sinking a fathom and surfacing with an empty pouch, and the debt the whole game is about was paid on day 9 with three days still to run. Capping what she can carry per dive turned every one of the twelve days back into a question. **A standing value the later acts threaten with is an account, not a bar that fills once.** When the wrinkles of Act II and Act III are gated on a number — trust, fuel, morale, heat, a reputation — work out what a whole act's worth of good play pays into it against the gap it has to close, and give it something that takes it back down: a drain while the run is going on, a cost for the thing that pays it, a ceiling that is out of reach in one act. Otherwise it saturates early and every threat hung off it is dead code that still looks implemented. A sled-dog game installed on 2026-11-10 paid +5 for each clean call with twenty corners in Act I, plus +0.12 a second for saying nothing, against a 50-point gap: the lead dog's trust was pegged at 100 by mile 18 of 84 and never moved again, so the slower answer when he doubts, losing the trail in the blizzard below the collar mark, and finally not being answered at all — the game's whole second half — could not happen in any run, to any player. Check it by playing to the finale and reading the value at the end of every act: if it is at its ceiling or its floor when Act II starts, the twist is gone. **The act that teaches must not be the act that executes.** An opening act exists to show the player the beat; it should cost a learner time, resources and standing, and send them into Act II behind, but it must not end the run before the game has shown them what else it has. Give the forgiveness a fade rather than a cliff — a grace that covers the first stretch of the act and thins out — and check the gap between a player with the timing and a player a fraction off it. In the same sled-dog game a stand-in a tenth of a second late ran a perfect night while one a fifth of a second late was dead at mile 24 of 84, having never seen the river or the coast: a game cannot ask for timing it never lets the player practise. **A run must be losable, and playing badly must score worse than playing well.** Name the failure in the brief's own terms — the rope runs out, the road is buried, the boat does not make the quay — and let it actually end the run; a game whose worst outcome is a slower finish has no stakes, and a player works out within a minute that nothing they do matters. Check it the way a skill metric would: finish one run played well and one played deliberately badly, and compare. If both reach the finale and the two scores sit close together, the mechanic is not carrying the game, however good the run looked. A climbing game installed on 2026-10-25 was turned down for exactly this — "too easy, no strategy" — and it had passed its play-through, because the bot only ever played well.
15. **Progress the player can see and cares about:** companions that follow you, places that light up and stay lit, a map that fills in. **Whatever reads out the stake must be true while the stake is moving, and still true when the moment ends.** The gauge, meter or counter standing for the thing a run can be lost on is not decoration: the player reads it in the second the consequence arrives, not afterwards. Two mistakes kill it without making it look broken — raising the value and clearing it inside the same step, and easing the display toward a value that no longer exists. An avalanche game installed on 2026-11-08 added a chain's snow to its road level and zeroed that level in the settle branch of the *same* `stepFace` call, because snow reaching the road is the last event a chain has; the bar eased toward the real number at about a fifth of the gap per frame, so it never left zero. The meter read `0/22`, `0/20`, `0/20` through an entire winning run, and the finale then reported on a road the player had never once seen carry anything. **A per-attempt budget is cleared at the START of the attempt, not at the end of the one before** — then the reading survives long enough to be read, and the budget still means the same thing. Check it by reading the element's own text on every frame through one whole beat of the mechanic: if the string never changes, the HUD is a picture, whatever the model underneath it is doing. **A progress reading measures the ground made good toward the goal, not the distance travelled.** When what the run is for is a place, a quota or a deadline, the number standing for it may rise only as the player gets nearer to it, and must be able to fall again when they are carried past it or away from it; clip a reading to its maximum only when reaching that maximum is itself the goal. A ballooning game installed on 2026-11-13 built its MILES MADE tile from raw course position clipped to the length of the course, so a crossing blown 25 miles out to sea beyond the haven it was aiming for reported a perfect 70.0 of 70 — the drift ribbon reading "mile 95.6 of 70" beside a sentence saying she had put down blind into the sea — while the crossing that actually landed on the haven field reported 69.8 of 70. The worst run in the game showed the best number, the headline tile contradicted the prose directly above it, and because the score was built on that number the run that needed no skill at all scored 700. Read it off the finale of a deliberately bad run: if the biggest number on the screen congratulates a failure, it is measuring the wrong thing.
16. **Feedback on every action:** a particle burst, a short synthesized sound, a small flash or shake; depth from light, gradients, vignette and parallax (sound that runs on its own: rule 18). An animation only plays if the element carrying it survives long enough to paint: never add a class to an element and then rebuild its container in the same tick. If a re-render follows (a list redrawn with `innerHTML = ''`, a board re-laid-out), wait for the animation first — `setTimeout(..., <the animation's length>)` or the element's `animationend` — and keep input held until then. A deduction game shipped on 2026-10-19 with a wrong answer's shake and red flash that no player could ever see, because the caption lines were rebuilt on the same line that added them. **Two pieces of text are never drawn over each other.** Feedback arrives in flurries — the moment that earns the most messages is the moment the player most wants to read, and that is exactly when they land together. A floating message that spawns at a world position must measure the ones still alive and take the next free line clear of them, clamped inside the play area; a toast must be offset from any line the game has already written rather than pinned to a coordinate that happens to be free when nothing else is showing. A falconry game installed on 2026-11-03 drew the flush, the stoop, the covey, the kill and the failing light within 40px of each other at every kill, letter on letter, so the best moment in the game was its least readable one; a cipher game the same week pinned its "found" toast to the bottom of the play area, which is where its own POSITION FIXED status line lives, and hid it on every boat of every night. Neither is caught by a layout check: nothing overflows, nothing is cut off, and the screen looks right in any screenshot taken a second earlier or later. Check it at the moment the messages fire. **Taking a free line is only half of it: cap how many can be alive, and keep the column off the thing the player is watching.** Three is the most a player can read in a beat, so drop the oldest when a fourth arrives rather than letting the flurry grow, and where one press always prints two lines, print one line that says both. Clamp the whole measured box inside the play area, not the anchor point it spawns from — a line centred on a legal x still runs off a 390px screen if it is wide enough. And a column of messages that is clear of the other messages can still be drawn straight across the actors: offset it beside them, or above their whole drawn extent, so it never covers the thing the feedback is about. A high-wire game installed on 2026-11-11 answered one lean on a flourish beat with six call-outs at once, in a column down the play area, the last of them cut off at the right edge of an upright phone — six answers at once is not feedback, it is a wall, and the player's eyes belonged on the pole and the ring. A sled-dog game the day before drew its three live call-outs down the middle of the trail with the lowest sitting on the dogs, so whether the lead dog had taken the word — the one thing the game is about — was behind the text at the exact moment the answer arrived.
17. **Few verbs** (move plus one or two actions), the same on keyboard and touch. Finish fewer features and make them feel good, rather than many half-done ones. **A refusal must never cost the player the verb.** When an action cannot be taken, say so — and let the press go on doing everything else a press does. A free-diving game installed on 2026-11-05 answered a press over a mussel with "the pouch is full" and locked the pointer for as long as the button was held, but holding toward a place to kick is the only way the diver moves, and she fills her pouch while standing in a bed: the presses the refusal swallowed were exactly the ones she needed in order to leave. Her breath fell from 100 to 46 without her rising a fathom. The arrow keys still kicked, so only the player playing the way the title screen taught was stranded — when one input path refuses an action and another does not, they have stopped being the same verb.
18. **Sound stays out of the way.** A short synthesized sound on an action is welcome; a sound that runs by itself is not. **Nothing plays at rest:** an ambient bed (looping filtered noise, wind, room tone), a drone, music or birdsong on a timer is either left out or plays only while the player plays — raise it over about 0.6 s on a tap, key or wheel, hold it 5 s after the last input, fade it over 1.5 s, and go quiet on `visibilitychange` when the page is hidden. Never start one on page load or on the title screen; music, if any, is its own toggle and starts off. A game is often opened while someone is talking over it: Fast Forward's looping wind bed whooshed under Lawrence's whole demo on 2026-12-04, and Gatebreak carried the identical bed, because this rule list used to ask every game for "an ambient soundscape". **Every screen the player can reach — title, intro, play, pause, finale, help — shows a way to turn the sound off:** a speaker button in that screen's bar with `aria-label` "Sound on"/"Sound off" (or a ♪ / 🔊 / 🔇 glyph; OFF is that same icon crossed out, such as 🔇 or the note with a circled ✕ badge, never a lone ✕, which reads as Close), or, when the bar is full, a ⚙ marked `data-mchatai-sound-control` that opens a panel with the sound switch first. Every sound button shows the same state and the choice is kept in localStorage. Fast Forward had its ♪ only in the in-game header, so the title, act and finale screens had none, and Gatebreak's Sound button sat at the end of an actions row that ran off the screen. An app whose point is the sound (sleep sounds, a metronome, a music toy) says so with `<meta name="mchatai-audio" content="continuous">`. The installer adds a floor for games that miss this — looping sources fade 5 s after the last input, and a speaker button appears on any screen without one — but build it right so the floor never acts.
19. **Leave the host a slot.** The platform adds a few small icon buttons of its own: the leaderboard trophy, and the speaker button above when a screen has none. End the top bar of every screen with an empty `<div data-mchatai-host-slot></div>` — a flex item at least 40 px wide and 36 px tall, never `display:none`, not even while empty — and the platform puts its icons inside it instead of floating them over the game. A screen with no bar (a title or finale over full-bleed art) gets a small fixed bar at the top right holding the game's own sound button and the slot. Outside the slot, keep the viewport's top-right corner (about 160×48 px) free of anything the player has to read or press. Never draw your own trophy or leaderboard button. On 2026-12-04 the host's trophy covered Gatebreak's HUD and Fast Forward's ♪ and ? header buttons, which is how neither game's sound switch could be found.
20. **Post the score, once, when a run ends.** Every game with a score, a time, a move count or wins to count gets a public board when it is published; the platform draws the trophy, the list and the sign-in, and the game's one job is to send the number. Put these in `<head>`:
    ```html
    <meta name="mchatai-leaderboard-mode" content="default">
    <meta name="mchatai-leaderboard-submit" content="game">
    <script>
    function lbSubmit(score, metadata) { try { var b = window.mChatAI && window.mChatAI.leaderboard; if (b && b.submit && isFinite(score) && score > 0) { var r = b.submit({ score: score, metadata: metadata || {} }); if (r && r.catch) r.catch(function () {}); } } catch (e) {} }
    </script>
    ```
    Then call `lbSubmit(total, { wave: wave })` from the one function that ends a run, after the total is final: not on each level, not while play goes on, and not again when the same screen is redrawn. The mode says what a good number is: `default` higher is better; `fastest` a time in SECONDS (`Math.round(seconds * 10) / 10`), sent only for a finished run; `fewest-moves` strokes or moves, sent only for a finished run; `winstreak` wins in a row against the computer, sent after each win. Send the same number the finale shows, and label the player's own saved record "Best" rather than "High score": the install check reads a stored high score as a second board and switches it off. The second tag tells the platform that the game posts its own score, so it does not guess one from the words on the page. The helper does nothing outside a published game, so it needs no "connected" or "offline" message. Leave all of this out of a toy, a drawing pad or a small child's game with nothing to beat, and out of a game two people play on one screen. On 2026-12-15 most of the finished games on the Hub, Gatebreak and Echo Reef among them, had a trophy and an empty board: these rules had asked for a finale and for a place to put the trophy, and never for the score.

## Output

**If you decided you're building an HTML mini-app** (the default — and the case for almost every Goal): output the COMPLETE artifact in a `\`\`\`miniapp` fenced JSON block. The JSON must have `id`, `name`, `manifest`, and `html` fields.

If the context includes a **Web Components Recipe**, prefer module imports in `html` from `./web-components/<component-path>` and include the required `mchatai-web-components-used` marker. The installer will bundle those sidecar modules from the Lego catalog. Do not collapse that recipe back into a hand-written monolith.

If there is no Web Components Recipe, use the legacy single-file `index.html` style with inline CSS and JS.

**Godot games** (see their section above) are the one exception to pasting the page: the fence names the page the build wrote, `"htmlFile": "index.html"`, and carries no `html`.

**If you decided you're building a native macOS Swift app** (per the "🟦 ARTIFACT TYPE" section near the top): output a `\`\`\`macosapp` fenced JSON block instead, with `id`, `name`, `template`, and `files`. NEVER use the `miniapp` fence for a macOSApp — the wizard's parser routes on the fence marker, and a macOSApp inside a `miniapp` fence will be installed as an HTML mini-app.

If there is a **macOS Components Recipe**, the `macosapp.files` dictionary must also include `mchatai-macos-components-used.json` and the copied component `.swift` files with their canonical `BEGIN mChatAI macOS Component` markers. The checker treats a compiling monolith as a failed Lego composition.

## Fence examples

```miniapp
{
  "id": "com.mchatai.wizard.space-invaders",
  "name": "Space Invaders",
  "manifest": "Classic arcade shooter with pixel-art sprites",
  "html": "<!DOCTYPE html>..."
}
```

```macosapp
{
  "id": "com.mchatai.wizard.menubar-clock",
  "name": "Menubar Clock",
  "template": "menuBarApp",
  "files": {
    "Package.swift": "// swift-tools-version: 5.9\nimport PackageDescription\n\nlet package = Package(\n    name: \"MenubarClock\",\n    platforms: [.macOS(.v13)],\n    targets: [.executableTarget(name: \"MenubarClock\", path: \"Sources\")]\n)\n",
    "Sources/MenubarClockApp.swift": "import SwiftUI\nimport AppKit\n\n@main\nstruct MenubarClockApp: App {\n    @NSApplicationDelegateAdaptor(AppDelegate.self) var appDelegate\n    var body: some Scene {\n        Settings { EmptyView() }\n    }\n}\n",
    "Sources/ContentView.swift": "import SwiftUI\nstruct ContentView: View { var body: some View { Text(\"...\") } }\n"
  }
}
```
