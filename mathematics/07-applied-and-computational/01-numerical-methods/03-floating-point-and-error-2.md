---
id: 3f3e2f19-67a9-4368-accb-599d2e50e3e3
---

# Floating Point and Error 2: How Error Travels

**Error propagation is how a small error in the numbers going into a calculation grows or shrinks on the way out; the condition number is the factor it is multiplied by.**

## Before you start
<!-- bite: 509d4da9-4461-4edf-8e9a-158c45d53518 -->

You need [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating Point and Error 1]]: machine epsilon, relative error and catastrophic cancellation. You should also be able to differentiate $e^x$, $\ln x$ and $x^n$.

After this part you will be able to:

1. work out the condition number of a function at a point, and use it to predict the error in the answer;
2. tell forward error from backward error, and say when more accurate arithmetic is wasted effort;
3. find where a NaN came from, and pick safe habits for floating-point code.

## What error propagation is
<!-- bite: 2fcf90b1-ad73-44c8-bb42-604df678d154 -->

Every number going into a calculation carries some error: rounding, at least $10^{-16}$ of it, and often far more from measurement. How much of that error comes out the other end?

It depends on the calculation. Some calculations shrink errors, some pass them through unchanged, and some multiply them by a thousand. The condition number measures this, and it belongs to the problem, not to the method you use to solve it. If the condition number is large, no method can give an accurate answer from inaccurate data.

## Think of it like this
<!-- bite: 786e1a93-76e1-40a8-bcf3-0bb48ced5230 -->

Think of a calculation as a microphone and loudspeaker. The error in your input is a whisper going into the microphone. The condition number is the volume knob: at 1, the whisper comes out as a whisper; at 1000, it comes out as a shout.

You don't choose where the knob sits. The problem sets it: subtracting nearly equal numbers turns it right up, while multiplying leaves it at 1. What you can choose is whether to rewrite the problem so the knob sits lower, as part 1 did with the quadratic formula.

Where the picture stops working: a real knob is the same for every sound, but a condition number changes from point to point. $\ln x$ amplifies errors a hundredfold near $x = 1$ and shrinks them near $x = 20$.

## Terms used in this part
<!-- bite: 24854b9c-f9dd-4b13-b1e0-5ac635b50aa4 -->

1. **Condition number**: This is written $\kappa$ (kappa). It is the factor that multiplies the relative error going into a calculation to give the relative error coming out.
2. **Well-conditioned** and **ill-conditioned**: A problem is well-conditioned when $\kappa$ is small (about 1 or less) and ill-conditioned when $\kappa$ is large.
3. **Forward error**: This is how far the computed answer is from the true answer.
4. **Backward error**: This is how far you would have to move the input for the computed answer to be exactly right.
5. **Backward stable**: An algorithm is backward stable when its answer is always the exact answer for an input very close to the real one.
6. **NaN**: This stands for "not a number". It is the value a computer gives for a sum with no answer, such as $0/0$.

## The condition number
<!-- bite: 683a60d0-cd24-4f82-83ba-5ae048f9a70d -->

If $x$ is off by a small amount $\delta x$, how far off is $y = f(x)$?

For a small change, the slope tells you: $y$ moves by about the slope times the change in $x$.

$$\delta y \approx f'(x)\,\delta x$$

Errors are best measured relative to the size of the number, so divide the left side by $y = f(x)$ and multiply and divide the right side by $x$:

$$\frac{\delta y}{y} \approx \underbrace{\frac{x\,f'(x)}{f(x)}}_{\kappa}\cdot\frac{\delta x}{x}$$

In words: the relative error coming out is $\kappa$ times the relative error going in, where

$$\kappa = \left|\frac{x\,f'(x)}{f(x)}\right|$$

When $\kappa = 1$ the error passes through unchanged; when $\kappa = 1000$ it grows a thousandfold.

## Worked example 1: the exponential at x = 10
<!-- bite: 92d9e4c9-5d63-44a0-98b7-3d7e75a6d452 -->

Find the condition number of $f(x) = e^x$ at $x = 10$. If $x$ has a relative error of $10^{-6}$, what relative error does $e^x$ have?

What we know: $f(x) = e^x$, so $f'(x) = e^x$; $x = 10$; the input error is $\frac{\delta x}{x} = 10^{-6}$. What we want: $\kappa = ?$ and $\frac{\delta y}{y} = ?$

$$\begin{aligned}
\kappa &= \left|\frac{x\,f'(x)}{f(x)}\right| &&\text{the formula} \\
\kappa &= \left|\frac{x\,e^x}{e^x}\right| &&\text{put in } f \text{ and } f' \\
\kappa &= |x| &&\text{cancel } e^x \\
\kappa &= 10 &&\text{put in } x
\end{aligned}$$

$$\begin{aligned}
\frac{\delta y}{y} &= \kappa \cdot \frac{\delta x}{x} &&\text{the formula} \\
\frac{\delta y}{y} &= 10 \times 10^{-6} &&\text{put in the values} \\
\frac{\delta y}{y} &= 10^{-5} &&\text{multiply}
\end{aligned}$$

The condition number is **$10$**, so the error grows tenfold, to **$10^{-5}$**. For $e^x$ the condition number is $|x|$: harmless near $0$, bad for large $x$.

## Worked example 2: subtracting 1 from 1.001
<!-- bite: 66880264-f843-4d27-a093-ba8daa2a88d6 -->

Find the condition number of $f(x) = x - 1$ at $x = 1.001$, and the relative error in $f$ if $x$ has a relative error of $10^{-6}$.

What we know: $f(x) = x - 1$, so $f'(x) = 1$; $x = 1.001$; $\frac{\delta x}{x} = 10^{-6}$. What we want: $\kappa = ?$ and $\frac{\delta y}{y} = ?$

$$\begin{aligned}
\kappa &= \left|\frac{x\,f'(x)}{f(x)}\right| &&\text{the formula} \\
\kappa &= \left|\frac{x \times 1}{x - 1}\right| &&\text{put in } f \text{ and } f' \\
\kappa &= \frac{1.001}{1.001 - 1} &&\text{put in } x \\
\kappa &= \frac{1.001}{0.001} &&\text{subtract} \\
\kappa &= 1001 &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
\frac{\delta y}{y} &= \kappa \cdot \frac{\delta x}{x} &&\text{the formula} \\
\frac{\delta y}{y} &= 1001 \times 10^{-6} &&\text{put in the values} \\
\frac{\delta y}{y} &= 1.001 \times 10^{-3} &&\text{multiply}
\end{aligned}$$

The condition number is **$1001$**: the error grows a thousandfold, to about **$10^{-3}$**. This is catastrophic cancellation from part 1, now with a number on it. The closer $x$ is to $1$, the bigger $\kappa$ gets.

## Seeing worked examples 1 and 2
<!-- bite: 6903b0c0-e863-45c1-a1e5-6f71d5829d09 -->

![Bar chart of relative error on a log scale. The input error is 10⁻⁶. Through eˣ at x = 10, κ = 10, the output error is 10⁻⁵. Through x − 1 at x = 1.001, κ = 1001, the output error is 10⁻³](../../images/sweep-num-amplification.svg)

The same input error of $10^{-6}$ (blue) goes through both calculations. Each step up the scale is ten times bigger: $e^x$ lifts the error one step, to $10^{-5}$, and $x - 1$ lifts it three steps, to $10^{-3}$.

## Condition numbers worth knowing
<!-- bite: 7dd56166-9034-491c-85b7-8df90fa16fe3 -->

Working $\kappa = \left|\frac{x f'(x)}{f(x)}\right|$ out for the everyday operations gives this list:

| Operation | $\kappa$ | What it means |
| --------- | -------- | ------------- |
| $x \times c$, $x \div c$ | $1$ | always safe |
| $x + a$, with $x$ and $a$ the same sign | at most $1$ | safe |
| $x - a$, with $x$ close to $a$ | $\left\lvert\dfrac{x}{x - a}\right\rvert$, huge | cancellation |
| $\sqrt{x}$ | $\tfrac12$ | halves the error |
| $e^x$ | $\lvert x\rvert$ | bad for large $x$ |
| $\ln x$ | $\dfrac{1}{\lvert\ln x\rvert}$ | bad near $x = 1$ |

Multiplying and dividing never lose relative accuracy; subtracting can lose all of it. That one difference explains most of the rewrites in part 1: the aim was always to rewrite a subtraction away.

## Worked example 3: the logarithm near 1 and near 20
<!-- bite: 354248ba-d197-451d-844c-b027f5dda288 -->

Find the condition number of $\ln x$ at $x = 1.01$ and at $x = 20$. What does a $1\%$ error in $x$ become at each point?

What we know: $f(x) = \ln x$, so $f'(x) = \frac{1}{x}$; $\ln 1.01 = 0.00995$ and $\ln 20 = 2.996$; the input error is $1\% = 0.01$. What we want: $\kappa = ?$ at each point.

$$\begin{aligned}
\kappa &= \left|\frac{x\,f'(x)}{f(x)}\right| &&\text{the formula} \\
\kappa &= \left|\frac{x \cdot \frac{1}{x}}{\ln x}\right| &&\text{put in } f \text{ and } f' \\
\kappa &= \frac{1}{|\ln x|} &&\text{cancel } x
\end{aligned}$$

$$\begin{aligned}
\kappa &= \frac{1}{0.00995} &&\text{put in } \ln 1.01 \\
\kappa &= 100.5 &&\text{divide} \\
\frac{\delta y}{y} &= 100.5 \times 0.01 &&\kappa \text{ times the input error} \\
\frac{\delta y}{y} &= 1.005 &&\text{multiply}
\end{aligned}$$

$$\begin{aligned}
\kappa &= \frac{1}{2.996} &&\text{put in } \ln 20 \\
\kappa &= 0.334 &&\text{divide} \\
\frac{\delta y}{y} &= 0.334 \times 0.01 &&\kappa \text{ times the input error} \\
\frac{\delta y}{y} &= 0.00334 &&\text{multiply}
\end{aligned}$$

Near $1.01$, **$\kappa = 100.5$**: a $1\%$ input error becomes about $100\%$. Near $20$, **$\kappa = 0.334$**: the same $1\%$ shrinks to $0.33\%$. Same function, different points, very different behaviour.

## Seeing worked example 3
<!-- bite: f151ef42-bfe8-422f-89f8-306781179ad6 -->

![Two panels of ln x. Near x = 1.01, a 1% input band (blue) gives an output band (red) about 100% of ln x wide; κ = 100.5. Near x = 20, the same 1% input band gives an output band 0.33% wide; κ = 0.33](../../images/sweep-num-log-condition.svg)

The blue band is the $1\%$ wobble in $x$; the shaded band is the wobble it causes in $\ln x$. Near $x = 1.01$ the curve crosses zero, so $\ln x$ is tiny and the wobble is as big as the value itself. Near $x = 20$ the curve is flat and $\ln x$ is about 3, so the same wobble is a small fraction of it.

## Forward and backward error
<!-- bite: f459e1a6-887d-424b-b972-a9553bbe1989 -->

You want to know how far your answer is from the true answer: that is the forward error. But you can't measure it, because you don't know the true answer.

So turn the question round: for what input would your answer be exactly right? How far that input is from the real one is the backward error, and it is usually small and easy to bound. The condition number links the two:

$$\text{forward error} \lesssim \kappa \times \text{backward error}$$

An algorithm is backward stable when its backward error is always about $\epsilon$: it gives the exact answer to a problem a rounding away from yours. That is the best any algorithm can promise, and it is what good libraries such as LAPACK promise.

This splits the blame. The backward error belongs to the algorithm; $\kappa$ belongs to the problem. If the answer is bad but the algorithm is backward stable, the problem is ill-conditioned, and no better algorithm will help. Gaussian elimination with row swaps (partial pivoting) is backward stable in practice; without the swaps it isn't, and that is the reason for pivoting. → [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|Linear Systems]]

## Worked example 4: how far off is ln 1.01
<!-- bite: 68ca2030-beb2-451c-9518-b7f4e177a07c -->

A computer works out $\ln 1.01$. Its answer is the exact logarithm of an input within $\frac{\epsilon}{2} = 1.11 \times 10^{-16}$ of $1.01$, relatively. Bound the forward error. Then suppose $x$ was measured as $1.010$, good to $\pm 0.0005$: how big is the error that comes from the data?

What we know: $\kappa = 100.5$ (worked example 3); backward error $= 1.11 \times 10^{-16}$; data error $= \frac{0.0005}{1.010}$. What we want: the forward error bound $= ?$ and the error from the data $= ?$

$$\begin{aligned}
\text{forward} &\lesssim \kappa \times \text{backward} &&\text{the formula} \\
\text{forward} &\lesssim 100.5 \times 1.11 \times 10^{-16} &&\text{put in the values} \\
\text{forward} &\lesssim 1.12 \times 10^{-14} &&\text{multiply}
\end{aligned}$$

$$\begin{aligned}
\text{data error} &= \frac{0.0005}{1.010} &&\text{relative error of the measurement} \\
\text{data error} &= 4.95 \times 10^{-4} &&\text{divide} \\
\text{answer error} &= \kappa \times \text{data error} &&\text{the formula} \\
\text{answer error} &= 100.5 \times 4.95 \times 10^{-4} &&\text{put in the values} \\
\text{answer error} &= 0.0497 &&\text{multiply}
\end{aligned}$$

The arithmetic adds at most **$1.12 \times 10^{-14}$**; the measurement adds about **$5\%$**. Making the arithmetic more accurate would be wasted effort: the error is in the data, not the computer.

## Seeing worked example 4
<!-- bite: ece4fdc1-d8b9-4b99-abb1-364df761e8cf -->

![Inputs box with x = 1.01 and a nearby x̂ (backward error); answers box with the true ln x and the computed ŷ = ln x̂ (forward error). forward ≲ κ × backward = 100.5 × 1.1 × 10⁻¹⁶ ≈ 1.1 × 10⁻¹⁴. A measurement of 1.010 ± 0.0005 becomes 5% in the answer](../../images/sweep-num-forward-backward.svg)

On the left, the backward error is the short step from $x$ to the nearby $\hat{x}$ whose exact logarithm the computer returned. On the right, the forward error is the gap between the true $\ln x$ and the computed $\hat{y}$; $\kappa = 100.5$ stretches the first into the second. The red line shows the measurement error, many times bigger than both.

## Special values
<!-- bite: d08d78f0-a47e-4c84-8674-20cd10d3306c -->

What does a computer give for $1/0$ or $0/0$? Not an error, but a special value.

- **Infinity** comes from overflow or from dividing a non-zero number by zero. It often does the right thing: $1/\infty = 0$.
- **NaN** comes from sums with no answer: $0/0$, $\infty - \infty$, $0 \times \infty$, $\sqrt{-1}$, $\ln(-1)$. Any sum with a NaN in it gives NaN, so one NaN spreads through everything after it. That is useful: you find out something went wrong.
- **NaN is not equal to anything, even itself**, so `x != x` is true exactly when `x` is NaN. Use `math.isnan(x)` to say it plainly.
- **Denormals** are the tiny numbers just above zero, below about $2.2 \times 10^{-308}$. Some processors handle them 10 to 100 times more slowly, so audio and signal-processing code often rounds them to zero.

To find where a NaN starts, make the computer stop at the first bad operation: `np.seterr(all='raise')` in NumPy, `feenableexcept` in C. Otherwise you find it a thousand operations later, with no clue where it came from.

## Habits for floating-point code
<!-- bite: 0f4957e4-90ea-4693-b59b-9b305f66be7f -->

1. **Use `double` unless you have a reason not to.** A `float` keeps about 7 digits, which sounds enough and isn't once errors build up. Choose `float` on purpose: to save memory, or in machine learning, where the data is noisy anyway.
2. **Add `float` data into a `double` total.** It costs nothing and removes most of the summation error.
3. **Use the library's careful functions:** `expm1`, `log1p`, `hypot` and `fma` exist because the plain versions lose digits.
4. **Scale the problem.** Numbers ranging from $10^{-9}$ to $10^{12}$ in one system make it ill-conditioned from the start. Measure in units that keep the numbers near 1, as in [[control-theory/56-state-space-1|state-space scaling]].
5. **Test with `-ffast-math` off.** That compiler option lets the compiler reorder sums and assume there are no NaNs, which can silently break careful code. If results change when you switch it on, one version is wrong.
6. **Check convergence by experiment.** Halve the step size and confirm the error falls the way the theory says. It is the cheapest correctness test in numerical work.

## Common pitfalls with error propagation
<!-- bite: 3a3af603-1318-476a-b199-094f16d8d8e4 -->

1. **Blaming the algorithm for an ill-conditioned problem.** If $\kappa$ is large, a backward-stable method still gives a poor answer. Rewrite the problem, or get better data.
2. **Taking $\kappa$ as one number for a function.** It depends on the point: $\ln x$ has $\kappa = 100.5$ at $1.01$ and $0.334$ at $20$.
3. **Dropping the absolute value.** For $e^x$ at $x = -20$, $\frac{x f'(x)}{f(x)} = -20$; the condition number is $20$.
4. **Chasing more digits than the data has.** If the input is measured to 3 figures, the arithmetic error of a backward-stable method is already far smaller than the data error.
5. **Testing for NaN with `x == float('nan')`.** It is always false. Use `math.isnan(x)` or `x != x`.

## Check your understanding
<!-- bite: 10683554-e518-4776-a118-bec23ec78d76 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9c8087b1" -->
   What is the condition number of $f(x) = 3x$ at any $x \neq 0$?

   - [ ] $3$
   - [x] $1$
   - [ ] $\tfrac13$
   - [ ] It depends on $x$

   <details><summary>Answer</summary>

   $1$. $\kappa = \left|\frac{x \cdot 3}{3x}\right| = 1$. Multiplying by a constant never changes the relative error.

   </details>

2. <!-- q: mcq id="2c2ab207" -->
   Which calculation is ill-conditioned at the point given?

   - [ ] $\sqrt{x}$ at $x = 5$
   - [ ] $5x$ at $x = 5$
   - [x] $x - 5$ at $x = 5.01$
   - [ ] $x + 5$ at $x = 5$

   <details><summary>Answer</summary>

   $x - 5$ at $x = 5.01$: $\kappa = \frac{5.01}{0.01} = 501$. The others have $\kappa = \tfrac12$, $1$ and $\tfrac12$.

   </details>

3. <!-- q: open id="97c1823d" -->
   Your input data is measured to 3 significant figures and your algorithm is backward stable. Explain why switching to higher-precision arithmetic won't make the answer noticeably better.

   <details><summary>Answer</summary>

   The answer's error is about $\kappa$ times the input error. A backward-stable method adds an input error of only about $10^{-16}$, while the measurement already carries about $10^{-3}$. More precise arithmetic shrinks the $10^{-16}$ part, which was never the problem.

   </details>

## Check your understanding: worked problems
<!-- bite: ad455e2e-b6ec-4027-b5e4-1aa18d0e9027 -->

1. <!-- q: exact id="9b2d44db" answer="1001" tolerance="0.5" -->
   Find the condition number $\kappa = \left|\frac{x f'(x)}{f(x)}\right|$ of $f(x) = x - 2$ at $x = 2.002$.

   <details><summary>Answer</summary>

   What we know: $f'(x) = 1$.

   $$\begin{aligned}
   \kappa &= \left|\frac{x \times 1}{x - 2}\right| &&\text{put in } f \text{ and } f' \\
   \kappa &= \frac{2.002}{2.002 - 2} &&\text{put in } x \\
   \kappa &= \frac{2.002}{0.002} &&\text{subtract} \\
   \kappa &= 1001 &&\text{divide}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="763166b2" answer="2" tolerance="0.001" -->
   $x = -20$ carries a relative error of $10^{-8}$. Using $\kappa = \left|\frac{x f'(x)}{f(x)}\right|$, find the relative error in $e^x$. Give it in units of $10^{-7}$.

   <details><summary>Answer</summary>

   What we know: $f(x) = e^x$ and $f'(x) = e^x$.

   $$\begin{aligned}
   \kappa &= \left|\frac{x\,e^x}{e^x}\right| &&\text{put in } f \text{ and } f' \\
   \kappa &= |x| &&\text{cancel } e^x \\
   \kappa &= 20 &&\text{put in } x = -20 \\
   \frac{\delta y}{y} &= \kappa \cdot \frac{\delta x}{x} &&\text{the formula} \\
   \frac{\delta y}{y} &= 20 \times 10^{-8} &&\text{put in the values} \\
   \frac{\delta y}{y} &= 2 \times 10^{-7} &&\text{multiply}
   \end{aligned}$$

   So the answer is $2$.

   </details>

3. <!-- q: exact id="dd2e7a78" answer="5.5" tolerance="0.01" -->
   A backward-stable method has backward error $1.1 \times 10^{-16}$ on a problem with condition number $\kappa = 50$. Bound the forward error using forward $\lesssim \kappa \times$ backward. Give it in units of $10^{-15}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{forward} &\lesssim \kappa \times \text{backward} &&\text{the formula} \\
   \text{forward} &\lesssim 50 \times 1.1 \times 10^{-16} &&\text{put in the values} \\
   \text{forward} &\lesssim 55 \times 10^{-16} &&\text{multiply} \\
   \text{forward} &\lesssim 5.5 \times 10^{-15} &&\text{move the point}
   \end{aligned}$$

   So the answer is $5.5$.

   </details>

## Before moving on
<!-- bite: edec094c-52c3-4d47-9f28-7caf61edc42f -->

You can work out a condition number and use it to predict the error in an answer, split the blame between the algorithm (backward error) and the problem ($\kappa$), and trace a NaN to where it started. These are the tools for judging any method in this subject, starting with the first problem they are aimed at.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|04 — Root Finding 1: Bisection and Newton's Method]]: solving $f(x) = 0$ when no formula gives the answer.

---

## Related
<!-- bite: 19fda7e1-9c14-40e4-bb87-d3bf6c804dc6 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|Why Numerical Methods 2]]: conditioning and stability for whole problems
- [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|Linear Systems]]: the condition number of a matrix, where conditioning matters most
- [[computer-architecture/02-data-representation|Data Representation]]: how infinity, NaN and denormals are stored
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 965f669e-c7e4-446c-8ade-0dce277e22d4 -->

**Level:** Intermediate. **Covers:** the condition number of a function, forward and backward error, backward stability, special values and habits for floating-point code. Part 2 of 2 on floating point and error. **Sources:** Higham, *Accuracy and Stability of Numerical Algorithms*; Trefethen and Bau, *Numerical Linear Algebra*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
