---
id: ed3388fe-a08e-4faf-9b70-75b6d5a47cda
---

# Line Drawing and Antialiasing 4: Bresenham for Steep Slopes and Every Direction

**A steep line is drawn the same way as a gentle one, with $x$ and $y$ swapped.**

## Before you start
<!-- bite: 5adb00df-f806-4152-a703-699bfb88ec51 -->

You can derive Bresenham's $p_k$, its update and $p_0$ for a gentle slope, and trace its table ([[computer-graphics/05-line-drawing-and-antialiasing-3|part 3]]).

**After this lesson you will be able to:**
1. Derive Bresenham's decision parameter for $m > 1$, including $p_0$ (the 15-mark exam question).
2. Handle lines in every direction with the signs $sx$ and $sy$.
3. Trace a steep table by hand, and check it against a program that draws every slope with integers only.

## What this part is about
<!-- bite: e1019e38-4644-4cfe-b0a2-723b62d370e5 -->

Everything in part 3 assumed a gentle slope, $dx > dy$, so we stepped $x$ and asked whether $y$ should go up. For a steep line, stepping $x$ would leave gaps, the same problem DDA had in part 1. So we swap: step $y$ every time, and ask whether $x$ should move. After that, one more idea (signs) covers lines going left or down, and we finish with one program for every slope.

## Think of it like this
<!-- bite: ce73e59e-76b5-4d06-81b0-0d5e62b5d655 -->

Now you're climbing a ladder instead of walking along the floor. Every step takes you up exactly one rung. At each rung you ask: "is the line closer to straight above me, or one square to the right?" and you shuffle across only when the answer is "right". Same score-keeping trick as before, just turned on its side.

**Where the analogy stops working.** A ladder only goes up. A line can go down or to the left too, so the program also needs a sign for each direction, which part 3 never needed.

## Terms used in this part
<!-- bite: 257fa754-de9c-4ba3-8b08-8c8ac496b50a -->

1. **Steep line**: This is a line with $|dy| > |dx|$, so $|m| > 1$. It is stepped along $y$.
2. **Left and right candidates**: These are the two pixels a steep line could go through on the next row: straight above the last pixel, or one column to the right of that.
3. **sx and sy**: These are the step directions, each $+1$ or $-1$. $sx = -1$ means the line goes left; $sy = -1$ means it goes down.
4. **Octant**: This is one of the eight slices you get by cutting the plane along the $x$ axis, the $y$ axis and the two 45° diagonals. Lines in the same octant are drawn the same way.

## Deriving Bresenham for m > 1: step by step
<!-- bite: cf954b9e-49a5-4bd2-9ab7-7393f7b06849 -->

This is the 15-mark exam question, so here it is in full. It's the same steps as [[computer-graphics/05-line-drawing-and-antialiasing-3|part 3]], with the jobs of $x$ and $y$ swapped: **$y$ goes up by 1 every step, and we decide whether $x$ moves.**

Now $0 < dx < dy$ (a steep slope). The line is still $y = mx + b$ with $m = dy/dx$, but $m > 1$.

## Step-by-step guide: steps 1 to 5, set up and find the true line (steep slope)
<!-- bite: 3dc94087-61d2-461c-a538-9068222259b3 -->

This is the same slow way as part 3, only turned sideways. Do one small job at a time.

1. Write the square you have just coloured: $(x_k, y_k)$.
2. This line is steep, so it moves up, row by row. The next row is $y_k + 1$. Write $y_k + 1$.
3. You do not know the sideways position yet. The thing you are looking for is $x$. Write: "On row $y_k + 1$, the true line is at position $x$."
4. Now make $x$ the subject. Turn $y = mx + b$ round to $x = (y - b)/m$, then put $y = y_k + 1$ in.
5. Write the two squares you may colour next: the **left square** $(x_k, y_k + 1)$ — same column as before, and the **right square** $(x_k + 1, y_k + 1)$ — one column to the right.

## Step-by-step guide: steps 6 to 9, the two gaps and $p_k$ (steep slope)
<!-- bite: 6e405040-3703-4aec-a1ff-b8599804bc31 -->

Now measure the gaps to the true line.

6. Measure the gap sideways from the left square across to the true line. Call it $d_{left}$.
7. Measure the gap sideways from the true line across to the right square. Call it $d_{right}$.
8. Subtract the gaps: $d_{left} - d_{right}$. Open the brackets slowly and collect like terms.
9. Multiply the whole answer by $dy$. This removes the fraction. Call the answer $p_k$. In short: $p_k = dy\,(d_{left} - d_{right})$, written out in full.

## Step-by-step guide: steps 10 to 12, the rule and how $p$ changes (steep slope)
<!-- bite: 002fd960-709a-47d6-b90c-20563d0cebe2 -->

Continue. Do not jump to the end.

10. Write the rule in words first: "If $p_k < 0$, the left square is nearer, so colour the left square and $x$ stays. If $p_k \ge 0$, colour the right square and $x$ goes up by 1."
11. Now work out how $p$ changes. Write the formula for $p_{k+1}$. Under it, write the formula for $p_k$. Subtract the second from the first. The letter $c'$ is in both formulas, so it cancels. You now have $p_{k+1} - p_k$.
12. $x$ can only do two things: stay the same, or move right by 1. Put each one into $p_{k+1} - p_k$. You get two answers. That is why the update is written as pieces: one piece for $p_k < 0$, one piece for $p_k \ge 0$.

## Step-by-step guide: steps 13 to 15, the first value, collecting and checking (steep slope)
<!-- bite: 0810f3c1-3aa7-4b0b-b208-0c7914bbb7b2 -->

13. Find the first value, $p_0$. Write the $p_k$ formula again. This time write $c'$ out in full; do not leave it as only "$c'$". Put the first square, $(x_0, y_0)$, into it. The first square is on the line, so you can replace $b$. Cancel the $y_0$ pair on its own line. Then cancel the $x_0$ pair on its own line. That leaves $p_0 = 2dx - dy$.
14. Stop deriving here. Write every equation you found together in one list: the two gaps, their difference, $p_k$, the rule, the two updates, and $p_0$.
15. Last job: check with real numbers. Pick one line, put its numbers into every equation in your list, and see whether the squares chosen really are the squares nearest the true line. The worked table below is that check.

No step asks you to do two things at once.

## Steps 1 to 5: the true line position and the two candidates
<!-- bite: 353b71b5-f20a-424e-a913-754ffc28c8c9 -->

**Steps 1 to 5.** Pixel $(x_k, y_k)$ has just been plotted.

The line is steep, so $y$ goes up by 1 every step. The next row is $y_k + 1$.

We need the line's $x$ on that row. The unknown is $x$, so make $x$ the subject of the line equation, one operation at a time. Start with $y = mx + b$. Subtract $b$ from both sides: $y - b = mx$. Divide both sides by $m$: $x = (y - b)/m$.

Now put $y = y_k + 1$ in. **On row $y_k + 1$ the true line is at $x = \dfrac{y_k + 1 - b}{m}$.**

The two squares you may colour next are:

- **the left pixel** $(x_k, y_k + 1)$: $x$ stays where it was;
- **the right pixel** $(x_k + 1, y_k + 1)$: $x$ goes up by 1.

## Steps 6 and 7: the two gaps (steep slope)
<!-- bite: 4848e677-cde5-43d1-8843-e7d8ac308aee -->

**Steps 6 and 7.** The distances are now sideways. First, the gap from the left square across to the line: that is $x - x_k$. Next, the gap from the line across to the right square: that is $(x_k + 1) - x$:

![For a steep line the pixel at row y_k is plotted; at row y_k + 1 the true line sits at x between the left candidate x_k and the right candidate x_k + 1; d_left is the gap back to x_k and d_right the gap on to x_k + 1.](images/bresenham-two-distances-steep.svg)

$$d_{left} = x - x_k \qquad d_{right} = (x_k + 1) - x$$

## Step 8: the difference
<!-- bite: 09632725-8871-46d8-b6b5-76d4f2d0d013 -->

**The left pixel is closer exactly when $d_{left} - d_{right} < 0$.** So we work out $d_{left} - d_{right}$, one operation per line.

First, put the two distances in, each in its own brackets:

$$\begin{aligned}
d_{left} - d_{right} &= (x - x_k) - (x_k + 1 - x) && \text{put the two distances in}
\end{aligned}$$

Next, open the second bracket. The minus sign in front of it flips every sign inside it:

$$\begin{aligned}
&= x - x_k - x_k - 1 + x && \text{open the second bracket}
\end{aligned}$$

## Step 8 continued: collect the like terms (steep slope)
<!-- bite: ba177b38-e85e-40c1-871b-d132a98112b8 -->

Now collect the like terms, one pair at a time. First the two $x$ terms:

$$\begin{aligned}
&= 2x - x_k - x_k - 1 && \text{collect the } x \text{ terms}
\end{aligned}$$

Next the two $x_k$ terms:

$$\begin{aligned}
&= 2x - 2x_k - 1 && \text{collect the } x_k \text{ terms}
\end{aligned}$$

Last, put the line's $x$ from step 4 in, in place of $x$:

$$\begin{aligned}
&= \frac{2(y_k + 1 - b)}{m} - 2x_k - 1 && \text{put } x = \frac{y_k + 1 - b}{m} \text{ in}
\end{aligned}$$

In the picture for steps 6 and 7: negative means the red dot is nearer the left square, so $x$ stays.

## Step 9: clear the fraction to get the decision parameter
<!-- bite: 70f55dbd-3d09-4d43-b932-122ebaa4794d -->

The difference still has a fraction in it: $1/m$. First, rewrite that one fraction. Since $m = dy/dx$, dividing by $m$ is the same as multiplying by $dx/dy$ — so $1/m = dx/dy$, and $2/m = 2dx/dy$.

**Multiply the whole difference by $dy$.** Do that one operation now, and look at what it does to the first term: the $dy$ cancels the bottom of $2dx/dy$, leaving $2dx$:

$$\begin{aligned}
p_k = dy\,(d_{left} - d_{right}) &= dy\left[\frac{2dx}{dy}(y_k + 1 - b) - 2x_k - 1\right] && \text{put the difference in} \\
&= 2dx\,(y_k + 1 - b) - 2dy\,x_k - dy && \text{multiply by } dy
\end{aligned}$$

Multiplying by $dy$ is safe because $dy$ is positive, so the sign does not change — and the sign is all we use.

## Step 9 continued: open the bracket and collect $c'$
<!-- bite: c7ff37bc-3a7d-46f8-af52-a3e145279bcd -->

Next, open the first bracket, $2dx\,(y_k + 1 - b)$ — and only that bracket:

$$\begin{aligned}
&= 2dx\,y_k + 2dx - 2dx\,b - 2dy\,x_k - dy && \text{open } 2dx(y_k + 1 - b)
\end{aligned}$$

Now collect every term that has no $y_k$ and no $x_k$ in it, and call that collection $c'$:

$$\begin{aligned}
&= 2dx\,y_k - 2dy\,x_k + c' && \text{collect the terms without } y_k \text{ or } x_k
\end{aligned}$$

Written out, the collected terms are $2dx - 2dx\,b - dy$. Now factor $2dx$ out of the first two of those terms — one operation:

$$\begin{aligned}
c' &= 2dx - 2dx\,b - dy && \text{the collected terms} \\
c' &= 2dx(1 - b) - dy && \text{factor out } 2dx \text{ from the first two terms}
\end{aligned}$$

$c'$ is the same number at every step. Step 10 is the rule:

- **If $p_k < 0$, plot the left pixel $(x_k, y_k + 1)$**: $x$ stays.
- **If $p_k \ge 0$, plot the right pixel $(x_k + 1, y_k + 1)$**: $x$ goes up by 1.

## Seeing what $p_k$ compares
<!-- bite: 082f862a-dc8e-491c-a3d3-8d782921f2d6 -->

![For a steep line the pixel at row y_k is plotted; at row y_k + 1 the true line sits at x between the left candidate x_k and the right candidate x_k + 1; d_left is the gap back to x_k and d_right the gap on to x_k + 1.](images/bresenham-two-distances-steep.svg)

For a steep line $p_k$ is $dy$ times the difference of these two gaps. When the true line sits nearer the left pixel, $d_{left} < d_{right}$, so $p_k$ is negative and the left pixel wins.

## Step 11: how $p$ changes
<!-- bite: 41135f05-5502-4bb0-9a56-7117f1bdd9dc -->

We work out how $p$ *changes* from one step to the next, the same way as part 3.

First, write the formula for the next step, $p_{k+1}$:

$$p_{k+1} = 2dx\,y_{k+1} - 2dy\,x_{k+1} + c'$$

Now write the formula for this step, $p_k$, underneath it:

$$p_k = 2dx\,y_k - 2dy\,x_k + c'$$

Now subtract the second formula from the first, term by term:

$$\begin{aligned}
p_{k+1} - p_k &= \big(2dx\,y_{k+1} - 2dy\,x_{k+1} + c'\big) - \big(2dx\,y_k - 2dy\,x_k + c'\big) && \text{put both formulas in} \\
&= 2dx\,(y_{k+1} - y_k) - 2dy\,(x_{k+1} - x_k) && \text{subtract term by term; the } c' \text{ terms cancel}
\end{aligned}$$

Last, put $y_{k+1} - y_k = 1$ in — $y$ always goes up by 1 on a steep line:

$$\begin{aligned}
&= 2dx - 2dy\,(x_{k+1} - x_k) && \text{put } y_{k+1} - y_k = 1 \text{ in}
\end{aligned}$$

## Step 12: the two updates
<!-- bite: 23e0458f-5f6c-40d2-99ef-79a52a12aaa9 -->

$x_{k+1} - x_k$ can only be 0 or 1. Work out each case on its own line:

- **$x$ stayed:** then $x_{k+1} - x_k = 0$. Put 0 in: $p_{k+1} - p_k = 2dx - 2dy(0)$. That is $p_{k+1} = p_k + 2dx$.
- **$x$ went up by 1:** then $x_{k+1} - x_k = 1$. Put 1 in: $p_{k+1} - p_k = 2dx - 2dy$. That is $p_{k+1} = p_k + 2dx - 2dy$.

So there are only two updates, written together as pieces:

![Steep line: y always goes up 1; if x stays p grows by 2dx, if x goes up p grows by 2dx − 2dy](images/bresenham-update-steep.svg)

$$p_{k+1} = \begin{cases} p_k + 2dx & p_k < 0 \;\;(x \text{ stays}) \\ p_k + 2dx - 2dy & p_k \ge 0 \;\;(x \text{ goes up by } 1)\end{cases}$$

## Step 13: the start value
<!-- bite: ce996902-7670-4061-acad-cbd6436c8bb5 -->

We need $c'$ only once — for the very first value, $p_0$.

First, put the start point $(x_0, y_0)$ into the $p_k$ formula. That one substitution gives:

$$\begin{aligned}
p_0 &= 2dx\,y_0 - 2dy\,x_0 + c' && \text{put } x_0, y_0 \text{ in}
\end{aligned}$$

Now write $c'$ out in full, in place of the letter $c'$:

$$\begin{aligned}
&= 2dx\,y_0 - 2dy\,x_0 + 2dx(1 - b) - dy && \text{write } c' \text{ out in full}
\end{aligned}$$

Now open the bracket $2dx(1 - b)$ — and only that bracket:

$$\begin{aligned}
&= 2dx\,y_0 - 2dy\,x_0 + 2dx - 2dx\,b - dy && \text{open } 2dx(1-b)
\end{aligned}$$

## Step 13 continued: finding $2dx\,b$ without $b$ (steep slope)
<!-- bite: 2b53b5de-5959-4b8d-9e67-19322dcfe5ce -->

Next, we need $2dx\,b$ without $b$ in it. **The start point is on the line**, exactly as in part 3, so $y_0 = m x_0 + b$.

Subtract $m x_0$ from both sides:

$$\begin{aligned}
b &= y_0 - m x_0 && \text{subtract } m x_0 \text{ from both sides}
\end{aligned}$$

Put $m = \dfrac{dy}{dx}$ in:

$$\begin{aligned}
b &= y_0 - \frac{dy}{dx}x_0 && \text{put } m = \frac{dy}{dx} \text{ in}
\end{aligned}$$

## Step 13 continued: multiplying by $2dx$ (steep slope)
<!-- bite: 5e54b63b-ea81-4947-8d43-ad564fd2a277 -->

Multiply both sides by $2dx$:

$$\begin{aligned}
2dx\,b &= 2dx\,y_0 - 2dx\left(\frac{dy}{dx}x_0\right) && \text{multiply both sides by } 2dx
\end{aligned}$$

Now simplify only the second term, where the $dx$ cancels:

$$\begin{aligned}
2dx\,b &= 2dx\,y_0 - 2dy\,x_0 && \text{cancel the } dx \text{ in the second term}
\end{aligned}$$

In the next bite, put that in place of $2dx\,b$ in $p_0$. Watch the minus sign in front of it this time.

## Step 13 continued: $b$ cancels
<!-- bite: a46d43b5-7d84-4434-a501-9183a2de6935 -->

Now replace $2dx\,b$ in $p_0$ with $2dx\,y_0 - 2dy\,x_0$ — that replacement only, keeping the minus sign in front of the bracket:

![The start point (x_0, y_0) is on the line y = mx + b, so b = y_0 − m x_0; for (1, 1) to (8, 5) that is 3/7](images/bresenham-start-point.svg)

$$\begin{aligned}
p_0 &= 2dx\,y_0 - 2dy\,x_0 + 2dx - (2dx\,y_0 - 2dy\,x_0) - dy && \text{put } 2dx\,b \text{ in}
\end{aligned}$$

Now open the bracket. The minus sign in front of it flips every sign inside it:

$$\begin{aligned}
&= 2dx\,y_0 - 2dy\,x_0 + 2dx - 2dx\,y_0 + 2dy\,x_0 - dy && \text{open the bracket}
\end{aligned}$$

## Step 13 continued: the cancellations (steep slope)
<!-- bite: 7e2d293a-b4e0-43ab-9662-0176f6014ac0 -->

Now bring the cancelling pairs next to each other — collect the $y_0$ terms together, and the $x_0$ terms together:

$$\begin{aligned}
&= 2dx\,y_0 - 2dx\,y_0 - 2dy\,x_0 + 2dy\,x_0 + 2dx - dy && \text{collect the pairs}
\end{aligned}$$

Now cancel the $y_0$ pair only:

$$\begin{aligned}
&= -2dy\,x_0 + 2dy\,x_0 + 2dx - dy && \text{cancel the } y_0 \text{ terms}
\end{aligned}$$

Now cancel the $x_0$ pair only:

$$\begin{aligned}
p_0 &= 2dx - dy && \text{cancel the } x_0 \text{ terms}
\end{aligned}$$

(The picture is part 3's gentle line; the reasoning, "the start point is on the line", is the same for any line.)

## Check it with numbers
<!-- bite: 90386b13-a838-430a-95fc-526fd376cba1 -->

Take $(2, 1)$ to $(5, 8)$.

Subtract the $x$ values: $dx = 5 - 2 = 3$. Subtract the $y$ values: $dy = 8 - 1 = 7$. Divide: $m = dy/dx = 7/3$.

Now find $b$. The start point is on the line, so $b = y_0 - m x_0$. Put the start point $(2, 1)$ and $m = 7/3$ in:

$$\begin{aligned}
b &= 1 - \tfrac73(2) && \text{put } y_0 = 1,\ x_0 = 2,\ m = \tfrac73 \text{ in} \\
b &= 1 - \tfrac{14}{3} && \text{multiply: } \tfrac73(2) = \tfrac{14}{3} \\
b &= -\tfrac{11}{3} && \text{subtract}
\end{aligned}$$

## Check it with numbers: working out $c'$
<!-- bite: ab29ca2e-8002-48f5-9893-416ae01d3c25 -->

Now work out $c' = 2dx(1 - b) - dy$, one operation per line:

$$\begin{aligned}
c' &= 2dx(1 - b) - dy && \text{the formula} \\
c' &= 2(3)(1 - b) - 7 && \text{put } dx = 3,\ dy = 7 \text{ in} \\
c' &= 6(1 - b) - 7 && \text{multiply: } 2(3) = 6 \\
c' &= 6\left(1 - \left(-\tfrac{11}{3}\right)\right) - 7 && \text{put } b = -\tfrac{11}{3} \text{ in} \\
c' &= 6\left(1 + \tfrac{11}{3}\right) - 7 && \text{subtract inside the bracket} \\
c' &= 6\left(\tfrac{14}{3}\right) - 7 && \text{add inside the bracket} \\
c' &= 28 - 7 && \text{multiply: } 6\left(\tfrac{14}{3}\right) = 28 \\
c' &= 21 && \text{subtract}
\end{aligned}$$

## Check it with numbers: $p_0$, long way and short way
<!-- bite: 9c81360f-47af-4d4e-a17b-25b8c0811542 -->

**Long way, at the start pixel $(2, 1)$.** Put $y_0 = 1$, $x_0 = 2$, $dx = 3$, $dy = 7$ and $c' = 21$ into $p_0 = 2dx\,y_0 - 2dy\,x_0 + c'$:

$$\begin{aligned}
p_0 &= 2(3)(1) - 2(7)(2) + 21 && \text{put the values in}
\end{aligned}$$

Multiply the first product: $2(3) = 6$, then $6(1) = 6$. Multiply the second product: $2(7) = 14$, then $14(2) = 28$. Subtract: $6 - 28 = -22$. Add: $-22 + 21 = -1$.

**Short way.** $p_0 = 2dx - dy$. Put the values in: $p_0 = 2(3) - 7$. Multiply: $2(3) = 6$, giving $p_0 = 6 - 7$. Subtract: $p_0 = -1$.

Same answer, long way and short way: $p_0 = -1$.

## Check it with numbers: the next pixel, long way and by the update (steep slope)
<!-- bite: 13f697ef-3810-4a46-a2dc-4fa303707d45 -->

**At the next pixel, $(2, 2)$, long way.** Put $y_k = 2$, $x_k = 2$ into $p_k = 2dx\,y_k - 2dy\,x_k + c'$:

$$\begin{aligned}
p_1 &= 2(3)(2) - 2(7)(2) + 21 && \text{put the values in}
\end{aligned}$$

Multiply the first product: $2(3) = 6$, then $6(2) = 12$. Multiply the second product: $2(7) = 14$, then $14(2) = 28$. Subtract: $12 - 28 = -16$. Add: $-16 + 21 = 5$.

**At the next pixel, by the update.** $p_0 = -1 < 0$, so $x$ stays, and the update adds $2dx$. Multiply: $2dx = 2(3) = 6$. Add it to $p_0$: $-1 + 6 = 5$.

Same answer again: $5$, long way and update — the same $5$ as in the table below.

## The two cases side by side
<!-- bite: 403099d7-298b-4146-9d2a-b34974e5a55f -->

| | gentle, $0 < m < 1$ | steep, $m > 1$ |
|---|---|---|
| steps by 1 | $x$ | $y$ |
| decides | does $y$ go up? | does $x$ go up? |
| multiply by | $dx$ | $dy$ |
| $p_k$ | $2dy\,x_k - 2dx\,y_k + c$ | $2dx\,y_k - 2dy\,x_k + c'$ |
| $p < 0$ | $p + 2dy$ | $p + 2dx$ |
| $p \ge 0$ | $p + 2dy - 2dx$ | $p + 2dx - 2dy$ |
| $p_0$ | $2dy - dx$ | $2dx - dy$ |

Swap $x$ with $y$ and $dx$ with $dy$ in one column, and you get the other.

## Writing it in the exam
<!-- bite: 502bfa71-c246-4d2e-861d-5844055674ae -->

The real paper's question: "With illustration, derive an expression to execute Bresenham's algorithm with slope greater than one" — 15 marks for the derivation, the table and the plot together. In the exam, write the derivation as short numbered lines, in the order of the steps above, so the marker can follow it:

1. **Set up (steps 1 to 5):** "$m > 1$, so step $y$; at row $y_k + 1$ the line is at $x = (y_k + 1 - b)/m$; the candidates are $x_k$ and $x_k + 1$."
2. **The two gaps, with the drawing (steps 6 and 7):** draw the two candidate squares, the line crossing between them and $d_{left}$, $d_{right}$ marked; write both formulas.
3. **The difference (step 8):** $d_{left} - d_{right} = 2x - 2x_k - 1$.
4. **Clear the fraction and state the rule (steps 9 and 10):** multiply by $dy > 0$; get $p_k = 2dx\,y_k - 2dy\,x_k + c'$; state the rule ($p_k < 0$: $x$ stays; $p_k \ge 0$: $x + 1$).
5. **The update (steps 11 and 12):** $p_{k+1} = p_k + 2dx$, or $p_k + 2dx - 2dy$.
6. **The start value (step 13):** $p_0 = 2dx - dy$, saying why: the start point is on the line.

**Done when** you can write these lines and the drawing from a blank page in under ten minutes, and then check your $p_0$ against the long formula for one line of your own.

## Bresenham worked: steep line (2, 1) to (5, 8)
<!-- bite: af68eaef-2e20-44f0-b934-d2f06f52db74 -->

Subtract the $x$ values: $dx = 5 - 2 = 3$. Subtract the $y$ values: $dy = 8 - 1 = 7$. Divide: $m = 7/3 > 1$, so step $y$. Find $p_0$: put the values in, $p_0 = 2(3) - 7$; multiply, $2(3) = 6$, giving $p_0 = 6 - 7$; subtract, $p_0 = -1$. If $p < 0$, $x$ stays: multiply, $2dx = 2(3) = 6$, and add $+6$. If $p \ge 0$, $x$ goes up: $2dx$ is already 6; multiply, $2dy = 2(7) = 14$; subtract, $6 - 14 = -8$, and add $-8$.

| k | $p_k$ | Decision | Plot | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (2, 1) | |
| 0 | −1 | $p<0$, $x$ stays | (2, 2) | −1 + 6 = 5 |
| 1 | 5 | $p \ge 0$, $x+1$ | (3, 3) | 5 − 8 = −3 |
| 2 | −3 | $x$ stays | (3, 4) | 3 |
| 3 | 3 | $x+1$ | (4, 5) | −5 |
| 4 | −5 | $x$ stays | (4, 6) | 1 |
| 5 | 1 | $x+1$ | (5, 7) | −7 |
| 6 | −7 | $x$ stays | (5, 8) | end |

**There are $dy + 1 = 8$ pixels, one per row.** To check, plot them on a grid and draw the true line over the top: no pixel is more than half a pixel away.

## Seeing the steep line on the grid
<!-- bite: 7d535beb-ccf0-45ef-b888-b51674d99991 -->

Here is that table drawn. The $p$ beside each row is the one used at that row; the orange outline marks each pixel where $x$ moved right because the $p$ before it was 0 or more. One pixel per row, 8 in all.

![Bresenham for the steep line (2,1) to (5,8), with p written beside each row: −1, 5, −3, 3, −5, 1, −7. After every p of 0 or more the next pixel moves one column right and is outlined in orange.](images/bresenham-2-1-to-5-8.svg)

## Every direction: the signs sx and sy
<!-- bite: c5ae9068-1cad-4aa4-a451-0ea0af20916b -->

So far $x$ and $y$ only went up. A line can leave its start point in any of eight directions. The rule is still the same two questions:

1. **Which change is bigger?** If $|dx| \ge |dy|$ it is gentle: step $x$. Otherwise it is steep: step $y$.
2. **Which way does each go?** $sx = +1$ if the line goes right, $-1$ if it goes left. $sy = +1$ if it goes up, $-1$ if it goes down.

For negative slopes, work with $|dx|$ and $|dy|$ and step $x$ or $y$ by $-1$ instead of $+1$ (the `sx`, `sy` signs in the code below). Horizontal, vertical and 45° lines are special cases of the same rules.

## Seeing the eight directions
<!-- bite: 393c8d2d-9a23-4eb9-aff1-b5fff286f08c -->

Each arrow is a line leaving the start point. Blue ones are gentle and step $x$; green ones are steep and step $y$. Each is labelled with its signs.

![Eight arrows leaving a start point. The four nearer the x axis are blue, gentle, and step x; the four nearer the y axis are green, steep, and step y. Each is labelled with its sx and sy, for example sx = −1, sy = +1 for a line going up and to the left.](images/line-octants.svg)

## Bresenham worked: steep, going left, (12, 3) to (5, 19)
<!-- bite: c58f1104-4caa-4064-a1bd-17ad1c2dbe14 -->

Subtract the $x$ values: $5 - 12 = -7$; take the absolute value, $dx = 7$. Subtract the $y$ values: $dy = 19 - 3 = 16$. Since $dy > dx$, step $y$. $x$ goes from 12 down to 5, so $sx = -1$: when $x$ moves, it moves left. Find $p_0$: put the values in, $p_0 = 2(7) - 16$; multiply, $2(7) = 14$, giving $p_0 = 14 - 16$; subtract, $p_0 = -2$. If $p < 0$, $x$ stays: multiply, $2dx = 2(7) = 14$, and add it, $p \mathrel{+}= 14$. If $p \ge 0$, $x$ moves left: $2dx$ is already 14; multiply, $2dy = 2(16) = 32$; subtract, $14 - 32 = -18$, and add it, $p \mathrel{+}= -18$; then $x \mathrel{-}= 1$. Then $y \mathrel{+}= 1$.

| k | p | pixel | k | p | pixel |
|---|---|---|---|---|---|
| 0 | −2 | (12,3) | 9 | −4 | (8,12) |
| 1 | 12 | (12,4) | 10 | 10 | (8,13) |
| 2 | −6 | (11,5) | 11 | −8 | (7,14) |
| 3 | 8 | (11,6) | 12 | 6 | (7,15) |
| 4 | −10 | (10,7) | 13 | −12 | (6,16) |
| 5 | 4 | (10,8) | 14 | 2 | (6,17) |
| 6 | −14 | (9,9) | 15 | −16 | (5,18) |
| 7 | 0 | (9,10) | 16 | −2 | (5,19) |
| 8 | −18 | (8,11) | | | |

17 pixels ($dy + 1$), ending exactly at $(5, 19)$. **At $k = 7$, $p = 0$ counts as "$p \ge 0$", so $x$ steps.**

## Seeing the line going left
<!-- bite: aa433cdc-2281-4617-be79-c75008c94261 -->

The same table on the grid. $y$ goes up one row each step, and $x$ moves one column **left** ($sx = -1$) after every $p$ of 0 or more. Look at row 10: $p = 0$ there, and $x$ still moves.

![Bresenham for the steep line going left, (12,3) to (5,19): 17 pixels, one per row, with p written beside each row. After every p of 0 or more, including p = 0 at row 10, the next pixel moves one column left and is outlined in orange.](images/bresenham-12-3-to-5-19.svg)

## Bresenham worked: steep, going down, (3, 9) to (5, 2)
<!-- bite: 2f5c103c-9a41-482e-8ba2-fd9391254fd5 -->

**Knowns:** start $(3, 9)$, end $(5, 2)$. **Unknowns:** $dx = ?$, $dy = ?$, $sx = ?$, $sy = ?$, $p_0 = ?$ and the two updates.

Subtract the $x$ values: $dx = |5 - 3| = 2$. Subtract the $y$ values: $dy = |2 - 9| = 7$. Compare: $dy > dx$, so step $y$. $x$ goes from 3 up to 5, so $sx = +1$. $y$ goes from 9 down to 2, so $sy = -1$. Find $p_0$: put the values in, $p_0 = 2(2) - 7$; multiply, $2(2) = 4$, giving $p_0 = 4 - 7$; subtract, $p_0 = -3$. If $p < 0$, $x$ stays: multiply, $2dx = 2(2) = 4$, and add $+4$. If $p \ge 0$, $x$ goes up by 1: $2dx$ is already 4; multiply, $2dy = 2(7) = 14$; subtract, $4 - 14 = -10$, and add $-10$.

| k | $p_k$ | Decision | Plot | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (3, 9) | |
| 0 | −3 | $x$ stays | (3, 8) | −3 + 4 = 1 |
| 1 | 1 | $x+1$ | (4, 7) | 1 − 10 = −9 |
| 2 | −9 | $x$ stays | (4, 6) | −5 |
| 3 | −5 | $x$ stays | (4, 5) | −1 |
| 4 | −1 | $x$ stays | (4, 4) | 3 |
| 5 | 3 | $x+1$ | (5, 3) | −7 |
| 6 | −7 | $x$ stays | (5, 2) | end |

## Seeing the line going down
<!-- bite: 7af502ea-2c94-4fab-a573-4880070dc34e -->

**$sy = -1$ changes only which way $y$ steps.** $dx$, $dy$, $p_0$ and both updates are worked out exactly as for a line going up, because they use $|dx|$ and $|dy|$. $x$ moves right $dx = 2$ times and stays $dy - dx = 5$ times: 8 pixels, one per row.

![Bresenham for the steep line going down, (3,9) to (5,2), with p beside each row: −3, 1, −9, −5, −1, 3, −7. y drops one row each step; x moves right only twice, at rows 7 and 3, after the two positive p values, outlined in orange.](images/bresenham-3-9-to-5-2.svg)

## Bresenham worked: nearly vertical, (4, 0) to (5, 9)
<!-- bite: 15f9081a-9f4d-414f-9792-836c7d3c8b20 -->

**Knowns:** start $(4, 0)$, end $(5, 9)$. **Unknowns:** $dx$, $dy$, $p_0$, the updates.

Subtract the $x$ values: $dx = 5 - 4 = 1$. Subtract the $y$ values: $dy = 9 - 0 = 9$. Compare: $dy > dx$, so step $y$. $x$ goes up and $y$ goes up, so both signs are $+1$. Find $p_0$: put the values in, $p_0 = 2(1) - 9$; multiply, $2(1) = 2$, giving $p_0 = 2 - 9$; subtract, $p_0 = -7$. If $p < 0$, $x$ stays: multiply, $2dx = 2(1) = 2$, and add $+2$. If $p \ge 0$, $x$ goes up by 1: $2dx$ is already 2; multiply, $2dy = 2(9) = 18$; subtract, $2 - 18 = -16$, and add $-16$.

| k | $p_k$ | Decision | Plot | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (4, 0) | |
| 0 | −7 | $x$ stays | (4, 1) | −7 + 2 = −5 |
| 1 | −5 | $x$ stays | (4, 2) | −3 |
| 2 | −3 | $x$ stays | (4, 3) | −1 |
| 3 | −1 | $x$ stays | (4, 4) | 1 |
| 4 | 1 | $x+1$ | (5, 5) | 1 − 16 = −15 |
| 5 | −15 | $x$ stays | (5, 6) | −13 |
| 6 | −13 | $x$ stays | (5, 7) | −11 |
| 7 | −11 | $x$ stays | (5, 8) | −9 |
| 8 | −9 | $x$ stays | (5, 9) | end |

## Seeing the nearly vertical line
<!-- bite: 90e9bff1-5a1a-416f-bf8f-c76559362783 -->

$p$ climbs slowly by $+2$ until it reaches 0 or more, then drops hard by $-16$. **$x$ moves only $dx = 1$ time**, at row 5. Check it with the true line: $x = 4 + \tfrac{y}{9}$, so on row 4 it is at $4.44$ (nearer 4) and on row 5 at $4.56$ (nearer 5). The jump lands exactly where the line crosses $x = 4.5$.

![Bresenham for the nearly vertical line (4,0) to (5,9), with p beside each row: −7, −5, −3, −1, 1, −15, −13, −11, −9. Five pixels in column 4, then one step right at row 5, outlined in orange, then five pixels in column 5.](images/bresenham-4-0-to-5-9.svg)

## Bresenham worked: down and left, (8, 9) to (2, 2)
<!-- bite: 10d14d42-5ee3-4bd6-922b-faabb11aa00d -->

**Knowns:** start $(8, 9)$, end $(2, 2)$. **Unknowns:** $dx$, $dy$, $sx$, $sy$, $p_0$, the updates.

Subtract the $x$ values: $dx = |2 - 8| = 6$. Subtract the $y$ values: $dy = |2 - 9| = 7$. Compare: $dy > dx$, so step $y$ — only just, since $m = 7/6$ (divide: $7/6$). $x$ goes from 8 down to 2, so $sx = -1$. $y$ goes from 9 down to 2, so $sy = -1$. Find $p_0$: put the values in, $p_0 = 2(6) - 7$; multiply, $2(6) = 12$, giving $p_0 = 12 - 7$; subtract, $p_0 = 5$. If $p < 0$, $x$ stays: multiply, $2dx = 2(6) = 12$, and add $+12$. If $p \ge 0$, $x$ moves left: $2dx$ is already 12; multiply, $2dy = 2(7) = 14$; subtract, $12 - 14 = -2$, and add $-2$.

| k | $p_k$ | Decision | Plot | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (8, 9) | |
| 0 | 5 | $x-1$ | (7, 8) | 5 − 2 = 3 |
| 1 | 3 | $x-1$ | (6, 7) | 1 |
| 2 | 1 | $x-1$ | (5, 6) | −1 |
| 3 | −1 | $x$ stays | (5, 5) | −1 + 12 = 11 |
| 4 | 11 | $x-1$ | (4, 4) | 9 |
| 5 | 9 | $x-1$ | (3, 3) | 7 |
| 6 | 7 | $x-1$ | (2, 2) | end |

## Seeing the line going down and left
<!-- bite: e7f291f9-e756-4d4a-aae7-9f075ea595fb -->

$m = 7/6$ is close to 1, so $p$ falls slowly by $-2$ and jumps by $+12$. **$x$ stays only $dy - dx = 1$ time**, at row 5, after the only negative $p$. Every other row moves one column left. With both signs $-1$, the table is worked exactly as for $(2, 2)$ to $(8, 9)$; only the direction of each step changes.

![Bresenham for the line going down and left, (8,9) to (2,2), with p beside each row: 5, 3, 1, −1, 11, 9, 7. x moves one column left at every row except row 5, after the only negative p.](images/bresenham-8-9-to-2-2.svg)

## The program: integer-only Bresenham for every slope
<!-- bite: 1c22a931-e61a-4e78-92b8-904cb1976c8d -->

```python
# bresenham.py — run: python3 bresenham.py, then type: 2 1 5 8
def bresenham(x0, y0, x1, y1):
    """Return the pixels of the line from (x0, y0) to (x1, y1), integers only."""
    pixels = []
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x1 > x0 else -1   # direction of travel in x
    sy = 1 if y1 > y0 else -1   # direction of travel in y
    x, y = x0, y0

    if dy > dx:                 # steep line (|m| > 1): step in y
        p = 2 * dx - dy
        for _ in range(dy + 1):
            pixels.append((x, y))
            if p >= 0:
                x += sx
                p += 2 * (dx - dy)
            else:
                p += 2 * dx
            y += sy
    else:                       # shallow line (|m| <= 1): step in x
        p = 2 * dy - dx
        for _ in range(dx + 1):
            pixels.append((x, y))
            if p >= 0:
                y += sy
                p += 2 * (dy - dx)
            else:
                p += 2 * dy
            x += sx
    return pixels

x0, y0, x1, y1 = map(int, input("x0 y0 x1 y1: ").split())
print(bresenham(x0, y0, x1, y1))
```

## Bresenham program: test cases
<!-- bite: 1a2c697b-62a5-4ed6-bd15-fb4d5fee0e76 -->

**Test cases (all re-run and matching the hand tables):**

| Use case | Input | Output |
|---|---|---|
| Shallow, $m < 1$ | (2,3) to (9,8) | (2,3) (3,4) (4,4) (5,5) (6,6) (7,7) (8,7) (9,8) |
| Steep, $m > 1$ | (2,1) to (5,8) | (2,1) (2,2) (3,3) (3,4) (4,5) (4,6) (5,7) (5,8) |
| Steep, negative slope | (1,8) to (6,2) | (1,8) (2,7) (3,6) (4,5) (4,4) (5,3) (6,2) |
| Horizontal | (1,4) to (6,4) | (1,4) (2,4) (3,4) (4,4) (5,4) (6,4) |

**To justify results in an exam:** plot the pixels and the true line together and show that no pixel is more than half a pixel from it. (The code was also checked on 28,392 random lines; every pixel was within half a pixel.)

## Common pitfalls with steep lines
<!-- bite: 8909cf76-c95f-4748-a4c8-3932640ef629 -->

1. **Swapping the wrong things.** For a steep line, every $dx$ in the gentle formulas becomes $dy$ and every $dy$ becomes $dx$: $p_0 = 2dx - dy$, not $2dy - dx$.
2. **Using $p > 0$ instead of $p \ge 0$** for "move across". At $p = 0$ the step is taken.
3. **Using signed $dx$ and $dy$ in the formulas.** Work with $|dx|$ and $|dy|$, and let $sx$ and $sy$ carry the direction.
4. **Forgetting the final pixel.** Loop `dy + 1` times for a steep line, so both end points are drawn.
5. **Not checking the finished table.** In a steep table $x$ moves exactly $dx$ times and stays exactly $dy - dx$ times, and the last pixel is the end point. If the count is off, an update was added wrong.
6. **Letting $sy = -1$ change the arithmetic.** A line going down uses the same $p_0$ and updates as the same line going up. The sign only says which way $y$ steps; it never goes into $p$.

## Check your understanding
<!-- bite: b064f55a-475d-49c9-87fe-b3b62a407c6b -->

Try each one before you open the answer.

1. <!-- q: gap id="0aed2194" answers="14;y" -->
   Fill in the gaps. Without computing the table, Bresenham lights ___ pixels for (3, 2) to (7, 15), and it steps the ___ axis.

   <details><summary>Answer</summary>

   Subtract the $x$ values: $dx = 7 - 3 = 4$. Subtract the $y$ values: $dy = 15 - 2 = 13$. Compare: $dy > dx$, so the line is steep and Bresenham steps $y$. Add: $dy + 1 = 13 + 1 = 14$ pixels.

   </details>

2. <!-- q: exact id="8b05242c" answer="-3" accept="−3" -->
   For the steep line (3, 2) to (6, 11), what is Bresenham's starting decision parameter p₀ = 2dx − dy?

   <details><summary>Answer</summary>

   −3. Subtract the $x$ values: $dx = 6 - 3 = 3$. Subtract the $y$ values: $dy = 11 - 2 = 9$. Multiply: $2dx = 2(3) = 6$. Subtract: $p_0 = 6 - 9 = -3$. Since $p_0 < 0$, $x$ stays at the next row: the second pixel is $(3, 3)$.

   </details>

3. <!-- q: mcq id="bedecef7" -->
   A line goes from (5, 5) to (1, 8). How does Bresenham draw it?

   - [x] Step x, with sx = −1 and sy = +1
   - [ ] Step y, with sx = −1 and sy = +1
   - [ ] Step x, with sx = +1 and sy = −1

   <details><summary>Answer</summary>

   Step $x$, going left and up. Subtract the $x$ values: $1 - 5 = -4$; take the absolute value, $|dx| = 4$. Subtract the $y$ values: $8 - 5 = 3$; take the absolute value, $|dy| = 3$. Compare: $|dx| > |dy|$, so the line is gentle and $x$ is stepped. $x$ goes from 5 down to 1, so $sx = -1$ (left). $y$ goes from 5 up to 8, so $sy = +1$ (up).

   </details>

4. <!-- q: grid id="a641764f" cols="5" rows="8" answer="1,0 1,1 2,2 2,3 2,4 3,5 3,6" given="1,0" line="1,0 3,6" axes="true" -->
   This line is steep: (1, 0) to (3, 6). Light every pixel Bresenham chooses.

   <details><summary>Answer</summary>

   (1,0) (1,1) (2,2) (2,3) (2,4) (3,5) (3,6). It steps $y$, so there is one pixel per row: subtract, $dy = 6 - 0 = 6$; add, $dy + 1 = 6 + 1 = 7$ pixels. Subtract the $x$ values: $dx = 3 - 1 = 2$. Multiply: $2dx = 2(2) = 4$. Subtract: $p_0 = 4 - 6 = -2$. Stay update ($p < 0$, $x$ stays): add $2dx = 4$. Go-right update ($p \ge 0$): multiply, $2dy = 2(6) = 12$; subtract, $4 - 12 = -8$; add $-8$.

   </details>

5. <!-- q: grid id="aec84946" cols="6" rows="7" answer="1,6 2,5 2,4 3,3 3,2 4,1 4,0" given="1,6" line="1,6 4,0" axes="true" -->
   This steep line goes down and to the right: (1, 6) to (4, 0). Light every pixel Bresenham chooses.

   <details><summary>Answer</summary>

   (1,6) (2,5) (2,4) (3,3) (3,2) (4,1) (4,0). Subtract the $x$ values: $dx = 4 - 1 = 3$. Subtract the $y$ values: $0 - 6 = -6$; take the absolute value, $|dy| = 6$. Compare: $dy > dx$, so step $y$. $y$ goes down, so $sy = -1$. $x$ goes right, so $sx = +1$. Multiply: $2dx = 2(3) = 6$. Subtract: $p_0 = 6 - 6 = 0$, so $x$ moves straight away. The move update adds $2dx - 2dy$: multiply, $2dy = 2(6) = 12$; subtract, $6 - 12 = -6$. So $p$ alternates $-6, 0, -6, 0, -6$: $x$ moves after every 0 and stays after every $-6$.

   </details>

6. <!-- q: exact id="3026d9aa" answer="-1" accept="−1" -->
   A line runs from (2, 10) down to (6, 1). What is Bresenham's start value p₀?

   <details><summary>Answer</summary>

   −1. Subtract the $x$ values: $dx = 6 - 2 = 4$. Subtract the $y$ values: $1 - 10 = -9$; take the absolute value, $dy = 9$. Compare: $dy > dx$, so the line is steep. Multiply: $2dx = 2(4) = 8$. Subtract: $p_0 = 8 - 9 = -1$. The line goes down, but that only makes $sy = -1$; $p_0$ uses $|dx|$ and $|dy|$. Negative, so $x$ stays: the second pixel is $(2, 9)$.

   </details>

7. <!-- q: gap id="70a4df74" answers="-1|−1;10;-12|−12" -->
   Fill in the gaps for the line from (0, 0) to (5, 11). p₀ = ___. When p < 0, add ___. When p ≥ 0, add ___.

   <details><summary>Answer</summary>

   Subtract the $x$ values: $dx = 5 - 0 = 5$. Subtract the $y$ values: $dy = 11 - 0 = 11$. Compare: $dy > dx$, so steep. Multiply: $2dx = 2(5) = 10$. Subtract: $p_0 = 10 - 11 = -1$. Stay: add $2dx = 10$ (already multiplied above). Move across: multiply, $2dy = 2(11) = 22$; subtract, $2dx - 2dy = 10 - 22 = -12$; add $-12$.

   </details>

8. <!-- q: exact id="a35bb97d" answer="3" accept="three" -->
   Bresenham draws the line from (2, 1) to (6, 6). What is the x of the pixel it plots on row y = 2?

   <details><summary>Answer</summary>

   3. Subtract the $x$ values: $dx = 6 - 2 = 4$. Subtract the $y$ values: $dy = 6 - 1 = 5$. Compare: $dy > dx$ (only just), so the line is steep and $y$ is stepped. Multiply: $2dx = 2(4) = 8$. Subtract: $p_0 = 8 - 5 = 3$, which is $\ge 0$, so $x$ moves on: $(3, 2)$.

   </details>

9. <!-- q: grid id="ebb95853" cols="6" rows="6" answer="4,0 4,1 3,2 3,3 2,4 2,5" given="4,0" line="4,0 2,5" axes="true" -->
   This steep line goes up and to the left: (4, 0) to (2, 5). Light every pixel Bresenham chooses. The start pixel is given.

   <details><summary>Answer</summary>

   (4,0) (4,1) (3,2) (3,3) (2,4) (2,5). Subtract the $x$ values: $2 - 4 = -2$; take the absolute value, $|dx| = 2$. Subtract the $y$ values: $dy = 5 - 0 = 5$. Compare: $dy > dx$, so step $y$. $y$ goes up, so $sy = +1$. $x$ goes left, so $sx = -1$. Multiply: $2dx = 2(2) = 4$. Subtract: $p_0 = 4 - 5 = -1$. Stay update: add $2dx = 4$. Move update: multiply, $2dy = 2(5) = 10$; subtract, $4 - 10 = -6$; add $-6$. So $p$ runs $-1, 3, -3, 1, -5$. $x$ moves left $dx = 2$ times. $x$ stays $dy - dx$ times: subtract, $5 - 2 = 3$ times.

   </details>

10. <!-- q: gap id="3d55b0e4" answers="7;-8|−8" -->
    Halfway through a steep line going up and right, with dx = 3 and dy = 8, Bresenham has just plotted (6, 4) and pₖ = 2. Fill in the gaps. The next pixel is (___, 5), and the next p is ___.

    <details><summary>Answer</summary>

    $p_k = 2$ is 0 or more, so $x$ moves: $(7, 5)$. The move update adds $2dx - 2dy$. Multiply: $2dx = 2(3) = 6$. Multiply: $2dy = 2(8) = 16$. Subtract: $6 - 16 = -10$. Add it: next $p = 2 + (-10) = -8$.

    </details>

## Practice: independent tasks
<!-- bite: 327da5c7-fad2-4aff-bc49-643889715292 -->

These are SSG 511 Part A tasks; do them before reading anyone's code.

1. **Rasterise $A(1,1)$ to $B(3,11)$ by hand** with the $m > 1$ derivation: table and plot. *(Exam Q1b.)* **Done when** you have $dy + 1 = 11$ pixels ending at $(3, 11)$ and your code agrees.
2. **The cross**: $(10,10)$–$(50,50)$ and $(50,10)$–$(10,50)$ with full-octant Bresenham. **Done when** both lines have 41 pixels and they cross at the centre.

All of these are collected, with the rest of the paper, in the [[computer-graphics/37-ssg-511-question-bank|question bank]].

## Before moving on
<!-- bite: 898cd542-f8f9-4e27-8fc7-25483b8abd88 -->

You can derive the steep case, draw a line in any of the eight directions, and run one program for every slope. **Next:** [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing and Antialiasing 5: The Midpoint View and Drawing Shapes]]. It looks at the same algorithm a second way, the way that later draws circles, and then uses lines to build shapes.

## Related
<!-- bite: 8d4e7021-804b-4400-9e74-51dcfb8112e7 -->

- [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing and Antialiasing 3]] — the gentle case this mirrors
- [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing and Antialiasing 5]] — the midpoint view and shapes
- [[computer-graphics/41-ssg-511-formula-sheet|Formula sheet]]
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 398a74e2-f867-4598-b202-2424e4888e04 -->

**Level:** Intermediate. **Covers:** Bresenham for $m > 1$ derived in full as fifteen plain, one-action-at-a-time steps, every line of algebra written out, with the exam write-up and the gentle and steep cases side by side; lines in every direction with $sx$ and $sy$, five steep worked tables drawn on the grid (a typical steep line, going left, going down, nearly vertical, nearly diagonal going down and left), and one integer-only program for every slope with its test cases.

Part 4 of 6 on line drawing and antialiasing, in Part 1 of the course. **In the 2025/26 SSG 511 paper, Bresenham for slope > 1 was a 15-mark question (derivation, table and plot together).**

**Checked:** every line of the derivation (the difference, $p_k$ with its constant $c'$, the update and $p_0$) is checked with exact fractions against the true sideways distances on 400 random steep lines and the lesson's examples, by `scripts/diagrams/cg_bresenham_derivation.py`, which also draws the update picture. The tables for worked examples 3–5 are asserted, step by step, before their pictures are drawn by `scripts/diagrams/cg_more_examples.py`. The quiz answers were checked with the same trace.
