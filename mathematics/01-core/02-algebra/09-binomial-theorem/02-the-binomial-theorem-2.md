---
id: 51e855a6-71d6-4840-a790-efcfe77580c0
---

# The Binomial Theorem 2: Any Power

**When the power is negative or a fraction, the expansion never ends, and it is only true for small values of $x$.**

## Before you start
<!-- bite: b22b7819-0a85-4e4a-a15d-34f6680266b8 -->

- You can expand $(a + b)^n$ for a whole number $n$: [[mathematics/01-core/02-algebra/09-binomial-theorem/01-the-binomial-theorem-1|The Binomial Theorem 1]].
- You know that $\frac1x = x^{-1}$ and $\sqrt x = x^{1/2}$: [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]].

**What you will be able to do after this lesson:**

1. Expand $(1 + x)^n$ when $n$ is negative or a fraction.
2. Say which values of $x$ the expansion works for.
3. Expand brackets that don't start with 1, such as $\sqrt{4 + x}$.
4. Estimate a root such as $\sqrt{1.02}$ by hand.

## What the binomial series is
<!-- bite: 20c2a502-71f7-48cc-a58d-9fa459c11b92 -->

How would you expand $\dfrac{1}{(1 + x)^2}$? With indices it is $(1 + x)^{-2}$, a binomial with a power of $-2$. Pascal's triangle has no row $-2$, so we need the formula in a different form.

Start with $\binom nr = \dfrac{n!}{r!(n - r)!}$. For $r = 2$, almost everything cancels:

$$\begin{aligned}
\binom n2 &= \frac{n!}{2!\,(n - 2)!} &&\text{write } n! \text{ as } n(n - 1) \times (n - 2)! \\
&= \frac{n(n - 1) \times (n - 2)!}{2!\,(n - 2)!} &&\text{cancel } (n - 2)! \\
&= \frac{n(n - 1)}{2!}
\end{aligned}$$

Now there is no factorial of $n$ left. So nothing stops us from putting $n = -2$ or $n = \frac12$ in it.

## The formula for any power
<!-- bite: 4ebe698e-bc3c-415a-bbf5-c6d66f58e3a5 -->

Do the same to every coefficient, and you get this:

> **For any real number $n$, and $|x| < 1$: $(1 + x)^n = 1 + nx + \dfrac{n(n - 1)}{2!}x^2 + \dfrac{n(n - 1)(n - 2)}{3!}x^3 + \cdots$**

I know, that's a mouthful. But watch the pattern: each new term brings one more bracket, one smaller than the last, and one more number in the factorial below. ($|x| < 1$ means that $x$ is between $-1$ and 1. We will see why soon.)

## Think of it like this
<!-- bite: 6ab25063-2dc3-4dbf-b1c5-29b9f7f1fe55 -->

When $n$ is a whole number, the expansion is like a staircase with a top. For $n = 2$ the brackets are 2, then 1, then 0. Once a 0 appears, every term after it is 0, and you have arrived.

Start from $-2$ and the brackets go $-2$, $-3$, $-4$, … Start from $\frac12$ and they go $\frac12$, $-\frac12$, $-\frac32$, … You never land on 0, so the staircase has no top. You just stop climbing when you are close enough.

**Where the picture stops matching.** A staircase takes you further and further away. Here each step is smaller than the last, as long as $x$ is small, so you get closer and closer to one number.

## When does it work?
<!-- bite: 64de631a-7e48-49a5-887e-4c9ddc5ab44c -->

Take $n = -1$. The formula gives $\dfrac{1}{1 + x} = 1 - x + x^2 - x^3 + \cdots$. Test it with two numbers, using four terms:

- $x = 0.5$: the true value is $\dfrac{1}{1.5} = 0.667$. The four terms give $1 - 0.5 + 0.25 - 0.125 = 0.625$. That is close, and more terms get closer.
- $x = 2$: the true value is $\dfrac13 = 0.333$. The four terms give $1 - 2 + 4 - 8 = -5$. That is rubbish, and more terms make it worse.

![The curve 1/(1 + x) and its four-term expansion. Between x = −1 and x = 1 they stay close. Outside that stretch they run away from each other.](../../../images/binom-valid.svg)

## The range of validity
<!-- bite: b248c68c-f5ee-48c9-b130-6ba6f742fb9c -->

When $x$ is between $-1$ and 1, the powers $x^2, x^3, x^4, \ldots$ get smaller and die away. When it is bigger than 1, they grow. So the expansion works only when $\mathbf{|x| < 1}$. This is called the **range of validity**.

If the bracket is $(1 + bx)^n$, the whole second part must be small: $|bx| < 1$, which is $|x| < \dfrac{1}{|b|}$.

## Worked example 1: a negative power
<!-- bite: e3d8bd39-c445-43bb-af09-33dba5935300 -->

**Expand $\dfrac{1}{(1 + x)^2}$ up to $x^3$, and say when it works.**

It is $(1 + x)^{-2}$, so $n = -2$.

$$\begin{aligned}
(1 + x)^n &= 1 + nx + \frac{n(n - 1)}{2!}x^2 + \frac{n(n - 1)(n - 2)}{3!}x^3 + \cdots &&\text{put } n = -2 \text{ in} \\
(1 + x)^{-2} &= 1 + (-2)x + \frac{(-2)(-3)}{2}x^2 + \frac{(-2)(-3)(-4)}{6}x^3 + \cdots &&\text{multiply the tops} \\
&= 1 - 2x + \frac62x^2 - \frac{24}{6}x^3 + \cdots &&\text{divide} \\
&= \mathbf{1 - 2x + 3x^2 - 4x^3 + \cdots}
\end{aligned}$$

It works for $\mathbf{|x| < 1}$.

![The curve 1/(1 + x)² and its four-term expansion. They lie on each other near x = 0 and part before x = 1.](../../../images/binom-ex9.svg)

After $-2$ comes $-3$, then $-4$. Subtracting 1 from a negative number takes you further down.

## Worked example 2: a square root
<!-- bite: 8cec02c2-4966-4ca6-83fd-769eb1531a15 -->

**Expand $\sqrt{1 + x}$ up to $x^3$, and say when it works.**

It is $(1 + x)^{1/2}$, so $n = \frac12$. Work out the brackets first: $n - 1 = -\frac12$ and $n - 2 = -\frac32$.

$$\begin{aligned}
(1 + x)^n &= 1 + nx + \frac{n(n - 1)}{2!}x^2 + \frac{n(n - 1)(n - 2)}{3!}x^3 + \cdots &&\text{put the values in} \\
(1 + x)^{1/2} &= 1 + \frac12x + \frac{\frac12\left(-\frac12\right)}{2}x^2 + \frac{\frac12\left(-\frac12\right)\left(-\frac32\right)}{6}x^3 + \cdots &&\text{multiply the tops} \\
&= 1 + \frac12x + \frac{-\frac14}{2}x^2 + \frac{\frac38}{6}x^3 + \cdots &&\text{divide} \\
&= \mathbf{1 + \frac12x - \frac18x^2 + \frac{1}{16}x^3 + \cdots}
\end{aligned}$$

It works for $\mathbf{|x| < 1}$.

![The curve √(1 + x) and its four-term expansion. They lie on each other between about −0.5 and 1.](../../../images/binom-ex10.svg)

$\frac38 \div 6 = \frac{3}{48} = \frac{1}{16}$. Do the top first, then the division, and the fractions stay friendly.

## Worked example 3: a number on x
<!-- bite: 6bcccc40-5e85-40f5-aa49-deaba8d933ba -->

**Expand $\dfrac{1}{\sqrt[3]{1 - 3x}}$ up to $x^3$, and say when it works.**

It is $(1 - 3x)^{-1/3}$. So $n = -\frac13$, and in place of $x$ we have $-3x$. The brackets are $n - 1 = -\frac43$ and $n - 2 = -\frac73$.

$$\begin{aligned}
(1 + u)^n &= 1 + nu + \frac{n(n - 1)}{2!}u^2 + \frac{n(n - 1)(n - 2)}{3!}u^3 + \cdots &&\text{put } u = -3x \text{ and } n = -\tfrac13 \text{ in} \\
&= 1 - \frac13(-3x) + \frac{\left(-\frac13\right)\left(-\frac43\right)}{2}(-3x)^2 + \frac{\left(-\frac13\right)\left(-\frac43\right)\left(-\frac73\right)}{6}(-3x)^3 + \cdots &&\text{multiply the tops} \\
&= 1 + x + \frac{\frac49}{2}(-3x)^2 + \frac{-\frac{28}{27}}{6}(-3x)^3 + \cdots &&\text{divide} \\
&= 1 + x + \frac29(-3x)^2 - \frac{14}{81}(-3x)^3 + \cdots &&\text{work out the powers} \\
&= 1 + x + \frac29(9x^2) - \frac{14}{81}(-27x^3) + \cdots &&\text{multiply} \\
&= \mathbf{1 + x + 2x^2 + \frac{14}{3}x^3 + \cdots}
\end{aligned}$$

It works when $|-3x| < 1$, which is $\mathbf{|x| < \dfrac13}$.

![The curve 1/∛(1 − 3x) and its four-term expansion, which stay together for x between −⅓ and ⅓.](../../../images/binom-ex11.svg)

## When the bracket doesn't start with 1
<!-- bite: 14796579-a41f-4e2e-9e16-a92eef09571f -->

The formula needs a 1 in front. $\sqrt{4 + x}$ starts with 4, so take the 4 out of the bracket first. When it leaves, it takes the power with it:

$$\begin{aligned}
(4 + x)^{1/2} &= \left[4\left(1 + \frac x4\right)\right]^{1/2} &&\text{give the power to each part} \\
&= 4^{1/2}\left(1 + \frac x4\right)^{1/2} &&\text{work out } 4^{1/2} \\
&= 2\left(1 + \frac x4\right)^{1/2}
\end{aligned}$$

Now expand the bracket, and multiply everything by 2 at the end. The range changes too: $\left|\dfrac x4\right| < 1$ means $|x| < 4$.

![Three ranges on a number line. (1 + x)ⁿ works between −1 and 1. (1 − 3x)ⁿ works between −⅓ and ⅓. (4 + x)ⁿ works between −4 and 4.](../../../images/binom-widths.svg)

## Worked example 4: a root of 4 + x
<!-- bite: 1290aa7c-cc28-4208-b3a6-58d91781ce30 -->

**Expand $\sqrt{4 + x}$ up to $x^2$, and say when it works.**

We just found that $\sqrt{4 + x} = 2\left(1 + \dfrac x4\right)^{1/2}$. Use $n = \frac12$ and $u = \dfrac x4$.

$$\begin{aligned}
2(1 + u)^n &= 2\left[1 + nu + \frac{n(n - 1)}{2!}u^2 + \cdots\right] &&\text{put the values in} \\
&= 2\left[1 + \frac12\left(\frac x4\right) + \frac{\frac12\left(-\frac12\right)}{2}\left(\frac x4\right)^2 + \cdots\right] &&\text{work out the numbers} \\
&= 2\left[1 + \frac12\left(\frac x4\right) - \frac18\left(\frac{x^2}{16}\right) + \cdots\right] &&\text{multiply} \\
&= 2\left[1 + \frac x8 - \frac{x^2}{128} + \cdots\right] &&\text{open the bracket} \\
&= \mathbf{2 + \frac x4 - \frac{x^2}{64} + \cdots}
\end{aligned}$$

It works for $\mathbf{|x| < 4}$.

**Check** with $x = 0$: $\sqrt4 = 2$ ✓. The first number of your answer must always pass this test.

![The curve √(4 + x) and its three-term expansion, which stay together for x between −4 and 4.](../../../images/binom-ex12.svg)

## Worked example 5: taking a number out of a negative power
<!-- bite: 2acb3a13-d5a4-44dd-82e7-9337c5784754 -->

**Expand $\dfrac{1}{(3 - x)^2}$ up to $x^2$, and say when it works.**

$$\begin{aligned}
(3 - x)^{-2} &= \left[3\left(1 - \frac x3\right)\right]^{-2} &&\text{give the power to each part} \\
&= 3^{-2}\left(1 - \frac x3\right)^{-2} &&3^{-2} = \tfrac19 \\
&= \frac19\left(1 - \frac x3\right)^{-2}
\end{aligned}$$

Now $n = -2$ and $u = -\dfrac x3$. From Worked example 1, $(1 + u)^{-2} = 1 - 2u + 3u^2 - \cdots$

$$\begin{aligned}
\frac19(1 + u)^{-2} &= \frac19\left[1 - 2u + 3u^2 - \cdots\right] &&\text{put } u = -\tfrac x3 \text{ in} \\
&= \frac19\left[1 - 2\left(-\frac x3\right) + 3\left(-\frac x3\right)^2 - \cdots\right] &&\text{square} \\
&= \frac19\left[1 - 2\left(-\frac x3\right) + 3\left(\frac{x^2}{9}\right) - \cdots\right] &&\text{multiply} \\
&= \frac19\left[1 + \frac{2x}{3} + \frac{x^2}{3} + \cdots\right] &&\text{open the bracket} \\
&= \mathbf{\frac19 + \frac{2x}{27} + \frac{x^2}{27} + \cdots}
\end{aligned}$$

It works when $\left|\dfrac x3\right| < 1$, which is $\mathbf{|x| < 3}$.

![The curve 1/(3 − x)² and its expansion, which stay together near x = 0.](../../../images/binom-ex13.svg)

## Worked example 6: two brackets multiplied
<!-- bite: ca2fe17e-d852-4d2d-a9da-606338a5f345 -->

**Expand $\dfrac{1 + 2x}{\sqrt{1 - x}}$ up to $x^2$.**

Write it as $(1 + 2x)(1 - x)^{-1/2}$, and expand the second bracket first, with $n = -\frac12$ and $u = -x$.

$$\begin{aligned}
(1 + u)^n &= 1 + nu + \frac{n(n - 1)}{2!}u^2 + \cdots &&\text{put the values in} \\
(1 - x)^{-1/2} &= 1 - \frac12(-x) + \frac{\left(-\frac12\right)\left(-\frac32\right)}{2}(-x)^2 + \cdots &&\text{work out the numbers} \\
&= 1 + \frac12x + \frac38x^2 + \cdots
\end{aligned}$$

Now multiply by $1 + 2x$, and throw away anything past $x^2$:

$$\begin{aligned}
(1 + 2x)\left(1 + \frac12x + \frac38x^2\right) &= 1 + \frac12x + \frac38x^2 + 2x + x^2 + \cdots &&\text{collect like terms} \\
&= \mathbf{1 + \frac52x + \frac{11}{8}x^2 + \cdots}
\end{aligned}$$

It works for $|x| < 1$. The $(1 + 2x)$ has no say in this, because it is already finished and has no endless tail.

![The curve (1 + 2x)/√(1 − x) and its three-term expansion, which stay together near x = 0.](../../../images/binom-ex14.svg)

## Worked example 7: a square root by hand
<!-- bite: 8d135267-4196-477c-9c44-9a297c8c071d -->

**Use three terms of $\sqrt{1 + x}$ to estimate $\sqrt{1.02}$.**

$1.02 = 1 + 0.02$, so $x = 0.02$. It is far inside $|x| < 1$, so a few terms are enough.

$$\begin{aligned}
\sqrt{1 + x} &\approx 1 + \frac12x - \frac18x^2 &&\text{put } x = 0.02 \text{ in} \\
\sqrt{1.02} &\approx 1 + \frac12(0.02) - \frac18(0.02)^2 &&\text{square} \\
&= 1 + \frac12(0.02) - \frac18(0.0004) &&\text{multiply} \\
&= 1 + 0.01 - 0.00005 &&\text{add} \\
&= \mathbf{1.00995}
\end{aligned}$$

The calculator says 1.0099505, so we are right to 5 decimal places.

![A number line with the estimates 1, then 1.01, then 1.00995.](../../../images/binom-ex15.svg)

## Worked example 8: a cube root of a big number
<!-- bite: f7c3b868-6397-44dd-9376-e73c7f59c6e4 -->

**Estimate $\sqrt[3]{1003}$ using the expansion of $(1 + x)^{1/3}$ up to $x^2$.**

You can't use $x = 1002$, because it is far outside $|x| < 1$. But 1003 is near 1000, and $\sqrt[3]{1000} = 10$. So take 1000 out.

$$\begin{aligned}
1003^{1/3} &= \left[1000(1 + 0.003)\right]^{1/3} &&\text{give the power to each part} \\
&= 1000^{1/3}(1 + 0.003)^{1/3} &&\text{work out the cube root} \\
&= 10(1 + 0.003)^{1/3}
\end{aligned}$$

With $n = \frac13$, $\dfrac{n(n - 1)}{2} = \dfrac{\frac13\left(-\frac23\right)}{2} = -\dfrac19$.

$$\begin{aligned}
10(1 + x)^{1/3} &\approx 10\left[1 + \frac13x - \frac19x^2\right] &&\text{put } x = 0.003 \text{ in} \\
&= 10\left[1 + \frac13(0.003) - \frac19(0.000009)\right] &&\text{multiply} \\
&= 10\left[1 + 0.001 - 0.000001\right] &&\text{add} \\
&= 10 \times 1.000999 &&\text{multiply} \\
&= \mathbf{10.00999}
\end{aligned}$$

![Two cubes. One has volume 1000 and edge 10. The other has volume 1003 and edge about 10.01.](../../../images/binom-ex16.svg)

A cube of 1003 is only a hair wider than a cube of 1000.

## Any power on one page
<!-- bite: 7c39f175-7356-4658-a884-3b660dc19ecb -->

1. **Get a 1 in front.** $(a + bx)^n = a^n\left(1 + \dfrac{bx}{a}\right)^n$.
2. **Use the series** with $u$ for the whole second part, sign included: $(1 + u)^n = 1 + nu + \dfrac{n(n - 1)}{2!}u^2 + \dfrac{n(n - 1)(n - 2)}{3!}u^3 + \cdots$
3. **Multiply by $a^n$** at the end.
4. **Range:** it works when $|u| < 1$. Turn that into $|x| < \ldots$
5. **To estimate a root,** take out the nearest number whose root you know, so that $x$ is tiny.

**Traps:**

- Take $a^n$ out, not $a$. $\sqrt{4 + x}$ gives a 2 in front, not a 4.
- $(-3x)^2 = 9x^2$. Square the number and the sign too.
- Always state the range of validity. It is usually worth a mark.
- For a whole number $n$ there is no range. The expansion ends, and it works for every $x$.
- Put $x = 0$ in the question. It must equal the first number of your answer.

## Check your understanding
<!-- bite: 25a4114e-91d6-4b15-b76a-e9a244db4dd0 -->

1. <!-- q: mcq id="e2e5d933" -->
   Which of these expansions comes to an end?

   - [ ] $(1 + x)^{-3}$
   - [ ] $(1 + x)^{3/2}$
   - [x] $(1 + x)^{12}$
   - [ ] $(1 - x)^{1/3}$

   <details><summary>Answer</summary>

   Only a whole number that is 0 or more. For $n = 12$ the brackets reach $12 - 12 = 0$, and every term after that is 0.

   </details>

2. <!-- q: mcq id="8f980d2f" -->
   For which values of $x$ does the expansion of $(1 + 5x)^{-1}$ work?

   - [ ] $|x| < 1$
   - [ ] $|x| < 5$
   - [x] $|x| < \dfrac15$
   - [ ] Every $x$

   <details><summary>Answer</summary>

   $|5x| < 1$. Divide by 5: $|x| < \dfrac15$.

   </details>

3. <!-- q: open id="66f6a0b5" -->
   A student estimates $\sqrt{10}$ by putting $x = 9$ in the expansion of $\sqrt{1 + x}$. Why will this fail, and what should they do?

   <details><summary>Answer</summary>

   The expansion only works for $|x| < 1$, and 9 is far outside. Take out a number whose root you know: $\sqrt{10} = \sqrt{9\left(1 + \frac19\right)} = 3\left(1 + \frac19\right)^{1/2}$. Now $x = \frac19$, which is inside.

   </details>

4. <!-- q: gap id="384b99cd" answers="3" -->
   To expand $\sqrt{9 + x}$, first write it as ___ $\times \left(1 + \dfrac x9\right)^{1/2}$.

   <details><summary>Answer</summary>

   The 9 comes out with the power on it: $9^{1/2} = \mathbf{3}$.

   </details>

## Check your understanding: worked problems
<!-- bite: 3ea66a1f-1b44-416e-a886-43328a4c04e8 -->

1. <!-- q: exact id="288c380f" answer="6" -->
   Find the coefficient of $x^2$ in the expansion of $(1 + x)^{-3}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{n(n - 1)}{2!} &= \frac{(-3)(-4)}{2} &&\text{multiply the top} \\
   &= \frac{12}{2} &&\text{divide} \\
   &= \mathbf{6}
   \end{aligned}$$

   </details>

2. <!-- q: mcq id="f53e6cdb" -->
   What are the first three terms of $\sqrt{1 + 2x}$?

   - [ ] $1 + 2x - \dfrac12x^2$
   - [x] $1 + x - \dfrac12x^2$
   - [ ] $1 + x - \dfrac18x^2$
   - [ ] $1 + x + \dfrac12x^2$

   <details><summary>Answer</summary>

   $n = \frac12$ and $u = 2x$.

   $$\begin{aligned}
   (1 + u)^{1/2} &= 1 + \frac12u - \frac18u^2 + \cdots &&\text{put } u = 2x \text{ in} \\
   &= 1 + \frac12(2x) - \frac18(2x)^2 + \cdots &&\text{square} \\
   &= 1 + \frac12(2x) - \frac18(4x^2) + \cdots &&\text{multiply} \\
   &= \mathbf{1 + x - \frac12x^2 + \cdots}
   \end{aligned}$$

   </details>

3. <!-- q: open id="7197843c" -->
   Expand $\sqrt{9 + x}$ up to $x^2$, and say for which $x$ it works.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   (9 + x)^{1/2} &= 3\left(1 + \frac x9\right)^{1/2} &&\text{use the series with } n = \tfrac12 \text{ and } u = \tfrac x9 \\
   &= 3\left[1 + \frac12\left(\frac x9\right) - \frac18\left(\frac x9\right)^2 + \cdots\right] &&\text{multiply} \\
   &= 3\left[1 + \frac{x}{18} - \frac{x^2}{648} + \cdots\right] &&\text{open the bracket} \\
   &= \mathbf{3 + \frac x6 - \frac{x^2}{216} + \cdots}
   \end{aligned}$$

   It works when $\left|\dfrac x9\right| < 1$, which is $\mathbf{|x| < 9}$.

   </details>

4. <!-- q: exact id="57b5b278" answer="0.9798" -->
   Use $\sqrt{1 + x} \approx 1 + \dfrac12x - \dfrac18x^2$ with $x = -0.04$ to estimate $\sqrt{0.96}$. Give 4 decimal places.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \sqrt{0.96} &\approx 1 + \frac12(-0.04) - \frac18(-0.04)^2 &&\text{square} \\
   &= 1 + \frac12(-0.04) - \frac18(0.0016) &&\text{multiply} \\
   &= 1 - 0.02 - 0.0002 &&\text{subtract} \\
   &= \mathbf{0.9798}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="b94f8be7" answer="12" -->
   Find the coefficient of $x^2$ in the expansion of $\dfrac{1 + x}{1 - 3x}$.

   <details><summary>Answer</summary>

   First $(1 - 3x)^{-1}$, with $n = -1$ and $u = -3x$:

   $$\begin{aligned}
   (1 + u)^{-1} &= 1 - u + u^2 - \cdots &&\text{put } u = -3x \text{ in} \\
   &= 1 + 3x + 9x^2 + \cdots
   \end{aligned}$$

   Then multiply by $1 + x$. The $x^2$ terms come from $1 \times 9x^2$ and $x \times 3x$, which add up to $12x^2$. The coefficient is $\mathbf{12}$.

   </details>

## Flashcards
<!-- bite: fb0c3183-d6f4-48f8-8d60-644542e34275 -->

1. <!-- card: id="9593d200" --> Write $(1 + x)^n$ up to $x^2$, for any $n$.

   <details><summary>Answer</summary>

   $1 + nx + \dfrac{n(n - 1)}{2!}x^2 + \cdots$

   </details>

2. <!-- card: id="c8748fd0" --> When does the expansion of $(1 + bx)^n$ work, if $n$ is not a whole number?

   <details><summary>Answer</summary>

   When $|bx| < 1$, which is $|x| < \dfrac{1}{|b|}$.

   </details>

3. <!-- card: id="f5505ba5" --> Why does the expansion stop when $n$ is a whole number?

   <details><summary>Answer</summary>

   One of the brackets $n, n - 1, n - 2, \ldots$ becomes 0, so every term after it is 0.

   </details>

4. <!-- card: id="f5cb6d16" --> What do you do first with $(a + bx)^n$ when $a$ is not 1?

   <details><summary>Answer</summary>

   Take out $a^n$: $a^n\left(1 + \dfrac{bx}{a}\right)^n$.

   </details>

## Before moving on
<!-- bite: 602df1a2-88d8-4515-abce-5ffd009212d0 -->

You are done when you can, with the lesson closed:

- [ ] Expand $(1 + x)^{-2}$ up to $x^3$.
- [ ] Say why the expansion of $\frac{1}{1 + x}$ fails at $x = 2$.
- [ ] Expand $\sqrt{4 + x}$ and give its range.
- [ ] Estimate $\sqrt{1.02}$ by hand.

You now have a formula for every power. You tested it with numbers, but how do you prove that a formula holds for **every** whole number, when you can't test them all? **Next:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]], which proves things for all whole numbers in two steps.

## Related
<!-- bite: 414ec607-0c4d-49c7-8b96-cd8c9d2f635a -->

- [[mathematics/01-core/02-algebra/09-binomial-theorem/01-the-binomial-theorem-1|The Binomial Theorem 1]]: the first part
- [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]]: more sums that never end, and how to find where they work

## About this lesson
<!-- bite: 3292b6af-6060-47f7-a476-e9f26d5e36ad -->

**Level:** Foundation. Part 2 of 2 on the binomial theorem. **Covers:** the binomial series for negative and fractional powers, the range of validity, brackets that don't start with 1, and estimating roots. Every answer is checked, and every picture drawn, by `scripts/diagrams/algebra_100.py`.
