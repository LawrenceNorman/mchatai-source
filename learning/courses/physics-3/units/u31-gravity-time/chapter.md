<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 31 · Gravity and time

*After this unit you can say why gravity can't be told apart from acceleration, work out how much faster a higher clock runs, gh/c², and add up the two effects that GPS satellites correct every day.*

**From maths you'll use:** apparent weight in a lift, from unit 6; Newton's gravity and orbits, from unit 11; the slowing of moving clocks, from unit 28.

## The problem

In unit 28 you worked out that a GPS satellite's clock, moving at its orbital speed, falls behind clocks on the ground by about seven millionths of a second a day. But that's not what the engineers who built GPS have to correct. The satellites' clocks actually run fast, by much more than seven millionths of a second a day. Something is speeding them up, and it is something the satellites have and we don't: height.

## Predict first

Two identical, perfect clocks: one on the ground floor of a tall building, one at the top. Over a year, which runs faster?

- **A.** The one at the top, by a tiny amount
- **B.** Neither: height has nothing to do with how fast time passes
- **C.** The one on the ground floor, because gravity is stronger there
- **D.** The one at the top runs slower, being further from the Earth

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## A falling lift

In unit 6 you met apparent weight. In a lift speeding up on its way up, you press harder on the floor and feel heavier. If the cable snapped and the lift fell freely, you, the lift and everything in it would fall together, and you'd float, weightless, as astronauts do in orbit. Einstein later called this his happiest thought: someone falling freely doesn't feel their own weight.

Turn it round. Put the lift in empty space, far from any planet, and have a rocket push it so that it speeds up at 9.81 m/s² every second. You stand on the floor, pressed down as on Earth. Drop a ball and it falls to the floor at 9.81 m/s². No experiment inside a closed room can tell the pull of gravity from a steady speeding up. That is the equivalence principle, and Einstein built a new theory of gravity on it, called general relativity.

## Light climbing out of gravity

Now put a clock on the floor of the speeding-up rocket, sending a flash of light up to the ceiling each tick. Each flash takes time to climb the height h, about h/c. By the time it arrives, the ceiling is moving faster than the floor was when the flash set off, by g × h/c. So each flash has a little further to go than the one before, and the flashes arrive spread out, by that extra speed as a fraction of c:

(gh/c)/c = gh/c²

At the ceiling, the floor's clock seems to run slow by that fraction. It isn't an illusion: send flashes down from the ceiling and the floor finds the ceiling's clock running fast. And by the equivalence principle, what is true in the rocket is true in gravity. A clock a height h above another runs faster by the fraction gh/c². The common wrong idea is that time passes at the same rate everywhere.

### Worked example: a tower, and a lifetime on the top floor

Pound and Rebka's tower was 22.5 m tall. The clock at the top runs faster by

> f = gh/c² = 9.81 m/s² × 22.5 m ÷ (2.998 × 10⁸ m/s)² = 2.46 × 10⁻¹⁵

Live 100 m higher than a friend for 80 years, and your clocks pull ahead by

> f = gh/c² = 9.81 m/s² × 100 m ÷ (2.998 × 10⁸ m/s)² = 1.1 × 10⁻¹⁴
>
> Δt = ft = (1.1 × 10⁻¹⁴) × 80 years = 28 μs

You'd age a few dozen millionths of a second more than your friend downstairs.

In 1959, at Harvard, Robert Pound and Glen Rebka sent gamma rays up and down a tower 22.5 m tall, and measured exactly this tiny shift. Today's best atomic clocks are good enough to see the difference between a shelf and the floor.

## The GPS sum

For a satellite thousands of kilometres up, g itself gets weaker with height, and the near-the-ground fraction gh/c² becomes

f = (GM/c²)(1/R − 1/r)

for a clock at distance r from the Earth's centre compared with one on the ground, at R. The quantity GM/c² is the Earth's mass turned into a length: 4.43 mm. (For a small height, 1/R − 1/r is very nearly h/R², and GM/R² is g, from unit 11, so f becomes gh/c² again.)

### Worked example: a GPS satellite's clock, both effects

The satellites orbit 20,200 km up, so

> r = R + h = (6.371 × 10⁶ m) + 20,200 km = 26,600 km

Height speeds the clock up by

> f₁ = GM/c² × (1/R − 1/r) = 4.43 mm × (1 ÷ (6.371 × 10⁶ m) − 1 ÷ 26,600 km) = 5.29 × 10⁻¹⁰
>
> Δt₁ = f₁t = (5.29 × 10⁻¹⁰) × 1 day = 45.7 μs

Speed slows it down by the fraction v²/2c², from unit 28, with the orbital speed √(GM/r) from unit 11:

> v = √(GM/r) = √((6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg) ÷ 26,600 km) = 3.87 km/s
>
> f₂ = v²/(2c²) = (3.87 km/s)² ÷ (2 × (2.998 × 10⁸ m/s)²) = 8.33 × 10⁻¹¹
>
> Δt₂ = f₂t = (8.33 × 10⁻¹¹) × 1 day = 7.20 μs

Together:

> Δt = Δt₁ − Δt₂ = 45.7 μs − 7.20 μs = 38.5 μs

![How far an orbiting clock gets ahead of one on the ground each day, against the orbit's height. Height speeds it up (red); orbital speed slows it down (grey); the total (blue) is negative low down, where the space station is, and positive high up, where GPS satellites are.](figures/f1.svg)

Height wins: a GPS satellite's clock runs fast by about 38 millionths of a second a day. Your phone finds where you are from how long the satellites' signals take to arrive, so left uncorrected, that would put your position 11.5 km out after a single day, and further out every day after.

So the engineers build each satellite's clocks to tick slow by 4.46 × 10⁻¹⁰ before launch, and once in orbit they keep time with the ground. Every time your map shows a blue dot in the right place, Einstein's two theories, the special one from units 27 to 30 and the general one here, are working together.

## Black holes

The fraction grows as the clock gets closer to a mass and the mass gets bigger. Suppose a mass M is squeezed so small that GM/(c²R) at its surface reaches one half. Then light from there loses everything it had in the climb out. Squeeze a mass M inside a radius of 2GM/c², and not even light can climb out. That is a black hole.

> R = 2GM/c² = 2 × (6.674 × 10⁻¹¹ N·m²/kg²) × (1.989 × 10³⁰ kg) ÷ (2.998 × 10⁸ m/s)² = 2.95 km
>
> R = 2GM/c² = 2 × (6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg) ÷ (2.998 × 10⁸ m/s)² = 8.87 mm

To make a black hole of the Sun you'd have to squeeze it into a ball of radius 2.95 km; the Earth would have to fit in a marble. Nothing squeezes the Sun or the Earth that hard. But stars many times heavier than the Sun, when they burn out, collapse under their own weight, and they do.

## Your turn

Near the ground, a higher clock gains the fraction gh/c². Far up, use (GM/c²)(1/R − 1/r) for height and GM/(2c²r) for orbital speed, and subtract.

**With some help.** A climber spends 1 year at the height of the top of Mount Everest, 8849 m up. How far ahead of a sea-level clock does their clock get?

1. Work out the fraction gh/c².
2. Multiply by the time.

**On your own.**

1. You sleep on the top bunk, 3.0 m above your brother on the floor, for 80 years. How far ahead does your clock get?
2. A geostationary satellite orbits 35,786 km up. How much does its clock gain from height, lose from speed, and gain overall, each day?
3. The space station orbits 400 km up. An astronaut stays 182 days. How much younger do they come home, counting both effects?

## Today

In 2015 the LIGO detectors in the United States caught gravitational waves, ripples in space and time predicted by general relativity, from two black holes that had spiralled together over a billion light-years away.

In 2019 the Event Horizon Telescope, a network of radio dishes the size of the Earth, made the first picture of the shadow of a black hole, at the centre of a galaxy called M87.

Atomic clocks are now so precise that they are used to measure height: two clocks that disagree by gh/c² tell surveyors how far one is above the other.

## Read around this

**[A Pivotal History of Physics, 1666 to 1687: the laws of motion and the Moon test](com.sevenhillsstudio.mchatai://product/CEA37D37-6DE5-4FB9-802B-0D709A3A896B?applet=StoryMaker)**, chapter 6, *Lesson: Force, Mass and the Square of the Distance*. Newton's law of gravity worked through, and the question it left: what gravity is. It says: “Newton wrote that he had explained the heavens by the power of gravity but had not yet assigned the cause of this power.”

**[A Pivotal History of Physics, 1798: weighing the Earth](com.sevenhillsstudio.mchatai://product/EBC26534-BAF5-4E82-9391-14E90A5702EB?applet=StoryMaker)**, chapter 8, *Lesson: The Pull Between Two Masses*. Cavendish's weighing of the Earth, and his own doubt about whether the law of gravity holds everywhere. It says: “Cavendish raised a doubt himself: “it is uncertain whether, in these small distances, the force of gravity follows exactly the same law as in greater distances.””

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Two identical, perfect clocks: one on the ground floor of a tall building, one at the top. Over a year, which runs faster?
   - **A.** The one on the ground floor, because gravity is stronger there
   - **B.** The one at the top runs slower, being further from the Earth
   - **C.** Neither: height has nothing to do with how fast time passes
   - **D.** The one at the top, by a tiny amount
2. You wake in a windowless room and feel your normal weight. Which can you rule out?
   - **A.** Neither: standing on Earth and speeding up at 9.81 m/s² in space feel exactly alike
   - **B.** Being on Earth: you'd feel the planet turning
   - **C.** Being in a rocket: you'd feel the engines through the floor
   - **D.** Being in space: weight means a planet must be pulling you
3. By what fraction does a clock 50 m higher run faster?
   - **A.** 5.6 × 10⁻¹⁶
   - **B.** 1.6 × 10⁻⁶
   - **C.** 5.5 × 10⁻¹⁵
   - **D.** 2.7 × 10⁻¹⁵
4. Overall, does a GPS satellite's clock run fast or slow compared with yours, and why?
   - **A.** Fast: the gain from height is bigger than the loss from speed
   - **B.** Fast: it is closer to the Sun
   - **C.** Slow: it is moving fast, so its clock runs slow
   - **D.** Exactly in step: the two effects cancel
5. What makes a black hole?
   - **A.** A mass squeezed inside the radius 2GM/c², so not even light can climb out
   - **B.** A hole in space that sucks in everything near it, like a drain
   - **C.** Any very heavy star, whatever its size
   - **D.** A star that has stopped giving out light
6. Why is the gravity effect measured with gamma rays and atomic clocks, not wristwatches?
   - **A.** It is a few parts in a thousand million million per metre, far below what a watch can show
   - **B.** Only light is affected by gravity, not clocks
   - **C.** Wristwatches aren't affected by gravity
   - **D.** It only happens in space

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* The equivalence principle: gravity can't be told from acceleration. *Review:* Unit 6: apparent weight in a lift. *Do:* Stand on a bathroom scale in a lift, or watch your phone's sensor app if it has one. Watch the reading rise as the lift starts up and fall as it slows.

**Day 2.** *New:* Light climbing out of gravity: higher clocks run faster by gh/c². *Review:* Why someone falling freely feels weightless. *Do:* Measure the height of a stair or a shelf with a tape measure and work out gh/c² for it.

**Day 3.** *New:* Pound and Rebka's tower, and a lifetime on the top floor. *Review:* gh/c² for your shelf. *Do:* Work out how far ahead your head's clock gets on your feet's clock in a year, using your height.

**Day 4.** *New:* The GPS sum: height gains, speed loses. *Review:* Unit 28: the satellite's speed effect. *Do:* Open the map on your phone outdoors and watch the blue dot settle. It is right because the satellites' clocks are corrected for both effects.

**Day 5.** *New:* Black holes: 2GM/c². *Review:* Which effect wins for GPS, and for the space station? *Do:* Hold up a marble or a pea. The whole Earth would have to fit inside it to become a black hole.

**Day 6.** *New:* Nothing new: practice. *Review:* The GPS sum, from memory. *Do:* Your turn problems 1 to 3, and Everest.

**Day 7.** *New:* Read around this: Newton's and Cavendish's unanswered questions about gravity. *Review:* Check yourself, with the chapter closed. *Do:* Explain to someone why their phone's map needs relativity.

## Answers

**With some help.**

> f = gh/c² = 9.81 m/s² × 8849 m ÷ (2.998 × 10⁸ m/s)² = 9.66 × 10⁻¹³
>
> Δt = ft = (9.66 × 10⁻¹³) × 1 year = 30.5 μs

Treating g as constant up a mountain is fine; it changes by less than one part in a thousand.

**Your turn.**

1.

> f = gh/c² = 9.81 m/s² × 3.0 m ÷ (2.998 × 10⁸ m/s)² = 3.3 × 10⁻¹⁶
>
> Δt = ft = (3.3 × 10⁻¹⁶) × 80 years = 830 ns

2.

> r = R + h = (6.371 × 10⁶ m) + 35,786 km = 42,160 km
>
> Δt₁ = GM/c² × (1/R − 1/r)t = 4.43 mm × (1 ÷ (6.371 × 10⁶ m) − 1 ÷ 42,160 km) × 1 day = 51.0 μs
>
> Δt₂ = GM/(2c²r)t = (6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg) ÷ (2 × (2.998 × 10⁸ m/s)² × 42,160 km) × 1 day = 4.54 μs
>
> Δt = Δt₁ − Δt₂ = 51.0 μs − 4.54 μs = 46.5 μs

3.

> r = R + h = (6.371 × 10⁶ m) + 400 km = 6770 km
>
> Δt₁ = GM/c² × (1/R − 1/r)t = 4.43 mm × (1 ÷ (6.371 × 10⁶ m) − 1 ÷ 6770 km) × 1 day = 3.54 μs
>
> Δt₂ = GM/(2c²r)t = (6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg) ÷ (2 × (2.998 × 10⁸ m/s)² × 6770 km) × 1 day = 28.3 μs
>
> Δt = Δt₁ − Δt₂ = 3.54 μs − 28.3 μs = −24.8 μs
>
> Δt = Δtt/t = (−24.8 μs) × 182 days ÷ 1 day = −4.5 ms

**Check yourself.**

1. **D.** Clocks lower down in gravity run slow. The difference is gh/c² of the time: far too small to notice in a building, but measured with atomic clocks, and essential for satellites.
2. **A.** By the equivalence principle, no experiment in a closed room can tell gravity from steady speeding up.
3. **C.** f = gh/c² = 9.81 m/s² × 50 m ÷ (2.998 × 10⁸ m/s)² = 5.5 × 10⁻¹⁵.
4. **A.** Height speeds it up by about 45.7 μs a day and speed slows it by about 7.20 μs, so it runs fast by 38.5 μs.
5. **A.** It's how tightly the mass is squeezed that matters. The Sun would have to fit inside 2.95 km; a big enough star can collapse that far when it burns out.
6. **A.** Every clock is affected the same way, but the fraction is gh/c², about 2.46 × 10⁻¹⁵ for Pound and Rebka's tower.

Next, in unit 32, the other twentieth-century revolution: light comes in lumps, photons, and a lump of blue light carries more energy than a lump of red.
