<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 32 · Light comes in lumps: photons

*After this unit you can work out the energy of one photon from its wavelength or frequency, E = hf = hc/λ, predict whether a light can free electrons from a metal, and say why ultraviolet burns and radio doesn't.*

**From maths you'll use:** frequency and wavelength, c = fλ, from units 13 and 26; the electron volt, from unit 19; powers of ten.

## The problem

Book 2 ended with a question. A radio station sends out tens of thousands of watts, and its waves pass through you all day without harm. A few minutes of ultraviolet sunlight, far less energy in all, can burn your skin. Why should short waves do damage that long ones can't, however strong?

A second puzzle had been waiting since the 1880s. Shine light on a clean metal and it can knock electrons out of the surface. If light is a wave, a brighter light should shake the electrons harder, and any colour should work if it is bright enough. That's not what happens. From caesium, the easiest metal, green and blue light free electrons, even when very dim, but red light frees none, however bright.

## Predict first

Red light shines on a clean caesium plate, and no electrons come out. You make the red light ten times brighter. What happens?

- **A.** Still no electrons come out
- **B.** Electrons come out: brighter light carries more energy
- **C.** Electrons come out, but only after a while
- **D.** Fewer electrons come out than before

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## The idea: lumps of light

In 1905 Einstein proposed an answer. Light carries its energy in lumps, which we now call photons. Each photon carries an energy E = hf, where h is Planck's constant. Max Planck had found the number five years earlier, explaining the glow of hot things; it is 6.626 × 10⁻³⁴ J·s, tiny, which is why the lumps went unnoticed. Using c = fλ, the energy can be written E = hc/λ: the shorter the wavelength, the bigger the lump.

Brighter light means more photons each second, not bigger photons. The common wrong idea is that brighter light gives each electron more energy, so a bright enough light of any colour will free electrons.

### Worked example: one photon of red light

Red light of wavelength 650 nm has a frequency of

> f = c/λ = (2.998 × 10⁸ m/s) ÷ 650 nm = 461 THz

so each photon carries

> E = hf = (6.626 × 10⁻³⁴ J·s) × 461 THz = 3.05 × 10⁻¹⁹ J
>
> E = (3.05 × 10⁻¹⁹ J) = 1.90 eV

A photon of red light carries less than a millionth of a millionth of a millionth of a joule. That's why light seems smooth: even a weak beam is a flood of photons.

> N = P/E = 1.0 mW ÷ (3.05 × 10⁻¹⁹ J) = 3.3 × 10¹⁵ a second

A 1.0 mW laser pointer sends out that many photons every second.

## A handy shortcut

Photon energies come out neatly in electron volts. Work out hc once, in electron volts times nanometres:

> hc = (6.626 × 10⁻³⁴ J·s) × (2.998 × 10⁸ m/s) = 1240 eV·nm

and then a photon's energy in electron volts is 1240 eV·nm divided by its wavelength in nanometres.

### Worked example: green, blue and ultraviolet

With the shortcut:

> E = hc/λ = 1240 eV·nm ÷ 532 nm = 2.33 eV
>
> E = hc/λ = 1240 eV·nm ÷ 450 nm = 2.76 eV
>
> E = hc/λ = 1240 eV·nm ÷ 300 nm = 4.13 eV

Visible photons carry about 2 to 3 electron volts; ultraviolet, more.

## Freeing electrons

Electrons are held inside a metal. The least energy it takes to pull one out through the surface is the metal's work function, written φ, the Greek letter phi. For caesium it is 2.14 eV. An electron takes one photon or none, so the light frees electrons only if hf is more than φ. Whatever is left over becomes the electron's kinetic energy as it leaves:

KE = hf − φ

This is the photoelectric effect, and Einstein's account of it, not relativity, is what won him the Nobel Prize.

### Worked example: light on caesium

Red photons carry 1.90 eV, less than caesium's 2.14 eV: no electrons, however bright the light. Green and blue:

> KE = E − φ = 2.33 eV − 2.14 eV = 0.19 eV
>
> KE = E − φ = 2.76 eV − 2.14 eV = 0.62 eV

The longest wavelength that works, where hc/λ just equals φ:

> λ₀ = hc/φ = 1240 eV·nm ÷ 2.14 eV = 579 nm

![The greatest energy of electrons freed from caesium, against the light's frequency. Below 517 THz (red light, at 461 THz, is below it) nothing comes out, however bright. Above it, the energy climbs in a straight line whose slope is Planck's constant.](figures/f1.svg)

Brighter light frees more electrons each second, but not faster ones. Shorter wavelengths free faster ones. And below the threshold, at wavelengths longer than 579 nm, nothing comes out at all, however bright the light. Every one of these was measured, by the American physicist Robert Millikan, who had set out to prove Einstein wrong and ended by confirming him.

## Why ultraviolet burns

Now the first puzzle. Damage to skin means breaking the bonds that hold a molecule together, and breaking a bond takes a few electron volts, delivered to that one molecule. A molecule takes photons one at a time, just as the electron in the metal did.

A radio photon at 100 MHz carries 4.14 × 10⁻⁷ eV. Billions of billions of them change nothing, because none can break a bond. An ultraviolet photon at 300 nm carries 4.13 eV, enough to break one. What matters for damage is the energy of each photon, not how many there are. That's why ultraviolet burns, why X-rays and gamma rays are more dangerous still, and why the radio waves from a phone, a Wi-Fi router or a microwave oven cannot break molecules apart, however many there are. (A microwave oven heats food by shaking water molecules as a whole, which is heating, not breaking.)

## Wave, or lumps?

Book 2 showed light behaving as a wave, bending and spreading and adding up. This unit shows it arriving in lumps. Both are true. Light travels like a wave, and gives up its energy in lumps, one photon at a time. Unit 34 shows that electrons, which you've thought of as particles, do exactly the same thing in reverse.

## Your turn

E = hf = hc/λ; in electron volts, 1240 eV·nm divided by the wavelength in nanometres. Freed electrons: KE = hf − φ, if hf is bigger than φ.

**With some help.** Yellow-green light of wavelength 550 nm shines on caesium. Does it free electrons, and if so with how much energy at most?

1. Work out the photon's energy with the shortcut.
2. Compare it with caesium's work function.
3. If it is bigger, subtract: KE = E − φ.

**On your own.**

1. A violet laser has wavelength 405 nm. What energy does each photon carry, and what is the greatest energy of the electrons it frees from caesium?
2. Wi-Fi uses radio waves at 2.4 GHz. What energy does each photon carry?
3. What is the energy of a photon at the violet edge of the visible, 400 nm, in electron volts and in joules?
4. A 5.0 mW green laser pointer shines at 532 nm. How many photons does it send out each second?

## Today

Your phone's camera counts photons. Each of its millions of pixels is a patch of silicon in which a photon can free an electron, and silicon needs only about 1.1 eV, so it answers to wavelengths out to about 1100 nm, into the infrared your eyes can't see.

Sunscreen works by absorbing ultraviolet photons before they reach your skin. The UV index on a weather app measures how many of the most energetic ones are getting through.

Very sensitive light detectors, used in medical scanners and in telescopes, can register a single photon. So can the rod cells in your own eyes, after half an hour in the dark.

## Read around this

A Pivotal History of Physics stops at 1850, half a century before light was found to come in lumps. These articles tell this part:

**[Photoelectric effect](https://en.wikipedia.org/wiki/Photoelectric_effect)**, on Wikipedia. The puzzle, Einstein's lumps, and Millikan's measurements that confirmed them.

**[Photon](https://en.wikipedia.org/wiki/Photon)**, on Wikipedia. The lump of light: its energy, its momentum, and how it behaves as both wave and particle.

**[Planck constant](https://en.wikipedia.org/wiki/Planck_constant)**, on Wikipedia. Planck's number, how he found it in the glow of hot things, and its exact value today.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Red light shines on a clean caesium plate, and no electrons come out. You make the red light ten times brighter. What happens?
   - **A.** Fewer electrons come out than before
   - **B.** Still no electrons come out
   - **C.** Electrons come out, but only after a while
   - **D.** Electrons come out: brighter light carries more energy
2. You turn a lamp up so it is twice as bright, keeping its colour. What changes about its photons?
   - **A.** Their wavelength halves
   - **B.** There are twice as many each second; each carries the same energy
   - **C.** Each carries twice the energy
   - **D.** They travel twice as fast
3. What energy, in electron volts, does a photon of wavelength 500 nm carry?
   - **A.** 0.403 eV
   - **B.** 0.248 eV
   - **C.** 3.31 × 10⁻⁴⁰ eV
   - **D.** 2.48 eV
4. Red light frees no electrons from caesium. Why doesn't a much brighter red light work?
   - **A.** Each red photon has too little energy, and an electron takes one photon at a time
   - **B.** Bright red light is reflected by the metal
   - **C.** It does work, if you wait long enough for the energy to build up
   - **D.** Red light is too slow to reach the electrons
5. A radio mast sends out far more energy than a few minutes of ultraviolet sunlight delivers to your skin. Why can the ultraviolet burn and the radio can't?
   - **A.** Ultraviolet light is brighter than radio
   - **B.** Radio waves are absorbed by the air before they reach you
   - **C.** Each ultraviolet photon carries enough energy to break a bond; no radio photon does
   - **D.** Radio waves pass through you too fast to do damage
6. Which carries more energy per photon: blue light or red light?
   - **A.** Both the same: all light travels at c
   - **B.** Blue, because its wavelength is shorter
   - **C.** Red, because its wavelength is longer
   - **D.** It depends on how bright each is

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Light comes in lumps: photons, each with E = hf. *Review:* Book 2, unit 26: the electromagnetic spectrum. *Do:* Point a TV remote at your phone's camera and press a button. The camera shows the infrared flashes your eyes can't see.

**Day 2.** *New:* E = hc/λ, and the shortcut in electron volts. *Review:* Why brighter isn't bigger. *Do:* Work out the photon energies of your screen's three colours: red about 610 nm, green about 540 nm, blue about 460 nm.

**Day 3.** *New:* The photoelectric effect: KE = hf − φ. *Review:* The shortcut. *Do:* Write the predict question's answer in your own words: why ten times brighter red light still frees nothing.

**Day 4.** *New:* Why ultraviolet burns and radio doesn't. *Review:* The threshold wavelength for caesium. *Do:* Check today's UV index on your weather app. A high number means many of the most energetic photons are getting through.

**Day 5.** *New:* Wave and lumps: both true. *Review:* Why radio can't break molecules. *Do:* Sit by a closed window in the sun. Ordinary window glass stops most of the ultraviolet that burns, though not all of it.

**Day 6.** *New:* Nothing new: practice. *Review:* E = hf and KE = hf − φ. *Do:* Your turn problems 1 to 4, and the yellow-green light.

**Day 7.** *New:* Read around this: photons and the photoelectric effect. *Review:* Check yourself, with the chapter closed. *Do:* Explain to someone why their phone's Wi-Fi can't burn them the way sunlight can.

## Answers

**With some help.**

> E = hc/λ = 1240 eV·nm ÷ 550 nm = 2.25 eV
>
> KE = E − φ = 2.25 eV − 2.14 eV = 0.11 eV

**Your turn.**

1.

> E = hc/λ = 1240 eV·nm ÷ 405 nm = 3.06 eV
>
> KE = E − φ = 3.06 eV − 2.14 eV = 0.92 eV

2.

> E = hf = (6.626 × 10⁻³⁴ J·s) × 2.4 GHz = 9.9 × 10⁻⁶ eV

3.

> E = hc/λ = 1240 eV·nm ÷ 400 nm = 3.10 eV
>
> E = 3.10 eV = 4.97 × 10⁻¹⁹ J

4.

> E = hc/λ = 1240 eV·nm ÷ 532 nm = 3.73 × 10⁻¹⁹ J
>
> N = P/E = 5.0 mW ÷ (3.73 × 10⁻¹⁹ J) = 1.3 × 10¹⁶ a second

**Check yourself.**

1. **B.** Light comes in lumps. Brighter red light sends more photons, but each still has too little energy to free an electron, and an electron can't save up the energy of several.
2. **B.** A photon's energy depends only on its frequency, E = hf. Brightness is how many arrive each second.
3. **D.** E = hc/λ = 1240 eV·nm ÷ 500 nm = 2.48 eV.
4. **A.** A red photon carries 1.90 eV, less than caesium's 2.14 eV. However many arrive, no single one is enough.
5. **C.** A radio photon carries about 4.14 × 10⁻⁷ eV; breaking a bond takes a few electron volts, and an ultraviolet photon has 4.13 eV.
6. **B.** E = hc/λ: the shorter the wavelength, the bigger the lump. Blue at 450 nm is 2.76 eV; red at 650 nm is 1.90 eV.

Next, in unit 33, photons from atoms: why every element glows in its own colours, and how hydrogen's red line comes out of a ladder of energy levels.
