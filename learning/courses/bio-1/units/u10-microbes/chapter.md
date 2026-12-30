<!-- Made from learning/courses/bio-1/course.json by learning/courses/bio-1/tools/build.py. Do not edit. -->
# Unit 10 · Microbes: the lunch left in the van

**After this unit you can:**

- Work out how many bacteria there are after a number of doublings
- Tell a bacterium from a virus, and say why it matters for medicine
- Say why time and warmth, together, make food unsafe

**What this unit uses:** the cell and the micrometer, from unit 1; genes and ribosomes, from unit 2; powers of two (*Learning Math*, unit 2), shown again here; the two-hour rule and yogurt (*Learning Cooking*, units 1 and 12).

## The problem

A few bacteria on a piece of chicken are nothing to worry about. Leave the chicken somewhere warm for an afternoon and it is another matter. The food may look and smell the same.

The trouble is hidden in a kind of growth that people are bad at guessing. So we will count.

## The example: rice, chicken and a warm van

Mina packed two boxes this morning. She ate the sandwich. The other box, last night's rice and chicken, has been on the passenger seat since 7:40. It is now 1:40 and the van is warm. She is still a little hungry, and she looks at it.

Say 100 bacteria of a kind that can make you ill were on that chicken when she packed it.

## The idea

A **bacterium** is a living thing made of a single small cell, a few micrometers long. It has its own genes, its own ribosomes, and a membrane. It has no nucleus. It makes more of itself by growing and splitting in two.

So 1 becomes 2, then 4, then 8. The time for one round is the **doubling time**. For *E. coli* with everything it wants, that can be as short as 20 minutes. In the cold it can take days.

Divide the time by the doubling time to get the number of doublings. Then double that many times. It starts so slowly that you would swear nothing was happening. Then it runs away.

![100 bacteria doubling every 30 minutes for 6 hours. Nearly all of the growth comes at the end.](figures/10-f1.svg)

Doubling lasts only while there is food, warmth and room. There is also a pause at the start, while the cells settle in. So real food won't follow the sum exactly. But the sum tells you what matters: time and warmth together. A fridge doesn't kill bacteria. It slows the clock.

**Most are not your enemy.** Most bacteria in and on you do no harm, and some help. The ones in your gut break down fiber. The ones in yogurt turn milk sour and thick on purpose, and you eat them.

**A virus is something else.** A **virus** is a set of genes in a coat, and it needs your cells to copy it. It has no ribosomes and spends no energy of its own. It is also far smaller, often a tenth of a micrometer. It gets into a cell, and the cell reads the virus's genes as if they were its own. The cell builds new viruses until it is spent.

That is why an antibiotic can't cure a cold. Antibiotics act on parts that bacteria have and viruses don't, such as the bacterial wall or the bacterial kind of ribosome. A cold is a virus. There is nothing there for the drug to hit.

## Worked example

**The box on the seat.** From 7:40 to 1:40 is 6 hours. Suppose the van is warm enough for a doubling every 30 minutes.

```
doublings = 6 × 60 ÷ 30 = 12
```

Twelve doublings, one after another:

```
twelve twos multiplied = 2^12 = 4,096
bacteria = 100 × 4,096 = 409,600
```

A hundred has become four hundred thousand. Now look at when it happened.

```
after 2 hours = 100 × 2^4 = 1,600
after 4 hours = 100 × 2^8 = 25,600
after 6 hours = 100 × 2^12 = 409,600
```

In the first two hours it gained 1,500. In the last two it gained 384,000. That is why the kitchen rule is two hours and not "when it smells".

**The same box in the fridge.** Suppose one doubling takes 12 hours there.

```
doublings = 6 ÷ 12 = 0.5
```

Half a doubling. By 1:40 there would be fewer than 200.

Mina throws the box away. The 30 minutes and the 12 hours are my round numbers, to show the pattern. Never use a sum like this to decide that food is safe. Use the clock: two hours out, or one hour if it is above 90°F.

## Your turn

**With some help.** 10 bacteria double every 20 minutes for 2 hours.

- 2 hours is 120 minutes. 120 ÷ 20 is the number of doublings.
- 2 × 2 × 2 × 2 × 2 × 2 = 64.
- Multiply by 10. You should get 640.

**On your own.**

1. 50 bacteria double every 20 minutes for 3 hours. How many are there?
2. How many times over is 1 bacterium multiplied in 5 hours, if it doubles every 30 minutes?
3. A dish goes from 1,000 bacteria to 1,024,000. That is 10 doublings. At 20 minutes each, how many minutes did it take?
4. A friend has a bad cold and asks for antibiotics left over from last year. Explain, in two or three sentences, why they won't work on it.

**Put it in order: how a virus uses a cell.**

- **A.** The cell makes copies of the genes and the coats
- **B.** The cell's ribosomes read the virus's genes
- **C.** Its genes get inside
- **D.** The new viruses leave and reach other cells
- **E.** The parts come together into new viruses
- **F.** The virus fits onto the outside of a cell

## Today

The same doubling does honest work. Makers of insulin put the human gene into bacteria or yeast and give them a warm steel tank full of food. In a day or so a small flask becomes a tankful, and every cell in it is reading the human recipe from unit 2.

During the Covid pandemic the word "exponential" was in the news every night. It meant this: cases doubling in a steady time. The question to ask of any such headline is, how long is one doubling?

## Where this comes from

- **[Near Saturation of Ribosomal L7/L12 Binding Sites with Ternary Complexes in Slowly Growing E. coli](https://pubmed.ncbi.nlm.nih.gov/31051175/)** (in PubMed, 2020). The shortest doubling time. “For Escherichia coli growing rapidly in rich medium at 37 °C, the doubling time can be as short as ~20 min”
- **[Are You Storing Food Safely?](https://www.fda.gov/consumers/consumer-updates/are-you-storing-food-safely)** (US Food and Drug Administration, read December 2026). The kitchen rule. “Never allow meat, poultry, seafood, eggs, or produce or other foods that require refrigeration to sit at room temperature for more than two hours—one hour if the air temperature is above 90° F.”
- **[Virus](https://www.genome.gov/genetics-glossary/Virus)** (National Human Genome Research Institute, read December 2026). What a virus is. “A virus cannot replicate alone; instead, it must infect cells and use components of the host cell to make copies of itself.”
- **[Antibiotics](https://medlineplus.gov/antibiotics.html)** (MedlinePlus, National Library of Medicine, read December 2026). What antibiotics can't do. “Antibiotics do not work on viral infections.”
- **[Bacteria](https://www.genome.gov/genetics-glossary/Bacteria)** (National Human Genome Research Institute, read December 2026). Most are harmless. “Most bacteria in the body are harmless, and some are even helpful.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A bacterium divides every 20 minutes. Starting from 1, how many are there after 2 hours?
   - **A.** 6
   - **B.** 12
   - **C.** 64
   - **D.** 120
2. What is the main difference between a bacterium and a virus?
   - **A.** A virus is a smaller kind of bacterium
   - **B.** A bacterium is a living cell; a virus must use a cell to be copied
   - **C.** A virus is a cell without a membrane
   - **D.** Bacteria cause every disease and viruses cause none
3. Why don't antibiotics help with a cold?
   - **A.** They do help, but slowly
   - **B.** Colds are caused by viruses, which lack the parts antibiotics act on
   - **C.** The cold virus is too strong for ordinary doses
   - **D.** Antibiotics only work on the skin
4. What does a refrigerator do to most bacteria in food?
   - **A.** It slows their growth
   - **B.** It kills them all
   - **C.** It has no effect on them
   - **D.** It turns them into viruses
5. Bacteria in a dish double every hour, and the dish is full at noon. When was it half full?
   - **A.** At 11 am
   - **B.** At noon the day before
   - **C.** At 9 am
   - **D.** At 6 am
6. What do most of the bacteria that live in your body do to you?
   - **A.** They slowly make you ill
   - **B.** They live off your blood
   - **C.** No harm, and some help
   - **D.** They turn into viruses when you are tired

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Splitting in two. *Review:* Unit 1: how many bacteria are in you, beside your own cells? *Do:* Fold a sheet of paper in half as often as you can. Count the layers.

**Day 2.** *New:* Doubling time. *Review:* What does a bacterium have that a virus lacks? *Do:* Double from 1 up to 1,024 in your head.

**Day 3.** *New:* What a fridge does. *Review:* How many doublings in 2 hours at 20 minutes each? *Do:* Check your fridge. 40°F or below is the mark.

**Day 4.** *New:* A virus is not a cell. *Review:* Does a fridge kill bacteria? *Do:* Tell someone the difference in two lines.

**Day 5.** *New:* Why antibiotics can't cure a cold. *Review:* Unit 2: what does a ribosome do? *Do:* Look at the word "exponential" in the news and ask: how long is a doubling?

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 4 of "Your turn". *Do:* Put the virus's six steps in order.

**Day 7.** *New:* Read the source line with the two-hour rule. *Review:* Check yourself, with the chapter closed. *Do:* Explain to someone why the last two hours matter most.

## Next

Microbes meet Mina's body all day long, and mostly nothing comes of it. This afternoon one gets past the door, by way of a rose bush. Unit 11.

## Answers

**Your turn.**

1. 3 hours is 9 doublings. 2 multiplied nine times is 512, and 50 × 512 = 25,600.
2. 5 hours is 10 doublings, and 2 multiplied ten times is 1,024.
3. 10 × 20 = 200 minutes, or 3 hours and 20 minutes.
4. A cold is caused by a virus. Antibiotics act on parts of a bacterial cell, and a virus has none of them. It uses the parts of your own cells. (Old leftover pills are a bad idea in any case.)

**In order.** F, C, B, A, E, D.

**Check yourself.**

1. **C.** 120 ÷ 20 = 6 doublings, and 2 × 2 × 2 × 2 × 2 × 2 = 64.
2. **B.** A virus has no ribosomes and no energy supply of its own.
3. **B.** A bigger dose would not help. There is no target.
4. **A.** The doubling time gets much longer. The bacteria are still there.
5. **A.** One doubling before full is half full. Most of the growth comes at the end.
6. **C.** A small number of kinds cause disease.
