---
id: 7da6bce3-bf66-4343-b31a-f7cc61c9feec
---

# Simulating Continuous Systems

**Simulating a continuous system means integrating its state equation forward in small steps from an initial condition, because its state changes at every instant.**

## Before you start
<!-- bite: 4a764ff6-01fc-4489-b9ff-1963bcd02769 -->

You should have read [[systems-simulation/05-modelling-2|05 — Modelling 2]] for the RC state equation stepped here, and note the mathematics ODE lessons are still planned: [[mathematics/06-calculus/05-ode/01-what-differential-equations-are|What Differential Equations Are]] is a stub, so this lesson recaps the one first‑order equation it needs rather than depending on it.

After this lesson you will be able to:

1. write a first‑order state equation and its initial condition;
2. hand‑step it with Euler's method and with RK4, showing every slope;
3. explain step‑size stability, and why a bigger step can diverge instead of merely erring.

## What simulating a continuous system is
<!-- bite: e6a396fa-7262-4254-b137-dd4d33794edc -->

[[systems-simulation/11-discrete-event-simulation|Lesson 11]] to [[systems-simulation/46-proof-animation|lesson 46]] jumped from event to event. But what happens when nothing jumps? A **continuous system** ([[systems-simulation/03-systems-and-their-components|lesson 03]]) changes smoothly: a tank level, an RC voltage, a temperature. Its model is a **state equation** $dy/dt = f(y, t)$ with an initial condition $y(0)$, and there is no event list to jump along. Two hand methods dominate the exam‑able arithmetic: **Euler's method**, slope at the step's start times the step, and **RK4**, averaging four slopes sampled across the step. This lesson hand‑steps [[systems-simulation/05-modelling-2|lesson 05]]'s RC filter both ways with every number asserted by the diagram script, runs the identical stepping in Python and reproduces its output verbatim, and shows the step‑size failure mode that makes continuous languages ([[systems-simulation/48-continuous-system-simulation-languages|lesson 48]]) earn their fixed‑step care. No continuous‑simulation software is installed or run in this vault; the Python check below is the runnable evidence, labelled as such.

## Think of it like this
<!-- bite: 77babd28-cc5a-49d4-bd58-e70d5f2fa236 -->

Think of walking a curving hill path by compass bearings. Euler takes one bearing from where you stand, walks a full stride in that direction, and only then re‑aims — on a sharp curve each stride overshoots downhill of the path. RK4 is the careful walker: bearing at your feet, a trial bearing halfway, another halfway from there, and one from the trial endpoint, averaging all four before committing to the stride.

Integration is that walk along the state curve $y(t)$. **Where the analogy stops working.** A walker chooses stride length by feel, while a too‑large integration step on a decaying state does not merely wander off path — worked example 3 shows it oscillating with growing size, a failure no amount of careful walking at that stride can fix.

## Terms used in continuous simulation
<!-- bite: fb6cd4e6-9dc8-4ce5-9f32-069a5d1fe6e5 -->

1. **State variable $y$:** This is the quantity whose value at any time describes the system, such as the RC output voltage.
2. **State equation:** This is the differential equation $dy/dt = f(y, t)$ saying how the state changes.
3. **Initial condition:** This is the state at $t = 0$ from which stepping starts, such as $y(0) = 0$ volts.
4. **Integration step $h$:** This is the fixed time increment advanced per step, the stride length of the analogy.

## Terms used in continuous simulation: methods
<!-- bite: cc6136fd-0cbf-41e7-872e-ca34f9782976 -->

5. **Euler's method:** This is stepping with the slope at the step's start only: $y_{next} = y + h\\,f(y)$.
6. **RK4:** This is the four‑slope average: slopes at the start, two midpoints and the endpoint, weighted $1, 2, 2, 1$ over $6$.
7. **Stability:** This is whether a stepped solution stays bounded and sane as steps repeat, which step size can destroy (worked example 3).

## The state equation of lesson 05, stepped
<!-- bite: 62e9251f-b1d6-4a45-b9e4-6de3b06d72c4 -->

[[systems-simulation/05-modelling-2|Lesson 05]] built $RC\\,dy/dt + y = u_{in}$ for the RC filter. Rearranged as a state equation with the step input held at $u_{in} = 10$ volts and $RC = 2$ seconds:

$$\frac{dy}{dt} = \frac{u_{in} - y}{RC} = \frac{10 - y}{2}, \qquad y(0) = 0$$

Its exact solution is $y(t) = 10(1 - e^{-t/2})$: at $t = 1$, $3.93$ volts; at $t = 2$, $6.32$ volts. Euler and RK4 below are judged against those two numbers.

## Seeing the state equation
<!-- bite: e239ff73-7e57-4e15-9289-c7f5979d3203 -->

![The RC state equation as a loop: the input minus the output state y, divided by the time constant RC equals 2, is integrated to advance y, whose exact solution rises exponentially toward 10 volts; Euler and RK4 are two ways of stepping that integrator forward.](images/ss-45-state-loop.svg)

## Worked example 1: three Euler steps at h = 1
<!-- bite: d53b81f8-db3a-4706-b625-8bc1c4421022 -->

**Formula.** Euler: $y_{next} = y + h \cdot f(y)$ with $f(y) = (10 - y)/2$, $h = 1$ second.

**Knowns:** $y(0) = 0$. **Want:** $y(1)$, $y(2)$, $y(3)$ and their errors against exact $3.9347$, $6.3212$, $7.7687$ $=?$

## Worked example 1 continued: overshooting every step
<!-- bite: 6d7fe8f8-29b5-4ec5-a82b-22f709d41b58 -->

**Put in the values:**

1. Slope at $0$: $(10 - 0)/2 = 5$; $y(1) = 0 + 1 \times 5 = \mathbf{5.0000}$ (exact $3.9347$: high by $1.0653$).
2. Slope at $5$: $(10 - 5)/2 = 2.5$; $y(2) = 5 + 2.5 = \mathbf{7.5000}$ (exact $6.3212$).
3. Slope at $7.5$: $1.25$; $y(3) = 7.5 + 1.25 = \mathbf{8.7500}$ (exact $7.7687$).

Euler spends each whole second travelling along the stale starting slope, so on this concave‑down curve it overshoots at every step — accurate in shape, wrong in level.

## Check your understanding: Euler steps
<!-- bite: 1f9ca6b1-f653-4588-b9a3-671c89bc7748 -->

Try each one before you open the answer.

1. <!-- q: exact id="1f9b7287" answer="5" -->
   Take $dy/dt = (20 - y)/4$ with $y(0) = 0$ and $h = 1$. What is $y(1)$ by one Euler step?

   <details><summary>Answer</summary>

   Formula: $y_{n+1} = y_n + h f(y_n) = 0 + 1 \times 20/4 = \mathbf{5}$.

   </details>

2. <!-- q: exact id="2c467bbe" answer="8.75" -->
   Take $dy/dt = (20 - y)/4$ with $y(1) = 5$ and $h = 1$. What is $y(2)$ by one Euler step?

   <details><summary>Answer</summary>

   $f(5) = 15/4 = 3.75$, so $y(2) = 5 + 3.75 = \mathbf{8.75}$.

   </details>

3. <!-- q: exact id="c64c73f2" answer="6" -->
   Take $dy/dt = -0.5y$ with $y(0) = 8$ and $h = 0.5$. What is $y(0.5)$ by one Euler step?

   <details><summary>Answer</summary>

   $f(8) = -4$, so $y = 8 + 0.5 \times (-4) = \mathbf{6}$.

   </details>


## Worked example 2: three RK4 steps at the same h = 1
<!-- bite: 9c9806d6-4e46-43fc-8c42-a759f8426c60 -->

**Formula.** RK4: $k_1 = f(y)$, $k_2 = f(y + h k_1/2)$, $k_3 = f(y + h k_2/2)$, $k_4 = f(y + h k_3)$, step $= h(k_1 + 2k_2 + 2k_3 + k_4)/6$.

**Knowns:** same $f$, $h = 1$, $y(0) = 0$. **Want:** $y(1)$, $y(2)$, $y(3)$ $=?$

## Worked example 2 continued: four slopes hug the curve
<!-- bite: e8e210ca-0bd5-45e7-9649-f8e9d92408d8 -->

**Put in the values:**

1. **Step 1:** $k_1 = 5$, $k_2 = f(2.5) = 3.75$, $k_3 = f(1.875) = 4.0625$, $k_4 = f(4.0625) = 2.9688$; increment $= (5 + 7.5 + 8.125 + 2.9688)/6 = 3.9323$, so $y(1) = \mathbf{3.9323}$ (exact $3.9347$).
2. **Step 2:** the same four‑slope dance from $3.9323$ lands at $\mathbf{6.3183}$ (exact $6.3212$).
3. **Step 3:** $\mathbf{7.7660}$ (exact $7.7687$).

Same step size, errors around $0.003$ instead of Euler's $1.07$: RK4 buys its accuracy with four slope evaluations per step, which is why continuous languages default to it ([[systems-simulation/48-continuous-system-simulation-languages|lesson 48]]).

## Seeing worked examples 1–2
<!-- bite: fdfa5b27-8728-4752-b787-088f603f6d8c -->

![RC output trajectories from a 10 volt step over 6 seconds with time constant 2: Euler steps of 1 second jump to 5.0 and 7.5 volts above the exact curve, while RK4 steps hug the exact exponential 10 times (1 minus e to the minus t over 2).](images/ss-45-rc-trajectories.svg)

## Check your understanding: an RK4 step
<!-- bite: 2b6388e8-c468-43f4-9478-6be9277e29b1 -->

Try each one before you open the answer.

1. <!-- q: exact id="ca01d3ce" answer="5" -->
   Take $dy/dt = (20 - y)/4$ with $y(0) = 0$. What is $k_1$?

   <details><summary>Answer</summary>

   $k_1 = f(0) = 20/4 = \mathbf{5}$.

   </details>

2. <!-- q: exact id="6bd89849" answer="3.75" -->
   Take $dy/dt = (20 - y)/4$, $y(0) = 0$, $h = 2$ and $k_1 = 5$. What is $k_2 = f(y + h k_1/2)$?

   <details><summary>Answer</summary>

   $y + h k_1/2 = 0 + 2 \times 5/2 = 5$, so $k_2 = f(5) = 15/4 = \mathbf{3.75}$.

   </details>

3. <!-- q: exact id="9eafdfe8" answer="0.904838" sigfigs="4" -->
   Take $dy/dt = -y$, $y(0) = 1$, $h = 0.1$. What is $y(0.1)$ after one RK4 step?

   <details><summary>Answer</summary>

   $k_1 = -1$, $k_2 = -0.95$, $k_3 = -0.9525$, $k_4 = -0.90475$. Step $= 0.1(-1 - 1.9 - 1.905 - 0.90475)/6 = -0.09516$, so $y \approx \mathbf{0.9048}$ (exact $e^{-0.1} = 0.904837$).

   </details>


## Runnable check: Euler and RK4 in Python
<!-- bite: 6652c355-7dd7-4b7d-86ae-a08ad5555bfa -->

No continuous‑simulation software is installed here. Instead, both methods are run in Python on the identical equation, and the output must match the tables above. Save the code as `cont45_check.py` and run `python3 cont45_check.py`; the code is the next bite, its output the one after.

## Runnable check continued: the code
<!-- bite: fcd0dbe4-4609-47fd-9fa4-cdad88550690 -->

```python
import math

def f(y):
    return (10 - y) / 2

y_e = y_r = 0.0
h = 1.0
for step in range(4):
    t = step * h
    exact = 10 * (1 - math.exp(-t / 2))
    print(f"t={t:.0f}: euler {y_e:.4f}, rk4 {y_r:.4f}, exact {exact:.4f}")
    k1 = f(y_r); k2 = f(y_r + h/2*k1); k3 = f(y_r + h/2*k2); k4 = f(y_r + h*k3)
    y_e += h * f(y_e)
    y_r += h * (k1 + 2*k2 + 2*k3 + k4) / 6
```

## Runnable check continued: what it prints
<!-- bite: 1dd5c1ec-fe66-4f85-b01d-c068f6dcdc00 -->

It prints:

```text
t=0: euler 0.0000, rk4 0.0000, exact 0.0000
t=1: euler 5.0000, rk4 3.9323, exact 3.9347
t=2: euler 7.5000, rk4 6.3183, exact 6.3212
t=3: euler 8.7500, rk4 7.7660, exact 7.7687
```

Every hand value above — Euler $5.0000$, $7.5000$, $8.7500$ and RK4 $3.9323$, $6.3183$, $7.7660$ — is produced by running code, not merely asserted. That is the pattern [[systems-simulation/48-continuous-system-simulation-languages|lesson 48]] holds its language‑level stepping to as well.

## Worked example 3: a step too big diverges
<!-- bite: 91324252-b93b-4490-9dfd-64c85c7ea564 -->

**Formula.** Euler on the decay $dy/dt = -y/2$ (a draining tank, time constant $2$): $y_{next} = y + h(-y/2)$, with $y(0) = 10$.

**Knowns:** step $h = 5$ seconds, two and a half time constants. **Want:** $y(5)$, $y(10)$, $y(15)$ against exact $0.8208$, $0.0674$, $0.0055$ $=?$

## Worked example 3 continued: oscillation, growing
<!-- bite: b1440ae9-0e24-443e-961b-ce3455bcd83b -->

**Put in the values:**

1. $y(5) = 10 + 5 \times (-5) = \mathbf{-15}$: the level went negative, physically absurd on step one.
2. $y(10) = -15 + 5 \times 7.5 = \mathbf{22.5}$; then $y(15) = 22.5 - 56.25 = \mathbf{-33.75}$.

Each step multiplies the error by $1 - h/2 = -1.5$: magnitude grows by half each step while the sign flips. RK4 at the same reckless $h = 5$ stays bounded ($6.4844$, $4.2047$, $2.7265$) though still inaccurate against exact decay — stability is about the method and the step together, and [[systems-simulation/48-continuous-system-simulation-languages|lesson 48]]'s languages exist to manage exactly this choice.

## Seeing worked example 3
<!-- bite: db8cd17a-6b43-4f5b-a43c-b088b600652e -->

![Euler instability on the decay dy/dt equals minus y over 2 with step 5 seconds from y 10: the values 10, minus 15, 22.5 and minus 33.75 oscillate with growing size instead of decaying, while RK4 at the same step stays bounded at 6.48, 4.20 and 2.73.](images/ss-45-stability.svg)

## Common pitfalls
<!-- bite: a2b55c09-fd09-4a7a-8eb8-91ab480607f5 -->

1. **Claiming a continuous‑software run that never happened.** No such software is installed here; the honest evidence is the labelled Python stepping above.
2. **Stepping Euler as if slope were constant.** Worked example 1's overshoot is the method, not a slip: the starting slope is stale by the step's end.
3. **Choosing h by convenience.** Worked example 3's $h = 5$ on a time constant of $2$ diverges; step size belongs to the dynamics, not the timetable.
4. **Reading RK4's boundedness as accuracy.** At $h = 5$ RK4 decayed politely to $6.48$ against an exact $0.82$ — stable and still wrong.
5. **Forgetting the initial condition.** The same equation from $y(0) = 10$ decays instead of rising; state equations without $y(0)$ have no unique run.
6. **Integrating a discrete jump.** A customer arriving is an event ([[systems-simulation/11-discrete-event-simulation|lesson 11]]), not a smooth state change; forcing it into $dy/dt$ smears the queue away.

## Limits: stepping is approximation, all the way down
<!-- bite: 4cc6a41f-5d55-4017-8a69-8f8246d37bc3 -->

- **No software is run in this lesson.** Euler and RK4 arithmetic is hand‑stepped and Python‑checked; continuous‑simulation languages proper are [[systems-simulation/48-continuous-system-simulation-languages|lesson 48]]'s paradigm‑level subject, also not installed.
- **Accuracy is bought with steps.** Halving $h$ quarters RK4's error roughly sixteenfold region‑wise but doubles the work; there is no free exactness.
- **Stability limits step size from below the accuracy limit.** Worked example 3 diverges at $h = 5$ while RK4 merely errs; stiff or fast dynamics force small steps whatever the tolerance wants.

## Check your understanding
<!-- bite: 7903fe17-4a7f-41f2-a1e2-ed0f227302b4 -->

Try each one before you open the answer.

1. <!-- q: exact id="e2a712c2" answer="5" -->
   Euler with $f(y) = (10 - y)/2$, $h = 1$, $y(0) = 0$: what is $y(1)$?

   <details><summary>Answer</summary>

   Slope at $0$ is $5$, so $y(1) = 0 + 1 \times 5 = \mathbf{5}$ volts (worked example 1; exact is $3.9347$).

   </details>

2. <!-- q: exact id="2d401a89" answer="6.3183" sigfigs="3" -->
   RK4 with the same $f$, $h = 1$ from $y(0) = 0$: what is $y(2)$?

   <details><summary>Answer</summary>

   Step 1 lands at $3.9323$; step 2's four slopes average to reach $\mathbf{6.3183}$ volts, against exact $6.3212$ (worked example 2).

   </details>

3. <!-- q: mcq id="62972ca0" -->
   Euler on $dy/dt = -y/2$ from $y(0) = 10$ uses $h = 5$ and produces $10, -15, 22.5, \ldots$ What is happening?

   - [ ] The exact solution oscillates
   - [x] The step is unstable: each step multiplies the error by $1 - h/2 = -1.5$, flipping sign and growing
   - [ ] The initial condition was wrong
   - [ ] RK4 would diverge identically at any step

   <details><summary>Answer</summary>

   Instability: at $h = 5$ the Euler amplification is $-1.5$ per step, so errors grow while alternating (worked example 3). RK4 at the same step stayed bounded, if inaccurate.

   </details>

4. <!-- q: gap id="48141453" answers="state equation;initial condition|initial conditions" -->
   A continuous model needs a ___ $dy/dt = f(y, t)$ and an ___ $y(0)$ before any stepping can start.

   <details><summary>Answer</summary>

   State equation, then initial condition: together they define the one trajectory both Euler and RK4 approximate.

   </details>

5. <!-- q: open id="e5a16e03" -->
   Why did Euler overshoot the exact RC curve at every step of worked example 1, while RK4 did not?

   <details><summary>Answer</summary>

   Euler travelled each whole second along the starting slope, which is steepest at the step's start on this concave‑down curve, so it always landed high. RK4 averaged slopes from the start, two midpoints and a trial endpoint, approximating the falling slope inside the step — hence $3.9323$ against exact $3.9347$ instead of Euler's $5.0$.

   </details>

## Check your understanding: worked problems
<!-- bite: 8ec647ef-01ad-4837-88a8-3e1e01663053 -->

Step by step, with slopes shown, on each calculable one.

1. <!-- q: exact id="8f19e98a" answer="7.5" -->
   Euler on $dy/dt = (10 - y)/2$ with $h = 1$ from $y(0) = 0$: what is $y(2)$?

   <details><summary>Answer</summary>

   $y(1) = 5$ (slope $5$), then slope at $5$ is $2.5$, so $y(2) = 5 + 2.5 = \mathbf{7.5}$ volts (exact $6.3212$).

   </details>

2. <!-- q: exact id="930946ab" answer="-15" -->
   Euler on $dy/dt = -y/2$ with $h = 5$ from $y(0) = 10$: what is $y(5)$?

   <details><summary>Answer</summary>

   Formula: $y(5) = 10 + 5 \times (-10/2) = 10 - 25 = \mathbf{-15}$ — already unstable and physically absurd for a draining tank (worked example 3).

   </details>

3. <!-- q: sketch id="2da21e38" -->
   Sketch the exact trajectory $y(t) = 10(1 - e^{-t/2})$ volts from $t = 0$ to $6$ seconds, marking $y(1)$ and $y(2)$.

   <details><summary>Answer</summary>

   ![Answer sketch: the exact exponential rise 10 times (1 minus e to the minus t over 2) from 0 toward 10 volts over 6 seconds, concave down, passing near 3.93 volts at t 1 and 6.32 volts at t 2.](images/ss-45-sketch-answer.svg)

   What to check:
   - starts at $(0, 0)$ and rises concave‑down toward $10$, never reaching it in $6$ seconds;
   - passes $(1, 3.93)$ and $(2, 6.32)$ marked;
   - flattening slope throughout — no Euler overshoot above the curve.

   </details>

4. <!-- q: open id="054c2d0a" -->
   Worked example 3's RK4 at $h = 5$ gave $6.4844$ where the exact decay is $0.8208$. Is RK4 therefore "accurate"? Answer with the distinction this lesson teaches.

   <details><summary>Answer</summary>

   No: it is stable but inaccurate. RK4 stayed bounded where Euler diverged through $-15$, $22.5$, but $6.48$ against an exact $0.82$ is an error of nearly $6$ units — the step is far too large for accuracy even though the method did not blow up. Stability (bounded) and accuracy (close) are separate judgements, as worked examples 2–3 show from opposite ends.

   </details>

## Practice — independent task
<!-- bite: 5d5a3d39-8d03-4d3e-bd03-d05b873cc5b6 -->

Paper‑step first, then run the check, on the decay $dy/dt = -y/2$ from $y(0) = 10$ with $h = 1$:

1. By hand: three Euler steps, showing each slope.
2. In Python: reuse the runnable check's loop shape with $f(y) = -y/2$ and print $t$, Euler and exact $10e^{-t/2}$ at each step.

**Done when** both give $10$, $5$, $2.5$, $1.25$ at $t = 0, 1, 2, 3$ (exact $10$, $6.0653$, $3.6788$, $2.2313$ beside them), and you can say which step‑size rule — $h$ against the time constant $2$ — kept this run stable while worked example 3's $h = 5$ did not.

## Before moving on
<!-- bite: 50c4542f-d633-43e1-b015-9b8b720cc7fc -->

You can write a state equation, step it by Euler and RK4 with every slope shown, and diagnose step‑size instability. **Next:** [[systems-simulation/48-continuous-system-simulation-languages|48 — Continuous System Simulation Languages]]: CSMP and the language level built on this stepping.

## Related
<!-- bite: 3e5e53b5-2b16-4b27-b908-4f1e9a5c5a80 -->

- Previous: [[systems-simulation/46-proof-animation|46 — Proof Animation]] — event‑driven pictures, the discrete contrast to this lesson's smooth stepping.
- [[systems-simulation/05-modelling-2|05 — Modelling 2]] — the RC state equation this lesson integrates.
- [[mathematics/06-calculus/05-ode/01-what-differential-equations-are|What Differential Equations Are]]: planned mathematics lesson; this lesson recaps the one first‑order equation it uses.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 041ba485-8b42-4971-9b16-2fe36c521503 -->

Planned from the SSG 418 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.

Brought to standard on 2026-12-14: written in full from the stub — continuous simulation taught by hand‑stepping [[systems-simulation/05-modelling-2|lesson 05]]'s RC state equation with Euler (overshoot $5.0$, $7.5$, $8.75$) and RK4 ($3.9323$, $6.3183$, $7.7660$) at $h = 1$ against the exact exponential, a runnable Python check whose printed output is reproduced verbatim, and Euler instability at $h = 5$ on the decay equation, each pictured from `scripts/diagrams/systems_simulation.py`. No continuous‑simulation software is installed or run anywhere in the lesson. Stub `id` and About bite preserved verbatim; quizzes $9$ questions with a worked‑problems set including a sketch; pitfalls $6$; Practice with a Done‑when trace.
