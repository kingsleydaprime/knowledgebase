---
id: 5ba4d98e-4840-4315-b3d5-d790d8ea3e4c
---

# Dimensional Analysis

**You can only add things of the same kind, and that one childish rule can catch a wrong formula and even discover a right one.**

## Before you start
<!-- bite: b1055468-8217-4418-a680-a167d92d2976 -->

- You can find the dimensions of a quantity: [[physics/01-units-and-dimensions|Units and Dimensions]].
- You can solve small equations and use powers: [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]].

**What you will be able to do after this lesson:**

1. Check a formula by its dimensions.
2. Find the dimensions of an unknown constant.
3. Work out the shape of a formula that you have never seen.
4. Say what the method can't do.

## What dimensional analysis is
<!-- bite: b9d950a0-b24e-49ad-a985-cda127587892 -->

Three goats plus two hours is what? Nobody knows, and nobody ever will.

> **Dimensional analysis is using the dimensions of quantities to check a formula, or to work out its form.**

It stands on one rule:

> **The principle of homogeneity: in a correct equation, every term has the same dimensions.**

**Homogeneous** means "of the same kind". A **term** is a piece that is added, subtracted or put on one side of the equals sign.

![Terms on a balance: L plus L equals L is level, and L plus T is crossed out.](images/dan-rule.svg)

## Use 1: checking a formula
<!-- bite: f784f45f-4886-48a3-82a0-8bb49917ca8b -->

1. Write the dimensions of **each term**.
2. Ignore pure numbers such as $\frac12$ and $\pi$.
3. Compare. If any term is different, the formula is **wrong**.

![Three steps: dimensions of each term, ignore the pure numbers, compare.](images/dan-steps.svg)

## Worked example 1: a good formula
<!-- bite: 67335595-9cc8-47a0-bfdb-f89f4bad47d7 -->

**Check $s = ut + \frac12at^2$, where $s$ is a distance.**

$$\begin{aligned}
[s] &= \text{L} &&\text{now do the first term on the right} \\
[ut] &= \text{LT}^{-1} \times \text{T} &&\text{cancel T} \\
&= \text{L} &&\text{now do the second term} \\
[at^2] &= \text{LT}^{-2} \times \text{T}^2 &&\text{cancel T²} \\
&= \mathbf{L}
\end{aligned}$$

All three are L, so the formula **may** be right.

![Three boxes, s, ut and half a t squared, each marked L.](images/dan-ex1.svg)

## Worked example 2: catch the mistake
<!-- bite: ef1db809-e24e-4990-99a6-f923a9d8b3f1 -->

**In an exam you half remember the speed of a body dropped from a height $h$. Is it $v = 2gh$ or $v = \sqrt{2gh}$?**

$$\begin{aligned}
[gh] &= \text{LT}^{-2} \times \text{L} &&\text{add the powers of L} \\
&= \text{L}^2\text{T}^{-2} &&\text{take the square root} \\
[\sqrt{gh}] &= \mathbf{LT^{-1}}
\end{aligned}$$

A speed is LT⁻¹. So $v = 2gh$ is **wrong**, and $\boldsymbol{v = \sqrt{2gh}}$ can be right.

![Two formulas on test: 2gh fails and the square root of 2gh passes.](images/dan-ex2.svg)

You have just been saved by goats and hours.

## Use 2: the dimensions of a constant
<!-- bite: c4e265d1-c715-4431-b5fa-63c4f1aa732e -->

Sometimes one letter in the formula is a stranger. Make it the subject, and its dimensions appear.

## Worked example 3: how sticky is oil?
<!-- bite: 93753639-e581-4a82-bd8e-736080e1cdf1 -->

**The drag on a small ball that falls slowly through a liquid is $F = 6\pi\eta rv$. Here $r$ is its radius and $v$ its speed. Find the dimensions and unit of $\eta$, the viscosity.**

**Viscosity** says how thick and sticky a liquid is. Honey has more of it than water.

$$\begin{aligned}
F &= 6\pi\eta rv &&\text{make η the subject} \\
\eta &= \frac{F}{6\pi rv} &&\text{put the dimensions in, and drop 6π} \\
[\eta] &= \frac{\text{MLT}^{-2}}{\text{L} \times \text{LT}^{-1}} &&\text{add the powers below} \\
&= \frac{\text{MLT}^{-2}}{\text{L}^2\text{T}^{-1}} &&\text{subtract the powers} \\
&= \mathbf{ML^{-1}T^{-1}}
\end{aligned}$$

So its unit is **kg/(m s)**, which is the same as Pa s.

![A ball falling through oil, with its weight down and the drag up.](images/dan-ex3.svg)

## Use 3: finding a formula
<!-- bite: 9502407e-6f1d-45f4-a162-b919f1cc86ff -->

Now the magic. You need a good guess about **what the answer depends on**.

1. List the quantities that could matter.
2. Write the answer as a number $k$ times each quantity to an unknown power.
3. Put the dimensions in.
4. Match the powers of M, of L and of T.
5. Solve the small equations.

![The five steps, from guessing the quantities to solving for the powers.](images/dan-find.svg)

The number $k$ stays unknown. An experiment, or a full theory, must find it.

## Worked example 4: the swing of a pendulum
<!-- bite: e490f378-3bc4-459a-9e9c-4e8c1c6412fc -->

**A small weight of mass $m$ swings on a string of length $l$. Find a formula for the time $T_p$ of one swing.**

It may depend on $m$, $l$ and $g$. So let $T_p = k\,m^a\,l^b\,g^c$.

$$\begin{aligned}
[T_p] &= [m]^a[l]^b[g]^c &&\text{put the dimensions in} \\
\text{T} &= \text{M}^a\ \text{L}^b\ (\text{LT}^{-2})^c &&\text{collect the powers of each letter} \\
\text{M}^0\text{L}^0\text{T}^1 &= \text{M}^a\ \text{L}^{b+c}\ \text{T}^{-2c}
\end{aligned}$$

![A pendulum with its mass, length and gravity marked.](images/dan-ex4.svg)

Match the powers on the two sides. The solution is in the next part.

## The pendulum, solved
<!-- bite: d81b6e5a-ae50-4c44-8fcc-ef7f06010188 -->

- **M:** $a = 0$.
- **T:** $-2c = 1$, so $c = -\frac12$.
- **L:** $b + c = 0$, so $b = \frac12$.

$$\begin{aligned}
T_p &= k\,m^0\,l^{1/2}\,g^{-1/2} &&\text{write the halves as a square root} \\
&= \boldsymbol{k\sqrt{\frac{l}{g}}}
\end{aligned}$$

Look at what fell out. $a = 0$, so **the mass doesn't matter**. A heavy bob and a light one swing together. We learned that without touching a string.

## Finding k with one experiment
<!-- bite: b0e21fe6-045d-4faa-b9a8-bd2230bd6b88 -->

**A pendulum 1.00 m long takes 2.01 s for one swing. Take $g = 9.8$ m/s². Find $k$.**

$$\begin{aligned}
T_p &= k\sqrt{\frac{l}{g}} &&\text{make k the subject} \\
k &= T_p\sqrt{\frac{g}{l}} &&\text{put the values in} \\
&= 2.01 \times \sqrt{\frac{9.8}{1.00}} &&\text{take the root} \\
&= 2.01 \times 3.13 &&\text{multiply} \\
&= \mathbf{6.29}
\end{aligned}$$

![A graph of the time of a swing against the square root of the length over g: a line whose slope is k.](images/dan-k.svg)

Theory gives $2\pi = 6.28$. One measurement, and the whole formula is ours: $T_p = 2\pi\sqrt{\dfrac lg}$.

## Worked example 5: a wave on a string
<!-- bite: 6dcf541a-86cf-46ba-b36a-40281bec71ce -->

**The speed $v$ of a wave on a guitar string depends on the pull $F$ and the mass of each metre, $\mu$. Find the formula.**

$[\mu] = \text{ML}^{-1}$. Let $v = kF^a\mu^b$.

$$\begin{aligned}
[v] &= [F]^a[\mu]^b &&\text{put the dimensions in} \\
\text{LT}^{-1} &= (\text{MLT}^{-2})^a(\text{ML}^{-1})^b &&\text{collect the powers of each letter} \\
\text{M}^0\text{L}^1\text{T}^{-1} &= \text{M}^{a+b}\ \text{L}^{a-b}\ \text{T}^{-2a}
\end{aligned}$$

- **T:** $-2a = -1$, so $a = \frac12$.
- **M:** $a + b = 0$, so $b = -\frac12$.
- **L, as a check:** $a - b = \frac12 + \frac12 = 1$. It agrees.

$$\boldsymbol{v = k\sqrt{\frac{F}{\mu}}}$$

![A plucked string pulled tight, with a wave running along it.](images/dan-ex5.svg)

A tighter string is faster, and a thicker one slower. Every guitar player knows it. (Here $k = 1$.)

## What it can't do
<!-- bite: 803995ac-842d-486b-a424-30d74334e621 -->

- It can't find **pure numbers** such as $\frac12$ or $2\pi$.
- It can't prove that a formula is right. $s = ut + at^2$ passes the test, and it is wrong.
- In mechanics it gives **three** equations, for M, L and T. So it can find at most **three** unknown powers.
- It can't find formulas with **sums**, such as $ut + \frac12at^2$, or with sines and logs.
- If you forget a quantity that matters, the answer is wrong or there is none.

![A sieve: formulas with bad dimensions are caught, but a wrong half slips through.](images/dan-sieve.svg)

One gift comes with this. What goes **inside** a sine, a log or $e^x$ must have **no dimensions**. In $\sin\omega t$, $[\omega t] = \text{T}^{-1} \times \text{T} = 1$. Good.

## Common pitfalls
<!-- bite: 2770f475-33c4-4004-a01c-5641c24d91d5 -->

- **"It passes, so it is right."** It only *may* be right.
- **Forgetting that $g$ has dimensions.** It is an acceleration, LT⁻².
- **Adding powers wrongly.** $(\text{LT}^{-2})^c$ gives $\text{L}^c\text{T}^{-2c}$. The power hits both letters.
- **Comparing sides only.** Check **every** term.

## Check your understanding
<!-- bite: 94dd84ad-3973-4e1e-85aa-c35448fb1162 -->

1. <!-- q: mcq id="bb9f7709" -->
   Which of these can't be right? ($v, u$ are speeds, $a$ an acceleration, $s$ a distance, $t$ a time.)

   - [ ] $v = u + at$
   - [ ] $v^2 = u^2 + 2as$
   - [x] $v = u + as$
   - [ ] $s = \frac12(u + v)t$

   <details><summary>Answer</summary>

   $[as] = \text{LT}^{-2} \times \text{L} = \text{L}^2\text{T}^{-2}$, which isn't a speed.

   </details>

2. <!-- q: mcq id="ecd4118b" -->
   $s = ut + 5at^2$ passes the test of dimensions. What do we know?

   - [ ] It is correct
   - [x] It may be correct, but the number 5 can't be checked this way
   - [ ] It is wrong
   - [ ] $5$ has the dimensions of time

   <details><summary>Answer</summary>

   Pure numbers have no dimensions, so the method can't see them.

   </details>

3. <!-- q: mcq id="b5a6385e" -->
   In $y = A\sin(kx)$, $x$ is a length. What are the dimensions of $k$?

   - [ ] L
   - [x] L⁻¹
   - [ ] none
   - [ ] LT⁻¹

   <details><summary>Answer</summary>

   $kx$ must have no dimensions, so $k$ cancels L.

   </details>

4. <!-- q: gap id="5bf4d8a3" answers="homogeneity;same" -->
   The principle of ___ says that every term in a correct equation has the ___ dimensions.

   <details><summary>Answer</summary>

   You can only add things of the same kind.

   </details>

5. <!-- q: open id="e285cd65" -->
   Why can the method find at most three unknown powers in mechanics?

   <details><summary>Answer</summary>

   Mechanics has three base dimensions, M, L and T. Each gives one equation, and three equations can find three unknowns.

   </details>

## Check your understanding: worked problems
<!-- bite: 09e948ef-2426-4ae8-b8c3-0f31fc613022 -->

1. <!-- q: open id="f447e82e" -->
   Check $E = \frac12mv^2$ by dimensions.

   <details><summary>Answer</summary>

   $[mv^2] = \text{M} \times (\text{LT}^{-1})^2 = \text{ML}^2\text{T}^{-2}$, which is an energy. So it may be right.

   </details>

2. <!-- q: open id="1a77eb72" -->
   The force towards the centre on a body going round a circle depends on its mass $m$, speed $v$ and radius $r$. Find the formula.

   <details><summary>Answer</summary>

   Let $F = km^av^br^c$.

   $$\begin{aligned}
   \text{MLT}^{-2} &= \text{M}^a(\text{LT}^{-1})^b\text{L}^c &&\text{collect the powers of each letter} \\
   &= \text{M}^a\text{L}^{b+c}\text{T}^{-b}
   \end{aligned}$$

   M: $a = 1$. T: $b = 2$. L: $b + c = 1$, so $c = -1$.

   $F = \boldsymbol{k\dfrac{mv^2}{r}}$. (Theory gives $k = 1$.)

   </details>

3. <!-- q: open id="43451a9c" -->
   The pressure $p$ at depth $h$ in a liquid depends on $h$, the density $\rho$ and $g$. Find the formula.

   <details><summary>Answer</summary>

   Let $p = kh^a\rho^bg^c$.

   $$\begin{aligned}
   \text{ML}^{-1}\text{T}^{-2} &= \text{L}^a(\text{ML}^{-3})^b(\text{LT}^{-2})^c &&\text{collect the powers of each letter} \\
   &= \text{M}^b\text{L}^{a-3b+c}\text{T}^{-2c}
   \end{aligned}$$

   M: $b = 1$. T: $c = 1$. L: $a - 3 + 1 = -1$, so $a = 1$.

   $p = \boldsymbol{kh\rho g}$. (Theory gives $k = 1$.)

   </details>

4. <!-- q: open id="13a5bea2" -->
   In $x = Ae^{-bt}$, $x$ is a length and $t$ a time. Find the dimensions of $A$ and $b$.

   <details><summary>Answer</summary>

   $bt$ must have no dimensions, so $[b] = \mathbf{T^{-1}}$. Then $e^{-bt}$ is a pure number, so $[A] = [x] = \mathbf{L}$.

   </details>

5. <!-- q: open id="86b6dc36" -->
   A pendulum takes 2.0 s for one swing on Earth. The formula is $T_p = k\sqrt{\frac lg}$. On the Moon $g$ is one sixth as big. How long does a swing take there?

   <details><summary>Answer</summary>

   $k$ and $l$ don't change, so $T_p$ grows as $\sqrt{\frac1g}$.

   $$\begin{aligned}
   T_{\text{Moon}} &= T_{\text{Earth}} \times \sqrt{6} &&\text{put the values in} \\
   &= 2.0 \times 2.449 &&\text{multiply} \\
   &= \mathbf{4.9 \text{ s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: d1f94878-36eb-4a02-a6af-f393b3a5e317 -->

1. <!-- card: id="ed7b89fa" --> Define dimensional analysis.

   <details><summary>Answer</summary>

   Using the dimensions of quantities to check a formula, or to work out its form.

   </details>

2. <!-- card: id="cf830dab" --> State the principle of homogeneity.

   <details><summary>Answer</summary>

   In a correct equation, every term has the same dimensions.

   </details>

3. <!-- card: id="c6cbc7d6" --> Does passing the test prove a formula?

   <details><summary>Answer</summary>

   No. It only may be right, because pure numbers can't be checked.

   </details>

4. <!-- card: id="7df4e1c4" --> What must the inside of a sine or a log have?

   <details><summary>Answer</summary>

   No dimensions.

   </details>

5. <!-- card: id="fde141b9" --> How many unknown powers can be found in mechanics?

   <details><summary>Answer</summary>

   At most three, one each for M, L and T.

   </details>

6. <!-- card: id="9c41dd45" --> What are the dimensions of viscosity?

   <details><summary>Answer</summary>

   ML⁻¹T⁻¹.

   </details>

7. <!-- card: id="3308a83a" --> Does the mass of the bob change a pendulum's time?

   <details><summary>Answer</summary>

   No. Its power comes out as zero.

   </details>

## Before moving on
<!-- bite: f0db8d38-c52f-4b2e-98c3-b47b1c9d3f74 -->

You are done when you can, with the lesson closed:

- [ ] Check $v^2 = u^2 + 2as$ by dimensions.
- [ ] Find the pendulum formula up to its number.
- [ ] Give three things that the method can't do.

The number $k$ came from one measurement. But every measurement is a little wrong, so how far can we trust it? **Next:** [[physics/03-errors-and-graphs|Errors and Graphs]].

## Related
<!-- bite: 5f1d47fa-d0b5-496e-898f-0ffd51f8b719 -->

- [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]]: where the $2\pi$ comes from

## About this lesson
<!-- bite: 8726bda6-e9c1-4d02-830e-f5ca1c7b5def -->

**Level:** Foundation. **Covers:** homogeneity, checking formulas, the dimensions of constants, finding a formula, and the limits of the method. Every power is solved again, and every picture drawn, by `scripts/diagrams/physics_101.py`.
