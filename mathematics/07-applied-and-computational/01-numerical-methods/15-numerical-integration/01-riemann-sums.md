---
id: d932ad25-0753-48e3-9733-a5df05bab8dc
---

# Riemann Sums: Turning an Integral into a Sum

**A Riemann sum finds the area under a curve by cutting it into thin strips, working out the area of each strip, and adding them up; it is how a computer does an integral.**

## Before you start
<!-- bite: ed1596e3-d2bf-4737-b9b9-8fb418c241d5 -->

You should know an integral as the area under a curve, and be able to do $\int_a^b x^2\,dx$ by hand, as in [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]]. The lab at the end needs a `for` loop in Python. A calculator helps with worked example 5.

After this lesson you will be able to:

1. write any definite integral in its discrete form, with the step width and sample points worked out;
2. compute the left, right, midpoint and trapezoidal sums by hand;
3. say which way each rule's error runs and how fast it shrinks as the strips get thinner;
4. estimate an integral that has no formula.

## What a Riemann sum is
<!-- bite: 391c6b72-14f5-4716-84ca-fde696e0b8e7 -->

How does an electric car work out how far its battery will take you, when the power it draws changes every second?

It adds up strips. An integral such as $\int_1^{10} x\,dx$ is defined as the limit of adding infinitely many infinitely thin rectangles. A computer has finite memory and finite time, so it cannot follow that limit. Instead it chops the range into a finite number of pieces, finds the area of each piece with a simple shape, and adds them.

| Where | What is being added up |
|---|---|
| An electric car's range estimate | power drawn × each second |
| A rocket's guidance | acceleration × each time step, to get speed |
| A blood-flow monitor | flow rate × each sample interval |
| Surveying a plot of land | width × each strip across it |

That chopping is called discretising. It is the bridge between the integral on paper and the loop in code.

## Think of it like this
<!-- bite: 0d04fb5b-5226-4f11-b30f-d6e33500f8e8 -->

A surveyor needs the area of a plot of land whose far edge follows a stream. She walks along the straight road edge, and every 10 metres she paces out how far it is to the stream. Each reading times 10 metres is the area of one strip; add the strips and she has the plot.

Where she takes each reading matters. Measuring at the start of each 10-metre stretch, at its end, or in its middle gives three different totals, and the middle is usually closest. That choice of where to measure is the whole difference between the rules in this lesson.

Where the picture stops working: a surveyor can always pace one more strip. A computer pays for every extra strip in time, and past a point the rounding in its additions makes the answer worse, not better.

## Terms used in numerical integration
<!-- bite: a796f01f-81fb-4f79-aaf6-786ad6d8b545 -->

1. **Continuous**: Continuous means something has a value at every point, with no gaps, like temperature through a day.
2. **Discrete**: Discrete means something has values only at separate points; a computer's view is always discrete, because it stores a finite list of numbers.
3. **Discretising**: Discretising is turning a continuous thing into a discrete one by choosing a finite set of points to sample.
4. **Interval**: The interval is the range you integrate over; in $\int_1^{10} x\,dx$ it runs from the lower limit $1$ to the upper limit $10$.
5. **Subinterval**: A subinterval, or strip, is one of the equal pieces you chop the interval into.
6. **Step width**: The step width is how wide each strip is, written $\Delta x$ or $h$; for $n$ strips from $a$ to $b$ it is $\Delta x = \dfrac{b - a}{n}$.
## Terms used in numerical integration: sums and errors
<!-- bite: a635ff3e-1311-4e53-9924-085492328a3c -->

The last four terms are about the sum itself and how good it is.

7. **Sample point**: A sample point is the $x$ value inside a strip where you evaluate the function; where it sits is what separates the rules.
8. **Riemann sum**: A Riemann sum is the total of each sample's height times the step width, an approximation of the integral.
9. **Convergence**: Convergence means the approximation gets closer to the true value as the strips get thinner.
10. **Error**: The error is the approximation minus the true value; its sign says whether the rule is over or under.

## The general discrete form
<!-- bite: 435ae779-f38a-49a2-bd42-f8e6cb33a51c -->

Take any integral $\int_a^b f(x)\,dx$ and chop the interval into $n$ equal pieces.

The step width is the total width divided by the number of pieces, and the sample points are spaced one step apart from $a$:

$$\Delta x = \frac{b - a}{n}, \qquad x_i = a + i\,\Delta x.$$

The discrete form of the integral is

$$\int_a^b f(x)\,dx \;\approx\; \sum_{i=1}^{n} f(x_i)\,\Delta x.$$

In words: take the height of the function at a sample point, multiply by the step width to get the area of one thin rectangle, and add all $n$ of them.

The only difference from the real integral is that $n$ is finite. Let $n$ grow without limit and the approximation becomes exact:

$$\int_a^b f(x)\,dx = \lim_{n \to \infty}\sum_{i=1}^{n} f(x_i)\,\Delta x.$$

That limit is the definition of the integral, and it is the step a computer cannot take.

## Seeing the strips
<!-- bite: b06cfc2e-96a5-4eb2-9cc9-7ee613ea7224 -->

![f(x) = 0.5x² + 1 from 0 to 3 cut into 6 strips of width Δx = 0.5, each as tall as f at its sample point x₁ = 0.5 to x₆ = 3. The strips add to 8.6875; with 60 strips 7.6131, with 600 strips 7.5113; the true area is 7.5](../../../images/sweep-riemann-general.svg)

A fresh integral, $\int_0^3 (0.5x^2 + 1)\,dx$, with $n = 6$. The step is $\Delta x = \frac{3 - 0}{6} = 0.5$ and the sample points are $x_i = 0 + 0.5i$: $0.5, 1, \ldots, 3$. Each strip is $f(x_i)$ tall and $\Delta x$ wide, and the six add to $8.6875$. The true area is $7.5$. With $60$ strips the sum is $7.6131$, and with $600$ it is $7.5113$: that is the limit closing in.

## Worked example 1: the discrete form of an integral
<!-- bite: 41a8b465-7913-48c9-a3a5-1143d392b497 -->

Write $\int_1^{10} x\,dx$ in discrete form with $n$ strips, and find the exact value to check against.

What we know: $f(x) = x$, $a = 1$, $b = 10$. What we want: $\Delta x = ?$, $x_i = ?$, the sum, and the exact value.

$$\begin{aligned}
\Delta x &= \frac{b - a}{n} = \frac{10 - 1}{n} = \frac{9}{n} \\
x_i &= a + i\,\Delta x = 1 + \frac{9i}{n} \\
\int_1^{10} x\,dx &\approx \sum_{i=1}^{n} f(x_i)\,\Delta x = \sum_{i=1}^{n}\left(1 + \frac{9i}{n}\right)\frac{9}{n}
\end{aligned}$$

The sum is a loop and the bracket is the function at the loop index, so this line goes straight into code.

This integral is easy by hand, which is why it is a good test:

$$\int_1^{10} x\,dx = \left[\frac{x^2}{2}\right]_1^{10} = \frac{100}{2} - \frac{1}{2} = 50 - 0.5 = 49.5.$$

Having the exact answer lets you watch the sum close in on $49.5$, which you cannot do for the integrals you would really need this for.

## Worked example 2: left, right and trapezoid with nine strips
<!-- bite: 899a5c04-0740-4fe0-b9d9-29d90dcffb33 -->

Compute the left, right and trapezoidal sums for $\int_1^{10} x\,dx$ with $\Delta x = 1$.

What we know: $\Delta x = 1$, so $n = 9$; the strip edges are $1, 2, \dots, 10$. What we want: the three sums $= ?$

**Left rule**: the height at the start of each strip, $x = 1, 2, \dots, 9$:

$$\text{Left} = (1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9) \times 1 = 45.$$

**Right rule**: the height at the end of each strip, $x = 2, 3, \dots, 10$:

$$\text{Right} = (2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10) \times 1 = 54.$$

**Trapezoidal rule**: join the two ends of each strip with a slanted line and use the average of the two heights:

$$\begin{aligned}
\text{Trapezoid} &= \frac{1 + 2}{2} + \frac{2 + 3}{2} + \cdots + \frac{9 + 10}{2} \\
&= \frac{\text{Left} + \text{Right}}{2} = \frac{45 + 54}{2} = 49.5
\end{aligned}$$

$f(x) = x$ is increasing, so the left rule always takes the lower end of each strip and comes out under ($45$), and the right rule takes the higher end and comes out over ($54$). The trapezoid is exactly right because a slanted top matches a straight line perfectly. On a curve it would not be exact, but it is still the average of an under and an over.

## Seeing left, right and trapezoid
<!-- bite: 35d67dbc-d1e1-4368-a0ce-09d74da43b75 -->

![Three panels for f(x) = x from 1 to 10 with nine strips of width 1: left rectangles sit under the line (45), right rectangles poke above it (54), trapezoids match it exactly (49.5)](../../../images/sweep-riemann-three-rules.svg)

Left rectangles (blue) each take the height at their start and sit under the line: $45$. Right rectangles (orange) take the height at their end and poke above it: $54$. The trapezoids (green) join both ends with a slanted top that lies exactly on the line: $49.5$.

## Which rule, and how fast each one converges
<!-- bite: 684f9ebe-759e-4c1f-89e4-84942d0a860e -->

The rules differ only in where they sample, and that small choice changes how fast the error dies.

| Rule | Where it samples | Error shrinks like |
| :--- | :--- | :--- |
| Left | the start of each strip | $O(h)$ |
| Right | the end of each strip | $O(h)$ |
| Midpoint | the centre of each strip | $O(h^2)$ |
| Trapezoidal | the average of both ends | $O(h^2)$ |

Here $h = \Delta x$. Halving the step about halves the error for the left and right rules, and quarters it for the midpoint and trapezoidal rules (worked example 4).

The midpoint rule is worth a second look. It samples one point per strip, exactly like the left rule, and costs the same. But on each strip the curve is a little above the rectangle on one side and a little below on the other, and those two errors mostly cancel. That cancellation buys a whole order of accuracy for free. The trapezoidal and midpoint sums are

$$M = h\sum_{i=0}^{n-1} f\!\left(a + \left(i + \tfrac12\right)h\right), \qquad T = h\left[\frac{f(a)}{2} + \sum_{i=1}^{n-1} f(a + ih) + \frac{f(b)}{2}\right].$$

## Worked example 3: midpoint against trapezoid on a curve
<!-- bite: d43430f4-fe2e-428c-bb7c-247de9cc3eb4 -->

Estimate $\int_0^2 x^2\,dx$ with two strips, by the midpoint and the trapezoidal rule.

What we know: $f(x) = x^2$, $a = 0$, $b = 2$, $n = 2$. What we want: $M = ?$, $T = ?$ and their errors.

$$\begin{aligned}
h &= \frac{2 - 0}{2} = 1 \\
\text{exact} &= \left[\frac{x^3}{3}\right]_0^2 = \frac{8}{3} = 2.6667 \\
M &= 1 \times \left[f(0.5) + f(1.5)\right] = 0.25 + 2.25 = 2.5 \\
M - \text{exact} &= 2.5 - 2.6667 = -0.1667 \\
T &= 1 \times \left[\frac{f(0)}{2} + f(1) + \frac{f(2)}{2}\right] = 0 + 1 + 2 = 3 \\
T - \text{exact} &= 3 - 2.6667 = +0.3333
\end{aligned}$$

The midpoint error is half the size of the trapezoidal one and has the opposite sign. That is true for any smooth curve with thin strips, and Simpson's rule in the next lesson uses it: $\tfrac23 M + \tfrac13 T = \tfrac23(2.5) + \tfrac13(3) = 2.6667$, exact.

![Midpoint and trapezoid on x² from 0 to 2 with two strips: midpoint rectangles at heights 0.25 and 2.25 total 2.5, under by 0.167; trapezoids total 3, over by 0.333](../../../images/sweep-riemann-mid-trap.svg)

## Worked example 4: halving the step
<!-- bite: 252f70ad-969c-46c1-b324-e22b571f8fa4 -->

Find the left and trapezoidal errors for $\int_0^2 x^2\,dx$ with $n = 2$, $4$ and $8$, and the ratio as $n$ doubles.

What we know: exact $= \tfrac83$. What we want: each error $= ?$ and each ratio $= ?$

With $n = 4$, $h = 0.5$, the heights at $0, 0.5, 1, 1.5, 2$ are $0, 0.25, 1, 2.25, 4$:

$$\begin{aligned}
\text{Left}_4 &= 0.5 \times (0 + 0.25 + 1 + 2.25) = 0.5 \times 3.5 = 1.75 \\
\text{Left}_4 - \text{exact} &= 1.75 - 2.6667 = -0.9167 \\
T_4 &= 0.5 \times \left(\tfrac02 + 0.25 + 1 + 2.25 + \tfrac42\right) = 0.5 \times 5.5 = 2.75 \\
T_4 - \text{exact} &= 2.75 - 2.6667 = +0.0833
\end{aligned}$$

Doing the same for $n = 2$ and $n = 8$ fills the table:

| $n$ | left error | ratio | trapezoid error | ratio |
|---|---|---|---|---|
| 2 | −1.6667 | | +0.3333 | |
| 4 | −0.9167 | 1.82 | +0.0833 | 4 |
| 8 | −0.4792 | 1.91 | +0.0208 | 4 |

The left ratio creeps towards 2, so the error roughly halves, which is $O(h)$. The trapezoid ratio is exactly 4, so the error quarters, which is $O(h^2)$. For a million strips that difference is a factor of about half a million.

![Error sizes on the integral of x² from 0 to 2: left rule 1.667, 0.917, 0.479 at n = 2, 4, 8, about halving; trapezoid 0.333, 0.083, 0.021, exactly a quarter each time](../../../images/sweep-riemann-halving.svg)

## Worked example 5: an integral with no formula
<!-- bite: df097aa8-b099-44b8-9bb1-a6c575ac86f8 -->

Estimate $\int_0^1 e^{-x^2}\,dx$ with the midpoint rule and four strips.

What we know: $f(x) = e^{-x^2}$, $a = 0$, $b = 1$, $n = 4$. What we want: $M = ?$

No combination of ordinary functions has $e^{-x^2}$ as its derivative, so there is no formula to integrate. This is the normal case, and strips are the only route.

$$\begin{aligned}
h &= \frac{1 - 0}{4} = 0.25 \\
\text{midpoints} &= 0.125,\ 0.375,\ 0.625,\ 0.875 \\
f(0.125) &= e^{-0.015625} = 0.98450 \\
f(0.375) &= e^{-0.140625} = 0.86882 \\
f(0.625) &= e^{-0.390625} = 0.67663 \\
f(0.875) &= e^{-0.765625} = 0.46504 \\
\text{sum} &= 0.98450 + 0.86882 + 0.67663 + 0.46504 = 2.99499 \\
M &= 0.25 \times 2.99499 = 0.74875
\end{aligned}$$

The true value, from tables of the error function, is $0.746824$, so four strips are already within $0.0019$.

![The midpoint rule with four strips on e^(−x²) from 0 to 1: heights 0.9845, 0.8688, 0.6766, 0.4650 at x = 0.125, 0.375, 0.625, 0.875, times 0.25 add to 0.74875, against the true 0.746824](../../../images/sweep-riemann-bump.svg)

## Lab: watching the error shrink
<!-- bite: d47987a9-7ea6-4a64-a502-ffa8d8cf52de -->

**Runnable example:** save as `riemann.py` in any empty directory and run `python3 riemann.py`. Standard library only; writes no files.

```python
"""Turning an integral into a sum, and watching the error shrink."""
import math


def left_sum(f, a, b, n):
    h = (b - a) / n
    return sum(f(a + i * h) for i in range(n)) * h


def right_sum(f, a, b, n):
    h = (b - a) / n
    return sum(f(a + (i + 1) * h) for i in range(n)) * h


def midpoint_sum(f, a, b, n):
    h = (b - a) / n
    return sum(f(a + (i + 0.5) * h) for i in range(n)) * h


def trapezoid_sum(f, a, b, n):
    h = (b - a) / n
    total = (f(a) + f(b)) / 2
    total += sum(f(a + i * h) for i in range(1, n))
    return total * h


RULES = [("left", left_sum), ("right", right_sum),
         ("midpoint", midpoint_sum), ("trapezoid", trapezoid_sum)]


if __name__ == "__main__":
    print("Block 1 - the worked example, with a step width of exactly 1")
    f = lambda x: x
    exact = 49.5
    print(f"  integral of x from 1 to 10, exact answer {exact}")
    for name, rule in RULES:
        got = rule(f, 1, 10, 9)
        print(f"    {name:10} with 9 strips: {got:8.4f}   error {got - exact:+8.4f}")
    assert abs(left_sum(f, 1, 10, 9) - 45.0) < 1e-9
    assert abs(right_sum(f, 1, 10, 9) - 54.0) < 1e-9
    assert abs(trapezoid_sum(f, 1, 10, 9) - 49.5) < 1e-9
    assert abs(midpoint_sum(f, 1, 10, 9) - 49.5) < 1e-9
    print("  left underestimates and right overestimates, because x is increasing.")
    print("  Trapezoid and midpoint are EXACT here, because a straight line is")
    print("  matched perfectly by a straight-topped trapezium.")

    print()
    print("Block 2 - on a curve, the rules separate")
    g = lambda x: x * x
    exact_g = (10 ** 3 - 1 ** 3) / 3          # integral of x^2 is x^3/3
    print(f"  integral of x^2 from 1 to 10, exact answer {exact_g:.6f}")
    print("       n        left       right    midpoint   trapezoid")
    for n in (9, 90, 900):
        row = "".join(f"{rule(g, 1, 10, n):12.4f}" for _, rule in RULES)
        print(f"  {n:6}{row}")
    for name, rule in RULES:
        assert abs(rule(g, 1, 10, 100000) - exact_g) < 0.01, name
    print("  every rule converges to the same answer - they differ only in how fast")

    print()
    print("Block 3 - how fast the error shrinks when you halve the step")
    print("       n   left error   ratio    midpoint error   ratio")
    prev_l = prev_m = None
    for n in (10, 20, 40, 80, 160, 320):
        el = abs(left_sum(g, 1, 10, n) - exact_g)
        em = abs(midpoint_sum(g, 1, 10, n) - exact_g)
        rl = "     " if prev_l is None else f"{prev_l/el:5.2f}"
        rm = "     " if prev_m is None else f"{prev_m/em:5.2f}"
        print(f"  {n:6}   {el:10.6f}   {rl}    {em:14.8f}   {rm}")
        prev_l, prev_m = el, em
    # doubling n halves the left error and quarters the midpoint error
    e1 = abs(left_sum(g, 1, 10, 100) - exact_g)
    e2 = abs(left_sum(g, 1, 10, 200) - exact_g)
    assert 1.9 < e1 / e2 < 2.1, "left rule is O(h)"
    m1 = abs(midpoint_sum(g, 1, 10, 100) - exact_g)
    m2 = abs(midpoint_sum(g, 1, 10, 200) - exact_g)
    assert 3.8 < m1 / m2 < 4.2, "midpoint rule is O(h^2)"
    print("  the ratio column IS the convergence rate: about 2 for the left rule,")
    print("  about 4 for the midpoint rule. Same cost per strip, twice the order.")

    print()
    print("Block 4 - an integral with no elementary antiderivative")
    # exp(-x^2) has no antiderivative you can write down, but the area is fine
    h = lambda x: math.exp(-x * x)
    reference = midpoint_sum(h, 0, 2, 2000000)
    print("  integral of e^(-x^2) from 0 to 2 - no formula exists for this one")
    print("       n   midpoint estimate   difference from a very fine grid")
    for n in (4, 16, 64, 256):
        got = midpoint_sum(h, 0, 2, n)
        print(f"  {n:6}   {got:17.10f}   {abs(got - reference):.2e}")
    assert abs(midpoint_sum(h, 0, 2, 256) - reference) < 1e-6
    print("  this is the normal case. Most integrals that matter cannot be done by")
    print("  hand at all, and discretising is not a shortcut - it is the only route.")

    print()
    print("Block 5 - the trade-off every engineer actually makes")
    print("  more strips means more accuracy and more work. That is the whole decision.")
    print("       n   evaluations   midpoint error on x^2")
    for n in (10, 100, 1000, 10000):
        err = abs(midpoint_sum(g, 1, 10, n) - exact_g)
        print(f"  {n:6}   {n:11,}   {err:.10f}")
    print("  a medical monitor sampling too slowly saves battery and may miss an")
    print("  event; sampling too fast drains the battery by lunchtime. Choosing n")
    print("  IS the engineering - the formula was never the hard part.")

    print()
    print("riemann: passed")
```

Expected output:

```text
Block 1 - the worked example, with a step width of exactly 1
  integral of x from 1 to 10, exact answer 49.5
    left       with 9 strips:  45.0000   error  -4.5000
    right      with 9 strips:  54.0000   error  +4.5000
    midpoint   with 9 strips:  49.5000   error  +0.0000
    trapezoid  with 9 strips:  49.5000   error  +0.0000
  left underestimates and right overestimates, because x is increasing.
  Trapezoid and midpoint are EXACT here, because a straight line is
  matched perfectly by a straight-topped trapezium.

Block 2 - on a curve, the rules separate
  integral of x^2 from 1 to 10, exact answer 333.000000
       n        left       right    midpoint   trapezoid
       9    285.0000    384.0000    332.2500    334.5000
      90    328.0650    337.9650    332.9925    333.0150
     900    332.5052    333.4952    332.9999    333.0002
  every rule converges to the same answer - they differ only in how fast

Block 3 - how fast the error shrinks when you halve the step
       n   left error   ratio    midpoint error   ratio
      10    43.335000                0.60750000        
      20    21.971250    1.97        0.15187500    4.00
      40    11.061562    1.99        0.03796875    4.00
      80     5.549766    1.99        0.00949219    4.00
     160     2.779629    2.00        0.00237305    4.00
     320     1.391001    2.00        0.00059326    4.00
  the ratio column IS the convergence rate: about 2 for the left rule,
  about 4 for the midpoint rule. Same cost per strip, twice the order.

Block 4 - an integral with no elementary antiderivative
  integral of e^(-x^2) from 0 to 2 - no formula exists for this one
       n   midpoint estimate   difference from a very fine grid
       4        0.8827889485   7.08e-04
      16        0.8821288703   4.75e-05
      64        0.8820843710   2.98e-06
     256        0.8820815771   1.86e-07
  this is the normal case. Most integrals that matter cannot be done by
  hand at all, and discretising is not a shortcut - it is the only route.

Block 5 - the trade-off every engineer actually makes
  more strips means more accuracy and more work. That is the whole decision.
       n   evaluations   midpoint error on x^2
      10            10   0.6075000000
     100           100   0.0060750000
    1000         1,000   0.0000607500
   10000        10,000   0.0000006075
  a medical monitor sampling too slowly saves battery and may miss an
  event; sampling too fast drains the battery by lunchtime. Choosing n
  IS the engineering - the formula was never the hard part.

riemann: passed
```

Block 3 is the one to study. The ratio column is the convergence rate, measured rather than asserted: doubling the number of strips halves the left rule's error and quarters the midpoint rule's, for exactly the same amount of work.

## Common pitfalls and traps
<!-- bite: 39fd4960-cd5a-4b7c-bae5-5783f906f3ff -->

1. **Using $n$ where you meant $n + 1$.** Chopping an interval into $n$ pieces makes $n + 1$ boundary points. The left rule uses the first $n$ and the right rule the last $n$. This off-by-one is the most common bug in the topic.
2. **Assuming more strips is always better.** Past a point, rounding error in the additions grows faster than the method error shrinks, and the answer gets worse. There is a best $n$, and it is not infinity.
3. **Forgetting which way the error runs.** For an increasing function the left rule is under and the right is over; for a decreasing function it is the other way round. Neither is the safe one.
4. **Using the left or right rule at all.** The midpoint rule costs the same per strip and is an order more accurate. The plain rectangle rules are for explaining the idea.
5. **Thinking the trapezoidal rule always beats the midpoint rule.** Both are $O(h^2)$, and for smooth functions the midpoint error is about half the trapezoidal one, with the opposite sign (worked example 3).

## Check your understanding
<!-- bite: 503114ca-4809-4a01-a424-ebf2b0de14cf -->

Try each one before you open the answer.

1. <!-- q: mcq id="cb7dc447" -->
   A function is increasing on $[a, b]$. Which is bigger, its left sum or its right sum with the same strips?

   - [ ] The left sum
   - [x] The right sum
   - [ ] They are always equal
   - [ ] It depends on $n$

   <details><summary>Answer</summary>

   The right sum. For an increasing function the height at the end of each strip is greater than at its start, so every right rectangle is taller.

   </details>

2. <!-- q: mcq id="c3ddb076" -->
   You halve the step width of a trapezoidal-rule estimate on a smooth function. What happens to the error?

   - [ ] It halves
   - [x] It drops to about a quarter
   - [ ] It drops to about an eighth
   - [ ] It stays the same

   <details><summary>Answer</summary>

   It drops to about a quarter. The trapezoidal rule is $O(h^2)$, so halving $h$ divides the error by $2^2 = 4$.

   </details>

3. <!-- q: mcq id="22e8ef6a" -->
   Why is the trapezoidal rule exact for $\int_1^{10} x\,dx$, even with only nine strips?

   - [ ] Nine strips is enough for any function
   - [x] The function is a straight line, and so is the slanted top of each trapezium
   - [ ] The left and right errors are both zero
   - [ ] The interval starts at 1

   <details><summary>Answer</summary>

   The function is a straight line, and so is each trapezium's slanted top, so the shapes match exactly and there is no gap to be wrong about.

   </details>

4. <!-- q: mcq id="8496d967" -->
   Why can a computer never compute an integral exactly from its definition?

   - [ ] Integrals are too large to store
   - [ ] Computers cannot multiply decimals
   - [x] The definition is a limit as the number of strips goes to infinity, and a computer can only add a finite number
   - [ ] Every function has a formula, but computers cannot use it

   <details><summary>Answer</summary>

   The definition is a limit as the number of strips goes to infinity, and a computer has finite memory and time. It always adds a finite number of pieces, so the skill is knowing how close that gets.

   </details>

5. <!-- q: mcq id="4709e8c2" -->
   What does the midpoint rule give for $\int_1^{10} x\,dx$ with nine strips of width 1?

   - [ ] 45
   - [ ] 54
   - [x] 49.5
   - [ ] 50

   <details><summary>Answer</summary>

   $49.5$, exactly. On a straight line the height at the centre of each strip is the average of the two end heights, so each rectangle has the same area as the trapezium.

   </details>

## Check your understanding: worked problems
<!-- bite: bbdece78-8fec-45a8-a5ef-fc6adc2bcddd -->

1. <!-- q: exact id="600a7faf" answer="0.5" tolerance="0.0001" -->
   You split $\int_0^4 f(x)\,dx$ into $8$ strips. What is the step width $\Delta x$?

   <details><summary>Answer</summary>

   What we know: $a = 0$, $b = 4$, $n = 8$. What we want: $\Delta x = ?$

   $$\Delta x = \frac{b - a}{n} = \frac{4 - 0}{8} = 0.5$$

   So $\Delta x = 0.5$, and the sample points are $x_i = 0.5i$: $0.5, 1, \dots, 4$.

   </details>

2. <!-- q: exact id="3dca13fe" answer="9.5" tolerance="0.001" -->
   Estimate $\int_0^3 x^2\,dx$ with the trapezoidal rule and three strips.

   <details><summary>Answer</summary>

   What we know: $f(x) = x^2$, $a = 0$, $b = 3$, $n = 3$. What we want: $T = ?$

   $$\begin{aligned}
   h &= \frac{3 - 0}{3} = 1 \\
   f(0), f(1), f(2), f(3) &= 0, 1, 4, 9 \\
   T &= 1 \times \left(\tfrac02 + 1 + 4 + \tfrac92\right) = 0 + 1 + 4 + 4.5 = 9.5
   \end{aligned}$$

   So $T = 9.5$, over the exact $\int_0^3 x^2\,dx = 9$ by $0.5$.

   </details>

3. <!-- q: exact id="3d216c67" answer="8.75" tolerance="0.001" -->
   Estimate $\int_0^3 x^2\,dx$ with the midpoint rule and three strips. The exact value is $9$.

   <details><summary>Answer</summary>

   What we know: $f(x) = x^2$, $a = 0$, $b = 3$, $n = 3$. What we want: $M = ?$

   $$\begin{aligned}
   h &= 1 \\
   \text{midpoints} &= 0.5,\ 1.5,\ 2.5 \\
   M &= 1 \times (0.25 + 2.25 + 6.25) = 8.75
   \end{aligned}$$

   So $M = 8.75$, under by $0.25$: half the trapezoidal error of $+0.5$, and the other way.

   </details>

## Practice: independent task
<!-- bite: 7a78dd7c-f4d0-4c5e-b744-3aad7cbb5a2d -->

Write `integrate(f, a, b, tolerance)` that chooses $n$ for itself, instead of being told.

1. Start with a small $n$. Compute the estimate, then double $n$ and compute it again.
2. Use the difference between the two as an estimate of the error. Keep doubling until it falls below `tolerance`, then return the finer answer and the $n$ you needed.
3. **Test it on integrals whose answers you know:** $\int_1^{10}x\,dx = 49.5$, $\int_0^\pi \sin x\,dx = 2$ and $\int_0^1 e^x\,dx = e - 1$. Assert each result is within the tolerance you asked for.
4. Report the $n$ needed for each, at tolerances $10^{-3}$, $10^{-6}$ and $10^{-9}$. Compare the midpoint rule with the left rule: how many times more evaluations does the left rule need for the same accuracy?
5. **Then find where it breaks.** Try $\int_0^1 \sqrt{x}\,dx$, whose slope is infinite at $0$, and $\int_0^1 \sin(1/x)\,dx$, which wiggles infinitely fast near $0$. Say what your function does on each and why doubling $n$ stops helping the way the theory promised.

**Edge cases:** $a = b$ (the answer is zero; does your loop stop?); $a > b$ (the sign should flip); a tolerance so small that rounding stops you ever reaching it (detect this and give up cleanly rather than looping forever).

**Done when:** all three known integrals come back within tolerance, your table shows the midpoint rule needing far fewer evaluations, and you can explain both step-5 failures.

## Before moving on
<!-- bite: 133580a7-6fa2-43bb-9ccc-5885831f1db4 -->

You can write any integral in discrete form with $\Delta x = \frac{b - a}{n}$ and $x_i = a + i\Delta x$, compute the left, right, midpoint and trapezoidal sums by hand, say which way each is wrong, and predict how the error shrinks: $O(h)$ for left and right, $O(h^2)$ for midpoint and trapezoid. The midpoint and trapezoid errors have opposite signs, and the next lesson combines them into Simpson's rule, then goes further with Gaussian quadrature.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Quadrature Rules]]: Simpson's rule and Gaussian quadrature, which get far more accuracy from the same number of function evaluations.

---

## Related
<!-- bite: 7a0501fa-08b7-4b87-8f98-95c411f34204 -->

- [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]]: where the limit definition comes from
- [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|Why Numerical Methods 1]]: the general case of "computers cannot do infinity"
- [[digital-signal-processing/02-sampling-and-aliasing|Sampling and Aliasing]]: the same trade-off for signals, where sampling too slowly does not just lose detail but invents a wrong answer
- [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|Numerical Integration]]

## About this lesson
<!-- bite: 4ed25f62-7d03-40cb-82ba-1a90b7eab6bc -->

**Level:** Beginner. **Covers:** the discrete form of an integral, the left, right, midpoint and trapezoidal rules, which way each error runs, how fast each converges, and integrals with no formula. **Sources:** Burden and Faires, *Numerical Analysis*; Süli and Mayers, *An Introduction to Numerical Analysis*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
