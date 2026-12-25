---
id: 8415d4f1-2b47-4f6b-b53c-63c7fb9f2231
kind: checkpoint
minutes: 60
---

# SSG 511 Checkpoint 1: Screens and Lines

A 1-hour test on [[computer-graphics/01-introduction-to-computer-graphics|lesson 01]] to [[computer-graphics/08-line-drawing-and-antialiasing-6|lesson 08]]: what computer graphics is, display hardware, and line drawing from DDA through Bresenham to antialiasing. Take it when you've finished [[computer-graphics/08-line-drawing-and-antialiasing-6|lesson 08]], before circles and polygon filling.

**Instructions:** answer **all 19 questions**. The paper is out of 52 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen, a calculator and graph paper ready. The short questions and the pixel grids are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: mcq id="17d215a5" marks="2" -->

A surveyor types `plot boundary 12 40 55 80` into a program, waits, and gets a printed map. Next week she uses a program where she drags the boundary corners on screen with her mouse and the map changes as she drags. What's the difference between the two? (2 marks)

- [ ] The first is interactive computing, the second is command-based.
- [x] The first is command-based computing, the second is interactive.
- [ ] Both are interactive, because both draw a map.
- [ ] Both are command-based, because both run on a computer.

<details><summary>Solution</summary>

**The first is command-based, the second is interactive.** In command-based computing you give an order and wait for the result. In interactive computing you and the computer work in a loop: you act, it shows the result straight away, and you act again. Graphics belongs on the interactive side, which is why it cares so much about speed.

**Revise:** [[computer-graphics/01-introduction-to-computer-graphics|Introduction to Computer Graphics]].

</details>

## Question 2
<!-- q: gap id="1444b779" marks="3" answers="comprehend;conceive;communicate" -->

A town planner uses graphics to solve a traffic problem. She studies a map of the jams to understand the problem, sketches three possible new roads on it, and then shows the best one to the council. Name the three steps of visual problem solving, in order. (3 marks)

First she ___ the problem, then she ___ a solution, then she ___ it.

<details><summary>Solution</summary>

**Comprehend, conceive, communicate.** Understanding the problem from the map is comprehending; sketching the possible roads is conceiving; showing the best one to the council is communicating.

**Revise:** [[computer-graphics/01-introduction-to-computer-graphics|Introduction to Computer Graphics]] (visual problem solving).

</details>

## Question 3
<!-- q: mcq id="d7bd0458" marks="2" -->

An old oscilloscope draws a picture by moving its electron beam straight along each line of the drawing, in any order, and never touches the parts of the screen where nothing is drawn. What kind of display is it? (2 marks)

- [ ] Raster scan
- [x] Random scan (vector scan)
- [ ] Interlaced raster scan
- [ ] A frame-buffer display

<details><summary>Solution</summary>

**Random scan (vector scan).** It draws the lines themselves, in any order. A raster-scan display sweeps every row of the screen, top to bottom, whether or not anything is drawn there, and reads each pixel from the frame buffer.

**Revise:** [[computer-graphics/02-graphics-systems-and-display-hardware|Graphics Systems and Display Hardware]].

</details>

## Question 4
<!-- q: exact id="3ecbdcc3" marks="2" answer="2764800" accept="2,764,800" -->

A screen is $1280 \times 720$ pixels, and each pixel is stored in 24 bits. How many **bytes** does the frame buffer need? (2 marks)

<details><summary>Solution</summary>

$1280 \times 720 = 921{,}600$ pixels. Each needs $24 \div 8 = 3$ bytes, so the frame buffer is $921{,}600 \times 3 = 2{,}764{,}800$ bytes (about 2.6 MiB).

**Revise:** [[computer-graphics/02-graphics-systems-and-display-hardware|Graphics Systems and Display Hardware]].

</details>

## Question 5
<!-- q: exact id="01c8255a" marks="1" answer="1024" -->

A frame buffer stores 10 bits for every pixel. How many different colours can one pixel show? (1 mark)

<details><summary>Solution</summary>

$2^{10} = 1024$. Each extra bit doubles the number of colours.

**Revise:** [[computer-graphics/02-graphics-systems-and-display-hardware|Graphics Systems and Display Hardware]].

</details>

## Question 6
<!-- q: exact id="a9aa48e9" marks="2" answer="3" -->

A monitor refreshes at 120 Hz. A game on it draws 40 new frames per second, steadily. How many times does the monitor show each game frame before the next one is ready? (2 marks)

<details><summary>Solution</summary>

$120 \div 40 = 3$. The refresh rate is how often the screen redraws from the frame buffer; the frame rate is how often the program puts a new picture there. They are different numbers, and here each picture is redrawn 3 times.

**Revise:** [[computer-graphics/02-graphics-systems-and-display-hardware|Graphics Systems and Display Hardware]] (refresh rate is not frame rate).

</details>

## Question 7
<!-- q: mcq id="9ba33337" marks="2" -->

In a video player, the top half of the screen sometimes shows one frame and the bottom half the next, with a visible line where they meet. Which technique stops this? (2 marks)

- [ ] Interlaced scanning
- [ ] A higher resolution
- [x] Double buffering, swapping buffers only between refreshes
- [ ] Storing the picture as vector graphics

<details><summary>Solution</summary>

**Double buffering.** The program draws the next frame into a hidden back buffer while the screen reads the front buffer. The two are swapped only when the screen has finished a refresh, so a refresh never shows half of one frame and half of the next (tearing).

**Revise:** [[computer-graphics/02-graphics-systems-and-display-hardware|Graphics Systems and Display Hardware]] (double buffering and tearing).

</details>

## Question 8
<!-- q: mcq id="2ce765c6" marks="2" -->

A company logo must look sharp on a business card and on a 10-metre billboard. Which format suits it, and why? (2 marks)

- [ ] A bitmap, because it stores every pixel exactly.
- [x] Vector graphics, because shapes are stored as maths and redrawn sharply at any size.
- [ ] A bitmap at a low resolution, because it's a smaller file.
- [ ] Either, because both scale the same way.

<details><summary>Solution</summary>

**Vector graphics.** A vector image stores the shapes (lines, curves, fills), so it's redrawn sharply at any size. A bitmap stores a fixed grid of pixels, and blowing it up makes the pixels show as blocks.

**Revise:** [[computer-graphics/02-graphics-systems-and-display-hardware|Graphics Systems and Display Hardware]] (bitmap and vector graphics).

</details>

## Question 9
<!-- q: gap id="d6ef95f1" marks="3" answers="2;8;0.5|1/2" -->

DDA is used to draw a line from $(2,3)$ to $(6,11)$. Fill in the slope, the number of steps, and the amount $x$ goes up at each step. (3 marks)

The slope is ___. DDA takes ___ steps, and at each step $x$ goes up by ___.

<details><summary>Solution</summary>

$dx = 4$, $dy = 8$, so $m = 8/4 = 2$. The line is steep, so DDA steps along $y$, the longer direction: $\text{steps} = \max(4, 8) = 8$. Each step, $y$ goes up by $8/8 = 1$ and $x$ by $4/8 = 0.5$.

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing 1: Slopes and the DDA Algorithm]].

</details>

## Question 10
<!-- q: grid id="ce1f73c2" marks="4" cols="8" rows="4" axes="true" line="0,0 7,3" answer="0,0 1,0 2,1 3,1 4,2 5,2 6,3 7,3" given="0,0 7,3" -->

Use DDA to draw the line from $(0,0)$ to $(7,3)$, rounding each $y$ to the nearest whole number (halves go up). Light every pixel it draws; the two end points are already lit. (4 marks)

<details><summary>Solution</summary>

$dx = 7$, $dy = 3$, so DDA takes 7 steps, adding $1$ to $x$ and $3/7 \approx 0.43$ to $y$ each time.

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| exact $y$ | 0 | 0.43 | 0.86 | 1.29 | 1.71 | 2.14 | 2.57 | 3 |
| pixel $y$ | 0 | 0 | 1 | 1 | 2 | 2 | 3 | 3 |

The pixels are $(0,0), (1,0), (2,1), (3,1), (4,2), (5,2), (6,3), (7,3)$.

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing 1: Slopes and the DDA Algorithm]].

</details>

## Question 11
<!-- q: open id="ba775dd5" marks="3" -->

Give two reasons why DDA is a poor choice for drawing long lines on a large screen, and say how Bresenham's algorithm avoids both. (3 marks)

<details><summary>Solution</summary>

1. **It drifts (1 mark).** DDA adds a rounded fraction (like 0.43) at every step. The tiny error is never corrected, so over thousands of steps it grows, and the end of a long line can land pixels away from where it should.
2. **It's slow (1 mark).** Every step uses floating-point additions and a rounding, which cost more than whole-number arithmetic.
3. **Bresenham (1 mark)** uses only whole numbers: an integer decision parameter $p$, changed by fixed integer amounts. Nothing is rounded, so nothing drifts, and integer adds are fast.

**Revise:** [[computer-graphics/04-line-drawing-and-antialiasing-2|Line Drawing 2: Where DDA Goes Wrong]].

</details>

## Question 12

Bresenham's algorithm is used to draw the line from $(1,2)$ to $(9,5)$.

### (a) The start value
<!-- q: exact id="ba8aa4f3" marks="1" answer="-2" -->

What is the first decision parameter, $p_0$? (1 mark)

<details><summary>Solution</summary>

$dx = 8$, $dy = 3$, and $0 < m < 1$, so $p_0 = 2dy - dx = 6 - 8 = -2$.

**Revise:** [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing 3: Bresenham for Gentle Slopes]].

</details>

### (b) The pixels
<!-- q: grid id="0e47936c" marks="4" cols="10" rows="6" axes="true" line="1,2 9,5" answer="1,2 2,2 3,3 4,3 5,4 6,4 7,4 8,5 9,5" given="1,2 9,5" -->

Draw the line from $(1,2)$ to $(9,5)$ with Bresenham's algorithm. Light every pixel; the end points are already lit. (4 marks)

<details><summary>Solution</summary>

$2dy = 6$ and $2dy - 2dx = -10$. $y$ moves when $p \ge 0$.

| $k$ | $p_k$ | $y$ moves? | Next pixel |
|---|---|---|---|
| 0 | −2 | no | (2, 2) |
| 1 | 4 | yes | (3, 3) |
| 2 | −6 | no | (4, 3) |
| 3 | 0 | yes | (5, 4) |
| 4 | −10 | no | (6, 4) |
| 5 | −4 | no | (7, 4) |
| 6 | 2 | yes | (8, 5) |
| 7 | −8 | no | (9, 5) |

$y$ moves exactly 3 times, which is $dy$, and the line ends on $(9, 5)$.

**Revise:** [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing 3: Bresenham for Gentle Slopes]].

</details>

## Question 13

Bresenham's algorithm is used to draw the steep line from $(1,0)$ to $(4,7)$.

### (a) The decision values
<!-- q: open id="e7d2258d" marks="3" -->

Which coordinate does the algorithm step in, what are the start value and the two updates of $p$, and what are all seven values of $p$? (3 marks)

<details><summary>Solution</summary>

$dx = 3$, $dy = 7$, so $m > 1$: **step in $y$** and decide when $x$ moves (1 mark).

$p_0 = 2dx - dy = 6 - 7 = -1$. If $p < 0$, $x$ stays and $p$ goes up by $2dx = 6$; if $p \ge 0$, $x$ moves and $p$ goes up by $2dx - 2dy = -8$ (1 mark).

The values are $-1, 5, -3, 3, -5, 1, -7$ (1 mark).

**Revise:** [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4: Bresenham for Steep Slopes and Every Direction]].

</details>

### (b) The pixels
<!-- q: grid id="39d5ec35" marks="4" cols="5" rows="8" axes="true" line="1,0 4,7" answer="1,0 1,1 2,2 2,3 3,4 3,5 4,6 4,7" given="1,0 4,7" -->

Draw the line from $(1,0)$ to $(4,7)$ with Bresenham's algorithm. Light every pixel; the end points are already lit. (4 marks)

<details><summary>Solution</summary>

With $p$ = −1, 5, −3, 3, −5, 1, −7 before each step, $x$ moves on the steps where $p \ge 0$:

$(1,0), (1,1), (2,2), (2,3), (3,4), (3,5), (4,6), (4,7)$: one pixel in every row, and $x$ moves exactly 3 times.

**Revise:** [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4: Bresenham for Steep Slopes and Every Direction]].

</details>

## Question 14
<!-- q: mcq id="6e3f9c24" marks="2" -->

The midpoint line algorithm tests whether the point halfway between the two candidate pixels is above or below the line. How do its pixels compare with Bresenham's? (2 marks)

- [x] They are the same: it is Bresenham's algorithm seen another way.
- [ ] It is more accurate, because it uses the exact midpoint.
- [ ] It is less accurate, because it needs floating point.
- [ ] It only works for steep lines.

<details><summary>Solution</summary>

**They are the same.** Testing the midpoint against the line gives the same decision parameter as comparing the two distances $d_1$ and $d_2$, so it lights the same pixels with the same integer arithmetic. The midpoint view is the one that carries over to circles.

**Revise:** [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing 5: The Midpoint View and Drawing Shapes]].

</details>

## Question 15
<!-- q: mcq id="e5a08534" marks="2" -->

A program draws a polygon by calling a line function for each pair of vertices `vertices[i]` and `vertices[(i + 1) % n]`, for `i` from 0 to `n − 1`. What does the `% n` do? (2 marks)

- [ ] It skips every other vertex.
- [x] It joins the last vertex back to the first, closing the shape.
- [ ] It stops lines being drawn twice.
- [ ] It sorts the vertices by angle.

<details><summary>Solution</summary>

**It closes the shape.** When `i = n − 1`, `(i + 1) % n` is 0, so the last line runs from the last vertex back to the first. Forgetting this leaves a gap in the polygon.

**Revise:** [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing 5]] (from lines to shapes).

</details>

## Question 16
<!-- q: gap id="9511604d" marks="2" answers="60;67.32|67.3|67.321" -->

A regular hexagon has its centre at $(50, 50)$ and its vertices 20 units from the centre, with the first vertex at angle 0°. Find the vertex at angle 60°, to two decimal places. (2 marks)

The vertex is at $($ ___ , ___ $)$.

<details><summary>Solution</summary>

Vertex $i$ is at $(x_c + r\cos\theta,\ y_c + r\sin\theta)$ with $\theta = 60i°$. At 60°: $x = 50 + 20 \times 0.5 = 60$ and $y = 50 + 20 \times 0.8660 = 67.32$.

**Revise:** [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing 5]] (seeing a hexagon built from lines).

</details>

## Question 17
<!-- q: grid id="1271f916" marks="2" cols="12" rows="1" axes="true" answer="0,0 1,0 2,0 3,0 7,0 8,0 9,0 10,0" -->

A horizontal line of 12 pixels, $x = 0$ to $11$, is drawn dashed with 4 pixels on and 3 off, starting with the "on" part. Light the pixels that are drawn. (2 marks)

<details><summary>Solution</summary>

The pattern repeats every $4 + 3 = 7$ pixels. A pixel $k$ is drawn when $k \bmod 7 < 4$: $k = 0, 1, 2, 3$ and $7, 8, 9, 10$. Pixels 4–6 and 11 are skipped (11 mod 7 = 4).

**Revise:** [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing 5]] (dashed lines).

</details>

## Question 18
<!-- q: exact id="8e7461f2" marks="2" answer="0.75" accept="3/4|75%" -->

A pixel is supersampled with a $2 \times 2$ grid of samples, and 3 of the 4 samples fall inside the shape. What intensity does the pixel get, as a fraction of full intensity? (2 marks)

<details><summary>Solution</summary>

Supersampling averages the samples: $3 \div 4 = 0.75$, so the pixel is drawn at 75% intensity, a shade between the shape's colour and the background.

**Revise:** [[computer-graphics/08-line-drawing-and-antialiasing-6|Line Drawing 6: Antialiasing]].

</details>

## Question 19
<!-- q: open id="277a8666" marks="4" -->

Explain why a line drawn on a raster screen has jagged edges, and describe two antialiasing methods. What does a smoother line cost? (4 marks)

<details><summary>Solution</summary>

- **Why (1 mark).** A pixel can only be fully on or fully off at one fixed place on the grid, so a sloping line becomes a staircase of whole pixels: the "jaggies". This is aliasing.
- **Two methods (1 mark each):** area sampling, where each pixel's intensity is set by how much of it the line covers; supersampling, where several samples are taken inside each pixel and averaged. (Higher resolution and pixel phasing also count.)
- **The cost (1 mark).** More computation (or more memory, for a higher resolution), and the line looks slightly softer.

**Revise:** [[computer-graphics/08-line-drawing-and-antialiasing-6|Line Drawing 6: Antialiasing]].

</details>

## About this checkpoint

New questions on [[computer-graphics/01-introduction-to-computer-graphics|lesson 01]] to [[computer-graphics/08-line-drawing-and-antialiasing-6|lesson 08]], with fresh numbers rather than the lessons' own examples. Every number, and every pixel in the grid answers, is computed and checked by `scripts/diagrams/cg_papers.py` (its `checkpoints()` function).
