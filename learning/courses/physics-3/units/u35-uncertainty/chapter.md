<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 35 · You can't pin it down: uncertainty

*After this unit you can say why squeezing a wave into a smaller space spreads its momentum, work out the least uncertainty in speed, Δx Δp ≥ h/4π, and explain why atoms don't collapse.*

**From maths you'll use:** matter waves λ = h/p, from unit 34; diffraction through a gap, from unit 34; Coulomb's law, from unit 18.

## The problem

An atom shouldn't last. Unit 33 pictured hydrogen's electron going round the proton, pulled inward all the time. By Book 2's rules, a charge that is swung round in a circle gives out light, losing energy; it should spiral inward and crash into the proton in a tiny fraction of a second. Yet atoms have lasted since shortly after the universe began. Something stops the fall, and it comes straight out of matter being a wave.

## Predict first

Red light shines through a narrow slit onto a wall a few metres away. You make the slit narrower and narrower. What happens to the patch of light on the wall?

- **A.** Once the slit is very narrow, the patch gets wider
- **B.** It keeps getting narrower, like the slit
- **C.** It stays the same width, only dimmer
- **D.** It splits into two patches

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Squeeze a wave and it spreads

Start with light, where you can see it happen. Shine red light through a slit and look at the patch on a wall beyond. A wide slit gives a sharp patch the width of the slit. Make the slit narrower and, at first, the patch narrows too. But once the slit is only a few dozen wavelengths wide, the patch starts to spread. The light fans out as it leaves the slit, at an angle that grows as the slit shrinks. The narrower the gap, the wider the spread. The common wrong idea is that a narrower opening always makes a narrower beam.

### Worked example: red light through a slit

Light of wavelength 650 nm goes through a slit of width a and fans out by an angle of about λ/a. On a wall 3.0 m away, the spread from the middle to the first dark gap is about y = Lλ/a. For a slit 0.10 mm wide:

> y = Lλ/a = 3.0 m × 650 nm ÷ 0.10 mm = 20 mm

Make the slit 0.020 mm wide, five times narrower:

> y = Lλ/a = 3.0 m × 650 nm ÷ 0.020 mm = 98 mm

The patch is five times wider.

Look at it as a photon would. Passing through a slit of width a pins down its sideways position to within a. But its sideways direction, so its sideways momentum, is now uncertain: it might go anywhere in the fan. For a fan of angle about λ/a, the spread of sideways momentum is about p × λ/a, and with λ = h/p from unit 34 that is about h/a. The narrower the slit, the more the momentum is spread. Position times momentum stays about h.

## The uncertainty principle

In 1927 the German physicist Werner Heisenberg stated the rule exactly. For any particle, the uncertainty in position times the uncertainty in momentum can never be less than h/4π:

Δx Δp ≥ h/4π

This is the uncertainty principle. It isn't a complaint about clumsy instruments, and it isn't about the measurement disturbing the particle. It's what a wave is. A wave squeezed into a small space has to be made of many different wavelengths added together, so it doesn't have one momentum; a wave with one exact wavelength goes on for ever, so it isn't anywhere in particular. A particle can't have both a sharp place and a sharp momentum, because it doesn't have them to have.

### Worked example: an electron in an atom, and a speck of dust

An electron confined to an atom, Δx = 0.10 nm. Its least uncertainty in momentum, and so in speed:

> Δp = h/(4πΔx) = (6.626 × 10⁻³⁴ J·s) ÷ (4 × π × 0.10 nm) = 5.3 × 10⁻²⁵ kg·m/s
>
> Δv = Δp/mₑ = (5.3 × 10⁻²⁵ kg·m/s) ÷ (9.109 × 10⁻³¹ kg) = 5.8 × 10⁵ m/s

A speck of dust of mass 1.0 × 10⁻⁹ kg, located to 1.0 μm:

> Δv = h/(4πmΔx) = (6.626 × 10⁻³⁴ J·s) ÷ (4 × π × (1.0 × 10⁻⁹ kg) × 1.0 μm) = 5.3 × 10⁻²⁰ m/s

For a speck of dust the uncertainty is nothing anyone could notice. For an electron inside an atom it is hundreds of kilometres a second. An electron in an atom cannot sit still.

## Why atoms don't collapse

Now the problem from the start. Suppose the electron is confined to a distance r from the proton. Its momentum must then be spread by roughly h/2πr, so it must have a kinetic energy of about (h/2πr)²/2m, at the least. That grows as 1/r²: halve r and it is four times bigger. The electric energy holding it, ke²/r from unit 33, grows only as 1/r: halve r and it doubles. Squeeze the electron closer and its kinetic energy climbs faster than the electric pull can pay for. Somewhere there's a best size, where the total is lowest.

### Worked example: finding the size of hydrogen

At the Bohr distance, 5.29 × 10⁻¹¹ m, the least kinetic energy and the electric energy are:

> KE = (h/(2π))²/(2mₑr²) = ((6.626 × 10⁻³⁴ J·s) ÷ (2 × π))² ÷ (2 × (9.109 × 10⁻³¹ kg) × (5.29 × 10⁻¹¹ m)²) = 13.6 eV
>
> U = ke²/r = (8.99 × 10⁹ N·m²/C²) × (1.602 × 10⁻¹⁹ C)² ÷ (5.29 × 10⁻¹¹ m) = 27.2 eV
>
> E = KE − U = 13.6 eV − 27.2 eV = −13.6 eV

Squeeze to half the distance:

> r = r/2 = (5.29 × 10⁻¹¹ m) ÷ 2 = 0.0265 nm
>
> KE = (h/(2π))²/(2mₑr²) = ((6.626 × 10⁻³⁴ J·s) ÷ (2 × π))² ÷ (2 × (9.109 × 10⁻³¹ kg) × (0.0265 nm)²) = 54.3 eV
>
> U = ke²/r = (8.99 × 10⁹ N·m²/C²) × (1.602 × 10⁻¹⁹ C)² ÷ 0.0265 nm = 54.3 eV

The kinetic energy has caught up with the electric energy: the total is zero, no better than a free electron. Let it spread to twice the distance:

> r = 2r = 2 × (5.29 × 10⁻¹¹ m) = 0.106 nm
>
> KE = (h/(2π))²/(2mₑr²) = ((6.626 × 10⁻³⁴ J·s) ÷ (2 × π))² ÷ (2 × (9.109 × 10⁻³¹ kg) × (0.106 nm)²) = 3.39 eV
>
> U = ke²/r = (8.99 × 10⁹ N·m²/C²) × (1.602 × 10⁻¹⁹ C)² ÷ 0.106 nm = 13.6 eV
>
> E = KE − U = 3.39 eV − 13.6 eV = −10.2 eV

Worse again. The lowest total, −13.6 eV, is at 5.29 × 10⁻¹¹ m: hydrogen's ground state.

![An electron confined within a distance r of a proton: its least kinetic energy (rising as r shrinks), its electric energy (falling as r shrinks), and their total. The total is lowest at the Bohr distance, at hydrogen's ground-state energy.](figures/f1.svg)

The lowest total comes at exactly the size of the hydrogen atom, with exactly its ground-state energy. This rough argument, from nothing but the uncertainty principle and the electric force, gives the size of every atom's smallest member. The electron doesn't spiral in because there's nowhere lower to go: the ground state is already the lowest energy a wave can have in that space.

Even at the lowest energy, the electron keeps the motion that confinement forces on it. Every confined thing does: no particle in a box can be perfectly still. That leftover energy is called zero-point energy, and it is why helium, alone of all substances, stays liquid down to absolute zero unless it is squeezed hard.

## Leaking through walls

One more strange result. A ball rolling at a hill too high for it rolls back. A particle's wave, meeting a barrier it hasn't the energy to cross, doesn't stop dead at the edge: it dies away inside the barrier over a short distance. If the barrier is thin enough, a little of the wave comes out the other side, and then there's a chance of finding the particle there. This is tunnelling.

The chance falls off steeply as the barrier thickens, so tunnelling matters only over distances of about a nanometre for electrons. But that's exactly the scale of modern electronics, and unit 37 shows that it is how some atomic nuclei break up.

## Your turn

Δp ≥ h/4πΔx, then Δv = Δp/m. For light through a slit, the spread on a wall is about y = Lλ/a.

**With some help.** An electron is trapped in a tiny crystal 1.0 nm across. What is the least uncertainty in its speed?

1. Δp ≥ h/(4πΔx).
2. Δv = Δp/m.

**On your own.**

1. An electron is known to be somewhere within 1.0 mm. What is the least uncertainty in its speed?
2. A 0.145 kg baseball is located to within 1.0 mm. What is the least uncertainty in its speed?
3. Red light from the worked example goes through a slit 0.050 mm wide. How far does it spread on the wall 3.0 m away?

## Today

The memory chips in your phone store each bit as a few thousand electrons trapped behind an insulating layer only nanometres thick. Writing and erasing them works by tunnelling electrons through that layer.

A scanning tunnelling microscope, invented in 1981, runs a needle a nanometre above a surface and measures the tiny current of electrons tunnelling across the gap. It maps surfaces atom by atom.

Helium needs to be squeezed to about 25 times atmospheric pressure before it will freeze, however cold it gets. Its zero-point energy keeps it liquid.

## Read around this

A Pivotal History of Physics stops at 1850, long before anyone found that a particle can't have a sharp place and a sharp speed at once. These articles tell this part:

**[Uncertainty principle](https://en.wikipedia.org/wiki/Uncertainty_principle)**, on Wikipedia. Heisenberg's rule, what it does and doesn't mean, and the wave picture behind it.

**[Zero-point energy](https://en.wikipedia.org/wiki/Zero-point_energy)**, on Wikipedia. The energy every confined thing keeps even at absolute zero, and why helium won't freeze.

**[Quantum tunnelling](https://en.wikipedia.org/wiki/Quantum_tunnelling)**, on Wikipedia. Waves leaking through barriers, with its uses in microscopes and memory chips.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Red light shines through a narrow slit onto a wall a few metres away. You make the slit narrower and narrower. What happens to the patch of light on the wall?
   - **A.** Once the slit is very narrow, the patch gets wider
   - **B.** It stays the same width, only dimmer
   - **C.** It keeps getting narrower, like the slit
   - **D.** It splits into two patches
2. Why can't an electron's position and momentum both be known exactly?
   - **A.** Because our instruments aren't yet good enough
   - **B.** Because it is a wave: a sharp place needs many wavelengths, so many momenta
   - **C.** Because looking at it always knocks it
   - **D.** Because it moves faster than light inside an atom
3. An electron is confined within 0.50 nm. What is the least uncertainty in its speed?
   - **A.** 1.5 × 10⁶ m/s
   - **B.** 1.2 × 10⁵ m/s
   - **C.** 1.1 × 10⁻²⁵ m/s
   - **D.** 63 m/s
4. What stops the electron in a hydrogen atom from falling into the proton?
   - **A.** The proton repels it at short distances
   - **B.** It is moving too fast to fall
   - **C.** A force pushes it outward when it gets close
   - **D.** Squeezing it closer raises its kinetic energy faster than the pull lowers its energy
5. Light passes through a slit, and you halve the slit's width. If the slit is already very narrow, what happens to the spread of light on the wall?
   - **A.** It doubles
   - **B.** It stays the same
   - **C.** It halves
   - **D.** It disappears
6. An electron meets a thin barrier it doesn't have the energy to climb over. What can happen?
   - **A.** Sometimes it comes out the other side, because its wave leaks through
   - **B.** It always bounces back, like a ball at a high hill
   - **C.** It gains energy from the barrier and climbs over
   - **D.** It always gets through, because it is so small

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* The narrower the gap, the wider the spread. *Review:* Unit 34: diffraction. *Do:* Look at a lamp through the gap between two fingers. Squeeze the gap narrower: the light smears out wider and the dark lines spread apart.

**Day 2.** *New:* Δx Δp ≥ h/4π. *Review:* Why light fans out from a slit. *Do:* Write the uncertainty principle on a card, and under it, in your own words, why it isn't about clumsy measuring.

**Day 3.** *New:* An electron in an atom can't sit still. *Review:* Δp ≥ h/4πΔx. *Do:* Work out the least uncertainty in speed for an electron in an atom, and compare it with a jet airliner's speed.

**Day 4.** *New:* Why atoms don't collapse: kinetic energy climbs as 1/r². *Review:* The electron in an atom. *Do:* On a calculator, work out 13.6 × (1/x²) − 27.2 × (1/x) for x = 0.5, 1 and 2. Which x gives the lowest total?

**Day 5.** *New:* Zero-point energy and tunnelling. *Review:* Where the total energy is lowest. *Do:* Your phone's memory works by tunnelling. Look at how much storage it has: every bit of it is electrons pushed through a wall.

**Day 6.** *New:* Nothing new: practice. *Review:* The size of hydrogen, from memory. *Do:* Your turn problems 1 to 3, and the electron in the crystal.

**Day 7.** *New:* Read around this: the uncertainty principle and tunnelling. *Review:* Check yourself, with the chapter closed. *Do:* Explain to someone why atoms don't collapse, using the two energies.

## Answers

**With some help.**

> Δp = h/(4πΔx) = (6.626 × 10⁻³⁴ J·s) ÷ (4 × π × 1.0 nm) = 5.3 × 10⁻²⁶ kg·m/s
>
> Δv = Δp/mₑ = (5.3 × 10⁻²⁶ kg·m/s) ÷ (9.109 × 10⁻³¹ kg) = 58,000 m/s

**Your turn.**

1.

> Δv = h/(4πmₑΔx) = (6.626 × 10⁻³⁴ J·s) ÷ (4 × π × (9.109 × 10⁻³¹ kg) × 1.0 mm) = 0.058 m/s

2.

> Δv = h/(4πmΔx) = (6.626 × 10⁻³⁴ J·s) ÷ (4 × π × 0.145 kg × 1.0 mm) = 3.6 × 10⁻³¹ m/s

3.

> y = Lλ/a = 3.0 m × 650 nm ÷ 0.050 mm = 39 mm

**Check yourself.**

1. **A.** Light is a wave, and a wave squeezed through a gap spreads out, more the narrower the gap. Pinning down where the light passes spreads the directions it goes in.
2. **B.** It's a property of waves, not of measurement. A wave confined to a small space is a mixture of many wavelengths.
3. **B.** Δv = h/(4πmₑΔx) = (6.626 × 10⁻³⁴ J·s) ÷ (4 × π × (9.109 × 10⁻³¹ kg) × 0.50 nm) = 1.2 × 10⁵ m/s.
4. **D.** Confinement forces kinetic energy of about (h/2πr)²/2m, growing as 1/r²; the electric energy grows only as 1/r. The total is lowest at the Bohr distance.
5. **A.** The fan's angle is about λ/a: halve a and the angle, and the patch, double.
6. **A.** The wave dies away inside the barrier but not to nothing, so a thin barrier lets a little through. That's tunnelling.

Next, in unit 36, the centre of the atom: the nucleus, a hundred thousand times smaller than the atom, packed with protons that push each other apart, and held together by a force stronger still.
