# webtools: what agents need to fill the free tools on mchatai.com

The tools are Plan (`/plan/`, a group poll for when and where), Invite (`/invite/`), Sign-up sheet (`/signup/`),
Split (`/split/`) and Shortlist (`/list/`). The pages and their APIs live in the `mchataiweb` repo; this folder is the
**content** the agents in mChatAI+ and mChatAI iOS read so a few words ("a potluck for 24 on Saturday") become a full
sheet. The apps carry no tool-specific words of their own (RULE #1): change a kind here and every agent has it, no rebuild.

| File | What it holds |
|---|---|
| `signup-kinds.json` | Sheet kinds (potluck, volunteer shifts, snacks, carpool, meal train, bake sale, class party, moving day, group trip, cleanup day): the slots and how many places each needs for a head count |
| `invite-kinds.json` | Invite kinds: how long, when to ask for replies, guests or not, what a good invite says |
| `poll-kinds.json` | Plan poll kinds and the rules for turning found places or showtimes into a poll |
| `split-kinds.json` | Split kinds and the usual costs for each |
| `AGENT_GUIDE.md` | When to offer which tool, and the one way a page gets made (a card the person presses) |

Read by the `webtools` applet (`applet webtools kinds`, Mac: `WebTools/WebToolsAppletVerbs.swift`; iOS: `verbs/ios/`).
Design and phases: `mchatai_macOS/docs/WEB_TOOLS_WAVE2_PLAN.md` §7.

## Sizing a sheet for a head count (the rule every reader follows)

For each slot of a kind, given `people` (may be unknown):

1. A slot with `from` is left out unless `people` is known and `people >= from`.
2. `need` is the slot's `need` when it has one; otherwise `ceil(people / per)` kept between `min` and `max`, or `min` when
   `people` is unknown.
3. Timed kinds:
   - `everyDays` with a first `date` and a `count` (default 4): each slot repeats on `count` dates, `everyDays` apart, as
     all-day slots on that date.
   - `shifts` with a `date`, `start` and `end` ("HH:MM", the event's own hours): slots with `at: "shift"` repeat for each
     shift of `shiftMinutes` from `start` (the last one ends at `end`); `at: "setup"` takes the `setupMinutes` before
     `start`; `at: "cleanup"` the `cleanupMinutes` after `end`. A slot with no `at` is all day on `date`. Without times,
     each slot appears once with no time.
4. Any other kind given a `date`: every slot carries that date, so the page shows the day above the slots. A sheet has no
   day of its own; without this a potluck page would not say when the potluck is.
5. At most 100 slots; the server refuses more.

`_tests/test_kinds.py` checks every kind for 8, 24 and 60 people against this rule.
