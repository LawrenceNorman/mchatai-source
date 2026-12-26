<!-- Made from learning/courses/physics-1/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 7 · Friction, and going in circles

*After this unit you can work out a friction force, measure how grippy a surface is with a tape measure, and find the fastest safe speed round a bend.*

**From maths you'll use:** the tangent of an angle as rise over run, from unit 4; square roots; π and the circumference of a circle (2πr).

## The problem

A highway exit curves round in a tight bend. Take it too fast and the car slides toward the outside of the curve. What sets the fastest safe speed? Why is it lower when the road is wet? And why do you feel pushed against the door on the way round?

Two ideas answer all three: friction, the force unit 5 named and put off, and the surprising fact that going round a circle at a steady speed is an acceleration.

## Predict first

You whirl a ball on a string in a flat circle over your head, and the string snaps. Which way does the ball fly?

- **A.** Straight out, away from the centre
- **B.** Along the line it was moving at that instant, at a tangent to the circle
- **C.** Round the circle for a while, then outward
- **D.** Inward, toward your hand

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Friction

Friction is the grip between two surfaces. How much grip depends on two things: how hard the surfaces press together, the normal force Fₙ, and what they are made of. The second is a pure number, the coefficient of friction, μ (the Greek letter mu, the same letter as micro in unit 1). It has no unit. Rubber on dry asphalt is high; a shoe on ice is low. Friction is the coefficient of friction times the normal force: f = μFₙ.

There are two kinds. Static friction holds things still. It grows to match whatever push you give, up to a limit, μₛ Fₙ. Push harder than that and the object breaks free and slides. Then kinetic friction, μₖ Fₙ, acts against the sliding. It is usually a little less, which is why a stuck box suddenly gets easier to push once it moves.

### Worked example: sliding a box

A box of 5.0 kg slides across a floor with μₖ = 0.30. On a level floor the normal force equals the weight:

> Fₙ = mg = 5.0 kg × 9.81 m/s² = 49 N
>
> f = μₖFₙ = 0.30 × 49 N = 15 N

To keep it sliding at a steady speed, you push with 15 N.

### Measuring μ with a tape measure

Put a coin on a book and slowly lift one end. At some angle the coin starts to slide. Along the slope, the coin's weight has a component mg sin θ pulling it down the slope, and friction holds it back. The normal force is the other component of the weight, mg cos θ. At the moment it slides, friction is at its limit, μₛ mg cos θ = mg sin θ. Divide both sides by mg cos θ. At the moment the coin starts to slide, μₛ = tan θ.

You don't need the angle. The tangent is rise over run: the height h the end of the book is lifted, over the distance b along the table from the bottom edge.

> μₛ = h/b = 12 cm ÷ 30 cm = 0.40
>
> θ = tan⁻¹(h/b) = tan⁻¹(12 cm ÷ 30 cm) = 22°

![The coin on a tilted book, just before it slides. Its weight pulls straight down; the book pushes back at right angles to its surface; friction acts up the slope. Lifted 12 cm over 30 cm, the slope is 22°, and μₛ = 0.40.](figures/f1.svg)

## The idea: circling is accelerating

A car going round a bend at a steady 15 m/s has a steady speed. But velocity is a vector, and its direction is changing all the time. A change in velocity is an acceleration. Anything going round a circle at a steady speed is accelerating toward the centre. Its size is

a = v²/r

where r is the circle's radius. Twice the speed needs four times the acceleration; half the radius needs twice as much.

An acceleration needs a net force, ΣF = ma, pointing the same way: toward the centre. This inward force is called the centripetal force ("centre-seeking"). It is not a new kind of force. It is whatever force happens to point inward: the string's tension for a whirled ball, gravity for the Moon, and for a car on a flat road, friction between the tyres and the road.

### Worked example: the car on the bend

A car of 1200 kg takes a bend of radius 50 m at 15 m/s. Its acceleration toward the centre, and the force that takes:

> a = v²/r = (15 m/s)² ÷ 50 m = 4.5 m/s²
>
> F = ma = 1200 kg × 4.5 m/s² = 5400 N

On a dry road with μₛ = 0.80, the most friction the tyres can give is:

> f(max) = μₛmg = 0.80 × 1200 kg × 9.81 m/s² = 9400 N

5400 N is less than 9400 N, so the car makes the bend.

![Seen from above, the car on the bend. Its velocity points along the curve; the net force, 5400 N of friction from the road, points toward the centre. Let go of that force and the car goes straight on, along the tangent.](figures/f2.svg)

Now the prediction. While the ball circled, the string pulled it inward. When the string snaps, nothing pulls it, so by the first law it goes straight on along the line it was moving: a tangent to the circle. Nothing pushes it outward: it simply stops being pulled in. The common wrong idea is an outward "centrifugal" force.

That's also why you slide toward the car door. Your body tries to go straight on. The car turns under you, until the door pushes you inward and makes you turn too. The push you feel is the door's, and it points in.

### The fastest safe speed

On a flat bend, friction must supply mv²/r, and it can give at most μₛ mg. The car slides when mv²/r is bigger than μₛ mg. Set them equal and the mass cancels. The fastest speed round a flat bend is v = √(μₛ g r).

> v = √(μₛgr) = √(0.80 × 9.81 m/s² × 50 m) = 20 m/s
>
> v = 20 m/s = 45 mph
>
> v = √(μₛgr) = √(0.40 × 9.81 m/s² × 50 m) = 14 m/s
>
> v = 14 m/s = 31 mph

A wet road halves μ, and the safe speed falls from 45 mph to 31 mph. And because the mass cancelled, the limit is the same for a loaded truck as for a small car with equally grippy tyres.

## Your turn

For a circle, find a = v²/r first, then the force that gives it. For friction, find the normal force first.

**With some help.** A 1000 kg car takes a flat bend of radius 80 m at 20 m/s. How big must the friction be, and what is the smallest μₛ that will hold it?

1. Work out a = v²/r.
2. The friction needed is F = ma.
3. The tyres can give μₛ mg, so μₛ must be at least a/g.

**On your own.**

1. A 12 kg box slides across a floor with μₖ = 0.25. How big is the friction on it?
2. You lift one end of a book until a coin on it slides. The end is 9.0 cm up, over 25 cm along the table. What is μₛ?
3. A 0.20 kg ball on a string goes round a flat circle of radius 0.80 m at 4.0 m/s. How hard does the string pull?
4. What is the fastest safe speed round a flat roundabout of radius 30 m on a wet road, μₛ = 0.40?
5. A washing machine drum of radius 0.25 m spins so its rim moves at 10 m/s. What is the acceleration of the wet clothes against the drum? How many g is that?

## Today

Sharp curves on a highway carry a sign with an advisory speed, and wet-weather signs ask you to slow down. Both come from the sum you just did: friction sets a limit on mv²/r, and water on the road cuts the friction.

Highway engineers also tilt fast curves, so the road slopes down toward the inside. Then part of the road's normal force points toward the centre too, and the car needs less friction to turn. Race tracks tilt their curves steeply for the same reason.

The spin cycle of a washing machine is the snapped string. The drum pushes the clothes round in a circle, but the water passes through the holes, gets no inward push, and flies off in a straight line.

## Read around this

**[A Pivotal History of Physics, 1666 to 1687: the laws of motion and the Moon test](com.sevenhillsstudio.mchatai://product/CEA37D37-6DE5-4FB9-802B-0D709A3A896B?applet=StoryMaker)**, chapter 6, *Lesson: Force, Mass and the Square of the Distance*. Newton's reasoning that a body going round a circle must have a force on it all the time. It says: “A body going round a circle changes direction all the time, so by the first law a force acts on it all the time, pulling toward the centre.”

**[A Pivotal History of Physics, 1666 to 1687: the laws of motion and the Moon test](com.sevenhillsstudio.mchatai://product/CEA37D37-6DE5-4FB9-802B-0D709A3A896B?applet=StoryMaker)**, chapter 4, *Three Rules for Every Push*. How the first law turned the Moon's curved path into something that could be measured. It says: “A body with no force on it goes straight, but the Moon's path bends all the time, so a force acts on it all the time.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. You whirl a ball on a string in a flat circle over your head, and the string snaps. Which way does the ball fly?
   - **A.** Inward, toward your hand
   - **B.** Round the circle for a while, then outward
   - **C.** Straight out, away from the centre
   - **D.** Along the line it was moving at that instant, at a tangent to the circle
2. In a car taking a sharp bend to the left, you feel pressed against the door on your right. Why?
   - **A.** Your body tries to go straight on, and the door pushes you inward to make you turn
   - **B.** A centrifugal force pushes you outward
   - **C.** The seat belt pulls you to the right
   - **D.** The car speeds up in the bend
3. A 8.0 kg crate slides across a floor with μₖ = 0.40. How big is the friction on it?
   - **A.** 3.2 N
   - **B.** 3.9 N
   - **C.** 31 N
   - **D.** 78 N
4. A cyclist rides round a curve of radius 36 m at 12 m/s. What is her acceleration toward the centre?
   - **A.** 2.0 m/s²
   - **B.** 5200 m/s²
   - **C.** 0.33 m/s²
   - **D.** 4.0 m/s²
5. A loaded truck and a small car, with equally grippy tyres, take the same flat bend. Which can go faster before it slides?
   - **A.** The car, because it is lighter
   - **B.** The truck, because it is harder to push sideways
   - **C.** Neither: the fastest safe speed is the same
   - **D.** The truck, because it presses harder on the road
6. A coin on a tilted book starts to slide when the slope is steeper than some angle θ. What does tan θ tell you?
   - **A.** The coin's weight
   - **B.** The coefficient of friction only if the coin is heavy
   - **C.** How fast the coin will slide
   - **D.** The coefficient of static friction

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Friction: f = μFₙ, static and kinetic. *Review:* Unit 6: ΣF = ma. *Do:* Push a heavy box or a chair across the floor. Notice whether it's harder to start it or to keep it going.

**Day 2.** *New:* μₛ = tan θ: measuring friction with a slope. *Review:* Static and kinetic friction: which is bigger? *Do:* Put a coin on a hardback book and lift one end slowly until it slides. Measure the height and the distance along the table. Work out μₛ.

**Day 3.** *New:* Going round a circle is an acceleration: a = v²/r. *Review:* Your μₛ from yesterday. *Do:* Try other things on the same book: an eraser, a phone in its case, a paper clip. Rank them by μₛ.

**Day 4.** *New:* The centripetal force is whatever force points inward. *Review:* a = v²/r: what happens at twice the speed? *Do:* Swing a bag (with nothing breakable in it) round in a circle at arm's length. Feel how the pull grows as you swing faster.

**Day 5.** *New:* The fastest safe speed round a bend: v = √(μₛ g r). *Review:* Why a snapped string sends the ball along a tangent. *Do:* Work out the safe speed round a bend near you, guessing its radius from a map. Try it with μₛ = 0.8 and 0.4.

**Day 6.** *New:* Nothing new: practice. *Review:* Centrifugal force: why it is the wrong idea. *Do:* Your turn problems 1 to 5, and the car.

**Day 7.** *New:* Read around this: how a bending path proves a force. *Review:* Check yourself, with the chapter closed. *Do:* Next time you are a passenger on a curve, notice which way you lean and what pushes you back.

## Answers

**With some help.**

> a = v²/r = (20 m/s)² ÷ 80 m = 5.0 m/s²
>
> F = ma = 1000 kg × 5.0 m/s² = 5000 N
>
> μₛ = a/g = 5.0 m/s² ÷ 9.81 m/s² = 0.51

**Your turn.**

1.

> f = μₖmg = 0.25 × 12 kg × 9.81 m/s² = 29 N

2.

> μₛ = h/b = 9.0 cm ÷ 25 cm = 0.36

3.

> T = mv²/r = 0.20 kg × (4.0 m/s)² ÷ 0.80 m = 4.0 N

4.

> v = √(μₛgr) = √(0.40 × 9.81 m/s² × 30 m) = 11 m/s

5. The drum pushes the clothes inward; the water, which can go through the holes, doesn't get that push and flies straight on, out of the clothes.

> a = v²/r = (10 m/s)² ÷ 0.25 m = 400 m/s²
>
> a/g = 400 m/s² ÷ 9.81 m/s² = 41

**Check yourself.**

1. **D.** While it circled, the string pulled the ball inward. With the string gone there is no force along the ground, so by the first law the ball goes straight on at the velocity it had: along the tangent.
2. **A.** By the first law your body keeps going straight. The car turns under you, and the door's push, which points inward, makes you turn with it.
3. **C.** f = μₖmg = 0.40 × 8.0 kg × 9.81 m/s² = 31 N.
4. **D.** a = v²/r = (12 m/s)² ÷ 36 m = 4.0 m/s².
5. **C.** The truck has more friction, μₛ mg, but needs more force, mv²/r, in the same proportion. The mass cancels: v = √(μₛ g r).
6. **D.** At the moment of sliding, μₛ mg cos θ = mg sin θ; the mass and g cancel, leaving μₛ = tan θ.

Next, in unit 8, a new way to answer the same questions without forces: energy, which turns a height into a speed in one line.
