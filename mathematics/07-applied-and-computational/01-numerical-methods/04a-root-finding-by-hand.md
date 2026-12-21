---
id: d57e2caf-77ae-411b-99a3-259d1e108ba8
---

# Root Finding by Hand: Bisection, Regula Falsi, Newton and Secant

**Root finding by hand is running bisection, regula falsi, Newton–Raphson and the secant method as iteration tables, one row per step, until the estimate stops changing.**

## Before you start
<!-- bite: 2fa7ef92-5661-4522-bf71-1bb14502f3fc -->

You should have read [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]] and [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2|Root Finding 2]], and be able to differentiate polynomials, $\ln x$ and $e^x$.

After this lesson you will be able to:

1. check that an interval brackets a simple root, and say how many bisection steps a tolerance needs;
2. fill in iteration tables for bisection, regula falsi, Newton–Raphson and the secant method;
3. choose a stopping rule and quote the error;
4. run a hybrid "relay" of methods and explain why each runner is placed where it is.

All the worked examples use $f(x) = x^3 + x - 3$, whose root is $r = 1.213412$, so you can watch the methods race.

## What the hand methods are
<!-- bite: b1deb2af-1686-40da-89d2-746bcccc5ec9 -->

[[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]] and [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2|2]] explained the methods and when to use each. How do they behave when you run them yourself, step by step? They fall into two families.

**Bracketing methods** rest on the **Intermediate Value Theorem**: if $f$ is continuous and $f(a)f(b) < 0$, there is at least one simple root in $[a, b]$. Bisection and regula falsi keep a sign change inside the bracket, so they **cannot fail**, but they are slow.

**Open methods** rest on the **Mean Value Theorem**: close to a point, a curve looks like a straight line, so follow a line to the axis. Newton–Raphson and the secant method are fast, but only once you are close; from a bad start they can wander off.

**Check the bracket first.** For $x^3 + x - 3$ on $[1, 2]$: $f(1) = -1$ and $f(2) = 7$, opposite signs, so a root lies inside. $f'(x) = 3x^2 + 1$ is never 0, so it is a simple (first-order) root and the only one.

## Think of it like this
<!-- bite: fcd3c47e-e548-412c-986d-fb66cc86c34e -->

Think of the game "guess my number between 1 and 1,000", where the only answer you get is "higher" or "lower". If you always guess the middle, you are sure to find it within ten guesses, however the number was chosen. That is bisection: it uses only the sign of $f$, so it is safe but gains one binary digit per guess. A friend who also says "warm, very warm" lets you jump much faster, but if the hints mislead you, you jump the wrong way. That is an open method such as Newton's: it uses the size of $f$ and its slope.

Where it stops matching: the game has an exact answer you eventually say out loud, but a root is usually irrational, so you stop at a tolerance and quote the error.

## Bisection
<!-- bite: ea321f47-66f2-4471-86a0-dec4053bdc33 -->

**Formula.** $c = (a + b)/2$. Keep the half where the sign changes: if $f(a)f(c) < 0$ the root is in $[a, c]$, otherwise in $[c, b]$.

**Error.** After $n$ halvings the bracket has width $(b - a)/2^n$, and the midpoint is within half of that. To guarantee a bracket of width $\varepsilon$ you need $n \ge \log_2\big((b - a)/\varepsilon\big)$ steps.

The method uses only the **sign** of $f$, never its size: that is why it is safe and why it is slow (one binary digit per step).

## Worked example 1: bisection
<!-- bite: fff0dedf-9dc8-48a5-9a48-2c7155224503 -->

**Formula.** $c = (a + b)/2$; keep the half with the sign change.

**What we know:** $f(x) = x^3 + x - 3$ on $[1, 2]$, $f(1) = -1$, $f(2) = 7$. **What we want:** four bisection steps, and the number of steps for a bracket of width $10^{-4}$.

**Put in the values:**

| $n$ | $[a, b]$ | $c$ | $f(c)$ | keep |
|---|---|---|---|---|
| 1 | $[1, 2]$ | 1.5 | $+1.875$ | $[1, 1.5]$ |
| 2 | $[1, 1.5]$ | 1.25 | $+0.203125$ | $[1, 1.25]$ |
| 3 | $[1, 1.25]$ | 1.125 | $-0.451172$ | $[1.125, 1.25]$ |
| 4 | $[1.125, 1.25]$ | 1.1875 | $-0.137939$ | $[1.1875, 1.25]$ |

After four steps the root is in $[1.1875, 1.25]$, width $1/16$. For width $10^{-4}$: $n \ge \log_2(10^4) = 13.3$, so **14 steps**.

## Seeing worked example 1
<!-- bite: f5b1c6f3-50df-47c0-b08e-67005ede8570 -->

![Bisection on x cubed plus x minus 3 from [1, 2]. Left: the curve with the midpoints 1.5, 1.25 and 1.125 marked on it and the root 1.2134. Right: the bracket halving from [1, 2] to [1, 1.5], [1, 1.25] and [1.125, 1.25], with the root always inside.](../../images/geg412-03a-bisection.svg)

## Regula falsi (false position)
<!-- bite: a626e80b-bfc0-463b-b747-251aa250d190 -->

**Formula.** Join $(a, f(a))$ and $(b, f(b))$ with a straight line and take where it crosses the axis:

$c = \dfrac{a\,f(b) - b\,f(a)}{f(b) - f(a)}$

Then keep the sign change, exactly as in bisection. $c$ is a **weighted** midpoint: it leans towards the end where $|f|$ is smaller, which is usually nearer the root.

**Its weakness:** when the curve bends one way across the bracket, one end never moves. The estimates creep up on the root from one side, and the bracket does not shrink to zero.

## Worked example 2: regula falsi
<!-- bite: e61c8982-4a1d-4698-ac31-e643daae15f8 -->

**Formula.** $c = \big(a f(b) - b f(a)\big)/\big(f(b) - f(a)\big)$.

**What we know:** $f(x) = x^3 + x - 3$ on $[1, 2]$. **What we want:** four regula falsi steps.

**Put in the values:** step 1: $c = \big(1(7) - 2(-1)\big)/\big(7 - (-1)\big) = 9/8 = 1.125$, $f(c) = -0.451172$, so the bracket becomes $[1.125, 2]$.

| $n$ | $a$ | $b$ | $c$ | $f(c)$ |
|---|---|---|---|---|
| 1 | 1 | 2 | 1.125 | $-0.451172$ |
| 2 | 1.125 | 2 | 1.177982 | $-0.187403$ |
| 3 | 1.177982 | 2 | 1.199415 | $-0.075112$ |
| 4 | 1.199415 | 2 | 1.207914 | $-0.029671$ |

The right end stays at 2 the whole time. After four steps the error is still 0.0055: better than bisection's first steps, worse later.

## Seeing worked example 2
<!-- bite: df1a9937-eb44-43ac-8ea6-6b8df0d332a1 -->

![Regula falsi on x cubed plus x minus 3. Left: chords from the points at x = 1, 1.125 and 1.1780 to the fixed end (2, 7) cut the axis at 1.125, 1.1780 and 1.1994. Right: a zoom showing all three estimates to the left of the root 1.2134.](../../images/geg412-03a-falsi.svg)

## Worked example 3: Newton–Raphson
<!-- bite: eb8516fe-91dd-4322-aca7-3f852f0da21a -->

**Formula.** $x_{n+1} = x_n - f(x_n)/f'(x_n)$: follow the tangent at $x_n$ down to the axis. It fails if $f'(x_n) = 0$.

**What we know:** $f(x) = x^3 + x - 3$, $f'(x) = 3x^2 + 1$, $x_0 = 1$. **What we want:** three Newton steps.

**Put in the values:**

| $n$ | $x_n$ | $f(x_n)$ | $f'(x_n)$ | $x_{n+1}$ |
|---|---|---|---|---|
| 0 | 1 | $-1$ | 4 | 1.25 |
| 1 | 1.25 | 0.203125 | 5.6875 | 1.214286 |
| 2 | 1.214286 | 0.004738 | 5.423469 | 1.213412 |

The errors are 0.21, 0.037, 0.00087, then $5 \times 10^{-7}$: each error is roughly the square of the one before (**quadratic convergence**), so the number of correct digits roughly doubles each step.

## Worked example 4: the secant method
<!-- bite: f14de7ee-bfb4-4b0e-a47c-35c0bfffc17c -->

**Formula.** Newton without the derivative: replace $f'(x_n)$ by the slope through the last two points:

$x_{n+1} = x_n - f(x_n)\,\dfrac{x_n - x_{n-1}}{f(x_n) - f(x_{n-1})}$

**What we know:** $f(x) = x^3 + x - 3$, $x_0 = 1$, $x_1 = 2$. **What we want:** four secant steps.

**Put in the values:** $x_2 = 2 - 7\,(2 - 1)/(7 - (-1)) = 1.125$. Then, always using the **last two** points (even if they do not bracket the root):

$x_3 = 1.177982$, $x_4 = 1.215624$, $x_5 = 1.213358$, $x_6 = 1.213412$.

The secant formula is the same algebra as regula falsi; the difference is that regula falsi keeps a bracket and the secant keeps the newest two points. Its order is about 1.618: slower than Newton per step, but one function value per step instead of $f$ and $f'$.

## Seeing worked examples 3 and 4
<!-- bite: 6c9758dc-8fb9-4127-b62b-b75fd866266c -->

![Left: Newton from x0 = 1. The tangent at (1, −1) meets the axis at 1.25; the tangent there meets it at 1.2143, then 1.213412. Right: the secant method from 1 and 2. The line through (1, −1) and (2, 7) meets the axis at 1.125; the next lines give 1.1780 and 1.2156.](../../images/geg412-03a-open.svg)

![Error against iteration on a log scale for all four methods on x cubed plus x minus 3: bisection's error falls by about half a step, regula falsi creeps down slowly, the secant reaches about 10 to the minus 7 by step 5, and Newton passes 10 to the minus 12 by step 4.](../../images/geg412-03a-race.svg)

## When to stop
<!-- bite: c596520b-1180-4e2c-97b7-bc0e9f49b548 -->

Pick a tolerance $\varepsilon$ and stop when one of these holds; say which you used.

1. **Step size:** $|x_{n+1} - x_n| < \varepsilon$. The usual choice. For Newton the step is $|f(x_n)/f'(x_n)|$.
2. **Relative step:** $|x_{n+1} - x_n|/|x_n| < \varepsilon$, when the root may be large or small.
3. **Residual:** $|f(x_n)| < \varepsilon$. Can mislead when $f$ is very flat or very steep near the root.
4. **Bracket width:** $(b - a)/2^n < \varepsilon$ for bisection, known in advance.
5. **A cap on iterations**, always, so a failing method stops.

**Quoting the error.** For bisection, the half-width of the final bracket. For a fast method, the last step $|x_{n+1} - x_n|$ is a good estimate of the error in $x_n$, and an overestimate for $x_{n+1}$.

## Hybrid methods: the relay
<!-- bite: d1aaca29-a732-47d2-b039-1d80b95e78f7 -->

A **hybrid** joins a bracketing method (sure but slow) to an open method (fast but fussy about the start). The bracketing runner gets you safely into the neighbourhood of the root; the open runner finishes quickly. Library solvers such as Brent's method do exactly this, switching automatically.

A sensible four-runner order:

1. **Bisection:** confirms the sign change and halves the search, whatever the curve looks like.
2. **Regula falsi:** still bracketed, and usually a big jump closer.
3. **Secant:** fast, using the last two estimates; no derivative needed.
4. **Newton–Raphson:** fastest of all near the root, so it runs the last leg, where its start is good.

Putting Newton first is the classic mistake: from a poor start, a near-zero $f'$ can throw the estimate far away.

## Worked example 5: a four-method relay
<!-- bite: 8fbf7ce8-93c2-4a0c-b87d-7445e5fd1973 -->

**What we know:** $f(x) = x\ln x - 1$ on $[1, 2]$: $f(1) = -1$, $f(2) = 0.386294$, so a root is bracketed. $f'(x) = \ln x + 1$. **What we want:** one step of each runner, and the error.

**Put in the values:**

1. **Bisection:** $c_1 = 1.5$, $f(1.5) = -0.391802$, so the root is in $[1.5, 2]$.
2. **Regula falsi on $[1.5, 2]$:** $c_2 = \big(1.5(0.386294) - 2(-0.391802)\big)/(0.386294 + 0.391802) = 1.751770$, $f(c_2) = -0.017911$.
3. **Secant from 1.5 and 1.751770:** $c_3 = 1.751770 + 0.017911 \times 0.251770/(0.391802 - 0.017911) = 1.763831$.
4. **Newton from 1.763831:** $f = 0.000953$, $f' = 1.567488$, so $c_4 = 1.763831 - 0.000953/1.567488 = \mathbf{1.763223}$.

The true root is 1.7632228, so the final error is under $10^{-7}$; the last step size, $6 \times 10^{-4}$, is a safe upper bound to quote.

## Seeing worked example 5
<!-- bite: 845b38bc-881c-4ec3-ac7b-aa51b0848be9 -->

![The relay on x ln x minus 1 over [1, 2]: bisection gives 1.5 (error 0.26), regula falsi on [1.5, 2] gives 1.751770 (error 0.011), the secant gives 1.763831 (error 6.1 times 10 to the minus 4), and Newton finishes at 1.763223 (error 7 times 10 to the minus 8).](../../images/geg412-03a-relay.svg)

## Your turn: bisection from a tighter bracket
<!-- bite: ed4bae9e-7e64-483a-9ba1-e03e680f6cf1 -->

Start bisection on $x^3 + x - 3$ from $[1, 1.5]$. Write down the first three midpoints. How many steps does a bracket of width $10^{-3}$ need from this start?

<details><summary>Check</summary>

$f(1) = -1 < 0$ and $f(1.5) = 1.875 > 0$. Midpoints: $1.25$ ($f > 0$, keep $[1, 1.25]$), $1.125$ ($f < 0$, keep $[1.125, 1.25]$), $1.1875$ ($f < 0$, keep $[1.1875, 1.25]$). The width starts at 0.5, so $n \ge \log_2(0.5/10^{-3}) = \log_2 500 = 8.97$: **9 steps**.

</details>

## Common pitfalls
<!-- bite: 3bb3610d-5e09-494f-a9cf-dbf42af2e7b9 -->

1. **Not checking the bracket.** If $f(a)$ and $f(b)$ have the same sign, bisection and regula falsi have nothing to work on. Say so, and look for a better interval.
2. **Mixing up regula falsi and secant.** Same formula; regula falsi keeps the sign change, the secant keeps the two newest points.
3. **Using degrees.** In $\sin x$ or $\cos x$, $x$ is in radians.
4. **Stopping on $|f(x)|$ alone** for a very flat or very steep function.
5. **Rounding too early.** Carry six or more significant figures through the table; round only the answer.

## Check your understanding
<!-- bite: f509c04e-80a8-476b-85bb-61250c68f4b6 -->

Try each one before you open the answer.

1. <!-- q: exact id="23e3fc02-64b6-4708-809b-9a8dbab73023" answer="1.25" sigfigs="3" -->
   One Newton step on $x^3 + x - 3$ from $x_0 = 1$ gives what?

   <details><summary>Answer</summary>

   $1 - (-1)/4 = 1.25$.

   </details>

2. <!-- q: exact id="aa8ea1d0-5fd2-4e48-b24f-0f0b9e11b1ea" answer="17" sigfigs="2" -->
   Bisection starts on a bracket of width 1. How many steps guarantee a bracket narrower than $10^{-5}$?

   <details><summary>Answer</summary>

   $\log_2(10^5) = 16.6$, so 17 steps.

   </details>

3. <!-- q: mcq id="9428ff9b-adc5-4f40-b42d-66f73854a347" -->
   Which method keeps one end of its bracket fixed when the curve bends one way across it?

   - [ ] Bisection
   - [x] Regula falsi
   - [ ] Secant
   - [ ] Newton–Raphson

   <details><summary>Answer</summary>

   Regula falsi: every chord runs to the same end point, so the bracket never shrinks to zero.

   </details>

4. <!-- q: mcq id="e94a1ec4-a489-4dc6-8531-3622c55c0063" -->
   In a four-method relay, why does Newton–Raphson run the last leg?

   - [ ] It is the only method that needs a bracket
   - [x] It converges fastest, but only from a start close to the root, which the earlier runners supply
   - [ ] It uses the fewest function values per step
   - [ ] It cannot fail

   <details><summary>Answer</summary>

   Newton converges quadratically near the root but can wander from a poor start; the bracketing runners supply a good start.

   </details>

5. <!-- q: open id="47674077-3987-495e-9eb9-b3498f73010a" -->
   $f(1.2) = 0.631$ and $f(1.4) = 0.739$ for $f(x) = \sin x - e^{-x}$. What can you say about a root in $[1.2, 1.4]$, and what would you do?

   <details><summary>Answer</summary>

   There is no sign change, so the interval does not bracket a simple root (in fact $f > 0$ throughout; the roots are near 0.5885 and 3.0964). Say so, then choose a bracket with a sign change, such as $[0.5, 0.7]$, before running bisection or regula falsi.

   </details>

## Before moving on
<!-- bite: 6928c45d-e3c3-4706-87b9-b1fb71cf330c -->

You can run all four one-variable methods as tables and chain them into a relay. **Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/04b-fixed-point-aitken-and-systems|04b — Fixed-Point Iteration, Aitken and Systems]].

## Related
<!-- bite: 471fc804-b10b-4d79-be16-a78a17f9fa57 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]] and [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2|Root Finding 2]]: the methods explained, Brent's method, and when to stop
- [[mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank|GEG 412 question bank]]: the $xe^x - 2$ relay and the 2025/26 hybrid question
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 648acab1-c3bf-4900-8bc2-2b5ed9f5a931 -->

**Level:** Intermediate. **Covers:** bracketing, bisection with its step count, regula falsi, Newton–Raphson, the secant method, stopping rules, and the hybrid relay, all by hand. **Sources:** the GEG 412 (formerly GEG 402) lecture notes on roots of equations, and the course's past papers.
