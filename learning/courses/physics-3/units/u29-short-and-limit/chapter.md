<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 29 · Shorter in motion, and the speed limit

*After this unit you can work out how much shorter a moving thing is, L = L₀/γ, find how long a fast trip to a star takes on board and at home, and say why nothing with mass can reach the speed of light.*

**From maths you'll use:** the Lorentz factor γ, from unit 28; kinetic energy ½mv², from unit 8; speed = distance ÷ time.

## The problem

Unit 28 explained the muons from the ground's point of view: the muon's clock runs slow, so it lives long enough to reach the ground. But by the first rule the muon is entitled to say that it is the one at rest, with the Earth rushing up towards it at 0.995 of c. In that view the muon's own clock is perfectly normal, and it lasts only 2.197 × 10⁻⁶ s. In that time, at that speed, the ground comes only 655 m closer. The air above the ground is 15 km deep. How does the muon get through it? The two views must agree that it does: a muon that reaches a detector clicks it, and a click is a click, whoever is watching.

## Predict first

A spaceship that measures 100 metres on the launch pad flies past you at 0.80 of the speed of light. You measure its length as it goes by. What do you find?

- **A.** Shorter than 100 metres
- **B.** Exactly 100 metres: a thing's length doesn't depend on its speed
- **C.** Longer than 100 metres
- **D.** Shorter for the crew, but 100 metres for you

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Moving things are shorter

The answer is the other half of relativity. Seen from the muon, the 15 km of air is moving, and a moving thing is measured shorter along its motion, by the same factor γ that slows its clocks. To the muon, the air is only

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.995²) = 10.0
>
> L = h/γ = 15 km ÷ 10.0 = 1.5 km

deep. Now the two views tell one story. From the ground, the muon gets a fraction of the way down equal to

> t = γτ = 10.0 × (2.197 × 10⁻⁶ s) = 22.0 μs
>
> d = vt = (2.98 × 10⁸ m/s) × 22.0 μs = 6.56 km
>
> d/h = 6.56 km ÷ 15 km = 0.44

and from the muon, the fraction of the shrunken air it crosses is

> d/L = 655 m ÷ 1.5 km = 0.44

The same fraction, so the same share of muons reach the ground either way. What the ground explains with slow clocks, the muon explains with short distances. This is length contraction.

The length of a thing measured by someone at rest with it is its proper length, L₀: the 100 metres of a ship on its launch pad, measured with a tape. A thing of proper length L₀, moving past you, measures L = L₀/γ. A moving thing is shorter along its motion, by the factor γ, and unchanged across it. A ship flying by is shortened from nose to tail, but it is no thinner. The common wrong idea is that a thing's length is the same whoever measures it.

### Worked example: a ship going by

The ship from the predict question measures 100 m on the pad and passes you at 0.80 of c:

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.80²) = 1.67
>
> L = L₀/γ = 100 m ÷ 1.67 = 60 m

You'd measure it at 60 m, nose to tail, and exactly as wide and tall as before.

The crew notice nothing. Their tape measures are shortened too, along with everything else on board, so they still measure 100 metres. And to them, it is your rulers that are short. Neither of you is wrong: length, like time, depends on who is measuring.

## A trip to the stars

Distances to stars are given in light-years: a light-year is how far light goes in a year, about 9.5 × 10¹² km. The nearest star after the Sun, Proxima Centauri, is 4.25 light-years away. Nothing can get there faster than light, so the trip must take more than four years, mustn't it? By the clocks at home, yes. By the traveller's own, no.

### Worked example: to Proxima Centauri at 0.99 of c

By the clocks at home, the ship crosses 4.25 light-years in

> v = βc = 0.99 × (2.998 × 10⁸ m/s) = 2.97 × 10⁸ m/s
>
> t = d/v = 4.25 light-years ÷ (2.97 × 10⁸ m/s) = 4.29 years

The ship's clocks run slow by γ:

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.99²) = 7.09
>
> t₀ = t/γ = 4.29 years ÷ 7.09 = 0.61 years
>
> t₀ = 0.61 years = 7.3 months

And the distance, as the crew measure it, is

> L = d/γ = 4.25 light-years ÷ 7.09 = 0.60 light-years

To the traveller, the trip takes about 7.3 months. There is no contradiction: by the traveller's measure the distance has shrunk to 0.60 light-years, and at 0.99 of c that takes about seven months to cover. The trip takes d/v by the clocks at home and (d/v)/γ by the traveller's.

If the traveller turns round and comes home, the two clocks can be put side by side, and the traveller's really is behind: they have aged less than their twin who stayed at home. That's the twin paradox. It is not a contradiction either, because the two twins are not alike. The traveller had to slow down, turn and speed up again, and felt it; the twin at home felt nothing. In 1971 the clocks flown round the world did just this, on a small scale.

## The speed limit

Why can't the traveller simply go faster, past c? The energy says why. In relativity the kinetic energy of a mass m moving at speed v is

KE = (γ − 1)mc²

At everyday speeds this is the ½mv² of unit 8. From unit 28, γ − 1 is very nearly v²/2c² when v is much less than c, and (v²/2c²) × mc² = ½mv². Near c the two part company.

### Worked example: kinetic energy near c

A 1.0 kg mass at 0.50 of c. Relativity, and the formula from unit 8:

> KE = (1/√(1 − β²) − 1)mc² = (1 ÷ √(1 − 0.50²) − 1) × 1.0 kg × (2.998 × 10⁸ m/s)² = 1.4 × 10¹⁶ J
>
> ½mv² = 0.5m(βc)² = 0.5 × 1.0 kg × (0.50 × (2.998 × 10⁸ m/s))² = 1.1 × 10¹⁶ J

Already the true energy is bigger. At 0.99 of c:

> KE = (1/√(1 − β²) − 1)mc² = (1 ÷ √(1 − 0.99²) − 1) × 1.0 kg × (2.998 × 10⁸ m/s)² = 5.5 × 10¹⁷ J
>
> ½mv² = 0.5m(βc)² = 0.5 × 1.0 kg × (0.99 × (2.998 × 10⁸ m/s))² = 4.4 × 10¹⁶ J

Now ½mv² is more than ten times too small.

![Kinetic energy against speed, as a multiple of mc². Newton's ½mv² (dashed) stays modest all the way to c. Relativity's (γ − 1)mc² agrees with it at low speeds, then climbs without limit: no finite energy reaches c.](figures/f1.svg)

Because γ grows without limit as the speed nears c, so does the kinetic energy. Pushing a thing closer to c always takes more energy, and reaching c would take an infinite amount. That's the speed limit: nothing with mass can be pushed to c, let alone past it. Only light, which has no mass, travels at c, and it never goes slower.

Look again at the formula. Its last part, mc², has the units of energy, and it is very large: for one kilogram it is 2.998 × 10⁸ m/s squared, about 9 × 10¹⁶ joules. Unit 30 shows that it is real energy, and where it comes from.

## Your turn

Lengths: L = L₀/γ, along the motion only. Trips: d/v at home, (d/v)/γ on board. Energy: KE = (γ − 1)mc².

**With some help.** A ship flies to Proxima Centauri, 4.25 light-years away, at 0.80 of c. How long does the trip take by the clocks at home, and by the ship's?

1. Turn the speed into metres per second.
2. Time at home: t = d/v.
3. Work out γ, then the time on board, t₀ = t/γ.

**On your own.**

1. A bus measures 12 m parked. How long do you measure it as it passes you at 0.60 of c?
2. A metre stick, 1.00 m long at rest, flies lengthwise past you at 0.99 of c. How long do you measure it?
3. What is the kinetic energy of a 1.0 kg mass at 0.80 of c, by relativity and by ½mv²?
4. A muon comes down at 0.98 of c through air 15 km deep. How deep is the air as the muon measures it?

## Today

The fastest thing people have made, the Parker Solar Probe, reached 192 km/s as it swung close to the Sun in 2024. That is 6.4 × 10⁻⁴ of c, so its γ differs from 1 only in the seventh decimal place.

A proposal called Breakthrough Starshot would push probes weighing a few grams to 0.20 of c with powerful light beams, reaching Proxima Centauri in about 21 years by the clocks at home.

In particle colliders, atomic nuclei moving at very nearly c are flattened by length contraction into thin discs, and physicists allow for that shape when they work out what happens when two of them collide.

## Read around this

A Pivotal History of Physics stops at 1850, half a century before anyone found that a length depends on who measures it. These articles tell this part:

**[Length contraction](https://en.wikipedia.org/wiki/Length_contraction)**, on Wikipedia. How moving lengths shorten, and how the muon's trip reads in both frames.

**[Twin paradox](https://en.wikipedia.org/wiki/Twin_paradox)**, on Wikipedia. Why the travelling twin comes home younger, and why that is no contradiction.

**[Breakthrough Starshot](https://en.wikipedia.org/wiki/Breakthrough_Starshot)**, on Wikipedia. The plan for gram-sized probes pushed by light to a fifth of c, bound for Proxima Centauri.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A spaceship that measures 100 metres on the launch pad flies past you at 0.80 of the speed of light. You measure its length as it goes by. What do you find?
   - **A.** Exactly 100 metres: a thing's length doesn't depend on its speed
   - **B.** Shorter for the crew, but 100 metres for you
   - **C.** Shorter than 100 metres
   - **D.** Longer than 100 metres
2. From the muon's own point of view its clock runs normally. How does it reach the ground in its short life?
   - **A.** Its clock runs slow, so it lives longer
   - **B.** The air rushing past it is shorter by γ, so there is less to cross
   - **C.** It goes faster than light in its own view
   - **D.** The Earth pulls it down faster than it could fall
3. A train measures 50 m at rest. How long do you measure it as it passes you at 0.60 of c?
   - **A.** 30 m
   - **B.** 40 m
   - **C.** 20 m
   - **D.** 63 m
4. A ship flies to a star 8.0 light-years away at 0.80 of c. How long does the trip take by the ship's clocks?
   - **A.** 17 years
   - **B.** 10 years
   - **C.** 6.0 years
   - **D.** 4.8 years
5. Why can't a rocket with a powerful enough engine keep speeding up past the speed of light?
   - **A.** The rocket would be crushed by its own length contraction
   - **B.** It could, given enough fuel and time
   - **C.** Space has a kind of friction that grows with speed
   - **D.** Each step closer to c takes more energy, without limit
6. A long ruler flies past you lengthwise at high speed. What do you measure?
   - **A.** Shorter along its length, and its width unchanged
   - **B.** Unchanged: only the crew's ruler changes
   - **C.** Longer, stretched out by its speed
   - **D.** Shorter in every direction, a smaller copy of itself

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* The muon's view: the air rushing past it is contracted. *Review:* Unit 28: the muon's slow clock, seen from the ground. *Do:* Write the two stories side by side: what the ground says, what the muon says. Circle the one thing they agree on.

**Day 2.** *New:* L = L₀/γ, along the motion only. *Review:* γ at 0.80 of c. *Do:* With a tape measure, measure the length of your table: its proper length. Work out what it would measure flying past you at 0.80 of c.

**Day 3.** *New:* Light-years, and the trip to Proxima Centauri. *Review:* Proper length: who measures it? *Do:* Find the stars of Centaurus in a star app on your phone (in the far southern sky). Proxima's light left it a little over four years ago.

**Day 4.** *New:* The twin paradox: the twin who turns round ages less. *Review:* The trip: time at home, time on board. *Do:* Explain to someone why the twins aren't alike: which one feels the turn?

**Day 5.** *New:* KE = (γ − 1)mc², and the speed limit. *Review:* Why the twins disagree. *Do:* On your phone's calculator, work out γ − 1 at 0.9, 0.99 and 0.999 of c. Watch how fast it grows.

**Day 6.** *New:* Nothing new: practice. *Review:* Why ½mv² works at everyday speeds. *Do:* Your turn problems 1 to 4, and the trip at 0.80 of c.

**Day 7.** *New:* Read around this: length contraction and the twin paradox. *Review:* Check yourself, with the chapter closed. *Do:* Look at the formula KE = (γ − 1)mc² and write down what you think mc² might be. Unit 30 answers it.

## Answers

**With some help.**

> v = βc = 0.80 × (2.998 × 10⁸ m/s) = 2.4 × 10⁸ m/s
>
> t = d/v = 4.25 light-years ÷ (2.4 × 10⁸ m/s) = 5.31 years
>
> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.80²) = 1.67
>
> t₀ = t/γ = 5.31 years ÷ 1.67 = 3.2 years

**Your turn.**

1.

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.60²) = 1.25
>
> L = L₀/γ = 12 m ÷ 1.25 = 9.6 m

2.

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.99²) = 7.09
>
> L = L₀/γ = 1.00 m ÷ 7.09 = 0.14 m

3.

> KE = (1/√(1 − β²) − 1)mc² = (1 ÷ √(1 − 0.80²) − 1) × 1.0 kg × (2.998 × 10⁸ m/s)² = 6.0 × 10¹⁶ J
>
> ½mv² = 0.5m(βc)² = 0.5 × 1.0 kg × (0.80 × (2.998 × 10⁸ m/s))² = 2.9 × 10¹⁶ J

4.

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.98²) = 5.03
>
> L = h/γ = 15 km ÷ 5.03 = 3.0 km

**Check yourself.**

1. **C.** Moving things are measured shorter along their motion, by the same γ that slows their clocks. At 0.80 of c you'd measure the ship at 60 metres; its crew still measure 100.
2. **B.** In its own frame the muon is at rest and its clock is normal. What has changed is the air, which is moving and so contracted, from 15 km to about 1.5 km.
3. **B.** L = L₀/γ = 50 m ÷ 1.25 = 40 m.
4. **C.** t₀ = t/γ = 10 years ÷ 1.67 = 6.0 years.
5. **D.** Kinetic energy is (γ − 1)mc², and γ grows without limit as v nears c. Any finite amount of energy leaves the rocket short of c.
6. **A.** Only the length along the motion contracts; the sizes across it are unchanged.

Next, in unit 30, the most famous formula in physics: mass is energy, E = mc², and a little mass makes a great deal of it.
