---
id: 2438768a-25a4-4465-9168-9038d680fe1b
---

# Change of Variables and Special Methods

**Integration by substitution swaps a messy part of an integral for a single letter, so that a hard integral turns into an easy one.**

## Before you start
<!-- bite: 5b4c7a62-63c0-43b5-8074-27b9908d6131 -->

- You can integrate powers, $\frac1x$, $e^x$, sine and cosine: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]].
- You can use the chain rule: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

**What you will be able to do after this lesson:**

1. Spot the part of an integral to swap for $u$.
2. Change $dx$ and the limits, as well as the function.
3. Use the special swaps for $\sqrt{a^2 - x^2}$ and $a^2 + x^2$.

## What substitution is
<!-- bite: 4191d10f-02ff-4157-a9dc-ab96bc06d0a4 -->

You know that $\int x^3\,dx = \dfrac{x^4}{4} + C$. But what about $\int 2x(x^2 + 1)^3\,dx$? You could open the bracket and integrate every term. With a power of 3 that is annoying. With a power of 30, forget it.

Look again. The messy part is $x^2 + 1$, and its derivative, $2x$, is sitting right there beside it. If we call $x^2 + 1$ by one letter, $u$, the whole thing becomes $\int u^3\,du$, and you already know that one.

> **Integration by substitution is a method that replaces part of an integral with a new variable, turning it into an integral that is easier to evaluate.** It is also called a **change of variables**.

Nothing scary there. A **variable** is a letter that stands for a number, and **evaluate** means "work out". So we change the letter, work it out, and change back.

## Think of it like this
<!-- bite: d6b2c083-7340-49f4-9ad2-1e5dd5e004c0 -->

You are in Cotonou, and all the prices are in CFA francs. Your head only works in naira. So you change every price to naira, do your sums, and at the end change the answer back.

Two warnings from the market:

- You must change **every** price. If you add naira to francs, you get nonsense. In the same way, no $x$ may stay behind once you move to $u$.
- One franc isn't one naira, so you need the exchange rate. In an integral, the exchange rate is $\dfrac{du}{dx}$.

**Where the picture stops matching.** A money rate is the same for every price. Here the "rate" $\dfrac{du}{dx}$ can change as $x$ changes.

## Why dx must change too
<!-- bite: 5758b422-4a1f-43e9-a0ff-b09360564095 -->

An integral adds up thin strips, and $dx$ is the width of a strip. When you go from $x$ to $u$, the strips get wider or narrower.

Take $u = 2x$. When $x$ goes from 0 to 3, $u$ goes from 0 to 6: every width doubles. So $du = 2\,dx$, or $dx = \dfrac{du}{2}$. If you forget the half, your area comes out twice too big.

![Two shaded areas. On the left, y = 2x from x = 0 to 3 has area 9. On the right, y = u from u = 0 to 6 has the same height but twice the width, so its area is 18. Half of it is 9.](../../images/subst-stretch.svg)

## The rule for changing dx
<!-- bite: 08d6e1fe-1c4c-4b19-8975-30e9b6c32209 -->

Differentiate your swap. If $u = g(x)$, then $\dfrac{du}{dx} = g'(x)$, and we write

$$du = g'(x)\,dx$$

For example, if $u = x^2 + 1$, then $\dfrac{du}{dx} = 2x$, so $du = 2x\,dx$.

## Why it works
<!-- bite: 1f8a6d6c-7f47-45c7-b24d-b78d971762bc -->

It is the **chain rule**, read backwards. The chain rule says:

$$\frac{d}{dx}F(g(x)) = F'(g(x)) \times g'(x)$$

So when you see something of a bracket, multiplied by the derivative of that bracket, it came from a chain rule. Integrating takes you back:

$$\int f(g(x))\,g'(x)\,dx = \int f(u)\,du \qquad\text{where } u = g(x)$$

In words: "a function of the inside, times the derivative of the inside" becomes "the function of $u$".

## The steps
<!-- bite: 7a973173-45d4-4b8e-b490-63c49d703fbd -->

1. **Choose $u$.** Pick the inside part: what is in the bracket, under the root, in the power, or at the bottom.
2. **Differentiate** to get $\dfrac{du}{dx}$, and rearrange for $dx$.
3. **Swap everything.** No $x$ may be left.
4. **Integrate** in $u$.
5. **Go back.** Put the inside part back in place of $u$. For an integral with limits, change the limits instead, and stay in $u$.

**How do you know that you chose a good $u$?** The leftover $x$'s cancel. If they don't, try another one. Nobody guesses right every time.

## Worked example 1: a power of a bracket
<!-- bite: cbf6b70b-23e6-4793-8d87-4988a82dccea -->

**Find $\int 2x(x^2 + 1)^3\,dx$.**

Choose $u = x^2 + 1$. Then $\dfrac{du}{dx} = 2x$, so $dx = \dfrac{du}{2x}$.

$$\begin{aligned}
\int 2x(x^2 + 1)^3\,dx &= \int 2x \cdot u^3 \cdot \frac{du}{2x} &&\text{cancel } 2x \\
&= \int u^3\,du &&\text{integrate} \\
&= \frac{u^4}{4} + C &&\text{put } x^2 + 1 \text{ back} \\
&= \mathbf{\frac{(x^2 + 1)^4}{4} + C}
\end{aligned}$$

**Check.** Differentiate it: $\dfrac{4(x^2 + 1)^3}{4} \times 2x = 2x(x^2 + 1)^3$ ✓. This check takes ten seconds, and it never lies.

![A flow of four boxes: 2x(x² + 1)³ dx, then swap to u³ du, then integrate to u⁴/4, then swap back to (x² + 1)⁴/4.](../../images/subst-flow.svg)

## Worked example 2: a straight line inside
<!-- bite: 5de1befa-a063-454c-a5ac-c7cdf25ce4ec -->

**Find $\int (3x + 2)^5\,dx$.**

Choose $u = 3x + 2$. Then $\dfrac{du}{dx} = 3$, so $dx = \dfrac{du}{3}$.

$$\begin{aligned}
\int (3x + 2)^5\,dx &= \int u^5 \cdot \frac{du}{3} &&\text{take } \tfrac13 \text{ outside} \\
&= \frac13\int u^5\,du &&\text{integrate} \\
&= \frac13 \cdot \frac{u^6}{6} + C &&\text{multiply} \\
&= \frac{u^6}{18} + C &&\text{put } 3x + 2 \text{ back} \\
&= \mathbf{\frac{(3x + 2)^6}{18} + C}
\end{aligned}$$

**A shortcut to keep.** When the inside is a straight line $ax + b$, integrate as usual and **divide by $a$**. So $\int e^{2x}\,dx = \dfrac{e^{2x}}{2} + C$ and $\int \cos 5x\,dx = \dfrac{\sin 5x}{5} + C$. It works only for straight lines.

## Worked example 3: the top is the derivative of the bottom
<!-- bite: 312f516d-fb78-41a8-917d-37085396c4bf -->

**Find $\int \dfrac{x}{x^2 + 1}\,dx$.**

Choose the bottom: $u = x^2 + 1$. Then $dx = \dfrac{du}{2x}$.

$$\begin{aligned}
\int \frac{x}{x^2 + 1}\,dx &= \int \frac{x}{u} \cdot \frac{du}{2x} &&\text{cancel } x \\
&= \frac12\int \frac1u\,du &&\text{integrate} \\
&= \frac12\ln|u| + C &&\text{put } x^2 + 1 \text{ back} \\
&= \mathbf{\frac12\ln(x^2 + 1) + C}
\end{aligned}$$

The upright lines went away because $x^2 + 1$ is always positive.

**The pattern:** $\displaystyle\int \frac{g'(x)}{g(x)}\,dx = \ln|g(x)| + C$. Here the top was half of the derivative, so we got a half. The same pattern gives $\int \tan x\,dx$: write it as $\int \dfrac{\sin x}{\cos x}\,dx$, where the top is **minus** the derivative of the bottom. So it is $-\ln|\cos x| + C$.

## Worked example 4: change the limits
<!-- bite: 6f94f2f2-53c0-413d-9d9a-e8abea2f9295 -->

**Find $\displaystyle\int_0^2 xe^{x^2}\,dx$.**

Choose $u = x^2$. Then $dx = \dfrac{du}{2x}$. The limits 0 and 2 are values of $x$, so change them as well:

- When $x = 0$, $u = 0^2 = 0$.
- When $x = 2$, $u = 2^2 = 4$.

$$\begin{aligned}
\int_0^2 xe^{x^2}\,dx &= \int_0^4 x e^u \cdot \frac{du}{2x} &&\text{cancel } x \\
&= \frac12\int_0^4 e^u\,du &&\text{integrate} \\
&= \frac12\Big[e^u\Big]_0^4 &&\text{put the limits in} \\
&= \frac12(e^4 - e^0) &&e^0 = 1 \\
&= \frac12(e^4 - 1) \approx \mathbf{26.80}
\end{aligned}$$

Because the limits are now in $u$, there is no need to go back to $x$.

![Two shaded areas that are equal. On the left, y = xe^(x²) from x = 0 to 2. On the right, y = half of e^u from u = 0 to 4. Both have area 26.80.](../../images/subst-limits.svg)

## Worked example 5: when an x is left over
<!-- bite: e6037ced-eaaf-4794-a369-bb3a413aaa02 -->

**Find $\displaystyle\int_0^3 x\sqrt{x + 1}\,dx$.**

Choose $u = x + 1$. Then $du = dx$, and the limits become 1 and 4. But there is still an $x$ in front. Get it from the swap itself: $x = u - 1$.

$$\begin{aligned}
\int_0^3 x\sqrt{x + 1}\,dx &= \int_1^4 (u - 1)\,u^{1/2}\,du &&\text{open the bracket} \\
&= \int_1^4 \left(u^{3/2} - u^{1/2}\right)du &&\text{integrate} \\
&= \left[\frac25u^{5/2} - \frac23u^{3/2}\right]_1^4 &&\text{put the limits in} \\
&= \left(\frac{64}{5} - \frac{16}{3}\right) - \left(\frac25 - \frac23\right) &&\text{group the fifths and the thirds} \\
&= \frac{62}{5} - \frac{14}{3} &&\text{subtract} \\
&= \mathbf{\frac{116}{15}} \approx 7.73
\end{aligned}$$

For the top limit, $4^{5/2}$ means $(\sqrt4)^5 = 2^5 = 32$, and $4^{3/2} = 2^3 = 8$.

![The curve y = x√(x + 1) from 0 to 3, with the area under it, 7.73, shaded.](../../images/subst-leftover.svg)

## Worked example 6: powers of sine and cosine
<!-- bite: 16e261c3-374a-405c-9ce5-2fa5f5e654fc -->

**Find $\int \sin^2 x \cos x\,dx$.**

$\sin^2 x$ means $(\sin x)^2$. The inside is $\sin x$, and its derivative, $\cos x$, is waiting beside it. Choose $u = \sin x$, so $dx = \dfrac{du}{\cos x}$.

$$\begin{aligned}
\int \sin^2 x \cos x\,dx &= \int u^2 \cos x \cdot \frac{du}{\cos x} &&\text{cancel } \cos x \\
&= \int u^2\,du &&\text{integrate} \\
&= \frac{u^3}{3} + C &&\text{put } \sin x \text{ back} \\
&= \mathbf{\frac{\sin^3 x}{3} + C}
\end{aligned}$$

**What if there is no $\cos x$ to help?** For $\sin^3 x$, break one off and use $\sin^2 x = 1 - \cos^2 x$. Then $\sin^3 x = (1 - \cos^2 x)\sin x$, and $u = \cos x$ does the job. For $\cos^2 x$ or $\sin^2 x$ alone, use the double-angle rules:

$$\cos^2 x = \frac{1 + \cos 2x}{2} \qquad \sin^2 x = \frac{1 - \cos 2x}{2}$$

## Special swap 1: the square root of a² − x²
<!-- bite: c3f3f273-a03c-412d-9f73-f70dddbf2e64 -->

Sometimes no part of the integral is the derivative of another part. For $\sqrt{a^2 - x^2}$, we go the other way and put something **more** complicated in place of $x$: let $x = a\sin\theta$.

Why sine? Because of Pythagoras. Draw a right-angled triangle whose longest side is $a$, with one side $x$. The other side is then $\sqrt{a^2 - x^2}$, and it is also $a\cos\theta$. The root disappears.

![A right-angled triangle with longest side a, the side opposite the angle θ equal to x, and the side beside it equal to √(a² − x²). So x = a sin θ and √(a² − x²) = a cos θ.](../../images/subst-triangle.svg)

## The three changes for √(a² − x²)
<!-- bite: 077344e1-511e-4559-b307-5530b09879a3 -->

- $x = a\sin\theta$
- $dx = a\cos\theta\,d\theta$
- $\sqrt{a^2 - x^2} = a\cos\theta$, because $a^2 - a^2\sin^2\theta = a^2\cos^2\theta$

## Worked example 7: a quarter of a circle
<!-- bite: 32cec556-8768-43d0-a195-e67c995aaed3 -->

**Find $\displaystyle\int_0^2 \sqrt{4 - x^2}\,dx$.**

Here $a = 2$, so $x = 2\sin\theta$, $dx = 2\cos\theta\,d\theta$ and the root is $2\cos\theta$. For the limits: $x = 0$ gives $\theta = 0$, and $x = 2$ gives $\sin\theta = 1$, so $\theta = \dfrac{\pi}{2}$.

$$\begin{aligned}
\int_0^2 \sqrt{4 - x^2}\,dx &= \int_0^{\pi/2} 2\cos\theta \cdot 2\cos\theta\,d\theta &&\text{multiply} \\
&= \int_0^{\pi/2} 4\cos^2\theta\,d\theta &&\text{use } \cos^2\theta = \tfrac{1 + \cos 2\theta}{2} \\
&= \int_0^{\pi/2} (2 + 2\cos 2\theta)\,d\theta &&\text{integrate} \\
&= \Big[2\theta + \sin 2\theta\Big]_0^{\pi/2} &&\text{put the limits in} \\
&= (\pi + 0) - (0 + 0) &&\text{subtract} \\
&= \boldsymbol{\pi}
\end{aligned}$$

**Check with a picture.** $y = \sqrt{4 - x^2}$ is a circle of radius 2. From 0 to 2 we have a quarter of it, and $\dfrac14\pi(2)^2 = \pi$ ✓.

![The quarter circle y = √(4 − x²) from x = 0 to 2, shaded, with area π.](../../images/subst-circle.svg)

## Special swap 2: a² + x² at the bottom
<!-- bite: 8a1929da-6c69-4dcc-b43d-8d7e3b6c2217 -->

For $a^2 + x^2$, use $x = a\tan\theta$. It works because $1 + \tan^2\theta = \sec^2\theta$, where $\sec\theta$ means $\dfrac{1}{\cos\theta}$. Also, the derivative of $\tan\theta$ is $\sec^2\theta$, so $dx = a\sec^2\theta\,d\theta$.

**Worked example 8: find $\displaystyle\int_0^1 \frac{1}{1 + x^2}\,dx$.**

Here $a = 1$. $x = 0$ gives $\theta = 0$, and $x = 1$ gives $\tan\theta = 1$, so $\theta = \dfrac{\pi}{4}$.

$$\begin{aligned}
\int_0^1 \frac{1}{1 + x^2}\,dx &= \int_0^{\pi/4} \frac{\sec^2\theta}{1 + \tan^2\theta}\,d\theta &&\text{the bottom is } \sec^2\theta \\
&= \int_0^{\pi/4} 1\,d\theta &&\text{integrate} \\
&= \Big[\theta\Big]_0^{\pi/4} &&\text{put the limits in} \\
&= \mathbf{\frac{\pi}{4}} \approx 0.785
\end{aligned}$$

![The curve y = 1/(1 + x²) from 0 to 1, falling from 1 to 0.5, with the area under it shaded: π/4, about 0.785.](../../images/subst-arctan.svg)

The general result is worth knowing by heart. Here $\tan^{-1}$ means "the angle whose tangent is":

$$\int \frac{1}{a^2 + x^2}\,dx = \frac1a\tan^{-1}\frac{x}{a} + C$$

## Special swap 3: the half-angle
<!-- bite: 1b64175d-ff57-43f1-811c-f5e203de6983 -->

When sine or cosine sits at the **bottom** of a fraction, as in $\dfrac{1}{1 + \cos x}$, let $t = \tan\dfrac{x}{2}$. Everything then turns into plain fractions in $t$:

$$dx = \frac{2}{1 + t^2}\,dt \qquad \cos x = \frac{1 - t^2}{1 + t^2} \qquad \sin x = \frac{2t}{1 + t^2}$$

**Worked example 9: find $\int \dfrac{1}{1 + \cos x}\,dx$.** First tidy the bottom:

$$\begin{aligned}
1 + \cos x &= 1 + \frac{1 - t^2}{1 + t^2} &&\text{put them over one bottom} \\
&= \frac{1 + t^2 + 1 - t^2}{1 + t^2} &&\text{add the top} \\
&= \frac{2}{1 + t^2}
\end{aligned}$$

Dividing by a fraction is multiplying by it upside down:

$$\begin{aligned}
\int \frac{1}{1 + \cos x}\,dx &= \int \frac{1 + t^2}{2} \cdot \frac{2}{1 + t^2}\,dt &&\text{cancel} \\
&= \int 1\,dt &&\text{integrate} \\
&= t + C &&\text{put } \tan\tfrac{x}{2} \text{ back} \\
&= \mathbf{\tan\frac{x}{2} + C}
\end{aligned}$$

## Which method should you try?
<!-- bite: 72e49635-4f07-4a01-bfc6-71d57be7d46e -->

| What you see | Try |
|---|---|
| A bracket, root or power, with the derivative of its inside nearby | $u$ = the inside |
| A fraction whose top is the derivative of its bottom | $u$ = the bottom |
| $\sqrt{a^2 - x^2}$ | $x = a\sin\theta$ |
| $a^2 + x^2$ at the bottom | $x = a\tan\theta$ |
| Sine or cosine at the bottom | $t = \tan\frac{x}{2}$ |
| Two different things multiplied, such as $x\cos x$ | integration by parts |
| A fraction whose bottom factorises | partial fractions |

## Common pitfalls and traps
<!-- bite: c994b371-fa70-4d34-94a5-5739885e4e7c -->

1. **Swapping the function but not $dx$.** $\int (3x + 2)^5\,dx$ is not $\dfrac{(3x + 2)^6}{6}$. The $3$ is missing.
2. **Leaving an $x$ behind.** Letters can't be mixed. Cancel it, or write it in terms of $u$.
3. **Putting the old limits into the new letter.** If the integral is in $u$, the limits must be values of $u$.
4. **Taking an $x$ outside the integral.** Only plain numbers can go outside.
5. **Forgetting to go back to $x$** when there are no limits.
6. **Forgetting $+ C$.**

## Check your understanding
<!-- bite: 02eb2eb3-35e4-4e61-b902-7d12ab1f4705 -->

1. <!-- q: mcq id="40b030eb" -->
   Which is the best choice of $u$ for $\int x^2\sqrt{x^3 + 5}\,dx$?

   - [ ] $u = x^2$
   - [ ] $u = \sqrt{x}$
   - [x] $u = x^3 + 5$
   - [ ] $u = x$

   <details><summary>Answer</summary>

   $x^3 + 5$ is the inside of the root, and its derivative, $3x^2$, is nearly there already. The $x^2$ will cancel.

   </details>

2. <!-- q: gap id="8092e1db" answers="1;10" -->
   In $\displaystyle\int_0^3 2x(x^2 + 1)^4\,dx$ with $u = x^2 + 1$, the new limits are ___ and ___.

   <details><summary>Answer</summary>

   At $x = 0$, $u = 0 + 1 = 1$. At $x = 3$, $u = 9 + 1 = 10$.

   </details>

3. <!-- q: open id="fe9a1df5" -->
   A student writes $\int \cos 4x\,dx = \sin 4x + C$. Show that it is wrong by differentiating, and give the right answer.

   <details><summary>Answer</summary>

   The derivative of $\sin 4x$ is $4\cos 4x$, by the chain rule. That is four times too big. So the right answer is $\dfrac{\sin 4x}{4} + C$, whose derivative is $\cos 4x$.

   </details>

4. <!-- q: mcq id="bfe2a46f" -->
   Which swap gets rid of the root in $\displaystyle\int \frac{1}{\sqrt{25 - x^2}}\,dx$?

   - [x] $x = 5\sin\theta$
   - [ ] $x = 25\sin\theta$
   - [ ] $x = 5\tan\theta$
   - [ ] $u = 25 - x$

   <details><summary>Answer</summary>

   $a^2 = 25$, so $a = 5$. With $x = 5\sin\theta$, the root becomes $5\cos\theta$.

   </details>

## Check your understanding: worked problems
<!-- bite: 3faaf05d-2381-4be5-8104-696acf244278 -->

1. <!-- q: exact id="9659b564" answer="156" -->
   Work out $\displaystyle\int_0^1 4(4x + 1)^3\,dx$.

   <details><summary>Answer</summary>

   Let $u = 4x + 1$, so $du = 4\,dx$. The limits become 1 and 5.

   $$\begin{aligned}
   \int_0^1 4(4x + 1)^3\,dx &= \int_1^5 u^3\,du &&\text{integrate} \\
   &= \left[\frac{u^4}{4}\right]_1^5 &&\text{put the limits in} \\
   &= \frac{625}{4} - \frac14 &&\text{subtract} \\
   &= \mathbf{156}
   \end{aligned}$$

   </details>

2. <!-- q: mcq id="a0e67773" -->
   What is $\displaystyle\int \frac{6x}{3x^2 + 4}\,dx$?

   - [x] $\ln(3x^2 + 4) + C$
   - [ ] $6\ln(3x^2 + 4) + C$
   - [ ] $\dfrac{3x^2}{(3x^2 + 4)^2} + C$
   - [ ] $\dfrac{1}{6x}\ln(3x^2 + 4) + C$

   <details><summary>Answer</summary>

   The top, $6x$, is exactly the derivative of the bottom, so the answer is $\ln$ of the bottom.

   </details>

3. <!-- q: exact id="ee3f2cc7" answer="0.25" tolerance="0.001" -->
   Work out $\displaystyle\int_0^{\pi/2} \sin^3 x\cos x\,dx$.

   <details><summary>Answer</summary>

   Let $u = \sin x$. The limits become $\sin 0 = 0$ and $\sin\dfrac{\pi}{2} = 1$.

   $$\int_0^1 u^3\,du = \left[\frac{u^4}{4}\right]_0^1 = \mathbf{\frac14}$$

   </details>

4. <!-- q: open id="2cd579f5" -->
   Find $\displaystyle\int_0^3 \frac{1}{9 + x^2}\,dx$. Leave $\pi$ in your answer.

   <details><summary>Answer</summary>

   $a^2 = 9$, so $a = 3$.

   $$\begin{aligned}
   \int_0^3 \frac{1}{9 + x^2}\,dx &= \left[\frac13\tan^{-1}\frac{x}{3}\right]_0^3 &&\text{put the limits in} \\
   &= \frac13\left(\tan^{-1}1 - \tan^{-1}0\right) &&\text{find the angles} \\
   &= \frac13\left(\frac{\pi}{4} - 0\right) &&\text{multiply} \\
   &= \mathbf{\frac{\pi}{12}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: a950ef73-399c-4bbe-94eb-f2b5e02ad57e -->

1. <!-- card: id="85907b66" --> Which rule of differentiation does substitution undo?

   <details><summary>Answer</summary>

   The chain rule.

   </details>

2. <!-- card: id="7623d266" --> If $u = g(x)$, what is $du$?

   <details><summary>Answer</summary>

   $du = g'(x)\,dx$.

   </details>

3. <!-- card: id="4b5507aa" --> What must you do to the limits when you change from $x$ to $u$?

   <details><summary>Answer</summary>

   Put each one into $u = g(x)$, so that they become values of $u$.

   </details>

4. <!-- card: id="05488571" --> What do you put in place of $x$ for $\sqrt{a^2 - x^2}$?

   <details><summary>Answer</summary>

   $x = a\sin\theta$. The root becomes $a\cos\theta$.

   </details>

5. <!-- card: id="4e058b0b" --> What is $\displaystyle\int \frac{1}{a^2 + x^2}\,dx$?

   <details><summary>Answer</summary>

   $\dfrac1a\tan^{-1}\dfrac{x}{a} + C$.

   </details>

## Before moving on
<!-- bite: 426b01e9-bbe6-490b-9ced-c44c92b11891 -->

You are done when you can, with the lesson closed:

- [ ] Find $\int 2x(x^2 + 1)^3\,dx$ and check it by differentiating.
- [ ] Change the limits in $\int_0^2 xe^{x^2}\,dx$.
- [ ] Say which swap to use for $\sqrt{4 - x^2}$, and why.

So far, every integral with limits has stopped at an ordinary number. What if the strip under the curve never ends? **Next:** [[mathematics/06-calculus/03-calculus-2/05-improper-integrals|Improper Integrals]], where a shape with no end can still have a finite area.

## Related
<!-- bite: 72191824-4a8f-4397-8aa3-de5e7f080f88 -->

- [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]]
- [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]]

## About this lesson
<!-- bite: 18c7a4ab-0ba2-42bd-bc25-b54f26ffb93a -->

**Level:** Foundation. **Covers:** substitution with and without limits, powers of sine and cosine, and the sine, tangent and half-angle substitutions. Every number is checked, and every picture drawn, by `scripts/diagrams/calculus_100.py`.
