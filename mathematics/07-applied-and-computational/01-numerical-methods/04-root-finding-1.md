---
id: fb009f3c-bcb1-45c0-b768-9f3654b962b8
---

# Root Finding 1: Bisection and Newton's Method

**Root finding is finding the input $x$ that makes a function equal zero, $f(x) = 0$, by starting from a guess and improving it step by step, for equations no formula can solve.**

## Before you start
<!-- bite: a31c75a3-b2c2-4abe-9757-bf6132b222e5 -->

You should be able to differentiate a polynomial and $\cos x$, and know what a tangent line is. [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|Why Numerical Methods 2]] compared how fast methods converge; this part shows two of them at work. A calculator, or a few lines of Python, will help you check the numbers.

After this part you will be able to:

1. trap a root with bisection and say how many steps a given accuracy takes;
2. take Newton steps by hand and predict how fast the error shrinks;
3. spot the cases where Newton fails or slows down, and fix the double-root case.

## What root finding is
<!-- bite: f05f317c-bb78-4d8f-95fd-b50372d92692 -->

How does a calculator solve $x = \cos x$, when no algebra can get $x$ on its own?

It moves everything to one side, $x - \cos x = 0$, and hunts for the $x$ that makes the left side zero. Any equation can be rearranged like this, so one method for $f(x) = 0$ solves them all:

$$\text{Find } x \text{ such that } f(x) = 0$$

You will meet it everywhere:

- **[[robotics/08-inverse-kinematics|Inverse kinematics]]**: find the joint angles that make the pose error zero.
- **[[control-theory/23-stability-1|Root locus]]**: the roots of the characteristic equation.
- **Implicit ODE solvers**: each step solves a nonlinear equation → [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-1|ODEs]].
- **[[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimisation]]**: the lowest point of $f$ is a root of $f'$.
- Break-even points, equilibrium prices and internal rates of return.

## Think of it like this
<!-- bite: b156a096-de42-40ea-8602-2f479ad63a72 -->

A trader at the market is thinking of a price between ₦0 and ₦1,000, and will only say "higher" or "lower". The safe way is to guess the middle every time: ₦500, then ₦250 or ₦750, and so on. Each answer halves the range, so after 10 guesses you are within ₦1. That is bisection: slow, but it can never lose the price.

Now suppose the trader also tells you how fast the answer changes as your guess moves. You can then jump straight to where that rate says the price should be, and land very close in two or three guesses. That is Newton's method: fast when the information is good, wild when it isn't.

Where the picture stops working: a function can cross zero more than once, so "higher" and "lower" only make sense inside a range where it crosses exactly once.

## Terms used in this part
<!-- bite: cfe9eed5-6695-43f1-924f-69f35c256380 -->

1. **Root**: This is a value $r$ with $f(r) = 0$, where the graph of $f$ crosses or touches the $x$-axis.
2. **Bracket**: This is an interval $[a, b]$ where $f(a)$ and $f(b)$ have opposite signs, so a root must lie between them.
3. **Iteration**: This is one round of a method, turning the current guess $x_n$ into the next guess $x_{n+1}$.
4. **Error**: This is written $e_n = x_n - r$, the distance from the guess to the root.
5. **Linear convergence**: This is when the error shrinks by about the same factor every step, such as halving.
6. **Quadratic convergence**: This is when each new error is about a constant times the old error squared, so the number of correct digits roughly doubles every step.
7. **Multiplicity**: This is how many times a root repeats. $(x - 1)^2$ has a root at 1 of multiplicity 2, a double root.

## Seeing a root
<!-- bite: 8632ef98-69b6-4dc3-a4b6-fa95370589c8 -->

![Left: the line y = x and the curve y = cos x cross at x = 0.739. Right: f(x) = x − cos x crosses zero at the same x = 0.739](../../images/sweep-root-problem.svg)

$x = \cos x$ is where $y = x$ meets $y = \cos x$ (left). Rearranged, it is where $f(x) = x - \cos x$ crosses zero (right). Same answer, $x = 0.739$; every method here works on the right-hand picture.

## Bisection
<!-- bite: f707f78f-58bf-442a-b1d0-b4f9ef15f49b -->

How do you find a root if you can only check whether $f$ is positive or negative?

Start with a bracket $[a, b]$: $f(a)$ and $f(b)$ have opposite signs, so the curve must cross zero between them (the intermediate value theorem). Check the midpoint $c$, keep the half whose ends still have opposite signs, and repeat:

```python
while (b - a) > tol:
    c = a + (b - a) / 2
    if sign(f(c)) == sign(f(a)):  a = c
    else:                          b = c
```

Each step halves the bracket, so after $n$ steps its width is

$$\text{width} = \frac{b - a}{2^n}$$

The good: it cannot fail once you have a bracket, and it needs only the sign of $f$, no derivative. The bad: it is slow (one binary digit per step), it needs a bracket to start, and it cannot see a root where $f$ touches zero without changing sign, like $(x - 1)^2$.

Write the midpoint as `a + (b - a) / 2`, not `(a + b) / 2`: adding two large numbers can overflow. It is the same bug, and the same fix, as in [[computer-architecture/02-data-representation|binary search]].

## Worked example 1: how many bisection steps
<!-- bite: 721a3073-5a12-43b0-80bc-11ddcb337a4f -->

How many bisection steps shrink the bracket $[0, 1]$ to a width of $10^{-6}$?

What we know: $b - a = 1$, target width $10^{-6}$. What we want: $n = ?$

$$\begin{aligned}
\frac{b - a}{2^n} &\leq 10^{-6} &&\text{the formula} \\
\frac{1}{2^n} &\leq 10^{-6} &&\text{put in } b - a \\
2^n &\geq 10^{6} &&\text{turn both sides over} \\
n &\geq \log_2 10^{6} &&\text{take } \log_2 \\
n &\geq 19.93 &&\text{work out the log}
\end{aligned}$$

$n$ is a whole number of steps, so **20 steps**. Each step gains one binary digit, about 0.3 decimal digits, so the 16 digits of a double take about 50 steps.

## Worked example 2: two bisection steps on x − cos x
<!-- bite: 2dd489dc-b9d5-446b-9d21-1ab3686bb8fa -->

Take two bisection steps for $f(x) = x - \cos x$ on $[0, 1]$.

What we know: $f(0) = 0 - 1 = -1$ and $f(1) = 1 - 0.5403 = 0.4597$, opposite signs, so $[0, 1]$ is a bracket. What we want: the bracket after two steps $= ?$

$$\begin{aligned}
c_1 &= a + \frac{b - a}{2} &&\text{the formula} \\
c_1 &= 0 + \frac{1 - 0}{2} &&\text{put in } a = 0,\ b = 1 \\
c_1 &= 0.5 &&\text{divide} \\
f(0.5) &= 0.5 - \cos 0.5 &&\text{put in } c_1 \\
f(0.5) &= 0.5 - 0.8776 &&\text{work out the cosine} \\
f(0.5) &= -0.3776 &&\text{subtract}
\end{aligned}$$

$f(0.5)$ is negative like $f(0)$, so the root is in $[0.5, 1]$.

$$\begin{aligned}
c_2 &= 0.5 + \frac{1 - 0.5}{2} &&\text{put in } a = 0.5,\ b = 1 \\
c_2 &= 0.75 &&\text{work it out} \\
f(0.75) &= 0.75 - \cos 0.75 &&\text{put in } c_2 \\
f(0.75) &= 0.75 - 0.7317 &&\text{work out the cosine} \\
f(0.75) &= 0.0183 &&\text{subtract}
\end{aligned}$$

$f(0.75)$ is positive like $f(1)$, so the root is in **$[0.5, 0.75]$**, a quarter of the starting width.

## Seeing worked examples 1 and 2
<!-- bite: 3e886a34-4091-46c8-b046-476695d6c875 -->

![Bisection on x − cos x from [0, 1]: five rows, the bracket halving each time (width 1, 1/2, 1/4, 1/8, 1/16), with midpoints 0.5, 0.75, 0.625, 0.6875, 0.71875 and the root 0.739 always inside](../../images/sweep-root-bisection.svg)

$f(x) = x - \cos x$ on $[0, 1]$. The first two midpoints are worked example 2's $0.5$ and $0.75$; the next are $0.625, 0.6875, 0.71875$, each keeping the half where the sign changes. The width halves every time, $(b - a)/2^n$, which is the formula worked example 1 used, and the root $0.739$ never leaves the bar.

## Newton's method
<!-- bite: 8efd64fc-5f71-43ae-a263-6e14f439950f -->

Can we do better than halving, if we also know the slope $f'$?

Near the guess $x_n$ the curve is almost its tangent line. Follow that tangent down to the $x$-axis and call where it lands the next guess:

$$x_{n+1} = x_n - \frac{f(x_n)}{f'(x_n)}$$

In words: the step is "how far $f$ is from zero" divided by "how fast $f$ changes".

Close to a simple root (one where $f'(r) \neq 0$), the errors follow

$$|e_{n+1}| \approx C\,|e_n|^2, \qquad C = \frac{|f''(r)|}{2\,|f'(r)|}$$

The error is squared each step, so the correct digits roughly double: $10^{-2} \to 10^{-4} \to 10^{-8} \to 10^{-16}$. Four steps take a rough guess to full double precision, which is why Newton is used everywhere. The price is that it needs $f'$, worked out by hand, by automatic differentiation, or approximated.

## Worked example 3: two Newton steps
<!-- bite: 1fea8a9f-dbc3-419e-8334-4f07baa8fd4b -->

Take two Newton steps for $f(x) = x^3 - 2x - 5$ from $x_0 = 3$.

What we know: $f'(x) = 3x^2 - 2$, $x_0 = 3$. What we want: $x_2 = ?$

$$\begin{aligned}
f(3) &= 27 - 6 - 5 &&\text{put in } x_0 = 3 \\
f(3) &= 16 &&\text{work it out} \\
f'(3) &= 27 - 2 &&\text{put in } x_0 = 3 \\
f'(3) &= 25 &&\text{subtract} \\
x_1 &= x_0 - \frac{f(x_0)}{f'(x_0)} &&\text{the formula} \\
x_1 &= 3 - \frac{16}{25} &&\text{put in the values} \\
x_1 &= 3 - 0.64 &&\text{divide} \\
x_1 &= 2.36 &&\text{subtract}
\end{aligned}$$

$$\begin{aligned}
f(2.36) &= 13.1443 - 4.72 - 5 &&\text{put in } x_1 = 2.36 \\
f(2.36) &= 3.4243 &&\text{work it out} \\
f'(2.36) &= 16.7088 - 2 &&\text{put in } x_1 = 2.36 \\
f'(2.36) &= 14.7088 &&\text{subtract} \\
x_2 &= 2.36 - \frac{3.4243}{14.7088} &&\text{put in the values} \\
x_2 &= 2.36 - 0.2328 &&\text{divide} \\
x_2 &= 2.1272 &&\text{subtract}
\end{aligned}$$

The root is $2.0945515$, so the error went from $0.905$ to $0.265$ to **$0.0326$**.

## Worked example 4: predicting the next error
<!-- bite: 2715e5f0-ce92-4ad2-8068-ea12770ceebb -->

After worked example 3 the error is $e_2 = 0.0326$. Predict $e_3$ for $f(x) = x^3 - 2x - 5$, whose root is $r = 2.0945515$.

What we know: $f'(x) = 3x^2 - 2$, $f''(x) = 6x$, $e_2 = 0.0326$. What we want: $e_3 = ?$

$$\begin{aligned}
f''(r) &= 6 \times 2.0945515 &&\text{put in } r \\
f''(r) &= 12.567 &&\text{multiply} \\
f'(r) &= 3 \times 4.38715 - 2 &&\text{put in } r^2 = 4.38715 \\
f'(r) &= 11.161 &&\text{work it out} \\
C &= \frac{|f''(r)|}{2\,|f'(r)|} &&\text{the formula} \\
C &= \frac{12.567}{2 \times 11.161} &&\text{put in the values} \\
C &= 0.563 &&\text{divide} \\
e_3 &\approx C\,e_2^2 &&\text{the error formula} \\
e_3 &\approx 0.563 \times 0.0326^2 &&\text{put in the values} \\
e_3 &\approx 0.563 \times 0.00106 &&\text{square} \\
e_3 &\approx 0.00060 &&\text{multiply}
\end{aligned}$$

The real $e_3$ is $0.00058$: the formula gets it right to within a few percent. One more step gives $0.563 \times 0.00058^2 \approx 1.9 \times 10^{-7}$, and the real $e_4$ is $1.9 \times 10^{-7}$.

## Seeing worked examples 3 and 4
<!-- bite: 9f940228-3eb7-4b5a-959b-99e4d2c082f3 -->

![Left: f(x) = x³ − 2x − 5 from x₀ = 3; the tangent at 3 meets the axis at 2.36, the next at 2.127; then 2.0951360 and 2.0945517 with errors 5.8 × 10⁻⁴ and 1.9 × 10⁻⁷. Right: x³ − 2x + 2 from 0; the tangent at 0 points to 1 and the tangent at 1 points back to 0](../../images/sweep-root-newton.svg)

Left: worked example 3's tangents. The tangent at $3$ meets the axis at $2.36$, the tangent at $2.36$ meets it at $2.127$, then $2.0951$ and $2.0945517$, with errors $0.00058$ and $0.00000019$ as worked example 4 predicted. Right: a case where Newton never arrives, explained in the next bite.

## When Newton fails
<!-- bite: d078761b-b645-448c-8e9a-b56de30b2bcd -->

Newton is fast, but it can go badly wrong:

1. **A bad first guess** can send it off to a different root, or to infinity.
2. **A nearly flat tangent**, $f'(x_n) \approx 0$, makes $\frac{f(x_n)}{f'(x_n)}$ huge and throws the next guess far away.
3. **Cycling**: on $f(x) = x^3 - 2x + 2$ from $x_0 = 0$, $x_1 = 0 - \frac{2}{-2} = 1$ and $x_2 = 1 - \frac{1}{1} = 0$, so it goes $0, 1, 0, 1$ for ever (the right half of the last picture).
4. **A repeated root** slows it to linear convergence. If you know the multiplicity $m$, the fix is a longer step: $x_{n+1} = x_n - m\,\frac{f(x_n)}{f'(x_n)}$.

Colour every starting point in the complex plane by which root Newton reaches, and you get a fractal: starting points as close as you like can end at different roots. Sensitivity to the first guess is built into the method.

Newton is fast and unreliable; bisection is slow and certain. Part 2 shows how real solvers combine the two.

## Worked example 5: a double root slows Newton down
<!-- bite: 2041b05c-566b-4165-ae09-218a34e97399 -->

$f(x) = x^3 - 3x + 2 = (x - 1)^2(x + 2)$ has a double root at $x = 1$. Take one Newton step from $x_0 = 2$, then one step with $m = 2$.

What we know: $f'(x) = 3x^2 - 3$, $x_0 = 2$, $m = 2$. What we want: $x_1 = ?$ both ways.

$$\begin{aligned}
f(2) &= 8 - 6 + 2 &&\text{put in } x_0 = 2 \\
f(2) &= 4 &&\text{work it out} \\
f'(2) &= 12 - 3 &&\text{put in } x_0 = 2 \\
f'(2) &= 9 &&\text{subtract} \\
x_1 &= 2 - \frac{4}{9} &&\text{plain Newton} \\
x_1 &= 1.5556 &&\text{work it out} \\
x_1 &= 2 - 2 \times \frac{4}{9} &&\text{Newton with } m = 2 \\
x_1 &= 2 - 0.8889 &&\text{multiply} \\
x_1 &= 1.1111 &&\text{subtract}
\end{aligned}$$

Plain Newton cut the error from $1$ to $0.556$, about half. Its next errors are $0.298$, $0.155$, $0.080$: halving every step, as slow as bisection. With $m = 2$ the error fell to **$0.111$**, then $0.0019$ and $6.3 \times 10^{-7}$: the digits double again.

## Seeing worked example 5
<!-- bite: 4e2134e6-0fe1-4222-b78e-76a60ba6635d -->

![Measured errors of Newton on (x − 1)²(x + 2) from 2, log scale. Plain Newton: 1, 0.56, 0.30, 0.16, 0.080, 0.040, 0.020, a straight line. Step doubled: 1, 0.11, 0.0019, 6.3 × 10⁻⁷, 1.6 × 10⁻¹⁰, then back up to 4.8 × 10⁻⁷ and down to 6.6 × 10⁻¹², jumping about near √ε = 1.5 × 10⁻⁸](../../images/sweep-root-double-root.svg)

On a log scale, plain Newton (orange) is a straight line: the error halves each step, which is linear convergence. With the step doubled (green) the line plunges, then jumps about between $10^{-7}$ and $10^{-12}$. Near a double root $f$ is so flat that rounding error swamps it, so you cannot trust more than about $\sqrt{\epsilon} \approx 1.5 \times 10^{-8}$, whichever method you use. → [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|Conditioning]]

## Common pitfalls with bisection and Newton
<!-- bite: 325906f5-5c63-494d-886d-22644974ec2c -->

1. **Starting bisection without a sign change.** If $f(a)$ and $f(b)$ have the same sign, there may be no root between them, or two. Check the signs first.
2. **Writing the midpoint as `(a + b) / 2`.** It can overflow for large values. Use `a + (b - a) / 2`.
3. **Trusting Newton from any guess.** Plot $f$ first, or start from a few bisection steps, so the guess is near the root you want.
4. **Expecting digits to double at a repeated root.** They don't: the error only halves. Use the step $m\,\frac{f}{f'}$ if you know $m$.
5. **Getting the derivative wrong.** A wrong $f'$ makes Newton converge slowly or not at all, with no error message. Check it with a finite difference.

## Check your understanding
<!-- bite: a154f650-a297-4d90-a05c-835aa27d9a43 -->

Try each one before you open the answer.

1. <!-- q: mcq id="64156899" -->
   $f(1) = 2$ and $f(4) = 5$ for a continuous function $f$. What can bisection do on $[1, 4]$?

   - [ ] Find the root in about 20 steps
   - [x] Nothing: $[1, 4]$ is not a bracket
   - [ ] Find the root only if $f$ is a polynomial
   - [ ] Find two roots, one in each half

   <details><summary>Answer</summary>

   Nothing. $f(1)$ and $f(4)$ are both positive, so there is no sign change. There may be no root in $[1, 4]$, or an even number of them, and bisection cannot tell which.

   </details>

2. <!-- q: mcq id="77599024" -->
   Newton's method is run on $f(x) = (x - 2)^2 (x + 5)$, starting near $x = 2$. How does the error behave?

   - [ ] It is squared each step, so the digits double
   - [x] It shrinks by about half each step
   - [ ] It stays the same
   - [ ] It grows each step

   <details><summary>Answer</summary>

   It shrinks by about half each step. $x = 2$ is a double root, so $f'(2) = 0$ and Newton slows to linear convergence. The step $2\,\frac{f}{f'}$ brings back the doubling of digits.

   </details>

3. <!-- q: open id="f9a97ff9" -->
   Newton's method on $f(x) = x^3 - 2x + 2$, with $f'(x) = 3x^2 - 2$, is started at $x_0 = 0$. Work out $x_1$ and $x_2$, and say what happens after that.

   <details><summary>Answer</summary>

   $f(0) = 2$ and $f'(0) = -2$, so $x_1 = 0 - \frac{2}{-2} = 1$. $f(1) = 1$ and $f'(1) = 1$, so $x_2 = 1 - \frac{1}{1} = 0$. The guess is back where it started, so Newton cycles $0, 1, 0, 1$ for ever and never finds the root near $-1.77$.

   </details>

## Check your understanding: worked problems
<!-- bite: e00445c0-65e4-4539-a2a7-723f041c195e -->

1. <!-- q: exact id="5086772e" answer="15" tolerance="0" -->
   Bisection starts on the bracket $[1, 3]$. How many steps does it take to shrink the bracket to a width of $10^{-4}$ or less?

   <details><summary>Answer</summary>

   What we know: $b - a = 2$, target width $10^{-4}$.

   $$\begin{aligned}
   \frac{b - a}{2^n} &\leq 10^{-4} &&\text{the formula} \\
   \frac{2}{2^n} &\leq 10^{-4} &&\text{put in } b - a \\
   2^n &\geq 20{,}000 &&\text{rearrange} \\
   n &\geq \log_2 20{,}000 &&\text{take } \log_2 \\
   n &\geq 14.29 &&\text{work out the log}
   \end{aligned}$$

   So the answer is $15$ steps.

   </details>

2. <!-- q: exact id="1d7ce255" answer="2.25" tolerance="0.0001" -->
   Take one Newton step for $f(x) = x^2 - 5$ from $x_0 = 2$.

   <details><summary>Answer</summary>

   What we know: $f'(x) = 2x$, $x_0 = 2$.

   $$\begin{aligned}
   f(2) &= 4 - 5 &&\text{put in } x_0 \\
   f(2) &= -1 &&\text{subtract} \\
   f'(2) &= 4 &&\text{put in } x_0 \\
   x_1 &= x_0 - \frac{f(x_0)}{f'(x_0)} &&\text{the formula} \\
   x_1 &= 2 - \frac{-1}{4} &&\text{put in the values} \\
   x_1 &= 2 + 0.25 &&\text{divide} \\
   x_1 &= 2.25 &&\text{add}
   \end{aligned}$$

   $\sqrt5 = 2.2361$, so one step took the error from $0.236$ to $0.014$.

   </details>

3. <!-- q: exact id="3863738b" answer="5" tolerance="0.01" -->
   Newton's method is converging to a simple root where $C = \frac{|f''(r)|}{2\,|f'(r)|} = 0.5$. The current error is $e_n = 0.01$. Predict $e_{n+1}$, in units of $10^{-5}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   e_{n+1} &\approx C\,e_n^2 &&\text{the error formula} \\
   e_{n+1} &\approx 0.5 \times 0.01^2 &&\text{put in the values} \\
   e_{n+1} &\approx 0.5 \times 0.0001 &&\text{square} \\
   e_{n+1} &\approx 0.00005 &&\text{multiply}
   \end{aligned}$$

   $0.00005 = 5 \times 10^{-5}$, so the answer is $5$.

   </details>

## Before moving on
<!-- bite: 5fbaef10-9790-46bb-9d02-7982b5d44390 -->

You can trap a root with bisection and count its steps, take Newton steps and predict their errors, and spot when Newton cycles or slows at a double root. Newton needs $f'$, and in many problems $f'$ is expensive or unknown. The next part drops the derivative, combines the safe and fast methods, and moves to several equations at once.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2|04 — Root Finding 2: Secant, Hybrids and Systems]]: Newton without the derivative, Brent's method, and Newton in several dimensions.

---

## Related
<!-- bite: 2c51a2dd-62ae-492f-80a5-dfd3cf52610c -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/04a-root-finding-by-hand|Root Finding by Hand]]: bisection, regula falsi, Newton and secant as iteration tables
- [[mathematics/07-applied-and-computational/01-numerical-methods/14-numerical-optimisation-1|Numerical Optimisation]]: minimising is root finding on the gradient
- [[robotics/08-inverse-kinematics|Inverse Kinematics]]: root finding applied to robot arms
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 9c1e9df6-2f16-43a2-a934-28e294644502 -->

**Level:** Intermediate. **Covers:** the root-finding problem, bisection and its step count, Newton's method and its quadratic convergence, and how Newton fails (bad guesses, flat tangents, cycling, repeated roots). Part 1 of 2 on root finding. **Sources:** Burden and Faires, *Numerical Analysis*; Süli and Mayers, *An Introduction to Numerical Analysis*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
