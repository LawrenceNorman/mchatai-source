<!-- Made from learning/courses/physics-2/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 25 · Bending light: refraction and lenses

*After this unit you can say why light bends going into water or glass, work out the bend with Snell's law, find the angle beyond which light is trapped inside glass, and find where a lens makes its image.*

**From maths you'll use:** the sine of an angle, and the inverse sine, from Book 1, unit 4; the law of reflection and the normal, from unit 24; adding and turning over fractions, as for resistors in parallel in unit 21.

## The problem

A straw in a glass of water looks broken at the surface. A swimming pool looks shallower than it is, which is why pools paint their depths on the side. A magnifying glass can focus sunlight to a spot hot enough to scorch paper, and the camera in your phone puts a sharp picture of a whole room onto a chip smaller than a fingernail.

Unit 24 had light bouncing. This unit has it going through: into water and glass, where it slows down and bends. That bending is called refraction, and a lens is nothing but refraction, shaped.

## Predict first

A coin lies on the bottom of a cup of water. You look at it from the side, at a slant. Where do you see it?

- **A.** Higher up than it really is, nearer the surface
- **B.** Exactly where it is
- **C.** Lower down than it really is
- **D.** Off to one side, but at its true depth

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## The idea: light slows down, and bends

Light travels at c only in empty space. In anything else it is slower. Light slows down in water and glass, to v = c/n. The number n is the material's refractive index: 1.33 for water and 1.52 for ordinary glass. Air's is so close to 1 that we take it as 1.

> v = c/n = (2.998 × 10⁸ m/s) ÷ 1.33 = 2.25 × 10⁸ m/s
>
> v = c/n = (2.998 × 10⁸ m/s) ÷ 1.52 = 1.97 × 10⁸ m/s

Why does slowing bend it? Picture a line of marchers crossing from pavement onto mud at a slant. The marchers who reach the mud first slow down first, while the rest are still on the pavement going at full speed, and the whole line swings round. Light entering water at a slant does the same: it bends toward the normal. Coming out of water into air, it speeds up and bends away from the normal. Straight on, along the normal, it slows but doesn't bend.

Now the prediction. Light from the coin leaves the water at a slant and bends away from the normal. Your eye traces the bent ray back in a straight line, and finds the coin higher than it is. The common wrong idea is that you see things where they are because light goes straight. It does go straight, inside each material; it bends at the boundary. The straw and the shallow-looking pool are the same effect.

### Snell's law

How much does it bend? Measure the angles from the normal, as for mirrors: θ₁ on the way in, θ₂ on the way out. The bend follows Snell's law: n₁ sin θ₁ = n₂ sin θ₂. The slower side, with the bigger n, has the smaller angle.

### Worked example: a ray into water

A ray in air strikes water at 40° from the normal. Snell's law, rearranged to sin θ₂ = n₁ sin θ₁ / n₂:

> θ₂ = sin⁻¹(n₁ sin θ₁/n) = sin⁻¹(1.00 × sin(40°) ÷ 1.33) = 29°

The ray bends toward the normal, from 40° to 29°.

![A ray in air strikes water at 40° from the normal and bends toward it, to 29°. A little of the light is also reflected, at the same angle it arrived.](figures/f1.svg)

### Trapped light

Turn it round. Light inside glass, heading out into air, bends away from the normal. Tilt the ray more and more and the ray outside tilts faster, until at one angle it would leave skimming along the surface, at 90°. That angle is the critical angle, θc. Snell's law with θ₂ = 90° (whose sine is 1) gives sin θc = 1/n. Beyond the critical angle, light inside can't get out at all: it is reflected completely. That is total internal reflection.

> θc = sin⁻¹(1/n) = sin⁻¹(1 ÷ 1.52) = 41.1°
>
> θc = sin⁻¹(1/n) = sin⁻¹(1 ÷ 1.33) = 48.8°

An optical fibre is a thread of very clear glass. Light sent in at one end strikes the side at more than the critical angle, is reflected completely, strikes the far side, and so on, zigzagging along for kilometres with very little loss. Most of the internet, between cities and under the oceans, travels this way. Being in glass, it moves at c/n, not c:

> t = dn/c = 1000 km × 1.52 ÷ (2.998 × 10⁸ m/s) = 5.1 ms
>
> t = d/c = 1000 km ÷ (2.998 × 10⁸ m/s) = 3.3 ms

## Lenses

A converging lens is thicker in the middle than at the edges. Every ray that passes through it is bent toward the middle, by an amount that grows toward the edges. Rays arriving parallel to the lens's axis, from something very far away like the Sun, all meet at one point, the focus. The distance from the lens to the focus is its focal length, f. That's the magnifying glass that scorches paper: an image of the Sun, at the focus.

Rays from a nearer object, a distance dₒ from the lens, meet farther out, at the image, a distance dᵢ on the other side. A converging lens makes an image where 1/dₒ + 1/dᵢ = 1/f. Rearranged, 1/dᵢ = 1/f − 1/dₒ: work out the right side, then turn it over. The image is upside down, and its size compared with the object's, the magnification, is m = dᵢ/dₒ.

### Worked example: a lens

A lens of focal length 10 cm has a candle 15 cm in front of it. Where is the image, and how big?

> dᵢ = 1/(1/f − 1/dₒ) = 1 ÷ (1 ÷ 10 cm − 1 ÷ 15 cm) = 30 cm
>
> m = dᵢ/dₒ = 30 cm ÷ 15 cm = 2.0

A sharp, upside-down image of the candle appears on a sheet of paper held 30 cm behind the lens, twice as big as the candle.

![A converging lens of focal length 10 cm, with an object 15 cm in front of it. A ray parallel to the axis bends through the far focus F; a ray through the middle goes straight. They cross at the image, 30 cm behind the lens, upside down and 2.0 times as tall.](figures/f2.svg)

### Worked example: focusing a camera

A camera lens has a focal length of 50 mm. For a face 2.0 m away, the sensor must be at

> dᵢ = 1/(1/f − 1/dₒ) = 1 ÷ (1 ÷ 50 mm − 1 ÷ 2.0 m) = 51.3 mm

For something very far away it would sit at 50 mm. So focusing from far to 2.0 m moves the lens just 1.3 mm: why a camera can focus with tiny movements.

## Your turn

Angles from the normal. Snell's law, n₁ sin θ₁ = n₂ sin θ₂, then the inverse sine. For lenses, 1/dᵢ = 1/f − 1/dₒ, then turn it over.

**With some help.** A ray in air strikes a block of glass at 30° from the normal. At what angle does it travel inside the glass?

1. Write sin θ₂ = n₁ sin θ₁ / n₂, with n₁ = 1.00 for air and n₂ = 1.52.
2. Take the inverse sine.

**On your own.**

1. A ray in air strikes water at 60° from the normal. At what angle does it travel in the water?
2. What is the critical angle for light inside water trying to get out into air?
3. A lens of focal length 20 cm has an object 60 cm in front of it. Where is the image, and what is the magnification?
4. An undersea cable runs 6000 km across an ocean. How long does light take to travel it in the glass fibre?

## Today

Your phone's camera is a set of lenses a few millimetres across, with a focal length of a few millimetres too. To focus, a tiny motor slides the lenses a fraction of a millimetre, the shift in the camera example scaled down. The lenses are shaped so the colours focus together, because, as unit 26 will show, glass bends different colours by slightly different amounts.

Glasses and contact lenses correct the focus of your eye. Opticians write their strength in dioptres, which is one over the focal length in metres: a +2 dioptre reading lens has a focal length of half a metre.

The internet between continents runs through optical fibres on the sea bed. The delay you notice on a video call to the other side of the world is partly the light's trip through thousands of kilometres of glass at c/n.

## Read around this

**[A Pivotal History of Physics, 1676: how fast is light](com.sevenhillsstudio.mchatai://product/3C2E3925-AE48-4C50-A5B4-70240A98F268?applet=StoryMaker)**, chapter 4, *Lanterns on Two Hills, and a Moon That Keeps Time*. The Paris Observatory in 1698, where a visitor was shown the telescopes and a great burning lens. It says: “Martin Lister, a visitor there in February 1698, wrote that he was offered a look at the Moon through the Observatory's telescopes and shown a burning-glass about three feet across that set wood alight.”

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 4, *Eleven Years of Trying the Other Way*. The years Faraday spent on optical glass for telescopes, between his experiments on electricity. It says: “In it he said that glass for fine instruments, above all the telescope, was hard to make without flaws.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A coin lies on the bottom of a cup of water. You look at it from the side, at a slant. Where do you see it?
   - **A.** Off to one side, but at its true depth
   - **B.** Lower down than it really is
   - **C.** Exactly where it is
   - **D.** Higher up than it really is, nearer the surface
2. A ray of light passes from air into glass at a slant. Which way does it bend?
   - **A.** Toward the normal, because it speeds up
   - **B.** It doesn't bend; only its speed changes
   - **C.** Toward the normal, because it slows down
   - **D.** Away from the normal, because glass is denser
3. A ray in air strikes water at 50° from the normal. At what angle does it travel in the water?
   - **A.** 30°
   - **B.** 38°
   - **C.** 35°
   - **D.** 55°
4. Light travels along a glass optical fibre that bends round a corner. Why doesn't it leak out of the side?
   - **A.** It strikes the side beyond the critical angle and is totally reflected
   - **B.** Light always travels along glass, whichever way it bends
   - **C.** It does leak out, but the fibre is too thin to notice
   - **D.** The fibre is coated with a mirror on the outside
5. A magnifying glass makes a tiny bright image of the Sun on paper. Where is the paper?
   - **A.** Anywhere: the spot is always the same size
   - **B.** At the lens's focus, one focal length away
   - **C.** Touching the lens
   - **D.** Twice the focal length away

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Light slows down in water and glass: v = c/n. *Review:* Unit 24: the normal, and angles measured from it. *Do:* Put a pencil in a glass of water and look from the side. Find the angle at which it looks most broken.

**Day 2.** *New:* Bending toward the normal going in, away coming out. *Review:* Why the coin looks higher. *Do:* Put a coin in an empty mug and move your head until the rim just hides it. Have someone pour in water slowly: the coin comes into view.

**Day 3.** *New:* Snell's law: n₁ sin θ₁ = n₂ sin θ₂. *Review:* The refractive index of water and glass. *Do:* Work out the angle in water for rays striking at 20°, 40°, 60° and 80°. Notice the angle inside never reaches 50°.

**Day 4.** *New:* The critical angle and total internal reflection. *Review:* Snell's law for a ray into water at 40°. *Do:* Look up at the surface of water in a glass from below the waterline, through the side, at a steep slant. It shines like a mirror.

**Day 5.** *New:* Lenses: 1/f = 1/dₒ + 1/dᵢ. *Review:* Why fibres don't leak light. *Do:* With a magnifying glass, make an image of a bright window on a sheet of paper, across a room. Measure the lens-to-paper distance: nearly the focal length.

**Day 6.** *New:* Nothing new: practice. *Review:* Where the candle's image is. *Do:* Your turn problems 1 to 4, and the glass block.

**Day 7.** *New:* Read around this: telescopes and the burning-glass. *Review:* Check yourself, with the chapter closed. *Do:* Find your glasses' prescription, or a family member's, and turn the dioptres into a focal length: one over the dioptres, in metres.

## Answers

**With some help.**

> θ₂ = sin⁻¹(n₁ sin θ₁/n) = sin⁻¹(1.00 × sin(30°) ÷ 1.52) = 19°

**Your turn.**

1.

> θ₂ = sin⁻¹(n₁ sin θ₁/n) = sin⁻¹(1.00 × sin(60°) ÷ 1.33) = 41°

2. Underwater, look up at a slant greater than this and the surface is a mirror.

> θc = sin⁻¹(1/n) = sin⁻¹(1 ÷ 1.33) = 48.8°

3.

> dᵢ = 1/(1/f − 1/dₒ) = 1 ÷ (1 ÷ 20 cm − 1 ÷ 60 cm) = 30 cm
>
> m = dᵢ/dₒ = 30 cm ÷ 60 cm = 0.50

4.

> t = dn/c = 6000 km × 1.52 ÷ (2.998 × 10⁸ m/s) = 30 ms

**Check yourself.**

1. **D.** Light from the coin bends away from the normal as it leaves the water. Your eye traces the ray back in a straight line, to a point above the real coin.
2. **C.** Entering glass at a slant, one side of the beam slows first and the beam swings toward the normal, like marchers stepping onto mud.
3. **C.** θ₂ = sin⁻¹(n₁ sin θ₁/n) = sin⁻¹(1.00 × sin(50°) ÷ 1.33) = 35°.
4. **A.** Inside glass, light that meets the surface at more than the critical angle can't get out at all. It reflects completely and zigzags along.
5. **B.** Rays from something very far away arrive parallel and meet at the focus. The sharp image of the Sun is there, one focal length behind the lens.

Next, in unit 26, colour: why a prism splits white light into a rainbow, and how visible light turns out to be one small stretch of a much wider family, from radio to X-rays.
