---
id: 9c46a0ad-d620-4e4a-8caa-8c5da9b315e1
---

# Modelling 7: Rotational Systems and the DC Motor, Worked

**A DC motor model is the transfer function from voltage to shaft speed or angle, built from inertias, gears and the motor's electrical and mechanical equations.**

## Before you start
<!-- bite: d7cd509d-4569-46af-a459-88efea56c083 -->

You should have read [[control-theory/08-modelling-6|08 — Modelling 6: Rotational Systems, Gears and the DC Motor]], which covered rotating systems, gear trains and the DC motor, joined into one block diagram. This lesson carries straight on from it.

## What a DC motor model is
<!-- bite: 1cfca9c2-7a8f-4ceb-b389-75e293eee757 -->

Modelling 6 built the geared DC motor out of inertias, gears and two motor equations. What do those models give when you put real numbers through them?

## Worked example 1: a two-inertia system whose angle never settles
<!-- bite: 0c4bdbc1-ab4a-4a37-910b-f507de575d6e -->

**Formula.** $\dfrac{\theta_2}{T} = \dfrac{K}{(J_1s^2 + B_1s + K)(J_2s^2 + B_2s + K) - K^2}$ from the node equations above.

**Knowns:** $J_1 = 2$, $J_2 = 4$ kg·m², $B_1 = 1$, $B_2 = 2$ N·m·s/rad to ground, shaft $K = 20$ N·m/rad, and a steady torque $T = 10$ N·m on $J_1$.

**Want:** $\theta_2/T$ and the behaviour of $\theta_2$ $= ?$

## Worked example 1 continued: a two-inertia system whose angle never settles
<!-- bite: 951cce2f-e1fc-4855-b2e2-5425abbeca02 -->


**Put in the values:** diagonals $2s^2 + s + 20$ and $4s^2 + 2s + 20$, so

$$\frac{\theta_2}{T} = \frac{20}{8s^4 + 8s^3 + 122s^2 + 60s}$$

Look at the denominator: **there is no constant term**, so $s = 0$ is a pole. That is the slip case to spot before calculating anything: with no torsional spring anchoring either disk to ground, a steady torque does not give a steady angle — the pair eventually turns at a steady _speed_ (the dampers set it) and the angle ramps forever. Simulated, $\theta_2$ reaches about **26.6 rad at 10 s** and is still rising. A DC-gain question here has answer "infinite, because the angle integrates the speed", and saying so is the correct working, not a failure to finish.

## Seeing the two-inertia ramp
<!-- bite: 6c3ea749-a53e-48fd-b231-9a49e495f402 -->

![A two-inertia system with J1 equals 2 and J2 equals 4 joined by a shaft of stiffness 20, dampers 1 and 2 to ground, driven by a steady torque of 10 newton metres at J1. Theta2 over T is 20 over (8 s to the fourth plus 8 s cubed plus 122 s squared plus 60 s). The denominator has no constant term, a pole at the origin, so theta2 does not settle: it ramps, reaching about 26.6 radians at 10 seconds and still rising.](images/sweep-w29-06-two-inertia.svg)

## Worked example 2: reflecting a heavy load through 15:60 gears
<!-- bite: e057884e-6d9f-40bf-aa4b-0d3de43a1df9 -->

**Formula.** $J_{at\ motor} = J_{load}(N_1/N_2)^2$ and $B_{at\ motor} = B_{load}(N_1/N_2)^2$; add the motor's own $J_m$.

**Knowns:** $N_1 = 15$, $N_2 = 60$, load $J_{load} = 32$ kg·m² with $B_{load} = 8$ N·m·s/rad, motor $J_m = 1$ kg·m².

**Want:** the equivalent inertia and damping at the motor $= ?$

## Worked example 2 continued: reflecting a heavy load through 15:60 gears
<!-- bite: 05778bed-eb6e-4b91-b7a8-d2b3613d52ec -->


**Put in the values:** ratio $= 15/60 = 1/4$, squared $= 1/16$. $J_{eq} = 1 + 32/16 = \mathbf{3}$ kg·m² and $B_{eq} = 8/16 = \mathbf{0.5}$ N·m·s/rad. The slip: reflecting by the ratio itself (not squared) would claim $1 + 8 = 9$, three times too heavy — the square appears because gears scale angle _and_ torque.

![A load of J equals 32 and B equals 8 behind 15 to 60 gears, ratio one quarter, on a motor with Jm equals 1. Reflected through the gears by the square of the ratio, the load looks like J equals 2 and B equals 0.5 at the motor, so the motor feels Jeq equals 3 and Beq equals 0.5.](images/sweep-w29-06-reflect.svg)

## Worked example 3: both motor constants from one torque–speed line
<!-- bite: 98dce383-4faa-47a2-9248-9f1bb786114f -->

**Formula.** Stall end: $K_t = R_aT_{st}/e_a$. No-load end: $K_b = e_a/\omega_{nL}$. The line between them is straight.

**Knowns:** at $e_a = 60$ V the no-load speed is $\omega_{nL} = 40$ rad/s, the stall torque is $T_{st} = 45$ N·m, and $R_a = 2$ Ω.

**Want:** $K_b$, $K_t$, and the torque available at 20 rad/s $= ?$

## Worked example 3 continued: both motor constants from one torque–speed line
<!-- bite: 439251c3-6898-4772-8fae-9226333fcd32 -->


**Put in the values:** $K_b = 60/40 = \mathbf{1.5}$ V·s/rad. $K_t = 2 \times 45/60 = \mathbf{1.5}$ N·m/A — equal, as an ideal SI motor requires; if your two numbers disagree, suspect a units slip (revolutions per minute against radians per second is the usual one). The line runs from $(0, 45)$ to $(40, 0)$, so at $\omega = 20$ rad/s it gives $45 - 45 \times 20/40 = \mathbf{22.5}$ N·m.

![The torque-speed line at 60 volts: stall torque 45 newton metres at zero speed, no-load speed 40 radians per second at zero torque. The stall end gives Kt equals 1.5 and the no-load end Kb equals 1.5. In between, at 20 radians per second, the motor holds 22.5 newton metres.](images/sweep-w29-06-torque-speed.svg)

## Worked example 4: the geared motor's speed, end to end
<!-- bite: 9374445e-6d70-4746-8686-f60a73e3facb -->

**Formula.** $\dfrac{\theta_m}{E_a} = \dfrac{K_t/(R_aJ)}{s\,(s + (B + K_tK_b/R_a)/J)}$ with the reflected $J$ and $B$ from worked example 2; load angle is the motor angle times $N_1/N_2$.

**Knowns:** $K_t = K_b = 1.5$, $R_a = 2$ Ω, $J_{eq} = 3$, $B_{eq} = 0.5$, gears 15:60, and $e_a = 60$ V.

**Want:** $\theta_m/E_a$, $\theta_L/E_a$, and the two steady speeds $= ?$

## Worked example 4 continued: the geared motor's speed, end to end
<!-- bite: 7f10b5b2-9d81-4b51-8ca2-f84ee21e8df9 -->


**Put in the values:** $(B + K_tK_b/R_a)/J = (0.5 + 2.25/2)/3 = 1.625/3 = \mathbf{0.542}$, and $K_t/(R_aJ) = 1.5/6 = \mathbf{0.25}$, so $\theta_m/E_a = 0.25/(s(s + 0.542))$ and $\theta_L/E_a = \mathbf{0.0625/(s(s + 0.542))}$. Speed is the derivative, so $\omega_m/E_a = 0.25/(s + 0.542)$: at 60 V the motor settles at $0.25 \times 60/0.542 = \mathbf{27.7}$ rad/s, and the load, a quarter of that, at $\mathbf{6.9}$ rad/s. The origin pole again says the _angles_ ramp; the speeds are what settle.

![The geared motor of the worked examples at 60 volts: motor inertia 3, damping 0.5, Kt equals Kb equals 1.5, Ra equals 2, gears 15 to 60. The motor angle transfer function is 0.25 over (s (s plus 0.542)). The motor speed settles at 27.7 radians per second and the load speed, a quarter of it, at 6.9 radians per second.](images/sweep-w29-06-motor-speeds.svg)

## Common pitfalls
<!-- bite: 66ba7a85-b127-4502-8ab2-bcb795298781 -->

1. **Reflecting by the ratio, not its square.** Inertia and damping scale by $(N_1/N_2)^2$.
2. **Inverting the gear ratio.** $\theta_2/\theta_1 = N_1/N_2$: the output turns less when it has more teeth.
3. **Forgetting the back emf.** It's the motor's built-in feedback and adds damping $K_tK_b/R_a$.
4. **Treating $K_t$ and $K_b$ as unrelated.** In SI units they're equal for an ideal motor.
5. **Expecting a steady angle from a steady torque.** With no spring to ground the angle integrates the speed (worked examples 1 and 4): ask for the steady _speed_ instead, or the answer really is a ramp.
6. **Mixing revolutions per minute with radians per second in $K_b$.** $K_b$ in V·s/rad needs $\omega$ in rad/s; a no-load speed quoted in rpm must be converted ($\times 2\pi/60$) before dividing into $e_a$.

## Limits: ideal gears, an ideal motor
<!-- bite: 205d01df-b27c-4f7b-b803-135181d8458c -->

- **Ideal gears transmit all the power.** Real backlash, friction and tooth compliance add dead zones and extra poles the reflection formulas ignore.
- **Armature inductance was neglected.** It matters for fast current changes (high electrical bandwidth); [[control-theory/33-pid-control-2|lesson 33]]'s filtered derivative is one place it returns.
- **$K_t = K_b$ is an ideal-motor identity.** Saturation, brush drops and heating move the real constants, and stall is a brief condition, not an operating point — a stalled motor at full voltage overheats.

## Check your understanding: worked problems
<!-- bite: 92460bbb-ea10-4eba-923d-77762087b088 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="76f92ad9" answer="0.2" sigfigs="2" -->
   A 12-tooth gear drives a 60-tooth gear. What is $\theta_2/\theta_1$?

   <details><summary>Answer</summary>

   $N_1/N_2 = 12/60 = \mathbf{0.20}$. The output turns a fifth as far, with five times the torque.

   </details>

2. <!-- q: exact id="e7862248" answer="2" -->
   A 50 kg·m² load sits behind that same 12:60 gear pair. What inertia does the motor see from the load alone, in kg·m²?

   <details><summary>Answer</summary>

   $50 \times (12/60)^2 = 50/25 = \mathbf{2}$ kg·m².

   </details>

3. <!-- q: exact id="2af8a916" answer="2.5" sigfigs="2" -->
   At 100 V, a DC motor's no-load speed is 40 rad/s. What is $K_b$, in V·s/rad?

   <details><summary>Answer</summary>

   $K_b = e_a/\omega_{nL} = 100/40 = \mathbf{2.5}$ V·s/rad.

   </details>

4. <!-- q: exact id="07851c99" answer="50" sigfigs="2" -->
   That motor ($K_b = 2.5$, and $K_t = K_b$ in SI) has $R_a = 5$ Ω. What is its stall torque at 100 V, in N·m?

   <details><summary>Answer</summary>

   Rearrange $K_t = R_aT_{st}/e_a$: $T_{st} = K_te_a/R_a = 2.5 \times 100/5 = \mathbf{50}$ N·m. (Equivalently: stall current $100/5 = 20$ A times $K_t = 2.5$.)

   </details>

5. <!-- q: mcq id="b77dcf13" -->
   A geared motor's angle transfer function is $\theta_L/E_a = 0.0625/(s(s + 0.542))$. What happens to $\theta_L$ under a steady voltage?

   - [ ] It settles to a constant angle
   - [x] It ramps without limit (the pole at the origin integrates the steady speed)
   - [ ] It oscillates forever
   - [ ] It decays to zero

   <details><summary>Answer</summary>

   It ramps: the $s$ in the denominator is an integrator, so a settled speed means a forever-growing angle — worked example 4's load speed of 6.9 rad/s, written as an angle.

   </details>

## Before moving on
<!-- bite: 77be3e44-c0af-4688-89c3-020d035de569 -->

You can model rotational systems, gears and a DC motor. **Next:** [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]], which deals with plants that aren't linear, and plants whose models you have to measure.

## Related
<!-- bite: 72590627-1cdb-4157-aef3-59562b6ed4e7 -->

- Previous: [[control-theory/08-modelling-6|08 — Modelling 6: Rotational Systems, Gears and the DC Motor]] — rotating systems, gear trains and the DC motor, joined into one block diagram.
- [[robotics/03-actuators-and-motion|Robotics: Actuators and Motion]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 21d2c81e-da3f-4071-af60-e7ada6ae9b2b -->

**Level:** Intermediate. **Covers:** A two-inertia system, a load reflected through gears, motor constants from a curve, and a geared motor end to end.

**Where it sits:** lesson 9 of 122, part 7 of 10 on modelling.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 6 (sections 5 and 7, examples 6, 10 and 13). Numbers and the original diagrams from `scripts/diagrams/control_theory.py`; new worked-example pictures and their numbers from `scripts/diagrams/control_sweep.py`.
