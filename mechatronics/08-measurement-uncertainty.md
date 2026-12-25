---
id: 8d902387-1c2f-4c29-9e9d-ee12762cc880
---

# Measurement Uncertainty and Error Propagation

**Error propagation is the method for working out how much uncertainty a calculated result carries, from the uncertainties in the measurements it was calculated from.**

If your tape measure is a little off and you use it to work out the area of a room, the area is off too — and by more than you might think, because the error goes in twice. This lesson shows how to put a number on that.

## Before you start
<!-- bite: a361e598-3ced-4bb9-b59b-a038243cc45b -->

You should know what accuracy and error mean ([[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]). You need powers, square roots and, for the general formula, partial derivatives (differentiating with respect to one variable while holding the others fixed).

After this lesson you will be able to:

1. state the error-propagation rule in words, then as a formula;
2. use the power rule to find the uncertainty in a product or quotient of measurements;
3. find which measurement contributes most to the uncertainty (the "component error").

## What error propagation is
<!-- bite: eaa7ad1a-a015-419e-b096-dd61c9b842ce -->

No measurement is exact. A mass is "200 ± 0.01 g": the true value is probably within 0.01 g of 200. When you feed several such measurements into a formula, each one's uncertainty flows through the formula into the answer. **Error propagation** is the bookkeeping for that flow.

The running example is the exam's **mobile-robot speed controller**, where the rotational speed is worked out from a force, a mass and a radius:

$$\omega = \sqrt{\frac{F}{m\,r}}$$

Each of F, m and r has an uncertainty. How sure can we be of ω?

## Seeing error propagation
<!-- bite: be53942d-f79f-48bb-a30e-bda935685d36 -->

Three measured inputs, each with its own uncertainty, flow into one calculated result. Error propagation is working out how big the result's uncertainty is.

![Error propagation for the robot's speed, omega = square root of F over m r. Three measured inputs flow into one result: the force F = 500 N plus or minus 0.1 percent, the mass m = 200 g plus or minus 0.005 percent and the radius r = 25 mm plus or minus 0.04 percent. Each one's uncertainty, multiplied by its power of one half, flows into omega = 316.23 rad/s, whose combined uncertainty is 0.054 percent, plus or minus 0.17 rad/s](images/sweep-error-flow.svg)

## Think of it like this
<!-- bite: 7b43ea7d-8494-4882-8d84-c0a27f251f5a -->

You are baking, and the recipe has three cups — flour, sugar, milk — each measured a bit roughly. If the flour cup is a bit wrong, the cake is a bit wrong. If all three are a bit wrong, the cake is more wrong — but usually not as wrong as if every mistake went the same way, because some mistakes cancel others out. And a mistake in the ingredient you use *lots* of matters more than one in a pinch of salt.

**Where the analogy stops working.** In the formula, "using lots" is not about quantity but about the **power** a variable is raised to: a variable that is squared doubles its share of the error, even if it is a small number.

## The rule, in words and in symbols
<!-- bite: f8dcd8f6-421c-41df-91cc-1ce9ec54b638 -->

Each measurement contributes an amount to the result's uncertainty equal to **how sensitive the result is to that measurement** (the partial derivative) **times that measurement's uncertainty**. Because the separate errors are independent and partly cancel, the contributions are combined by **squaring, adding and taking the square root** — the root-sum-square.

For a result R calculated from measurements x₁, x₂, …, xₙ with uncertainties δx₁, δx₂, …, δxₙ:

$$\delta R = \sqrt{\left(\frac{\partial R}{\partial x_1}\delta x_1\right)^2 + \left(\frac{\partial R}{\partial x_2}\delta x_2\right)^2 + \cdots + \left(\frac{\partial R}{\partial x_n}\delta x_n\right)^2}$$

This is often called the Kline–McClintock equation.

## Seeing root-sum-square
<!-- bite: 7ffa23d0-02e8-49d9-bfed-6cc86c33666f -->

The rule adds independent contributions like the sides of a right-angled triangle, using worked example 1's numbers: the combined side is shorter than the plain sum, because the errors partly cancel.

![Root-sum-square as a right-angled triangle. The force term, 5 parts in ten thousand, is drawn along the bottom; the radius term, 2 parts in ten thousand, is drawn at right angles to it; the mass term, 0.25, is too small to see. The combined uncertainty is the long side, 5.39 parts in ten thousand, which is less than the 7.25 you would get by simply adding them, because independent errors partly cancel](images/sweep-rss-triangle.svg)

## The power rule shortcut
<!-- bite: d632c455-8812-4d0d-a6af-916e3238c62b -->

Most mechatronics formulas are products and quotients of powers, like ω = F^½ m^-½ r^-½. For those, the partial derivatives simplify to a neat rule: **the relative uncertainty of the result is the root-sum-square of each measurement's relative uncertainty, multiplied by its power.**

If $R = k \cdot x^a \cdot y^b \cdot z^c$, then

$$\frac{\delta R}{R} = \sqrt{\left(a\frac{\delta x}{x}\right)^2 + \left(b\frac{\delta y}{y}\right)^2 + \left(c\frac{\delta z}{z}\right)^2}$$

The sign of a power does not matter (it is squared), and a constant k carries no uncertainty. Relative uncertainty means uncertainty divided by the value, often written as a percentage.

## Worked example 1: the robot's speed — the values
<!-- bite: 19c49b67-5e5c-46be-b22a-62ecf2d224b1 -->

From the exam: m = 200 ± 0.01 g, r = 25 ± 0.01 mm, F = 500 N ± 0.1 %. Find the uncertainty in ω.

**Step 1 — the value of ω, in SI units.** m = 0.200 kg, r = 0.025 m:

$$\omega = \sqrt{\frac{500}{0.200 \times 0.025}} = \sqrt{100\,000} = 316.23\ \text{rad/s}$$

**Step 2 — relative uncertainty of each measurement.**

1. Force: δF/F = 0.1 % = 0.001.
2. Mass: δm/m = 0.01 / 200 = 0.00005.
3. Radius: δr/r = 0.01 / 25 = 0.0004.

Notice the units cancel inside each ratio, so you can use grams and millimetres there.

## Seeing the three contributions
<!-- bite: 26b5f266-771c-41fe-aa0f-a157fead0fa9 -->

Each bar is one measurement's term, its relative uncertainty times its power of ½. The force dominates; the next bite combines them into 0.054%.

![Each measurement's contribution to the uncertainty in omega, as a percentage: the force 0.05 percent, the radius 0.02 percent, the mass 0.0025 percent, and combined by root-sum-square 0.054 percent. The force dominates; the mass hardly matters](images/sweep-omega-contributions.svg)

## Worked example 1: combining the terms
<!-- bite: 58eb3cb0-4fe7-4369-9a6d-df39ad1d7224 -->

**Step 3 — multiply by the powers.** ω = F^½ m^-½ r^-½, so each power is ½:

1. Force: ½ × 0.001 = 0.0005
2. Mass: ½ × 0.00005 = 0.000025
3. Radius: ½ × 0.0004 = 0.0002

**Step 4 — root-sum-square.**

$$\frac{\delta\omega}{\omega} = \sqrt{0.0005^2 + 0.000025^2 + 0.0002^2} = 5.39\times10^{-4} = 0.054\ \%$$

**Step 5 — absolute uncertainty.** δω = 316.23 × 5.39 × 10⁻⁴ = 0.17 rad/s.

So **ω = 316.23 ± 0.17 rad/s**. The force's uncertainty is the biggest contributor; the mass hardly matters.

## Worked example 1: the worst-case method
<!-- bite: eede9418-c719-4bb8-8c1d-11e3ef33b7a3 -->

*A note on the worst case.* Some lecturers add the terms directly instead of root-sum-square: 0.0005 + 0.000025 + 0.0002 = 0.0725 %, giving ±0.23 rad/s. That assumes every error pushes the same way. State which method you use; root-sum-square is the standard for independent errors.

## Worked example 2: the dosing valve — setting up
<!-- bite: 568213b1-022f-4246-bf78-1b6247be790a -->

From the 2024/25 exam: a team finds the discharge coefficient of a valve's orifice experimentally from

$$C_q = \frac{W}{t\,\rho\,A\sqrt{2gh}}, \qquad A = \frac{\pi d^2}{4}$$

with $W = 200 \pm 0.23$ kg, $t = 500 \pm 2$ s, $\rho = 1000$ kg/m³ (exact), $d = 1.25 \pm 0.11$ m, $g = 9.81 \pm 0.11$ m/s², $h = 3.66 \pm 0.003$ m. Find $C_q$ and its component errors.

**The value.** A = π(1.25)²/4 = 1.2272 m² and √(2 × 9.81 × 3.66) = 8.474 m/s, so

$$C_q = \frac{200}{500 \times 1000 \times 1.2272 \times 8.474} = 3.85\times10^{-5}$$

**The powers.** Substituting $A$, $C_q \propto W^1 t^{-1} \rho^{-1} d^{-2} g^{-1/2} h^{-1/2}$. The diameter is **squared**, because area goes as $d^2$.

## Seeing the dosing-valve experiment
<!-- bite: dec0babe-c2f2-4675-a19b-d260b1c187e1 -->

Every symbol in the formula is on the picture: the head h drives water through the orifice of diameter d, and W kilograms are collected in t seconds.

![The dosing-valve experiment: a tank holds water at a head h = 3.66 m above an orifice of diameter d = 1.25 m; water leaves through the orifice at about the square root of 2 g h, 8.47 m/s, and a mass W = 200 kg is collected in a time t = 500 s. The discharge coefficient compares the flow measured with the ideal flow, rho A times root 2 g h](images/sweep-dosing-setup.svg)

## Worked example 2: the component errors
<!-- bite: 3f3de8df-fe84-4395-8b74-2a42ca6b7935 -->

Each **component error** is a measurement's relative uncertainty times its power:

1. Diameter: 2 × 0.11/1.25 = 0.176 (17.6 %)
2. Gravity: ½ × 0.11/9.81 = 0.0056 (0.56 %)
3. Time: 1 × 2/500 = 0.0040 (0.40 %)
4. Weight: 1 × 0.23/200 = 0.00115 (0.11 %)
5. Head: ½ × 0.003/3.66 = 0.00041 (0.04 %)

Root-sum-square: $\delta C_q / C_q = \sqrt{0.176^2 + 0.0056^2 + 0.0040^2 + 0.00115^2 + 0.00041^2} = 0.176 = 17.6\%$, so $\delta C_q = 3.85 \times 10^{-5} \times 0.176 = 6.8 \times 10^{-6}$.

**$C_q = (3.85 \pm 0.68) \times 10^{-5}$.**

## Seeing which measurement matters
<!-- bite: 178bcc34-e479-447a-9c47-7b400281178f -->

The chart shows the component errors side by side:

![Horizontal bar chart of each variable's contribution to the uncertainty in the discharge coefficient C_q: the orifice diameter dominates at about 17.6 percent while the rest are under 1 percent, and the combined uncertainty is 17.6 percent](images/mecha-uncertainty-contributions.svg)

The diameter swamps everything: its own uncertainty is large (8.8 %) *and* it is squared. The practical lesson is the real point of the exercise — to improve $C_q$, measure the diameter better. Spending money on a better stopwatch or scale changes almost nothing.

## When the formula is not a product of powers
<!-- bite: 5c013229-1bed-4370-b008-673e399fe221 -->

The power rule only works for products and quotients. The 2023/24 exam's RLC impedance has a **sum** inside a root:

$$Z = \sqrt{R^2 + (X_L - X_C)^2}, \qquad X_L = \omega L,\quad X_C = \frac{1}{\omega C}$$

with $R = 2$ kΩ, $L = 0.8$ H, $C = 5$ µF, each ± 5 %. The question gives no frequency, so assume 50 Hz mains ($\omega = 314.16$ rad/s) and say so. Then $X_L = 251.3\ \Omega$ and $X_C = 636.6\ \Omega$, so $X_L - X_C = -385.3\ \Omega$ and $Z = 2036.8\ \Omega$.

## The impedance by partial derivatives
<!-- bite: 4328ec2f-a2b8-4379-9986-780056548a23 -->

Use the general formula. With $D = X_L - X_C$, the sensitivities are $\partial Z/\partial R = R/Z = 0.982$ and $\partial Z/\partial X_L = -\partial Z/\partial X_C = D/Z = -0.189$. Five per cent of each gives $\delta R = 100\ \Omega$, $\delta X_L = 12.57\ \Omega$, $\delta X_C = 31.83\ \Omega$:

$$\delta Z = \sqrt{(0.982 \times 100)^2 + (0.189 \times 12.57)^2 + (0.189 \times 31.83)^2} = 98.4\ \Omega$$

So **Z = 2037 ± 98 Ω**, about 4.8 %. The resistance dominates, because R is far bigger than the net reactance.

## Seeing the impedance triangle
<!-- bite: b6305a24-a97b-4342-aa8f-ea2256dae2f1 -->

Z is the long side of a triangle whose other sides are R and the net reactance. R is nearly as long as Z, which is why its sensitivity, R/Z = 0.982, is close to 1 and its uncertainty dominates.

![The RLC impedance as a right-angled triangle at 50 hertz: the resistance R = 2000 ohms along the bottom, the net reactance X_L minus X_C = minus 385.3 ohms at right angles, and the impedance Z = 2036.8 ohms as the long side. Because R is so much longer than the reactance, Z is nearly equal to R, which is why the resistance dominates the uncertainty](images/sweep-impedance-triangle.svg)

## Worked example 3: electrical power, where a square wins
<!-- bite: c5cc8e07-9f38-49cf-9a84-e7096b6fba95 -->

A fresh power-rule case, with a squared variable — the shape that surprises people.

**Formula.** $P = V^2 / R$, so $P \propto V^2 R^{-1}$ and the power rule applies with powers $2$ and $-1$:

$$\frac{\delta P}{P} = \sqrt{\left(2\frac{\delta V}{V}\right)^2 + \left(1\frac{\delta R}{R}\right)^2}$$

**Knowns:** $V = 12\ \text{V} \pm 2\ \%$, $R = 48\ \Omega \pm 3\ \%$. **Want:** $P$ and $\delta P = ?$

**Put in the values:** $P = 12^2 / 48 = 3\ \text{W}$. Component errors: voltage $2 \times 2\ \% = 4\ \%$, resistance $1 \times 3\ \% = 3\ \%$, combined $\sqrt{4^2 + 3^2} = 5\ \%$, so $\delta P = 3 \times 0.05 = \mathbf{0.15\ \text{W}}$ and $\mathbf{P = 3.00 \pm 0.15\ \text{W}}$. The voltage wins although its own percentage is smaller — it is squared, and the square doubles its share.

## Seeing worked example 3
<!-- bite: 42dd626d-bde5-4f81-a4c4-6eb014b16631 -->

![Worked example 3: power P = V squared / R is 3 W; the voltage term contributes 4 percent and the resistance 3 percent, combining to 5 percent, so P = 3.00 plus or minus 0.15 W](images/model-power-we3.svg)

## Worked example 4: parallel resistors, partial derivatives again
<!-- bite: 74df7458-6b37-40f8-8505-4c051fc50fe3 -->

**Formula.** Two resistors in parallel combine as $R_p = 1 / (1/R_1 + 1/R_2)$ — a sum of reciprocals, so the power rule does not apply. Use the general rule. Differentiating gives the sensitivities $\partial R_p / \partial R_1 = (R_p / R_1)^2$ and $\partial R_p / \partial R_2 = (R_p / R_2)^2$.

**Knowns:** $R_1 = R_2 = 100\ \Omega$, each $\pm 5\ \Omega$. **Want:** $R_p$ and $\delta R_p = ?$

**Put in the values:** $R_p = 1 / (1/100 + 1/100) = 50\ \Omega$. Each sensitivity is $(50/100)^2 = 0.25$, so each term is $0.25 \times 5 = 1.25\ \Omega$, and $\delta R_p = \sqrt{1.25^2 + 1.25^2} = \mathbf{1.77\ \Omega}$. So $\mathbf{R_p = 50.0 \pm 1.77\ \Omega}$, about $3.5\ \%$ — better than either resistor's $5\ \%$, because paralleling averages the errors down.

## Seeing worked example 4
<!-- bite: a79485a4-5f0f-4ee2-9c68-3ebd0e455d08 -->

![Worked example 4: two 100 ohm resistors in parallel, each plus or minus 5 ohms, give 50 ohms; each sensitivity is 0.25, each term 1.25 ohms, combined uncertainty 1.77 ohms](images/model-parallel-we4.svg)

## Worked example 5: a plain sum uses absolute uncertainties
<!-- bite: 9047ce0a-23b5-452f-8cce-76ea4c49fbc1 -->

**Formula.** For a sum $S = x + y + z$ every partial derivative is $1$, so the general rule becomes $\delta S = \sqrt{\delta x^2 + \delta y^2 + \delta z^2}$ — with the *absolute* uncertainties, because the result is a sum in the same units.

**Knowns:** $x = 10 \pm 0.2$, $y = 20 \pm 0.3$, $z = 30 \pm 0.4$ (same units). **Want:** $S$ and $\delta S = ?$

**Put in the values:** $S = 60$, and $\delta S = \sqrt{0.2^2 + 0.3^2 + 0.4^2} = \sqrt{0.29} = \mathbf{0.54}$. So $\mathbf{S = 60 \pm 0.54}$. The slip this guards against: converting to percentages here. Percentages belong to products and quotients; adding metres to metres adds their absolute errors.

## Seeing worked example 5
<!-- bite: c49cd72d-8ebe-4a2e-80f3-e2604a2e9985 -->

![Worked example 5: the sum 10 + 20 + 30 = 60 with absolute uncertainties 0.2, 0.3 and 0.4 combines to plus or minus 0.54 by root-sum-square](images/model-sum-we5.svg)

## Terms used in error propagation
<!-- bite: b462a05a-8034-47e5-bad2-3265ae01e724 -->

1. **Uncertainty**: this is the range around a measured value within which the true value probably lies, written "value ± uncertainty".
2. **Relative uncertainty**: this is the uncertainty divided by the value, often given as a percentage. It lets you compare uncertainties of things with different units.
3. **Error propagation**: this is working out the uncertainty in a calculated result from the uncertainties of its inputs.
4. **Root-sum-square**: this is combining independent contributions by squaring each, adding them and taking the square root. It allows for errors partly cancelling.
5. **Component error**: this is the share of the result's uncertainty that comes from one particular measurement.

## Common pitfalls and traps
<!-- bite: 8d75beec-de0f-4282-911e-a9a657e779bb -->

- **Forgetting the power.** A squared diameter contributes twice its relative uncertainty; a square root contributes half.
- **Adding absolute uncertainties of different units.** Grams and newtons cannot be added. Use relative uncertainties, or the partial-derivative formula.
- **Using the power rule on a sum.** It only works for products and quotients — use partial derivatives for Z.
- **Forgetting to convert the final answer back.** The power rule gives δR/R; multiply by R to get δR.
- **Not stating assumptions.** If the question leaves out a value (the frequency), assume a sensible one and say so.
- **Using percentages on a sum (or absolutes on a product).** Sums add absolute uncertainties (worked example 5); products and quotients work in relative ones (worked examples 1–3). Picking the wrong kind is now a named slip, because between them they cover most exam formulas.

## Limits: what root-sum-square quietly assumes
<!-- bite: ee6b0e9d-0dca-4a3f-9fd7-e185bcfe55a1 -->

- **Independent errors.** Root-sum-square assumes the mistakes do not march together. If one cause moves two measurements the same way (the same warm room lengthening both tapes), the true uncertainty sits between the root-sum-square and the worst-case sum — state which you assumed.
- **Small uncertainties.** The partial-derivative rule is a straight-line approximation around the measured values. It is sound for the few-percent uncertainties in this lesson and gets shaky for large ones.
- **$\pm$ is a statement, not a guarantee.** A "$\pm 2\ \%$" from a datasheet may be a worst case, a standard deviation or a typical figure. The propagation arithmetic is only as honest as the $\pm$ values fed into it.

## Check your understanding
<!-- bite: b75ac614-ead0-43de-8304-b00621c5f181 -->

Try each one before you open the answer.

1. <!-- q: exact id="b13cc2a5" answer="0.056001" sigfigs="2" -->
   A mobile robot's speed is ω = √(F/(m r)), with m = 150 ± 0.01 g, r = 20 ± 0.01 mm and F = 350 N ± 0.1 %. What is the relative uncertainty in ω, as a percentage?

   <details><summary>Answer</summary>

   Relative uncertainties: F 0.001, m 0.01/150 = 6.67 × 10⁻⁵, r 0.01/20 = 5 × 10⁻⁴. Times the power ½: 5 × 10⁻⁴, 3.33 × 10⁻⁵, 2.5 × 10⁻⁴. Root-sum-square: √(2.5 × 10⁻⁷ + 1.1 × 10⁻⁹ + 6.25 × 10⁻⁸) = 5.60 × 10⁻⁴ = 0.056 %.

   </details>

2. <!-- q: exact id="ac5bb34f" answer="0.19128" sigfigs="2" -->
   For the same robot (m = 150 ± 0.01 g, r = 20 ± 0.01 mm, F = 350 N ± 0.1 %, ω = √(F/(m r))), the relative uncertainty in ω is 5.60 × 10⁻⁴. What is the absolute uncertainty in ω, in rad/s?

   <details><summary>Answer</summary>

   ω = √(350 / (0.150 × 0.020)) = √116 667 = 341.57 rad/s. δω = 341.57 × 5.60 × 10⁻⁴ = 0.19 rad/s.

   </details>

3. <!-- q: exact id="2084262b" answer="3.60555" sigfigs="2" -->
   A result is q = x³ / y. The relative uncertainty of x is 1 % and of y is 2 %. What is the relative uncertainty of q, in percent?

   <details><summary>Answer</summary>

   Power rule: √((3 × 1)² + (1 × 2)²) = √(9 + 4) = √13 = 3.6 %.

   </details>

4. <!-- q: mcq id="204a8f79" -->
   Power is calculated as P = V² / R. The voltage is known to ± 2 % and the resistance to ± 3 %. Which measurement contributes more to the uncertainty in P?

   - [x] The voltage, contributing 4 %
   - [ ] The resistance, contributing 3 %
   - [ ] They contribute equally
   - [ ] The resistance, contributing 6 %

   <details><summary>Answer</summary>

   The voltage is squared, so its component is 2 × 2 % = 4 %; the resistance's is 1 × 3 % = 3 %. Total √(16 + 9) = 5 %.

   </details>

5. <!-- q: gap id="febac09e" answers="partial derivative|sensitivity|derivative;square root|root" -->
   In the general rule, each measurement's contribution is its ___ times its uncertainty, and the contributions are combined by squaring, adding and taking the ___.

   <details><summary>Answer</summary>

   The partial derivative (sensitivity of the result to that measurement), then the square root — the root-sum-square.

   </details>

6. <!-- q: open id="4a9da46b" -->
   An orifice's discharge coefficient is $C_q = W / (t \rho A \sqrt{2gh})$ with $A = \pi d^2/4$. The relative uncertainties are: W 0.1 %, t 0.4 %, d 5 %, g 1 %, h 0.2 % (ρ exact). Which measurement dominates the uncertainty of $C_q$, and what would you tell the experimenters to improve?

   <details><summary>Answer</summary>

   Component errors: W 0.1 %, t 0.4 %, d 2 × 5 = 10 %, g ½ × 1 = 0.5 %, h ½ × 0.2 = 0.1 %. The diameter dominates at 10 % (total ≈ √(100 + 0.16 + 0.25 + …) ≈ 10.0 %), because it has the largest relative uncertainty and it is squared. Tell them to measure the orifice diameter more precisely; improving the timer or scale would barely change the result.

   </details>

## Check your understanding: worked problems
<!-- bite: 3df3e8ee-3ea9-43de-b4b1-d5cc7e2e851a -->

Two longer ones, in the exam's style.

1. <!-- q: exact id="5da3208c" answer="10" tolerance="0.01" -->
   An RLC circuit's impedance is $Z = \sqrt{R^2 + (X_L - X_C)^2}$. At the operating frequency, $R = 1000\ \Omega$ and $X_L - X_C = 0\ \Omega$ (resonance). R has an uncertainty of ± 1 %, and the reactances' uncertainties may be ignored. What is the uncertainty in Z, in ohms?

   <details><summary>Answer</summary>

   At resonance Z = R = 1000 Ω, and ∂Z/∂R = R/Z = 1. So δZ = 1 × 0.01 × 1000 = 10 Ω.

   </details>

2. <!-- q: open id="683020d0" -->
   A torque is measured as T = F × L, with F = 40 ± 0.4 N and L = 0.50 ± 0.005 m. Find T and its uncertainty using the power rule, showing each component error.

   <details><summary>Answer</summary>

   T = 40 × 0.50 = 20 N·m. Relative uncertainties: F 0.4/40 = 1 %, L 0.005/0.50 = 1 %, each with power 1. δT/T = √(1² + 1²) = 1.41 %. δT = 20 × 0.0141 = 0.28 N·m. So T = 20.0 ± 0.28 N·m, with force and length contributing equally.

   </details>

3. <!-- q: exact id="0ede7616" answer="3.5355" sigfigs="2" -->
   Two resistors in parallel: $R_1 = R_2 = 200\ \Omega$, each $\pm 10\ \Omega$. Their parallel combination is $R_p = 1/(1/R_1 + 1/R_2)$. What is the uncertainty in $R_p$, in ohms? (Each sensitivity $\partial R_p/\partial R_i = (R_p/R_i)^2$.)

   <details><summary>Answer</summary>

   $R_p = 100\ \Omega$. Each sensitivity is $(100/200)^2 = 0.25$, so each term is $0.25 \times 10 = 2.5\ \Omega$, and $\delta R_p = \sqrt{2.5^2 + 2.5^2} = \mathbf{3.5\ \Omega}$ (root-sum-square, partial derivatives — not the power rule, which fails on a sum of reciprocals).

   </details>

4. <!-- q: exact id="6f4c35d4" answer="2.2361" sigfigs="2" -->
   Density is $\rho = m/V$ with $m = 2.00 \pm 0.02\ \text{kg}$ and $V = 0.500 \pm 0.010\ \text{m}^3$. What is the relative uncertainty in $\rho$, in percent?

   <details><summary>Answer</summary>

   Relative uncertainties: $m$ $0.02/2.00 = 1\ \%$, $V$ $0.010/0.500 = 2\ \%$, each power $1$. $\delta\rho/\rho = \sqrt{1^2 + 2^2} = \sqrt5 = \mathbf{2.2\ \%}$.

   </details>

## Before moving on
<!-- bite: 7d0a67b7-7474-4fd5-a685-6e8a7a553b6d -->

You are done when you can state the propagation rule in words, apply the power rule to a product of powers, use partial derivatives for a sum, and say which measurement dominates.

Recap: $\delta R = \sqrt{\sum (\partial R/\partial x_i \cdot \delta x_i)^2}$; for $R = k x^a y^b z^c$, $\delta R/R = \sqrt{(a\,\delta x/x)^2 + (b\,\delta y/y)^2 + (c\,\delta z/z)^2}$; powers multiply a measurement's share, so squared quantities dominate.

Section B continues with the sensors themselves, one measurand at a time.

**Next:** [[mechatronics/09-measuring-temperature|Measuring Temperature]] takes the performance numbers from this section to real devices: thermocouples, RTDs and thermistors, and the calculations each one asks of you. (Section C, modelling, still starts at [[mechatronics/13-mechanical-system-elements|lesson 13]] — it waits its turn.)

## Related
<!-- bite: b0cf99ba-50cf-4e83-89e1-25662ab49414 -->

- [[mechatronics/06-sensor-performance-characteristics|Sensor Performance Characteristics]]: where each measurement's uncertainty comes from.
- [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]]: picking sensors precise enough for the result you need.

## About this lesson
<!-- bite: e94cd797-0785-4f5f-a167-9b3c7ca9fc1b -->

**Level:** intermediate; uses powers, roots and partial derivatives. It covers the error-propagation rule, the power-rule shortcut, component errors, and partial derivatives for a formula with a sum. Worked examples are the exam's robot-speed and discharge-coefficient problems, and the RLC impedance with an assumed 50 Hz. It is in section B, before the four lessons on measuring temperature, vibration, pressure and designing a sensor system. All numbers are checked in `scripts/diagrams/mechatronics.py`.

**Source:** University of Lagos SSG 415 exam question banks (2025/26 and 2020/21 Question 3 on rotational-speed uncertainty; 2023/24 Question 3 on RLC impedance; 2024/25 Question 3 on the discharge coefficient) and the SSG 415 tutorial practice questions (Question 6).
