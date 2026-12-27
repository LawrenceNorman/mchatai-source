<!-- Made from learning/courses/physics-2/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 20 · Resistance

*After this unit you can use Ohm's law to find a current or a resistance, work out the resistance of a wire from its size, and say why a toaster's thin wire glows while the cord stays cool.*

**From maths you'll use:** voltage, current and P = IV, from unit 19; the area of a circle, πr²; rearranging a formula.

## The problem

A toaster and the cord that feeds it carry exactly the same current. Yet the toaster's wires glow orange and the cord stays cool in your hand. A phone charger's cable can be thin; the cable to an electric cooker is as thick as a finger. And plug a small lamp and a kettle into the same socket, at the same voltage, and the kettle draws many times the current.

The missing idea is resistance: how hard it is to push a current through something. It decides how much current a voltage drives, and where the energy turns into heat.

## Predict first

A battery drives a current round a loop through a lamp. Compare the current in the wire going into the lamp with the current in the wire coming out.

- **A.** They are the same
- **B.** Less comes out, because the lamp uses some of it up
- **C.** More comes out, because the lamp adds to it
- **D.** None comes out: it all turns into light

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## The idea: Ohm's law

Electrons drifting through a wire keep bumping into the metal's atoms, and each bump turns some of their energy into jiggling: into heat. The harder this makes it to push a current through, the more voltage you need for each amp. Resistance is the voltage it takes per amp of current: R = V/I.

Its unit is the ohm, Ω (the Greek capital omega): one volt per amp. In 1827 Georg Ohm found that for a metal wire at a steady temperature, R stays the same whatever the voltage: double the voltage and the current doubles. That is Ohm's law, usually written V = IR.

### Worked example: a lamp and a kettle

A small lamp takes 0.50 A from a 6.0 V battery. Its resistance:

> R = V/I = 6.0 V ÷ 0.50 A = 12 Ω

A 1500 W kettle on a 120 V socket. First its current, from P = IV, then its resistance:

> I = P/V = 1500 W ÷ 120 V = 13 A
>
> R = V/I = 120 V ÷ 13 A = 9.2 Ω

At the same voltage, a smaller resistance lets a bigger current through, and a bigger current at the same voltage is more power.

![Ohm's law: for a fixed resistance, the voltage needed goes up in step with the current. The lamp's line, R = 12 Ω, passes through 0.50 A at 6.0 V. Half the resistance needs half the voltage for the same current.](figures/f1.svg)

### Current isn't used up

Now the prediction. In a single loop the current is the same everywhere: going into the lamp, coming out of it, and all the way back to the battery. Charge is conserved, and it can't pile up inside the lamp, so every coulomb that goes in must come out. Current is not used up: the same current comes back to the battery as left it.

What the lamp uses is energy. Each coulomb arrives carrying the battery's 6.0 V worth of energy, 6 joules, and leaves with almost none; the lamp has turned it into light and heat. The common wrong idea is that the lamp uses up the current. Think of a bicycle chain: the chain isn't used up going round, but it carries energy from the pedals to the back wheel.

## The resistance of a wire

What sets a wire's resistance? Its length, since a longer wire means more bumps on the way. Its thickness, since a thicker wire has more room for electrons to pass side by side. And its material, through a number called its resistivity, ρ (the Greek letter rho, the letter Book 1 used for density). A wire's resistance is R = ρL/A: a longer wire has more, a thicker one less. Here L is the length and A the area of the cut end, the cross-section.

Copper has a low resistivity, 1.68 × 10⁻⁸ Ω·m, which is why wires are made of it. Nichrome, an alloy of nickel and chromium, has 1.10 × 10⁻⁶ Ω·m, about 65 times as much, and is used where you want heat.

### Worked example: a toaster wire

A toaster's heating wire is 1.0 m of nichrome, 0.30 mm across. The area of its cross-section, then its resistance:

> A = π(d/2)² = π × (0.30 mm ÷ 2)² = 0.071 mm²
>
> R = ρL/A = (1.10 × 10⁻⁶ Ω·m) × 1.0 m ÷ 0.071 mm² = 15 Ω

On a 120 V socket it gives out P = V²/R:

> P = V²/R = (120 V)² ÷ 15 Ω = 960 W

## Resistance makes heat

Put P = IV together with V = IR and you get two more ways to write the power turned into heat in a resistance. The heat a current makes in a resistance is P = I²R. And, since I = V/R, it is also P = V²/R, the handy form when you know the voltage.

Now the toaster and its cord. The same current flows through both, so the heat in each goes with its resistance. The kettle's element has a resistance hundreds of times that of its copper cord, so it gets hundreds of times the heat.

### Worked example: the kettle and its cord

The kettle's cord holds two copper wires, out and back, 4.0 m in all, each 1.0 mm across. The cross-section and the resistance:

> A = π(d/2)² = π × (1.0 mm ÷ 2)² = 0.79 mm²
>
> R = ρL/A = (1.68 × 10⁻⁸ Ω·m) × 4.0 m ÷ 0.79 mm² = 0.085 Ω

The same current, 13 A, flows through the cord and the element. The heat in each:

> P = I²R = (13 A)² × 0.085 Ω = 14 W
>
> P = I²R = (13 A)² × 9.2 Ω = 1600 W

The cord makes 14 W, spread along its whole length: barely warm. That's also why a cooker's cable is thick. It carries a bigger current, and the heat goes as the square of the current; a thicker wire has less resistance, so it keeps I²R small.

## Your turn

V = IR, R = ρL/A with lengths in metres, and P = I²R or V²/R for the heat.

**With some help.** A 220 Ω resistor is joined to a 9.0 V battery. What current flows?

1. Rearrange V = IR to I = V/R.
2. Divide, and give the answer in milliamps.

**On your own.**

1. A car's lamp takes 0.40 A at 12 V. What is its resistance?
2. What is the resistance of 100 m of copper wire 2.0 mm across?
3. A heater of 50 Ω is plugged into a 120 V socket. What current does it take, and what power does it give out?
4. A loose connection in a plug has a resistance of 0.10 Ω and carries 2.0 A. How much heat does it make?

## Today

Extension cords carry a rating in amps. Run a heater and a kettle from one cord and the current can pass the rating; the cord's own I²R heat rises with the square of the current, and its insulation can soften. The rating is there to keep the cord's heat low.

Electric cars and phones charge fastest with high voltage and moderate current, for the same reason. The heat in the cable goes as I²R, so doubling the voltage instead of the current keeps the cable cool.

A phone's battery has a little internal resistance of its own. When it is cold or old that resistance grows, the voltage sags under load, and a phone can shut down while it still reports some charge left.

## Read around this

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 3, *Twenty Troughs and a Compass Needle*. How strong a battery Ørsted needed for his 1820 experiment, judged by whether its current could heat a wire. It says: “A smaller battery would do, as long as it was strong enough to heat a metal wire red hot.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A battery drives a current round a loop through a lamp. Compare the current in the wire going into the lamp with the current in the wire coming out.
   - **A.** None comes out: it all turns into light
   - **B.** They are the same
   - **C.** More comes out, because the lamp adds to it
   - **D.** Less comes out, because the lamp uses some of it up
2. In a torch, a battery drives a current through a bulb and back. Which is true?
   - **A.** The current gets smaller after the bulb, because the bulb uses some up
   - **B.** The current is the same everywhere in the loop; the bulb takes energy from the charge
   - **C.** The current is biggest at the battery's negative end
   - **D.** The current stops at the bulb and turns into light
3. A 24 V supply is joined across an 8.0 Ω resistor. What current flows?
   - **A.** 190 A
   - **B.** 72 A
   - **C.** 3.0 A
   - **D.** 0.33 A
4. A wire is replaced by one of the same metal, twice as long and twice as thick across (so four times the cross-section). How does its resistance compare?
   - **A.** Twice as much
   - **B.** The same, because the two changes cancel
   - **C.** Four times as much
   - **D.** Half as much
5. A toaster and its cord carry the same current. Why do the toaster's wires glow and the cord stays cool?
   - **A.** The cord's insulation stops it getting hot
   - **B.** The cord carries less current than the toaster
   - **C.** The toaster's wires have far more resistance, and the heat is I²R
   - **D.** Copper doesn't heat up when a current flows

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Ohm's law: V = IR. *Review:* Unit 19: P = IV. *Do:* Find the power rating on two appliances, a lamp and a kettle or hair dryer. Work out the current each takes from your sockets.

**Day 2.** *New:* Current isn't used up; energy is. *Review:* R = V/I for a lamp. *Do:* Look at a torch or a bicycle light and trace the loop: battery, switch, bulb and back. The same current runs all the way round.

**Day 3.** *New:* R = ρL/A. *Review:* Why the bulb doesn't use up current. *Do:* Measure the cord on an appliance with a tape measure. Guess its wires' thickness and work out their resistance.

**Day 4.** *New:* P = I²R and P = V²/R. *Review:* What does twice the length do to R? Twice the diameter? *Do:* Feel the cord of a kettle or a hair dryer after a minute's use, and the appliance's body. The cord stays barely warm.

**Day 5.** *New:* Thick cables for big currents. *Review:* P = I²R for the cord against the element. *Do:* Find the amp rating on an extension cord or power strip, and add up the currents of what you'd plug into it.

**Day 6.** *New:* Nothing new: practice. *Review:* The toaster wire, step by step. *Do:* Your turn problems 1 to 4, and the resistor.

**Day 7.** *New:* Read around this: a battery strong enough to heat a wire. *Review:* Check yourself, with the chapter closed. *Do:* Look inside a toaster, unplugged and cold, and find the coils of thin nichrome wire that glow.

## Answers

**With some help.**

> I = V/R = 9.0 V ÷ 220 Ω = 41 mA

**Your turn.**

1.

> R = V/I = 12 V ÷ 0.40 A = 30 Ω

2.

> A = π(d/2)² = π × (2.0 mm ÷ 2)² = 3.1 mm²
>
> R = ρL/A = (1.68 × 10⁻⁸ Ω·m) × 100 m ÷ 3.1 mm² = 0.54 Ω

3.

> I = V/R = 120 V ÷ 50 Ω = 2.4 A
>
> P = V²/R = (120 V)² ÷ 50 Ω = 290 W

4. Small, but all in one tiny spot: why a loose plug can get hot enough to scorch.

> P = I²R = (2.0 A)² × 0.10 Ω = 0.40 W

**Check yourself.**

1. **B.** Charge is conserved and can't pile up in the lamp, so every coulomb that goes in comes out. What the lamp takes is energy: each coulomb leaves with less of it.
2. **B.** Charge can't pile up or vanish, so the same current flows all the way round. Each coulomb leaves the bulb with less energy, not less charge.
3. **C.** I = V/R = 24 V ÷ 8.0 Ω = 3.0 A.
4. **D.** R = ρL/A. Twice the length doubles R; twice the diameter gives four times the area, which divides R by four. Overall, 2 ÷ 4 = a half.
5. **C.** The current is the same in both. The heat is I²R, so the part with the big resistance, the thin nichrome, gets nearly all of it.

Next, in unit 21, circuits with more than one thing in them: lamps in a row and side by side, the wiring in your house, and what a kilowatt-hour on your bill is.
