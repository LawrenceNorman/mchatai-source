<!-- Made from learning/courses/geography-1/course.json by learning/courses/geography-1/tools/build.py. Do not edit. -->
# Unit 9 · Why cities are where they are

**After this unit you can:**

- Explain a city by its site and its situation
- Measure what a route is worth, in kilometers and days
- Ask what counts as "the city" before comparing sizes

**What this unit uses:** distance, speed and time, from unit 5; a delta, from unit 8; percent.

## The problem

Singapore has no oil, no gold, almost no farmland, and not enough water of its own. By every rule for picking a place to live, it should be a fishing village. It's one of the busiest ports in the world.

So what does a place need, to become a city?

## The postcard: Singapore, July

Singapore lies 1.3° north of the equator, at the tip of the Malay Peninsula.

> *Teo, I counted ships from the beach and gave up at sixty. They wait in rows, like taxis. I asked an old man fishing what they were all doing here. He didn't look up. "Going somewhere else," he said.*

That's the whole answer, if you turn it over. In 2024 the port handled 41.1 million containers, counted in twenty-foot boxes. The whole world handled 913.3 million. The country has about 6.1 million people, on 724 square kilometers of land.

![The way between Europe and East Asia runs through the Strait of Malacca. Singapore stands at its narrow end.](figures/09-f1.svg)

## The idea

**Two questions for any city.** The first is about the spot. The **site** is the ground itself: water, shelter, a hill, a harbor. London began where the Thames could still be bridged, and ships could still reach it. Cairo has the river, just before it splits into its delta. Quito has a high valley with mild air. Singapore has deep, sheltered water.

Plenty of places have that, though. The second question matters more. The **situation** is what the place lies between. Look at the map. Ships between Europe or India and China or Japan want to get around Asia. The way is blocked by a wall of islands a few thousand kilometers long. There's a gap: the **Strait** of Malacca. It narrows as you go in, and at the narrow end stands Singapore.

A narrow place that a great deal of traffic must pass is a **choke point**. Whoever sits there can sell the passing ships fuel, food, repairs and a place to swap cargo. Other such spots are Suez, Panama and Istanbul. On land it's a mountain pass, a bridge, or a crossing of two railroads. Nairobi started as a railroad camp.

**What a route is worth.** A short cut pays in days, on every trip, for every ship. That's why a canal through a desert can be worth more than a gold mine.

**Then the city feeds itself.** Ships bring work, and work brings people. People need bakers, teachers and lawyers, and they bring more work. After a while people come because people are there. That's why cities outlive their first reason. London's docks have moved down the river, and London is still there. So a city's place is explained by its beginnings, and its size by everything since.

**What counts as the city?** One list says that Tokyo is the largest city in the world, and another says Jakarta. Both are honest. One uses the edge that the country itself draws. The other follows the built-up ground from space, with the same rule everywhere. Before you compare two cities, ask where each one was cut off.

## Worked example

What is Singapore's share of the world's containers, and of its people? The world has about 8,216 million.

```
containers = 41.1 ÷ 913.3 = 4.5%
people = 6.1 ÷ 8,216 = 0.07%
```

That's about sixty times its share of the people. The place is doing the work.

Now the short cut. I drew two lines on a chart from Rotterdam to Singapore and measured them by code. Through the Suez Canal it's 15,300 km. Around the south of Africa it's 21,800 km.

![Rotterdam to Singapore: 15,300 km through Suez (solid), 21,800 km around Africa (dashed).](figures/09-f2.svg)

```
extra = 21,800 − 15,300 = 6,500 km
longer by = 6,500 ÷ 15,300 = 42%
```

A container ship makes about 30 km an hour, day and night.

```
by Suez, days = 15,300 ÷ 30 ÷ 24 = 21
around Africa, days = 21,800 ÷ 30 ÷ 24 = 30
```

Nine days more. For a ship, that's fuel and wages. For a factory, it's parts that aren't there. And notice something else: *both* lines end in the same strait. Whatever happens at Suez, the ships still come past Singapore.

## Your turn

**With some help.** A river has no bridge for 90 km. A town with a ferry lies in the middle.

- What does the town lie between?
- What will happen to it when a bridge is built 40 km away?

**On your own.**

1. A tunnel cuts a trip through the mountains from 180 km to 60 km. Trucks go 60 km an hour. How many hours does each truck save?
2. If 2,000 trucks a day use it, how many hours are saved each day?
3. A ship at 30 km an hour goes 6,500 km farther. How many days is that, to the nearest whole day?
4. Think of Cairo. Name one thing about its site and one about its situation.
5. A magazine writes, "City A has 9 million people and City B has 22 million, so B is more than twice as large." What do you ask first?

## Say it in your own words

Explain to someone who has never seen a map of it why Singapore became a great port.

Three to five sentences, said to someone or written down. The points a good answer has are at the end of the chapter.

## Today

When a choke point closes, the whole world feels it. If ships can't use the Red Sea, they go around Africa: you've just worked out that it's nine days more. Then prices rise in shops that have never heard of Suez. When a headline names a strait or a canal, look at a map and ask what has to pass there, and what the next best way is.

Most of us now live in places like these. By the United Nations' count, cities hold 45 percent of the world's people, and towns another 36.

## Where this comes from

- **[World Bank Open Data](https://data.worldbank.org/)** (World Bank, read December 2026). Containers in 2024, and people in 2025.
- **[World Urbanization Prospects 2025: Summary of Results](https://population.un.org/wup/)** (United Nations Population Division, November 2025). The United Nations' list with one rule for every country. “Jakarta (Indonesia) is the world’s most populous city, with nearly 42 million inhabitants in 2025”
- **[Natural Earth](https://github.com/nvkelso/natural-earth-vector)** (Natural Earth, public domain, read December 2026). The coastlines I measured the two routes along. “Natural Earth is a public domain map dataset”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Which of these is about a city's site, not its situation?
   - **A.** A deep, sheltered harbor
   - **B.** It lies halfway between two rich countries
   - **C.** It is a day's sail from the canal
   - **D.** Two highways cross near it
2. Many coasts have deep harbors. Why did Singapore's become one of the busiest?
   - **A.** It has more people than its neighbors
   - **B.** It has large oil fields of its own
   - **C.** Its harbor is the deepest in the world
   - **D.** Ships between two oceans must pass it
3. A canal saves a ship 3,600 km. At 30 km an hour, how many days is that?
   - **A.** 3 days
   - **B.** 5 days
   - **C.** 12 days
   - **D.** 120 days
4. A port city loses its docks, but it keeps growing. Why?
   - **A.** The docks must be coming back soon
   - **B.** Its people and firms draw more of both
   - **C.** A city can't shrink once it's large
   - **D.** People don't notice that the port has gone
5. Two lists disagree about the largest city in the world. What's the likeliest reason?
   - **A.** The city moved between the two counts
   - **B.** One of them counts only the people who have jobs
   - **C.** They draw the edge of the city differently
   - **D.** One of them has been faked
6. What is a choke point?
   - **A.** A harbor that has filled up with mud
   - **B.** A city with too many cars
   - **C.** A narrow place that much traffic must pass
   - **D.** The deepest part of a strait

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Site: what the ground offers. *Review:* Unit 8: where is a watershed's edge? *Do:* What was the first reason for your own town?

**Day 2.** *New:* Situation: what it lies between. *Review:* What is Singapore's site? *Do:* Find three cities at a narrow place on a map.

**Day 3.** *New:* What a short cut is worth. *Review:* What lies on each side of the Strait of Malacca? *Do:* Time two ways of getting somewhere. What's the shorter one worth to you?

**Day 4.** *New:* Cities feed themselves. *Review:* How many days longer is it around Africa? *Do:* Name a business near you that lives off another one.

**Day 5.** *New:* Where was the city cut off? *Review:* Why did London outlive its docks? *Do:* Look up your nearest big city's population twice, in two places.

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 5 of "Your turn". *Do:* Explain Singapore to someone without showing the map.

**Day 7.** *New:* Choke points in the news, in "Today". *Review:* Check yourself, with the chapter closed. *Do:* Look at one thing you own from Asia. Which way did it come?

## Next

In 2000 Tokyo stood at the top of the United Nations' list. It's now third, and it's expected to shrink. Why would a city like that lose people? Unit 10.

## Answers

**Your turn.**

1. 180 − 60 = 120 km less, and 120 ÷ 60 = 2 hours.
2. 2,000 × 2 = 4,000 hours, every day.
3. 6,500 ÷ 30 ÷ 24 = 9 days.
4. Site: a great river with good soil beside it, and firm ground just before the delta. Situation: between the valley of the Nile and the sea, and on the land road between Africa and Asia.
5. Where was each one cut off? One figure may stop at the city's legal border and the other may count every suburb.

**In your own words.** A good answer has these points:

- The ground gives it a deep, sheltered harbor, but many places have that.
- What matters is what it lies between: Europe and India on one side, China and Japan on the other.
- A long wall of islands blocks the way, and the main gap runs past Singapore.
- Ships that have to pass can also stop, for fuel, repairs, or to swap cargo.
- The work brought people, and people brought more work.

**Check yourself.**

1. **A.** The harbor is on the spot. The rest are about what lies around it.
2. **D.** The harbor is needed, but the passing trade is the reason.
3. **B.** 3,600 ÷ 30 = 120 hours, which is 5 days.
4. **B.** The first reason is gone. The people are the new reason.
5. **C.** The number depends on where you stop counting.
6. **C.** Malacca, Suez and Panama are examples.
