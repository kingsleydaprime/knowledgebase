---
id: 6e0a50ba-073e-4278-a126-793eecdc2c94
---

# Visualisation

**Visualisation in MATLAB turns computed data rows into pictures: line plots on axes in a figure window, and surfaces and contours over a grid.**

## Before you start
<!-- bite: 64fb3053-05e6-49eb-98ac-f136c9f07dc3 -->

You should have the programme from [[languages/11-matlab/03-programming-in-matlab|03 — Programming in MATLAB]]: colon ranges like `1:2:9`, element-wise powers like `x.^2`, and `analyse_table.m` traced to a total of $41$. Reading a simple graph — which way is up, which way is across — is the only picture-reading needed.

After this lesson you will be able to:

1. Name what `figure`, the axes and `plot` each contribute to a two-dimensional picture.
2. Predict the points a line plot should join, from data you computed yourself.
3. Add a second line with `hold`, and split panels with `subplot`, stating the rules rather than guessing them.
4. Read a `surf` or `contour` fragment against its grid of computed values, labelled as a fragment.

Nothing here was run on the authoring machine: every plot command is a labelled fragment, and every plotted value below was computed by the model in `scripts/diagrams/matlab_course.py` and drawn as a labelled-modelled picture — not captured from a MATLAB figure window.

## What visualisation is
<!-- bite: 52c55aa4-7e6c-4d26-ab81-e15b7c3aede5 -->

Numbers in a table ask to be seen as a shape. But what turns two rows — an $x$ row and a $y$ row computed in the previous lesson — into that shape? **Three cooperating parts.** A figure window is the fresh sheet. The axes are the ruled area on it, with scales along the bottom and the side. A plot command takes matching data rows and joins their points with a line drawn on those axes. For data on a grid, the same sheet-and-axes idea gains a third dimension: heights over a two-dimensional layout, drawn as a surface or as contour lines on the flat sheet.

## Think of it like this
<!-- bite: 501e327e-900f-44d7-a878-6ca6a6650f71 -->

Think of plotting as joining dots on squared paper. You mark where each pair of numbers falls — so far across, so far up — and rule straight segments between neighbouring marks. The curve of $x.^2$ rises gently, then steeply, and the paper shows at a glance what the table only listed.

**Where the analogy stops working.** Squared paper never argues back. Plot commands do: mismatched row lengths, or a surface grid whose rows and columns disagree, stop the drawing with an error shape instead of a wrong line. The rule "same length, paired in order" is load-bearing, stated honestly below rather than discovered by mishap.

## Where we stopped
<!-- bite: 6e7c6e5c-4483-4fe8-885b-f40d722d64a4 -->

In `mtable/`, `analyse_table.m` ends with numbers agreed: total $41$, $3$ positives, band `"pass"`. This lesson adds `curve_data.m`, a small script that computes the $x$ and $y$ rows and plots them — the snippet thread's last step, still by name in the scratch folder, still no single growing application.

## Terms used in this lesson
<!-- bite: d74c9231-04fe-4517-a302-31a1598a04e6 -->

1. **Figure window**: The fresh sheet a plot opens. Asking for a new figure starts a new sheet instead of drawing over the old one.
2. **Axes**: The ruled plotting area inside a figure, carrying a horizontal scale and a vertical scale. One figure can hold several axes areas, which is what `subplot` arranges.
3. **Line plot**: `plot(x, y)` joins the points $(x_i, y_i)$ in order with straight segments. The rows must match in length and pair up position by position.
4. **Data series**: One such $x$–$y$ pairing. A second series on the same axes is a second line, added with `hold` below.

## Terms used in this lesson: surfaces and panels
<!-- bite: 235d5512-8c1a-48bd-af5c-65d39505509f -->

5. **Surface**: Heights over a grid, drawn in three dimensions. `surf(X, Y, Z)` takes three same-size grids — across, down, and height at each crossing.
6. **Contour plot**: The same grid of heights drawn flat: lines joining points of equal height, like contours on a hill-walking map. `contour(X, Y, Z)` is the flat version requested by the same three grids.
7. **subplot**: `subplot(r, c, k)` splits the figure into an $r$ by $c$ arrangement of axes areas and activates panel $k$, numbered across the rows. `subplot(2,2,1)` is the top-left of four.
8. **hold**: `hold on` keeps the current axes so the next plot adds a line instead of replacing; `hold off` restores replace-on-next-plot. Without it, a second `plot` erases the first.

## Step 1: a figure, axes, and one plot call
<!-- bite: 7b8af781-d8f7-43dc-af6d-2b06dfbfe3e1 -->

The minimal two-dimensional shape, as a labelled fragment — spellings for your machine to answer, data computed in the model:

```matlab
x = 0:1:5;
y = x.^2;
figure
plot(x, y)
```

Read it in parts. `figure` asks for the fresh sheet. The axes appear on it with automatic scales. `plot(x, y)` should draw the line through $(0,0)$, $(1,1)$, $(2,4)$, $(3,9)$, $(4,16)$ and $(5,25)$ — six points, because `0:1:5` has six entries and `x.^2` paired with it has six. Axis labels and a title are further fragment spellings of the same kind — `xlabel`, `ylabel`, `title` — for your machine to confirm.

**Done when** you can say what the sheet, the ruled area and the joining line each are, and why the picture should contain exactly $6$ marked points.

## Step 2: the data is computed first, drawn second
<!-- bite: 19c67c6f-5f0a-4421-b36e-9346dfa8d4e0 -->

Nothing in Step 1 was measured. The $x$ row came from a colon range and the $y$ row from an element-wise square — the previous lesson's operators doing the preparing, `plot` only joining the result. That order is the discipline: compute the rows, check their lengths match ($6$ and $6$), then draw.

Uneven real data follows the same rule with hand-listed rows: $x$ values $[0\ 1\ 3\ 6]$ against $y$ values $[2\ 3\ 7\ 7]$ — $4$ points each, paired in order. Shorten one row by a single entry and the pairing rule stops the plot; the model treats that as an error shape, not a shorter line.

**Done when** you can write the $(x, y)$ pairs for `0:1:5` squared from memory, and state the same-length rule in one sentence.

## Seeing the computed curve
<!-- bite: b66398f4-1116-431c-8114-4d737b889eb8 -->

The Step 1 data, drawn from the model — a labelled-modelled picture computed in `matlab_course.py` with plain drawing primitives, **not** a capture of a MATLAB figure. The dashed straight line is the `hold` example of the next step, drawn on the same axes:

![Labelled modelled plot of computed data, not a MATLAB figure: the curve y equals x squared for x from 0 to 5 passes through points 0 0, 1 1, 2 4, 3 9, 4 16 and 5 25 rising gently then steeply, with a second dashed modelled line 2x plus 1 held on the same axes](images/mt-curve.svg)

## Step 3: hold keeps the axes; a second plot adds a line
<!-- bite: 94d7baa1-2384-4c51-a3b1-7d39436c839e -->

As stated rules, fragments to confirm on your machine:

```matlab
hold on
plot(x, 2*x + 1)   % second series on the same axes
hold off
```

Without `hold on`, that second `plot` would replace the curve with the straight line. With it, both series share one axes: the modelled values are $y = [0\ 1\ 4\ 9\ 16\ 25]$ for the curve and $[1\ 3\ 5\ 7\ 9\ 11]$ for $2x+1$, crossing between $x = 2$ and $x = 3$ — the crossing the picture shows. `hold off` afterwards restores the replacing default for the next sheet of work.

**Done when** you can say what the second `plot` does with and without `hold on`, and give the straight line's value at $x = 5$ ($11$).

## Step 4: subplot splits the sheet into panels
<!-- bite: 70468f9b-1ab0-4219-9262-126f7e509e63 -->

`subplot(r, c, k)` quarters the sheet before drawing: $r$ rows of panels, $c$ columns, panel $k$ active and numbered across the rows. `subplot(2, 2, 1)` then `plot(x, y)`, `subplot(2, 2, 2)` then the next series, and so on through the $4$ panels of a $2$ by $2$ arrangement — each panel its own axes with its own scales, each following plot landing only in the active panel.

The rule to carry away is the numbering: across the top row first. Panel $3$ of $2$ by $2$ is bottom-left, not top-right beside panel $2$.

**Done when** you can say how many panels `subplot(2, 2, k)` creates ($4$), which panel $k = 3$ is, and where a `plot` goes after each `subplot` call.

## Step 5: surf and contour — the same grid, drawn two ways
<!-- bite: b4b49b4f-b192-4d1f-a3eb-23be651a3006 -->

Labelled fragments over a grid computed in the model. The $x$ and $y$ values $0, 1, 2$ in both directions give a $3$ by $3$ layout, and the height at each crossing is across plus down:

```matlab
[X, Y] = ...   % grid fragments: build X, Y from 0:2 in both directions
Z = X + Y;     % heights, computed: [0 1 2; 1 2 3; 2 3 4]
surf(X, Y, Z)      % fragment: heights drawn as a surface
contour(X, Y, Z)   % fragment: same heights, drawn flat as equal-height lines
```

The heights row by row — rows following the $Y$ values $0, 1, 2$ — should be $[0\ 1\ 2]$, then $[1\ 2\ 3]$, then $[2\ 3\ 4]$: corner $0$ at the origin, far corner $4$. `surf` raises that grid into a three-dimensional sheet your eye can orbit. Grids must match in size, same rule as the pairing in Step 2, grown to two dimensions.

**Done when** you can write out the $3$ by $3$ height grid from the rule "across plus down", and say which fragment draws it raised.

## Step 5: contour flattens the same grid
<!-- bite: 6c392e78-d2e5-4ae0-83df-547c2dcf415a -->

`contour(X, Y, Z)` over the identical heights draws level lines on the flat sheet — the hill-map reading of the same numbers, heights $0$ to $4$ as nested lines toward the far corner. Neither rendering is reproduced here beyond its computed grid, because both are renderings no honest fragment can show from this machine: what is asserted, and drawn in tables, is the data both commands would consume.

**Done when** you can say which fragment draws the heights flat, and what its lines connect (points of equal height).

## Worked example 1: the curve_data script, traced
<!-- bite: 35bdd44e-fa3a-4816-8770-09673a67d45a -->

The thread's last snippet in full, labelled written-not-run, with its modelled data trace:

```matlab
% curve_data.m: compute the rows, then plot them
x = 0:1:5;
y = x.^2;
figure
plot(x, y)
hold on
plot(x, 2*x + 1)
hold off
```

| $x$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ |
|---|---|---|---|---|---|---|
| $y = x.^2$ | $0$ | $1$ | $4$ | $9$ | $16$ | $25$ |
| $2x+1$ | $1$ | $3$ | $5$ | $7$ | $9$ | $11$ |

Six $x$ values, six entries in each $y$ row, two series held on one axes, crossing between $x = 2$ and $x = 3$ as the picture shows.

**Answer:** the script's whole job is preparing matching rows and asking for the picture last — compute, check lengths, draw.

## Worked example 2: hold versus replace, decided by one spelling
<!-- bite: 5dba34d8-adbf-4a7a-a495-1e5c61fcc614 -->

Two sequences over the same computed rows, as stated rules:

1. `plot(x, y)` then `plot(x, 2*x+1)` with no `hold`: the second call **replaces** — the figure ends showing only the straight line $[1\ 3\ 5\ 7\ 9\ 11]$.
2. The same pair with `hold on` between them: the figure ends showing **both** series, $2$ lines on one axes, the dashed line of the picture.

**Answer:** one spelling, `hold on`, is the entire difference between a replaced sheet and a shared axes.

## Worked example 3: the surface grid, number by number
<!-- bite: 02b19bda-905f-4ca4-add4-fd03713d0900 -->

Heights from the rule $Z = X + Y$ on $0, 1, 2$ by $0, 1, 2$, built one crossing at a time (modelled):

| down \\ across | $0$ | $1$ | $2$ |
|---|---|---|---|
| $0$ | $0$ | $1$ | $2$ |
| $1$ | $1$ | $2$ | $3$ |
| $2$ | $2$ | $3$ | $4$ |

Corners tell the story at a glance: origin height $0$, far corner $2 + 2 = 4$, every step across or down adding $1$. `surf` would raise exactly this into a ramp rising toward the far corner; `contour` would draw its equal-height lines as diagonals stepping $0, 1, 2, 3, 4$ across the flat sheet.

**Answer:** nine heights, one rule (across plus down), two fragment renderings of the identical grid.

## The MATLAB in this lesson
<!-- bite: 763a319b-7aa9-430c-b9c1-4807a1f1489d -->

1. **`figure` and axes**: the fresh sheet and its ruled area. Every two-dimensional picture is data drawn on an axes inside a figure.
2. **`plot(x, y)`**: joins $(x_i, y_i)$ in order; rows must match in length. Labels (`xlabel`, `ylabel`, `title`) ride along as fragments.
3. **`hold on` / `hold off`**: add a series to the same axes, or restore replace-on-next-plot. Two held series modelled here: $[0\ 1\ 4\ 9\ 16\ 25]$ and $[1\ 3\ 5\ 7\ 9\ 11]$.
4. **`subplot(r, c, k)`**: $r$ by $c$ panels numbered across rows; the following plot lands in panel $k$. `subplot(2,2,k)` makes $4$ panels.
5. **`surf` / `contour`**: fragments over same-size grids. Modelled heights $[0\ 1\ 2;\ 1\ 2\ 3;\ 2\ 3\ 4]$, raised versus level-lined.

## Common pitfalls and traps
<!-- bite: 433ba499-84fe-4b13-814e-55906c5487e7 -->

1. **Rows of different lengths into `plot`.** Pairing needs equal counts, in order. A shortened $x$ row stops the drawing by rule — check lengths before blaming the command.
2. **Forgetting `hold on`.** The second `plot` silently replaces the first series. The picture shows one line where two were computed; the data was never lost, only un-drawn.
3. **Assuming the axes are the figure.** Panels and second series live on axes; sheets are figures. `subplot` splits axes inside one figure — it does not open $4$ figures.
4. **Panel numbering down the columns.** `subplot` numbers across the rows: panel $3$ of $2$ by $2$ is bottom-left. Read the arrangement before placing the third series.
5. **Treating `surf`/`contour` fragments as captured pictures.** The grids here are computed and asserted; the renderings are labelled fragments for your machine. Sizes of the three grids must agree, or there is nothing honest to render.

## Check your understanding
<!-- bite: acdd9002-69e8-4204-b777-a3f7b47835af -->

Try each one before you open the answer.

1. <!-- q: mcq id="c2796ce1" -->
   `x = 0:1:5; y = x.^2; plot(x, y)` should draw a line through how many points, and which?

   - [ ] $5$ points, the last at $(4, 16)$
   - [x] $6$ points, from $(0,0)$ through $(5,25)$
   - [ ] $25$ points, one per unit of height

   <details><summary>Answer</summary>

   $6$ points — `0:1:5` has six entries, and `x.^2` pairs $[0\ 1\ 4\ 9\ 16\ 25]$ with them in order.

   </details>

2. <!-- q: gap id="0f6333f5" answers="figure" -->
   `plot` draws data on axes inside a ___ window, the fresh sheet each new picture starts on.

   <details><summary>Answer</summary>

   A figure window. The axes are the ruled area on that sheet; `subplot` arranges several axes areas inside one figure.

   </details>

3. <!-- q: exact id="d07bb2cb" answer="4" -->
   `subplot(2, 2, k)` arranges panels in $2$ rows by $2$ columns. How many panels does it create in total?

   <details><summary>Answer</summary>

   $4$ panels — $k$ runs $1$ to $4$ across the rows, so panel $3$ is bottom-left.

   </details>

4. <!-- q: mcq id="7779d1c6" -->
   Two `plot` calls run back to back with no `hold` between them. What should the figure show?

   - [ ] Both series, because plots always accumulate
   - [x] Only the second series — the later plot replaced the first on the same axes
   - [ ] An error, because a figure holds one plot only

   <details><summary>Answer</summary>

   Only the second. `hold on` is the spelling that keeps the axes for the next series; without it, replace is the default.

   </details>

5. <!-- q: open id="26dde093" -->
   Why is `surf(X, Y, Z)` shown here only as a labelled fragment over a computed grid, with no surface picture reproduced?

   <details><summary>Answer</summary>

   Model answer: no MATLAB or Octave exists on the authoring machine, so no real rendering could be captured honestly. What is asserted is the data — the $3$ by $3$ heights $[0\ 1\ 2;\ 1\ 2\ 3;\ 2\ 3\ 4]$ — and the rendering is left to your machine as a fragment.

   </details>

6. <!-- q: exact id="768a48d2" answer="11" -->
   The held straight line is $2x+1$ over $x = 0:1:5$. What value should it reach at $x = 5$?

   <details><summary>Answer</summary>

   $11$ — $2 \times 5 + 1$, the last entry of $[1\ 3\ 5\ 7\ 9\ 11]$ in the modelled trace.

   </details>

## Check your understanding: worked problems
<!-- bite: 21f51e33-335d-43e4-884b-a48def477ae2 -->

1. <!-- q: exact id="a6128765" answer="16" -->
   `x = 0:1:4; y = x.^2;` — what is the last value `plot(x, y)` joins, at $x = 4$?

   <details><summary>Answer</summary>

   $16$ — $4.^2 = 16$, the fifth and final point $(4, 16)$ of $[0\ 1\ 4\ 9\ 16]$.

   </details>

2. <!-- q: exact id="e2cd61b4" answer="14" -->
   A line $3x+2$ is plotted over the same $x$. What value should it reach at $x = 4$?

   <details><summary>Answer</summary>

   $14$ — $3 \times 4 + 2 = 14$ by the element-wise rule, paired with $x = 4$ as the last point.

   </details>

3. <!-- q: mcq id="e3e0543e" -->
   A `surf` fragment receives grids where `Z` is $3$ by $3$ but `X` is $3$ by $2$. What should happen, by the same-size rule?

   - [x] The drawing stops — the three grids must match in size
   - [ ] A surface with the missing column filled by extrapolating the rule
   - [ ] A flat contour instead, as a fallback

   <details><summary>Answer</summary>

   It stops. Heights pair with crossings position by position, so every grid must share one size — the two-dimensional form of `plot`'s matching-rows rule.

   </details>

4. <!-- q: open id="a3c853a7" -->
   For the height grid with rows $[0\ 1\ 2]$, $[1\ 2\ 3]$, $[2\ 3\ 4]$, state the far-corner height and how both fragments (`surf`, `contour`) would show the growth toward it.

   <details><summary>Answer</summary>

   Model answer: the far corner is $4$ ($2 + 2$, across plus down). `surf` raises the sheet toward that corner as a ramp; `contour` flattens the same growth into equal-height lines stepping $0$ to $4$ diagonally across the sheet.

   </details>

## Practice — independent task
<!-- bite: 55567019-0ec2-4981-9b6d-3267f0157a62 -->

1. Write `curve_data.m` as in Worked example 1, with the modelled table written as a comment above the plot calls. Where MATLAB or Octave is available, run it; where it is not, keep the traced table as the record.
2. Then make two single changes and re-predict each: delete the `hold on` lines (the curve should be replaced by the straight line), and switch the sheet to `subplot(2, 2, 1)` … `subplot(2, 2, 2)` (two panels, one series each). Finally, run the `surf` and `contour` fragments over the $3$ by $3$ grid where a machine allows, and check the far corner reads $4$.

**Done when** the $6$-point table $[0\ 1\ 4\ 9\ 16\ 25]$ and $[1\ 3\ 5\ 7\ 9\ 11]$ is written down with the crossing between $x = 2$ and $x = 3$ named, both single-change predictions are stated before running, and the height grid's far corner is $4$ in your own rendering or your written table.

## Tradeoffs, limits and extensions
<!-- bite: 438621cd-6ad4-4b8a-aee6-b42b7d780a63 -->

A line plot is the cheapest honest picture: matching rows in, ordered segments out, every point accountable to a computed pair. Panels (`subplot`) trade individual scale-reading for side-by-side comparison — each panel autoscales alone, so equal-looking heights can hide unequal ranges, a limit worth stating beside any multi-panel figure. Surfaces trade readability for shape: `surf` shows the ramp at a glance but hides exact heights, which is precisely what `contour`'s level lines give back flat. Both three-dimensional fragments stay fragments here for the honest reason: they need a running MATLAB to render, and their grids — asserted in the model — are what any rendering must consume.

## Before moving on
<!-- bite: 5566644c-c874-4f73-a354-efb76e55fd84 -->

Computed rows became a $6$-point curve on ruled axes, a second line held beside it, panels arranged by `subplot`, and a $3$ by $3$ height grid read both raised and flat — every value traced from the previous lesson's operators before any drawing was asked for. The core language work, saved files, matrices and pictures, is in hand.

**Next:** [[languages/11-matlab/05-toolboxes|05 — Toolboxes]] — because the add-on collections engineers reach for most now sit on top of everything built here: files, matrices and plots.

## Related
<!-- bite: 1e0f14cd-52e5-400f-836e-e7261e33784c -->

- [[languages/11-matlab/03-programming-in-matlab|03 — Programming in MATLAB]] — the ranges and element-wise operators that computed this data
- [[languages/11-matlab/index|MATLAB]] — the subject page, with the route through all seven lessons

## About this lesson
<!-- bite: 9ed5a5db-cdf1-4153-b9ca-3d2e7fa41c39 -->

- **Not run yet:** no MATLAB and no Octave exist on the authoring machine (one bounded recheck: `which matlab octave` found nothing; `/usr/local/MATLAB` and `/opt/matlab*` do not exist; nothing was installed or downloaded), and numpy is absent, so every plot call above is a labelled fragment and every plotted value was computed in pure Python and modelled in `scripts/diagrams/matlab_course.py` — curve $[0\ 1\ 4\ 9\ 16\ 25]$ over $x$ $0$ to $5$, held line $[1\ 3\ 5\ 7\ 9\ 11]$, uneven data $4$ points, surface heights $[0\ 1\ 2;\ 1\ 2\ 3;\ 2\ 3\ 4]$ with far corner $4$, $4$ subplot panels, $2$ held lines — asserted there before drawing, not observed MATLAB behaviour. The curve picture was drawn with `svgkit` primitives (`Svg` axes, path and circles) from that modelled data, choosing primitives over graphviz because a computed curve is data, not a flowchart; `surf` and `contour` renderings are fragments whose data alone is modelled. A LIVE-style queue entry for this subject puts the first real MATLAB or Octave run of these fragments first among [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]–[[languages/11-matlab/04-visualisation|lesson 04]]'s risks, ahead of any surface-rendering check.
- **Level:** Beginner. Part of [[languages/11-matlab/index|MATLAB]]: figure, axes, line plots of computed data, `surf` and `contour` fragments, `subplot` and `hold`.
- **Sources:** planned from the SSG 340 (Technical Computing Laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
