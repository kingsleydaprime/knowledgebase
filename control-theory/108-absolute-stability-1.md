---
id: ead11f4b-6bd6-4a6e-abe6-b7a9a350618c
---

# Absolute Stability 1: The Circle Criterion

[[control-theory/105-lyapunov-stability-7|Lesson 105]] found a Lyapunov function for every stable linear system. But a loop whose nonlinearity is unknown — only bounded between two slopes — is never just one linear system. Can one picture guarantee stability for every nonlinearity in between? The circle criterion answers yes, by drawing one disc and keeping a Nyquist locus out of it.

## Before you start
<!-- bite: 1b7a7d71-82b9-4cbf-9d84-90d44ebbaa22 -->

You should have read [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]] (reading $G(j\omega)$ loci), and [[control-theory/86-nonlinear-systems|86 — Nonlinear Systems]] (sector nonlinearities).

After this lesson you will be able to:

1. say what a sector nonlinearity and absolute stability are;
2. state the circle criterion for a loop with a sector nonlinearity;
3. compute Nyquist points of a transfer function and test them against the circle's disc or half-plane;
4. read a failure honestly: the criterion is sufficient, so failing it proves nothing either way.

## What absolute stability is
<!-- bite: 77876754-aedd-4acf-b0c4-b80ab735f292 -->

In words first: a loop contains a static nonlinearity whose exact curve you do not know, but whose slope is trapped between two bounds. Absolute stability asks whether **every** such nonlinearity — every curve in the trap — leaves the loop stable.

The setup is the standard feedback loop of [[control-theory/86-nonlinear-systems|lesson 86]]: a linear transfer function $G(s)$ in feedback with a memoryless nonlinearity $\phi(u)$ (think saturation, dead zone, or any curve through the origin). No dynamics hide inside $\phi$; it is a curve, not a subsystem.

## Think of it like this
<!-- bite: e94777e8-9bed-4609-8eb7-21acf4512c3f -->

A spring whose stiffness was quoted as "somewhere between soft and stiff" — you do not know the exact curve of force against stretch, only that it always lies between two straight lines through the origin. You still have to certify that the structure stands for every spring in that range. The disc in this lesson is the forbidden region: if the linear part's frequency response never enters it, no spring in the range can tip the loop over.

**Where the analogy stops working.** A real spring's curve also depends on history (hysteresis, fatigue). The criterion assumes a fixed curve — memoryless — so a spring that softens as you load it is outside this lesson entirely.

## Terms used in absolute stability
<!-- bite: 27929a61-bb35-4b31-b1f1-3defa43ab7e9 -->

1. **Sector $[a, b]$**: This is the trap between two lines through the origin. A nonlinearity $\phi$ is **in the sector $[a,b]$** when $a \le \phi(u)/u \le b$ for every $u \ne 0$ (with $\phi(0) = 0$). A saturation with slope 1 up to its limit lies in $[0, 1]$: its ratio is 1 for small inputs and falls towards 0 for large ones.
2. **Absolute stability**: This is also known as **stability for the whole sector**. It means the closed loop is stable for every memoryless $\phi$ in the sector, not just for one known curve.
3. **The circle criterion**: This is also known as the **circle theorem** in its commuting form. It is a sufficient test, drawn as a disc (or half-plane) in the Nyquist plane: keep the locus of $G(j\omega)$ out of the disc's interior and absolute stability follows.

## The disc, stated before any test
<!-- bite: 8a4322f3-b335-4dd7-881c-dd74e3f185fd -->

In words first: the two sector bounds become two points on the negative real axis, and the forbidden region is the disc stretched between them. Here is the precise statement used throughout this lesson: $G(s)$ is stable (all poles in the open left half-plane), $\phi$ is memoryless and in sector $[a, b]$ with $0 \le a < b$. The disc has diameter endpoints $-1/a$ and $-1/b$ on the negative real axis, so its centre and radius are

$$c = -\frac{1}{2}\left(\frac{1}{a} + \frac{1}{b}\right), \qquad r = \frac{1}{2}\left(\frac{1}{a} - \frac{1}{b}\right)$$

When $a = 0$ the endpoint $-1/a$ runs off to infinity and the disc becomes the half-plane $\mathrm{Re}\,z < -1/b$.

## The circle criterion test
<!-- bite: 9c9bee51-7fe5-435d-8f2b-67c8003da1c1 -->

**Circle criterion:** if the Nyquist locus $G(j\omega)$ does not intersect the interior of the disc, the loop is absolutely stable for every $\phi$ in $[a, b]$.

![The locus of 1 over (s plus 1) cubed staying clear of the disc centred at -0.75 with radius 0.25 for sector 1 to 2.](images/ct-w34-61-disc-pass.svg)

Two warnings before the examples. The test is **sufficient, not necessary**: entering the disc means "no guarantee from this test", not "unstable" — [[control-theory/109-absolute-stability-2|lesson 109]] will rescue one such case. And "stable $G$" is a real hypothesis: with right-half-plane poles the count of required encirclements changes (see Limits).

## Worked example 1: a half-plane pass, sector 0 to 1
<!-- bite: d92e2c88-8b19-4884-8e25-dbf38b1414b1 -->

**Formula.** With $a = 0$ the boundary is the line $\mathrm{Re}\,z = -1/b$. Test points come from $G(j\omega) = 1/((1+j\omega)(2+j\omega))$.

**Knowns:** $G(s) = 1/((s+1)(s+2))$, sector $[0, 1]$ (a saturation-like $\phi$), so the forbidden half-plane is $\mathrm{Re}\,z < -1$.

**Want:** $G(j)$ at $\omega = 1$, $G(2j)$ at $\omega = 2$, the smallest real part on the locus, and the verdict $= ?$

## Worked example 1 continued: the locus stays clear
<!-- bite: 268b74ac-30e3-4a1c-9d4a-f35fb15a0330 -->

**Put in the values:** $G(j) = 1/((1+j)(2+j)) = 1/(1+3j) = \mathbf{0.1 - 0.3j}$ and $G(2j) = \mathbf{-0.05 - 0.15j}$. Scanning the locus, the smallest real part is $\mathbf{-0.057}$ (near $\omega = 2.5$), comfortably right of the boundary line $\mathrm{Re}\,z = -1$. The locus never enters the forbidden half-plane, so the loop is **absolutely stable for every $\phi$ in $[0,1]$** — saturation included, with no simulation needed.

![The Nyquist locus of 1 over (s plus 1)(s plus 2) kept right of the red boundary line Re equals -1, for sector 0 to 1; the smallest real part on the locus is -0.057.](images/ct-w34-61-halfplane-pass.svg)

## Worked example 2: the same shape failing, sector 0 to 10
<!-- bite: e5f0d767-48db-4fe7-9792-f0620fbb4af1 -->

**Formula.** Same test with $b = 10$: the boundary moves to $\mathrm{Re}\,z = -1/10 = -0.1$, and now the numerator is 6.

**Knowns:** $G(s) = 6/((s+1)(s+2))$, sector $[0, 10]$, boundary $\mathrm{Re}\,z < -0.1$ forbidden.

**Want:** the locus point at $\omega = 2$ and the verdict $= ?$

## Worked example 2 continued: inside the forbidden region
<!-- bite: 5af98cdb-bc3b-42fe-aa26-6aae39c5fa80 -->

**Put in the values:** $G(2j) = 6/((1+2j)(2+2j)) = \mathbf{-0.3 - 0.9j}$. Its real part $-0.3$ is left of the boundary $-0.1$: the locus enters the forbidden half-plane, and the scan's smallest real part is $-0.343$. So the circle criterion **fails to guarantee** absolute stability here. Read that correctly: it does not prove the loop unstable for some $\phi$ in $[0,10]$; it proves only that this test cannot certify it. [[control-theory/109-absolute-stability-2|Lesson 109]] re-tests this exact loop with a sharper criterion.

![The locus of 6 over (s plus 1)(s plus 2) crossing the red boundary Re equals -0.1, with the point at omega 2 inside the forbidden half-plane for sector 0 to 10.](images/ct-w34-61-halfplane-fail.svg)

## Worked example 3: a finite disc pass, sector 1 to 2
<!-- bite: 9d9972e1-1f14-4a5e-9f09-09682849b1b2 -->

**Formula.** Centre $c = -\tfrac12(1/a + 1/b)$ and radius $r = \tfrac12(1/a - 1/b)$; test by distance from $c$.

**Knowns:** $G(s) = 1/(s+1)^3$, sector $[1, 2]$, so endpoints are $-1$ and $-1/2$.

**Want:** $c$, $r$, the locus crossing at $\omega = \sqrt{3}$, and the verdict $= ?$

## Worked example 3 continued: clear of the disc
<!-- bite: e9ca1a6d-0af7-45ee-a654-9569c3454f72 -->

**Put in the values:** $c = -\tfrac12(1 + 1/2) = \mathbf{-0.75}$ and $r = \tfrac12(1 - 1/2) = \mathbf{0.25}$. At $\omega = \sqrt{3} \approx 1.73$ the locus crosses the real axis at $G(j\sqrt{3}) = \mathbf{-0.125}$, a full $0.625$ from the centre — outside the disc. The closest the whole locus comes to the centre is $0.536$, still more than twice the radius. **Absolutely stable for every $\phi$ in $[1,2]$.**

![The locus of 1 over (s plus 1) cubed staying clear of the red disc centred at -0.75 with radius 0.25 for sector 1 to 2; the real-axis crossing -0.125 is marked.](images/ct-w34-61-disc-pass.svg)

## Worked example 4: a finite disc failure, sector 4 to 16
<!-- bite: 53b79512-5f15-47b9-9553-bd494ee45c37 -->

**Formula.** Same centre-and-radius formulas; same locus, tighter sector bounds.

**Knowns:** $G(s) = 1/(s+1)^3$, sector $[4, 16]$, so endpoints are $-1/4 = -0.25$ and $-1/16 = -0.0625$.

**Want:** $c$, $r$, and whether the crossing $-0.125$ lies inside $= ?$

## Worked example 4 continued: the crossing is inside
<!-- bite: e28207fa-38f2-48d8-9b50-1db74eaea484 -->

**Put in the values:** $c = -\tfrac12(1/4 + 1/16) = \mathbf{-0.15625}$ and $r = \tfrac12(1/4 - 1/16) = \mathbf{0.09375}$. The crossing point $-0.125$ is only $|-0.125 + 0.15625| = \mathbf{0.03125}$ from the centre — well inside the disc. The circle criterion **cannot certify** this loop for sector [4, 16]. Note the lesson the pair teaches: widening the sector (from [1, 2] to [4, 16]) shrinks the disc towards the origin, into the locus's path.

![The same cubic locus crossing the real axis at -0.125, now inside the small red disc centred at -0.156 with radius 0.094 for sector 4 to 16.](images/ct-w34-61-disc-fail.svg)

## Runnable check: compute the locus points
<!-- bite: 575195cd-e361-44a9-b97f-121cd6082c95 -->

Both worked examples 1 and 2 as a scan (no libraries): save as `nyquist_points.py` and run `python3 nyquist_points.py` from the folder containing it. It prints the smallest real part for numerator 1 (boundary −1) and numerator 6 (boundary −0.1), and the $\omega = 2$ point from worked example 2:

## Runnable check continued: the program
<!-- bite: eac7e77c-f983-4335-987e-a9f30de914d3 -->

```python
# nyquist_points.py — run: python3 nyquist_points.py
def G(w, num):
    s = 1j * w
    return num / ((s + 1) * (s + 2))

for num in (1, 6):
    worst = min(G(10 ** (-2 + i * 5 / 2000), num).real for i in range(2001))
    print(f"numerator {num}: smallest real part {worst:.3f}")
print("point at w = 2, numerator 6:", G(2, 6))
```

## Runnable check continued: what you should see
<!-- bite: 075abb12-ad38-403a-96ee-03fdf19a0ad0 -->

```text
numerator 1: smallest real part -0.057
numerator 6: smallest real part -0.343
point at w = 2, numerator 6: (-0.3-0.8999999999999999j)
```

Those three lines are the whole verdict of worked examples 1 and 2: −0.057 stays right of −1 (pass), −0.343 crosses −0.1 (no guarantee), and the $\omega = 2$ point matches the hand calculation.

## Common pitfalls
<!-- bite: 3bbb161b-276c-48eb-a0c6-f118d163e653 -->

1. **Reading a failure as instability.** The criterion is sufficient only. Entering the disc removes the guarantee; it does not exhibit an unstable $\phi$.
2. **Forgetting the minus sign in $-1/a$.** The disc lives on the _negative_ real axis. Plotting $+1/a$ certifies a loop that was never tested.
3. **Using the finite disc when $a = 0$.** The endpoint $-1/0$ is infinity: the region is the half-plane $\mathrm{Re}\,z < -1/b$, not a big disc.

## Common pitfalls continued: hypotheses
<!-- bite: fc968b55-fa68-473e-b69d-b4bf5941257b -->

4. **Skipping the "stable $G$" hypothesis.** With right-half-plane poles the required locus behaviour includes encirclements of the disc; the plain "stay out" test is for stable $G$ in this lesson's form.
5. **Sector bounds that only hold locally.** $[a,b]$ must trap $\phi(u)/u$ for _every_ $u$, including huge ones. A saturation's ratio tends to 0, which is exactly why $[0,1]$ works.
6. **Applying it to hysteresis.** The theorem's $\phi$ is a fixed memoryless curve. Backlash and relays with memory are outside it — [[control-theory/111-nonlinear-design-1|lesson 111]] predicts their oscillations by other means.

## Limits: what the disc does not cover
<!-- bite: e9f8c708-6571-419e-b7a5-433a82b1bc53 -->

- **Sufficient, not necessary.** Worked example 2's loop may still be absolutely stable; this test simply cannot say so. [[control-theory/109-absolute-stability-2|Lesson 109]]'s Popov criterion certifies more cases.
- **Stable linear part, in this form.** Unstable $G$ needs the encirclement-count version of the theorem; poles on the imaginary axis need care at the disc boundary.
- **Static nonlinearity only.** No hysteresis, no dynamics, no time variation inside $\phi$. The sector trap must hold as a curve, for all inputs, all the time.
- **Sector through the origin.** $\phi(0) = 0$ and the ratio condition are built in; a biased nonlinearity (nonzero at zero input) must be shifted first, as [[control-theory/109-absolute-stability-2|lesson 109]]'s transformation shows for bounds.

## Check your understanding
<!-- bite: cd790353-5809-4ca0-bbad-6b8aed082f34 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bcd7b945" -->
   A loop's Nyquist locus enters the circle-criterion disc. What follows?

   - [ ] The loop is unstable for some nonlinearity in the sector
   - [x] The criterion gives no guarantee; stability is undecided by this test
   - [ ] The loop is absolutely stable
   - [ ] The sector bounds must be wrong

   <details><summary>Answer</summary>

   The test is sufficient only. Entering the disc removes the certificate; it does not construct a destabilising $\phi$.

   </details>

2. <!-- q: exact id="8ca34ad2" answer="0.1" -->
   For $G(s) = 1/((s+1)(s+2))$, what is the real part of $G(j)$ at $\omega = 1$?

   <details><summary>Answer</summary>

   $G(j) = 1/(1+3j) = 0.1 - 0.3j$, so the real part is $\mathbf{0.1}$.

   </details>

3. <!-- q: mcq id="7f5bd960" -->
   Why is a saturation with slope 1 in sector $[0, 1]$ rather than $[1, 1]$?

   - [x] Its ratio $\phi(u)/u$ is 1 for small $u$ but falls towards 0 for large $u$
   - [ ] It is not in any sector through the origin
   - [ ] Saturations have slope 0 everywhere
   - [ ] The sector must contain 0 as a slope for stable $G$

   <details><summary>Answer</summary>

   Inside its linear range the ratio is exactly 1; beyond the limit the output stops growing, so the ratio drops towards 0. The trap $[0,1]$ covers both regimes.

   </details>

4. <!-- q: open id="8c3d302a" -->
   What goes wrong if you apply the finite-disc test with $a = 0$?

   <details><summary>Answer</summary>

   The endpoint $-1/a$ is infinite, so there is no finite disc: the forbidden region is the half-plane $\mathrm{Re}\,z < -1/b$. Drawing a large finite disc centred near $-1/b$ misplaces the boundary far from where the theorem puts it.

   </details>

5. <!-- q: open id="7addf7a6" -->
   A colleague says: "The locus entered the disc, so I found an unstable nonlinearity." What is missing from that claim?

   <details><summary>Answer</summary>

   Everything after the colon. The circle criterion is only sufficient: area inside the disc is where the _proof_ breaks down, not where an unstable $\phi$ lives. Exhibiting one stability-breaking curve requires separate work (or a sharper criterion, [[control-theory/109-absolute-stability-2|lesson 109]]).

   </details>

## Check your understanding: worked problems
<!-- bite: 3d7d23a0-1ad6-4bca-82ab-b005af2053b0 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="8d5f0f3f" answer="-0.3333" accept="-1/3" sigfigs="2" -->
   For sector $[2, 6]$, the disc endpoints are $-1/2$ and $-1/6$. What is the centre $c = -\tfrac12(1/2 + 1/6)$?

   <details><summary>Answer</summary>

   $c = -\tfrac12 \times 2/3 = \mathbf{-1/3} \approx -0.33$.

   </details>

2. <!-- q: exact id="31511865" answer="0.16667" accept="1/6" sigfigs="2" -->
   For the same sector $[2, 6]$, what is the radius $r = \tfrac12(1/2 - 1/6)$?

   <details><summary>Answer</summary>

   $r = \tfrac12 \times 1/3 = \mathbf{1/6} \approx 0.17$.

   </details>

3. <!-- q: mcq id="312b756c" -->
   $G(s) = 1/(s+1)^2$ has smallest real part $-0.125$ on its locus. For sector $[0, 4]$ (boundary $\mathrm{Re}\,z = -0.25$) the circle criterion:

   - [ ] Fails, because $-0.125$ is negative
   - [x] Passes: $-0.125$ is right of $-0.25$, so the locus avoids the half-plane
   - [ ] Passes only for linear $\phi$
   - [ ] Needs the finite-disc formulas with $a = 0$

   <details><summary>Answer</summary>

   With $a = 0$ the region is $\mathrm{Re}\,z < -1/4 = -0.25$. The locus's smallest real part, $-0.125$, never crosses it: absolutely stable for every $\phi$ in $[0,4]$.

   </details>

4. <!-- q: sketch id="294d0690" -->
   Sketch the Nyquist locus of $G(s) = 1/(s+1)^3$ and the disc for sector $[1, 2]$. Mark where the locus crosses the real axis.

   <details><summary>Answer</summary>

   ![Answer sketch: the cubic locus crossing the real axis at -0.125, clear of the red disc centred at -0.75 with radius 0.25.](images/ct-w34-61-disc-pass.svg)

   What to check:
   - The disc is centred at $-0.75$ with radius $0.25$ (endpoints $-1$ and $-0.5$).
   - The locus crosses the axis at $-0.125$, to the right of the disc.
   - No part of the locus enters the disc, so the criterion passes.

   </details>

## Before moving on
<!-- bite: 5e53a591-c6d3-405c-a449-4323e5d8be85 -->

You can state the circle criterion, compute its disc, and test a locus against it. **Next:** [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]], which adds one free multiplier to the test and certifies loops — like worked example 2 here — that the disc had to refuse.

## Related
<!-- bite: 019291e1-183d-4c81-b1ad-cf759fd11454 -->

- Previous: [[control-theory/107-gradient-system-decomposition|107 — Gradient System Decomposition]]: finding the downhill part of a system you know exactly.
- [[control-theory/106-lyapunov-stability-8|106 — Lyapunov Stability 8: The Lyapunov Equation, Worked]] — its quadratic $V$ becomes the proof engine behind these frequency-domain tests.
- [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]]: reading the loci tested here.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 8f67ec9a-171b-4be4-a5eb-7a18ec694730 -->

**Level:** Advanced. **Covers:** sector nonlinearities, absolute stability, the circle criterion's disc and half-plane forms, and testing Nyquist loci against them — four formula-first worked examples (pass and fail in both forms), each pictured, and a runnable locus scan checked against them.

**Where it sits:** lesson 108 of 122, part 1 of 2 on absolute stability, after the Lyapunov lessons.

Planned from the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave34.py`; the runnable check was extracted and run with the output shown.
