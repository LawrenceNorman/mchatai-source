<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 38 · Splitting and joining: fission and fusion

*After this unit you can work out the energy from splitting uranium and from joining hydrogen, compare a kilogram of nuclear fuel with a kilogram of petrol, and say how a chain reaction runs and how the Sun shines.*

**From maths you'll use:** binding energy and its curve, from unit 36; E = mc², from unit 30; tunnelling, from unit 35; power is energy each second, from Book 1.

## The problem

Unit 36 found energy at both ends of the curve of binding energy: join the lightest nuclei, or split the heaviest. Both are done. One lights every star; the other makes about a tenth of the world's electricity. How much does each give, and why is one so much easier to start than the other?

## Predict first

Kilogram for kilogram, which gives out more energy: splitting uranium-235, or joining hydrogen into helium?

- **A.** Joining hydrogen, by several times
- **B.** Splitting uranium: a big nucleus has more energy to give
- **C.** They give exactly the same
- **D.** Neither gives out energy; both need it put in

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Splitting uranium

In 1938 Otto Hahn and Fritz Strassmann, in Berlin, fired neutrons at uranium and found barium among the products, an element about half uranium's size. Lise Meitner and her nephew Otto Frisch worked out what had happened: the uranium nucleus had split in two, like a wobbling drop of water pinching into two drops. They borrowed the word fission from biology, where a cell splits in two, and with E = mc² they found it gave out about 200 MeV.

A neutron is the right thing to start it. Having no charge, it isn't pushed away, and it slips straight into the nucleus. Uranium-235 swallows a slow neutron, wobbles, and splits into two middle-sized nuclei, such as barium and krypton, and two or three spare neutrons. The fragments fly apart, pushed by their own protons, and their energy ends up as heat.

### Worked example: a kilogram of uranium-235

Each split gives out 200 MeV. As a share of the uranium nucleus's own mass-energy, that is:

> fraction = 200 MeV ÷ (235.04393 u × (2.998 × 10⁸ m/s)²) = 9.1 × 10⁻⁴

About a thousandth: the fragments weigh about a thousandth less than the uranium. In 1.00 kg of uranium-235, the number of nuclei and the energy if they all split:

> N = m/m(U) = 1.00 kg ÷ 235.04393 u = 2.56 × 10²⁴
>
> e = NE/m = (2.56 × 10²⁴) × 200 MeV ÷ 1.00 kg = 8.2 × 10¹³ J/kg

Against burning petrol:

> ratio = (8.2 × 10¹³ J/kg) ÷ 46.4 MJ/kg = 1.8 × 10⁶

Nearly two million times more.

## A chain reaction

The spare neutrons are the key. Each can split another uranium nucleus, which gives out more neutrons, which split more. This is a chain reaction. If each split sets off two more, the number of splits doubles every generation, and a generation takes far less than a millionth of a second.

![A chain reaction. A neutron splits a uranium-235 nucleus into two fragments and spare neutrons (two drawn here; two or three in fact), and each spare neutron can split another nucleus. Unchecked, the splits double every generation. A reactor's control rods soak up neutrons until each split sets off just one more.](figures/f1.svg)

In a reactor, control rods made of boron or cadmium soak up the extra neutrons, so that on average each split sets off exactly one more and the reaction runs steadily. Its heat boils water, and the steam turns generators as in any power station. Most uranium is uranium-238, which doesn't split this way; only about one atom in 140 is uranium-235, so reactor fuel is enriched to a few per cent of it.

### Worked example: a power station's day

A large reactor makes 3.0 GW of heat, of which about a third becomes electricity. In one day:

> E = Pt = 3.0 GW × 1 day = 2.6 × 10¹⁴ J

The uranium-235 it splits, and the petrol that would give the same heat:

> m = E/e = (2.6 × 10¹⁴ J) ÷ (8.2 × 10¹³ J/kg) = 3.2 kg
>
> m = E/e = (2.6 × 10¹⁴ J) ÷ 46.4 MJ/kg = 5.6 × 10⁶ kg

## Joining hydrogen

At the light end of the curve the energy comes from fusion: joining small nuclei into bigger ones. The easiest pair is deuterium and tritium, which join into helium-4 and a spare neutron.

### Worked example: deuterium and tritium

What goes in, a deuterium atom and a tritium atom, against what comes out, a helium-4 atom and a neutron:

> Δm = m(D) + m(T) − m(He) − mₙ = 2.014102 u + 3.016049 u − 4.002603 u − 1.008665 u = 0.018883 u
>
> E = Δmc² = 0.018883 u × (2.998 × 10⁸ m/s)² = 17.6 MeV

For each kilogram of fuel, and against uranium-235:

> e = E/(m(D) + m(T)) = 17.6 MeV ÷ (2.014102 u + 3.016049 u) = 3.38 × 10¹⁴ J/kg
>
> ratio = (3.38 × 10¹⁴ J/kg) ÷ (8.2 × 10¹³ J/kg) = 4.1

The light end of the curve is far steeper than the heavy end. Kilogram for kilogram, fusion gives several times more than fission. The common wrong idea is that a heavier nucleus has more energy to give; it has more nucleons, but each gains far less. And the fuel is everywhere: there's deuterium in all water.

## Why fusion is hard

The trouble is getting the nuclei together. Both are positive, and the strong force only takes hold within a few femtometres, so they must be thrown at each other fast enough to beat their electric push. That means a gas at more than 100 million kelvin, hotter than the centre of the Sun, held long enough and dense enough for the nuclei to meet. No wall could touch it. Machines called tokamaks hold it in magnetic fields; others crush tiny pellets of fuel with lasers. In December 2022 the National Ignition Facility in California got more energy out of a pellet than its lasers put in, the first time anyone had. No power station yet runs on fusion.

## How the Sun shines

The Sun does it the slow way. In its core, at about 15 million kelvin, protons join in a chain of steps, two of them turning into neutrons on the way, until four hydrogen nuclei have become one helium nucleus. Even there, protons rarely get close enough. It happens only by tunnelling, from unit 35, and a given proton waits billions of years on average. But there are so many protons that the Sun shines anyway.

### Worked example: the Sun's rate

The Sun's power, from sunlight at the Earth, 1361 W/m², spread over a sphere 1.496 × 10¹¹ m in radius, as in unit 30:

> L = 4πr²S = 4 × π × (1.496 × 10¹¹ m)² × 1361 W/m² = 3.83 × 10²⁶ W

Four hydrogen atoms against one helium-4 atom:

> Δm = 4m(H) − m(He) = 4 × 1.007825 u − 4.002603 u = 0.028697 u
>
> E = Δmc² = 0.028697 u × (2.998 × 10⁸ m/s)² = 26.7 MeV

How many times a second that happens, and the hydrogen it uses:

> rate = (3.83 × 10²⁶ W) ÷ 26.7 MeV = 8.95 × 10³⁷ a second
>
> m = 4 × 1.007825 u × (8.95 × 10³⁷ a second) = 5.99 × 10¹¹ kg/s

The Sun has been doing this for 4.6 × 10⁹ years, and it is only about half way through its hydrogen.

## Your turn

Energy from masses: what goes in minus what comes out, times c², which is 931.5 MeV for every u. Energy from a mass of uranium-235: the number of nuclei times 200 MeV.

**With some help.** How much energy does the Sun's reaction give for each kilogram of hydrogen, and how many times more is that than splitting uranium-235?

1. Divide the energy of one reaction by the mass of four hydrogen atoms.
2. Divide by uranium-235's energy for each kilogram.

**On your own.**

1. A reactor makes 1.0 GW of heat all year. How much uranium-235 does it split in 1 year?
2. How many uranium-235 nuclei must split each second to make 1.0 W of heat?
3. A fusion power station makes 0.50 GW of heat from deuterium and tritium. How many reactions a second does it need?

## Today

About a tenth of the world's electricity comes from fission. A reactor makes no carbon dioxide as it runs, though it leaves spent fuel that stays dangerously radioactive for thousands of years.

NASA's Perseverance rover on Mars runs on the heat of plutonium-238 breaking up. That's radioactivity, not fission, but nuclear energy all the same.

The sunlight on your skin began as protons joining in the Sun's core, thousands of years ago. It took that long to work its way out, and then 8 minutes to reach you.

## Read around this

A Pivotal History of Physics stops at 1850, almost a century before anyone split a nucleus. These articles tell this part:

**[Nuclear fission](https://en.wikipedia.org/wiki/Nuclear_fission)**, on Wikipedia. Hahn, Strassmann, Meitner and Frisch, the energy of a split, and chain reactions in reactors.

**[Nuclear chain reaction](https://en.wikipedia.org/wiki/Nuclear_chain_reaction)**, on Wikipedia. How spare neutrons keep a reaction going, and how reactors keep it steady.

**[Fusion power](https://en.wikipedia.org/wiki/Fusion_power)**, on Wikipedia. Why fusion is hard to start, the machines built to try, and where they have reached.

**[Proton–proton chain](https://en.wikipedia.org/wiki/Proton%E2%80%93proton_chain)**, on Wikipedia. The steps by which the Sun turns hydrogen into helium, and why each takes so long.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Kilogram for kilogram, which gives out more energy: splitting uranium-235, or joining hydrogen into helium?
   - **A.** Joining hydrogen, by several times
   - **B.** Neither gives out energy; both need it put in
   - **C.** They give exactly the same
   - **D.** Splitting uranium: a big nucleus has more energy to give
2. What keeps a chain reaction going?
   - **A.** Each split gives out neutrons that can split more nuclei
   - **B.** The fragments crash into other nuclei and split them
   - **C.** The heat from one split melts the next nucleus
   - **D.** Electricity from the reactor is fed back in
3. How much energy comes from splitting every nucleus in 25 g of uranium-235?
   - **A.** 1.3 × 10²⁵ J
   - **B.** 2.1 × 10¹² J
   - **C.** 2.1 × 10¹⁵ J
   - **D.** 1.2 × 10⁶ J
4. Why is fusion so much harder to start than fission?
   - **A.** Light nuclei have very little energy to give
   - **B.** It needs slow neutrons, and they are rare
   - **C.** Both nuclei are positive, so they must be slammed together against their electric push
   - **D.** There isn't enough deuterium on Earth
5. What powers the Sun?
   - **A.** Hydrogen nuclei joining into helium in its core
   - **B.** Uranium splitting in its core
   - **C.** Burning, like coal or gas
   - **D.** Its own radioactivity
6. Two deuterium atoms can, rarely, join into one helium-4 atom. How much energy does that give out?
   - **A.** 26.7 MeV
   - **B.** 23.8 MeV
   - **C.** 0.0256 MeV
   - **D.** 5.96 MeV

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Fission: splitting uranium-235. *Review:* Unit 36: the curve of binding energy. *Do:* Put a drop of water on a waxy leaf or baking paper and pull it apart with a toothpick until it pinches into two. That was Meitner's picture of a splitting nucleus.

**Day 2.** *New:* A kilogram of uranium-235 against a kilogram of petrol. *Review:* Splitting uranium. *Do:* Find your home's electricity use for a year on a bill, in kWh, and work out how many grams of uranium-235 would make it, counting a third of the heat as electricity.

**Day 3.** *New:* Chain reactions. *Review:* The energy in a kilogram of uranium-235. *Do:* Stand dominoes in a line, then in a pattern where each one knocks over two. Time with your phone how long each takes to fall.

**Day 4.** *New:* Fusion: deuterium and tritium. *Review:* Chain reactions. *Do:* Work out the deuterium–tritium energy again from the constants table, without looking at the worked example.

**Day 5.** *New:* Why fusion is hard, and how the Sun does it. *Review:* Deuterium and tritium. *Do:* Feel sunlight on your hand, without looking at the Sun. Work out how much hydrogen the Sun turned into helium while you read this sentence.

**Day 6.** *New:* Nothing new: practice. *Review:* The Sun's rate, from memory. *Do:* Your turn problems 1 to 3, and the Sun's energy for each kilogram.

**Day 7.** *New:* Read around this: fission, fusion and the Sun. *Review:* Check yourself, with the chapter closed. *Do:* Explain to someone why both splitting and joining nuclei give out energy, using the curve of binding energy.

## Answers

**With some help.**

> e = E/(4m(H)) = 26.7 MeV ÷ (4 × 1.007825 u) = 6.39 × 10¹⁴ J/kg
>
> ratio = (6.39 × 10¹⁴ J/kg) ÷ (8.2 × 10¹³ J/kg) = 7.8

**Your turn.**

1.

> E = Pt = 1.0 GW × 1 year = 3.2 × 10¹⁶ J
>
> m = E/e = (3.2 × 10¹⁶ J) ÷ (8.2 × 10¹³ J/kg) = 390 kg

2.

> rate = 1.0 W ÷ 200 MeV = 3.1 × 10¹⁰ a second

3.

> rate = 0.50 GW ÷ 17.6 MeV = 1.8 × 10²⁰ a second

**Check yourself.**

1. **A.** The curve of binding energy climbs steeply at the light end and falls gently at the heavy end. Joining hydrogen into helium gains about 7 MeV for each nucleon; splitting uranium gains less than 1 MeV for each.
2. **A.** The fragments are positive and are pushed away by other nuclei. The spare neutrons have no charge, so they slip into the next nucleus.
3. **B.** E = m/m(U)E = 25 g ÷ 235.04393 u × 200 MeV = 2.1 × 10¹² J.
4. **C.** Fusion gives more energy per kilogram than fission. The hard part is getting two positive nuclei within a few femtometres, which takes over 100 million kelvin.
5. **A.** Unit 30 showed a burning Sun would last only thousands of years. Fusion of hydrogen into helium gives millions of times more for each kilogram.
6. **B.** E = Δmc² = 0.025601 u × (2.998 × 10⁸ m/s)² = 23.8 MeV.

Next, in unit 39, the last of the series: how photons and electrons in solids make the light of an LED, the beam of a laser and the electricity from sunlight.
