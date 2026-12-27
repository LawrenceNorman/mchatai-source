# Learning Music, Book 1 (`music-1`), and the tools for Books 2 and 3

A course to read, hear and play, on guitar and on piano, a little each day: twelve units from the pulse to the
form of a song. Book 2 (`../music-2/`, harmony and changing key, 15 units) and Book 3 (`../music-3/`, bass lines,
solos and comping, 13 units) are built and checked by the same tools here, with `--course music-2` or
`--course music-3`; their `course.json` files follow the same `schema.json`. The plan, what each check found and
what waits for a person: `mchatai_macOS/docs/LEARN_MUSIC_BOOK.md`.

## Files

| File | What it is |
|---|---|
| `course.json` | The one file every format is made from. Its shape: `schema.json`. |
| `units/<id>/` | Made by the builder, never edited by hand: `chapter.md`, `quiz.json` (quiz-set v2), `days.json` (seven day cards), `sounds.json` (sound examples as Play Through Time specs, not rendered), `figures.json` (each picture and how it was made). |
| `tools/theory.py` | Pitch-class theory: scale spellings, intervals, chords, Roman numerals, guitar frets, Song Book notes. |
| `tools/pictures.py` | Text pictures: staff, keyboard, chord boxes, tab, rhythm grids, chord charts, tables. |
| `tools/build_music.py` | The builder. Fills every `{{template}}` in `course.json` from `theory.py`. |
| `tools/check_music.py` | The checks (below). |
| `tools/test_music.py` | Tests of the theory and the pictures. |
| `tools/storymaker.py` | Puts the book in StoryMaker over mChatAI+'s debug tunnel. |
| `reader-accepted.json` | Blind-reader disputes a person accepted, each with its reason. |
| `../../guides/music/guide.json`, `materials.json` | The map and the materials list, made from `course.json` (Books 2 and 3: `guides/music-2/`, `guides/music-3/`). |

## Commands

Run from this folder.

```bash
python3 tools/test_music.py                  # theory and picture tests
python3 tools/build_music.py                 # build every unit, the map and the materials list
python3 tools/build_music.py u06-chords      # build one unit
python3 tools/check_music.py                 # build, then every check that needs no model; exits 1 on a problem
python3 tools/check_music.py --unit u06-chords
uv run tools/check_music.py --blind          # also the local blind reader (Ollama, the model in learning/local-checks.json)
python3 tools/storymaker.py --dry-run        # what would go to StoryMaker
python3 tools/storymaker.py                  # add missing chapters, replace changed ones
python3 tools/storymaker.py --read u06-chords
python3 tools/check_music.py --course music-3   # build, check and storymaker all take --course music-2 or music-3
```

`--blind` imports `learning/tools/check_spanish.py` for the reader's plumbing, so it runs under `uv` (the script
header names its one dependency). It takes the shared lock `learning/tools/.cache/reader.lock`, one local-model run
at a time across the book sessions, waits while another session holds it, and caches each answer by question in
`learning/tools/.cache/blind-<course>.json`, so a question is asked once. `storymaker.py` records what it sent in
`learning/tools/.cache/storymaker-<course>.json`. Both caches are git-ignored. Book 2 goes to StoryMaker as
*Learning Music · Book 2*, Book 3 as *Learning Music · Book 3*.

## The checks

| Check | What it proves |
|---|---|
| shape | every unit has every part; 4 to 6 Your turn problems; seven day cards |
| computed | every template expands, and every computed question's answer is worked a second way |
| spelled | no run of three or more notes or chords is typed by hand: they come from templates |
| taught | no unit uses a term a later unit teaches |
| quoted | each Read around quote is word for word in its Play Through Time chapter, titled as there; each idea's and question's quote is in its own chapter |
| quiz | four distinct options and one key; no question points at the text; a concept question names its common wrong idea as an option |
| sounds | known instruments, 20 seconds at most, none of the notes these SoundFonts get wrong, each placed in the text |
| walk | a walking bass keeps its rules (`theory.walk_problems`) and stays in the finger bass's range |
| line | a written solo line fills its bars, has a chord tone on beats 1 and 3 (a blue or scale note only where the sound says so) and stays between C3 and C6 |
| words | 1,500 to 2,200 words a unit, not counting pictures and tables |
| blind (`--blind`) | the local reader, given each question cold, picks the key |

## Rights

Songs come from LoopStar's Song Book, public domain only; no lyrics are reprinted. A modern recording is named,
never hosted, clipped or transcribed. Wikipedia is linked by article title, never copied. Sound examples are
specs only: rendering them belongs to the audiobook step.
