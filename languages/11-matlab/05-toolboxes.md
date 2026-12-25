---
id: bfd607c4-06bf-461b-88f8-9b40a7eea9d8
---

# Toolboxes

**A toolbox in MATLAB is an add-on collection of functions for one engineering job, sitting on top of the core language: signals, control systems, images, and symbols.**

## Before you start
<!-- bite: b730ab36-dfd0-456f-ae2a-39cb8a658cac -->

You should have the picture programme from [[languages/11-matlab/04-visualisation|04 — Visualisation]]: `curve_data.m` computing the $x$ and $y$ rows first and plotting them second, with the modelled curve $[0\ 1\ 4\ 9\ 16\ 25]$ over $x$ from $0$ to $5$. You also need the colon ranges and element-wise operators from [[languages/11-matlab/03-programming-in-matlab|03 — Programming in MATLAB]], because the signal arithmetic below is built from them.

After this lesson you will be able to:

1. Say what a toolbox is, and why it must be present and found by name before its commands can run.
2. Trace a small convolution by hand, term by term, and state its output length.
3. Evaluate a simple transfer shape at a chosen input, and name its pole.
4. Read an image-processing fragment against a tiny computed threshold grid, labelled as a fragment.

Nothing here was run on the authoring machine: every toolbox command is a labelled fragment, and every number below was computed by a pure-Python model in `scripts/diagrams/matlab_course.py` — modelled arithmetic underneath the fragment, never a captured toolbox result. Say "should" wherever a programme is concerned.

## What toolboxes are
<!-- bite: b91be9e4-446b-4b08-8678-13781df2d648 -->

`curve_data.m` computed rows with core operators and drew them with a core `plot`. But what happens when the job itself — filtering a signal, describing a control system, reading a picture — comes with its own whole vocabulary? **That job arrives as a toolbox.** A toolbox is a separate add-on collection of functions built for one kind of engineering work, added to the core language rather than replacing it. Core MATLAB still supplies the matrices, the files and the plots underneath; the toolbox supplies the specialist verbs on top: convolution and filtering for signals, transfer shapes for control, reading and showing pictures for images. One family sits adjacent to all of this — symbolic maths, where the "numbers" are symbols instead of values — and it gets its own lesson at [[languages/11-matlab/07-symbolic-maths|07 — Symbolic Maths]].

## Think of it like this
<!-- bite: 692715ff-4761-4cc5-8ff2-402a67c8f271 -->

Think of core MATLAB as a well-kept workshop bench: hammers, saws, a vice, good light. A toolbox is the sealed case you open beside the bench for one kind of job — the case with the labelled signal filters, or the case with the control-system gauges. The bench work stays the same; the case just puts the right tools in reach, already named.

**Where the analogy stops working.** A physical case works whether or not anyone bought it. A toolbox only exists in your MATLAB if it was installed, licensed where licensing applies, and placed where MATLAB can find it by name. Typing a toolbox command on a machine without that toolbox stops with an unknown-function shape — the bench is fine, the case simply is not there.

## Where we stopped
<!-- bite: e92f3673-bdcc-4a7f-9331-e49860aee833 -->

The named snippet thread — the desktop tour, then `build_table.m` and `double_row.m`, `stats2`, `analyse_table.m`, and finally `curve_data.m` — is carried by name in the `mtable/` scratch folder. This lesson adds one more named snippet, `toolbox_trace.m`, written-not-run: a labelled fragment over a small signal, with its convolution traced in the model. Still snippets by name, still no single growing application claimed.

## Terms used in this lesson
<!-- bite: 34e11d4c-6b8d-4dc0-a6e1-4031d7392f72 -->

1. **Toolbox**: An add-on collection of functions for one engineering job, used on top of core MATLAB. It must be present and findable by name, or its commands cannot run.
2. **Convolution**: Sliding one short row, the kernel, across a signal and adding the overlapping products at each position. `conv(s, h)` in the Signal Processing shape is the fragment spelling taught here.
3. **Kernel**: The short row slid across the signal in a convolution. Its values decide what the sliding does: $[1\ 2\ 1]$ weights the middle most, $[1\ -1]$ takes successive gaps.
4. **Signal**: A row of numbers in order, treated as a sequence over time or position. Order is part of the data: the same numbers reordered are a different signal.

## Terms used in this lesson: systems and pictures
<!-- bite: 8327f10f-7113-4c17-b701-8061ba055a97 -->

5. **Transfer shape**: A rule saying how a control system responds, written as output over input with a variable $s$. The simplest shape here is $G(s) = \frac{1}{s+2}$, built from a numerator row and a denominator row.
6. **Pole**: A value of $s$ that makes the denominator zero, so the shape blows up there. For $G(s) = \frac{1}{s+2}$ the pole is $s = -2$.
7. **Image**: A grid of grey values, one number per crossing, like the height grid in the previous lesson turned into brightness. Reading one in is `imread`; showing one is `imshow` — both fragments here.
8. **Threshold**: A cut-off value that splits a grey grid into dark and bright: entries strictly above the cut-off are bright, the rest are not. The model below cuts at $128$.

## Step 1: the map — one bench, several cases
<!-- bite: d5706184-7724-4ff0-b5be-8a41eb60ae6b -->

As a labelled map, not a run. Four families engineers reach for, in the order this lesson meets them:

| Family | The job | The modelled arithmetic here |
|---|---|---|
| Signal Processing | filter and combine sequences | convolution traces, exact |
| Control System | describe and evaluate a system | transfer values and poles, exact fractions |
| Image Processing | read, cut and show pictures | a $2$ by $2$ threshold grid |
| Symbolic Math | algebra with symbols | adjacent family; full lesson is [[languages/11-matlab/07-symbolic-maths|07 — Symbolic Maths]] |

The fragment spellings to recognise on your own machine — `conv` and `filter` for signals, `tf` for a transfer shape, `imread` and `imshow` for pictures — are for that machine to confirm. What is asserted in this lesson is the arithmetic underneath each spelling, computed in the model.

**Done when** you can name the four families, say which job each case is for, and say why a missing toolbox stops its commands from running at all.

## Seeing the toolbox map
<!-- bite: a744ed6b-90a3-48bf-9144-7200fb556cb4 -->

The map, drawn from the model — a labelled-modelled schematic computed in `matlab_course.py`, **not** a capture of any toolbox window. The numbers on it are the modelled traces the next steps work through:

![Labelled modelled toolbox capability map, not a MATLAB window: the core supplies matrices files and plots, the signal shape models convolution of 1 2 3 4 with 1 2 1 giving 1 4 8 12 11 4, the control shape models a pole at minus 2 with value one half at zero, the image shape models a threshold leaving two bright cells, and the symbolic shape is adjacent and taught in lesson 07, with command spellings as labelled fragments](images/mt-toolbox-map.svg)

## Step 2: signals — convolution slides a kernel and adds products
<!-- bite: c90bc1fa-6f92-4d23-81e0-0374ee34919f -->

The fragment shape, written-not-run. The signal row $[1\ 2\ 3\ 4]$ and the kernel $[1\ 2\ 1]$ should combine as follows:

```matlab
% toolbox_trace.m: one signal, one kernel (fragment, written-not-run)
s = [1 2 3 4];
h = [1 2 1];
y = conv(s, h);   % fragment spelling: modelled trace below
```

The rule, stated before any values: at each output position, multiply the signal entries that overlap the kernel by the matching kernel entries, and add those products one at a time. The output is longer than the signal by the kernel's reach: a signal of length $4$ with a kernel of length $3$ gives an output of length $4 + 3 - 1 = 6$. The full trace is Worked example 1.

**Done when** you can state the output length for lengths $4$ and $3$, and say in one sentence what happens at each output position (multiply the overlap, add the products).

## Step 3: control — a transfer shape evaluated at a chosen input
<!-- bite: f89dc3ba-af02-4997-85a9-55dfcd890803 -->

Labelled fragments over exact fractions. A transfer shape in this lesson is a fraction: numerator over denominator, with the variable $s$ standing for "which input we ask about". The simplest shape:

```matlab
% fragments only: build and ask about G(s) = 1/(s+2)
% G = tf(1, [1 2]);   % numerator 1, denominator s + 2 (fragment)
```

Asking at $s = 0$ should give $\frac{1}{0+2} = \frac{1}{2}$, and at $s = 1$ should give $\frac{1}{1+2} = \frac{1}{3}$ — both computed exactly in the model, one substitution at a time in Worked example 3. The pole is where the denominator vanishes: $s + 2 = 0$, so $s = -2$, and the shape has no finite value there.

**Done when** you can evaluate $\frac{1}{s+2}$ at $s = 0$ and at $s = 1$, and name its pole.

## Step 4: images — a fragment over a computed threshold grid
<!-- bite: 984a454a-5935-481c-86b4-081ba062495d -->

Labelled fragments, with the underlying cut computed in the model:

```matlab
% fragments only: read and show a picture, then cut it
% img = imread('sample.png');   % fragment: your machine's file, your toolbox
% imshow(img)                   % fragment: your machine's window
```

No picture file exists on the authoring machine, so the honest object is a tiny grey grid with values given outright, cut at $128$ in the model:

| grey value | $0$ | $120$ |
|---|---|---|
| grey value | $200$ | $255$ |

Strictly above $128$ is bright: $0$ is not, $120$ is not, $200$ is, $255$ is — $2$ bright cells out of $4$, the bottom row. That is all the image arithmetic this lesson claims; `imread` scaling and `imshow` rendering on a real file stay fragments for your machine. The Symbolic Math family is the same honesty one step further: its spellings are fragments here, and its arithmetic is modelled symbolically in [[languages/11-matlab/07-symbolic-maths|lesson 07]].

**Done when** you can apply the cut at $128$ to the grid above and say which cells are bright, and why `imread` itself remains a fragment here.

## Worked example 1: the convolution trace, product by product
<!-- bite: 0e6ffeb4-5067-46a5-bc8f-31315a4631c7 -->

Signal $s = [1\ 2\ 3\ 4]$, kernel $h = [1\ 2\ 1]$. The formula, written out: each output is the sum of the overlapping products $s_i \cdot h_j$ at that position. **What we know:** the six positions. **What we want:** each output value, built one product and one addition at a time.

- Position $1$: $1 \times 1 = 1$. **Output $1$.**
- Position $2$: $1 \times 2 = 2$, then $2 \times 1 = 2$, then $2 + 2 = 4$. **Output $4$.**
- Position $3$: $1 \times 1 = 1$, then $2 \times 2 = 4$, then $3 \times 1 = 3$, then $1 + 4 = 5$, then $5 + 3 = 8$. **Output $8$.**

## Worked example 1: positions four to six and the total check
<!-- bite: ffec93c1-3ed5-47b6-b112-ab07a0ec2abc -->

The same trace continues, the kernel now leaving the signal one entry at a time:

- Position $4$: $2 \times 1 = 2$, then $3 \times 2 = 6$, then $4 \times 1 = 4$, then $2 + 6 = 8$, then $8 + 4 = 12$. **Output $12$.**
- Position $5$: $3 \times 1 = 3$, then $4 \times 2 = 8$, then $3 + 8 = 11$. **Output $11$.**
- Position $6$: $4 \times 1 = 4$. **Output $4$.**

**Answer:** $y = [1\ 4\ 8\ 12\ 11\ 4]$, length $6$. Check by totals: the signal sums to $1 + 2 + 3 + 4 = 10$ and the kernel sums to $1 + 2 + 1 = 4$, and $10 \times 4 = 40$; the output sums to $1 + 4 + 8 + 12 + 11 + 4 = 40$. The totals agree — the model's assertion, not a toolbox's word.

## Worked example 2: two more kernels — an average and a difference
<!-- bite: 9c963459-9e0a-4142-9929-9198c320acfb -->

**The averaging kernel.** Signal $[2\ 4\ 6]$, kernel $\left[\frac{1}{2}\ \frac{1}{2}\right]$, exact fractions throughout:

- Position $1$: $2 \times \frac{1}{2} = 1$. **Output $1$.**
- Position $2$: $2 \times \frac{1}{2} = 1$, then $4 \times \frac{1}{2} = 2$, then $1 + 2 = 3$. **Output $3$.**
- Position $3$: $4 \times \frac{1}{2} = 2$, then $6 \times \frac{1}{2} = 3$, then $2 + 3 = 5$. **Output $5$.**
- Position $4$: $6 \times \frac{1}{2} = 3$. **Output $3$.**

**Answer:** $[1\ 3\ 5\ 3]$ — each interior output is the average of two neighbours, the ends are halved lone entries. Length $3 + 2 - 1 = 4$, as the rule says.

## Worked example 2: the difference kernel
<!-- bite: 70734376-48cc-4fd1-802f-08bc075638f4 -->

The second kernel, traced the same way. Signal $[3\ 5\ 4\ 9]$, kernel $[1\ -1]$:

- Position $1$: $3 \times 1 = 3$. **Output $3$.**
- Position $2$: $3 \times (-1) = -3$, then $5 \times 1 = 5$, then $-3 + 5 = 2$. **Output $2$.**
- Position $3$: $5 \times (-1) = -5$, then $4 \times 1 = 4$, then $-5 + 4 = -1$. **Output $-1$.**
- Position $4$: $4 \times (-1) = -4$, then $9 \times 1 = 9$, then $-4 + 9 = 5$. **Output $5$.**
- Position $5$: $9 \times (-1) = -9$. **Output $-9$.**

**Answer:** $[3\ 2\ -1\ 5\ -9]$ — the interior entries are the successive gaps $5 - 3$, $4 - 5$, $9 - 4$, now wearing the convolution's two lone ends.

## Worked example 3: a denominator expanded, evaluated, and a grid cut
<!-- bite: f8296359-85af-4532-85fe-aed920273ea7 -->

**The transfer shape.** $G(s) = \frac{s+1}{(s+2)(s+3)}$. First the denominator, one product per line:

The four products, one at a time: $s \times s = s^2$; then $s \times 3 = 3s$; then $2 \times s = 2s$; then $2 \times 3 = 6$. Put together, then collect the like terms:

- $(s+2)(s+3) = s^2 + 3s + 2s + 6$ — the four products together.
- $= s^2 + 5s + 6$ — collect $3s + 2s = 5s$.

Then the evaluations, one substitution at a time. At $s = 0$: numerator $0 + 1 = 1$; denominator $0 + 0 + 6 = 6$; value $\frac{1}{6}$. At $s = 1$: numerator $1 + 1 = 2$; denominator $1 + 5 + 6 = 12$; value $\frac{2}{12} = \frac{1}{6}$. The poles are the denominator's roots: $s = -2$ and $s = -3$ each make $s^2 + 5s + 6$ equal $0$ — check $s = -2$: $4 - 10 + 6 = 0$; check $s = -3$: $9 - 15 + 6 = 0$.

**The image cut.** Grey grid $\begin{bmatrix} 0 & 120 \\ 200 & 255 \end{bmatrix}$, cut at $128$, strictly above is bright: $0$ stays dark, $120$ stays dark, $200$ goes bright, $255$ goes bright. **Answer:** bottom row bright, $2$ of $4$ cells bright — the labelled-modelled content of the `imread`/`imshow` fragments in Step 4.

## The MATLAB in this lesson
<!-- bite: ab1e27cf-41f1-4eec-a53d-306eb0e03f1c -->

1. **Toolbox**: an add-on collection for one job — signal, control, image, or the adjacent symbolic family. Present and findable by name, or its commands do not run. Four families taught here.
2. **`conv(s, h)`** (fragment spelling): slides kernel $h$ across signal $s$, adding overlapping products. Modelled: $[1\ 2\ 3\ 4]$ with $[1\ 2\ 1]$ gives $[1\ 4\ 8\ 12\ 11\ 4]$; output length is signal length plus kernel length minus $1$.
3. **`filter`** (fragment spelling): the Signal Processing family's filtering verb, named here only — its arithmetic beyond these convolutions is not modelled in this lesson.
4. **Transfer shape** (fragment spelling `tf`): a fraction in $s$. Modelled: $\frac{1}{s+2}$ at $s = 0$ is $\frac{1}{2}$ with pole $-2$; $\frac{s+1}{(s+2)(s+3)}$ has denominator $s^2 + 5s + 6$ and value $\frac{1}{6}$ at both $s = 0$ and $s = 1$.
5. **`imread` / `imshow`** (fragment spellings): read and show a picture. Modelled content is only the threshold cut: $2$ bright cells in the $2$ by $2$ grid above.

## Common pitfalls and traps
<!-- bite: c27bd46f-82d0-45bf-b00c-4f7e40366b59 -->

1. **Typing a toolbox command where the toolbox is absent.** The core bench cannot conjure the case. Absence is an unknown-function stop, not a wrong answer — check presence first, on your machine.
2. **Expecting the convolution to keep the signal's length.** Full convolution grows: lengths $4$ and $3$ give $6$ outputs, lone ends included. Count $m + n - 1$ before blaming a trace.
3. **Reading a symmetric kernel as proof that order never matters.** $[1\ 2\ 1]$ looks the same forwards and backwards, so it hides kernel direction entirely. An asymmetric kernel, such as $[2\ 1]$, exposes it — which is why the worked problems use one.
4. **Confusing a pole with a value.** The pole $-2$ is where $\frac{1}{s+2}$ has no finite value; the value $\frac{1}{2}$ is at $s = 0$. One is a place to avoid, the other an answer to a question.
5. **Treating the image fragments as a captured picture.** No file was read and nothing was displayed on the authoring machine. The grid and its cut are modelled; `imread` and `imshow` are spellings for your machine.

## Check your understanding
<!-- bite: 919d6ccb-8011-4aec-8b71-d33922ee1a73 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d937c568" -->
   A toolbox command stops with an unknown-function shape on a machine. What is the most likely honest reading?

   - [ ] The core language is broken and must be reinstalled
   - [x] That toolbox is not present or not findable by name on that machine, so its commands cannot run
   - [ ] The signal data was the wrong size

   <details><summary>Answer</summary>

   The toolbox is absent. Toolboxes are add-ons on top of the core; without the case on the bench, its verbs do not exist there, however correct the calling lines are.

   </details>

2. <!-- q: gap id="e12a31a4" answers="convolution" -->
   Sliding a short kernel across a signal and adding the overlapping products at each position is a ___.

   <details><summary>Answer</summary>

   A convolution. The kernel decides what the sliding does — $[1\ 2\ 1]$ weights the middle, $[1\ -1]$ takes gaps — and the output length is signal length plus kernel length minus $1$.

   </details>

3. <!-- q: exact id="f3cac84c" answer="6" -->
   A signal of length $4$ is convolved with a kernel of length $3$, in full. How long is the output?

   <details><summary>Answer</summary>

   $6$ — $4 + 3 - 1$, the two lone ends included, as in $[1\ 4\ 8\ 12\ 11\ 4]$.

   </details>

4. <!-- q: mcq id="ddcb5838" -->
   For $G(s) = \frac{1}{s+2}$, which statement is correct?

   - [ ] The pole is $\frac{1}{2}$, where the value is smallest
   - [x] The pole is $-2$, and the value at $s = 0$ is $\frac{1}{2}$
   - [ ] The pole is $0$, and the value there is $\frac{1}{2}$

   <details><summary>Answer</summary>

   Pole $-2$, value $\frac{1}{2}$ at $s = 0$. The denominator vanishes at $s = -2$; at $s = 0$ it equals $2$, so the fraction is $\frac{1}{2}$.

   </details>

5. <!-- q: open id="efb384f9" -->
   Why are `imread` and `imshow` taught here only as labelled fragments over a $2$ by $2$ grid, with no captured picture?

   <details><summary>Answer</summary>

   Model answer: no image file and no MATLAB or toolbox exists on the authoring machine, so nothing could honestly be read or displayed. What is asserted is the arithmetic — the cut at $128$ leaving $2$ bright cells — and the read/show spellings are left to your machine as fragments.

   </details>

6. <!-- q: mcq id="338f05a4" -->
   Which family is adjacent in this lesson and taught in full in [[languages/11-matlab/07-symbolic-maths|lesson 07]]?

   - [ ] Control System
   - [ ] Signal Processing
   - [x] Symbolic Math

   <details><summary>Answer</summary>

   Symbolic Math. It sits beside the other three families here as a name and a promise; its symbols, expansion and solving get their own lesson next-but-one, after external applications.

   </details>

## Check your understanding: worked problems
<!-- bite: 10498988-172d-4d97-b791-5519921989ca -->

1. <!-- q: exact id="3446bf0e" answer="7" -->
   Convolve, in full, the signal $[1\ 3]$ with the kernel $[2\ 1]$. What is the middle output value?

   <details><summary>Answer</summary>

   $7$ — the full output is $[2\ 7\ 3]$: position $1$ is $1 \times 2 = 2$; position $2$ is $1 \times 1 + 3 \times 2 = 1 + 6 = 7$; position $3$ is $3 \times 1 = 3$. Note the asymmetric kernel: order matters here.

   </details>

2. <!-- q: exact id="3b06a742" answer="3" -->
   The same convolution $[1\ 3]$ with $[2\ 1]$: how many outputs does it have in total?

   <details><summary>Answer</summary>

   $3$ — length $2 + 2 - 1 = 3$, namely $[2\ 7\ 3]$.

   </details>

3. <!-- q: exact id="09f983c4" answer="0.25" accept="1/4|quarter" sigfigs="2" -->
   $G(s) = \frac{1}{s+4}$. What value should it take at $s = 0$?

   <details><summary>Answer</summary>

   $\frac{1}{4} = 0.25$ — substitute $s = 0$: the denominator is $0 + 4 = 4$, so the fraction is $\frac{1}{4}$.

   </details>

4. <!-- q: open id="8e5de853" -->
   A grey row $[10\ 250]$ is cut at $128$, strictly above bright. State the bright pattern and the count, with the one-line reason for each entry.

   <details><summary>Answer</summary>

   Model answer: $10$ is not above $128$, so dark; $250$ is above $128$, so bright. Pattern dark–bright, bright count $1$ — the same cut rule as the $2$ by $2$ grid, on fresh values.

   </details>

## Practice — independent task
<!-- bite: c731000c-94fa-4ac4-81a1-f5e61f8a2c65 -->

1. Write `toolbox_trace.m` as in Step 2, with the six modelled outputs $[1\ 4\ 8\ 12\ 11\ 4]$ written as a comment above the `conv` line. Where the Signal Processing toolbox is available, run it; where it is not, keep the traced products as the record.
2. Then make two single changes and re-predict each before running anywhere: swap the kernel to $[1\ 1]$ (the output should have length $5$), and evaluate $\frac{1}{s+2}$ at $s = 6$ (the value should be $\frac{1}{8}$). Finally, cut the row $[10\ 250]$ at $128$ by hand.

**Done when** the six outputs are written down product by product with the total check $40 = 10 \times 4$ named, both single-change predictions are stated before any run, and the cut row reads dark–bright with count $1$.

## Tradeoffs, limits and extensions
<!-- bite: 31437c5d-1230-42f7-88a2-0ac184f6d1f7 -->

A toolbox trades plain, inspectable core arithmetic for a specialist vocabulary: `conv` replaces pages of sliding-and-adding, and a transfer shape replaces pages of system bookkeeping. The price is presence — the case must be installed and found, and its spellings mean nothing where it is absent. This lesson deliberately stops at the arithmetic underneath four families: convolution traced exactly, transfer fractions evaluated exactly, one threshold cut, and the symbolic family named only. Filtering beyond convolution, system simulation, and real picture files are extensions for a machine that actually carries those toolboxes; what transfers is the discipline of checking the arithmetic by hand on small cases first, where every product is visible.

## Before moving on
<!-- bite: 29c30a34-5115-4b28-9adc-6a77d7c645a5 -->

The bench gained its cases: a convolution traced product by product to $[1\ 4\ 8\ 12\ 11\ 4]$ with its length rule and total check, a transfer shape evaluated at chosen inputs with its pole named, and an image fragment read against a computed cut — every toolbox spelling labelled a fragment, every number modelled. The symbolic case waits in [[languages/11-matlab/07-symbolic-maths|lesson 07]].

**Next:** [[languages/11-matlab/06-connecting-to-external-applications|06 — Connecting to External Applications]] — because data computed inside MATLAB, by core or toolbox alike, next has to leave MATLAB and come back: files exchanged with other programs, and other programs called directly.

## Related
<!-- bite: 7572ce22-d902-4b19-9be0-8df28be56e75 -->

- [[languages/11-matlab/04-visualisation|04 — Visualisation]] — the plots this lesson's signals would feed, and the `curve_data.m` snippet
- [[languages/11-matlab/07-symbolic-maths|07 — Symbolic Maths]] — the adjacent family, taught in full
- [[languages/11-matlab/index|MATLAB]] — the subject page, with the route through all seven lessons

## About this lesson
<!-- bite: 08b78196-2b3b-4572-b5ee-bf4f20ef0311 -->

- **Not run yet:** no MATLAB, no Octave, no numpy and no sympy exist on the authoring machine (one bounded recheck: `which matlab octave` found nothing; `python3 -c "import numpy"` and `python3 -c "import sympy"` both fail; nothing was installed or downloaded), so every toolbox programme above is written-not-run ("should display/return" in spirit, labelled fragments in form) and every number was computed in pure Python and asserted in `scripts/diagrams/matlab_course.py` — convolution $[1\ 4\ 8\ 12\ 11\ 4]$ with total $40$, average $[1\ 3\ 5\ 3]$, difference $[3\ 2\ -1\ 5\ -9]$, $G(0) = \frac{1}{2}$ and $G(1) = \frac{1}{3}$ for $\frac{1}{s+2}$, denominator $s^2 + 5s + 6$ with $G = \frac{1}{6}$ at $s = 0$ and $s = 1$, threshold bright count $2$ — asserted there before drawing, not observed toolbox behaviour. The capability-map picture was drawn with the script's graph flowchart from that modelled data; `conv`, `filter`, `tf`, `imread` and `imshow` spellings are fragments whose underlying arithmetic alone is modelled. A LIVE-style queue entry for this subject puts the first real MATLAB or Octave run of these fragments first among [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]–[[languages/11-matlab/04-visualisation|lesson 04]]'s risks, ahead of any toolbox-presence check.
- **Level:** Beginner. Part of [[languages/11-matlab/index|MATLAB]]: what a toolbox is, signal convolution, a control transfer shape, an image threshold fragment, and the symbolic family named.
- **Sources:** planned from the SSG 340 (Technical Computing Laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
