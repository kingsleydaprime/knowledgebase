---
id: cb9b9b7b-90de-47d9-ac5b-31dbdc2a79a7
---

# Absolute Stability 2: The Popov Criterion

[[control-theory/108-absolute-stability-1|Lesson 108]]'s circle refused worked example 2 — the locus entered the disc, so no guarantee. Was the loop unsafe, or was the test crude? The Popov criterion adds one free number, a multiplier that tilts the test, and certifies loops the circle had to refuse.

## Before you start
<!-- bite: 36c00b7f-8a37-4bf5-a049-ba89431fa9e3 -->

You should have read [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]] (sectors, discs, and its worked example 2, which this lesson re-tests) and be comfortable computing $G(j\omega)$ points as in [[control-theory/49-nyquist-1|lesson 49]].

After this lesson you will be able to:

1. state the Popov criterion for a sector $[0, b]$ loop;
2. compute the Popov value at a given frequency and find the bound it imposes on the multiplier $q$;
3. transform a general sector $[a, b]$ loop into the $[0, b-a]$ form;
4. recognise an outright Popov failure, where no multiplier can help.

## What the Popov criterion is
<!-- bite: c4ad0d5e-7d06-49e9-80b1-305aacebcaa1 -->

In words first: the circle criterion demanded the locus stay out of a fixed disc. Popov's idea is to let the boundary tilt, by one degree of freedom $q$, until it fits around the locus — if any tilt works, the loop is certified.

Precisely: $G(s)$ stable, $\phi$ memoryless in sector $[0, b]$. The loop is **absolutely stable** if there exists a real number $q$ (the **Popov multiplier**) such that for every frequency $\omega$,

$$\mathrm{Re}\left[(1 + j\omega q)\,G(j\omega)\right] + \frac{1}{b} > 0$$

## The Popov plot
<!-- bite: 2cc3c1c7-1007-4c37-a8c3-670698fcae9d -->

Plot the curve $(1 + j\omega q)G(j\omega)$ as $\omega$ varies — the **Popov plot** for that $q$ — and the condition says the whole curve stays right of the line $\mathrm{Re}\,z = -1/b$. With $q = 0$ this is exactly [[control-theory/108-absolute-stability-1|lesson 108]]'s half-plane test; $q \ne 0$ is the extra freedom.

![The Popov plot with q equals 0.5 for gain 6 over (s plus 1)(s plus 2) staying right of the line Re equals -0.1 for sector 0 to 10.](images/ct-w34-62-popov-rescue.svg)

## Think of it like this
<!-- bite: 50976002-f8d2-40b3-9f51-c87624e88031 -->

Checking a doorway with a rigid yardstick: if the stick is longer than the diagonal clearance, a stiff rule declares the sofa will not fit. A carpenter instead tilts the stick, trying angles until one passes through — and if some angle works, the sofa genuinely fits, because real sofas do tilt. Popov's $q$ is that tilt: the circle test forced the stick straight.

**Where the analogy stops working.** The tilt is not free play for its own sake: the proof behind Popov allows exactly this one-parameter family $(1 + j\omega q)$, no more. Tilt arbitrarily and the guarantee evaporates.

## Terms used in the Popov criterion
<!-- bite: 17e34b61-04ca-4943-8b41-0a0aa621ea1a -->

1. **Popov multiplier $q$**: This is also known as the **Popov parameter**. It is a single real number you get to choose; the theorem needs only that some $q$ works, not that every $q$ works.
2. **Popov plot**: This is the curve of $(1 + j\omega q)G(j\omega)$ traced as $\omega$ runs over all frequencies, for a fixed chosen $q$. It is the locus you test against the line $\mathrm{Re}\,z = -1/b$.
3. **Loop transformation**: This is also known as **sector shifting**. It rewrites a loop with $\phi$ in $[a, b]$, $a > 0$, as a loop with $\phi - a\,u$ in $[0, b-a]$ in feedback with $G_a(s) = G(s)/(1 + aG(s))$, so the $[0, b]$ form above applies.

## Why the multiplier helps
<!-- bite: 7a96e861-5545-4e84-ae70-046219a792f4 -->

Expand the Popov value: $\mathrm{Re}[(1+j\omega q)G(j\omega)] = \mathrm{Re}\,G(j\omega) - \omega q\,\mathrm{Im}\,G(j\omega)$. At most frequencies above the phase crossover, $\mathrm{Im}\,G(j\omega)$ is negative for $\omega > 0$, so the term $-\omega q\,\mathrm{Im}\,G$ is _positive_ when $q > 0$: it lifts exactly the part of the locus that dipped left in [[control-theory/108-absolute-stability-1|lesson 108]]. Each frequency imposes a simple bound on $q$ (an inequality linear in $q$), so a worked test is bookkeeping: compute a few binding frequencies, pick $q$ past their bounds, then scan all frequencies to confirm — the runnable check does the scan.

## Worked example 1: rescuing lesson 108's failure, q = 0.5
<!-- bite: 02ca6d0c-7082-4010-8d3c-fdabf7369710 -->

**Formula.** Popov value at frequency $\omega$: $\mathrm{Re}\,G(j\omega) - \omega q\,\mathrm{Im}\,G(j\omega) + 1/b > 0$, with $b = 10$.

**Knowns:** $G(s) = 6/((s+1)(s+2))$, sector $[0, 10]$ — the loop [[control-theory/108-absolute-stability-1|lesson 108]]'s circle criterion refused (smallest real part $-0.343 < -0.1$).

**Want:** the bound on $q$ from $\omega = 3$, a chosen $q$, and the verdict $= ?$

## Worked example 1 continued: the tilt lifts the locus
<!-- bite: 13944174-53dc-4250-8f0f-f3e31b4c5722 -->

**Put in the values:** at $\omega = 3$, $G(3j) = \mathbf{-0.323 - 0.415j}$. The Popov value there is $-0.323 + 3q(0.415) + 0.1 > 0$, i.e. $q > (0.323 - 0.1)/(3 \times 0.415) = \mathbf{0.179}$. (At $\omega = 2$ the bound is only $q > 0.111$.) Choose $q = 0.5$, comfortably past both. A scan over all frequencies (the runnable check) finds the smallest Popov value is $0.100 > 0$: the tilted curve never crosses the line $\mathrm{Re}\,z = -0.1$. **Absolutely stable** — the sharper criterion certifies what the circle could not.

![The Popov plot with q equals 0.5 for gain 6 over (s plus 1)(s plus 2), sector 0 to 10: the curve stays right of the red line Re equals -0.1, with the point at omega 3 marked.](images/ct-w34-62-popov-rescue.svg)

## Worked example 2: a squared lag, sector 0 to 20
<!-- bite: 8440daeb-e157-41aa-a8ed-64e6faab60b8 -->

**Formula.** Same Popov value formula, $b = 20$, at the frequency where the locus is leftmost.

**Knowns:** $G(s) = 1/(s+1)^2$, sector $[0, 20]$. The circle test fails here: smallest real part $-0.125 < -1/20 = -0.05$.

**Want:** the bound on $q$ from $\omega = \sqrt{3}$, a chosen $q$, and the verdict $= ?$

## Worked example 2 continued: q past one fifth
<!-- bite: 44166935-fe7c-44b3-ba88-714d20cf52b9 -->

**Put in the values:** at $\omega = \sqrt{3} \approx 1.73$, $G(j\sqrt{3}) = \mathbf{-0.125 - 0.217j}$. Popov value: $-0.125 + \sqrt{3}\,q(0.217) + 0.05 > 0$ gives $q > (0.125 - 0.05)/(1.732 \times 0.217) = \mathbf{0.20}$. Choose $q = 0.5$; the scan then keeps every Popov value above $0.04$, so the loop is **absolutely stable for sector $[0, 20]$** even though its untitled locus crosses the circle line.

![The Popov plot with q equals 0.5 for 1 over (s plus 1) squared, sector 0 to 20: the curve stays right of the red line Re equals -0.05, with the point at omega 1.73 marked.](images/ct-w34-62-popov-second.svg)

## Worked example 3: shifting a general sector 1 to 3
<!-- bite: 78167b7a-3b4b-475f-9a45-c4f5423f2afd -->

**Formula.** Loop transformation: $\phi_1(u) = \phi(u) - au$ lies in $[0, b-a]$, in feedback with $G_a(s) = G(s)/(1 + aG(s))$.

**Why the sign is plus.** We take $a\,u$ out of $\phi$, so we must put it back somewhere. It goes round $G$ as a gain of $a$, and this loop has negative feedback. A plant $G$ with negative feedback of gain $a$ is $G/(1 + aG)$.

**Knowns:** $G(s) = 1/((s+1)(s+2))$, $\phi$ in sector $[1, 3]$, so $a = 1$ and $b - a = 2$.

**Want:** $G_a(s)$, its poles, and the Popov test at $\omega = 2$ with $q = 0$ $= ?$

## Worked example 3 continued: the transformed loop passes at q = 0
<!-- bite: 0c0a5100-e1ad-4f12-9806-ec721b5bfe71 -->

**Put in the values:** $G_a(s) = G/(1+G) = 1/((s+1)(s+2) + 1) = \mathbf{1/(s^2 + 3s + 3)}$, with poles $(-3 \pm j\sqrt{3})/2 = -1.5 \pm 0.866j$. Both are in the left half-plane, so $G_a$ is stable, as the simple form needs.

At $\omega = 2$ the denominator is $-4 + 6j + 3 = -1 + 6j$, so $G_a(2j) = \mathbf{(-1 - 6j)/37} \approx -0.027 - 0.162j$. With $q = 0$ the Popov value is $-0.027 + 1/2 = \mathbf{0.473} > 0$. Over all frequencies the smallest value is $0.448$, still positive.

Sometimes the multiplier is not needed; the transformation was the work. **Absolutely stable for sector $[1,3]$.**

![The locus of the transformed plant 1 over (s squared plus 3 s plus 3) staying right of the red line Re equals -0.5 for sector 0 to 2, with the point at omega 2 marked.](images/ct-w34-62-transform.svg)

## Worked example 4: a case no multiplier can save
<!-- bite: 5e7ac208-e158-4f54-b57e-36d8ae3cd5a7 -->

**Formula.** Popov value at a frequency where $G(j\omega)$ is purely real: the $q$ term vanishes (it multiplies $\mathrm{Im}\,G = 0$), leaving $\mathrm{Re}\,G + 1/b$.

**Knowns:** $G(s) = 5/((s+1)(s+2)(s+3))$, sector $[0, 20]$. At $\omega = \sqrt{11} \approx 3.32$ the denominator is $(6 - 6\omega^2) + j\omega(11 - \omega^2) = -60$, purely real.

**Want:** $G(j\sqrt{11})$ and the Popov value there, for every $q$ $= ?$

## Worked example 4 continued: stuck at minus 0.033
<!-- bite: d8b55abf-ad86-45bb-a655-52a01d73d840 -->

**Put in the values:** $G(j\sqrt{11}) = 5/(-60) = \mathbf{-1/12} \approx -0.0833$, purely real. The Popov value is $-1/12 + 1/20 = \mathbf{-0.033} < 0$ — and since $\mathrm{Im}\,G = 0$ at this frequency, **no choice of $q$ changes it**. Popov fails outright. As ever, that is "not certified", not "unstable": the loop might still be absolutely stable by a proof this criterion cannot give, or a destabilising $\phi$ might exist — other methods (simulation, [[control-theory/111-nonlinear-design-1|lesson 111]]'s describing functions) would have to look.

![The locus of 5 over three lags crossing the real axis at -0.0833, left of the red line Re equals -0.05, where the Popov value is -0.033 for every q.](images/ct-w34-62-popov-fail.svg)

## Runnable check: scan the Popov values
<!-- bite: 06f955a1-05bb-44a8-9aa0-a357e3fc69c2 -->

Worked example 1 as code (no libraries): save as `popov.py` and run `python3 popov.py` from the folder containing it. It scans 2001 logarithmically spaced frequencies for $q = 0$ (the circle test) and $q = 0.5$:

## Runnable check continued: the program
<!-- bite: 764f3f6f-1869-4067-9b44-05ac8b2d85e5 -->

```python
# popov.py — run: python3 popov.py
import math

def G(w):
    s = 1j * w
    return 6 / ((s + 1) * (s + 2))

def popov_min(q):
    best = 1e9
    for i in range(2001):
        w = 10 ** (-2 + i * 5 / 2000)
        val = ((1 + 1j * w * q) * G(w)).real + 0.1
        best = min(best, val)
    return best

print(f"q = 0:   smallest Popov value {popov_min(0):.3f} (fails, must stay above 0)")
print(f"q = 0.5: smallest Popov value {popov_min(0.5):.3f} (passes)")
```

## Runnable check continued: what you should see
<!-- bite: 4c4177ca-85b9-4a36-ad36-9d316e6ffc6f -->

```text
q = 0:   smallest Popov value -0.243 (fails, must stay above 0)
q = 0.5: smallest Popov value 0.100 (passes)
```

The first line is [[control-theory/108-absolute-stability-1|lesson 108]]'s failure (−0.343 + 0.1 = −0.243); the second is worked example 1's rescue. The scan's minimum for $q = 0.5$ sits at the high-frequency end, where the Popov value settles to $1/b = 0.1$ — comfortably positive, exactly as the theorem needs.

## Common pitfalls
<!-- bite: 6a81cc97-24ff-41cd-bfb1-6dffa0e8a011 -->

1. **Forgetting the $+1/b$.** The test value is $\mathrm{Re}[(1+j\omega q)G(j\omega)] + 1/b$; dropping the term shifts every bound and can invent or destroy passes.
2. **Sign slip in the expansion.** $\mathrm{Re}[(1+j\omega q)G] = \mathrm{Re}\,G - \omega q\,\mathrm{Im}\,G$. With $\mathrm{Im}\,G < 0$ (usual lag), positive $q$ helps; writing a plus sign flips the rescue into a failure.
3. **Testing only the frequencies you computed by hand.** Hand points give _bounds_ on $q$; the guarantee needs the whole scan (or a proof). The runnable check is part of the method.

## Common pitfalls continued: scope
<!-- bite: ea2ec9b2-9a66-4f0f-8273-94a8a0f137a1 -->

4. **Reading a Popov failure as instability.** Worked example 4 cannot be certified by Popov, full stop. It may be stable for every $\phi$ in the sector by another argument.
5. **Skipping the transformation for $a > 0$.** The criterion as stated is for $[0, b]$. A sector $[1, 3]$ loop must first become a $[0, 2]$ loop around $G_a$; testing $G$ directly against $1/3$ is a different, wrong test.
6. **Ignoring the transformed poles.** $G_a = G/(1+aG)$ must itself be stable for the simple form. If $1 + aG = 0$ has right-half-plane roots, the bookkeeping changes (see Limits).

## Limits: sharper, still sufficient, still static
<!-- bite: 153aef19-e8b7-445b-90f6-e2eeccd612f1 -->

- **Still only sufficient.** Popov certifies strictly more loops than the circle (worked examples 1–2), but worked example 4 shows a loop it cannot certify either way, and genuinely absolutely stable loops can defeat both criteria.
- **One multiplier, searched by hand or scan.** Feasibility in $q$ is an interval problem (each frequency bounds $q$ linearly); with the transformed loop or unstable $G$, the interval logic needs the encirclement-aware versions.
- **Static, memoryless $\phi$.** Hysteresis and backlash remain outside, exactly as in [[control-theory/108-absolute-stability-1|lesson 108]]. The transformation shifts sector bounds; it does not add memory.
- **Strictness at the boundary.** The condition is strict ($> 0$); a Popov value touching 0 at some frequency is the boundary case, where the guarantee (and usually the loop's margins) has vanished.

## Check your understanding
<!-- bite: cd7e2f59-6779-41f3-96b7-8717df366875 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6fbef530" -->
   What does $q = 0$ reduce the Popov criterion to?

   - [ ] The Routh test
   - [x] [[control-theory/108-absolute-stability-1|Lesson 108]]'s half-plane circle test for sector $[0, b]$
   - [ ] A describing-function balance
   - [ ] The Lyapunov equation

   <details><summary>Answer</summary>

   With $q = 0$ the condition is $\mathrm{Re}\,G(j\omega) + 1/b > 0$ for all $\omega$ — the locus staying right of $\mathrm{Re}\,z = -1/b$.

   </details>

2. <!-- q: exact id="7eb5ddf1" answer="0.3" sigfigs="2" -->
   For $G(s) = 1/(s+1)^2$ at $\omega = 1$, $G(j) = -0.5j$. With $q = 0.5$ and sector $[0, 20]$, what is the Popov value $\mathrm{Re}[(1+jq)G(j)] + 1/20$?

   <details><summary>Answer</summary>

   $\mathrm{Re}[(1+0.5j)(-0.5j)] = \mathrm{Re}[0.25 - 0.5j] = 0.25$; plus $1/20 = 0.05$ gives $\mathbf{0.30}$.

   </details>

3. <!-- q: mcq id="1c40a8d4" -->
   At a frequency where $\mathrm{Im}\,G(j\omega) = 0$ and $\mathrm{Re}\,G(j\omega) + 1/b < 0$, Popov:

   - [ ] Passes for large negative $q$
   - [ ] Passes for large positive $q$
   - [x] Fails for every $q$, because the multiplier term vanishes there
   - [ ] Passes only if $b$ is small

   <details><summary>Answer</summary>

   The Popov value there is $\mathrm{Re}\,G + 1/b$ regardless of $q$ (worked example 4). No tilt helps at that frequency.

   </details>

4. <!-- q: open id="0e684337" -->
   Why does positive $q$ usually help, for a typical lag plant?

   <details><summary>Answer</summary>

   The Popov value is $\mathrm{Re}\,G - \omega q\,\mathrm{Im}\,G + 1/b$. For a lag at $\omega > 0$, $\mathrm{Im}\,G$ is negative, so $-\omega q\,\mathrm{Im}\,G$ is positive when $q > 0$ — it lifts precisely the leftward-dipping part of the locus.

   </details>

5. <!-- q: open id="87237208" -->
   A loop has $\phi$ in sector $[2, 5]$. What must you do before applying the Popov criterion stated in this lesson?

   <details><summary>Answer</summary>

   Transform it: $\phi_1 = \phi - 2u$ lies in $[0, 3]$, and the linear part becomes $G_a = G/(1 + 2G)$. Test $G_a$ against $1/(b-a) = 1/3$; testing $G$ directly would use the wrong sector.

   </details>

## Check your understanding: worked problems
<!-- bite: da6e136b-9e68-43bb-9a4b-bea443b4f242 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="8a54d8ca" answer="3" -->
   $\phi$ lies in sector $[2, 5]$. After the loop transformation, in which sector $[0, \,?]$ does $\phi_1(u) = \phi(u) - 2u$ lie? Give the upper bound.

   <details><summary>Answer</summary>

   $b - a = 5 - 2 = \mathbf{3}$: guaranteed ratio between 0 and 3.

   </details>

2. <!-- q: exact id="70976717" answer="0.111" sigfigs="2" -->
   For $G(s) = 6/((s+1)(s+2))$ at $\omega = 2$, $G(2j) = -0.3 - 0.9j$, sector $[0, 10]$. What bound does this frequency impose: the smallest $q$ with $-0.3 + 2q(0.9) + 0.1 > 0$?

   <details><summary>Answer</summary>

   $1.8q > 0.2$, so $q > 0.2/1.8 = \mathbf{0.11}$.

   </details>

3. <!-- q: mcq id="41df53a6" -->
   The transformed plant is $G_a(s) = 1/(s^2 + 3s + 3)$ with poles at $-1.5 \pm 0.866j$. For the simple Popov form, those poles are:

   - [x] Fine — both in the left half-plane, as required
   - [ ] A failure, because $G_a$ is not the original $G$
   - [ ] Fine only if $q = 0$
   - [ ] A failure, because the poles are complex

   <details><summary>Answer</summary>

   Stability of the (transformed) linear part is the hypothesis; both poles satisfy it. Complex poles are fine: only the real part, $-1.5$, decides stability.

   </details>

4. <!-- q: sketch id="2d727c38" -->
   Sketch the Popov plot for $G(s) = 6/((s+1)(s+2))$, sector $[0, 10]$, with $q = 0.5$. Mark the boundary line and where the $\omega = 3$ point sits.

   <details><summary>Answer</summary>

   ![Answer sketch: the tilted Popov curve staying right of the red line Re equals -0.1, with the omega 3 point marked to the right of the line.](images/ct-w34-62-popov-rescue.svg)

   What to check:
   - The boundary is $\mathrm{Re}\,z = -0.1$ (from $1/b$ with $b = 10$).
   - The whole tilted curve stays right of it; the smallest Popov value is $0.100$.
   - The $\omega = 3$ point is right of the line by the margin the $q = 0.5$ term added.

   </details>

## Before moving on
<!-- bite: 74011ef7-3ac9-4127-b5bc-908435f67209 -->

You can state Popov's criterion, bound $q$ frequency by frequency, transform general sectors, and spot the failures no multiplier can fix. **Next:** [[control-theory/110-envelope-methods|110 — Envelope Methods]], which stops asking only "stable or not?" and instead predicts the size of the oscillation when one occurs.

## Related
<!-- bite: 6cd72a5b-b3f9-4dfd-88ba-d41a5f10c157 -->

- Previous: [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]] — Popov with $q = 0$ is its half-plane test; worked example 1 here re-tests its failure.
- [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]]: the energy proof behind both criteria.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 110c3c89-1ff6-464c-be84-7d65897c2423 -->

**Level:** Advanced. **Covers:** the Popov criterion and Popov plot, the multiplier as a per-frequency bound on $q$, the sector-shifting loop transformation, and worked verdicts in both directions — a circle-failure rescue, a squared-lag pass, a transformed-sector pass, and a multiplier-proof failure — each pictured, with a runnable Popov scan checked against them.

**Where it sits:** lesson 109 of 122, part 2 of 2 on absolute stability.

Planned from the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave34.py`; the runnable check was extracted and run with the output shown.
