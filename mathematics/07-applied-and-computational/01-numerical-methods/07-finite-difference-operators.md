---
id: f3bd5ae4-458a-4a75-b997-003a7c384c21
---

# Finite Difference Operators

**Finite difference operators are the symbols (shift $E$, forward $\Delta$, backward $\nabla$, central $\delta$ and average $\mu$) that turn values at equally spaced points into differences, and differences into approximate derivatives.**

## Before you start
<!-- bite: 5782c05a-fbb2-4069-973c-42de498b9bb0 -->

You should know Taylor series, $f(x + h) = f(x) + hf'(x) + \tfrac{h^2}{2}f''(x) + \dots$, and the binomial expansion. [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|03 — Floating Point and Error]] explains why tiny $h$ is not always better.

After this lesson you will be able to:

1. define $E$, $\Delta$, $\nabla$, $\delta$, $\mu$ and $D$, and prove relations such as $E = 1 + \Delta$ and $E = (1 - \nabla)^{-1}$;
2. build a forward-difference table and read off the degree of a polynomial;
3. find a wrong entry in a table from its pattern in the differences;
4. derive forward, backward and central formulas for $f'$ and $f''$, with their orders of error.

## What the operators work on
<!-- bite: 78224b3d-3132-487d-9fd3-e635cfdc6799 -->

Calculus works on smooth curves, but measurements arrive as a table of values at equal steps. How do you take the derivative of a table? You subtract neighbours: derivatives become differences.

Take equally spaced points $x_k = x_0 + kh$ with step $h$, and write $f_k = f(x_k)$. Half-steps, $x_{k + 1/2} = x_k + h/2$, are used by the central operators.

Each operator takes a function and returns a new one. They are **linear**: $\Delta(af + bg) = a\,\Delta f + b\,\Delta g$. So they can be added, multiplied (applied one after another) and even put in power series, just like numbers. This "operator algebra" is how the relations below are proved.

## The six operators
<!-- bite: ffc8a01f-1771-4310-9132-b0b66af7de87 -->

| operator | name | definition |
|---|---|---|
| $E$ | shift | $E f(x) = f(x + h)$, so $E f_k = f_{k+1}$ |
| $\Delta$ | forward difference | $\Delta f(x) = f(x + h) - f(x)$ |
| $\nabla$ | backward difference | $\nabla f(x) = f(x) - f(x - h)$ |
| $\delta$ | central difference | $\delta f(x) = f(x + \tfrac h2) - f(x - \tfrac h2)$ |
| $\mu$ | averaging | $\mu f(x) = \tfrac12\big[f(x + \tfrac h2) + f(x - \tfrac h2)\big]$ |
| $D$ | derivative | $D f(x) = f'(x)$ |

The identity operator is written $1$: $1 \cdot f = f$. Powers mean repeats: $E^n f_k = f_{k+n}$, $E^{-1}f_k = f_{k-1}$, $\Delta^2 f_k = \Delta(\Delta f_k) = f_{k+2} - 2f_{k+1} + f_k$.

## Seeing the operators
<!-- bite: 6c02e4d8-c083-40d0-829c-b91baa46d41d -->

![A row of equally spaced points x − h, x, x + h, x + 2h, with the half points x − h/2 and x + h/2 between them. Arrows show E f(x) = f(x + h) shifting one step, the forward difference reaching ahead to x + h, the backward difference reaching back to x − h, and the central difference spanning the two half points.](../../images/geg412-06-operators.svg)

## Think of it like this
<!-- bite: 8839cb2d-d7a9-4023-8be8-70d386baf42a -->

Think of a row of storey buildings along a street, equally spaced, with their heights written on a list. $E$ says "go to the next building". $\Delta$ says "how much taller is the next one than this one"; $\nabla$ says "how much taller is this one than the last". $\delta$ compares the points halfway to each neighbour, and $\mu$ averages them. Each operator is an instruction you can repeat or combine, which is why they can be added and multiplied like numbers.

Where it stops matching: the street has buildings only at whole steps, but $\delta$ and $\mu$ use half-steps; in practice they are applied twice, or paired, so that only whole-step values are needed.

## How they relate
<!-- bite: 6df525bb-ebf9-44cf-b471-eb7f85066ae4 -->

Everything can be written in terms of $E$:

- $\Delta = E - 1$, so $E = 1 + \Delta$;
- $\nabla = 1 - E^{-1}$, so $E = (1 - \nabla)^{-1}$;
- $\delta = E^{1/2} - E^{-1/2}$ and $\mu = \tfrac12\big(E^{1/2} + E^{-1/2}\big)$;
- $\Delta = \nabla E = \delta E^{1/2}$, and $\Delta - \nabla = \Delta\nabla = \delta^2$;
- Taylor's series is $E f(x) = f + hDf + \tfrac{h^2}{2!}D^2 f + \dots = e^{hD} f(x)$, so $E = e^{hD}$ and $hD = \ln(1 + \Delta) = \Delta - \tfrac{\Delta^2}{2} + \tfrac{\Delta^3}{3} - \dots$

The last line turns tabulated differences into derivatives.

## Worked example 1: proving operator relations
<!-- bite: a83134af-5264-4ce6-9513-9d984c8b4a81 -->

**What we know:** the definitions. **What we want:** to show $E = (1 - \nabla)^{-1}$ and $\Delta - \nabla = \delta^2$.

**Put in the values.**

1. $\nabla f(x) = f(x) - f(x - h) = f(x) - E^{-1}f(x)$, so $\nabla = 1 - E^{-1}$. Then $E^{-1} = 1 - \nabla$, and inverting both sides, $E = (1 - \nabla)^{-1}$.
2. $\Delta - \nabla = (E - 1) - (1 - E^{-1}) = E - 2 + E^{-1}$. And $\delta^2 = (E^{1/2} - E^{-1/2})^2 = E - 2 + E^{-1}$. They are equal, and applied to $f_k$ both give $f_{k+1} - 2f_k + f_{k-1}$, the second central difference.

## Difference tables
<!-- bite: a819e624-67aa-422e-b9c9-b15318e71c4b -->

List $f_0, f_1, \dots$ in a column; each next column holds differences of neighbours in the one before. The top diagonal $f_0, \Delta f_0, \Delta^2 f_0, \dots$ feeds Newton's forward formula; the bottom diagonal feeds the backward one.

**The key fact.** For a polynomial of degree $n$ with leading coefficient $a$, the $n$th differences are constant, $\Delta^n f = a\,n!\,h^n$, and all higher differences are zero. So a table tells you the degree of the polynomial behind the data, and a table whose differences never settle tells you a polynomial fit is a poor idea.

## Worked example 2: a difference table
<!-- bite: 6ebf9d5b-2aa9-44f0-bc28-a0af17d89aa6 -->

**What we know:** $f(x) = x^3 - 2x + 1$ at $x = 0, 1, \dots, 5$ ($h = 1$): $1, 0, 5, 22, 57, 116$. **What we want:** the table, and a check of the key fact.

**Put in the values:**

- $\Delta f$: $-1, 5, 17, 35, 59$
- $\Delta^2 f$: $6, 12, 18, 24$
- $\Delta^3 f$: $6, 6, 6$
- $\Delta^4 f$: $0, 0$

The third differences are constant at $1 \times 3! \times 1^3 = 6$: degree 3, as it should be.

## Seeing worked example 2
<!-- bite: 2bf96d86-0b62-48ea-8955-f0a6a6fdba12 -->

![Forward-difference table of x cubed − 2x + 1 at x = 0 to 5. The top diagonal 1, −1, 6, 6 is highlighted; the third-difference column is 6, 6, 6 throughout and the fourth is 0, 0.](../../images/geg412-06-table.svg)

## Worked example 3: finding a wrong entry
<!-- bite: fb63813b-aeef-4309-b133-3fe2fcbea163 -->

**Formula.** An error $\varepsilon$ in one entry spreads through the $k$th differences as $\varepsilon$ times the binomial coefficients of order $k$ with alternating signs: $\varepsilon, -2\varepsilon, \varepsilon$ in the second, $\varepsilon, -3\varepsilon, 3\varepsilon, -\varepsilon$ in the third.

**What we know:** a table of $x^2$ for $x = 0$ to 7 was copied as $0, 1, 4, 9, 17, 25, 36, 49$. **What we want:** the wrong entry and its correct value.

**Put in the values.** Third differences should be 0 for a quadratic; instead they are $0, 1, -3, 3, -1$. The pattern $\varepsilon(1, -3, 3, -1)$ gives $\varepsilon = 1$, centred between the $-3$ and the $3$, which traces back to $x = 4$. So $f(4)$ should be $17 - 1 = \mathbf{16}$.

## Seeing worked example 3
<!-- bite: 3f7f2cc8-cc6a-46c3-8abc-8ef1aaf33fdb -->

![A table of squares with 17 written at x = 4. The second differences go 2, 2, 3, 0, 3, 2 and the third differences 0, 1, −3, 3, −1, the binomial pattern pointing back to the wrong entry 17, which should be 16.](../../images/geg412-06-error.svg)

## Derivatives from differences
<!-- bite: a664f516-81b2-48ec-95a8-14ee85413798 -->

Cut the Taylor series $f(x \pm h) = f \pm hf' + \tfrac{h^2}{2}f'' \pm \tfrac{h^3}{6}f''' + \dots$ at different places:

| formula | approximates | error |
|---|---|---|
| forward: $\big(f(x + h) - f(x)\big)/h$ | $f'(x)$ | $\tfrac h2 f''$, first order |
| backward: $\big(f(x) - f(x - h)\big)/h$ | $f'(x)$ | $-\tfrac h2 f''$, first order |
| central: $\big(f(x + h) - f(x - h)\big)/2h$ | $f'(x)$ | $\tfrac{h^2}{6}f'''$, second order |
| central: $\big(f(x + h) - 2f(x) + f(x - h)\big)/h^2$ | $f''(x)$ | $\tfrac{h^2}{12}f''''$, second order |

In operator form these are $\Delta/h$, $\nabla/h$, $\mu\delta/h$ and $\delta^2/h^2$. The central formulas cancel the even (or odd) terms of the series, so their error falls like $h^2$: halving $h$ quarters it.

## Worked example 4: the formulas on the exponential
<!-- bite: 2b89f52e-733e-4ada-bca6-87f342375939 -->

**What we know:** $f(x) = e^x$ at $x = 1$, $h = 0.1$: $e^{0.9} = 2.459603$, $e^{1} = 2.718282$, $e^{1.1} = 3.004166$. The true $f'(1) = f''(1) = 2.718282$. **What we want:** the four estimates and their errors.

**Put in the values:**

- forward: $(3.004166 - 2.718282)/0.1 = 2.858842$, error $+0.140560$;
- backward: $(2.718282 - 2.459603)/0.1 = 2.586787$, error $-0.131495$;
- central: $(3.004166 - 2.459603)/0.2 = 2.722815$, error $+0.004533$;
- second derivative: $(3.004166 - 5.436564 + 2.459603)/0.01 = 2.720548$, error $0.002266$.

With $h = 0.05$ the forward error becomes 0.069104 (half) and the central 0.001133 (a quarter): first and second order, as the table promised.

## Seeing worked example 4
<!-- bite: 607d97c1-5a57-4558-b42d-9e820e7bd63f -->

![The curve y = e to the x near x = 1 with three chords from h = 0.1: the forward chord with slope 2.8588, the backward chord 2.5868, and the central chord 2.7228, almost parallel to the tangent, slope 2.7183.](../../images/geg412-06-derivatives.svg)

## Your turn: derivatives from a table
<!-- bite: df67c4a3-eeb2-4d0f-a4ac-94fb107abd3f -->

From the table of worked example 2 ($h = 1$), estimate $f'(2)$ and $f''(2)$ with the central formulas, and compare with $f'(x) = 3x^2 - 2$ and $f''(x) = 6x$.

<details><summary>Check</summary>

$f'(2) \approx (22 - 0)/2 = 11$; exact $10$. The error, 1, is exactly $\tfrac{h^2}{6}f''' = \tfrac16 \times 6$. $f''(2) \approx 22 - 2(5) + 0 = 12$; exact $12$, with no error, because $f'''' = 0$ for a cubic.

</details>

## Common pitfalls
<!-- bite: 96acfda5-eb8d-4796-8114-c283e7e906f0 -->

1. **Reading $\Delta$ and $\nabla$ the wrong way round.** $\Delta$ looks forward, $\nabla$ looks back. (Some books use $\nabla$ for the forward difference; say which you mean.)
2. **Forgetting $h$:** $\Delta^n f = a\,n!\,h^n$, not $a\,n!$, when $h \ne 1$.
3. **Dividing the central difference by $h$** instead of $2h$.
4. **Taking $h$ too small** for derivatives from computed values: rounding error grows like $\varepsilon/h$.
5. **Subtracting in the wrong order** in a table: always lower minus upper.

## Check your understanding
<!-- bite: 8215af2b-2faa-4169-b9f0-16f104675e03 -->

Try each one before you open the answer.

1. <!-- q: mcq id="25bb551d-70a5-47b3-b60d-146d5fc48d7e" -->
   Which relation is correct?

   - [x] $E = 1 + \Delta$
   - [ ] $E = 1 - \Delta$
   - [ ] $\nabla = E - 1$
   - [ ] $\delta = E - E^{-1}$

   <details><summary>Answer</summary>

   $\Delta f(x) = f(x + h) - f(x) = (E - 1)f(x)$, so $E = 1 + \Delta$.

   </details>

2. <!-- q: exact id="9f0ff09f-2d4a-4ac8-a174-b48b87605cc7" answer="0.75" sigfigs="2" -->
   What are the third differences of $f(x) = x^3$ with $h = 0.5$?

   <details><summary>Answer</summary>

   $a\,n!\,h^n = 1 \times 6 \times 0.125 = 0.75$.

   </details>

3. <!-- q: mcq id="56c344d9-6a88-4a66-9589-1779a5ba7d9b" -->
   What is the order of the error of $\big(f(x + h) - f(x - h)\big)/2h$?

   - [ ] $O(h)$
   - [x] $O(h^2)$
   - [ ] $O(h^3)$
   - [ ] $O(1/h)$

   <details><summary>Answer</summary>

   The $f''$ terms cancel, leaving $\tfrac{h^2}{6}f'''$.

   </details>

4. <!-- q: mcq id="cb759dfc-266e-402e-a646-41d7e5a88d12" -->
   A table's fourth differences show $\dots, 0, 2, -8, 12, -8, 2, 0, \dots$. What does it suggest?

   - [ ] The data are from a quartic
   - [x] One entry is wrong by 2
   - [ ] The step $h$ is too large
   - [ ] Nothing: differences always fluctuate

   <details><summary>Answer</summary>

   The pattern $2(1, -4, 6, -4, 1)$ is a single error of 2 spreading through the fourth differences.

   </details>

5. <!-- q: open id="d809870b-0478-417a-a73f-cb5f9a32e63c" -->
   Show that $\delta^2 f_k = f_{k+1} - 2f_k + f_{k-1}$.

   <details><summary>Answer</summary>

   $\delta^2 = (E^{1/2} - E^{-1/2})^2 = E - 2 + E^{-1}$, and applying it to $f_k$ gives $f_{k+1} - 2f_k + f_{k-1}$.

   </details>

## Before moving on
<!-- bite: c759762b-9db6-40f0-8c32-62d90daa888d -->

You can use the difference operators, build and check tables, and derive derivative formulas with their errors. **Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-1|08 — Difference Equations 1: First-Order and Second-Order Homogeneous]], or straight on to the interpolation formulas these tables feed: [[mathematics/07-applied-and-computational/01-numerical-methods/10-newtons-divided-difference-interpolation|10 — Newton's Divided-Difference Interpolation]].

## Related
<!-- bite: 6c5a70cb-2d27-4635-a910-889fdd31bab0 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/13a-finite-differences-for-pdes-by-hand|Finite Differences for PDEs by Hand]]: these formulas in action
- [[mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank|GEG 412 question bank]]: deriving the difference formulas and $E = (1 - \nabla)^{-1}$
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 69edac8f-8851-45d1-bb13-bc43d5a2a16b -->

**Level:** Intermediate. **Covers:** the shift, forward, backward, central and averaging operators and their relations, difference tables, error location, and Taylor-derived derivative formulas. **Sources:** the GEG 412 (formerly GEG 402 and SSG 401) lecture notes and past papers, and standard numerical-analysis texts.
