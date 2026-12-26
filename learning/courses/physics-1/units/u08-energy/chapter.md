<!-- Made from learning/courses/physics-1/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 8 · Work and energy

*After this unit you can turn a height into a speed in one line, work out the energy of anything moving, and measure your own power in watts on a flight of stairs.*

**From maths you'll use:** squares and square roots; the cosine of an angle, from unit 4; rearranging a formula to get a letter on its own.

## The problem

A skateboarder drops in from the lip of a ramp 3.0 m high and rolls down the curve. How fast are they going at the bottom?

With forces, this is hard. On a curve the slope changes all the way down, so the force along it changes, and so does the acceleration. Unit 2's steady-acceleration rules don't hold. This unit gives you a way round all of that: energy. It answers the question in one line, and that line doesn't care about the shape of the ramp.

## Predict first

Two water slides start at the same height and end at the same pool. One drops steeply and straight; the other is long and gentle with curves. With no friction, which sends you into the pool faster?

- **A.** The steep, straight one
- **B.** The long, gentle one, because you speed up for longer
- **C.** Both the same
- **D.** It depends on how heavy you are

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Work

Start with the thing you do to give something energy: push it along. Work is the force times the distance moved along the force: W = Fd. Its unit is the newton metre, which has its own name, the joule (J). One joule is the work done by one newton pushing through one metre: about what it takes to lift an apple from the floor to a table.

Only the part of the force along the motion counts. Pull a sled with a rope at an angle θ above the ground and the useful part of your pull is F cos θ, the component from unit 4. So W = Fd cos θ.

### Worked example: pulling a sled

You pull a sled 20 m with a force of 50 N along a rope at 30° above the ground:

> W = Fd cos θ = 50 N × 20 m × cos(30°) = 870 J

Pull level and the whole force counts:

> W = Fd = 50 N × 20 m = 1000 J

A force at right angles to the motion does no work at all. When you carry a box across a level room, your arms push up and the box moves sideways. In the physics sense you do no work on the box, however tired your arms get.

## Two kinds of energy

Energy is what work changes. Push something and you give it energy of motion. Kinetic energy is the energy of motion: KE = ½mv². Lift something and you give it energy of height, potential energy: PE = mgh, its weight times the height you lifted it. Both are measured in joules, like work.

The square in ½mv² matters. Double a speed and the energy goes up four times.

### Worked example: a car at two speeds

A car of 1200 kg at 10 m/s, then at 20 m/s:

> KE = ½mv² = ½ × 1200 kg × (10 m/s)² = 60,000 J
>
> KE = ½mv² = ½ × 1200 kg × (20 m/s)² = 2.4 × 10⁵ J

Twice the speed, four times the energy.

That's why a car at twice the speed needs about four times the distance to stop. The brakes do work to take the energy away, and with the same braking force, four times the energy takes four times the distance. You met the same fact in unit 6, as u²/(2a).

## The idea: energy is never used up

Here is the rule that makes energy worth having. Energy is never made or destroyed. It only changes from one kind to another. This is the conservation of energy.

For the skateboarder, every metre they drop turns potential energy into kinetic energy. At the lip they are still, with all potential energy. At the bottom they have dropped the whole height, and all of it is now kinetic.

> PE = mgh = 50 kg × 9.81 m/s² × 3.0 m = 1500 J

At the bottom, ½mv² = mgh. The mass is on both sides, so it cancels: v² = 2gh.

> v = √(2gh) = √(2 × 9.81 m/s² × 3.0 m) = 7.7 m/s

![The skateboarder's energy on the way down from 3.0 m. Potential energy falls as they drop, kinetic energy grows just as fast, and the total stays at 1500 J.](figures/f1.svg)

That's unit 3's rule for something dropped, v = √(2gh), and now you can see why it holds for any path. Only the height counts, not the shape of the path. So the two water slides in the prediction send you into the pool at the same speed. The steep one gets you there sooner. The common wrong idea is that the steeper drop makes you faster.

![Two slides from the same height of 3.0 m. Without friction both deliver you at 7.7 m/s. The steep one is quicker, not faster.](figures/f2.svg)

### Where the missing energy goes

Drop a ball from 1.00 m beside a tape measure and it bounces back to about 0.65 m. At the top of each bounce the ball is still, so all its energy is potential, and potential energy is just mgh. The fraction of energy it kept is the fraction of the height:

> kept = h₂/h₁ = 0.65 m ÷ 1.00 m = 0.65
>
> lost = 1 − kept = 1 − 0.65 = 0.35

The lost energy isn't gone. As the ball squashed on the floor it warmed up a little and made a sound. Friction does the same to a real skateboarder or a real slide: it turns some of the energy into heat, so you arrive a little slower than v = √(2gh) says. Book 2 picks up heat as a kind of energy.

## Power: how fast

Walk up a flight of stairs or run up it: you end up at the same height, with the same potential energy. What differs is how fast you changed it. Power is how fast energy is changed: P = E/t. Its unit is the watt (W), one joule each second.

Measure yourself. Count the steps in a flight of stairs, and measure one step with a tape measure. Then time yourself running up.

### Worked example: running up the stairs

15 steps of 18 cm each, a person of 70 kg, up the flight in 3.5 s:

> h = ns = 15 × 18 cm = 2.7 m
>
> PE = mgh = 70 kg × 9.81 m/s² × 2.7 m = 1900 J
>
> P = PE/t = 1900 J ÷ 3.5 s = 540 W
>
> P = 540 W = 0.72 hp

An old unit for power is the horsepower, from the days when engines replaced horses. One horsepower is about three-quarters of a kilowatt, so for a few seconds on the stairs you were worth 0.72 hp.

## Your turn

For a height and a speed, use mgh = ½mv² and let the mass cancel. For power, find the energy first, then divide by the time.

**With some help.** A roller coaster car starts from rest at the top of a drop 45 m high. Ignoring friction, how fast is it going at the bottom, in metres per second and in miles an hour?

1. Set the potential energy at the top equal to the kinetic energy at the bottom: mgh = ½mv².
2. The mass cancels, so v = √(2gh).
3. Turn metres per second into miles an hour, as in unit 1.

**On your own.**

1. A 0.057 kg tennis ball leaves a racket at 50 m/s. What is its kinetic energy?
2. You push a lawnmower 30 m with a force of 80 N along the handle, which points 40° below level. How much work do you do?
3. You lift a 15 kg suitcase onto a rack 1.8 m up. How much potential energy does it gain?
4. A child slides down a playground slide that drops 2.5 m. With no friction, how fast would they reach the bottom?
5. A lift motor raises 800 kg through 30 m in 20 s. What power does that take, in watts and in horsepower?

## Today

A hydroelectric dam is the skateboarder's ramp. Water held high has potential energy. It falls through pipes, gains kinetic energy, and spins turbines that turn it into electricity. Pumped-storage stations run it the other way at night, pumping water uphill to keep the energy for the next day.

An electric or hybrid car brakes partly by running its motor as a generator. Instead of turning the car's kinetic energy into heat in the brakes, it turns some of it back into charge in the battery.

The square in ½mv² is why speed limits near schools are low. A car at twice the speed carries four times the energy into anything it hits, and needs four times the distance to stop.

## Read around this

**[A Pivotal History of Physics, 1798: weighing the Earth](com.sevenhillsstudio.mchatai://product/EBC26534-BAF5-4E82-9391-14E90A5702EB?applet=StoryMaker)**, chapter 3, *A Hill in Perthshire, a Dead Man's Rod*. A London brewery in Cavendish's day, and an engine measured in horses. It says: “There one of Watt's steam engines pumped the water and the beer, ground the malt and raised the casks out of the cellars, and it could do as much as 70 horses.”

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 6, *A Magnet Thrust In, a Disc Turned, and a Machine in Months*. How Faraday's turning disc became the generator: motion turned into electricity, the way most power stations still make it. It says: “In a turbine, a moving fluid, whether water, steam, combustion gases or air, pushes on blades fixed to the rotor shaft and spins it.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Two water slides start at the same height and end at the same pool. One drops steeply and straight; the other is long and gentle with curves. With no friction, which sends you into the pool faster?
   - **A.** It depends on how heavy you are
   - **B.** The steep, straight one
   - **C.** The long, gentle one, because you speed up for longer
   - **D.** Both the same
2. A car's speed doubles. What happens to its kinetic energy?
   - **A.** It goes up eight times
   - **B.** It stays the same, because the car's mass hasn't changed
   - **C.** It doubles
   - **D.** It goes up four times
3. A 0.15 kg ball is thrown at 20 m/s. What is its kinetic energy?
   - **A.** 3.0 J
   - **B.** 1.5 J
   - **C.** 30 J
   - **D.** 60 J
4. You carry a heavy box across a level room at a steady speed. How much work does your upward push do on the box?
   - **A.** A lot, because the box is heavy and your arms get tired
   - **B.** None, because the push is at right angles to the motion
   - **C.** Its weight times the distance across the room
   - **D.** Half its weight times the distance
5. You lift a 50 kg sack of sand 2.0 m onto a truck in 4.0 s. What power is that?
   - **A.** 25 W
   - **B.** 250 W
   - **C.** 980 W
   - **D.** 3900 W
6. A ball dropped from 1 m bounces back to well under 1 m. What happened to the energy it didn't get back?
   - **A.** It stayed in the floor as potential energy
   - **B.** It was used up and no longer exists
   - **C.** The ball got lighter
   - **D.** It turned into heat and sound as the ball squashed

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Work: W = Fd, and only the part of the force along the motion counts. *Review:* Unit 7: friction, f = μFₙ. *Do:* Measure the height of a table with a tape measure. Work out the work it takes to lift a bag you carry every day onto it (a kitchen scale gives the mass).

**Day 2.** *New:* Kinetic energy, ½mv². *Review:* Why carrying a box level does no work on it. *Do:* Time yourself walking 10 m, as in unit 2, and work out your kinetic energy. Then jog it.

**Day 3.** *New:* Potential energy, and energy is never used up. *Review:* Twice the speed, four times the energy. *Do:* Tape a tape measure to a wall. Drop a ball from 1 m beside it, film the bounce in slow motion with your phone, and read off the bounce height. Work out the fraction it kept.

**Day 4.** *New:* v = √(2gh): only the height counts. *Review:* Where did the bounce's lost energy go? *Do:* Drop the same ball from half a metre and from one and a half metres. Is the fraction it keeps the same?

**Day 5.** *New:* Power: P = E/t, in watts. *Review:* The skateboarder, from memory. *Do:* Count the steps in a flight of stairs and measure one with a tape measure. Time yourself running up with your phone's stopwatch. Work out your power.

**Day 6.** *New:* Nothing new: practice. *Review:* Work, kinetic and potential energy, power. *Do:* Your turn problems 1 to 5, and the roller coaster.

**Day 7.** *New:* Read around this: an engine measured in horses. *Review:* Check yourself, with the chapter closed. *Do:* Walk up the same stairs slowly and time it. Same energy, less power: by how much?

## Answers

**With some help.**

> v = √(2gh) = √(2 × 9.81 m/s² × 45 m) = 30 m/s
>
> v = 30 m/s = 67 mph

**Your turn.**

1.

> KE = ½mv² = ½ × 0.057 kg × (50 m/s)² = 71 J

2.

> W = Fd cos θ = 80 N × 30 m × cos(40°) = 1800 J

3.

> PE = mgh = 15 kg × 9.81 m/s² × 1.8 m = 260 J

4. A real child arrives slower: friction turns some of the energy into heat.

> v = √(2gh) = √(2 × 9.81 m/s² × 2.5 m) = 7.0 m/s

5.

> PE = mgh = 800 kg × 9.81 m/s² × 30 m = 2.4 × 10⁵ J
>
> P = PE/t = (2.4 × 10⁵ J) ÷ 20 s = 12,000 W
>
> P = 12,000 W = 16 hp

**Check yourself.**

1. **D.** Your speed at the bottom comes from the height you have dropped, v = √(2gh), whatever the shape of the slide. The steep one gets you there sooner, not faster.
2. **D.** KE = ½mv². The speed is squared, so twice the speed gives four times the energy.
3. **C.** KE = ½mv² = ½ × 0.15 kg × (20 m/s)² = 30 J.
4. **B.** Only the part of a force along the motion does work. Your push is straight up and the box moves sideways, so W = 0.
5. **B.** P = mgh/t = 50 kg × 9.81 m/s² × 2.0 m ÷ 4.0 s = 250 W.
6. **D.** Energy is never destroyed. The missing part warmed the ball and the floor a little and made the sound you heard.

Next, in unit 9, the other thing a moving object carries: momentum, and why it is the key to every collision.
