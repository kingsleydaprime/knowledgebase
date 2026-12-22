---
id: ead11f4b-6bd6-4a6e-abe6-b7a9a350618c
---

# Absolute Stability 1: The Circle Criterion

**You can prove that a loop is stable even when you don't know one of its parts exactly.**

## Before you start
<!-- bite: 1b7a7d71-82b9-4cbf-9d84-90d44ebbaa22 -->

Read these first, in this order:

1. [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]], for $j$ (also written $i$, with $j^2 = -1$) and for dividing by a complex number.
2. [[control-theory/43-frequency-response-1|43 — Frequency Response 1: Bode Plots]], for transfer functions, and for what a sine wave does when it goes through a system.
3. [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], for what asymptotically stable means.

[[control-theory/49-nyquist-1|Lesson 49]] has the whole story of Nyquist curves, and [[control-theory/86-nonlinear-systems|lesson 86]] has more about nonlinear parts. The pieces you need are explained here.

By the end of this lesson you can:

1. say what a sector and absolute stability are;
2. state the circle criterion, and explain where its disc comes from;
3. work out points of a Nyquist curve and test them against the disc or the half-plane;
4. say what it means when the test fails.

## What absolute stability is
<!-- bite: 77876754-aedd-4acf-b0c4-b80ab735f292 -->

You buy a valve for a water tank. Nobody can tell you its exact curve of opening against flow. They only promise that it lies between two straight lines. Can you still be sure the water level will settle?

![Left: a loop made of a known linear part G and an unknown curve phi. Right: the curve phi stays inside the wedge between a line of slope a and a line of slope b.](images/ssg531-loop-and-wedge.svg)

The loop has two parts: $G$, which is linear and known, and $\phi$ (a Greek letter, read "fie"), which is a curve we don't know. The wedge between the two lines is called a **sector**.

> **A feedback loop is absolutely stable for a sector if its origin is globally asymptotically stable for every nonlinearity $\phi$ in that sector.**

In short: pick *any* curve in the wedge, start *anywhere*, and the loop settles to rest.

## Think of it like this
<!-- bite: e94777e8-9bed-4609-8eb7-21acf4512c3f -->

You are building a bridge that rests on springs. The seller says, "Each spring is somewhere between soft and stiff." You can't test every spring in the world. So you look for one check on the bridge itself that covers them all.

This lesson has that check. It draws a "keep out" disc on a page, and a curve that belongs to the known part of the loop. If the curve keeps away from the disc, every spring in the range is safe.

**Where the picture stops working.** A real spring gets tired, so its curve changes with time. Here the curve must stay the same for ever. A spring that remembers how it was loaded before isn't covered.

## Terms used in absolute stability
<!-- bite: 27929a61-bb35-4b31-b1f1-3defa43ab7e9 -->

1. **Sector $[a, b]$**: This is the wedge between the lines of slope $a$ and slope $b$. $\phi$ is in it when $a \le \frac{\phi(u)}{u} \le b$ for every $u$ except 0, and $\phi(0) = 0$.
2. **Transfer function**, $G(s)$: This is the rule for the linear part. Its **poles** are the values of $s$ that make its bottom 0. $G$ is **stable** when every pole has a negative real part.
3. **$G(j\omega)$**: This is what you get when you put $s = j\omega$. It is one complex number that says what $G$ does to a sine wave of frequency $\omega$: how much bigger it gets, and how late it comes out.
4. **Nyquist curve**: This is also known as the **locus** of $G(j\omega)$. It is the curve you get by drawing the point $G(j\omega)$ for every $\omega$.

![The Nyquist curve of 1 over (s + 1)(s + 2). Each frequency gives one point, such as 0.1 minus 0.3j for omega = 1. The dashed half is the mirror image, for negative frequencies.](images/ssg531-curve-of-points.svg)

## The disc, stated before any test
<!-- bite: 8a4322f3-b335-4dd7-881c-dd74e3f185fd -->

Suppose $\phi$ is just a straight line, $\phi(u) = ku$. A wave going round the loop is multiplied by $G$, then by $k$, then by $-1$. If it comes back exactly as it left, it goes round for ever:

$$\begin{aligned}
-kG(j\omega) &= 1 &&\text{the wave comes back unchanged} \\
G(j\omega) &= -\frac{1}{k} &&\text{divide both sides by } -k
\end{aligned}$$

So $-\frac{1}{k}$ is a danger point for slope $k$. For all the slopes from $a$ to $b$, the danger points fill the line from $-\frac{1}{a}$ to $-\frac{1}{b}$. Curves that aren't straight need more room, and it turns out that a disc on that line is enough:

![For the sector from 1 to 2, slope 1 gives the point minus 1 and slope 2 gives minus 0.5. The keep-out disc has those two points as the ends of its diameter. Its centre is minus 0.75.](images/ssg531-slopes-to-disc.svg)

Its centre $c$ is halfway between the two ends, and its radius $r$ is half the distance between them:

$$c = -\frac{1}{2}\left(\frac{1}{a} + \frac{1}{b}\right), \qquad r = \frac{1}{2}\left(\frac{1}{a} - \frac{1}{b}\right)$$

## The circle criterion test
<!-- bite: 9c9bee51-7fe5-435d-8f2b-67c8003da1c1 -->

> **The circle criterion: let $G(s)$ be stable, and let $\phi$ be memoryless and in the sector $[a, b]$ with $0 < a < b$. If the Nyquist curve of $G(j\omega)$ stays outside the disc with diameter from $-\frac{1}{a}$ to $-\frac{1}{b}$, and does not go round it, the loop is absolutely stable. If $a = 0$, the curve must stay to the right of the line $\text{Re}\,z = -\frac{1}{b}$.**

Yes, it's a mouthful. Chew it slowly:

1. **$G$ is stable**: check its poles first.
2. **Memoryless**: the output of $\phi$ depends only on the input now, not on the past.
3. **Outside, and not round it**: no point of the curve is in the disc or on its edge, and the disc isn't trapped inside the curve's loop.
4. **If $a = 0$**: as $a$ gets close to 0, $-\frac{1}{a}$ runs away to the left for ever. The disc grows into everything left of $-\frac{1}{b}$, called a **half-plane**. $\text{Re}\,z$ is the real part of a point: how far left or right it is.

**It only works one way.** It is a **sufficient** condition. If the curve passes, the loop is safe. If it fails, *this test* can't promise anything. Another test still might: [[control-theory/109-absolute-stability-2|lesson 109]] saves a loop that fails here.

## Worked example 1: a half-plane pass, sector 0 to 1
<!-- bite: d92e2c88-8b19-4884-8e25-dbf38b1414b1 -->

**The question.** $G(s) = \frac{1}{(s + 1)(s + 2)}$, and $\phi$ is in the sector $[0, 1]$, like a **saturation**. (That is an output that follows its input up to a limit and then stops growing, like a tap that is fully open.) Is the loop absolutely stable?

**The formula.** $a = 0$, so the curve must stay right of $\text{Re}\,z = -\frac{1}{b}$.

**What we know:** $b = 1$, so the line is at $-\frac{1}{1} = -1$. The poles are $-1$ and $-2$, both negative, so $G$ is stable. **What we want:** $G(j) = \ ?$, $G(2j) = \ ?$, and how far left the curve goes.

**Step 1: the point at $\omega = 1$.** Put $s = j$ in:

$$\begin{aligned}
G(j) &= \frac{1}{(j + 1)(j + 2)} &&\text{put } s = j \text{ in} \\
G(j) &= \frac{1}{j^2 + 2j + j + 2} &&\text{open the brackets} \\
G(j) &= \frac{1}{-1 + 2j + j + 2} &&j^2 = -1 \\
G(j) &= \frac{1}{1 + 3j} &&\text{add the like terms}
\end{aligned}$$

To clear $j$ from the bottom, multiply top and bottom by $1 - 3j$ (the same number with the sign of $j$ turned round). The bottom becomes $1^2 + 3^2$:

$$\begin{aligned}
G(j) &= \frac{1 - 3j}{1^2 + 3^2} &&\text{multiply top and bottom by } 1 - 3j \\
G(j) &= \frac{1 - 3j}{10} &&\text{square and add} \\
G(j) &= \mathbf{0.1 - 0.3j} &&\text{divide}
\end{aligned}$$

**Step 2: the point at $\omega = 2$.** Put $s = 2j$ in:

$$\begin{aligned}
G(2j) &= \frac{1}{(2j + 1)(2j + 2)} &&\text{put } s = 2j \text{ in} \\
G(2j) &= \frac{1}{4j^2 + 4j + 2j + 2} &&\text{open the brackets} \\
G(2j) &= \frac{1}{-4 + 4j + 2j + 2} &&j^2 = -1 \\
G(2j) &= \frac{1}{-2 + 6j} &&\text{add the like terms} \\
G(2j) &= \frac{-2 - 6j}{2^2 + 6^2} &&\text{multiply top and bottom by } -2 - 6j \\
G(2j) &= \frac{-2 - 6j}{40} &&\text{square and add} \\
G(2j) &= \mathbf{-0.05 - 0.15j} &&\text{divide}
\end{aligned}$$

**Step 3: how far left does it go?** A computer checks every frequency (you will run it later). The furthest left is $\mathbf{-0.057}$, near $\omega = 2.5$.

**The verdict:** $-0.057$ is to the right of $-1$. So the loop is **absolutely stable for every $\phi$ in $[0, 1]$**.

## Worked example 1 continued: the locus stays clear
<!-- bite: 268b74ac-30e3-4a1c-9d4a-f35fb15a0330 -->

![The Nyquist curve of 1 over (s + 1)(s + 2) stays far to the right of the pink keep-out region, which is everything left of minus 1. The furthest left it goes is minus 0.057.](images/ct-w34-61-halfplane-pass.svg)

The pink part is the half-plane, where the curve must not go. The curve never comes near it. The purple dot is the point we found for $\omega = 2$, $-0.05 - 0.15j$.

Think about what you have just proved. A saturation is safe in this loop. So is any other curve you can draw in the wedge from slope 0 to slope 1. You didn't simulate even one of them.

## Worked example 2: the same shape failing, sector 0 to 10
<!-- bite: e5f0d767-48db-4fe7-9792-f0620fbb4af1 -->

**The question.** Now make both parts stronger: $G(s) = \frac{6}{(s + 1)(s + 2)}$, and $\phi$ is in the sector $[0, 10]$. What does the test say?

**The formula.** $a = 0$ again, so the curve must stay right of $\text{Re}\,z = -\frac{1}{b}$.

**What we know:** $b = 10$, so the line is at $-\frac{1}{10} = -0.1$. The poles are still $-1$ and $-2$. **What we want:** $G(2j) = \ ?$

This $G$ is 6 times the one in worked example 1, so every point is 6 times as far from 0:

$$\begin{aligned}
G(2j) &= 6(-0.05 - 0.15j) &&\text{6 times the point we found before} \\
G(2j) &= \mathbf{-0.3 - 0.9j} &&\text{multiply}
\end{aligned}$$

Its real part is $-0.3$, which is to the *left* of $-0.1$. One bad point is enough.

**The verdict:** the curve goes into the keep-out region, so the circle criterion **gives no guarantee** here.

## Worked example 2 continued: inside the forbidden region
<!-- bite: 5af98cdb-bc3b-42fe-aa26-6aae39c5fa80 -->

![The curve of 6 over (s + 1)(s + 2) goes into the pink keep-out region left of minus 0.1. The point for omega = 2 is inside it.](images/ct-w34-61-halfplane-fail.svg)

Two things happened at once. The curve grew 6 times bigger, and the line moved closer, from $-1$ to $-0.1$. Now the curve goes as far left as $-0.343$.

So is the loop unstable? **We don't know yet.** The test only says, "I can't promise you anything." [[control-theory/109-absolute-stability-2|Lesson 109]] takes this same loop and proves, with a sharper test, that it is absolutely stable after all.

## Worked example 3: a finite disc pass, sector 1 to 2
<!-- bite: 9d9972e1-1f14-4a5e-9f09-09682849b1b2 -->

**The question.** $G(s) = \frac{1}{(s + 1)^3}$, and $\phi$ is in the sector $[1, 2]$. Is the loop absolutely stable?

**The formulas.** $c = -\frac{1}{2}\left(\frac{1}{a} + \frac{1}{b}\right)$ and $r = \frac{1}{2}\left(\frac{1}{a} - \frac{1}{b}\right)$.

**What we know:** $a = 1$ and $b = 2$. All three poles are $-1$, so $G$ is stable. **What we want:** $c = \ ?$, $r = \ ?$, and where the curve goes.

**Step 1: the centre.**

$$\begin{aligned}
c &= -\frac{1}{2}\left(\frac{1}{1} + \frac{1}{2}\right) &&\text{put the values in} \\
c &= -\frac{1}{2}(1 + 0.5) &&\text{divide} \\
c &= -\frac{1}{2}(1.5) &&\text{add} \\
c &= \mathbf{-0.75} &&\text{multiply}
\end{aligned}$$

**Step 2: the radius.**

$$\begin{aligned}
r &= \frac{1}{2}\left(\frac{1}{1} - \frac{1}{2}\right) &&\text{put the values in} \\
r &= \frac{1}{2}(1 - 0.5) &&\text{divide} \\
r &= \frac{1}{2}(0.5) &&\text{subtract} \\
r &= \mathbf{0.25} &&\text{multiply}
\end{aligned}$$

So the disc runs from $-1$ to $-0.5$.

**Step 3: where the curve crosses the real axis.** That happens at $\omega = \sqrt{3} = 1.73$. Work out the bottom, $(1 + \sqrt{3}j)^3$, starting with the square:

$$\begin{aligned}
(1 + \sqrt{3}j)^2 &= 1 + 2\sqrt{3}j + 3j^2 &&\text{open the bracket} \\
(1 + \sqrt{3}j)^2 &= 1 + 2\sqrt{3}j - 3 &&j^2 = -1 \\
(1 + \sqrt{3}j)^2 &= -2 + 2\sqrt{3}j &&\text{subtract}
\end{aligned}$$

Multiply by $1 + \sqrt{3}j$ once more:

$$\begin{aligned}
(1 + \sqrt{3}j)^3 &= (-2 + 2\sqrt{3}j)(1 + \sqrt{3}j) &&\text{the cube is the square times one more} \\
(1 + \sqrt{3}j)^3 &= -2 - 2\sqrt{3}j + 2\sqrt{3}j + 6j^2 &&\text{open the brackets} \\
(1 + \sqrt{3}j)^3 &= -2 + 6j^2 &&\text{the } j \text{ terms cancel} \\
(1 + \sqrt{3}j)^3 &= -2 - 6 &&j^2 = -1 \\
(1 + \sqrt{3}j)^3 &= -8 &&\text{subtract}
\end{aligned}$$

So $G(\sqrt{3}j) = \frac{1}{-8} = \mathbf{-0.125}$.

**Step 4: how close does the curve get?** From the centre to that crossing is $0.75 - 0.125 = 0.625$, more than the radius of $0.25$. Checking every frequency by computer, the closest the curve comes to the centre is $\mathbf{0.536}$. That is still more than twice the radius.

**The verdict:** the curve stays outside the disc and doesn't go round it. The loop is **absolutely stable for every $\phi$ in $[1, 2]$**.

## Worked example 3 continued: clear of the disc
<!-- bite: e9ca1a6d-0af7-45ee-a654-9569c3454f72 -->

![The curve of 1 over (s + 1) cubed stays to the right of the red disc, which has centre minus 0.75 and radius 0.25. The curve crosses the real axis at minus 0.125.](images/ct-w34-61-disc-pass.svg)

The furthest left the curve goes is $-0.25$. The disc starts at $-0.5$ and lies further left still. So the curve can't touch it.

Does the curve go round the disc? No: the disc is outside the curve's loop, not trapped inside it. Always look for this too.

## Worked example 4: a finite disc failure, sector 4 to 16
<!-- bite: 53b79512-5f15-47b9-9553-bd494ee45c37 -->

**The question.** The same $G(s) = \frac{1}{(s + 1)^3}$, but now $\phi$ is steeper: the sector is $[4, 16]$. What does the test say?

**The formulas.** $c = -\frac{1}{2}\left(\frac{1}{a} + \frac{1}{b}\right)$ and $r = \frac{1}{2}\left(\frac{1}{a} - \frac{1}{b}\right)$.

**What we know:** $a = 4$, $b = 16$, and the curve crosses the real axis at $-0.125$. **What we want:** $c = \ ?$, $r = \ ?$, and whether $-0.125$ is inside.

**Step 1: the centre.**

$$\begin{aligned}
c &= -\frac{1}{2}\left(\frac{1}{4} + \frac{1}{16}\right) &&\text{put the values in} \\
c &= -\frac{1}{2}(0.25 + 0.0625) &&\text{divide} \\
c &= -\frac{1}{2}(0.3125) &&\text{add} \\
c &= \mathbf{-0.15625} &&\text{multiply}
\end{aligned}$$

**Step 2: the radius.**

$$\begin{aligned}
r &= \frac{1}{2}\left(\frac{1}{4} - \frac{1}{16}\right) &&\text{put the values in} \\
r &= \frac{1}{2}(0.25 - 0.0625) &&\text{divide} \\
r &= \frac{1}{2}(0.1875) &&\text{subtract} \\
r &= \mathbf{0.09375} &&\text{multiply}
\end{aligned}$$

**Step 3: is the crossing inside?** Its distance from the centre is $0.15625 - 0.125 = \mathbf{0.03125}$. That is less than the radius, $0.09375$. So it is **inside the disc**.

**The verdict:** the circle criterion **gives no guarantee** for the sector $[4, 16]$.

## Worked example 4 continued: the crossing is inside
<!-- bite: e28207fa-38f2-48d8-9b50-1db74eaea484 -->

![A close-up. The same curve goes through the red disc, which has centre minus 0.156 and radius 0.094. The crossing at minus 0.125 is inside.](images/ct-w34-61-disc-fail.svg)

Bigger slopes give danger points closer to 0. So the disc moved from around $-0.75$ to around $-0.156$, right into the curve's path.

This time there really is something bad in the sector. The danger point of slope 8 is $-\frac{1}{8} = -0.125$, exactly where the curve crosses. So the straight line $\phi(u) = 8u$ makes a wave that never dies, and 8 is between 4 and 16.

But the disc didn't tell us that. We found it with a separate check. In worked example 2 the test failed in the same way, and that loop is fine.

## Runnable check: compute the locus points
<!-- bite: 575195cd-e361-44a9-b97f-121cd6082c95 -->

Now let your computer do the checking for worked examples 1 and 2. The program walks through 2001 frequencies, from very slow to very fast. At each one it works out $G(j\omega)$, and it remembers the furthest left it has seen.

You need Python, and nothing else. Save the program in the next section as `nyquist_points.py`. Open a terminal in the same folder and run:

```bash
python3 nyquist_points.py
```

Python writes $j$ as `1j`, and `.real` gives the real part of a complex number.

Before you run it, write down what you expect: which of the two loops will go past its line?

## Runnable check continued: the program
<!-- bite: eac7e77c-f983-4335-987e-a9f30de914d3 -->

This is the whole program:

```python
# nyquist_points.py — run: python3 nyquist_points.py
def G(w, num):
    s = 1j * w
    return num / ((s + 1) * (s + 2))

for num in (1, 6):
    worst = min(G(10 ** (-2 + i * 5 / 2000), num).real for i in range(2001))
    print(f"numerator {num}: smallest real part {worst:.3f}")
print("point at w = 2, numerator 6:", G(2, 6))
```

## Runnable check continued: what you should see
<!-- bite: 075abb12-ad38-403a-96ee-03fdf19a0ad0 -->

```text
numerator 1: smallest real part -0.057
numerator 6: smallest real part -0.343
point at w = 2, numerator 6: (-0.3-0.8999999999999999j)
```

Read it line by line:

1. **$-0.057$** is right of $-1$. Worked example 1 passes.
2. **$-0.343$** is left of $-0.1$. Worked example 2 gets no guarantee.
3. The last line is the point we worked out by hand, $-0.3 - 0.9j$. (Computers store decimals with tiny errors, so $0.9$ shows as $0.8999999999999999$.)

## Common pitfalls
<!-- bite: 3bbb161b-276c-48eb-a0c6-f118d163e653 -->

1. **Reading a failure as "unstable".** The test is only sufficient. When the curve enters the disc, you lose the guarantee. You haven't found a bad $\phi$.
2. **Forgetting the minus sign in $-\frac{1}{a}$.** The disc is on the *negative* side of the real axis. If you draw it at $+\frac{1}{a}$, you are testing the wrong place.
3. **Using the disc formulas when $a = 0$.** You can't divide by 0. The keep-out region is everything left of $-\frac{1}{b}$.

## Common pitfalls continued: hypotheses
<!-- bite: fc968b55-fa68-473e-b69d-b4bf5941257b -->

A **hypothesis** is a condition that must be true before you may use a theorem. These three are easy to skip:

4. **Not checking that $G$ is stable.** "Stay out, and don't go round" is the rule for a stable $G$. If $G$ has poles with positive real parts, the curve *must* go round the disc a certain number of times.
5. **A sector that is only true for small inputs.** $\frac{\phi(u)}{u}$ must stay between $a$ and $b$ for *every* $u$, even huge ones. For a saturation the ratio falls towards 0, so its sector must start at 0.
6. **Using it for parts with memory.** Loose gears and some relays remember the past, so they aren't covered. [[control-theory/111-nonlinear-design-1|Lesson 111]] handles them another way.

## Limits: what the disc does not cover
<!-- bite: e9f8c708-6571-419e-b7a5-433a82b1bc53 -->

- **It is sufficient, not necessary.** It can refuse a loop that is fine, as in worked example 2. The Popov criterion in [[control-theory/109-absolute-stability-2|lesson 109]] accepts more loops.
- **This form needs a stable $G$.** An unstable $G$ needs the version that counts how many times the curve goes round the disc. Poles with a real part of exactly 0 need extra care.
- **$\phi$ must be a fixed curve.** In this lesson it has no memory and doesn't change with time.
- **$\phi$ must pass through the origin**, $\phi(0) = 0$. If it gives an output when the input is 0, you must first measure everything from the loop's real resting point.

## Check your understanding
<!-- bite: cd790353-5809-4ca0-bbad-6b8aed082f34 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bcd7b945" -->
   A loop's Nyquist curve enters the disc of the circle criterion. What follows?

   - [ ] The loop is unstable for some nonlinearity in the sector
   - [x] The criterion gives no guarantee: this test can't decide
   - [ ] The loop is absolutely stable
   - [ ] The sector bounds must be wrong

   <details><summary>Answer</summary>

   The test is only sufficient. Passing proves the loop stable. Failing proves nothing: the loop may be stable or not, and you need another test.

   </details>

2. <!-- q: exact id="8ca34ad2" answer="0.1" -->
   For $G(s) = \frac{1}{(s + 1)(s + 2)}$, what is the real part of $G(j)$, the point at $\omega = 1$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   G(j) &= \frac{1}{(j + 1)(j + 2)} &&\text{put } s = j \text{ in} \\
   G(j) &= \frac{1}{j^2 + 3j + 2} &&\text{open the brackets} \\
   G(j) &= \frac{1}{1 + 3j} &&j^2 = -1 \\
   G(j) &= \frac{1 - 3j}{10} &&\text{multiply top and bottom by } 1 - 3j \\
   G(j) &= 0.1 - 0.3j &&\text{divide}
   \end{aligned}$$

   The real part is the part without $j$: $\mathbf{0.1}$.

   </details>

3. <!-- q: mcq id="7f5bd960" -->
   A saturation follows its input with slope 1, then stops growing at a limit. Why is it in the sector $[0, 1]$ and not $[1, 1]$?

   - [x] Its ratio $\phi(u)/u$ is 1 for small $u$ but falls towards 0 for large $u$
   - [ ] It is not in any sector through the origin
   - [ ] Saturations have slope 0 everywhere
   - [ ] Every sector must start at 0 when $G$ is stable

   <details><summary>Answer</summary>

   Before the limit, the ratio is exactly 1. After it, the output stays the same while $u$ keeps growing, so the ratio falls towards 0. For a limit of 1 and $u = 10$, it is already $\frac{1}{10}$. The sector $[0, 1]$ covers all of these.

   </details>

4. <!-- q: open id="8c3d302a" -->
   The circle criterion's disc has its ends at $-\frac{1}{a}$ and $-\frac{1}{b}$. What goes wrong if you use it with $a = 0$, and what do you use instead?

   <details><summary>Answer</summary>

   Model answer: $\frac{1}{0}$ doesn't exist, so the disc has no left end. As $a$ gets close to 0, that end runs away to the left for ever and the disc becomes a half-plane. So use the line: the curve must stay to the right of $-\frac{1}{b}$.

   </details>

5. <!-- q: open id="7addf7a6" -->
   A colleague says: "The Nyquist curve entered the disc, so some nonlinearity in the sector makes the loop unstable." What is wrong with that claim?

   <details><summary>Answer</summary>

   Model answer: the circle criterion is only sufficient. When the curve enters the disc, the *proof* of stability stops working, but that doesn't prove instability. To make this claim, your colleague must show one $\phi$ in the sector that really makes the loop unstable. A sharper test, such as Popov's in [[control-theory/109-absolute-stability-2|lesson 109]], may even prove the loop stable.

   </details>

## Check your understanding: worked problems
<!-- bite: 3d7d23a0-1ad6-4bca-82ab-b005af2053b0 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="8d5f0f3f" answer="-0.3333" accept="-1/3" sigfigs="2" -->
   For the sector $[2, 6]$, the disc runs from $-\frac{1}{2}$ to $-\frac{1}{6}$. What is its centre, $c = -\frac{1}{2}\left(\frac{1}{a} + \frac{1}{b}\right)$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   c &= -\frac{1}{2}\left(\frac{1}{2} + \frac{1}{6}\right) &&\text{put the values in} \\
   c &= -\frac{1}{2}\left(\frac{3}{6} + \frac{1}{6}\right) &&\text{write } \tfrac{1}{2} \text{ as } \tfrac{3}{6} \\
   c &= -\frac{1}{2}\left(\frac{4}{6}\right) &&\text{add} \\
   c &= -\frac{4}{12} &&\text{multiply} \\
   c &= \mathbf{-\frac{1}{3}} &&\text{divide top and bottom by 4}
   \end{aligned}$$

   As a decimal, that is about $-0.33$.

   </details>

2. <!-- q: exact id="31511865" answer="0.16667" accept="1/6" sigfigs="2" -->
   For the sector $[2, 6]$, what is the radius of the disc, $r = \frac{1}{2}\left(\frac{1}{a} - \frac{1}{b}\right)$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   r &= \frac{1}{2}\left(\frac{1}{2} - \frac{1}{6}\right) &&\text{put the values in} \\
   r &= \frac{1}{2}\left(\frac{3}{6} - \frac{1}{6}\right) &&\text{write } \tfrac{1}{2} \text{ as } \tfrac{3}{6} \\
   r &= \frac{1}{2}\left(\frac{2}{6}\right) &&\text{subtract} \\
   r &= \frac{2}{12} &&\text{multiply} \\
   r &= \mathbf{\frac{1}{6}} &&\text{divide top and bottom by 2}
   \end{aligned}$$

   As a decimal, that is about $0.17$.

   </details>

3. <!-- q: mcq id="312b756c" -->
   The Nyquist curve of $G(s) = \frac{1}{(s + 1)^2}$ goes no further left than $-0.125$. For the sector $[0, 4]$, the circle criterion:

   - [ ] Fails, because $-0.125$ is negative
   - [x] Passes: $-0.125$ is right of $-0.25$, so the curve stays out of the half-plane
   - [ ] Passes, but only when $\phi$ is a straight line
   - [ ] Can't be used until you find the disc's centre

   <details><summary>Answer</summary>

   $a = 0$, so the line is at $-\frac{1}{b} = -\frac{1}{4} = -0.25$. Both poles are $-1$, so $G$ is stable. The curve goes no further left than $-0.125$, which is to the right of the line. So the loop is absolutely stable for every $\phi$ in $[0, 4]$.

   </details>

4. <!-- q: sketch id="294d0690" -->
   Sketch the Nyquist curve of $G(s) = \frac{1}{(s + 1)^3}$ and the circle criterion's disc for the sector $[1, 2]$. Mark where the curve crosses the negative real axis.

   <details><summary>Answer</summary>

   ![Answer sketch: the curve crosses the real axis at minus 0.125, well to the right of the red disc with centre minus 0.75 and radius 0.25.](images/ct-w34-61-disc-pass.svg)

   What to check:
   - The disc has centre $-0.75$ and radius $0.25$, so it runs from $-1$ to $-0.5$.
   - The curve starts at 1 on the real axis, and crosses the negative side at $-0.125$, to the right of the disc.
   - The curve doesn't enter the disc or go round it, so the criterion passes.

   </details>

## Before moving on
<!-- bite: 5e53a591-c6d3-405c-a449-4323e5d8be85 -->

Turn the two slopes into two points, $-\frac{1}{a}$ and $-\frac{1}{b}$. Draw the disc on them. If the curve of a stable $G$ stays out and doesn't go round, every curve in the wedge is safe.

**Done when** you can do worked example 3 without looking, and explain why a failed test doesn't mean "unstable".

**Next:** [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]], a sharper test that accepts the loop in worked example 2.

## Related
<!-- bite: 019291e1-183d-4c81-b1ad-cf759fd11454 -->

- Previous: [[control-theory/107-gradient-system-decomposition|107 — Gradient System Decomposition]], where you find the downhill part of a system you know exactly.
- [[control-theory/106-lyapunov-stability-8|106 — Lyapunov Stability 8: The Lyapunov Equation, Worked]], with the kind of energy that is used to prove the circle criterion.
- [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]], with the whole story of Nyquist curves.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 8f67ec9a-171b-4be4-a5eb-7a18ec694730 -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** sectors, absolute stability, the circle criterion with its disc and half-plane, and testing Nyquist curves against them.

**Where it sits:** lesson 108 of 122, part 1 of 2 on absolute stability, after the Lyapunov lessons.

**Source:** the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Pictures and numbers are checked in `scripts/diagrams/control_wave34.py` and `control_ssg531.py`.
