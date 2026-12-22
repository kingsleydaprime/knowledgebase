---
id: bbd40d0d-2ef6-4556-941d-ca5d5cb9da78
---

# Modelling 10: Fluid Systems

**A fluid system model describes how levels and flows in tanks and pipes change, using fluid resistance and capacitance.**

## Before you start
<!-- bite: 45a6ee0e-d045-4e5c-a074-b645e6025f8e -->

You should have read [[control-theory/11-modelling-9|11 — Modelling 9: Thermal Systems]], which covered thermal resistance and capacitance, and the same first-order lag in heat, fluid and electrical systems. This lesson carries straight on from it.

## What a fluid system model is
<!-- bite: 46bf05cd-b69b-4550-9870-d017232f18f8 -->

Modelling 9 showed that a heated block is a first-order lag. Does a tank of water filling through a pipe behave the same way?

## Fluid systems: the volume balance
<!-- bite: f901726c-7ec0-4e02-bd27-77df8a9064ea -->

In words first: volume in the tank changes by inflow minus outflow. With tank cross-sectional area $A$ (assumed constant — a cylindrical tank), level $h$, inflow $q_i$ and outflow $q_o$:

$$A\frac{dh}{dt} = q_i - q_o$$

Two outflow laws cover most tanks. A **linear resistance** (a long narrow pipe, laminar flow) gives $q_o = h/R_f$, and the balance becomes [[control-theory/10-modelling-8|lesson 10]]'s first-order lag with $\tau = AR_f$ and $H/Q_i = R_f/(AR_fs + 1)$. An **orifice** (a hole in the tank) gives $q_o = k\sqrt{h}$ by Torricelli's law — nonlinear, and linearised at the operating level in worked example 4.

## Worked example 3: a tank with a linear outlet
<!-- bite: b69dd52a-c552-4f5c-a53d-77aed52ea433 -->

**Formula.** $A\dot{h} + h/R_f = q_i$, so $H/Q_i = R_f/(AR_fs + 1)$; steady level $= q_iR_f$; $\tau = AR_f$.

**Knowns:** a cylindrical tank, $A = 4$ m², linear outlet resistance $R_f = 5$ s/m², starting empty, inflow stepped to $q_i = 0.6$ m³/s at $t = 0$.

**Want:** the transfer function, $\tau$, and the level at 20 s and 60 s $= ?$

## Worked example 3 continued: a tank with a linear outlet
<!-- bite: 9438bf33-e650-4b54-a78b-8e6be97071e0 -->


**Put in the values:** $\tau = 4 \times 5 = \mathbf{20}$ s, and $H/Q_i = \mathbf{5/(20s + 1)}$. Steady level $= 0.6 \times 5 = \mathbf{3}$ m. Level at 20 s $= 3(1 - e^{-1}) = \mathbf{1.90}$ m; at 60 s $= 3(1 - e^{-3}) = \mathbf{2.85}$ m. Time-constant arithmetic is identical to worked example 1 — only the storage ($A$ for $C_{th}$) and the resistance have changed names.

![A cylindrical tank of area 4 square metres with inflow 0.6 cubic metres per second and a linear outlet resistance of 5 seconds per square metre. The level follows H over Qi equals 5 over (20 s plus 1): 1.90 metres at 20 seconds, 2.85 metres at 60 seconds, settling at 3 metres.](images/sweep-w29-08-tank.svg)

## Worked example 4: linearising an orifice tank
<!-- bite: 9adbeabd-079f-4550-a7b6-f48fa3849e6d -->

**Formula.** Linearise $q_o = k\sqrt{h}$ at $h_0$: $\left.\dfrac{dq_o}{dh}\right|_{h_0} = \dfrac{k}{2\sqrt{h_0}}$, so the small-signal resistance is $R_f = \dfrac{2\sqrt{h_0}}{k}$, and $\Delta H/\Delta Q_i = R_f/(AR_fs + 1)$ for _small_ changes about $h_0$ ([[control-theory/10-modelling-8|lesson 10]]'s recipe).

**Knowns:** $A = 2$ m², orifice $q_o = 0.4\sqrt{h}$ m³/s, operating at $h_0 = 4$ m (so $q_{o0} = 0.4 \times 2 = 0.8$ m³/s in, steady). Inflow is then stepped up by $\Delta q_i = 0.2$ m³/s.

**Want:** $R_f$, $\tau$, the linearised prediction, and the true new steady level $= ?$

## Worked example 4 continued: linearising an orifice tank
<!-- bite: 4c1b86fd-b798-42ca-865c-21d6a56d034f -->


**Put in the values:** $R_f = 2\sqrt{4}/0.4 = 4/0.4 = \mathbf{10}$ s/m², so $\tau = 2 \times 10 = \mathbf{20}$ s and the linear model predicts $\Delta h_{ss} = 0.2 \times 10 = \mathbf{2}$ m, i.e. 6.0 m. The _true_ steady level solves $1.0 = 0.4\sqrt{h}$: $h = (1.0/0.4)^2 = \mathbf{6.25}$ m, a rise of 2.25 m. The linear model is 11% low on the rise — good enough to control with, wrong enough to remember it is an approximation. Halve the step and the error roughly quarters: linearisation error is a _small-signal_ property.

![A tank of area 2 square metres draining through an orifice, outflow 0.4 times the square root of level, operating at 4 metres with outflow 0.8 cubic metres per second. Linearising gives a resistance of 10 and a time constant of 20 seconds, predicting a rise of 2 metres for a step inflow of 0.2. The true nonlinear tank settles at 6.25 metres, a rise of 2.25 metres.](images/sweep-w29-08-orifice.svg)

## Runnable check: simulate both balances
<!-- bite: 1bad1c8f-8ed0-4dcd-b50a-1354382065e8 -->

Both worked examples 1 and 3 as explicit Euler steps ($\Delta t = 1$ s). Save as `thermal_tank.py` and run `python3 thermal_tank.py` from the folder containing it — no imports needed:

```python
# thermal_tank.py — run: python3 thermal_tank.py
T, h = 25.0, 0.0                     # block temperature (C), tank level (m)
for t in range(0, 301):
    if t % 50 == 0:
        print(f"t={t:3d} s  T={T:5.1f} C  h={h:4.2f} m")
    T += (200 - (T - 25) / 0.4) / 250        # dT/dt = (P - leak)/Cth, dt = 1 s
    h += (0.6 - h / 5) / 4                   # dh/dt = (qi - h/Rf)/A, dt = 1 s
```

You should see:

```text
t=  0 s  T= 25.0 C  h=0.00 m
t= 50 s  T= 56.6 C  h=2.77 m
t=100 s  T= 75.7 C  h=2.98 m
t=150 s  T= 87.3 C  h=3.00 m
t=200 s  T= 94.3 C  h=3.00 m
t=250 s  T= 98.5 C  h=3.00 m
t=300 s  T=101.1 C  h=3.00 m
```

The Euler values sit a hair above the exact ones (75.7 °C against the exact 75.6 °C at 100 s) because each step uses last second's leak. Halve the step — 3000 steps of 0.1 s instead — and watch the printed values close in on worked examples 1 and 3. That convergence check is the point of the exercise: the code and the algebra are two routes to the same lag.

## Common pitfalls
<!-- bite: 32323938-1469-4240-8410-09ab27c8b745 -->

1. **Adding parallel thermal resistances.** Worked example 2: two leak paths combine as $R_1R_2/(R_1 + R_2) = 0.375$ K/W, never as a sum. Series paths add; parallel paths reciprocal-add, exactly as in [[control-theory/05-modelling-3|lesson 05]].
2. **Unit slips in $\tau = R_{th}C_{th}$.** K/W times J/K is seconds. Mixing kilowatts with joules, or minutes with seconds, moves $\tau$ by sixty or a thousand — worked example 1's 100 s becomes nonsense before any dynamics go wrong.
3. **Steady-state versus transient confusion.** $PR_{th}$ is where the temperature _ends_, not where it is at $t = \tau$ (there it has covered only 63% of the rise). Half the wrong answers in this topic are settled values quoted mid-transient.

## Common pitfalls continued: operating points and signs
<!-- bite: e546f792-e7fc-46b3-9f9b-3b6491786876 -->

4. **Using the linear tank model far from its level.** Worked example 4's $R_f = 10$ belongs to $h_0 = 4$ m; at $h_0 = 9$ m the same orifice has $R_f = 15$. Re-linearise when the operating point moves.
5. **Forgetting the storage term when the area changes.** $\tau = AR_f$ assumes constant $A$. A conical or spherical tank's area depends on level, so its time constant drifts with $h$ — another local model in disguise.
6. **Sign of the leak term.** The balance is inflow _minus_ $(T - T_a)/R_{th}$, with the _difference_ of temperatures. Writing $T/R_{th}$ with $T$ absolute quietly shifts every steady value.

## Limits: lumped, linear, and in consistent units
<!-- bite: 6843ddee-d9a5-4932-a448-a580bff393bb -->

- **One temperature is an idealisation.** A block heated at one face has a gradient; the lumped model is good when conduction inside is fast compared with leaking out, and poor for long thin rods or badly stirred tanks. Two-node models (worked example 2's spirit, extended) are the usual fix.
- **Resistances drift.** $R_{th}$ depends on temperature and airflow; $R_f$ on viscosity and fouling. The time constants above are operating-point numbers, exactly as in [[control-theory/10-modelling-8|lesson 10]].
- **Orifice flow is not always $k\sqrt{h}$.** At very low heads surface tension and viscosity take over (laminar, nearly linear), and a draining tank's $k$ changes if the hole fouls. Check the regime before linearising.
- **Consistent time units are part of the model.** $C_{th}$ in J/K forces seconds and watts; a per-hour capacitance with a per-second power is a factor of 3600 waiting to happen (pitfall 2).

## Check your understanding
<!-- bite: 3ef5e6e6-0ab9-43e2-9199-2f1df89df72e -->

Try each one before you open the answer.

1. <!-- q: exact id="160bfbad" answer="3" sigfigs="2" -->
   A tank with linear outlet resistance $R_f = 6$ s/m² receives a steady inflow of 0.5 m³/s. What is its steady level, in metres?

   <details><summary>Answer</summary>

   $h_{ss} = q_iR_f = 0.5 \times 6 = \mathbf{3.0}$ m.

   </details>

2. <!-- q: exact id="bced8000" answer="12" -->
   An orifice obeys $q_o = 0.5\sqrt{h}$. At an operating level $h_0 = 9$ m, what is the linearised resistance $R_f = 1/(dq_o/dh)$, in s/m²?

   <details><summary>Answer</summary>

   $dq_o/dh = 0.5/(2\sqrt{9}) = 0.5/6$, so $R_f = 6/0.5 = \mathbf{12}$ s/m².

   </details>

3. <!-- q: open id="4575b01f" -->
   A tank model was linearised at $h_0 = 4$ m and then used to predict the level after the tank was nearly emptied and refilled from empty. Why is the prediction untrustworthy, and what would you do instead?

   <details><summary>Answer</summary>

   The linearised resistance belongs to the neighbourhood of 4 m; near empty the true $dq/dh$ is much larger (the square-root curve steepens), so both gain and time constant are wrong there. Re-linearise at the new operating level, use several local models (gain scheduling, [[control-theory/10-modelling-8|lesson 10]]), or simulate the nonlinear balance directly as in the runnable check.

   </details>

## Check your understanding: worked problems
<!-- bite: ad586daf-d1cd-44b7-9be2-ad3b433ad54b -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="f7f993c8" answer="12" -->
   A tank has area $A = 3$ m² and linear outlet resistance $R_f = 4$ s/m². What is its time constant, in seconds?

   <details><summary>Answer</summary>

   $\tau = AR_f = 3 \times 4 = \mathbf{12}$ s.

   </details>

2. <!-- q: exact id="582fcd45" answer="2.53" sigfigs="3" -->
   A tank starts empty and its level settles at 4 m with time constant 15 s after an inflow step. What is the level at $t = 15$ s, in metres?

   <details><summary>Answer</summary>

   One time constant covers 63.2% of the rise: $h(15) = 4(1 - e^{-1}) = 4 \times 0.632 = \mathbf{2.53}$ m — not the settled 4 m.

   </details>

## Before moving on
<!-- bite: c99d7c69-1339-40e9-94e4-e69f649a8201 -->

You can model a heated body and a tank as the same first-order lag, combine leak paths, and linearise an orifice outflow about its operating level. **Next:** [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]], which joins all these models — car, circuit, motor, tank — into loops by pure algebra.

## Related
<!-- bite: e1381617-886b-408a-94ae-3ce2cd46242e -->

- Previous: [[control-theory/11-modelling-9|11 — Modelling 9: Thermal Systems]] — thermal resistance and capacitance, and the same first-order lag in heat, fluid and electrical systems.
- [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]]: the RC lag this lesson renames twice.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 085e3bf1-b5f2-4259-a95d-5d5bc777c529 -->

**Level:** Intermediate. **Covers:** Liquid-level and fluid-flow models, including linearising a tank with an orifice outlet.

**Where it sits:** lesson 12 of 122, part 10 of 10 on modelling, between linearisation (07) and block diagrams (09).

Planned from the SSG 435 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_sweep.py`; the runnable check was extracted and run with the output shown.
