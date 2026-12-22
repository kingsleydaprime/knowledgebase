---
id: a38b93ea-02c0-4cf3-869d-23776be50937
---

# Controllability and Observability 2: Controllability and Observability, Worked

**Controllability asks whether the input can move every state; observability asks whether the output can reveal every state.**

## Before you start
<!-- bite: fc65fa83-d3e7-4263-80d1-e0ccb31158a7 -->

You should have read [[control-theory/62-controllability-and-observability-1|62 — Controllability and Observability 1: The Rank Tests]], which covered whether the inputs can steer, and the sensors see, every part of a system, tested by rank. This lesson carries straight on from it.

## What controllability and observability are
<!-- bite: 815d2378-6e9d-426f-b26d-166bc865f49b -->

Controllability and Observability 1 gave you both rank tests and duality. What do they catch when a model hides an unstable mode?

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
<!-- bite: 139e03f8-de23-4f59-aa1b-18fa730e772c -->

You can test controllability and observability and say why the stabilisable and detectable versions matter. **Next:** [[control-theory/64-pole-placement-1|64 — Pole Placement 1: State Feedback and Choosing Poles]], which uses controllability to put every closed-loop pole exactly where you choose.

## Related
<!-- bite: 96883b31-a7da-43a7-a078-4e6de438a2da -->

- Previous: [[control-theory/62-controllability-and-observability-1|62 — Controllability and Observability 1: The Rank Tests]] — whether the inputs can steer, and the sensors see, every part of a system, tested by rank.
- [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]]: the cancellation warning.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: de4880c8-8c9d-41fe-8a02-8e87e2970917 -->

**Level:** Advanced. **Covers:** Both tests worked on fresh models, including an unstable mode the input can't reach and one the sensor can't see.

**Where it sits:** lesson 63 of 122, part 2 of 2 on controllability and observability, the first of two on what state feedback can do.

**Source:** `[reference]`, assembled from standard control texts. Matrices checked in `scripts/diagrams/control_theory.py`.
