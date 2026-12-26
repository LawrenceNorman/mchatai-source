<!-- Made from learning/courses/physics-1/course.json by courses/physics-1/tools/build.py. Do not edit. -->

# Unit 9 · Momentum and collisions

*After this unit you can work out the force of a landing or a crash from how long it lasts, and predict how fast things move after they collide or push apart.*

**From maths you'll use:** multiplying and dividing with units; negative numbers for a direction, from unit 2; rearranging a formula to get a letter on its own.

## The problem

Drop a raw egg onto a tile floor and it breaks. Drop it from the same height onto a pillow and it doesn't. It hits both at the same speed, and both times it ends up still. So what's different?

And when two cars collide, how fast do they move just afterwards? The forces during a crash are huge, they change in a few hundredths of a second, and nobody can measure them as it happens. Yet you can predict the answer from the masses and speeds alone. Both questions need one new idea: momentum.

## Predict first

You drop a raw egg from the same height onto a tile floor and onto a pillow. Both times it stops. Why does the pillow save it?

- **A.** The pillow takes away less of the egg's momentum
- **B.** The pillow stops it over a longer time, so the force on it is smaller
- **C.** The pillow pushes the egg back up
- **D.** The egg falls more slowly onto a pillow

Pick one and keep it in mind. The rest of the unit shows which is right, and why the others feel right.

## Momentum

Momentum is mass times velocity: p = mv. It's what makes a moving thing hard to stop: a truck at walking pace and a bullet both have plenty. Its unit is the kilogram metre per second, kg·m/s.

Like velocity, momentum has a direction. Pick a direction as plus, as in unit 2, and anything moving the other way has a negative momentum.

## The idea: force and stopping time

Unit 6 says ΣF = ma, and unit 2 says a = Δv/Δt. Put them together: F = mΔv/Δt. The mass doesn't change, so mΔv is the change of momentum, Δp, and

F = Δp/Δt

A force acting for a time changes the momentum; the force times the time, FΔt, is called the impulse. The same change of momentum, spread over a longer time, takes a smaller force. That's the egg.

### Worked example: the egg

A 0.060 kg egg falls 0.50 m. From unit 3, it lands at:

> v = √(2gh) = √(2 × 9.81 m/s² × 0.50 m) = 3.1 m/s

Stopping takes away all of its momentum, so the change of momentum is:

> Δp = mv = 0.060 kg × 3.1 m/s = 0.19 kg·m/s

On tile the egg stops in about 0.0020 s. On a pillow it stops in about 0.10 s:

> F = Δp/Δt = 0.19 kg·m/s ÷ 0.0020 s = 95 N
>
> F = Δp/Δt = 0.19 kg·m/s ÷ 0.10 s = 1.9 N

![The egg's speed after it touches down. On tile it drops from 3.1 m/s to zero in 0.0020 s, almost straight down; on a pillow it takes 0.10 s. The same change of speed: the steeper the line, the bigger the force.](figures/f1.svg)

Both stops take away the same 0.19 kg·m/s. The pillow just takes 50 times longer to do it, so the force is 50 times smaller: 1.9 N is only 3.2 times the egg's own weight, 0.59 N. The common wrong idea is that the soft landing takes away less momentum. It takes away the same; it takes longer.

A bounce is worse than a stop. If a ball hits a wall and comes straight back as fast, its momentum goes from plus mv to minus mv: a change of 2mv, twice that of a ball that just stops.

## Momentum is kept

Now the crash. During a collision the two cars push on each other, and by the third law those pushes are equal and opposite, and last exactly as long. So whatever momentum one car loses, the other gains. When two objects push only on each other, their total momentum stays the same. This is the conservation of momentum.

You don't need to know anything about the forces during the crash. Add up the momentum before; that's the momentum after.

### Worked example: two cars

A car of 1500 kg at 12 m/s runs into the back of a stopped car of 1000 kg, and they lock together. Before, only the first car moves:

> p = m₁u₁ = 1500 kg × 12 m/s = 18,000 kg·m/s

After, both move together at the same speed, carrying the same total momentum:

> v = p/(m₁ + m₂) = 18,000 kg·m/s ÷ (1500 kg + 1000 kg) = 7.2 m/s

### Momentum is kept; kinetic energy usually isn't

Check the kinetic energy before and after:

> KE = ½m₁u₁² = ½ × 1500 kg × (12 m/s)² = 1.08 × 10⁵ J
>
> KE = ½(m₁ + m₂)v² = ½ × (1500 kg + 1000 kg) × (7.2 m/s)² = 64,800 J
>
> kept = 64,800 J ÷ (1.08 × 10⁵ J) = 0.60

Four-tenths of the kinetic energy has gone: into bent metal, heat and the bang. That's the general rule. In a collision the momentum is always kept, but the kinetic energy usually isn't. Only a perfectly springy collision keeps it all; physicists call that elastic. Two pool balls come close. Cars that crumple, and lumps of clay that stick, are far from it.

### Pushing apart

Momentum is kept when things push apart, too. Before, the total is zero; after, it's still zero, so the two pieces move off in opposite directions with equal and opposite momentum.

### Worked example: stepping out of a canoe

You, 60 kg, step forward out of a still 40 kg canoe at 2.0 m/s. Your momentum forward must match the canoe's backward, m₁v₁ = m₂v₂:

> v₂ = m₁v₁/m₂ = 60 kg × 2.0 m/s ÷ 40 kg = 3.0 m/s

The canoe shoots back at 3.0 m/s, faster than you went forward, because it is lighter.

That's why stepping out of a canoe onto a jetty can leave you in the water. A rocket works the same way: it throws exhaust backward, and the rocket gains the same momentum forward.

## Your turn

Choose which way is plus. Add up the momentum before; that is the momentum after. For a force, divide the change of momentum by the time it takes.

**With some help.** A footballer kicks a 0.43 kg ball from rest to 25 m/s. The foot is on the ball for 0.010 s. What momentum does the ball gain, and what is the average force of the kick?

1. The ball starts at rest, so the change of momentum is just mv.
2. The force is that change divided by the time: F = Δp/Δt.

**On your own.**

1. What is the momentum of a 0.145 kg baseball at 40 m/s?
2. A 70 kg driver at 15 m/s is stopped in a crash. An airbag stops them in 0.10 s; hitting the steering wheel would take 0.010 s. What is the average force each way?
3. You (60 kg) stand still on a skateboard and throw a 4.0 kg bag forward at 3.0 m/s. How fast do you roll backward?
4. A railway wagon of 30,000 kg at 2.0 m/s runs into an identical wagon standing still, and they couple. How fast do they move off?
5. A 0.50 kg ball hits a wall at 6.0 m/s and bounces straight back at 6.0 m/s. What is its change of momentum?

## Today

Every safety feature in a car stretches the time of a crash. A crumple zone folds over a few tenths of a metre instead of stopping dead. An airbag catches your head over a longer time than the steering wheel would. The change of momentum is the same; the force on you is far smaller.

Bend your knees when you land from a jump, and you stretch the stop the same way. Running shoes, bicycle helmets and the soft floor under a playground do it too.

Crash investigators use conservation of momentum backward. From the masses of the cars and how far they slid together after the crash, they work out how fast each was going before it.

## Read around this

**[A Pivotal History of Physics, 1666 to 1687: the laws of motion and the Moon test](com.sevenhillsstudio.mchatai://product/CEA37D37-6DE5-4FB9-802B-0D709A3A896B?applet=StoryMaker)**, chapter 6, *Lesson: Force, Mass and the Square of the Distance*. Newton's own word for momentum was motion, and his second law was about changing it. It says: “By motion Newton meant mass times velocity, speed in a given direction.”

**[A Pivotal History of Physics, 1666 to 1687: the laws of motion and the Moon test](com.sevenhillsstudio.mchatai://product/CEA37D37-6DE5-4FB9-802B-0D709A3A896B?applet=StoryMaker)**, chapter 4, *Three Rules for Every Push*. The third law, which is why momentum is kept in every collision. It says: “By the third law, to every action there is always an equal and opposite reaction.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. You drop a raw egg from the same height onto a tile floor and onto a pillow. Both times it stops. Why does the pillow save it?
   - **A.** The egg falls more slowly onto a pillow
   - **B.** The pillow takes away less of the egg's momentum
   - **C.** The pillow pushes the egg back up
   - **D.** The pillow stops it over a longer time, so the force on it is smaller
2. What is the momentum of a 0.40 kg ball moving at 15 m/s?
   - **A.** 0.027 kg·m/s
   - **B.** 90 kg·m/s
   - **C.** 6.0 kg·m/s
   - **D.** 3.0 kg·m/s
3. A 2.0 kg cart at 3.0 m/s runs into a 1.0 kg cart standing still, and they stick together. How fast do they move off?
   - **A.** 2.0 m/s
   - **B.** 1.5 m/s
   - **C.** 4.5 m/s
   - **D.** 6.0 m/s
4. Two cars collide and lock together. Leaving out friction with the road during the crash, what is the same just before and just after?
   - **A.** Both the momentum and the kinetic energy
   - **B.** The total kinetic energy
   - **C.** Neither
   - **D.** The total momentum
5. You stand still on smooth ice and throw a heavy ball forward. What happens to you?
   - **A.** Nothing, because you were standing still
   - **B.** You slide backward as fast as the ball goes forward
   - **C.** You slide forward after the ball
   - **D.** You slide backward, more slowly than the ball goes forward
6. A ball hits a wall at some speed. In which case is the force from the wall biggest, if the contact lasts the same time?
   - **A.** It stops dead against the wall
   - **B.** It bounces straight back as fast
   - **C.** The force is the same each time
   - **D.** It bounces back at half the speed

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Momentum: p = mv, with a direction. *Review:* Unit 8: kinetic energy, ½mv². *Do:* Work out the momentum of a car you know at a town speed, and of yourself at a jog. Which is bigger, and by how much?

**Day 2.** *New:* F = Δp/Δt: a longer stop, a smaller force. *Review:* Momentum's direction: when is it negative? *Do:* Have someone toss you a soft ball. Catch it once with stiff hands and once letting your hands move back with it. Which stings less?

**Day 3.** *New:* Momentum is kept when objects push only on each other. *Review:* Why the pillow saves the egg. *Do:* Lay two equal coins on a smooth table. Flick one straight into the other. What does the first coin do after the hit?

**Day 4.** *New:* Kinetic energy usually isn't kept. *Review:* Adding up momentum before and after. *Do:* Flick a coin into a stack of two coins taped together. Does it bounce back, stop or follow?

**Day 5.** *New:* Pushing apart: recoil. *Review:* Where does a crash's lost kinetic energy go? *Do:* Sit on a wheeled chair and throw a heavy cushion forward. Measure how far you roll back with a tape measure. Then throw a light one.

**Day 6.** *New:* Nothing new: practice. *Review:* Momentum, stopping time, conservation. *Do:* Your turn problems 1 to 5, and the kick.

**Day 7.** *New:* Read around this: Newton's motion, mass times velocity. *Review:* Check yourself, with the chapter closed. *Do:* Next time you are in a car, find three things built to stretch the time of a crash.

## Answers

**With some help.**

> Δp = mv = 0.43 kg × 25 m/s = 11 kg·m/s
>
> F = Δp/Δt = 11 kg·m/s ÷ 0.010 s = 1100 N

**Your turn.**

1.

> p = mv = 0.145 kg × 40 m/s = 5.8 kg·m/s

2. Ten times the time, a tenth of the force: the whole point of an airbag and a crumple zone.

> Δp = mv = 70 kg × 15 m/s = 1100 kg·m/s
>
> F = Δp/Δt = 1100 kg·m/s ÷ 0.10 s = 11,000 N
>
> F = Δp/Δt = 1100 kg·m/s ÷ 0.010 s = 1.1 × 10⁵ N

3.

> v₁ = m₂v₂/m₁ = 4.0 kg × 3.0 m/s ÷ 60 kg = 0.20 m/s

4. Twice the mass at half the speed: the momentum is kept, but half the kinetic energy has gone.

> v = mu/(2m) = 30,000 kg × 2.0 m/s ÷ (2 × 30,000 kg) = 1.0 m/s

5. Taking away from the wall as plus, the momentum goes from −mu to +mv, a change of m(u + v).

> Δp = m(u + v) = 0.50 kg × (6.0 m/s + 6.0 m/s) = 6.0 kg·m/s

**Check yourself.**

1. **D.** The egg arrives at the same speed and ends at rest either way, so it loses the same momentum. The pillow spreads that loss over about fifty times as long, so the force is about fifty times smaller.
2. **C.** p = mv = 0.40 kg × 15 m/s = 6.0 kg·m/s.
3. **A.** v = m₁u/(m₁ + m₂) = 2.0 kg × 3.0 m/s ÷ (2.0 kg + 1.0 kg) = 2.0 m/s.
4. **D.** The cars push only on each other, so the momentum is kept. Some kinetic energy turns into bent metal, heat and sound.
5. **D.** The total momentum stays zero, so you gain momentum backward equal to the ball's forward. You are heavier, so you move more slowly.
6. **B.** A bounce turns plus mv into minus mv, a change of 2mv, twice that of a stop. In the same time, that takes twice the force.

Next, in unit 10, what makes things turn: a push applied far from a pivot, and the rule of the lever.
