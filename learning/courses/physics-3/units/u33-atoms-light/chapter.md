<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 33 · Atoms and their colours

*After this unit you can explain why each element glows in its own sharp colours, work out hydrogen's energy levels, E = −13.6 eV/n², and find the wavelength of the light from any jump between them.*

**From maths you'll use:** Coulomb's law, from unit 18; a photon's energy E = hc/λ, from unit 32; negative numbers, and subtracting them.

## The problem

Sprinkle salt into a gas flame and the flame flashes yellow. Old street lamps glowed the same yellow, from sodium. Neon signs glow red, fireworks get their reds from strontium and their greens from barium. Pass the light of a hot solid, like a lamp's filament, through a prism and you get a smooth rainbow. Pass the light of a glowing gas through it and you get something quite different.

## Predict first

Electricity is passed through a glass tube of hydrogen gas, and it glows pink. You look at its light through a prism. What do you see?

- **A.** A few sharp coloured lines, always the same ones
- **B.** A full rainbow of colours, as from sunlight
- **C.** A single pink band
- **D.** Different colours each time you switch it on

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Sharp lines

A glowing gas gives out only a few sharp colours, and every element has its own set. Seen through a prism, each colour shows as a thin bright line against the dark, so they are called spectral lines. Hydrogen, the simplest atom, gives a red line, a blue-green one and two violet ones. In 1885 a Swiss schoolteacher, Johann Balmer, found a formula that fitted their wavelengths, without any idea why it worked. The common wrong idea is that anything that glows gives out every colour of the rainbow.

## The idea: a ladder of levels

In 1913 the Danish physicist Niels Bohr put the photon of unit 32 together with the atom. His idea, which later work refined but kept, is that the electron in an atom can't have just any energy. It can have only certain energies, called energy levels, like the rungs of a ladder with nothing in between. When the electron jumps from a higher level to a lower one, it gives out one photon carrying exactly the difference:

hf = hc/λ = E(upper) − E(lower)

Because the levels are fixed, so are the differences, and so are the colours. Each element has its own ladder, so it has its own colours. The lowest rung, where the electron normally sits, is the ground state. Give the electron energy, by heating the gas or passing a current through it, and it climbs; it then falls back, rung by rung or all at once, sending out photons as it goes.

## Hydrogen's ladder

For hydrogen, Bohr could work out the rungs. Start with the ground state: one electron going round one proton at 5.29 × 10⁻¹¹ m, held by the electric pull of unit 18. From unit 7, the pull must supply the force that keeps it going round, and that fixes its kinetic energy at ke²/2r. Pulling it right away from the proton would take twice that, ke²/r, against the pull. So the energy it takes to free the electron altogether, called ionisation, is the difference:

> E = ke²/(2r) = (8.99 × 10⁹ N·m²/C²) × (1.602 × 10⁻¹⁹ C)² ÷ (2 × (5.29 × 10⁻¹¹ m)) = 2.18 × 10⁻¹⁸ J
>
> E = (2.18 × 10⁻¹⁸ J) = 13.6 eV

We count energies from a free electron at rest, so the ground state sits 13.6 eV below zero, at −13.6 eV. Bohr's rule gives the higher rungs too. Hydrogen's levels are E = −13.6 eV/n², for n = 1, 2, 3 and so on.

> E₂ = E₁/4 = (−13.6 eV) ÷ 4 = −3.40 eV
>
> E₃ = E₁/9 = (−13.6 eV) ÷ 9 = −1.51 eV
>
> E₄ = E₁/16 = (−13.6 eV) ÷ 16 = −0.850 eV

![Hydrogen's energy levels, worked out from E = −13.6 eV/n², with three jumps and the light they give out. The rungs crowd together near zero, where the electron is free.](figures/f1.svg)

### Worked example: hydrogen's red and blue-green lines

The jump from n = 3 to n = 2 gives out

> ΔE = E₃ − E₂ = (−1.51 eV) − (−3.40 eV) = 1.89 eV
>
> λ = hc/ΔE = 1240 eV·nm ÷ 1.89 eV = 656 nm

the red line. From n = 4 to n = 2:

> ΔE = E₄ − E₂ = (−0.850 eV) − (−3.40 eV) = 2.55 eV
>
> λ = hc/ΔE = 1240 eV·nm ÷ 2.55 eV = 486 nm

the blue-green line. Both match the measured lines.

Two of Balmer's four lines, worked out from the size of the atom and the electric force. The other two come from n = 5 and n = 6 down to n = 2. Jumps all the way down to the ground state give photons more than ten electron volts, far into the ultraviolet.

### Worked example: into the ultraviolet, and right out

From n = 2 down to the ground state:

> ΔE = E₂ − E₁ = (−3.40 eV) − (−13.6 eV) = 10.2 eV
>
> λ = hc/ΔE = 1240 eV·nm ÷ 10.2 eV = 122 nm

ultraviolet, invisible. And a photon that frees the electron altogether from the ground state needs at least 13.6 eV:

> λ = hc/E = 1240 eV·nm ÷ 13.6 eV = 91.2 nm

## Dark lines in sunlight

It works the other way too. An electron in the ground state can take in a photon, but only one whose energy matches a jump up the ladder exactly. So a cool gas absorbs exactly the colours that the same gas gives out when hot. Shine white light through cool hydrogen and the rainbow comes out with thin dark gaps where hydrogen's lines would be.

Sunlight is like that. Its rainbow is crossed by hundreds of dark lines, made where the cooler gas at the Sun's surface absorbs the light coming up from below. Each set of dark lines matches an element measured in a laboratory, so the lines tell us what the Sun is made of: hydrogen and helium mostly, with traces of iron, sodium, calcium and the rest. Helium was found in the Sun's spectrum in 1868, years before anyone found it on Earth; its name comes from the Greek for the Sun.

## Your turn

Levels: E = −13.6 eV/n². A jump gives ΔE = E(upper) − E(lower), and λ = hc/ΔE, with hc = 1240 eV·nm.

**With some help.** Find the wavelength of hydrogen's line from n = 5 down to n = 2.

1. Work out the two levels: −13.6 eV/25 and −13.6 eV/4.
2. Subtract: ΔE = E₅ − E₂.
3. λ = hc/ΔE.

**On your own.**

1. What wavelength comes from the jump n = 4 to n = 3? Can you see it?
2. How much energy frees an electron that is already at n = 2, and what is the longest wavelength of light that can do it?
3. Find the wavelength of hydrogen's fourth visible line, from n = 6 to n = 2.

## Today

Astronomers find what stars and galaxies are made of from their spectral lines, and how fast they move: a star rushing away from us has all its lines shifted towards the red, by an amount that gives its speed.

The yellow street lamps of the last century were sodium lamps, glowing almost entirely in sodium's line at 589 nm, photons of 2.11 eV. That's why everything under them looked colourless.

Fireworks makers choose their colours by element: strontium for red, barium for green, copper for blue, sodium for yellow. Each colour is a set of jumps on that element's ladder.

## Read around this

A Pivotal History of Physics stops at 1850, before anyone could explain why each element glows in its own colours. These articles tell this part:

**[Bohr model](https://en.wikipedia.org/wiki/Bohr_model)**, on Wikipedia. Bohr's atom of 1913: the ladder of levels, the −13.6 eV ground state, and what later physics kept and changed.

**[Balmer series](https://en.wikipedia.org/wiki/Balmer_series)**, on Wikipedia. Hydrogen's four visible lines, Balmer's formula, and the measured wavelengths.

**[Fraunhofer lines](https://en.wikipedia.org/wiki/Fraunhofer_lines)**, on Wikipedia. The dark lines in sunlight, which element makes each, and how helium was found in the Sun.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Electricity is passed through a glass tube of hydrogen gas, and it glows pink. You look at its light through a prism. What do you see?
   - **A.** A single pink band
   - **B.** Different colours each time you switch it on
   - **C.** A full rainbow of colours, as from sunlight
   - **D.** A few sharp coloured lines, always the same ones
2. Why does each element give out only certain sharp colours?
   - **A.** The prism lets only certain colours through
   - **B.** Its electrons can have only certain energies, so only certain jumps, and certain photons, are possible
   - **C.** Each element is hot to a different temperature
   - **D.** Its atoms are coloured, like paint
3. What wavelength of light comes from hydrogen's jump from n = 3 to n = 1?
   - **A.** 82.1 nm
   - **B.** 821 nm
   - **C.** 102 nm
   - **D.** 91.2 nm
4. The Sun's rainbow is crossed by thin dark lines. What makes them?
   - **A.** Spots on the Sun block parts of the light
   - **B.** Cooler gas at the Sun's surface absorbs the colours its elements would give out
   - **C.** The Earth's air removes those colours
   - **D.** Those colours travel more slowly and arrive later
5. Why is hydrogen's ground state at a negative energy, −13.6 eV?
   - **A.** The electron has negative charge
   - **B.** The electron is moving backwards
   - **C.** Its mass is negative inside the atom
   - **D.** Energies are counted from a free electron, and it takes 13.6 eV to free one
6. Light from a hot lamp filament and light from glowing sodium gas each go through a prism. What do you see?
   - **A.** The filament gives a smooth rainbow; the sodium gives sharp yellow lines
   - **B.** The sodium gives a rainbow; the filament gives lines
   - **C.** Both give sharp lines
   - **D.** Both give smooth rainbows

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Glowing gases give sharp lines, each element its own. *Review:* Book 2, unit 26: a prism spreads white light. *Do:* Tilt the shiny side of an old CD or DVD under different lamps. A fluorescent tube shows separate coloured bands; a candle gives a smooth rainbow.

**Day 2.** *New:* Energy levels, and one photon per jump. *Review:* Unit 32: E = hc/λ. *Do:* Draw a ladder with uneven rungs, closer together at the top, and three arrows down. Label each arrow with a colour.

**Day 3.** *New:* Hydrogen's levels: E = −13.6 eV/n². *Review:* Why only certain colours. *Do:* On your phone's calculator, work out −13.6/n² for n from 1 to 6, and the gaps between neighbouring rungs.

**Day 4.** *New:* From a jump to a wavelength: λ = hc/ΔE. *Review:* Hydrogen's first four levels. *Do:* Work out the n = 3 to n = 2 line yourself and check it against the red line in the chapter.

**Day 5.** *New:* Dark lines: a cool gas absorbs its own colours. *Review:* The red and blue-green lines. *Do:* Sprinkle a pinch of salt into a gas flame on the hob and watch for the yellow flash of sodium.

**Day 6.** *New:* Nothing new: practice. *Review:* Ionisation: how much energy frees hydrogen's electron? *Do:* Your turn problems 1 to 3, and the n = 5 line.

**Day 7.** *New:* Read around this: the Bohr model and the Sun's dark lines. *Review:* Check yourself, with the chapter closed. *Do:* Look at a neon sign or a coloured streetlight, and name what you now know is making its colour.

## Answers

**With some help.**

> E₅ = E₁/25 = (−13.6 eV) ÷ 25 = −0.544 eV
>
> ΔE = E₅ − E₂ = (−0.544 eV) − (−3.40 eV) = 2.86 eV
>
> λ = hc/ΔE = 1240 eV·nm ÷ 2.86 eV = 434 nm

**Your turn.**

1. Longer than red: infrared.

> ΔE = E₄ − E₃ = (−0.850 eV) − (−1.51 eV) = 0.660 eV
>
> λ = hc/ΔE = 1240 eV·nm ÷ 0.660 eV = 1880 nm

2.

> E = 0 × (−13.6 eV) − (−3.40 eV) = 3.40 eV
>
> λ = hc/E = 1240 eV·nm ÷ 3.40 eV = 365 nm

3.

> E₆ = E₁/36 = (−13.6 eV) ÷ 36 = −0.378 eV
>
> ΔE = E₆ − E₂ = (−0.378 eV) − (−3.40 eV) = 3.022 eV
>
> λ = hc/ΔE = 1240 eV·nm ÷ 3.022 eV = 410 nm

**Check yourself.**

1. **D.** A glowing gas gives out only the colours of its own jumps between energy levels: for hydrogen, a red line, a blue-green one and two violet ones, the same every time.
2. **B.** A jump between two fixed levels always gives out the same photon energy, so the same wavelength. Each element has its own ladder of levels.
3. **C.** λ = hc/ΔE = 1240 eV·nm ÷ 12.1 eV = 102 nm.
4. **B.** A cool gas absorbs exactly the colours it would give out when hot. The lines match elements measured on Earth, which is how we know what the Sun is made of.
5. **D.** Zero is a free electron at rest. A bound electron needs energy added to reach zero, so its energy is below zero.
6. **A.** A hot solid glows in every colour. A gas glows only in the colours of its own atoms' jumps.

Next, in unit 34, the reverse surprise: electrons, which you've thought of as particles, travel as waves, and that explains why the levels are where they are.
