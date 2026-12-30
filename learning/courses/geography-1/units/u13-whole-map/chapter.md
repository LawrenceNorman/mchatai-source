<!-- Made from learning/courses/geography-1/course.json by learning/courses/geography-1/tools/build.py. Do not edit. -->
# Unit 13 · A map that could fool you

**After this unit you can:**

- Question a colored map: what's counted, where the colors change, what big shapes do to your eye
- Color the same numbers two ways, and say what each one hides
- Read a whole place off its maps, with every tool in this book

**What this unit uses:** units 1 to 12; a count and a rate, from Learning Statistics (it's explained again here).

## The problem

Two maps of Mexico, made from the same census. On one, much of the north is dark. On the other the north is nearly white, and the darkest spot is a dot in the middle. Neither map contains a single wrong number.

This is the map you'll meet most in the news: areas colored by a number, for elections, diseases, incomes, crime. It has a name, **choropleth**, and it's the easiest map in the world to be fooled by.

## The postcard: Mexico City, September 15

> *Teo, last one! The whole city is in the square tonight, shouting "¡Viva!". This afternoon I leaned on the cathedral and thought it was me. It isn't: the building tilts. They've built a city of nine million on a lake. There's a map of the country in my hotel, very handsome, all the empty deserts in dark blue. It says "Population". Explain that to me when I get home. Tuesday!*

Here's the hotel's map, on the left. On the right, the same people, divided by the land they live on.

![Mexico in the 2020 census. Left: the number of people in each state. Right: people for each square kilometer.](figures/13-f1.svg)

## The idea

**How many, or how many for each.** The map on the left colors each state by its number of people. Chihuahua, in the north, looks weighty. It has 3.7 million people, on more land than the United Kingdom. The right-hand map asks a better question: how many people for each square kilometer? Now the north goes pale, and the middle of the country stands out.

A map of counts is mostly a map of where people live. Color any country by *number* of car crashes, of dentists, of people named Ana, and you'll get nearly the same picture. If you want to know where crashes are *likely*, you need crashes for each 100,000 people, or for each kilometer driven. So look for the words "for each" or "per". If they aren't there, be careful.

**Where the colors change.** Whoever makes the map decides where one color stops and the next begins. Those numbers are the **class breaks**. Here is the same density, with the same four colors, cut in two ways.

![The same density, cut in two ways. Left: four equal steps. Right: breaks where the states differ.](figures/13-f2.svg)

On the left the range was cut into four equal steps, which sounds fair. But one place, Mexico City, is so crowded that it takes the top step alone and leaves everyone else in the bottom one. "Nothing to see here," says the map. On the right the breaks were put where the states really differ. Neither one lies. Each decides what you'll notice.

**Big shapes shout.** Your eye counts the ink, not the people. A desert state with few people gets a hundred times more paper than the capital. In an election map, this makes the empty land look as if it had voted.

**Five questions.** Put them to any colored map. What is counted? For each what? Where do the colors change? How big are the shapes? Who made it, and when?

## Worked example

First, the two numbers for two states. In the 2020 census Chihuahua had 3,741,869 people on 247,413 square kilometers. Morelos, just south of the capital, had 1,971,520 on 4,879.

```
Chihuahua = 3,741,869 ÷ 247,413 = 15.1 people a square kilometer
Morelos = 1,971,520 ÷ 4,879 = 404 people a square kilometer
```

By count, Chihuahua is nearly twice Morelos. By density, Morelos is 27 times Chihuahua. Both are right. They answer different questions.

Now the equal steps. The lowest density is 11 and the highest, Mexico City, is 6,163.

```
one step = (6,163 − 11) ÷ 4 = 1,538
first break = 11 + 1,538 = 1,549
```

The second most crowded state has 760. So all 31 others fall below the first break, and get the same color.

And now a whole place, with every tool you have. Why does a cathedral tilt?

- **Latitude** (1, 4): 19.4° north, so in the tropics. The sun stands right overhead twice a year.
- **Height** (6): the airport is at 2,230 meters. That's why it's mild.
- **Plates** (7): on the west coast one plate dives under another. In 1985 a magnitude 8.0 broke there, 384 km away, and buildings fell in the capital.
- **Water** (8): the city sits in a high bowl that has no natural way out. The rain made a lake.
- **Site** (9): an island in that lake was easy to defend, and the city grew from there. The lake was drained. The soft clay stayed.
- **People** (10): 9.2 million inside the city's own borders, and more than twice that with its suburbs.
- **Water again** (11): the city pumps its groundwater, and the clay is squeezed like a sponge.

In the 1990s and 2000s, parts of the area sank by about 35 centimeters a year.

```
in ten years = 35 × 10 = 350 cm
```

Three and a half meters in ten years. And not evenly, so things lean. The soft lake bed also shakes harder than rock: that was problem 5 in unit 7. No single map explains a city, but twelve questions nearly do.

## Your turn

**With some help.** A map shows "hospitals by state", and the most crowded state is the darkest.

- What is counted? For each what?
- What would you divide by, to see where it's hard to find a hospital?

**On your own.**

1. State A has 900 hospitals and 18 million people. State B has 90 and 1.2 million. How many hospitals does A have for each million?
2. And B? Which state would be darker on a map of counts, and which on a map of rates?
3. Values run from 0 to 200, but all except one are under 40. A map uses four equal steps. Where is the first break?
4. What will that map look like?
5. The distance from Mexico City to Quito is 3,136 km. At 784 km an hour, how long is Ofelia's last flight?

## Say it in your own words

Find a colored map in the news, or use the hotel's. Explain what it shows, what it hides, and how you'd draw it differently.

Three to five sentences, said to someone or written down. The points a good answer has are at the end of the chapter.

## Today

The next colored map won't be long in coming. Try the five questions on it, then look for a second map of the same thing. Good newsrooms often print both: one with the land its true shape, and one with a dot or a square for each person, or each seat.

The satellite that measured Mexico City's sinking most recently found places going down by more than half an inch a month. The map was made from radar, twice over the same ground. Its colors are breaks, too. Somebody chose them.

## Where this comes from

- **[States of Mexico: population in the 2020 census, and area](https://en.wikipedia.org/wiki/List_of_Mexican_states_by_population)** (Wikipedia, from Mexico's census office (INEGI), read December 2026). People and area of the 32 states, from Mexico's 2020 census. The census office's own site refuses scripts, so I took its figures from this table; they add up to the official total.
- **[US-Indian Space Mission Maps Extreme Subsidence in Mexico City](https://www.jpl.nasa.gov/news/us-indian-space-mission-maps-extreme-subsidence-in-mexico-city/)** (NASA Jet Propulsion Laboratory, April 29, 2026). On the sinking city. “Extensive groundwater pumping, combined with the weight of urban development, has resulted in the compaction of the ancient lakebed beneath the city for more than a century.”
- **[1985 Michoacan, Mexico Earthquake](https://earthquake.usgs.gov/earthquakes/eventpage/usp0002jwe)** (US Geological Survey, September 19, 1985). The 1985 earthquake, from the US Geological Survey's catalog. I worked out the distance by code. “1985 Michoacan, Mexico Earthquake”
- **[Natural Earth](https://github.com/nvkelso/natural-earth-vector)** (Natural Earth, public domain, read December 2026). The outlines of the states. “Natural Earth is a public domain map dataset”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A map colors each state by its number of heart attacks, and big-city states are darkest. What does it mainly show?
   - **A.** Where the most people live
   - **B.** Where hearts are least healthy
   - **C.** Where the hospitals are worst
   - **D.** Where people are oldest
2. Values run from 20 to 100. A map uses four equal steps. How wide is one step?
   - **A.** 20
   - **B.** 25
   - **C.** 40
   - **D.** 80
3. Two maps use the same numbers and the same colors, yet look quite different. How can that be?
   - **A.** One of them is printed at a larger size
   - **B.** The colors change at different numbers
   - **C.** One has the north at the bottom
   - **D.** One of them must have a wrong number
4. On an election map, most of the land is one color, but the other side won. Why?
   - **A.** The colors were swapped by mistake
   - **B.** Land counts for more than people
   - **C.** The votes were counted wrongly
   - **D.** Large areas can hold few voters
5. A map is headed "Crime by district", with no other words. What do you ask first?
   - **A.** Is it a count, or for each person?
   - **B.** Why wasn't red used?
   - **C.** Which district is the largest?
   - **D.** Is the paper any good?
6. Why does Mexico City sink?
   - **A.** One plate is diving under it
   - **B.** The lake is rising again
   - **C.** Its buildings are too old
   - **D.** Water is pumped from the clay beneath it

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* A count or a rate? *Review:* Unit 12: what do 200 nautical miles bring? *Do:* Find a colored map, and look for the words "for each" or "per".

**Day 2.** *New:* Where the colors change. *Review:* Why is Chihuahua dark on one map and pale on the other? *Do:* Read the key of a weather map. Where are its breaks?

**Day 3.** *New:* Big shapes shout. *Review:* What did the four equal steps hide? *Do:* On your country's map, which big area holds few people?

**Day 4.** *New:* Five questions. *Review:* Which question comes first? *Do:* Put all five to one map from this week's news.

**Day 5.** *New:* A whole place. *Review:* Why does the cathedral tilt? *Do:* Take your own town through the seven points.

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 5 of "Your turn". *Do:* Explain the hotel's map to someone.

**Day 7.** *New:* Ofelia comes home. *Review:* Check yourself, with the chapter closed. *Do:* Pick a place you've never thought about, and find its two numbers.

## Next

Ofelia lands in Quito on September 22. The numbers on her phone read −0.2, −78.5. She has covered about 60,700 kilometers, one and a half times the way around the equator. By her own count of mornings, the sun came up once more for her than for Teo. By the calendar, they both lived one year.

She has thirteen postcards' worth of questions, and so do you. Pick a place you've never thought about. Find its two numbers. Then go through the list: the sun, the wind, the height, the rock, the water, the people, the lines. You'll be surprised how much of it you already know.

If you're going to Mexico City yourself, your *Spanish Out Loud* begins there.

## Answers

**Your turn.**

1. 900 ÷ 18 = 50 for each million.
2. 90 ÷ 1.2 = 75 for each million. A is darker by count. B is darker by rate, so a hospital is easier to find in B.
3. 200 ÷ 4 = 50.
4. Every place but one gets the palest color. It will look as if nothing were going on.
5. 3,136 ÷ 784 = 4 hours.

**In your own words.** A good answer has these points:

- Say what is counted, and whether it's a count or a rate.
- Say what you'd divide by, and why.
- Look at where the colors change, and at what falls into the same color.
- Say which big, empty shapes catch the eye.
- Say who made it and when.
- End with the question that the map can really answer.

**Check yourself.**

1. **A.** More people means more of nearly everything. Divide by the people first.
2. **A.** (100 − 20) ÷ 4 = 20.
3. **B.** The mapmaker picks the breaks.
4. **D.** Your eye adds up the land. The count adds up the people.
5. **A.** Without "for each", it may only show where people live.
6. **D.** The clay of the old lake is squeezed as its water is taken out.
