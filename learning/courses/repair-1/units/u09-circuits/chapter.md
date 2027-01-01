<!-- Made from learning/courses/repair-1/course/ by learning/courses/repair-1/tools/build.py. Do not edit. -->
# Unit 9 · Circuits, and what trips them

**After this unit you can:**

- Trace one circuit from its breaker to its outlets, and write it on the panel's chart
- Turn watts into amps, and add up the load on a circuit against its breaker
- Say why a breaker tripped, and test a GFCI

**What this unit uses:** Circuits, volts and watts, from Learning Physics; The panel and resetting a tripped breaker, from unit 1; The voltage tester, named in unit 2 as a tool for one job.

## The problem

Half the kitchen goes dead. The kettle stops, the clock on the microwave goes dark, and the rest of the home carries on as if nothing had happened.

You already know how to reset a breaker. This unit is about why it tripped, so that it does not trip again tomorrow, and about telling a nuisance from a warning.

## The kettle and the heater

Next on the envelope: "kitchen power cuts out". On a cold October morning Tess has a small electric heater running by the kitchen table. She switches the kettle on. A minute later both stop. In the hall closet, breaker 5 has tripped. The paper chart on the panel's door says "5" and then nothing.

## The idea

**Out and back.** A **circuit** is a loop. Current leaves the panel through one breaker and runs along the hot wire to every outlet on that loop. It passes through whatever is plugged in and switched on, and it comes back along a second wire, the neutral. A third wire, the ground, is a spare path that should carry nothing. One breaker guards one loop, and one loop usually feeds several outlets.

![One circuit, from the panel to four outlets and back. Current goes out through breaker 5 along the hot wire, through the kettle and the heater, and comes back along the neutral wire. The ground wire is a spare path that should carry nothing. The kettle and the heater draw 12.5 amps each, 25 together, on a breaker marked 20.](figures/09-f1.svg)

**Amps from watts.** An **amp** measures how much current is flowing. A **watt** measures how fast an appliance uses energy, and the number is printed on its label. Outlets in the United States supply 120 volts. Divide the watts by 120 and you have the amps.

Every breaker has its limit printed on its handle: 15 or 20 for most rooms. Add up the amps of everything running on one circuit. If the sum is over the number on the handle, the breaker trips.

**Three reasons a breaker trips.**

- **Overload.** Too much is running at once. The breaker warms up and trips, sometimes after a minute or more. Unplug something and it resets and stays on.
- **Short circuit.** The hot wire meets the neutral directly, in a damaged cord or a broken appliance. The current leaps, and the breaker trips at once.
- **Ground fault.** Current escapes the loop and finds another way to the ground, through water or through a person.

An overload is a nuisance. The other two are warnings.

**The GFCI.** A **GFCI** is an outlet with two small buttons, Test and Reset. It compares the current going out with the current coming back. If they differ, some current is escaping, and it cuts the power in an instant. It belongs wherever water is. A fact sheet from the Consumer Product Safety Commission, read in 2026, lists when the national code began to ask for one in new homes: bathrooms since 1975, kitchens since 1987. An older home may have none. The same sheet says to test each one at least once a month.

**A map of the panel.** A chart that says which breaker feeds which outlets turns a guess into a fact. You make it with a lamp, a pencil and a voltage tester: a pen that beeps when its tip is near anything carrying power. This book's rule for every electrical task, even one screw: the breaker off first, then the tester to prove it.

## Worked example

1. **Add up the amps.** The labels say 1,500 watts on the kettle and 1,500 on the heater.

```
kettle = 1,500 W ÷ 120 V = 12.5 A
heater = 1,500 W ÷ 120 V = 12.5 A
together = 12.5 A + 12.5 A = 25 A
```

Breaker 5 has 20 on its handle. Twenty-five is over twenty. This was an overload.

2. **Reset.** She unplugs the heater, pushes breaker 5 fully off, then on. It holds.

3. **Prove the tester.** Her new tester beeps at a kitchen outlet she knows is on. A tester is believed only after it has beeped at something that has power.

4. **Map breaker 5.** In a shared home you would tell everyone first. She switches breaker 5 off and walks round with a small lamp. The lamp stays dark at the three counter outlets and at the one by the table. The tester is silent at all four. Everything else works. She writes on the chart: "5: kitchen counter, three outlets, and table outlet. 20 amps." Then she switches it back on.

5. **Fill in the chart.** One breaker at a time, over a week, the same way. Breaker 6 turns out to be the refrigerator alone. Breaker 9, a 15, is the bedroom. By Sunday all twelve lines are filled in.

6. **Change the habit.** The kettle alone is 12.5 amps on a 20, and so is the heater. She writes under the chart: "Breaker 5: one thing that makes heat at a time."

7. **Press Test.** The bathroom outlet has the two buttons. She plugs the lamp in and presses Test. A click, and the lamp goes out. She presses Reset, and it comes back. No outlet at the kitchen counter has buttons, so she texts Mr. Abara to ask whether that circuit is protected.

**When to stop, and who to call.**

- A breaker that trips again at once with everything unplugged, or will not reset: leave it off. Call the manager or an electrician.
- An outlet, plug, cord or breaker that is warm, buzzing or scorched, or a smell of burning: switch that breaker off and call the same day. Flames or smoke: get out and call 911.
- A GFCI that keeps the power on when you press Test, or will not reset: stop using it and report it.
- A tingle from an appliance or a faucet: stop, switch the breaker off, and call an electrician.
- The panel's door is as far as you go. What lies behind the breakers is only an electrician's.

## Your turn

1. A toaster is marked 900 watts. How many amps does it draw?
2. A 15-amp bedroom circuit runs a 1,500-watt heater and a 60-watt lamp. How many amps is that? Will the breaker hold?
3. On the same circuit, someone now plugs in a 1,200-watt vacuum cleaner. What is the total, and what happens?
4. A breaker trips the instant a lamp is switched on. Which of the three reasons is likely, and what do you do?

## One circuit mapped, and its load added up

Pick the circuit you use hardest, which is most often the kitchen's. Switch its breaker off, find everything that went dead, and write it on the panel's chart. Then read the watts on what you run there, turn them into amps, and add them up. Last, press Test and Reset on one GFCI.

When you have done it, run the short list at the end of the chapter.

## Today

Read three labels at home today. The things that make heat carry the biggest numbers: a kettle, a toaster, a hair dryer, a heater. That is why a hair dryer and a heater on one bathroom circuit end the morning in the dark, and why a power strip full of chargers never does. The strip adds outlets. It does not add amps.

## Where this comes from

- **[GFCI Fact Sheet (CPSC Document 099)](https://www.cpsc.gov/s3fs-public/099_0.pdf)** (US Consumer Product Safety Commission, read December 2026). What a GFCI does, and how to test it. “At least once a month”
- **[Residual-current device](https://en.wikipedia.org/wiki/Residual-current_device)** (Wikipedia, read December 2026). What a GFCI compares. “interrupts an electrical circuit when the current passing through line and neutral conductors of a circuit is not equal”
- **[Circuit breaker](https://en.wikipedia.org/wiki/Circuit_breaker)** (Wikipedia, read December 2026). Why an overload can take a minute to trip a breaker. “allows smaller overloads to persist for a longer time”
- **[Electrical wiring in North America](https://en.wikipedia.org/wiki/Electrical_wiring_in_North_America)** (Wikipedia, read December 2026). The hot, neutral and ground wires. “A neutral wire is the return conductor of a circuit”
- **[Mains electricity](https://en.wikipedia.org/wiki/Mains_electricity)** (Wikipedia, read December 2026). The voltage at an outlet. “The United States and Canada use a supply voltage of 120 V”
- **[Test light](https://en.wikipedia.org/wiki/Test_light)** (Wikipedia, read December 2026). How a tester senses power without contact. “Non-contact test lights can detect voltage on insulated conductors”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. Four outlets in a kitchen go dead at the same moment, while the lights and every other room still have power. What does that tell you?
   - **A.** The power company has cut the supply to the home
   - **B.** Each appliance plugged into them has broken down
   - **C.** Those outlets share one circuit and one breaker
   - **D.** All four of those outlets have worn out together
2. A hair dryer is marked 1,800 watts. On a 120-volt outlet, how many amps does it draw?
   - **A.** 1.5 amps
   - **B.** 15 amps
   - **C.** 18 amps
   - **D.** 150 amps
3. On one 120-volt circuit, a 1,200-watt microwave and a 900-watt toaster run together. How many amps is that?
   - **A.** 7.5 amps
   - **B.** 10 amps
   - **C.** 17.5 amps
   - **D.** 21 amps
4. A breaker trips. You unplug everything on that circuit and reset it, and it trips again at once. What should you do?
   - **A.** Tape the handle so that it stays on
   - **B.** Leave it off and call an electrician
   - **C.** Wait an hour, then carry on as before
   - **D.** Keep resetting it until it finally holds
5. How does a GFCI outlet decide to cut the power?
   - **A.** It senses when the air in the room has become too damp
   - **B.** It adds up the watts of everything that is plugged into it
   - **C.** It compares current going out with current coming back
   - **D.** It measures how hot the wires behind the outlet have become
6. You have switched a breaker off before a small electrical job. What comes next, before you begin?
   - **A.** Check with a tester that the power is off
   - **B.** Switch the main breaker off and on again as well
   - **C.** Nothing more, since off at the breaker is enough
   - **D.** Flip the wall switch in that room a few times

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* A circuit is a loop: out on the hot wire, back on the neutral. *Review:* Where is your panel? *Do:* Read the chart on your panel's door.

**Day 2.** *New:* Amps are watts divided by 120. *Review:* How many outlets can one breaker feed? *Do:* Read the watts on three appliances and work out the amps.

**Day 3.** *New:* Overload, short circuit, ground fault. *Review:* How many amps does a 1,500-watt heater draw? *Do:* Read the number on the handle of each breaker.

**Day 4.** *New:* The GFCI, with its Test and Reset buttons. *Review:* Which of the three reasons is only a nuisance? *Do:* Find every outlet at home that has the two buttons.

**Day 5.** *New:* Mapping: breaker off, lamp, tester, pencil. *Review:* What does a GFCI compare? *Do:* Press Test, then Reset, on one GFCI.

**Day 6.** *New:* Breaker off first, then the tester to prove it. *Review:* Problems 1 to 4 of Your turn. *Do:* Map one breaker and write it on the chart.

**Day 7.** *New:* Nothing new today. *Review:* Check yourself, with the chapter closed. *Do:* Add up the amps on the circuit you mapped.

## Next

In November a cold stream of air runs under Tess's front door. Unit 10 follows the heat as it leaves, and stops some of it.

## Answers

**Your turn.**

1. 900 ÷ 120 = 7.5 amps.
2. 12.5 + 0.5 = 13 amps. That is under 15, so the breaker holds.
3. 13 + 10 = 23 amps, well over 15. The breaker trips. Run the heater and the vacuum cleaner at different times.
4. A short circuit, most likely in the lamp or its cord. Unplug the lamp, stop using it, and reset the breaker. If it trips again, leave it off and call an electrician.

**One circuit mapped, and its load added up.** Done right, you can say yes to each of these:

- Everyone at home knew before a breaker went off
- The chart names every outlet and light on that breaker, and the number on its handle
- Each dead outlet was checked with a lamp, or with a tester you had first heard beep
- You added up the amps of what runs there together, against the breaker's number
- A GFCI cut the power on Test and came back on Reset, or you reported it
- You went no further than the panel's door

**Check yourself.**

1. **C.** One breaker guards one loop, and that loop feeds several outlets.
2. **B.** 1,800 ÷ 120 = 15 amps.
3. **C.** 10 + 7.5 = 17.5 amps.
4. **B.** With nothing plugged in, it cannot be an overload. It is warning of a fault.
5. **C.** If less comes back than went out, some current is escaping, perhaps through a person.
6. **A.** A chart can be wrong, and so can a guess about which breaker it was. The tester proves it.
