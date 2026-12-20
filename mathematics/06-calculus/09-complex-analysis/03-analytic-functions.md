---
id: d9ebc5cf-0666-4b06-a5cc-979cf4684f30
---

# Analytic Functions

**A function is analytic at a point if it has a derivative throughout some disc around that point; analytic functions are the ones complex analysis is about, their real and imaginary parts both satisfy Laplace's equation (they are harmonic), and from one harmonic $u$ you can rebuild its partner $v$ and the whole function.**

## Before you start
<!-- bite: 9324bbc6-7c61-49b1-9ec8-e99e8ea1cae9 -->

You should have worked through [[mathematics/06-calculus/09-complex-analysis/02-the-cauchy-riemann-equations|The Cauchy–Riemann Equations]].

After this lesson you will be able to:

1. say what analytic, entire and singular mean;
2. decide where a function is analytic;
3. show that the real and imaginary parts of an analytic function are harmonic;
4. find a harmonic conjugate $v$ of a given $u$, and the analytic function $f = u + iv$;
5. explain why level curves of $u$ and $v$ cross at right angles.

## What analytic functions are
<!-- bite: a14aa136-e9da-4b33-8444-53ce443631fa -->

- $f$ is **analytic** (also called **holomorphic**) **at** $z_0$ if $f'(z)$ exists at every point of some disc $|z - z_0| < \rho$. Being differentiable at the single point $z_0$ is not enough.
- $f$ is **analytic in a domain** $D$ if it is analytic at every point of $D$.
- An **entire** function is analytic in the whole plane: polynomials, $e^z$, $\sin z$, $\cos z$, $\sinh z$, $\cosh z$.
- A **singular point** (singularity) of $f$ is a point where $f$ is not analytic but every disc around it contains points where it is. For $1/z$, the singular point is 0.

Sums, products and compositions of analytic functions are analytic; a quotient is analytic except where the bottom is 0.

## Think of it like this
<!-- bite: 3bf233d7-39e7-4b5f-b976-7f8c9552ab22 -->

Being differentiable at one point is like one good brick in a wall. Being analytic is a whole stretch of wall built from good bricks. Complex analysis needs the wall, because its big results (Cauchy's theorem, Taylor series) depend on what happens all around a point, not only at it.

Where it stops matching: a wall can have a single bad brick anywhere, but the set where a function is analytic is always open, with no isolated good bricks.

## Worked example 1: where is it analytic?
<!-- bite: 5dada76c-84e5-4b6f-b2d7-4a5a0bebd7e6 -->

1. **$z^2$, $e^z$, $\sin z$:** C-R holds everywhere with continuous partials, so they are entire.
2. **$1/z$:** differentiable for $z \ne 0$, which is an open set; analytic everywhere except the singular point 0.
3. **$\dfrac{z + 1}{z^2 + 4}$:** a quotient of polynomials, analytic except where $z^2 + 4 = 0$: singular points $\pm2i$.
4. **$z\bar z$:** differentiable only at 0, and a single point contains no disc, so it is **analytic nowhere**.
5. **$\operatorname{Ln} z$:** analytic everywhere except on the branch cut, the non-positive real axis.

## Harmonic functions
<!-- bite: 766a7994-9f33-49a9-87b0-af3516ea886e -->

A real function $\phi(x, y)$ is **harmonic** if it has continuous second partial derivatives and satisfies **Laplace's equation** $\phi_{xx} + \phi_{yy} = 0$.

**If $f = u + iv$ is analytic, $u$ and $v$ are harmonic.** Proof (analytic functions have derivatives of every order, a fact proved with Cauchy's integral formula, so the second partials exist and are continuous):

1. Differentiate $u_x = v_y$ by $x$: $u_{xx} = v_{yx}$.
2. Differentiate $u_y = -v_x$ by $y$: $u_{yy} = -v_{xy}$.
3. Add, using $v_{xy} = v_{yx}$: $u_{xx} + u_{yy} = 0$.
4. The same steps the other way round give $v_{xx} + v_{yy} = 0$. ∎

Laplace's equation describes steady temperature, electrostatic potential and ideal fluid flow, which is why analytic functions solve two-dimensional field problems.

## Harmonic conjugates
<!-- bite: b9971b80-e798-48b8-86d8-973504127843 -->

If $u$ is harmonic in a simply connected domain, there is a harmonic $v$ with $f = u + iv$ analytic. This $v$ is a **harmonic conjugate** of $u$; it is unique up to an added constant.

**To find $v$:**

1. Integrate $v_y = u_x$ with respect to $y$: $v = \int u_x\,dy + \phi(x)$, where $\phi(x)$ is the "constant" of the $y$-integration.
2. Differentiate that $v$ by $x$ and set it equal to $-u_y$ (the second C-R equation). This fixes $\phi'(x)$.
3. Integrate $\phi'$ to get $\phi$, up to a constant $C$.
4. Optionally, write $f = u + iv$ in terms of $z$ (set $y = 0$ to guess it: $f(x) = u(x, 0) + iv(x, 0)$, then replace $x$ by $z$).

## Worked example 2: a harmonic conjugate (class example)
<!-- bite: 96121dcc-1af6-4b25-9d55-11f17e4ae42e -->

**What we know:** $u = x^2 - y^2 + 2x$.

1. **Harmonic?** $u_{xx} = 2$, $u_{yy} = -2$, sum 0. ✓
2. **Step 1:** $u_x = 2x + 2$, so $v = \int(2x + 2)\,dy = 2xy + 2y + \phi(x)$.
3. **Step 2:** $v_x = 2y + \phi'(x)$ must equal $-u_y = -(-2y) = 2y$, so $\phi'(x) = 0$.
4. **Step 3:** $\phi = C$, so $v = 2xy + 2y + C$.
5. **Step 4:** $f = (x^2 - y^2 + 2x) + i(2xy + 2y + C)$. At $y = 0$, $f = x^2 + 2x + iC$, so $f(z) = z^2 + 2z + iC$.

**Check:** $(x + iy)^2 + 2(x + iy) = x^2 - y^2 + 2x + i(2xy + 2y)$. ✓

## Level curves cross at right angles
<!-- bite: d3f0d2d0-dbaa-4b92-9689-fb60bce1c358 -->

For an analytic $f = u + iv$ with $f'(z_0) \ne 0$, the level curves $u = c_1$ and $v = c_2$ through $z_0$ meet at right angles.

**Why:** the normal to $u = c_1$ is $\nabla u = (u_x, u_y)$ and to $v = c_2$ is $\nabla v = (v_x, v_y)$. Their dot product is $u_xv_x + u_yv_y = u_x v_x + (-v_x)(u_x) = 0$ by C-R.

In a flow, one family is the equipotential lines and the other the streamlines; in heat flow, the isotherms and the lines along which heat flows.

## Seeing orthogonal level curves
<!-- bite: 6765b237-4aa0-4eef-ad90-49e8884f8c36 -->

![Level curves of u = x² − y² (blue) and v = 2xy (orange), the real and imaginary parts of z². Both families are hyperbolas, and wherever they meet they cross at right angles, as the Cauchy–Riemann equations force for any analytic function with f′ ≠ 0.](../../images/ssg433-harmonic.svg)

## Your turn: a cubic
<!-- bite: bbb993f5-19f1-4cc4-b4cf-8011fbddc23e -->

Show that $u = x^3 - 3xy^2$ is harmonic, find a harmonic conjugate, and write $f$ in terms of $z$.

<details><summary>Check</summary>

$u_{xx} = 6x$ and $u_{yy} = -6x$, so $u$ is harmonic. $u_x = 3x^2 - 3y^2$, so $v = 3x^2y - y^3 + \phi(x)$. Then $v_x = 6xy + \phi'(x)$ must equal $-u_y = 6xy$, so $\phi' = 0$. $v = 3x^2y - y^3 + C$ and $f = z^3 + iC$.

</details>

## Common pitfalls
<!-- bite: eccc20a3-31a7-4cf1-ad83-3817a3c90a23 -->

1. **Calling a function analytic at a point where it is only differentiable.** Analytic needs a whole disc.
2. **Skipping the harmonic check.** If $u_{xx} + u_{yy} \ne 0$, no conjugate exists (for example $u = x^2 + y^2$, whose Laplacian is 4).
3. **Treating $\phi(x)$ as a constant.** When you integrate with respect to $y$, the unknown can depend on $x$.
4. **Using $v_x = u_y$.** The second C-R equation is $v_x = -u_y$; the sign decides the answer.
5. **Forgetting the constant $C$.** A harmonic conjugate is only fixed up to a constant.

## Check your understanding
<!-- bite: be02afe2-6f9c-445f-9406-cbde87039e2d -->

1. <!-- q: mcq id="e6277722-ba13-4032-adeb-702d66dc0b60" -->
   Which function is entire?

   - [ ] $1/z$
   - [ ] $\operatorname{Ln} z$
   - [x] $\cos z$
   - [ ] $\bar z$

   <details><summary>Answer</summary>

   $\cos z$ is analytic in the whole plane. $1/z$ has a singular point at 0, $\operatorname{Ln} z$ a branch cut, and $\bar z$ is nowhere analytic.

   </details>

2. <!-- q: mcq id="bc1b5936-dc84-4b75-bef6-ac0fcf784932" -->
   Which function is harmonic?

   - [ ] $x^2 + y^2$
   - [x] $e^x\cos y$
   - [ ] $x^3$
   - [ ] $xy^2$

   <details><summary>Answer</summary>

   $e^x\cos y$ has $u_{xx} = e^x\cos y$ and $u_{yy} = -e^x\cos y$, summing to 0. It is the real part of $e^z$.

   </details>

3. <!-- q: open id="75f809cd-d572-4f7d-a1fe-a8246fa19b3b" -->
   Find a harmonic conjugate of $u = 2xy + 3y$.

   <details><summary>Answer</summary>

   $u_x = 2y$, so $v = y^2 + \phi(x)$. Then $v_x = \phi'(x)$ must equal $-u_y = -(2x + 3)$, so $\phi = -x^2 - 3x + C$ and $v = y^2 - x^2 - 3x + C$. (Then $f = u + iv = -i(z^2 + 3z) + iC$.)

   </details>

## Before moving on
<!-- bite: a5e3bc27-dc32-4b92-977c-7f33ce979657 -->

You can decide where a function is analytic and build an analytic function from its real part. **Next:** [[mathematics/06-calculus/09-complex-analysis/04-mapping-by-elementary-functions|Mapping by Elementary Functions]], how analytic functions reshape the plane.

## Related
<!-- bite: ca7e69c7-8d38-4d72-afd4-fde3ce7f7d67 -->

- [[mathematics/06-calculus/09-complex-analysis/02-the-cauchy-riemann-equations|The Cauchy–Riemann Equations]]
- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]

## About this lesson
<!-- bite: 359f991c-28b2-4d9f-b2c1-cf934d4776b3 -->

**Level:** Intermediate. **Covers:** analytic, entire and singular, where common functions are analytic, harmonic functions and Laplace's equation, harmonic conjugates by integration, and the orthogonality of level curves. **Sources:** the SSG 433 class notes (sections 6 and 7). Every conjugate and Laplacian is checked, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`.
