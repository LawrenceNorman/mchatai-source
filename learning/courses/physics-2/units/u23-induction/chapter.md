<!-- Made from learning/courses/physics-2/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 23 · Making electricity: induction

*After this unit you can predict when a magnet and a coil make a current, work out the voltage made by a changing field, and say why power lines run at hundreds of thousands of volts.*

**From maths you'll use:** magnetic fields in tesla, from unit 22; P = IV and P = I²R, from units 19 and 20; ratios: a quantity over another.

## The problem

Almost all the electricity you use was made by spinning something: a turbine pushed round by steam, water or wind. Somewhere along the way, motion became current. And before it reached your house, its voltage was raised to hundreds of thousands of volts and then brought down again to the 120 V at your socket.

Both tricks come from one discovery. Unit 22 showed that a current makes a magnetic field. After 1820 many people tried the reverse, to make a current from a magnet, and for eleven years nobody could. In 1831 Michael Faraday found out why.

## Predict first

A coil of wire is joined to a meter that shows any current. You push a strong magnet into the coil and then hold it still inside. While it is held still, what does the meter show?

- **A.** Nothing: there was a flick while the magnet moved, and now no current
- **B.** A steady current, as long as the magnet stays inside
- **C.** A current that slowly fades away
- **D.** A current that keeps growing

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## The idea: only a change makes a current

Faraday wound two coils on an iron ring and joined one to a battery, the other to a meter. A steady current in the first coil did nothing to the second. But at the moment he joined the battery, the meter's needle flicked; at the moment he disconnected it, the needle flicked the other way. Weeks later he pushed a bar magnet into a coil: the needle moved while the magnet moved, and stopped when it stopped. Pulling the magnet out moved the needle the other way.

A magnet makes a current in a coil only while the field through the coil is changing. That is induction: a changing magnetic field drives a current, or, if the circuit is open, makes a voltage across the coil's ends. The common wrong idea is that a magnet sitting in a coil makes a steady current. It makes nothing at all, which is why the eleven years of trying failed: people were watching steady arrangements.

![A bar magnet pushed into a coil joined to a meter. While it moves, the field through the coil changes and the meter shows a current; held still, nothing; pulled out, a current the other way.](figures/f1.svg)

### How big a voltage

What decides the size? How strong the field is, how much area of the coil it passes through, how many turns the coil has, and above all how fast the field changes. Faraday's idea of the field passing through the coil is called the magnetic flux, Φ (the Greek capital phi): the field times the area it crosses, Φ = BA. The voltage a coil makes is its number of turns times how fast the flux through it changes: V = NΔΦ/Δt.

### Worked example: a magnet into a coil

A coil of 200 turns, each of area 4.0 cm². A magnet pushed in over 0.20 s raises the field inside from nothing to 0.10 T. The change of flux, then the voltage:

> ΔΦ = BA = 0.10 T × 4.0 cm² = 4.0 × 10⁻⁵ T·m²
>
> V = NΔΦ/Δt = 200 × (4.0 × 10⁻⁵ T·m²) ÷ 0.20 s = 40 mV

Push it in four times as fast, in 0.050 s, and the voltage is four times as big:

> V = NΔΦ/Δt = 200 × (4.0 × 10⁻⁵ T·m²) ÷ 0.050 s = 160 mV

## Generators

Push a magnet in and out of a coil, over and over, and you get a current that flows one way, then the other. A generator does this smoothly: it spins a coil in a magnetic field, or spins magnets past coils. As the coil turns, the flux through it rises and falls, and the voltage swings back and forth. A generator turns motion into electrical energy by spinning a coil in a magnetic field.

The current it makes reverses many times a second, so it is called alternating current, AC. In North America it reverses 60 times a second; in Europe, 50.

The energy isn't free. The current in the coil feels the push of unit 22, F = BIL, and that push always opposes the turning. The more current you draw, the harder the generator is to turn. A turbine has to keep doing work on it, and by conservation of energy, from Book 1, unit 8, the electrical energy out can never be more than the work put in.

## Transformers and the grid

Faraday's ring was also the first transformer. Wind two coils on one iron core. An alternating current in the first coil makes a field in the iron that keeps changing, and that changing field makes a voltage in the second coil. Each turn of wire gets the same voltage, so the voltages go with the turns. A transformer's voltages are in the ratio of its turns: V₂/V₁ = N₂/N₁. More turns on the second coil steps the voltage up; fewer steps it down.

### Worked example: a step-down transformer

A transformer takes 120 V and must give 6.0 V. Its first coil has 1200 turns. The second coil needs N₂ = N₁V₂/V₁:

> N₂ = N₁V₂/V₁ = 1200 × 6.0 V ÷ 120 V = 60

Why go up at all? Because power lines have resistance, and the heat they waste is I²R. The power you need is P = IV: for the same power, a higher voltage means a smaller current, and the wasted heat goes as the square of the current.

### Worked example: sending power to a town

A town needs 10 MW, sent along lines with a resistance of 5.0 Ω. Sent at 10 kV, the current and the heat lost in the lines:

> I = P/V = 10 MW ÷ 10 kV = 1000 A
>
> P(lost) = I²R = (1000 A)² × 5.0 Ω = 5.0 MW

Half the power lost on the way. Sent at 200 kV instead:

> I = P/V = 10 MW ÷ 200 kV = 50 A
>
> P(lost) = I²R = (50 A)² × 5.0 Ω = 13 kW

About 0.13 percent lost. Twenty times the voltage, a twentieth of the current, a four-hundredth of the waste.

![The power lost in the lines sending 10 MW through 5.0 Ω, against the line's voltage. It falls as one over the voltage squared: 5.0 MW at 10 kV, only 13 kW at 200 kV.](figures/f2.svg)

## Your turn

Φ = BA with the area in square metres; V = NΔΦ/Δt; and for a transformer, V₂/V₁ = N₂/N₁.

**With some help.** A coil of 500 turns of area 10 cm² sits in a field of 0.30 T. The field is switched off in 0.10 s. What voltage does the coil make?

1. The flux falls from BA to nothing: work out ΔΦ = BA, with the area in square metres.
2. V = NΔΦ/Δt.

**On your own.**

1. A transformer has 2000 turns on its first coil and 100 on its second. It is fed 120 V. What voltage comes out?
2. A power station's generator gives 11 kV. A transformer steps it up to 400 kV for the long-distance lines. What turns ratio does it need?
3. A line carries 50 MW at 400 kV with a resistance of 10 Ω. What current flows, and how much power is lost as heat?

## Today

Most of the electricity in the world comes from turbines turning generators, whether the turbine is pushed by steam from burning fuel or a nuclear reactor, by falling water, or by the wind. A solar panel is the main exception: it makes current from light with no moving parts, which Book 3 explains.

Phones charge without a cable on a wireless charger by induction. A coil in the pad carries an alternating current; its changing field passes through a coil in the phone, which makes a voltage that charges the battery. Move the phone off-centre and less flux reaches its coil, and charging slows.

An electric car's motor runs as a generator when you lift off the accelerator. The wheels turn the motor, it makes current that charges the battery, and the push of F = BIL on that current slows the car: regenerative braking.

## Read around this

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 5, *A Ring of Soft Iron*. Faraday's iron ring of 29 August 1831, and the flick of the needle that came only at the making and breaking of the current. It says: “The effects came only while the ring was being magnetised or losing its magnetism, and they vanished the moment that change was complete.”

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 6, *A Magnet Thrust In, a Disc Turned, and a Machine in Months*. The magnet pushed into a coil, the copper disc spun between magnet poles, and the first generator, in the weeks that followed. It says: “What moved the needle was a change: the magnet coming into the coil, or going out of it.”

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 7, *Lesson: A Changing Current, a Changing Pull, a Voltage*. The lesson that works Faraday's rule through with numbers. It says: “The last needs the speed rule from the lesson on Rømer's timing of light: time is distance over speed.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A coil of wire is joined to a meter that shows any current. You push a strong magnet into the coil and then hold it still inside. While it is held still, what does the meter show?
   - **A.** A steady current, as long as the magnet stays inside
   - **B.** A current that keeps growing
   - **C.** A current that slowly fades away
   - **D.** Nothing: there was a flick while the magnet moved, and now no current
2. Faraday's ring had two coils. With a steady current flowing in the first, what did the meter on the second show?
   - **A.** A steady current, the same as the first
   - **B.** A current that grew slowly
   - **C.** Nothing; it flicked only when the current was switched on or off
   - **D.** A steady current, smaller than the first
3. A coil of 100 turns, area 5.0 cm², has a field of 0.20 T pushed into it in 0.10 s. What voltage does it make?
   - **A.** 100 mV
   - **B.** 1.0 mV
   - **C.** 1.0 × 10⁶ mV
   - **D.** 10,000 mV
4. A bicycle's dynamo lights its lamp. Why does it get harder to pedal when the lamp is switched on?
   - **A.** The current in the dynamo's coil feels a push that opposes the turning, so you must do the work
   - **B.** Switching on the lamp makes the dynamo's magnet stronger
   - **C.** It doesn't: the lamp's energy comes from the magnet
   - **D.** The lamp's heat travels down the wire to the wheel
5. Why is electricity sent across country at hundreds of thousands of volts?
   - **A.** The lines would melt at low voltage
   - **B.** High voltage pushes the electricity faster, so it arrives sooner
   - **C.** For the same power, a high voltage needs a small current, and the heat lost in the lines goes as the current squared
   - **D.** High voltage makes the electricity stronger when it arrives

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Only a change makes a current. *Review:* Unit 22: a current makes a magnetic field. *Do:* If you have a bicycle with a dynamo or a wind-up torch, turn it slowly and then fast. Faster turning, brighter light: a faster change.

**Day 2.** *New:* Flux Φ = BA, and V = NΔΦ/Δt. *Review:* What did Faraday's meter do while the magnet was held still? *Do:* Put your phone on a wireless charger, then slide it off-centre. Watch whether charging slows or stops.

**Day 3.** *New:* Generators: motion in, current out. *Review:* V = NΔΦ/Δt for a magnet pushed in fast and slow. *Do:* Find out where your area's electricity is made: most utilities publish the mix of gas, hydro, wind, nuclear and solar.

**Day 4.** *New:* Transformers: V₂/V₁ = N₂/N₁. *Review:* Why a generator gets harder to turn when you draw current. *Do:* Spot the transformers in your street: grey cans on poles or green boxes on the ground, stepping the voltage down for the houses.

**Day 5.** *New:* High voltage cuts the loss: P = I²R. *Review:* A transformer's turns ratio for 120 V to 6 V. *Do:* Find the label on an old-style plug-in adapter, heavy for its size. It contains an iron-cored transformer; read its input and output voltages.

**Day 6.** *New:* Nothing new: practice. *Review:* Sending power to a town, at two voltages. *Do:* Your turn problems 1 to 3, and the coil.

**Day 7.** *New:* Read around this: the ring and the magnet. *Review:* Check yourself, with the chapter closed. *Do:* Next time you ride in an electric or hybrid car, notice the gauge that shows the battery charging as it slows down.

## Answers

**With some help.**

> ΔΦ = BA = 0.30 T × 10 cm² = 3.0 × 10⁻⁴ T·m²
>
> V = NΔΦ/Δt = 500 × (3.0 × 10⁻⁴ T·m²) ÷ 0.10 s = 1.5 V

**Your turn.**

1.

> V₂ = V₁N₂/N₁ = 120 V × 100 ÷ 2000 = 6.0 V

2.

> N₂/N₁ = V₂/V₁ = 400 kV ÷ 11 kV = 36

3. A small fraction of the power: why long-distance lines run at hundreds of kilovolts.

> I = P/V = 50 MW ÷ 400 kV = 130 A
>
> P(lost) = I²R = (130 A)² × 10 Ω = 170 kW

**Check yourself.**

1. **D.** A magnet makes a current in a coil only while the field through the coil changes. Moving in, the field grows and the meter flicks; held still, the field is steady and nothing flows.
2. **C.** A steady current makes a steady field, and a steady field makes no voltage. Only the switching changed the field, so only the switching gave a flick.
3. **A.** V = NΔΦ/Δt = 100 × (1.0 × 10⁻⁴ T·m²) ÷ 0.10 s = 100 mV.
4. **A.** With the lamp on, a current flows in the coil, and F = BIL on it opposes the motion. The electrical energy comes from the extra work you do pedalling.
5. **C.** P = IV: raising V lowers I for the same power. The loss is I²R, so twenty times the voltage cuts the loss four hundred times.

Next, in unit 24, light: how fast it goes, how Rømer first timed it with a moon of Jupiter, and the simple rule for how it bounces off a mirror.
