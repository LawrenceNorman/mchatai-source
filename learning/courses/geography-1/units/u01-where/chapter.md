<!-- Made from learning/courses/geography-1/course.json by learning/courses/geography-1/tools/build.py. Do not edit. -->
# Unit 1 · Where on Earth

**After this unit you can:**

- Give any place on Earth as two numbers, and find a place from its two numbers
- Turn degrees into kilometers, north to south and east to west
- Spot the mistakes that put a pin in the wrong ocean

**What this unit uses:** angles, and 360 degrees in a circle.

## The problem

Someone asks where you are. You say "near the station", and it works, because they know the station. Now say where Quito is to someone who has never heard of it, or of Ecuador, or of anything near it.

You can. It takes two numbers.

## The postcard: Quito, late September

Ofelia Brandt lives in Quito, the capital of Ecuador. She has given herself one year to go around the world, always eastward, until she's home again. Her nephew Teo stays behind. He gets a postcard from every stop. The first one she posts before she has even left town.

> *Teo, this is where I start: 0.2° south, 78.5° west. Half an hour north of here there's a painted line, and tourists stand with a foot in each half of the world. Keep these two numbers. When I'm back at them, I've gone around.*

![The equator and the prime meridian cross in the sea off West Africa. Quito is almost on the first and 78.5° west of the second.](figures/01-f1.svg)

## The idea

**How far north or south.** Picture the Earth cut in half, midway between the poles. The cut is the **equator**. **Latitude** says how far north or south of the equator you are, in degrees. The equator is 0°. The North Pole is 90° north and the South Pole is 90° south. No place has a bigger number than that. Quito, at 0.2° south, is almost on the line.

**How far east or west.** Here nature gives you no starting line. The Earth spins, so no place on the way around is special. People had to pick one, and in 1884 they picked an observatory in London. **Longitude** says how far east or west you are of a line that runs from pole to pole through Greenwich, in London. That line is the **prime meridian**, 0°. You count up to 180° each way, and the two counts meet on the far side of the world, in the Pacific. Quito is 78.5° west.

Latitude first, longitude second. Every place on Earth has one such pair, and no two places share one.

**From degrees to kilometers.** One degree of latitude is about 111 kilometers, everywhere. So a latitude tells you at once how far you are from the equator: multiply by 111.

Longitude is different. The lines of longitude meet at the poles, so the gap between them closes as you go. At the equator a degree of longitude is also about 111 kilometers. At Tromsø, far up in Norway, it's 39. At the pole it's nothing at all: you can walk through every longitude in a few steps.

**How a pin goes wrong.** Many map apps write south and west with a minus sign, so Quito is −0.2, −78.5. Swap the two numbers, or lose a minus sign, and you're in another country. Or in the sea.

## Worked example

How far is Ofelia from the painted line? Quito is 0.2° from the equator.

```
to the equator = 0.2° × 111 = 22.2 km
```

About half an hour by car, as she said. Now somewhere further off. Cairo is at 30.1° north.

```
Cairo to the equator = 30.1° × 111 = 3,341 km
```

And right around the world, over both poles:

```
once around = 360° × 111 = 39,960 km
```

For east and west, the shrinking has a rule: multiply 111 by the cosine of the latitude. Any phone calculator has the button, set to degrees. (If cosine is new to you, read the four results and move on.) Tromsø is at 69.6° north.

```
one degree at Quito = 111 × cos(0.2°) = 111 km
one degree at Cairo = 111 × cos(30.1°) = 96 km
one degree at London = 111 × cos(51.5°) = 69 km
one degree at Tromsø = 111 × cos(69.6°) = 39 km
```

Last, an older way to write it. On paper maps a degree is cut into 60 minutes, written with a little mark: 78° 30′. That's half a degree.

```
in degrees, 30 minutes = 30 ÷ 60 = 0.5
```

So 78° 30′ west and 78.5° west are the same line.

## Your turn

**With some help.** Nairobi, in Kenya, is at 1.3° south, 36.8° east.

- Which side of the equator is it on? The word "south" tells you.
- How far from the equator, in degrees? In kilometers? Multiply by 111.
- Is it east or west of London?

**On your own.**

1. How far is Nairobi from the equator, in kilometers?
2. Oslo is at 60° north. Work out one degree of longitude there. The cosine of 60° is 0.5.
3. Write 36° 15′ as a plain number of degrees.
4. London is at 51.5° north and Nairobi at 1.3° south. How many degrees of latitude lie between them?
5. Someone types Quito into a map as 0.2, 78.5, with no minus signs. Which quarter of the world does the pin land in?

## Say it in your own words

Teo asks why the equator couldn't be somewhere else, but the zero line for east and west could. Explain it to him.

Three to five sentences, said to someone or written down. The points a good answer has are at the end of the chapter.

## Today

Your phone works out this same pair from satellites. When you share your location, two numbers are what you send. Ambulance crews, farmers, pilots and parcel drivers all live by them.

More decimals mean a finer pin. The fifth decimal of a degree is about a meter:

```
one step in the fifth decimal = 0.00001 × 111,000 = 1.11 m
```

So a news map that gives a place to eight decimals isn't more exact. It's copying whatever the software printed.

Try it now. In most map apps you can press and hold on your own house, and the pair appears.

## Where this comes from

- **[What is latitude?](https://oceanservice.noaa.gov/facts/latitude.html)** (National Ocean Service, NOAA, read December 2026). What latitude measures. “Each degree of latitude covers about 111 kilometers on the Earth’s surface.”
- **[What is longitude?](https://oceanservice.noaa.gov/facts/longitude.html)** (National Ocean Service, NOAA, read December 2026). On the choice of Greenwich. “the prime meridian is an arbitrary line”
- **[Natural Earth](https://github.com/nvkelso/natural-earth-vector)** (Natural Earth, public domain, read December 2026). Where the latitude and longitude of every stop in this book come from. “Natural Earth is a public domain map dataset”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A town is at latitude 0°. What do you know about it?
   - **A.** It is at sea level
   - **B.** It is on the equator
   - **C.** It is on the line through Greenwich
   - **D.** It is at the North Pole
2. Why is the zero line of longitude in London?
   - **A.** People agreed to put it there
   - **B.** London is the center of the land on Earth
   - **C.** It is the shortest line between the poles
   - **D.** The Earth's spin starts there
3. A ship sails due north from latitude 10° to latitude 14°. About how far is that?
   - **A.** 44 km
   - **B.** 111 km
   - **C.** 444 km
   - **D.** 1,554 km
4. Two towns are one degree of longitude apart. Where would the walk between them be shortest?
   - **A.** On the equator, because the lines are closest there
   - **B.** It is the same everywhere
   - **C.** Near a pole
   - **D.** At Greenwich
5. A friend in Brazil shares 23° south, 46° west, but the pin shows up in the Middle East. What went wrong?
   - **A.** The map was out of date
   - **B.** Both minus signs were lost
   - **C.** The numbers had too few decimals
   - **D.** The satellite was pointing the wrong way
6. What is the largest latitude a place can have?
   - **A.** 180°
   - **B.** 100°
   - **C.** 90°
   - **D.** 360°

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Latitude: how far from the equator. *Review:* Which half of the world do you live in, north or south? *Do:* Look up your own latitude and longitude on a map app.

**Day 2.** *New:* Longitude: how far from Greenwich. *Review:* What is at 0°, and what is at 90°? *Do:* Say your pair out loud, latitude first.

**Day 3.** *New:* One degree of latitude is 111 kilometers. *Review:* Why was Greenwich a choice? *Do:* Work out how far you live from the equator.

**Day 4.** *New:* Why a degree of longitude shrinks. *Review:* How many kilometers around the world, over the poles? *Do:* Find a globe or a ball, and trace two lines up to the top.

**Day 5.** *New:* How a pin goes wrong. *Review:* 111 times what, at Oslo? *Do:* Type your own pair with the numbers swapped. Where are you now?

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 5 of "Your turn". *Do:* Explain to someone why one zero is given and the other was chosen.

**Day 7.** *New:* Your phone and the fifth decimal, in "Today". *Review:* Check yourself, with the chapter closed. *Do:* Send someone a place as two numbers, and let them find it.

## Next

You can now find any place on a globe. Ofelia doesn't have a globe on the plane. She has a flat map on the seat back, and it's lying to her. Unit 2.

## Answers

**Your turn.**

1. 1.3 × 111 = 144 km.
2. 111 × 0.5 = 55.5 km, half as wide as at the equator.
3. 15 ÷ 60 = 0.25, so 36.25°.
4. They're on opposite sides of the equator, so you add: 51.5 + 1.3 = 52.8°.
5. North and east. No minus signs means north of the equator and east of London, so the pin is in the Indian Ocean, below India.

**In your own words.** A good answer has these points:

- Latitude counts from the equator, which is halfway between two real places: the poles the Earth spins around.
- Going around, no place is special, because every place gets carried past the same sky.
- So the zero for longitude had to be chosen, and people chose Greenwich in 1884.
- Any other line would have worked just as well. Everyone's numbers would only be shifted.

**Check yourself.**

1. **B.** Latitude 0° is the equator, wherever you are along it.
2. **A.** Every line from pole to pole is alike. One was chosen, in 1884.
3. **C.** 4 degrees × 111 = 444 km.
4. **C.** The lines of longitude close up toward the poles.
5. **B.** 23 and 46 without signs mean north and east, which is Saudi Arabia.
6. **C.** The poles are at 90°, north and south.
