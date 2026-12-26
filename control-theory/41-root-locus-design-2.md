---
id: 92765bc3-3971-4919-89c1-8e1dcc276134
---

# Design by Root Locus 2: Lead and Lag, Worked

**A lead compensator adds phase to speed a loop up; a lag compensator adds low-frequency gain to cut its steady-state error.**

## Before you start
<!-- bite: 41379ebe-dd7f-43a7-b12b-0de22b5a6d9d -->

You should have read [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]], which covered reshaping the locus with lead and lag compensators to meet a specification. This lesson carries straight on from it.

## What lead and lag compensators are
<!-- bite: 1d0ef62b-5cb3-4681-be06-4f2267ba4646 -->

Design by Root Locus 1 designed a lead and a lag on one loop. Can you do both again from scratch on fresh numbers?

## Worked example 1: a lead design from an angle deficiency
<!-- bite: 089387d0-538a-4b91-944d-55778e13be7d -->

**Formula.** Deficiency $\theta_c = \sum\angle(\text{from plant poles at } s_d) - 180°$; the compensator must then satisfy $\angle(\text{from its zero}) - \angle(\text{from its pole}) = \theta_c$ at $s_d$, and the gain follows from the magnitude condition over all poles and zeros.

**Knowns:** $G(s) = K/(s(s+2)(s+8))$, unity feedback. The specification wants a dominant pole at $s_d = -2 + 4j$ (about $21\%$ overshoot from $\zeta = 0.447$, settling near $2$ s).

**Want:** the deficiency, a zero and pole that supply it, the total gain, and the other closed-loop poles $= ?$

## Worked example 1 continued: a lead design from an angle deficiency
<!-- bite: f30024cf-4b44-4e82-9257-a79cddf522c1 -->

**Put in the values:** angles from the poles at $0$, $-2$ and $-8$ to $s_d$ are $116.57°$, $90.00°$ and $33.69°$, totalling $240.26°$, so $\theta_c = \mathbf{60.26°}$. Choose the zero at $-3$: its angle at $s_d$ is $75.96°$, so the pole's angle must be $75.96 - 60.26 = 15.71°$, which places the pole at $\mathbf{-16.22}$ (its distance along the real axis is $4/\tan 15.71° = 14.22$ from $-2$). The magnitude condition over the four poles and one zero gives $K = \mathbf{462}$. The compensated closed loop has the designed pair at $-2 \pm 4j$ plus poles at $-3.75$ and $-18.47$: both far left of the design point, so the dominant pair still rules the response, as the picture shows.

![Lead design for K over s(s+2)(s+8) with target -2+4j: the uncompensated locus in grey misses the target, the compensated locus in blue with zero at -3 and pole at -16.2 passes through it at total gain 462.](images/ct-w31-25-we1-lead.svg)

## Worked example 2: a lag design that leaves the transient alone
<!-- bite: b27cf8bb-951d-485e-9357-7e191254a56b -->

**Formula.** Ratio $\beta = K_v\text{(wanted)}/K_v\text{(present)}$; place the zero at $1/T$ and the pole at $1/(\beta T)$ near the origin; check that the pair's net angle at the dominant pole is only a few degrees.

**Knowns:** $G(s) = K/(s(s+1)(s+3))$. On the $\zeta = 0.5$ line the locus is crossed at $s_d = -0.375 + 0.650j$ ($\omega_n = 0.75$) with $K = 1.83$, so $K_v = K/3 = 0.609$. The specification wants $K_v = 3$ with the same transient.

**Want:** $\beta$, the lag pair, the angle it adds at $s_d$, and the new dominant poles $= ?$

## Worked example 2 continued: a lag design that leaves the transient alone
<!-- bite: 3c184a35-5aac-4127-8e71-cbbb52a1c858 -->

**Put in the values:** $\beta = 3/0.609 = \mathbf{4.92}$. Choose $T = 20$: zero at $1/T = \mathbf{0.05}$, pole at $1/(\beta T) = \mathbf{0.0102}$. At $s_d$ the zero's angle minus the pole's angle is only $\mathbf{-2.74°}$, well under the $5°$ rule of thumb, so the locus at the dominant poles barely moves. With the gain left at $K = 1.83$ the new dominant pair is $-0.355 \pm 0.632j$ ($\zeta = 0.49$, against $0.50$ before), and $K_v$ becomes $3.0$ at low frequency: the ramp error drops fivefold while the step response is nearly unchanged. The price, visible in the picture's slow tail, is the extra pole near $-0.054$.

![Lag design on K/(s(s+1)(s+3)): the lag zero at -0.05 and pole at -0.0102 sit at the origin, add only -2.7 degrees at the dominant pair -0.375+0.650j, and multiply the velocity error constant by 4.92.](images/ct-w31-25-we2-lag.svg)

## Worked example 3: what one added pole costs
<!-- bite: c6d969e3-bacc-46b3-8adb-33ca9af65c0f -->

**Formula.** Routh ([[control-theory/23-stability-1|lesson 23]]) on each characteristic equation; asymptotes from the centroid rule of [[control-theory/36-root-locus-1|lesson 36]].

**Knowns:** a first-order loop $K/(s(s+2))$, which is stable for every $K > 0$ (its characteristic equation is $s^2 + 2s + K$). Now add one pole: $K/(s(s+2)(s+6))$, characteristic equation $s^3 + 8s^2 + 12s + K$.

**Want:** the new centroid and asymptotes, and the gain where stability is now lost $= ?$

## Worked example 3 continued: what one added pole costs
<!-- bite: 9589a21f-1244-406a-b380-0a317def521c -->

**Put in the values:** the centroid moves from $-1$ (two vertical asymptotes) to $(0 - 2 - 6)/3 = \mathbf{-2.67}$ with three asymptotes at $60°$, $180°$ and $300°$. Routh needs $8 \times 12 > K$, so the loop now goes unstable at $\mathbf{K = 96}$, crossing at $\omega = \sqrt{12} = \mathbf{3.464}$ rad/s. A loop that could not be made unstable by gain alone now can: that is the cost side of adding a pole, balanced against the steady-state benefit of an integrator in [[control-theory/36-root-locus-1|lesson 36]]'s warning.

![Adding a pole at -6 to K/(s(s+2)): the two-pole locus in grey has vertical asymptotes, the three-pole locus in blue has asymptotes at 60, 180 and 300 degrees from -2.67 and crosses the imaginary axis at 3.464j when K is 96.](images/ct-w31-25-we3-pole.svg)

## Building the lead with op-amps
<!-- bite: 3699fdbf-d813-45ce-a4a7-b59f3c1ab7e6 -->

A compensator on paper controls nothing. To build one, take two op-amps, four resistors and two capacitors.

![An op-amp lead compensator: R1 in parallel with C1 at the input, R2 in parallel with C2 as feedback, then a second op-amp with R3 and R4 that turns the sign back](images/ssg435-m1-opamp-lead.svg)

- **The first op-amp** has $R_1$ and $C_1$ side by side at its input, and $R_2$ and $C_2$ side by side as feedback. Its gain is $-Z_2/Z_1$.
- **The second op-amp** has a gain of $-R_4/R_3$. It turns the sign back to plus, and it sets the gain.

**Where the zero and the pole come from.** A resistor and a capacitor side by side have the impedance

$$Z = \frac{R}{1 + RCs} = \frac{1/C}{s + 1/(RC)}$$

Divide $Z_2$ by $Z_1$, and put in the second op-amp:

$$G_c(s) = \frac{R_4}{R_3}\cdot\frac{C_1}{C_2}\cdot\frac{s + 1/(R_1C_1)}{s + 1/(R_2C_2)}$$

So the **input** pair makes the zero, and the **feedback** pair makes the pole. It is a lead when the zero is the smaller number: $R_1C_1 > R_2C_2$. Swap that round, and the same circuit is a lag.

## Worked example 4: choosing the parts
<!-- bite: 35549118-8ab8-4a32-a17c-d1499278cd43 -->

Build $G_c(s) = 5\,\dfrac{s + 4}{s + 20}$ with two capacitors of 1 μF.

**What we know:** zero 4, pole 20, gain 5, $C_1 = C_2 = 10^{-6}$ F. **What we want:** $R_1 = ?$, $R_2 = ?$, $R_4/R_3 = ?$

$$\begin{aligned}
\frac{1}{R_1C_1} &= 4 &&\text{swap } R_1 \text{ and 4} \\
R_1 &= \frac{1}{4C_1} &&\text{put the value in} \\
R_1 &= \frac{1}{4 \times 10^{-6}} &&\text{divide} \\
R_1 &= \mathbf{250{,}000 \ \Omega}
\end{aligned}$$

$$\begin{aligned}
\frac{1}{R_2C_2} &= 20 &&\text{swap } R_2 \text{ and 20} \\
R_2 &= \frac{1}{20C_2} &&\text{put the value in} \\
R_2 &= \frac{1}{20 \times 10^{-6}} &&\text{divide} \\
R_2 &= \mathbf{50{,}000 \ \Omega}
\end{aligned}$$

The capacitors are equal, so $C_1/C_2 = 1$, and the gain comes from the second op-amp alone: $R_4/R_3 = \mathbf{5}$, for example 50 kΩ and 10 kΩ.

**Check that it leads:** $R_1C_1 = 0.25$ s is more than $R_2C_2 = 0.05$ s. Yes.

## Runnable check: deficiency and lag ratio
<!-- bite: a0d106c9-a4b7-4c7e-86b8-ed8b77fe2dfc -->

The first steps of worked examples 1 and 2 as a script. Save as `compensator_check.py` and run `python3 compensator_check.py` — only `cmath` and `math` again:

```python
import cmath, math
def ang(z):
    return math.degrees(cmath.phase(z))
sd = -2 + 4j
total = sum(ang(sd - p) for p in (0, -2, -8))
print(f"uncompensated angle at sd: {-total:.2f} deg, deficiency {total - 180:.2f} deg")
print(f"zero at -3 angle {ang(sd + 3):.2f} deg, so pole angle needed {ang(sd + 3) - (total - 180):.2f} deg")
beta = 3 / 0.609375
print(f"lag example: beta = {beta:.2f} for Kv 0.61 -> 3.0")
```

You should see:

```text
uncompensated angle at sd: -240.26 deg, deficiency 60.26 deg
zero at -3 angle 75.96 deg, so pole angle needed 15.71 deg
lag example: beta = 4.92 for Kv 0.61 -> 3.0
```

Move the chosen zero and the pole angle line moves with it: that one line, $\theta_p = \theta_z - \theta_c$, is the whole lead placement step.

## Common pitfalls
<!-- bite: e28c226a-83a5-4c57-9507-58a43f5831b8 -->

1. **Forgetting to check the third pole.** A compensator adds a closed-loop pole; make sure it doesn't dominate.
2. **Putting a lag pair far from the origin.** It then changes the transient too.
3. **Expecting a lead to fix steady-state error.** That's the lag's job.
4. **Choosing the lead's zero on top of a plant pole.** That's pole-zero cancellation; it's fine only for a well-known stable pole.
5. **Forgetting the lag pair's slow pole.** Worked example 2's extra pole at $-0.054$ leaves a long, small tail in the response even though the dominant pair hardly moved; check all four poles, not just the designed pair.
6. **Expecting an added pole to be free.** Worked example 3: one added pole turned an always-stable loop into one unstable past $K = 96$. Every pole you add must be paid for in angle.

## Limits: designs on a model
<!-- bite: 2d5aeb2a-f12a-4078-a999-09bda27d53c8 -->

- **The other poles are part of the design.** Both worked examples needed a check of the poles the compensator added; a far-away pole is harmless, a near one can take over the response.
- **Lead poles far away ask a lot of hardware.** Worked example 1's pole at $-16.22$ against a zero at $-3$ is a ratio of about $5$; much larger ratios amplify noise and are hard to build faithfully. The lesson's opening lead used a ratio near $8.6$ ($-5$ against $-42.97$), which is already aggressive.
- **Lag tails are slow by construction.** A pole at $-0.0102$ means a time constant near $100$ s; the steady-state benefit arrives gradually, as the ramp picture in this lesson shows.

## Check your understanding: worked problems
<!-- bite: 680dffb4-3a44-4f0e-aeeb-e87cf8904547 -->

Work each one on paper first, then check.

1. <!-- q: exact id="38967649-935f-4e0e-a69c-dd68d3eea076" answer="45" accept="45°" -->
   At a desired pole the uncompensated loop angle is $-225°$. How many degrees of lead must a compensator add?

   <details><summary>Answer</summary>

   $\theta_c = -180 - (-225) = \mathbf{45°}$.

   </details>

2. <!-- q: exact id="e22fbee1-4442-483f-8a4c-e083252630c6" answer="5" -->
   A loop's velocity error constant is $K_v = 0.8$ and the specification needs $K_v = 4$. What lag ratio $\beta$ is required?

   <details><summary>Answer</summary>

   $\beta = 4/0.8 = \mathbf{5}$ — the lag pair multiplies the low-frequency gain by $5$.

   </details>

3. <!-- q: exact id="88fa5ae7-6d72-4e94-86d5-f98fbf69eab5" answer="62.6" sigfigs="3" -->
   A lead compensator has its zero at $-2$ and its pole at $-20$. At the point $s_d = -1 + 3j$ the zero's angle is $71.57°$ and the pole's angle is $8.97°$. How many degrees of lead does the pair add there?

   <details><summary>Answer</summary>

   $71.57 - 8.97 = \mathbf{62.6°}$ of lead at that point, which is why the locus there is pulled left.

   </details>

4. <!-- q: mcq id="832d67ab-ffb9-4305-8ee5-9653e9fdf468" -->
   A type-1 loop is stable for every gain. A designer adds a pole at $-6$ with no zero. What happens?

   - [ ] Nothing: added poles never affect stability
   - [x] The loop can now go unstable at a finite gain, as in worked example 3
   - [ ] The steady-state error to a ramp becomes zero
   - [ ] The loop becomes type 0

   <details><summary>Answer</summary>

   The extra pole adds phase lag and a third asymptote: $K/(s(s+2)(s+6))$ goes unstable at $K = 96$, where the two-pole loop never did.

   </details>

## Before moving on
<!-- bite: e02560da-ec91-48aa-998e-fb711987f2b5 -->

You can design lead and lag compensators on the root locus. **Next:** [[control-theory/42-robust-design-with-the-root-locus|42 — Robust Design with the Root Locus]] checks that a design still works when the plant drifts.

## Related
<!-- bite: d4db9347-2b92-492d-ac5d-75f6be869d01 -->

- Previous: [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]] — reshaping the locus with lead and lag compensators to meet a specification.
- [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]]: lead as filtered PD, lag as approximate PI.
- [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]]: op-amp compensators.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: f3671b1a-ec0e-411b-92c6-225514f06430 -->

**Level:** Intermediate. **Covers:** A lead design and a lag design worked with fresh numbers, what one added pole costs, and building a lead with op-amps.

**Where it sits:** part 2 of 2 on design by root locus, the design lesson after the two root locus lessons.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 11 (sections 1 to 4, examples 1 and 2), with the lead example after N. S. Nise and the lag example after K. Ogata. Every angle, pole and gain is checked in `scripts/diagrams/control_theory.py`.
