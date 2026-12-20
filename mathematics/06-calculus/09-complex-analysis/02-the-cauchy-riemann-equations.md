---
id: 29b46fe6-7619-46b5-834f-1bb8951c948f
---

# The Cauchy–Riemann Equations

**A complex function $f = u + iv$ has a derivative at a point only if the limit of $\Delta f/\Delta z$ is the same from every direction; comparing the real and the imaginary directions gives the Cauchy–Riemann equations $u_x = v_y$ and $u_y = -v_x$, a quick test of whether $f$ is differentiable.**

## Before you start
<!-- bite: 13e7b4a2-748a-41e3-8fb9-10f4fa7f575a -->

You should have worked through [[mathematics/06-calculus/09-complex-analysis/01-complex-functions|Complex Functions]] and know [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|partial derivatives]].

After this lesson you will be able to:

1. define the derivative of a complex function;
2. derive the Cauchy–Riemann equations;
3. use them to decide where a function is differentiable;
4. compute $f'(z)$ from $u$ and $v$;
5. use the polar form of the equations.

## What the Cauchy–Riemann equations are
<!-- bite: 8ef77622-5aa6-4ccb-92de-eb552d02644d -->

The derivative of a complex function has the same definition as in real calculus: $f'(z_0) = \lim_{\Delta z\to0}\dfrac{f(z_0 + \Delta z) - f(z_0)}{\Delta z}$. The difference is that $\Delta z$ is a small complex number, which can shrink to 0 from any direction, and the limit must be the same for all of them.

The **Cauchy–Riemann (C-R) equations** are the condition this places on the real and imaginary parts: $u_x = v_y$ and $u_y = -v_x$, where $u_x = \partial u/\partial x$ and so on. A function that fails them at a point has no derivative there.

## Think of it like this
<!-- bite: 6360cda0-b899-47f6-8341-2bb776b56d08 -->

Imagine judging how steep a hill is by walking a step east and a step north. For an ordinary hill the two steepnesses can be anything. A complex-differentiable function is a very special landscape: knowing what happens when you step east tells you exactly what happens when you step north, because the derivative is a single complex number that must do both jobs. The C-R equations are that link.

Where it stops matching: a hill has one height, but $f$ has two outputs, $u$ and $v$, which is what lets them be tied together.

## Deriving the equations
<!-- bite: 3ec6f53c-2a26-47d6-bb51-1dee25ce9680 -->

Let $f = u + iv$ have a derivative at $z$. Compute the limit two ways.

1. **Along the real axis**, $\Delta z = \Delta x$: $\dfrac{\Delta f}{\Delta x} \to u_x + iv_x$.
2. **Along the imaginary axis**, $\Delta z = i\Delta y$: $\dfrac{\Delta u + i\Delta v}{i\Delta y} \to \dfrac{u_y + iv_y}{i} = v_y - iu_y$.
3. **The two must be equal.** Real parts: $u_x = v_y$. Imaginary parts: $v_x = -u_y$.

So $f'(z) = u_x + iv_x = v_y - iu_y$, whichever is easier to compute.

## Seeing the two directions
<!-- bite: 339723f7-62df-45cf-af69-08b2805956a9 -->

![Two ways for Δz to shrink to 0: along the real axis (Δz = Δx) and along the imaginary axis (Δz = iΔy). For f′(z) to exist both must give the same limit; equating them gives the Cauchy–Riemann equations u_x = v_y and u_y = −v_x.](../../images/ssg433-directions.svg)

## Necessary, and when sufficient
<!-- bite: 2341436e-3fb4-4575-9609-ff98962408ba -->

- **Necessary:** if $f'(z_0)$ exists, the C-R equations hold at $z_0$. So if they fail, $f$ is not differentiable there.
- **Sufficient** (with a condition): if $u_x, u_y, v_x, v_y$ exist near $z_0$, are **continuous** at $z_0$, and satisfy C-R there, then $f'(z_0)$ exists.

So the usual method is: compute the four partial derivatives, check they are continuous (polynomials, exponentials and so on always are), and find where C-R holds. That set is where $f$ is differentiable.

## Worked example 1: three functions from class
<!-- bite: a9ab124e-d890-4bae-90b3-0cb88a1ba9b7 -->

**$f(z) = z^2$:** $u = x^2 - y^2$, $v = 2xy$. Then $u_x = 2x = v_y$ and $u_y = -2y = -v_x$. C-R holds everywhere, and $f'(z) = u_x + iv_x = 2x + 2iy = 2z$.

**$f(z) = 1/z$:** $\dfrac{1}{x + iy} = \dfrac{x - iy}{x^2 + y^2}$, so $u = \dfrac{x}{x^2 + y^2}$, $v = \dfrac{-y}{x^2 + y^2}$. Then $u_x = \dfrac{y^2 - x^2}{(x^2 + y^2)^2} = v_y$ and $u_y = \dfrac{-2xy}{(x^2 + y^2)^2} = -v_x$. C-R holds for every $z \ne 0$, and $f'(z) = -1/z^2$.

**$f(z) = z\bar z = x^2 + y^2$:** $u = x^2 + y^2$, $v = 0$. Then $u_x = 2x$, $v_y = 0$, $u_y = 2y$, $v_x = 0$. C-R needs $2x = 0$ and $2y = 0$: only at $z = 0$. So $f$ is differentiable **only at the origin**.

## Functions of $\bar z$ fail
<!-- bite: e023c813-81ab-4d55-bf3f-5bc5fe67acfd -->

Any non-constant function built from $\bar z$, $\operatorname{Re} z$, $\operatorname{Im} z$ or $|z|$ in a way that does not reduce to $z$ alone usually fails C-R.

- **$f(z) = \bar z$:** $u = x$, $v = -y$, so $u_x = 1$ but $v_y = -1$. C-R fails everywhere: $\bar z$ is differentiable **nowhere**, even though it is perfectly smooth as a map of the plane.
- **$f(z) = \operatorname{Re} z = x$:** $u_x = 1$, $v_y = 0$. Nowhere differentiable.

This is the big difference from real calculus: smooth $u$ and $v$ are not enough; they must be linked by C-R.

## The polar form
<!-- bite: e7cfccdd-5cae-44d5-8179-be0528d11740 -->

When $f$ is easier in polar coordinates $z = re^{i\theta}$, write $f = u(r, \theta) + iv(r, \theta)$. The C-R equations become

- $u_r = \dfrac1r v_\theta$ and $v_r = -\dfrac1r u_\theta$, for $r > 0$;
- then $f'(z) = e^{-i\theta}(u_r + iv_r)$.

**Example:** $f(z) = z^3 = r^3e^{3i\theta}$, so $u = r^3\cos3\theta$, $v = r^3\sin3\theta$. Then $u_r = 3r^2\cos3\theta$ and $\frac1r v_\theta = \frac1r \cdot 3r^3\cos3\theta = 3r^2\cos3\theta$. ✓ And $f' = e^{-i\theta}(3r^2\cos3\theta + 3ir^2\sin3\theta) = 3r^2e^{2i\theta} = 3z^2$.

## Worked example 2: where is it differentiable?
<!-- bite: db90f9f3-cfbe-4080-bc9c-929c755b91b8 -->

**$f(z) = x^2 + iy^2$.**

1. $u = x^2$, $v = y^2$.
2. $u_x = 2x$, $v_y = 2y$, $u_y = 0$, $v_x = 0$; all continuous.
3. Second equation: $0 = 0$, always true. First: $2x = 2y$, so $y = x$.
4. **$f$ is differentiable only on the line $y = x$**, where $f'(z) = u_x + iv_x = 2x$.

A line has no open disc around any of its points, so (as the next lesson defines) this $f$ is analytic nowhere.

## Your turn: test $e^z$
<!-- bite: b6733e47-20bc-42dd-afa8-98af8ab9bcfd -->

Use C-R to show that $e^z = e^x\cos y + ie^x\sin y$ is differentiable everywhere, and find its derivative.

<details><summary>Check</summary>

$u_x = e^x\cos y = v_y$ and $u_y = -e^x\sin y = -v_x$, everywhere, with continuous partials. So $(e^z)' = u_x + iv_x = e^x\cos y + ie^x\sin y = e^z$.

</details>

## Common pitfalls
<!-- bite: b61f4b5a-0a3e-4547-829b-ef5f2c845c17 -->

1. **Mixing up the signs.** It is $u_x = v_y$ and $u_y = -v_x$; check with $z^2$ if unsure.
2. **Concluding differentiability from C-R alone.** You also need the partial derivatives to be continuous.
3. **Forgetting to restrict.** $1/z$ satisfies C-R except at 0, where it is not even defined.
4. **Writing $f'(z) = u_x + iu_y$.** The correct forms are $u_x + iv_x$ or $v_y - iu_y$.
5. **Thinking smooth means differentiable.** $\bar z$ is smooth but nowhere complex-differentiable.

## Check your understanding
<!-- bite: 4a561421-6650-483e-b09e-f15cdf4060cc -->

1. <!-- q: mcq id="7c65f022-d9e1-495b-8a70-be2fbd8c2d8e" -->
   Which pair are the Cauchy–Riemann equations?

   - [ ] $u_x = v_x$, $u_y = v_y$
   - [x] $u_x = v_y$, $u_y = -v_x$
   - [ ] $u_x = -v_y$, $u_y = v_x$
   - [ ] $u_x + v_y = 0$, $u_y + v_x = 0$

   <details><summary>Answer</summary>

   Equating the derivative along the real and imaginary axes gives $u_x = v_y$ and $u_y = -v_x$.

   </details>

2. <!-- q: mcq id="0cdba007-1f70-49f7-b216-04e8ab383833" -->
   Where is $f(z) = z\bar z$ differentiable?

   - [ ] everywhere
   - [ ] nowhere
   - [x] only at $z = 0$
   - [ ] everywhere except $z = 0$

   <details><summary>Answer</summary>

   $u = x^2 + y^2$, $v = 0$: C-R needs $2x = 0$ and $2y = 0$, only at the origin.

   </details>

3. <!-- q: open id="35a6fdda-a54f-482b-8117-46dcab401f3c" -->
   Show that $f(z) = 1/z$ satisfies the Cauchy–Riemann equations for $z \ne 0$.

   <details><summary>Answer</summary>

   $u = x/(x^2 + y^2)$, $v = -y/(x^2 + y^2)$. Then $u_x = (y^2 - x^2)/(x^2 + y^2)^2 = v_y$ and $u_y = -2xy/(x^2 + y^2)^2 = -v_x$, for all $(x, y) \ne (0, 0)$.

   </details>

## Before moving on
<!-- bite: 606804ff-58a6-4bed-9994-78cf2f7634cb -->

You can test any function for complex differentiability. **Next:** [[mathematics/06-calculus/09-complex-analysis/03-analytic-functions|Analytic Functions]], functions differentiable throughout a region, and the harmonic functions they produce.

## Related
<!-- bite: 8266ad2e-842d-4de3-be5a-411ce4a5307a -->

- [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]]
- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]

## About this lesson
<!-- bite: 805c5244-e966-4a08-abff-dc7abf5b6b1c -->

**Level:** Intermediate. **Covers:** the complex derivative, the Cauchy–Riemann equations in Cartesian and polar form with their derivation, necessary and sufficient conditions, and where functions such as $z^2$, $1/z$, $z\bar z$ and $\bar z$ are differentiable. **Sources:** the SSG 433 class notes (section 6). Every derivative is tested by finite differences, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`.
