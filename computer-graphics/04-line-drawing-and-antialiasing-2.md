---
id: 3fa15e8f-2aea-4532-89b2-14ad3c3394c6
---


# Line Drawing and Antialiasing 2: Where DDA Goes Wrong

DDA draws short lines perfectly, but it drifts off long ones and spends floating-point work on every pixel.

## Before you start
<!-- bite: 77f0aa99-7158-4649-ad7f-1c2708154253 -->

You can build a DDA table by hand for a line like $(1, 1)$ to $(8, 5)$ ([[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing and Antialiasing 1]]), and you know that $4/7$ written as a decimal never ends.

**After this lesson you will be able to:**
1. Explain cumulative rounding error, and work out how far DDA drifts, and in which direction, for gentle, falling and steep lines.
2. Work out how many decimals an increment needs to stay under half a pixel.
3. Say why the drift only shows on big screens, with the measured numbers.
4. Explain why DDA is computationally expensive, and why the cost is time, not memory.

## What this part is about
<!-- bite: eebf7f80-f282-45a5-b0f6-98ed6d3ff274 -->

In part 1, DDA drew the line from $(1, 1)$ to $(8, 5)$ and every pixel came out right. This part shows the two disadvantages that a short line hides:

1. **Cumulative rounding error**: on a long line, DDA slowly slides off the true line.
2. **Computationally expensive**: every pixel costs floating-point additions and roundings.

Both come from the same place, the fraction in $y_{inc}$, and that is what Bresenham (part 3) gets rid of.

## Think of it like this
<!-- bite: 7a380eaa-f7e4-4ac8-8bba-d40b21ae1303 -->

You walk 3,836 steps along a road, and each step should be 57.14 cm long. But your ruler only marks whole centimetres, so you measure every step as 57 cm. One step short by 0.14 cm doesn't matter. But you never correct it, so after 3,836 steps you are more than 5 metres short of where you should be.

**Where the analogy stops working.** A walker can look up and see the finish line. DDA never looks back at the true line; it only ever adds the same slightly-wrong increment, so nothing pulls it back.

## Terms used in this part
<!-- bite: 7b4b167e-3630-4d17-b61f-b1ce4dda869e -->

1. **Cumulative rounding error**: This is a small error made at every step that is never removed, so it keeps adding up the longer the line gets.
2. **Floating point**: This is the way a computer stores numbers with a fractional part, like 0.571428. It keeps only a fixed number of binary digits, so most fractions are stored slightly wrong.
3. **32-bit and 64-bit float**: These are the two common sizes of floating-point number. A 64-bit float keeps about twice as many digits as a 32-bit one, so it is far more exact. GPUs mostly use 32-bit.
4. **Fixed point**: This is a cheaper way to store fractions, used in simple hardware: a whole number with a set number of binary digits after the point, such as 8.

## Disadvantage 1: cumulative rounding error
<!-- bite: 35350e14-3d1a-475e-8406-6a7efa02cbd5 -->

Remember the line from part 1, $(1, 1)$ to $(8, 5)$, with $y_{inc} = 4/7$? We wrote $4/7 = 0.57$, but $4/7$ is really $0.571428\ldots$, and the digits never end. Any computer has to cut it off somewhere, just like we did. So every step adds a tiny error, and **nothing ever removes it**. After 1 step $y$ is wrong by a tiny bit, after 2 steps by twice that, after 100 steps by a hundred times that. That is cumulative rounding error.

## How fast the error grows
<!-- bite: fd321020-3936-4451-986f-91b29233a80b -->

With our 2-decimal $0.57$, each step is short by $4/7 - 0.57 \approx 0.0014$ of a pixel:

1. After our 7 steps: $7 \times 0.0014 = 0.01$ of a pixel. Nobody can see that.
2. After 350 steps: half a pixel. Now the error alone can push a pixel into the wrong row.
3. Across an HD screen (1,920 pixels wide): 2.74 pixels.
4. Across a 4K screen (about 3,840 wide): 5.48 pixels.

So for smaller displays you may not see it, but for bigger screens it becomes a problem. Here are the true line and the DDA line drawn together. From far out they look like one line. Zoom in, and the **gap between them is the error**:

![The true line with slope 4/7 in red and the DDA line with slope 0.57 in orange, drawn together across 4,000 steps. From far out they look like one line. Three zooms, where 1 square is 1 pixel, show the gap between them: 0.01 pixel after our 7 steps (too small to see), 2.74 pixels at HD width (1,920 steps) and 5.48 pixels at 4K width (3,836 steps).](images/dda-two-lines-gap.svg)

## Plotting just the gap
<!-- bite: d8aa562d-15ba-4da1-857a-d0277b4d24ed -->

Now forget the two lines and plot only the gap between them. Step by step, the gap grows by the same 0.0014 pixel, so it makes a straight line. That red line is the **error**, not a line on the screen:

![A graph of DDA's error against the number of steps when 4/7 is kept as 0.57. The error grows in a straight line: 0.01 pixel after our 7 steps, half a pixel after 350, 2.74 pixels across an HD screen and 5.48 pixels across a 4K screen.](images/dda-drift-chart.svg)

## Seeing the drift on a 4K screen
<!-- bite: 3b580c7f-beac-4ebb-8d87-69f6e9397b98 -->

Now take our same line, slope $4/7$, but make it 548 times longer: from $(1, 1)$ to $(3837, 2193)$. That's about the width of a 4K screen. This picture zooms in on the last 12 columns.

Blue is the line drawn correctly (with Bresenham, which you'll meet in part 3). Orange is DDA with $y_{inc}$ kept as 0.57. The true end is $(3837, 2193)$, but DDA ends at $(3837, 2188)$: **5 rows too low**, and it has been sliding away from the line the whole way.

![The last 12 columns of the line (1,1) to (3837,2193). Blue pixels sit on the red true line and end exactly on (3837, 2193). Orange DDA pixels with the increment kept as 0.57 run 5 rows lower and end at (3837, 2188).](images/dda-drift-4k-end.svg)

## Working out the drift: four steps
<!-- bite: 64ec5c53-23ef-4f6d-953a-407feed36a18 -->

Every drift question is worked the same way:

1. Write the **exact** increment as a fraction, like $4/7$.
2. Write the **stored** increment, the one cut to a few decimals, like $0.57$.
3. **Error per step** $=$ stored $-$ exact. The sign tells you the direction. If it's negative, the line falls behind and ends too low (or too far left). If it's positive, the line runs ahead and ends too high (or too far right).
4. **Total drift** $=$ error per step $\times$ number of steps. For "when does it reach half a pixel?", work out $0.5 \div$ (error per step).

For our line: $0.57 - 4/7 = -1/700$ per step. Times 3,836 steps gives $-5.48$, so the line ends about 5 rows too low. The next four examples use the same four steps on different cases.

**Which way is "too high"?** This lesson draws $y$ going **up**, like a maths graph, so a positive $y$ drift means the line ends above the true end. Many screens put $(0, 0)$ at the **top-left** with $y$ counting **down** (see [[computer-graphics/02-graphics-systems-and-display-hardware|lesson 02]]). There the same $+2$ means 2 rows further down the screen. The number doesn't change, only which way it points. So read the sign as "past the true end in the $+y$ direction", then check which way $+y$ points on your screen.

## Drift example 2: rounded up, (0, 0) to (600, 400)
<!-- bite: 988640d5-fbf4-44ea-abb5-b30deecf40fa -->

This time the increment is rounded **up**.

1. $\Delta x = 600$ and $\Delta y = 400$, so steps $= 600$. The exact $y_{inc} = 400/600 = 2/3 = 0.6666\ldots$
2. To 2 decimals it is stored as $0.67$.
3. Error per step $= 0.67 - 2/3 = 201/300 - 200/300 = +1/300$ of a pixel. It's positive, so the line climbs too fast.
4. After 600 steps: $600 \times 1/300 = 2$ pixels. DDA ends at $(600, 402)$, **2 rows too high**.

Half a pixel comes after $0.5 \div 1/300 = 150$ steps. From there on, pixels start landing in the row above where they belong.

## Seeing example 2
<!-- bite: 60650ec6-7e5b-4945-94a0-9227a3ffbfd8 -->

Orange starts one row above blue and ends two rows above it. The rounding went up, so the drift goes up.

![The last 12 steps of the line (0,0) to (600,400). Blue pixels follow the red true line and end on (600, 400). Orange DDA pixels with the increment kept as 0.67 sit above them and end at (600, 402), 2 rows too high. A dark orange line shows the line DDA really follows, and a dotted line between the two ends is labelled error Δy = 2.](images/dda-drift-0-0-to-600-400.svg)

## Drift example 3: a falling line, (0, 1000) to (900, 500)
<!-- bite: da643efe-5e05-4d4d-8c67-a4b851fb0002 -->

1. $\Delta x = 900$ and $\Delta y = 500 - 1000 = -500$, so steps $= 900$. The exact $y_{inc} = -500/900 = -5/9 = -0.5555\ldots$
2. To 2 decimals it is stored as $-0.56$.
3. Error per step $= -0.56 - (-5/9) = -0.56 + 5/9 = -504/900 + 500/900 = -1/225$. It's negative, so every step goes down a little too far.
4. After 900 steps: $900 \times (-1/225) = -4$. DDA ends at $(900, 496)$, **4 rows too low**.

Half a pixel comes after $0.5 \div 1/225 = 112.5$ steps, so from step 113. **Keep the minus signs.** Dropping one is the easiest way to get the direction wrong.

## Seeing example 3
<!-- bite: c22390d9-544e-4fed-823d-b1b8798c477e -->

The line falls from left to right, and orange falls faster than blue. By the last column it is 4 rows under the true end.

![The last 12 steps of the falling line (0,1000) to (900,500). Blue pixels follow the red true line and end on (900, 500). Orange DDA pixels with the increment kept as minus 0.56 sit below them and end at (900, 496), 4 rows too low. A dark orange line shows the line DDA really follows, and a dotted line between the two ends is labelled error Δy = −4.](images/dda-drift-0-1000-to-900-500.svg)

## Drift example 4: a steep line, (0, 0) to (1500, 3500)
<!-- bite: ceb85c9d-38af-4e12-b8ee-c3bd6d3decfd -->

On a steep line, $y$ goes up by exactly 1 each step, so the error is in $x$. The line slides **sideways**.

1. $\Delta x = 1500$ and $\Delta y = 3500$, so steps $= 3500$. The exact $x_{inc} = 1500/3500 = 3/7 = 0.428571\ldots$
2. To 2 decimals it is stored as $0.43$.
3. Error per step $= 0.43 - 3/7 = 301/700 - 300/700 = +1/700$. It's positive, so $x$ runs ahead.
4. After 3,500 steps: $3500 \times 1/700 = 5$. DDA ends at $(1505, 3500)$, **5 columns too far right**.

A line this long fits on an 8K screen (7680 × 4320).

## Seeing example 4
<!-- bite: 7ad90b15-3a44-4e20-98fd-510a809e657c -->

Here the picture runs up the screen. Blue hugs the red line, and orange leans further right with every row.

![The last 12 steps of the steep line (0,0) to (1500,3500). Blue pixels follow the red true line and end on (1500, 3500). Orange DDA pixels with the x increment kept as 0.43 sit to the right and end at (1505, 3500), 5 columns too far right. A dark orange line shows the line DDA really follows, and a dotted line between the two ends is labelled error Δx = 5.](images/dda-drift-0-0-to-1500-3500.svg)

## Drift example 5: how many decimals are enough?
<!-- bite: d48df524-dc14-4c15-8cb7-22f1b2e36522 -->

An exam can turn the question around: "How many decimals must DDA keep for $y_{inc} = 4/7$ so that a line across an HD screen (1,920 steps) is never off by half a pixel or more?" Try each one in turn:

1. **2 decimals**, $0.57$: error per step $4/7 - 0.57 = 1/700$, so $1920 \times 1/700 \approx 2.74$. Too big.
2. **3 decimals**, $0.571$: $4/7 - 0.571 = 4000/7000 - 3997/7000 = 3/7000$, so $1920 \times 3/7000 \approx 0.82$. Still over half.
3. **4 decimals**, $0.5714$: $4/7 - 0.5714 = 40000/70000 - 39998/70000 = 1/35000$, so $1920 \times 1/35000 \approx 0.05$. Under half.

So the answer is **4 decimals**. Each extra decimal cuts the error by about 10 times, but it never makes it zero. Only Bresenham gets it to zero.

## Seeing example 5
<!-- bite: 6fc29a27-3e09-411d-98ba-0a1761ba4aa4 -->

Each extra decimal shrinks the bar, but only the last one gets below the half-pixel line.

![A bar chart of the error after 1,920 steps with y increment 4/7: 2.74 pixels kept as 0.57, 0.82 kept as 0.571, 0.05 kept as 0.5714. Only the 4-decimal bar is below the half-pixel line.](images/dda-decimals-needed.svg)

## How much real computers drift
<!-- bite: eda379f5-ca70-4902-a8e7-1b9b579fe387 -->

A real computer keeps more digits than our 2 decimals, in binary, so it drifts less. But it still cuts $4/7$ off somewhere. Here is what happens when DDA draws a line from one corner of the screen to the other, measured by running it. "Off at the end" is how many rows short the last pixel lands.

| Screen | 2 decimals (by hand) | 8 binary digits (cheap hardware) | 32-bit float | 64-bit float |
|---|---|---|---|---|
| 640 × 480 | 0 off at the end (160 pixels wrong on the way) | 2 off | 0 off (2 pixels wrong on the way) | 0 off |
| 1920 × 1080 (HD) | 4 off | 7 off | 0 off (6 pixels wrong) | 0 off |
| 3840 × 2160 (4K) | 9 off | 15 off | 0 off (45 pixels wrong) | 0 off |
| 7680 × 4320 (8K) | 19 off | 30 off | 0 off (1,032 pixels wrong) | 0 off |

The fewer digits, the worse it gets, and the longer the line, the worse it gets. A modern PC using 64-bit floats is fine, but small chips, old graphics hardware and GPUs (which mostly use 32-bit floats) are not. Bresenham, in part 3, has no error at all on any of these.

## Disadvantage 2: computationally expensive
<!-- bite: 3422af61-6651-43d5-a3b0-fdf64419de6a -->

For every pixel, DDA has to do floating-point work: add $x_{inc}$ to $x$, add $y_{inc}$ to $y$, then round both. Floating-point additions and roundings are slower than whole-number additions, and on chips with no floating-point hardware they are much slower. A line is drawn millions of times per picture, so that cost adds up.

It isn't a memory problem: DDA only keeps four numbers ($x$, $y$, $x_{inc}$, $y_{inc}$), not a table of all the pixels. The cost is time, spent on every single pixel.

**Good and bad, in one place:**

| | DDA |
|---|---|
| Good | Simple. Works for every slope. Only additions per pixel, no multiplication. |
| Bad | Floating point and a rounding at every step (slow). Rounding error adds up, so long lines drift off the true line. |

Both problems come from the same place: the fraction $0.57\ldots$. And this is why we need Bresenham. It makes the same choices using only whole numbers, so there is no fraction to cut off, nothing to round, and nothing to pile up.

## Common pitfalls
<!-- bite: 383984f5-07df-4597-a740-4a1bd6f29882 -->

1. **Thinking the error is too small to matter.** It is small per step, but it never goes away, so it grows with the length of the line.
2. **Blaming memory.** DDA keeps only four numbers. Its cost is the floating-point work on every pixel.
3. **Testing only short lines.** A 7-pixel line can't show the drift. Test a line thousands of pixels long.
4. **Assuming the drift always goes down.** It goes whichever way the rounding went. If the stored increment is bigger than the exact one (like $0.67$ for $2/3$), the line runs ahead; if it is smaller, it falls behind. Work out stored $-$ exact, keep the sign, and on a falling line keep the minus sign on the increment too.

## Check your understanding
<!-- bite: 20d77540-24c5-4d8e-9f6b-957f8901c20e -->

Try each one before you open the answer.

1. <!-- q: open id="e2a9d714" -->
   DDA draws a 7-pixel line perfectly, but the same slope drawn across a 4K screen ends several pixels off. Explain why.

   <details><summary>Answer</summary>

   The increment (like 4/7 = 0.571428…) can't be stored exactly, so it is cut off, and each step adds a tiny error. Nothing removes that error, so it adds up with every step: cumulative rounding error. Over 7 steps it is a hundredth of a pixel; over thousands of steps it becomes whole pixels.

   </details>

2. <!-- q: exact id="be3db928" answer="150" -->
   A DDA stores the y increment 1/3 as 0.33. How many steps until its error reaches half a pixel?

   <details><summary>Answer</summary>

   150. Each step is short by 1/3 − 0.33 = 0.00333… of a pixel. Half a pixel takes 0.5 ÷ 0.00333… = 150 steps.

   </details>

3. <!-- q: gap id="843acd71" answers="1;3836|3,836" -->
   Fill in the gaps. Keeping 4/7 as 0.57, DDA is short by about 0.0014 pixel per step. After 700 steps the error is ___ pixel, and the longest line it will draw across a 4K screen has about ___ steps.

   <details><summary>Answer</summary>

   1 pixel, because 700 × (4/7 − 0.57) = 700 × 1/700 = 1. A line across a 4K screen with slope 4/7 from (1, 1) to (3837, 2193) has Δx = 3836, so 3836 steps.

   </details>

4. <!-- q: mcq id="d408698a" -->
   Why is DDA called computationally expensive?

   - [ ] It stores every pixel of the line in memory before drawing
   - [x] Every pixel needs floating-point additions and a rounding
   - [ ] It multiplies m by x for every pixel

   <details><summary>Answer</summary>

   Floating-point work on every pixel. DDA keeps only x, y and the two increments, and it adds rather than multiplies. The cost is that the additions are floating point and both values must be rounded, which is slower than whole-number work, especially on chips without floating-point hardware.

   </details>

5. <!-- q: mcq id="25391182" -->
   DDA draws a line from corner to corner of a 3840 × 2160 screen. Which way of storing the increment lands the last pixel furthest from the true end?

   - [x] 8 binary digits of fixed point
   - [ ] 32-bit floating point
   - [ ] 64-bit floating point

   <details><summary>Answer</summary>

   8 binary digits: it lands 15 rows short. A 32-bit float gets the end right but lights 45 pixels in the wrong row on the way; a 64-bit float gets every pixel right. Fewer digits means a bigger error per step.

   </details>

6. <!-- q: exact id="a1d7615d" answer="225" -->
   A DDA stores the y increment 2/9 as 0.22. How many steps until its error reaches half a pixel?

   <details><summary>Answer</summary>

   225. The error per step is 0.22 − 2/9 = 198/900 − 200/900 = −2/900 = −1/450 of a pixel. Half a pixel takes 0.5 ÷ 1/450 = 225 steps.

   </details>

7. <!-- q: gap id="233ad8d7" answers="4;996" -->
   Fill in the gaps. DDA draws (0, 0) to (1200, 1000), so steps = 1200 and the exact y increment is 5/6. It stores 5/6 as 0.83. After 1,200 steps the line is ___ rows too low, so the last pixel is (1200, ___).

   <details><summary>Answer</summary>

   4 and 996. The error per step is 0.83 − 5/6 = 498/600 − 500/600 = −1/300. Times 1200 steps gives −4, so the line ends at 1000 − 4 = 996.

   </details>

8. <!-- q: mcq id="5827ea90" -->
   DDA draws the falling line (0, 900) to (1500, 400). Steps = 1500 and the exact y increment is −500/1500 = −1/3, stored as −0.33. Where does the last pixel land?

   - [ ] (1500, 395), 5 rows too low
   - [x] (1500, 405), 5 rows too high
   - [ ] (1500, 400), exactly on the end
   - [ ] (1500, 410), 10 rows too high

   <details><summary>Answer</summary>

   (1500, 405). The error per step is −0.33 − (−1/3) = −0.33 + 1/3 = +1/300. The stored step goes down by less than it should, so the line falls too slowly. After 1500 steps that is 1500 × 1/300 = +5, so it ends at 400 + 5 = 405.

   </details>

9. <!-- q: exact id="2ff6627a" answer="510" -->
   DDA draws the steep line (0, 0) to (500, 3000). Steps = 3000, y goes up by exactly 1 each step, and the exact x increment 500/3000 = 1/6 is stored as 0.17. What is the x of the last pixel DDA lights?

   <details><summary>Answer</summary>

   510. The error per step is 0.17 − 1/6 = 102/600 − 100/600 = +1/300, so x runs ahead. After 3000 steps that is 3000 × 1/300 = 10 columns, so the last pixel is (510, 3000) instead of (500, 3000).

   </details>

10. <!-- q: mcq id="31507cd8" -->
    A DDA uses the y increment 2/3 to draw a line 1,920 steps long. What is the fewest decimals it can keep so that the error at the end is under half a pixel?

    - [ ] 2 decimals (0.67)
    - [ ] 3 decimals (0.667)
    - [x] 4 decimals (0.6667)
    - [ ] No number of decimals is enough

    <details><summary>Answer</summary>

    4 decimals. With 0.67 the error per step is 1/300, so 1920 × 1/300 = 6.4 pixels. With 0.667 it is 1/3000, so 0.64 pixels, still over half. With 0.6667 it is 1/30000, so 0.064 pixels, which is under half.

    </details>

11. <!-- q: mcq id="7c3e95b1" -->
    A screen puts (0, 0) at the top-left, with y counting down. DDA draws (0, 0) to (900, 600). Steps = 900 and the exact y increment 600/900 = 2/3 is stored as 0.67. Where does the last pixel appear on the screen, compared with the true end (900, 600)?

    - [ ] 3 rows higher on the screen
    - [x] 3 rows lower on the screen
    - [ ] 6 rows lower on the screen
    - [ ] Exactly on the true end

    <details><summary>Answer</summary>

    3 rows lower. The error per step is 0.67 − 2/3 = +1/300, and 900 × 1/300 = +3, so the last pixel is (900, 603). On this screen y counts down, so +3 in y is 3 rows further down the screen, not up.

    </details>

## Practice: independent task
<!-- bite: 2587dfff-6f0d-44d3-9352-aacef99ba64b -->

**See the drift yourself.** In your DDA program from part 1, change one line so `yinc = round(dy / steps, 2)`, then draw $(1, 1)$ to $(3837, 2193)$. **Done when** the last pixel printed is $(3837, 2188)$, five rows below the true end, and the unchanged program prints $(3837, 2193)$.

## Before moving on
<!-- bite: e7117a8c-4ea7-4f94-ac1e-314c96521dbe -->

You can explain cumulative rounding error, work out the drift after any number of steps, and say why DDA is slow. **Next:** [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing and Antialiasing 3: Bresenham for Gentle Slopes]]. It makes the same pixel choices with whole numbers only, so there's no fraction to cut off and nothing to drift.

## Related
<!-- bite: a248f2d6-2a45-4141-b9a8-b7158a0b9d24 -->

- [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing and Antialiasing 1]] — the DDA algorithm itself
- [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing and Antialiasing 3]] — Bresenham, the fix for both disadvantages
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: a2e0ffa8-c18f-472c-b13c-a4ec7ec0962f -->

**Level:** Beginner to intermediate. **Covers:** DDA's two disadvantages: cumulative rounding error, worked by hand in five examples (rounded down, rounded up, falling, steep, and how many decimals are enough) and measured on real screen sizes, and the cost of floating-point work on every pixel.

Part 2 of 6 on line drawing and antialiasing, in Part 1 of the course. The drift numbers come from running DDA in `scripts/diagrams/computer_graphics.py` and, for drift examples 2–5, `scripts/diagrams/cg_more_examples.py`; both assert every number before drawing.
