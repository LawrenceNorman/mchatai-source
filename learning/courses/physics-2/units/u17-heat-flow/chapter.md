<!-- Made from learning/courses/physics-2/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 17 · How heat gets around

*After this unit you can name the three ways heat travels, explain why metal feels colder than wood at the same temperature, and work out the heat lost through a wall and the heat you glow away.*

**From maths you'll use:** kelvin, from unit 14; powers: a number to the fourth is the number times itself four times; area as length times width.

## The problem

On a cold morning the bathroom tiles feel freezing under bare feet, and the bath mat beside them doesn't. Hot air from a heater ends up at the ceiling. And on a clear night, a car left outside can frost over even when the air stays just above freezing.

Unit 14 said heat flows from hotter to colder. This unit is about how it gets there, and how fast. There are only three ways, and once you can tell them apart, a lot of houses, clothes and weather make sense.

## Predict first

A steel spoon and a wooden spoon have sat in the same drawer all night. You pick up both. The steel one feels colder. Which is at the lower temperature?

- **A.** Neither: they are at the same temperature
- **B.** The steel spoon, because metal is naturally colder
- **C.** The wooden spoon, because wood warms more slowly
- **D.** The steel spoon, because it holds the cold

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## The idea: three ways heat travels

Heat moves in three ways: by conduction through a material, by convection in a moving fluid, and by radiation, which needs nothing at all.

Conduction is jiggling passed along. Hold one end of a metal rod in a flame and the molecules there jiggle harder. They knock into their neighbours, which knock into theirs, and the jiggling works its way along the rod to your hand. Nothing moves along the rod except the energy. How well a material passes heat along is its thermal conductivity, k. Metals are excellent conductors, because they have electrons free to roam that carry energy quickly. Wood, plastic, cloth and above all still air are poor ones, which is to say good insulators.

Convection is heat carried by a moving liquid or gas. Warm air near a heater expands, becomes less dense, and floats up, just as a block of wood floats up through water in Book 1, unit 12. Cooler air sinks to take its place and is warmed in turn. The circulating air carries energy round the room. The same circling stirs a pot of soup on the stove, and drives the winds.

Radiation needs no material at all. Every object gives off light. At room temperature the light is infrared, too long in wavelength for your eyes to see, but your skin feels it: stand near a fire, or a sunny wall, and the warmth on your face arrives as infrared. The Sun's energy crosses 150 million kilometres of empty space this way.

### Why metal feels cold

Now the prediction. After a night in the drawer, both spoons are at the drawer's temperature, in thermal equilibrium with it. They feel different because your skin doesn't measure temperature. Your skin feels how fast heat leaves it, not the temperature of what it touches.

Touch steel and it conducts heat out of your fingers very quickly, so the skin there cools fast and feels cold. Wood conducts so poorly that the skin it touches hardly cools at all. The common wrong idea is that metal is somehow colder by nature. On a hot day the same metal spoon, left in the sun, feels hotter than the wooden one, for the same reason: it conducts heat into you faster. The tiles and the bath mat are the same story.

## Heat through a wall

How fast does heat conduct through a slab, such as a wall or a window? Four things matter. A bigger area lets more through. A bigger temperature difference across it pushes more through. A thicker slab lets less through. And the material matters, through k. The power conducted through a slab is P = kAΔT/d.

Here d is the thickness, A the area and ΔT the difference in temperature from one face to the other. P is in watts, so this is how fast your heating has to work to keep up.

### Worked example: heat through an insulated wall

A 10 m² stretch of wall is filled with 10 cm of glass wool. Inside it is 20 °C, outside 0 °C. The temperature difference, and the power conducted:

> ΔT = T₁ − T₂ = 20 °C − 0 °C = 20 °C
>
> P = kAΔT/d = 0.040 W/(m·K) × 10 m² × 20 °C ÷ 10 cm = 80 W

Your heating must supply 80 W just to make up for that one stretch of wall, about as much as an old light bulb.

![Heat conducts through a wall filled with 10 cm of glass wool, from the warm side at 20 °C to the cold side at 0 °C. Over 10 m², 80 W gets through.](figures/f1.svg)

Glass conducts about twenty times as well as glass wool, and the window is twenty-five times thinner. If its two faces really were at 20 °C and 0 °C, a window the size of that wall would leak 40,000 W. It doesn't, quite: thin layers of still air cling to both faces, and still air is a far better insulator than glass. Most of the temperature drop happens across those air layers, which is why the inside face of a window is cold to touch, and why it mists up.

That's also the idea of double glazing: two panes with a sealed layer of air or gas between them. A gap of 12 mm of still air across the same area would let through 430 W. Clothes, feathers and fur work the same way: they trap air and stop it moving, so it can't carry heat away by convection, and air itself conducts very little.

## Everything glows

How much does a thing radiate? It depends steeply on its temperature. Everything gives out radiation, P = σAT⁴, with T in kelvin. Here σ (the Greek letter sigma) is the Stefan–Boltzmann constant, 5.67 × 10⁻⁸ W/(m²·K⁴), and A is the area of the surface. (This is for a surface that is a perfect radiator; skin is very close to one in the infrared, and shiny metal is a poor one.) The fourth power is what makes it steep: double the kelvin temperature and the radiated power goes up sixteen times.

You radiate, and so do the walls around you. What you lose is the difference.

### Worked example: the heat you glow away

Your skin is at about 34 °C, and an adult's skin has an area of about 1.8 m². The walls of the room are at 20 °C. In kelvin:

> T = 34 °C = 307 K
>
> T = 20 °C = 293 K

What you radiate, and what the walls radiate onto you:

> P(out) = σAT⁴ = (5.67 × 10⁻⁸ W/(m²·K⁴)) × 1.8 m² × (307 K)⁴ = 910 W
>
> P(in) = σAT⁴ = (5.67 × 10⁻⁸ W/(m²·K⁴)) × 1.8 m² × (293 K)⁴ = 750 W

The difference is your net loss:

> P(net) = P(out) − P(in) = 910 W − 750 W = 160 W

That is more than your body makes sitting still, which is why a room at 20 °C feels cool with no clothes on. Clothes cut the loss because their outside is cooler than your skin.

![The power one square metre of a perfect radiator gives out, against its temperature in kelvin. It climbs as the fourth power: the room's walls at 293 K and your skin at 307 K are close together on the curve, but a hot stove ring would be far off the top.](figures/f2.svg)

That's why a room with cold walls feels chilly even when the air is warm, and why a car frosts over on a clear night. Its roof radiates up into the clear sky, which sends very little back, and loses heat faster than the air can bring it in. A cloud overhead radiates back, so cloudy nights are milder.

## Your turn

For conduction, P = kAΔT/d with d in metres. For radiation, P = σAT⁴ with T in kelvin.

**With some help.** A 2.0 m² loft hatch is covered with 5.0 cm of glass wool. The house is at 20 °C and the loft at −10 °C. How much power is lost through it?

1. Find the temperature difference across the insulation.
2. Put k, A, ΔT and d (in metres) into P = kAΔT/d.

**On your own.**

1. A loft floor of 20 m² has 20 cm of glass wool. The house is at 20 °C, the loft at 5.0 °C. How much power gets through?
2. The insulated wall in the first worked example is given twice the thickness of glass wool. How much power gets through now?
3. A stove's hot plate of 0.50 m² glows at 1200 K. Taking it as a perfect radiator, what power does it radiate?
4. How many times as much does the plate radiate at 1200 K as at 600 K?

## Today

A thermal camera, and some phones that can take one as an attachment, see infrared. They show a house's heat leaking out round its windows and doors, or a person as a bright shape against cooler walls. The colours are temperatures, read from how brightly each surface glows, through P = σAT⁴.

Energy advice in many countries starts with loft insulation, for the reason in the problem above: heat rises by convection inside the house, the ceiling is warm, and a thin layer of insulation lets a lot through.

Weather forecasts warn of frost on clear, calm nights. With no cloud to radiate back and no wind to stir warm air down, the ground and cars radiate their heat to the sky, and can drop below freezing while the air a metre up stays above it.

## Read around this

**[A Pivotal History of Physics, 1798: weighing the Earth](com.sevenhillsstudio.mchatai://product/EBC26534-BAF5-4E82-9391-14E90A5702EB?applet=StoryMaker)**, chapter 1, *A Shut Room in a Garden at Clapham*. Why Henry Cavendish shut his gravity experiment in a sealed room and watched it from outside: the warmth of his own body would have set the air moving. It says: “Of all such disturbances, heat and cold were the hardest to guard against, for a case warmer on one side would set the air inside it circling and tug the arm aside.”

**[A Pivotal History of Physics, 1798: weighing the Earth](com.sevenhillsstudio.mchatai://product/EBC26534-BAF5-4E82-9391-14E90A5702EB?applet=StoryMaker)**, chapter 4, *A Rod, a Wire and a Room Kept Shut*. Convection described as it happens: warm air thinning, getting lighter, and moving. It says: “If one side of the case was warmer than the other, the air against it would be rarefied, made thinner and lighter.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A steel spoon and a wooden spoon have sat in the same drawer all night. You pick up both. The steel one feels colder. Which is at the lower temperature?
   - **A.** The steel spoon, because metal is naturally colder
   - **B.** The wooden spoon, because wood warms more slowly
   - **C.** The steel spoon, because it holds the cold
   - **D.** Neither: they are at the same temperature
2. A radiator under a window warms a whole room, even the far corner. Mostly, how does its heat get there?
   - **A.** By convection: warm air rises, crosses the ceiling and circulates
   - **B.** By conduction through the air
   - **C.** Through the floor, by conduction
   - **D.** By radiation alone
3. Bathroom tiles feel colder than the bath mat beside them. Both have been in the room all night. Why?
   - **A.** The tiles conduct heat out of your feet faster
   - **B.** The tiles hold the cold from the night
   - **C.** The tiles are at a lower temperature
   - **D.** The bath mat makes its own heat
4. A 5.0 m² wall has 8.0 cm of glass wool, with a temperature difference of 25 K across it. How much power gets through?
   - **A.** 63 W
   - **B.** 13 W
   - **C.** 0.40 W
   - **D.** 0.63 W
5. A stove ring is heated from 300 K to 600 K. How much more power does it radiate?
   - **A.** Eight times as much
   - **B.** Twice as much
   - **C.** Four times as much
   - **D.** Sixteen times as much
6. How does the Sun's energy reach the Earth?
   - **A.** By convection through space
   - **B.** By conduction through space
   - **C.** It can't: space is empty, so we feel only the Sun's light, not its heat
   - **D.** By radiation, which needs no material

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Three ways heat travels: conduction, convection, radiation. *Review:* Unit 14: heat is energy on the move. *Do:* Find one example of each in your kitchen. A pan handle, the air over the toaster, and the warmth on your hand near the oven door.

**Day 2.** *New:* Skin feels the flow of heat, not temperature. *Review:* Which of the three ways crosses empty space? *Do:* Touch a metal spoon, a wooden spoon, a glass and a towel that have all been in the same room. Rank them by how cold they feel: that's their order of conducting.

**Day 3.** *New:* P = kAΔT/d. *Review:* Why metal feels cold. *Do:* Measure a window in your home with a tape measure. Work out its area.

**Day 4.** *New:* Still air insulates: windows, double glazing, clothes. *Review:* P = kAΔT/d: what does twice the thickness do? *Do:* On a cold day, touch the inside of a window and then the wall beside it. The window is colder: less insulation.

**Day 5.** *New:* P = σAT⁴, in kelvin. *Review:* Why a window's inside face is cold. *Do:* Hold your palm near your cheek without touching. You can feel your own infrared, and your cheek's.

**Day 6.** *New:* Nothing new: practice. *Review:* Your net loss by radiation: what you give out minus what the walls give back. *Do:* Your turn problems 1 to 4, and the loft hatch.

**Day 7.** *New:* Read around this: why Cavendish shut the door. *Review:* Check yourself, with the chapter closed. *Do:* Check the forecast for a clear, calm night, and look for frost the next morning on car roofs and grass.

## Answers

**With some help.**

> ΔT = T₁ − T₂ = 20 °C − (−10 °C) = 30 °C
>
> P = kAΔT/d = 0.040 W/(m·K) × 2.0 m² × 30 °C ÷ 5.0 cm = 48 W

**Your turn.**

1.

> ΔT = T₁ − T₂ = 20 °C − 5.0 °C = 15 °C
>
> P = kAΔT/d = 0.040 W/(m·K) × 20 m² × 15 °C ÷ 20 cm = 60 W

2. Twice the thickness, half the loss: one reason insulation is the cheapest heating there is.

> P = kAΔT/(2d) = 0.040 W/(m·K) × 10 m² × 20 °C ÷ (2 × 10 cm) = 40 W

3.

> P = σAT⁴ = (5.67 × 10⁻⁸ W/(m²·K⁴)) × 0.50 m² × (1200 K)⁴ = 59 kW

4. Twice the temperature, sixteen times the power.

> ratio = (T/T)⁴ = (1200 K ÷ 600 K)⁴ = 16

**Check yourself.**

1. **D.** After a night in the same drawer both are at the drawer's temperature, in thermal equilibrium. The steel feels colder because it conducts heat out of your skin much faster, and your skin senses that flow.
2. **A.** Still air conducts heat very poorly. Air warmed at the radiator expands, rises, and circulates round the room, carrying the energy with it.
3. **A.** Both are at room temperature. Tile conducts heat much better than a fluffy mat full of trapped air, so it pulls heat out of your skin faster, and skin feels that flow.
4. **A.** P = kAΔT/d = 0.040 W/(m·K) × 5.0 m² × 25 K ÷ 8.0 cm = 63 W.
5. **D.** Radiated power goes as T⁴. Doubling the kelvin temperature multiplies it by 2 × 2 × 2 × 2 = 16.
6. **D.** Space is almost empty, so there is nothing to conduct or to carry heat by convection. Radiation needs nothing at all.

Next, in unit 18, electric charge: the stuff a rubbed balloon picks up, and the force between two charges, which turns out to look just like gravity, only far stronger.
