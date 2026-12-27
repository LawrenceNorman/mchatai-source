<!-- Made from learning/courses/physics-2/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 22 · Magnets and currents

*After this unit you can predict what a current does to a compass, work out the magnetic field near a wire and compare it with the Earth's, and find the push on a wire in a motor.*

**From maths you'll use:** current in amps, from unit 19; π and the circumference of a circle, 2πr; scientific notation.

## The problem

Your phone has a compass in it. It finds north with no needle at all, by measuring the Earth's magnetic field with a sensor the size of a grain of rice. Hold the phone near a speaker or a fridge magnet and the compass goes wrong. Every electric motor, from the one that buzzes your phone to the one that drives an electric car, works on the push between a magnet and a current.

For a long time magnetism and electricity seemed to be quite different things. In 1820 a teacher in Copenhagen showed, in front of his students, that they are not.

## Predict first

A compass sits on a table, pointing north. A wire runs just above it, also north to south. You switch on a big current in the wire. What does the needle do?

- **A.** It swings round toward east or west, across the wire
- **B.** Nothing: a compass feels magnets, not electricity
- **C.** It points along the wire, the way the current flows
- **D.** It spins round and round while the current flows

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Magnets and their fields

A bar magnet has two ends, called its north and south poles: the north pole is the end that, hung freely, turns to point north. Like poles repel and unlike poles attract, the way charges do. But there is a difference. Cut a magnet in half and you don't get a lone north and a lone south; you get two smaller magnets, each with both poles.

A magnet affects the space around it. Call that the magnetic field: at every point it has a strength and a direction, the direction a compass's north pole would point there. A compass needle is a small magnet, and it turns to line up with the magnetic field where it sits. The Earth itself is a great, weak magnet, and that's why a compass points north.

A field's strength is measured in tesla, T. A tesla is a big field: the magnets in a hospital's MRI scanner are a few tesla. The Earth's field at the surface is about 50 μT, microtesla, millionths of a tesla. A fridge magnet's is a few thousandths of a tesla close up.

## The idea: a current makes a magnetic field

In the spring of 1820, Hans Christian Ørsted laid a wire above a compass needle and parallel to it, and sent the current from a strong battery through it. The needle swung round, toward pointing across the wire. Electricity could move a magnet.

A current makes a magnetic field that circles the wire. Picture the field as rings round the wire, closer together near it, where the field is strong. Under the wire, the rings point across it, east or west depending on which way the current flows. That is the prediction. The common wrong idea is that a compass feels magnets and nothing else; a current is a magnet too, while it flows.

![A wire seen end-on, its current coming toward you. The magnetic field circles it in rings, strongest close in. A compass needle beside the wire lines up along the ring through it, not toward the wire.](figures/f1.svg)

How strong is the field? It grows with the current and falls off with distance from the wire. The field at a distance r from a long straight wire is B = μ₀I/(2πr). Here μ₀ (said "mu nought") is the magnetic constant, 1.257 × 10⁻⁶ N/A². The 2πr is the length of the ring at that distance: the same current spread round a longer ring makes a weaker field.

### Worked example: the field near a wire

A wire carries 10 A. The field 2.0 cm from it, and 20 cm from it:

> B = μ₀I/(2πr) = (1.257 × 10⁻⁶ N/A²) × 10 A ÷ (2 × π × 2.0 cm) = 100 μT
>
> B = μ₀I/(2πr) = (1.257 × 10⁻⁶ N/A²) × 10 A ÷ (2 × π × 20 cm) = 10 μT

Close to the wire the field is 2.0 times the Earth's 50 μT, enough to swing a compass well round. Ten times as far away, it is ten times weaker. The wire's field equals the Earth's at

> r = μ₀I/(2πB) = (1.257 × 10⁻⁶ N/A²) × 10 A ÷ (2 × π × 50 μT) = 4.0 cm

Closer than that, the wire's field is the stronger, and a compass under it swings most of the way round to point across the wire. (A compass on a table feels only the level part of the Earth's field, which in many places is well under half of it, so in practice the wire wins even a little farther out.)

![The field of a wire carrying 10 A, against the distance from it. It falls as 1/r. The dashed line is the Earth's field, 50 μT; closer than 4.0 cm, the wire's field is the stronger one.](figures/f2.svg)

Wind the wire into a coil and the rings from each turn add up inside it, making a strong field along the coil's middle, like a bar magnet's. Put an iron core inside and it is stronger still. This is an electromagnet: a magnet you can switch on and off, used in door locks, scrapyard cranes and doorbells.

## The push on a current

If a current pushes on a magnet, then by the third law a magnet pushes back on the current. Lay a wire between the poles of a magnet and switch on a current, and the wire jumps sideways. A wire carrying a current straight across a magnetic field feels a push F = BIL. Here B is the field, I is the current and L is the length of wire inside the field. The push is square to both the wire and the field. Turn the wire to run along the field instead of across it and the push vanishes.

### Worked example: a motor and a speaker

A wire 10 cm long carries 2.0 A straight across a field of 0.50 T between a motor's magnets. The push on it:

> F = BIL = 0.50 T × 2.0 A × 10 cm = 0.10 N

A loudspeaker's coil holds 5.0 m of wire in a field of 1.0 T. When the music sends 0.50 A through it, the push is

> F = BIL = 1.0 T × 0.50 A × 5.0 m = 2.5 N

As the music's current swings back and forth, the push swings with it, and the coil drives the speaker's cone in and out.

A motor is this push, arranged to turn a shaft. A coil of wire on the shaft sits between magnets; the push on one side of the coil is up and on the other side down, so the coil turns. Every half turn the current in the coil is reversed, so the push keeps turning it the same way.

## Your turn

B = μ₀I/(2πr) with r in metres gives tesla; multiply by a million for microtesla. F = BIL for a wire straight across a field.

**With some help.** A phone charger's cable carries 5.0 A. What is the field 1.0 cm from it, and how does it compare with the Earth's?

1. Turn the distance into metres.
2. Work out B = μ₀I/(2πr).
3. Divide by the Earth's field.

**On your own.**

1. A wire carries 20 A. What is the field 5.0 cm from it?
2. A power line carries 100 A. What is its field 10 m below it, on the ground?
3. A wire 0.40 m long carries 3.0 A straight across a field of 0.20 T. How big is the push on it?
4. The power line from problem 2 runs east–west, carrying 100 A. What push does the Earth's field give 100 m of it, if the field crossed it squarely?

## Today

Your phone's compass is a magnetometer, a sensor that measures the magnetic field in microtesla along three directions. Some sensor apps show the raw numbers. Hold the phone flat and turn it slowly: the reading along one direction rises and falls with the Earth's field. Bring a fridge magnet near and the numbers jump.

Every electric motor, in a car, a drill or the fan in a laptop, is F = BIL, built so the push turns a shaft. Coils of wire sit between magnets, and the current in each coil is switched round at the right moment, so the push always turns the shaft the same way.

An MRI scanner uses an electromagnet of a few tesla, tens of thousands of times the Earth's field, made by a big current in a coil cooled until its wire has no resistance at all. That is why you take off everything made of iron before going in.

## Read around this

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 3, *Twenty Troughs and a Compass Needle*. Ørsted's experiment of 1820 step by step: the wire laid over the needle, the needle's swing, and how the swing shrank as the wire moved away. It says: “With the wire in place, the needle turned, and the end nearer the negative side of the battery swung west.”

**[A Pivotal History of Physics, 1820 to 1831: electricity and magnetism turn into each other](com.sevenhillsstudio.mchatai://product/154270C0-D5EF-4246-AD1B-61DB3324302E?applet=StoryMaker)**, chapter 4, *Eleven Years of Trying the Other Way*. What came straight after: Ampère's finding that currents push and pull on each other. It says: “Ampère found that two wires carrying currents act on each other, and he showed that every magnetic effect then known could be traced to currents attracting and repelling one another.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A compass sits on a table, pointing north. A wire runs just above it, also north to south. You switch on a big current in the wire. What does the needle do?
   - **A.** It spins round and round while the current flows
   - **B.** It swings round toward east or west, across the wire
   - **C.** Nothing: a compass feels magnets, not electricity
   - **D.** It points along the wire, the way the current flows
2. A compass sits beside a straight wire. When a current flows, which way does the needle line up?
   - **A.** It doesn't move: a compass feels only magnets
   - **B.** Straight toward the wire
   - **C.** Along the ring of field round the wire, across the line to the wire
   - **D.** Straight away from the wire
3. A wire 0.20 m long carries 5.0 A straight across a field of 0.40 T. How big is the push on it?
   - **A.** 0.016 N
   - **B.** 0.40 N
   - **C.** 1.0 N
   - **D.** 10 N
4. You cut a bar magnet in half across its middle. What do you get?
   - **A.** One magnet and one piece of plain iron
   - **B.** A north pole on its own and a south pole on its own
   - **C.** Two smaller magnets, each with a north and a south pole
   - **D.** Two pieces of iron that are no longer magnets
5. The field near a long straight wire is measured 1 cm away. How strong is it 3 cm away?
   - **A.** A third as strong
   - **B.** Three times as strong
   - **C.** A ninth as strong, as for charges
   - **D.** The same

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Magnets, poles and fields. *Review:* Unit 18: like charges repel. *Do:* Open your phone's compass. Turn round slowly and watch north stay put. Then hold a fridge magnet near the phone and watch it go wrong.

**Day 2.** *New:* A current makes a field that circles the wire. *Review:* What a compass needle lines up with. *Do:* If you have a sensor app that shows the magnetometer in microtesla, note the reading with the phone flat on a table, away from metal.

**Day 3.** *New:* B = μ₀I/(2πr). *Review:* Ørsted's needle: which way did it swing? *Do:* Measure the field with your phone at 5, 10 and 20 cm from a fridge magnet, using a tape measure. How fast does it fall off?

**Day 4.** *New:* Electromagnets: coils and iron. *Review:* Where a 10 A wire's field equals the Earth's. *Do:* Find an electromagnet at home: a doorbell, an electric lock, or the coil in a relay that clicks. Many are in appliances.

**Day 5.** *New:* F = BIL: the push on a current. *Review:* Why a coil makes a strong field. *Do:* Hold your phone near a speaker playing music and watch the magnetometer: the speaker's magnet is strong, and its coil's field wobbles with the sound.

**Day 6.** *New:* Nothing new: practice. *Review:* The motor and the speaker. *Do:* Your turn problems 1 to 4, and the charger cable.

**Day 7.** *New:* Read around this: Ørsted's lecture-room experiment. *Review:* Check yourself, with the chapter closed. *Do:* Count the electric motors in your home: fans, drills, fridges, washing machines, the one that vibrates your phone.

## Answers

**With some help.**

> B = μ₀I/(2πr) = (1.257 × 10⁻⁶ N/A²) × 5.0 A ÷ (2 × π × 1.0 cm) = 100 μT
>
> B/B(Earth) = 100 μT ÷ 50 μT = 2.0

**Your turn.**

1.

> B = μ₀I/(2πr) = (1.257 × 10⁻⁶ N/A²) × 20 A ÷ (2 × π × 5.0 cm) = 80 μT

2. Smaller than the Earth's own field. (A power line's current goes back and forth, so its field does too.)

> B = μ₀I/(2πr) = (1.257 × 10⁻⁶ N/A²) × 100 A ÷ (2 × π × 10 m) = 2.0 μT

3.

> F = BIL = 0.20 T × 3.0 A × 0.40 m = 0.24 N

4.

> F = BIL = 50 μT × 100 A × 100 m = 0.50 N

**Check yourself.**

1. **B.** A current makes a magnetic field that circles the wire. Under a north–south wire that field points east or west, and the needle swings toward it, until the Earth's field and the wire's are balanced.
2. **C.** The field of a straight current makes rings round the wire. A needle lines up with the field, so it points round the ring, square to the line joining it to the wire.
3. **B.** F = BIL = 0.40 T × 5.0 A × 0.20 m = 0.40 N.
4. **C.** Magnetic poles always come in pairs. Each half has its own north and south pole.
5. **A.** B = μ₀I/(2πr): the field of a long straight wire falls as 1/r, not 1/r². Three times as far, a third as strong.

Next, in unit 23, Faraday's question: if a current makes a magnet, can a magnet make a current? It can, if it moves, and that is how almost all our electricity is made.
