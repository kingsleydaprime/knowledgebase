---
id: e9e7b949-a299-418d-96ca-5e30cf136031
---

# Analogue Computer Simulation

[[control-theory/60-state-space-5|Lesson 60]] solved $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$ with Laplace transforms — what happens when voltages on a patched machine do the integrating instead, and how do you read the answer off?

## Before you start
<!-- bite: 0ee5375c-0ffd-462b-8c53-fa797d106c5d -->

You should have read [[control-theory/60-state-space-5|60 — State Space 5: Solving the State Equation with Laplace]] (the system patched in worked example 2), [[control-theory/59-state-space-4|59 — State Space 4: From Transfer Function to State Space]] (turning equations into integrator chains), and [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]].

After this lesson you will be able to:

1. say what each block of a historical analogue computer does: integrator, summer and coefficient pot;
2. patch a first-order and a second-order ordinary differential equation (ODE) from [[control-theory/56-state-space-1|lesson 56]] to [[control-theory/60-state-space-5|lesson 60]] and set its initial conditions;
3. rescale time and amplitude so a run fits the machine, and convert the readings back;
4. reproduce the same run with a small pure-Python integrator and compare the numbers.

## What analogue computer simulation is
<!-- bite: 85f80bb8-11e0-4ad3-bd9f-64fff02124ee -->

Before digital simulation was cheap, engineers simulated control systems on **analogue computers**: machines where a voltage stood for a variable, and wires — patch cords — connected electronic blocks so that the voltages obeyed the same equations as the plant. To simulate a system you did not code it; you **patched** it: you wired integrators, summers and gain blocks into the shape of $\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}$, set the starting voltages, pressed run, and read the traces.

That paradigm is the subject of this lesson, taught honestly: **there is no analogue computer in this vault and none in hand.** Every picture below is a labelled schematic of a patch or a trajectory, drawn for this lesson — never a photograph or screenshot of a machine, and no named machine, menu or version is claimed anywhere. The runnable Python check is a digital simulation of the same equations, included so the patch arithmetic can be verified exactly.

## Think of it like this
<!-- bite: 27eace15-7bce-4cf0-a63a-53a2b5fca756 -->

Imagine filling buckets from taps while holes leak. Each bucket's level is the running total of what flowed in minus what leaked out — an accumulation, not an instantaneous reading. An integrator block is a bucket: pour a flow signal in and its level is the integral. Patching a system is plumbing: connect each bucket's outflow, scaled by a tap setting, into the inflows of the right buckets, and the whole plumbing network dances through the same motions as the equations.

**Where the analogy stops working.** Buckets do not saturate, drift or misread their scales. Voltages do all three: a run whose values grow past the machine's range clips flat, a patch wired for the wrong time scale finishes before you can read it, and every reading must be multiplied back by its amplitude scale. Those three failure modes are the limits bite at the end.

## Terms used in analogue simulation
<!-- bite: 94ac9744-7b22-4509-b743-0502c796462a -->

1. **Analogue variable**: This is a voltage standing for a physical quantity — temperature, speed, position. After amplitude scaling (term 6) the voltage is the quantity divided by a chosen scale factor.
2. **Integrator**: This is a block whose output is the running integral of its input. With initial value $x(0)$ set on it, its output obeys $\dot{x} = \text{input}$.
3. **Summer**: This is also known as a **summing junction** or adder. It forms a signed sum of its inputs, such as $u - 2x$, the right-hand side one integrator needs.
4. **Coefficient pot**: This is also known as a **potentiometer setting**. It is a divider that multiplies a signal by a chosen fraction, supplying coefficients such as the 2 and 3 in $-2x_1 - 3x_2$.

## More terms used in analogue simulation
<!-- bite: 0959c5b6-7ae2-4e02-9b64-e0b2030612b1 -->

Three more terms the scaling examples use:

5. **Patching**: This is wiring the blocks so the voltages satisfy the equations. The patch diagram is the wiring list: which block feeds which, with what coefficient and sign.
6. **Scaling**: This is choosing an amplitude scale and a time scale so the voltage and machine-time versions of a run stay in range and readable. Machine time is the fast clock the patch runs on.
7. **Saturation**: This is a block hitting its output limit and clipping flat. In the worked scaling exercise below the assumed limit is stated in the question, since no machine is in hand.

## The three building blocks
<!-- bite: 21821a6e-18ec-4bfa-ba28-5a0724e246a3 -->

In words first: every state equation $\dot{x}_i = (\text{a sum of scaled states and inputs})$ needs one integrator (to turn a rate into a state), one summer (to form the sum), and one scaling block per coefficient (to multiply each tapped state by its matrix entry).

1. **Integrator**: input a rate, output its accumulation. Patch one per state, and set its initial value to $x_i(0)$ before the run.
2. **Summer**: adds and subtracts its inputs with signs, forming $\dot{x}_i$ exactly as $A$ and $B$ dictate.
3. **Coefficient pot**: scales a tapped signal by one matrix entry, such as $-2x_1$ or $-3x_2$, before it reaches the summer.

The schematics in this lesson draw an **idealised integrator** whose output is the integral of its input, and a summer with the signs written on it, so the patch reads as the equation. Hardware integrators traditionally invert their input, which a real patch absorbs with an extra sign change; the algebra of the patch — which signal, scaled how, summed where — is the transferable skill, and it is what the pictures label.

## Worked example 1: patching a first-order equation
<!-- bite: f8f7c905-3aff-4afd-b62e-2eb979fa88d5 -->

**Formula.** For $\dot{x} = -2x + u$: one summer forms $u - 2x$, one coefficient pot of 2 feeds $x$ back into it, one integrator accumulates the sum into $x$.

**Knowns:** $x(0) = 1$, input stepped to $u = 3$ at $t = 0$.

**Want:** the steady value, and $x(0.5)$ and $x(1) = ?$

## Worked example 1 continued: patching a first-order equation
<!-- bite: a80d21b2-0619-4c5b-8698-b4d849ed8ef7 -->

**Put in the values:** steady state sets $\dot{x} = 0$, so $x_{ss} = 3/2 = \mathbf{1.5}$. The exact run is $x(t) = 1.5 - 0.5e^{-2t}$: $x(0.5) = 1.5 - 0.5e^{-1} = \mathbf{1.316}$ and $x(1) = \mathbf{1.432}$. On the patch you would set the integrator to start at 1, step $u$ to 3 (in scaled volts), and read $x$ climbing from 1 towards 1.5 — the same curve the algebra gives, because the patch *is* the equation.

![Labelled schematic, not a photograph, of a patch for dx/dt equals minus 2x plus u: input u equals 3 and minus 2x from a coefficient pot join a summer, the integrator output x starts at 1, and x is tapped back through the pot of 2.](images/ct-w32-37-first-patch.svg)

## Seeing the first-order run
<!-- bite: 2cc6ca0f-9ff1-4cea-8024-f5182230ceba -->

![Trajectory of the patched first-order equation from x equals 1 with a step input of 3: x follows 1.5 minus 0.5 times e to minus 2t, passing 1.316 at half a second and 1.432 at 1 second, settling at 1.5.](images/ct-w32-37-first-run.svg)

The run the patch produces: a fast climb that flattens onto the steady value, with the time constant $1/2$ s visible as the settling pace. Reading bigger or smaller voltages off a real run would only change the amplitude scale, never this shape.

## Worked example 2: patching lesson 60's second-order system
<!-- bite: 6d73771f-b396-4b7d-a8d3-bcff1851f620 -->

**Formula.** Two integrators in a chain: the first makes $x_2$, the second integrates it into $x_1$ since $\dot{x}_1 = x_2$; a summer with pots of 2 and 3 forms $\dot{x}_2 = -2x_1 - 3x_2$.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$ from [[control-theory/60-state-space-5|lesson 60]], $\mathbf{x}(0) = [1,\ 0]^T$, no input ($u = 0$).

**Want:** $x_1(1)$ and $x_2(1)$, from [[control-theory/60-state-space-5|lesson 60]]'s transition matrix $= ?$

## Worked example 2 continued: patching lesson 60's second-order system
<!-- bite: 51f2ceb8-4d48-4eca-b833-ed18207ec659 -->

**Put in the values:** [[control-theory/60-state-space-5|lesson 60]] gave $x_1(t) = 2e^{-t} - e^{-2t}$ and $x_2(t) = -2e^{-t} + 2e^{-2t}$ for this start. At $t = 1$ s: $x_1(1) = 2e^{-1} - e^{-2} = \mathbf{0.600}$ and $x_2(1) = -2e^{-1} + 2e^{-2} = \mathbf{-0.465}$. On the patch: set integrator 1 to 1 and integrator 2 to 0, run with $u = 0$, and read the same two traces falling and returning towards zero — the decaying spiral of [[control-theory/60-state-space-5|lesson 60]], produced by voltages instead of transforms.

![Labelled schematic, not a photograph, of the patch for lesson 60's matrix with rows 0 1 and minus 2 minus 3: a summer forms minus 2x1 minus 3x2 through coefficient pots of 2 and 3, integrator 2 outputs x2 feeding integrator 1 which outputs x1 starting at 1.](images/ct-w32-37-second-patch.svg)

## Seeing the second-order run
<!-- bite: b4d07d29-3965-4d18-af30-f6db811579de -->

| $t$ (s) | 0 | 0.5 | 1.0 | 1.5 | 2.0 |
| --- | --- | --- | --- | --- | --- |
| $x_1$ | 1.000 | 0.845 | 0.600 | 0.396 | 0.252 |
| $x_2$ | 0.000 | -0.477 | -0.465 | -0.347 | -0.234 |

![The two traces of the patched second-order system from x0 equals [1, 0]: x1 falls smoothly from 1 through 0.600 at 1 second, and x2 dips to about minus 0.48 near half a second before returning towards zero.](images/ct-w32-37-second-run.svg)

Every value matches [[control-theory/60-state-space-5|lesson 60]]'s $\Phi(t)\mathbf{x}(0)$ column. That agreement is the point of the exercise: patch, transform and simulation are three routes to the same solution, and where they disagree, the wiring or the algebra has a slip.

## Worked example 3: time scaling
<!-- bite: e389317c-1e15-41fb-8391-e3c2548a594c -->

**Formula.** Run the patch $k$ times faster than real time: machine time is $\tau = t/k$, so $dx/d\tau = k\\,dx/dt$ and every coefficient — every pole — is multiplied by $k$.

**Knowns:** worked example 1's equation, real pole at $-2$, real run length 5 s, speed factor $k = 100$.

**Want:** the machine-time pole, and the machine duration of the run $= ?$

## Worked example 3 continued: time scaling
<!-- bite: 059eaad5-0596-4472-b9b4-c010146eaa1d -->

**Put in the values:** machine pole $= 100 \times (-2) = \mathbf{-200}$ in machine time, and the 5 s real run takes $5/100 = \mathbf{0.05}$ machine seconds. A reading at machine time $\tau = 0.01$ s is the real state at $t = k\tau = \mathbf{1}$ s — worked example 1's $1.432$. The slip to avoid is inverting the factor: dividing the pole by 100 would run the patch a hundred times *slower*, and the reading would be the state at $t = 0.0001$ s instead.

![Labelled timescale schematic, bars are labels and not to length: 5 real seconds mapped to 0.05 machine seconds at 100 times speed, with the real pole at minus 2 becoming a machine pole at minus 200.](images/ct-w32-37-time-scale.svg)

## Worked example 4: amplitude scaling and saturation
<!-- bite: 10357e8f-b7ae-4fb6-a27e-c91d4f1a1c21 -->

**Formula.** Divide every real signal by one amplitude scale factor $s$: machine value $=$ real value $/ s$, and multiply every reading back by $s$ afterwards. Coefficients of staying-in-range: the largest machine value must stay below the limit assumed in the exercise.

**Knowns:** a signal peaking at 240 units; the exercise assumes a saturation limit of 10 units (an assumed limit for this calculation, not a claim about any machine in hand).

**Want:** a scale that fits, the scaled peak, and what scale 10 would do $= ?$

## Worked example 4 continued: amplitude scaling and saturation
<!-- bite: 581d06f3-aaf6-436e-aff4-319ff1ff5025 -->

**Put in the values:** scale $s = 30$ gives peak $240/30 = \mathbf{8}$ units — inside the assumed limit of 10, with headroom. Scale $s = 10$ gives $240/10 = \mathbf{24}$ units: beyond the limit, so the trace would clip flat at 10 and the peak information is lost, however carefully you read it. Recover the real peak from the good run as $8 \times 30 = \mathbf{240}$, back where you started.

![Bar chart of an amplitude scaling exercise with an assumed limit of 10 units stated in the lesson: the raw peak divided by 10 reaches 24 units and would saturate, while divided by 30 it reaches 8 units and fits.](images/ct-w32-37-amplitude-scale.svg)

## Runnable check: simulating the patch in Python
<!-- bite: 252dfca0-6efe-495d-b542-58cd19b3d321 -->

The same patch as explicit Euler steps — each integrator replaced by "add rate times step". Save as `analogue_sim.py` and run `python3 analogue_sim.py` from the folder containing it — no imports needed:

```python
# analogue_sim.py — run: python3 analogue_sim.py
x1, x2 = 1.0, 0.0
dt = 0.001
for step in range(2001):
    t = step * dt
    if step % 500 == 0:
        print(f"t={t:.1f} s  x1={x1:.3f}  x2={x2:.3f}")
    dx1 = x2 * dt
    dx2 = (-2 * x1 - 3 * x2) * dt
    x1 += dx1
    x2 += dx2
```

You should see:

```text
t=0.0 s  x1=1.000  x2=0.000
t=0.5 s  x1=0.845  x2=-0.478
t=1.0 s  x1=0.600  x2=-0.465
t=1.5 s  x1=0.396  x2=-0.347
t=2.0 s  x1=0.252  x2=-0.234
```

These match worked example 2's exact table to the printed precision, except $x_2(0.5) = -0.478$ against the exact $-0.477$: each Euler step uses last step's rates, so a hair of error accumulates. That is a digital integrator's honest error, not an analogue machine's — the code verifies the patch arithmetic, and nothing here claims the voltages ever ran.

## Common pitfalls
<!-- bite: 9cdbf823-acbc-4e10-9914-a234fa23679e -->

1. **Wrong integrator sign.** The schematic integrator is idealised; a patch that flips $\dot{x}_2$'s sign runs away instead of decaying. Decide signs from the equation rows, then wire.
2. **Forgetting initial conditions.** An integrator starts wherever it was left; set each one to $x_i(0)$ before running, or the run answers a different question.
3. **Reading machine time as real time.** After time scaling by $k$, a reading at machine time $\tau$ is the state at real time $k\tau$ (worked example 3).

## Common pitfalls continued: scales and readings
<!-- bite: 8071e58c-cd5c-4b46-8c17-c44b7bcbda5c -->

4. **Letting the peak saturate.** Worked example 4: a scaled peak of 24 against an assumed limit of 10 clips the trace flat; choose the amplitude scale from the expected peak first.
5. **Forgetting to un-scale the reading.** Machine values are real values divided by the scale; report $8 \times 30 = 240$, not 8.
6. **Trusting one route only.** Patch, Laplace solution and the Python check should agree (worked example 2); a disagreement is a wiring or algebra slip, not new physics.

## Limits: saturation, drift, and reading scales
<!-- bite: 58d3ec29-e3bd-4ed0-a448-734fb507f851 -->

- **Saturation is information loss.** Once a block clips, the trace no longer satisfies the equations anywhere near the clip, and no rescaling after the fact recovers the peak.
- **Time scaling has two ends.** Too slow and integrator drift dominates a long run; too fast and the trace is over before it can be read. The factor is a design choice, not a detail.
- **Coefficient pots are approximate.** A pot set to 2 is 2 within its tolerance; the patched system is the nominal system only as closely as the settings are accurate.
- **Schematics are not machines.** This lesson teaches the paradigm and the algebra of patching; it neither uses nor depicts any particular historical computer, and the Python check is digital, verifying equations rather than voltages.

## Check your understanding
<!-- bite: 0a0fe08e-c54d-4ef8-a639-2733e8b2aea6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="57481ee2" -->
   In a patch, what does an integrator block contribute?

   - [ ] It multiplies its input by a constant
   - [x] Its output accumulates its input, so its output obeys the state equation
   - [ ] It stores the input's maximum
   - [ ] It differentiates its input

   <details><summary>Answer</summary>

   Integration. One integrator per state turns the summer's rate into that state, with the initial condition set as its starting value.

   </details>

2. <!-- q: exact id="0eb34c3e" answer="100" -->
   A patch is run 50 times faster than real time. A real pole at $-2$ becomes what pole in machine time?

   <details><summary>Answer</summary>

   Machine-time coefficients are multiplied by the speed factor: $-2 \times 50 = \mathbf{-100}$.

   </details>

3. <!-- q: exact id="ebefaf08" answer="8" -->
   Worked example 4's signal peaks at 240 units. With amplitude scale 30 and an assumed limit of 10 units, what is the peak on the machine, in units?

   <details><summary>Answer</summary>

   Scaled peak $= 240/30 = \mathbf{8}$ units — inside the assumed limit of 10, with headroom. (Scale 24 would put the peak exactly at 10, on the clip.)

   </details>

4. <!-- q: mcq id="4445f06f" -->
   A patched run's trace goes flat at a constant top value while the true state keeps rising. What happened?

   - [ ] The time scale was wrong
   - [x] A block saturated at its limit; the amplitude scale was too small
   - [ ] The initial condition was forgotten
   - [ ] The summer sign was flipped

   <details><summary>Answer</summary>

   Saturation. The flat top is the limit, not the state; increase the amplitude scale (divide by a larger factor) and rerun.

   </details>

5. <!-- q: open id="e7ef3d27" -->
   Why does this lesson call its pictures schematics and state plainly that no analogue computer is in hand?

   <details><summary>Answer</summary>

   The lesson teaches the patching paradigm — blocks, signs, coefficients, scales — which is fully determined by the equations. No machine is available to photograph or run, so the pictures label the intended wiring and traces, the scaling exercises state their assumed limit, and the Python code verifies the same arithmetic digitally. Claiming a machine, menu or version would invent evidence.

   </details>

## Check your understanding: worked problems
<!-- bite: 0ac260ae-39be-4298-af31-9eac1c53b895 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="2c80b76d" answer="2" -->
   Patch $\dot{x} = -3x + u$ with $u = 6$ held. What is the steady state?

   <details><summary>Answer</summary>

   Steady: $0 = -3x + 6$, so $x = \mathbf{2}$.

   </details>

2. <!-- q: exact id="9e701459" answer="1.432" sigfigs="3" -->
   Worked example 1's run, $x(t) = 1.5 - 0.5e^{-2t}$, is read at machine time $\tau = 0.01$ s with speed factor $k = 100$. What real time and state does the reading give?

   <details><summary>Answer</summary>

   Real time $t = k\tau = 1$ s. State $x(1) = 1.5 - 0.5e^{-2} = \mathbf{1.432}$.

   </details>

3. <!-- q: exact id="3758813e" answer="-300" -->
   A real pole at $-3$ is patched with speed factor $k = 100$. What is the machine-time pole?

   <details><summary>Answer</summary>

   $-3 \times 100 = \mathbf{-300}$.

   </details>

4. <!-- q: mcq id="12abdbdb" -->
   Before a patched run of $\dot{x}_1 = x_2$, $\dot{x}_2 = -2x_1 - 3x_2$ from $\mathbf{x}(0) = [1,\\ 0]^T$, what must be set?

   - [ ] Both coefficient pots to 1
   - [x] Integrator 1 to start at 1 and integrator 2 to start at 0
   - [ ] The summer output to zero
   - [ ] The time scale to 1, always

   <details><summary>Answer</summary>

   The initial conditions live on the integrators: 1 on the first, 0 on the second. Pots and time scale are separate design choices.

   </details>

5. <!-- q: sketch id="a595df41" -->
   Draw the patch for $\dot{x} = -3x + u$ on paper: blocks, signs, coefficient and where the initial condition goes.

   <details><summary>Answer</summary>

   ![Answer sketch: a summer adds u and minus 3x from a coefficient pot of 3, its output feeds an integrator whose output is x starting at the given initial value, and x is tapped back through the pot.](images/ct-w32-37-sketch-answer.svg)

   What to check:
   - One summer forming $u - 3x$, with the 3 from a coefficient pot on the feedback tap.
   - One integrator whose output is $x$, initial value set before the run.
   - The sketch is labelled as a schematic of the patch, not a machine.

   </details>

## Before moving on
<!-- bite: 0fdedf49-050e-4b16-853b-d27c0175c8ad -->

You can patch first- and second-order equations, set initial conditions, and convert time and amplitude scales back to real values. **Next:** [[control-theory/62-controllability-and-observability-1|62 — Controllability and Observability 1: The Rank Tests]], which asks whether the inputs in $B\mathbf{u}$ can reach every state you have just been patching — and whether the sensors can see them.

## Related
<!-- bite: 4b184fbc-e9fc-4fa0-af46-db149426222f -->

- Previous: [[control-theory/60-state-space-5|60 — State Space 5: Solving the State Equation with Laplace]] — the system and solution patched in worked example 2.
- [[control-theory/59-state-space-4|59 — State Space 4: From Transfer Function to State Space]]: integrator chains as algebra.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 65eb045e-8f52-4ab6-a491-aeb8e2373635 -->

**Level:** Advanced. **Covers:** the analogue-computer paradigm — integrators, summers and coefficient pots as the historical machine — patching first- and second-order equations from [[control-theory/56-state-space-1|lesson 56]] to [[control-theory/60-state-space-5|lesson 60]] with initial conditions set on the integrators, traced numeric runs checked against Laplace solutions, time scaling and amplitude scaling with saturation, and a runnable pure-Python integrator simulation of the same equations. No analogue computer is in this vault or in hand; every picture is a labelled schematic, and no machine, menu or version is claimed.

**Where it sits:** lesson 61 of 122, between solving the state equation with Laplace (36) and controllability and observability (38).

Planned from the SSG 435 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave32.py`; the runnable check was extracted from the lesson text and run, with its output reproduced verbatim.
