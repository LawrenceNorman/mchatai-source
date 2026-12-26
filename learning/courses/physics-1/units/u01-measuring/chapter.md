<!-- Made from learning/courses/physics-1/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 1 · Measuring, units and estimating

*After this unit you can turn a measurement into SI units, keep an honest number of figures, and estimate what you cannot measure to within a factor of ten.*

**From maths you'll use:** multiplying and dividing with a calculator; fractions, and cancelling a common factor top and bottom; powers of ten, such as 10³ = 1000.

## The problem

A sheet of paper is too thin to measure. Hold a tape measure against one and the sheet sits inside the smallest mark. Yet in one minute, with that same tape, you can find its thickness to two figures.

That trick is the first tool of physics. A measurement is a number with a unit, and an honest count of how good the number is. This unit gives you all three, and then a fourth tool: the quick estimate, for what you cannot measure at all.

I'll carry one example through the unit: a paperback novel on your shelf.

## Predict first

A paperback has 352 pages, and its block of pages is 23 mm thick by a tape measure that reads to the nearest millimetre. Your calculator divides it out. How thick is one sheet of paper, written honestly?

- **A.** 0.1306818182 mm
- **B.** 0.13 mm
- **C.** 0.065 mm
- **D.** 0.1 mm

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## The idea: a number, a unit, and honest figures

Physics measures length in metres (m), mass in kilograms (kg) and time in seconds (s). These three are base units of the SI, the International System of Units that every lab and every engineering drawing uses. Most other units in this book are built from them. A speed is metres per second, m/s.

A prefix in front of a unit multiplies it by a power of ten. You know most of them already:

| Prefix | Means | Example |
|---|---|---|
| k (kilo) | × 1000 | 1 km = 1000 m |
| c (centi) | × 1/100 | 1 cm = 0.01 m |
| m (milli) | × 1/1000 | 1 mm = 0.001 m |
| μ (micro) | × 1/1,000,000 | 1 μm = 0.000001 m |

To change a unit, multiply by a fraction that equals one. Since 1 m and 1000 mm are the same length, (1 m / 1000 mm) is one. Multiplying by one changes nothing about the length, only the unit it is written in. The mm on top and the mm underneath cancel, the way a common factor cancels in a fraction:

> T = 23 mm = 0.023 m

Here is the trick for the paper. Don't measure one sheet. Measure the whole block of pages, then divide by the number of sheets. The tape's smallest step, one millimetre, is now shared among all the sheets, so the error on each one is tiny.

### Worked example: one sheet of the paperback

You know: the book has 352 pages, and the block is 23 mm thick. You want: one sheet's thickness.

First, count sheets. Each sheet has a page on each side, so halve the pages:

> n = pages/2 = 352 ÷ 2 = 176

Then divide the block's thickness by the number of sheets:

> t = T/n = 23 mm ÷ 176 = 0.13 mm

Check the unit: millimetres divided by a count is still millimetres. Check the size: a tenth of a millimetre is about right for paper you can't see through.

![The block's thickness grows in step with the number of sheets. At 176 sheets it reaches 23 mm, so each sheet adds 0.13 mm.](figures/f1.svg)

### How many figures to keep

Your calculator printed 0.1306818182. Most of those digits are noise. The tape said 23 mm, which means somewhere between about 22.5 and 23.5 mm. Two figures. Dividing by 176, an exact count, cannot add knowledge the tape never had.

The rule: an answer keeps as many significant figures as the least precise measurement that went into it. A significant figure is a digit that carries information. Leading zeros don't count: 0.13 has two. An exact count, like the number of pages, never limits you.

So which did you pick in the prediction? The tape gave you two figures, so the answer keeps two: 0.13 mm. If you chose 0.065 mm, you divided by pages, not sheets: each sheet is two pages. If you chose the long calculator number, you met the most common wrong idea in measurement: that more digits mean more accuracy. They mean more claims, and most of these claims are false.

### Very large and very small

Scientific notation writes a number as a figure between 1 and 10 times a power of ten. It shows the figures you trust, and nothing else:

> t = 0.13 mm = 1.3 × 10⁻⁴ m

The power, ten to the minus four, says how many places the point moved. Now let's do something silly with it. The Moon is 3.844 × 10⁸ m away. How many sheets of this paper, stacked, would reach it?

> N = r/t = (3.844 × 10⁸ m) ÷ (1.3 × 10⁻⁴ m) = 3.0 × 10¹²

About three trillion sheets. Two figures again, because the sheet's thickness had two.

### Estimating what you cannot measure

Some questions have no tape measure. How tall would a stack of every book you will read in your life be? You can still answer it, to within a factor of ten, with round numbers you are fairly sure of. That is an estimate, and an estimate is good when it lands within a factor of ten of the truth.

### Worked example: a lifetime of books, stacked

Guess each input to one figure. Say 50 years of reading, at about 1 book a month, which is 12 a year. Each book is about as thick as our paperback, 23 mm.

> B = 50 × 12 × 1 = 600

> H = BT = 600 × 23 mm = 10 m

Years times months times books a month is a pure count of books. Books times millimetres per book is millimetres, written here in metres.

The calculator says about 14 m. I keep one figure, about 10 m, because I guessed each input to one figure. The power of ten is the answer's order of magnitude: here, ten metres, not one and not a hundred. That is the height of a three-storey building, which is a real thing to know about a reading life.

## Your turn

Write the unit on every line, and decide the figures before you round.

**With some help.** Another paperback has 280 pages, and its block is 17 mm thick. How thick is one sheet, in millimetres and in metres?

1. Count the sheets: half the pages.
2. Divide the thickness by the sheets.
3. Keep the figures of the measured thickness.
4. Move the point three places to get metres, and write it in scientific notation.

**On your own.**

1. A ream of printer paper has 500 sheets and is 5.2 cm thick. How thick is one sheet, in millimetres?
2. A highway sign says 90 km/h. What is that in metres per second? (There are 1000 m in a kilometre and 3600 s in an hour.)
3. A stack of 40 coins is 7.0 cm tall. How thick is one coin, in millimetres?
4. How many seconds are in a year of 365.25 days? Give three figures, in scientific notation.
5. Estimate how many litres of water you will drink in your life, at about 2 L/day for about 80 years. Keep one figure.

## Today

You read measurements all day: the millilitres on a bottle, the reading on a tyre gauge, the gigabytes in a data plan. Each is a number and a unit, and each means nothing without the other. A spec sheet that says a part is "5" has told you nothing.

Engineers estimate before they calculate. A quick estimate like the bookshelf one takes a minute. If the careful calculation later comes out a thousand times bigger, the estimate has caught a slip in it, and the slip is very often a unit.

In the United States, road speeds are in miles per hour, and a mile is exactly 1609.344 m by international agreement. So 60 mph is 27 m/s. You'll meet highway speeds again in the next unit, on an on-ramp.

## Read around this

**[A Pivotal History of Physics, 1676: how fast is light](com.sevenhillsstudio.mchatai://product/3C2E3925-AE48-4C50-A5B4-70240A98F268?applet=StoryMaker)**, chapter 6, *Minutes into Miles a Second*. How light's speed got its first number, and how Huygens turned it from Earth diameters into toises, a French unit of length. It says: “Even with a unit beside it, a delay is only a time.”

**[A Pivotal History of Physics, 1609 to 1619: the planets' own rules](com.sevenhillsstudio.mchatai://product/A4535FC4-32E9-498F-9043-21CF38104A5C?applet=StoryMaker)**, chapter 4, *Eight Minutes of Arc*. How knowing exactly how good a measurement was decided the shape of a planet's path. It says: “Tycho's sightings were another matter: by a later estimate, in most cases their errors did not exceed a minute or two.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A paperback has 352 pages, and its block of pages is 23 mm thick by a tape measure that reads to the nearest millimetre. Your calculator divides it out. How thick is one sheet of paper, written honestly?
   - **A.** 0.1 mm
   - **B.** 0.065 mm
   - **C.** 0.13 mm
   - **D.** 0.1306818182 mm
2. What does the prefix m (milli), as in mm, multiply a unit by?
   - **A.** a thousandth
   - **B.** a hundredth
   - **C.** a thousand
   - **D.** a millionth
3. To turn millimetres into metres you multiply by (1 m / 1000 mm). Why doesn't that change the length?
   - **A.** The fraction equals one, so only the unit changes
   - **B.** It does change the length, by a factor of 1000
   - **C.** Metres are smaller than millimetres, so the number must shrink
   - **D.** Units don't matter as long as the number is right
4. A car's speed is 54 km/h. What is that in metres per second?
   - **A.** 3.2 m/s
   - **B.** 15 m/s
   - **C.** 900 m/s
   - **D.** 190 m/s
5. A book has 600 pages, and its block of pages is 31 mm thick. How thick is one sheet?
   - **A.** 0.052 mm
   - **B.** 0.026 mm
   - **C.** 19 mm
   - **D.** 0.10 mm
6. A rope 12.5 m long is cut into 3 equal pieces. A calculator shows 4.1666667. How long is each piece, to the figures the measurement allows?
   - **A.** 4.2 m
   - **B.** 4.1666667 m
   - **C.** 4.17 m
   - **D.** 4 m
7. The Moon is 384,400 km from the Earth. What is that in metres, in scientific notation?
   - **A.** 3.844 × 10¹¹ m
   - **B.** 384.4 m
   - **C.** 3.844 × 10⁸ m
   - **D.** 3.844 × 10⁷ m
8. Your estimate of a stack of books said about 10 m. A careful count later gives 14 m. Was the estimate good?
   - **A.** No: an estimate must be within 10 percent
   - **B.** Only if it used exact numbers
   - **C.** Yes: it was within a factor of ten, which is what an estimate is for
   - **D.** No: it missed by four metres

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* The SI base units, metre, kilogram and second, and the prefixes k, c, m and μ. *Review:* Nothing yet: today is new. *Do:* Find three things at home with a unit on the label. Write each amount in SI units.

**Day 2.** *New:* Converting by multiplying by a fraction equal to one. *Review:* The four prefixes, from memory. *Do:* Measure your height with a tape measure and write it in metres, centimetres and millimetres.

**Day 3.** *New:* Significant figures: keep the figures of the least precise measurement. *Review:* Convert 90 km/h to metres per second. *Do:* Measure the page block of a book on your shelf and count its pages. Work out one sheet's thickness, with honest figures.

**Day 4.** *New:* Scientific notation. *Review:* Why the calculator's long number is not the answer. *Do:* Write your sheet's thickness in metres in scientific notation. Then work out how many sheets would reach the Moon.

**Day 5.** *New:* Estimating to within a factor of ten. *Review:* Scientific notation: write 3.844 × 10⁸ m and 1.3 × 10⁻⁴ m again from memory. *Do:* Estimate how many litres of water you will drink this year. One figure only. Then do Your turn problem 5.

**Day 6.** *New:* Nothing new: practice. *Review:* Converting and figures. *Do:* Your turn problems 1 to 4, with the unit on every line.

**Day 7.** *New:* Read around this: the chapter on Huygens' units. *Review:* Check yourself, with the chapter closed. *Do:* Find a stack at home (coins, plates, CDs). Measure it, count it, and get the thickness of one.

## Answers

**With some help.**

> n = pages/2 = 280 ÷ 2 = 140
>
> t = T/n = 17 mm ÷ 140 = 0.12 mm
>
> t = 0.12 mm = 1.2 × 10⁻⁴ m

**Your turn.**

1. A ream counts sheets, not pages, so there is nothing to halve.

> t = T/n = 5.2 cm ÷ 500 = 0.10 mm

2.

> v = 90 km/h × 1000 m/km ÷ 3600 s/h = 25 m/s

3. Two figures, because 7.0 cm has two: the zero after the point was measured.

> t = H/n = 7.0 cm ÷ 40 = 1.8 mm

4. Every number here is exact, so you choose the figures.

> t = 365.25 days × 24 h/day × 60 min/h × 60 s/min = 3.16 × 10⁷ s

5.

> V = wy = 2 L/day × 80 years = 60,000 L

**Check yourself.**

1. **C.** A sheet is two pages, so there are 176 sheets, and 23 mm ÷ 176 = 0.13 mm. The tape measure gave two figures, so the answer keeps two.
2. **A.** Milli is a thousandth: 1 mm = 0.001 m. Mega (M) is a million, and micro (μ) is a millionth.
3. **A.** 1 m and 1000 mm are the same length, so the fraction is one. The number gets smaller because each metre holds a thousand millimetres.
4. **B.** v = 54 km/h × 1000 m/km ÷ 3600 s/h = 15 m/s.
5. **D.** t = T/n = 31 mm ÷ 300 = 0.10 mm.
6. **C.** The rope was measured to three figures. The 3 is an exact count, so it sets no limit. Three figures: 4.17 m.
7. **C.** r = 384,400 km = 3.844 × 10⁸ m.
8. **C.** An estimate is good when it lands within a factor of ten of the truth. It tells you the order of magnitude, which is often all a decision needs.

Next, in unit 2, the numbers start to move: a car pulling onto a highway, and how far it needs to get up to speed.
