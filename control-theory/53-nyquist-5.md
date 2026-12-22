---
id: 66bcd838-da66-4bfc-9ed4-e644a4f14b8b
---

# Nyquist 5: Uncertainty and Limits, Worked

**Model uncertainty is the gap between the plant you designed for and the real one, and it sets hard limits on what any controller can do.**

## Before you start
<!-- bite: dac50fba-f6d2-47af-825d-d14ab93608a7 -->

You should have read [[control-theory/52-nyquist-4|52 — Nyquist 4: Uncertainty and Fundamental Limits]], which covered how wrong a model can be, the waterbed effect, and the limits no controller can beat. This lesson carries straight on from it.

## What uncertainty and limits are
<!-- bite: e8c9fcc7-bcc3-419a-bea2-6be532da94c8 -->

Nyquist 4 described model error, the waterbed and the impossible plant. What do those limits say when you put numbers on a real loop?

## Worked example 1: running the robust stability test
<!-- bite: ec913a30-ea99-4d04-89ca-eab38247028b -->

**Formula.** The loop survives every plant in the uncertainty set when $|T(j\omega)| < 1/W(\omega)$ at every frequency: where the model may be badly wrong, the closed-loop gain must be small.

**Knowns:** our loop $L = 1/(s(s+1)(s+2))$, with a hypothetical weight: $W = 0.5$ at $\omega = 0.5$ rad/s (bound $2$), $W = 2$ at $\omega = 0.73$ rad/s (bound $0.5$), and $W = 10$ at $\omega = 10$ rad/s (bound $0.1$).

**Want:** the test at each frequency, and the overall verdict $= ?$

## Worked example 1 continued: running the robust stability test
<!-- bite: 2465824a-1339-4f3b-af8f-389c27a9e49a -->

**Put in the values:** $|T|$ is $\mathbf{1.099}$ at $0.5$ rad/s (below the bound $2$: pass), $\mathbf{0.815}$ at $0.73$ rad/s (above the bound $0.5$: **fail**), and $\mathbf{0.001}$ at $10$ rad/s (below $0.1$: pass). So this weight set is not covered: a plant $200\%$ wrong near $0.73$ rad/s — right where $|T|$ bulges — can destabilise the loop. The fix is not a different test but a different loop: pull $|T|$ down near the resonance, accepting worse rejection there.

![Robust stability test bars at three frequencies: |T| = 1.10 against a bound of 2.0 at w = 0.5 passes, |T| = 0.82 against a bound of 0.5 at w = 0.73 fails, and |T| = 0.001 against 0.1 at w = 10 passes easily.](images/ct-w31-31-we1-robust.svg)

## Worked example 2: the waterbed bill for an unstable pole
<!-- bite: d01561d2-1a56-42b5-846b-845152bbc36f -->

**Formula.** Bode's integral: $\int_0^\infty \ln|S(j\omega)|\,d\omega = \pi\sum\text{Re}(p_i)$ over the unstable poles $p_i$. Negative area (rejection) must be repaid with positive area (amplification).

**Knowns:** a plant with one unstable pole at $p = 1.5$. Suppose the design achieves $|S| = 0.5$ over $0$ to $2$ rad/s.

**Want:** the total area, the rejection area, and the amplification still owed $= ?$

## Worked example 2 continued: the waterbed bill for an unstable pole
<!-- bite: b3109b12-bff5-43d3-b61c-ff842ad5fb01 -->

**Put in the values:** the total is fixed at $\pi \times 1.5 = \mathbf{+4.71}$. The rejection band contributes $\ln(0.5) \times 2 = -0.693 \times 2 = \mathbf{-1.39}$, so the remaining frequencies owe $4.71 + 1.39 = \mathbf{+6.10}$ of positive area. Spread that over a $6$ rad/s-wide band and the average is $\ln|S| = 1.02$, that is $|S| \approx e^{1.02} = \mathbf{2.76}$ there: disturbances in that band come out nearly three times bigger. An unstable pole does not just make the loop harder; it makes the bill strictly positive.

![Area accounting bars for one unstable pole at 1.5: the rejection band contributes -1.39, the fixed total is +4.71, so +6.10 of amplification area must appear at other frequencies.](images/ct-w31-31-we2-waterbed.svg)

## Worked example 3: feasible and impossible windows
<!-- bite: dbd0feea-661a-41e1-8549-2b30dec88400 -->

**Formula.** $\omega_c > 2p$ for an unstable pole at $p$; $\omega_c < z/2$ for a right-half-plane zero at $z$; $\omega_c < 1/T$ for a delay $T$. All three must hold at once.

**Knowns:** $p = 1.2$, $T = 0.2$ s, first with $z = 8$, then with $z = 3$.

**Want:** the feasible crossover window in each case $= ?$

## Worked example 3 continued: feasible and impossible windows
<!-- bite: b9d367cc-b84d-42c4-817f-dfd5f7f315f8 -->

**Put in the values:** with $z = 8$ the bounds are $\omega_c > \mathbf{2.4}$, $\omega_c < \mathbf{4}$ and $\omega_c < 5$, giving the window $\mathbf{2.4 < \omega_c < 4}$ rad/s: narrow, but real — design near $3$ rad/s. With $z = 3$ the zero caps crossover at $\omega_c < 1.5$, below the $2.4$ lower bound: **no window**, and [[control-theory/52-nyquist-4|lesson 52]]'s verdict applies — change the plant, sensor or actuator, do not reach for a cleverer controller.

![Crossover window bars for p = 1.2, z = 8, T = 0.2 s: lower bound 2.4, zero bound 4, delay bound 5, with the note that z = 3 caps crossover at 1.5 and closes the window.](images/ct-w31-31-we3-window.svg)

## Worked example 4: the six checks on a loop that fails them
<!-- bite: 0675a22d-d594-4109-95d6-f75a1159c6e4 -->

**Formula.** $M_s < 2$; $PM \geq 45°$ and $GM \geq 6$ dB; delay margin $= PM_{\text{rad}}/\omega_c$; then gain changes and actuator effort ([[control-theory/52-nyquist-4|lesson 52]]'s list).

**Knowns:** our loop at higher gain, $L = 3/(s(s+1)(s+2))$. The ultimate gain is still $K_u = 6$.

**Want:** $GM$, $PM$, $M_s$ and the delay margin, each against its target $= ?$

## Worked example 4 continued: the six checks on a loop that fails them
<!-- bite: bce310d3-92f3-4c21-b7fb-4acfb58c6cf7 -->

**Put in the values:** $GM = 6/3 = \mathbf{2.0}$ ($6.0$ dB: exactly at target). Crossover is at $\omega_c = 0.969$ rad/s with phase $-159.96°$, so $PM = \mathbf{20.0°}$: fail. The closest approach to $-1$ gives $M_s = \mathbf{3.51}$: fail. Delay margin $= 0.350/0.969 = \mathbf{0.361}$ s. Tripling the gain in worked example 1's loop kept it technically stable while failing two of the three robustness numbers — the practical checks exist to catch exactly this.

![Robustness check bars for 3/(s(s+1)(s+2)): gain margin 2.0 (6.0 dB) at target, phase margin 20 degrees against a 45 degree target, Ms = 3.51 against a target below 2, and delay margin 0.361 s.](images/ct-w31-31-we4-checks.svg)

## Runnable check: test values and the integral
<!-- bite: 874965a2-a90d-4a3e-b0c4-124c2d260fd2 -->

The numbers behind worked examples 1, 2 and 4 in one script. Save as `robust_check.py` and run `python3 robust_check.py` — only `cmath` and `math`:

```python
import cmath, math
def L(s):
    return 1 / (s * (s + 1) * (s + 2))
for w in (0.5, 0.73, 2, 10):
    Lv = L(1j * w)
    print(f"w={w:g}: |T| = {abs(Lv / (1 + Lv)):.3f}")
print(f"Bode integral with p=1.5: pi x 1.5 = {math.pi * 1.5:.3f}")
print(f"delay margin example: 0.350 rad / 0.969 rad/s = {0.350 / 0.969:.3f} s")
```

You should see:

```text
w=0.5: |T| = 1.099
w=0.73: |T| = 0.815
w=2: |T| = 0.085
w=10: |T| = 0.001
Bode integral with p=1.5: pi x 1.5 = 4.712
delay margin example: 0.350 rad / 0.969 rad/s = 0.361 s
```

Compare each $|T|$ with its bound from worked example 1: the middle frequency is the only failure, and it is the resonance bulge that [[control-theory/49-nyquist-1|lesson 49]]'s $M_s$ already warned about.

## Common pitfalls
<!-- bite: 53245ec1-d1bd-459a-a5cc-d250eeb43842 -->

1. **Saying "robust" without saying to what.** Robustness is always relative to a stated uncertainty.
2. **Trying to tune past a fundamental limit.** A delay or right-half-plane zero caps the bandwidth for every controller.
3. **Pushing $|S|$ down everywhere.** The waterbed makes it rise somewhere else; choose where.
4. **Skipping the delay margin on software loops.** Timing is what changes most in practice.
5. **Testing robustness against a weight you invented at one frequency.** Worked example 1 fails at exactly one frequency; a test sampled only where the model is trusted proves nothing.
6. **Reading a passing gain margin as a passing loop.** Worked example 4 has $GM = 6.0$ dB, on target, with $PM = 20°$ and $M_s = 3.51$: one number passing never covers the others.

## Limits: robustness is a stated bet
<!-- bite: f0106051-f5f6-4a6e-a602-1b8a94430ce5 -->

- **The weight is a guess wearing a formula.** $|T| < 1/W$ is exact for the plants inside the set, but choosing $W$ is judgement; an optimistic weight certifies a loop against errors that were never going to happen.
- **The integral assumes its conditions.** Bode's $\pi\sum\text{Re}(p_i)$ needs the loop to be stable with the stated pole excess; a right-half-plane zero changes the area further, always for the worse.
- **Fundamental limits are not tuning problems.** Worked example 3's empty window stays empty for every controller of every order; recognising that early is the lesson, not a failure of it.

## Check your understanding: worked problems
<!-- bite: df6dcea4-d29a-43ba-bb82-6a7f451a22ee -->

Work each one on paper first, then check.

1. <!-- q: exact id="61c2951b-77b2-41c0-b67e-cc530733c48c" answer="0.218" sigfigs="3" -->
   A loop has $PM = 50°$ at a crossover of $4$ rad/s. What is its delay margin, in seconds?

   <details><summary>Answer</summary>

   $PM = 50\pi/180 = 0.873$ rad, so the delay margin is $0.873/4 = \mathbf{0.218}$ s.

   </details>

2. <!-- q: exact id="7948857b-b7cd-4e58-ba9b-622f693a00b7" answer="6.283" sigfigs="3" -->
   A plant has two unstable poles, at $0.8$ and $1.2$. What does Bode's sensitivity integral equal?

   <details><summary>Answer</summary>

   $\pi(0.8 + 1.2) = \mathbf{6.28}$: forced positive area, paid back as amplification somewhere.

   </details>

3. <!-- q: mcq id="922ba35c-d26f-4231-8024-61d3cc5fb863" -->
   A plant has $p = 0.5$, $z = 10$ and $T = 0.25$ s. Which statement is right?

   - [x] Feasible: $1 < \omega_c < 4$, designing near $2$ rad/s
   - [ ] Impossible: the zero and pole conflict
   - [ ] Feasible only above $10$ rad/s
   - [ ] The delay alone makes it impossible

   <details><summary>Answer</summary>

   Lower bound $2p = 1$; caps $z/2 = 5$ and $1/T = 4$. The window $1 < \omega_c < 4$ is open, so a design near $2$ rad/s respects every cap.

   </details>

4. <!-- q: exact id="44ebd599-7859-484b-bf70-776667160a45" answer="4" accept="4|4.0" -->
   At $\omega = 0.73$ rad/s for our loop $1/(s(s+1)(s+2))$, $|T| = 0.815$. If the uncertainty weight there is $W = 0.25$, does the robust test pass, and what is the bound?

   <details><summary>Answer</summary>

   The bound is $1/W = \mathbf{4.0}$, and $0.815 < 4$: **pass**, with room to spare. (In worked example 1 the weight was $2$, the bound $0.5$, and the same $|T|$ failed.)

   </details>

## Before moving on
<!-- bite: 9363fcb7-99ba-4df4-b0c3-b169b9b587c9 -->

You can describe uncertainty, explain the waterbed, spot an impossible plant and run the practical checks. **Next:** [[control-theory/54-inverse-nyquist-plots-1|54 — Inverse Nyquist Plots 1: Reading the Inverse Plot]], which redraws every Nyquist curve of this part as its reciprocal and reads the same verdicts off the inverse plot.

## Related
<!-- bite: a5919161-965d-426c-a8fd-a57e4d7615bf -->

- Previous: [[control-theory/52-nyquist-4|52 — Nyquist 4: Uncertainty and Fundamental Limits]] — how wrong a model can be, the waterbed effect, and the limits no controller can beat.
- [[control-theory/80-lqg-and-mpc-1|80 — LQG and MPC 1: Lost Margins and Receding Horizons]]: an optimal design whose margins vanish.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 610f6f83-aab5-45aa-acc2-3639120d5332 -->

**Level:** Advanced. **Covers:** The robust stability test run, the waterbed bill for an unstable pole, feasible and impossible windows, and a loop that fails the checks.

**Where it sits:** lesson 53 of 122, part 5 of 5 on nyquist, before the inverse plots of [[control-theory/54-inverse-nyquist-plots-1|lesson 54]].

**Source:** `[reference]`, assembled from standard control texts. The waterbed plot and the margins come from `scripts/diagrams/control_theory.py`.
