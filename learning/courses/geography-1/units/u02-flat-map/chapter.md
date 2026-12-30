<!-- Made from learning/courses/geography-1/course.json by learning/courses/geography-1/tools/build.py. Do not edit. -->
# Unit 2 · The flat map

**After this unit you can:**

- Turn a length on a map into a length on the ground
- Say what a flat map has stretched, and by how much
- Choose a map that suits the question

**What this unit uses:** latitude and longitude, from unit 1; area: twice as wide and twice as tall is four times the area.

## The problem

On the map that hung in most classrooms, Greenland is about as big as Africa. In fact you could fit Greenland into Africa more than a dozen times.

Nobody made a mistake. The map is doing exactly what it was built to do. So what is it for, and what must you not ask it?

## The postcard: Nuuk, October

Ofelia flies to Nuuk, the capital of Greenland, at 64.2° north. There's a map on the screen in front of her for seven hours.

> *Teo, on the plane's map this island is a monster. Then I looked it up. Greenland is about 2.2 million square kilometers and Africa is about 30 million. Who draws these things? Anyway, I bought a proper hiking map. It says 1:50,000 in the corner, and it's the most honest thing I own.*

Two maps, and two different questions. Start with the honest one.

## The idea

**Scale.** A **scale** of 1 to 50,000 means that one of anything on the map is 50,000 of the same thing on the ground. One centimeter on paper is 50,000 centimeters outside, which is half a kilometer. A small second number, like 1:10,000, shows a small area in fine detail. A huge one, like 1:40,000,000, fits the world on a sheet. Many maps also print a little ruler, the scale bar. It's safer than the ratio, because when you zoom in or photocopy, the bar grows with the map and the ratio on the page becomes wrong.

**The flat map's problem.** Peel an orange and press the skin flat. You can't flatten a ball without stretching it or tearing it. On a hiking map you'd never notice, because a few kilometers of Earth are as good as flat. On a map of the world it can't be hidden. A recipe for moving the round Earth to a flat sheet is a **projection**, and each one chooses what to spoil. It can keep sizes right, or shapes, or distances from one point. It can't keep them all.

**The one you grew up with.** The **Mercator projection** keeps every small shape and every compass direction right, and pays with size. On the globe the lines of longitude close up toward the poles. On this map they run straight up, side by side. So everything far from the equator has been pulled wide. To keep shapes right, the map must then pull it just as tall. Greenland gets both.

![The Mercator map. Shapes are right, and Greenland looks about as large as Africa.](figures/02-f1.svg)

A sailor doesn't care how big Greenland is. He wants to draw a straight line, read off one compass direction and hold it. That's what this map was made for.

**The other bargain.** An **equal-area map** keeps every size right and lets the shapes go. Greenland comes out squashed, and correctly small.

![An equal-area map. Sizes are right: Greenland would fit into Africa more than thirteen times. Shapes near the poles are squashed.](figures/02-f2.svg)

**So ask first, then pick.** If the question is "how much", use a map that keeps areas true. If it's "which way do I turn", use one that keeps directions true. If it's "how far around the world", put a string on a globe.

## Worked example

First the hiking map, 1:50,000. A trail measures 6.4 cm.

```
on the ground = 6.4 × 50,000 = 320,000 cm
in meters = 320,000 ÷ 100 = 3,200 m
in kilometers = 3,200 ÷ 1,000 = 3.2 km
```

Now the monster. How much does the Mercator map blow up Nuuk? In unit 1 a degree of longitude shrank by the cosine of the latitude. The map refuses to shrink it, so it stretches by one divided by that cosine.

```
width, too big by = 1 ÷ cos(64.2°) = 2.3 times
```

The height is stretched the same, to keep the shapes right. To find the stretch in area, square it.

```
area, too big by = 2.3 × 2.3 = 5.3 times
```

That's Nuuk, in the south. The middle of Greenland is near 72° north.

```
width, too big by = 1 ÷ cos(72°) = 3.24 times
area, too big by = 3.24 × 3.24 = 10.5 times
```

And Quito, at the equator, isn't stretched at all. So a place ten times too large sits beside a place drawn true. The real sizes, in millions of square kilometers:

```
Greenlands in one Africa = 30.0 ÷ 2.2 = 13.6
```

The screen was not even close.

## Your turn

**With some help.** A map has the scale 1:25,000. Two villages are 8 cm apart on it.

- How many centimeters on the ground? Multiply 8 by 25,000.
- Divide by 100 for meters, then by 1,000 for kilometers.

**On your own.**

1. How many kilometers apart are the two villages?
2. On a 1:50,000 map, how many centimeters long is a 10 km walk?
3. The cosine of 60° is 0.5. How many times too wide is a place at 60° north on the Mercator map?
4. And how many times too large is its area?
5. A newspaper wants to show how much forest each country has lost. Which kind of map should it use, and why?

## Say it in your own words

Teo has the classroom map on his wall. Explain to him why Greenland looks as big as Africa on it, and why the map isn't simply wrong.

Three to five sentences, said to someone or written down. The points a good answer has are at the end of the chapter.

## Today

The map in your phone's browser is most likely Mercator's, or a close cousin. It isn't there to compare countries. It's there because you zoom in to a street corner, and on this map corners stay square wherever you are.

It also explains a puzzle of long flights. The shortest way over a ball looks curved on this flat map. Flights from Tokyo to Mexico City pass far up in the North Pacific, not straight across the page. The pilot isn't lost. The map is bent.

![Tokyo to Mexico City. The solid line is the shortest way over the globe. The dashed line only looks shorter.](figures/02-f3.svg)

So when a news map makes a northern country look like a giant, look for the word Mercator, or look at Greenland. If Greenland rivals Africa, don't judge size by that map.

## Where this comes from

- **[How are different map projections used?](https://www.usgs.gov/faqs/how-are-different-map-projections-used)** (US Geological Survey, read December 2026). On what a flat map can and can't do. “every flat map misrepresents the surface of the Earth in some way”
- **[Map Projections](https://pubs.usgs.gov/gip/70047422/report.pdf)** (US Geological Survey, read December 2026). On the Mercator map of the world. “the almost grotesque distortion that is obvious at high latitudes on a small-scale Mercator map of the world”
- **[Natural Earth](https://github.com/nvkelso/natural-earth-vector)** (Natural Earth, public domain, read December 2026). The areas of Greenland and Africa: worked out by code from these outlines, 2.19 and 30.0 million square kilometers. “All versions of Natural Earth raster + vector map data found on this website are in the public domain.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. On a map with the scale 1:100,000, a lake is 3 cm long. How long is the real lake?
   - **A.** 3 km
   - **B.** 30 km
   - **C.** 100 km
   - **D.** 300 m
2. Could better computers give us a flat world map with every size, shape and distance right?
   - **A.** No, because coastlines keep changing
   - **B.** No, a ball can't be flattened without stretching
   - **C.** Yes, but the file would be too large
   - **D.** Yes, once satellites have measured every coast
3. On a Mercator map of the world, which of these is drawn far larger than it should be?
   - **A.** Ecuador
   - **B.** Iceland
   - **C.** Kenya
   - **D.** Indonesia
4. A place is drawn 3 times too wide on the Mercator map. How many times too large is its area?
   - **A.** 3 times
   - **B.** 6 times
   - **C.** 9 times
   - **D.** 27 times
5. You want to compare how much of the world is desert with how much is rainforest. Which map do you need?
   - **A.** Any map, if it is large enough
   - **B.** One that keeps areas true
   - **C.** The one with the most place names
   - **D.** One that keeps compass directions true
6. You photocopy a map at half size and measure a road on the copy. What gives you its true length?
   - **A.** Neither of them
   - **B.** The ratio printed in the corner
   - **C.** Both, exactly as before
   - **D.** The scale bar

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Scale: one centimeter stands for how many? *Review:* Unit 1: which number comes first? *Do:* Find a paper map or a map app, and look for the scale bar.

**Day 2.** *New:* Why no flat map can be right. *Review:* 6.4 cm at 1:50,000 is how far? *Do:* Peel an orange in one piece and press it flat.

**Day 3.** *New:* What Mercator keeps, and what it spoils. *Review:* What are the three things a flat map can't keep all at once? *Do:* Look at Greenland and Africa in the two pictures.

**Day 4.** *New:* One over the cosine, then squared. *Review:* Which places are stretched most? *Do:* Work out the stretch where you live.

**Day 5.** *New:* Pick the map by the question. *Review:* Why did sailors want this map? *Do:* Look at the next map you meet in the news. What is it for?

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 5 of "Your turn". *Do:* Explain the big Greenland to someone.

**Day 7.** *New:* The bent flight path, in "Today". *Review:* Check yourself, with the chapter closed. *Do:* Stretch a string between two cities on a globe, if you can find one.

## Next

Ofelia lands in London and phones home. It's three in the afternoon. Teo is still at breakfast. Unit 3.

## Answers

**Your turn.**

1. 8 × 25,000 = 200,000 cm, which is 2 km.
2. 10 km is 1,000,000 cm, and 1,000,000 ÷ 50,000 = 20 cm.
3. 1 ÷ 0.5 = 2 times.
4. 2 × 2 = 4 times.
5. An equal-area map. The question is "how much", and on any other map the northern forests would look far larger than they are.

**In your own words.** A good answer has these points:

- The Earth is round, so any flat map of all of it must stretch something.
- This one keeps shapes and compass directions right, which is what a sailor needs.
- The price is size: the farther from the equator, the bigger things are drawn.
- Africa sits on the equator and is hardly stretched. Greenland is far north and is drawn about ten times too large.
- To compare sizes, use an equal-area map.

**Check yourself.**

1. **A.** 3 × 100,000 = 300,000 cm, which is 3 km.
2. **B.** It's a fact about balls and sheets, and no measurement gets around it.
3. **B.** Iceland is near 65° north. The others are on or near the equator.
4. **C.** The height is stretched as much as the width: 3 × 3 = 9.
5. **B.** "How much" is a question about area.
6. **D.** The bar shrinks with the map. The printed ratio doesn't know that you shrank it.
