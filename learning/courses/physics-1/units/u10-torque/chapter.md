<!-- Made from learning/courses/physics-1/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 10 · Turning, levers and torque

*After this unit you can work out the turning effect of a push, balance a seesaw or a ruler with numbers, and predict when something will tip over.*

**From maths you'll use:** the sine and tangent of an angle, from unit 4; solving a simple equation such as 30 × 1.2 = 20 × d.

## The problem

Push a door near its hinges and it hardly moves. Push the same amount at the handle and it swings open. Two children of different weights can balance a seesaw. A long bar lets you lift a rock you couldn't lift with your hands.

Everything so far in this book has moved in a line, or round a circle. This unit is about things that turn, and the one rule that tells you how much a push turns them.

## Predict first

A 30 kg child and a 20 kg child get on a seesaw. Can they make it balance?

- **A.** No: a seesaw only balances when the two weigh the same
- **B.** Yes, if the lighter child sits farther from the middle
- **C.** Yes, if the heavier child sits farther from the middle
- **D.** Only if they both sit right at the ends

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Torque

A door, a seesaw and a spanner all turn about a fixed point, the pivot. How much a force turns something depends on two things: how big the force is, and how far from the pivot it acts. The turning effect of a force is its torque: the force times its distance from the pivot, τ = Fd. The Greek letter τ is tau. Torque is measured in newton metres, N·m.

### Worked example: a door

You push a door at the handle, 0.80 m from the hinges, with 20 N at right angles to the door:

> τ = Fr = 20 N × 0.80 m = 16 N·m

The distance that counts is measured at right angles to the force. Push a door at a slant and only the part of your push at right angles to the door turns it. If the push makes an angle θ with the door, that part is F sin θ, so τ = Fr sin θ, where r is the distance from the hinge to where you push. Push at 30° to the door, at the same place:

> τ = Fr sin θ = 20 N × 0.80 m × sin(30°) = 8.0 N·m

A newton metre of torque is the same unit as a joule, but a torque is never written in joules. In work, the distance runs along the force; in torque, it runs across it.

## The idea: balancing

A beam balances when the torques turning it one way equal the torques turning it the other way. That's the first law again, for turning: no net turning effect, no change in the turning.

Now the seesaw. The 30 kg child sits 1.2 m from the middle. Their weight turns the seesaw one way:

> W₁ = m₁g = 30 kg × 9.81 m/s² = 290 N
>
> τ = m₁gd₁ = 30 kg × 9.81 m/s² × 1.2 m = 350 N·m

The 20 kg child must give the same torque the other way: m₂gd₂ = m₁gd₁. The g cancels, so the distance is:

> d₂ = m₁d₁/m₂ = 30 kg × 1.2 m ÷ 20 kg = 1.8 m

![The seesaw balanced. The 30 kg child, 1.2 m from the pivot, and the 20 kg child, 1.8 m out on the other side, give the same torque, 350 N·m.](figures/f1.svg)

So the prediction's answer: yes, if the lighter child sits farther out. The common wrong idea is that a balance needs equal weights. It needs equal torques. A balance in a shop is the special case with equal arms; then, and only then, equal weights balance.

### A lever trades distance for force

The same rule makes a lever. A small force far from the pivot balances a big force close to it. Slip the end of a long bar under a heavy rock, with a brick as the pivot near the rock.

### Worked example: lifting a rock with a bar

The rock pushes down 600 N on the bar 0.10 m from the pivot. You push down on the other end, 1.1 m from the pivot. Balance the torques, F₂d₂ = F₁d₁:

> F₂ = F₁d₁/d₂ = 600 N × 0.10 m ÷ 1.1 m = 55 N

55 N lifts 600 N.

![A bar used as a lever. The rock's 600 N acts 0.10 m from the pivot; a push of only 55 N at 1.1 m balances it.](figures/f2.svg)

There's a price. To lift the rock a centimetre, your end has to move 11 times as far. A lever doesn't give you energy for nothing: the small force times its long distance equals the big force times its short one, the same work. Scissors, a wheelbarrow, a bottle opener and a spanner on a stuck wheel nut are all levers.

### Worked example: a stuck wheel nut

A wheel nut needs 120 N·m of torque to undo it. With a spanner 0.30 m long, and then with a pipe slipped over it to make it 0.60 m:

> F = τ/d = 120 N·m ÷ 0.30 m = 400 N
>
> F = τ/d = 120 N·m ÷ 0.60 m = 200 N

Twice the length, half the force.

## Centre of gravity, and tipping over

Every part of an object has weight, but for balancing you can treat the whole weight as acting at one point, the centre of gravity. For a box of cereal, a brick or a ruler it is at the middle. Balance a ruler on your finger and your finger finds it.

A thing tips over when its centre of gravity passes beyond the edge it is resting on. Until then its weight turns it back onto its base; after, its weight turns it over. For a box of height h and depth w, standing on one edge, the centre of gravity is h/2 up and w/2 in, so it tips when tan θ = (w/2)/(h/2), which is just w/h.

> θ = tan⁻¹(w/h) = tan⁻¹(8.0 cm ÷ 30 cm) = 15°

You can test that with a box of cereal and a tape measure. It's also why tall, narrow things tip easily, and why a truck stacked high is more likely to roll over on a bend.

## Your turn

Find the pivot first. Then, for each force, multiply by its distance from the pivot, and set the turning one way equal to the turning the other.

**With some help.** You balance a ruler on a pencil at its middle. A stack of 3 coins sits 4.0 cm to one side. Where must a stack of 2 of the same coins go to balance it?

1. Each coin has the same weight, so you can count coins instead of newtons.
2. Set n₂d₂ = n₁d₁ and solve for d₂.

**On your own.**

1. You push with 15 N at right angles on the end of a spanner 0.25 m long. What torque do you give the nut?
2. A 45 kg person sits 1.5 m from the middle of a seesaw. What mass sitting 2.0 m out on the other side balances them?
3. You hold a wheelbarrow handle 1.5 m from the wheel and lift with 50 N. The load sits 0.30 m from the wheel. How heavy a load, in newtons, can you hold up?
4. You pull on a spanner 0.20 m long with 40 N, but at 60° to the spanner instead of at right angles. What torque do you give?
5. A bookcase 1.8 m tall and 0.40 m deep stands on its own (and should be fixed to the wall). If its centre of gravity is at its middle, how far can it lean forward before it tips?

## Today

Car makers quote an engine's torque in newton metres, the same unit you've just used. It tells you how hard the engine can turn the wheels, and so how hard the car can accelerate.

Furniture shops sell straps to fix tall bookcases and chests of drawers to the wall. A child climbing the drawers moves the centre of gravity forward, past the front edge, and the whole thing tips.

A tightrope walker carries a long, drooping pole. It lowers the centre of gravity, and any small lean is slow to build up, giving the walker time to correct it.

## Read around this

**[A Pivotal History of Physics, about 250 BC: the balance and the bath](com.sevenhillsstudio.mchatai://product/0CC2FC09-A1AC-4B6D-B5E7-E3D430CE9A55?applet=StoryMaker)**, chapter 7, *Lesson: The Balance, the Density and the Bath*. Archimedes' law of the lever, from plain assumptions about weights on a beam. It says: “The beam balances when weight times distance from the pivot is equal on both sides: the law of the lever.”

**[A Pivotal History of Physics, 1798: weighing the Earth](com.sevenhillsstudio.mchatai://product/EBC26534-BAF5-4E82-9391-14E90A5702EB?applet=StoryMaker)**, chapter 4, *A Rod, a Wire and a Room Kept Shut*. How Cavendish read a tiny force from the twist it gave a wire, at the end of a long arm. It says: “Nothing held the arm in place but the wire, so a force had only to twist the wire to turn the arm.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A 30 kg child and a 20 kg child get on a seesaw. Can they make it balance?
   - **A.** Only if they both sit right at the ends
   - **B.** Yes, if the heavier child sits farther from the middle
   - **C.** Yes, if the lighter child sits farther from the middle
   - **D.** No: a seesaw only balances when the two weigh the same
2. Why is a door handle put on the edge farthest from the hinges?
   - **A.** It makes no difference where you push; it's just habit
   - **B.** So the hinges carry less weight
   - **C.** So the door swings shut by itself
   - **D.** The same push turns the door more when it acts farther from the pivot
3. You push with 30 N at right angles on the end of a spanner 0.40 m long. What torque do you give?
   - **A.** 12 N·m
   - **B.** 6.0 N·m
   - **C.** 120 N·m
   - **D.** 75 N·m
4. A 25 kg child sits 1.6 m from the middle of a seesaw. Where must a 40 kg adult sit to balance?
   - **A.** 2.6 m
   - **B.** 1.6 m
   - **C.** 1.0 m
   - **D.** 0.62 m
5. A truck carries the same load two ways: spread low on the floor, or stacked high. Why does the stacked load make it tip more easily on a slope?
   - **A.** Its centre of gravity is higher, so it passes outside the wheels at a smaller tilt
   - **B.** A heavier truck always tips more easily
   - **C.** It is heavier when stacked high
   - **D.** Stacking makes the load push sideways
6. A long bar lets you lift a rock with a small push. What is the catch?
   - **A.** You have to push for longer before anything happens
   - **B.** Your end has to move much farther than the rock does
   - **C.** The bar makes the rock lighter
   - **D.** There is no catch: the bar makes extra energy

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Torque: τ = Fd. *Review:* Unit 9: momentum is kept. *Do:* Push a door shut with one finger, first at the handle, then close to the hinges. Feel the difference.

**Day 2.** *New:* Only the part of the push at right angles counts: τ = Fr sin θ. *Review:* Torque at the handle versus near the hinge. *Do:* Work out the torque you give a door pushing with about 20 N at the handle. Measure the door's width with a tape measure.

**Day 3.** *New:* Balancing: the torques one way equal the torques the other. *Review:* Why a newton metre of torque is not a joule. *Do:* Balance a ruler on a round pencil. Put a stack of 3 coins 4 cm from the middle. Predict where 2 coins go to balance it, then try.

**Day 4.** *New:* A lever trades distance for force. *Review:* The seesaw, from memory. *Do:* Find three levers in your kitchen or toolbox. For each, say where the pivot is and which force is the small one.

**Day 5.** *New:* Centre of gravity, and the tipping angle. *Review:* What a lever costs you. *Do:* Measure a cereal box's height and depth with a tape measure and predict its tipping angle. Tilt it on one bottom edge, slowly, and see where it goes. A phone level app can read the angle.

**Day 6.** *New:* Nothing new: practice. *Review:* Torque, balance, levers, tipping. *Do:* Your turn problems 1 to 5, and the ruler.

**Day 7.** *New:* Read around this: Archimedes' law of the lever. *Review:* Check yourself, with the chapter closed. *Do:* Stand with your heels against a wall and try to touch your toes. Say, in terms of your centre of gravity, why you can't.

## Answers

**With some help.**

> d₂ = n₁d₁/n₂ = 3 × 4.0 cm ÷ 2 = 6.0 cm

**Your turn.**

1.

> τ = Fd = 15 N × 0.25 m = 3.8 N·m

2.

> m₂ = m₁d₁/d₂ = 45 kg × 1.5 m ÷ 2.0 m = 34 kg

3. The wheel is the pivot. Your hands are far from it and the load is close.

> F₁ = F₂d₂/d₁ = 50 N × 1.5 m ÷ 0.30 m = 250 N

4.

> τ = Fd sin θ = 40 N × 0.20 m × sin(60°) = 6.9 N·m

5. Tall and shallow tips at a small angle. Books on the top shelves raise the centre of gravity and make it worse.

> θ = tan⁻¹(w/h) = tan⁻¹(0.40 m ÷ 1.8 m) = 13°

**Check yourself.**

1. **C.** What has to match is the turning effect, weight times distance from the pivot. The lighter child makes up for less weight with more distance.
2. **D.** Torque is force times distance from the pivot. At the far edge, the same push gives the biggest torque.
3. **A.** τ = Fd = 30 N × 0.40 m = 12 N·m.
4. **C.** d₂ = m₁d₁/m₂ = 25 kg × 1.6 m ÷ 40 kg = 1.0 m.
5. **A.** The load weighs the same either way. Stacked high, the centre of gravity is higher, and it passes beyond the wheels at a smaller angle.
6. **B.** Small force times long distance equals big force times short distance: the same work in, the same work out.

Next, in unit 11, the force that holds the Moon in its path: gravity, and how fast a satellite has to go to stay up.
