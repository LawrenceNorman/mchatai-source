# Pivotal Histories: what each job adds

The jobs are `history/jobs/<kind>.md`; this page adds what a pivotal history needs on top. Every
new story is told in voice v2: its `project.json` says `"domain": "pivotal-history"` and
`"voice": 2` (the author accepted v2 on Alesia's second telling, 2026-10-20). The second line is
what turns on §2a, §10–§13 below; without it the gates hold the story to the first voice.

A story whose `project.json` names a `campaign` is one season of a war told as a book. Read
`campaign.md` and the campaign's file (`campaigns/<id>.json`) before your job's own steps: they
change the scout's aliases and cast, what the plan reads first, and what the report holds.

## scout

For a campaign (`campaign.md` §2 and §4): every season in the campaign file without a `story` is a
candidate, already chosen by the author, so the report recommends none. Each season's folder is the
file's `slug`, and its `project.json` carries `campaign` and `episode`. Up to four seasons at once,
one subagent each, as `jobs/scout.md` says; then the edge re-check, one fresh reader per season; then
the cast alignment of `campaign.md` §2, one reader over every dossier. The report is the book's
outline (`campaign.md` §4), written with `aiwrite.createDoc`.

## plan

Read `storytelling.md` (the five moves) with the voice, before you plan.

1. **The cast** (voice §11; `scout.md`). Complete `dossier.json` `people[]` and add `peoples[]`:
   every person and every people the book will name. Each has `who` (one plain line for a reader who
   has never heard of them), `source`, `evidence` (8+ words, verbatim, found with `richness.py
   mentions --terms`) and `aliases` (the other names the chapters may use). Then `python3
   history/tools/storytelling.py cast stories/<slug>`.
2. **plan.json**, besides PLAYBOOK §2:
   - `question`: the one the book answers, which the introduction asks. One short line in the author's
     voice, the way he would ask it aloud (16 words at most; `question_long`). The author, 2026-10-28:
     "Way too wordy, please put questions like this in my voice". For a campaign season, it serves the
     campaign file's `question`.
   - Few, full body chapters (each costs a writer and an auditor, about 7M tokens, whatever its
     length), then the afterword as the last chapter (`"role": "afterword"`, no events).
   - Each chapter: a concrete title, its span, events, ledger rows (`campaign.*`), `summary`,
     `turn` (what the reader wants to know next; it ends on it), `introduces` (the cast it meets
     first; `plan.intro.introduces` for the introduction; every entry exactly once) and `pictures`
     (what a reader should see there).
   - Two to four `observations`, each with its `chapter`, `events` and `shows`, and only when the
     dossier carries it.
   - Where the sources allow, a chapter alternates the sides.
   - Name the chapter that explains the edge: its mechanism, cost and limit (voice §3).
   - At most one short immersive (L1) passage, noted `"l1"` in the chapter where the main account
     is densest.
   - An `endNote` when the story stops before the record does.
   - **The world around it** (history/voice.md §9, this domain's voice §7), when `project.json`
     names a `world` pool: each body chapter's `context`, one to three of the pool's facts
     (`[{"fact": "w12", "at": "<the moment it belongs to>"}]`, about one a page or two or three,
     thresholds `context`), each picked for a moment the chapter reaches. Prefer what this story's
     edge and its sides make vivid; take each fact once (`world.py list stories/_world/<id> --stories
     stories` shows what other seasons told). Then `python3 history/tools/world.py adopt
     stories/_world/<id> stories/<slug> <ids…>`.
   - **What each chapter is for** (`campaign.md` §6, "What a season spends its words on"), when the
     campaign teaches: each body chapter's `focus`, one of `period`, `problem`, `method`, `idea`,
     `thought`, `today`. Who was first, how the text survived and what a later scholar judged are
     not a chapter: give each a sentence where it touches the idea, or a paragraph only where two
     approaches differ in a way that teaches, named in the chapter's `compare` ("Stevin's solidified
     water beside Archimedes' postulate"). Pick world facts (`context`) that help the reader
     understand the problem or the method, for a seam between steps.
   - **Today** (`campaign.md` §6, "Today, all through"): each body chapter that shows the idea at
     work gets `today`, `[{"use": "<a technology or engineering process at work now>", "at": "<the
     moment>"}]`, at least as many chapters as thresholds `today` asks. Fetch a source for each use
     now (the body that does the work or sets the standard), so the writer has it.
   - **The lesson** (`campaign.md` §7), when the campaign file gives this season `mathematics`: one
     chapter with `"role": "lesson"` after the last body chapter and before the afterword, no events,
     `concepts` = the season's concept ids (plus any earlier one it revisits), `pictures` (the
     source's own page, or a diagram for the author to draw). Write `figures/lesson.py` now, in the
     story folder: it prints every number the lesson will use, each line with its working ("13 × 21
     by doubling: 21 + 84 + 168 = 273"), the Try it answers included. Run it, save the printout as
     `figures/lesson.txt`, and fetch that as a source (`fetch.py file`, kind `measurement`, licence
     `own`). Check the season's leads (`asWritten`, `workedExample`) against the fetched sources: a
     lead is not a fact.
3. `richness.py plan stories/<slug>` until it exits 0 with no `question_missing`, `turn_missing`,
   `observations_count`, `observation_incomplete`, `cast_*`, `plan_unknown_cast`, `context_*` or
   `lesson_*` left.

## chapters

**The domain line.** Give it word for word to every writer and every auditor, with the source notes
after it (from `sources/index.json`: which source is the main account, quoted exactly; which is OCR,
quoted only in clean spans; which is Wikipedia, facts only and never its sentences):

> This story is in the pivotal-history domain, told in voice v2. Read history/voice.md, then
> history/domains/pivotal-history/voice.md in full, then
> history/domains/pivotal-history/storytelling.md. They bind you:
> - §2a: your own sentences, the ones that anchor no claim, ask the chapter's question, give a fact
>   a scale a reader can hold, weigh whose word we are taking, offer a reading, or draw a lesson.
>   They add no fact and give no one a feeling. They say "we" and "you", never "I". Keep them
>   between one and a quarter of the chapter.
> - §11: introduce every cast entry plan.json gives your chapter in `introduces`, in the paragraph
>   where you first name it, with a claim of kind `cast` and `about` set to its name.
> - §1: plain words, read aloud, sentences averaging 22 words or fewer.
> - §10: end on the chapter's `turn` from plan.json, never on a summary. Where the sources allow,
>   alternate the sides.
> - §3: the edge's mechanism, cost and limit, as claims.
> - §4: a figure only one side gives is attributed to that side by name, and two sources that
>   disagree are both given, never averaged.
> - §5: peoples by their own names.
> - history/voice.md §9: tell each world fact plan.json gives your chapter in `context`, where its
>   `at` says, in a sentence or two (a short paragraph at most), as claims of kind `era` with
>   `"about": "<fact id>"` and the fact's quote. Say when it holds if it is not this year, and whose
>   word it is. Then go on with the story.
> Run `python3 history/tools/storytelling.py writer stories/<slug> <n>` to see which sentences are
> your own, and `python3 history/tools/gate.py chapter stories/<slug> <n>` until it exits 0.

- **The L1 chapter** (its plan entry has `"l1"`), added to that writer's brief: "Your chapter
  carries one short immersive passage, where plan.json's l1 note says. Declare it in chapters/NN.json
  as `passages`: [{"mode": "L1", "from": "<its first words>", "to": "<its last words>"}]. Its first
  sentence opens 'Had you stood …' (domain voice §2). Every sentence in it anchors a claim. It gives
  what was there to see and hear, never a feeling, and never lands on a figure. It is at most 35% of
  the chapter. `gate.py chapter` checks each of these."
- **Auditors** also read every writer's sentence (`storytelling.py writer`) for an added fact, a
  feeling, a reading not offered as one, and a comparison that says the past was the present.
- **The afterword**, after the body chapters, by a writer given the domain line and this: "You write
  the AFTERWORD, the plan's last chapter, role afterword (domain voice §12): 300–600 words, and up to
  70% may be your own sentences. Cover the weighing (what the sources are and whom they wrote for;
  what they disagree on, by name), the plan's observations in full, the modern scale of the edge,
  and the lesson that still holds. Its facts are claims like any other's, quoted from the sources.
  No new events." Then its auditor.
- **The lesson** (`campaign.md` §7), after the body chapters and before the afterword, by a writer
  given the domain line and this: "You write the LESSON, the plan's chapter with role lesson. Read
  history/domains/pivotal-history/campaign.md §6 and §7 and this season's `mathematics` in the
  campaign file, and `python3 history/tools/lesson.py ladder <campaign id>` for what the reader
  already has. Seven boxes, in order, each a paragraph that is exactly its title: The idea, As it
  was written, How it works, Worked example, Try it, Today, Where it stopped. Teach every concept plan.json
  lists, by its name. Every number comes from figures/lesson.txt, quoted as a claim; the problem as
  it was written is quoted from the main account; the rest is yours, said for the ear, and may say
  'you'. Try it asks the season's tryIt questions, each ending in a question mark and followed at
  once by its answer; where the ladder allows, the last one needs an earlier season's tool. Today
  says in two to four sentences where the idea is at work now, every fact a claim quoted from a
  source you fetch for it (the body that does the work or sets the standard). Where it
  stopped asks what this tool cannot do and never names the later idea. Aim inside the season's
  lessonWords. Every line can be checked by a student (§7, 'A student can check every line'):
  an equals sign comes out on a calculator from the numbers beside it, a rounded value is 'about',
  one word for one thing, each assumption and rule stated before it is used. Write
  figures/lesson_figs.py, which draws one picture of the working for each concept and each worked
  example from the printout's numbers, and look at every picture it draws." Then its auditor, who
  also works every Try it answer from the printout and reads `lesson.py terms stories/<slug>`. Then
  its CHECKER, a fresh reader given only the chapter's text, its drawings, its claims and the
  fetched sources, and NOT `figures/lesson.txt`: it works every number again its own way, checks
  each drawing against the text and the mathematics, finds every quotation in its source, and reads
  the chapter as a student of the season's `level` who has not met the idea, listing where that
  student gets lost. Its findings go back to the writer; the chapter is not done until a second
  check finds no error.
- **The introduction** is the §10 cold open. Add to its writer's brief: "chapters/00.json, 200–600
  words: one true scene from the sources, the most striking in the dossier; the book's question
  (plan.json `question`) in your own sentence; orientation (who the sides were and how they stood,
  who is telling us, and why we are here) as claims of kind `era` and `cast`, introducing every
  entry in plan.intro.introduces. NO outcome: dossier.json `outcome` lists the events that resolve
  the episode and the phrases that would give it away, and `gate.py intro` fails an introduction
  that uses them. No immersive passage."
  In a campaign that teaches, the brief's order is voice §10's "brings the reader in" instead:
  "the place and the problem first, in plain words, with any custom the scene depends on explained
  before it is used, and no teller in that paragraph; then the scene, its teller named once in a
  clause with his distance; then the question; then one or two sentences, as `today` claims, on what
  the idea still does. No modern scholar as a guide."

## context

The pass for a story written before its world pool existed (`history/jobs/world.md`, Telling the
facts). The brief gives the story and the pool.

1. Add `"world": "<id>"` to `project.json` if it lacks it. Pick each body chapter's `context` as the
   plan step above says, reading each chapter's text to choose the moment (`at`), then `world.py
   adopt` and `richness.py plan stories/<slug>` until no `context_*` is left.
2. One `history-chapter-writer` per chapter (in the foreground, up to four at once), with the domain
   line and this: "REVISE chapters/NN.json, do not rewrite it. Tell only the world facts plan.json
   gives this chapter in `context`, each where its `at` says, in a sentence or two, as claims of kind
   `era` with `about` set to the fact's id. Change nothing else, except a sentence you must bend to
   let the fact in." Then its `history-auditor`, then `gate.py chapter` until it exits 0.
3. If the story had landed: `cite.py book`, then `cite.py land` (it replaces each part the author has
   not edited, and leaves his), then `gate.py story` until it exits 0. A part he edited is reported,
   with the facts it would have told.

**Report:** each chapter's facts (id and the sentence that tells it), the gates, what landed again
and what was left for the author.

## finish

- **The opening** is the episode's ground (voice §6), not a portrait: a period plan or map of the
  place, or a photograph of the site today. Set it with `python3 history/tools/images.py opening
  stories/<slug> …`, then `images.py open stories/<slug>`.
- Every chapter but the afterword needs at least one picture (voice §13); `gate.py story` checks.
  The lesson's is the source's own page from Commons (`images.py find` / `add`) or a diagram the
  author drew and hosts (`images.py diagram`). A diagram he has not drawn yet is listed in the
  report for him, and the gate stays red until it is in.
- Tell the book editor the story is in the pivotal-history domain, voice v2, and to read especially
  for an introduction that gives the ending away, a name met before anyone says who it is, a chapter
  that closes on a summary instead of its turn, and long sentences. In a campaign that teaches, also for (the author,
  2026-12-09): a paragraph spent on who was first, how the text survived or what a later scholar
  judged; a place where the reader is asked to know a custom, a person or a word nobody has explained,
  and the opposite: an explanation that runs past what the reader needs, or a "we cannot say" about a
  detail that changes nothing;
  a jump between ideas with no sentence that carries the reader across; and a chapter that shows the
  idea at work and never says where the same technique works now.
- Then `python3 history/tools/storytelling.py measure stories/<slug>`, and put its table in the report.

## smooth (a season that has already landed)

The author, 2026-12-04, after reading the mathematics book: *"we kind of focus a lot on who did what
first and who said what and being very precise about that … it kind of bogs down the reading."*
`campaign.md` §6, "Tell it; do not report who told it", is the rule; this is the pass that applies
it to a season he has already read. Piloted on the Archimedes season (62 telling sentences to 14,
the translator named 82 times to 31, 42 paragraphs offered).

- **Work on his text, in a copy.** StoryMaker holds the text of record. Copy the season's folder,
  read each chapter back (`storymaker.getChapter` → `review/NN.txt`), run `cite.py adopt`, then
  `cite.py book`, and keep `book/` as the "before" (`book.before-smoothing/`). Never `cite.py land`
  a landed season again.
- **One editor, the whole season**, given the domain line and this: "Read campaign.md §6 and
  `storytelling.py measure` (the `told` column). A translator or historian who wrote long after the
  season is a source, not a character: state what happened and let the claim carry the citation.
  Keep a named teller where the telling is the point: accounts that disagree, a legend with its
  teller's distance, a judgment or an inference (it stays in the name of whoever made it), quoted
  words (their speaker is always named), the season's own subject on his own page. Who had an idea
  first gets one sentence where the idea appears. Where a chapter works its idea in numbers, start
  from the smallest step the printout holds; write an exact value exactly ('3', 'one sixth'), not
  as a padded decimal. Change no fact, no quoted word, no claim's text, source or evidence; add no
  name, date or number but a printout's. Do not swap one verb for another only to lower the count.
  Retire a claim only when its sentence is deliberately cut, and list each with its reason. Keep
  the paragraph count, so each changed paragraph is one suggestion." Then `gate.py chapter` for
  each, `gate.py story`, `cite.py book`, and `cite.py suggest stories/<slug> --since
  stories/<slug>/book.before-smoothing --dry` (it reads StoryMaker and sends nothing).
- **Then a reader who is not the editor** reads every changed paragraph against the original for a
  lost fact, a historian's inference now in the book's own voice, and a sentence the author had
  rewritten himself (his words are restored).
- **The author decides.** He reads the before and after; on his word the changes go as suggestions,
  one paragraph each (`cite.py suggest` without `--dry`), which he accepts or rejects in StoryMaker.

**Report:** `measure` before and after, each chapter's words and telling sentences, every retired
claim and every number brought in, the suggestion count, and the changes the reader restored.

## video

- A picture of how the story ends (the dossier's `outcome`, and the `spoilers` in `visuals.json`)
  never shows before the episode that tells the ending; `visuals.py` holds this. If the author asks
  for one earlier, that is his call: say so in the report rather than work around it.
- Searches are tied to the story by its own cast and place names. When a story needs more (a weapon
  or a site only it has: "carnyx", "oppidum" for Alesia), put those words in
  `stories/<slug>/video/context.json`, a JSON list. Never a generic word ("siege", "battle", "ship"):
  it lets other sieges and other ships in.
