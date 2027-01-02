# love-1 handover after leg 2 (units 1-9 written, `check.py` 0 problems, 6 tests OK)

**Facts.** Nadia (electrician, takes home $4,200 a month) and Tom (town library, $2,800; Saturday story hour), together six years, not married, ground floor on Alder Street, Larkmoor. Neighbors Hal (card night Tuesdays) and Martin (radio), married far longer. Tom's mother; Nadia has a car they share and a workshop; Tom has an allotment.
- u01 Jan heron remark. u02 Feb empty tank. u03 Mar home near 8 after saying 6. u04 Apr dishes; pause word "kettle".
- u05 May tidy vs lived-in (same in Octobers): table clear by supper, Tom's chair by the window never mentioned; look again last Sunday in June.
- u06 June: shared account is $1,100 each; June cost $2,500 ($300 short, power, food, $180 car repair); they now split by pay (Nadia $1,500, Tom $1,000), look again in September; line for telling $150.
- u07 July: groceries and bathroom became Tom's whole jobs (noticing 7/3 became 5/5).
- u08 Aug: alone (workshop Saturday, allotment Sunday), friends (her old apprentice mate, his colleague), new thing: night market across the river.
- u09 Sept: "couch" means closeness and nothing more; either may say not tonight; they walk again next month.
- u09 ends: "In October there is a birthday at Tom's mother's, and the question is what stays between the two of them."

**Voice.** "I" is the author, sparingly. American spelling. Talk as `> **Name:** ...` blockquote lines. Safety lines: u02, u04 (911, 1-800-799-7233), u05, u06 (hotline number), u08, u09; all point to "the last unit", so unit 13 is the safety unit.

**Ids later units should need.** u01.bid, u01.levels, u02.event, u02.shape, u02.time, u03.back, u03.own, u04.pause, u04.repair, u05.lasting, u05.wish, u05.trial, u06.month, u06.line, u07.whole, u08.alone, u09.no.
**Terms taught.** bid for attention, turning toward, verdict, repair, lasting difference, joint account, line for telling, noticing.

**Saved sources** (all in book.json): u01-u04's (driver2004, gable2006, impett2024, carrere1999, rogers2018, heyman2001, overall2009, mcnulty2010, gordon2016, finkel2001, gottman1992, kjaervik2024, hicks2011, prager2019, gottman-ratio, levenson1985, gottman-antidotes, mcgorray2023), hotline, hotline-abuse (cited u06, u08), hotline-counsel (for u13, not yet cited), finkel2013, prime2022, gottman-perpetual, christensen2010, ibct, olson2023, dew2012, papp2009, cfpb-joint, atus2025, daminger2019, gordon2022, aron2000, cheung2015, horwitz2023, montoya2008, muise2015, debrot2013, loewenstein2015, vowels2020, medline-sexual, medline-sexual-men, coercion (Office on Women's Health).
**Still to place:** "half of marriages end in divorce" with a dated rate from Census or CDC/NCHS (u11 or u13), PubMed 42986331 (2026, 368 couples, 39% divorced in 12 years; u13), Hotline page words for u13. u10 "no checking": the gate needs never/not on a checking sentence.

**Outline.** No change needed. `materials`: five people-1 links and money-1-u01; add work-1, calm-1, body-1, parenting-1 where u10-13 lean.

**Tool notes.**
- PubMed: fetch `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=PMID`, sleep between calls. Non-PubMed abstracts: `https://api.crossref.org/works/DOI` (--save keeps just the sentence). Add with scratchpad `love-1/addsrc.py '[[key,title,url-or-PMID,who,date]]'`.
- Gate trips on "divorce" even in a source's title (I put "study" in dew2012's `who`). "leave (him|her|them)" and "silent treatment" need not/never. Words for explicit acts are banned outright.
- A quiz of kind `procedure` needs `compute`; otherwise use `concept` with `wrongIdea`. "above $150" in a question trips "points at the text".
- Keys that are the longest option: checker prints the count; it must stay under a third of all questions (it was 17 of 45 and I lengthened wrong options).
- `check_guide.py love` shows only the expected index.json line. "you missed" trips as guilt.
