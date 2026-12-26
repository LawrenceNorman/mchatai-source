<!-- Made from learning/courses/physics-1/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 3 · Falling

*After this unit you can predict how long a fall takes and how fast it ends, for any height, and say why heavy and light things fall together.*

**From maths you'll use:** square roots on a calculator (√); squaring a number; rearranging a formula that has a square in it; substituting one formula into another.

## The problem

Hold a ruler by its top end and let a friend hold their thumb and finger open at its bottom. Drop it without warning. They pinch it as fast as they can, and you read how far it fell. That one number tells you their reaction time to a hundredth of a second, with no stopwatch.

To read it, you need to know how things fall. Not roughly: exactly, with numbers. By the end of this unit you'll have a table for your own ruler, and you'll be able to say how long any fall takes and how fast it ends.

## Predict first

A friend drops a ruler between your fingers, and you catch it after it has fallen 15.0 cm. Then you drop it for your friend, who catches it after 30.0 cm, twice as far. Was your friend's reaction time twice as long as yours?

- **A.** Yes, exactly twice as long
- **B.** Longer, but less than twice: about 1.4 times
- **C.** Four times as long
- **D.** The same: a dropped ruler falls at a steady speed

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## The idea: every fall has the same acceleration

Drop something and it speeds up. Near the ground, anything falling freely speeds up by 9.81 m/s every second, heavy or light. That acceleration has its own letter, g, and its value is 9.81 m/s². Free fall means falling with nothing acting on you but the Earth's pull.

"Heavy or light" is the surprise. A dropped book and a dropped coin land together. The common wrong idea is that the heavier one wins. It feels right, because a feather or a leaf falls slowly. But that is the air pushing back, not the weight. With the air pumped out, a feather and a hammer fall side by side. For a ruler, a phone or a stone over a few metres, the air's push is too small to notice, and we leave it out.

### Falling is steady acceleration

So a fall is the steady acceleration of unit 2, with a = g and a start from rest, u = 0. The two equations become:

- v = gt: the speed after a time t.
- d = ½gt²: the distance fallen after a time t.

The ruler gives you d and asks for t. Rearranged for the time, it becomes t = √(2d/g). (Multiply both sides of d = ½gt² by 2, divide by g, and take the square root.)

### Worked example: your reaction time

You caught the ruler after 15.0 cm. Put the distance in metres first, so the units match g:

> d₁ = 15.0 cm = 0.150 m
>
> t₁ = √(2d₁/g) = √(2 × 0.150 m ÷ 9.81 m/s²) = 0.175 s

About 0.175 s. In that time the ruler reached v = gt:

> v = gt₁ = 9.81 m/s² × 0.175 s = 1.72 m/s

Three figures, because the ruler reads to the millimetre, so 15.0 cm has three.

![How far a dropped ruler falls against time, d = ½gt². The curve gets steeper as the ruler speeds up, so the second 15.0 cm takes much less time than the first: 15.0 cm at 0.175 s, 30.0 cm at 0.247 s.](figures/f1.svg)

Now the prediction. The curve shows why twice the distance is not twice the time. The ruler is slow at the start and fast at the end, so the second 15.0 cm goes by much faster than the first. Your friend's time:

> d₂ = 30.0 cm = 0.300 m
>
> t₂ = √(2d₂/g) = √(2 × 0.300 m ÷ 9.81 m/s²) = 0.247 s
>
> ratio = t₂/t₁ = 0.247 s ÷ 0.175 s = 1.41

About 1.4 times as long, not twice. Because d = ½gt², the distance grows as the square of the time. Twice the time means four times the distance. Twice the distance means √2 times the time, and √2 is about 1.41. If you picked "exactly twice", you treated the fall as a steady speed. That is the common wrong idea.

Here is the same rule as a table. Mark these distances on a ruler and you have a reaction-time ruler:

| Reaction time | Distance the ruler falls |
|---|---|
| 0.10 s | 4.9 cm |
| 0.15 s | 11 cm |
| 0.20 s | 20 cm |
| 0.25 s | 31 cm |

### How fast a fall ends

Sometimes you know the height and want the speed at the bottom, without the time. Combine the two equations. From v = gt, the time is t = v/g. Put that into d = ½gt² and you get d = v²/(2g). Solve for v. The speed at the end of a fall from a height d is v = √(2gd).

### Worked example: a phone off a counter

A phone slides off a kitchen counter 1.2 m high. How long until it hits the floor, and how fast is it going then?

> t = √(2d/g) = √(2 × 1.2 m ÷ 9.81 m/s²) = 0.49 s
>
> v = √(2gd) = √(2 × 9.81 m/s² × 1.2 m) = 4.9 m/s

Under half a second, which is why you never catch it.

### Thrown up, coming down

Throw a ball straight up. On the way up it slows by 9.81 m/s every second. On the way down it speeds up by 9.81 m/s every second. Both are the same acceleration, g, pointing down. At the top the velocity is zero for an instant, but the acceleration is still 9.81 m/s² downward. If it were zero, the ball would hang there.

One last word on air. A skydiver falls faster and faster until the air's push matches their weight. Then they stop speeding up and fall at a steady terminal speed. Everything in this unit is the part of a fall before the air matters.

## Your turn

Leave out the air. Put every length in metres before it meets g.

**With some help.** You drop a stone down a well and hear the splash 1.8 s later. How deep is the well, and how fast was the stone going when it hit the water?

1. The stone starts from rest: u = 0, a = g.
2. Use d = ½gt² for the depth.
3. Use v = gt for the speed.
4. Sound takes time to come back up. At 343 m/s, how long? Is it worth worrying about?

**On your own.**

1. Your friend catches the ruler after 22.0 cm. What is their reaction time?
2. A ball is dropped from a window 45 m up. How long does it fall, and how fast is it going at the end?
3. You throw a ball straight up at 12 m/s. How long does it take to reach the top, and how high does it go? (At the top, v = 0. Use v = u − gt, and the height is u²/(2g).)
4. A diver drops from a 10 m platform. How fast is she going when she reaches the water?
5. A stone falls 4.9 m in its first second. How far has it fallen after 2.0 s?

## Today

NASA tests how things behave without weight by dropping them. Its drop tower in Cleveland lets an experiment fall 132 m down a chamber pumped nearly empty of air, and NASA gives the fall as 5.18 seconds. Check it with t = √(2d/g): the fall takes 5.19 s. While it falls, everything inside falls together, so nothing presses on anything. That is weightlessness, and it is the same thing astronauts feel on the space station, as unit 11 shows.

Your phone feels g right now. A phone lying still measures the floor pushing up on it, and reads about 9.81 m/s². In free fall it reads almost nothing, because nothing pushes on it.

The ruler test is a real one. Coaches use it to measure reaction times, because it needs nothing but a ruler and the rule you just learned.

## Read around this

**[A Pivotal History of Physics, 1632 to 1638: how things fall](com.sevenhillsstudio.mchatai://product/B23B7CFB-0907-4EC5-9D51-D9910ACF156E?applet=StoryMaker)**, chapter 4, *One Hundred Pounds against One*. The old claim that heavy things fall faster, and the dropped-ball story told against it. It says: “Two balls landing together answer Aristotle, but they do not show how a fall unfolds on the way down, and for that you must time it.”

**[A Pivotal History of Physics, 1632 to 1638: how things fall](com.sevenhillsstudio.mchatai://product/B23B7CFB-0907-4EC5-9D51-D9910ACF156E?applet=StoryMaker)**, chapter 6, *One, Three, Five, Seven*. How a fall was timed on a ramp, and the rule of the odd numbers that is d = ½gt² in disguise. It says: “So a dropped stone falls about 4.9 metres in the first second, 19.6 metres by the end of two, and 44.1 metres by the end of three.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A friend drops a ruler between your fingers, and you catch it after it has fallen 15.0 cm. Then you drop it for your friend, who catches it after 30.0 cm, twice as far. Was your friend's reaction time twice as long as yours?
   - **A.** Longer, but less than twice: about 1.4 times
   - **B.** The same: a dropped ruler falls at a steady speed
   - **C.** Four times as long
   - **D.** Yes, exactly twice as long
2. You drop a bowling ball and a tennis ball together from waist height. Which lands first?
   - **A.** The bowling ball, because it is heavier
   - **B.** The bowling ball, by about half the time
   - **C.** They land together, as near as you can see
   - **D.** The tennis ball, because it is lighter
3. You throw a ball straight up. At the very top, for an instant, it stops. What is its acceleration at that moment?
   - **A.** It is changing from up to down, so it has none
   - **B.** Zero, because it has stopped
   - **C.** 9.81 m/s², upward
   - **D.** 9.81 m/s², downward
4. A cup falls off a shelf 3.0 m high. How long does it take to reach the floor?
   - **A.** 0.31 s
   - **B.** 0.55 s
   - **C.** 0.61 s
   - **D.** 0.78 s
5. How fast is the cup going when it hits the floor, after falling 3.0 m?
   - **A.** 7.7 m/s
   - **B.** 29 m/s
   - **C.** 59 m/s
   - **D.** 5.4 m/s
6. A dropped stone falls 4.9 m in its first second. How far has it fallen after two seconds?
   - **A.** It depends on the stone's weight
   - **B.** 20 m, four times as far
   - **C.** 4.9 m, the same
   - **D.** 9.8 m, twice as far

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Free fall: g = 9.81 m/s², heavy or light. *Review:* Unit 2: what the slope of a velocity–time graph means. *Do:* Drop a coin and a heavier object (a set of keys) together from the same height, side by side. Listen: one sound or two?

**Day 2.** *New:* d = ½gt² and t = √(2d/g). *Review:* Why air, not weight, slows a falling leaf. *Do:* With a friend, do the ruler drop five times each. Write down each catch distance.

**Day 3.** *New:* Twice the time, four times the distance. *Review:* t = √(2d/g). *Do:* Turn your five catch distances into reaction times. Whose is shorter, and by how much?

**Day 4.** *New:* v = √(2gd): the speed at the end of a fall. *Review:* The reaction-time table, from memory: how far for a tenth of a second? *Do:* Film a ball dropped from 2 m with your phone's slow-motion camera. Count the frames to the floor and compare with t = √(2d/g).

**Day 5.** *New:* Thrown up: the acceleration is g all the way, top included. *Review:* The phone off the counter: time and speed. *Do:* Throw a ball straight up and time the whole trip with your phone. Half the time is the way up: work out how fast you threw it.

**Day 6.** *New:* Nothing new: practice. *Review:* All four fall equations. *Do:* Your turn problems 1 to 5, and the well.

**Day 7.** *New:* Read around this: the odd numbers and the timed ramp. *Review:* Check yourself, with the chapter closed. *Do:* Mark a reaction-time ruler from the table in this unit and test someone new.

## Answers

**With some help.**

> d = ½gt² = ½ × 9.81 m/s² × (1.8 s)² = 16 m
>
> v = gt = 9.81 m/s² × 1.8 s = 18 m/s
>
> t = d/v = 16 m ÷ 343 m/s = 0.047 s

The sound takes under a twentieth of a second, so leaving it out changes the depth very little.

**Your turn.**

1.

> d = 22.0 cm = 0.220 m
>
> t = √(2d/g) = √(2 × 0.220 m ÷ 9.81 m/s²) = 0.212 s

2.

> t = √(2d/g) = √(2 × 45 m ÷ 9.81 m/s²) = 3.0 s
>
> v = gt = 9.81 m/s² × 3.0 s = 29 m/s

3.

> t = u/g = 12 m/s ÷ 9.81 m/s² = 1.2 s
>
> h = u²/(2g) = (12 m/s)² ÷ (2 × 9.81 m/s²) = 7.3 m

4.

> v = √(2gd) = √(2 × 9.81 m/s² × 10 m) = 14 m/s

5. Four times as far, because twice the time means four times the distance.

> d = ½gt² = ½ × 9.81 m/s² × (2.0 s)² = 20 m

**Check yourself.**

1. **A.** A falling ruler speeds up, so the second 15.0 cm goes by faster than the first. Distance grows as the square of the time: twice the distance takes √2, about 1.4, times as long. Here 0.247 s ÷ 0.175 s = 1.41.
2. **C.** Near the ground everything falls with the same acceleration, g. Over a metre or so the air's push on a tennis ball is too small to see.
3. **D.** Its velocity is zero for an instant, but it is still changing: downward, at g. If the acceleration were zero, the ball would hang in the air.
4. **D.** t = √(2d/g) = √(2 × 3.0 m ÷ 9.81 m/s²) = 0.78 s.
5. **A.** v = √(2gd) = √(2 × 9.81 m/s² × 3.0 m) = 7.7 m/s.
6. **B.** d = ½gt², so the distance grows as the square of the time: twice the time, four times the distance.

Next, in unit 4, the ball leaves the table sideways: it falls exactly as you have just learned, while it travels across.
