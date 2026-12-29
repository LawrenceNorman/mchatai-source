<!-- Made from learning/courses/econ-1/course.json by learning/courses/econ-1/tools/build.py. Do not edit. -->
# Unit 10 · Unemployment

**After this unit you can:**

- Work out the unemployment rate from the counts
- Say who isn't in the number, and how it can fall for a bad reason
- Tell the kinds of unemployment apart, and what a recession is

**What this unit uses:** percent of a total (Learning Math, unit 1); GDP, from unit 9.

## The problem

"Unemployment is 4%." So 96 out of every 100 adults have a job?

No. It's closer to 59. The number in the news is a good number, but it answers a narrower question than most people think.

## The example: Quill Street closes

Perrin Falls has 4,000 adults. This spring they look like this.

| | |
|---|---|
| Have a job | 2,400 |
| No job, and looking for one | 100 |
| Neither: retired, studying, caring, ill, or not looking | 1,500 |

Then Quill Street Bread, the shop that opened across from Halden's in unit 4, goes out of business. So does the furniture workshop behind it. Thirty people lose their jobs, and all thirty start looking.

By autumn, 40 people in town have given up. They still want to work. They've stopped sending letters.

## The idea

**Who counts.** Each month a survey asks households what everyone did in one particular week. Unemployed means without a job, ready to work, and looking in the last four weeks. Whether you get unemployment benefits doesn't matter.

People with a job and people looking for one make up the **labor force**. A retired woman, a student who isn't looking and a father at home are outside it. So is someone who wants a job and has stopped looking.

**The rate.** Divide the unemployed by the labor force, not by everybody. That's the **unemployment rate**. The **participation rate** is the other half of the picture: the labor force divided by all adults. You need both.

![Unemployment in Perrin Falls: 4.0% in spring, 5.2% after two businesses close, 3.7% after 40 people stop looking. In autumn thirty fewer people have a job than in spring.](figures/10-f1.svg)

**A fall for a bad reason.** Look at how the rate is built. A person who gives up looking leaves the top of the fraction and the bottom. When people give up looking, the rate falls, and nobody has found work. The opposite happens too. In a recovery, people start looking again, and the rate can rise on good news. So when it moves, ask which people moved. For that reason the statisticians also publish wider rates, which add those who want work and have stopped looking, and those who want full-time work and can only get part-time.

**Three reasons to be out of work.** Some people are between jobs, some have skills nobody nearby wants, and some are out because the whole economy is selling less. The first kind never goes to zero and shouldn't. Changing jobs takes time, and it's how people find better ones. The second lasts longer. The furniture maker may need new skills or a new town. The third comes and goes with the economy. Lower interest rates can help with the third. They do little for the second.

**Recessions.** A recession is a large fall in activity, across the economy, lasting more than a few months. You'll often hear a simpler rule: two quarters of falling GDP. In the United States a committee of economists decides, and it looks at jobs, incomes, spending and output together. In 2001 it named a recession that never had two falling quarters in a row.

## Worked example

Spring first.

```
labor force = 2,400 + 100 = 2,500
unemployment = 100 ÷ 2,500 = 4.0%
participation = 2,500 ÷ 4,000 = 62.5%
adults with a job = 2,400 ÷ 4,000 = 60%
```

Four percent unemployed, and 60% of adults in work. Both are true.

Then the two shops close.

```
employed = 2,400 − 30 = 2,370
looking = 100 + 30 = 130
unemployment = 130 ÷ (2,370 + 130) = 5.2%
```

By autumn, 40 have stopped looking. No one has been hired.

```
looking = 130 − 40 = 90
labor force = 2,370 + 90 = 2,460
unemployment = 90 ÷ 2,460 = 3.7%
participation = 2,460 ÷ 4,000 = 61.5%
```

The rate is now *lower* than in spring. A headline could say, "Unemployment in Perrin Falls down to 3.7%." It would be correct, and thirty fewer people have a job. The participation rate gives it away.

## Your turn

**With some help.** A city has 600,000 people in work, 40,000 looking, and 360,000 adults who are neither.

- The labor force: 600,000 + 40,000.
- The rate: 40,000 divided by that.
- All adults: add the 360,000. Participation is the labor force over that number.

**On your own.**

1. What is the city's unemployment rate?
2. What is its participation rate?
3. In the next year 10,000 of those looking give up and nothing else changes. What is the new unemployment rate? Round to one decimal.
4. A travel agent's job is gone for good because people book online. Which of the three kinds is it, and would lower interest rates bring it back?

## Say it in your own words

Explain to a neighbor how Perrin Falls got a lower unemployment rate and thirty fewer jobs.

Three to five sentences, said to someone or written down. The points a good answer has are at the end of the chapter.

## Today

Now the real numbers, in thousands of people, from the November 2026 survey.

```
unemployment = 6,868 ÷ 170,505 = 4.0%
participation = 170,505 ÷ 275,799 = 61.8%
adults with a job = 163,637 ÷ 275,799 = 59.3%
```

A year earlier the rate was 4.5%. A fall of half a point sounds like hiring. Look at who moved.

```
unemployed = 6,868 − 7,781 = −913
employed = 163,637 − 163,760 = −123
labor force = 170,505 − 171,541 = −1,036
```

About 900,000 fewer people were unemployed, and the number with a job hardly changed. The labor force shrank by a million. That's Perrin Falls in autumn, on a large scale. It doesn't say why they left. Many will have retired. And the survey is adjusted each January for new population counts, so a small change in jobs may be no change at all. But "unemployment is down, so people are finding work" isn't what these numbers show.

## Where this comes from

- **[Current Population Survey: Subject Definitions](https://www.census.gov/programs-surveys/cps/technical-documentation/subject-definitions.html)** (US Census Bureau, read December 2026). The survey's definition. “All people who were not employed during the reference week but were available for work (excluding temporary illness) and had made specific efforts to find employment some time during the 4-week period ending with the reference week are classified as unemployed.”
- **[Employment, unemployment and the labor force](https://data.bls.gov/series-report)** (US Bureau of Labor Statistics, November 2026 figures). The household survey, November 2025 and 2026, seasonally adjusted except the population.
- **[Business Cycle Dating Procedure: Frequently Asked Questions](https://www.nber.org/research/business-cycle-dating/business-cycle-dating-procedure-frequently-asked-questions)** (National Bureau of Economic Research, read December 2026). Why two quarters isn't the rule. “In 2001, for example, the recession did not include two consecutive quarters of decline in real GDP.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Who is counted as unemployed in the US survey?
   - **A.** A nurse working ten hours a week who wants forty
   - **B.** A nurse without a job who applied for one last week
   - **C.** A retired nurse
   - **D.** A nurse without a job who gave up looking last spring
2. A town has 950 people in work, 50 looking for work and 600 others. What is its unemployment rate?
   - **A.** 3.1%
   - **B.** 5%
   - **C.** 5.3%
   - **D.** 8.3%
3. The unemployment rate drops and the number of people with jobs stays the same. What probably happened?
   - **A.** People stopped looking for work
   - **B.** More people were hired
   - **C.** Employers raised wages
   - **D.** More people moved to town to look for work
4. Jobs are growing, and the unemployment rate rises a little. How can both be true?
   - **A.** Rising wages count as unemployment
   - **B.** The survey must be wrong
   - **C.** Every new job always destroys at least one of the old ones
   - **D.** People who had stopped looking have started again
5. A slump cuts spending everywhere, and a good hotel lays off a third of its staff. Which kind of unemployment is this?
   - **A.** The kind that comes with a weak economy
   - **B.** None: hotel work is always unstable
   - **C.** The kind where skills are out of date
   - **D.** The kind that comes from changing jobs
6. Who decides when the United States was in a recession, and how?
   - **A.** A committee of economists, by looking at several measures together
   - **B.** Anyone, by counting two falling quarters of GDP
   - **C.** The stock market, by falling 20%
   - **D.** The president, by announcing it

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Who counts as unemployed. *Review:* Unit 9: 70 divided by what? *Do:* Sort six people you know: working, looking, neither.

**Day 2.** *New:* The rate, and what it's divided by. *Review:* Is a student who isn't looking unemployed? *Do:* Work out spring in Perrin Falls.

**Day 3.** *New:* Participation: the other half. *Review:* What goes on the bottom of the fraction? *Do:* Say "4%" and "60%" about the same town in one sentence.

**Day 4.** *New:* A fall for a bad reason. *Review:* What happened between spring and autumn? *Do:* Work the city in "Your turn".

**Day 5.** *New:* Three kinds of unemployment. What a recession is. *Review:* Why isn't zero the right target? *Do:* Name one example of each kind.

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 4 of "Your turn". *Do:* Explain the lower rate and the thirty jobs to someone.

**Day 7.** *New:* The real numbers, in "Today". *Review:* Check yourself, with the chapter closed. *Do:* Read a jobs story. Does it give the number of people in work?

## Next

Someone paid for the survey, for the road to the furniture workshop, and for the street lamps on Quill Street. Unit 11 follows the tax.

## Answers

**Your turn.**

1. 40,000 ÷ 640,000 = 6.25%.
2. 640,000 ÷ 1,000,000 = 64%.
3. 30,000 ÷ 630,000 = 4.8%. It fell by almost a point and a half, and nobody found work.
4. The second kind: her skills aren't wanted as they were. Lower rates may help her find something else in a busier economy, but they won't bring back that job.

**In your own words.** A good answer has these points:

- The rate counts only people who are looking for work, over the labor force.
- Thirty people lost jobs, and at first the rate rose to 5.2%.
- Then 40 people stopped looking. They are no longer counted as unemployed, or in the labor force.
- So the rate fell to 3.7%, while the number of people in work stayed 30 below spring.
- To catch this, look at participation, or at how many people have a job.

**Check yourself.**

1. **B.** Without a job, ready to work, and looking in the last four weeks. The part-timer has a job.
2. **B.** 50 ÷ (950 + 50) = 5%. The other 600 aren't in the labor force.
3. **A.** Leaving the labor force takes a person off the count without a job.
4. **D.** They come back into the labor force as unemployed until they find something.
5. **A.** Their skills are still wanted when spending returns.
6. **A.** The two-quarter rule is only a rule of thumb. The 2001 recession didn't meet it.
