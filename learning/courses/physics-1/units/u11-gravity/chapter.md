<!-- Made from learning/courses/physics-1/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 11 · Gravity and orbits

*After this unit you can work out the pull between any two masses, how much weaker gravity is up high, and how fast and how often a satellite goes round.*

**From maths you'll use:** scientific notation, from unit 1, with multiplying and dividing powers of ten; squares, square roots and a cube root (a calculator's x^(1/3) key); π and the circumference of a circle (2πr).

## The problem

The space station circles the Earth about 400 km up, and the astronauts inside float. Does gravity stop somewhere on the way up? If it doesn't, why don't they fall? And why does the station have to go so fast?

Unit 7 said that anything going round a circle needs a pull toward the centre. For the Moon, a satellite or the station, that pull is gravity. This unit gives the rule for how strong it is, anywhere.

## Predict first

The space station flies about 400 km above the ground, where astronauts float. How strong is the Earth's pull up there, compared with at the ground?

- **A.** Zero: that's why they float
- **B.** About 0.89 of its strength at the ground
- **C.** About half
- **D.** About a hundredth

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Newton's law of gravity

Every mass pulls on every other mass with a force F = Gm₁m₂/r². Here m₁ and m₂ are the two masses, r is the distance between their centres, and G is the gravitational constant, the same everywhere: 6.674 × 10⁻¹¹ N·m²/kg². It is tiny, which is why you don't feel the pull of the person next to you.

### Worked example: two people

Two people of 70 kg and 60 kg stand 1.0 m apart:

> F = Gm₁m₂/r² = (6.674 × 10⁻¹¹ N·m²/kg²) × 70 kg × 60 kg ÷ (1.0 m)² = 2.8 × 10⁻⁷ N

That's less than the weight of a grain of sand.

To feel gravity, one of the masses has to be enormous. Put in the Earth's mass and radius, and the pull on each kilogram at the surface, F/m, is g itself:

g = GM/R²

> g = GM/R² = (6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg) ÷ (6.371 × 10⁶ m)² = 9.82 m/s²

That's the 9.81 m/s² you've used since unit 3, from the Earth's mass and size. The small difference comes from the Earth's spin and its shape, which this book leaves out.

## Twice as far, a quarter of the pull

The r² at the bottom of Newton's law is the important part. Twice as far from the centre, the pull is a quarter as strong. Three times as far, a ninth. This is called an inverse square law, and light and sound spread out the same way.

The distance is from the Earth's centre, not from the ground. So 400 km up, you are only a little farther out than at the surface, and g has fallen by the square of that ratio:

> h = 400 km = 4.0 × 10⁵ m
>
> r = R + h = (6.371 × 10⁶ m) + (4.0 × 10⁵ m) = 6.77 × 10⁶ m
>
> (R/r)² = ((6.371 × 10⁶ m) ÷ (6.77 × 10⁶ m))² = 0.89
>
> g = g(R/r)² = 9.81 m/s² × 0.89 = 8.7 m/s²

![How the Earth's pull falls off with distance from its centre. At the ground, 6.371 × 10⁶ m out, it is 9.81 m/s²; at the space station it is 8.7 m/s²; at the GPS satellites it is only 0.56 m/s².](figures/f1.svg)

The pull at the station is 0.89 of what it is at the ground. Gravity hasn't gone. The common wrong idea is that astronauts float because there's no gravity in space.

## The idea: an orbit is falling around

In a circular orbit, gravity supplies exactly the pull toward the centre that the circle needs. Set Newton's pull per kilogram equal to unit 7's v²/r: GM/r² = v²/r. Multiply both sides by r and take the square root:

v = √(GM/r)

### Worked example: the space station

The station is 6.77 × 10⁶ m from the Earth's centre. Its speed and the time for one trip round:

> v = √(GM/r) = √((6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg) ÷ (6.77 × 10⁶ m)) = 7670 m/s
>
> v = 7670 m/s = 7.7 km/s
>
> T = 2πr/v = 2 × π × (6.77 × 10⁶ m) ÷ 7670 m/s = 5500 s
>
> T = 5500 s = 92 min

About 7.7 km/s: across the Atlantic in a quarter of an hour, and round the world in about an hour and a half.

![The space station in orbit. Gravity pulls it toward the Earth's centre; its velocity, 7.7 km/s, is along the orbit. It falls all the time, but around the Earth, not toward the ground.](figures/f2.svg)

Now the floating. The station is falling toward the Earth all the time, at 8.7 m/s². But it's also moving sideways so fast that, as it falls, the ground curves away beneath it, and it never gets any closer. Everything inside falls with it, at the same rate. Nothing presses the astronauts against the floor, so a scale under them would read zero, like the lift with its cable cut in unit 6. Astronauts float because they and their station are falling together, all the time.

### Higher orbits are slower

The formula says that farther out, the orbit is slower, and it's also longer, so the period grows fast. Put v = 2πr/T into v² = GM/r and rearrange: T = 2π√(r³/GM). That's Kepler's rule, a period squared in step with a distance cubed, now with numbers in it.

The GPS satellites fly 20,200 km up:

> h = 20,200 km = 2.02 × 10⁷ m
>
> r = R + h = (6.371 × 10⁶ m) + (2.02 × 10⁷ m) = 2.66 × 10⁷ m
>
> T = 2π√(r³/(GM)) = 2 × π × √((2.66 × 10⁷ m)³ ÷ ((6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg))) = 43,200 s
>
> T = 43,200 s = 12.0 hours

They go round twice a day, as GPS.gov says. The receiver in your phone times signals from at least four of them to find where you are.

## Your turn

Distances in Newton's law are from the centre of the planet. Keep powers of ten in scientific notation, and do the units with them.

**With some help.** A communications satellite should go round once in the time the Earth turns once, 23.9345 hours, so it stays over one spot. How far from the Earth's centre must it be, and how high above the ground?

1. Square T = 2π√(r³/GM) and rearrange: r³ = GMT²/(4π²). Turn T into seconds first.
2. Take the cube root to get r.
3. Subtract the Earth's radius for the height.

**On your own.**

1. Cavendish's goal: find the mass of the Earth from g, its radius 6.371 × 10⁶ m and G.
2. The Moon's mass is 7.35 × 10²² kg and its radius 1.74 × 10⁶ m. What is g on the Moon, and what fraction is that of the Earth's?
3. How strong is g at 3 times the Earth's radius from its centre?
4. A satellite circles 4.2 × 10⁷ m from the Earth's centre. What are its speed and its period?
5. Newton's test. The Moon circles 3.844 × 10⁸ m from the Earth's centre once every 27.32 days. Work out its acceleration toward the Earth from v²/r. Then work out g(R/r)², the pull the inverse square law predicts at that distance. Do they agree?

## Today

Every satellite you rely on keeps the rules in this unit. Weather and TV satellites sit in the orbit of the guided problem, 35,800 km up, turning with the Earth, so a dish on a roof can point one way for years. GPS satellites, twice a day round, tell your phone where it is. Low satellites, like the space station and the ones that beam internet down to remote places, go round in about an hour and a half.

Measuring g very precisely from orbit shows where the Earth's mass sits. Twin satellites flying one behind the other measure tiny changes in their gap as they pass over mountains, ice sheets and underground water.

## Read around this

**[A Pivotal History of Physics, 1666 to 1687: the laws of motion and the Moon test](com.sevenhillsstudio.mchatai://product/CEA37D37-6DE5-4FB9-802B-0D709A3A896B?applet=StoryMaker)**, chapter 5, *Fifteen Feet in a Minute, Fifteen in a Second*. How Newton showed that the pull that drops an apple is the pull that holds the Moon. It says: “An apple dropped there seems to float, because the apple, the astronaut and the station are all falling together, not toward the Earth but around it.”

**[A Pivotal History of Physics, 1666 to 1687: the laws of motion and the Moon test](com.sevenhillsstudio.mchatai://product/CEA37D37-6DE5-4FB9-802B-0D709A3A896B?applet=StoryMaker)**, chapter 7, *What One Pull Settled, and What It Left Open*. What the law of gravity let people work out, from the station to GPS. It says: “At 250 miles up, where crews orbit, NASA puts the pull at 88.8 percent of what it is at the ground, and a station there is falling around the Earth all the time.”

**[A Pivotal History of Physics, 1798: weighing the Earth](com.sevenhillsstudio.mchatai://product/EBC26534-BAF5-4E82-9391-14E90A5702EB?applet=StoryMaker)**, chapter 8, *Lesson: The Pull Between Two Masses*. Cavendish's measurement of G, and how it weighed the Earth. It says: “Turned round, it gives the mass of the Earth, M = g × R squared ÷ G.”

**[A Pivotal History of Physics, 1609 to 1619: the planets' own rules](com.sevenhillsstudio.mchatai://product/A4535FC4-32E9-498F-9043-21CF38104A5C?applet=StoryMaker)**, chapter 7, *A Year Squared, a Distance Cubed*. Kepler's rule tying a planet's year to its distance, which Newton's law explains. It says: “It holds for any two bodies going round the same centre, such as the Moon and a satellite going round the Earth.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. The space station flies about 400 km above the ground, where astronauts float. How strong is the Earth's pull up there, compared with at the ground?
   - **A.** About 0.89 of its strength at the ground
   - **B.** Zero: that's why they float
   - **C.** About half
   - **D.** About a hundredth
2. A satellite moves out to twice its distance from the Earth's centre. How strong is the Earth's pull on it now?
   - **A.** Just as strong: gravity doesn't depend on distance
   - **B.** Twice as strong
   - **C.** Half as strong
   - **D.** A quarter as strong
3. Two cars of 1000 kg each are parked 2.0 m apart, centre to centre. How hard do they pull on each other?
   - **A.** 1.7 × 10⁻⁵ N
   - **B.** 2.7 × 10⁻⁴ N
   - **C.** 3.3 × 10⁻⁵ N
   - **D.** 1.7 × 10⁻⁸ N
4. How strong is g at 2 times the Earth's radius from its centre?
   - **A.** 39 m/s²
   - **B.** 1.2 m/s²
   - **C.** 4.9 m/s²
   - **D.** 2.5 m/s²
5. Compared with the space station, how does a satellite in a much higher orbit move?
   - **A.** Faster, because it has farther to go
   - **B.** More slowly, and it takes longer to go round
   - **C.** At the same speed, because gravity is the same
   - **D.** It doesn't move: high satellites hang still
6. A scale on the floor of the space station reads zero under an astronaut. Why?
   - **A.** There is no gravity at that height
   - **B.** The astronaut and the scale are falling together, so the scale doesn't push
   - **C.** The station's air holds the astronaut up
   - **D.** The astronaut has lost mass

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Newton's law of gravity: F = Gm₁m₂/r². *Review:* Unit 10: torque and balancing. *Do:* Work out the pull between you and the person nearest you. Compare it with your weight.

**Day 2.** *New:* g = GM/R²: the Earth's mass sets g. *Review:* Why you can't feel the pull of the person next to you. *Do:* Work out g on the Moon from its mass and radius (problem 2).

**Day 3.** *New:* The inverse square: twice as far, a quarter of the pull. *Review:* g from G, M and R. *Do:* Shine a phone torch at a wall from 1 m, then 2 m. The patch of light grows to twice the width and four times the area: the same inverse square, spreading the light four times as thin.

**Day 4.** *New:* An orbit is falling around: v = √(GM/r). *Review:* g at the space station. *Do:* Work out the space station's speed and period, without looking. Then check your answers against the worked example.

**Day 5.** *New:* Higher orbits are slower: T = 2π√(r³/GM). *Review:* Why astronauts float. *Do:* Look up tonight's space station passes (NASA's Spot the Station site lists them) and watch it cross the sky. Time how long it is in view.

**Day 6.** *New:* Nothing new: practice. *Review:* Gravity, inverse square, orbits. *Do:* Your turn problems 1 to 5, and the satellite over one spot.

**Day 7.** *New:* Read around this: the apple and the Moon. *Review:* Check yourself, with the chapter closed. *Do:* Explain to someone why astronauts float, without saying there's no gravity in space.

## Answers

**With some help.**

> T = 23.9345 hours = 86164.2 s
>
> r³ = GMT²/(4π²) = (6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg) × (86164.2 s)² ÷ (4 × π²) = 7.50 × 10²² m³
>
> r = ∛(r³) = ∛(7.50 × 10²² m³) = 4.22 × 10⁷ m
>
> h = r − R = (4.22 × 10⁷ m) − (6.371 × 10⁶ m) = 35,800 km

**Your turn.**

1. Turn g = GM/R² round: M = gR²/G. Measuring G was the hard part.

> M = gR²/G = 9.81 m/s² × (6.371 × 10⁶ m)² ÷ (6.674 × 10⁻¹¹ N·m²/kg²) = 5.97 × 10²⁴ kg

2.

> g = GM/R² = (6.674 × 10⁻¹¹ N·m²/kg²) × (7.35 × 10²² kg) ÷ (1.74 × 10⁶ m)² = 1.6 m/s²
>
> fraction = 1.6 m/s² ÷ 9.81 m/s² = 0.16

3.

> g = g/k² = 9.81 m/s² ÷ 3² = 1.1 m/s²

4. About a day: this is roughly the orbit of the guided problem.

> v = √(GM/r) = √((6.674 × 10⁻¹¹ N·m²/kg²) × (5.972 × 10²⁴ kg) ÷ (4.2 × 10⁷ m)) = 3100 m/s
>
> T = 2πr/v = 2 × π × (4.2 × 10⁷ m) ÷ 3100 m/s = 85,000 s
>
> T = 85,000 s = 24 hours

5. They agree to within 1 percent. The Moon is falling toward the Earth just as an apple would, weakened by the square of the distance.

> v = 2πr/T = 2 × π × (3.844 × 10⁸ m) ÷ 27.32 days = 1020 m/s
>
> a = v²/r = (1020 m/s)² ÷ (3.844 × 10⁸ m) = 0.00271 m/s²
>
> g(R/r)² = 9.81 m/s² × ((6.371 × 10⁶ m) ÷ (3.844 × 10⁸ m))² = 0.00269 m/s²

**Check yourself.**

1. **A.** 400 km is small next to the Earth's radius of 6.371 × 10⁶ m, so the pull is nearly as strong as at the ground. They float because they are falling around the Earth, along with their station.
2. **D.** Newton's law has r² at the bottom. Twice the distance makes r² four times bigger, so the pull is a quarter.
3. **A.** F = Gmm/r² = (6.674 × 10⁻¹¹ N·m²/kg²) × 1000 kg × 1000 kg ÷ (2.0 m)² = 1.7 × 10⁻⁵ N.
4. **D.** g = g/k² = 9.81 m/s² ÷ 2² = 2.5 m/s².
5. **B.** v = √(GM/r): a bigger r gives a smaller speed. With a longer path as well, the period grows as T = 2π√(r³/GM).
6. **B.** Gravity there is nearly as strong as at the ground. Astronaut, scale and station fall together, so nothing pushes on anything: like the lift with its cable cut.

Next, in unit 12, a different kind of push: the push of the air and of water, and why some things float.
