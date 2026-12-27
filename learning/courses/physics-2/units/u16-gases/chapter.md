<!-- Made from learning/courses/physics-2/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 16 · Gases: squeeze, warm and push

*After this unit you can predict how a gas's pressure changes when you squeeze it or warm it, work out how much a tyre's pressure rises in the sun, and say why the sums need kelvin.*

**From maths you'll use:** pressure as force over area, from Book 1, unit 12; kelvin, from unit 14; proportion: when one thing doubles, so does the other; square roots.

## The problem

You pump up a bicycle tyre on a cool morning and leave the bike in the sun. By afternoon the tyre is harder. Put a blown-up balloon in the freezer and it shrinks. Put your finger over the end of a syringe and push the plunger: the air pushes back harder the further you push.

All three are the same few rules, and the rules are simple because air is mostly empty space with molecules flying about in it. This unit finds the rules, and then uses them on a tyre, a balloon and a diver's bubble.

## Predict first

A sealed can of air at 20 °C is warmed to 40 °C. What happens to the pressure inside?

- **A.** It rises by about 7 percent
- **B.** It doubles, because the temperature doubled
- **C.** It stays the same, because the can can't get bigger
- **D.** It rises by about a fifth

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Pressure is molecules hitting the walls

In unit 14 the molecules of a gas were flying about. Now follow one. It flies straight until it hits another molecule or a wall, and bounces off. Each bounce off the wall turns its momentum round, and by unit 9 a change of momentum needs a force. One molecule's push is tiny. A gas pushes on its walls because its molecules hit them, billions of times a second. Averaged over a square metre, all those little pushes are the pressure.

How fast are they going? A molecule's speed depends on the temperature and on its mass. For a nitrogen molecule, the main molecule in air, at room temperature, the typical speed comes out at

> v = √(3kT₁/m) = √(3 × (1.381 × 10⁻²³ J/K) × 293 K ÷ (4.65 × 10⁻²⁶ kg)) = 510 m/s

(Here k is a constant of nature, the Boltzmann constant, 1.381 × 10⁻²³ J/K, and m is one molecule's mass.) That is faster than the speed of sound, 343 m/s, which makes sense: sound is passed along by these molecules bumping into each other.

Now the two ways to raise the pressure. Squeeze the gas into less space and each molecule reaches a wall more often: more hits a second. Warm it, and each molecule moves faster: it hits harder, and more often. A gas that behaves exactly like this, molecules that only bounce, is called an ideal gas. Air at everyday pressures is very nearly one.

## Squeezing: Boyle's law

Keep the temperature steady and squeeze a gas into half the space. Each molecule has half as far to go between hits, so it hits twice as often, and the pressure doubles. At one temperature, pressure times volume stays the same: p₁V₁ = p₂V₂. This is Boyle's law, found by experiment in Oxford in the 1660s.

### Worked example: the syringe

A syringe holds 50 mL of air at the air's pressure, 101 kPa. You put a finger over the end and push the plunger in to 20 mL. The temperature stays the same, so:

> p₂ = p₀V₁/V₂ = 101 kPa × 50 mL ÷ 20 mL = 250 kPa

The space went down 2.5 times, and the pressure went up 2.5 times. On your finger, the extra push is the difference between the two pressures.

![Boyle's law for the air in the syringe. As the plunger goes in from 50 mL to 20 mL, the pressure climbs along a curve on which p × V stays the same: 101 kPa at the start, 250 kPa at the end.](figures/f1.svg)

## The idea: warming, and why it must be kelvin

Now keep the volume fixed and warm the gas. The molecules move faster, so they hit harder and more often. How much more? The answer is simple only on one scale. At a fixed volume, a gas's pressure is in proportion to its temperature in kelvin. Write it as p₁/T₁ = p₂/T₂. Double the kelvin temperature, double the pressure.

Why kelvin? Because at absolute zero, 0 K, the molecules would barely move and the pressure would fall to nothing. A pressure in proportion to temperature has to be counted from there. Cool a gas toward absolute zero and its pressure falls in a straight line, aimed at zero pressure at 0 K. (Real gases turn liquid before they get there, but the line points the way.) That's how absolute zero was first found.

![The tyre's whole pressure against its temperature in kelvin, at a fixed volume. The line goes through 321 kPa at 283 K and 355 kPa at 313 K; carried on down (dashed), it reaches zero pressure at absolute zero, 0 K.](figures/f2.svg)

Now the prediction. In kelvin the can goes from 293 K to 313 K:

> p₂/p₁ = T₂/T₁ = 313 K ÷ 293 K = 1.07

The pressure rises by about 7 percent, not 100. The common wrong idea is to double the Celsius temperature and double the pressure. Zero on the Celsius scale is just where water freezes; for a gas it isn't special at all.

The same rule, with the pressure held fixed instead, says the volume is in proportion to the kelvin temperature: V₁/T₁ = V₂/T₂. That's the balloon in the freezer. A 5.0 L balloon at 20 °C put into a freezer at −18 °C, which is 255 K, shrinks to

> V₂ = V₁T₂/T₁ = 5.0 L × 255 K ÷ 293 K = 4.4 L

### The tyre, and gauge pressure

There is one trap. A tyre gauge doesn't read the whole pressure in the tyre. It reads how far the pressure is above the air's. A flat tyre still holds air at the air's pressure, 101 kPa, and the gauge reads zero. That reading is called gauge pressure. The gas laws need the whole pressure. A tyre gauge reads the pressure above the air's, so add the air's pressure before you use the gas laws.

### Worked example: a tyre in the sun

A tyre gauge reads 220 kPa on a morning at 10 °C. In the sun the tyre warms to 40 °C. The tyre barely stretches, so take its volume as fixed. First, the whole pressure, and the temperatures in kelvin:

> p₁ = p(gauge) + p₀ = 220 kPa + 101 kPa = 321 kPa
>
> T₁ = 10 °C = 283 K
>
> T₂ = 40 °C = 313 K

Then p₂ = p₁T₂/T₁:

> p₂ = p₁T₂/T₁ = 321 kPa × 313 K ÷ 283 K = 355 kPa

And back to what the gauge will show:

> p(gauge) = p₂ − p₀ = 355 kPa − 101 kPa = 250 kPa

A rise of 30 kPa. Had you forgotten the air's pressure and scaled the gauge reading alone, you'd have got 240 kPa: wrong by a third of the rise.

## Your turn

Use the whole pressure and kelvin temperatures. Work out which quantity is held fixed, then use p₁V₁ = p₂V₂, p₁/T₁ = p₂/T₂ or V₁/T₁ = V₂/T₂.

**With some help.** A 1.5 L plastic bottle full of air at 101 kPa is squeezed and capped until the air fills 0.50 L. What is its pressure?

1. The temperature hasn't changed, so this is Boyle's law.
2. Rearrange p₁V₁ = p₂V₂ to p₂ = p₁V₁/V₂.

**On your own.**

1. A syringe holds 60 mL of air at 101 kPa. How far must you push the plunger in for the pressure to reach 300 kPa?
2. A car tyre reads 250 kPa on the gauge in a garage at 15 °C. What will it read outside at −5.0 °C?
3. A 3.0 L balloon at 20 °C is left in a hot car at 60 °C. How big does it get, if it doesn't burst?
4. What is the whole pressure 30 m under the sea, taking sea water as fresh water? How many times the air's pressure is that?

## Today

Cars warn you when a tyre is low, and the warnings come on all over a cold city on the first frosty morning. The air didn't leak: it cooled, and its pressure fell with its kelvin temperature. Tyre makers say to check pressure when the tyres are cold, before driving warms them.

A scuba diver must never hold their breath on the way up. A breath taken 10 m down, where the whole pressure is 200 kPa, doubles in volume by the surface. A 2.0 mL bubble breathed out there arrives as 4.0 mL.

An aerosol can says not to heat it or leave it in the sun. Warming the gas inside raises its pressure, and a can in a fire can burst.

## Read around this

**[A Pivotal History of Physics, 1643 to 1662: the weight of the air](com.sevenhillsstudio.mchatai://product/FBF5D0EB-4ABA-4D9D-879B-00D714DCB99B?applet=StoryMaker)**, chapter 7, *Twice the Air, Twice the Push*. How Boyle trapped air in a bent glass tube, poured in mercury to squeeze it, and found that half the space meant twice the push. It says: “The rule is called Boyle's law, in his honour: for a confined gas at one temperature, pressure times volume stays nearly constant, and exactly so for an ideal gas.”

**[A Pivotal History of Physics, 1643 to 1662: the weight of the air](com.sevenhillsstudio.mchatai://product/FBF5D0EB-4ABA-4D9D-879B-00D714DCB99B?applet=StoryMaker)**, chapter 8, *Lesson: The Weight of the Air*. The lesson that works Boyle's rule through examples, and ends on the question this unit answers: what warming does to a gas. It says: “What happens to a gas's pressure when it is warmed, and by how much?”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A sealed can of air at 20 °C is warmed to 40 °C. What happens to the pressure inside?
   - **A.** It rises by about 7 percent
   - **B.** It doubles, because the temperature doubled
   - **C.** It rises by about a fifth
   - **D.** It stays the same, because the can can't get bigger
2. Why does squeezing a gas into a smaller space raise its pressure, at the same temperature?
   - **A.** The molecules get bigger and push on each other
   - **B.** The molecules are pressed together and stop moving
   - **C.** The molecules move faster when squeezed
   - **D.** Each molecule reaches the walls more often, so there are more hits each second
3. A syringe holds 40 mL of air at 101 kPa. You seal the end and push the plunger in to 10 mL. What is the pressure now?
   - **A.** 25 kPa
   - **B.** 300 kPa
   - **C.** 400 kPa
   - **D.** 6.3 kPa
4. A sealed bottle of air is cooled from 27 °C to −73 °C (from 300 K to 200 K). What happens to its pressure?
   - **A.** It stays the same, because the bottle is sealed
   - **B.** It falls to two-thirds of what it was
   - **C.** It falls to a third of what it was
   - **D.** It goes below zero, because the temperature did
5. A tyre gauge reads zero on a flat tyre. What is the pressure of the air inside it?
   - **A.** It depends on the temperature, so it can't be known
   - **B.** The same as the air's outside, about 100 kPa
   - **C.** Zero: the tyre is empty
   - **D.** A little below the air's, because it's flat

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* A gas's pressure is its molecules hitting the walls. *Review:* Book 1, unit 9: momentum and impulse. *Do:* Blow up a balloon and tie it. Squeeze it gently: feel the gas push back on every part of your hands at once.

**Day 2.** *New:* Boyle's law: p₁V₁ = p₂V₂. *Review:* Why squeezing a gas raises its pressure. *Do:* Seal the end of a syringe, or a bicycle pump, with your finger and push. Feel the push grow as the space shrinks.

**Day 3.** *New:* p₁/T₁ = p₂/T₂, in kelvin. *Review:* Boyle's law for a syringe pushed to half its volume. *Do:* Measure round the middle of a blown-up balloon with a tape measure. Put it in the freezer for an hour and measure again.

**Day 4.** *New:* V₁/T₁ = V₂/T₂: the balloon in the freezer. *Review:* Why the sums need kelvin, not Celsius. *Do:* Work out the balloon's new size from yesterday's temperatures. A balloon's volume goes with its girth cubed, so a 4 percent fall in volume is about a 1 percent fall in girth.

**Day 5.** *New:* Gauge pressure: add the air's. *Review:* p₁/T₁ = p₂/T₂ for a sealed can. *Do:* Find your car's or bicycle's tyre pressure on the sticker in the door frame or on the tyre wall. Is it a gauge pressure?

**Day 6.** *New:* Nothing new: practice. *Review:* The tyre in the sun, step by step. *Do:* Your turn problems 1 to 4, and the bottle.

**Day 7.** *New:* Read around this: Boyle's bent tube. *Review:* Check yourself, with the chapter closed. *Do:* Next time a cold morning comes, notice whether your car's tyre warning comes on.

## Answers

**With some help.**

> p₂ = p₀V₁/V₂ = 101 kPa × 1.5 L ÷ 0.50 L = 300 kPa

**Your turn.**

1.

> V₂ = p₀V₁/p₂ = 101 kPa × 60 mL ÷ 300 kPa = 20 mL

2. A cold snap makes tyre-pressure warnings come on across a whole city in one morning.

> p₁ = p(gauge) + p₀ = 250 kPa + 101 kPa = 351 kPa
>
> T₁ = 15 °C = 288 K
>
> T₂ = (−5.0 °C) = 268 K
>
> p₂ = p₁T₂/T₁ = 351 kPa × 268 K ÷ 288 K = 327 kPa
>
> p(gauge) = p₂ − p₀ = 327 kPa − 101 kPa = 230 kPa

3.

> T₂ = 60 °C = 333 K
>
> V₂ = V₁T₂/T₁ = 3.0 L × 333 K ÷ 293 K = 3.4 L

4. A breath of air taken at that depth would swell to that many times its size on the way up: why divers breathe out as they rise.

> p = p₀ + ρgh = 101 kPa + 1000 kg/m³ × 9.81 m/s² × 30 m = 400 kPa
>
> p/p₀ = 400 kPa ÷ 101 kPa = 4.0

**Check yourself.**

1. **A.** Pressure is in proportion to the temperature in kelvin. 20 °C is 293 K and 40 °C is 313 K, a rise of about 7 percent, so the pressure rises by about 7 percent.
2. **D.** At the same temperature the molecules move just as fast. In half the space each has half as far to travel between hits, so there are twice as many hits a second.
3. **C.** p₂ = p₀V₁/V₂ = 101 kPa × 40 mL ÷ 10 mL = 400 kPa.
4. **B.** Pressure is in proportion to the kelvin temperature: 200 K is two-thirds of 300 K, so the pressure falls to two-thirds.
5. **B.** A gauge reads only the pressure above the air's. A flat tyre is still full of air at the air's own pressure.

Next, in unit 17, how heat gets from place to place: by touch, by moving air and water, and by glowing, and why a metal spoon feels colder than a wooden one at the same temperature.
