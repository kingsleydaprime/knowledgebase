---
id: a3a131eb-17bc-44ca-94cd-3faaef40c496
---

# Reduction Formulae

**A reduction formula turns an integral with a power in it into the same integral with a smaller power.**

## Before you start
<!-- bite: e1b7ab9e-2998-4950-b679-9062b3c43291 -->

- You can integrate by parts: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].
- You can integrate by substitution: [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables and Special Methods]].

**What you will be able to do after this lesson:**

1. Say what $I_n$ means, and read a reduction formula.
2. Build a reduction formula with integration by parts.
3. Use one to work out an integral, step by step, down to an easy one.
4. Work out $\int_0^{\pi/2}\sin^n x\,dx$ in one line.

## What a reduction formula is
<!-- bite: 9585031b-1b73-4871-bb32-f46c2276b9aa -->

Try $\int x^3e^x\,dx$. By parts, it becomes an integral with $x^2e^x$. Do it again and you get $xe^x$. Once more, and only $e^x$ is left, which is easy. You did the same work three times. For $x^{10}e^x$ you would do it ten times!

So do the work **once**, with a letter $n$ in place of the power. You get a rule that says "to go from power $n$ to power $n - 1$, do this". Then just use the rule again and again.

> **A reduction formula is an equation that expresses an integral containing a power $n$ in terms of an integral of the same form with a lower power.**

"In terms of" means "using". "Of the same form" means that it looks the same, and only the number is smaller. It is a photocopy of the same question, printed a size smaller.

## Think of it like this
<!-- bite: 92e12627-8ff9-4fe8-bd90-287e8985424d -->

You are on the 5th floor, and the lift is spoilt. Nobody has a special method for "getting down from the 5th floor". You know one thing: how to go down **one** floor. Do that until you reach the ground.

The reduction formula is the staircase between two floors. The ground floor is an integral so easy that you can do it straight away.

![A staircase. The top step is I₃, then I₂, then I₁, and the ground is I₀, the easy one. An arrow on each step is labelled "use the formula".](../../images/reduc-stairs.svg)

**Where the picture stops matching.** Some formulas go down **two** floors at a time. Then there are two different grounds, $I_0$ and $I_1$, and where you land depends on whether you started at an even or an odd number.

## The name we give the integral
<!-- bite: de4caf07-c7ae-4442-acd6-01119da660d9 -->

Writing the whole integral every time is tiring, so we give it a short name, $I_n$. The $I$ is for "integral", and the small $n$ is the power. Say it "I n".

If $I_n = \int x^ne^x\,dx$, then:

- $I_3 = \int x^3e^x\,dx$
- $I_1 = \int xe^x\,dx$
- $I_0 = \int x^0e^x\,dx = \int e^x\,dx$, because $x^0 = 1$

So $I_{n-1}$ is the same integral with a power one smaller, and $I_{n-2}$ has a power two smaller.

## How to build one
<!-- bite: 6891efef-a5c8-46a2-8c6f-4ea0b530ebd9 -->

1. Call the integral $I_n$.
2. Use **integration by parts**: $\displaystyle\int u\,dv = uv - \int v\,du$. Choose $u$ to be the part with the power, because differentiating brings a power down.
3. Look at the new integral. Tidy it until you recognise $I_{n-1}$ or $I_{n-2}$ inside it.
4. If $I_n$ itself turns up on the right, move it to the left and solve for it, like any equation.
5. Work out the **ground floor**, $I_0$ or $I_1$, directly.

## Worked example 1: build one for xⁿeˣ
<!-- bite: 2ae7921c-5b79-4a3c-9d06-5fa7aa068429 -->

**Find a reduction formula for $I_n = \int x^ne^x\,dx$.**

Choose $u = x^n$, so $du = nx^{n-1}\,dx$. Choose $dv = e^x\,dx$, so $v = e^x$.

$$\begin{aligned}
\int u\,dv &= uv - \int v\,du &&\text{put the parts in} \\
\int x^ne^x\,dx &= x^ne^x - \int e^x \cdot nx^{n-1}\,dx &&\text{take the number } n \text{ outside} \\
&= x^ne^x - n\int x^{n-1}e^x\,dx &&\text{the last integral is } I_{n-1} \\
I_n &= \mathbf{x^ne^x - nI_{n-1}}
\end{aligned}$$

That's all. The power went from $n$ to $n - 1$, and the ground floor is $I_0 = \int e^x\,dx = e^x$.

![The rule I_n = xⁿeˣ − n I_(n−1), with labels: xⁿeˣ is the part that is finished, n is the number in front, and I_(n−1) is the same integral with a smaller power.](../../images/reduc-parts.svg)

## Worked example 2: use it
<!-- bite: 23af1dce-f1a9-407d-b4a5-d5cca87a004e -->

**Use $I_n = x^ne^x - nI_{n-1}$ to find $\int x^3e^x\,dx$.**

Start at the ground, $I_0 = e^x$, and climb. Put $n = 1$, then 2, then 3.

$$\begin{aligned}
I_1 &= xe^x - 1 \cdot I_0 &&\text{put } I_0 = e^x \\
&= xe^x - e^x
\end{aligned}$$

$$\begin{aligned}
I_2 &= x^2e^x - 2I_1 &&\text{put } I_1 \text{ in} \\
&= x^2e^x - 2(xe^x - e^x) &&\text{open the bracket} \\
&= x^2e^x - 2xe^x + 2e^x
\end{aligned}$$

$$\begin{aligned}
I_3 &= x^3e^x - 3I_2 &&\text{put } I_2 \text{ in} \\
&= x^3e^x - 3(x^2e^x - 2xe^x + 2e^x) &&\text{open the bracket} \\
&= x^3e^x - 3x^2e^x + 6xe^x - 6e^x &&\text{take out } e^x \\
&= \mathbf{e^x(x^3 - 3x^2 + 6x - 6) + C}
\end{aligned}$$

**Check** by differentiating with the product rule: $e^x(x^3 - 3x^2 + 6x - 6) + e^x(3x^2 - 6x + 6) = x^3e^x$ ✓.

## Worked example 3: with limits
<!-- bite: 6918b64d-8097-49e5-a262-0419b21ac4fe -->

With limits, each step gives a plain number, so it is even easier.

**Let $I_n = \displaystyle\int_0^1 x^ne^x\,dx$. Find $I_3$.**

Put the limits into the finished part: $\Big[x^ne^x\Big]_0^1 = 1^n \cdot e - 0 = e$. So the rule becomes

$$I_n = e - nI_{n-1} \qquad (n \ge 1)$$

The ground floor is $I_0 = \Big[e^x\Big]_0^1 = e - 1$. Now climb:

$$\begin{aligned}
I_1 &= e - 1(e - 1) = 1 \\
I_2 &= e - 2(1) = e - 2 \\
I_3 &= e - 3(e - 2) = \mathbf{6 - 2e} \approx 0.563
\end{aligned}$$

![Four curves from 0 to 1: eˣ, xeˣ, x²eˣ and x³eˣ. The areas under them get smaller: 1.718, 1, 0.718 and 0.563.](../../images/reduc-ex3.svg)

Between 0 and 1, a higher power of $x$ is smaller, so each area should be smaller than the last. They are: 1.718, 1, 0.718, 0.563. That's a good quick check.

## Worked example 4: build one for sinⁿx, first half
<!-- bite: 0e0255d8-2acc-4136-8fec-d15f38672fed -->

**Find a reduction formula for $I_n = \int \sin^nx\,dx$.**

There is only one thing here, so split one sine off: $\sin^nx = \sin^{n-1}x \cdot \sin x$. Now choose:

- $u = \sin^{n-1}x$, so $du = (n - 1)\sin^{n-2}x\cos x\,dx$, by the chain rule
- $dv = \sin x\,dx$, so $v = -\cos x$

$$\begin{aligned}
\int u\,dv &= uv - \int v\,du &&\text{put the parts in} \\
I_n &= -\sin^{n-1}x\cos x + (n - 1)\int \sin^{n-2}x\cos^2x\,dx
\end{aligned}$$

The two minus signs made a plus. But now there is a $\cos^2x$, which doesn't look like our family at all.

![A right-angled triangle with longest side 1 and sides sin x and cos x, showing that sin²x + cos²x = 1, so cos²x = 1 − sin²x.](../../images/reduc-pyth.svg)

Pythagoras saves us: $\cos^2x = 1 - \sin^2x$.

## Worked example 4: second half
<!-- bite: 2fd3eaa1-44ff-4753-9dea-9c93cf6f46af -->

We have $I_n = -\sin^{n-1}x\cos x + (n - 1)\int \sin^{n-2}x\cos^2x\,dx$. Put $\cos^2x = 1 - \sin^2x$ in the last integral:

$$\begin{aligned}
\int \sin^{n-2}x(1 - \sin^2x)\,dx &= \int \sin^{n-2}x\,dx - \int \sin^nx\,dx &&\text{name them} \\
&= I_{n-2} - I_n
\end{aligned}$$

Look, $I_n$ has turned up on the right. Move it to the left, as in any equation:

$$\begin{aligned}
I_n &= -\sin^{n-1}x\cos x + (n - 1)(I_{n-2} - I_n) &&\text{open the bracket} \\
I_n &= -\sin^{n-1}x\cos x + (n - 1)I_{n-2} - (n - 1)I_n &&\text{add } (n - 1)I_n \text{ to both sides} \\
nI_n &= -\sin^{n-1}x\cos x + (n - 1)I_{n-2} &&\text{divide both sides by } n \\
I_n &= \mathbf{-\frac{1}{n}\sin^{n-1}x\cos x + \frac{n - 1}{n}I_{n-2}}
\end{aligned}$$

This one goes down **two** floors at a time.

![The same quantity Iₙ on both sides of a balance. Adding (n − 1)Iₙ to both sides leaves n lots of Iₙ on the left.](../../images/reduc-balance.svg)

## The famous case: from 0 to π/2
<!-- bite: 0dc469c0-bcbd-44ad-bbe1-5001a3b30bf0 -->

Put the limits 0 and $\dfrac{\pi}{2}$ into the finished part, $-\dfrac1n\sin^{n-1}x\cos x$. At $\dfrac{\pi}{2}$, the cosine is 0. At 0, the sine is 0 (for $n \ge 2$). So the whole part disappears, and we are left with

$$\int_0^{\pi/2}\sin^nx\,dx: \qquad I_n = \frac{n - 1}{n}I_{n-2} \qquad (n \ge 2)$$

## Where the even and odd powers land
<!-- bite: 4fd4a672-b4e7-4302-a04a-060da6100e7a -->

The rule goes down two floors at a time, so there are two ground floors:

- **Even $n$** lands on $I_0 = \displaystyle\int_0^{\pi/2}1\,dx = \frac{\pi}{2}$.
- **Odd $n$** lands on $I_1 = \displaystyle\int_0^{\pi/2}\sin x\,dx = \Big[-\cos x\Big]_0^{\pi/2} = 1$.

![Two staircases. The even one goes I₆, I₄, I₂, I₀ and ends at π/2. The odd one goes I₅, I₃, I₁ and ends at 1.](../../images/reduc-two-stairs.svg)

The same rule and the same grounds work for $\displaystyle\int_0^{\pi/2}\cos^nx\,dx$, because between 0 and $\dfrac{\pi}{2}$ the cosine curve is the sine curve read from right to left.

## Worked example 5: an odd power
<!-- bite: 5fb7d0b7-6665-467f-be04-a798f19493a5 -->

**Find $\displaystyle\int_0^{\pi/2}\sin^5x\,dx$.**

$n = 5$ is odd, so we will land on $I_1 = 1$.

$$\begin{aligned}
I_5 &= \frac45I_3 &&\text{use the rule on } I_3 \\
&= \frac45 \cdot \frac23I_1 &&\text{put } I_1 = 1 \\
&= \frac45 \cdot \frac23 \cdot 1 &&\text{multiply} \\
&= \mathbf{\frac{8}{15}} \approx 0.533
\end{aligned}$$

![The curve y = sin⁵x from 0 to π/2, with the area under it, 8/15, shaded.](../../images/reduc-ex5.svg)

## Worked example 6: an even power
<!-- bite: 014317fb-60cc-4234-9894-508fb556d74a -->

**Find $\displaystyle\int_0^{\pi/2}\cos^6x\,dx$.**

The rule is the same for cosine. $n = 6$ is even, so we will land on $I_0 = \dfrac{\pi}{2}$.

$$\begin{aligned}
I_6 &= \frac56I_4 &&\text{use the rule on } I_4 \\
&= \frac56 \cdot \frac34I_2 &&\text{use the rule on } I_2 \\
&= \frac56 \cdot \frac34 \cdot \frac12I_0 &&\text{put } I_0 = \tfrac{\pi}{2} \\
&= \frac56 \cdot \frac34 \cdot \frac12 \cdot \frac{\pi}{2} &&\text{multiply} \\
&= \mathbf{\frac{5\pi}{32}} \approx 0.491
\end{aligned}$$

![The curve y = cos⁶x from 0 to π/2, with the area under it, 5π/32, shaded.](../../images/reduc-ex6.svg)

**The one-line way:** write the fractions from $\dfrac{n-1}{n}$, going down by 2 each time. Stop at $\dfrac12$ and multiply by $\dfrac{\pi}{2}$ if $n$ is even. Stop at $\dfrac23$ if $n$ is odd.

## Worked example 7: one that needs no parts
<!-- bite: e8a7bdca-7af4-4f2f-97bc-5616d56e5036 -->

**Find a reduction formula for $I_n = \displaystyle\int_0^{\pi/4}\tan^nx\,dx$, and use it to find $I_4$.**

Split off $\tan^2x$ and use $\tan^2x = \sec^2x - 1$:

$$\begin{aligned}
I_n &= \int_0^{\pi/4}\tan^{n-2}x(\sec^2x - 1)\,dx &&\text{open the bracket} \\
&= \int_0^{\pi/4}\tan^{n-2}x\sec^2x\,dx - I_{n-2}
\end{aligned}$$

$\sec^2x$ is the derivative of $\tan x$, so let $u = \tan x$. The limits become 0 and 1, and the first integral is $\displaystyle\int_0^1u^{n-2}\,du = \frac{1}{n - 1}$. So

$$I_n = \frac{1}{n - 1} - I_{n-2} \qquad (n \ge 2)$$

The ground is $I_0 = \dfrac{\pi}{4}$. Then $I_2 = 1 - \dfrac{\pi}{4}$, and

$$I_4 = \frac13 - \left(1 - \frac{\pi}{4}\right) = \mathbf{\frac{\pi}{4} - \frac23} \approx 0.119$$

![Curves of tan²x and tan⁴x from 0 to π/4. The area under tan²x is 0.215 and the area under tan⁴x is 0.119.](../../images/reduc-ex7.svg)

## Common pitfalls and traps
<!-- bite: 1da80491-0835-4c97-ac90-331b9ce72a90 -->

1. **Using the wrong ground.** For sine and cosine, an even power ends in $\dfrac{\pi}{2}$ and an odd one doesn't.
2. **Going below the ground.** The rule $I_n = \dfrac{n-1}{n}I_{n-2}$ works only for $n \ge 2$. Never use it on $I_1$ or $I_0$.
3. **Using the short sine rule with other limits.** The finished part disappears only from 0 to $\dfrac{\pi}{2}$. For any other limits, use the full formula.
4. **Losing the bracket.** In $I_3 = x^3e^x - 3I_2$, the 3 multiplies **everything** in $I_2$.
5. **Not moving $I_n$ to the left** when it turns up on the right. You aren't going in circles; it is an equation to solve.

## Check your understanding
<!-- bite: cedd4dbc-ef6f-485d-849b-ea7ec39d7f74 -->

1. <!-- q: mcq id="bdfc27fa" -->
   If $I_n = \int x^n\cos x\,dx$, what is $I_2$?

   - [ ] $2\int x\cos x\,dx$
   - [x] $\int x^2\cos x\,dx$
   - [ ] $\int x\cos 2x\,dx$
   - [ ] $\int \cos^2x\,dx$

   <details><summary>Answer</summary>

   The small number takes the place of $n$, and here $n$ is the power of $x$.

   </details>

2. <!-- q: gap id="79f64641" answers="7;8;6" -->
   From 0 to $\dfrac{\pi}{2}$, the rule $I_n = \dfrac{n - 1}{n}I_{n-2}$ gives $I_8 = \dfrac{?}{?}I_?$. The missing numbers are ___, ___ and ___.

   <details><summary>Answer</summary>

   Put $n = 8$: $\dfrac{8 - 1}{8} = \dfrac78$, and $8 - 2 = 6$. So $I_8 = \dfrac78I_6$.

   </details>

3. <!-- q: open id="d5d8f154" -->
   Without working anything out, how do you know that $\displaystyle\int_0^{\pi/2}\sin^9x\,dx$ has no $\pi$ in its answer, but $\displaystyle\int_0^{\pi/2}\sin^{10}x\,dx$ has?

   <details><summary>Answer</summary>

   The rule goes down by 2 each time. From 9 you land on 7, 5, 3 and then $I_1 = 1$, which has no $\pi$. From 10 you land on 8, 6, 4, 2 and then $I_0 = \dfrac{\pi}{2}$, which has.

   </details>

4. <!-- q: mcq id="58138aad" -->
   Building a formula for $\int (\ln x)^n\,dx$ by parts, which choice brings the power down?

   - [x] $u = (\ln x)^n$ and $dv = dx$
   - [ ] $u = 1$ and $dv = (\ln x)^n\,dx$
   - [ ] $u = x$ and $dv = \ln x\,dx$
   - [ ] $u = n$ and $dv = (\ln x)\,dx$

   <details><summary>Answer</summary>

   $u$ is differentiated, and differentiating $(\ln x)^n$ gives $n(\ln x)^{n-1} \cdot \dfrac1x$. The power fell by one. The $\dfrac1x$ then cancels with $v = x$.

   </details>

## Check your understanding: worked problems
<!-- bite: c3b098e4-7152-4e9e-99a4-8b18080b403b -->

1. <!-- q: mcq id="3bded885" -->
   What is $\displaystyle\int_0^{\pi/2}\cos^3x\,dx$?

   - [ ] $\dfrac{\pi}{3}$
   - [x] $\dfrac23$
   - [ ] $\dfrac13$
   - [ ] $\dfrac{3\pi}{16}$

   <details><summary>Answer</summary>

   $I_3 = \dfrac23I_1$, and $I_1 = 1$. So it is $\dfrac23$. The power is odd, so there is no $\pi$.

   </details>

2. <!-- q: exact id="846cb85c" answer="0.5890" tolerance="0.001" -->
   Work out $\displaystyle\int_0^{\pi/2}\sin^4x\,dx$, to 4 decimal places.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   I_4 &= \frac34I_2 &&\text{use the rule on } I_2 \\
   &= \frac34 \cdot \frac12I_0 &&\text{put } I_0 = \tfrac{\pi}{2} \\
   &= \frac34 \cdot \frac12 \cdot \frac{\pi}{2} &&\text{multiply} \\
   &= \frac{3\pi}{16} = \mathbf{0.5890}
   \end{aligned}$$

   </details>

3. <!-- q: open id="5384767d" -->
   Let $I_n = \displaystyle\int_1^e(\ln x)^n\,dx$. Show that $I_n = e - nI_{n-1}$, and use it to find $I_2$.

   <details><summary>Answer</summary>

   Choose $u = (\ln x)^n$ and $dv = dx$. Then $du = \dfrac{n(\ln x)^{n-1}}{x}\,dx$ and $v = x$.

   $$\begin{aligned}
   I_n &= \Big[x(\ln x)^n\Big]_1^e - \int_1^ex \cdot \frac{n(\ln x)^{n-1}}{x}\,dx &&\text{cancel } x \\
   &= \Big[x(\ln x)^n\Big]_1^e - n\int_1^e(\ln x)^{n-1}\,dx &&\text{put the limits in: } \ln e = 1,\ \ln 1 = 0 \\
   &= e - nI_{n-1}
   \end{aligned}$$

   The ground is $I_0 = \displaystyle\int_1^e1\,dx = e - 1$. Then $I_1 = e - (e - 1) = 1$, and $I_2 = e - 2(1) = \mathbf{e - 2} \approx 0.718$.

   </details>

4. <!-- q: open id="a1c4e4e2" -->
   Let $I_n = \int x^ne^{2x}\,dx$. Build a reduction formula for it, and find $I_1$.

   <details><summary>Answer</summary>

   Choose $u = x^n$ and $dv = e^{2x}\,dx$. Then $du = nx^{n-1}\,dx$ and $v = \dfrac{e^{2x}}{2}$.

   $$\begin{aligned}
   I_n &= \frac{x^ne^{2x}}{2} - \int \frac{e^{2x}}{2} \cdot nx^{n-1}\,dx &&\text{take } \tfrac{n}{2} \text{ outside} \\
   &= \frac{x^ne^{2x}}{2} - \frac{n}{2}I_{n-1}
   \end{aligned}$$

   $I_0 = \dfrac{e^{2x}}{2}$, so $I_1 = \dfrac{xe^{2x}}{2} - \dfrac12 \cdot \dfrac{e^{2x}}{2} = \mathbf{\dfrac{xe^{2x}}{2} - \dfrac{e^{2x}}{4} + C}$.

   </details>

## Flashcards
<!-- bite: b05bd438-0a1d-4a23-b49c-6117a9f82180 -->

1. <!-- card: id="78776475" --> What is a reduction formula?

   <details><summary>Answer</summary>

   An equation that gives an integral with a power $n$ using the same integral with a lower power.

   </details>

2. <!-- card: id="27136c1f" --> Which method builds most reduction formulas?

   <details><summary>Answer</summary>

   Integration by parts, with $u$ as the part that has the power.

   </details>

3. <!-- card: id="0d21f11e" --> What is the rule for $\displaystyle\int_0^{\pi/2}\sin^nx\,dx$?

   <details><summary>Answer</summary>

   $I_n = \dfrac{n - 1}{n}I_{n-2}$, for $n \ge 2$. It is the same for cosine.

   </details>

4. <!-- card: id="b7b4c7d3" --> For $\displaystyle\int_0^{\pi/2}\sin^nx\,dx$, what are $I_0$ and $I_1$?

   <details><summary>Answer</summary>

   $I_0 = \dfrac{\pi}{2}$ and $I_1 = 1$.

   </details>

5. <!-- card: id="2a4b74f8" --> $I_n$ turns up on the right-hand side too. What do you do?

   <details><summary>Answer</summary>

   Move it to the left, collect the $I_n$ terms, and solve.

   </details>

## Before moving on
<!-- bite: 1da18d71-b442-4cd5-8918-04e19a61dd54 -->

You are done when you can, with the lesson closed:

- [ ] Build the formula for $\int x^ne^x\,dx$.
- [ ] Find $\int_0^{\pi/2}\sin^5x\,dx$ in one line.
- [ ] Explain why even and odd powers end differently.

Look back at $\int_0^{\pi/2}\sin^5x\,dx = \dfrac{8}{15}$. The curve goes up from 0 to 1, but its area is the same as a flat box of some height in between. **Next:** [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]], which finds that height, the average value of the curve.

## Related
<!-- bite: fc35ffdf-f398-4fad-842c-93afc8f92a78 -->

- [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]]
- [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables and Special Methods]]

## About this lesson
<!-- bite: 26646592-0a02-4ec1-a085-bdd7f595f72e -->

**Level:** Foundation. **Covers:** building a reduction formula by parts and by an identity, using one with and without limits, and powers of sine and cosine from 0 to π/2. Every number is checked, and every picture drawn, by `scripts/diagrams/calculus_100.py`.
