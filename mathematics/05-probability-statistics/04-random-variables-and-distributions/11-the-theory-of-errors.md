---
id: 71e07e91-a94a-4fb9-8b83-435ee90543ed
---

# The Theory of Errors 1: Combining Errors

**Every measurement is a little bit wrong, and the theory of errors tells you how wrong it can be.**

## Before you start
<!-- bite: 1c16c4cc-07ef-41a3-85be-61c6613a16c3 -->

- You can work with decimals and percentages.
- You can find the average of a list of numbers: add them, and divide by how many there are.

**What you will be able to do after this lesson:**

1. Tell a systematic error from a random one.
2. Turn a list of readings into one value with its error.
3. Find the error in a sum, a difference, a product, a quotient and a power.
4. Correct a zero error.
5. Round an answer so that it doesn't claim too much.

## What an error is
<!-- bite: 8d436c58-e475-4ed6-bdf8-e0de8f4b1d7f -->

Ask three friends to measure the same table. One says 1.52 m, one says 1.55 m, one says 1.53 m. Nobody made a mistake, and still they don't agree. Which one is right? Probably none of them, exactly.

> **The error in a measurement is the difference between the measured value and the true value.**

## Why we write plus or minus
<!-- bite: c469424c-56f4-4688-bf5b-bbbb74315c55 -->

Notice something funny: we never know the true value. If we knew it, why would we be measuring? So we can't say what the error *is*. What we can do is say how big it could be, and write it next to the answer:

$$1.53 \pm 0.02 \text{ m}$$

Read it as "1.53, give or take 0.02". The table is most likely between 1.51 m and 1.55 m. That $\pm$ part is called the **uncertainty**, or simply the error.

In science, "error" does not mean "mistake". Reading 15 when the scale says 51 is a mistake: you cross it out and read again. An error is still there when you do everything right.

## Think of it like this
<!-- bite: 6c918316-93c0-490a-81f0-9efc4bb46f8e -->

A tailor in Yaba measures cloth with a tape. Two things can go wrong.

Every time she measures, the cloth shifts a little and her eye reads a little to the left or to the right. Sometimes she gets a bit more, sometimes a bit less.

But suppose the tape itself is old and has stretched. Now every measurement is wrong in the same direction, all day, for every customer. Measuring ten times won't save her.

![Two tapes measure the same cloth. The good tape says 6.0. The stretched tape says less, and it says so every time.](../../images/err-tape.svg)

**Where the picture stops working.** The tailor can buy a new tape and compare. In a lab, you often have only one instrument, so you must go looking for its faults on purpose.

## Systematic errors and random errors
<!-- bite: 59be928c-d15e-410b-acf0-d4b7ff0eaa5b -->

The two kinds have names.

1. **Systematic error**: This is an error that pushes every reading the same way, by the same rule. The stretched tape is one. A scale that shows 5 g when it is empty is another. Taking more readings does not reduce it. You must find the cause, and correct it.
2. **Random error**: This is an error that changes from one reading to the next, sometimes up and sometimes down. Your thumb on a stopwatch is one: too early now, too late next time. Taking many readings and finding the average reduces it, because the ups and the downs cancel.

> **A systematic error shifts all the readings in one direction. A random error scatters the readings on both sides of the true value.**

## Accuracy is not precision
<!-- bite: 1ebbfb6a-36bf-4ff2-bd0e-0a8beed6fb41 -->

People use these two words as if they were one word. In the lab they are different.

1. **Accurate**: The reading is close to the true value.
2. **Precise**: Repeated readings are close to each other.

![Three targets. On the first, the shots are together in the centre. On the second, they are together but off to one side. On the third, they are scattered.](../../images/err-targets.svg)

Look at the middle target. The shooter is very steady, but the gun points the wrong way. That is a small random error with a systematic error on top. It is the dangerous one, because readings that agree so well *look* right.

## The error in one single reading
<!-- bite: 54e41e61-b6fd-4f14-8e2f-501a5761214d -->

How big is the error if you read a ruler only once? Look at the smallest division, which is also called the **least count**. You can always tell which mark is nearest, so you are never wrong by more than half a division.

![A bar on a millimetre ruler ends between 46 and 47, nearer to 46.](../../images/err-ruler.svg)

> **The reading error of a scale is half of its smallest division.**

A ruler marked in millimetres gives $\pm 0.5$ mm, so this bar is $46 \pm 0.5$ mm. A digital meter is different: you can't see between the digits, so take one whole step of the last digit. A digital balance that shows 12.6 g gives $\pm 0.1$ g.

## Three ways to say how big an error is
<!-- bite: e18edfa4-76e6-4c56-be4a-20c6a4811b5b -->

Is an error of 1 cm big? For the width of a phone, it is terrible. For the road from Lagos to Ibadan, it is wonderful. So we also compare the error with the thing measured.

Call the value $x$ and its error $\Delta x$. That is one symbol, "delta x", and it means "the error in $x$".

1. **Absolute error**: This is $\Delta x$ itself, with the same unit as $x$.
2. **Relative error**, also known as the **fractional error**: This is $\dfrac{\Delta x}{x}$. It has no unit.
3. **Percentage error**: This is $\dfrac{\Delta x}{x} \times 100\%$.

For $50 \pm 1$ cm, the absolute error is 1 cm, the relative error is 0.02, and the percentage error is 2%.

## Worked example 1: a list of readings
<!-- bite: 2202055c-549d-4707-b921-b47b29bd67bc -->

**Five students measure a table and get 1.52, 1.55, 1.53, 1.51 and 1.54 m. Write the length with its error, and find the percentage error.**

The best value is the mean, $\bar x$ ("x bar"):

$$\begin{aligned}
\bar x &= \frac{\text{sum of the readings}}{\text{number of readings}} &&\text{put the readings in} \\
&= \frac{1.52 + 1.55 + 1.53 + 1.51 + 1.54}{5} &&\text{add the top} \\
&= \frac{7.65}{5} &&\text{divide} \\
&= 1.53 \text{ m}
\end{aligned}$$

For the error, take half of the distance from the smallest reading to the largest:

$$\begin{aligned}
\Delta x &= \frac{\text{largest} - \text{smallest}}{2} &&\text{put the readings in} \\
&= \frac{1.55 - 1.51}{2} &&\text{subtract} \\
&= \frac{0.04}{2} &&\text{divide} \\
&= 0.02 \text{ m}
\end{aligned}$$

So the length is $\mathbf{1.53 \pm 0.02 \text{ m}}$.

$$\begin{aligned}
\text{Percentage error} &= \frac{\Delta x}{\bar x} \times 100\% &&\text{put the values in} \\
&= \frac{0.02}{1.53} \times 100\% &&\text{work it out} \\
&= \mathbf{1.3\%}
\end{aligned}$$

![Five readings on a number line from 1.50 to 1.56 m. The mean, 1.53, has an arm of 0.02 on each side, and the arms cover all five.](../../images/err-ex1.svg)

## Adding and subtracting: add the errors
<!-- bite: 6dd27bf2-38e4-4ccc-9888-975cff7aac07 -->

You measured two things, and you add or subtract them. What happens to the errors?

Think of the worst day. When you add, both readings could be too big together. When you subtract, the first could be too big and the second too small. Both ways, the errors pile up.

> **When quantities are added or subtracted, their absolute errors are added.**

$$\text{If } y = a + b \text{ or } y = a - b, \text{ then } \Delta y = \Delta a + \Delta b$$

Did you see that? Even when you **subtract** the values, you **add** the errors. An error never helps you to cancel another one, because you don't know which way each one went.

## Worked example 2: a small difference
<!-- bite: 4c042678-871c-4b6d-b87a-bfd6b53de116 -->

**An empty beaker has a mass of $52.0 \pm 0.1$ g. With some water in it, the mass is $54.0 \pm 0.1$ g. Find the mass of the water, its error and its percentage error.**

$$\begin{aligned}
m &= m_2 - m_1 &&\text{put the values in} \\
&= 54.0 - 52.0 &&\text{subtract} \\
&= 2.0 \text{ g}
\end{aligned}$$

$$\begin{aligned}
\Delta m &= \Delta m_2 + \Delta m_1 &&\text{put the errors in} \\
&= 0.1 + 0.1 &&\text{add} \\
&= 0.2 \text{ g}
\end{aligned}$$

The water is $\mathbf{2.0 \pm 0.2 \text{ g}}$.

$$\begin{aligned}
\text{Percentage error} &= \frac{\Delta m}{m} \times 100\% &&\text{put the values in} \\
&= \frac{0.2}{2.0} \times 100\% &&\text{work it out} \\
&= \mathbf{10\%}
\end{aligned}$$

![Two tall bars, 54.0 and 52.0 grams, and the tiny difference between them, 2.0 ± 0.2 grams.](../../images/err-ex2.svg)

Each mass was good to 0.2%, and still the answer is only good to 10%. Taking one big number from another big number is a trap. If you can, measure the small thing directly, or use more water.

## Multiplying and dividing: add the percentages
<!-- bite: 6923b216-13a8-4661-a345-b03b97395339 -->

Now you multiply length by width, or divide mass by volume. The units are different, so adding grams to centimetres makes no sense. But percentages have no units. Those we can add.

> **When quantities are multiplied or divided, their relative (or percentage) errors are added.**

$$\text{If } y = ab \text{ or } y = \frac ab, \text{ then } \frac{\Delta y}{y} = \frac{\Delta a}{a} + \frac{\Delta b}{b}$$

The steps are always the same:

1. Work out the answer in the normal way.
2. Find the percentage error of each thing you measured.
3. Add the percentages.
4. Turn the total back into an absolute error.

## Worked example 3: the density of a block
<!-- bite: 6e8198cc-e92e-4455-bff2-83f2c6b21261 -->

**A block has mass $270 \pm 1$ g, length $10.0 \pm 0.1$ cm, width $5.0 \pm 0.1$ cm and thickness $2.0 \pm 0.1$ cm. Find its density $\rho$ ("rho", the mass of each cubic centimetre) with its error.**

$$\begin{aligned}
\rho &= \frac{m}{l \times w \times t} &&\text{put the values in} \\
&= \frac{270}{10.0 \times 5.0 \times 2.0} &&\text{multiply the bottom} \\
&= \frac{270}{100} &&\text{divide} \\
&= 2.70 \text{ g/cm}^3
\end{aligned}$$

| Quantity | Error ÷ value | Percentage |
| :--- | :--- | --: |
| mass | $1 \div 270$ | 0.37% |
| length | $0.1 \div 10.0$ | 1% |
| width | $0.1 \div 5.0$ | 2% |
| thickness | $0.1 \div 2.0$ | 5% |
| **total** | | **8.37%** |

$$\begin{aligned}
\Delta\rho &= 8.37\% \times \rho &&\text{put } \rho \text{ in} \\
&= 0.0837 \times 2.70 &&\text{multiply} \\
&= 0.226
\end{aligned}$$

So $\boldsymbol{\rho = 2.7 \pm 0.2 \text{ g/cm}^3}$.

![Bars for the percentage errors: mass 0.37, length 1, width 2, thickness 5, and the total 8.37.](../../images/err-ex3.svg)

Look at which bar is tallest. Buying a better balance would change almost nothing. Measure the **thickness** better, with a micrometer. This is why we do error analysis at all: it tells you where to spend your effort.

## Powers: multiply the percentage
<!-- bite: 702c5f99-58e4-4a68-990b-d458ec233ace -->

What about $x^2$? It is just $x \times x$, so the percentage error is added twice. And $x^3$ adds it three times.

> **When a quantity is raised to a power, its percentage error is multiplied by that power.**

$$\text{If } y = x^n, \text{ then } \frac{\Delta y}{y} = n\,\frac{\Delta x}{x}$$

A square root is the power $\frac12$, so it **halves** the percentage error. A minus sign in the power is ignored: $\dfrac{1}{x^2}$ still adds 2 times. And a pure number, such as $\pi$ or 4, has no error at all, so leave it out of the table.

## Worked example 4: the volume of a ball
<!-- bite: d0bb30a5-4cc4-4cee-91f1-2846f3b9bf21 -->

**A steel ball has a diameter of $2.00 \pm 0.02$ cm. Find its volume with its error. The volume of a ball is $V = \dfrac{\pi d^3}{6}$.**

$$\begin{aligned}
V &= \frac{\pi d^3}{6} &&\text{put } d \text{ in} \\
&= \frac{\pi \times 2.00^3}{6} &&\text{work it out} \\
&= 4.19 \text{ cm}^3
\end{aligned}$$

$$\begin{aligned}
\frac{\Delta V}{V} &= 3 \times \frac{\Delta d}{d} &&\text{put the values in} \\
&= 3 \times \frac{0.02}{2.00} &&\text{divide} \\
&= 3 \times 1\% &&\text{multiply} \\
&= 3\%
\end{aligned}$$

$$\begin{aligned}
\Delta V &= 3\% \times V &&\text{put } V \text{ in} \\
&= 0.03 \times 4.19 &&\text{multiply} \\
&= 0.13 \text{ cm}^3
\end{aligned}$$

So $\mathbf{V = 4.2 \pm 0.1 \text{ cm}^3}$.

![d has 1 percent. d squared has two blocks of 1 percent. d cubed has three.](../../images/err-ex4.svg)

## Worked example 5: g from a pendulum
<!-- bite: f47f5c72-115c-490e-9734-d2d16ca80be5 -->

**A pendulum is $1.000 \pm 0.002$ m long, and 20 swings take $40.2 \pm 0.2$ s. Find $g$, the acceleration due to gravity, with its error. Use $g = \dfrac{4\pi^2l}{T^2}$, where $T$ is the time for one swing.**

$$\begin{aligned}
T &= \frac{\text{time}}{\text{number of swings}} &&\text{put the values in} \\
&= \frac{40.2}{20} &&\text{divide} \\
&= 2.01 \text{ s}
\end{aligned}$$

$$\begin{aligned}
g &= \frac{4\pi^2l}{T^2} &&\text{put the values in} \\
&= \frac{4\pi^2 \times 1.000}{2.01^2} &&\text{work it out} \\
&= 9.77 \text{ m/s}^2
\end{aligned}$$

Dividing by 20 doesn't change a percentage, so $T$ has the same percentage error as the 40.2 s: $\dfrac{0.2}{40.2} = 0.5\%$. The length has $\dfrac{0.002}{1.000} = 0.2\%$.

$$\begin{aligned}
\frac{\Delta g}{g} &= \frac{\Delta l}{l} + 2 \times \frac{\Delta T}{T} &&\text{put the percentages in} \\
&= 0.2\% + 2 \times 0.5\% &&\text{multiply} \\
&= 0.2\% + 1.0\% &&\text{add} \\
&= 1.2\%
\end{aligned}$$

$$\begin{aligned}
\Delta g &= 1.2\% \times g &&\text{put } g \text{ in} \\
&= 0.012 \times 9.77 &&\text{multiply} \\
&= 0.12
\end{aligned}$$

So $\mathbf{g = 9.8 \pm 0.1 \text{ m/s}^2}$.

![Timing 20 swings gives a 1.2 percent error in g. Timing one swing gives 20.1 percent.](../../images/err-ex5.svg)

Why 20 swings and not 1? Your thumb is wrong by 0.2 s either way. Over one swing that is 10%, and $T$ is squared, so $g$ would be wrong by about 20%. Over 20 swings, the same 0.2 s is almost nothing.

## Correcting a zero error
<!-- bite: 8762de4f-5c90-4ed1-afdb-b1059febd7d0 -->

Some systematic errors are easy to catch. Before you use a micrometer, close it on nothing. Before you use a balance, look at it empty. If it doesn't say 0, what it says is the **zero error**.

> **True value = reading − zero error.**

If the instrument says something *below* zero when it should say 0, the zero error is negative. Taking away a negative number adds it, so the true value is bigger than the reading.

## Worked example 6: a micrometer that doesn't close at 0
<!-- bite: 1c894ef4-6c42-41f7-a7b0-6ed623be24b3 -->

**A micrometer reads 0.03 mm when its jaws are closed. Three readings of a wire's diameter are 1.28, 1.27 and 1.29 mm. What is the true diameter?**

$$\begin{aligned}
\bar d &= \frac{1.28 + 1.27 + 1.29}{3} &&\text{add the top} \\
&= \frac{3.84}{3} &&\text{divide} \\
&= 1.28 \text{ mm}
\end{aligned}$$

$$\begin{aligned}
\text{True value} &= \text{reading} - \text{zero error} &&\text{put the values in} \\
&= 1.28 - 0.03 &&\text{subtract} \\
&= \mathbf{1.25 \text{ mm}}
\end{aligned}$$

![With closed jaws the micrometer says 0.03 mm. With the wire it says 1.28 mm. The true diameter is 1.25 mm.](../../images/err-ex6.svg)

Taking the mean dealt with the random error. The subtraction dealt with the systematic one. You need both.

## How many figures to write
<!-- bite: 172f3585-553c-4cfa-956a-8edb343bae2e -->

Your calculator says $g = 9.7715\ldots$ Please, don't write all of that. If the error is 0.1, those last digits mean nothing.

1. Round the **error** to one figure. (If that figure is a 1, you may keep two.)
2. Round the **value** to the same decimal place as the error.

So $2.70 \pm 0.226$ becomes $2.7 \pm 0.2$, and $4.189 \pm 0.126$ becomes $4.2 \pm 0.1$. Do the rounding once, at the end.

## Check your understanding
<!-- bite: 69edcf31-38cf-497e-80cf-f9b73177cb81 -->

1. <!-- q: mcq id="f723c997" -->
   A kitchen scale shows 20 g with nothing on it. What kind of error does it put on every reading?

   - [ ] A random error
   - [x] A systematic error
   - [ ] A reading error of half a division
   - [ ] No error, if you take many readings

   <details><summary>Answer</summary>

   It adds 20 g every time, in the same direction, so it is systematic. The average of many readings is still 20 g too big. Subtract 20 g.

   </details>

2. <!-- q: gap id="582c4f6e" answers="precise;accurate" -->
   Readings that are close to each other are ___. Readings that are close to the true value are ___.

   <details><summary>Answer</summary>

   Precise, and accurate. Readings can be precise and still all be wrong.

   </details>

3. <!-- q: mcq id="14df09a6" -->
   You calculate $y = a - b$. What is $\Delta y$?

   - [ ] $\Delta a - \Delta b$
   - [x] $\Delta a + \Delta b$
   - [ ] $\Delta a \times \Delta b$
   - [ ] 0

   <details><summary>Answer</summary>

   Errors are added even when the values are subtracted, because $a$ could be too big while $b$ is too small.

   </details>

4. <!-- q: open id="b6e43e42" -->
   To find the thickness of one sheet of paper, a student measures 200 sheets together with a ruler, and divides by 200. Why is this better than measuring one sheet?

   <details><summary>Answer</summary>

   The ruler's error of 0.5 mm is the same in both cases. One sheet is about 0.1 mm thick, so the error would be bigger than the paper. Spread over 200 sheets, the error in one sheet is only $0.5 \div 200 = 0.0025$ mm.

   </details>

## Check your understanding: worked problems
<!-- bite: cd883d3a-11f6-4f01-a512-2d0eb5fb9772 -->

1. <!-- q: open id="bbdecd5b" -->
   Five readings of a current are 2.41, 2.44, 2.40, 2.43 and 2.42 A. Write the current with its error, using half the range.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \bar I &= \frac{2.41 + 2.44 + 2.40 + 2.43 + 2.42}{5} &&\text{add the top} \\
   &= \frac{12.10}{5} &&\text{divide} \\
   &= 2.42 \text{ A}
   \end{aligned}$$

   $$\begin{aligned}
   \Delta I &= \frac{\text{largest} - \text{smallest}}{2} &&\text{put the readings in} \\
   &= \frac{2.44 - 2.40}{2} &&\text{work it out} \\
   &= 0.02 \text{ A}
   \end{aligned}$$

   So $I = \mathbf{2.42 \pm 0.02 \text{ A}}$.

   </details>

2. <!-- q: exact id="8a06947d" answer="0.3" accept="0.3 cm" -->
   Two rods are $8.0 \pm 0.1$ cm and $12.0 \pm 0.2$ cm long. They are joined end to end. What is the error in the total length, in cm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \Delta y &= \Delta a + \Delta b &&\text{put the errors in} \\
   &= 0.1 + 0.2 &&\text{add} \\
   &= \mathbf{0.3 \text{ cm}}
   \end{aligned}$$

   The length is $20.0 \pm 0.3$ cm.

   </details>

3. <!-- q: exact id="bc9bd330" answer="4" accept="4%" -->
   A resistor has $V = 5.0 \pm 0.1$ V across it and $I = 1.00 \pm 0.02$ A through it. Its resistance is $R = \dfrac VI$. What is the percentage error in $R$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{\Delta R}{R} &= \frac{\Delta V}{V} + \frac{\Delta I}{I} &&\text{put the values in} \\
   &= \frac{0.1}{5.0} + \frac{0.02}{1.00} &&\text{turn each into a percentage} \\
   &= 2\% + 2\% &&\text{add} \\
   &= \mathbf{4\%}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="ec289bd0" answer="6" accept="6%" -->
   The side of a cube is known to 2%. To what percentage is its volume known?

   <details><summary>Answer</summary>

   The volume is $V = s^3$.

   $$\begin{aligned}
   \frac{\Delta V}{V} &= 3 \times \frac{\Delta s}{s} &&\text{put the percentage in} \\
   &= 3 \times 2\% &&\text{multiply} \\
   &= \mathbf{6\%}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="411334f4" answer="7.46" accept="7.46 mm" -->
   A vernier caliper reads $-0.04$ mm when it is closed. A bolt reads 7.42 mm. What is its true diameter in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{True value} &= \text{reading} - \text{zero error} &&\text{put the values in} \\
   &= 7.42 - (-0.04) &&\text{two minus signs make a plus} \\
   &= 7.42 + 0.04 &&\text{add} \\
   &= \mathbf{7.46 \text{ mm}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: cca11b81-1e12-43fa-98e7-9a99b8341f05 -->

1. <!-- card: id="a7548b95" --> What is the difference between a systematic and a random error?

   <details><summary>Answer</summary>

   A systematic error shifts every reading the same way. A random error scatters the readings on both sides.

   </details>

2. <!-- card: id="34873346" --> Which kind of error does taking an average reduce?

   <details><summary>Answer</summary>

   Only the random error.

   </details>

3. <!-- card: id="a45524c5" --> What do you add when you add or subtract quantities?

   <details><summary>Answer</summary>

   The absolute errors.

   </details>

4. <!-- card: id="b26bae75" --> What do you add when you multiply or divide quantities?

   <details><summary>Answer</summary>

   The relative (percentage) errors.

   </details>

5. <!-- card: id="e2db4525" --> What happens to the percentage error of $x$ in $x^n$?

   <details><summary>Answer</summary>

   It is multiplied by $n$.

   </details>

6. <!-- card: id="67a6f87f" --> How do you correct a zero error?

   <details><summary>Answer</summary>

   True value = reading − zero error.

   </details>

## Before moving on
<!-- bite: 1be7589a-3764-4267-8997-099b15b8c23d -->

You are done when you can, with the lesson closed:

- [ ] Explain the stretched tape and the shaky hand, with their proper names.
- [ ] Write five readings as a value with an error.
- [ ] Find the error in $\rho = \dfrac{m}{lwt}$ and in $g = \dfrac{4\pi^2l}{T^2}$.

Half the range uses only two of your readings, the smallest and the largest. What about all the others? **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/12-the-theory-of-errors-2|The Theory of Errors 2]], where every reading counts.

## Related
<!-- bite: e4a4cb70-eefa-4580-8067-c5a7e1fbb81b -->

- [[physics/03-errors-and-graphs|Errors and Graphs]]: finding a result, and its error, from a graph
- [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/01-dispersion|Dispersion]]: other ways to say how spread out numbers are

## About this lesson
<!-- bite: 6b83269e-0030-4e69-a033-f9c41a0c1b04 -->

**Level:** Foundation. Part 1 of 2 on the theory of errors. **Covers:** systematic and random errors, accuracy and precision, reading error, absolute, relative and percentage errors, how errors combine in sums, products and powers (the worst case), zero errors, and rounding. Every answer is checked, and every picture drawn, by `scripts/diagrams/lab_100.py`.
