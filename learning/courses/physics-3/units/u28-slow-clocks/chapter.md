<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 28 · Moving clocks run slow

*After this unit you can show with a light clock and Pythagoras why a moving clock ticks slowly, work out by how much from γ = 1/√(1 − v²/c²), and explain why muons from space reach the ground.*

**From maths you'll use:** Pythagoras, from unit 4; square roots and rearranging a formula; Einstein's two rules, from unit 27.

## The problem

Particles from space, cosmic rays, strike the top of the air all the time. High up, about 15 km above the ground, the collisions make showers of muons: particles like electrons, but about two hundred times heavier, and unstable. A muon at rest lasts on average 2.197 × 10⁻⁶ s, then breaks up into an electron and two lighter particles.

Muons fly down at nearly the speed of light. But even at c, in 2.197 × 10⁻⁶ s a muon would cover only 659 m, a fraction of the way. Almost none should survive to the ground. Yet detectors at sea level count them all day long, about one through each square centimetre every minute.

## Predict first

Cosmic rays striking the air about 15 km up make muons, tiny particles that rush down at nearly the speed of light. A muon lasts only about 2.2 millionths of a second before it breaks up. Do muons reach the ground?

- **A.** Yes, a good share do
- **B.** No: in that time even light goes less than a kilometre
- **C.** Only the few that travel faster than light
- **D.** Yes, but only on the side of the Earth facing the Sun

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## A clock made of light

To see what's happening, build the simplest clock there is. Two mirrors face each other, a distance L apart, and a flash of light bounces between them. Each trip up and back is one tick. The light goes 2L at speed c, so a tick takes

t₀ = 2L/c

For mirrors 1.50 m apart, that is 10.0 ns. Now put the clock on a spaceship passing you at speed v. On the ship, nothing has changed: by the first rule, the crew see the light go straight up and down, and the clock ticks every t₀.

You see something different. While the light goes up, the mirrors move sideways, so the light must follow a slanted path to hit the top mirror, and another slant to come back down. By the second rule, the light still goes at c along those slants. Seen moving, the clock's light has further to go at the same speed, so each tick takes longer.

![A light clock, at rest and passing you at 0.60 of c. Seen moving, the light takes the slanted path, longer than the straight one, at the same speed c, so each tick takes longer. Half a tick is the right triangle: height L, across vt/2, slant ct/2.](figures/f1.svg)

## How much longer: Pythagoras

Call the time of one tick, as you measure it, t. In half a tick, the light goes up one slant, a distance ct/2. In the same time, the clock moves sideways vt/2. The height between the mirrors is still L. The three make a right triangle, with the slant as its longest side, so by Pythagoras

(ct/2)² = L² + (vt/2)²

Gather the t terms on one side: t²(c² − v²)/4 = L², so t² = 4L²/(c² − v²). Take the square root, and divide the top and bottom by c:

t = (2L/c)/√(1 − v²/c²)

The top is t₀, the tick on the ship. So a tick that takes t₀ on the moving clock takes t = γt₀ as you measure it, where

γ = 1/√(1 − v²/c²) = 1/√(1 − β²)

with β = v/c, the speed as a fraction of c, from unit 27. The Greek letter γ, gamma, is the Lorentz factor, after the Dutch physicist Hendrik Lorentz. At rest it is exactly 1. The faster the clock moves, the bigger γ grows, and as v approaches c it grows without limit. This slowing of moving clocks is called time dilation.

### Worked example: the light clock on a fast ship

The clock's mirrors are 1.50 m apart, and the ship passes you at 0.60 of c. A tick on the ship takes

> t₀ = 2L/c = 2 × 1.50 m ÷ (2.998 × 10⁸ m/s) = 10.0 ns

The Lorentz factor at that speed:

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.60²) = 1.25

So you measure each tick as

> t = γt₀ = 1.25 × 10.0 ns = 12.5 ns

For every 4 seconds that pass on your clocks, the ship's clocks show 3.

![The Lorentz factor γ against speed. It stays close to 1 until the speed is a large fraction of c, then shoots up without limit.](figures/f2.svg)

## Not just light clocks

A light clock is only an easy one to reason about. Every clock on the ship must slow by the same factor: its wristwatches, its quartz clocks, the beating hearts of its crew, the breaking-up of its muons. If any one kind of clock kept a different pace, the crew could compare them and tell that they were moving, which the first rule forbids. Time itself, as you measure the ship's time, runs slow.

The crew notice nothing: their clocks, hearts and muons keep step. The time on a clock that travels along with a thing is that thing's proper time, written t₀. Your measurement, from outside, is t = γt₀, always longer.

## The muons

Now the muons make sense. A muon's lifetime of 2.197 × 10⁻⁶ s is proper time, measured by the muon's own clock. Seen from the ground, its clock runs slow by γ.

### Worked example: a muon from the sky

A muon comes down at 0.995 of c. Its Lorentz factor:

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.995²) = 10.0

Seen from the ground, it lives γ times its proper lifetime:

> t = γτ = 10.0 × (2.197 × 10⁻⁶ s) = 22.0 μs

and in that time it travels

> v = βc = 0.995 × (2.998 × 10⁸ m/s) = 2.98 × 10⁸ m/s
>
> d = vt = (2.98 × 10⁸ m/s) × 22.0 μs = 6.56 km

Without the slowing it would have lasted 2.197 × 10⁻⁶ s and gone

> d = vτ = (2.98 × 10⁸ m/s) × (2.197 × 10⁻⁶ s) = 655 m

Without the slowing, a muon would get 655 m. With it, the typical muon covers 6.56 km, and a good share of those made 15 km up live to reach the ground. Every muon that reaches the ground is a clock that ran slow. The common wrong idea is that a moving thing's clock ticks at the same rate as ours.

The muon has its own view, in which its clock is perfectly normal. How it reaches the ground in its own short life is the subject of unit 29.

## At everyday speeds

At the speeds of cars and planes, γ is 1 to many decimal places, and there is a shortcut you can check on a calculator. For any speed much less than c, γ − 1 is very nearly v²/2c². A clock moving at v loses about that fraction of each second.

### Worked example: a GPS satellite's clock

GPS satellites orbit 20,200 km up. From unit 11, the speed of an orbit of radius r is √(GM/r):

> r = R + h = (6.371 × 10⁶ m) + 20,200 km = 26,600 km
>
> v = √(GM/r) = √((6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg) ÷ 26,600 km) = 3.87 km/s

Worked in full, by computer, γ − 1 at that speed is

> γ − 1 = 1/√(1 − v²/c²) − 1 = 1 ÷ √(1 − (3.87 km/s)² ÷ (2.998 × 10⁸ m/s)²) − 1 = 8.33 × 10⁻¹¹

and the shortcut gives the same:

> v²/2c² = v²/(2c²) = (3.87 km/s)² ÷ (2 × (2.998 × 10⁸ m/s)²) = 8.33 × 10⁻¹¹

Over a day, the satellite's clock falls behind by

> Δt = γ − 1t = (8.33 × 10⁻¹¹) × 1 day = 7.20 μs

Seven millionths of a second sounds like nothing, but a GPS receiver finds where you are from how long radio signals take to arrive from the satellites, and light goes about two kilometres in seven microseconds. A clock error that size, uncorrected, would ruin the map within a day. Unit 31 adds gravity's part of the story, which turns out to be bigger.

## Your turn

γ = 1/√(1 − β²), with β the speed as a fraction of c, then t = γt₀. At everyday speeds, γ − 1 is very nearly v²/2c².

**With some help.** A ship passes you at 0.80 of c. Its crew watch a film that lasts 1.0 hours by their clocks. How long does the film last by yours?

1. Work out γ at 0.80 of c.
2. The film's length on the ship is proper time, t₀.
3. Multiply: t = γt₀.

**On your own.**

1. What is γ at 0.50 of c?
2. A muon comes down at 0.99 of c. How long does it last as measured from the ground, and how far does it go?
3. A jet flies at 250 m/s for 10 hours. By how much does a clock on board fall behind one on the ground, counting the speed alone?
4. A light clock's mirrors are 3.0 m apart, and it passes you at 0.60 of c. How long is one tick on the clock, and how long by yours?

## Today

In 1977, at CERN, the European laboratory near Geneva, physicists sent muons round a storage ring at a speed that gave them a γ of 29.3. Muons at rest last 2.197 × 10⁻⁶ s; these lasted 64.4 μs, just as relativity said.

In 1971 two American physicists flew atomic clocks round the world on airliners, once eastward and once westward, and compared them with clocks left at home. The clocks disagreed by the billionths of a second that relativity predicted, for speed and for height together.

Every GPS satellite carries atomic clocks, and the system corrects them for relativity all the time, so your phone can place you to within a few metres.

## Read around this

A Pivotal History of Physics stops at 1850, before anyone had a reason to doubt that time runs at the same rate for everyone. These articles tell this part:

**[Time dilation](https://en.wikipedia.org/wiki/Time_dilation)**, on Wikipedia. The slowing of moving clocks, the light clock drawn step by step, and the experiments that measure it.

**[Muon](https://en.wikipedia.org/wiki/Muon)**, on Wikipedia. The particle itself, how cosmic rays make it high in the air, and how many reach each square metre of the ground.

**[Hafele–Keating experiment](https://en.wikipedia.org/wiki/Hafele%E2%80%93Keating_experiment)**, on Wikipedia. The atomic clocks flown round the world in 1971, and how far they disagreed with the ones left at home.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Cosmic rays striking the air about 15 km up make muons, tiny particles that rush down at nearly the speed of light. A muon lasts only about 2.2 millionths of a second before it breaks up. Do muons reach the ground?
   - **A.** No: in that time even light goes less than a kilometre
   - **B.** Only the few that travel faster than light
   - **C.** Yes, a good share do
   - **D.** Yes, but only on the side of the Earth facing the Sun
2. A light clock passes you at high speed. Why do you see it tick more slowly than an identical clock beside you?
   - **A.** Its light slows down because the clock is moving
   - **B.** Its light takes longer to reach your eyes, so it only looks slow
   - **C.** Its mirrors move further apart as it speeds up
   - **D.** Its light follows a longer, slanted path at the same speed c
3. What is the Lorentz factor γ at 0.80 of c?
   - **A.** 2.78
   - **B.** 0.600
   - **C.** 2.24
   - **D.** 1.67
4. A muon comes down at 0.98 of c. Its lifetime at rest is 2.197 × 10⁻⁶ s. How long does it last as measured from the ground?
   - **A.** 11 μs
   - **B.** 0.44 μs
   - **C.** 0.044 μs
   - **D.** 2.2 μs
5. Why do so many muons from cosmic rays reach the ground?
   - **A.** They go faster than light, so they get down in time
   - **B.** The air slows their breaking-up
   - **C.** They are made just above the ground
   - **D.** Seen from the ground, their clocks run slow, so they last long enough
6. Does a watch on a long flight really fall behind one left at home, from its speed?
   - **A.** No: relativity only matters near the speed of light
   - **B.** Yes, by about a second each hour
   - **C.** Only if the plane flies faster than sound
   - **D.** Yes, by billionths of a second: far too little to notice, but atomic clocks show it

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* A moving light clock ticks slowly: its light takes the slanted path. *Review:* Unit 27: the two rules. *Do:* Draw the light clock: at rest, then three places of the moving clock with the slanted path between them.

**Day 2.** *New:* Pythagoras gives γ = 1/√(1 − v²/c²), and t = γt₀. *Review:* Why the moving clock's light has further to go. *Do:* On your phone's calculator, work out γ at a half, nine tenths and ninety-nine hundredths of c.

**Day 3.** *New:* Every clock slows the same, and proper time is the time on the clock that travels along. *Review:* γ at a half of c. *Do:* Hold out your hand, palm up, for a minute: about a hundred muons pass through it, each one a clock that ran slow.

**Day 4.** *New:* The muons: lifetime seen from the ground is γ times longer. *Review:* Proper time: whose clock reads it? *Do:* Work out how far a muon would go in its lifetime at c, without relativity, and compare it with a cruising airliner's height.

**Day 5.** *New:* At everyday speeds, γ − 1 is about v²/2c². *Review:* The muon sums. *Do:* Open the map on your phone. Its satellites' clocks fall behind by about 7 μs a day from their speed, and the system corrects for it.

**Day 6.** *New:* Nothing new: practice. *Review:* The light clock: draw the triangle and label its sides. *Do:* Your turn problems 1 to 4, and the film on the ship.

**Day 7.** *New:* Read around this: time dilation and the muons. *Review:* Check yourself, with the chapter closed. *Do:* With your drawing, explain to someone why a passing clock ticks slowly.

## Answers

**With some help.**

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.80²) = 1.67
>
> t = γt₀ = 1.67 × 1.0 hours = 100 min

**Your turn.**

1.

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.50²) = 1.15

2.

> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.99²) = 7.09
>
> t = γτ = 7.09 × (2.197 × 10⁻⁶ s) = 15.6 μs
>
> v = βc = 0.99 × (2.998 × 10⁸ m/s) = 2.97 × 10⁸ m/s
>
> d = vt = (2.97 × 10⁸ m/s) × 15.6 μs = 4.6 km

3. Real flights also feel gravity's effect, from unit 31, which is opposite and bigger.

> γ − 1 = v²/(2c²) = (250 m/s)² ÷ (2 × (2.998 × 10⁸ m/s)²) = 3.5 × 10⁻¹³
>
> Δt = γ − 1t = (3.5 × 10⁻¹³) × 10 hours = 13 ns

4.

> t₀ = 2L/c = 2 × 3.0 m ÷ (2.998 × 10⁸ m/s) = 20 ns
>
> γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.60²) = 1.25
>
> t = γt₀ = 1.25 × 20 ns = 25 ns

**Check yourself.**

1. **C.** Detectors at sea level count them all day. Seen from the ground, a fast muon's clock runs slow, so it lasts long enough to cover the distance.
2. **D.** By the second rule the light still goes at c. Seen moving, it has the longer slanted path to cover, so each tick takes longer. The slowing is left after allowing for the time light takes to reach you.
3. **D.** γ = 1/√(1 − β²) = 1 ÷ √(1 − 0.80²) = 1.67.
4. **A.** t = γτ = 5.03 × (2.197 × 10⁻⁶ s) = 11 μs.
5. **D.** No muon goes faster than light. At 0.995 of c its clock, seen from the ground, runs about 10.0 times slow, so it covers 6.56 km instead of 655 m.
6. **D.** Every moving clock runs slow. At a plane's speed the fraction is about v²/2c², a few parts in ten million million, which atomic clocks have measured.

Next, in unit 29, the other half: moving things are shorter, which is how the muon sees its trip, and why nothing with mass can reach the speed of light.
