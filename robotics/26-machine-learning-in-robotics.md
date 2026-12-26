---
id: a00af633-3c73-412a-b1fa-88dc7455767b
---

# Machine Learning in Robotics

**Some things are easier to show a robot than to explain to it.**

## Before you start
<!-- bite: df991339-517d-410d-a1b2-e72f223f14dd -->

- You know how a robot sees and holds something: [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].
- You know how it can copy a person's arm: [[robotics/25-human-robot-interaction|Human-Robot Interaction]].
- You know what learning from examples means: [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]].
- You have met reward and Q-learning: [[machine-learning/11-other-architectures/03-reinforcement-learning|Reinforcement Learning]].

**After this lesson you will be able to:**

1. Choose which part of a robot should learn, and which part shouldn't.
2. Correct an arm from a few measurements.
3. Read what several demonstrations have in common.
4. Work out a reward, a running average and one Q-learning step.
5. Improve one setting by trying, and test the result honestly.

## What machine learning in robotics is
<!-- bite: ce514ad9-aa0d-4b07-8f50-52fba5d64092 -->

In the yam market at Zaki Biam no two yams are the same. One is long, one is fat, one has a foot like a duck. A robot must pick each one up without breaking its skin. Try to write the rule: "if it is long, hold it in the middle, unless it bends, unless the thick end is heavy, unless..." You will be writing until next year. But the market women do it without thinking. So we let the robot learn it.

> **Machine learning in robotics is the use of data and experience to give a robot a model or a skill, in place of rules that a person writes by hand.**

There are three ways to get that skill, and they are the plan of this lesson:

1. **Be shown**: learn from a person's examples.
2. **Try**: act, see what happens, and do more of what worked.
3. **Tune**: keep the program, and search for its best settings. This is **optimisation**.

![Three ways to a skill. A person shows the robot, the robot tries by itself and gets a reward, and a knob is turned to the lowest point of a cost curve.](images/ml-three.svg)

## Think of it like this
<!-- bite: 14d0f229-1f06-4915-ae73-be753c41581d -->

How did you learn to fry akara? First you **watched** your mother. Then you **tried**, and the first ones drank all the oil. Then you **adjusted**: a little less water, a little more heat. Nobody gave you a formula. But somebody did tell you one thing from the start, and it was not for discussion: don't put your hand in the oil.

That is a learning robot. It watches, tries and adjusts, inside a few fixed rules that it may never break.

Where it stops matching: you needed about ten akara. A robot may need ten thousand, and it doesn't know what "burnt" means until you give it a number for it.

## Terms used in robot learning
<!-- bite: 81b28eb3-6349-4899-bc32-d0f00ba13641 -->

1. **Policy**: This is the rule that turns what the robot sees into what it does. It is written $\pi$.
2. **Demonstration**: This is one example of a task done well by a person.
3. **Reward**: This is a number that says how good the result was.
4. **Episode**: This is one try, from start to finish.
5. **Generalise**: This is doing well with things that it has never met.
6. **Simulation**: This is a copy of the robot and its world inside a computer.

## Which part should learn?
<!-- bite: b2aca62f-0f34-45b9-93d2-25c426160a88 -->

| Part of the robot | Learn it? | Why |
| :-- | :-- | :-- |
| Finding the yam in the picture | yes | nobody can write that rule |
| Choosing the grip | often | too many shapes |
| A small error in the arm's model | often | a few measurements are enough |
| Where the hand is, from the joint angles | no | geometry gives it exactly |
| The fast loops of the motors | rarely | PID already works, and we can prove it |
| The emergency stop | **never** | it must work every single time |

The rule: **if you have a good formula, use it.** Learn only what the formula can't tell you. A robot that must learn geometry from zero wastes a million tries on something that Pythagoras gave us for nothing.

![The robot's loop: see, choose, plan, move. See and choose are marked as learned, plan and move as formulas, and a box marked fixed limits surrounds the movement.](images/ml-parts.svg)

## Worked example 1: learning what the formula missed
<!-- bite: ebc16438-4619-4908-9285-76e5bfe1f281 -->

An arm bends a little when it holds something heavy. The formula for the hand doesn't know that. So measure it, and fit a line through zero:

$$y = a x, \qquad a = \dfrac{\sum x y}{\sum x^2}$$

- $x$ is the mass that it holds, and $y$ is how far the hand hangs too low.
- $a$ is the slope that makes the squares of the errors, added together, as small as possible. This is **least squares**.

This is called **residual learning**. The formula does the big part, and learning adds only what is left over.

| mass $x$ (kg) | sag $y$ (mm) | $x y$ | $x^2$ |
| --: | --: | --: | --: |
| 1 | 2 | 2 | 1 |
| 2 | 6 | 12 | 4 |
| 3 | 7 | 21 | 9 |
| **sum** | | **35** | **14** |

**What we know:** the table, and a new yam of 2.4 kg. **What we want:** $a = ?$, $y = ?$

$$\begin{aligned}
a &= \dfrac{\sum x y}{\sum x^2} &&\text{put the sums in} \\
a &= \dfrac{35}{14} &&\text{divide} \\
a &= \mathbf{2.5 \text{ mm per kg}}
\end{aligned}$$

$$\begin{aligned}
y &= a x &&\text{put the values in} \\
y &= 2.5 \times 2.4 &&\text{multiply} \\
y &= \mathbf{6 \text{ mm}}
\end{aligned}$$

So with this yam, aim 6 mm higher. We have never weighed 2.4 kg, and the robot still has an answer. That is generalising. But don't ask it about 20 kg. The line knows nothing there, and it will answer with the same confidence.

![Three measured points and the line y = 2.5 x through zero. At 2.4 kilograms the line gives 6 millimetres.](images/ml-ex1.svg)

## Being shown: learning from demonstration
<!-- bite: f91f9b8b-109a-431c-9184-469f38ebfd85 -->

A market woman takes the robot's hand, and leads it to the yam and into the crate, five times. This is **learning from demonstration**, also known as **imitation learning**. What can the robot read from it?

At each moment, look at two numbers: the **average** of the demonstrations, and how far they **spread**. Where all of them agree, it matters. Where they differ, it is free.

$$\bar x = \dfrac{\sum x}{n}, \qquad \text{spread} = \text{largest} - \text{smallest}$$

The simplest way to use them is to train a policy to do what the person did in each picture. This is **behaviour cloning**. It has one famous weakness. The person never made a mistake, so the robot has never seen how to come back from one. It drifts a little, sees something new, drifts more, and is lost. The cure is to let the robot drive, let the person correct it, and add those corrections to the examples.

![Five hand paths from a yam to a crate. They are close together at the yam and at the crate, and far apart in the middle.](images/ml-demos.svg)

## Worked example 2: what do they agree on?
<!-- bite: e5e8667e-768d-4ff8-9238-5ff3961a9ed4 -->

Three demonstrations, and the height of the hand in centimetres:

| | on the way | above the crate |
| :-- | --: | --: |
| 1st | 30 | 12 |
| 2nd | 48 | 11 |
| 3rd | 42 | 13 |

**What we want:** the average $= ?$ and the spread $= ?$ at each moment

$$\begin{aligned}
\bar x_{\text{way}} &= \dfrac{\sum x}{n} &&\text{put the values in} \\
\bar x_{\text{way}} &= \dfrac{30 + 48 + 42}{3} &&\text{add on top} \\
\bar x_{\text{way}} &= \dfrac{120}{3} &&\text{divide} \\
\bar x_{\text{way}} &= \mathbf{40 \text{ cm}}
\end{aligned}$$

$$\begin{aligned}
\text{spread}_{\text{way}} &= \text{largest} - \text{smallest} &&\text{put the values in} \\
\text{spread}_{\text{way}} &= 48 - 30 &&\text{subtract} \\
\text{spread}_{\text{way}} &= \mathbf{18 \text{ cm}}
\end{aligned}$$

$$\begin{aligned}
\bar x_{\text{crate}} &= \dfrac{\sum x}{n} &&\text{put the values in} \\
\bar x_{\text{crate}} &= \dfrac{12 + 11 + 13}{3} &&\text{add on top} \\
\bar x_{\text{crate}} &= \dfrac{36}{3} &&\text{divide} \\
\bar x_{\text{crate}} &= \mathbf{12 \text{ cm}}
\end{aligned}$$

$$\begin{aligned}
\text{spread}_{\text{crate}} &= \text{largest} - \text{smallest} &&\text{put the values in} \\
\text{spread}_{\text{crate}} &= 13 - 11 &&\text{subtract} \\
\text{spread}_{\text{crate}} &= \mathbf{2 \text{ cm}}
\end{aligned}$$

She never said "let go at 12 cm". But a spread of 2 cm says it for her. On the way, any height will do, so the robot may go lower or higher to miss a post. Above the crate, it must be exact.

![The spread on the way is 18 centimetres round an average of 40, and above the crate it is 2 centimetres round an average of 12.](images/ml-ex2.svg)

## Trying: what is a good result?
<!-- bite: 7fcd7dbd-789a-468a-8358-f1e58a2ce6a3 -->

Now nobody shows it. It tries, and gets a **reward**. This is **reinforcement learning**. And here is the hard truth: the robot does what you **pay** for, not what you meant. Pay only for speed, and it will throw the yams.

For our robot, let us pay like this:

$$R = 10\,g - 1\,t - 5\,b$$

- $g$ is 1 if the yam lands in the crate, and 0 if not.
- $t$ is the time in seconds, and $b$ is the number of bruises.

## Worked example 3: quick or careful?
<!-- bite: d978ebcd-ca45-4af7-84b3-5f3ec581a5ee -->

**What we know:** the quick way takes 4 s and leaves 1 bruise; the careful way takes 7 s and leaves none. Both reach the crate. **What we want:** $R = ?$ for each

$$\begin{aligned}
R &= 10\,g - 1\,t - 5\,b &&\text{put in the quick way} \\
R &= 10 \times 1 - 1 \times 4 - 5 \times 1 &&\text{multiply the first pair} \\
R &= 10 - 1 \times 4 - 5 \times 1 &&\text{multiply the second pair} \\
R &= 10 - 4 - 5 \times 1 &&\text{multiply the third pair} \\
R &= 10 - 4 - 5 &&\text{subtract the 4} \\
R &= 6 - 5 &&\text{subtract} \\
R &= \mathbf{1}
\end{aligned}$$

$$\begin{aligned}
R &= 10\,g - 1\,t - 5\,b &&\text{put in the careful way} \\
R &= 10 \times 1 - 1 \times 7 - 5 \times 0 &&\text{multiply the first pair} \\
R &= 10 - 1 \times 7 - 5 \times 0 &&\text{multiply the second pair} \\
R &= 10 - 7 - 5 \times 0 &&\text{multiply the third pair} \\
R &= 10 - 7 - 0 &&\text{subtract} \\
R &= \mathbf{3}
\end{aligned}$$

It will learn to be careful. Now make a bruise cost only 1. The quick way gets 5, the careful way still gets 3, and tomorrow the yams are blue. One number changed the whole character of the robot.

![Bars of the two rewards. When a bruise costs 5, careful wins by 3 to 1. When it costs 1, quick wins by 5 to 3.](images/ml-ex3.svg)

## Which grip is best?
<!-- bite: 67797a90-aff1-473f-a848-b38ba9fffca1 -->

Take the smallest version of trying. There are three grips. The robot doesn't know how often each one works. It keeps an average for each, and after each try it moves that average a little:

$$Q_{\text{new}} = Q + \dfrac{r - Q}{n}$$

- $Q$ is the old average, $r$ is the new result (1 if it held, 0 if it dropped), and $n$ is how many tries that grip has now had.

And which grip next? Mostly the best one so far, but sometimes any one, by chance. If it never tries the others, it will never find out that one of them is better. This is called **$\varepsilon$-greedy**, where $\varepsilon$ is the share of tries that are left to chance.

**A longer job** has many steps, and the reward comes only at the end. Then $Q$ also has to look ahead. That is Q-learning, which you have met:

$$Q_{\text{new}} = Q + \alpha\,\bigl(r + \gamma\,Q_{\text{next}} - Q\bigr)$$

- $Q_{\text{next}}$ is the best value in the next state, $\gamma$ says how much the future counts, and $\alpha$ is the size of the step.

## Worked example 4: one grip, and one step of a longer job
<!-- bite: 4a217ab8-4da1-4b63-83ba-d347105bc0c9 -->

A grip has held in 2 of its 4 tries, so its average is 0.5. The 5th try holds.

**What we know:** $Q = 0.5$, $r = 1$, $n = 5$. **What we want:** $Q_{\text{new}} = ?$

$$\begin{aligned}
Q_{\text{new}} &= Q + \dfrac{r - Q}{n} &&\text{put the values in} \\
Q_{\text{new}} &= 0.5 + \dfrac{1 - 0.5}{5} &&\text{subtract on top} \\
Q_{\text{new}} &= 0.5 + \dfrac{0.5}{5} &&\text{divide} \\
Q_{\text{new}} &= 0.5 + 0.1 &&\text{add} \\
Q_{\text{new}} &= \mathbf{0.6}
\end{aligned}$$

And 3 out of 5 is 0.6, so the shortcut is right. The robot didn't have to remember the old tries.

Now a longer job. The hand is above the yam, and "go down" gives no reward yet.

**What we know:** $Q = 2$, $r = 0$, $Q_{\text{next}} = 10$, $\gamma = 0.9$, $\alpha = 0.5$. **What we want:** $Q_{\text{new}} = ?$

$$\begin{aligned}
Q_{\text{new}} &= Q + \alpha\,\bigl(r + \gamma\,Q_{\text{next}} - Q\bigr) &&\text{put the values in} \\
Q_{\text{new}} &= 2 + 0.5 \times (0 + 0.9 \times 10 - 2) &&\text{multiply in the bracket} \\
Q_{\text{new}} &= 2 + 0.5 \times (0 + 9 - 2) &&\text{add in the bracket} \\
Q_{\text{new}} &= 2 + 0.5 \times (9 - 2) &&\text{subtract in the bracket} \\
Q_{\text{new}} &= 2 + 0.5 \times 7 &&\text{multiply} \\
Q_{\text{new}} &= 2 + 3.5 &&\text{add} \\
Q_{\text{new}} &= \mathbf{5.5}
\end{aligned}$$

"Go down" earned nothing, and it still became more valuable, because it leads to something good.

![Two number lines. The average moves from 0.5 to 0.6, a small step towards 1. The value of go down moves from 2 to 5.5, half of the way to 9.](images/ml-ex4.svg)

## The robot that finds its own grip
<!-- bite: 9c80f184-3acd-4893-8979-1ec2cd95b3db -->

Save this as `grips.py`, and run it with `python3 grips.py`. The true chances are hidden from the robot:

```python
import random

random.seed(3)
truth = {"middle": 0.55, "thick end": 0.80, "both ends": 0.35}   # the robot never sees these

def learn(tries, eps):
    Q, n = dict.fromkeys(truth, 0.0), dict.fromkeys(truth, 0)
    held = 0
    for _ in range(tries):
        if random.random() < eps:
            grip = random.choice(list(truth))      # try something by chance
        else:
            grip = max(Q, key=Q.get)               # use the best so far
        r = 1 if random.random() < truth[grip] else 0
        n[grip] += 1
        Q[grip] += (r - Q[grip]) / n[grip]         # the running average
        held += r
    return Q, n, held

for eps in (0.0, 0.1):
    Q, n, held = learn(1000, eps)
    print(f"chance share {eps}: held {held} of 1000, tries {n}")
```

It prints:

```text
chance share 0.0: held 569 of 1000, tries {'middle': 1000, 'thick end': 0, 'both ends': 0}
chance share 0.1: held 762 of 1000, tries {'middle': 36, 'thick end': 942, 'both ends': 22}
```

The first robot took "middle", it held, and it never looked at anything else. It is happy with 57%, because it doesn't know that 80% exists. The second one wasted about a hundred tries on chance, and it found the thick end. A little curiosity paid for itself.

## Practising in a dream
<!-- bite: 98dacdb8-847b-480a-9c24-c07b127514b3 -->

A thousand tries are nothing for a computer. For a real arm they are hours of work, and a heap of broken yams. So robots practise in **simulation**, many copies at the same time:

$$t = \dfrac{\text{tries} \times \text{seconds for each}}{\text{copies} \times \text{speed-up}}$$

But a simulated yam is too perfect. It is never wet, and the light never changes. A policy that is excellent in the dream can fail in the market. This difference is the **sim-to-real gap**. Three things help:

1. **Change the dream each time**: other weights, other friction, other light, a camera that is a little crooked. If it works in a thousand different dreams, the real world is only one more. This is **domain randomisation**.
2. **Measure the real robot**, and make the simulation more like it.
3. **Finish on the real robot**, with a few careful tries.

![Many small simulated worlds, each with a different yam, light and tilt, and an arrow to one real yam.](images/ml-sim.svg)

## Worked example 5: how long is the practice?
<!-- bite: a4986b95-9d59-4b0f-a235-8b6bbedb8b59 -->

**What we know:** 60,000 tries of 12 s each; first one real arm, then 500 copies that each run 4 times faster than real time. **What we want:** $t = ?$ for each

$$\begin{aligned}
t &= \dfrac{\text{tries} \times \text{seconds for each}}{\text{copies} \times \text{speed-up}} &&\text{put in the real arm} \\
t &= \dfrac{60{,}000 \times 12}{1 \times 1} &&\text{multiply on top} \\
t &= \dfrac{720{,}000}{1 \times 1} &&\text{multiply below} \\
t &= \dfrac{720{,}000}{1} &&\text{divide} \\
t &= \mathbf{720{,}000 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
t &= \dfrac{\text{tries} \times \text{seconds for each}}{\text{copies} \times \text{speed-up}} &&\text{put in the simulation} \\
t &= \dfrac{60{,}000 \times 12}{500 \times 4} &&\text{multiply on top} \\
t &= \dfrac{720{,}000}{500 \times 4} &&\text{multiply below} \\
t &= \dfrac{720{,}000}{2000} &&\text{divide} \\
t &= \mathbf{360 \text{ s}}
\end{aligned}$$

More than 8 days, day and night, or 6 minutes.

![A bar of 200 hours for the real arm beside a line of 0.1 hours for the simulation.](images/ml-ex5.svg)

## Tuning: optimisation by trying
<!-- bite: 6da94a7f-6371-48d2-bb01-30adcaa335af -->

Often the program is fine, and only one number in it is wrong. How fast should the hand move? Too slow wastes time. Too fast wastes energy and shakes. Put both into one **cost**, and look for the lowest point:

$$J(v) = \dfrac{4}{v} + v$$

- $\dfrac{4}{v}$ is the time for a path of 4 m. $v$ is the penalty for speed.

If nobody gives you the formula, you can still **measure** $J$. Try one speed, and then a slightly different one. See which way the cost falls, and take a step that way:

$$\text{slope} = \dfrac{J(v + h) - J(v)}{h}, \qquad v_{\text{new}} = v - \eta \times \text{slope}$$

- $h$ is the small change, and $\eta$ is the size of the step.

This is **gradient descent** without calculus. When there are many numbers, or the curve is full of small valleys, people use a swarm ([[bio-inspired-computing/07-particle-swarm-optimisation|particle swarm optimisation]]) or evolution. The idea stays the same: try, compare, move.

## Worked example 6: one step downhill
<!-- bite: 3d3ec2b4-113f-44d4-8d2d-265e36a11267 -->

The robot tries $v = 1$ m/s and measures a cost of 5. Then it tries 1.25 m/s, and measures 4.45.

**What we know:** $v = 1$, $h = 0.25$, $J(v) = 5$, $J(v + h) = 4.45$, $\eta = 0.3$. **What we want:** the slope $= ?$, $v_{\text{new}} = ?$

$$\begin{aligned}
\text{slope} &= \dfrac{J(v + h) - J(v)}{h} &&\text{put the values in} \\
\text{slope} &= \dfrac{4.45 - 5}{0.25} &&\text{subtract on top} \\
\text{slope} &= \dfrac{-0.55}{0.25} &&\text{divide} \\
\text{slope} &= \mathbf{-2.2}
\end{aligned}$$

$$\begin{aligned}
v_{\text{new}} &= v - \eta \times \text{slope} &&\text{put the values in} \\
v_{\text{new}} &= 1 - 0.3 \times (-2.2) &&\text{multiply} \\
v_{\text{new}} &= 1 - (-0.66) &&\text{taking away a minus is adding} \\
v_{\text{new}} &= 1 + 0.66 &&\text{add} \\
v_{\text{new}} &= \mathbf{1.66 \text{ m/s}}
\end{aligned}$$

A minus slope means that the cost falls when the speed grows, so go faster. The lowest point is at 2 m/s, with a cost of 4. One more step will bring it nearer.

![The cost against the speed is a valley with its lowest point at 2. Two measured points at 1 and 1.25 give the slope, and an arrow goes to 1.66.](images/ml-ex6.svg)

## Is it really good? Test it honestly
<!-- bite: 832c5fe5-d61b-4f46-a994-f4fc162e88fe -->

It held 18 yams out of 20. Is it 90% good? Perhaps. With only 20 tries, luck is still in the room. A rough margin is

$$\text{margin} = 2\sqrt{\dfrac{p\,(1 - p)}{n}}$$

**What we know:** $p = 0.9$, $n = 20$. **What we want:** $\text{margin} = ?$

$$\begin{aligned}
\text{margin} &= 2\sqrt{\dfrac{p\,(1 - p)}{n}} &&\text{put the values in} \\
\text{margin} &= 2\sqrt{\dfrac{0.9 \times (1 - 0.9)}{20}} &&\text{subtract in the bracket} \\
\text{margin} &= 2\sqrt{\dfrac{0.9 \times 0.1}{20}} &&\text{multiply on top} \\
\text{margin} &= 2\sqrt{\dfrac{0.09}{20}} &&\text{divide} \\
\text{margin} &= 2\sqrt{0.0045} &&\text{take the square root} \\
\text{margin} &= 2 \times 0.0671 &&\text{multiply} \\
\text{margin} &= \mathbf{0.134}
\end{aligned}$$

So all that we can say is: somewhere between about 77% and 100%. And test it with yams that it has **never** met. If you test on the ones it practised with, you are marking an exam whose answers the pupil saw yesterday.

Then put a fence round it. A learned policy may **suggest** a movement. A small, simple, fixed program checks the speed, the force and the place, and cuts off what is too much. The newest robots use one very large network that takes a picture and a sentence, such as "put the yam in the blue crate", and gives the movement. They are impressive, and they need the same fence.

## Common pitfalls
<!-- bite: e9a43756-587a-4be1-bf5d-001d3ff90426 -->

1. **Learning what a formula already gives.**
2. **Paying for the wrong thing.** Read your reward, and ask: how would a lazy cheat win this?
3. **Never trying anything new.** The first grip that works isn't always the best one.
4. **Believing the simulation.** The first real test is a new exam.
5. **Asking far outside the examples.** The robot will still answer, and it won't blush.
6. **Taking "18 of 20" as 90% exactly.**

## Check your understanding
<!-- bite: d46def53-aba2-4a9a-a281-d80eae48672a -->

1. <!-- q: mcq id="a80645c7" -->
   Which of these should a robot **not** learn from data?

   - [ ] Finding a cassava root in a picture
   - [ ] Choosing how to hold a soft fruit
   - [x] The emergency stop

   <details><summary>Answer</summary>

   The emergency stop. It must work every time, so it is simple and fixed, and it doesn't depend on examples.

   </details>

2. <!-- q: mcq id="65d82deb" -->
   Ten people show a robot how to pour tea. All of them hold the cup at the same height when they pour, but their hands come from different sides. What should the robot conclude?

   - [x] The height matters, and the side from which the hand comes is free
   - [ ] The side matters, and the height is free
   - [ ] It needs one more demonstration before it can say anything

   <details><summary>Answer</summary>

   The height matters. Where demonstrations agree there is usually a reason. Where they differ, the robot may choose.

   </details>

3. <!-- q: gap id="e1c41d53" answers="simulation;real|reality" -->
   The difference between how a policy does in ___ and how it does in the ___ world is called the sim-to-real gap.

   <details><summary>Answer</summary>

   Simulation, real.

   </details>

4. <!-- q: mcq id="fc89a5b6" -->
   A cleaning robot is paid 1 point for every piece of dirt that it picks up. What could it learn to do?

   - [ ] Switch itself off
   - [x] Drop the dirt and pick it up again
   - [ ] Clean only when nobody is watching

   <details><summary>Answer</summary>

   Drop it and pick it up again. That is the cheapest way to earn points. Pay for a clean floor, not for picking up.

   </details>

5. <!-- q: open id="22ee903a" -->
   Why does a policy that only copies a person often get lost after a small mistake, and what helps?

   <details><summary>Answer</summary>

   The person made no mistakes, so the examples don't show how to come back from one. After a small error the robot sees something that isn't in the examples, chooses badly, and moves even further away. It helps to let the robot act while a person corrects it, and to add those corrections to the examples.

   </details>

## Check your understanding: worked problems
<!-- bite: f6b78b8d-7c9b-465a-95dd-e67cd36771d9 -->

1. <!-- q: exact id="d9897db7" answer="2.6" -->
   An arm sags by 1 mm with 1 kg and by 4 mm with 3 kg, so $\sum x y = 13$ and $\sum x^2 = 10$. What sag does the line $y = a x$ through zero give for $x = 2$ kg, in mm?

   <details><summary>Answer</summary>

   **What we know:** $\sum x y = 13$, $\sum x^2 = 10$, $x = 2$ kg. **What we want:** $y = ?$

   $$\begin{aligned}
   a &= \dfrac{\sum x y}{\sum x^2} &&\text{put the sums in} \\
   a &= \dfrac{13}{10} &&\text{divide} \\
   a &= 1.3
   \end{aligned}$$

   $$\begin{aligned}
   y &= a x &&\text{put the values in} \\
   y &= 1.3 \times 2 &&\text{multiply} \\
   y &= \mathbf{2.6 \text{ mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="498ab29a" answer="2" -->
   A delivery robot is paid $R = 20\,g - 2\,t - 6\,b$, where $g$ is 1 for a delivery, $t$ is the time in minutes, and $b$ is the number of bumps. It delivers in 6 minutes with 1 bump. What is its reward?

   <details><summary>Answer</summary>

   **What we know:** $g = 1$, $t = 6$, $b = 1$. **What we want:** $R = ?$

   $$\begin{aligned}
   R &= 20\,g - 2\,t - 6\,b &&\text{put the values in} \\
   R &= 20 \times 1 - 2 \times 6 - 6 \times 1 &&\text{multiply the first pair} \\
   R &= 20 - 2 \times 6 - 6 \times 1 &&\text{multiply the second pair} \\
   R &= 20 - 12 - 6 \times 1 &&\text{multiply the third pair} \\
   R &= 20 - 12 - 6 &&\text{subtract the 12} \\
   R &= 8 - 6 &&\text{subtract} \\
   R &= \mathbf{2}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="2560f3d1" answer="0.6" -->
   A way of opening a door has worked in 3 of its 4 tries, so its average is 0.75. The 5th try fails. What is the new average?

   <details><summary>Answer</summary>

   **What we know:** $Q = 0.75$, $r = 0$, $n = 5$. **What we want:** $Q_{\text{new}} = ?$

   $$\begin{aligned}
   Q_{\text{new}} &= Q + \dfrac{r - Q}{n} &&\text{put the values in} \\
   Q_{\text{new}} &= 0.75 + \dfrac{0 - 0.75}{5} &&\text{subtract on top} \\
   Q_{\text{new}} &= 0.75 + \dfrac{-0.75}{5} &&\text{divide} \\
   Q_{\text{new}} &= 0.75 - 0.15 &&\text{subtract} \\
   Q_{\text{new}} &= \mathbf{0.6}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="e513fd49" answer="4.4" -->
   A robot's value for "push the door" is 4. The push gives a reward of 1, and the best value in the next state is 5. With $\gamma = 0.8$ and $\alpha = 0.4$, what is the new value?

   <details><summary>Answer</summary>

   **What we know:** $Q = 4$, $r = 1$, $Q_{\text{next}} = 5$, $\gamma = 0.8$, $\alpha = 0.4$. **What we want:** $Q_{\text{new}} = ?$

   $$\begin{aligned}
   Q_{\text{new}} &= Q + \alpha\,\bigl(r + \gamma\,Q_{\text{next}} - Q\bigr) &&\text{put the values in} \\
   Q_{\text{new}} &= 4 + 0.4 \times (1 + 0.8 \times 5 - 4) &&\text{multiply in the bracket} \\
   Q_{\text{new}} &= 4 + 0.4 \times (1 + 4 - 4) &&\text{add in the bracket} \\
   Q_{\text{new}} &= 4 + 0.4 \times (5 - 4) &&\text{subtract in the bracket} \\
   Q_{\text{new}} &= 4 + 0.4 \times 1 &&\text{multiply} \\
   Q_{\text{new}} &= 4 + 0.4 &&\text{add} \\
   Q_{\text{new}} &= \mathbf{4.4}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="aa3f42b7" answer="2.7" -->
   A robot tries a gain of 3 and measures a cost of 8. With a gain of 3.5 the cost is 8.5. Using a step size of $\eta = 0.3$, which gain should it try next?

   <details><summary>Answer</summary>

   **What we know:** $v = 3$, $h = 0.5$, $J(v) = 8$, $J(v + h) = 8.5$, $\eta = 0.3$. **What we want:** $v_{\text{new}} = ?$

   $$\begin{aligned}
   \text{slope} &= \dfrac{J(v + h) - J(v)}{h} &&\text{put the values in} \\
   \text{slope} &= \dfrac{8.5 - 8}{0.5} &&\text{subtract on top} \\
   \text{slope} &= \dfrac{0.5}{0.5} &&\text{divide} \\
   \text{slope} &= 1
   \end{aligned}$$

   $$\begin{aligned}
   v_{\text{new}} &= v - \eta \times \text{slope} &&\text{put the values in} \\
   v_{\text{new}} &= 3 - 0.3 \times 1 &&\text{multiply} \\
   v_{\text{new}} &= 3 - 0.3 &&\text{subtract} \\
   v_{\text{new}} &= \mathbf{2.7}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: bba9b7b7-9ef6-4e27-934d-108b262c9b38 -->

1. <!-- card: id="0d535050" --> What is a policy?

   <details><summary>Answer</summary>

   The rule that turns what the robot sees into what it does.

   </details>

2. <!-- card: id="9d6eb67a" --> What is residual learning?

   <details><summary>Answer</summary>

   The formula does the big part, and learning adds only what the formula missed.

   </details>

3. <!-- card: id="803568e4" --> What do you learn from the spread of several demonstrations?

   <details><summary>Answer</summary>

   A small spread means that this moment matters. A big spread means that the robot is free there.

   </details>

4. <!-- card: id="8f215d59" --> Write the running average of a reward.

   <details><summary>Answer</summary>

   $Q_{\text{new}} = Q + \dfrac{r - Q}{n}$

   </details>

5. <!-- card: id="08dd36af" --> What is domain randomisation?

   <details><summary>Answer</summary>

   Changing the simulation each time (weights, friction, light), so that the real world is only one more change.

   </details>

6. <!-- card: id="7c5d777d" --> What is a robot's reward for?

   <details><summary>Answer</summary>

   It says with one number how good a result was. The robot does what the reward pays for, not what you meant.

   </details>

## Practice — independent task
<!-- bite: e2f62333-89e1-4df1-bbee-68610d3c2cd4 -->

1. In `grips.py`, set `eps` to 0.5 and then to 0.01. Which one holds more yams in 1,000 tries? What does the other one waste?
2. Write `"thick end"` first in `truth`. Now the robot that never tries anything new does very well. Is it clever, or lucky? Prove it by writing `"both ends"` first.
3. Write a reward for a robot that sweeps your room. Give it to a friend, and ask them to find a way to cheat.
4. Repair the reward, and give it back.

**Done when:** you have a reward that your friend can't cheat, and one sentence on what the share of chance does.

## Before moving on
<!-- bite: e038e795-65b1-4d9d-b871-badd62187931 -->

You are done when you can, with the lesson closed:

- [ ] Say which parts of a robot should learn, and which never.
- [ ] Fit a line through zero to a few measurements, and use it.
- [ ] Work out a reward, a running average and one Q-learning step.
- [ ] Explain the sim-to-real gap, and three things that help.
- [ ] Take one step downhill, and say how sure a test of 20 tries is.

You have reached the end of the robotics lessons. You can now follow a robot from a motor to a mind. **Next:** choose something small from the [[robotics/projects|projects]], and make it move.

## Related
<!-- bite: 76e36e53-9e68-4a10-b714-c945e3d5cbb8 -->

- [[machine-learning/09-computer-vision/index|Computer Vision]]: learning to see
- [[bio-inspired-computing/07-particle-swarm-optimisation|Particle Swarm Optimisation]]: tuning many numbers at the same time
- [[robotics/17-safety-and-real-time|Safety and Real-Time]]: the fixed limits round a learned policy

## About this lesson
<!-- bite: d03fad27-2c58-4fbf-821d-6186245f5fb6 -->

**Level:** Intermediate. **Covers:** which parts of a robot should learn, residual learning with least squares, learning from demonstration, rewards, running averages, exploring, one Q-learning step, simulation and the sim-to-real gap, tuning by trying, and honest tests. Part of the LAG-SSG 556 (Control of Robots and Human Arms) and LAG-SSG 561 (Advanced Robotic Systems) outlines in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The yam robot, its rewards and its measurements are made up. The margin is the usual rough one for a share, and it is only a guide when the number of tries is small. Every worked number is checked, `grips.py` is run, and every picture is drawn by `scripts/diagrams/robot_learning.py`.
