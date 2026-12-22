---
id: 956260cb-e6c5-4db4-bee6-5ae711c93fc6
---

# Modelling 4: Electrical Circuits, Worked

**An electrical circuit model is the transfer function you get by writing a circuit's impedances, meshes and op-amp stages as equations.**

## Before you start
<!-- bite: 52dcdca4-6342-49ba-8c0c-d8a47444b29f -->

You should have read [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]], which covered transfer functions of circuits from impedances, mesh analysis and op-amps, and why loading stops stages simply multiplying. This lesson carries straight on from it.

## What an electrical circuit model is
<!-- bite: 7aa14bca-2d36-496b-925d-5b71918b84d0 -->

Modelling 3 gave you impedances, meshes, op-amps and loading. Can you use them on circuits with fresh values, where nothing is equal to 1?

## Worked example 1: output across the resistor — a high-pass in disguise
<!-- bite: 2081ee06-0249-4987-b309-b3387d3b02b1 -->

**Formula.** Voltage divider with the output across $R$: $\dfrac{V_R}{V_i} = \dfrac{R}{R + 1/(Cs)} = \dfrac{RCs}{RCs + 1}$.

**Knowns:** $R = 2$ kΩ and $C = 100$ μF in series, input a 5 V step. **Want:** the transfer function, the time constant, and the output at one time constant $= ?$

## Worked example 1 continued: output across the resistor — a high-pass in disguise
<!-- bite: 5dfd0664-9f9a-4009-b6fc-27d743742fb0 -->


**Put in the values:** $RC = 2000 \times 100 \times 10^{-6} = \mathbf{0.2}$ s — note the slip this invites: kilohms times microfarads is milliseconds, so $2 \times 100 = 200$ ms $= 0.2$ s, not 200,000 of anything. So $V_R/V_i = \mathbf{0.2s/(0.2s + 1)}$, with a zero at the origin: DC gain is **0**, because the capacitor charges up and blocks the steady input. For a 5 V step the resistor initially takes the whole jump, then the capacitor takes over: $v_R = 5e^{-5t}$, which is $\mathbf{1.84}$ V at $t = RC = 0.2$ s and nearly zero by 1 s. Same two components as a low-pass, opposite output terminal, opposite character.

![A series RC circuit with R equals 2 kilohm and C equals 100 microfarad, time constant 0.2 seconds, output taken across the resistor. A 5 volt step appears across the resistor at once, then decays, reaching 1.84 volts at 0.2 seconds and almost zero by 1 second. The capacitor blocks the steady signal, so the DC gain is zero.](images/sweep-w29-04-rc-highpass.svg)

## Worked example 2: a non-inverting PI circuit, no sign flip to undo
<!-- bite: 7f5ab2b4-69a5-45a3-92da-c1abb8f8199a -->

**Formula.** Non-inverting gain $\dfrac{V_o}{V_i} = 1 + \dfrac{Z_2}{Z_1}$ with $Z_2 = R_2 + 1/(Cs)$ and $Z_1 = R_1$: $\dfrac{V_o}{V_i} = \left(1 + \dfrac{R_2}{R_1}\right) + \dfrac{1}{R_1Cs}$.

**Knowns:** $R_1 = 10$ kΩ, $R_2 = 10$ kΩ, $C = 100$ μF. **Want:** the gains $K_p$ and $K_i$, and the output 4 s after a 1 V step $= ?$

## Worked example 2 continued: a non-inverting PI circuit, no sign flip to undo
<!-- bite: 2dbe37fa-ecd8-4a50-808f-3b0ad75cef5c -->


**Put in the values:** $K_p = 1 + 10/10 = \mathbf{2}$ and $K_i = 1/(R_1C) = 1/(10\,000 \times 0.0001) = \mathbf{1}$ per second, so $V_o/V_i = 2 + 1/s$. The 1 V step jumps the output to $2 \times 1 = \mathbf{2}$ V at once (the resistor $R_2$ path), then the capacitor path climbs at $1 \times 1 = 1$ V per second: $\mathbf{6}$ V at 4 s. Unlike the inverting PI above, there is no minus sign for a second amplifier to remove — the price is that the $+1$ from the non-inverting formula is baked into $K_p$, so $K_p$ can never fall below 1 with passive $R_2$.

![A non-inverting op-amp PI circuit with R1 equals 10 kilohm, feedback of R2 equals 10 kilohm in series with C equals 100 microfarad. Its gain is 2 plus 1 over s. For a 1 volt step the output jumps to 2 volts at once and then climbs by 1 volt every second, reaching 6 volts at 4 seconds, with no sign flip.](images/sweep-w29-04-noninverting.svg)

## Worked example 3: loading, with fresh component values
<!-- bite: e7cb1c7d-af13-4f58-b1aa-eefbf870d53b -->

**Formula.** Two identical directly-coupled RC stages: write both node equations (as in "Loading" above) to get $V_o/V_i = 1/(R^2C^2s^2 + 3RCs + 1)$. The product of the single-stage functions would be $1/(RCs + 1)^2$.

**Knowns:** $R = 2$ Ω and $C = 1$ F in each stage. **Want:** both transfer functions, the real poles, and each one's half-way time $= ?$

## Worked example 3 continued: loading, with fresh component values
<!-- bite: d6e09616-ed3a-451d-aa09-f8be4259babe -->


**Put in the values:** $RC = 2$, so the real circuit is $\mathbf{1/(4s^2 + 6s + 1)}$ with poles $(-6 \pm \sqrt{20})/8 = \mathbf{-0.19}$ and $\mathbf{-1.31}$. The product of singles claims $1/(4s^2 + 4s + 1)$, double pole at $-0.5$. Step both: the product reaches half way at **3.36 s**, the real (loaded) circuit at **4.45 s**. Loading again dragged a pole toward the origin — here to $-0.19$ — and the response with it. Fresh numbers, same lesson: never multiply blocks whose output is being pulled by what they drive.

![Two cascaded RC stages with R equals 2 ohm and C equals 1 farad each. The real circuit is 1 over (4 s squared plus 6 s plus 1), poles at minus 0.19 and minus 1.31, reaching half way at 4.45 seconds. The wrong product of two separate stages would reach half way at 3.36 seconds.](images/sweep-w29-04-loaded.svg)

## Worked example 4: mesh analysis with nothing equal to 1
<!-- bite: d65addb4-1e11-4fbb-a738-1def9df5294c -->

**Formula.** Mesh equations $\begin{bmatrix}R_1 + Ls & -Ls \\ -Ls & Ls + R_2 + 1/(Cs)\end{bmatrix}\begin{bmatrix}I_1 \\ I_2\end{bmatrix} = \begin{bmatrix}V \\ 0\end{bmatrix}$, then Cramer's rule for $I_2$, multiplying top and bottom by $s$ to clear the $1/(Cs)$.

**Knowns:** $R_1 = 2$ Ω, $R_2 = 1$ Ω, $L = 1$ H (shared), $C = 0.5$ F. **Want:** $I_2/V = ?$ and its poles $= ?$

## Worked example 4 continued: mesh analysis with nothing equal to 1
<!-- bite: aab2bcff-8d1f-4d5d-9895-5471d442b1b3 -->


**Put in the values:** $\Delta \cdot s = (2 + s)(s^2 + s + 2) - s^3 = \mathbf{3s^2 + 4s + 4}$, and Cramer's rule gives $I_2/V = Ls/\Delta = \mathbf{s^2/(3s^2 + 4s + 4)}$. The poles solve $3s^2 + 4s + 4 = 0$: $s = \mathbf{-0.67 \pm 0.94j}$, a damped ring. And the $s^2$ numerator still says what the all-ones example said: $I_2$ settles to zero for a step, because the capacitor in loop 2 blocks steady current.

![Mesh analysis on a two-loop circuit with R1 equals 2 ohm, a shared inductor L equals 1 henry, R2 equals 1 ohm and C equals 0.5 farad. Mesh currents I1 and I2 both go clockwise. The determinant times s is 3 s squared plus 4 s plus 4, so I2 over V equals s squared over (3 s squared plus 4 s plus 4), poles at minus 0.67 plus or minus 0.94j.](images/sweep-w29-04-mesh.svg)

## Common pitfalls
<!-- bite: 80a6e726-7fe8-4789-ab71-eb298c94c25f -->

1. **Forgetting impedance of a capacitor is $1/(Cs)$.** Not $Cs$.
2. **Dropping the minus sign on shared components** in mesh equations.
3. **Multiplying loaded stages.** Write the full circuit equations or add a buffer.
4. **Forgetting the inverting amplifier's minus sign.**
5. **Unit slips in $RC$ and $R_1C$.** kΩ × μF = ms, and $1/(RC)$ needs seconds: $R_1 = 10$ kΩ with $C = 100$ μF gives $K_i = 1$, not 1000 (worked example 2).
6. **Believing an ideal op-amp's ramp forever.** Worked example 2's output climbs without limit on paper; a real amplifier saturates at its supply rails within seconds. The transfer function describes the circuit only while it is unsaturated.

## Limits: ideal components, real circuits
<!-- bite: 19ee46c3-b946-42b5-8305-62a459cf54b8 -->

- **Ideal $L$ and $C$ have no losses.** Real inductors have winding resistance and capacitors leak; at low frequencies and long times those move the poles this lesson computes.
- **Op-amps saturate and slew.** The gain formulas hold only inside the supply rails and below the slew-rate limit — check the output a worked example predicts against both.
- **Loading cuts both ways.** A stage that must drive a heavy load is not described by its unloaded transfer function, whether the load is a second RC stage or the next system in the chain.

## Check your understanding: worked problems
<!-- bite: 877adadc-1108-418a-b20a-271998cd1248 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="1efc7e49" answer="0.5" sigfigs="2" -->
   A series RC circuit has $R = 5$ kΩ and $C = 100$ μF, output across the capacitor. What is its time constant, in seconds?

   <details><summary>Answer</summary>

   $RC = 5000 \times 100 \times 10^{-6} = \mathbf{0.50}$ s.

   </details>

2. <!-- q: exact id="48694f5e" answer="0" -->
   For that same circuit (output across the capacitor), what is the DC gain $V_o/V_i$ at $s = 0$?

   <details><summary>Answer</summary>

   $V_o/V_i = 1/(RCs + 1)$ across the capacitor, so at $s = 0$ the gain is $\mathbf{1}$: once charging stops there is no current, hence no drop across $R$, and the capacitor holds the whole input. (Across the _resistor_ the same circuit's gain $RCs/(RCs + 1)$ would be 0 at DC — worked example 1.)

   </details>

3. <!-- q: exact id="f4776b0c" answer="4" -->
   A non-inverting op-amp has $R_1 = 20$ kΩ and a feedback resistor $R_2 = 60$ kΩ (no capacitor). What is its gain?

   <details><summary>Answer</summary>

   $1 + Z_2/Z_1 = 1 + 60/20 = \mathbf{4}$.

   </details>

4. <!-- q: gap id="3a6df3b1" answers="4;2" -->
   An inverting PI op-amp has $R_1 = 50$ kΩ, feedback $R_2 = 200$ kΩ in series with $C = 10$ μF. Its $K_p = $ ___ and $K_i = $ ___ per second.

   <details><summary>Answer</summary>

   $K_p = 200/50 = \mathbf{4}$; $K_i = 1/(50\,000 \times 10 \times 10^{-6}) = 1/0.5 = \mathbf{2}$ per second.

   </details>

5. <!-- q: mcq id="cc39a480" -->
   Two identical RC low-pass stages ($R = C = 1$) are connected directly, output across the second capacitor. What is the true transfer function?

   - [ ] $1/(s + 1)^2$
   - [x] $1/(s^2 + 3s + 1)$
   - [ ] $1/(s^2 + s + 1)$
   - [ ] $1/(2s + 1)$

   <details><summary>Answer</summary>

   $1/(s^2 + 3s + 1)$: the second stage loads the first, so the product of single-stage functions is wrong (worked example 3 shows the same effect with $R = 2$).

   </details>

## Before moving on
<!-- bite: 81ddddc3-54a7-427a-a517-3ffe6dfe3c9b -->

You can find any linear circuit's transfer function from impedances. **Next:** [[control-theory/07-modelling-5|07 — Modelling 5: Translational Mechanical Systems]], the same idea for masses, springs and dampers.

## Related
<!-- bite: 7372ebad-87c2-43ce-9f85-6b25a7728fa3 -->

- Previous: [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]] — transfer functions of circuits from impedances, mesh analysis and op-amps, and why loading stops stages simply multiplying.
- [[hardware/01-electricity|Hardware: Electricity]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 1e08e511-29b8-413d-8f06-904bf0fa6586 -->

**Level:** Intermediate. **Covers:** Four circuits worked from start to finish: a hidden high-pass, a non-inverting PI, loading and a two-loop network.

**Where it sits:** lesson 6 of 122, part 4 of 10 on modelling.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University: chapter 3 (sections 2 and 3, examples 1 to 4) and chapter 6 (section 6); worked circuits after N. S. Nise, *Control Systems Engineering*. Numbers checked in `scripts/diagrams/control_theory.py`; new worked-example pictures and their numbers from `scripts/diagrams/control_sweep.py`.
