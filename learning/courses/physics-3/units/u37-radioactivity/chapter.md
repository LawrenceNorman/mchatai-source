<!-- Made from learning/courses/physics-3/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 37 · Nuclei that fall apart: radioactivity

*After this unit you can say what alpha, beta and gamma radiation are and what stops each, and work out how much of a radioactive sample is left after a whole number of half-lives, N = N₀ × (1/2)ⁿ.*

**From maths you'll use:** the nucleus and binding energy, from unit 36; tunnelling, from unit 35; photons, from unit 32; powers of a half: (1/2)³ = 1/2 × 1/2 × 1/2 = 1/8.

## The problem

In 1896 the French physicist Henri Becquerel left some uranium salts on a photographic plate wrapped in black paper, in a drawer. When he developed the plate, it was fogged in the shape of the salts. The uranium was giving off something that went through paper, on its own, with no light on it and no battery. It still does, year after year, without running down that anyone can measure. Where does the energy come from, and how fast does a lump run out?

## Predict first

A radioactive sample gives off half as much radiation after 8 days as it did at the start. How much will it give off after 16 days?

- **A.** A quarter as much as at the start
- **B.** None: the rest is used up in the second 8 days
- **C.** An eighth as much as at the start
- **D.** Still half: it has settled down

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Three kinds of radiation

Marie Curie named it radioactivity: nuclei breaking up or settling down on their own, throwing out radiation as they do. She and Pierre Curie found two new elements that did it far more strongly than uranium, polonium and radium. Rutherford sorted the radiation by how far it gets through things.

Alpha particles, from unit 36, are helium nuclei. They're heavy and doubly charged, so they crash into the atoms in their way and stop within a few centimetres of air, or a sheet of paper. Beta particles are fast electrons, thrown out of the nucleus itself; a few millimetres of aluminium stops them. Gamma rays are photons, like light but about a million times more energetic than the photons atoms give out in unit 33, and it takes centimetres of lead to cut them down.

## What changes in the nucleus

In alpha decay the nucleus throws out two protons and two neutrons, so it becomes a different element, two places back in the periodic table and four nucleons lighter. The americium-241 in a smoke alarm becomes neptunium-237.

In beta decay a neutron in the nucleus turns into a proton. An electron is made and flung out, along with a nearly undetectable particle called an antineutrino. The nucleus keeps its number of nucleons but gains a proton, so it moves one place up the table: carbon-14 becomes nitrogen-14. A beta particle comes from the nucleus, not from the atom's electrons.

Either way, the new nucleus is often left with energy to spare, and it settles to its lowest level by giving out a gamma ray: the nucleus's version of an atom giving out light. The energy for all of it comes from mass, as in unit 36. The simplest case is a neutron on its own.

### Worked example: a lone neutron

A neutron outweighs a hydrogen atom, which is a proton and an electron together. The difference, and the energy it's worth:

> Δm = mₙ − m(H) = 1.008665 u − 1.007825 u = 8.40 × 10⁻⁴ u
>
> E = Δmc² = (8.40 × 10⁻⁴ u) × (2.998 × 10⁸ m/s)² = 0.782 MeV

So a lone neutron breaks up, after about 10 minutes on average. Inside a stable nucleus it can't: turning into a proton there would leave the nucleus less tightly bound, so it would cost energy rather than give it out.

## Half-life

Now the strange part. Take a single nucleus of iodine-131. There's no telling when it will break up: in the next second, or next year. A nucleus doesn't age or wear out. Picture an alpha particle in a heavy nucleus, trapped behind a wall made by the strong force. Its wave leaks a little way through the wall, as unit 35 described, so every time it strikes the wall it has the same tiny chance of tunnelling out. A nucleus that has lasted a week is exactly as likely to break up tomorrow as a fresh one.

That randomness makes a pile of nuclei perfectly regular. If each nucleus has the same chance of going in each second, then in any stretch of time the same fraction of the pile goes. The time for half of it to go is the half-life, T½. After one half-life, half the nuclei are left; after two, a quarter; after three, an eighth. Each half-life takes away half of what is left, not half of what you started with. The common wrong idea is that a sample runs down at a steady rate, like a candle burning. After n half-lives, the number left is:

N = N₀ × (1/2)ⁿ, where n = t/T½

N₀ is the number you started with. The activity, the number of nuclei breaking up each second, falls the same way, because it goes with the number left. It is measured in becquerels: one becquerel, 1 Bq, is one nucleus breaking up each second.

### Worked example: iodine-131 in a hospital

Iodine gathers in the thyroid gland, so iodine-131 is used to treat thyroid disease. A patient is given 3.7 GBq of it. Its half-life is 8.02 days. After 24.1 days, the number of half-lives and the activity left are:

> n = t/T½ = 24.1 days ÷ 8.02 days = 3.0
>
> A = A₀(1/2)ⁿ = 3.7 GBq × (1/2)³ = 0.46 GBq

An eighth. After seven half-lives:

> t = 7T½ = 7 × 8.02 days = 56.1 days
>
> A = A₀(1/2)⁷ = 3.7 GBq × (1/2)⁷ = 29 MBq

Less than a hundredth of the start, after about two months.

![The activity of the iodine-131 dose over five half-lives. Each half-life halves what is left. The dashed line is the common wrong idea: a sample running down at a steady rate, which would be gone in two half-lives.](figures/f1.svg)

Half-lives run from far less than a second to billions of years. Radon-222's is 3.82 days; americium-241's, 432 years. Uranium-238's is about as long as the Earth has existed, which is why there is still uranium to dig up, and why Becquerel's salts never seemed to run down.

## Carbon dating

Cosmic rays striking nitrogen high in the air keep making carbon-14, so the air's carbon always holds a tiny, steady share of it. Plants take in that carbon, animals eat the plants, and every living thing holds the same share as the air. When it dies it stops taking carbon in, and its carbon-14 halves every 5700 years. Measure the share left and you know how long ago it died.

### Worked example: dating charcoal

Charcoal from an ancient fire has an eighth of the carbon-14 share of fresh wood. An eighth is (1/2)³, three half-lives:

> t = 3T½ = 3 × 5700 years = 17,000 years

After ten half-lives the share left is:

> N/N₀ = (1/2)¹⁰ = 9.8 × 10⁻⁴
>
> t = 10T½ = 10 × 5700 years = 57,000 years

About a thousandth.

That is the limit of carbon dating: beyond about 50,000 years too little is left to measure. Older things are dated with longer-lived nuclei, such as the uranium in a rock's crystals.

## Your turn

Count the half-lives, n = t/T½. What's left is N₀ × (1/2)ⁿ, and the activity falls the same way.

**With some help.** The americium-241 in a smoke alarm has a half-life of 432 years. What fraction of it is left after 864 years?

1. n = t/T½.
2. The fraction left is (1/2)ⁿ.

**On your own.**

1. Radon-222 has a half-life of 3.82 days. What fraction of the radon in a sealed jar is left after 15.3 days?
2. A sample of iodine-131 has an activity of 800 MBq. What is its activity after 40.1 days?
3. Wood from an ancient tomb has a quarter of the carbon-14 share of fresh wood. How old is it?

## Today

Most home smoke alarms hold a speck of americium-241. Its alpha particles let a small current flow through the air in a little chamber; smoke breaks the current and sets off the alarm.

Radon-222 seeps out of the ground into basements. After smoking, it's the biggest cause of lung cancer, and a cheap home kit measures it.

A banana gives off about 15 beta particles a second, from the potassium-40 that all potassium contains.

## Read around this

A Pivotal History of Physics stops at 1850, almost half a century before anyone saw an atom give off radiation of its own. These articles tell this part:

**[Radioactive decay](https://en.wikipedia.org/wiki/Radioactive_decay)**, on Wikipedia. Alpha, beta and gamma decay, Becquerel and the Curies, and how each kind of decay changes the nucleus.

**[Alpha decay](https://en.wikipedia.org/wiki/Alpha_decay)**, on Wikipedia. How an alpha particle tunnels out of a nucleus, the 1928 explanation that tied half-lives to quantum waves.

**[Half-life](https://en.wikipedia.org/wiki/Half-life)**, on Wikipedia. The halving rule, with tables of half-lives from fractions of a second to billions of years.

**[Radiocarbon dating](https://en.wikipedia.org/wiki/Radiocarbon_dating)**, on Wikipedia. How carbon-14 is made in the air, how living things take it in, and how the dates are measured and corrected.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A radioactive sample gives off half as much radiation after 8 days as it did at the start. How much will it give off after 16 days?
   - **A.** None: the rest is used up in the second 8 days
   - **B.** A quarter as much as at the start
   - **C.** Still half: it has settled down
   - **D.** An eighth as much as at the start
2. Which kind of radiation is stopped by a sheet of paper?
   - **A.** None of them: radiation goes through anything
   - **B.** Gamma rays
   - **C.** Beta particles
   - **D.** Alpha particles
3. Radon-222 has a half-life of 3.82 days. How long until a sample is down to 1/16 of what it started with?
   - **A.** 30.6 days
   - **B.** 7.64 days
   - **C.** 61.1 days
   - **D.** 15.3 days
4. A nucleus of iodine-131 has already lasted 8.02 days, one half-life. What's its chance of breaking up in the next 8.02 days?
   - **A.** One half, the same as a fresh nucleus
   - **B.** Certain: its time is up
   - **C.** Less than a half, because it has shown it is stable
   - **D.** More than a half, because it's older
5. A carbon-14 nucleus gives off a beta particle. What does it become?
   - **A.** Nitrogen-14: a neutron has turned into a proton
   - **B.** Boron-14: it has lost a proton
   - **C.** Still carbon-14: the electron came from outside the nucleus
   - **D.** Carbon-13: it has lost a neutron
6. A bone has 1/16 of the carbon-14 share of a living bone. Carbon-14's half-life is 5700 years. How old is the bone?
   - **A.** 23,000 years
   - **B.** 91,000 years
   - **C.** 46,000 years
   - **D.** 360 years

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Alpha, beta and gamma, and what stops each. *Review:* Unit 36: binding energy. *Do:* Look at the label on the back of a smoke alarm: many name americium-241. Its alpha particles couldn't get through the plastic case.

**Day 2.** *New:* Alpha and beta decay change the element. *Review:* Alpha, beta and gamma. *Do:* Find carbon and nitrogen on a periodic table on your phone, then find the element americium becomes after an alpha decay, two places back.

**Day 3.** *New:* A nucleus doesn't age. *Review:* What beta decay does. *Do:* Toss about 40 coins. Take away every one that lands heads, count the rest and write it down. Toss those again, and keep going until none are left.

**Day 4.** *New:* Half-life: N = N₀ × (1/2)ⁿ. *Review:* Your coin counts. *Do:* Plot your coin counts against the toss number in your phone's spreadsheet app. Each toss is a half-life: does the count roughly halve each time?

**Day 5.** *New:* Carbon dating. *Review:* N = N₀ × (1/2)ⁿ. *Do:* Work out the age of a bone with 1/32 of the living share of carbon-14.

**Day 6.** *New:* Nothing new: practice. *Review:* The iodine-131 example, from memory. *Do:* Your turn problems 1 to 3, and the smoke alarm.

**Day 7.** *New:* Read around this: radioactivity, half-life and carbon dating. *Review:* Check yourself, with the chapter closed. *Do:* Explain to someone why a pile of nuclei falls off in halves, using your coins.

## Answers

**With some help.**

> n = t/T½ = 864 years ÷ 432 years = 2.0
>
> N/N₀ = (1/2)² = 0.250

**Your turn.**

1.

> n = t/T½ = 15.3 days ÷ 3.82 days = 4.0
>
> N/N₀ = (1/2)⁴ = 0.063

2.

> n = t/T½ = 40.1 days ÷ 8.02 days = 5.0
>
> A = A₀(1/2)ⁿ = 800 MBq × (1/2)⁵ = 25 MBq

3.

> t = 2T½ = 2 × 5700 years = 11,000 years

**Check yourself.**

1. **B.** Each 8 days halves what is left. After the first 8 days half remains; after the next 8, half of that half, a quarter.
2. **D.** Alpha particles are heavy and doubly charged, so they lose their energy quickly. Gamma rays are very energetic photons and need centimetres of lead.
3. **D.** t = 4T½ = 4 × 3.82 days = 15.3 days.
4. **A.** A nucleus doesn't age. Each one has the same chance of breaking up in each stretch of time, however long it has lasted.
5. **A.** The beta particle is made in the nucleus when a neutron turns into a proton. Same number of nucleons, one more proton: nitrogen.
6. **A.** t = 4T½ = 4 × 5700 years = 23,000 years.

Next, in unit 38, the two ways to get energy from the curve of binding energy: splitting the heaviest nuclei, and joining the lightest, as the Sun does.
