---
id: acada27c-0ab5-4727-89af-53746bf61526
---

# Why Numerical Methods 2: Conditioning, Stability and Order

**Conditioning measures how much a problem magnifies a small change in its input, stability says whether a method adds error beyond that, and order says how fast a method's error shrinks.**

## Before you start
<!-- bite: 6a1eb5c6-a318-4684-b262-530c7a302042 -->

You should have read [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|01 — Why Numerical Methods 1: Two Kinds of Error]], which covered truncation and rounding error, a forward-difference slope and its error, and the best step size. This lesson carries straight on from it.

After this lesson you will be able to:

1. explain the difference between a badly conditioned problem and an unstable method;
2. measure how far a small change in input moves an answer;
3. read a method's order of convergence from three errors in a row;
4. read a method's order of accuracy from its errors at two step sizes.

## What conditioning, stability and order are
<!-- bite: 0696f645-351b-4930-a6c9-a4bdd70861fb -->

[[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|Part 1]] found two errors that come from the method and from the computer. But can an answer go wrong even when the method is good and the computer is careful?

Yes: some problems magnify any small change in their input, however you solve them. This part separates three ideas. **Conditioning** is about the problem, **stability** is about the method, and **order** is about how fast a method's error shrinks as you do more work.

## Terms used in this part
<!-- bite: f7651f70-2bfb-4c47-af95-1fc6815c8069 -->

1. **Condition number**: This is written $\kappa$ (kappa). It measures how many times a problem magnifies a small change in its input. Small $\kappa$ is **well-conditioned**; large $\kappa$ is **ill-conditioned**.
2. **Stable method**: This is a method that adds no more error than the problem's own conditioning forces on it.
3. **Order of convergence**: This is the number $p$ that says how fast a repeating method's error falls from one step to the next.
4. **Order of accuracy**: This is the number $p$ that says how fast a method's error falls as its step size $h$ shrinks. Error $= O(h^p)$, read "of order $h$ to the $p$", means the error is roughly a constant times $h^p$.

## Conditioning
<!-- bite: 159db064-059e-4894-a7d5-1ca47e8ebe2d -->

How much does the answer move when the input moves a little? That is **conditioning**, and it belongs to the problem, not the method:

$$\kappa = \frac{\text{relative change in the answer}}{\text{relative change in the input}}$$

In words: $\kappa$ is how many times the problem magnifies a small error in its input. A rough rule: $\kappa = 10^k$ costs you about $k$ of your 16 digits.

Conditioning numbers you'll meet later in this subject:

- **A matrix**: $\kappa(A) = \|A\|\,\|A^{-1}\|$, in [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|07 — Linear Systems]].
- **A root**: ill-conditioned near a repeated root, where the curve is flat.
- **A subtraction**: ill-conditioned when the two numbers are nearly equal, which is catastrophic cancellation again.

## Worked example 1: two lines crossing steeply
<!-- bite: e0ba75ed-d1a3-45c1-8f42-83d0a243c302 -->

The lines $y = x$ and $y = -x + 2$ cross at $(1, 1)$. Move the second line up by $0.1$, to $y = -x + 2.1$. How far does the crossing move?

What we know: at a crossing both lines give the same $y$. What we want: the new $x = ?$, then the distance moved $d = ?$

$$\begin{aligned}
x &= -x + 2.1 &&\text{set the two } y \text{ values equal} \\
x + x &= 2.1 &&\text{add } x \text{ to both sides} \\
2x &= 2.1 &&\text{collect} \\
x &= 1.05 &&\text{divide both sides by 2}
\end{aligned}$$

So $y = x = 1.05$, and the crossing is now $(1.05, 1.05)$.

$$\begin{aligned}
d &= \sqrt{(x_1 - x_0)^2 + (y_1 - y_0)^2} &&\text{the distance formula} \\
d &= \sqrt{(1.05 - 1)^2 + (1.05 - 1)^2} &&\text{put in the points} \\
d &= \sqrt{0.05^2 + 0.05^2} &&\text{subtract} \\
d &= \sqrt{0.0025 + 0.0025} &&\text{square} \\
d &= \sqrt{0.005} &&\text{add} \\
d &= 0.0707 &&\text{square root}
\end{aligned}$$

A nudge of $0.1$ moved the answer only **$0.0707$**: well-conditioned.

## Worked example 2: two lines nearly parallel
<!-- bite: 3d7e600e-6fed-4c82-9334-6ce8cad91775 -->

The lines $y = x$ and $y = 1.05x - 0.05$ also cross at $(1, 1)$. Move the second line up by the same $0.1$, to $y = 1.05x + 0.05$. How far does the crossing move now?

$$\begin{aligned}
x &= 1.05x + 0.05 &&\text{set the two } y \text{ values equal} \\
x - 1.05x &= 0.05 &&\text{subtract } 1.05x \text{ from both sides} \\
-0.05x &= 0.05 &&\text{collect} \\
x &= -1 &&\text{divide both sides by } -0.05
\end{aligned}$$

So the crossing is now $(-1, -1)$.

$$\begin{aligned}
d &= \sqrt{(x_1 - x_0)^2 + (y_1 - y_0)^2} &&\text{the distance formula} \\
d &= \sqrt{(-1 - 1)^2 + (-1 - 1)^2} &&\text{put in the points} \\
d &= \sqrt{(-2)^2 + (-2)^2} &&\text{subtract} \\
d &= \sqrt{4 + 4} &&\text{square} \\
d &= \sqrt{8} &&\text{add} \\
d &= 2.83 &&\text{square root}
\end{aligned}$$

The same nudge moved the answer **$2.83$**, 40 times as far: ill-conditioned.

## Seeing worked examples 1 and 2
<!-- bite: 96e57927-edc5-48af-a41e-427d222d5c46 -->

![Two panels. Left: y = x and y = −x + 2 cross at (1, 1); moving the second line up 0.1 moves the crossing 0.07. Right: y = x and y = 1.05x − 0.05 also cross at (1, 1); the same 0.1 nudge moves the crossing to (−1, −1), 2.83 away](../../images/sweep-num-conditioning-lines.svg)

On the left the lines cross steeply, so sliding one of them barely moves the crossing ($0.07$). On the right they are nearly parallel, so the same slide sends the crossing far down the line ($2.83$). Both used the same method, solving two equations; only the problem changed.

## Stability
<!-- bite: 4c9d7e3c-266d-4995-9884-ee3436a12406 -->

If conditioning belongs to the problem, what belongs to the method? **Stability**: whether the method adds more error than the problem's conditioning forces on it.

| | Well-conditioned problem | Ill-conditioned problem |
|---|---|---|
| Stable method | accurate | inaccurate, and not the method's fault |
| Unstable method | inaccurate, and fixable | hopeless |

This tells you what to do when an answer is bad. An unstable method can be replaced with a better one. A stable method on an ill-conditioned problem is already doing the best anyone can; the only fixes are to restate the problem or accept the uncertainty.

## A problem no method can save
<!-- bite: 650333e8-0d05-49ee-81a9-6d532d8753f7 -->

The famous example of an ill-conditioned problem is Wilkinson's polynomial, whose roots are the whole numbers 1 to 20:

$$p(x) = (x-1)(x-2)\cdots(x-20)$$

Multiplied out, the coefficient of $x^{19}$ is $-210$. Change it by $2^{-23}$, about one part in a billion of 210, and several roots move by nearly 3; some stop being real numbers at all. Every root-finder gets the "wrong" roots, because the problem itself magnifies that tiny change so much.

## Orders of convergence
<!-- bite: 29a40794-c383-429e-bc30-716797ea5252 -->

Many methods repeat a step and get closer each time. How fast? Write $e_k$ for the error after step $k$:

$$|e_{k+1}| \approx C\,|e_k|^p$$

In words: the new error is a constant times the old error to the power $p$, the order of convergence.

| $p$ | Name | What happens |
|---|---|---|
| 1 | linear | the error is multiplied by a constant each step (bisection) |
| about 1.6 | superlinear | in between (the secant method) |
| 2 | quadratic | the correct digits double each step (Newton's method) |

Quadratic convergence is dramatic: $10^{-2} \to 10^{-4} \to 10^{-8} \to 10^{-16}$, from 1% error to the limit of a `double` in three steps. [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Lesson 04]] teaches these methods; here we only read their errors.

## Finding p from three errors
<!-- bite: 3e09a4bb-bb60-4f6c-b919-bb22d21bd83d -->

Given three errors in a row, how do you find $p$? Write the rule for two neighbouring steps and divide one by the other:

$$\begin{aligned}
|e_{k+1}| &= C|e_k|^p \quad\text{and}\quad |e_k| = C|e_{k-1}|^p &&\text{the rule for two steps} \\
\frac{|e_{k+1}|}{|e_k|} &= \frac{C|e_k|^p}{C|e_{k-1}|^p} &&\text{divide the first by the second} \\
\frac{|e_{k+1}|}{|e_k|} &= \frac{|e_k|^p}{|e_{k-1}|^p} &&\text{cancel } C \\
\frac{|e_{k+1}|}{|e_k|} &= \left(\frac{|e_k|}{|e_{k-1}|}\right)^p &&\text{same power on top and bottom} \\
\ln\frac{|e_{k+1}|}{|e_k|} &= \ln\left(\frac{|e_k|}{|e_{k-1}|}\right)^p &&\text{take ln of both sides} \\
\ln\frac{|e_{k+1}|}{|e_k|} &= p\,\ln\frac{|e_k|}{|e_{k-1}|} &&\ln(a^p) = p\ln a \\
p &= \frac{\ln(|e_{k+1}|/|e_k|)}{\ln(|e_k|/|e_{k-1}|)} &&\text{divide both sides by } \ln\tfrac{|e_k|}{|e_{k-1}|}
\end{aligned}$$

## Worked example 3: the order of Newton's method
<!-- bite: 2853d473-f0f8-4a1d-97fd-4ea23078433c -->

Newton's method for $\sqrt 2$ gives errors $0.0858$, $0.00245$, $0.00000212$ on three steps in a row. What is its order?

What we know: $e_{k-1} = 0.0858$, $e_k = 0.00245$, $e_{k+1} = 0.00000212$. What we want: $p = ?$

$$\begin{aligned}
p &= \frac{\ln(e_{k+1}/e_k)}{\ln(e_k/e_{k-1})} &&\text{the formula} \\
p &= \frac{\ln(0.00000212/0.00245)}{\ln(0.00245/0.0858)} &&\text{put in the values} \\
p &= \frac{\ln(0.00086531)}{\ln(0.00245/0.0858)} &&\text{divide on top} \\
p &= \frac{\ln(0.00086531)}{\ln(0.028555)} &&\text{divide underneath} \\
p &= \frac{-7.0524}{\ln(0.028555)} &&\text{ln on top} \\
p &= \frac{-7.0524}{-3.5558} &&\text{ln underneath} \\
p &= 1.983 &&\text{divide}
\end{aligned}$$

So **$p \approx 2$**: Newton's method converges quadratically.

## Worked example 4: the order of bisection
<!-- bite: 9637c9bb-726b-4336-bb13-4bc7523c15e8 -->

Bisection halves its bracket each step, so its error bound goes $0.5$, $0.25$, $0.125$. What is its order?

What we know: $e_{k-1} = 0.5$, $e_k = 0.25$, $e_{k+1} = 0.125$. What we want: $p = ?$

$$\begin{aligned}
p &= \frac{\ln(e_{k+1}/e_k)}{\ln(e_k/e_{k-1})} &&\text{the formula} \\
p &= \frac{\ln(0.125/0.25)}{\ln(0.25/0.5)} &&\text{put in the values} \\
p &= \frac{\ln 0.5}{\ln(0.25/0.5)} &&\text{divide on top} \\
p &= \frac{\ln 0.5}{\ln 0.5} &&\text{divide underneath} \\
p &= \frac{-0.6931}{\ln 0.5} &&\text{ln on top} \\
p &= \frac{-0.6931}{-0.6931} &&\text{ln underneath} \\
p &= 1 &&\text{divide}
\end{aligned}$$

So **$p = 1$**: bisection converges linearly, gaining the same amount (one binary digit) every step.

## Seeing worked examples 3 and 4
<!-- bite: f48e5e2f-7488-4c65-9b6b-aa6c00d99c5b -->

![Error after each step for finding √2 on a log scale: bisection falls in a straight line from 0.5 to 0.008 after 7 steps; secant bends down to 3 × 10⁻¹⁰ at step 5; Newton falls fastest, 0.086, 0.0025, 2 × 10⁻⁶, 2 × 10⁻¹², then exact](../../images/sweep-num-convergence-race.svg)

On a log scale, bisection's errors (green) fall in a straight line, the mark of $p = 1$: each step takes off the same amount. Newton's errors (red) are the $0.0858$, $0.00245$, $0.00000212$ of worked example 3, and the line bends down ever more steeply, the mark of $p = 2$. The secant method (orange) sits between.

## Order of accuracy
<!-- bite: c0bddbfc-ae9b-44f7-b658-bede39665d92 -->

Methods that use a step size $h$ have an order too:

$$\text{error} = O(h^p)$$

In words: the error is roughly a constant times $h^p$, so halving $h$ divides the error by $2^p$. The forward difference has $p = 1$. The **central difference**, $\dfrac{f(x+h) - f(x-h)}{2h}$, has $p = 2$, because its $f''$ terms cancel.

Higher order is a bargain: a fourth-order method gains a factor of 16 from halving $h$, while the work only doubles.

## Finding p from two step sizes
<!-- bite: c2978887-e8ec-4381-8da2-951d0b20fdf3 -->

Given errors $e_1$ and $e_2$ at steps $h_1$ and $h_2$, how do you find $p$? Write $e = Ch^p$ for both and divide:

$$\begin{aligned}
e_1 &= Ch_1^p \quad\text{and}\quad e_2 = Ch_2^p &&\text{the rule for two steps} \\
\frac{e_1}{e_2} &= \frac{Ch_1^p}{Ch_2^p} &&\text{divide the first by the second} \\
\frac{e_1}{e_2} &= \frac{h_1^p}{h_2^p} &&\text{cancel } C \\
\frac{e_1}{e_2} &= \left(\frac{h_1}{h_2}\right)^p &&\text{same power on top and bottom} \\
\log\frac{e_1}{e_2} &= \log\left(\frac{h_1}{h_2}\right)^p &&\text{take log of both sides} \\
\log\frac{e_1}{e_2} &= p\log\frac{h_1}{h_2} &&\log(a^p) = p\log a \\
p &= \frac{\log(e_1/e_2)}{\log(h_1/h_2)} &&\text{divide both sides by } \log\tfrac{h_1}{h_2}
\end{aligned}$$

## Worked example 5: the order of the central difference
<!-- bite: 6b5799aa-1b6b-4f02-b804-248d97266672 -->

The central difference for the slope of $\sin x$ at $x = 1$ has error $0.00090005$ with $h = 0.1$ and $0.0000090050$ with $h = 0.01$. What is its order?

What we know: $e_1 = 0.00090005$, $h_1 = 0.1$, $e_2 = 0.0000090050$, $h_2 = 0.01$. What we want: $p = ?$

$$\begin{aligned}
p &= \frac{\log(e_1/e_2)}{\log(h_1/h_2)} &&\text{the formula} \\
p &= \frac{\log(0.00090005/0.0000090050)}{\log(0.1/0.01)} &&\text{put in the values} \\
p &= \frac{\log 99.950}{\log(0.1/0.01)} &&\text{divide on top} \\
p &= \frac{\log 99.950}{\log 10} &&\text{divide underneath} \\
p &= \frac{1.99978}{\log 10} &&\text{log on top} \\
p &= \frac{1.99978}{1} &&\text{log underneath} \\
p &= 2.000 &&\text{divide, to 4 figures}
\end{aligned}$$

So **$p = 2$**: a step 10 times smaller made the error 100 times smaller.

## Seeing worked example 5
<!-- bite: 71d865dd-9bf6-458f-8c3b-6d7e22587d7b -->

![Measured error of the forward and central differences for the slope of sin x at x = 1, h from 10⁻¹ to 10⁻¹⁶: the central difference falls twice as steeply and is best at h = 10⁻⁵ with error 1.1 × 10⁻¹¹; the forward difference is best at h = 10⁻⁸](../../images/sweep-quad-central-diff.svg)

The green central-difference line falls twice as steeply as the grey forward-difference line: two powers of ten of error for every power of ten of $h$, which is $p = 2$ from worked example 5. Rounding still wins in the end: the central difference is best at $h = 10^{-5}$, then climbs.

## Habits for trusting a number
<!-- bite: 4a09f3fb-a59b-47f1-80a1-de0d608e62ba -->

Six habits separate people who can trust numerical output from people who shouldn't:

1. Always ask how wrong it is. A number without an error estimate is a rumour.
2. Check it against something: a case with a known exact answer, a coarser method, a quantity that should be conserved, or another library.
3. Test convergence. Halve the step: does the error fall by the factor the order promises? If not, the code or the assumptions are wrong.
4. Watch for warning signs: NaN or Inf, a residual that stops falling, answers that jump when a parameter barely changes, a condition number in the millions.
5. Prefer a well-tested library. LAPACK holds forty years of numerical care; a home-made Gaussian elimination will be slower and less stable.
6. Understand the method you call: its failure modes, its cost and what its settings mean.

## Common pitfalls with conditioning and order
<!-- bite: af614678-eac9-49a4-9031-65dcb4995b8a -->

1. **Blaming the code for an ill-conditioned problem.** If $\kappa$ is huge, every method gives a poor answer; restate the problem instead.
2. **Mixing up the two orders.** Order of convergence compares one step's error with the last; order of accuracy compares errors at different step sizes.
3. **Reading $p$ from errors that rounding has already spoiled.** Use errors well above $10^{-12}$ or so; Newton's last step to "exact" gives no usable ratio.
4. **Calling a number right because it looks plausible.** A wrong numerical answer looks exactly like a right one; test convergence before you believe it.

## Check your understanding
<!-- bite: f291d23f-70c5-42ca-b2f3-171ad31e8480 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5b8e2d94" -->
   Conditioning is a property of what?

   - [x] The problem
   - [ ] The method
   - [ ] The computer
   - [ ] The programming language

   <details><summary>Answer</summary>

   The problem. It measures how much the true answer moves when the input moves, whatever method you use. Stability is the method's property.

   </details>

2. <!-- q: mcq id="c6d2a0f8" -->
   A stable method gives a poor answer to a problem with condition number $10^{14}$. What is the best response?

   - [ ] Switch to a different stable method
   - [ ] Run the same method again with more steps
   - [x] Restate the problem, or accept the uncertainty
   - [ ] Report the answer as accurate, since the method is stable

   <details><summary>Answer</summary>

   Restate the problem or accept the uncertainty. A stable method on an ill-conditioned problem is already doing the best anyone can; with $\kappa = 10^{14}$ about 14 of 16 digits are lost whatever method you use.

   </details>

3. <!-- q: gap id="e9b40c63" answers="2;quadratic" -->
   A method whose number of correct digits doubles every step has order of convergence $p =$ ___, which is called ___ convergence.

   <details><summary>Answer</summary>

   $p = 2$, quadratic convergence. Newton's method is the usual example.

   </details>

## Check your understanding: worked problems
<!-- bite: c2aa5d73-8194-4745-bf14-c2de2a1d05a5 -->

1. <!-- q: exact id="b47e0c95" answer="2" tolerance="0.05" -->
   A repeating method gives errors $10^{-2}$, $10^{-4}$, $10^{-8}$ on three steps in a row. What is its order of convergence $p$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   p &= \frac{\ln(e_{k+1}/e_k)}{\ln(e_k/e_{k-1})} &&\text{the formula} \\
   p &= \frac{\ln(10^{-8}/10^{-4})}{\ln(10^{-4}/10^{-2})} &&\text{put in the values} \\
   p &= \frac{\ln 10^{-4}}{\ln(10^{-4}/10^{-2})} &&\text{divide on top} \\
   p &= \frac{\ln 10^{-4}}{\ln 10^{-2}} &&\text{divide underneath} \\
   p &= \frac{-9.2103}{\ln 10^{-2}} &&\text{ln on top} \\
   p &= \frac{-9.2103}{-4.6052} &&\text{ln underneath} \\
   p &= 2 &&\text{divide}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="f0a63d18" answer="0.0002" sigfigs="2" -->
   A third-order method ($p = 3$) has error $0.0016$ with step $h = 0.2$. What error do you expect with $h = 0.1$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   e_2 &= e_1\left(\frac{h_2}{h_1}\right)^p &&\text{the formula, from } e = Ch^p \\
   e_2 &= 0.0016 \times \left(\frac{0.1}{0.2}\right)^3 &&\text{put in the values} \\
   e_2 &= 0.0016 \times 0.5^3 &&\text{divide} \\
   e_2 &= 0.0016 \times 0.125 &&\text{cube} \\
   e_2 &= 0.0002 &&\text{multiply}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="d5e1f839" answer="1.1" tolerance="0.001" -->
   The lines $y = x$ and $y = 0.9x + 0.1$ cross at $(1, 1)$. The second line is moved up by $0.01$, to $y = 0.9x + 0.11$. What is the $x$-value of the new crossing?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   x &= 0.9x + 0.11 &&\text{set the two } y \text{ values equal} \\
   x - 0.9x &= 0.11 &&\text{subtract } 0.9x \text{ from both sides} \\
   0.1x &= 0.11 &&\text{collect} \\
   x &= 1.1 &&\text{divide both sides by } 0.1
   \end{aligned}$$

   A nudge of $0.01$ moved the answer by $0.1$, ten times as much, because the lines are nearly parallel.

   </details>

## Before moving on
<!-- bite: f99d32ad-0295-408f-a6b0-b27952240c98 -->

You can tell a badly conditioned problem from an unstable method, and read a method's order of convergence or accuracy from its errors.

[[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Lesson 04]] to [[mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-1|lesson 09]] are root finding, linear systems and eigenvalues. [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|Lesson 10]] to [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|lesson 15]] turn tables of values into derivatives, curves and areas. [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Lesson 16]] and [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1|lesson 18]] step differential equations forward in time and space, and [[mathematics/07-applied-and-computational/01-numerical-methods/20-numerical-optimisation-1|lesson 20]] is optimisation.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|03 — Floating Point and Error 1: Storing Numbers and Cancellation]]: where rounding error comes from, and how to keep it small.

## Related
<!-- bite: 21cb0f29-96e7-41fe-becb-3ec8eec177b3 -->

- Previous: [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|01 — Why Numerical Methods 1: Two Kinds of Error]] — truncation and rounding error, a forward-difference slope and its error, and the best step size.
- [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating Point and Error]]: the rounding error in detail
- [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|Linear Systems]]: the condition number of a matrix
- [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]: these ideas at work in engineering
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 6e74b986-2101-4ac3-b149-1ef0e6ad5bff -->

**Level:** Intermediate. **Covers:** conditioning and stability, Wilkinson's polynomial, and reading the order of convergence or accuracy from a method's errors. Part 2 of 2 on why numerical methods are needed. **Sources:** Trefethen and Bau, *Numerical Linear Algebra*; Higham, *Accuracy and Stability of Numerical Algorithms*; Wilkinson's 1959 paper on the polynomial named after him. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
