---
id: 1c975e42-a461-4bc8-85ce-d9596af388a4
---

# Modelling 1: From Physics to Transfer Functions

**A transfer function is a short formula that says how a system's output follows its input, built from the physics of the system.**

## Before you start
<!-- bite: e5ede509-7bf8-4b9a-b8e0-dc2cf127b654 -->

You should have read [[control-theory/02-what-control-theory-is-2|02 — What Control Theory Is 2: Costs, Feedforward and Requirements]], and be able to differentiate simple functions like $e^{-at}$ ([[mathematics/06-calculus/02-calculus-1/01-preview/01-preview|calculus]]). Complex numbers such as $-1 + 2j$ appear near the end.

After this lesson you will be able to:

1. write the differential equation for a simple plant from a force or voltage balance;
2. turn it into a transfer function with the Laplace transform;
3. find its poles and zeros, and say what each one does to the response;
4. spot a right-half-plane zero and predict that the response starts the wrong way.

## What a model is
<!-- bite: ed34020a-a000-4660-82df-e0ad726e773b -->

In [[control-theory/01-what-control-theory-is-1|lesson 01]] we worked out the car's steady speeds by balancing forces. That told us where the car ends up, but not how it gets there: how fast it speeds up, whether it overshoots. For that we need a **model**: an equation that describes how the system changes over time.

Every model starts with a balance law. For the car it is Newton's second law: mass times acceleration equals the net force. The engine pushes with force $u$, drag pushes back with $b$ times the speed $v$, so

$$m\dot{v} = u - bv \qquad\text{or}\qquad m\dot{v} + bv = u$$

The dot means "rate of change with time", so $\dot{v}$ is the acceleration. With $m = 1000$ kg and $b = 50$ N per m/s, this one line describes everything the car's speed can do. It is a **differential equation**: it links a quantity to its own rate of change.

## Seeing the car's equation
<!-- bite: bbb62afe-619d-4dc7-be0d-1dd9f0cda5e7 -->

![Left: the car with the engine push u = 1000 N forward and the drag b v backward, so m v-dot = u minus b v. Right: the speed from rest, starting at a slope of u/m = 1 m/s² and levelling off at u/b = 20 m/s; 12.64 m/s at 20 s.](images/sweep-car-model.svg)

Left: the two forces on the car. The engine pushes forward with $u = 1000$ N, drag pushes back with $bv$, and the difference is what speeds the mass up: $m\dot{v} = u - bv$.

Right: what that one line does, starting from rest. At first the car is slow, so drag is tiny and it speeds up at $u/m = 1$ m/s² (the orange line). As it gets faster, drag grows, the push left over shrinks, and the curve bends over. It levels off at $u/b = 20$ m/s, where drag has grown to equal the push. At 20 s it is doing 12.64 m/s.

## Think of it like this
<!-- bite: 86cdc388-0e7b-4823-b8c4-56ae2bf9fd79 -->

Think of a transfer function as a machine's ID card. You hand the machine something (a push), it hands you something back (a speed), and the card says exactly how one turns into the other: how much, how fast, and whether it wobbles on the way.

**Where the analogy stops working.** A real ID card is the same however you use it. A transfer function only describes the machine for small pushes around one way of running, and only if the machine is linear. Push hard enough to hit a limit, and the card is wrong.

## The same equation in different clothes
<!-- bite: c93d6015-4083-4e26-be69-afe2278001e0 -->

Two more plants you'll meet everywhere. A **mass on a spring with a damper**, like a car's suspension, with mass $m$, damping $c$, stiffness $k$ and force $F$:

$$m\ddot{x} + c\dot{x} + kx = F(t)$$

An **electric circuit** with a resistor, inductor and capacitor (an RLC circuit), where $v_C$ is the capacitor voltage:

$$LC\ddot{v}_C + RC\dot{v}_C + v_C = v_{in}(t)$$

Look closely: these are the same equation. Mass matches inductance, damping matches resistance, the spring matches one over capacitance. That's why control theory works across fields: the maths doesn't know whether it's describing a suspension or a filter. → [[hardware/01-electricity|Hardware: Electricity]]

## Seeing the two equations behave the same
<!-- bite: 1db7c97c-db96-4bdb-b8ff-1a3c6549728f -->

![Left: a mass m = 1 on a spring k = 4 and damper c = 1, pushed by F. Right: an RLC circuit with R = 1, L = 1, C = 0.25. Mass matches inductance, damping matches resistance, the spring matches 1/C. Below: a 4 N push and a 1 V step give one and the same curve, peaking at 1.44 at 1.62 s and settling at 1.](images/sweep-analogy.svg)

Give the suspension $m = 1$ kg, $c = 1$ N·s/m and $k = 4$ N/m, and the circuit $L = 1$ H, $R = 1$ Ω and $C = 0.25$ F. The colours show the matches: mass with inductance (blue), damping with resistance (orange), and the spring with $1/C$ (green: $1/0.25 = 4$, the same as $k$).

Now push the mass with a steady 4 N, and switch the circuit onto 1 V. The two responses are one curve: up to 1.44 at 1.62 s, then wobbling down to 1. Same equation, same numbers, same motion. [[control-theory/05-modelling-3|Lesson 05]] finds this circuit's transfer function, $4/(s^2 + s + 4)$.

## Why Laplace
<!-- bite: 16045761-4e09-47bf-aae5-f7593c807388 -->

Differential equations are awkward to combine. A controller feeding a plant feeding a sensor is three equations, and joining them means messy substitution.

The **Laplace transform** fixes this. It changes a function of time $f(t)$ into a function $F(s)$ of a new variable $s$, and the key property, in words first, is: **with everything starting from rest, taking a derivative becomes multiplying by $s$.**

$$\mathcal{L}\{f(t)\} = F(s) = \int_0^\infty f(t)e^{-st}\,dt, \qquad \mathcal{L}\{\dot{f}\} = sF(s) - f(0)$$

So a differential equation becomes an ordinary algebra equation, and chaining systems together becomes multiplying. That is the whole payoff.

## Seeing what Laplace does
<!-- bite: 50f31ebd-018e-449a-b8bc-f585162822f7 -->

![The car equation in two worlds. In the time world, m v-dot + b v = u is a differential equation. Laplace swaps v-dot for s V, starting from rest, giving m s V + b V = U, which is algebra. Factor out V to get (m s + b) V = U, then divide to get G(s) = V/U = 1/(m s + b) = 1/(1000 s + 50) = 0.02/(20 s + 1).](images/sweep-laplace-map.svg)

Read it left to right, then down. On the left, in the time world, the car's equation has a derivative in it. The arrow is the Laplace transform: starting from rest, $\dot{v}$ becomes $sV$, and the equation turns into algebra. From there it's two ordinary steps, factor out $V$ and divide by $U$, and out comes the transfer function $G(s) = 1/(ms + b)$. You'll build it again, slowly, in "The transfer function of the car" below.

## The transforms worth knowing
<!-- bite: 1a9cd337-db5f-439d-b6ac-08b4c9e0c6f8 -->

You'll use these few again and again, so this table is one to memorise:

| $f(t)$ | $F(s)$ |
| --- | --- |
| impulse $\delta(t)$ | $1$ |
| step (1 for $t \ge 0$) | $1/s$ |
| ramp $t$ | $1/s^2$ |
| $e^{-at}$ | $1/(s+a)$ |
| $\sin\omega t$ | $\omega/(s^2+\omega^2)$ |
| $f(t-T)$, a delay | $e^{-sT}F(s)$ |

Look at the last row. A pure time delay becomes $e^{-sT}$, which is not a ratio of polynomials like everything else, and [[control-theory/21-time-response-3|lesson 21]] shows why that makes delay so dangerous.

## Terms used in transfer functions
<!-- bite: 38e876a5-4cf9-4d51-af4d-e54c8e523c70 -->

1. **LTI system**: The letters stand for linear time-invariant. It is a system where doubling the input doubles the output, and where the rules don't change over time. Transfer functions only exist for these.
2. **Transfer function**: This is the Laplace transform of the output divided by that of the input, with everything starting from rest. It is written $G(s)$.
3. **Pole**: This is a value of $s$ that makes the transfer function's denominator zero. Each one is a natural way the system can move on its own.
4. **Zero**: This is a value of $s$ that makes the numerator zero. Zeros shape how the response starts, but not whether it settles.
5. **DC gain**: This is $G(0)$, how much the output changes per unit of input once everything has settled.

## The transfer function of the car
<!-- bite: 04a76a02-2f95-4a44-beda-b0e89ce011e3 -->

Take the car's equation $m\dot{v} + bv = u$ and transform it, starting from rest. The derivative becomes $s$:

$$msV(s) + bV(s) = U(s)$$

Now divide the output by the input:

$$G(s) = \frac{V(s)}{U(s)} = \frac{1}{ms + b} = \frac{1}{1000s + 50} = \frac{0.02}{20s + 1}$$

Read it off: the DC gain is $G(0) = 0.02$ m/s per newton, so 1000 N gives 20 m/s, matching [[control-theory/01-what-control-theory-is-1|lesson 01]]. The denominator is zero at $s = -0.05$, so the car has one pole at $-0.05$.

In general a transfer function is a ratio of polynomials, and factoring it shows the poles $p_i$ and zeros $z_i$:

$$G(s) = K\frac{(s - z_1)(s - z_2)\cdots}{(s - p_1)(s - p_2)\cdots}$$

## Check your understanding
<!-- bite: b5cf755c-f720-41d0-8a04-ba6c450afddb -->

Try each one before you open the answer.

1. <!-- q: exact id="b19e7a43" answer="0.75" accept="3/4" -->
   What is the DC gain of $G(s) = 3/(s + 4)$?

   <details><summary>Answer</summary>

   $G(0) = 3/4 = 0.75$. A step of 1 settles at 0.75.

   </details>

2. <!-- q: mcq id="20c8f6b9" -->
   A tank's level $h$ obeys $2\dot{h} + 10h = q$, where $q$ is the inflow. What is the transfer function $H(s)/Q(s)$?

   - [ ] $2s + 10$
   - [x] $1/(2s + 10)$
   - [ ] $10/(2s + 1)$
   - [ ] $1/(10s + 2)$

   <details><summary>Answer</summary>

   Transform: $2sH + 10H = Q$, so $H/Q = 1/(2s + 10)$, the same as $0.5/(s+5)$ or $0.1/(0.2s + 1)$.

   </details>

## Check your understanding: worked problems
<!-- bite: 94f9f08c-527d-4b47-ac9f-375f1e78f4ad -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="98a01f80" answer="2" sigfigs="2" -->
   What is the DC gain of $G(s) = 8/(2s + 4)$?

   <details><summary>Answer</summary>

   $G(0) = 8/4 = \mathbf{2.0}$. A unit step settles at 2.

   </details>

## Before moving on
<!-- bite: 678a2233-1b83-4624-aa59-ef1b41ad3bea -->

You can turn a physical balance into a transfer function and read its DC gain. **Next:** [[control-theory/04-modelling-2|04 — Modelling 2: Poles and Zeros]], because the roots of that transfer function, its poles and zeros, decide whether the system settles, rings or runs away.

## Related
<!-- bite: 3b273321-c796-447e-b244-b1c9c9adc9ee -->

- Previous: [[control-theory/02-what-control-theory-is-2|02 — What Control Theory Is 2: Costs, Feedforward and Requirements]] — the promises a loop must keep, which these models will be judged against.
- [[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]]: what these poles produce over time.
- [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]]: the other way to write a model.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 23a4a354-3c98-43f5-bc92-822779b171ca -->

**Level:** Intermediate. **Covers:** Turning physics into a differential equation, then into a transfer function you can read the DC gain from.

**Where it sits:** lesson 3 of 122, part 1 of 10 on modelling.

**Source:** `[reference]`, assembled from standard control texts. Original diagrams and numbers from `scripts/diagrams/control_theory.py`; new worked-example pictures from `scripts/diagrams/control_sweep.py`, which asserts their numbers.
