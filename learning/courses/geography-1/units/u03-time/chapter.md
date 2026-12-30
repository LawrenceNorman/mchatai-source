<!-- Made from learning/courses/geography-1/course.json by learning/courses/geography-1/tools/build.py. Do not edit. -->
# Unit 3 · What time is it there?

**After this unit you can:**

- Work out the local time anywhere, and which day it is
- Say why clocks differ, and why the zones aren't tidy
- Say what happens at the date line

**What this unit uses:** longitude, from unit 1; adding and subtracting on a clock.

## The problem

A friend abroad says, "Call me at eight." Eight whose time? And is it still today there?

People miss flights and wake their grandmothers over this. The fix is one habit, and it works for any two places on Earth.

## The postcard: London, November

Ofelia is at Greenwich, astride the brass line from unit 1.

> *Teo, it's three in the afternoon and the sun is already low. You're only having your morning coffee. I called you from Nuuk and got it wrong and woke you, sorry. This time I worked it out first. Tell me what time it is for you, and tell me how you know.*

London's clock in November reads 3:00 pm. Quito's number is −5. Let's see what that means.

## The idea

**The Earth is the clock.** The Earth turns once in 24 hours, toward the east. That's 360 degrees in 24 hours. The Earth turns through 15 degrees of longitude every hour. So the sun reaches a place in the east first. When it's noon in London, it has been noon in Cairo already, and Quito is still waiting for it. East is later on the clock. West is earlier.

![Noon in London, by the sun alone. Each 15° east is an hour later, and each 15° west an hour earlier.](figures/03-f1.svg)

**One time for everyone.** The whole world shares one reference clock, called **UTC**. It ticks the time of the line through Greenwich and never changes for summer. Each place then says how far its own clocks are from it: Quito is UTC−5, Tokyo is UTC+9.

**The habit.** Go through UTC: undo the first place's number, then add the second's. Two small steps, never one clever one.

**Zones are decisions.** If the sun alone decided, every town would have its own time, and once they did. Trains put an end to that. A **time zone** is a decision by a government. Nepal keeps UTC+5:45. China, which is wide enough for several zones, uses one. Some countries move their clocks in summer and some don't, so the gap between two cities can change during the year. That's why you check the date as well as the city.

**Where the day changes.** Count east from London and you gain hours: +1, +2, on to +12. Count west and you lose them, down to −12. The two counts meet in the Pacific, 24 hours apart. The clocks agree there, but the calendars differ by a day. That's the **international date line**. Cross it going east and you go back a day. Cross it going west and you skip one.

Ofelia is going east all year. Every zone she enters makes her day an hour shorter. By the time she has gone around, she'll have lost 24 hours in small change. At the date line she gets them back in one piece.

## Worked example

The phone call. London in November is on UTC exactly, so there's nothing to undo.

```
Quito = 3:00 pm − 5 h = 10:00 am
```

Ten in the morning. Coffee. Now from Quito to Kathmandu, when Teo's clock says 7:00 am. First undo Quito's −5 by adding 5.

```
UTC = 7:00 am + 5 h = 12:00 pm
Kathmandu = 12:00 pm + 5 h 45 min = 5:45 pm
```

And Tokyo, when it's 8:00 pm for Teo:

```
UTC = 8:00 pm + 5 h = 1:00 am
Tokyo = 1:00 am + 9 h = 10:00 am
```

We passed midnight in the first step, so in Tokyo it's 10:00 am *tomorrow*. Always say the day out loud.

A flight. Suppose one leaves London at 10:00 am and takes 11 h 30 min to Quito. Do the whole flight in one city's time, and change the clock once, at the end.

```
lands, London time = 10:00 am + 11 h 30 min = 9:30 pm
lands, Quito time = 9:30 pm − 5 h = 4:30 pm
```

Does the sun agree with Quito's number? Quito is at 78.5° west.

```
hours behind Greenwich = 78.5° ÷ 15 = 5.2
```

The government chose 5. The sun says 5.2. Close.

## Your turn

**With some help.** It's 9:00 am in Tokyo, which is UTC+9. What time is it in London in winter, on UTC?

- Tokyo is ahead. Undo +9 by subtracting 9 hours.
- Did you pass midnight? Then name the day.

**On your own.**

1. It's 6:00 pm in London, on UTC. What time is it in Kathmandu, UTC+5:45?
2. It's 9:00 am on Monday in Tokyo, UTC+9. What time is it in Quito, UTC−5, and on which day?
3. A flight leaves Quito at 8:00 am and takes 7 h 30 min to New York, which is also UTC−5 that day. When does it land?
4. Dhaka is at 90° east. By the sun alone, how many hours ahead of Greenwich is it?
5. A video call is set for "noon UTC". What time is that for someone at UTC−8?

## Say it in your own words

Teo says that Ofelia will come home a day younger, because she kept losing hours. Explain to him what really happens.

Three to five sentences, said to someone or written down. The points a good answer has are at the end of the chapter.

## Today

Every phone, bank and airline server keeps UTC inside and changes it to local time only when it shows it to you. It's your habit from this unit, done by a machine.

Most mix-ups happen in the weeks when one country has moved its clocks and another hasn't. So for a meeting across borders, write the time, the city and the date, or write UTC.

And when a headline says that something happened "on Tuesday night", ask where. A storm that hits Japan on Wednesday morning is Tuesday's news in Quito.

## Read around this

**Hear the story.** *The Battle of Midway*, chapter 5, "The Pursuit". The ships' clocks and the admiral's clock were in different zones, and the book has to say each time whose clock it is reading:

> “By Nimitz's clock, which ran on a different time zone from the ships', torpedo wakes were seen at 1335.”

Listen for the times. A battle report without a zone is a puzzle.

## Where this comes from

- **[What is the International Date Line?](https://oceanservice.noaa.gov/facts/international-date-line.html)** (National Ocean Service, NOAA, read December 2026). On the line in the Pacific. “Cross to the west and it’s one day later; cross back and you’ve “gone back in time."”
- **[Time zone database: Asia](https://data.iana.org/time-zones/tzdb/asia)** (Internet Assigned Numbers Authority, read December 2026). The offsets in this book are read from this table, which phones and servers use too.
- **The Battle of Midway, chapter 5** (audiobook in your Library, 2026). Chapter 5 of the audiobook, in your Library. “By Nimitz's clock, which ran on a different time zone from the ships', torpedo wakes were seen at 1335.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Why does the sun rise in Dhaka before it rises in London?
   - **A.** London's clocks are set later on purpose
   - **B.** Dhaka is closer to the equator
   - **C.** Dhaka is closer to the sun
   - **D.** The Earth turns toward the east
2. It's 2:00 pm in a city on UTC+3. What time is it in a city on UTC−4?
   - **A.** 7:00 am
   - **B.** 10:00 am
   - **C.** 3:00 pm
   - **D.** 9:00 pm
3. Why do time zones have crooked edges on a map?
   - **A.** Governments choose which clock to keep
   - **B.** Mountains hold back the sunrise
   - **C.** The maps have been drawn badly
   - **D.** The sun moves unevenly over land
4. A flight leaves at 9:00 pm and lasts 8 h. It lands in a city 3 hours ahead. What does the clock say there?
   - **A.** 5:00 am
   - **B.** 2:00 am
   - **C.** 8:00 pm
   - **D.** 8:00 am
5. A ship crosses the international date line going east, on a Friday. What day is it on the other side?
   - **A.** Sunday
   - **B.** Still Friday, with a new hour
   - **C.** Thursday
   - **D.** Saturday
6. Two towns are 45° of longitude apart. How many hours apart are they, by the sun?
   - **A.** 3 hours
   - **B.** 4.5 hours
   - **C.** 15 hours
   - **D.** 45 hours

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Fifteen degrees an hour, and east is later. *Review:* Unit 2: what does Mercator spoil? *Do:* Find your own UTC number, for today.

**Day 2.** *New:* Go through UTC. *Review:* Is Cairo's noon before or after London's? *Do:* Work out the time in Tokyo right now.

**Day 3.** *New:* Zones are decisions. *Review:* It's 3:00 pm in London in winter. In Quito? *Do:* Ask someone abroad what time it is, after you've worked it out.

**Day 4.** *New:* Landing time: change the clock once. *Review:* Why do you check the date as well as the city? *Do:* Take a flight from a timetable and work out its length.

**Day 5.** *New:* The date line. *Review:* What day is it tomorrow in Tokyo, at 8:00 pm in Quito? *Do:* Walk around a table counting hours, and see where you need a line.

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 5 of "Your turn". *Do:* Explain Ofelia's lost hours to someone.

**Day 7.** *New:* "Whose Tuesday?", in "Today". *Review:* Check yourself, with the chapter closed. *Do:* Hear chapter 5 of *The Battle of Midway*, and listen for the clocks.

## Next

By four in the afternoon it was getting dark in London. Farther north, it doesn't come up at all. Ofelia wants to see that. Unit 4.

## Answers

**Your turn.**

1. 6:00 pm + 5 h 45 min = 11:45 pm.
2. 9:00 am − 9 h = 12:00 am UTC, midnight as Monday begins. Then − 5 h = 7:00 pm, on Sunday.
3. The two clocks agree, so just add: 3:30 pm.
4. 90 ÷ 15 = 6 hours.
5. 12:00 pm − 8 h = 4:00 am. Perhaps suggest another time.

**In your own words.** A good answer has these points:

- Going east, she moves her watch ahead at every zone, so each of those days is shorter than 24 hours.
- All the way around that adds up to 24 hours.
- At the date line in the Pacific she goes back one day on the calendar, which gives the 24 hours back.
- So her calendar and Teo's agree when she gets home. She has seen one more sunrise than he has.
- Her body has lived through exactly as many hours as his.

**Check yourself.**

1. **D.** The turning Earth carries the eastern place into the light first.
2. **A.** 2:00 pm − 3 h = 11:00 am UTC, and − 4 h = 7:00 am.
3. **A.** The sun gives straight lines. People draw the zones.
4. **D.** 9:00 pm + 8 h = 5:00 am, and 3 hours more is 8:00 am.
5. **C.** Going east, you go back a day.
6. **A.** 45 ÷ 15 = 3.
