---
id: cb9b9b7b-90de-47d9-ac5b-31dbdc2a79a7
---

# Absolute Stability 2: The Popov Criterion

**One extra number that you choose can save a loop that the circle criterion refused.**

## Before you start
<!-- bite: 36c00b7f-8a37-4bf5-a049-ba89431fa9e3 -->

Read this first:

1. [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]], for sectors, absolute stability, and how to work out a point $G(j\omega)$. Everything here continues from it.

[[control-theory/49-nyquist-1|Lesson 49]] has more about Nyquist curves, but you don't need it here.

By the end of this lesson you can:

1. state the Popov criterion for a loop with a sector $[0, b]$;
2. work out the Popov value at one frequency, and find how big $q$ must be;
3. turn a loop with a sector $[a, b]$ into one with a sector $[0, b - a]$;
4. spot a loop that no $q$ can save.

## What the Popov criterion is
<!-- bite: c4ad0d5e-7d06-49e9-80b1-305aacebcaa1 -->

In [[control-theory/108-absolute-stability-1|lesson 108]], one loop failed the test, and we said, "We don't know yet." Was the loop bad, or was the test too strict?

The test was too strict. In 1961 Vasile Popov, a Romanian engineer, found a kinder one. It has one free number, $q$. You may try any $q$ you like, and if just one of them works, the loop is safe.

> **The Popov criterion: let $G(s)$ be stable, and let $\phi$ be memoryless and in the sector $[0, b]$. If there is a real number $q$ such that $\text{Re}[(1 + j\omega q)G(j\omega)] + \frac{1}{b} > 0$ for every frequency $\omega$, the loop is absolutely stable.**

Hold on, don't close the page! You already know most of it:

1. **$G$ is stable, $\phi$ is memoryless and in $[0, b]$**: the same conditions as in [[control-theory/108-absolute-stability-1|lesson 108]].
2. **There is a real number $q$**: one good $q$ is enough. The others may fail.
3. **$(1 + j\omega q)G(j\omega)$**: take the point $G(j\omega)$, and multiply it by $1 + j\omega q$.
4. **$\text{Re}[\ldots]$**: keep only the real part, how far left or right the new point is.
5. **For every $\omega$**: the same $q$ must work at all frequencies.

## The Popov plot
<!-- bite: 2cc3c1c7-1007-4c37-a8c3-670698fcae9d -->

Take $\frac{1}{b}$ to the other side, and the test becomes something you can see:

$$\begin{aligned}
\text{Re}[(1 + j\omega q)G(j\omega)] + \frac{1}{b} &> 0 &&\text{the Popov criterion} \\
\text{Re}[(1 + j\omega q)G(j\omega)] &> -\frac{1}{b} &&\text{subtract } \tfrac{1}{b} \text{ from both sides}
\end{aligned}$$

So draw the new curve $(1 + j\omega q)G(j\omega)$. All of it must stay to the right of the line at $-\frac{1}{b}$.

![The grey curve, with q = 0, goes into the pink region left of minus 0.1. The purple curve, with q = 0.5, stays to the right of it.](images/ct-w34-62-popov-rescue.svg)

With $q = 0$ we multiply by 1, so nothing changes. That is the half-plane test from [[control-theory/108-absolute-stability-1|lesson 108]] (grey). With $q = 0.5$ the same loop passes (purple).

## Think of it like this
<!-- bite: 50976002-f8d2-40b3-9f51-c87624e88031 -->

You are moving a sofa into a new flat. You push it at the door standing straight up, and it won't go in. Does that mean the sofa can't fit? Any mover will tell you: tilt it! Try a small tilt, then a bigger one. If one tilt works, the sofa is in the room, and nobody asks how many tilts failed.

The circle criterion only tries the sofa straight up. Popov lets you tilt it, and $q$ is how much you tilt.

**Where the picture stops working.** You can turn a sofa any way you like. Popov allows only one kind of tilt, multiplying by $1 + j\omega q$, with one $q$ for all frequencies. If you make up your own tilt, the promise is gone.

## Terms used in the Popov criterion
<!-- bite: 17e34b61-04ca-4943-8b41-0a0aa621ea1a -->

1. **Popov multiplier**, $q$: This is also known as the **Popov parameter**. It is the one real number that you choose.
2. **Popov value**: This is the left side of the test, $\text{Re}[(1 + j\omega q)G(j\omega)] + \frac{1}{b}$, at one frequency. It must be above 0.
3. **Popov plot**: This is the picture of the test. We draw $(1 + j\omega q)G(j\omega)$ against an upright line. Many textbooks draw $\text{Re}\,G$ across and $\omega\,\text{Im}\,G$ up, and tilt the *line* instead. It goes through $-\frac{1}{b}$ with slope $\frac{1}{q}$. Both give the same answer.
4. **Loop transformation**: This is also known as **sector shifting**. It changes a loop with the sector $[a, b]$ into an equal loop with the sector $[0, b - a]$. Worked example 3 does it.

![The textbook plot of the same loop. The upright dashed line at minus 0.1 cuts the curve. The green line through the same point, tilted for q = 0.5, misses it.](images/ssg531-tilted-line.svg)

## Why the multiplier helps
<!-- bite: 7a96e861-5545-4e84-ae70-046219a792f4 -->

Write the point as $G = R + jI$, where $R$ is its real part and $I$ is the number next to $j$, its **imaginary part** (written $\text{Im}\,G$). Then:

$$\begin{aligned}
(1 + j\omega q)(R + jI) &= R + jI + j\omega qR + j^2\omega qI &&\text{open the brackets} \\
(1 + j\omega q)(R + jI) &= R + jI + j\omega qR - \omega qI &&j^2 = -1
\end{aligned}$$

The real part is everything without $j$, which is $R - \omega qI$. So the Popov value is:

$$\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b}$$

![Three points of the curve, each pushed to the right by omega times q times how deep the point is.](images/ssg531-popov-push.svg)

Our points are *below* the axis, so $\text{Im}\,G$ is negative. Minus a negative number is a plus. So when $q$ is positive, every point is pushed to the **right**, away from the danger.

## Worked example 1: rescuing lesson 108's failure, q = 0.5
<!-- bite: 02ca6d0c-7082-4010-8d3c-fdabf7369710 -->

**The question.** $G(s) = \frac{6}{(s + 1)(s + 2)}$ and $\phi$ is in the sector $[0, 10]$. The circle criterion gave no guarantee, because the curve goes as far left as $-0.343$. Can Popov save this loop?

**The formula.** $\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b} > 0$

**What we know:** $b = 10$, so $\frac{1}{b} = 0.1$. The poles are $-1$ and $-2$, so $G$ is stable. **What we want:** $G(3j) = \ ?$, $q > \ ?$, and the verdict.

**Step 1: the point at $\omega = 3$.**

$$\begin{aligned}
G(3j) &= \frac{6}{(3j + 1)(3j + 2)} &&\text{put } s = 3j \text{ in} \\
G(3j) &= \frac{6}{9j^2 + 6j + 3j + 2} &&\text{open the brackets} \\
G(3j) &= \frac{6}{-9 + 6j + 3j + 2} &&j^2 = -1 \\
G(3j) &= \frac{6}{-7 + 9j} &&\text{add the like terms} \\
G(3j) &= \frac{6(-7 - 9j)}{7^2 + 9^2} &&\text{multiply top and bottom by } -7 - 9j \\
G(3j) &= \frac{6(-7 - 9j)}{130} &&\text{square and add} \\
G(3j) &= \frac{-42 - 54j}{130} &&\text{open the bracket} \\
G(3j) &= \mathbf{-0.323 - 0.415j} &&\text{divide}
\end{aligned}$$

**Step 2: how big must $q$ be here?**

$$\begin{aligned}
\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b} &> 0 &&\text{the formula} \\
-0.323 - 3q(-0.415) + 0.1 &> 0 &&\text{put the values in} \\
-0.323 + 1.245q + 0.1 &> 0 &&\text{multiply} \\
1.245q - 0.223 &> 0 &&\text{add the plain numbers} \\
1.245q &> 0.223 &&\text{add 0.223 to both sides} \\
q &> \mathbf{0.179} &&\text{divide both sides by 1.245}
\end{aligned}$$

**Step 3: choose $q$.** Other frequencies ask for their own $q$. For example, $\omega = 2$ asks only for $q > 0.111$. Here is what every frequency asks for:

![Each frequency asks for a smallest q. Omega = 2 asks for 0.111 and omega = 3 for 0.179. The highest anywhere is 0.182. Our choice, 0.5, is above them all.](images/ssg531-q-bounds.svg)

The highest is $0.182$, so any $q$ above that works. We choose $q = 0.5$.

**Step 4: check every frequency.** With $q = 0.5$ something nice happens, because $1 + 0.5j\omega$ is half of $2 + j\omega$:

$$\begin{aligned}
(1 + 0.5j\omega)G(j\omega) &= \frac{6(1 + 0.5j\omega)}{(j\omega + 1)(j\omega + 2)} &&\text{put } G \text{ in} \\
(1 + 0.5j\omega)G(j\omega) &= \frac{6 \times 0.5(2 + j\omega)}{(j\omega + 1)(j\omega + 2)} &&\text{take 0.5 out of the bracket} \\
(1 + 0.5j\omega)G(j\omega) &= \frac{3(2 + j\omega)}{(j\omega + 1)(j\omega + 2)} &&\text{multiply} \\
(1 + 0.5j\omega)G(j\omega) &= \frac{3}{1 + j\omega} &&\text{cancel } 2 + j\omega \\
(1 + 0.5j\omega)G(j\omega) &= \frac{3(1 - j\omega)}{1 + \omega^2} &&\text{multiply top and bottom by } 1 - j\omega \\
(1 + 0.5j\omega)G(j\omega) &= \frac{3 - 3j\omega}{1 + \omega^2} &&\text{open the bracket}
\end{aligned}$$

The real part is $\frac{3}{1 + \omega^2}$. A square is never negative, so this is always above 0. Add $\frac{1}{b} = 0.1$, and the Popov value is always above $\mathbf{0.1}$.

**The verdict:** the test passes at every frequency, so the loop is **absolutely stable for every $\phi$ in $[0, 10]$**.

## Worked example 1 continued: the tilt lifts the locus
<!-- bite: 13944174-53dc-4250-8f0f-f3e31b4c5722 -->

![The grey curve, with q = 0, goes past minus 0.1. The purple curve, with q = 0.5, is half of a circle that never goes left of 0. The point for omega = 3 moves from the pink region to the safe side.](images/ct-w34-62-popov-rescue.svg)

Follow the two dots. Both are for $\omega = 3$. The grey one is at $-0.323$, inside the pink part. The push moved it to $-0.323 + 0.623 = 0.3$, on the safe side.

Now look at what changed. The loop is the same, and so is the sector. Only our test got better. In [[control-theory/108-absolute-stability-1|lesson 108]] we said that a failed test doesn't mean "unstable". This is the proof.

## Worked example 2: a squared lag, sector 0 to 20
<!-- bite: 8440daeb-e157-41aa-a8ed-64e6faab60b8 -->

**The question.** $G(s) = \frac{1}{(s + 1)^2}$ and $\phi$ is in the sector $[0, 20]$. (A part like $\frac{1}{s + 1}$ is called a **lag**, because its output comes late.) The curve goes as far left as $-0.125$, at $\omega = \sqrt{3}$, so the circle criterion fails: the line is at $-\frac{1}{20} = -0.05$. Does Popov pass?

**The formula.** $\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b} > 0$

**What we know:** $b = 20$, so $\frac{1}{b} = 0.05$. Both poles are $-1$, so $G$ is stable. **What we want:** $G(\sqrt{3}j) = \ ?$, $q > \ ?$, and the verdict.

**Step 1: the point at $\omega = \sqrt{3} = 1.732$.**

$$\begin{aligned}
G(\sqrt{3}j) &= \frac{1}{(1 + \sqrt{3}j)^2} &&\text{put } s = \sqrt{3}j \text{ in} \\
G(\sqrt{3}j) &= \frac{1}{1 + 2\sqrt{3}j + 3j^2} &&\text{open the bracket} \\
G(\sqrt{3}j) &= \frac{1}{1 + 2\sqrt{3}j - 3} &&j^2 = -1 \\
G(\sqrt{3}j) &= \frac{1}{-2 + 2\sqrt{3}j} &&\text{subtract} \\
G(\sqrt{3}j) &= \frac{-2 - 2\sqrt{3}j}{2^2 + (2\sqrt{3})^2} &&\text{multiply top and bottom by } -2 - 2\sqrt{3}j \\
G(\sqrt{3}j) &= \frac{-2 - 2\sqrt{3}j}{4 + 12} &&\text{square} \\
G(\sqrt{3}j) &= \frac{-2 - 2\sqrt{3}j}{16} &&\text{add} \\
G(\sqrt{3}j) &= \mathbf{-0.125 - 0.2165j} &&\text{divide}
\end{aligned}$$

**Step 2: how big must $q$ be here?**

$$\begin{aligned}
\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b} &> 0 &&\text{the formula} \\
-0.125 - 1.732q(-0.2165) + 0.05 &> 0 &&\text{put the values in} \\
-0.125 + 0.375q + 0.05 &> 0 &&\text{multiply} \\
0.375q - 0.075 &> 0 &&\text{add the plain numbers} \\
0.375q &> 0.075 &&\text{add 0.075 to both sides} \\
q &> \mathbf{0.2} &&\text{divide both sides by 0.375}
\end{aligned}$$

Choose $q = 0.5$ again.

**Step 3: check every frequency.** First find $G(j\omega)$ for any $\omega$:

$$\begin{aligned}
G(j\omega) &= \frac{1}{(1 + j\omega)^2} &&\text{put } s = j\omega \text{ in} \\
G(j\omega) &= \frac{(1 - j\omega)^2}{(1 + \omega^2)^2} &&\text{multiply top and bottom by } (1 - j\omega)^2 \\
G(j\omega) &= \frac{1 - 2j\omega + j^2\omega^2}{(1 + \omega^2)^2} &&\text{open the top bracket} \\
G(j\omega) &= \frac{1 - 2j\omega - \omega^2}{(1 + \omega^2)^2} &&j^2 = -1
\end{aligned}$$

So the real part has $1 - \omega^2$ on top, and the imaginary part has $-2\omega$. Put them in, with $q = 0.5$:

$$\begin{aligned}
\text{Re}\,G - \omega q\,\text{Im}\,G &= \frac{1 - \omega^2 - 0.5\omega(-2\omega)}{(1 + \omega^2)^2} &&\text{put the two parts in} \\
\text{Re}\,G - \omega q\,\text{Im}\,G &= \frac{1 - \omega^2 + \omega^2}{(1 + \omega^2)^2} &&\text{multiply} \\
\text{Re}\,G - \omega q\,\text{Im}\,G &= \frac{1}{(1 + \omega^2)^2} &&\text{the } \omega^2 \text{ terms cancel}
\end{aligned}$$

That is always above 0. Add $\frac{1}{b} = 0.05$, and the Popov value is always above $\mathbf{0.05}$.

**The verdict:** the loop is **absolutely stable for every $\phi$ in $[0, 20]$**.

## Worked example 2 continued: q past one fifth
<!-- bite: 44166935-fe7c-44b3-ba88-714d20cf52b9 -->

![The grey curve, with q = 0, goes past minus 0.05. The purple curve, with q = 0.5, stays right of 0. The dots mark omega = 1.73 on both.](images/ct-w34-62-popov-second.svg)

The point $\omega = \sqrt{3}$ is the furthest left on the grey curve. That is why we tested it first: the worst point is a good place to start looking for $q$.

But one point only tells you what $q$ must be *at least*. It can't promise that the rest of the curve is fine. Step 3 did that part, for every frequency at once.

## Worked example 3: shifting a general sector 1 to 3
<!-- bite: 78167b7a-3b4b-475f-9a45-c4f5423f2afd -->

**The question.** $G(s) = \frac{1}{(s + 1)(s + 2)}$ and $\phi$ is in the sector $[1, 3]$. Popov only works for sectors that start at 0. What do we do?

**The idea.** Cut the line $au$ out of $\phi$. What is left, $\phi_1(u) = \phi(u) - au$, is in the sector $[0, b - a]$:

![Left: phi between the lines of slope 1 and slope 3. Right: after taking away the line of slope 1, what is left is between slope 0 and slope 2.](images/ssg531-sector-shift.svg)

We can't just throw $au$ away, so we move it to $G$. Call the new linear part $G_a$, with input $v$ and output $y$. The piece $ay$ is fed back and taken away from its input:

$$\begin{aligned}
y &= G(v - ay) &&G \text{ with } ay \text{ taken away from its input} \\
y &= Gv - aGy &&\text{open the bracket} \\
y + aGy &= Gv &&\text{add } aGy \text{ to both sides} \\
y(1 + aG) &= Gv &&\text{take } y \text{ out as a common factor} \\
y &= \frac{G}{1 + aG}v &&\text{divide both sides by } 1 + aG
\end{aligned}$$

**The formulas.** $G_a = \frac{G}{1 + aG}$, with the new sector $[0, b - a]$.

**What we know:** $a = 1$ and $b = 3$, so the new sector is $[0, 2]$. **What we want:** $G_a(s) = \ ?$, its poles, and the Popov value at $\omega = 2$ with $q = 0$.

**Step 1: the new linear part.** Write $G = \frac{1}{P}$, where $P = (s + 1)(s + 2)$:

$$\begin{aligned}
G_a &= \frac{\frac{1}{P}}{1 + \frac{1}{P}} &&\text{put } a = 1 \text{ and } G = \tfrac{1}{P} \text{ in} \\
G_a &= \frac{1}{P + 1} &&\text{multiply top and bottom by } P \\
G_a &= \frac{1}{(s + 1)(s + 2) + 1} &&\text{put } P \text{ back} \\
G_a &= \frac{1}{s^2 + 3s + 2 + 1} &&\text{open the brackets} \\
G_a &= \mathbf{\frac{1}{s^2 + 3s + 3}} &&\text{add}
\end{aligned}$$

**Step 2: is it stable?** The poles are where $s^2 + 3s + 3 = 0$. For $s^2 + Bs + C = 0$, the quadratic formula is $s = \frac{-B \pm \sqrt{B^2 - 4C}}{2}$ (the sign $\pm$ gives two answers, one with plus and one with minus):

$$\begin{aligned}
s &= \frac{-3 \pm \sqrt{3^2 - 4(3)}}{2} &&\text{put } B = 3 \text{ and } C = 3 \text{ in} \\
s &= \frac{-3 \pm \sqrt{9 - 12}}{2} &&\text{square and multiply} \\
s &= \frac{-3 \pm \sqrt{-3}}{2} &&\text{subtract} \\
s &= \frac{-3 \pm \sqrt{3}j}{2} &&\sqrt{-3} = \sqrt{3}j \text{, because } j^2 = -1 \\
s &= \mathbf{-1.5 \pm 0.866j} &&\text{divide}
\end{aligned}$$

Both real parts are $-1.5$, which is negative. So $G_a$ is stable, and we may use Popov.

**Step 3: the point at $\omega = 2$.**

$$\begin{aligned}
G_a(2j) &= \frac{1}{(2j)^2 + 3(2j) + 3} &&\text{put } s = 2j \text{ in} \\
G_a(2j) &= \frac{1}{4j^2 + 6j + 3} &&\text{square and multiply} \\
G_a(2j) &= \frac{1}{-4 + 6j + 3} &&j^2 = -1 \\
G_a(2j) &= \frac{1}{-1 + 6j} &&\text{add the plain numbers} \\
G_a(2j) &= \frac{-1 - 6j}{1^2 + 6^2} &&\text{multiply top and bottom by } -1 - 6j \\
G_a(2j) &= \frac{-1 - 6j}{37} &&\text{square and add} \\
G_a(2j) &= \mathbf{-0.027 - 0.162j} &&\text{divide}
\end{aligned}$$

**Step 4: the Popov value, with $q = 0$.** The new sector is $[0, 2]$, so we add $\frac{1}{2}$:

$$\begin{aligned}
\text{Re}\,G_a - 2(0)\,\text{Im}\,G_a + \frac{1}{2} &= -0.027 - 0 + 0.5 &&\text{put the values in} \\
\text{Re}\,G_a - 2(0)\,\text{Im}\,G_a + \frac{1}{2} &= \mathbf{0.473} &&\text{add}
\end{aligned}$$

A computer checks all the other frequencies. The smallest value anywhere is $\mathbf{0.448}$, still above 0.

**The verdict:** the loop is **absolutely stable for every $\phi$ in $[1, 3]$**.

## Worked example 3 continued: the transformed loop passes at q = 0
<!-- bite: 0c0a5100-e1ad-4f12-9806-ec721b5bfe71 -->

![The curve of the new linear part, 1 over (s squared + 3s + 3). It stays far to the right of the line at minus 0.5. The dot marks omega = 2.](images/ct-w34-62-transform.svg)

The curve isn't even close to the pink part. We didn't need $q$ at all: the shifting was the whole job.

**Why is the sign a plus, in $1 + aG$?** The loop has negative feedback: what comes out of $\phi$ is taken away at the start of the loop. The piece $au$ was part of $\phi$, so it is taken away too. The minus in $v - ay$ becomes a plus when we move $aGy$ to the other side.

## Worked example 4: a case no multiplier can save
<!-- bite: 5e7ac208-e158-4f54-b57e-36d8ae3cd5a7 -->

**The question.** $G(s) = \frac{5}{(s + 1)(s + 2)(s + 3)}$ and $\phi$ is in the sector $[0, 20]$. Look for the frequency where $\text{Im}\,G = 0$. What does Popov say there?

**The formula.** $\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b} > 0$

**What we know:** $b = 20$, so $\frac{1}{b} = 0.05$. The poles are $-1$, $-2$ and $-3$, so $G$ is stable. **What we want:** the frequency $\omega = \ ?$, then $G(j\omega) = \ ?$, and the Popov value.

**Step 1: open the bottom.**

$$\begin{aligned}
(s + 1)(s + 2)(s + 3) &= (s^2 + 3s + 2)(s + 3) &&\text{open the first two brackets} \\
(s + 1)(s + 2)(s + 3) &= s^3 + 3s^2 + 3s^2 + 9s + 2s + 6 &&\text{open the brackets} \\
(s + 1)(s + 2)(s + 3) &= s^3 + 6s^2 + 11s + 6 &&\text{add the like terms}
\end{aligned}$$

Put $s = j\omega$ in. Then $s^2 = -\omega^2$ and $s^3 = -j\omega^3$, so the bottom is:

$$-j\omega^3 - 6\omega^2 + 11j\omega + 6$$

**Step 2: the frequency.** $G$ is real when the parts with $j$ add up to 0:

$$\begin{aligned}
11\omega - \omega^3 &= 0 &&\text{the parts with } j \\
11\omega &= \omega^3 &&\text{add } \omega^3 \text{ to both sides} \\
11 &= \omega^2 &&\text{divide both sides by } \omega \\
\omega &= \sqrt{11} &&\text{take the square root} \\
\omega &= \mathbf{3.32} &&\text{work out the root}
\end{aligned}$$

**Step 3: the point.** Only the parts without $j$ are left, $6 - 6\omega^2$:

$$\begin{aligned}
G(\sqrt{11}j) &= \frac{5}{6 - 6(11)} &&\text{put } \omega^2 = 11 \text{ in} \\
G(\sqrt{11}j) &= \frac{5}{6 - 66} &&\text{multiply} \\
G(\sqrt{11}j) &= \frac{5}{-60} &&\text{subtract} \\
G(\sqrt{11}j) &= \mathbf{-\frac{1}{12}} &&\text{divide top and bottom by 5}
\end{aligned}$$

That is about $-0.0833$, with no $j$ part, so $\text{Im}\,G = 0$.

**Step 4: the Popov value.**

$$\begin{aligned}
\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b} &= -0.0833 - 3.32q(0) + 0.05 &&\text{put the values in} \\
\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b} &= -0.0833 + 0.05 &&\text{anything times 0 is 0} \\
\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b} &= \mathbf{-0.033} &&\text{add}
\end{aligned}$$

**The verdict:** $q$ has disappeared from the working. The value is $-0.033$ for *every* $q$, so the Popov criterion **fails, whatever you choose**.

## Worked example 4 continued: stuck at minus 0.033
<!-- bite: d8b55abf-ad86-45bb-a655-52a01d73d840 -->

![A close-up of the curve of 5 over (s + 1)(s + 2)(s + 3). It crosses the real axis at minus 0.083, inside the pink region left of minus 0.05.](images/ct-w34-62-popov-fail.svg)

The push is $\omega \times q \times$ depth. This point is *on* the axis, so its depth is 0, and nothing can push it.

Is the loop really bad, then? Here, yes. Use the danger point from [[control-theory/108-absolute-stability-1|lesson 108]]: slope $k$ is dangerous when the curve goes through $-\frac{1}{k}$. The crossing is $-\frac{1}{12}$, so $k = 12$. The straight line $\phi(u) = 12u$ keeps a wave going for ever, and 12 is between 0 and 20.

So this sector does have a bad $\phi$ in it. But we found it with that separate check, not from the failed test.

## Runnable check: scan the Popov values
<!-- bite: 06f955a1-05bb-44a8-9aa0-a357e3fc69c2 -->

Let your computer repeat worked example 1. The program walks through 2001 frequencies, from very slow to very fast, and remembers the smallest Popov value it has seen. It does this twice: first for $q = 0$, then for $q = 0.5$.

You need Python, and nothing else. Save the program in the next section as `popov.py`. Open a terminal in the same folder and run:

```bash
python3 popov.py
```

Python writes $j$ as `1j`, and `.real` gives the real part. The `+ 0.1` is $\frac{1}{b}$.

Before you run it, write down what you expect. One of the two numbers must be negative. Which one?

## Runnable check continued: the program
<!-- bite: 764f3f6f-1869-4067-9b44-05ac8b2d85e5 -->

This is the whole program:

```python
# popov.py — run: python3 popov.py
import math

def G(w):
    s = 1j * w
    return 6 / ((s + 1) * (s + 2))

def popov_min(q):
    best = 1e9
    for i in range(2001):
        w = 10 ** (-2 + i * 5 / 2000)
        val = ((1 + 1j * w * q) * G(w)).real + 0.1
        best = min(best, val)
    return best

print(f"q = 0:   smallest Popov value {popov_min(0):.3f} (fails, must stay above 0)")
print(f"q = 0.5: smallest Popov value {popov_min(0.5):.3f} (passes)")
```

## Runnable check continued: what you should see
<!-- bite: 4c4177ca-85b9-4a36-ad36-9d316e6ffc6f -->

```text
q = 0:   smallest Popov value -0.243 (fails, must stay above 0)
q = 0.5: smallest Popov value 0.100 (passes)
```

Read it line by line:

1. **$-0.243$** is the old failure from [[control-theory/108-absolute-stability-1|lesson 108]]: the furthest left was $-0.343$, and $-0.343 + 0.1 = -0.243$.
2. **$0.100$** is what step 4 of worked example 1 promised. The value is $\frac{3}{1 + \omega^2} + 0.1$. When $\omega$ is huge, the fraction is almost 0, so only the $0.1$ is left.

Try it: change `0.5` to `0.17`, then to `0.19`. The first is just too small, and the second is just big enough.

## Common pitfalls
<!-- bite: 6a81cc97-24ff-41cd-bfb1-6dffa0e8a011 -->

1. **Forgetting to add $\frac{1}{b}$.** Without it you are testing against 0 and not against $-\frac{1}{b}$. You can fail a loop that is fine.
2. **Losing the minus sign.** The formula is $\text{Re}\,G - \omega q\,\text{Im}\,G$. When $\text{Im}\,G$ is negative, the two minus signs make a plus. If you drop one of them, your $q$ pushes the points the wrong way.
3. **Stopping at the points you did by hand.** Each point only says how big $q$ must be *there*. The criterion says *every* frequency. So finish with algebra, as in step 4 of worked example 1, or with a computer.

## Common pitfalls continued: scope
<!-- bite: ea2ec9b2-9a66-4f0f-8273-94a8a0f137a1 -->

4. **Reading a failure as "unstable".** When no $q$ works, you lose the promise, and that is all the test says. To call the loop unstable, you must show one bad $\phi$, like the slope 12 in worked example 4.
5. **Skipping the shift when $a$ isn't 0.** The criterion is for the sector $[0, b]$. A sector $[1, 3]$ must first become $[0, 2]$, with $G_a$ in place of $G$.
6. **Not checking the new poles.** After the shift, it is $G_a = \frac{G}{1 + aG}$ that must be stable. A stable $G$ doesn't promise a stable $G_a$, so find its poles every time.

## Limits: sharper, still sufficient, still static
<!-- bite: 153aef19-e8b7-445b-90f6-e2eeccd612f1 -->

- **It is still only sufficient.** Popov passes everything the half-plane test passes, and more. But some loops that are absolutely stable fail it too.
- **One $q$ for all frequencies.** Sometimes one frequency needs a big $q$ and another needs a small one. If no single $q$ suits them all, the test fails.
- **This form needs a stable linear part.** An unstable $G$, or poles with a real part of exactly 0, need extra care.
- **$\phi$ must be a fixed curve with no memory**, as in [[control-theory/108-absolute-stability-1|lesson 108]]. Shifting the sector doesn't change that.
- **Exactly 0 isn't enough.** The Popov value must be *above* 0. If it touches 0, you are on the edge, and there is no promise.

## Check your understanding
<!-- bite: cd7e2f59-6779-41f3-96b7-8717df366875 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6fbef530" -->
   If you choose $q = 0$, what does the Popov criterion become?

   - [ ] The Routh test
   - [x] The circle criterion's half-plane test for the sector $[0, b]$
   - [ ] A describing function balance
   - [ ] The Lyapunov equation

   <details><summary>Answer</summary>

   With $q = 0$ we multiply $G(j\omega)$ by 1, so the test is $\text{Re}\,G(j\omega) + \frac{1}{b} > 0$. That says the curve stays to the right of $-\frac{1}{b}$, which is the half-plane test from [[control-theory/108-absolute-stability-1|lesson 108]].

   </details>

2. <!-- q: exact id="7eb5ddf1" answer="0.3" sigfigs="2" -->
   For $G(s) = \frac{1}{(s + 1)^2}$ at $\omega = 1$, $G(j) = -0.5j$. With $q = 0.5$ and the sector $[0, 20]$, what is the Popov value, $\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b}$?

   <details><summary>Answer</summary>

   $\text{Re}\,G = 0$ and $\text{Im}\,G = -0.5$.

   $$\begin{aligned}
   \text{value} &= 0 - 1(0.5)(-0.5) + \frac{1}{20} &&\text{put the values in} \\
   \text{value} &= 0 + 0.25 + \frac{1}{20} &&\text{multiply} \\
   \text{value} &= 0.25 + 0.05 &&\text{divide} \\
   \text{value} &= \mathbf{0.30} &&\text{add}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="1c40a8d4" -->
   At one frequency, $\text{Im}\,G(j\omega) = 0$ and $\text{Re}\,G(j\omega) + \frac{1}{b} < 0$. What does the Popov criterion do?

   - [ ] It passes for a large negative $q$
   - [ ] It passes for a large positive $q$
   - [x] It fails for every $q$, because the part with $q$ is 0 there
   - [ ] It passes only if $b$ is small

   <details><summary>Answer</summary>

   The part with $q$ is $\omega q\,\text{Im}\,G$, and $\text{Im}\,G = 0$, so it is 0 for every $q$. What is left, $\text{Re}\,G + \frac{1}{b}$, is negative. No $q$ can change it.

   </details>

4. <!-- q: open id="0e684337" -->
   For $G(s) = \frac{1}{(s + 1)(s + 2)}$, every point of $G(j\omega)$ with $\omega > 0$ is below the real axis. Why does a positive $q$ help a loop like this?

   <details><summary>Answer</summary>

   Model answer: the Popov value is $\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b}$. Below the axis, $\text{Im}\,G$ is negative. So $-\omega q\,\text{Im}\,G$ is positive when $q$ is positive. It pushes every point to the right, away from the line at $-\frac{1}{b}$.

   </details>

5. <!-- q: open id="87237208" -->
   In a loop, $\phi$ is in the sector $[2, 5]$. What must you do before you use the Popov criterion?

   <details><summary>Answer</summary>

   Model answer: shift the sector so that it starts at 0. $\phi_1(u) = \phi(u) - 2u$ is in $[0, 3]$, and the linear part becomes $G_a = \frac{G}{1 + 2G}$. Check that $G_a$ is stable. Then test $G_a$, adding $\frac{1}{b - a} = \frac{1}{3}$.

   </details>

## Check your understanding: worked problems
<!-- bite: da6e136b-9e68-43bb-9a4b-bea443b4f242 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="8a54d8ca" answer="3" -->
   $\phi$ is in the sector $[2, 5]$. After the shift, $\phi_1(u) = \phi(u) - 2u$ is in a sector $[0, \ ?]$. What is the missing number?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   b - a &= 5 - 2 &&\text{put the values in} \\
   b - a &= \mathbf{3} &&\text{subtract}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="70976717" answer="0.111" sigfigs="2" -->
   For $G(s) = \frac{6}{(s + 1)(s + 2)}$ at $\omega = 2$, $G(2j) = -0.3 - 0.9j$. The sector is $[0, 10]$. This frequency asks for $q > \ ?$

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b} &> 0 &&\text{the formula} \\
   -0.3 - 2q(-0.9) + 0.1 &> 0 &&\text{put the values in} \\
   -0.3 + 1.8q + 0.1 &> 0 &&\text{multiply} \\
   1.8q - 0.2 &> 0 &&\text{add the plain numbers} \\
   1.8q &> 0.2 &&\text{add 0.2 to both sides} \\
   q &> \mathbf{0.111} &&\text{divide both sides by 1.8}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="41df53a6" -->
   After a shift, the new linear part is $G_a(s) = \frac{1}{s^2 + 3s + 3}$, with poles at $-1.5 \pm 0.866j$. Can you use the Popov criterion on it?

   - [x] Yes: both poles have a negative real part, so $G_a$ is stable
   - [ ] No, because $G_a$ is not the original $G$
   - [ ] Only if $q = 0$
   - [ ] No, because the poles have a $j$ in them

   <details><summary>Answer</summary>

   The criterion needs the linear part to be stable. Only the real part of a pole decides that, and here it is $-1.5$, which is negative. The $0.866j$ doesn't matter.

   </details>

4. <!-- q: sketch id="2d727c38" -->
   Sketch the Popov plot of $G(s) = \frac{6}{(s + 1)(s + 2)}$ for the sector $[0, 10]$ and $q = 0.5$. Draw the line that the curve must stay right of, and mark the point for $\omega = 3$.

   <details><summary>Answer</summary>

   ![Answer sketch: the purple curve starts at 3 on the real axis, dips below the axis, and ends at 0 without going left of 0. The line is at minus 0.1, and the point for omega = 3 is at 0.3.](images/ct-w34-62-popov-rescue.svg)

   What to check:
   - The line is at $-\frac{1}{10} = -0.1$.
   - Your curve is the purple one. It starts at 3 on the real axis and ends at 0, and all of it is right of the line.
   - The point for $\omega = 3$ is at $0.3$ across. Without the push it would be at $-0.323$, on the wrong side.

   </details>

## Before moving on
<!-- bite: 74011ef7-3ac9-4127-b5bc-908435f67209 -->

Work out $\text{Re}\,G - \omega q\,\text{Im}\,G + \frac{1}{b}$. Use the worst points to see how big $q$ must be, choose one, then check every frequency.

**Done when** you can do worked example 1 without looking, and explain why no $q$ can move a point that is on the real axis.

**Next:** [[control-theory/110-envelope-methods|110 — Envelope Methods]]. So far we have only asked, "Does it settle?" Next we ask, "If it keeps swinging, how big is the swing, and how fast?"

## Related
<!-- bite: 6cd72a5b-b3f9-4dfd-88ba-d41a5f10c157 -->

- Previous: [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]], whose half-plane test is Popov with $q = 0$.
- [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], with the kind of energy that is used to prove both criteria.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 110c3c89-1ff6-464c-be84-7d65897c2423 -->

**Level:** Advanced, written for a beginner who has read the lesson listed at the top. **Covers:** the Popov criterion, the Popov plot, finding the multiplier $q$, and shifting a sector $[a, b]$ so that it starts at 0.

**Where it sits:** lesson 109 of 122, part 2 of 2 on absolute stability.

**Source:** the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Pictures and numbers are checked in `scripts/diagrams/control_wave34.py` and `control_ssg531.py`.
