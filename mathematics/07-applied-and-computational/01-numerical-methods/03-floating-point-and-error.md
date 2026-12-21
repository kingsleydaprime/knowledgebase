---
id: 62ebe148-6be8-4375-9f61-1e176de250b7
---

# Floating Point and Error

Floating point is the way computers store decimal numbers, using a fixed number of digits, so most numbers are stored only approximately. That is why some programs say 0.1 + 0.2 is 0.30000000000000004, and this lesson shows how those small errors grow and how to keep them under control.

## Machine epsilon
<!-- bite: 36bc7109-f836-42dc-80fd-04c2618eb1a1 -->

**The gap between 1.0 and the next representable number.**

$$\epsilon_{\text{double}} = 2^{-52} \approx 2.22\times10^{-16}$$
$$\epsilon_{\text{float}} = 2^{-23} \approx 1.19\times10^{-7}$$

**Every stored value has relative error at most $\epsilon/2$:**

$$\text{fl}(x) = x(1 + \delta), \qquad |\delta| \leq \epsilon/2$$

**And every arithmetic operation is correctly rounded** (IEEE 754 guarantees this):

$$\text{fl}(a \oplus b) = (a \oplus b)(1+\delta)$$

> **The mental model that matters: floating point numbers are _relatively_ spaced, not absolutely.** Near 1.0 the gap is $10^{-16}$; near $10^{6}$ it's $10^{-10}$; near $10^{-6}$ it's $10^{-22}$.
>
> **So "how many decimal places" is the wrong question.** A `double` has ~16 _significant digits_, wherever it sits on the number line. **Absolute tolerances are almost always a bug** — use relative ones, or a hybrid.

**The tolerance you actually want:**

```python
def close(a, b, rtol=1e-9, atol=1e-12):
    return abs(a - b) <= max(rtol * max(abs(a), abs(b)), atol)
```

**Relative for normal magnitudes, absolute as a floor near zero** — because relative comparison is meaningless when the true answer is 0.

## Seeing the gaps between floats
<!-- bite: 68f1eb34-eb05-4532-8857-ae55058b1203 -->

![A toy float with three binary digits after the point: stored numbers 1/8 apart from 1 to 2, 1/4 apart from 2 to 4, 1/2 apart from 4 to 8. Real doubles: gap 2.2 × 10⁻¹⁶ near 1, 1.2 × 10⁻¹⁰ near 10⁶, 2.1 × 10⁻²² near 10⁻⁶. 0.1 is stored as 0.1000000000000000055511…](../../images/sweep-num-float-spacing.svg)

A toy float with 3 binary digits after the point: the stored numbers are $\tfrac18$ apart from 1 to 2, $\tfrac14$ from 2 to 4, $\tfrac12$ from 4 to 8. Doubles do the same: the gap is $2.2 \times 10^{-16}$ near 1, $1.2 \times 10^{-10}$ near $10^6$, $2.1 \times 10^{-22}$ near $10^{-6}$, always about $10^{-16}$ of the number. $0.1$ is stored $5.6 \times 10^{-17}$ off, relatively: under $\epsilon/2$.

## Catastrophic cancellation
<!-- bite: dfed9b34-b38e-4ad9-8975-69f384d601dd -->

**The single biggest source of accuracy loss**, and it's worth being able to spot on sight.

**Subtracting two nearly-equal numbers destroys significant digits:**

```text
  1.2345678901234567
- 1.2345678901234000
  ─────────────────────
  0.0000000000000567     ← 3 significant digits left, from 17
```

**The inputs were accurate to 16 digits. The result is accurate to 3.** No arithmetic error occurred — **the information simply wasn't there.**

**The canonical example — the quadratic formula:**

$$x = \frac{-b \pm \sqrt{b^2-4ac}}{2a}$$

**When $b^2 \gg 4ac$, $\sqrt{b^2-4ac} \approx |b|$.** So one of the two roots involves subtracting nearly-equal quantities and loses precision catastrophically.

**The fix — compute the well-conditioned root, then use the product of roots:**

```python
q = -0.5 * (b + copysign(sqrt(b*b - 4*a*c), b))
x1 = q / a
x2 = c / q          # from x1·x2 = c/a — no subtraction
```

**Same mathematics, completely different accuracy.** This is the classic demonstration that **algebraically equivalent expressions are not numerically equivalent.**

**Other cancellations and their fixes:**

| Naive                        | Better                           |
| ---------------------------- | -------------------------------- |
| $\sqrt{x+1}-\sqrt{x}$        | $\dfrac{1}{\sqrt{x+1}+\sqrt{x}}$ |
| $1-\cos x$ (small $x$)       | $2\sin^2(x/2)$                   |
| $e^x - 1$ (small $x$)        | **`expm1(x)`**                   |
| $\log(1+x)$ (small $x$)      | **`log1p(x)`**                   |
| variance via $E[X^2]-E[X]^2$ | **Welford's online algorithm**   |

> **`expm1` and `log1p` exist in every standard library for exactly this reason.** If you're computing $e^x - 1$ for small $x$ by hand, you're throwing away most of your precision, and the library function is there to stop you.

**The variance one is worth naming** because it's so common: the textbook formula $\frac{1}{n}\sum x_i^2 - \bar{x}^2$ subtracts two large nearly-equal numbers and **can return a negative variance.** Welford's algorithm updates incrementally and is stable. → [[machine-learning/04-probability-and-statistics/02-expectation-and-variance|Expectation and Variance]]

## Seeing the digits disappear
<!-- bite: b7019a73-c110-42e6-b830-de5f780a2110 -->

![For x² + 10⁸x + 1 = 0: √(b² − 4ac) is stored as 99999999.999999985, and −b + √ leaves −0.000000015, only rounding. The textbook formula gives −7.45 × 10⁻⁹, 25.5% wrong; the stable route q = −10⁸, c/q gives −1.0 × 10⁻⁸ exactly](../../images/sweep-num-cancellation.svg)

$x^2 + 10^8 x + 1 = 0$ in double precision. $\sqrt{b^2 - 4ac}$ is stored as $99{,}999{,}999.999999985$, and $-b + \sqrt{\ldots}$ leaves only that rounding: the root comes out $-7.45 \times 10^{-9}$, $25\%$ wrong. With no subtraction, $q = -10^8$ and $c/q = -1.0 \times 10^{-8}$, correct.

## Summation
<!-- bite: 41df1fe4-5493-4ea5-83fd-d824d690b747 -->

**Adding many numbers loses accuracy**, because each addition rounds and the errors accumulate.

**Naive summation of $n$ terms has error growing as $O(n\epsilon)$** — and worse if magnitudes vary, because small terms get swallowed:

```python
sum([1e16, 1.0, -1e16])   # → 0.0 in naive order
                          # → 1.0 if you add the small ones first
```

**Floating-point addition is not associative**, so **the order changes the answer.** → [[computer-architecture/02-data-representation|Non-associativity]]

**Kahan summation** carries a running compensation term:

```python
total = 0.0; c = 0.0
for x in values:
    y = x - c
    t = total + y
    c = (t - total) - y      # recovers the lost low-order bits
    total = t
```

**Error becomes $O(\epsilon)$ — independent of $n$.** Roughly 4× the arithmetic, and worth it for long sums.

**Pairwise summation** — recursively split and add halves — gives $O(\epsilon\log n)$ for essentially free. **NumPy's `sum` does this**, which is why it's more accurate than a Python loop.

> **A practical consequence for ML:** parallel reductions sum in a non-deterministic order, so **the same training run gives slightly different results.** That's not a bug and it can't be fixed without giving up the parallelism — it's why bit-exact reproducibility across GPU counts is generally not offered. → [[gpu-and-parallel-computing/index|GPU and Parallel Computing]]

## Error propagation
<!-- bite: 683a60d0-cd24-4f82-83ba-5ae048f9a70d -->

**How error travels through a computation.**

**Through a function**, by Taylor:

$$\delta y \approx f'(x)\,\delta x \qquad\Longrightarrow\qquad \frac{\delta y}{y} \approx \underbrace{\frac{x f'(x)}{f(x)}}_{\text{condition number}}\cdot\frac{\delta x}{x}$$

**That coefficient is the condition number of $f$ at $x$**, and it tells you the amplification factor.

**Examples worth knowing:**

| Operation                      | Condition               | Note                        |
| ------------------------------ | ----------------------- | --------------------------- |
| Multiplication, division       | $\kappa = 1$            | **always well-conditioned** |
| Addition of same-sign          | $\kappa = 1$            | fine                        |
| **Subtraction of near-equals** | **$\kappa \to \infty$** | **cancellation**            |
| $\sqrt{x}$                     | $1/2$                   | **error-reducing**          |
| $e^x$                          | $\lvert x\rvert$        | bad for large $x$           |
| $\log x$                       | $1/\lvert\log x\rvert$  | bad near $x=1$              |

> **Multiplication and division never lose relative precision. Subtraction can lose all of it.** That single asymmetry explains most of the reformulations in this lesson — **the goal is almost always to rewrite a subtraction away.**

## Seeing a condition number
<!-- bite: f151ef42-bfe8-422f-89f8-306781179ad6 -->

![Two panels of ln x. Near x = 1.01, a 1% input band (blue) gives an output band (red) about 100% of ln x wide; κ = 100.5. Near x = 20, the same 1% input band gives an output band 0.33% wide; κ = 0.33](../../images/sweep-num-log-condition.svg)

For $\ln x$, $\kappa = \dfrac{x \cdot (1/x)}{\ln x} = \dfrac{1}{\ln x}$. At $x = 1.01$, $\kappa = 100.5$: a $1\%$ wobble in $x$ (blue) is a $100\%$ wobble in $\ln x$ (red). At $x = 20$, $\kappa = 0.33$: the same $1\%$ becomes $0.33\%$.

## Forward and backward error
<!-- bite: f459e1a6-887d-424b-b972-a9553bbe1989 -->

**The framing that makes numerical analysis tractable.**

**Forward error** — how far is my answer from the true answer? _What you want to know._

**Backward error** — for what perturbed _input_ would my answer be exactly right? _What you can actually compute._

$$\text{forward error} \lesssim \text{condition number} \times \text{backward error}$$

> **An algorithm is _backward stable_ if it gives the exact answer to a nearby problem.** That's the realistic goal — and it's what LAPACK routines guarantee.
>
> **The insight this buys you:** if your input data is measured to 3 digits anyway, an algorithm with backward error at machine precision is **already better than your data deserves.** Chasing more accuracy is wasted effort — the uncertainty is in the measurement, not the arithmetic.

**Gaussian elimination with partial pivoting is backward stable in practice**; without pivoting it isn't. **That's the entire justification for pivoting.** → [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems|Linear Systems]]

## Seeing forward and backward error
<!-- bite: ece4fdc1-d8b9-4b99-abb1-364df761e8cf -->

![Inputs box with x = 1.01 and a nearby x̂ (backward error); answers box with the true ln x and the computed ŷ = ln x̂ (forward error). forward ≲ κ × backward = 100.5 × 1.1 × 10⁻¹⁶ ≈ 1.1 × 10⁻¹⁴. A 3-figure measurement error of 5 × 10⁻⁴ becomes 5% in the answer](../../images/sweep-num-forward-backward.svg)

$\ln 1.01$ again. The computed answer is the exact log of an input about $1.1 \times 10^{-16}$ away (backward error), so it is at most $100.5 \times 1.1 \times 10^{-16} \approx 10^{-14}$ off (forward error). If $1.01$ was read to 3 figures, the data alone gives $100.5 \times 5 \times 10^{-4} \approx 5\%$.

## Special values in practice
<!-- bite: d08d78f0-a47e-4c84-8674-20cd10d3306c -->

**NaN propagates**, which is a feature: one NaN anywhere poisons everything downstream, so you find out.

**`NaN != NaN`** — the standard test:

```python
if x != x:  # x is NaN
```

**Where NaN comes from:** $0/0$, $\infty-\infty$, $\sqrt{-1}$, $\log(-1)$, $0\times\infty$.

**Debugging NaN:** enable floating-point exceptions (`feenableexcept` in C, `np.seterr(all='raise')` in NumPy) so you **trap at the point of creation** rather than discovering it a thousand operations later. **This is the single most useful NaN-debugging technique** and almost nobody uses it.

**Infinity is often more useful than an error** — it propagates sensibly, and $1/\infty = 0$ does the right thing.

**Denormals** near zero can be **10–100× slower** on some hardware. Audio and signal-processing code flushes them to zero for this reason.

## Practical notes
<!-- bite: 0f4957e4-90ea-4693-b59b-9b305f66be7f -->

**Use `double` by default.** `float` has ~7 digits, which sounds fine and isn't once errors accumulate. **Use `float` deliberately** — for memory bandwidth, or for ML where the noise floor is high anyway.

**Never test floats for equality.** Use a hybrid tolerance.

**Never accumulate in the input's precision.** Sum `float` data into a `double` accumulator — free, and it removes most of the error.

**Prefer `expm1`, `log1p`, `hypot`, `fma`.** They exist because the naive versions lose precision.

**Scale your problem.** A system mixing $10^{-9}$ and $10^{12}$ is badly conditioned by construction. **Non-dimensionalise** — the same advice as [[control-theory/55-state-space-1|state-space scaling]].

**Test with `-ffast-math` off.** It permits reassociation and assumes no NaN/Inf, so **it can silently break carefully-written numerical code.** If your results change when you enable it, one of the two versions is wrong.

**Check convergence empirically.** Halve the step, confirm the error falls as the theory says. **It's the cheapest correctness test available in this whole domain.**

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding|04 — Root Finding]]: the first problem these tools are aimed at, solving $f(x) = 0$.

---

## Related
<!-- bite: 4f9f1a6e-a968-426b-b8f5-a146d26a5a2e -->

- [[computer-architecture/02-data-representation|Data Representation]] — the IEEE 754 format itself
- [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems|Linear Systems]] — where conditioning bites hardest
- [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|Why Numerical Methods]] — conditioning vs stability
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: d49829da-a696-4639-83c1-447a8675220f -->

**Level:** Intermediate. **Covers:** Machine epsilon, cancellation, and how to analyse the error in a computation rather than hoping.

**The format itself is in [[computer-architecture/02-data-representation|Data Representation]]** — sign/exponent/mantissa, NaN, denormals. **This note is what it means for numerical work**: how error propagates, and how to write algorithms that don't amplify it.
