---
id: 228ea4c4-5a73-4a67-8143-80148969a5c5
---

# Why Numerical Methods 1: Two Kinds of Error

**A numerical method is a step-by-step recipe that works out an approximate number for a problem with no exact formula, together with an estimate of how far that number can be from the true answer.**

## Before you start
<!-- bite: 5616517d-335e-4c9c-b49f-8d339daff491 -->

You should be able to differentiate simple functions such as $\sin x$ and $x^2$, and read a Taylor series like $f(x + h) = f(x) + hf'(x) + \tfrac{h^2}{2}f''(x) + \dots$. A calculator or a few lines of Python will help you check the numbers.

After this lesson you will be able to:

1. tell truncation error from rounding error, and say which one grows as a step size shrinks;
2. work out a forward-difference slope and predict its error;
3. find the step size that makes a numerical derivative as accurate as it can be.

## What numerical methods are
<!-- bite: aca4782d-999e-4e68-9829-d95070455360 -->

In school you solved $ax^2 + bx + c = 0$ with a formula. But what happens when there is no formula?

That is the usual case. No formula gives the roots of a general polynomial of degree 5 or more; that is a proved theorem (Abel–Ruffini). Other problems are the same:

- $x = \cos x$ has a solution, but no formula gives it.
- $\int_0^1 e^{-x^2}\,dx$ has a value, but $e^{-x^2}$ has no antiderivative made of ordinary functions.
- 10,000 linear equations have an exact method (Cramer's rule) that would outlast the universe.

So we approximate, and the skill is knowing how wrong the answer is.

## Think of it like this
<!-- bite: a2bdb7d6-286e-4b0c-b5d7-5a57ba46989e -->

Imagine you want the steepness of a hill at one spot, and all you have is a measuring stick that reads heights. You stand at your spot, take one step forward, read both heights, and divide the rise by the length of your step.

Take a long step and you miss the bends in the hill between your feet, so the answer is off. Take a tiny step and the two heights are so close that your stick can't read the difference, so the answer is off again. The best answer comes from a step that is neither too long nor too short.

Those are the two errors in this lesson: the long-step error is truncation error, and the stick's limit is rounding error. Where the picture stops working: a computer's "stick" reads about 16 digits, so the steps where rounding bites are far smaller than any footstep.

## Where numerical methods are used
<!-- bite: 1f7de6d2-4a0c-4be2-adbd-83b5eb041f1d -->

Numerical methods sit underneath work you'll meet in other subjects. Each of these needs a number that no formula gives exactly:

| Where | What it needs from this subject |
|---|---|
| [[continuum-mechanics/19-computational-methods-and-fem\|Finite element analysis]] | numerical integration, linear solvers, stability |
| [[control-theory/82-digital-control-1\|Digital control]] | turning continuous equations into steps |
| [[robotics/08-inverse-kinematics\|Inverse kinematics]] | Newton's method |
| [[robotics/14-state-estimation-and-filtering\|Kalman filters]] | conditioning, numerical stability |
| [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization\|Optimisation in machine learning]] | gradient descent, conditioning |

## Terms used in this lesson
<!-- bite: b60f2774-9765-487d-bc7c-5414446cf618 -->

1. **Forward difference**: This is the slope worked out from two nearby points, $\frac{f(x+h) - f(x)}{h}$, where $h$ is the **step**.
2. **Truncation error**: This is the error that comes from the method itself, because it replaces an exact process (such as a limit) with a finite one. It shrinks as the step gets smaller.
3. **Rounding error**: This is the error that comes from the computer storing each number to a fixed number of digits. It grows when you subtract two nearly equal numbers.
4. **Machine epsilon**: This is written $\epsilon$. It is the gap between 1 and the next number a computer can store, $2^{-52} \approx 2.22 \times 10^{-16}$ for an ordinary `double`, so stored numbers carry about 16 digits.

## Truncation error
<!-- bite: ad43ab7a-e2a9-46cb-9202-fd7a20531c7b -->

How do you find a slope when you can't differentiate? You use the definition of the derivative, but stop before the limit:

$$f'(x) \approx \frac{f(x+h) - f(x)}{h}$$

The true derivative is what this gives as $h \to 0$; with a finite $h$ you get the slope of a chord instead of the tangent. Taylor's series says by how much:

$$\frac{f(x+h)-f(x)}{h} = f'(x) + \frac{h}{2}f''(\xi) \quad \text{for some } \xi \text{ between } x \text{ and } x + h$$

In words: the forward difference is off by about $\tfrac{h}{2}$ times the second derivative, so halving $h$ halves the truncation error. "Seeing worked examples 1 and 2" draws this chord and tangent.

## Worked example 1: the slope with a step of 0.5
<!-- bite: fe3fb4d9-bb6d-4f5a-b252-8798c6a7a2f0 -->

Estimate the slope of $f(x) = \sin x$ at $x = 1$ with $h = 0.5$, and find its error.

What we know: $x = 1$, $h = 0.5$, $\sin 1.5 = 0.9974950$, $\sin 1 = 0.8414710$, and the true slope $f'(1) = \cos 1 = 0.5403023$. What we want: $D = ?$ and the error $e = ?$

$$\begin{aligned}
D &= \frac{f(x+h) - f(x)}{h} &&\text{the formula} \\
D &= \frac{\sin(1 + 0.5) - \sin 1}{0.5} &&\text{put in } f,\ x \text{ and } h \\
D &= \frac{\sin 1.5 - \sin 1}{0.5} &&\text{add} \\
D &= \frac{0.9974950 - 0.8414710}{0.5} &&\text{put in the sine values} \\
D &= \frac{0.1560240}{0.5} &&\text{subtract} \\
D &= 0.3120480 &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
e &= f'(x) - D &&\text{the formula} \\
e &= 0.5403023 - 0.3120480 &&\text{put in the values} \\
e &= 0.2282543 &&\text{subtract}
\end{aligned}$$

The estimate is **$D = 0.3120480$**, short of the true slope by **$0.2282543$**.

## Worked example 2: predicting the error
<!-- bite: 7662a198-6f92-41d0-9a71-8f50e4074116 -->

Use the truncation formula to predict the error of worked example 1 before measuring it.

What we know: $h = 0.5$, and $f''(x) = -\sin x$, so $|f''(1)| = \sin 1 = 0.8414710$. What we want: $e = ?$

$$\begin{aligned}
e &\approx \frac{h}{2}\,|f''(x)| &&\text{the formula} \\
e &\approx \frac{0.5}{2} \times 0.8414710 &&\text{put in the values} \\
e &\approx 0.25 \times 0.8414710 &&\text{divide} \\
e &\approx 0.2103678 &&\text{multiply}
\end{aligned}$$

The prediction, **$0.2103678$**, is close to the measured $0.2282543$. It is a little low because the exact formula uses $f''(\xi)$ at a point between 1 and 1.5, where $\sin x$ is larger than $\sin 1$.

## Seeing worked examples 1 and 2
<!-- bite: b1954693-2e85-4f66-b24f-0e887e52fab2 -->

![The curve y = sin x near x = 1, with the tangent at x = 1 of slope 0.540 and the chord from (1, 0.841) to (1.5, 0.997) of slope 0.312; the gap between the two slopes, 0.228, is the truncation error](../../images/sweep-num-secant-tangent.svg)

The green tangent has the true slope, $0.540$. The forward difference measures the orange chord instead, slope $0.312$. The gap between them, $0.228$, is the truncation error that worked example 1 measured and worked example 2 predicted. The curve bends away between $x = 1$ and $x = 1.5$, and the chord can't see the bend.

## Worked example 3: a smaller step
<!-- bite: 385105d2-02dc-4b6f-a560-0154a6a41096 -->

Repeat worked example 1 with $h = 0.1$.

What we know: $\sin 1.1 = 0.8912074$, $\sin 1 = 0.8414710$, $\cos 1 = 0.5403023$. What we want: $D = ?$ and $e = ?$

$$\begin{aligned}
D &= \frac{f(x+h) - f(x)}{h} &&\text{the formula} \\
D &= \frac{\sin(1 + 0.1) - \sin 1}{0.1} &&\text{put in } f,\ x \text{ and } h \\
D &= \frac{\sin 1.1 - \sin 1}{0.1} &&\text{add} \\
D &= \frac{0.8912074 - 0.8414710}{0.1} &&\text{put in the sine values} \\
D &= \frac{0.0497364}{0.1} &&\text{subtract} \\
D &= 0.4973640 &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
e &= f'(x) - D &&\text{the formula} \\
e &= 0.5403023 - 0.4973640 &&\text{put in the values} \\
e &= 0.0429383 &&\text{subtract}
\end{aligned}$$

The error is **$0.0429383$**. The step is 5 times smaller, and the error is about 5 times smaller too, as the $\tfrac{h}{2}$ in the formula says.

## Seeing worked example 3
<!-- bite: e7e054c8-a027-4099-b7c0-345a41e54863 -->

![The curve y = sin x near x = 1, with the tangent at x = 1 of slope 0.540 and the chord from (1, 0.841) to (1.1, 0.891) of slope 0.497; the gap, 0.043, is much smaller than with h = 0.5](../../images/sweep-num-secant-tangent-h01.svg)

With $h = 0.1$ the chord's far end, $(1.1, 0.891)$, sits much closer to $x = 1$, so the curve has less room to bend away. The orange chord now nearly lies on the green tangent: slope $0.497$ against $0.540$, a gap of $0.043$.

## Rounding error
<!-- bite: 858bf4ee-52c4-4195-bdc5-dc5dae765371 -->

So smaller $h$ is always better? Not on a computer. Each stored number carries a relative error of up to about $\epsilon \approx 10^{-16}$ ([[computer-architecture/02-data-representation|how computers store numbers]]).

In the forward difference, $f(x+h)$ and $f(x)$ are nearly equal when $h$ is small. Subtracting them cancels the matching leading digits and leaves mostly the rounding errors behind; this is called **catastrophic cancellation**. Then dividing by the tiny $h$ magnifies what's left.

The rounding error in the slope is about $\dfrac{\epsilon\,|f(x)|}{h}$. In words: it grows as $h$ shrinks, the opposite of truncation error.

## Worked example 4: a step too small to see
<!-- bite: 0851c100-e5b7-4aba-bdf4-983ad4eb9cbc -->

Repeat worked example 1 with $h = 10^{-16}$.

What we know: the next number a computer can store after 1 is $1 + \epsilon = 1 + 2.22 \times 10^{-16}$, and a sum is rounded to the nearest number it can store. Halfway between 1 and $1 + \epsilon$ is $1 + 1.11 \times 10^{-16}$. What we want: $D = ?$

$h = 10^{-16}$ is less than $1.11 \times 10^{-16}$, so $1 + h$ rounds down to exactly $1$.

$$\begin{aligned}
D &= \frac{\sin(1 + h) - \sin 1}{h} &&\text{the formula} \\
D &= \frac{\sin(1 + 10^{-16}) - \sin 1}{10^{-16}} &&\text{put in } h \\
D &= \frac{\sin 1 - \sin 1}{10^{-16}} &&1 + 10^{-16} \text{ rounds to } 1 \\
D &= \frac{0}{10^{-16}} &&\text{subtract} \\
D &= 0 &&\text{divide}
\end{aligned}$$

The computer says the slope is **$0$**, so the error is $0.5403023 - 0 = 0.5403023$: the whole answer.

## Seeing worked example 4: the two errors meet
<!-- bite: 9ab687af-c03f-4ce6-b078-51cbbbfc9907 -->

![Measured error of the forward-difference slope of sin x at x = 1 for h from 10⁻¹ to 10⁻¹⁶ on log scales: it falls along the truncation line to 3 × 10⁻⁹ at h = 10⁻⁸, then climbs along the rounding line; at 10⁻¹⁶ the slope comes out 0](../../images/sweep-num-derivative-u.svg)

This is the error of the same slope measured for every $h$ from $10^{-1}$ to $10^{-16}$. As $h$ shrinks, the error first falls along the truncation line. Past $h = 10^{-8}$ (best error $3 \times 10^{-9}$) it climbs along the rounding line. The last point on the right is worked example 4, where the slope came out $0$.

So you cannot make the error as small as you like by shrinking $h$. Below a certain step, the answer gets worse.

## Worked example 5: the best step size
<!-- bite: fe0941f5-dde8-40ec-86a6-c05da49b5d11 -->

Find the step $h^*$ that makes the total error bound smallest for the slope of $\sin x$ at $x = 1$, and the bound at that step.

What we know: the bound adds the truncation part and the rounding part, $E(h) = \frac{M}{2}h + \frac{\epsilon|f|}{h}$, with $M = |f''(1)| = |-\sin 1| = 0.8414710$, $|f| = |\sin 1| = 0.8414710$ and $\epsilon = 2.22 \times 10^{-16}$. What we want: $h^* = ?$, the $h$ where the slope $E'(h)$ is zero, and $E(h^*) = ?$

First, rearrange for $h^*$:

$$\begin{aligned}
E(h) &= \tfrac{M}{2}h + \tfrac{\epsilon|f|}{h} &&\text{the formula} \\
E(h) &= \tfrac{M}{2}h + \epsilon|f|\,h^{-1} &&\text{write } \tfrac{1}{h} \text{ as } h^{-1} \\
E'(h) &= \tfrac{M}{2} + \tfrac{d}{dh}\big(\epsilon|f|\,h^{-1}\big) &&\text{differentiate the first term} \\
E'(h) &= \tfrac{M}{2} - \epsilon|f|\,h^{-2} &&\text{differentiate the second term} \\
0 &= \tfrac{M}{2} - \epsilon|f|\,h^{-2} &&\text{the slope is zero at the lowest point} \\
0 &= \tfrac{M}{2} - \tfrac{\epsilon|f|}{h^2} &&\text{write } h^{-2} \text{ as } \tfrac{1}{h^2} \\
\tfrac{\epsilon|f|}{h^2} &= \tfrac{M}{2} &&\text{add } \tfrac{\epsilon|f|}{h^2} \text{ to both sides} \\
\epsilon|f| &= \tfrac{M}{2}h^2 &&\text{multiply both sides by } h^2 \\
2\epsilon|f| &= Mh^2 &&\text{multiply both sides by } 2 \\
\tfrac{2\epsilon|f|}{M} &= h^2 &&\text{divide both sides by } M \\
h^* &= \sqrt{\tfrac{2\epsilon|f|}{M}} &&\text{square root of both sides } (h > 0)
\end{aligned}$$

Then put in the values:

$$\begin{aligned}
h^* &= \sqrt{\tfrac{2\epsilon|f|}{M}} &&\text{the formula} \\
h^* &= \sqrt{\tfrac{2 \times 2.22 \times 10^{-16} \times 0.8414710}{0.8414710}} &&\text{put in the values} \\
h^* &= \sqrt{2 \times 2.22 \times 10^{-16} \times 1} &&\text{divide: } 0.8414710 \div 0.8414710 = 1 \\
h^* &= \sqrt{4.44 \times 10^{-16}} &&\text{multiply} \\
h^* &= 2.107 \times 10^{-8} &&\text{square root}
\end{aligned}$$

Last, the bound at that step:

$$\begin{aligned}
E(h^*) &= \tfrac{M}{2}h^* + \tfrac{\epsilon|f|}{h^*} &&\text{the formula} \\
E(h^*) &= \tfrac{0.8414710}{2}(2.107 \times 10^{-8}) + \tfrac{2.22 \times 10^{-16} \times 0.8414710}{2.107 \times 10^{-8}} &&\text{put in the values} \\
E(h^*) &= 0.4207355 \times 2.107 \times 10^{-8} + \tfrac{2.22 \times 10^{-16} \times 0.8414710}{2.107 \times 10^{-8}} &&\text{divide by 2} \\
E(h^*) &= 8.865 \times 10^{-9} + \tfrac{2.22 \times 10^{-16} \times 0.8414710}{2.107 \times 10^{-8}} &&\text{multiply} \\
E(h^*) &= 8.865 \times 10^{-9} + \tfrac{1.868 \times 10^{-16}}{2.107 \times 10^{-8}} &&\text{multiply} \\
E(h^*) &= 8.865 \times 10^{-9} + 8.866 \times 10^{-9} &&\text{divide} \\
E(h^*) &= 1.773 \times 10^{-8} &&\text{add}
\end{aligned}$$

The best step is **$h^* = 2.107 \times 10^{-8}$**, about $10^{-8}$, where the measured error was smallest, and the smallest bound is **$1.773 \times 10^{-8}$**. The two parts of the bound come out equal at the best step, which is a quick check on the working.

## Seeing worked example 5
<!-- bite: 9296bc37-ae85-4b3f-bc7a-c726327a6c79 -->

![The error bound for the slope of sin x at x = 1 on log scales: the falling truncation line (M/2)h and the rising rounding line ε|f|/h add up to a V whose lowest point is at h = 2.1 × 10⁻⁸, bound 1.8 × 10⁻⁸](../../images/sweep-num-error-bound.svg)

The orange line is the truncation part, falling as $h$ shrinks; the purple line is the rounding part, rising. Their sum, in blue, is a V. Its lowest point is the $h^* = 2.1 \times 10^{-8}$ and bound $1.8 \times 10^{-8}$ that worked example 5 found, where the two lines cross. The measured error in "Seeing worked example 4" dipped below this bound, because a bound is the worst case.

## Common pitfalls with step sizes
<!-- bite: 6458fc79-94b3-4207-b2a7-a673f51e0cd6 -->

1. **Shrinking $h$ to "make it more accurate".** Below about $10^{-8}$ for a forward difference, rounding error wins and the answer gets worse.
2. **Mixing up the two errors.** Truncation error comes from the method and falls with $h$; rounding error comes from the computer and rises as $h$ falls.
3. **Trusting a bound as the actual error.** A bound is the worst case. The real error is often smaller, so a bound tells you the limit, not the value.
4. **Forgetting the absolute value.** $f''(1) = -\sin 1$ is negative; the error formula uses $|f''|$, so the predicted error is positive.

## Check your understanding
<!-- bite: 62ee456e-2592-4c8f-b987-c8b5a5c4dd0f -->

Try each one before you open the answer.

1. <!-- q: mcq id="a3f1c7e2" -->
   In the forward difference $\dfrac{f(x+h) - f(x)}{h}$ worked out on a computer, which error grows as $h$ gets smaller?

   - [ ] Truncation error
   - [x] Rounding error
   - [ ] Both errors
   - [ ] Neither error

   <details><summary>Answer</summary>

   Rounding error. $f(x+h)$ and $f(x)$ get closer, so subtracting them cancels the good digits, and dividing by the tiny $h$ magnifies what's left. Truncation error shrinks with $h$.

   </details>

2. <!-- q: mcq id="4e7b9d21" -->
   Replacing the limit in $f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}$ with a fixed step $h = 0.01$ causes which error?

   - [x] Truncation error
   - [ ] Rounding error
   - [ ] Conditioning error
   - [ ] No error

   <details><summary>Answer</summary>

   Truncation error: the method stops a limit at a finite step. It would be there even on a computer with unlimited digits.

   </details>

3. <!-- q: open id="7f25e1b8" -->
   Explain why shrinking $h$ below about $10^{-8}$ makes a forward-difference derivative less accurate, not more.

   <details><summary>Answer</summary>

   Truncation error falls as $h$ shrinks, but rounding error grows like $\epsilon|f|/h$. Below about $10^{-8}$ the rounding part is the bigger one, so the total error rises. At very small $h$, $x + h$ rounds to $x$ and the slope comes out as $0$.

   </details>

## Check your understanding: worked problems
<!-- bite: 1e679317-2df8-4a4d-a813-ace161adf79f -->

1. <!-- q: exact id="1d8f4a26" answer="0.1" tolerance="0.001" -->
   Use the forward difference with $h = 0.1$ to estimate the slope of $f(x) = x^2$ at $x = 3$. The true slope is 6. What is the error (estimate minus true)?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   D &= \frac{f(x+h) - f(x)}{h} &&\text{the formula} \\
   D &= \frac{3.1^2 - 3^2}{0.1} &&\text{put in } f,\ x \text{ and } h \\
   D &= \frac{9.61 - 3^2}{0.1} &&\text{square } 3.1 \\
   D &= \frac{9.61 - 9}{0.1} &&\text{square } 3 \\
   D &= \frac{0.61}{0.1} &&\text{subtract} \\
   D &= 6.1 &&\text{divide}
   \end{aligned}$$

   $$\begin{aligned}
   e &= D - f'(x) &&\text{estimate minus true} \\
   e &= 6.1 - 6 &&\text{put in the values} \\
   e &= 0.1 &&\text{subtract}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="8c2f5a07" answer="0.15" tolerance="0.001" -->
   Predict the truncation error of the forward difference for $f(x) = e^x$ at $x = 0$ with $h = 0.3$, using $e \approx \frac{h}{2}|f''(x)|$.

   <details><summary>Answer</summary>

   What we know: $f''(x) = e^x$, so $|f''(0)| = e^0 = 1$, and $h = 0.3$.

   $$\begin{aligned}
   e &\approx \frac{h}{2}|f''(x)| &&\text{the formula} \\
   e &\approx \frac{0.3}{2} \times 1 &&\text{put in the values} \\
   e &\approx 0.15 \times 1 &&\text{divide} \\
   e &\approx 0.15 &&\text{multiply}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="62c9b7e4" answer="1.4832" sigfigs="2" -->
   The error bound of a forward difference is $E(h) = \dfrac{M}{2}h + \dfrac{\epsilon|f|}{h}$ with $M = 4$, $|f| = 2$ and $\epsilon = 2.2 \times 10^{-16}$. The best step is $h^* = \sqrt{2\epsilon|f|/M}$. Give $h^*$ in units of $10^{-8}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   h^* &= \sqrt{\tfrac{2\epsilon|f|}{M}} &&\text{the formula} \\
   h^* &= \sqrt{\tfrac{2 \times 2.2 \times 10^{-16} \times 2}{4}} &&\text{put in the values} \\
   h^* &= \sqrt{\tfrac{4.4 \times 10^{-16} \times 2}{4}} &&\text{multiply} \\
   h^* &= \sqrt{\tfrac{8.8 \times 10^{-16}}{4}} &&\text{multiply} \\
   h^* &= \sqrt{2.2 \times 10^{-16}} &&\text{divide} \\
   h^* &= 1.48 \times 10^{-8} &&\text{square root}
   \end{aligned}$$

   So the answer is $1.48$.

   </details>

## Before moving on
<!-- bite: e15896b1-dbc1-4959-93d1-81a0bd76f719 -->

You can tell truncation error from rounding error, work out a forward-difference slope and its error, and find the best step size. Both errors come from the method or the computer. Some errors come from the problem itself, and you need to recognise those before trusting any method.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|02 — Why Numerical Methods 2: Conditioning, Stability and Order]]: problems that magnify small changes, and how fast a method's error shrinks.

## Related
<!-- bite: 6ceb0987-b005-4a67-ae8d-3f4733497512 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating Point and Error]]: the rounding error in detail
- [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|Linear Systems]]: the condition number of a matrix
- [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]: these ideas at work in engineering
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 1444f012-39d1-4f8c-9079-4e30ba4e14e1 -->

**Level:** Intermediate. **Covers:** truncation and rounding error, a forward-difference slope and its error, and the best step size. Part 1 of 2 on why numerical methods are needed. **Sources:** Trefethen and Bau, *Numerical Linear Algebra*; Higham, *Accuracy and Stability of Numerical Algorithms*; Wilkinson's 1959 paper on the polynomial named after him. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
