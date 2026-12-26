---
id: 28fc43dd-d1c4-4383-b229-318484e0cccc
---

# Swarm Robotics

**In a swarm no robot knows the plan, and yet the job gets done.**

## Before you start
<!-- bite: 02164c2e-9f44-4551-bfa4-4bba39bbf758 -->

- You know the loop of sense, plan and act: [[robotics/01-what-robotics-actually-is|What Robotics Actually Is]].
- You know how one small drone flies and how long its battery lasts: [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]].

You also need averages, and the chance of two things happening together. That is all the maths in this lesson.

**After this lesson you will be able to:**

1. Say what makes a group of robots a swarm.
2. Work out the next move of a robot from its neighbours only.
3. Make a group agree on one number without a leader.
4. Choose how many robots to send, and say why more can be worse.

## What swarm robotics is
<!-- bite: e2b000b2-f15a-493e-974d-6ff11acad304 -->

Armyworms are in the maize near Makurdi. The farm has 200 hectares, and by tomorrow the worms will have spread. One good drone would need more than a day to look at every row. So the farmers' union opens a box, and out come 34 small, cheap drones. No one of them is clever. Nobody tells drone 17 where to go. Yet in an hour they have seen the whole farm.

> **Swarm robotics is the design of groups of many simple robots that work together through local sensing and simple local rules, without a central controller, so that the useful behaviour comes out of the group.**

"Local" is the key word. It means: only what is near me. Let us break the definition open:

1. **Many and simple.** One robot alone can't do the job, and losing one doesn't matter.
2. **Local.** Each one sees and hears only the robots near it.
3. **No central controller.** There is no boss that they all wait for.
4. **It comes out of the group.** This is called **emergence**. You can't find it inside any one robot.

![Many small drones over a field. Around one of them a circle shows how far it can see, and only the three drones inside the circle are joined to it.](images/sw-farm.svg)

## Think of it like this
<!-- bite: 1b281d18-7aeb-42ed-b110-a6a2470976c0 -->

In church the choir has finished, and people begin to clap. At first it is like rain on a zinc roof. Then, after a few seconds, everybody is clapping together. Who told them? Nobody. Each person heard the people near them, and moved their own clap a little closer to theirs.

That is a swarm. The rule is tiny, and it is about neighbours only. The result fills the whole church.

Where it stops matching: people can also look at the choir master, and they understand what clapping is for. A swarm robot has no idea what the group is doing. It only follows its rule, even when the rule has stopped being useful.

## Terms used in swarm robotics
<!-- bite: a7d9ab1d-6050-493d-b61e-73e5a52a5b14 -->

1. **Agent**: This is one robot of the swarm.
2. **Neighbour**: This is a robot that is near enough to be sensed or heard.
3. **Local rule**: This is a rule that uses only what the agent itself and its neighbours know.
4. **Decentralised**: The decisions are made in many places, and not in one.
5. **Scalable**: It still works when the group becomes ten times as big.
6. **Flocking**: This is moving together like birds.
7. **Consensus**: This is reaching one shared answer.

## One robot, a fleet or a swarm?
<!-- bite: 94bdba5f-c467-45bb-b5e4-89108e366321 -->

| | One big robot | A fleet with a boss | A swarm |
| :-- | :-- | :-- | :-- |
| Who decides | itself | a central computer | each one, from its neighbours |
| If one part fails | the work stops | if the boss fails, everything stops | the others carry on |
| Adding more | not possible | the boss gets busier | nothing changes |
| Exact work | best | good | poor |
| Easy to predict | yes | yes | no |

Look at the last two rows. A swarm isn't the best at everything. If you want one brain surgeon, don't send 200 beetles.

And those hundreds of drones that draw a dragon in the night sky? Usually that isn't a swarm. One computer planned every path before the show. It is a fleet that is well rehearsed.

## Three rules make a flock
<!-- bite: 3db2d456-99d0-4715-b497-e0f0439f3db8 -->

In 1987 Craig Reynolds wanted birds for a computer film. He gave each bird only three rules, and a flock came out:

1. **Cohesion**: go towards the middle of your neighbours.
2. **Alignment**: fly as they fly, on average.
3. **Separation**: move away from anyone who is too near.

Each rule gives a small arrow. We give each arrow a weight, and add them to the velocity:

$$\mathbf{v}_{\text{new}} = \mathbf{v} + w_c\,\mathbf{c} + w_a\,\mathbf{a} + w_s\,\mathbf{s}$$

- $\mathbf{c}$ = middle of the neighbours − my place.
- $\mathbf{a}$ = average velocity of the neighbours − my velocity.
- $\mathbf{s}$ = my place − the place of the one that is too near.

![Three small pictures of one robot and its neighbours. In the first it goes to their middle, in the second it turns to fly like them, and in the third it moves away from one that is too near.](images/sw-rules.svg)

## Worked example 1: one robot, one step
<!-- bite: 4b1830fd-001c-481b-b3b0-f1b3fc25ec83 -->

Our drone is at $(2, 2)$ and flies at $(1, 0)$ m/s. Neighbour A is at $(4, 2)$ and flies at $(1, 1)$. Neighbour B is at $(2, 6)$ and flies at $(0, 1)$. A is too near.

**What we know:** $w_c = 0.2$, $w_a = 0.4$, $w_s = 0.1$, and the places above. **What we want:** $\mathbf{v}_{\text{new}} = ?$

First the three arrows, with $x$ and $y$ done separately:

| Arrow | how | $x$ | $y$ |
| :-- | :-- | --: | --: |
| middle of A and B | average of the places | 3 | 4 |
| $\mathbf{c}$ | middle − me | 1 | 2 |
| average velocity | average of the two | 0.5 | 1 |
| $\mathbf{a}$ | average − mine | −0.5 | 1 |
| $\mathbf{s}$ | me − A | −2 | 0 |

$$\begin{aligned}
v_{x,\text{new}} &= v_x + w_c c_x + w_a a_x + w_s s_x &&\text{put the values in} \\
v_{x,\text{new}} &= 1 + 0.2 \times 1 + 0.4 \times (-0.5) + 0.1 \times (-2) &&\text{multiply the first pair} \\
v_{x,\text{new}} &= 1 + 0.2 + 0.4 \times (-0.5) + 0.1 \times (-2) &&\text{multiply the second pair} \\
v_{x,\text{new}} &= 1 + 0.2 - 0.2 + 0.1 \times (-2) &&\text{multiply the third pair} \\
v_{x,\text{new}} &= 1 + 0.2 - 0.2 - 0.2 &&\text{add the first two} \\
v_{x,\text{new}} &= 1.2 - 0.2 - 0.2 &&\text{subtract the first 0.2} \\
v_{x,\text{new}} &= 1.0 - 0.2 &&\text{subtract} \\
v_{x,\text{new}} &= \mathbf{0.8 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
v_{y,\text{new}} &= v_y + w_c c_y + w_a a_y + w_s s_y &&\text{put the values in} \\
v_{y,\text{new}} &= 0 + 0.2 \times 2 + 0.4 \times 1 + 0.1 \times 0 &&\text{multiply the first pair} \\
v_{y,\text{new}} &= 0 + 0.4 + 0.4 \times 1 + 0.1 \times 0 &&\text{multiply the second pair} \\
v_{y,\text{new}} &= 0 + 0.4 + 0.4 + 0.1 \times 0 &&\text{multiply the third pair} \\
v_{y,\text{new}} &= 0 + 0.4 + 0.4 + 0 &&\text{add} \\
v_{y,\text{new}} &= \mathbf{0.8 \text{ m/s}}
\end{aligned}$$

It turned up towards the others, and slowed down a little beside A. No boss was asked.

![The drone at 2, 2 with its old velocity 1, 0 and its new velocity 0.8, 0.8. Neighbour A is at 4, 2 and neighbour B at 2, 6.](images/sw-ex1.svg)

## Agreeing without a leader
<!-- bite: 303746dd-787a-42cc-a7b0-c779bb276b9f -->

The drones must all sweep the farm in one direction. Each has measured the wind, and each has a slightly different idea. How do they agree? They do what the people in church did:

$$x_i^{\text{new}} = x_i + \varepsilon \sum_{\text{neighbours } j} (x_j - x_i)$$

In words: look at how far each neighbour is from you, add those gaps, and move a small part $\varepsilon$ of the way.

- $x_i$ is my number, and $x_j$ is a neighbour's.
- $\varepsilon$ is the step. Keep it below $\dfrac{1}{d}$, where $d$ is the most neighbours that any robot has. Bigger steps can overshoot.

If hearing goes both ways, what one gains, the other loses. So the **sum never changes**, and the group ends at the average of the numbers that it started with. This is called **average consensus**.

![Three drones in a line. Drone 1 hears drone 2, drone 2 hears both, and drone 3 hears drone 2.](images/sw-line.svg)

## Worked example 2: three drones choose a direction
<!-- bite: 6ebf471f-407d-4044-a585-b9f8c62c73ea -->

Drone 1 hears only drone 2. Drone 2 hears both. Drone 3 hears only drone 2.

**What we know:** $x_1 = 10°$, $x_2 = 20°$, $x_3 = 60°$, $\varepsilon = 0.25$. **What we want:** each $x^{\text{new}} = ?$

$$\begin{aligned}
x_1^{\text{new}} &= x_1 + \varepsilon\,(x_2 - x_1) &&\text{put the values in} \\
x_1^{\text{new}} &= 10 + 0.25 \times (20 - 10) &&\text{subtract in the bracket} \\
x_1^{\text{new}} &= 10 + 0.25 \times 10 &&\text{multiply} \\
x_1^{\text{new}} &= 10 + 2.5 &&\text{add} \\
x_1^{\text{new}} &= \mathbf{12.5°}
\end{aligned}$$

$$\begin{aligned}
x_2^{\text{new}} &= x_2 + \varepsilon\,[(x_1 - x_2) + (x_3 - x_2)] &&\text{put the values in} \\
x_2^{\text{new}} &= 20 + 0.25 \times [(10 - 20) + (60 - 20)] &&\text{subtract in the first bracket} \\
x_2^{\text{new}} &= 20 + 0.25 \times [-10 + (60 - 20)] &&\text{subtract in the second bracket} \\
x_2^{\text{new}} &= 20 + 0.25 \times [-10 + 40] &&\text{add} \\
x_2^{\text{new}} &= 20 + 0.25 \times 30 &&\text{multiply} \\
x_2^{\text{new}} &= 20 + 7.5 &&\text{add} \\
x_2^{\text{new}} &= \mathbf{27.5°}
\end{aligned}$$

$$\begin{aligned}
x_3^{\text{new}} &= x_3 + \varepsilon\,(x_2 - x_3) &&\text{put the values in} \\
x_3^{\text{new}} &= 60 + 0.25 \times (20 - 60) &&\text{subtract in the bracket} \\
x_3^{\text{new}} &= 60 + 0.25 \times (-40) &&\text{multiply} \\
x_3^{\text{new}} &= 60 - 10 &&\text{subtract} \\
x_3^{\text{new}} &= \mathbf{50°}
\end{aligned}$$

Check the sum. Before: $10 + 20 + 60 = 90$. After: $12.5 + 27.5 + 50 = 90$. Good. So they will end at 30° each, and drone 1 never once heard drone 3.

![Three curves of direction against step. They start at 10, 20 and 60 degrees and all come together at 30.](images/sw-ex2.svg)

## The same thing in code
<!-- bite: 2b8338cb-2d67-4aaa-b213-fcb0d50e4fa1 -->

Eight drones sit in a ring, and each one hears the two beside it. Then we cut two links. Save this as `agree.py`, and run it with `python3 agree.py`:

```python
start = [10, 20, 60, 70, 80, 50, 40, 30]          # degrees; the average is 45

def agree(cut=(), step=0.25, rounds=60):
    x, n = [float(v) for v in start], len(start)
    links = [(i, (i + 1) % n) for i in range(n) if i not in cut]
    for _ in range(rounds):
        change = [0.0] * n
        for a, b in links:                        # each pair hears each other
            change[a] += step * (x[b] - x[a])
            change[b] += step * (x[a] - x[b])
        x = [v + c for v, c in zip(x, change)]    # everybody moves together
    return [round(v, 1) for v in x]

print("whole ring:", agree())
print("one link cut:", agree(cut=(3,)))
print("two links cut:", agree(cut=(1, 5)))
```

It prints:

```text
whole ring: [45.0, 45.0, 45.0, 45.0, 45.0, 45.0, 45.0, 45.0]
one link cut: [44.9, 44.8, 44.7, 44.6, 45.4, 45.3, 45.2, 45.1]
two links cut: [25.0, 25.0, 65.0, 65.0, 65.0, 65.0, 25.0, 25.0]
```

Cut one link, and the ring becomes a line, and they are nearly there, but slower. Cut two, and there are two groups. Each group agrees with itself, and they don't agree with each other. A swarm can only agree if there is a way, from neighbour to neighbour, between every two robots. We say that it must be **connected**.

## How many robots?
<!-- bite: b0dc365e-cd33-476a-aaf8-27df0c637d4f -->

Each drone sweeps a strip. In one second it covers its width times its speed. So $n$ of them need

$$t = \dfrac{A}{n\,w\,v}$$

- $A$ is the area in square metres. One hectare is 10,000 m².
- $w$ is the width that one drone sees, and $v$ is its speed.

![Four drones side by side. Each one sweeps a strip of width w at speed v.](images/sw-sweep.svg)

## Worked example 3: the farm in one hour
<!-- bite: 264a6971-3df7-47f5-bead-9163f74c5a75 -->

**What we know:** 200 hectares, so $A = 2{,}000{,}000$ m²; $w = 4$ m, $v = 5$ m/s, $t = 3{,}600$ s. **What we want:** the time for one drone, $t = ?$, and $n = ?$ for one hour

$$\begin{aligned}
t &= \dfrac{A}{n\,w\,v} &&\text{put in one drone} \\
t &= \dfrac{2{,}000{,}000}{1 \times 4 \times 5} &&\text{multiply the 1 and the 4} \\
t &= \dfrac{2{,}000{,}000}{4 \times 5} &&\text{multiply below} \\
t &= \dfrac{2{,}000{,}000}{20} &&\text{divide} \\
t &= \mathbf{100{,}000 \text{ s}}
\end{aligned}$$

That is nearly 28 hours. Now for one hour:

$$\begin{aligned}
t &= \dfrac{A}{n\,w\,v} &&\text{put the values in} \\
3600 &= \dfrac{2{,}000{,}000}{n \times 4 \times 5} &&\text{multiply the 4 and the 5} \\
3600 &= \dfrac{2{,}000{,}000}{20n} &&\text{multiply both sides by 20n} \\
72{,}000n &= 2{,}000{,}000 &&\text{divide both sides by 72,000} \\
n &= \mathbf{27.8}
\end{aligned}$$

You can't send 0.8 of a drone, so 28. But the farmers' union opened a box of 34. Why?

![A curve of the time against the number of drones. One needs 27.8 hours, 10 need 2.8 hours, and 28 need one hour.](images/sw-ex3.svg)

## When more is worse
<!-- bite: 440c6963-1f7c-4f49-9ef3-694c6b50c530 -->

Put 2 cooks in a small kitchen, and the food is ready sooner. Put in 12, and nobody can reach the pot. Robots also get in each other's way. They go round each other, wait, and look at the same place twice.

Here is a simple model. Every **other** robot steals a small part $c$ of my time:

$$W = n\,\bigl(1 - c\,(n - 1)\bigr)$$

- $W$ is the useful work, counted in "robots that nobody disturbs".
- $c$ is the loss for each other robot. You find it by testing.

For a few robots, $W$ grows almost like $n$. Then it bends, reaches a top near $n = \dfrac{1 + c}{2c}$, and **falls**.

## Worked example 4: 28, 100 or 150 drones?
<!-- bite: 48523d8c-46b3-41a0-a6ec-1b167511ef28 -->

**What we know:** $c = 0.005$. **What we want:** $W = ?$ for $n = 28$, $100$ and $150$

$$\begin{aligned}
W &= n\,\bigl(1 - c\,(n - 1)\bigr) &&\text{put in 28 drones} \\
W &= 28 \times (1 - 0.005 \times 27) &&\text{multiply in the bracket} \\
W &= 28 \times (1 - 0.135) &&\text{subtract in the bracket} \\
W &= 28 \times 0.865 &&\text{multiply} \\
W &= \mathbf{24.2}
\end{aligned}$$

$$\begin{aligned}
W &= n\,\bigl(1 - c\,(n - 1)\bigr) &&\text{put in 100 drones} \\
W &= 100 \times (1 - 0.005 \times 99) &&\text{multiply in the bracket} \\
W &= 100 \times (1 - 0.495) &&\text{subtract in the bracket} \\
W &= 100 \times 0.505 &&\text{multiply} \\
W &= \mathbf{50.5}
\end{aligned}$$

$$\begin{aligned}
W &= n\,\bigl(1 - c\,(n - 1)\bigr) &&\text{put in 150 drones} \\
W &= 150 \times (1 - 0.005 \times 149) &&\text{multiply in the bracket} \\
W &= 150 \times (1 - 0.745) &&\text{subtract in the bracket} \\
W &= 150 \times 0.255 &&\text{multiply} \\
W &= \mathbf{38.3}
\end{aligned}$$

So 28 drones do the work of only 24, and that is not enough for one hour. We needed 27.8. Try 34 in the same formula, and you get 28.4. That is the box of 34. And 150 drones do **less** than 100.

![A curve of useful work against the number of drones. It rises to a top of about 50.5 near 100 drones, and then falls. A dashed line shows what they would do without disturbing each other.](images/sw-ex4.svg)

## Worked example 5: when some of them die
<!-- bite: 406fdd4e-e38c-4144-81d9-6e4637af74a0 -->

A hawk takes one drone, and another meets a mango tree. Does it matter? If each robot fails with a chance $q$, and one failure doesn't cause another, the chance that **all** $n$ fail is

$$P = q^n$$

One expensive robot fails on 10% of days. A cheap small one is worse, and fails on 30% of days. We use five of them.

**What we know:** $q = 0.3$, $n = 5$; the big robot has $q = 0.1$. **What we want:** $P = ?$ that nothing works, and how many small ones work on average $= ?$

$$\begin{aligned}
P &= q^n &&\text{put the values in} \\
P &= 0.3^5 &&\text{multiply 0.3 by itself, five of them} \\
P &= \mathbf{0.00243}
\end{aligned}$$

$$\begin{aligned}
\text{working} &= n\,(1 - q) &&\text{put the values in} \\
\text{working} &= 5 \times (1 - 0.3) &&\text{subtract in the bracket} \\
\text{working} &= 5 \times 0.7 &&\text{multiply} \\
\text{working} &= \mathbf{3.5}
\end{aligned}$$

With the big robot, the work stops completely on 1 day in 10. With five bad robots, it is about 1 day in 400. But careful: if all five have the same mistake in their program, they all fail **together**, and then this sum is a lie.

![Two bars for the chance that nothing works: 10 percent for one good robot and 0.24 percent for five poor ones.](images/sw-ex5.svg)

## Who does what?
<!-- bite: 3540d557-fabc-4686-b89c-23a9d29ebcf2 -->

Some drones should look, and others should spray. If there is no boss, who chooses? Bees have the answer. Each one has its own **threshold**, like people and dirty plates. One person washes them when there are two in the sink. Another waits until there are twenty.

$$P = \dfrac{s^2}{s^2 + \theta^2}$$

- $P$ is the chance that this robot takes the job now.
- $s$ is how strongly the job is calling, for example how many worms it sees.
- $\theta$ is the robot's own threshold. When $s = \theta$, the chance is exactly one half.

When the work is done, $s$ falls, and they stop by themselves. When the first ones break down, $s$ grows, and even the lazy ones get up.

## Worked example 6: an eager robot and a lazy one
<!-- bite: 0f8294c9-6d57-4332-a0b0-8615b21fc680 -->

**What we know:** the call is $s = 6$; the eager robot has $\theta = 3$, and the lazy one has $\theta = 12$. **What we want:** $P = ?$ for each

$$\begin{aligned}
P &= \dfrac{s^2}{s^2 + \theta^2} &&\text{put in the eager robot} \\
P &= \dfrac{6^2}{6^2 + 3^2} &&\text{square the 6 on top} \\
P &= \dfrac{36}{6^2 + 3^2} &&\text{square the first below} \\
P &= \dfrac{36}{36 + 3^2} &&\text{square the 3} \\
P &= \dfrac{36}{36 + 9} &&\text{add below} \\
P &= \dfrac{36}{45} &&\text{divide} \\
P &= \mathbf{0.8}
\end{aligned}$$

$$\begin{aligned}
P &= \dfrac{s^2}{s^2 + \theta^2} &&\text{put in the lazy robot} \\
P &= \dfrac{6^2}{6^2 + 12^2} &&\text{square the 6 on top} \\
P &= \dfrac{36}{6^2 + 12^2} &&\text{square the first below} \\
P &= \dfrac{36}{36 + 12^2} &&\text{square the 12} \\
P &= \dfrac{36}{36 + 144} &&\text{add below} \\
P &= \dfrac{36}{180} &&\text{divide} \\
P &= \mathbf{0.2}
\end{aligned}$$

**Your turn.** The worms grow, and the call rises to $s = 12$. What is the lazy robot's chance now?

<details><summary>Check</summary>

**What we know:** $s = 12$, $\theta = 12$. **What we want:** $P = ?$

$$\begin{aligned}
P &= \dfrac{s^2}{s^2 + \theta^2} &&\text{put the values in} \\
P &= \dfrac{12^2}{12^2 + 12^2} &&\text{square the 12 on top} \\
P &= \dfrac{144}{12^2 + 12^2} &&\text{square the first below} \\
P &= \dfrac{144}{144 + 12^2} &&\text{square the second below} \\
P &= \dfrac{144}{144 + 144} &&\text{add below} \\
P &= \dfrac{144}{288} &&\text{divide} \\
P &= \mathbf{0.5}
\end{aligned}$$

</details>

![Two curves of the chance against the call. The eager robot's curve rises early and reaches 0.8 at a call of 6. The lazy one's is 0.2 there.](images/sw-ex6.svg)

## Leaving marks, and where swarms work
<!-- bite: aec185dd-07b8-422b-a0f6-252bfaf4867f -->

Ants have one more trick. An ant that found sugar leaves a smell on the ground. Others follow it, and add their own. The short way is walked more often, so its smell gets stronger, and the long way dries up. They never spoke to each other. The **ground** carried the message. This is called **stigmergy**. Robots do it with a shared map, or with light or tags on the floor.

Where are swarms used?

- **In the laboratory**, Harvard's Kilobots: in 2014, 1,024 robots as small as a coin formed a star and other shapes by themselves.
- **Searching** farms, forests, and buildings after an earthquake.
- **Watching** the sea or the air at many places at the same time.

Outside the laboratory there are still few true swarms. The hard question goes the wrong way round: you know what the **group** should do, and must guess the rule for **one**. So people try a rule in a simulator, look, change it, and try again. And because nobody can point at the robot that is in charge, a swarm needs one more thing: a **stop** that reaches every one of them.

## Common pitfalls
<!-- bite: 425e2ff1-f62b-4828-8f18-6e258f98175d -->

1. **Calling every group of robots a swarm.** If one computer plans for all, it is a fleet.
2. **Mixing up swarm robotics and [[bio-inspired-computing/07-particle-swarm-optimisation|particle swarm optimisation]].** The first moves real robots. The second is a way to search for the best number, and its "swarm" lives inside a computer.
3. **A step that is too big** in consensus. The numbers jump past each other.
4. **Averaging directions across north.** The average of 350° and 10° is 0°, not 180°. Average the arrows, not the angles.
5. **Moving the first robot, and then using its new number for the second.** All of them read the old numbers, and then all move.
6. **"More is always better."** Test it. Look for the top of the curve.

## Check your understanding
<!-- bite: 6e146698-5a76-411a-87f1-069d2c508817 -->

1. <!-- q: mcq id="803d1f5c" -->
   300 drones draw a flag in the sky. One computer planned each path before the show. Is it a swarm?

   - [ ] Yes, because there are many of them
   - [x] No, because a central plan controls each of them
   - [ ] Yes, because they don't hit each other

   <details><summary>Answer</summary>

   No. In a swarm each robot decides for itself, from what it senses near it.

   </details>

2. <!-- q: mcq id="c63bdad9" -->
   Which of the three flocking rules stops the robots from bumping into each other?

   - [ ] Cohesion
   - [ ] Alignment
   - [x] Separation

   <details><summary>Answer</summary>

   Separation. Cohesion alone would pull all of them into one point.

   </details>

3. <!-- q: gap id="bcec6678" answers="average|mean;connected" -->
   In average consensus, robots that hear each other both ways end at the ___ of their starting numbers, as long as the group is ___.

   <details><summary>Answer</summary>

   Average, connected.

   </details>

4. <!-- q: mcq id="b243d743" -->
   Every robot in a swarm runs the same program, and the program has a mistake that shows up in the rain. What happens when it rains?

   - [ ] Only a few fail, because there are many
   - [x] They may all fail together
   - [ ] The leader repairs it

   <details><summary>Answer</summary>

   They may all fail together. Being many only helps when the failures don't have one common cause.

   </details>

5. <!-- q: open id="81cc9f67" -->
   What is emergence? Give an example that isn't about robots.

   <details><summary>Answer</summary>

   Emergence is behaviour of a group that comes from many small actions and isn't written in any one member. Examples: clapping that falls into step, a path across the grass that nobody planned, a traffic jam that moves backwards while all the cars move forwards.

   </details>

## Check your understanding: worked problems
<!-- bite: 5310527c-bd1e-46a7-8bf1-e13b9109635c -->

1. <!-- q: exact id="1e69e680" answer="26" -->
   A robot's number is 20. It hears two neighbours, with 30 and 40. With a step of $0.2$, what is its number after one round of consensus?

   <details><summary>Answer</summary>

   **What we know:** $x_1 = 20$, $x_2 = 30$, $x_3 = 40$, $\varepsilon = 0.2$. **What we want:** $x_1^{\text{new}} = ?$

   $$\begin{aligned}
   x_1^{\text{new}} &= x_1 + \varepsilon\,[(x_2 - x_1) + (x_3 - x_1)] &&\text{put the values in} \\
   x_1^{\text{new}} &= 20 + 0.2 \times [(30 - 20) + (40 - 20)] &&\text{subtract in the first bracket} \\
   x_1^{\text{new}} &= 20 + 0.2 \times [10 + (40 - 20)] &&\text{subtract in the second bracket} \\
   x_1^{\text{new}} &= 20 + 0.2 \times [10 + 20] &&\text{add} \\
   x_1^{\text{new}} &= 20 + 0.2 \times 30 &&\text{multiply} \\
   x_1^{\text{new}} &= 20 + 6 &&\text{add} \\
   x_1^{\text{new}} &= \mathbf{26}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="72bce4f6" answer="25" -->
   Floor robots sweep a hall of 9,000 m². Each cleans a strip 0.4 m wide at 0.5 m/s, and they don't disturb each other. How many are needed to finish in 1,800 s?

   <details><summary>Answer</summary>

   **What we know:** $A = 9{,}000$ m², $w = 0.4$ m, $v = 0.5$ m/s, $t = 1{,}800$ s. **What we want:** $n = ?$

   $$\begin{aligned}
   t &= \dfrac{A}{n\,w\,v} &&\text{put the values in} \\
   1800 &= \dfrac{9000}{n \times 0.4 \times 0.5} &&\text{multiply the 0.4 and the 0.5} \\
   1800 &= \dfrac{9000}{0.2n} &&\text{multiply both sides by 0.2n} \\
   360n &= 9000 &&\text{divide both sides by 360} \\
   n &= \mathbf{25}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="d691444c" answer="12.4" -->
   Every other robot in a store room steals 2% of a robot's time. How much useful work do 20 robots do, counted in undisturbed robots?

   <details><summary>Answer</summary>

   **What we know:** $n = 20$, $c = 0.02$. **What we want:** $W = ?$

   $$\begin{aligned}
   W &= n\,\bigl(1 - c\,(n - 1)\bigr) &&\text{put the values in} \\
   W &= 20 \times (1 - 0.02 \times 19) &&\text{multiply in the bracket} \\
   W &= 20 \times (1 - 0.38) &&\text{subtract in the bracket} \\
   W &= 20 \times 0.62 &&\text{multiply} \\
   W &= \mathbf{12.4}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="a4847340" answer="0.0016" -->
   Each of 4 rescue robots fails with a chance of 0.2, and their failures have nothing to do with each other. What is the chance that all of them fail?

   <details><summary>Answer</summary>

   **What we know:** $q = 0.2$, $n = 4$. **What we want:** $P = ?$

   $$\begin{aligned}
   P &= q^n &&\text{put the values in} \\
   P &= 0.2^4 &&\text{multiply 0.2 by itself, four of them} \\
   P &= \mathbf{0.0016}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="533c5517" answer="0.9" -->
   A cleaning robot has a threshold of 5. The floor calls with a strength of 15. What is the chance that it starts to clean?

   <details><summary>Answer</summary>

   **What we know:** $s = 15$, $\theta = 5$. **What we want:** $P = ?$

   $$\begin{aligned}
   P &= \dfrac{s^2}{s^2 + \theta^2} &&\text{put the values in} \\
   P &= \dfrac{15^2}{15^2 + 5^2} &&\text{square the 15 on top} \\
   P &= \dfrac{225}{15^2 + 5^2} &&\text{square the first below} \\
   P &= \dfrac{225}{225 + 5^2} &&\text{square the 5} \\
   P &= \dfrac{225}{225 + 25} &&\text{add below} \\
   P &= \dfrac{225}{250} &&\text{divide} \\
   P &= \mathbf{0.9}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 7b6b7fc7-908c-422f-81ca-d90c2d064ea0 -->

1. <!-- card: id="143cb383" --> What is swarm robotics?

   <details><summary>Answer</summary>

   Designing groups of many simple robots that work together through local sensing and local rules, without a central controller.

   </details>

2. <!-- card: id="08451997" --> Name the three rules of flocking.

   <details><summary>Answer</summary>

   Cohesion, alignment and separation.

   </details>

3. <!-- card: id="6961c831" --> Write the consensus rule in words.

   <details><summary>Answer</summary>

   Add up the gaps to my neighbours, and move a small part $\varepsilon$ of that.

   </details>

4. <!-- card: id="1f83d9e4" --> When can a swarm reach one agreement?

   <details><summary>Answer</summary>

   When it is connected: there is a way from neighbour to neighbour between every two robots.

   </details>

5. <!-- card: id="c8843974" --> Why can more robots do less work?

   <details><summary>Answer</summary>

   They disturb each other: $W = n\,\bigl(1 - c\,(n - 1)\bigr)$ rises to a top and then falls.

   </details>

6. <!-- card: id="7ee7ca8f" --> What is stigmergy?

   <details><summary>Answer</summary>

   Passing messages by leaving marks in the surroundings, as ants do with a smell.

   </details>

## Practice — independent task
<!-- bite: b6a4fd3a-55b5-41dd-9e33-19c17cc8a75f -->

1. In `agree.py`, find the biggest `step` for which the whole ring still settles. Try 0.4, 0.5 and 0.6. Compare with $\dfrac{1}{d}$.
2. Add one link across the ring, between drones 0 and 4. Does it settle sooner? Count the rounds until all are within 1° of 45°.
3. Now make drone 0 stubborn: it never changes its 10°. Where does everybody end?
4. Ask 8 friends to stand in a ring, and think of a number each. Play the rule by hand, with a step of one quarter.

**Done when:** you can say what a stubborn robot does to a swarm, and why that is both useful and dangerous.

## Before moving on
<!-- bite: 953a6d77-1f80-413e-815e-c1635d0219a6 -->

You are done when you can, with the lesson closed:

- [ ] Say what makes a swarm different from a fleet.
- [ ] Work out one flocking step and one consensus step by hand.
- [ ] Find how many robots a job needs, and say when more is worse.
- [ ] Explain why a swarm survives, and what can still kill all of it.

The robots in a swarm work beside each other. But most robots will have to work beside **us**. **Next:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

## Related
<!-- bite: ddd98951-73e9-4536-a602-f88e9ff8b607 -->

- [[bio-inspired-computing/01-what-bio-inspired-computing-is|What Bio-Inspired Computing Is]]: emergence and self-organisation in nature
- [[bio-inspired-computing/07-particle-swarm-optimisation|Particle Swarm Optimisation]]: a swarm that searches for a number
- [[robotics/13-motion-planning|Motion Planning]]: how each robot goes round what is in its way

## About this lesson
<!-- bite: 96afb52d-9be4-4a21-8e48-c72e4dfba2ca -->

**Level:** Intermediate. **Covers:** swarms against fleets, flocking, average consensus and connection, covering an area, interference, failures, response thresholds, stigmergy, and where swarms are used. Part of the LAG-SSG 561 (Advanced Robotic Systems) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The three rules are from Craig Reynolds (1987), the response threshold is the form used by Bonabeau, Theraulaz and Deneubourg for insects, and the Kilobots are from Rubenstein, Cornejo and Nagpal (2014). The formula for disturbed robots is a simple teaching model, and the farm's numbers are made up. Every worked number is checked, `agree.py` is run, and every picture is drawn by `scripts/diagrams/swarm_robots.py`.
