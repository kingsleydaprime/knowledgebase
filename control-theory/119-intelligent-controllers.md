---
id: 844a3601-8f6c-453c-97d2-2ff44a5445a8
---

# Intelligent Controllers

**A cook who has never seen an equation can still keep a pot of oil at the right heat.**

## Before you start
<!-- bite: 13884d4f-64c0-44c4-bcf4-20f6bf9c9579 -->

- You know what a feedback loop and an error are: [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].
- You know proportional control and its steady error: [[control-theory/32-pid-control-1|PID Control 1]].
- For the part on neural networks, it helps to have met one neuron: [[machine-learning/08-deep-learning/01-the-perceptron-1|The Perceptron 1]].

**After this lesson you will be able to:**

1. Turn a person's rules into a fuzzy controller, and work out its output by hand.
2. Use two inputs, and the two common ways to get one number out.
3. Train one neuron to copy an expert, and say how a genetic algorithm tunes gains.
4. Say when an intelligent controller is worth it, and how to keep it safe.

## What an intelligent controller is
<!-- bite: c1203b0a-bc7f-43b2-98ea-dfdffc32a566 -->

Iya Risi fries akara by the roadside. If the oil is cold, she opens the gas. If it is too hot, she closes it. If she drops in many balls at once, she opens it a little more. Ask her for a transfer function, and she will ask you whether you are buying.

Up to now, every design began with a model of the plant. She has none, and her akara is perfect. So what does she have? She has **knowledge**, as rules and as experience. This lesson puts that inside a controller.

> **An intelligent controller is a controller that uses methods from artificial intelligence, such as fuzzy logic, neural networks and genetic algorithms, to control a system whose mathematical model is unknown, or too hard to use.**

"Intelligent" is a big name for it. The controller doesn't think. It carries knowledge that came from a person, or from data, in place of an equation.

We meet three kinds:

1. **Fuzzy control** writes down a person's rules.
2. **Neural control** learns from examples.
3. **Genetic algorithms** try many controllers, and breed the good ones.

## Think of it like this
<!-- bite: 2a3ac958-c25d-4ca1-a56c-06c6c88c4b8c -->

There are three ways to learn to fry akara. Somebody can **tell you the rules**: "if it smokes, reduce the fire". You can **stand beside an expert** for a month and copy her hand. Or a hundred beginners can each fry in their own way, and only the ones whose akara sells may **teach the next hundred**.

These are fuzzy control, neural control and genetic algorithms, in that order.

Where it stops matching: a person who meets something new can stop and think. These controllers can't. Outside what they were told or shown, they still give an answer, and it can be a bad one.

## Terms used in intelligent control
<!-- bite: 7b6940ef-fb5e-4e02-a478-9e4abfb59afb -->

1. **Fuzzy set**: This is a set that you can belong to partly. Oil at 170 °C can be half "cold" and half "right".
2. **Membership**: This is also called the **degree of membership**, and written $\mu$. It is a number from 0 (not at all) to 1 (fully).
3. **Fuzzification**: This is turning a measured number into memberships.
4. **Rule base**: This is the list of rules, each of the form "if … then …".
5. **Defuzzification**: This is turning the answers of all the rules back into one number for the actuator.
6. **Training**: This is changing the weights of a neural network, little by little, until its output is close to the right one.
7. **Fitness**: This is a number that says how good one candidate is. A bigger one is better.

## Words that overlap
<!-- bite: 503410ed-aa50-4bc8-a8d6-b9618f60f947 -->

Ordinary logic says that oil is cold or it is not. Then at 179.9 °C the gas would be fully open, and at 180.1 °C it would be shut. No cook works like that.

So we let the words overlap. Her target is 180 °C:

![Three fuzzy sets for the temperature of the oil. Cold is 1 up to 160 degrees and falls to 0 at 180. Right rises from 160, is 1 at 180 and falls to 0 at 200. Hot rises from 180 and is 1 from 200. At 168 degrees, Cold is 0.6 and Right is 0.4.](images/ic-sets.svg)

- **Cold** is 1 up to 160 °C, then falls to 0 at 180 °C.
- **Right** rises from 160 °C, is 1 at 180 °C, and falls to 0 at 200 °C.
- **Hot** rises from 180 °C, and is 1 from 200 °C.

On a sloping side, the membership is the distance from the foot of the slope, divided by the width of the slope:

$$\mu = \dfrac{|T - \text{foot}|}{\text{width}}$$

The **foot** is the place where the membership is 0.

## Fuzzy control on one page
<!-- bite: a892201c-7766-4b15-ba53-9cfd19635f17 -->

The rules of Iya Risi, with a gas setting for each one:

| Rule | If the oil is | Then the gas is | Setting |
| :-: | :-- | :-- | --: |
| 1 | cold | high | 90% |
| 2 | right | medium | 50% |
| 3 | hot | low | 10% |

1. **Fuzzify.** Find the membership of each word.
2. **Fire the rules.** The strength of a rule, $s$, is the membership of its "if" part. With **and** between two parts, take the smaller one. With **or**, take the bigger one.
3. **Defuzzify.** Take the average of the settings, where a stronger rule counts more:

$$u = \dfrac{\sum s_i\,u_i}{\sum s_i}$$

- $s_i$ is the strength of rule $i$, and $u_i$ is its setting.

**Trap:** always divide by the sum of the strengths. With one input and neat triangles the sum is 1, and you may forget it. With two inputs it usually isn't.

![The three steps of a fuzzy controller. A number, the temperature, becomes memberships. The memberships fire the rules. The rules become one number, the gas.](images/ic-flow.svg)

## Worked example 1: the oil is at 168 °C
<!-- bite: 6033117e-08d7-4de9-bdf8-566637fce3fb -->

**What we know:** $T = 168$ °C, and the sets and rules above. **What we want:** $\mu_\text{cold} = ?$, $\mu_\text{right} = ?$, $u = ?$

The foot of Cold is at 180, and its slope is 20 wide.

$$\begin{aligned}
\mu_\text{cold} &= \dfrac{|T - \text{foot}|}{\text{width}} &&\text{put the values in} \\
\mu_\text{cold} &= \dfrac{|168 - 180|}{20} &&\text{subtract on top} \\
\mu_\text{cold} &= \dfrac{12}{20} &&\text{divide} \\
\mu_\text{cold} &= \mathbf{0.6}
\end{aligned}$$

The foot of Right, on this side, is at 160.

$$\begin{aligned}
\mu_\text{right} &= \dfrac{|T - \text{foot}|}{\text{width}} &&\text{put the values in} \\
\mu_\text{right} &= \dfrac{|168 - 160|}{20} &&\text{subtract on top} \\
\mu_\text{right} &= \dfrac{8}{20} &&\text{divide} \\
\mu_\text{right} &= \mathbf{0.4}
\end{aligned}$$

Hot is 0. So rule 1 fires at 0.6 and rule 2 at 0.4:

$$\begin{aligned}
u &= \dfrac{s_1u_1 + s_2u_2}{s_1 + s_2} &&\text{put the values in} \\
u &= \dfrac{0.6 \times 90 + 0.4 \times 50}{0.6 + 0.4} &&\text{multiply the first pair} \\
u &= \dfrac{54 + 0.4 \times 50}{0.6 + 0.4} &&\text{multiply the second pair} \\
u &= \dfrac{54 + 20}{0.6 + 0.4} &&\text{add on top} \\
u &= \dfrac{74}{0.6 + 0.4} &&\text{add below} \\
u &= \dfrac{74}{1} &&\text{divide} \\
u &= \mathbf{74\%}
\end{aligned}$$

The gas is well open, but not fully. That is what she would have done.

**Your turn.** The oil is at 195 °C. Find the gas.

<details><summary>Check</summary>

The foot of Right is now at 200, and the foot of Hot is at 180.

$$\begin{aligned}
\mu_\text{right} &= \dfrac{|T - \text{foot}|}{\text{width}} &&\text{put the values in} \\
\mu_\text{right} &= \dfrac{|195 - 200|}{20} &&\text{subtract on top} \\
\mu_\text{right} &= \dfrac{5}{20} &&\text{divide} \\
\mu_\text{right} &= \mathbf{0.25}
\end{aligned}$$

$$\begin{aligned}
\mu_\text{hot} &= \dfrac{|T - \text{foot}|}{\text{width}} &&\text{put the values in} \\
\mu_\text{hot} &= \dfrac{|195 - 180|}{20} &&\text{subtract on top} \\
\mu_\text{hot} &= \dfrac{15}{20} &&\text{divide} \\
\mu_\text{hot} &= \mathbf{0.75}
\end{aligned}$$

$$\begin{aligned}
u &= \dfrac{s_2u_2 + s_3u_3}{s_2 + s_3} &&\text{put the values in} \\
u &= \dfrac{0.25 \times 50 + 0.75 \times 10}{0.25 + 0.75} &&\text{multiply the first pair} \\
u &= \dfrac{12.5 + 0.75 \times 10}{0.25 + 0.75} &&\text{multiply the second pair} \\
u &= \dfrac{12.5 + 7.5}{0.25 + 0.75} &&\text{add on top} \\
u &= \dfrac{20}{0.25 + 0.75} &&\text{add below} \\
u &= \dfrac{20}{1} &&\text{divide} \\
u &= \mathbf{20\%}
\end{aligned}$$

</details>

## What did we really build?
<!-- bite: 150633c5-46a9-421f-ae47-592a4edc760a -->

Work out the gas at every temperature, and draw it:

![The gas against the temperature of the oil. The blue line is flat at 90 percent up to 160 degrees, falls straight through 50 at 180, and is flat at 10 from 200. The orange line is the same up to 180, then falls twice as fast.](images/ic-surface.svg)

The blue line is only a proportional controller with a gain of 2, which stops at 90% and at 10%. So there is no magic in the word "fuzzy". It was a way to draw the line in words.

Then why bother? Because we can bend the line with words too. Suppose that hot oil is dangerous, so she is quicker to close the gas than to open it. Let Hot be complete at 190 °C. The line becomes the orange one, steeper on the hot side. A single gain can't do that, and she only had to change one word.

It also shares the weakness of proportional control. If the oil needs more than 50% gas to stay hot, it settles a little below the target.

## Worked example 2: two inputs
<!-- bite: 0f7c4e68-67a1-43ec-bec4-bd9f695fdf01 -->

Now she also counts the balls that are frying. A pan with 20 balls is fully "much", and an empty pan is fully "little", with a straight line in between.

| Rule | If the oil is | and the batter is | Then the gas is |
| :-: | :-- | :-- | --: |
| 1 | cold | much | 90% |
| 2 | cold | little | 50% |
| 3 | right | much | 50% |
| 4 | right | little | 10% |

**What we know:** $T = 172$ °C, so Cold is 0.4 and Right is 0.6; 15 balls, so Much is 0.75 and Little is 0.25. **What we want:** $u = ?$

"And" takes the smaller one:

| Rule | Strength $s$ | Setting $u$ | $s \times u$ |
| :-: | :-- | --: | --: |
| 1 | $\min(0.4,\ 0.75) = 0.4$ | 90 | 36 |
| 2 | $\min(0.4,\ 0.25) = 0.25$ | 50 | 12.5 |
| 3 | $\min(0.6,\ 0.75) = 0.6$ | 50 | 30 |
| 4 | $\min(0.6,\ 0.25) = 0.25$ | 10 | 2.5 |
| Sum | 1.5 | | 81 |

$$\begin{aligned}
u &= \dfrac{\sum s_i\,u_i}{\sum s_i} &&\text{put the sums in} \\
u &= \dfrac{81}{1.5} &&\text{divide} \\
u &= \mathbf{54\%}
\end{aligned}$$

Here the strengths add up to 1.5. Without the division you would open the gas to 81%, and burn the akara.

![The four rules as four boxes in a square. Cold and much fires at 0.4, cold and little at 0.25, right and much at 0.6, right and little at 0.25. Together they give 54 percent.](images/ic-rules.svg)

## Worked example 3: when "high" is also fuzzy
<!-- bite: 4126d7c7-7962-4dca-b7da-a0ac78e28a8d -->

So far each rule ended in one number. This is called the **Sugeno** method. In the older **Mamdani** method, "high gas" is a fuzzy set too. Each rule cuts its set off at its strength, the cut shapes are joined, and the answer is the balance point of the joined shape. That point is called the **centroid**.

**What we know:** the oil is at 168 °C again, so Medium is cut at 0.4 and High is cut at 0.6. **What we want:** $u = ?$

We read the shapes at five gas settings, and keep the bigger membership each time:

| Gas $u$ (%) | Medium, cut at 0.4 | High, cut at 0.6 | Bigger, $\mu$ | $\mu \times u$ |
| --: | --: | --: | --: | --: |
| 10 | 0 | 0 | 0 | 0 |
| 30 | 0.4 | 0 | 0.4 | 12 |
| 50 | 0.4 | 0 | 0.4 | 20 |
| 70 | 0.4 | 0.5 | 0.5 | 35 |
| 90 | 0 | 0.6 | 0.6 | 54 |
| Sum | | | 1.9 | 121 |

$$\begin{aligned}
u &= \dfrac{\sum \mu_i\,u_i}{\sum \mu_i} &&\text{put the sums in} \\
u &= \dfrac{121}{1.9} &&\text{divide} \\
u &= \mathbf{63.7\%}
\end{aligned}$$

It is not the same as the 74% that we got before, because the wide Medium shape pulls the balance point down. Neither is "the right one". Sugeno is quicker for a small computer, and Mamdani is easier for a person to read.

![The Medium set cut off at 0.4 and the High set cut off at 0.6, joined into one shape. A dashed line shows the balance point at 63.7 percent.](images/ic-centroid.svg)

## The fryer in code
<!-- bite: 9ea6e409-97e3-45e3-908b-4f9b37116a02 -->

The oil warms with the gas and cools to the air. At minute 20 she drops in a big batch, which takes 10 °C a minute out of the oil. Save this as `fry.py`, and run it with `python3 fry.py`:

```python
def clip(v):
    return max(0.0, min(1.0, v))


def gas(T):
    cold = clip((180 - T) / 20)
    hot = clip((T - 180) / 20)
    right = 1 - cold - hot
    return (90 * cold + 50 * right + 10 * hot) / (cold + right + hot)


T, dt = 30.0, 0.1                                # degrees C, minutes
for k in range(401):
    minute = k * dt
    if k % 50 == 0:
        print(f"{minute:4.0f} min  {T:6.1f} C  gas {gas(T):4.0f}%")
    batch = 10 if minute >= 20 else 0
    T += (0.6 * gas(T) - 0.2 * (T - 30) - batch) * dt
```

It should print:

```text
   0 min    30.0 C  gas   90%
   5 min   178.6 C  gas   53%
  10 min   180.0 C  gas   50%
  15 min   180.0 C  gas   50%
  20 min   180.0 C  gas   50%
  25 min   172.9 C  gas   64%
  30 min   172.9 C  gas   64%
  35 min   172.9 C  gas   64%
  40 min   172.9 C  gas   64%
```

![The temperature of the oil against time. It climbs to 180 degrees and stays there, then settles at 173 after the batch at minute 20.](images/ic-fry.svg)

She lost about 7 °C, and it never came back. That is the steady error we were warned about. The usual cure is to add an integral, or to let the batter be a second input.

## Neural control: copying her hand
<!-- bite: 238eea26-67b0-4e9a-bee5-85771f477bb3 -->

What if Iya Risi can't explain her rules? "I just know." Then don't ask her. Watch her. Write down what she saw and what she did, and let a neural network learn to do the same.

One neuron that controls the gas looks like this:

$$u = w_1x_1 + w_2x_2 + b$$

- $x_1$ and $x_2$ are what it sees, such as how cold the oil is, and how full the pan is.
- $w_1$, $w_2$ and $b$ are its weights. They hold everything that it knows.

Training is one small correction after another. Look at the error $e = u_\text{expert} - u$, then move each weight a little in the direction that would have helped:

$$w_{new} = w + \eta\,e\,x$$

- $\eta$ ("eta") is the learning rate, a small number.
- For $b$, use $x = 1$.

![A neuron with two inputs, x1 for how cold the oil is and x2 for how full the pan is. Its output is compared with the setting of the expert, and the error changes the weights.](images/ic-neuron.svg)

A real controller joins many neurons in layers, so that it can learn bends as well as straight lines. The way of learning is the same.

## Worked example 4: one step of learning
<!-- bite: 98d9617e-09dd-42b0-90ad-bec0e1ae511f -->

**What we know:** $x_1 = 2$, $x_2 = 1$, $w_1 = 10$, $w_2 = 5$, $b = 40$, $\eta = 0.1$, and she chose 75%. **What we want:** $u = ?$, the new weights $= ?$

$$\begin{aligned}
u &= w_1x_1 + w_2x_2 + b &&\text{put the values in} \\
u &= 10(2) + 5(1) + 40 &&\text{multiply the first pair} \\
u &= 20 + 5(1) + 40 &&\text{multiply the second pair} \\
u &= 20 + 5 + 40 &&\text{add} \\
u &= \mathbf{65\%}
\end{aligned}$$

$$\begin{aligned}
e &= u_\text{expert} - u &&\text{put the values in} \\
e &= 75 - 65 &&\text{subtract} \\
e &= \mathbf{10}
\end{aligned}$$

$$\begin{aligned}
w_{1,new} &= w_1 + \eta\,e\,x_1 &&\text{put the values in} \\
w_{1,new} &= 10 + 0.1 \times 10 \times 2 &&\text{multiply 0.1 by 10} \\
w_{1,new} &= 10 + 1 \times 2 &&\text{multiply} \\
w_{1,new} &= 10 + 2 &&\text{add} \\
w_{1,new} &= \mathbf{12}
\end{aligned}$$

$$\begin{aligned}
w_{2,new} &= w_2 + \eta\,e\,x_2 &&\text{put the values in} \\
w_{2,new} &= 5 + 0.1 \times 10 \times 1 &&\text{multiply 0.1 by 10} \\
w_{2,new} &= 5 + 1 \times 1 &&\text{multiply} \\
w_{2,new} &= 5 + 1 &&\text{add} \\
w_{2,new} &= \mathbf{6}
\end{aligned}$$

$$\begin{aligned}
b_{new} &= b + \eta\,e &&\text{put the values in} \\
b_{new} &= 40 + 0.1 \times 10 &&\text{multiply} \\
b_{new} &= 40 + 1 &&\text{add} \\
b_{new} &= \mathbf{41}
\end{aligned}$$

Show it the same pan again:

$$\begin{aligned}
u &= w_1x_1 + w_2x_2 + b &&\text{put the new weights in} \\
u &= 12(2) + 6(1) + 41 &&\text{multiply the first pair} \\
u &= 24 + 6(1) + 41 &&\text{multiply the second pair} \\
u &= 24 + 6 + 41 &&\text{add} \\
u &= \mathbf{71\%}
\end{aligned}$$

The error fell from 10 to 4 in one step. The bigger input, $x_1$, got the bigger correction.

## Genetic algorithms: breeding a good controller
<!-- bite: 21593f01-3b80-465e-bcb4-a49a1cf9100f -->

Sometimes you have a controller, such as a PID, but no good gains for it. A **genetic algorithm** finds them the way that a farmer improves his goats:

1. **Start** with many random sets of gains.
2. **Test** each one in a simulation, and give it a **cost** $J$ (big error, big cost). Its fitness is $F = \dfrac{1}{J}$.
3. **Select** the parents. A fitter one has a bigger chance.
4. **Cross over:** a child takes some gains from one parent and the rest from the other.
5. **Mutate:** now and then, change a gain a little at random.
6. **Repeat** from step 2, until the best one stops getting better.

It needs no slope and no equation, only a way to test. The price is time: 50 sets for 100 rounds are 5,000 simulations. So it does its work before the controller goes to the plant, not while the plant is running.

![Five boxes in a ring: test, select, cross over, mutate, and back to test, with the start box leading in.](images/ic-ga.svg)

## Worked example 5: who becomes a parent?
<!-- bite: 3a0761e5-ea88-4bd5-859f-ec7b1200f9a4 -->

Four sets of gains cost $J = 1$, $2$, $4$ and $4$ in the simulation.

**What we know:** the four costs. **What we want:** the chance that the first one, A, is picked $= ?$

$F = \dfrac{1}{J}$ gives the fitnesses 1, 0.5, 0.25 and 0.25.

$$\begin{aligned}
\text{chance of A} &= \dfrac{F_A}{F_A + F_B + F_C + F_D} &&\text{put the values in} \\
\text{chance of A} &= \dfrac{1}{1 + 0.5 + 0.25 + 0.25} &&\text{add 1 and 0.5} \\
\text{chance of A} &= \dfrac{1}{1.5 + 0.25 + 0.25} &&\text{add the first two} \\
\text{chance of A} &= \dfrac{1}{1.75 + 0.25} &&\text{add below} \\
\text{chance of A} &= \dfrac{1}{2} &&\text{divide} \\
\text{chance of A} &= \mathbf{0.5}
\end{aligned}$$

In the same way B has 0.25, and C and D have 0.125 each. If A is $(K_p, K_i) = (6, 1)$ and B is $(4, 3)$, one child can be $(6, 3)$, with $K_p$ from A and $K_i$ from B.

![A wheel shared between four candidates. A has half of it, B a quarter, and C and D an eighth each.](images/ic-wheel.svg)

## The rest of the family
<!-- bite: f3307ff7-2850-4c10-b7f9-d6ec03cc9130 -->

| Kind | Where its knowledge comes from | Good for |
| :-- | :-- | :-- |
| Fuzzy | rules from a person | jobs that an operator already does well by hand |
| Neural | examples | many inputs, and bends that nobody can describe |
| Genetic | trying and breeding | tuning gains and rules |
| **Neuro-fuzzy** | rules first, then training moves the triangles | when you have both rules and data |
| **Expert system** | hundreds of "if … then …" rules, without fuzziness | watching a plant and advising the operator |
| **Reinforcement learning** | rewards for good results, by trying | robots and games, mostly in simulation first |

In an exam, "compare fuzzy with neural" wants this: you can **read** a fuzzy controller and see why it did something, but somebody must supply the rules. A neural controller finds its own rules, but you can't read them, and it needs a lot of data.

## When to use one, and how to keep it safe
<!-- bite: fa109e87-48aa-402e-9425-3733e8034bca -->

Try PID first. If it does the job, stop there. Think of an intelligent controller when the plant has no useful model, bends a lot, or is already run well by a person.

The weak point is always the same: it is **hard to prove that the loop is stable**. The tests of the earlier lessons want an equation. So engineers do this:

1. **Limit the output**, so that no answer can open the gas dangerously.
2. **Keep a simple controller ready**, such as a PID, and switch to it when something looks wrong.
3. **Test the edges.** Try inputs that are outside what it was told or shown.
4. **Let it only help.** A PID holds the plant, and the fuzzy part changes its gains slowly.

## Common pitfalls
<!-- bite: 7d4ba5f0-249b-4793-9aaa-9dbcfc0a2ffe -->

1. **Reading a membership as a chance.** Cold = 0.6 doesn't mean a 60% chance that the oil is cold. It means that the oil is fairly cold, for sure.
2. **Forgetting to divide by the sum of the strengths.**
3. **Leaving a hole between the sets.** If no word covers 185 °C, no rule fires there, and the controller has nothing to say.
4. **Writing too many rules.** Three words for each of four inputs is already $3^4 = 81$ rules.
5. **Trusting a network outside its examples.** If she never fried in the rain, it has never seen rain.

## Check your understanding
<!-- bite: b3357eea-790c-459c-ada1-26fc90a5514e -->

1. <!-- q: mcq id="5b6010c7" -->
   A plant has no model, but an operator runs it well and can explain how. Which method fits best?

   - [x] Fuzzy control
   - [ ] Neural control
   - [ ] Pole placement

   <details><summary>Answer</summary>

   Fuzzy control. The operator's explanation becomes the rule base. Pole placement needs a model.

   </details>

2. <!-- q: mcq id="8488bb74" -->
   Water has a membership of 0.7 in "hot". What does that mean?

   - [ ] There is a 70% chance that it is hot
   - [x] It belongs to "hot" to a degree of 0.7, so it is fairly hot
   - [ ] Its temperature is 70 °C

   <details><summary>Answer</summary>

   Membership is a degree, not a chance.

   </details>

3. <!-- q: gap id="52c2bd24" answers="fuzzification;defuzzification" -->
   Turning a measured number into memberships is called ___, and turning the rules' answers back into one number is called ___.

   <details><summary>Answer</summary>

   Fuzzification, then defuzzification.

   </details>

4. <!-- q: mcq id="e20cf87a" -->
   Why is a genetic algorithm normally used before the controller goes to the plant?

   - [ ] It needs the exact equation of the plant
   - [x] It tests thousands of candidates, and many of them are bad
   - [ ] It can only change one gain

   <details><summary>Answer</summary>

   Each candidate must be tested, and the bad ones could damage a real plant. So the testing is done in a simulation.

   </details>

5. <!-- q: open id="e2a74d47" -->
   Give one advantage of a fuzzy controller over a neural one, one advantage of the neural one, and one way to keep either of them safe.

   <details><summary>Answer</summary>

   You can read the rules of a fuzzy controller, so you can see why it acted. A neural controller can learn from examples when nobody can state the rules. To keep either safe, limit its output, or keep a simple PID ready to take over.

   </details>

## Check your understanding: worked problems
<!-- bite: d9fd26f8-5f12-4f24-94dc-c41995833e12 -->

1. <!-- q: exact id="b9ab80b7" answer="0.3" -->
   "Cool" is 1 up to 20 °C and falls in a straight line to 0 at 30 °C. What is the membership of 27 °C in "cool"?

   <details><summary>Answer</summary>

   **What we know:** $T = 27$ °C, foot at 30, width 10. **What we want:** $\mu = ?$

   $$\begin{aligned}
   \mu &= \dfrac{|T - \text{foot}|}{\text{width}} &&\text{put the values in} \\
   \mu &= \dfrac{|27 - 30|}{10} &&\text{subtract on top} \\
   \mu &= \dfrac{3}{10} &&\text{divide} \\
   \mu &= \mathbf{0.3}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="a80db716" answer="44" -->
   Two rules of a fan fire. Rule 1 has strength 0.3 and says 100%. Rule 2 has strength 0.7 and says 20%. Find the fan's setting, in percent, by the weighted average.

   <details><summary>Answer</summary>

   **What we know:** $s_1 = 0.3$, $u_1 = 100$, $s_2 = 0.7$, $u_2 = 20$. **What we want:** $u = ?$

   $$\begin{aligned}
   u &= \dfrac{s_1u_1 + s_2u_2}{s_1 + s_2} &&\text{put the values in} \\
   u &= \dfrac{0.3 \times 100 + 0.7 \times 20}{0.3 + 0.7} &&\text{multiply the first pair} \\
   u &= \dfrac{30 + 0.7 \times 20}{0.3 + 0.7} &&\text{multiply the second pair} \\
   u &= \dfrac{30 + 14}{0.3 + 0.7} &&\text{add on top} \\
   u &= \dfrac{44}{0.3 + 0.7} &&\text{add below} \\
   u &= \dfrac{44}{1} &&\text{divide} \\
   u &= \mathbf{44\%}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="c7b2d74d" answer="0.2" -->
   A rule says "if the room is hot **and** the room is full, then the fan is fast". The room is hot to 0.8 and full to 0.2. How strongly does the rule fire?

   <details><summary>Answer</summary>

   **What we know:** hot 0.8, full 0.2. **What we want:** $s = ?$

   $$\begin{aligned}
   s &= \min(\mu_\text{hot},\ \mu_\text{full}) &&\text{put the values in} \\
   s &= \min(0.8,\ 0.2) &&\text{take the smaller one} \\
   s &= \mathbf{0.2}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="60505b16" answer="3.6" -->
   A neuron has the weight $w = 3$ on the input $x = 4$. Its output is 1.5 below the expert's, and the learning rate is 0.1. What is the new weight?

   <details><summary>Answer</summary>

   **What we know:** $w = 3$, $x = 4$, $e = 1.5$, $\eta = 0.1$. **What we want:** $w_{new} = ?$

   $$\begin{aligned}
   w_{new} &= w + \eta\,e\,x &&\text{put the values in} \\
   w_{new} &= 3 + 0.1 \times 1.5 \times 4 &&\text{multiply 0.1 by 1.5} \\
   w_{new} &= 3 + 0.15 \times 4 &&\text{multiply} \\
   w_{new} &= 3 + 0.6 &&\text{add} \\
   w_{new} &= \mathbf{3.6}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="9607b2ea" answer="0.8" -->
   Two sets of gains cost $J = 5$ and $J = 20$. Fitness is $\dfrac{1}{J}$. What is the chance that the first one is picked as a parent?

   <details><summary>Answer</summary>

   **What we know:** $F_1 = \dfrac{1}{5}$, which is 0.2, and $F_2 = \dfrac{1}{20}$, which is 0.05. **What we want:** the chance $= ?$

   $$\begin{aligned}
   \text{chance} &= \dfrac{F_1}{F_1 + F_2} &&\text{put the values in} \\
   \text{chance} &= \dfrac{0.2}{0.2 + 0.05} &&\text{add below} \\
   \text{chance} &= \dfrac{0.2}{0.25} &&\text{divide} \\
   \text{chance} &= \mathbf{0.8}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 3d7bd7ab-a4fc-42b8-bf59-faa5873ec0ae -->

1. <!-- card: id="4ea5a330" --> What is an intelligent controller?

   <details><summary>Answer</summary>

   A controller that uses methods from artificial intelligence, such as fuzzy logic, neural networks and genetic algorithms, when the plant's model is unknown or too hard to use.

   </details>

2. <!-- card: id="3489f6d2" --> Name the three steps of a fuzzy controller.

   <details><summary>Answer</summary>

   Fuzzify, fire the rules, defuzzify.

   </details>

3. <!-- card: id="fa162be1" --> State the weighted average used to defuzzify.

   <details><summary>Answer</summary>

   $u = \dfrac{\sum s_i\,u_i}{\sum s_i}$, where $s_i$ is the strength of a rule and $u_i$ is its setting.

   </details>

4. <!-- card: id="df1b2d07" --> How do Mamdani and Sugeno controllers differ?

   <details><summary>Answer</summary>

   In Mamdani each rule ends in a fuzzy set, and the answer is the centroid. In Sugeno each rule ends in a number (or a simple formula), and the answer is a weighted average.

   </details>

5. <!-- card: id="3059f9ca" --> List the steps of a genetic algorithm.

   <details><summary>Answer</summary>

   Start, test, select, cross over, mutate, repeat.

   </details>

## Practice — independent task
<!-- bite: debab423-b8eb-49ed-aaa1-7e60b82c2d49 -->

Think of something that you control by feel: a shower tap, a generator's choke, the volume of a radio near a sleeping baby.

1. Choose one input, and draw three overlapping sets for it, with real numbers.
2. Write three rules, each with a setting in percent.
3. Work out the output at two inputs that fall on a slope.
4. Change `gas(T)` in `fry.py` to your own rules.

**Done when:** your two answers from paper agree with what your changed function returns, and no input is left without a rule.

## Before moving on
<!-- bite: eea6712e-4c09-4d0a-87a2-d7cee31f9f86 -->

You are done when you can, with the lesson closed:

- [ ] Draw three overlapping sets, and read a membership off a slope.
- [ ] Work out a fuzzy controller's output with one input and with two.
- [ ] Do one step of training for a neuron.
- [ ] Say which of the three methods suits a job, and how you would keep it safe.

Fuzzy rules, a neuron and a PID all end up in the same place: a few lines of code that run again and again. How often must they run, and what can go wrong between two runs? **Next:** [[control-theory/120-digital-control-algorithms|Digital Control Algorithms]], which turns a controller into code.

## Related
<!-- bite: 341d8ca9-1632-4a54-a534-f9eee7000c6c -->

- [[control-theory/115-adaptive-control-mrac-and-self-tuning-regulators|Adaptive Control]]: a controller that keeps learning, but keeps its equation
- [[operations-research/13-heuristics-and-metaheuristics|Heuristics and Metaheuristics]]: genetic algorithms beside the other ways to search
- [[machine-learning/11-other-architectures/03-reinforcement-learning|Reinforcement Learning]]: learning a controller from rewards

## About this lesson
<!-- bite: 18c2d270-ed14-4dd0-9e8c-2f21b6a2e76f -->

- **Not run yet:** `fry.py` hasn't been run, so its output here is what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** fuzzy control (Sugeno and Mamdani), neural control and genetic algorithms, with a short look at neuro-fuzzy systems, expert systems and reinforcement learning. Part of the LAG-SSG 557 (Computer Aided Control Systems Design) outline in the [[unilag-ccmas-systems-engineering/index|CCMAS Systems Engineering]] course guide. The fryer's model is made up, with easy numbers. Every worked number is checked, and every picture drawn, by `scripts/diagrams/intelligent_control.py`.
