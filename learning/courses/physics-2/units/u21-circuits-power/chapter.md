<!-- Made from learning/courses/physics-2/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 21 · Circuits, and the bill

*After this unit you can work out currents and resistances for lamps in series and in parallel, say why a house is wired in parallel and when a breaker trips, and turn watts and hours into a cost.*

**From maths you'll use:** Ohm's law and P = IV, from units 19 and 20; adding fractions, for one-over-R; multiplying watts by hours.

## The problem

Old strings of fairy lights went dark all at once when one bulb failed. The lamps in your house don't: turn one off and the others carry on. Switch on the kettle and the toaster together and, in some kitchens, a breaker clicks and everything stops. And once a month, a bill arrives counting kilowatt-hours.

All of these come from two ways of joining things to a battery or a socket, and from one way of counting energy. This unit puts units 19 and 20 to work on real wiring.

## Predict first

Two identical lamps are joined side by side, each straight across a battery. You add a third identical lamp the same way. What happens to the first two?

- **A.** They stay just as bright
- **B.** They get dimmer, because the battery's current is now shared three ways
- **C.** They get brighter
- **D.** They go out

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## In series

Join two lamps one after the other, so the current goes through the first and then the second. That is in series. There is only one path, so by unit 20 the same current goes through both. The current has to push through both resistances, one after the other. In series, the resistances add: R = R₁ + R₂.

The battery's voltage is shared. Each coulomb gets its energy from the battery once, and hands some to the first lamp and the rest to the second.

### Worked example: two lamps in series

Two lamps of 12 Ω each, in series, on a 6.0 V battery. The combined resistance, then the current:

> R = R₁ + R₂ = 12 Ω + 12 Ω = 24 Ω
>
> I = V/R = 6.0 V ÷ 24 Ω = 0.25 A

The voltage across each lamp, and its power:

> V₁ = IR₁ = 0.25 A × 12 Ω = 3.0 V
>
> P₁ = IV₁ = 0.25 A × 3.0 V = 0.75 W

One lamp alone on the battery would take 0.50 A and give 3.0 W.

![Two 12 Ω lamps in series. One path: the same 0.25 A goes through both, and the 6.0 V battery's voltage is shared, 3.0 V each.](figures/f1.svg)

Each lamp gets half the voltage and half the current, so a quarter of the power: two lamps in series are much dimmer than one alone. And if one breaks, the only path is broken, and both go out: the old fairy lights.

## The idea: in parallel

Now join each lamp straight across the battery, side by side. That is in parallel. Each lamp has its own path from one end of the battery to the other, and each coulomb goes through only one of them. In parallel, each branch gets the full voltage, and the currents add.

Now the prediction. Each lamp is straight across the battery, so each still gets 6.0 V and still takes 0.50 A. Adding a third lamp doesn't change the first two at all; the battery just supplies more current in total. The common wrong idea is that a battery gives out a fixed current to be shared. It doesn't: a good battery keeps a fixed voltage, and each lamp draws what its resistance lets through. (A real battery's own small resistance does sag a little as the total current grows, but for a few lamps you won't see it.)

### Worked example: two lamps in parallel

The same two lamps in parallel. Each gets the full 6.0 V, so each takes 0.50 A, as it would alone. The battery's total current:

> I = I₁ + I₂ = 0.50 A + 0.50 A = 1.0 A

The combined resistance, which is the battery's voltage over its total current:

> R = 1/(1/R₁ + 1/R₂) = 1 ÷ (1 ÷ 12 Ω + 1 ÷ 12 Ω) = 6.0 Ω

![The same two lamps in parallel. Each is straight across the battery, so each gets the full 6.0 V and takes 0.50 A; the battery supplies 1.0 A in all.](figures/f2.svg)

Two lamps in parallel take twice the current of one, so together they behave like a resistance of half as much. Adding branches in parallel always lowers the combined resistance, because it adds paths. The rule for the combined resistance is 1/R = 1/R₁ + 1/R₂: add the one-overs, then turn the answer over.

## Your house

Every socket and light in a house is joined in parallel across the supply. A house is wired in parallel, so every appliance gets the full voltage and turning one on adds its current. Switch on the kettle and nothing else changes, except the current coming into the house.

The wires in the walls can only carry so much current before their own I²R heat becomes dangerous. So each circuit has a circuit breaker, a switch that opens by itself when the current passes its rating.

### Worked example: the kettle and the toaster

On a 120 V kitchen circuit with a 15 A breaker, a 1500 W kettle and a 900 W toaster are switched on together. Their currents:

> I₁ = P/V = 1500 W ÷ 120 V = 13 A
>
> I₂ = P/V = 900 W ÷ 120 V = 7.5 A
>
> I = I₁ + I₂ = 13 A + 7.5 A = 21 A

21 A is more than 15 A, so the breaker trips. The most the circuit allows is

> P(max) = IV = 15 A × 120 V = 1800 W

### The bill

Your electricity bill counts energy, but not in joules. It uses the kilowatt-hour, kWh: the energy a one-kilowatt appliance uses in an hour. A kilowatt-hour is a kilowatt for an hour: 3.6 million joules. The energy is the power times the time, E = Pt, with the power in kilowatts and the time in hours.

### Worked example: a kettle's year

A 1500 W kettle runs 4.0 min at a time, 5 times a day. Its energy per day and per year:

> E = 1500 W × 4.0 min × 5 = 0.50 kWh
>
> E = 0.50 kWh × 365 = 180 kWh

At 17 cents a kilowatt-hour, that is about 31 dollars a year.

Swapping one 60 W bulb for a 10 W LED bulb that gives the same light, at 5.0 h a day, saves 91 kWh a year: about 15 dollars, from one bulb.

## Your turn

In series, add the resistances and share the voltage. In parallel, give each branch the full voltage and add the currents. For energy, kilowatts times hours.

**With some help.** Resistors of 4.0 Ω and 6.0 Ω are in series across 12 V. Find the current and the voltage across each.

1. Add the resistances.
2. I = V/R for the whole loop.
3. The voltage across each is V = IR, with its own R. The two should add up to the battery's.

**On your own.**

1. Resistors of 20 Ω and 30 Ω are in parallel across 12 V. What current goes through each, and what does the battery supply?
2. What is the combined resistance of 20 Ω and 30 Ω in parallel?
3. A 2.0 kW heater runs for 3.0 h. How many kilowatt-hours does it use, and what does it cost at 17 cents each?
4. A 1200 W microwave is on a 120 V circuit with a 15 A breaker. How much current does it take, and how much is left for anything else?

## Today

Many power companies have an app or a web page that shows your use hour by hour, counted by the meter on your house. Switch the kettle on and, a little later, you can see it.

A smart plug, the kind you can switch from your phone, often measures the power through it as well. Plug a lamp or a television into one and its app shows the watts, and adds up the kilowatt-hours.

The breaker panel in your house protects the wiring, not the appliances. Each circuit's breaker trips when the total current gets big enough to overheat that circuit's wires, by unit 20's I²R.

## Read around this

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 3, *Twenty Troughs and a Compass Needle*. Ørsted's apparatus described piece by piece, down to the wire that closed the loop. It says: “The circle had to be complete, from one end of the battery to the other.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Two identical lamps are joined side by side, each straight across a battery. You add a third identical lamp the same way. What happens to the first two?
   - **A.** They get brighter
   - **B.** They go out
   - **C.** They stay just as bright
   - **D.** They get dimmer, because the battery's current is now shared three ways
2. Why is a house wired in parallel rather than in series?
   - **A.** So every appliance gets the full voltage and each can be switched on or off by itself
   - **B.** So the current is shared equally among the appliances
   - **C.** So a breaker never trips
   - **D.** So the appliances use less energy
3. What is the combined resistance of 10 Ω and 15 Ω in parallel?
   - **A.** 13 Ω
   - **B.** 25 Ω
   - **C.** 6.0 Ω
   - **D.** 0.17 Ω
4. Two identical lamps in series on a battery are compared with one lamp alone on the same battery. How bright is each of the two?
   - **A.** Just as bright, because the battery is the same
   - **B.** Half as bright exactly, because the power is shared two ways
   - **C.** Much dimmer: each gets half the voltage and half the current
   - **D.** Brighter, because there are two
5. A 2.0 kW heater runs for 3.0 h. How much energy does it use?
   - **A.** 0.67 kWh
   - **B.** 6.0 kWh
   - **C.** 360 kWh
   - **D.** 6000 kWh

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* In series: one path, resistances add. *Review:* Unit 20: current isn't used up. *Do:* Find something in your home that runs on two or more batteries. Look at how they sit: end to end is in series, and their voltages add.

**Day 2.** *New:* In parallel: full voltage each, currents add. *Review:* Why lamps in series are dim. *Do:* Turn on lamps in your house one by one. The ones already on don't dim: they're in parallel.

**Day 3.** *New:* 1/R = 1/R₁ + 1/R₂. *Review:* Series and parallel: which shares the voltage? *Do:* Find your breaker panel and read the amp rating on one or two breakers. Multiply by your mains voltage for the most power that circuit allows.

**Day 4.** *New:* A house is wired in parallel; breakers protect the wires. *Review:* The combined resistance of two equal resistors in parallel. *Do:* Add up the powers of the things you'd run at once in your kitchen. Would they trip one breaker?

**Day 5.** *New:* Kilowatt-hours: E = Pt. *Review:* Why the kettle and toaster trip the breaker. *Do:* Find your last electricity bill or app. Note the kilowatt-hours and the price of one.

**Day 6.** *New:* Nothing new: practice. *Review:* A kettle's year, in kilowatt-hours and dollars. *Do:* Your turn problems 1 to 4, and the series pair.

**Day 7.** *New:* Read around this: the complete circle. *Review:* Check yourself, with the chapter closed. *Do:* Work out what one appliance you use daily costs you a year, from its power and how long it runs.

## Answers

**With some help.**

> R = R₁ + R₂ = 4.0 Ω + 6.0 Ω = 10 Ω
>
> I = V/R = 12 V ÷ 10 Ω = 1.2 A
>
> V₁ = IR₁ = 1.2 A × 4.0 Ω = 4.8 V
>
> V₂ = IR₂ = 1.2 A × 6.0 Ω = 7.2 V

**Your turn.**

1.

> I₁ = V/R₁ = 12 V ÷ 20 Ω = 0.60 A
>
> I₂ = V/R₂ = 12 V ÷ 30 Ω = 0.40 A
>
> I = I₁ + I₂ = 0.60 A + 0.40 A = 1.0 A

2. Less than either one alone, as it must be: check that 12 V over this gives the total current from problem 1.

> R = 1/(1/R₁ + 1/R₂) = 1 ÷ (1 ÷ 20 Ω + 1 ÷ 30 Ω) = 12 Ω

3.

> E = Pt = 2.0 kW × 3.0 h = 6.0 kWh
>
> cost = 6.0 kWh × 0.17 1/(kWh) = 1.0

4.

> I = P/V = 1200 W ÷ 120 V = 10 A
>
> I = I − I = 15 A − 10 A = 5.0 A

**Check yourself.**

1. **C.** Each lamp is straight across the battery, so each gets the battery's full voltage and draws the same current as before. The battery simply supplies more current in all.
2. **A.** In parallel each appliance is straight across the supply, so each gets the full voltage and draws its own current. Switching one off leaves the rest untouched.
3. **C.** R = 1/(1/R₁ + 1/R₂) = 1 ÷ (1 ÷ 10 Ω + 1 ÷ 15 Ω) = 6.0 Ω.
4. **C.** In series the resistance doubles, so the current halves, and each lamp gets half the voltage. Half the current times half the voltage is a quarter of the power each.
5. **B.** E = Pt = 2.0 kW × 3.0 h = 6.0 kWh.

Next, in unit 22, the discovery that joined electricity to magnetism: a current turns a compass needle, and a magnet pushes on a current, which is how every motor works.
