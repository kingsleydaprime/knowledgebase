---
id: 1ef7af77-14bd-4d8d-bb3b-e97d8591eff0
---

# L'Hôpital's Rule

**When a limit gives you $\frac00$ or $\frac\infty\infty$, differentiate the top and the bottom separately, and try again.**

## Before you start
<!-- bite: d3618720-c01e-4c53-a9f5-c731e7c786c4 -->

- You know what a limit is: [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|The Limit of a Function]].
- You can differentiate powers, $\sin x$, $\cos x$, $e^x$ and $\ln x$: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

**What you will be able to do after this lesson:**

1. Tell when the rule is allowed and when it isn't.
2. Work out limits of the form $\frac00$ and $\frac\infty\infty$.
3. Turn $0 \times \infty$, $\infty - \infty$ and $1^\infty$ into a form where the rule works.

## What the rule is
<!-- bite: a6d2dae6-1f59-4bf7-8c8e-fc112d9f600e -->

Say it "lo-pee-TAL". You want $\displaystyle\lim_{x \to 0}\frac{\sin 3x}{x}$. Put $x = 0$ in, and you get $\frac00$. That is not an answer. It is a race that we haven't watched yet: the top wants to pull the fraction down to 0, and the bottom wants to push it up. Who wins?

> **L'Hôpital's rule: if $\dfrac{f(x)}{g(x)}$ gives $\dfrac00$ or $\dfrac{\pm\infty}{\pm\infty}$ as $x \to a$, then $\displaystyle\lim_{x \to a}\frac{f(x)}{g(x)} = \lim_{x \to a}\frac{f'(x)}{g'(x)}$, as long as the limit on the right exists or is $\pm\infty$.**

In plain words: swap the top for its derivative, swap the bottom for its derivative, and take the limit again.

A form like $\frac00$ is called **indeterminate**, which means "not decided yet". Different fractions that give $\frac00$ can have different limits.

## Think of it like this
<!-- bite: 6f1ebc83-141a-4e08-88c3-db082535307a -->

Two runners leave the same line at the same time. A moment later, each is almost nowhere. But if one runs 3 m every second and the other 1 m every second, then the first is always 3 times as far. So the ratio of two tiny distances is the ratio of the speeds. The speeds are the derivatives.

![Two runners from the same starting line, at 3 metres a second and 1 metre a second. The ratio of their distances is 3.](../../../images/lhop-race.svg)

**Where the picture stops matching.** It works only because both start from 0. Give one runner a head start, and the ratio of the distances is no longer the ratio of the speeds. That is why you must see $\frac00$ or $\frac\infty\infty$ first.

## Why it works
<!-- bite: 2ada2888-f279-4a3d-aee1-624b4fd8b592 -->

Zoom in on a smooth curve, and it looks like a straight line. If both curves pass through 0 at $a$, then very close to $a$ the top is nearly $f'(a)(x - a)$ and the bottom is nearly $g'(a)(x - a)$. The $(x - a)$ cancels, and the slopes are left.

![Two curves through the same point. From far away they bend. 20 times closer they look like two straight lines, and only their slopes matter.](../../../images/lhop-zoom.svg)

The exact proof uses [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|Cauchy's mean value theorem]]. With $f(a) = g(a) = 0$ it says that $\dfrac{f(x)}{g(x)} = \dfrac{f'(c)}{g'(c)}$ for some $c$ between $a$ and $x$. As $x$ goes to $a$, $c$ has nowhere else to go.

## Worked example 1: the race we started with
<!-- bite: bcf4dd47-5ec7-4a29-b78b-ca7bf352af30 -->

**Find $\displaystyle\lim_{x \to 0}\frac{\sin 3x}{x}$.**

Put 0 in: $\dfrac{\sin 0}{0} = \dfrac00$, so the rule is allowed.

$$\begin{aligned}
\lim_{x \to 0}\frac{\sin 3x}{x} &= \lim_{x \to 0}\frac{3\cos 3x}{1} &&\text{put } x = 0 \text{ in} \\
&= 3\cos 0 &&\cos 0 = 1 \\
&= \mathbf{3}
\end{aligned}$$

![Left: sin 3x and x both pass through 0. Right: their ratio, with a hole at height 3.](../../../images/lhop-ex1.svg)

## Worked example 2: use it twice
<!-- bite: 23d54c2d-001c-429c-9e5f-8faada24ca40 -->

**Find $\displaystyle\lim_{x \to 0}\frac{1 - \cos x}{x^2}$.**

Put 0 in: $\dfrac{1 - 1}{0} = \dfrac00$ ✓.

$$\begin{aligned}
\lim_{x \to 0}\frac{1 - \cos x}{x^2} &= \lim_{x \to 0}\frac{\sin x}{2x} &&\text{this is } \tfrac00 \text{ again, so use the rule again} \\
&= \lim_{x \to 0}\frac{\cos x}{2} &&\text{put } x = 0 \text{ in} \\
&= \mathbf{\frac12}
\end{aligned}$$

Check the form before every use. You may repeat the rule only while it is still $\frac00$ or $\frac\infty\infty$.

![Left: 1 − cos x and x² both touch 0. Right: their ratio, with a hole at height one half.](../../../images/lhop-ex2.svg)

## Worked example 3: not at 0
<!-- bite: 1aa494c2-58c8-4569-995d-ce067d9ed39b -->

**Find $\displaystyle\lim_{x \to 1}\frac{\ln x}{x - 1}$.**

Put 1 in: $\dfrac{\ln 1}{1 - 1} = \dfrac00$ ✓.

$$\begin{aligned}
\lim_{x \to 1}\frac{\ln x}{x - 1} &= \lim_{x \to 1}\frac{\frac1x}{1} &&\text{put } x = 1 \text{ in} \\
&= \frac11 &&\text{divide} \\
&= \mathbf{1}
\end{aligned}$$

![Left: ln x and x − 1 both cross the axis at 1. Right: their ratio, with a hole at height 1.](../../../images/lhop-ex3.svg)

## Worked example 4: infinity over infinity
<!-- bite: eb1ad6a4-7331-4378-8c9c-7765afeff5c4 -->

**Find $\displaystyle\lim_{x \to \infty}\frac{x}{e^x}$.**

Both the top and the bottom grow for ever, so the form is $\frac\infty\infty$ ✓.

$$\begin{aligned}
\lim_{x \to \infty}\frac{x}{e^x} &= \lim_{x \to \infty}\frac{1}{e^x} &&\text{the bottom grows for ever, and the top stays at 1} \\
&= \mathbf{0}
\end{aligned}$$

The same steps, done more times, beat $x^2$, $x^{10}$ or any power of $x$. In the end $e^x$ always wins.

![eˣ shoots up, x climbs slowly, and 20 times their ratio rises for a while and then sinks to 0.](../../../images/lhop-ex4.svg)

## Worked example 5: the slowest runner
<!-- bite: 28db01a4-a764-41b8-8058-575550975056 -->

**Find $\displaystyle\lim_{x \to \infty}\frac{\ln x}{\sqrt x}$.**

The form is $\frac\infty\infty$ ✓.

$$\begin{aligned}
\lim_{x \to \infty}\frac{\ln x}{\sqrt x} &= \lim_{x \to \infty}\frac{\frac1x}{\frac{1}{2\sqrt x}} &&\text{turn the bottom over and multiply} \\
&= \lim_{x \to \infty}\frac{2\sqrt x}{x} &&\text{cancel a } \sqrt x \\
&= \lim_{x \to \infty}\frac{2}{\sqrt x} &&\text{let } x \to \infty \\
&= \mathbf{0}
\end{aligned}$$

So $\ln x$ is slower than a square root. Tidy up the fraction before you decide whether you need the rule again.

![ln x over √x climbs at first, then sinks slowly towards 0.](../../../images/lhop-ex5.svg)

## The forms in disguise
<!-- bite: 80e02eaa-be4e-4882-b2ae-84903ddbd528 -->

The rule needs a fraction. Three other forms are also undecided, and each one can be turned into a fraction:

| Form | What to do |
| :--- | :--- |
| $0 \times \infty$ | put one of the two on the bottom, upside down |
| $\infty - \infty$ | put everything over one bottom |
| $1^\infty$, $0^0$, $\infty^0$ | take $\ln$, find that limit, then raise $e$ to it |

Is $1^\infty$ not simply 1? If the base is exactly 1, yes. But here the base is only heading for 1 while the power runs away, and that is another race.

## Worked example 6: zero times infinity
<!-- bite: 4884cd26-4c50-4663-a88c-d760d8ca84a5 -->

**Find $\displaystyle\lim_{x \to 0^+} x\ln x$.** The $0^+$ means that $x$ comes from the right, because $\ln x$ needs a positive $x$.

$x$ goes to 0 and $\ln x$ goes to $-\infty$. Put $x$ on the bottom, as $\dfrac1x$:

$$\begin{aligned}
\lim_{x \to 0^+} x\ln x &= \lim_{x \to 0^+}\frac{\ln x}{\frac1x} &&\text{the form is } \tfrac{-\infty}{\infty} \text{, so use the rule} \\
&= \lim_{x \to 0^+}\frac{\frac1x}{-\frac{1}{x^2}} &&\text{turn the bottom over and multiply} \\
&= \lim_{x \to 0^+}(-x) &&\text{put } x = 0 \text{ in} \\
&= \mathbf{0}
\end{aligned}$$

![The curve x ln x. Near 0 it dips below the axis and comes back up to 0.](../../../images/lhop-ex6.svg)

## Worked example 7: infinity minus infinity
<!-- bite: 24afdcec-5d4c-47ea-bf8a-a977128cde5d -->

**Find $\displaystyle\lim_{x \to 0^+}\left(\frac1x - \frac{1}{e^x - 1}\right)$.**

Both parts go to infinity. Use one bottom:

$$\begin{aligned}
\frac1x - \frac{1}{e^x - 1} &= \frac{e^x - 1 - x}{x(e^x - 1)}
\end{aligned}$$

Now it is $\frac00$ ✓. The bottom needs the product rule:

$$\begin{aligned}
\lim_{x \to 0^+}\frac{e^x - 1 - x}{x(e^x - 1)} &= \lim_{x \to 0^+}\frac{e^x - 1}{e^x - 1 + xe^x} &&\text{still } \tfrac00 \text{, so use the rule again} \\
&= \lim_{x \to 0^+}\frac{e^x}{2e^x + xe^x} &&\text{put } x = 0 \text{ in} \\
&= \frac{1}{2 + 0} &&\text{add} \\
&= \mathbf{\frac12}
\end{aligned}$$

![Two curves that both shoot up near 0, and their difference, which starts calmly at one half.](../../../images/lhop-ex7.svg)

## Worked example 8: one to the power infinity
<!-- bite: a327cc20-57da-405c-8740-455735667be1 -->

**Find $\displaystyle\lim_{x \to \infty}\left(1 + \frac2x\right)^x$.**

Call it $y$, and take $\ln$ to bring the power down: $\ln y = x\ln\left(1 + \dfrac2x\right)$. That is $\infty \times 0$, so put $x$ on the bottom.

$$\begin{aligned}
\lim_{x \to \infty}\ln y &= \lim_{x \to \infty}\frac{\ln\left(1 + \frac2x\right)}{\frac1x} &&\text{this is } \tfrac00 \text{, so use the rule} \\
&= \lim_{x \to \infty}\frac{\frac{1}{1 + \frac2x} \times \left(-\frac{2}{x^2}\right)}{-\frac{1}{x^2}} &&\text{cancel } -\tfrac{1}{x^2} \\
&= \lim_{x \to \infty}\frac{2}{1 + \frac2x} &&\text{let } x \to \infty \\
&= 2
\end{aligned}$$

$\ln y$ goes to 2, so $y$ goes to $\mathbf{e^2 = 7.39}$. Forgetting this last step is the commonest mistake here.

![(1 + 2/x) to the power x climbs towards the dashed line at 7.39.](../../../images/lhop-ex8.svg)

## When you must not use it
<!-- bite: 17a8a25b-aa1f-4f31-99d8-3fa563c90fee -->

**The form is not undecided.** Look at $\displaystyle\lim_{x \to 0}\frac{x^2 + 1}{x + 2}$. Put 0 in, and you get $\frac12$. Finished. If you use the rule anyway, you get $\dfrac{2x}{1} \to 0$, which is wrong.

**The new limit never settles.** For $\displaystyle\lim_{x \to \infty}\frac{3x + \sin x}{x}$, the rule gives $3 + \cos x$, which swings for ever. That tells you nothing. Divide by $x$ instead: $3 + \dfrac{\sin x}{x}$ goes to 3.

**It is not the quotient rule.** Differentiate the top alone and the bottom alone. Don't differentiate the fraction as a whole.

## The rule on one page
<!-- bite: 2610dc78-4fe8-46c2-b737-e0d6a73af252 -->

1. **Put the number in.** If you get an ordinary answer, stop there.
2. **$\frac00$ or $\frac\infty\infty$:** differentiate the top and the bottom separately, tidy up, and go back to step 1.
3. **$0 \times \infty$:** make it a fraction first.
4. **$\infty - \infty$:** use one bottom first.
5. **A power such as $1^\infty$:** take $\ln$ first, and raise $e$ to the answer at the end.

## Check your understanding
<!-- bite: 345e95c6-6775-4906-b2c4-1cdbd6d89873 -->

1. <!-- q: mcq id="2e4c6012" -->
   For which limit is L'Hôpital's rule allowed straight away?

   - [ ] $\displaystyle\lim_{x \to 0}\frac{x + 3}{x + 1}$
   - [x] $\displaystyle\lim_{x \to 0}\frac{e^x - 1}{x}$
   - [ ] $\displaystyle\lim_{x \to 0}\frac{\cos x}{x + 5}$
   - [ ] $\displaystyle\lim_{x \to 2}\frac{x^2}{x - 1}$

   <details><summary>Answer</summary>

   Put the number in. Only $\dfrac{e^0 - 1}{0}$ gives $\frac00$. The others give 3, $\frac15$ and 4, so they are already answered.

   </details>

2. <!-- q: mcq id="c7132cb8" -->
   The rule is used on $\dfrac{x^3}{\sin x}$ as $x \to 0$. What is the next line?

   - [ ] $\dfrac{3x^2\sin x - x^3\cos x}{\sin^2x}$
   - [x] $\dfrac{3x^2}{\cos x}$
   - [ ] $\dfrac{3x^2}{\sin x}$
   - [ ] $\dfrac{x^3}{\cos x}$

   <details><summary>Answer</summary>

   Differentiate the top alone and the bottom alone. The first choice is the quotient rule, which is a different tool.

   </details>

3. <!-- q: open id="13b377ac" -->
   Your friend says: "$\frac00$ is always 1, because anything divided by itself is 1." Give two limits of the form $\frac00$ with different answers.

   <details><summary>Answer</summary>

   Many answers work. For example, as $x \to 0$, $\dfrac{5x}{x}$ goes to 5 and $\dfrac{x^2}{x}$ goes to 0. Both give $\frac00$ when you put 0 in. So $\frac00$ on its own is not a number.

   </details>

4. <!-- q: gap id="ceca9c32" answers="ln|natural log|log" -->
   For a limit of the form $1^\infty$, first take ___ of both sides, to bring the power down.

   <details><summary>Answer</summary>

   Take $\ln$. Find that limit, and then raise $e$ to it.

   </details>

## Check your understanding: worked problems
<!-- bite: c2a058de-9e0e-41d3-926d-12960b0aa0d8 -->

1. <!-- q: exact id="12419602" answer="2" -->
   Find $\displaystyle\lim_{x \to 0}\frac{e^{2x} - 1}{x}$.

   <details><summary>Answer</summary>

   The form is $\frac00$ ✓.

   $$\begin{aligned}
   \lim_{x \to 0}\frac{e^{2x} - 1}{x} &= \lim_{x \to 0}\frac{2e^{2x}}{1} &&\text{put } x = 0 \text{ in} \\
   &= 2e^0 &&e^0 = 1 \\
   &= \mathbf{2}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="67a5d0e4" answer="1.3333333" sigfigs="3" accept="4/3" -->
   Find $\displaystyle\lim_{x \to 1}\frac{x^4 - 1}{x^3 - 1}$.

   <details><summary>Answer</summary>

   The form is $\frac00$ ✓.

   $$\begin{aligned}
   \lim_{x \to 1}\frac{x^4 - 1}{x^3 - 1} &= \lim_{x \to 1}\frac{4x^3}{3x^2} &&\text{put } x = 1 \text{ in} \\
   &= \mathbf{\frac43}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="00777fc9" answer="1/2" accept="0.5" -->
   Find $\displaystyle\lim_{x \to 0}\frac{e^x - 1 - x}{x^2}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \lim_{x \to 0}\frac{e^x - 1 - x}{x^2} &= \lim_{x \to 0}\frac{e^x - 1}{2x} &&\text{still } \tfrac00 \text{, so use the rule again} \\
   &= \lim_{x \to 0}\frac{e^x}{2} &&\text{put } x = 0 \text{ in} \\
   &= \mathbf{\frac12}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="17db3dd5" -->
   What is $\displaystyle\lim_{x \to \infty}\frac{x^2}{e^x}$?

   - [x] 0
   - [ ] 1
   - [ ] 2
   - [ ] $\infty$

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \lim_{x \to \infty}\frac{x^2}{e^x} &= \lim_{x \to \infty}\frac{2x}{e^x} &&\text{still } \tfrac\infty\infty \text{, so use the rule again} \\
   &= \lim_{x \to \infty}\frac{2}{e^x} &&\text{let } x \to \infty \\
   &= \mathbf{0}
   \end{aligned}$$

   </details>

5. <!-- q: mcq id="3e66f570" -->
   What is $\displaystyle\lim_{x \to \infty}\left(1 + \frac3x\right)^x$?

   - [ ] 1
   - [ ] 3
   - [x] $e^3$
   - [ ] $\infty$

   <details><summary>Answer</summary>

   Let $y$ be the expression, so $\ln y = x\ln\left(1 + \dfrac3x\right)$.

   $$\begin{aligned}
   \lim_{x \to \infty}\ln y &= \lim_{x \to \infty}\frac{\ln\left(1 + \frac3x\right)}{\frac1x} &&\text{this is } \tfrac00 \text{, so use the rule} \\
   &= \lim_{x \to \infty}\frac{\frac{1}{1 + \frac3x} \times \left(-\frac{3}{x^2}\right)}{-\frac{1}{x^2}} &&\text{cancel } -\tfrac{1}{x^2} \\
   &= \lim_{x \to \infty}\frac{3}{1 + \frac3x} &&\text{let } x \to \infty \\
   &= 3
   \end{aligned}$$

   So $y$ goes to $\mathbf{e^3}$.

   </details>

6. <!-- q: exact id="c68f7007" answer="5/2" accept="2.5" -->
   Find $\displaystyle\lim_{x \to 0}\frac{\sin 5x}{2x}$.

   <details><summary>Answer</summary>

   The form is $\frac00$ ✓.

   $$\begin{aligned}
   \lim_{x \to 0}\frac{\sin 5x}{2x} &= \lim_{x \to 0}\frac{5\cos 5x}{2} &&\text{put } x = 0 \text{ in} \\
   &= \mathbf{\frac52}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 326be5d5-7e29-470f-b500-2ba693814b0b -->

1. <!-- card: id="f04133f9" --> What does L'Hôpital's rule say?

   <details><summary>Answer</summary>

   For $\frac00$ or $\frac\infty\infty$: $\lim\dfrac{f}{g} = \lim\dfrac{f'}{g'}$, if the new limit exists or is infinite.

   </details>

2. <!-- card: id="e25a973e" --> What must you check before every use of the rule?

   <details><summary>Answer</summary>

   That putting the number in gives $\frac00$ or $\frac\infty\infty$.

   </details>

3. <!-- card: id="34a5fc5a" --> How do you handle $0 \times \infty$?

   <details><summary>Answer</summary>

   Put one of the two on the bottom, upside down. Then it is $\frac00$ or $\frac\infty\infty$.

   </details>

4. <!-- card: id="21cd242a" --> How do you handle $1^\infty$?

   <details><summary>Answer</summary>

   Take $\ln$, find that limit, and raise $e$ to it.

   </details>

5. <!-- card: id="e71b5988" --> Which grows fastest as $x \to \infty$: $\ln x$, $x^{10}$ or $e^x$?

   <details><summary>Answer</summary>

   $e^x$, then $x^{10}$, then $\ln x$.

   </details>

## Before moving on
<!-- bite: a6d9d147-4b27-444b-8689-e76b489b978f -->

You are done when you can, with the lesson closed:

- [ ] Say which two forms the rule works on.
- [ ] Find $\displaystyle\lim_{x \to 0}\frac{1 - \cos x}{x^2}$.
- [ ] Find $\displaystyle\lim_{x \to 0^+} x\ln x$.
- [ ] Give a limit where the rule gives a wrong answer, and say why.

That finishes Calculus 1. We took functions apart to find their slopes. Can you go the other way, and get the function back from its slope? **Next:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

## Related
<!-- bite: 993e929f-96d1-4adf-8772-f69469f0de2f -->

- [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|The Mean Value Theorems]]: where the proof comes from
- [[mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1|Taylor and Maclaurin Series 1]]: another way to settle $\frac00$

## About this lesson
<!-- bite: 31e5735e-af20-4e3b-bafb-10a0bd541af0 -->

**Level:** Foundation. **Covers:** L'Hôpital's rule for $\frac00$ and $\frac\infty\infty$, the forms that turn into them ($0 \times \infty$, $\infty - \infty$ and powers), and when the rule must not be used. Every answer is checked, and every picture drawn, by `scripts/diagrams/calculus_117.py`.
