---
id: 71c2bf7e-d9d5-42d1-807e-642be6436718
---

# Nyquist 3: Uncertainty and Fundamental Limits

Lessons 45 and 46 tested one model at a time. A real plant differs from its model everywhere — how much difference can the loop survive, and which limits survive every controller?

## Before you start
<!-- bite: 00b4ea0e-ca97-4585-af24-22b6a276cff2 -->

You should have read [[control-theory/45-nyquist-1|45 — Nyquist 1: The Nyquist Criterion]], and know what $S$, $T$ and $M_s$ are.

After this lesson you will be able to:

1. describe model uncertainty with a frequency weight, and state the robust stability test;
2. explain the waterbed effect and what an unstable pole does to it;
3. recognise a plant that no controller can handle well;
4. run the six practical robustness checks, including the delay margin.

## What robustness is
<!-- bite: c1c62b27-1b88-4844-85ad-b045107e6c2d -->

No model is exact. The car gets heavier with passengers, the drag changes with the wind, the motor warms up. **Robustness** is a loop's ability to keep working, stable and performing, across all the plants it might really be.

That only means something once you say *how* wrong the model might be. Lesson 45 measured the closest approach to −1. This lesson asks how big the model error can get before the curve is pushed onto −1, and what limits exist whatever you do.

## Terms used in robustness
<!-- bite: 375b311c-9891-4953-bafe-7cb6c9787688 -->

1. **Robustness**: This is a loop's ability to stay stable and performing when the real plant differs from the model. It is meaningless until you state how large the difference may be.
2. **Multiplicative uncertainty**: This is model error written as a factor, $G_{\text{real}} = G(1 + \Delta)$, where $\Delta$ is the unknown fractional error at each frequency.
3. **Uncertainty weight $W$**: This is the size of error you allow for at each frequency, written $W(\omega)$. It is small where the model is trusted and large where it is not.
4. **Waterbed effect**: This is the law that pushing $|S|$ down somewhere pushes it up somewhere else, because the area under $\ln|S|$ is fixed.
5. **Delay margin**: This is how much extra delay the loop can tolerate before instability, equal to the phase margin in radians divided by the crossover frequency.
6. **Sensitivity peak $M_s$**: This is the largest value of $|S|$ over all frequencies, the single most informative robustness number from lesson 45.

## Think of it like this
<!-- bite: f49600d9-4a30-43fa-8f10-a422b73d559b -->

You've packed a suitcase so tightly you can only close it by pressing down on one corner. Press there and another corner pops up. You can choose *where* the bulge goes, but the stuff inside doesn't shrink. Control has the same kind of law: push the loop's error down at some frequencies, and it must bulge up somewhere else.

**Where the analogy stops working.** A suitcase's bulge is just untidy. A loop's bulge, if it lands where the model is wrong or where noise lives, can make the loop shake or go unstable.

## Describing how wrong the model is
<!-- bite: 36eaa013-47f8-48c3-9cbd-53234901014d -->

The standard way to describe model error is **multiplicative uncertainty**:

$$G_{real}(s) = G(s)\big(1 + \Delta(s)\big), \qquad |\Delta(j\omega)| < W(\omega)$$

$\Delta$ is the unknown error, and the **weight** $W(\omega)$ says how large it might be at each frequency, as a fraction. $W$ is usually small at low frequency and large at high frequency, because you know a plant's steady gain well and its fast dynamics badly.

The loop stays stable for every such plant when

$$|T(j\omega)| < \frac{1}{W(\omega)} \quad \text{at every } \omega$$

In words: **where your model is untrustworthy, the closed-loop gain must be small.** You'd reach the same rule by instinct, and it's the real reason to roll the loop gain off at high frequency: not just for noise, but because that's where the model is wrong.

## The waterbed effect
<!-- bite: 2503e10f-9ef5-41db-9a6b-3dcb8e5c6b9d -->

Now the limits no controller can beat. The first is **Bode's sensitivity integral**: for a loop whose plant is stable and has at least two more poles than zeros,

$$\int_0^\infty \ln|S(j\omega)|\,d\omega = 0$$

In words: **the area under the log-sensitivity curve is fixed at zero.** Where $|S| < 1$ the loop rejects disturbances and $\ln|S|$ is negative; that area must be paid back somewhere with $|S| > 1$, where the loop *amplifies* disturbances.

![The logarithm of the sensitivity of the loop 1 over s times s plus 1 times s plus 2 against frequency: it is negative at low frequency, where disturbances are rejected, crosses zero at 0.41 radians per second, and rises above zero to a peak of 0.45 at 0.73 radians per second before falling back towards zero. The negative and positive areas are equal.](images/ct-waterbed.svg)

You're not removing the difficulty; **you're moving it**. The name "waterbed effect" is exact.

## Unstable poles make it worse
<!-- bite: e719a30e-97a9-47aa-b59b-b6b4cc0d2a5e -->

If the plant has unstable poles $p_i$, the integral is no longer zero:

$$\int_0^\infty \ln|S(j\omega)|\,d\omega = \pi\sum \text{Re}(p_i)$$

The fixed area is now *positive*: an unstable plant forces the loop to amplify disturbances more than it rejects them, overall. **Unstable plants are fundamentally harder, and no cleverness in the controller changes that.**

## The impossible plant
<!-- bite: 0e0a9bbb-9805-486f-a658-6110738e4277 -->

Lesson 43 listed the bandwidth caps: $\omega_c \lesssim z/2$ for a right-half-plane zero at $z$, and $\omega_c \lesssim 1/T$ for a delay $T$. They're not tuning advice; exceed them and the loop is unstable whatever the controller.

Now put the caps together. A plant with an unstable pole at $p$ needs $\omega_c \gtrsim 2p$. If it also has a right-half-plane zero at $z$, it needs $\omega_c \lesssim z/2$. When $z < 4p$ or so, those can't both hold: **no controller stabilises it with reasonable margins.**

Remember this one: if you meet a plant like that, the answer isn't a better controller. It's to change the plant, move the sensor or add an actuator. That's why some aircraft shapes are never flown and some chemical processes are redesigned rather than better controlled. Spotting it early saves months.

## Robust control, by name
<!-- bite: 9a46f799-c7b3-4259-825c-e2a5e31a2ad3 -->

A whole field is built on taking these limits seriously. Named here so the words are familiar:

1. **H-infinity control** ($\mathcal{H}_\infty$): design the controller to minimise the *worst-case* gain from disturbance to error over all frequencies. **Mixed sensitivity** design shapes $S$, $T$ and the control effort at once, using weights you choose: one where you want disturbances rejected, one where you don't trust the model.
2. **μ-synthesis**: handles several separately uncertain parameters, and is less pessimistic than lumping them into one block.

A useful feature: the synthesis either returns a controller or says the specification is impossible, which tells you the *specification* is the problem, not your tuning. The cost is that these controllers have high order, so they're harder to implement and maintain. They're standard in aircraft and hard-disk drives, and rare in process plants, where a well-tuned PI with good margins is easier to look after.

## Practical robustness checks
<!-- bite: 81ed95c5-13e6-4e6d-83e5-c0b94d15ca5a -->

What to actually check, in order:

1. **$M_s < 2$**, the sensitivity peak. The single most informative number.
2. **PM ≥ 45° and GM ≥ 6 dB.** Necessary, not enough on their own.
3. **Delay margin**: $PM/\omega_c$, with PM in radians. How much extra delay before instability. Worth computing for anything networked or software-timed, since delay is what most often changes unexpectedly.
4. **Gain change**: does it survive the plant gain doubling or halving? Real plants drift with temperature, load and wear.
5. **Simulate the extremes** of every uncertain parameter, not just the nominal model.
6. **Check the actuator effort.** A robust design that saturates is not robust.

## The checks on our loop
<!-- bite: 5044f833-355a-428f-b78d-84af6a6a59a7 -->

Our loop $L = 1/(s(s+1)(s+2))$ has $M_s = 1.57$, PM = 53.4° and GM = 6. Its delay margin is $0.932 \text{ rad}/0.446 \text{ rad/s} = 2.09$ s: a sensor that suddenly lags by two seconds would make it oscillate. Doubling the gain to 2 keeps it stable (lesson 23's limit is 6).

Remember this one: **a controller tuned perfectly for the nominal plant and marginal everywhere else is a bad design.** Detune on purpose. The best real-world controller is usually noticeably slower than the fastest stable one, and that gap is the price of it still working next year.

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

**Put in the values:** with $z = 8$ the bounds are $\omega_c > \mathbf{2.4}$, $\omega_c < \mathbf{4}$ and $\omega_c < 5$, giving the window $\mathbf{2.4 < \omega_c < 4}$ rad/s: narrow, but real — design near $3$ rad/s. With $z = 3$ the zero caps crossover at $\omega_c < 1.5$, below the $2.4$ lower bound: **no window**, and lesson 47's verdict applies — change the plant, sensor or actuator, do not reach for a cleverer controller.

![Crossover window bars for p = 1.2, z = 8, T = 0.2 s: lower bound 2.4, zero bound 4, delay bound 5, with the note that z = 3 caps crossover at 1.5 and closes the window.](images/ct-w31-31-we3-window.svg)

## Worked example 4: the six checks on a loop that fails them
<!-- bite: 0675a22d-d594-4109-95d6-f75a1159c6e4 -->

**Formula.** $M_s < 2$; $PM \geq 45°$ and $GM \geq 6$ dB; delay margin $= PM_{\text{rad}}/\omega_c$; then gain changes and actuator effort (lesson 47's list).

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

Compare each $|T|$ with its bound from worked example 1: the middle frequency is the only failure, and it is the resonance bulge that lesson 45's $M_s$ already warned about.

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

## Check your understanding
<!-- bite: b8b75ba1-0803-419b-86bb-50738afe6481 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5f0a2e48" -->
   A model is accurate to 5% below 10 rad/s but could be 200% wrong above 100 rad/s. Where must the closed-loop gain $|T|$ be small?

   - [ ] Below 10 rad/s
   - [x] Above 100 rad/s
   - [ ] Everywhere equally
   - [ ] Only at the crossover frequency

   <details><summary>Answer</summary>

   Above 100 rad/s. The test $|T| < 1/W$ demands a small closed-loop gain where the uncertainty weight is large.

   </details>

2. <!-- q: exact id="d8e2b6c1" answer="1.5" -->
   A loop has a phase margin of 0.6 rad at a crossover of 0.4 rad/s. What is its delay margin, in seconds?

   <details><summary>Answer</summary>

   $0.6/0.4 = 1.5$ s.

   </details>

3. <!-- q: mcq id="2c9f7d30" -->
   A plant has an unstable pole at $p = 2$ and a right-half-plane zero at $z = 3$. What should the engineer conclude?

   - [ ] A lead compensator will fix it
   - [ ] Increase the gain until it is stable
   - [x] No controller can handle it well; change the plant, sensor or actuator
   - [ ] Use a PI controller with a long integral time

   <details><summary>Answer</summary>

   The pole needs $\omega_c \gtrsim 4$ but the zero allows only $\omega_c \lesssim 1.5$. With $z < 4p$ no controller gives reasonable margins.

   </details>

4. <!-- q: gap id="9a1e5c72" answers="zero|0;positive" -->
   For a stable plant with at least two more poles than zeros, the integral of $\ln|S|$ over all frequencies is ___. With unstable poles it is ___.

   <details><summary>Answer</summary>

   Zero; positive ($\pi$ times the sum of the unstable poles' real parts).

   </details>

5. <!-- q: open id="b4d71e09" -->
   Explain the waterbed effect in your own words, and why it means a designer must choose *where* the loop performs badly.

   <details><summary>Answer</summary>

   The area under $\ln|S|$ is fixed, so making $|S|$ small (good disturbance rejection) over some frequencies forces it above 1 (disturbances amplified) over others. The designer can't remove the bad region, only move it, so they should put it where there are few disturbances and the model is trusted.

   </details>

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
<!-- bite: 37cc972b-57d1-4f68-8f18-f05b36b762ae -->

You can describe uncertainty, explain the waterbed, spot an impossible plant and run the practical checks. **Next:** [[control-theory/48-inverse-nyquist-plots|48 — Inverse Nyquist Plots]], which redraws every Nyquist curve of this part as its reciprocal and reads the same verdicts off the inverse plot.

## Related
<!-- bite: a3c394d7-2c17-4d1b-9629-1bcd7b6d5beb -->

- Previous: [[control-theory/46-nyquist-2|46 — Nyquist 2: Sketching Polar and Nyquist Plots]] — the sketches whose robustness this lesson prices.
- [[control-theory/63-lqg-and-mpc|63 — LQG and MPC]]: an optimal design whose margins vanish.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 11b20519-2951-407d-8db8-473297fd91b1 -->

**Level:** Advanced. **Covers:** multiplicative uncertainty and the robust stability test, Bode's sensitivity integral, the impossible plant, H-infinity and μ-synthesis by name, and the practical robustness checks.

**Where it sits:** lesson 47 of 88, part 3 of 3 on nyquist, before the inverse plots of lesson 48.

**Source:** `[reference]`, assembled from standard control texts. The waterbed plot and the margins come from `scripts/diagrams/control_theory.py`.
