---
id: cb357298-082e-4ce3-ad6e-9bab2d5199c6
---

# Line Drawing and Antialiasing 3: Bresenham for Gentle Slopes

**Bresenham's algorithm draws a line using whole numbers only, by asking at every step which of two pixels is closer to the true line.**

## Before you start
<!-- bite: 7ae93a55-9d86-46e8-919c-03193b35eae2 -->

You can build a DDA table ([[computer-graphics/03-line-drawing-and-antialiasing-1|part 1]]) and you know why DDA drifts on long lines and why its floating-point work is slow ([[computer-graphics/04-line-drawing-and-antialiasing-2|part 2]]). You can expand brackets and rearrange a simple equation.

**After this lesson you will be able to:**
1. Give three reasons Bresenham is preferred over DDA.
2. Derive Bresenham's decision parameter $p_k$, its update and its start value $p_0$ for a gentle slope ($0 < m < 1$).
3. Trace a Bresenham table by hand for any gentle line and check it on a grid.

## What this part is about
<!-- bite: 09c5e82e-965e-40c9-a043-7c3409eece74 -->

Part 2 ended with DDA's problem: the fraction $0.57\ldots$ that gets cut off, rounded and piled up. Bresenham makes exactly the same pixel choices, but with no fraction anywhere. In this part we derive it for gentle slopes, where $\Delta x > \Delta y$, and run it on the same line DDA drew, $(1, 1)$ to $(8, 5)$. Part 4 does steep slopes.

## Think of it like this
<!-- bite: 4560c9e4-4d48-4719-ba9d-985a60e3ad03 -->

You want to draw a diagonal line on squared paper, but you are only allowed to colour whole squares. Walk along the long direction one square at a time. At each step, ask one question: "is the true line closer to the square I'm level with, or to the one just above?" Colour the closer one. **Bresenham's trick is that you can answer that question by keeping a running score and only ever adding whole numbers to it.**

**Where the analogy stops working.** On paper you can *see* which square is closer. The computer cannot; it needs the score (the *decision parameter*) precisely because comparing the real distances would need fractions.

## Terms used in Bresenham's algorithm
<!-- bite: 8991ed33-8a6c-4072-838e-508a5cb897c9 -->

1. **Candidate pixels**: These are the two pixels the line could go through next. For a gentle line, stepping one column right, they are the pixel level with the last one and the pixel one row above it.
2. **Decision parameter**: This is the whole number $p_k$ whose sign tells Bresenham which of the two candidates to colour next. Negative means "stay level"; zero or more means "go up".
3. **Integer arithmetic**: This is working only with whole numbers: adding, subtracting and doubling. No decimals, so nothing to round and nothing to cut off.
4. **dx and dy**: These are the same as $\Delta x$ and $\Delta y$ from part 1, written the way Bresenham's derivation usually writes them.

## Bresenham's line algorithm
<!-- bite: 2beeacc1-50ef-4f8a-962c-f3aaa215e51d -->

**Bresenham uses only integers.** At each step it picks whichever of two candidate pixels is closer to the true line, using the sign of a decision parameter $p$.

**Three reasons it is preferred over DDA:**
1. **Integer arithmetic only** — additions, subtractions and doubling; no floating point, no rounding.
2. **Faster and cheaper per pixel**, and easy to build into hardware.
3. **More accurate** — no accumulated round-off, and it always picks the pixel closest to the true line.

## Seeing Bresenham stay on the line
<!-- bite: 61ff2324-c596-4094-8f9a-8a2ae8febe90 -->

Remember the 4K line from part 2? Here it is again. Blue is Bresenham, sitting on the true line right to the end. Orange is DDA with $0.57$, five rows low:

![The last 12 columns of the line (1,1) to (3837,2193). Blue Bresenham pixels sit on the red true line and end exactly on (3837, 2193). Orange DDA pixels with the increment kept as 0.57 run 5 rows lower and end at (3837, 2188).](images/dda-drift-4k-end.svg)

## Naming the points for the derivation
<!-- bite: d3bdf35d-88ae-4916-bb78-acb7644000f4 -->

One small change before the maths. In part 1 the end points were $(x_1, y_1)$ and $(x_2, y_2)$. Bresenham numbers its steps $k = 0, 1, 2, \ldots$, and then $x_1$ would mean two things: the end point, and $x$ after step 1. So from here, **the start point is $(x_0, y_0)$** and $x_k, y_k$ is the pixel plotted at step $k$. Nothing else changes: $dx = \Delta x$ and $dy = \Delta y$.

## Deriving Bresenham for 0 < m < 1: step by step
<!-- bite: ed806e91-cd10-45c2-aaa2-8962343af0e7 -->

At every column we ask "lower pixel or upper pixel?". The honest way to answer is to measure how far each one is from the true line, but those distances are fractions. The derivation turns that comparison into a whole number, $p_k$, that we can keep up to date by adding whole numbers.

We do it one small job at a time. The step-by-step guide below lists every job, then each step is worked in full, one operation per line.

Let $dx$ and $dy$ be the changes along the line, with $0 < dy < dx$ (a gentle slope), and write the line as $y = mx + b$ with $m = dy/dx$.

## Step-by-step guide: steps 1 to 5, set up and find the true line (gentle slope)
<!-- bite: a2bd9dda-fc39-47a1-8f5f-baebcbea7ea7 -->

Each step is one small job. Do one job, finish it, then do the next one.

1. Write the square you have just coloured: $(x_k, y_k)$.
2. This line is gentle, so it moves to the right, column by column. The next column is $x_k + 1$. Write $x_k + 1$.
3. You do not know the height yet. The thing you are looking for is $y$. Write: "At column $x_k + 1$, the true line is at height $y$."
4. Put $x_k + 1$ into $y = mx + b$. Now you have the true height.
5. Write the two squares you may colour next: the **lower square** $(x_k + 1, y_k)$ — same height as before, and the **upper square** $(x_k + 1, y_k + 1)$ — one row higher.

## Step-by-step guide: steps 6 to 9, the two gaps and $p_k$ (gentle slope)
<!-- bite: fa814d54-2428-426a-b2e3-8a2e910ff968 -->

Now measure the gaps to the true line.

6. Measure the gap from the true line down to the lower square. Call it $d_{lower}$.
7. Measure the gap from the true line up to the upper square. Call it $d_{upper}$.
8. Subtract the gaps: $d_{lower} - d_{upper}$. Open the brackets slowly and collect like terms.
9. Multiply the whole answer by $dx$. This removes the fraction in $m$. Call the answer $p_k$. In short: $p_k = dx\,(d_{lower} - d_{upper})$, written out in full.

## Step-by-step guide: steps 10 to 12, the rule and how $p$ changes (gentle slope)
<!-- bite: 7d14ab60-66cf-4666-a6b2-5bdbfa16601f -->

Continue. Do not jump to the end.

10. Write the rule in words first: "If $p_k < 0$, the lower square is nearer, so colour the lower square. If $p_k \ge 0$, colour the upper square."
11. Now work out how $p$ changes. Write the formula for $p_{k+1}$. Under it, write the formula for $p_k$. Subtract the second from the first. The letter $c$ is in both formulas, so it cancels. You now have $p_{k+1} - p_k$.
12. $y$ can only do two things: stay the same, or go up by 1. Put each one into $p_{k+1} - p_k$. You get two answers. That is why the update is written as pieces: one piece for $p_k < 0$, one piece for $p_k \ge 0$.

## Step-by-step guide: steps 13 to 15, the first value, collecting and checking (gentle slope)
<!-- bite: c3d8243e-f953-48b1-b90b-e1d19ff599c0 -->

13. Find the first value, $p_0$. Write the $p_k$ formula again. This time write $c$ out in full; do not leave it as only "$c$". Put the first square, $(x_0, y_0)$, into it. The first square is on the line, so you can replace $b$. Cancel the $x_0$ pair on its own line. Then cancel the $y_0$ pair on its own line. That leaves $p_0 = 2dy - dx$.
14. Stop deriving here. Write every equation you found together in one list: the two gaps, their difference, $p_k$, the rule, the two updates, and $p_0$.
15. Last job: check with real numbers. Pick one line, put its numbers into every equation in your list, and see whether the squares chosen really are the squares nearest the true line. The worked tables below are that check.

No step asks you to do two things at once.

## Steps 1 to 5: the true line height and the two candidates
<!-- bite: 1bfaf5da-bce9-4267-95ce-ccc99029c331 -->

We have just plotted the pixel $(x_k, y_k)$. Now we want the next pixel.

The line is gentle, so $x$ goes up by 1 every step. That means the next column is $x_k + 1$.

Now we find the value of $y$ at $x_k + 1$. This value is where the real line passes through that column, so we call it **the true line height**. We get it by putting $x_k + 1$ into $y = mx + b$:

$$y = m(x_k + 1) + b$$

Now we identify our candidates. The true line height is almost never a whole number, so it falls somewhere between two pixels in that column:

- **the lower pixel** $(x_k + 1, y_k)$: $y$ stays where it was;
- **the upper pixel** $(x_k + 1, y_k + 1)$: $y$ goes up by 1.

One of these two will be our next pixel. To choose, we need to know which one the true line height is closer to.

## Steps 6 and 7: the two gaps
<!-- bite: f27961b3-96e1-4a16-bbac-d7a5fc6676f1 -->

Now we calculate the distances between the $y$ values of the candidates and our true line height.

![The pixel at column x_k is plotted; at column x_k + 1 the true red line sits at height y between the lower candidate y_k and the upper candidate y_k + 1; d_lower is the gap from y down to y_k and d_upper the gap from y up to y_k + 1.](images/bresenham-two-distances.svg)

The lower pixel sits at $y_k$, below the line. So its distance is the true line height minus $y_k$:

$$d_{lower} = y - y_k = m(x_k+1) + b - y_k$$

The upper pixel sits at $y_k + 1$, above the line. So its distance is $y_k + 1$ minus the true line height:

$$d_{upper} = (y_k + 1) - y = y_k + 1 - m(x_k+1) - b$$

Whichever distance is smaller, that pixel is closer to the line, and that is the one we plot. Step 8 compares them.

## Step 8: the difference
<!-- bite: 0a425702-9bce-4d1d-99d7-c9c3b79c2c78 -->

**The lower pixel is closer exactly when $d_{lower} - d_{upper} < 0$.** So we work out $d_{lower} - d_{upper}$, one operation per line:

First, put the two distances in, each in its own brackets:

$$\begin{aligned}
d_{lower} - d_{upper} &= \big[m(x_k+1) + b - y_k\big] - \big[y_k + 1 - m(x_k+1) - b\big] && \text{put the two distances in}
\end{aligned}$$

Next, open the second bracket. The minus sign in front of it flips every sign inside it:

$$\begin{aligned}
&= m(x_k+1) + b - y_k - y_k - 1 + m(x_k+1) + b && \text{open the second bracket}
\end{aligned}$$

## Step 8 continued: collect the like terms
<!-- bite: 471fc433-38a8-4d7a-bfb4-39140bb6b53b -->

Now collect the like terms, one pair at a time. First the two $m(x_k+1)$ terms:

$$\begin{aligned}
&= 2m(x_k+1) + b - y_k - y_k - 1 + b && \text{collect the } m(x_k+1) \text{ terms}
\end{aligned}$$

Next the two $y_k$ terms:

$$\begin{aligned}
&= 2m(x_k+1) - 2y_k + b - 1 + b && \text{collect the } y_k \text{ terms}
\end{aligned}$$

Next the two $b$ terms:

$$\begin{aligned}
&= 2m(x_k+1) - 2y_k + 2b - 1 && \text{collect the } b \text{ terms}
\end{aligned}$$

In the picture for steps 6 and 7: negative means the red dot is nearer the bottom square, so plot the lower pixel.

## Step 9: clear the fraction to get the decision parameter
<!-- bite: 8a00848a-b236-430f-acfb-7c1220873120 -->

The difference still contains $m = dy/dx$, a fraction.

**Multiply the whole difference by $dx$.** Do that one operation now, and look at what it does to the first term: the $dx$ cancels the bottom of $m = dy/dx$, leaving $dy$:

$$\begin{aligned}
p_k = dx\,(d_{lower} - d_{upper}) &= dx\left[2\frac{dy}{dx}(x_k+1) - 2y_k + 2b - 1\right] && \text{put the difference in} \\
&= 2dy\,(x_k + 1) - 2dx\,y_k + dx(2b - 1) && \text{multiply by } dx
\end{aligned}$$

Multiplying by $dx$ is safe because $dx$ is positive, so the sign does not change — and the sign is all we use.

## Step 9 continued: open the bracket and collect $c$
<!-- bite: 206fc0fc-99c4-4c9a-9aee-75229d0b0ef0 -->

Next, open the first bracket, $2dy\,(x_k + 1)$ — and only that bracket:

$$\begin{aligned}
&= 2dy\,x_k + 2dy - 2dx\,y_k + dx(2b - 1) && \text{open } 2dy(x_k+1)
\end{aligned}$$

Now collect every term that has no $x_k$ and no $y_k$ in it, and call that collection $c$:

$$\begin{aligned}
&= 2dy\,x_k - 2dx\,y_k + c && \text{collect the terms without } x_k \text{ or } y_k
\end{aligned}$$

Written out, $c$ is:

$$c = 2dy + dx(2b - 1)$$

$c$ is made of $dx$, $dy$ and $b$ only, so it is **the same number at every step**. Step 10 is the rule:

- **If $p_k < 0$, plot the lower pixel $(x_k + 1, y_k)$**: $y$ stays.
- **If $p_k \ge 0$, plot the upper pixel $(x_k + 1, y_k + 1)$**: $y$ goes up by 1.

## Seeing what $p_k$ compares
<!-- bite: c24d8b9c-8004-45c1-8490-8b0d5da6285d -->

![The pixel at column x_k is plotted; at column x_k + 1 the true red line sits at height y between the lower candidate y_k and the upper candidate y_k + 1; d_lower is the gap from y down to y_k and d_upper the gap from y up to y_k + 1.](images/bresenham-two-distances.svg)

$p_k$ is $dx$ times the difference of these two gaps. When the true line sits nearer the lower pixel, $d_{lower} < d_{upper}$, so $p_k$ is negative and the lower pixel wins; multiplying by $dx$ only removes the fraction, not the sign.

## Step 11: how $p$ changes
<!-- bite: 1c8fb45b-fd7e-42ad-94d5-aea79dd8c120 -->

We don't want to work out $p_k$ from scratch each time, because $c$ holds the fraction $b$. Instead, we work out how $p$ *changes* from one step to the next.

First, write the formula for the next step, $p_{k+1}$:

$$p_{k+1} = 2dy\,x_{k+1} - 2dx\,y_{k+1} + c$$

Now write the formula for this step, $p_k$, underneath it:

$$p_k = 2dy\,x_k - 2dx\,y_k + c$$

Now subtract the second formula from the first, term by term:

$$\begin{aligned}
p_{k+1} - p_k &= \big(2dy\,x_{k+1} - 2dx\,y_{k+1} + c\big) - \big(2dy\,x_k - 2dx\,y_k + c\big) && \text{put both formulas in} \\
&= 2dy\,(x_{k+1} - x_k) - 2dx\,(y_{k+1} - y_k) && \text{subtract term by term; the } c \text{ terms cancel}
\end{aligned}$$

Last, put $x_{k+1} - x_k = 1$ in — $x$ always goes up by 1 on a gentle line:

$$\begin{aligned}
&= 2dy - 2dx\,(y_{k+1} - y_k) && \text{put } x_{k+1} - x_k = 1 \text{ in}
\end{aligned}$$

## Step 12: the two updates
<!-- bite: 5ac86a46-678b-473a-bc08-fe84f8fea6fe -->

$y_{k+1} - y_k$ can only be 0 or 1. Work out each case on its own line:

- **$y$ stayed:** then $y_{k+1} - y_k = 0$. Put 0 in: $p_{k+1} - p_k = 2dy - 2dx(0)$. That is $p_{k+1} = p_k + 2dy$.
- **$y$ went up by 1:** then $y_{k+1} - y_k = 1$. Put 1 in: $p_{k+1} - p_k = 2dy - 2dx$. That is $p_{k+1} = p_k + 2dy - 2dx$.

So there are only two updates, written together as pieces:

![Gentle line: x always goes up 1; if y stays p grows by 2dy, if y goes up p grows by 2dy − 2dx](images/bresenham-update-gentle.svg)

$$p_{k+1} = \begin{cases} p_k + 2dy & p_k < 0 \;\;(y \text{ stays}) \\ p_k + 2dy - 2dx & p_k \ge 0 \;\;(y \text{ goes up by } 1)\end{cases}$$

## Step 13: the start value
<!-- bite: 722f078d-d6e1-4d9e-8cd0-119b721e37d3 -->

$c$ still holds $b$, and $b$ is usually a fraction. But we only ever need $c$ once — for the very first value, $p_0$.

First, put the start point $(x_0, y_0)$ into the $p_k$ formula. That one substitution gives:

$$\begin{aligned}
p_0 &= 2dy\,x_0 - 2dx\,y_0 + c && \text{put } x_0, y_0 \text{ in}
\end{aligned}$$

Now write $c$ out in full, in place of the letter $c$:

$$\begin{aligned}
&= 2dy\,x_0 - 2dx\,y_0 + 2dy + dx(2b - 1) && \text{write } c \text{ out in full}
\end{aligned}$$

Now open the bracket $dx(2b - 1)$ — and only that bracket:

$$\begin{aligned}
&= 2dy\,x_0 - 2dx\,y_0 + 2dy + 2dx\,b - dx && \text{open } dx(2b-1)
\end{aligned}$$

## Step 13 continued: finding $2dx\,b$ without $b$
<!-- bite: a57ba621-c845-4efc-84a1-35c2c2fcb2b7 -->

Next, we need $2dx\,b$ without $b$ in it. **The start point is on the line**, so $y_0 = m x_0 + b$.

Subtract $m x_0$ from both sides:

$$\begin{aligned}
b &= y_0 - m x_0 && \text{subtract } m x_0 \text{ from both sides}
\end{aligned}$$

Put $m = \dfrac{dy}{dx}$ in:

$$\begin{aligned}
b &= y_0 - \frac{dy}{dx}x_0 && \text{put } m = \frac{dy}{dx} \text{ in}
\end{aligned}$$

## Step 13 continued: multiplying by $2dx$
<!-- bite: 1ac72ccd-04f8-46c6-93c8-c005d5020cdd -->

Multiply both sides by $2dx$:

$$\begin{aligned}
2dx\,b &= 2dx\,y_0 - 2dx\left(\frac{dy}{dx}x_0\right) && \text{multiply both sides by } 2dx
\end{aligned}$$

Now simplify only the second term, where the $dx$ cancels:

$$\begin{aligned}
2dx\,b &= 2dx\,y_0 - 2dy\,x_0 && \text{cancel the } dx \text{ in the second term}
\end{aligned}$$

In the next bite, put that in place of $2dx\,b$ in $p_0$.

## Step 13 continued: $b$ cancels
<!-- bite: c38856ba-9453-4737-b37d-97da17e60927 -->

Now replace $2dx\,b$ in $p_0$ with $2dx\,y_0 - 2dy\,x_0$ — that replacement only:

![The start point (x_0, y_0) is on the line y = mx + b, so b = y_0 − m x_0; for (1, 1) to (8, 5) that is 3/7](images/bresenham-start-point.svg)

$$\begin{aligned}
p_0 &= 2dy\,x_0 - 2dx\,y_0 + 2dy + (2dx\,y_0 - 2dy\,x_0) - dx && \text{put } 2dx\,b \text{ in}
\end{aligned}$$

Now open the bracket. The plus sign in front of it changes nothing:

$$\begin{aligned}
&= 2dy\,x_0 - 2dx\,y_0 + 2dy + 2dx\,y_0 - 2dy\,x_0 - dx && \text{open the bracket}
\end{aligned}$$

## Step 13 continued: the cancellations
<!-- bite: 5aa309e3-aa8d-4e75-a45f-7706594b7132 -->

Now bring the cancelling pairs next to each other — collect the $x_0$ terms together, and the $y_0$ terms together:

$$\begin{aligned}
&= 2dy\,x_0 - 2dy\,x_0 - 2dx\,y_0 + 2dx\,y_0 + 2dy - dx && \text{collect the pairs}
\end{aligned}$$

Now cancel the $x_0$ pair only:

$$\begin{aligned}
&= -2dx\,y_0 + 2dx\,y_0 + 2dy - dx && \text{cancel the } x_0 \text{ terms}
\end{aligned}$$

Now cancel the $y_0$ pair only:

$$\begin{aligned}
p_0 &= 2dy - dx && \text{cancel the } y_0 \text{ terms}
\end{aligned}$$

**No $b$, no fraction: $p_0 = 2dy - dx$.**

## Check it with numbers
<!-- bite: 672479e0-ad66-4ef7-9774-7c1b36e734b8 -->

Take $(1, 1)$ to $(8, 5)$.

Subtract the $x$ values: $dx = 8 - 1 = 7$.

Subtract the $y$ values: $dy = 5 - 1 = 4$.

Divide: $m = dy/dx = 4/7$.

Now find $b$. The start point is on the line, so $b = y_0 - m x_0$. Put the start point $(1, 1)$ and $m = 4/7$ in:

$$\begin{aligned}
b &= 1 - \tfrac47(1) && \text{put } y_0 = 1,\ x_0 = 1,\ m = \tfrac47 \text{ in} \\
b &= 1 - \tfrac47 && \text{multiply: } \tfrac47(1) = \tfrac47 \\
b &= \tfrac37 && \text{subtract}
\end{aligned}$$

## Check it with numbers: working out $c$
<!-- bite: 01a06b7c-9fc2-4eac-9906-58f342efcb1f -->

Now work out $c = 2dy + dx(2b - 1)$, one operation per line:

$$\begin{aligned}
c &= 2dy + dx(2b - 1) && \text{the formula} \\
c &= 2(4) + 7(2b - 1) && \text{put } dy = 4,\ dx = 7 \text{ in} \\
c &= 8 + 7(2b - 1) && \text{multiply: } 2(4) = 8 \\
c &= 8 + 7\left(2\cdot\tfrac37 - 1\right) && \text{put } b = \tfrac37 \text{ in} \\
c &= 8 + 7\left(\tfrac67 - 1\right) && \text{multiply inside the bracket} \\
c &= 8 + 7\left(-\tfrac17\right) && \text{subtract inside the bracket} \\
c &= 8 - 1 && \text{multiply: } 7\left(-\tfrac17\right) = -1 \\
c &= 7 && \text{add}
\end{aligned}$$

## Check it with numbers: $p_0$, long way and short way
<!-- bite: f6348338-3750-4622-ac36-685537cfc395 -->

**Long way, at the start pixel $(1, 1)$.** Put $x_0 = 1$, $y_0 = 1$, $dy = 4$, $dx = 7$ and $c = 7$ into $p_0 = 2dy\,x_0 - 2dx\,y_0 + c$:

$$\begin{aligned}
p_0 &= 2(4)(1) - 2(7)(1) + 7 && \text{put the values in}
\end{aligned}$$

Multiply the first product: $2(4) = 8$, then $8(1) = 8$. Multiply the second product: $2(7) = 14$, then $14(1) = 14$. Now work left to right: subtract, $8 - 14 = -6$. Then add, $-6 + 7 = 1$.

**Short way.** $p_0 = 2dy - dx$. Put the values in: $p_0 = 2(4) - 7$. Multiply: $2(4) = 8$, giving $p_0 = 8 - 7$. Subtract: $p_0 = 1$.

Same answer, long way and short way: $p_0 = 1$.

## Check it with numbers: the next pixel, long way and by the update
<!-- bite: f5bb7b4b-ba26-4e09-9b0c-5e55732477eb -->

**At the next pixel, $(2, 2)$, long way.** Put $x_k = 2$, $y_k = 2$ into $p_k = 2dy\,x_k - 2dx\,y_k + c$:

$$\begin{aligned}
p_1 &= 2(4)(2) - 2(7)(2) + 7 && \text{put the values in}
\end{aligned}$$

Multiply the first product: $2(4) = 8$, then $8(2) = 16$. Multiply the second product: $2(7) = 14$, then $14(2) = 28$. Subtract: $16 - 28 = -12$. Add: $-12 + 7 = -5$.

**At the next pixel, by the update.** $p_0 = 1$ is $\ge 0$, so $y$ goes up. The update adds $2dy - 2dx$. Multiply: $2dy = 2(4) = 8$. Multiply: $2dx = 2(7) = 14$. Subtract: $8 - 14 = -6$. Add it to $p_0$: $1 + (-6) = -5$.

Same answer again: $-5$, long way and update.

**Done when** you can write steps 1 to 13 from memory, starting from a blank page, and get $p_0 = 2dy - dx$ at the end.

## Bresenham worked: the table for (1, 1) to (8, 5)
<!-- bite: 0c9d766c-f4c6-4f45-9936-6327b72b8145 -->

Now run it on DDA's line from part 1. Subtract the $x$ values: $dx = 8 - 1 = 7$. Subtract the $y$ values: $dy = 5 - 1 = 4$. Find $p_0$: put the values in, $p_0 = 2(4) - 7$; multiply, $2(4) = 8$, giving $p_0 = 8 - 7$; subtract, $p_0 = 1$. If $p < 0$, $y$ stays, and the update adds $2dy$: multiply, $2dy = 2(4) = 8$. If $p \ge 0$, $y$ goes up, and the update adds $2dy - 2dx$: $2dy$ is already 8; multiply, $2dx = 2(7) = 14$; subtract, $8 - 14 = -6$.

| k | $p_k$ | Decision | Plot | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (1, 1) | |
| 0 | 1 | $p \ge 0$, $y+1$ | (2, 2) | 1 − 6 = −5 |
| 1 | −5 | $p<0$, $y$ stays | (3, 2) | −5 + 8 = 3 |
| 2 | 3 | $y+1$ | (4, 3) | −3 |
| 3 | −3 | $y$ stays | (5, 3) | 5 |
| 4 | 5 | $y+1$ | (6, 4) | −1 |
| 5 | −1 | $y$ stays | (7, 4) | 7 |
| 6 | 7 | $y+1$ | (8, 5) | end |

The rows are $1, 2, 2, 3, 3, 4, 4, 5$: **exactly DDA's pixels from part 1**, with no fraction and no rounding anywhere. The end point is $(8, 5)$, so the last $y$ is $4 + 1 = 5$, not 8.

## Seeing p on the grid: (1, 1) to (8, 5)
<!-- bite: a11687b6-5914-4a20-8204-e17a0a2409a9 -->

Here is the same table on the grid. Each $p$ is written under the column where it is used. An orange outline marks each pixel where $y$ went up because the $p$ before it was 0 or more.

![Bresenham from (1,1) to (8,5) with p written under each column: 1, −5, 3, −3, 5, −1, 7. After every p of 0 or more the next pixel goes up a row and is outlined in orange.](images/bresenham-1-1-to-8-5.svg)

## Bresenham worked: a second line, (2, 3) to (9, 8)
<!-- bite: 99946edf-1a72-4754-91d5-b570b228bd6f -->

Subtract the $x$ values: $dx = 9 - 2 = 7$. Subtract the $y$ values: $dy = 8 - 3 = 5$. Find $p_0$: put the values in, $p_0 = 2(5) - 7$; multiply, $2(5) = 10$, giving $p_0 = 10 - 7$; subtract, $p_0 = 3$. If $p < 0$, $y$ stays: multiply, $2dy = 2(5) = 10$, and add $+10$. If $p \ge 0$, $y$ goes up: $2dy$ is already 10; multiply, $2dx = 2(7) = 14$; subtract, $10 - 14 = -4$, and add $-4$.

| k | $p_k$ | Decision | Plot | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (2, 3) | |
| 0 | 3 | $y+1$ | (3, 4) | −1 |
| 1 | −1 | $y$ stays | (4, 4) | 9 |
| 2 | 9 | $y+1$ | (5, 5) | 5 |
| 3 | 5 | $y+1$ | (6, 6) | 1 |
| 4 | 1 | $y+1$ | (7, 7) | −3 |
| 5 | −3 | $y$ stays | (8, 7) | 7 |
| 6 | 7 | $y+1$ | (9, 8) | end |

## Seeing the shallow line on the grid
<!-- bite: 613f463a-db17-4d45-8d37-fdbd7d6a137d -->

These are the 8 pixels from the table above, with the true line drawn over them. Notice how y stays put twice, at x = 4 and x = 8, exactly where p was negative.

![Bresenham line from (2,3) to (9,8): eight blue pixels follow the red true line, never more than half a pixel away.](images/bresenham-2-3-to-9-8.svg)

## Bresenham worked: a tie, (0, 0) to (6, 3)
<!-- bite: d323fd01-f14d-448c-9a33-c8fc264dec96 -->

**Knowns:** start $(0, 0)$, end $(6, 3)$. **Unknowns:** $dx = ?$, $dy = ?$, $p_0 = ?$ and the two updates.

Subtract the $x$ values: $dx = 6 - 0 = 6$. Subtract the $y$ values: $dy = 3 - 0 = 3$. Find $p_0$: put the values in, $p_0 = 2(3) - 6$; multiply, $2(3) = 6$, giving $p_0 = 6 - 6$; subtract, $p_0 = 0$. If $p < 0$, $y$ stays: multiply, $2dy = 2(3) = 6$, and add $+6$. If $p \ge 0$, $y$ goes up: $2dy$ is already 6; multiply, $2dx = 2(6) = 12$; subtract, $6 - 12 = -6$, and add $-6$.

| k | $p_k$ | Decision | Plot | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (0, 0) | |
| 0 | 0 | $p \ge 0$, $y+1$ | (1, 1) | 0 − 6 = −6 |
| 1 | −6 | $y$ stays | (2, 1) | −6 + 6 = 0 |
| 2 | 0 | $y+1$ | (3, 2) | −6 |
| 3 | −6 | $y$ stays | (4, 2) | 0 |
| 4 | 0 | $y+1$ | (5, 3) | −6 |
| 5 | −6 | $y$ stays | (6, 3) | end |

## Seeing the tie on the grid
<!-- bite: a1fa975a-54e4-410e-9783-a09b1f98f82b -->

$p = 0$ three times. At $x = 1$ the true line is at $y = \tfrac{3}{6} \times 1 = 0.5$, exactly halfway between the two candidates, so $d_{lower} = d_{upper}$ and $p = 0$. **A tie is not an error: the rule $p \ge 0$ takes the upper pixel**, every time.

![Bresenham from (0,0) to (6,3) with p under each column: 0, −6, 0, −6, 0, −6. At each p of 0 the true line passes exactly halfway between the two candidates and the next pixel goes up a row, outlined in orange.](images/bresenham-0-0-to-6-3.svg)

## Bresenham worked: a flat line, (3, 2) to (12, 4)
<!-- bite: 0a2c30fd-d4d7-4693-84c8-8e290582d53e -->

**Knowns:** start $(3, 2)$, end $(12, 4)$. **Unknowns:** $dx$, $dy$, $p_0$, the updates.

Subtract the $x$ values: $dx = 12 - 3 = 9$. Subtract the $y$ values: $dy = 4 - 2 = 2$. Find $p_0$: put the values in, $p_0 = 2(2) - 9$; multiply, $2(2) = 4$, giving $p_0 = 4 - 9$; subtract, $p_0 = -5$. If $p < 0$, $y$ stays: multiply, $2dy = 2(2) = 4$, and add $+4$. If $p \ge 0$, $y$ goes up: $2dy$ is already 4; multiply, $2dx = 2(9) = 18$; subtract, $4 - 18 = -14$, and add $-14$.

| k | $p_k$ | Decision | Plot | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (3, 2) | |
| 0 | −5 | $y$ stays | (4, 2) | −5 + 4 = −1 |
| 1 | −1 | $y$ stays | (5, 2) | 3 |
| 2 | 3 | $y+1$ | (6, 3) | 3 − 14 = −11 |
| 3 | −11 | $y$ stays | (7, 3) | −7 |
| 4 | −7 | $y$ stays | (8, 3) | −3 |
| 5 | −3 | $y$ stays | (9, 3) | 1 |
| 6 | 1 | $y+1$ | (10, 4) | −13 |
| 7 | −13 | $y$ stays | (11, 4) | −9 |
| 8 | −9 | $y$ stays | (12, 4) | end |

## Seeing the flat line on the grid
<!-- bite: 23b3b6d9-9389-4a62-a22f-0ca4ccf9bb66 -->

$m = 2/9$ is small, so $p$ climbs slowly by $+4$ and drops hard by $-14$. **$y$ goes up only $dy = 2$ times**, once for each row the line has to climb; every other step stays level.

![Bresenham for the flat line (3,2) to (12,4) with p under each column: −5, −1, 3, −11, −7, −3, 1, −13, −9. Long level runs; y goes up only twice, at x = 6 and x = 10, after the two positive p values.](images/bresenham-3-2-to-12-4.svg)

## Bresenham worked: nearly diagonal, (1, 2) to (9, 9)
<!-- bite: dd3eefe6-c315-49c5-9b02-9fbccd1a731a -->

**Knowns:** start $(1, 2)$, end $(9, 9)$. **Unknowns:** $dx$, $dy$, $p_0$, the updates.

Subtract the $x$ values: $dx = 9 - 1 = 8$. Subtract the $y$ values: $dy = 9 - 2 = 7$. Find $p_0$: put the values in, $p_0 = 2(7) - 8$; multiply, $2(7) = 14$, giving $p_0 = 14 - 8$; subtract, $p_0 = 6$. If $p < 0$, $y$ stays: multiply, $2dy = 2(7) = 14$, and add $+14$. If $p \ge 0$, $y$ goes up: $2dy$ is already 14; multiply, $2dx = 2(8) = 16$; subtract, $14 - 16 = -2$, and add $-2$.

| k | $p_k$ | Decision | Plot | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (1, 2) | |
| 0 | 6 | $y+1$ | (2, 3) | 6 − 2 = 4 |
| 1 | 4 | $y+1$ | (3, 4) | 2 |
| 2 | 2 | $y+1$ | (4, 5) | 0 |
| 3 | 0 | $y+1$ | (5, 6) | −2 |
| 4 | −2 | $y$ stays | (6, 6) | −2 + 14 = 12 |
| 5 | 12 | $y+1$ | (7, 7) | 10 |
| 6 | 10 | $y+1$ | (8, 8) | 8 |
| 7 | 8 | $y+1$ | (9, 9) | end |

## Seeing the nearly diagonal line on the grid
<!-- bite: 2f641595-aa1b-447c-992b-b296d697d284 -->

This is the flat line turned around: $m = 7/8$ is close to 1, so $p$ falls slowly by $-2$ and jumps by $+14$. **$y$ stays level only $dx - dy = 1$ time**, at $x = 6$, after the only negative $p$.

![Bresenham for the nearly diagonal line (1,2) to (9,9) with p under each column: 6, 4, 2, 0, −2, 12, 10, 8. Every pixel steps up a row except at x = 6, after the only negative p.](images/bresenham-1-2-to-9-9.svg)

## Complexity of the line algorithms
<!-- bite: bb72c49f-ef58-4648-9ece-5f366a29112a -->

**Both DDA and Bresenham are $O(n)$**, where $n = \max(|dx|, |dy|)$ is the number of pixels drawn, because each does constant work per pixel. **They do not differ in big-O.** The difference is the work per pixel: DDA does two float additions and two roundings; Bresenham does integer additions and one comparison with 0. **Integer operations are faster, exact, and simple in hardware — that is what makes Bresenham more efficient.**

## Common pitfalls with Bresenham
<!-- bite: 4685336b-305e-4932-8af1-f52213d3904c -->

1. **Testing the update instead of the parameter.** The test is "if $p_k < 0$", not "if $p_{next} - p_k < 0$" — $p_{next} - p_k$ is only the amount added.
2. **Using $p > 0$ instead of $p \ge 0$** for "move up". At $p = 0$ the step is taken.
3. **Calling the first value $P_0$ in the steps and $P_1$ in the example.** Pick one name and keep it.
4. **Forgetting the final pixel.** Loop `dx + 1` times, so both end points are drawn.
5. **Not checking the finished table.** In a gentle table $y$ goes up exactly $dy$ times and stays exactly $dx - dy$ times, and the last pixel is the end point. If your count is off, an update was added wrong.
6. **Treating $p = 0$ as a mistake.** It is a tie: the line is exactly halfway, and the rule takes the upper pixel.
7. **Spelling:** it is *Bresenham* (not "Bresendham").

## Check your understanding
<!-- bite: b43441a7-c391-4fae-b528-02a2e3f52f0e -->

Try each one before you open the answer.

1. <!-- q: mcq id="8a75268f" -->
   During Bresenham, the decision parameter is exactly p = 0. What happens?

   - [x] Take the step (p = 0 counts as p ≥ 0)
   - [ ] Stay on the same row or column
   - [ ] Plot both candidate pixels

   <details><summary>Answer</summary>

   Take the step. Using p > 0 instead of p ≥ 0 is a common mistake.

   </details>

2. <!-- q: open id="f9d71681" -->
   DDA and Bresenham are both O(n). In what sense is Bresenham "more efficient", then? And why is it safe to multiply d_lower − d_upper by dx?

   <details><summary>Answer</summary>

   Constant factors: integer adds and a sign test per pixel versus float adds and rounding, and no accumulated error. Multiplying by dx is safe because dx > 0, so the sign doesn't change, and the sign is all the decision uses. It also clears the fraction m = dy/dx, leaving integers.

   </details>

3. <!-- q: gap id="96801fda" answers="-2|−2;0;1" -->
   Fill in the gaps. Bresenham from (0, 0) to (8, 3): p₀ = ___. The pixel plotted at x = 1 has y = ___, and the pixel at x = 2 has y = ___.

   <details><summary>Answer</summary>

   Subtract the $x$ values: $dx = 8 - 0 = 8$. Subtract the $y$ values: $dy = 3 - 0 = 3$. Multiply: $2dy = 2(3) = 6$. Subtract: $p_0 = 6 - 8 = -2$. $p < 0$, so $y$ stays: $(1, 0)$. The stay update adds $2dy = 6$ (already multiplied above): add, $p = -2 + 6 = 4$. $p \ge 0$, so $y$ goes up: $(2, 1)$.

   </details>

4. <!-- q: exact id="1e38c073" answer="9" accept="nine" -->
   How many pixels does Bresenham light for (0, 0) to (8, 3)?

   <details><summary>Answer</summary>

   9. The line is shallow, so it steps x: dx + 1 = 9 pixels, one per column.

   </details>

5. <!-- q: grid id="691f200e" cols="10" rows="5" answer="0,0 1,0 2,1 3,1 4,2 5,2 6,2 7,3 8,3" given="0,0" line="0,0 8,3" axes="true" -->
   Light every pixel Bresenham chooses for the line from (0, 0) to (8, 3). The start pixel is given.

   <details><summary>Answer</summary>

   (0,0) (1,0) (2,1) (3,1) (4,2) (5,2) (6,2) (7,3) (8,3). Work it out: $dx = 8$, $dy = 3$. Multiply: $2dy = 2(3) = 6$. Subtract: $p$ starts at $6 - 8 = -2$. Stay update ($p < 0$, $y$ stays): add $2dy = 6$. Go-up update ($p \ge 0$): multiply, $2dx = 2(8) = 16$; subtract, $6 - 16 = -10$; add $-10$. One pixel per column, 9 in all.

   </details>

6. <!-- q: exact id="3c71e9a4" answer="-3" accept="−3" -->
   A line runs from (4, 1) to (11, 3). What is Bresenham's start value p₀?

   <details><summary>Answer</summary>

   −3. Subtract the $x$ values: $dx = 11 - 4 = 7$. Subtract the $y$ values: $dy = 3 - 1 = 2$. Multiply: $2dy = 2(2) = 4$. Subtract: $p_0 = 4 - 7 = -3$. Negative, so the first step stays level: $(5, 1)$.

   </details>

7. <!-- q: gap id="b80d2f57" answers="5;12;-2|−2" -->
   Fill in the gaps for the line from (0, 0) to (7, 6). p₀ = ___. When p < 0, add ___. When p ≥ 0, add ___.

   <details><summary>Answer</summary>

   Subtract the $x$ values: $dx = 7 - 0 = 7$. Subtract the $y$ values: $dy = 6 - 0 = 6$. Multiply: $2dy = 2(6) = 12$. Subtract: $p_0 = 12 - 7 = 5$. Stay: add $2dy = 12$ (already multiplied above). Up: multiply, $2dx = 2(7) = 14$; subtract, $2dy - 2dx = 12 - 14 = -2$; add $-2$.

   </details>

8. <!-- q: exact id="e4a6150d" answer="2" accept="two" -->
   Bresenham draws the line from (2, 1) to (8, 4). What is the y of the pixel it plots at x = 3?

   <details><summary>Answer</summary>

   2. Subtract the $x$ values: $dx = 8 - 2 = 6$. Subtract the $y$ values: $dy = 4 - 1 = 3$. Multiply: $2dy = 2(3) = 6$. Subtract: $p_0 = 6 - 6 = 0$. That is a tie. Check the tie: divide, $m = 3/6 = 0.5$; from the start, $x = 3$ is $3 - 2 = 1$ further; multiply, $1 \times 0.5 = 0.5$; add, the true line is at $y = 1 + 0.5 = 1.5$, exactly halfway. And $p \ge 0$ takes the upper pixel: $(3, 2)$.

   </details>

9. <!-- q: grid id="7d09b3f6" cols="7" rows="4" answer="0,0 1,0 2,1 3,1 4,2 5,2" given="0,0" line="0,0 5,2" axes="true" -->
   Light every pixel Bresenham chooses for the line from (0, 0) to (5, 2). The start pixel is given.

   <details><summary>Answer</summary>

   (0,0) (1,0) (2,1) (3,1) (4,2) (5,2). Subtract the $x$ values: $dx = 5 - 0 = 5$. Subtract the $y$ values: $dy = 2 - 0 = 2$. Multiply: $2dy = 2(2) = 4$. Subtract: $p_0 = 4 - 5 = -1$. Stay update: add $2dy = 4$. Go-up update: multiply, $2dx = 2(5) = 10$; subtract, $4 - 10 = -6$; add $-6$. So $p$ runs $-1, 3, -3, 1, -5$. $y$ goes up $dy = 2$ times. $y$ stays $dx - dy$ times: subtract, $5 - 2 = 3$ times.

   </details>

10. <!-- q: gap id="52fe8c1a" answers="3;5" -->
    Halfway through a gentle line with dx = 9 and dy = 4, Bresenham has just plotted (5, 3) and pₖ = −3. Fill in the gaps. The next pixel is (6, ___), and the next p is ___.

    <details><summary>Answer</summary>

    $p_k = -3$ is negative, so $y$ stays: $(6, 3)$. The stay update adds $2dy$. Multiply: $2dy = 2(4) = 8$. Add: next $p = -3 + 8 = 5$.

    </details>

## Practice: independent task
<!-- bite: 3df74494-a2db-42f0-9a1f-7bd8015cbbc1 -->

**Trace $(0, 0)$ to $(10, 4)$ by hand.** Write the table with $p_k$, the decision and the pixel, then plot the pixels and draw the true line over them. **Done when** you have 11 pixels ending at $(10, 4)$, your $p$ values start $-2, 6, -6$, and no pixel is more than half a pixel from the line.

## Before moving on
<!-- bite: 89f8bb7e-c698-4165-b93c-2defbed66f20 -->

You can derive $p_k$, its update and $p_0$ for a gentle slope, and trace a table that matches DDA's pixels with no fractions at all. **Next:** [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing and Antialiasing 4: Bresenham for Steep Slopes and Every Direction]]. Everything here assumed $dx > dy$; a steep line breaks that, and the steep derivation is the 15-mark exam question.

## Related
<!-- bite: 9c4a68ce-9317-4a91-9737-94cce3ea0a93 -->

- [[computer-graphics/04-line-drawing-and-antialiasing-2|Line Drawing and Antialiasing 2]] — the DDA problems this fixes
- [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing and Antialiasing 4]] — steep slopes and every direction
- [[computer-graphics/41-ssg-511-formula-sheet|Formula sheet]]
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: b18c21e0-bd9d-4324-8fb8-a77f2952ea38 -->

**Level:** Intermediate. **Covers:** Why Bresenham beats DDA; the two distances, decision parameter, update and start value for $0 < m < 1$, derived in full as fifteen plain, one-action-at-a-time steps, every line of algebra written out and checked with numbers; five worked tables, each drawn on the grid (a typical line, a second shallow line, a tie at $p = 0$, a very flat line, a nearly diagonal line).

Part 3 of 6 on line drawing and antialiasing, in Part 1 of the course. **Line drawing is the most-examined topic in SSG 511.**

**Checked:** every line of the derivation (the difference, $p_k$ with its constant $c$, the update and $p_0$) is checked with exact fractions against the true distances on 400 random gentle lines and the lesson's two, by `scripts/diagrams/cg_bresenham_derivation.py`, which also draws the update and start-point pictures. The tables for worked examples 3–5 are asserted, step by step, before their pictures are drawn by `scripts/diagrams/cg_more_examples.py`.
