<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 34 · Matter waves

*After this unit you can work out the wavelength of a moving electron, ball or person, λ = h/mv, say why only tiny things show it, and explain hydrogen's levels as electron waves that fit round the atom.*

**From maths you'll use:** momentum p = mv, from unit 9; kinetic energy ½mv², from unit 8; Planck's constant h, from unit 32.

## The problem

Unit 33 left a question hanging. Bohr's ladder gave hydrogen's colours exactly, but why should an electron be allowed only certain energies? Bohr had simply assumed it. In 1924 a French graduate student, Louis de Broglie, turned unit 32 round. Light, which everyone knew was a wave, turned out to come in lumps. Perhaps electrons, which everyone knew were lumps, travel as waves.

## Waves add up, and cancel

First, what would show it. When two sets of waves overlap, they add. Where a crest meets a crest the wave is bigger; where a crest meets a trough the two cancel, and there's nothing. This adding and cancelling is called interference. Send waves through two narrow slits side by side and the waves from the two slits overlap beyond them, making stripes: strong where they add, nothing where they cancel. Waves also spread out when they pass through a gap or round an edge about as small as their wavelength, which is called diffraction.

Water waves do this, sound does it, and in 1801 Thomas Young showed that light does it, which is how we knew light was a wave. A stream of little balls would do neither: each would go through one slit or the other, and pile up behind it.

## Predict first

Electrons are fired one at a time at a screen, through two narrow slits very close together. Each makes a dot where it lands. After many thousands, what pattern have the dots made?

- **A.** Stripes, light and dark, as waves going through both slits would make
- **B.** Two bands, one behind each slit
- **C.** One band in the middle, behind the gap between the slits
- **D.** An even scatter all over the screen

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## The idea: λ = h/p

De Broglie proposed that every moving thing has a wavelength, λ = h/p, where p = mv is its momentum. This is the de Broglie wavelength, and these are matter waves. Because h is so small, the wavelength is tiny unless the mass is tiny too.

> λ = h/(mv) = (6.626 × 10⁻³⁴ J·s) ÷ (0.145 kg × 40 m/s) = 1.1 × 10⁻³⁴ m

That's a thrown baseball, 0.145 kg at 40 m/s. Its wavelength is smaller than a proton by a factor of more than a million million million: no gap or edge could ever show it. An electron is different. An electron sped up through a voltage V has kinetic energy eV, which gives its speed, its momentum and its wavelength.

### Worked example: an electron sped up through 100 volts

Its kinetic energy is e × V:

> KE = eV = (1.602 × 10⁻¹⁹ C) × 100 V = 1.60 × 10⁻¹⁷ J

From KE = ½mv², its speed is v = √(2KE/m):

> v = √(2KE/mₑ) = √(2 × (1.60 × 10⁻¹⁷ J) ÷ (9.109 × 10⁻³¹ kg)) = 5.93 × 10⁶ m/s

Its momentum and its wavelength:

> p = mₑv = (9.109 × 10⁻³¹ kg) × (5.93 × 10⁶ m/s) = 5.40 × 10⁻²⁴ kg·m/s
>
> λ = h/p = (6.626 × 10⁻³⁴ J·s) ÷ (5.40 × 10⁻²⁴ kg·m/s) = 0.123 nm

Green light's wavelength is 4500 times as long.

About a tenth of a nanometre: the spacing of atoms in a solid. So a crystal, its rows of atoms acting like rows of slits, should make electrons diffract.

In 1927, at Bell Labs in New York, Clinton Davisson and Lester Germer fired electrons sped up through 54 V at a nickel crystal, whose rows of atoms are 0.215 nm apart. De Broglie's rule gives those electrons a wavelength of 0.17 nm, close to the spacing, and the electrons bounced off in a pattern of strong and weak directions, exactly as waves of that length would. Electrons are waves.

![The wavelength of an electron sped up through a voltage. Through tens of volts it is about the spacing of atoms in a crystal (dashed), which is why crystals diffract electrons.](figures/f1.svg)

## One at a time

Now do the predict experiment, as it has been done since the 1970s, sending electrons through two slits so slowly that only one is in the apparatus at a time. Each electron arrives as a single dot, a lump, at one place on the screen. But as the dots pile up, they make stripes: many where the waves through the two slits add, none where they cancel. The common wrong idea is that an electron is a tiny ball that goes through one slit or the other.

So what is waving? The best answer physics has, from Max Born in 1926, is that the wave gives the chances. Each electron lands in one place, but the wave decides where it is likely to land. Where the wave is big, landing is likely; where there is no wave, it never happens. Close one slit and the stripes vanish, even though each electron seemed to go through only one. This is the heart of quantum mechanics, the physics of the very small, and it has passed every test for a hundred years.

## Why the levels are where they are

Back to the atom. If the electron in hydrogen is a wave going round the proton, the wave must join up with itself when it gets back to where it started. If it didn't, it would cancel itself out, going round again and again. So only orbits that hold a whole number of wavelengths are allowed, and each has its own energy.

### Worked example: an electron wave round hydrogen

In the ground state, the electric pull of unit 18 keeps the electron going round at 5.29 × 10⁻¹¹ m. Setting the pull, ke²/r², equal to mv²/r from unit 7 gives its speed:

> v = √(ke²/(mₑr)) = √((8.99 × 10⁹ N·m²/C²) × (1.602 × 10⁻¹⁹ C)² ÷ ((9.109 × 10⁻³¹ kg) × (5.29 × 10⁻¹¹ m))) = 2.19 × 10⁶ m/s

Its wavelength, and the distance round the orbit:

> λ = h/(mₑv) = (6.626 × 10⁻³⁴ J·s) ÷ ((9.109 × 10⁻³¹ kg) × (2.19 × 10⁶ m/s)) = 0.332 nm
>
> 2πr = 2 × π × (5.29 × 10⁻¹¹ m) = 0.332 nm

The distance round, in wavelengths:

> 2πr/λ = 0.332 nm ÷ 0.332 nm = 1.00

![An electron wave round a nucleus. A whole number of wavelengths joins up with itself and can last; any other number would cancel itself out going round. Each allowed number is one of Bohr's levels (drawn here for the fourth).](figures/f2.svg)

Round the ground state's orbit, exactly one electron wavelength fits. Two wavelengths fit round the next orbit, three round the one after, and those are Bohr's rungs. The ladder of unit 33 is what you get when an electron wave has to fit inside an atom. (The modern picture spreads the wave out in three dimensions rather than round a circle, but it gives the same energies for hydrogen.)

## Your turn

λ = h/mv. For an electron sped up through V volts, first v = √(2eV/m).

**With some help.** An electron is sped up through 25 V. What is its wavelength?

1. Its kinetic energy is eV, so v = √(2eV/m).
2. Its wavelength is λ = h/mv.

**On your own.**

1. An electron moves at 1.0 × 10⁶ m/s. What is its wavelength?
2. A proton is sped up through 100 V. What is its speed and its wavelength? Compare with the electron through the same voltage.
3. You walk at 1.4 m/s, and your mass is 70 kg. What is your wavelength?
4. How fast must an electron go for its wavelength to be 0.10 nm, the size of an atom?

## Today

An electron microscope uses electrons in place of light. Their wavelengths are thousands of times shorter than light's, so it can show viruses, the insides of cells, and rows of single atoms that no light microscope could ever separate.

In 1999 physicists in Vienna sent molecules of carbon-60, football-shaped clusters of sixty atoms, through a grating, and they made interference stripes too. The bigger the object, the harder the experiment, but no limit has been found.

The uncharged particles inside atomic nuclei, which you'll meet in unit 36, are diffracted by crystals in the same way, and laboratories use beams of them to work out the structure of materials from batteries to proteins.

## Read around this

A Pivotal History of Physics stops at 1850, before anyone imagined that matter could travel as a wave. These articles tell this part:

**[Matter wave](https://en.wikipedia.org/wiki/Matter_wave)**, on Wikipedia. De Broglie's idea, his formula, and the experiments with electrons, neutrons and molecules that confirmed it.

**[Double-slit experiment](https://en.wikipedia.org/wiki/Double-slit_experiment)**, on Wikipedia. Young's experiment with light, and the one-at-a-time version with electrons, with pictures of the stripes building up.

**[Davisson–Germer experiment](https://en.wikipedia.org/wiki/Davisson%E2%80%93Germer_experiment)**, on Wikipedia. The 1927 experiment that bounced electrons off nickel and found them diffracting like waves.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Electrons are fired one at a time at a screen, through two narrow slits very close together. Each makes a dot where it lands. After many thousands, what pattern have the dots made?
   - **A.** An even scatter all over the screen
   - **B.** Two bands, one behind each slit
   - **C.** Stripes, light and dark, as waves going through both slits would make
   - **D.** One band in the middle, behind the gap between the slits
2. Electrons go one at a time through two slits and pile up as stripes. What happens to the stripes if you close one slit?
   - **A.** Half of them vanish
   - **B.** They vanish, leaving one smooth band
   - **C.** They get closer together
   - **D.** They stay exactly the same
3. An electron moves at 2.0 × 10⁶ m/s. What is its wavelength?
   - **A.** 2.0 × 10⁻¹³ nm
   - **B.** 2.7 × 10⁹ nm
   - **C.** 0.36 nm
   - **D.** 3.3 × 10⁻⁴⁰ nm
4. Why doesn't a thrown baseball diffract round a doorway, as sound does?
   - **A.** It isn't a wave at all
   - **B.** Its wavelength is far too small, because its momentum is so large
   - **C.** It moves too slowly to be a wave
   - **D.** Doorways are too wide for anything to diffract
5. Why can the electron in hydrogen have only certain energies?
   - **A.** The electron is too heavy for other orbits
   - **B.** Other energies would be faster than light
   - **C.** The proton allows only certain speeds
   - **D.** Its wave must join up round the atom, so only whole numbers of wavelengths fit
6. Two electrons: one sped up through 100 V, one through 400 V. Which has the longer wavelength?
   - **A.** Both the same: all electrons have the same wavelength
   - **B.** The 100 V one: it is slower, with less momentum
   - **C.** The 400 V one: more energy means a longer wave
   - **D.** Neither has a wavelength until it hits something

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Waves add and cancel: interference and diffraction. *Review:* Book 1, unit 13: waves. *Do:* Hold two fingers almost touching in front of one eye and look at a lamp through the narrow gap. Fine dark lines appear: light diffracting.

**Day 2.** *New:* λ = h/p: matter waves. *Review:* What interference stripes need. *Do:* Look at a distant streetlight through a fine net curtain or an umbrella's fabric. The cross of spots is light diffracting through the weave.

**Day 3.** *New:* The electron through 100 volts, and Davisson and Germer. *Review:* Why a baseball's wavelength can't be seen. *Do:* Work out your own wavelength walking, from your mass and a walking speed.

**Day 4.** *New:* One electron at a time: the wave gives the chances. *Review:* An electron's wavelength through 100 V. *Do:* Explain to someone what happens to the stripes when one slit is closed, and why that's strange.

**Day 5.** *New:* Whole waves round the atom: why the levels exist. *Review:* What is waving? *Do:* Draw a circle and try to wrap a wave round it with four crests, then with four and a half. See which one joins up.

**Day 6.** *New:* Nothing new: practice. *Review:* λ = h/mv, and v = √(2eV/m) for an electron. *Do:* Your turn problems 1 to 4, and the electron through 25 volts.

**Day 7.** *New:* Read around this: matter waves and the two-slit experiment. *Review:* Check yourself, with the chapter closed. *Do:* Look up a picture taken with an electron microscope, a pollen grain or a virus, and remember it was taken with waves of electrons.

## Answers

**With some help.**

> v = √(2eV/mₑ) = √(2 × (1.602 × 10⁻¹⁹ C) × 25 V ÷ (9.109 × 10⁻³¹ kg)) = 3.0 × 10⁶ m/s
>
> λ = h/(mₑv) = (6.626 × 10⁻³⁴ J·s) ÷ ((9.109 × 10⁻³¹ kg) × (3.0 × 10⁶ m/s)) = 0.24 nm

**Your turn.**

1.

> λ = h/(mₑv) = (6.626 × 10⁻³⁴ J·s) ÷ ((9.109 × 10⁻³¹ kg) × (1.0 × 10⁶ m/s)) = 0.73 nm

2.

> v = √(2eV/mₚ) = √(2 × (1.602 × 10⁻¹⁹ C) × 100 V ÷ (1.673 × 10⁻²⁷ kg)) = 1.38 × 10⁵ m/s
>
> λ = h/(mₚv) = (6.626 × 10⁻³⁴ J·s) ÷ ((1.673 × 10⁻²⁷ kg) × (1.38 × 10⁵ m/s)) = 0.00287 nm

3.

> λ = h/(mv) = (6.626 × 10⁻³⁴ J·s) ÷ (70 kg × 1.4 m/s) = 6.8 × 10⁻³⁶ m

4.

> v = h/(mₑλ) = (6.626 × 10⁻³⁴ J·s) ÷ ((9.109 × 10⁻³¹ kg) × 0.10 nm) = 7.3 × 10⁶ m/s

**Check yourself.**

1. **C.** Each electron travels as a wave through both slits, and the two parts add up in some places and cancel in others. Each still lands as a single dot, but the dots build up the stripes of a wave.
2. **B.** The stripes come from the wave through the two slits adding and cancelling. With one slit, there's nothing to interfere with.
3. **C.** λ = h/(mₑv) = (6.626 × 10⁻³⁴ J·s) ÷ ((9.109 × 10⁻³¹ kg) × (2.0 × 10⁶ m/s)) = 0.36 nm.
4. **B.** Everything has a wavelength, h/mv. The baseball's is about 1.1 × 10⁻³⁴ m, far too small for any gap to show.
5. **D.** A wave that didn't join up would cancel itself out. One wavelength fits round the ground state, two round the next, and so on.
6. **B.** λ = h/mv: more speed, more momentum, shorter wavelength. Four times the voltage doubles the speed and halves the wavelength.

Next, in unit 35, what follows from matter being waves: you can't pin down where something is and how fast it's going at the same time, and that's why atoms don't collapse.
