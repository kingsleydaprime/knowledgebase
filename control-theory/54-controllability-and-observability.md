---
id: f99e4727-dcd0-4766-8429-72e431bba1c3
---

# Controllability and Observability

Lessons 50 to 52 could solve and convert any model — but before you design feedback in lesson 55, how do you know the inputs can reach everything and the sensors can see everything?

## Before you start
<!-- bite: d1080cff-18c2-49e4-8533-e88f92b97082 -->

You should have read [[control-theory/50-state-space-2|50 — State Space 2: Solution, Eigenvalues and Conversions]], and know what the rank of a matrix is ([[mathematics/04-linear-algebra/index|linear algebra]]).

After this lesson you will be able to:

1. build the controllability and observability matrices and test their rank;
2. give a physical example of an uncontrollable mode and an unobservable one;
3. say why stabilisable and detectable are the conditions that really matter;
4. explain duality, and why only the controllable and observable part shows in a transfer function.

## What controllability and observability are
<!-- bite: e800a7e9-6efe-4190-a1d6-df0e110b04d7 -->

Lesson 36 warned that cancelling an unstable pole hides it without removing it. State space lets us say exactly what "hidden" means, with two questions:

1. **Controllability**: can the inputs drive the state from *any* starting value to *any* other value, in finite time?
2. **Observability**: can you work out the starting state from watching the outputs for a finite time?

Before designing any controller in lesson 55, you check both. If either fails on an unstable part of the system, no controller in the world will save it.

## Think of it like this
<!-- bite: 8a145203-226a-4f68-97d9-2935a4fb0c16 -->

You're steering a shopping trolley with one stuck wheel. You can push it forward and back fine, but however you push, you can't make it go sideways. That direction is **uncontrollable**. Now you're in a car with only a speedometer, no map, no windows. You know exactly how fast you're going, but not *where* you are. Your position is **unobservable**.

**Where the analogy stops working.** In real life you'd notice the stuck wheel. In a big model, an uncontrollable or unobservable direction can be a hidden mix of many states, and only the maths finds it.

## Terms used in controllability and observability
<!-- bite: ed6e0193-05cf-47fb-9557-d5dd614e847f -->

1. **Controllability**: This is whether the inputs can drive the state from any start to any other value in finite time. It is tested by the rank of $\mathcal{C} = [B,\ AB,\ \ldots]$.
2. **Observability**: This is whether the starting state can be worked out from watching the outputs. It is tested by the rank of $\mathcal{O} = [C;\ CA;\ \ldots]$.
3. **Stabilisable**: This is the weaker, practical condition: every unstable mode is controllable. Uncontrollable stable modes die away unaided.
4. **Detectable**: This is the mirror condition for sensors: every unstable mode is observable.
5. **Duality**: This is the mirror pairing of control and estimation. $(A, B)$ controllable if and only if $(A^T, B^T)$ observable.
6. **PBH test**: This is also known as the **Popov–Belevitch–Hautus test**. It checks the rank of $[sI - A,\ B]$ at each eigenvalue $s$ and names the offending mode.
## The controllability test
<!-- bite: 63cb22f0-e99c-4505-a654-dcac604309b7 -->

Build the **controllability matrix** from $A$ and $B$:

$$\mathcal{C} = \begin{bmatrix} B & AB & A^2B & \cdots & A^{n-1}B \end{bmatrix}$$

The system is **controllable exactly when $\mathcal{C}$ has rank $n$** (as many independent columns as there are states).

Why that matrix: $B$ is where the input pushes directly. $AB$ is where that push has spread to an instant later, $A^2B$ the instant after that. Together the columns cover everything the input can ever reach. Full rank means it reaches every direction. (The list stops at $A^{n-1}$ because higher powers add nothing new.)

## Seeing the push spread
<!-- bite: 57a993cb-20e8-49af-9f1e-89d466ac7578 -->

![The suspension at rest hit by a 100 N s blow. Blue arrow B: the blow lands on the speed only, straight up to 0.4 m/s. Orange arrow AB: an instant later the speed has started moving the position, and is itself falling. The purple path is the motion that follows, reaching 2.73 cm.](images/sweep-push-spread.svg)

The suspension at rest, hit with a short blow of 100 N s. At first, the blow only changes the speed: the blue arrow goes straight up, in the direction of $B = [0,\ 0.004]^T$, and position hasn't moved yet. An instant later the speed has started to change the position, and the damper has started to slow it down. That new direction is the orange arrow, $AB = [0.004,\ -0.032]^T$.

$B$ and $AB$ point different ways, so between them they cover the whole plane. That is what full rank means. The purple path is the motion that follows: out to 2.73 cm, then back to rest.

## Controllability on the suspension
<!-- bite: 6f7db6ce-06ed-4fb3-9e55-f850e631817b -->

With $A = \begin{bmatrix}0 & 1 \\ -64 & -8\end{bmatrix}$ and $B = \begin{bmatrix}0 \\ 0.004\end{bmatrix}$:

$$AB = \begin{bmatrix}0.004 \\ -0.032\end{bmatrix}, \qquad \mathcal{C} = \begin{bmatrix}0 & 0.004 \\ 0.004 & -0.032\end{bmatrix}$$

Its determinant is $-0.000016 \ne 0$, so rank 2: controllable. The force pushes the speed directly, and the speed then moves the position, so between them every direction is reached.

## Seeing the rank
<!-- bite: ef7edcd0-a62d-4565-be5c-ed93931ade0d -->

![Left: the suspension's columns B = [0, 4] and AB = [4, -32], in thousandths, point different ways and enclose a parallelogram of area 16 (thousandths squared), the size of the determinant: rank 2. Right: A = diag(-1, -3) with B = [1, 0]; B and AB = [-1, 0] lie on one line, area zero, rank 1, and the second state is never reached](images/sweep-ctrb-columns.svg)

The determinant is the area between the two columns. On the left are the suspension's columns, drawn in thousandths. They point in different directions and enclose a real area, $0.000016$, so the rank is 2.

On the right is a system that fails: $A = \begin{bmatrix}-1 & 0 \\ 0 & -3\end{bmatrix}$ with $B = [1,\ 0]^T$. Here $AB = [-1,\ 0]^T$ lies on the same line as $B$. The area is zero and the rank is 1. However long you push, nothing ever moves $x_2$.

## When controllability fails
<!-- bite: 5bd28e1b-b1bc-4d48-9ad6-a6effc462f4a -->

An uncontrollable system has a direction you can't influence whatever the actuators do:

1. A satellite whose thruster points straight through its centre of mass can't produce any spin.
2. A symmetric two-mass system pushed exactly at its centre can't excite the mode where the masses move in opposite directions.
3. A drone with three rotors has more ways to move than inputs to move them.

Remember this one: **if an uncontrollable mode is unstable, the system cannot be stabilised, by any controller.** That's the strongest negative result in the subject, so check it first.

The weaker condition that's actually needed is **stabilisable**: every *unstable* mode is controllable. Uncontrollable stable modes are usually fine: they die away by themselves.

## A test that tells you how controllable
<!-- bite: e25adbfb-38aa-4255-92ea-3d2660ec0aea -->

The rank test is fragile in numbers: "rank 3 with one tiny number" versus "rank 4" is a judgement call. Two better habits:

1. **Look at the smallest singular value of $\mathcal{C}$**, not just the rank. It says *how* controllable a direction is. A direction that's only barely controllable needs enormous effort to move.
2. **Use the PBH test**: the system is controllable exactly when $\text{rank}\begin{bmatrix} sI - A & B\end{bmatrix} = n$ at every eigenvalue $s$ of $A$. It's more reliable, and it tells you *which* mode is the problem.

## Observability
<!-- bite: 1bc0f68b-c25d-42f1-85d8-89637fa6946b -->

The mirror question. Build the **observability matrix** from $A$ and $C$:

$$\mathcal{O} = \begin{bmatrix} C \\ CA \\ CA^2 \\ \vdots \\ CA^{n-1} \end{bmatrix}$$

The system is **observable exactly when $\mathcal{O}$ has rank $n$**. $C$ is what you see directly, $CA$ what you see of the state's motion, and so on. Full rank means nothing is hidden.

**Detectable** is the weaker condition that matters: every *unstable* mode is observable. An unobservable stable mode decays harmlessly. **An unobservable unstable mode grows with no sign at the output** until something breaks. That's the formal version of lesson 36's warning: cancelling an unstable pole with a controller zero makes it unobservable.

## Seeing a sensor tell starts apart
<!-- bite: 973c7d1e-68be-4ff9-8c7e-246421dbfc34 -->

![The suspension measured by position only, C = [1 0]. Two starts at the same position, -5 cm, with speeds 0 and 0.3 m/s. At t = 0 the sensor reads the same for both, but the readings separate at once, 1.85 cm apart by 0.1 s, because speed shows up as the slope of position, the row CA = [0 1]](images/sweep-observe-pos.svg)

The suspension with only a position sensor, $C = [1\ \ 0]$. Two starts with the same position, $-5$ cm, but different speeds. At $t = 0$ the sensor reads the same for both. Within 0.1 s the readings are 1.85 cm apart.

The second row explains it. $CA = [0\ \ 1]$ says the slope of the position reading is the speed. So watching the reading for even a moment reveals the speed as well. $\mathcal{O} = \begin{bmatrix}C \\ CA\end{bmatrix}$ is the identity, rank 2: nothing is hidden.

## Observability on the car
<!-- bite: 121a9193-fac1-4e4b-81c6-58384b34562a -->

Give the car two states, position $p$ and speed $v$: $\dot{p} = v$ and $\dot{v} = -0.05v + 0.001u$. Its only sensor is the speedometer, so $C = \begin{bmatrix}0 & 1\end{bmatrix}$.

$$A = \begin{bmatrix}0 & 1 \\ 0 & -0.05\end{bmatrix}, \quad CA = \begin{bmatrix}0 & -0.05\end{bmatrix}, \quad \mathcal{O} = \begin{bmatrix}0 & 1 \\ 0 & -0.05\end{bmatrix}$$

The first column is all zeros: rank 1, not observable. Predict before reading: which state is hidden? Position. Start the car 10 km further down the road and every speedometer reading is identical, so no amount of watching tells you where you are. Swap the sensor for a GPS, $C = \begin{bmatrix}1 & 0\end{bmatrix}$, and $\mathcal{O}$ becomes the identity: observable.

## Seeing position stay hidden
<!-- bite: 6f645c0d-9a30-44e2-83fc-8671d89d662c -->

![Two cars with only a speedometer. Car A starts at 0 and car B 10 km further on, both at 20 m/s, with the same pushes: 1500 N for 100 s, then 1000 N. Left: their speeds are identical at every instant. Right: their positions stay exactly 10 km apart for ever.](images/sweep-car-unobservable.svg)

Here is the 10 km thought experiment, simulated. Both cars get the same pushes: 1500 N for 100 s, then 1000 N. On the left, the speedometers trace one line, with no difference at any instant. On the right are the positions, which you can't see, staying exactly 10 km apart the whole time.

No reading ever tells the two cars apart. That is an unobservable state.

## Duality
<!-- bite: 13463ba3-1605-44aa-8468-eff25baed4e8 -->

The two tests are mirror images:

$$(A, B) \text{ controllable} \iff (A^T, B^T) \text{ observable}$$

Every controllability result has an observability twin. It's no coincidence: lesson 56 designs an observer by running the controller design on the transposed system, so learning one gives you the other free.

| Control | Estimation |
| --- | --- |
| Controllability | Observability |
| $\mathcal{C} = [B, AB, \ldots]$ | $\mathcal{O} = [C; CA; \ldots]$ |
| State-feedback gain $K$ | Observer gain $L$ |
| LQR | Kalman filter |
| Stabilisable | Detectable |

## Seeing duality
<!-- bite: 8be85afb-dd3d-4cdc-ab64-9794771609f4 -->

![Top: a system with input through B, the state moved by A, read through C. Bottom: its dual, the same loop with every block transposed and B and C swapped, input through C transposed, state moved by A transposed, read through B transposed. The controllability matrix of the top is the transpose of the observability matrix of the bottom.](images/sweep-duality.svg)

The dual is the same loop with the blocks swapped round: where the system has $B$ at the input and $C$ at the output, the dual has $C^T$ at the input, $B^T$ at the output, and $A^T$ in the loop.

Asking "is the top one controllable?" and asking "is the bottom one observable?" build the same matrix, one the transpose of the other. A matrix and its transpose always have the same rank, so the two questions always get the same answer.

## Minimal realisation
<!-- bite: 6926326c-8e44-462d-b035-5dd8ab2fea40 -->

A state-space model is **minimal** when it's both controllable and observable. Every model's states split into four groups, an idea called Kalman's decomposition:

| | Observable | Unobservable |
| --- | --- | --- |
| **Controllable** | the transfer function sees this | can drive it, can't see it |
| **Uncontrollable** | can see it, can't drive it | completely invisible |

**Only the top-left group appears in the transfer function.** The other three are real dynamics a classical model is blind to. Convert a non-minimal model to a transfer function and they vanish silently, while still existing in the hardware. That's the clearest single argument for state space.

## Worked example 1: controllability of a companion system
<!-- bite: 331f4ac8-062c-4191-ba44-0869927ff182 -->

**Formula.** $\mathcal{C} = [B,\ AB]$ for two states; controllable exactly when $\mathcal{C}$ has rank 2.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$.

**Want:** $AB$, the determinant of $\mathcal{C}$, and the verdict $= ?$

## Worked example 1 continued: controllability of a companion system
<!-- bite: 3e9e2518-a4f1-4c35-897c-94d2563b58e1 -->

**Put in the values:** $AB = \begin{bmatrix}1 \\ -3\end{bmatrix}$, so $\mathcal{C} = \begin{bmatrix}0 & 1 \\ 1 & -3\end{bmatrix}$ with determinant $0 \times (-3) - 1 \times 1 = \mathbf{-1} \ne 0$. Rank 2: **controllable**. The input enters the second state directly and reaches the first through the coupling, one step later.

![Controllability columns for a companion system: B points straight up to (0, 1) in blue and AB points to (1, minus 3) in orange, different directions enclosing a real area so the rank is 2.](images/ct-w32-38-ctr-reach.svg)

## Worked example 2: an unstable mode the input cannot reach
<!-- bite: 04bb7499-3fe6-4459-9845-ae7dce83a838 -->

**Formula.** Same test: $\mathcal{C} = [B,\ AB]$, rank compared with 2.

**Knowns:** $A = \begin{bmatrix}-1 & 0 \\ 0 & 3\end{bmatrix}$, $B = \begin{bmatrix}1 \\ 0\end{bmatrix}$.

**Want:** the rank, which state is unreachable, and whether the system is stabilisable $= ?$

## Worked example 2 continued: an unstable mode the input cannot reach
<!-- bite: 2fc70016-2ef1-4e9b-9b95-63b5a7722460 -->

**Put in the values:** $AB = \begin{bmatrix}-1 \\ 0\end{bmatrix}$, a multiple of $B$, so $\mathcal{C}$ has rank $\mathbf{1}$. The second state, with eigenvalue $\mathbf{+3}$, receives no input at all. Because that unreachable mode is **unstable**, the system is **not stabilisable**: no controller can save it.

![Columns B and AB for a diagonal system with B along the first axis: both vectors lie on one horizontal line in opposite directions, area zero, rank 1, and the second state at pole plus 3 is never reached.](images/ct-w32-38-unreachable.svg)

## Worked example 3: observability from speed alone
<!-- bite: 7c83e620-8c82-4b78-b634-18d0fdfca9c3 -->

**Formula.** $\mathcal{O} = \begin{bmatrix}C \\ CA\end{bmatrix}$ for two states; observable exactly when $\mathcal{O}$ has rank 2.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$, $C = \begin{bmatrix}0 & 1\end{bmatrix}$ (only the second state is measured).

**Want:** $CA$, the determinant of $\mathcal{O}$, and the verdict $= ?$

## Worked example 3 continued: observability from speed alone
<!-- bite: 6e7d9e1e-fe4b-4b5d-a1b0-443ddaa348a1 -->

**Put in the values:** $CA = \begin{bmatrix}-6 & -5\end{bmatrix}$, so $\mathcal{O} = \begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$ with determinant $6 \ne 0$. Rank 2: **observable**. The measured state's slope contains the hidden state ($-6x_1$), so watching the measurement move reveals the state you cannot see directly.

![Measured speed traces for two starts with the same initial speed but positions 0 and 2: the speeds separate at once because position appears in the slope, reaching about minus 1.9 for the second start near 0.7 seconds.](images/ct-w32-38-observable-speed.svg)

## Worked example 4: an unstable mode the sensor cannot see
<!-- bite: 5c537e57-363f-4517-897b-b651e91cf940 -->

**Formula.** Same observability test, plus the detectable check: every unstable mode must be observable.

**Knowns:** $A = \begin{bmatrix}2 & 0 \\ 0 & -1\end{bmatrix}$, $C = \begin{bmatrix}0 & 1\end{bmatrix}$.

**Want:** the rank of $\mathcal{O}$, and whether the system is detectable $= ?$

## Worked example 4 continued: an unstable mode the sensor cannot see
<!-- bite: b65f3d5a-a7ee-4c6a-be8a-dd26068d579a -->

**Put in the values:** $CA = \begin{bmatrix}0 & -1\end{bmatrix}$, so $\mathcal{O} = \begin{bmatrix}0 & 1 \\ 0 & -1\end{bmatrix}$ has rank $\mathbf{1}$. The first state (eigenvalue $\mathbf{+2}$) never appears in the measurement, so the system is **not detectable**: the unseen state grows as $e^{2t}$ while the output calmly decays.

![Measured state x2 decaying as e to minus t in blue while the unseen state x1 grows as e to 2t in red reaching about 7.4 at 1 second, with no sign of it in the measurement.](images/ct-w32-38-unobservable-unstable.svg)

## Common pitfalls
<!-- bite: fb234bb5-9a1f-4ac4-ae4e-03118e9c2740 -->

1. **Trusting the rank alone.** Check how small the smallest singular value is.
2. **Demanding full controllability.** Stabilisable (all unstable modes controllable) is what you need.
3. **Assuming a sensor reveals everything it's connected to.** The car's speed doesn't depend on where the car is, so a speedometer never reveals position.
4. **Forgetting that cancellation makes a mode unobservable.** The output looks perfect; the state doesn't.

5. **Checking rank without scaling.** Columns of wildly different sizes make a determinant meaningless as a closeness measure; look at the smallest singular value.
6. **Confusing controllable with stabilisable at design time.** Worked example 2 fails stabilisability itself — that, not full controllability, is the fatal verdict.
## Limits: rank tests
<!-- bite: 347096ea-bcd3-4442-a1a4-3aa4714c19c5 -->

- **Rank is exact arithmetic on an approximate model.** Near-dependent columns turn on modelling error; treat borderline ranks as warnings, not verdicts.
- **The tests say nothing about effort.** A controllable direction reachable only with enormous inputs is controllable on paper and useless in hardware.
- **Stabilisability and detectability are the usable conditions.** Demanding full controllability and observability rejects many fine designs.
- **PBH locates the problem mode**; the rank test alone only reports that one exists.

## Check your understanding
<!-- bite: ad6dceba-5bf1-4544-9c53-3f5a922b8626 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9b4e0d27" -->
   $A = \begin{bmatrix}-1 & 0 \\ 0 & 2\end{bmatrix}$ and $B = \begin{bmatrix}1 \\ 0\end{bmatrix}$. What can you conclude?

   - [ ] Controllable, so it can be stabilised
   - [x] Not stabilisable: the unstable mode at 2 can't be reached by the input
   - [ ] Not controllable, but stabilisable
   - [ ] Unobservable

   <details><summary>Answer</summary>

   $\mathcal{C} = [B, AB] = \begin{bmatrix}1 & -1 \\ 0 & 0\end{bmatrix}$, rank 1. The second state (eigenvalue 2, unstable) gets no input at all, so no controller can stabilise it.

   </details>

2. <!-- q: exact id="4e1a8c53" answer="2" -->
   $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$ and $C = \begin{bmatrix}1 & 0\end{bmatrix}$. What is the rank of the observability matrix?

   <details><summary>Answer</summary>

   $\mathcal{O} = \begin{bmatrix}1 & 0 \\ 0 & 1\end{bmatrix}$, rank 2: observable.

   </details>

3. <!-- q: mcq id="c3f7a291" -->
   Which pair of conditions is enough for a stabilising controller and observer to exist?

   - [ ] Controllable and observable, nothing weaker
   - [x] Stabilisable and detectable
   - [ ] Detectable only
   - [ ] Stable open loop

   <details><summary>Answer</summary>

   Stabilisable and detectable: every unstable mode can be both moved and seen. Stable modes that can't be moved or seen die away by themselves.

   </details>

4. <!-- q: gap id="e0d65b8f" answers="observable;transposed|transpose" -->
   $(A, B)$ is controllable exactly when $(A^T, B^T)$ is ___. This is duality, and it lets you design an observer by running a controller design on the ___ system.

   <details><summary>Answer</summary>

   Observable; transposed.

   </details>

5. <!-- q: open id="76d2c0a4" -->
   A model's transfer function looks stable, but the real machine drifts away and eventually hits a limit. Using Kalman's decomposition, explain how that can happen.

   <details><summary>Answer</summary>

   The transfer function only shows the part that is both controllable and observable. An unstable mode that is uncontrollable or unobservable (for example after a pole–zero cancellation) is missing from it, but still exists in the machine, so it grows while the transfer function says nothing.

   </details>

## Check your understanding: worked problems
<!-- bite: 4757deaf-eaff-4855-bf87-7900d6161bd2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="211e2f29" answer="1" -->
   $A = \begin{bmatrix}-2 & 0 \\ 0 & -4\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$. What is the rank of the controllability matrix?

   <details><summary>Answer</summary>

   $\mathcal{C} = [B,\ AB] = \begin{bmatrix}0 & 0 \\ 1 & -4\end{bmatrix}$: rank $\mathbf{1}$. The first state (stable, pole $-2$) is unreachable, so the system is stabilisable but not controllable.

   </details>

2. <!-- q: exact id="f72ba5ef" answer="1" -->
   $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, $C = \begin{bmatrix}1 & 0\end{bmatrix}$. What is the determinant of the observability matrix?

   <details><summary>Answer</summary>

   $\mathcal{O} = \begin{bmatrix}1 & 0 \\ 0 & 1\end{bmatrix}$, determinant $\mathbf{1}$.

   </details>

3. <!-- q: mcq id="e19f622c" -->
   A system is stabilisable but not controllable. What does that mean?

   - [x] Every unstable mode is reachable, some stable mode is not
   - [ ] It cannot be stabilised by any controller
   - [ ] No observer can be built
   - [ ] The transfer function is unstable

   <details><summary>Answer</summary>

   Stabilisable means exactly that the unstable modes are controllable; uncontrollable stable modes decay by themselves.

   </details>

4. <!-- q: exact id="a5d88490" answer="-5" -->
   For $A = \begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$ and $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$, what is the second entry of $AB$?

   <details><summary>Answer</summary>

   $AB = \begin{bmatrix}1 \\ -5\end{bmatrix}$: the second entry is $\mathbf{-5}$.

   </details>

5. <!-- q: sketch id="87f92d47" -->
   Draw the controllability columns $B$ and $AB$ for $A$ with rows 0 1 and -6 -5, $B = [0,\ 1]^T$, and say whether the system is controllable.

   <details><summary>Answer</summary>

   ![Sketch answer: B points straight up to (0, 1) in blue and AB points to (1, minus 5) in orange, different directions so the rank is 2 and the system is controllable.](images/ct-w32-38-sketch-answer.svg)

   What to check:
   - $B = [0,\ 1]^T$ and $AB = [1,\ -5]^T$ are not multiples of each other.
   - The determinant is $0 \times (-5) - 1 \times 1 = -1 \ne 0$.
   - Different directions mean rank 2: controllable.

   </details>


## Before moving on
<!-- bite: 9c35d29c-adc5-4845-b005-95c8e33adf4b -->

You can test controllability and observability and say why the stabilisable and detectable versions matter. **Next:** [[control-theory/55-pole-placement|55 — Pole Placement]], which uses controllability to put every closed-loop pole exactly where you choose.

## Related
<!-- bite: ffc9df88-69ab-4665-8b2e-e10fd035c06e -->

- Previous: [[control-theory/53-analogue-computer-simulation|53 — Analogue Computer Simulation]] — watching the state move before asking who can move it.
- [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]]: the cancellation warning.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 67ab0b24-313a-4c24-876a-8515294a1d85 -->

**Level:** Advanced. **Covers:** the controllability and observability tests, stabilisable and detectable, the PBH test, duality, and minimal realisations, worked on the suspension and the car.

**Where it sits:** lesson 54 of 88, the first of two on what state feedback can do.

**Source:** `[reference]`, assembled from standard control texts. Matrices checked in `scripts/diagrams/control_theory.py`.
