---
id: 3592055f-adb4-498a-b771-34ee78006200
---

# The Factor Formulae

**Two sines added together can always be written as a sine times a cosine.**

## Before you start
<!-- bite: 52efdcb3-fa6e-4014-b4c9-0c8a08193ef1 -->

- You know the addition formulas, such as $\sin(A + B) = \sin A\cos B + \cos A\sin B$, and you can solve $\cos\theta = 0$: [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]].

**What you will be able to do after this lesson:**

1. Turn a sum or difference of sines or cosines into a product.
2. Use that to solve an equation such as $\sin 3\theta + \sin\theta = 0$.
3. Use it to prove an identity.

## What the factor formulae are
<!-- bite: 239534d2-66af-419b-a1b4-c231cb091aaf -->

In algebra, $x^2 + 5x + 6 = 0$ is hard to look at, but $(x + 2)(x + 3) = 0$ is easy, because one of the brackets must be 0. Factorising turned a sum into a product.

Can we do the same to $\sin 3\theta + \sin\theta$? Yes, and the four rules for it are called the **factor formulae**. (Some books call them the **sum-to-product formulae**.) First, one of them, built from what you already know. Add the two sine formulas:

$$\begin{aligned}
\sin(A + B) + \sin(A - B) &= \sin A\cos B + \cos A\sin B + \sin A\cos B - \cos A\sin B &&\text{the } \cos A\sin B \text{ terms cancel} \\
&= \sin A\cos B + \sin A\cos B &&\text{collect like terms} \\
&= 2\sin A\cos B
\end{aligned}$$

A sum on the left, a product on the right. That's the whole trick.

## Halfway and half the gap
<!-- bite: 6bc99de1-71cc-4ef6-b0db-89f464a1a9ff -->

In a question you are given the two angles, not $A$ and $B$. So call them $P = A + B$ and $Q = A - B$.

- Add them: $P + Q = 2A$, so $A = \dfrac{P + Q}{2}$. That is the angle **halfway** between them.
- Subtract them: $P - Q = 2B$, so $B = \dfrac{P - Q}{2}$. That is **half the gap** between them.

![A number line with 15° and 75° marked. Halfway between them is 45°, and half the gap is 30°.](../../images/trig-factor-half.svg)

For 75° and 15°, halfway is 45° and half the gap is 30°. Every factor formula uses these two angles and nothing else.

## The four formulae
<!-- bite: 9eacb953-d1c1-43e0-ba5d-f33d5683bd58 -->

> **$\sin P + \sin Q = 2\sin\dfrac{P + Q}{2}\cos\dfrac{P - Q}{2}$**
>
> **$\sin P - \sin Q = 2\cos\dfrac{P + Q}{2}\sin\dfrac{P - Q}{2}$**
>
> **$\cos P + \cos Q = 2\cos\dfrac{P + Q}{2}\cos\dfrac{P - Q}{2}$**
>
> **$\cos P - \cos Q = -2\sin\dfrac{P + Q}{2}\sin\dfrac{P - Q}{2}$**

The first came from adding the two sine formulas. The second comes from subtracting them, and the last two from adding and subtracting the cosine ones.

**Watch the last one.** It is the only one with a minus in front.

## Worked example 1: an exact value
<!-- bite: ddc6503b-dc0c-4d1a-aa05-bf547044b6a8 -->

**Find $\sin 75° + \sin 15°$ exactly.**

What we know: $P = 75°$ and $Q = 15°$. Halfway is $\dfrac{75 + 15}{2} = 45°$, and half the gap is $\dfrac{75 - 15}{2} = 30°$.

$$\begin{aligned}
\sin P + \sin Q &= 2\sin\frac{P + Q}{2}\cos\frac{P - Q}{2} &&\text{put the values in} \\
&= 2\sin 45°\cos 30° &&\text{use the exact values} \\
&= 2 \times \frac{\sqrt2}{2} \times \frac{\sqrt3}{2} &&\text{multiply} \\
&= \mathbf{\frac{\sqrt6}{2}}
\end{aligned}$$

As a decimal that is 1.2247, and a calculator gives the same for $\sin 75° + \sin 15°$ ✓.

![A number line with 15° and 75° marked. Halfway between them is 45°, and half the gap is 30°.](../../images/trig-factor-half.svg)

## Worked example 2: an equation with sines
<!-- bite: 8628d234-cc87-4d07-a7fa-04cb3e852282 -->

**Solve $\sin 3\theta + \sin\theta = 0$ for $0° \le \theta \le 180°$.**

What we know: $P = 3\theta$ and $Q = \theta$. Halfway is $\dfrac{4\theta}{2} = 2\theta$, and half the gap is $\dfrac{2\theta}{2} = \theta$.

$$\begin{aligned}
\sin 3\theta + \sin\theta &= 0 &&\text{use the first factor formula} \\
2\sin 2\theta\cos\theta &= 0 &&\text{one of the two must be 0}
\end{aligned}$$

- $\sin 2\theta = 0$ gives $2\theta = 0°, 180°, 360°$, so $\theta = 0°, 90°, 180°$.
- $\cos\theta = 0$ gives $\theta = 90°$, which we already have.

So $\boldsymbol{\theta = 0°, 90°, 180°}$.

![The waves sin 3θ and sin θ, and their sum in orange. The sum is 0 at 0°, 90°, 180°, 270° and 360°.](../../images/trig-factor.svg)

The angle $2\theta$ runs up to 360° when $\theta$ runs up to 180°. That is why we listed three values for it.

## Worked example 3: an equation with cosines
<!-- bite: f9dfd8a0-187f-4ab7-8108-6f1a25b1a2b9 -->

**Solve $\cos 5\theta + \cos\theta = 0$ for $0° \le \theta \le 90°$.**

What we know: $P = 5\theta$ and $Q = \theta$. Halfway is $3\theta$ and half the gap is $2\theta$.

$$\begin{aligned}
\cos 5\theta + \cos\theta &= 0 &&\text{use the third factor formula} \\
2\cos 3\theta\cos 2\theta &= 0 &&\text{one of the two must be 0}
\end{aligned}$$

A cosine is 0 at 90°, 270° and every 180° after that.

- $\cos 3\theta = 0$, with $3\theta$ up to 270°: $3\theta = 90°, 270°$, so $\theta = 30°, 90°$.
- $\cos 2\theta = 0$, with $2\theta$ up to 180°: $2\theta = 90°$, so $\theta = 45°$.

So $\boldsymbol{\theta = 30°, 45°, 90°}$.

![The curve cos 5θ + cos θ from 0° to 90°. It is 0 at 30°, 45° and 90°.](../../images/trig-factor-cos.svg)

## Worked example 4: proving an identity
<!-- bite: 5d674ac8-aeca-4ca5-8aee-80d43d92e91a -->

**Show that $\dfrac{\sin 3A + \sin A}{\cos 3A + \cos A} = \tan 2A$.**

Start from the harder side. Use the first formula on the top and the third on the bottom. For both, halfway is $2A$ and half the gap is $A$.

$$\begin{aligned}
\frac{\sin 3A + \sin A}{\cos 3A + \cos A} &= \frac{2\sin 2A\cos A}{2\cos 2A\cos A} &&\text{cancel } 2\cos A \\
&= \frac{\sin 2A}{\cos 2A} &&\text{sine over cosine is tangent} \\
&= \mathbf{\tan 2A}
\end{aligned}$$

**Check** with $A = 15°$: the top is $\sin 45° + \sin 15° = 0.966$, the bottom is $\cos 45° + \cos 15° = 1.673$, and $0.966 \div 1.673 = 0.577 = \tan 30°$ ✓.

![The points at angles A and 3A on the unit circle, joined to the centre. The arrow made by adding them points along the angle 2A, halfway between.](../../images/trig-factor-arrows.svg)

The picture shows why. Add the two arrows, and the result points exactly halfway between them, at $2A$.

## Common pitfalls and traps
<!-- bite: afaca823-11dc-4013-99c5-f6c2564558da -->

1. **Adding the angles.** $\sin 75° + \sin 15°$ is not $\sin 90°$. It is 1.2247, which is bigger than any sine can be.
2. **Forgetting to halve.** The angles in the product are $\frac{P + Q}{2}$ and $\frac{P - Q}{2}$, not $P + Q$ and $P - Q$.
3. **Dividing both sides by $\cos\theta$.** You lose the answers where $\cos\theta = 0$. Set each factor to 0 instead.
4. **Dropping the minus** in $\cos P - \cos Q$.
5. **Stopping the list too early.** If $\theta$ goes up to 180°, then $2\theta$ goes up to 360°.

## Check your understanding
<!-- bite: 727bc737-ddad-41ba-9f35-7511336488f0 -->

1. <!-- q: gap id="1bc7b103" answers="50;20" -->
   For $\sin 70° + \sin 30°$, the angle halfway is ___° and half the gap is ___°.

   <details><summary>Answer</summary>

   $\dfrac{70 + 30}{2} = 50$ and $\dfrac{70 - 30}{2} = 20$. So it is $2\sin 50°\cos 20°$.

   </details>

2. <!-- q: mcq id="05fdda63" -->
   Which one equals $\cos 80° - \cos 40°$?

   - [ ] $2\sin 60°\sin 20°$
   - [x] $-2\sin 60°\sin 20°$
   - [ ] $-2\cos 60°\cos 20°$
   - [ ] $\cos 40°$

   <details><summary>Answer</summary>

   Halfway is 60° and half the gap is 20°. The difference of two cosines is the formula with the minus in front. It makes sense: $\cos 80°$ is smaller than $\cos 40°$, so the answer must be negative.

   </details>

3. <!-- q: open id="08d2b5c4" -->
   Why is $2\sin 2\theta\cos\theta = 0$ easier to solve than $\sin 3\theta + \sin\theta = 0$?

   <details><summary>Answer</summary>

   It is a product that equals 0, so one of its factors must be 0. That gives two small equations. A sum can be 0 in many ways, so it tells you nothing about each part.

   </details>

4. <!-- q: open id="22010699" -->
   Show that $\sin 50° + \sin 10° = \cos 20°$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \sin P + \sin Q &= 2\sin\frac{P + Q}{2}\cos\frac{P - Q}{2} &&\text{put } P = 50° \text{ and } Q = 10° \text{ in} \\
   &= 2\sin 30°\cos 20° &&\sin 30° = \tfrac12 \\
   &= 2 \times \frac12 \times \cos 20° &&\text{multiply} \\
   &= \mathbf{\cos 20°}
   \end{aligned}$$

   </details>

5. <!-- q: mcq id="78655b7c" -->
   Solve $\sin 4\theta - \sin 2\theta = 0$ for $0° < \theta < 90°$.

   - [ ] $\theta = 45°$ only
   - [x] $\theta = 30°$ only
   - [ ] $\theta = 30°$ and $60°$
   - [ ] $\theta = 60°$ only

   <details><summary>Answer</summary>

   Halfway is $3\theta$ and half the gap is $\theta$.

   $$\begin{aligned}
   \sin 4\theta - \sin 2\theta &= 0 &&\text{use the second factor formula} \\
   2\cos 3\theta\sin\theta &= 0
   \end{aligned}$$

   $\cos 3\theta = 0$, with $3\theta$ between 0° and 270°, gives $3\theta = 90°$, so $\boldsymbol{\theta = 30°}$. $\sin\theta = 0$ gives nothing between 0° and 90°.

   </details>

## Flashcards
<!-- bite: f9dba46e-8bfe-4008-9e70-8cc49fa2fa67 -->

1. <!-- card: id="27df22ad" --> Write $\sin P + \sin Q$ as a product.

   <details><summary>Answer</summary>

   $2\sin\dfrac{P + Q}{2}\cos\dfrac{P - Q}{2}$

   </details>

2. <!-- card: id="7ec14c88" --> Write $\sin P - \sin Q$ as a product.

   <details><summary>Answer</summary>

   $2\cos\dfrac{P + Q}{2}\sin\dfrac{P - Q}{2}$

   </details>

3. <!-- card: id="1a94b329" --> Write $\cos P + \cos Q$ as a product.

   <details><summary>Answer</summary>

   $2\cos\dfrac{P + Q}{2}\cos\dfrac{P - Q}{2}$

   </details>

4. <!-- card: id="4348517a" --> Write $\cos P - \cos Q$ as a product.

   <details><summary>Answer</summary>

   $-2\sin\dfrac{P + Q}{2}\sin\dfrac{P - Q}{2}$. It is the only one with a minus in front.

   </details>

## Before moving on
<!-- bite: c33ad357-bc33-4020-b0f5-71a1aa365de4 -->

You are done when you can, with the lesson closed:

- [ ] Write the four factor formulae.
- [ ] Find $\sin 75° + \sin 15°$ exactly.
- [ ] Solve $\cos 5\theta + \cos\theta = 0$ between 0° and 90°.

All of these angles sat on a circle. But a triangle in a field has three angles and three sides, and nobody promised you a right angle. **Next:** [[mathematics/03-geometry-trigonometry/04-trigonometry/03-sine-and-cosine-rules|Sine and Cosine Rules]].

## Related
<!-- bite: a1eaa455-cab9-4f1d-9220-7fb0c357c7a4 -->

- [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]]: where the addition formulas come from
- [[mathematics/01-core/02-algebra/04-quadratic-equations/01-the-theory-of-quadratic-equations-1|The Theory of Quadratic Equations 1]]: the same trick of making one side 0 and factorising

## About this lesson
<!-- bite: a258e6aa-d23d-46c4-a55a-b09e1758363e -->

**Level:** Foundation. **Covers:** the four factor formulae, where they come from, and using them for exact values, equations and identities. Every answer is checked, and every picture drawn, by `scripts/diagrams/algebra_100.py`.
