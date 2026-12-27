<!-- Made from learning/courses/physics-2/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 19 · Batteries: voltage and current

*After this unit you can say what the volts and the milliamp-hours on a battery mean, work out how much energy a phone battery holds, and find the power a charger delivers.*

**From maths you'll use:** energy and power, from Book 1, unit 8; electric charge in coulombs, from unit 18; turning hours into seconds.

## The problem

Turn a battery over and it carries two numbers: volts, and often milliamp-hours. A phone battery might say 3.85 V and 4000 mAh; a laptop charger says 20 V and 3.0 A. What do they mean, and which one tells you how long your phone will last?

Unit 18 had charge sitting still. Now it moves. A battery is a pump for charge, and this unit gives the two words for what the pump does: how much charge it moves, and how much energy it gives each bit of charge.

## Predict first

A small 9-volt battery and a big 1.5-volt D cell sit side by side. What does the number of volts on each tell you?

- **A.** How much energy the battery gives each coulomb of charge it pushes round
- **B.** How much energy the battery holds in all
- **C.** How much charge the battery holds
- **D.** How long the battery will last

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Current: charge on the move

Join the two ends of a battery with a wire through a lamp, and charge flows round the loop. In a metal wire the charge that moves is electrons, the loose ones that made metals good conductors of heat in unit 17. Each drifts slowly along; there are so many that a great deal of charge passes any point each second.

How much charge passes each second is the current. Current is the charge that passes each second: I = q/t. Its unit is the ampere, or amp, A: one coulomb per second. A phone charging might take 2.0 A; a lamp, a fraction of an amp.

For historical reasons a current is drawn as flowing from the battery's positive end round to its negative end. Electrons, being negative, actually drift the other way. It makes no difference to any sum in this book.

The milliamp-hours on a battery are a measure of charge. A current of one milliamp (a thousandth of an amp) for one hour is 0.001 coulombs a second for 3,600 seconds: 3.6 coulombs. So a phone battery's

> q = 4000 mAh = 14,000 C

is the charge it can push round before it is flat.

## The idea: voltage is energy per coulomb

A battery doesn't just let charge flow; it pushes it. Chemical reactions inside drive electrons toward the negative end and away from the positive end. Each coulomb that goes out of one end and round the circuit to the other is given energy on the way, which it hands over to the lamp, the motor or the phone's chips.

Voltage is the energy each coulomb of charge carries: V = E/q. Its unit is the volt, V: one joule per coulomb. A 1.5 V battery gives each coulomb that goes round 1.5 joules.

Think of Book 1, unit 8. Lift a kilogram through a height and it gains gh joules; the height says how much energy each kilogram gets. Voltage is the same idea for charge: it says how much energy each coulomb gets, not how many coulombs there are. That is the answer to the prediction. The volts on a battery tell you the energy per coulomb. The common wrong idea is that they tell you how much energy the battery holds.

### The energy in a battery

How much energy, then? Multiply the charge the battery can move by the energy it gives each coulomb. The energy in a battery is its charge times its voltage: E = qV.

### Worked example: the energy in an AA and in a phone

A typical AA battery holds 2500 mAh at 1.5 V. In coulombs, and then in joules:

> q = 2500 mAh = 9000 C
>
> E = qV = 9000 C × 1.5 V = 14,000 J

A phone battery holds 4000 mAh at 3.85 V:

> E = qV = 14,000 C × 3.85 V = 54,000 J
>
> E = 54,000 J = 15 Wh

The phone battery holds about four times the energy of an AA, though its milliamp-hours are not even twice as big: the higher voltage gives each coulomb more energy.

![A battery pushes a current round a loop through a lamp. The current is drawn from the battery's + end round to its − end; each coulomb that goes round carries the battery's voltage in joules, and hands it to the lamp.](figures/f1.svg)

Battery makers often give the energy in watt-hours, Wh. A watt for an hour is 3,600 joules. Airlines limit the batteries you can carry by watt-hours, because the watt-hours say how much energy could come out at once if the battery failed.

## Power: P = IV

Book 1 said power is energy per second. Every second, I coulombs go round, and each one carries V joules. So the energy per second is I times V. The power is the current times the voltage: P = IV.

### Worked example: two chargers

An old USB charger gives 2.0 A at 5.0 V. A laptop's charger gives 3.0 A at 20 V. Their powers:

> P = IV = 2.0 A × 5.0 V = 10 W
>
> P = IV = 3.0 A × 20 V = 60 W

At 2.0 A, refilling the phone's 14,000 C would take, ideally,

> t = q/I = 14,000 C ÷ 2.0 A = 1.9 h

In practice longer, because charging slows down as the battery fills, and some energy turns to heat.

### One electron at a time

A single electron carries charge e. Pushed through 3.85 V, it gains

> E = eV = (1.602 × 10⁻¹⁹ C) × 3.85 V = 6.17 × 10⁻¹⁹ J
>
> E = (6.17 × 10⁻¹⁹ J) = 3.85 eV

That is so small that physicists use a unit made for it: the electronvolt, eV, the energy one electron gains through one volt. An electron through 3.85 V gains 3.85 eV. Book 3 will need this unit for light and atoms, where energies are a few electronvolts.

## Your turn

Turn mAh into coulombs (multiply by 3.6) and hours into seconds. Then I = q/t, E = qV and P = IV.

**With some help.** A power bank is labelled 3000 mAh at 3.7 V. How much energy does it hold, in joules and in watt-hours?

1. Turn the milliamp-hours into coulombs.
2. Multiply by the voltage: E = qV.
3. Divide by 3,600 to get watt-hours.

**On your own.**

1. 12 C of charge passes through a lamp in 4.0 s. What is the current?
2. A torch draws 0.50 A for 1.0 h. How much charge has passed, in coulombs and in milliamp-hours?
3. A 9-volt battery holds 550 mAh. How much energy is that?
4. A 9.0 V supply drives 3.0 A through a small heater. What power does the heater give out?
5. An electron is pushed through 1000 V. How much energy does it gain, in joules and in electronvolts?

## Today

Your phone's battery settings show its health as a percentage of its original capacity: how much charge it can still hold, compared with when it was new. The voltage stays about the same as a battery ages; it is the charge that falls.

Airlines let you carry spare lithium batteries in your hand luggage up to a limit set in watt-hours, usually 100 Wh, and ask you to keep them out of the hold. A big laptop battery is close to that limit.

USB-C chargers agree with the phone or laptop on a voltage before they start, from 5 V up to 20 V or more, because P = IV: a higher voltage gives more power without needing a thicker cable for more current.

## Read around this

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 3, *Twenty Troughs and a Compass Needle*. The first batteries: Volta's pile of metal discs, and Ørsted's twenty troughs of copper and zinc in acid, built to give a steady current. It says: “In 1800 the voltaic pile was invented, and for the first time it gave a steady flow of electricity, a current.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A small 9-volt battery and a big 1.5-volt D cell sit side by side. What does the number of volts on each tell you?
   - **A.** How much energy the battery holds in all
   - **B.** How much energy the battery gives each coulomb of charge it pushes round
   - **C.** How much charge the battery holds
   - **D.** How long the battery will last
2. A car battery is 12 volts and an AA battery is 1.5 volts. What does that tell you for certain?
   - **A.** Each coulomb from the car battery carries eight times the energy
   - **B.** The car battery holds eight times as much energy
   - **C.** The car battery holds eight times as much charge
   - **D.** The car battery will last eight times as long
3. A car's headlamp draws 1.5 A from a 12 V battery. What is its power?
   - **A.** 14 W
   - **B.** 27 W
   - **C.** 18 W
   - **D.** 8.0 W
4. A phone battery holds 4000 mAh at 3.85 V. How much energy is that, in joules?
   - **A.** 5.5 × 10⁷ J
   - **B.** 15,000 J
   - **C.** 3700 J
   - **D.** 54,000 J
5. What does a battery's rating in milliamp-hours measure?
   - **A.** The charge it can push round before it is flat
   - **B.** How fast it can be charged
   - **C.** Its voltage when new
   - **D.** The energy each coulomb gets
6. Why do fast chargers raise the voltage rather than the current?
   - **A.** A higher voltage makes the electrons move faster through the cable
   - **B.** Current wears out the battery and voltage doesn't
   - **C.** A higher voltage puts more charge into the battery
   - **D.** P = IV, so a higher voltage gives more power without needing a thicker cable for more current

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Current: I = q/t, in amps. *Review:* Unit 18: charge, in coulombs. *Do:* Find the label on your phone charger, in small print. Note its output: volts and amps.

**Day 2.** *New:* mAh is charge: 1 mAh is 3.6 C. *Review:* What is an amp? *Do:* Look up your phone's battery capacity in milliamp-hours, in its specifications or settings. Turn it into coulombs.

**Day 3.** *New:* Voltage is energy per coulomb: V = E/q. *Review:* Turn 1,000 mAh into coulombs. *Do:* Collect the batteries in a drawer and read their voltages. Note which numbers repeat: 1.5, 3, 3.7, 9.

**Day 4.** *New:* E = qV: the energy in a battery. *Review:* What the volts on a battery do and don't tell you. *Do:* Work out the energy in your phone's battery in joules and in watt-hours.

**Day 5.** *New:* P = IV. *Review:* E = qV for an AA. *Do:* Work out your charger's power from its label. How long should it take to fill your phone from empty, ideally?

**Day 6.** *New:* Nothing new: practice. *Review:* The electronvolt: the energy one electron gains through one volt. *Do:* Your turn problems 1 to 5, and the power bank.

**Day 7.** *New:* Read around this: the first battery. *Review:* Check yourself, with the chapter closed. *Do:* Open your phone's battery health and see what percentage of its original charge it can still hold.

## Answers

**With some help.**

> q = 3000 mAh = 11,000 C
>
> E = qV = 11,000 C × 3.7 V = 41,000 J
>
> E = 41,000 J = 11 Wh

**Your turn.**

1.

> I = q/t = 12 C ÷ 4.0 s = 3.0 A

2.

> q = It = 0.50 A × 1.0 h = 1800 C
>
> q = 1800 C = 500 mAh

3.

> E = qV = 550 mAh × 9.0 V = 18,000 J

4.

> P = IV = 3.0 A × 9.0 V = 27 W

5. Old television tubes pushed electrons through thousands of volts to make the screen glow.

> E = eV = (1.602 × 10⁻¹⁹ C) × 1000 V = 1.6 × 10⁻¹⁶ J
>
> E = (1.6 × 10⁻¹⁶ J) = 1000 eV

**Check yourself.**

1. **B.** Voltage is energy per coulomb. The total energy is that times the charge the battery can push round before it runs down, which is the milliamp-hours, not the volts.
2. **A.** Voltage is energy per coulomb: 12 ÷ 1.5 = 8. How much energy the battery holds in all depends also on how much charge it can move, E = qV.
3. **C.** P = IV = 1.5 A × 12 V = 18 W.
4. **D.** E = qV = 14,000 C × 3.85 V = 54,000 J.
5. **A.** A current times a time is a charge: one milliamp-hour is 3.6 coulombs. The energy each coulomb gets is the voltage.
6. **D.** Power is current times voltage. Raising the voltage raises the power for the same current, and the cable's limit is on current.

Next, in unit 20, what decides how much current flows: resistance, Ohm's law, and why a thin wire glows while a thick one stays cool.
