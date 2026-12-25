---
id: dd4d64f9-ab53-4d16-9dc9-1bb9d67dc731
---

# The Theory of Errors 2: The Normal Law of Errors

**Random errors look like pure chaos, but when you collect enough of them they always draw the same bell shape.**

## Before you start
<!-- bite: 03b5385a-4512-46db-a35c-e5d86450b426 -->

- You can find a mean, and you know what a random error is: [[mathematics/05-probability-statistics/04-random-variables-and-distributions/11-the-theory-of-errors|The Theory of Errors 1]].
- You can square a number and take a square root on a calculator.

**What you will be able to do after this lesson:**

1. State the normal law of errors, and say what its curve means.
2. Find the standard deviation of a set of readings.
3. Find the standard error of the mean, and the number of readings you need.
4. Combine random errors with squares and a square root.
5. Say whether two results agree.

## What the normal law of errors is
<!-- bite: 12bbf346-91e2-4a04-b523-de95c691e09c -->

In part 1 you took half the range as the error. Now imagine that you time the same pendulum 200 times and draw how often each answer comes out. Most answers crowd near the middle. A few are far out. Very few are very far out.

> **The normal law of errors says that random errors are spread on both sides of the true value in a bell-shaped curve, so that small errors are common and large errors are rare.**

The law stands on three simple observations:

1. Small errors happen more often than large ones.
2. An error of $+x$ is as likely as an error of $-x$.
3. Very large errors almost never happen.

Why should this be so? A random error is made of many tiny, separate disturbances: your eye, your thumb, a breeze, the table shaking. For the total to be large, nearly all of them must push the same way at the same time, and that is rare.

## Think of it like this
<!-- bite: 95783c4d-203f-4bdf-9515-fb80bac0295d -->

Toss 10 coins, and count the heads. You will usually get 4, 5 or 6. Getting 10 heads is possible, but you may toss all day and not see it.

Each coin is one tiny disturbance: heads pushes the reading up, tails pushes it down. Usually they nearly cancel.

**Where the picture stops working.** Coins give whole numbers only. Real errors can take any size, so the steps become a smooth curve.

## The curve and its formula
<!-- bite: 4e2b347c-bf03-443b-b021-be144d35f175 -->

![A bell curve centred on the mean. The band one sigma each side holds 68 percent, two sigma holds 95 percent, and three sigma holds 99.7 percent.](../../images/err-normal.svg)

The top of the bell is at the mean, written $\mu$ ("mew"). The letter $\sigma$ ("sigma") says how wide the bell is.

## The formula of the bell
<!-- bite: 296e43d2-8405-4d45-875a-531ce087b1a7 -->

$$y = \frac{1}{\sigma\sqrt{2\pi}}\,e^{-\frac{x^2}{2\sigma^2}}$$

Ehn? Calm down, it's only describing the picture:

- $x$ is the error, the distance from $\mu$. At $x = 0$ the curve is at its highest.
- $x$ is squared, so $+x$ and $-x$ give the same height. That is observation 2.
- The minus sign in the power makes the curve fall as $x$ grows. That is observations 1 and 3.
- The part in front, $\dfrac{1}{\sigma\sqrt{2\pi}}$, only makes the total area equal to 1.

You will hardly ever put numbers into it. What you will use every day is the next part.

## The 68, 95, 99.7 rule
<!-- bite: 81d2e934-e3b9-4fe1-93ba-0523fe4d8b17 -->

Whatever you are measuring, the same three numbers come out:

- About **68%** of the readings are within $1\sigma$ of the mean.
- About **95%** are within $2\sigma$.
- About **99.7%** are within $3\sigma$.

So $\sigma$ is a ruler for surprise. A reading $1\sigma$ away is normal. A reading $3\sigma$ away happens about 3 times in 1000: check whether something went wrong.

![Two bells with the same centre. The one with a small sigma is tall and narrow. The one with a large sigma is low and wide.](../../images/err-sigmas.svg)

A small $\sigma$ means careful, precise readings. A large $\sigma$ means scattered ones.

## The standard deviation of your readings
<!-- bite: 8bb6d859-7393-4511-af74-d836e4915b32 -->

How do you find $\sigma$ from a few readings? You find the average distance from the mean, with squares so that the minus signs don't cancel the plus signs.

> **The standard deviation of $n$ readings is $s = \sqrt{\dfrac{\sum(x - \bar x)^2}{n - 1}}$.**

In words, step by step:

1. Find the mean, $\bar x$.
2. Subtract the mean from each reading. These are the **deviations**.
3. Square each deviation, and add up the squares. ($\sum$ means "add them all up".)
4. Divide by one less than the number of readings.
5. Take the square root.

We write $s$ for the value we get from a few readings, and $\sigma$ for the true one, which we would only get from endless readings. Dividing by $n - 1$ and not by $n$ makes up for having only a few.

## Worked example 1: five times for 20 swings
<!-- bite: 8f5141ac-d618-497f-b139-c589db3dfccf -->

**A student times 20 swings of a pendulum five times: 40.1, 40.5, 40.3, 40.2 and 40.4 s. Find the mean and the standard deviation.**

$$\begin{aligned}
\bar t &= \frac{40.1 + 40.5 + 40.3 + 40.2 + 40.4}{5} &&\text{add the top} \\
&= \frac{201.5}{5} &&\text{divide} \\
&= \mathbf{40.3 \text{ s}}
\end{aligned}$$

| $t$ | $t - \bar t$ | $(t - \bar t)^2$ |
| :-: | :-: | :-: |
| 40.1 | $-0.2$ | 0.04 |
| 40.5 | $+0.2$ | 0.04 |
| 40.3 | 0 | 0 |
| 40.2 | $-0.1$ | 0.01 |
| 40.4 | $+0.1$ | 0.01 |
| | **sum** | **0.10** |

$$\begin{aligned}
s &= \sqrt{\frac{\sum(t - \bar t)^2}{n - 1}} &&\text{put the sum and } n = 5 \text{ in} \\
&= \sqrt{\frac{0.10}{4}} &&\text{divide} \\
&= \sqrt{0.025} &&\text{take the square root} \\
&= \mathbf{0.16 \text{ s}}
\end{aligned}$$

![Five readings around the line of the mean, 40.3 s, with their deviations: −0.2, +0.2, 0, −0.1 and +0.1.](../../images/err2-ex1.svg)

Check yourself: the deviations must add up to 0. If they don't, the mean is wrong.

## Worked example 2: how many readings fall where?
<!-- bite: 459137cf-e824-42f4-b5f8-521ec0e22386 -->

**A bar is measured 200 times. The mean is 50.00 mm, and $\sigma = 0.02$ mm. How many readings do you expect between 49.96 and 50.04 mm? How many above 50.02 mm?**

First turn the distances into numbers of $\sigma$. 50.04 is $0.04$ above the mean, and $0.04 = 2\sigma$. So the first question asks for the $2\sigma$ band, which holds 95%.

$$\begin{aligned}
\text{Number} &= 95\% \times 200 &&\text{write it as a decimal} \\
&= 0.95 \times 200 &&\text{multiply} \\
&= \mathbf{190}
\end{aligned}$$

50.02 is $1\sigma$ above. Inside $1\sigma$ there is 68%, so outside there is $100 - 68 = 32\%$. Half of that is on the high side: 16%.

$$\begin{aligned}
\text{Number} &= 16\% \times 200 &&\text{write it as a decimal} \\
&= 0.16 \times 200 &&\text{multiply} \\
&= \mathbf{32}
\end{aligned}$$

![The bell for the bar. 95 percent, or 190 readings, lie from 49.96 to 50.04. The tail above 50.02 holds 16 percent, or 32 readings.](../../images/err2-ex2.svg)

## The error of the mean
<!-- bite: e401941d-d3f2-42a0-86a3-4e51d2a1c00f -->

$s$ tells you how far **one** reading may be from the truth. But your answer is the mean of several readings, and a mean is steadier than one reading, because some of the errors cancel. Its own error has a name.

> **The standard error of the mean is $s_m = \dfrac{s}{\sqrt n}$, where $s$ is the standard deviation and $n$ is the number of readings.**

So the final answer is written $\bar x \pm \dfrac{s}{\sqrt n}$.

## Worked example 3: writing the final answer
<!-- bite: 3f50bfd9-d52d-4e28-a9ec-7cc13dbde877 -->

**The five times above gave a mean of 40.3 s and $s = 0.158$ s. Write the result with its standard error.**

$$\begin{aligned}
s_m &= \frac{s}{\sqrt n} &&\text{put the values in} \\
&= \frac{0.158}{\sqrt5} &&\text{take the square root} \\
&= \frac{0.158}{2.236} &&\text{divide} \\
&= 0.07 \text{ s}
\end{aligned}$$

So $t = \mathbf{40.30 \pm 0.07 \text{ s}}$.

![One reading has an arm of 0.158 s on each side. The mean of five has an arm of only 0.07 s.](../../images/err2-ex3.svg)

## Worked example 4: how many readings do I need?
<!-- bite: 06eae663-ff42-425a-9ca2-45e66005c3d3 -->

**One reading has $s = 0.16$ s. How many readings must you take for a standard error of 0.02 s?**

$s = 0.16$, $s_m = 0.02$, $n = \;?$

$$\begin{aligned}
s_m &= \frac{s}{\sqrt n} &&\text{multiply both sides by } \sqrt n \\
s_m\sqrt n &= s &&\text{divide both sides by } s_m \\
\sqrt n &= \frac{s}{s_m} &&\text{square both sides} \\
n &= \left(\frac{s}{s_m}\right)^2 &&\text{put the values in} \\
&= \left(\frac{0.16}{0.02}\right)^2 &&\text{divide} \\
&= 8^2 &&\text{square} \\
&= \mathbf{64}
\end{aligned}$$

![The standard error falls quickly at first, then slowly: 0.08 s for 4 readings, 0.04 s for 16 and 0.02 s for 64.](../../images/err2-ex4.svg)

To make the error half as big, you need **four** times as many readings. After about ten readings, a better instrument helps you more than more patience.

## Combining random errors: squares and a root
<!-- bite: a6f7dfea-0a85-457a-b6d3-d70809144b88 -->

In part 1 you added the errors. That is the worst case, where everything goes wrong together. But if the errors are random and separate, one is often up while the other is down. So the total is usually smaller. Combine them like the two short sides of a right-angled triangle:

> **Independent random errors combine in quadrature: square them, add the squares, and take the square root.**

- For $y = a + b$ or $y = a - b$, use the absolute errors: $\Delta y = \sqrt{(\Delta a)^2 + (\Delta b)^2}$.
- For $y = ab$ or $y = \dfrac ab$, use the relative errors: $\dfrac{\Delta y}{y} = \sqrt{\left(\dfrac{\Delta a}{a}\right)^2 + \left(\dfrac{\Delta b}{b}\right)^2}$.

"Quadrature" is only a big word for adding squares. A power still multiplies its percentage first: for $\dfrac{l}{T^2}$, square and add $\%l$ and $2 \times \%T$.

## Worked example 5: two lengths
<!-- bite: cf316bba-c6fd-45af-bc6b-66546a83d254 -->

**Two planks are $120.0 \pm 0.4$ mm and $80.0 \pm 0.3$ mm long. The errors are random and separate. Find the total length with its error.**

The total is $120.0 + 80.0 = 200.0$ mm.

$$\begin{aligned}
\Delta y &= \sqrt{(\Delta a)^2 + (\Delta b)^2} &&\text{put the errors in} \\
&= \sqrt{0.4^2 + 0.3^2} &&\text{square} \\
&= \sqrt{0.16 + 0.09} &&\text{add} \\
&= \sqrt{0.25} &&\text{take the square root} \\
&= 0.5 \text{ mm}
\end{aligned}$$

So the total is $\mathbf{200.0 \pm 0.5 \text{ mm}}$. The worst case would have been $0.7$ mm.

![A right-angled triangle with short sides 0.4 and 0.3 mm. Its long side is 0.5 mm.](../../images/err2-ex5.svg)

## Worked example 6: electrical power
<!-- bite: a5771e11-6daf-4b9e-ad03-f0d263211fed -->

**A lamp has $V = 12.0$ V with a 3% error, and $I = 2.00$ A with a 4% error. Both are random. Find the power $P = VI$ with its error.**

$$\begin{aligned}
P &= VI &&\text{put the values in} \\
&= 12.0 \times 2.00 &&\text{multiply} \\
&= 24.0 \text{ W}
\end{aligned}$$

$$\begin{aligned}
\frac{\Delta P}{P} &= \sqrt{\left(\frac{\Delta V}{V}\right)^2 + \left(\frac{\Delta I}{I}\right)^2} &&\text{put the percentages in} \\
&= \sqrt{3^2 + 4^2}\,\% &&\text{square, and add} \\
&= \sqrt{25}\,\% &&\text{take the square root} \\
&= 5\%
\end{aligned}$$

$$\begin{aligned}
\Delta P &= 5\% \times P &&\text{put } P \text{ in} \\
&= 0.05 \times 24.0 &&\text{multiply} \\
&= 1.2 \text{ W}
\end{aligned}$$

So $\mathbf{P = 24.0 \pm 1.2 \text{ W}}$.

![Voltage 3 percent, current 4 percent, power 5 percent in quadrature, against 7 percent in the worst case.](../../images/err2-ex6.svg)

## Which rule should I use?
<!-- bite: 34e0e9c7-b122-45c9-bc6e-039f408ec006 -->

- **Add the errors** (part 1) when the question asks for the **maximum** or **greatest possible** error, or when the errors come from reading a scale once.
- **Use squares and a root** when the question says **standard deviation**, **standard error**, **probable** or **random**.

If a question doesn't say, use the simple sum, and write "maximum error" beside it.

## Do two results agree?
<!-- bite: 5ffe7847-c31f-45bb-b362-dd8f460f5945 -->

Two groups measure the same thing and get different answers. That's normal. The question is whether the difference is bigger than the errors can explain.

1. Find the difference between the results.
2. Find the error in that difference, in quadrature.
3. Divide. If the difference is less than about 2 errors, the results **agree**. If it is more, look for a systematic error in one of them.

The 2 comes from the bell: only about 5% of results land more than $2\sigma$ out by chance.

## Worked example 7: two groups, one gravity
<!-- bite: 213742b3-063d-4e65-8b2e-3aac522c621a -->

**Group A finds $g = 9.78 \pm 0.03$ m/s², and group B finds $9.90 \pm 0.04$ m/s². The errors are standard errors. Do they agree?**

The difference is $9.90 - 9.78 = 0.12$ m/s².

$$\begin{aligned}
\Delta &= \sqrt{(\Delta a)^2 + (\Delta b)^2} &&\text{put the errors in} \\
&= \sqrt{0.03^2 + 0.04^2} &&\text{square, and add} \\
&= \sqrt{0.0025} &&\text{take the square root} \\
&= 0.05
\end{aligned}$$

$$\begin{aligned}
\text{Number of errors} &= \frac{\text{difference}}{\Delta} &&\text{put the values in} \\
&= \frac{0.12}{0.05} &&\text{divide} \\
&= \mathbf{2.4}
\end{aligned}$$

That is more than 2, so they **do not agree** well. Somebody probably has a systematic error: a badly measured length, perhaps.

![Two values with their arms. Group A reaches 9.81 and group B starts at 9.86, so there is a gap between them.](../../images/err2-ex7.svg)

## An old name: the probable error
<!-- bite: d468b013-d4d2-49a2-9dc1-89e63a7ad7c4 -->

Older books, and some exam papers, use the **probable error**. It is the distance on each side of the mean that holds **half** of the readings.

> **Probable error = $0.6745 \times$ standard deviation.**

For $s = 0.158$ s it is $0.6745 \times 0.158 = 0.107$ s. So a new reading has an even chance, 50–50, of landing between 40.19 and 40.41 s.

## Check your understanding
<!-- bite: 8d57658a-a602-4401-97ea-b2a86aaf77fd -->

1. <!-- q: mcq id="dd7f6bc5" -->
   Which of these is **not** part of the normal law of errors?

   - [ ] Small errors are more common than large ones
   - [ ] Errors above and below the mean are equally likely
   - [x] Every size of error is equally likely
   - [ ] Very large errors are very rare

   <details><summary>Answer</summary>

   If every size were equally likely, the curve would be a flat line and not a bell.

   </details>

2. <!-- q: gap id="84c3fe81" answers="68|68%;95|95%" -->
   In a normal distribution, about ___ percent of readings lie within one standard deviation of the mean, and about ___ percent lie within two.

   <details><summary>Answer</summary>

   68% and 95%. Within three, it is 99.7%.

   </details>

3. <!-- q: mcq id="8ec566e9" -->
   You take 4 times as many readings. What happens to the standard error of the mean?

   - [ ] It stays the same
   - [x] It becomes half as big
   - [ ] It becomes a quarter as big
   - [ ] It becomes 4 times as big

   <details><summary>Answer</summary>

   $s_m = \dfrac{s}{\sqrt n}$, and $\sqrt4 = 2$.

   </details>

4. <!-- q: open id="4689a22a" -->
   A friend takes 1000 readings with a balance that has a zero error, and says that the answer must now be perfect. What would you tell them?

   <details><summary>Answer</summary>

   Many readings shrink only the **random** error. The zero error is systematic: it is in every one of the 1000 readings, so it is in the mean too. They must subtract it.

   </details>

## Check your understanding: worked problems
<!-- bite: 92e7b961-9bd3-4ef2-9dfb-bcafb4d7354a -->

1. <!-- q: open id="69b9f002" -->
   Five values of $g$ are 9.6, 9.8, 10.0, 9.7 and 9.9 m/s². Find the mean, the standard deviation, and the standard error of the mean.

   <details><summary>Answer</summary>

   The mean is $\dfrac{49.0}{5} = \mathbf{9.8}$ m/s². The deviations are $-0.2$, $0$, $0.2$, $-0.1$ and $0.1$, and their squares add up to $0.10$.

   $$\begin{aligned}
   s &= \sqrt{\frac{\sum(x - \bar x)^2}{n - 1}} &&\text{put the values in} \\
   &= \sqrt{\frac{0.10}{4}} &&\text{work it out} \\
   &= \mathbf{0.16 \text{ m/s}^2}
   \end{aligned}$$

   $$\begin{aligned}
   s_m &= \frac{s}{\sqrt n} &&\text{put the values in} \\
   &= \frac{0.158}{\sqrt5} &&\text{work it out} \\
   &= \mathbf{0.07 \text{ m/s}^2}
   \end{aligned}$$

   So $g = 9.80 \pm 0.07$ m/s².

   </details>

2. <!-- q: exact id="9190094f" answer="10" accept="10%" -->
   A density is mass ÷ volume. The mass has a random error of 6% and the volume has one of 8%. What is the percentage error in the density, in quadrature?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{\Delta\rho}{\rho} &= \sqrt{\left(\frac{\Delta m}{m}\right)^2 + \left(\frac{\Delta V}{V}\right)^2} &&\text{put the percentages in} \\
   &= \sqrt{6^2 + 8^2}\,\% &&\text{square, and add} \\
   &= \sqrt{100}\,\% &&\text{take the square root} \\
   &= \mathbf{10\%}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="52349471" answer="0.1" accept="0.1 mm" -->
   25 readings of a diameter have a standard deviation of 0.5 mm. What is the standard error of the mean, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   s_m &= \frac{s}{\sqrt n} &&\text{put the values in} \\
   &= \frac{0.5}{\sqrt{25}} &&\text{take the square root} \\
   &= \frac{0.5}{5} &&\text{divide} \\
   &= \mathbf{0.1 \text{ mm}}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="aac8fd79" -->
   The accepted value is 9.80, and a student gets 9.92 with a standard error of 0.04. How should they describe the result?

   - [ ] It agrees, because the error is small
   - [ ] It agrees, because 9.92 is close to 9.80
   - [x] It disagrees: the difference is 3 standard errors
   - [ ] Nobody can say

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Number of errors} &= \frac{\text{difference}}{\text{standard error}} &&\text{put the values in} \\
   &= \frac{9.92 - 9.80}{0.04} &&\text{work it out} \\
   &= 3
   \end{aligned}$$

   That is more than 2, so look for a systematic error.

   </details>

## Flashcards
<!-- bite: 2d0ce801-6fda-4030-b8eb-594e1de65d61 -->

1. <!-- card: id="5910339c" --> State the normal law of errors in words.

   <details><summary>Answer</summary>

   Random errors spread on both sides of the true value in a bell curve: small ones are common, large ones are rare.

   </details>

2. <!-- card: id="97af1c60" --> What are the shares within $1\sigma$, $2\sigma$ and $3\sigma$?

   <details><summary>Answer</summary>

   68%, 95% and 99.7%.

   </details>

3. <!-- card: id="433925de" --> State the formula for the standard deviation of $n$ readings.

   <details><summary>Answer</summary>

   $s = \sqrt{\dfrac{\sum(x - \bar x)^2}{n - 1}}$

   </details>

4. <!-- card: id="9aad7bf3" --> State the standard error of the mean.

   <details><summary>Answer</summary>

   $s_m = \dfrac{s}{\sqrt n}$

   </details>

5. <!-- card: id="d0a2e25d" --> How do independent random errors combine in a sum?

   <details><summary>Answer</summary>

   In quadrature: $\sqrt{(\Delta a)^2 + (\Delta b)^2}$.

   </details>

6. <!-- card: id="0b364fd7" --> What is the probable error?

   <details><summary>Answer</summary>

   $0.6745$ times the standard deviation. Half of the readings lie within it.

   </details>

## Before moving on
<!-- bite: cfc11dd9-9785-4375-9699-f647a2cce23b -->

You are done when you can, with the lesson closed:

- [ ] Draw the bell, and mark 68%, 95% and 99.7% on it.
- [ ] Get from five readings to a mean with a standard error.
- [ ] Say when to add errors, and when to use squares and a root.

So far each result came from one formula and a few numbers. A real experiment gives you a whole table, and the best way to use a whole table at once is to draw it. **Next:** [[physics/03-errors-and-graphs|Errors and Graphs]].

## Related
<!-- bite: 2c9c62c1-426b-4dc9-a12b-684f4a99c05d -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]]: exact areas under the normal curve
- [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]]: why the $\sqrt n$ is there

## About this lesson
<!-- bite: 3d6ccdd6-4059-4f9b-95e4-9cea0ba95838 -->

**Level:** Foundation. Part 2 of 2 on the theory of errors. **Covers:** the normal law of errors, the 68–95–99.7 rule, the standard deviation of readings, the standard error of the mean, combining errors in quadrature, comparing two results, and the probable error. Every answer is checked, and every picture drawn, by `scripts/diagrams/lab_100.py`.
