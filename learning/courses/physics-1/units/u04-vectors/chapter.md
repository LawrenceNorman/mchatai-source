<!-- Made from learning/courses/physics-1/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 4 · Vectors and thrown things

*After this unit you can split a velocity into its sideways and upward parts, and predict where a ball rolled off a table, or thrown, will land.*

**From maths you'll use:** right-angled triangles and Pythagoras' theorem (a² + b² = c²); sine, cosine and tangent of an angle in degrees, on a calculator, and their inverses (sin⁻¹, tan⁻¹); the rules for falling from unit 3.

## The problem

Roll a marble across your kitchen table and off the edge. Where will it land? With a tape measure and the last unit, you can put a cup on the floor before you let go, and the marble will drop into it.

To do it, you need one new tool and one new fact. The tool is the vector, a way to handle quantities that point somewhere. The fact is what happens to the marble's sideways speed while it falls.

## Predict first

A ball rolls off the edge of a table. At the same instant, a second ball is let go from the same height, straight down, beside the table. Which hits the floor first?

- **A.** The dropped ball: the rolling one is held up by its sideways speed
- **B.** The rolling ball
- **C.** Both land at the same moment
- **D.** It depends on how fast the first ball rolls

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Vectors

A vector is a quantity with a size and a direction. Displacement is a vector: 3 m east is not 3 m north. Velocity and acceleration are vectors too. A quantity with a size only is a scalar: a distance, a speed, a time, a mass. We draw a vector as an arrow, its length showing its size.

To add two vectors, put the second arrow's tail on the first arrow's head. The total, the resultant, runs from the first tail to the last head. Walk 3.0 m east and then 4.0 m north. You walked 7 m, but how far are you from where you started? The two arrows make a right-angled triangle, so use Pythagoras:

> c = √(a² + b²) = √((3.0 m)² + (4.0 m)²) = 5.0 m
>
> θ = tan⁻¹(b/a) = tan⁻¹(4.0 m ÷ 3.0 m) = 53°

5.0 m from the start, at 53° north of east. Tangent is opposite over adjacent, and tan⁻¹ turns it back into the angle.

### Components

You can also run that backwards: split one vector into two at right angles. The two parts are its components. For a ball thrown at 15.0 m/s, at θ = 40° above the ground, the sideways part is the side of the triangle next to the angle, and the upward part is the side opposite it. The horizontal component is v cos θ and the vertical component is v sin θ.

![A velocity of 15.0 m/s at 40° above the ground, split into its components: 11.49 m/s across and 9.642 m/s up. The three arrows make a right-angled triangle.](figures/f1.svg)

> vₓ = v cos θ = 15.0 m/s × cos(40°) = 11.49 m/s
>
> v_y = v sin θ = 15.0 m/s × sin(40°) = 9.642 m/s

I kept four figures here, one more than the data, because these numbers go into a longer sum. Round only the final answer.

## The idea: sideways and down are independent

Now the fact. The sideways motion and the fall go on at the same time, and neither changes the other. Sideways, nothing pushes the marble, so its sideways speed stays the same (leave out the air, as before). Downward, it falls exactly as a dropped marble does, starting from zero downward speed.

So in the prediction, the two balls land together. The rolling ball is carried across while it falls, but its fall takes just as long. If you said the dropped ball wins, you met the common wrong idea: that sideways speed holds a ball up. A bullet fired level and a bullet dropped from the same height reach the ground together.

That gives a recipe for anything thrown or launched, a projectile. Work the fall first, to get the time; then the sideways distance is the sideways velocity times that time.

### Worked example: where the marble lands

The table is 0.80 m high, and the marble leaves the edge at 1.5 m/s, all of it sideways. First the fall, with no downward speed at the start:

> t = √(2h/g) = √(2 × 0.80 m ÷ 9.81 m/s²) = 0.404 s

Then the sideways distance in that time:

> x = vₓt = 1.5 m/s × 0.404 s = 0.61 m

Put the cup 0.61 m out from the table's edge, measured along the floor.

![The marble's path off a 0.80 m table at 1.5 m/s. It falls exactly as a dropped marble does, while it moves across at a steady speed, and lands 0.61 m out after 0.404 s.](figures/f2.svg)

### Thrown at an angle

A ball thrown upward at an angle has an upward component too. It rises, slows, stops rising and comes back down, exactly as the thrown-up ball of unit 3. Meanwhile its sideways component carries it across at a steady 11.49 m/s. At the top, its velocity is not zero: it is horizontal, and equal to that sideways component.

### Worked example: a ball thrown at 40°

Use the components you found: 11.49 m/s across and 9.642 m/s up. The ball rises until its upward speed is gone, which takes vy/g, and takes as long again to come down:

> T = 2v_y/g = 2 × 9.642 m/s ÷ 9.81 m/s² = 1.966 s
>
> R = vₓT = 11.49 m/s × 1.966 s = 22.6 m
>
> H = v_y²/(2g) = (9.642 m/s)² ÷ (2 × 9.81 m/s²) = 4.74 m

The range R is the sideways speed times the whole time in the air. The highest point H is the height a ball thrown straight up at 9.642 m/s would reach: u²/(2g) from unit 3.

![A ball thrown at 15.0 m/s and 40°: it rises to 4.74 m and lands 22.6 m away, 1.966 s later. The curve is a parabola, the shape of every throw when air can be left out.](figures/f3.svg)

Which angle throws furthest? Work the same sum at other angles, with the same 15.0 m/s:

| Angle | Range on level ground |
|---|---|
| 30° | 19.9 m |
| 40° | 22.6 m |
| 45° | 22.9 m |
| 60° | 19.9 m |

45° wins, and 30° and 60° tie. A steeper throw stays up longer but moves across more slowly; a flatter one moves across fast but lands sooner. Halfway between does best, as long as the air doesn't matter.

## Your turn

Draw the triangle or the path first. For a projectile, do the fall before anything sideways.

**With some help.** A toy car rolls off a desk 1.0 m high at 2.0 m/s. How far from the desk does it land?

1. Its downward speed at the edge is zero, so the fall is a plain drop.
2. Find the fall time with t = √(2h/g).
3. Multiply the sideways speed by that time.

**On your own.**

1. You walk 12 m north, then 5.0 m east. How far are you from where you started, and at what angle east of north?
2. A plane climbs at 250 m/s at 15° above the horizontal. What are the horizontal and vertical components of its velocity?
3. A stone is thrown horizontally at 8.0 m/s from a cliff 20 m high. How long is it in the air, and how far out does it land?
4. A ball is kicked at 20 m/s at 30° above level ground. How long is it in the air, and how far does it go?
5. A marble rolls off a table 0.75 m high and lands 0.45 m out from the edge. How fast was it rolling?

## Today

A plane's velocity over the ground is a vector sum. A plane flying north at 250 m/s through the air, in a wind blowing east at 30 m/s, moves over the ground at 250 m/s, 6.8° east of north. A pilot points the nose a little into the wind so that the sum comes out due north.

Your phone's map does the same sum with your own walk. It tracks how far you go north and how far east, and Pythagoras gives the straight-line distance it shows you.

Every fountain jet, every basketball shot and every stream from a garden hose follows the curve you just drew, for as long as the air doesn't matter much. Tilt the hose up to about 45° and the water lands furthest away.

## Read around this

**[A Pivotal History of Physics, 1632 to 1638: how things fall](com.sevenhillsstudio.mchatai://product/B23B7CFB-0907-4EC5-9D51-D9910ACF156E?applet=StoryMaker)**, chapter 6, *One, Three, Five, Seven*. How Galileo saw a thrown body as a steady sideways motion and a fall, at once. It says: “Send a ball off sideways at 20 metres a second, and after one second it is 20 metres out and has fallen about 4.9 metres, just as far as a ball dropped from rest.”

**[A Pivotal History of Physics, 1632 to 1638: how things fall](com.sevenhillsstudio.mchatai://product/B23B7CFB-0907-4EC5-9D51-D9910ACF156E?applet=StoryMaker)**, chapter 8, *What a Ramp Could Time, and What It Left Open*. What the ramp experiments settled, the shape of a throw among them. It says: “Fourth, a sideways motion and a fall go on side by side without disturbing each other, and together they trace half a parabola.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A ball rolls off the edge of a table. At the same instant, a second ball is let go from the same height, straight down, beside the table. Which hits the floor first?
   - **A.** The dropped ball: the rolling one is held up by its sideways speed
   - **B.** The rolling ball
   - **C.** Both land at the same moment
   - **D.** It depends on how fast the first ball rolls
2. Which of these is a vector?
   - **A.** A time of 5 s
   - **B.** A velocity of 5 m/s east
   - **C.** A mass of 5 kg
   - **D.** A speed of 5 m/s
3. You walk 6.0 m east, then 8.0 m north. How far are you from where you started?
   - **A.** 3.7 m
   - **B.** 2.0 m
   - **C.** 10 m
   - **D.** 14 m
4. A ball is kicked at 20 m/s at 30° above the ground. What is the horizontal component of its velocity?
   - **A.** 23 m/s
   - **B.** 10 m/s
   - **C.** 12 m/s
   - **D.** 17 m/s
5. A ball is thrown at an angle across a field. What is its velocity at the very top of its path?
   - **A.** Horizontal, equal to its sideways component
   - **B.** Straight up, but slowing
   - **C.** Zero, because it stops
   - **D.** Straight down
6. With the air left out, which launch angle sends a ball furthest across level ground?
   - **A.** 30°
   - **B.** 60°
   - **C.** As steep as you can, near 90°, because it stays up longest
   - **D.** 45°

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Vectors and scalars; adding two vectors at right angles. *Review:* Unit 3: t = √(2d/g). *Do:* Walk two sides of a rectangle (a room, a block) and measure them. Work out the straight-line distance, then pace it to check.

**Day 2.** *New:* Components: v cos θ and v sin θ. *Review:* Pythagoras for two vectors. *Do:* On paper, draw an arrow 10 cm long at 30° and measure its two components with a ruler. Compare with 10 cos 30° and 10 sin 30°.

**Day 3.** *New:* Sideways and down are independent. *Review:* Components, from memory. *Do:* Roll one coin off a table edge while you drop another from the same height. Listen for one sound or two.

**Day 4.** *New:* Where a ball rolled off a table lands. *Review:* Why the two coins land together. *Do:* Measure your table's height. Roll a marble off it and mark where it lands. Work out how fast it was rolling.

**Day 5.** *New:* Thrown at an angle: time in the air, range, highest point. *Review:* The fall first, then sideways. *Do:* Now predict: roll the marble down the same slope again, and put a cup where it should land.

**Day 6.** *New:* Nothing new: practice. *Review:* Why 45° throws furthest. *Do:* Your turn problems 1 to 5.

**Day 7.** *New:* Read around this: Galileo's half parabola. *Review:* Check yourself, with the chapter closed. *Do:* Spray a garden hose (or a water bottle) at three angles and notice which lands furthest.

## Answers

**With some help.**

> t = √(2h/g) = √(2 × 1.0 m ÷ 9.81 m/s²) = 0.452 s
>
> x = vₓt = 2.0 m/s × 0.452 s = 0.90 m

**Your turn.**

1.

> c = √(a² + b²) = √((12 m)² + (5.0 m)²) = 13 m
>
> θ = tan⁻¹(b/a) = tan⁻¹(5.0 m ÷ 12 m) = 23°

2.

> vₓ = v cos θ = 250 m/s × cos(15°) = 240 m/s
>
> v_y = v sin θ = 250 m/s × sin(15°) = 65 m/s

3.

> t = √(2h/g) = √(2 × 20 m ÷ 9.81 m/s²) = 2.02 s
>
> x = vₓt = 8.0 m/s × 2.02 s = 16 m

4.

> vₓ = v cos θ = 20 m/s × cos(30°) = 17.3 m/s
>
> v_y = v sin θ = 20 m/s × sin(30°) = 10.0 m/s
>
> T = 2v_y/g = 2 × 10.0 m/s ÷ 9.81 m/s² = 2.04 s
>
> R = vₓT = 17.3 m/s × 2.04 s = 35 m

5. This is the home experiment run backwards: the landing spot measures the speed.

> t = √(2h/g) = √(2 × 0.75 m ÷ 9.81 m/s²) = 0.391 s
>
> vₓ = x/t = 0.45 m ÷ 0.391 s = 1.2 m/s

**Check yourself.**

1. **C.** Both start falling from rest in the up-and-down direction, and both fall with g. The sideways speed carries the first ball across, but does nothing to its fall.
2. **B.** A vector has a size and a direction. Speed, mass and time have a size only, so they are scalars.
3. **C.** c = √(a² + b²) = √((6.0 m)² + (8.0 m)²) = 10 m.
4. **D.** vₓ = v cos θ = 20 m/s × cos(30°) = 17 m/s.
5. **A.** At the top the upward component is zero for an instant, but the sideways component never changed.
6. **D.** A steeper throw stays up longer but moves across more slowly. 45° balances the two; 30° and 60° tie below it.

Next, in unit 5, the question changes from how things move to why: forces, and what happens when they balance.
