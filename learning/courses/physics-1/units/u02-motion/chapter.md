<!-- Made from learning/courses/physics-1/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 2 · Motion along a line

*After this unit you can read a velocity and an acceleration off a graph, and work out how far a car goes while it speeds up.*

**From maths you'll use:** the slope of a straight line: rise over run; the area of a rectangle and of a triangle; putting numbers into a formula, and rearranging one with a single unknown; negative numbers.

## The problem

You're at the bottom of a highway on-ramp. The traffic is moving at 28 m/s, a little over 60 miles an hour, and you have to match it before the ramp ends. The ramp is 180 m long. Is that enough?

You can't answer that with the speed alone. You need to know how speed builds up, and how far you go while it does. That is this unit: velocity, acceleration, and the two graphs that show them.

## Predict first

Your car waits at the start of a highway on-ramp. You speed up steadily from rest to 28 m/s, the speed of the traffic, in 10 s. How far do you travel while you speed up?

- **A.** 280 m
- **B.** 140 m
- **C.** 70 m
- **D.** It can't be known without the car's mass

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Position and velocity

Put the ramp on a number line. Your position, x, is how far you are from the start, in metres. A change in position is a displacement. Physics writes a change with the Greek letter Δ (delta): Δx is the change in x, and Δt is the time it took.

Velocity is how fast your position changes: the change in position divided by the time it took.

v = Δx/Δt

Start with the easy case. A truck is already on the highway, passing the ramp at a steady speed. In 3.0 s it covers 84 m.

### Worked example: the truck's velocity

You know Δx and Δt. Divide:

> v = Δx/Δt = 84 m ÷ 3.0 s = 28 m/s

At that velocity, how far does it go in the 10 s you spend on the ramp? Rearrange v = Δx/Δt to Δx = vΔt:

> x = vt = 28 m/s × 10 s = 280 m

Draw the truck's position against time and you get a straight line. That is a position–time graph. Its slope, rise over run, is Δx/Δt: the velocity. A steeper line is a faster truck. A flat line is a truck standing still.

On a line, velocity has a sign. Driving forward is plus; reversing is minus. Speed is the size of the velocity, with the sign dropped. A car reversing at −3.0 m/s has a speed of 3.0 m/s.

## Acceleration

Now your car. It starts at rest and gains speed. Acceleration is how fast your velocity changes: the change in velocity divided by the time it took.

a = Δv/Δt

Its unit is metres per second, per second: m/s². An acceleration of 1 m/s² means you go 1 m/s faster every second.

### Worked example: your car on the ramp

You go from 0 to 28 m/s in 10 s. The acceleration:

> a = (v − u)/t = (28 m/s − 0 m/s) ÷ 10 s = 2.8 m/s²

Read it as: every second, you are 2.8 m/s faster than the second before.

![A position–time graph of the merge. The truck's line is straight: a steady 28 m/s. Your car's curves upward as it speeds up. After 10 s the truck has gone 280 m and you have gone 140 m.](figures/f1.svg)

Look at the two lines. The truck's is straight, because its velocity never changes. Yours curves upward: your slope, your velocity, grows every second. At the end you are moving as fast as the truck, but you have covered only half its distance.

## Distance is the area under the velocity graph

Now draw velocity against time instead, a velocity–time graph. The truck is a flat line at 28 m/s. You are a straight line rising from zero to 28 m/s. Its slope is your acceleration.

Here is the key fact of this unit. The area under a velocity–time graph is the distance travelled. For the truck, the area is a rectangle: velocity times time. For you, it's a triangle, half the rectangle.

![A velocity–time graph of the merge. The shaded triangle under your car's line is the distance you cover, ½ × 10 s × 28 m/s = 140 m. The truck's line encloses the whole rectangle, 280 m.](figures/f2.svg)

That answers the prediction. Your average speed was halfway between 0 and 28 m/s, which is 14 m/s:

> d = 14 m/s × 10 s = 140 m

If you picked 280 m, you used the top speed for the whole time. That's the common wrong idea, and it is easy to see why it feels right: 28 m/s is the number in the question. But you were at full speed only at the very end. The ramp is 180 m, so you have 40 m to spare.

## Two equations for steady acceleration

When the acceleration is steady, two equations do every sum in this unit. Call the starting velocity u, the final one v, the acceleration a and the time t.

- v = u + at. You start at u and add a for every second.
- d = ut + ½at². The distance is the rectangle under u, plus the triangle on top of it.

Try the second one on the ramp, where u is zero: d = ½ × 2.8 m/s² × (10 s)², which is 140 m again. Two routes, one answer. The first equation says that halfway up the ramp, after 5 s, you are doing 14 m/s.

## Your turn

Write down u, v, a and t before you choose an equation. Put the unit on every line.

**With some help.** A cyclist speeds up steadily from 2.0 m/s to 6.0 m/s in 8.0 s. What is her acceleration, and how far does she go while she speeds up?

1. Write what you know: u, v and t.
2. Use a = (v − u)/t.
3. Use d = ut + ½at² with the a you found.
4. Check: her average speed is halfway between u and v. Times the time, it should give the same distance.

**On your own.**

1. A runner covers 400 m in 80 s. What is her average speed?
2. A train slows steadily from 30 m/s to a stop in 50 s. What is its acceleration? What does the sign tell you?
3. A car doing 15 m/s accelerates at 2.0 m/s² for 5.0 s. How fast is it going at the end, and how far did it travel?
4. You walk 10.0 m down a hallway in 7.5 s. What is your speed?
5. Sunlight travels 1.496 × 10¹¹ m to reach us at 2.998 × 10⁸ m/s. How long does it take, in seconds and in minutes?

## Today

A car advert that says "0 to 60 in 8 seconds" is quoting an acceleration. Turn 60 mph into 27 m/s, divide by 8.0 s, and the car averages 3.4 m/s². Road engineers size an on-ramp with the sum you just did: the speed to reach, how hard an ordinary car can accelerate, and the distance that takes.

Your phone does the first idea of this unit all day. A map app showing your speed is reporting how fast your position changes. The more often it updates your position, the closer its number gets to your velocity at that moment.

Light obeys d = vt too. Sunlight crosses 1.496 × 10¹¹ m at 2.998 × 10⁸ m/s, so the sunlight on your face left the Sun about 8.32 min ago.

## Read around this

**[A Pivotal History of Physics, 1676: how fast is light](com.sevenhillsstudio.mchatai://product/3C2E3925-AE48-4C50-A5B4-70240A98F268?applet=StoryMaker)**, chapter 7, *Lesson: Speed, Distance and Time*. The lesson of the light volume: the same speed, distance and time rule, worked on light and Jupiter's moon. It says: “Turn the rule around, and distance divided by speed gives the time, while speed times time gives the distance.”

**[A Pivotal History of Physics, 1632 to 1638: how things fall](com.sevenhillsstudio.mchatai://product/B23B7CFB-0907-4EC5-9D51-D9910ACF156E?applet=StoryMaker)**, chapter 7, *Lesson: How Things Fall*. How Galileo described steady acceleration, and the average-speed rule this unit used on the ramp. It says: “A body starts from rest and goes faster by equal amounts in equal stretches of time, or beats: that is uniform acceleration.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Your car waits at the start of a highway on-ramp. You speed up steadily from rest to 28 m/s, the speed of the traffic, in 10 s. How far do you travel while you speed up?
   - **A.** 140 m
   - **B.** 70 m
   - **C.** It can't be known without the car's mass
   - **D.** 280 m
2. On a position–time graph, one straight line is steeper than another. What does the steeper line mean?
   - **A.** The object has gone further
   - **B.** The object is moving faster
   - **C.** The object is speeding up
   - **D.** The object is going uphill
3. Car A cruises at a steady 30 m/s. Car B is at 10 m/s and speeding up. Which has the greater acceleration?
   - **A.** Both are the same
   - **B.** Neither: both are moving
   - **C.** Car A, because it is faster
   - **D.** Car B
4. A car goes from rest to 20 m/s in 8.0 s, speeding up steadily. What is its acceleration?
   - **A.** 0.40 m/s²
   - **B.** 2.5 m/s²
   - **C.** 160 m/s²
   - **D.** 1.3 m/s²
5. A cart starts from rest and accelerates at 2.0 m/s² for 6.0 s. How far does it go?
   - **A.** 6.0 m
   - **B.** 12 m
   - **C.** 36 m
   - **D.** 72 m
6. A car reverses at a velocity of −3.0 m/s. What is its speed?
   - **A.** 3.0 m/s
   - **B.** It has no speed, only a velocity
   - **C.** −3.0 m/s
   - **D.** Zero, because it is going backwards
7. What does the area under a velocity–time graph tell you?
   - **A.** How long it took
   - **B.** Its acceleration
   - **C.** Its top speed
   - **D.** How far the object went

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Position, displacement, and velocity as Δx/Δt. *Review:* Unit 1: convert 60 mph to metres per second. *Do:* Mark 10 m on a hallway or a path with a tape measure. Time yourself walking it with your phone's stopwatch, and work out your speed.

**Day 2.** *New:* The position–time graph: its slope is the velocity. *Review:* Velocity from a distance and a time. *Do:* Walk the 10 m again, then jog it. Sketch both on one position–time graph. Which line is steeper?

**Day 3.** *New:* Acceleration: Δv/Δt, in m/s². *Review:* Speed versus velocity: the sign. *Do:* Work out the acceleration of a car that goes from 0 to 60 mph in 8.0 s. Then look up your own car's figure, if you know it.

**Day 4.** *New:* The velocity–time graph: the area under it is the distance. *Review:* Acceleration from a change of velocity. *Do:* Draw the velocity–time graph of the on-ramp. Shade the triangle and work out its area.

**Day 5.** *New:* v = u + at and d = ut + ½at². *Review:* Why the ramp distance is half of top speed times time. *Do:* Do the With some help problem, both ways: with the equation, and with the average speed.

**Day 6.** *New:* Nothing new: practice. *Review:* The two graphs: what the slope means on each. *Do:* Your turn problems 1 to 5.

**Day 7.** *New:* Read around this: Galileo's lesson on steady acceleration. *Review:* Check yourself, with the chapter closed. *Do:* On your next drive as a passenger, time how long the car takes to reach the speed limit on an on-ramp. Estimate its acceleration.

## Answers

**With some help.**

> a = (v − u)/t = (6.0 m/s − 2.0 m/s) ÷ 8.0 s = 0.50 m/s²
>
> d = ut + ½at² = 2.0 m/s × 8.0 s + ½ × 0.50 m/s² × (8.0 s)² = 32 m

**Your turn.**

1.

> v = Δx/Δt = 400 m ÷ 80 s = 5.0 m/s

2. The minus sign says the acceleration points backwards: the train is slowing down.

> a = (v − u)/t = (0 m/s − 30 m/s) ÷ 50 s = −0.60 m/s²

3.

> v = u + at = 15 m/s + 2.0 m/s² × 5.0 s = 25 m/s
>
> d = ut + ½at² = 15 m/s × 5.0 s + ½ × 2.0 m/s² × (5.0 s)² = 100 m

4. Two figures: the time has only two, even though the distance has three.

> v = Δx/Δt = 10.0 m ÷ 7.5 s = 1.3 m/s

5.

> t = r/c = (1.496 × 10¹¹ m) ÷ (2.998 × 10⁸ m/s) = 499 s
>
> t = 499 s = 8.32 min

**Check yourself.**

1. **A.** The car's speed rose evenly from 0 to 28 m/s, so its average was 14 m/s, and 14 m/s × 10 s = 140 m.
2. **B.** The slope of a position–time graph is the velocity. A steeper straight line is a faster, steady motion; a straight line of any slope is not speeding up.
3. **D.** Car A's velocity does not change, so its acceleration is zero. Car B's velocity is changing, so it is the one accelerating.
4. **B.** a = v/t = 20 m/s ÷ 8.0 s = 2.5 m/s².
5. **C.** d = ½at² = ½ × 2.0 m/s² × (6.0 s)² = 36 m.
6. **A.** Speed is the size of the velocity, with the sign dropped.
7. **D.** The area under a velocity–time graph is the distance travelled. The slope of the same graph is the acceleration.

Next, in unit 3, the acceleration comes from the Earth itself: anything you drop speeds up at the same rate, heavy or light.
