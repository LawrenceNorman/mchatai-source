<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 39 · Light from solids: LEDs, lasers and solar cells

*After this unit you can say what a band gap is, work out an LED's colour from its gap and the photons a laser gives out each second, and work out the power from a solar panel.*

**From maths you'll use:** photons, E = hf = hc/λ, from unit 32; an atom's energy levels, from unit 33; the electronvolt and voltage, from unit 19; power, current and energy in watt-hours, from Book 2.

## The problem

An old light bulb glowed because its wire was white hot, and most of its energy went out as heat. The lights in your home now are LEDs: they stay cool, they come in pure colours, and they use a fraction of the power. The same piece of physics runs the laser in a supermarket scanner and the solar panels on a roof. It's what happens to an atom's energy levels, from unit 33, when billions of atoms are packed into a solid.

## Predict first

You have a red LED and a blue LED. Which needs the higher voltage to light?

- **A.** The blue one
- **B.** The red one: red is the hottest colour
- **C.** They need the same voltage; only the current differs
- **D.** Neither: an LED lights at any voltage

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Bands and gaps

In a lone atom an electron's energy levels are sharp rungs. Pack atoms into a crystal, and each rung spreads into a band of levels so close together that they act like a smooth ramp. What matters is the band the outermost electrons fill, and the next band above it.

In a metal that top band is only partly full, so electrons can take the tiny energy to move up, and they carry a current easily, as Book 2 described. In an insulator such as glass the band is full and the next band is several electronvolts higher: nothing can move. A semiconductor has a small gap, about an electronvolt. A little heat or a photon lifts an electron across the band gap, and then it can carry a current, and so can the empty place it leaves behind. Silicon, with a gap of 1.1 eV, is the semiconductor in nearly every chip in the world.

## LEDs

An LED is a sandwich of two kinds of semiconductor: one with spare electrons in the upper band, one with empty places in the lower band. A voltage pushes both towards the join. There an electron drops across the gap into an empty place and gives out a photon whose energy is the gap. The colour of an LED is set by its band gap.

The voltage gives each electron its energy, electron by electron, so the voltage it needs, in volts, is about the energy of each photon in electronvolts, as unit 19 defined the electronvolt. The common wrong idea is that red is the most energetic colour, like red-hot metal. It's the least energetic of the colours you can see.

### Worked example: colours from gaps

With hc in electronvolts and nanometres, a red photon at 650 nm and a blue one at 450 nm carry:

> hc = (6.626 × 10⁻³⁴ J·s) × (2.998 × 10⁸ m/s) = 1240 eV·nm
>
> E = hc/λ = 1240 eV·nm ÷ 650 nm = 1.91 eV
>
> E = hc/λ = 1240 eV·nm ÷ 450 nm = 2.76 eV

So a red LED needs about 2 V, a blue one about 3 V, a little more than the photon energy because some is lost in the material. Pure gallium nitride, with a gap of 3.4 eV, gives:

> λ = hc/E(gap) = 1240 eV·nm ÷ 3.4 eV = 360 nm

Ultraviolet, too short to see. Silicon's gap, 1.1 eV, matches the longest wavelength it can absorb:

> λ = hc/E(gap) = 1240 eV·nm ÷ 1.1 eV = 1100 nm

Infrared, beyond what eyes see. A TV remote's infrared LED at 940 nm gives photons of:

> E = hc/λ = 1240 eV·nm ÷ 940 nm = 1.32 eV

More than silicon's gap, so the silicon sensor in a phone camera sees the remote flash, though you can't.

Making a blue LED took decades: it needed a material with a wide enough gap that could also be grown as a clean crystal. Gallium nitride, mixed with a little indium to narrow its gap, finally worked in the 1990s. A white LED is a blue LED under a coating that turns some of the blue into yellow; together they look white. An old filament bulb makes light only by being hot, and most of what it gives out is infrared. An LED turns the electrical energy straight into visible photons, so it needs about a sixth of the power for the same light.

## Lasers

In 1917 Einstein found a third way for light and atoms to meet. An atom can absorb a photon, or give one out on its own. But one photon passing an excited atom makes it give out a second photon exactly like the first: the same energy, the same direction, crests in step. This is stimulated emission.

Excite most of the atoms in a material, and one photon becomes two, two become four, a chain reaction of light like the one in unit 38. Put mirrors at the two ends, so the photons travel back and forth through the material many times, and let one mirror leak a little. What comes out is a laser beam: one colour, one direction, every wave in step. That's why it hardly spreads, and why even a weak one must never be pointed at an eye.

### Worked example: a laser pointer

A red laser pointer gives 1.0 mW at 650 nm. Each photon carries, in joules, and so the number each second is:

> E = hc/λ = (6.626 × 10⁻³⁴ J·s) × (2.998 × 10⁸ m/s) ÷ 650 nm = 3.06 × 10⁻¹⁹ J
>
> N = P/E = 1.0 mW ÷ (3.06 × 10⁻¹⁹ J) = 3.3 × 10¹⁵ a second

## Solar cells

A solar cell is an LED run backwards. A photon with at least the band gap's energy lifts an electron across the gap, and the join sweeps electrons one way and empty places the other: a current. Photons with less energy than the gap pass straight through, and photons with more lift only one electron, which loses the extra energy as heat. That's why even a perfect silicon cell can't use all of the sunlight.

### Worked example: a solar panel

At midday on a clear day about 1.0 kW/m² of sunlight reaches the ground. A roof panel of area 1.6 m² turns about 0.20 of it into electricity:

> P = 0.20 × 1.6 m² × 1.0 kW/m² = 320 W

A green photon at 550 nm carries more than silicon needs, and the cell keeps only the gap's worth:

> E = hc/λ = 1240 eV·nm ÷ 550 nm = 2.25 eV
>
> share = 1.1 eV ÷ 2.25 eV = 0.49

Half of a green photon's energy becomes heat. Red photons waste less; blue ones, more.

![The energy of a photon against its wavelength, E = hc/λ. Silicon's band gap is the flat dashed line: a silicon cell can use every photon above it, from blue to the near infrared, and none below it.](figures/f1.svg)

## Where you've got to

This is the last unit of the series. Book 1 began with measuring and estimating, and with a car speeding up along a road. Since then you have predicted falls, orbits, collisions, heat flow, circuits, lenses, clocks on satellites, the colours of hydrogen, the size of atoms and the power of the Sun, each time with a number and a unit, and each time from a handful of rules. The habit is the thing to keep: guess first, then work it out, then check it against the world.

## Your turn

E = hc/λ, with hc = 1240 eV·nm. An LED gives photons with the energy of its band gap; a solar cell uses photons with at least that energy. Power from a panel: the share it converts × its area × the sunlight.

**With some help.** A green LED gives light of wavelength 530 nm. What is its band gap, and roughly what voltage does it need?

1. E = hc/λ.
2. The voltage in volts is a little more than the gap in electronvolts.

**On your own.**

1. An LED's material has a band gap of 1.3 eV. What wavelength does it give, and can you see it?
2. A green laser pointer gives 5.0 mW at 532 nm. How many photons does it give out each second?
3. A small folding solar panel of area 0.10 m² turns 0.22 of 1.0 kW/m² into electricity. What power does it give, and how long does it take to put 15 Wh into a phone?

## Today

Your phone's camera sensor is millions of silicon cells, each turning photons into electrons. Its face recognition throws thousands of dots of infrared laser light at your face and reads their pattern.

The internet travels through glass fibres as pulses of infrared laser light near 1550 nm, where the glass is clearest.

In 2014 Isamu Akasaki, Hiroshi Amano and Shuji Nakamura won the Nobel Prize in Physics for the blue LED, which made white LED lighting possible.

## Read around this

A Pivotal History of Physics stops at 1850, about a century before the first transistor. These articles tell this part:

**[Band gap](https://en.wikipedia.org/wiki/Band_gap)**, on Wikipedia. Bands in solids, why metals, insulators and semiconductors differ, and a table of gaps.

**[Light-emitting diode](https://en.wikipedia.org/wiki/Light-emitting_diode)**, on Wikipedia. How LEDs make light, the long hunt for the blue LED, and how white LEDs work.

**[Laser](https://en.wikipedia.org/wiki/Laser)**, on Wikipedia. Stimulated emission, the mirrors that build up the beam, and the many kinds of laser.

**[Solar cell](https://en.wikipedia.org/wiki/Solar_cell)**, on Wikipedia. How a solar cell turns photons into current, and the limits on how much of the sunlight it can use.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. You have a red LED and a blue LED. Which needs the higher voltage to light?
   - **A.** The red one: red is the hottest colour
   - **B.** Neither: an LED lights at any voltage
   - **C.** The blue one
   - **D.** They need the same voltage; only the current differs
2. What makes a semiconductor different from a metal and an insulator?
   - **A.** It has no electrons at all
   - **B.** Its atoms are much smaller
   - **C.** A small band gap, about an electronvolt, that heat or light can lift electrons across
   - **D.** It conducts better than any metal
3. An LED's material has a band gap of 2.1 eV. What wavelength does it give?
   - **A.** 590 nm
   - **B.** 300 nm
   - **C.** 0.0017 nm
   - **D.** 2600 nm
4. How does a laser make its beam all one colour and one direction?
   - **A.** It heats atoms until they glow one colour
   - **B.** A filter blocks every colour but one
   - **C.** Each photon makes excited atoms give out identical photons, and mirrors build them up
   - **D.** A tiny lens focuses ordinary light
5. Why can't a silicon solar cell use infrared light of wavelength 1500 nm, however bright it is?
   - **A.** Silicon reflects all infrared
   - **B.** Bright light damages the cell
   - **C.** Each photon has less energy than silicon's band gap
   - **D.** Infrared photons carry too much energy
6. Why does an LED bulb use so much less power than an old filament bulb for the same light?
   - **A.** It gives out less light, so it needs less power
   - **B.** It stores energy and uses it later
   - **C.** It only lights some of the time
   - **D.** It turns electrical energy straight into visible photons, instead of heating a wire

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Bands and gaps: metals, insulators and semiconductors. *Review:* Unit 33: an atom's energy levels. *Do:* Point a TV remote at your phone's camera and press a button. The camera sees the infrared LED flash, which your eyes can't.

**Day 2.** *New:* An LED's colour is set by its band gap. *Review:* Bands and gaps. *Do:* Find the little LED lights around your home, on chargers and routers. For each colour, work out roughly its photon energy and the voltage it needs.

**Day 3.** *New:* Why white LEDs are blue underneath. *Review:* LED colours. *Do:* Look closely at a white LED that is switched off: the yellow coating over the blue chip is usually visible.

**Day 4.** *New:* Lasers: stimulated emission. *Review:* Why white LEDs are blue. *Do:* If you have a laser pointer, shine it at a far wall, never at anyone, and compare its spot with your phone torch's patch of light.

**Day 5.** *New:* Solar cells. *Review:* A laser pointer's photons. *Do:* Look up the power printed on a solar panel or garden light, measure its area with a tape measure, and work out what share of 1.0 kW/m² it turns into electricity.

**Day 6.** *New:* Nothing new: practice. *Review:* Colours from gaps, from memory. *Do:* Your turn problems 1 to 3, and the green LED.

**Day 7.** *New:* Look back over the series. *Review:* Check yourself, with the chapter closed. *Do:* Write down three things you can now predict, with numbers, that you couldn't on the first day of Book 1.

## Answers

**With some help.**

> E = hc/λ = 1240 eV·nm ÷ 530 nm = 2.34 eV

**Your turn.**

1.

> λ = hc/E = 1240 eV·nm ÷ 1.3 eV = 950 nm

2.

> E = hc/λ = (6.626 × 10⁻³⁴ J·s) × (2.998 × 10⁸ m/s) ÷ 532 nm = 3.73 × 10⁻¹⁹ J
>
> N = P/E = 5.0 mW ÷ (3.73 × 10⁻¹⁹ J) = 1.3 × 10¹⁶ a second

3.

> P = 0.22 × 0.10 m² × 1.0 kW/m² = 22 W
>
> t = E/P = 15 Wh ÷ 22 W = 41 minutes

**Check yourself.**

1. **C.** Each blue photon carries more energy than a red one, and the voltage is what gives each electron its energy. A red LED needs about 2 V, a blue one about 3 V.
2. **C.** A metal conducts easily; an insulator has a wide gap and doesn't conduct; a semiconductor sits between, with a small gap that a little energy can cross.
3. **A.** λ = hc/E = 1240 eV·nm ÷ 2.1 eV = 590 nm.
4. **C.** Stimulated emission copies a photon exactly: same energy, same direction, in step. Bouncing between mirrors, the copies build up into the beam.
5. **C.** Silicon's gap matches 1100 nm. Photons with longer wavelengths each carry too little energy to lift an electron, so they pass straight through, however many there are.
6. **D.** A filament bulb makes light by being hot, and most of what it gives out is infrared. An LED gives out photons of one visible colour, set by its gap.

That's the end of Learning Physics. Every unit has given you a way to predict something with a number and a unit; keep guessing first, and the rest of physics is the same habit.
