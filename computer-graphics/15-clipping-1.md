---
id: d3aa1d26-fea6-4054-b58c-68c2c6cd88e4
---

# Clipping 1: Region Codes and Cohen–Sutherland

**Clipping is cutting away every part of a picture that falls outside the area being shown, before it gets drawn.**

## Before you start
<!-- bite: 3ecde42b-45e9-4619-9022-f3b67694ccde -->

You can find the slope $m$ of a line from its two end points ([[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing 1]]), and you have applied matrices to points in [[computer-graphics/14-2d-and-3d-transformations-1|Transformations 1]], so you have already seen corners land outside the window.

**After this lesson you will be able to:**
1. Code any point with its 4-bit Top, Bottom, Right, Left region code, and say why a point on the edge codes as 0000.
2. Classify a line as visible, non-visible or needing clipping from the OR and AND tests on its two codes.
3. Clip a line by hand through the Cohen–Sutherland loop — including several cuts on one line, and a near-corner line that clips once and is then rejected.
4. Run the `cohen_sutherland` check below, and explain how midpoint subdivision finds the same crossings by halving instead of by slope.

## What clipping is
<!-- bite: 7a469752-13bd-4725-91dd-2586389de84d -->

Transformed shapes can land partly outside the window. How does the computer cut those parts away before drawing? You see clipping all the time. When you zoom into a map on your phone, the roads that run off the edge of the screen are clipped so the computer does not waste time drawing them. This lesson does it with region codes; [[computer-graphics/16-clipping-2|Clipping 2]] does it with a parameter $t$.

Next: an everyday picture, then the words you need.

## Think of it like this
<!-- bite: f8dd9604-dabf-4b4b-83ee-e5b1219e77e6 -->

You're looking at a big drawing through a small window cut in a piece of card. Only what shows through the hole matters, so before you bother tracing anything, you throw away the parts outside the hole. Some lines are completely inside (keep them), some are completely off to one side (bin them without a thought), and only the ones that poke through the edge of the hole need scissors.

**Where the analogy stops working.** A line can pass *near* a corner of the window without going through it. By eye you'd spot that instantly; the algorithm may have to cut it once or twice before it can prove nothing is left.

## Terms used in clipping
<!-- bite: bcc2d02e-c333-4576-82c4-2f431e65aaae -->

1. **Clipping**: This is the removal of objects, lines or parts of lines that lie outside the viewing window, before the view is drawn. It saves work and guarantees only the visible part is drawn. Zooming a map clips the roads that run off the edge of the screen.
2. **Clipping window**: This is also known as the **window**. This is the rectangle with edges $xw_{min}$, $xw_{max}$, $yw_{min}$ and $yw_{max}$ that the picture is clipped to. A window from $(2, 2)$ to $(8, 6)$ has $xw_{min} = 2$, $xw_{max} = 8$, $yw_{min} = 2$ and $yw_{max} = 6$.
3. **Region code**: This is also known as an **outcode**. This is the 4-bit code that says which side(s) of the window a point is beyond, in the order Top, Bottom, Right, Left. The point $(0, 8)$ against the window above is past the top and past the left, so its code is 1001.

## More terms used in clipping
<!-- bite: 0f9d69c2-630a-4255-8462-b3318a46fe7c -->

Three more words the loop below uses in every round:

4. **Trivial accept**: This is keeping a whole line without calculation, because both its end points are inside. Its two codes are both 0000, so the line is drawn exactly as given.
5. **Trivial reject**: This is discarding a whole line without calculation, because both end points are beyond the same edge. The shared 1 bit in the two codes is what proves the whole line is outside.
6. **Intersection point**: This is the point where a line crosses a window edge. After a cut, the intersection replaces the outside end point, and the clipped line runs to it instead.
7. **Midpoint subdivision**: This is finding those same intersection points by repeatedly halving a line, instead of computing where it crosses an edge from its slope. It needs only additions and halving, which is why it suits hardware.

## 1. Point clipping
<!-- bite: 38b5f364-2d9d-4033-9539-c07045aeaa79 -->

**A point is kept only if it is inside the window in both directions.** If either condition fails, it is removed — and a point exactly on an edge or a corner is kept, because both tests use $\le$:

$$xw_{min} \le x \le xw_{max} \qquad\text{and}\qquad yw_{min} \le y \le yw_{max}$$

Other kinds of clipping exist too: line, polygon, curve and text clipping. Lines are the next question, because a line can be partly in and partly out — there is no single kept-or-removed answer for the whole line.

## Seeing point clipping
<!-- bite: 25acd98d-02fb-487a-8793-976af17c2a3d -->

![Point clipping against the window x from 10 to 50, y from 10 to 40. A (20, 30) is inside and kept. D (50, 40) is on the corner and kept, because the tests use less-than-or-equal. B (60, 20) fails x ≤ 50, C (30, 5) fails y ≥ 10, and E (5, 45) fails both, so all three are removed](images/sweep-point-clipping.svg)

Both tests must pass. A and D are kept (D sits on the corner, and the tests use $\le$); B, C and E each fail at least one, so they are removed.

## 2. The three classes of line
<!-- bite: 77af227a-cb0f-47ee-b28c-de67753ccd65 -->

Every line falls into exactly one of three classes:

1. **Visible** — both end points inside the window. Drawn as is.
2. **Non-visible** — the whole line is outside. Rejected. A *sufficient* condition is that both end points are beyond the same side ($x_1, x_2 > xw_{max}$; or both $< xw_{min}$; or both $> yw_{max}$; or both $< yw_{min}$) — though a line can also be wholly outside without that holding, as worked example 4 will show.
3. **Partially visible** (the clipping case) — neither of the above. This is where an algorithm is needed.

The algorithms covered: **Cohen–Sutherland** and **midpoint subdivision** here, **Cyrus–Beck** and **Liang–Barsky** in [[computer-graphics/16-clipping-2|Clipping 2]]. Cohen–Sutherland is built so the first two classes cost almost nothing: that is what the region codes are for.

## Seeing the three classes
<!-- bite: c0cf0a98-c72a-4c1b-9dbe-41a267056066 -->

![The three classes of line against the window x from 2 to 8, y from 2 to 6. The green line from (3, 3) to (6, 5) has both ends inside with code 0000, so it is drawn as is. The red dashed line from (0, 0) to (1, 5) has both ends past the left edge, codes 0101 and 0001, so it is rejected at once. The grey dashed line from (0, 4) to (6, 8) has ends out on different sides, codes 0001 and 1000, so it is clipped and the orange part from (2, 5.33) to (3, 6) is kept](images/sweep-clip-classes.svg)

One line of each class, all against the same window. Only the grey one needs scissors — and worked examples 2 and 3 now settle the green and grey lines properly, with codes.

## 3. Cohen–Sutherland
<!-- bite: dfd1f1be-49e4-41ca-a2d5-ac75917a847f -->

Cohen–Sutherland gives each end point a code that says where it is, uses the codes to keep or bin most lines at once, and only cuts the rest. It has two steps: the codes, then the loop.

## Cohen–Sutherland step 1: region codes
<!-- bite: 72ffa0c3-de59-4163-98b9-60ce1760a88a -->

**The window and the lines extending its edges split the plane into 9 regions.** Each gets a 4-bit code, in the order **Top, Bottom, Right, Left** (TBRL). A bit is 1 when the point is beyond that edge:

1. **Top** is 1 if $y > yw_{max}$.
2. **Bottom** is 1 if $y < yw_{min}$.
3. **Right** is 1 if $x > xw_{max}$.
4. **Left** is 1 if $x < xw_{min}$.

In words: test the point against the four edges, one bit per edge that fails. Inside is 0000 — and so is on the edge, because the tests are strict ($>$ and $<$), which is the same $\le$ rule as point clipping above.

## Seeing the nine regions
<!-- bite: 1d319cc5-c4d2-4a93-9587-de7d3cde89be -->

The same nine regions the codes name, drawn as boxes:

![The clipping window in the middle with code 0000, surrounded by eight regions labelled with their four-bit Top, Bottom, Right, Left codes.](images/cohen-sutherland-region-codes.svg)

The centre box is the window itself. The eight boxes around it are the corner and edge regions a point can fall into, and the code is just their label.

## Worked example 1: coding points, including past a corner
<!-- bite: 018b600e-8cea-49ba-b788-179420f270e9 -->

Coding a point is four yes/no tests. Here they are, one bit at a time, against the window from $(2, 2)$ to $(8, 6)$.

**Formula.** Top bit is 1 if $y > yw_{max}$; Bottom if $y < yw_{min}$; Right if $x > xw_{max}$; Left if $x < xw_{min}$.

**Knowns:** $xw_{min} = 2$, $xw_{max} = 8$, $yw_{min} = 2$, $yw_{max} = 6$, and the points $(5, 4)$, $(8, 6)$ and $(0, 8)$.

**Unknowns:** the code of each point $= ?$

## Worked example 1 continued: the four tests
<!-- bite: 4ac94b6e-eff7-4cde-9880-35517c46e163 -->

Now run the four tests on each point, Top, Bottom, Right, Left:

**Put in the values.**

| Point | Top: $y > 6$? | Bottom: $y < 2$? | Right: $x > 8$? | Left: $x < 2$? | Code |
|---|---|---|---|---|---|
| (5, 4) | No | No | No | No | **0000** |
| (8, 6) | No, $6 > 6$ is false | No | No, $8 > 8$ is false | No | **0000** |
| (0, 8) | Yes | No | No | Yes | **1001** |

$(5, 4)$ is inside. $(8, 6)$ sits exactly on the corner, and because the tests are strict it codes as inside too — on the edge counts as in. $(0, 8)$ is past two edges at once, top and left, so it gets *two* 1 bits: corner regions are exactly the points that fail two tests. That is the whole coding step — the loop below is where codes start paying for themselves.

## Cohen–Sutherland step 2: the loop
<!-- bite: 402ffb14-c38c-4086-ae11-cb5df05f3b50 -->

1. Compute codes $r_1$, $r_2$ for the end points.
2. **If $r_1 \mathbin{\text{OR}} r_2 = 0000$** — both inside — **accept** the whole line. Stop.
3. **Else if $r_1 \mathbin{\text{AND}} r_2 \ne 0000$** — both beyond the same edge — **reject** the whole line. Stop.

## Cohen–Sutherland step 2 continued: the clip case
<!-- bite: 4498cc80-6124-452b-9b0f-277d8130320e -->

If neither test settles the line, part of it may still be inside, so we cut:

4. **Otherwise** (AND is 0000 but the line was not accepted) part of the line **may** be inside, so clip:
   1. Pick an end point that is outside (code not 0000).
   2. Find where the line crosses the edge named by a 1 bit in that code.
   3. **Replace that end point with the intersection and recompute its code.**
   4. Go back to step 2.

> **"AND = 0000" means the line *may* be inside, not that it is.** A line can pass near a corner without entering; it gets clipped once or twice and then rejected when the new end point's code still shows it outside.

Step 4 needs the crossing point, so that comes next — then the loop gets its first three lines in worked examples 2 to 4.

## Cohen–Sutherland: intersection formulas
<!-- bite: b6cfa79c-d7c1-4396-b06b-8fd29ecb494a -->

In words: cutting at a left or right edge fixes $x$, so you work out $y$ from the slope; cutting at a top or bottom edge fixes $y$, so you work out $x$. With slope $m = \frac{y_1 - y_0}{x_1 - x_0}$, taking the outside end point $(x_1, y_1)$:

| Edge cut | Fixed | The other coordinate |
|---|---|---|
| Top | $y = yw_{max}$ | $x = x_1 + (yw_{max} - y_1)/m$ |
| Bottom | $y = yw_{min}$ | $x = x_1 + (yw_{min} - y_1)/m$ |
| Right | $x = xw_{max}$ | $y = y_1 + m(xw_{max} - x_1)$ |
| Left | $x = xw_{min}$ | $y = y_1 + m(xw_{min} - x_1)$ |

One warning before these get used: the Top and Bottom formulas divide by $m$. A **vertical line has no slope** — $x_1 - x_0 = 0$, so $m$ does not exist. For a vertical line you never cut at Left or Right (both ends share the same $x$, so the line is accepted or rejected, never clipped there), and cutting at Top or Bottom leaves $x$ unchanged. Hold that thought; a quiz question at the end is exactly this case.

## Worked example 2: accept and reject without cutting
<!-- bite: 0575e23c-85ee-4fec-8602-deccecb0ae3b -->

Three lines against the same window as worked example 1, from $(2, 2)$ to $(8, 6)$ — the green and red lines from the three-classes picture, plus the grey one. The first two settle at step 2 or 3 of the loop, before any cutting.

**Formula.** Accept if $r_1 \mathbin{\text{OR}} r_2 = 0000$; reject if $r_1 \mathbin{\text{AND}} r_2 \ne 0000$; otherwise clip.

**Knowns:** the lines $(3,3)$–$(6,5)$, $(0,0)$–$(1,5)$ and $(0,4)$–$(6,8)$, with codes from the four tests in worked example 1.

**Unknowns:** each line's OR, AND and outcome $= ?$

## Worked example 2 continued: the three verdicts
<!-- bite: f869a056-d129-4e55-b32a-a498024d329c -->

Run the two tests on each line:

**Put in the values:**

| Line | Codes | OR | AND | Result |
|---|---|---|---|---|
| (3, 3) to (6, 5) | 0000, 0000 | 0000 | 0000 | **Accept as is** |
| (0, 0) to (1, 5) | 0101, 0001 | 0101 | 0001 | **Reject** |
| (0, 4) to (6, 8) | 0001, 1000 | 1001 | 0000 | **Clip** |

The first line never reaches a formula — both codes are 0000, so it is drawn untouched. The second shares the Left bit (AND = 0001), so the whole line is past the left edge and is binned at once, again with no intersection worked out. Only the third line earns any cutting, and it is next. In a drawing where most lines are clearly in or clearly out — a CAD plan, a map at one zoom level — nearly every line ends here, at the cost of eight comparisons.

## Worked example 3: clipping both ends, once each
<!-- bite: 05f0e785-01b7-4921-8bdf-de8dd9aa08ad -->

The grey line from the picture: $(0, 4)$ to $(6, 8)$ against the window from $(2, 2)$ to $(8, 6)$. Its codes are 0001 and 1000, so the loop goes to step 4.

**Formula.** $m = \frac{y_1 - y_0}{x_1 - x_0}$. Left cut: $x = xw_{min}$, then $y = y_1 + m(xw_{min} - x_1)$. Top cut: $y = yw_{max}$, then $x = x_1 + (yw_{max} - y_1)/m$.

**Knowns:** the start $(0, 4)$ is past Left (code 0001), the end $(6, 8)$ is past Top (code 1000), and $xw_{min} = 2$, $yw_{max} = 6$.

**Unknowns:** the slope $m = ?$, the two intersection points $= ?$, then the final codes $= ?$

## Worked example 3 continued: the first cut
<!-- bite: c06abfdf-103b-4636-b413-74ab11282196 -->

First the slope, then the cut at the left edge $x = 2$, starting from $(0, 4)$:

**Put in the values — first cut.**

$$m = \frac{8 - 4}{6 - 0} = \frac{4}{6} = \frac{2}{3}$$

$$y = 4 + \frac{2}{3}(2 - 0) = 4 + \frac{4}{3} = \mathbf{5.33}$$

New start point $(2, 5.33)$; recoding it gives 0000, because $x = 2$ and $2 \le y \le 6$ both hold. One end is in. The other is still out, so the loop comes round again — that is the next bite.

## Worked example 3 continued: the second cut, then accept
<!-- bite: 55d1bf64-490a-4795-9c38-5aff7b776623 -->

**Put in the values — second cut.** The end point $(6, 8)$ has code 1000, past Top, so cut at $y = 6$:

$$x = 6 + \frac{6 - 8}{2/3} = 6 - 3 = \mathbf{3}$$

New end point $(3, 6)$, code 0000. Now both codes are 0000, the OR test accepts, and the loop stops:

**Clipped line: $(2, 5.33)$ to $(3, 6)$** — the short red segment in the picture below. Two cuts, one per end, and notice the method found this line's crossings exactly, with no trial and error. [[computer-graphics/16-clipping-2|Clipping 2]] redoes this same line with Liang–Barsky and lands on the same two points.

## Seeing worked example 3
<!-- bite: 8a863ef5-4f52-4a5c-8481-f60647d7234c -->

![Clipping the line from (0, 4) to (6, 8) against the window x from 2 to 8, y from 2 to 6. The start (0, 4) has code 0001 and the end (6, 8) has code 1000. Cut at the left edge gives (2, 5.33) and cut at the top edge gives (3, 6), both code 0000, so the kept part runs from (2, 5.33) to (3, 6).](images/clip-worked-example.svg)

Grey dashed is the line as given; red is what survives. The surviving segment is short because the line only clips the window's top-left corner region — most of it was outside.

## Worked example 4: the near-corner line that clips, then rejects
<!-- bite: 04d1dd35-d910-45fc-a2a4-5ffacb135322 -->

Not every "may be inside" line is inside. This one passes near the window's bottom-left corner without entering, and the loop only proves that after one cut. Window from $(4, 4)$ to $(10, 8)$; line $(1, 5)$ to $(4, 1)$.

**Formula.** $m = \frac{y_1 - y_0}{x_1 - x_0}$, then the Left cut $y = y_1 + m(xw_{min} - x_1)$, then recompute the code and test OR and AND again.

**Knowns:** codes 0001 for $(1, 5)$ and 0100 for $(4, 1)$, so AND = 0000 — the line *may* be inside. It is not accepted, so we clip.

**Unknowns:** the intersection, its new code, and the final outcome $= ?$

## Worked example 4 continued: one cut, then reject
<!-- bite: 1cd1611f-6966-4a9a-8c80-6cf6e9c1081e -->

Put the values in — just one cut, then the tests again:

**Put in the values:**

$$m = \frac{1 - 5}{4 - 1} = -\frac{4}{3}$$

Cut the start at the left edge $x = 4$:

$$y = 5 + \left(-\frac{4}{3}\right)(4 - 1) = 5 - 4 = \mathbf{1}$$

The new start point is $(4, 1)$. Recode it: $x = 4$ is on the edge, so Left is 0 — but $y = 1 < 4$, so Bottom is 1: code **0100**. Now *both* end points have the Bottom bit set, AND $\ne$ 0000, and the loop **rejects the line**. Its visible part is empty.

The conclusion "invisible" is right, but the AND test could not reject it at once — that took one cut. In an exam, show that cut: it is the difference between knowing the answer and showing the method. The picture below is the same line, and the sketch question at the end asks you to draw it yourself.

## Seeing the near-corner line
<!-- bite: 551e1841-034a-4abf-9314-e0bbfa851d7e -->

![A line from (1, 5) to (4, 1) passing near the bottom-left corner (4, 4) of the window x from 4 to 10, y from 4 to 8, without entering it. Clipping the left end at x = 4 gives (4, 1) in orange, code 0100; now both end points have the Bottom bit set, so the line is rejected and nothing is kept](images/sweep-clip-corner-reject.svg)

The grey line slides past the corner $(4, 4)$ just below it. The orange dot is the one cut the algorithm made before it could prove the miss.

## Worked example 5: several clips on one line
<!-- bite: 55cbce49-3bd6-4e32-a594-3e05e1ec7328 -->

Sometimes one end point needs the loop to come round more than once. Window from $(2, 2)$ to $(12, 8)$; line $(-1, 5)$ to $(15, 11)$, codes 0001 and 1010 — the right end is past *two* edges, Top and Right.

**Formula.** $m = \frac{y_1 - y_0}{x_1 - x_0}$; Left cut $y = y_1 + m(xw_{min} - x_1)$; Top cut $x = x_1 + (yw_{max} - y_1)/m$; recompute and retest after every cut.

**Knowns:** the start $(-1, 5)$ is past Left only (code 0001), the end $(15, 11)$ is past Top and Right (code 1010), and $xw_{min} = 2$, $yw_{max} = 8$.

**Unknowns:** the slope $m = ?$, each cut in order, and the accepted segment $= ?$

## Worked example 5 continued: cut, recompute, cut again
<!-- bite: 20ad9638-ff2b-40e1-8d8c-98ffc492a92c -->

Work the cuts in order, recoding after each one:

**Put in the values:**

$$m = \frac{11 - 5}{15 - (-1)} = \frac{6}{16} = \frac{3}{8}$$

| Step | What happens | Codes now |
|---|---|---|
| 0 | Start $(-1, 5)$, end $(15, 11)$ | 0001, 1010 — clip |
| 1 | Cut start at Left, $x = 2$: $y = 5 + \tfrac38(2 - (-1)) = 5 + \tfrac98 = 6.125$ → $(2, 6.125)$ | 0000, 1010 — still clip |
| 2 | Cut end at Top, $y = 8$: $x = 15 + (8 - 11)/\tfrac38 = 15 - 8 = 7$ → $(7, 8)$ | 0000, 0000 — **accept** |

**Clipped line: $(2, 6.125)$ to $(7, 8)$.** That shows why it is a loop: after the Left clip the line is still not accepted, because the other end point is beyond both Top and Right and needs its own clip. **Recompute the code after every clip, and keep going until accept or reject.** Testing the bits in a different order gives the same final line. The falling line $(0, 10)$ to $(14, -2)$ on this same window works the same way — $m = -6/7$, Top cut $(2.33, 8)$, Bottom cut $(9.33, 2)$ — and the practice tasks include lines like it.

## Seeing the several-clips line
<!-- bite: 55144ef8-7f04-4db5-bbe2-138b546bc231 -->

![Clipping the line from (-1, 5) to (15, 11) against the window x from 2 to 12, y from 2 to 8. The start (-1, 5) has code 0001 and the end (15, 11) has code 1010. Cutting at the left edge gives (2, 6.125), still leaving the other end past Top and Right, so cutting at the top edge gives (7, 8). Both new end points code 0000, and the kept part runs from (2, 6.125) to (7, 8).](images/sweep-clip-several.svg)

Two orange cuts, one at each end. The green segment between them is all that survives.

## 4. Midpoint subdivision
<!-- bite: b9fe626d-ecb9-434e-bfea-c2b8092ce421 -->

**Do Cohen–Sutherland's accept/reject tests, but find the intersection by repeated halving instead of the slope formula.** It needs only additions and division by 2 (a shift), which is why it suits hardware.

1. Compute codes. OR = 0000 → accept. AND ≠ 0000 → reject.
2. Otherwise find the midpoint $M = \left(\frac{x_1 + x_2}{2}, \frac{y_1 + y_2}{2}\right)$ and treat $P_1M$ and $MP_2$ as separate lines. Repeat on each.
3. Stop splitting a piece when it is shorter than about a pixel — it is then a point, accepted or rejected by its own code.
4. The visible pieces join into the clipped line; the outermost accepted end points are the clipped end points.

On the worked example 3 line it converges to about $(2, 5.33)$ and $(3, 6)$ — matching the slope method, as the trace below shows on the same line.

## Worked example 6: midpoint subdivision, level by level
<!-- bite: 72a35768-c807-4152-81b4-1491240ceec5 -->

Same line, same window: $(0, 4)$ to $(6, 8)$ against $(2, 2)$ to $(8, 6)$, codes 0001 and 1000. No slope this time — just midpoints and codes.

**Formula.** $M = \left(\frac{x_1 + x_2}{2}, \frac{y_1 + y_2}{2}\right)$ for the midpoint of each piece that is neither accepted nor rejected; a piece is accepted if its codes OR to 0000, rejected if they AND to anything non-zero.

**Knowns:** the whole line, codes 0001 and 1000, so it splits.

**Unknowns:** the midpoints at each level, which pieces survive, and the visible end points $= ?$

## Worked example 6 continued: the levels
<!-- bite: d647413a-54bf-41b3-8a28-e22b983a0b80 -->

Halve, code, and judge each piece — level by level:

**Put in the values.** Level 1 splits the line in half; level 2 splits each half; and so on:

| Level | New midpoint(s) | Piece verdicts |
|---|---|---|
| 1 | $M = \left(\frac{0 + 6}{2}, \frac{4 + 8}{2}\right) = (3, 6)$, code 0000, on the top edge | $(0,4)$–$(3,6)$: 0001, 0000 — split. $(3,6)$–$(6,8)$: 0000, 1000 — split |
| 2 | $(1.5, 5)$ and $(4.5, 7)$ | $(0,4)$–$(1.5,5)$: both Left — **reject whole**. $(1.5,5)$–$(3,6)$: split. $(3,6)$–$(4.5,7)$: split. $(4.5,7)$–$(6,8)$: both Top — **reject whole** |
| 3 | $(2.25, 5.5)$ between $(1.5, 5)$ and $(3, 6)$ | $(2.25,5.5)$–$(3,6)$: both 0000 — **accept**. Its neighbours still split |

Keep halving the two "split" pieces and the accepted pieces close in on $(2, 5.33)$ to $(3, 6)$ — the $(3, 6)$ end was found exactly at level 1, because the first midpoint happened to land on the top edge. The left end is approached from inside: accepted pieces reach $(2.25, 5.5)$, then closer, and the outermost accepted end points are the clipped line's ends to within a pixel. That is the trade: no division by a slope anywhere, at the price of many small pieces instead of two exact cuts.

## Seeing midpoint subdivision
<!-- bite: 54ad9988-7021-4800-bcdc-f9d162d1c5e6 -->

![Midpoint subdivision of the line from (0, 4) to (6, 8) against the window x from 2 to 8, y from 2 to 6. Halving once gives the midpoint (3, 6) on the top edge, in orange. Halving again gives (1.5, 5) and (4.5, 7); the end pieces are rejected whole because both their end points share a bit. The green piece from (2.25, 5.5) to (3, 6) is the first with both ends inside, and further halving closes in on (2, 5.33) to (3, 6), the Cohen-Sutherland answer.](images/sweep-clip-midpoint.svg)

Each dot is a midpoint the algorithm computed. The end pieces die whole at level 2, exactly as the table says.

## Runnable check
<!-- bite: b98af976-2ca3-41f6-a830-f4bb42d2f439 -->

The whole loop, written out. It cuts by the fraction $t$ along the segment from the outside end point to the other end — the same crossing the slope formulas give, written so that a vertical line never divides by $m$:

```python
# cohen_sutherland.py — run: python3 cohen_sutherland.py
TOP, BOTTOM, RIGHT, LEFT = 8, 4, 2, 1        # the four bits, in TBRL order


def region_code(x, y, xmin, ymin, xmax, ymax):
    code = 0
    if y > ymax:
        code |= TOP
    if y < ymin:
        code |= BOTTOM
    if x > xmax:
        code |= RIGHT
    if x < xmin:
        code |= LEFT
    return code


def cohen_sutherland(x0, y0, x1, y1, xmin, ymin, xmax, ymax):
    while True:
        c0 = region_code(x0, y0, xmin, ymin, xmax, ymax)
        c1 = region_code(x1, y1, xmin, ymin, xmax, ymax)
        if c0 | c1 == 0:
            return (x0, y0), (x1, y1)         # both inside: accept
        if c0 & c1:
            return None                       # both past the same edge: reject
        # One end point is outside. Cut it at the edge its first set bit names.
        # (xc, yc) is that end point, (xo, yo) the other one; t is the fraction
        # of the way from (xc, yc) to (xo, yo) where the edge is crossed.
        if c0:
            code, xc, yc, xo, yo = c0, x0, y0, x1, y1
        else:
            code, xc, yc, xo, yo = c1, x1, y1, x0, y0
        if code & TOP:
            t = (ymax - yc) / (yo - yc)
        elif code & BOTTOM:
            t = (ymin - yc) / (yo - yc)
        elif code & RIGHT:
            t = (xmax - xc) / (xo - xc)
        else:
            t = (xmin - xc) / (xo - xc)
        nx, ny = xc + t * (xo - xc), yc + t * (yo - yc)
        if c0:
            x0, y0 = nx, ny
        else:
            x1, y1 = nx, ny
        # then loop: recompute both codes and test again


print(cohen_sutherland(0, 4, 6, 8, 2, 2, 8, 6))      # ((2.0, 5.333...), (3.0, 6.0))
print(cohen_sutherland(7, 9, 11, 4, 4, 4, 10, 8))    # ((7.8, 8.0), (10.0, 5.25))
print(cohen_sutherland(1, 5, 4, 1, 4, 4, 10, 8))     # None (clips once, then rejects)
print(cohen_sutherland(5, 0, 5, 12, 0, 2, 10, 8))    # ((5.0, 2.0), (5.0, 8.0)) vertical line
```

Save it as `cohen_sutherland.py` and run `python3 cohen_sutherland.py`. You should see the worked example 3 line clipped to $(2, 5.33)$–$(3, 6)$, the line $(7, 9)$–$(11, 4)$ clipped to $(7.8, 8)$–$(10, 5.25)$ against its window, `None` for the near-corner line of worked example 4, and the vertical line $(5, 0)$–$(5, 12)$ clipped to $(5, 2)$–$(5, 8)$ — the case the slope formulas cannot even start on.

## Common pitfalls
<!-- bite: a01a82f9-a8b6-4bc9-b127-0d120443bf2c -->

1. **Treating AND = 0000 as "visible".** It is "maybe". The near-corner line of worked example 4 has AND = 0000 and nothing of it is visible.
2. **Forgetting to recompute the code** after each clip. Stale codes accept lines that should be rejected and cut at the wrong edge.
3. **Garbled point-clipping conditions.** Both $xw_{min} \le x \le xw_{max}$ *and* $yw_{min} \le y \le yw_{max}$ must hold.
4. **Bits in the wrong order.** The order is Top, Bottom, Right, Left. Writing them in another order gives a different code for the same point.
5. **Using the wrong intersection formula for the edge.** Top and Bottom cuts fix $y$ and solve for $x$; Left and Right cuts fix $x$ and solve for $y$. Swapping them puts the crossing on the wrong edge line entirely.
6. **Dividing by $m$ on a vertical line.** There is no $m$. A vertical line keeps its $x$; its Top and Bottom cuts are $(x, yw_{min})$ and $(x, yw_{max})$ outright.

## Limits: what repeated cutting costs
<!-- bite: 0adb3cef-d2d7-4381-b080-23a06e222036 -->

- **Near-corner lines pay before they are rejected.** A line that slips past a corner, as in worked example 4, costs a cut and a recode before the AND test can bin it — and a line that runs diagonally past a corner can need a cut at each end. This is the method's known worst case, and it is why [[computer-graphics/16-clipping-2|Clipping 2]]'s parametric methods, which find both ends in one pass, exist.
- **Rectangles only.** Four bits buy exactly four edges. A triangular or otherwise shaped window, and the six-plane 3D frustum, need the methods in Clipping 2 (the frustum extends the same loop with a 6-bit code, but the hand method taught here is for the rectangle).
- **Midpoint subdivision is approximate and slow to converge.** It never computes the crossing exactly; it stops when pieces are about a pixel long. The slope method is exact in one cut per edge but needs a division — hardware prefers many cheap halvings, hand work prefers the formula.
- **Clipping is not drawing.** The clipped segment still has to be turned into pixels by the line-drawing methods of [[computer-graphics/03-line-drawing-and-antialiasing-1|lesson 03]]–[[computer-graphics/06-line-drawing-and-antialiasing-4|lesson 06]]. Clipping only replaces the end points and decides what is worth drawing at all.

## Check your understanding
<!-- bite: c81c538a-60f5-426d-86d3-f8c28d2c1134 -->

Try each one before you open the answer.

1. <!-- q: gap id="bbf09d56" answers="1001;0110" -->
   Fill in the gaps. Against the window [2,12] × [2,8], with bits in TBRL order, the region code of (1, 9) is ___ and of (13, 1) is ___.

   <details><summary>Answer</summary>

   (1, 9) is Top and Left: 1001. (13, 1) is Bottom and Right: 0110.

   </details>

2. <!-- q: mcq id="3cadc905" -->
   Against the window [2,12] × [2,8], the line from (1, 9) to (13, 1) has codes 1001 and 0110, which AND to 0000. Can the line be trivially rejected?

   - [ ] Yes, AND = 0000 means reject
   - [x] No, AND = 0000 means it may be inside, so it needs clipping

   <details><summary>Answer</summary>

   No — it needs clipping (and here it does cross the window). Reject only when AND ≠ 0000, and accept only when OR = 0000.

   </details>

3. <!-- q: mcq id="e759d081" -->
   In Cohen–Sutherland, what must you do after replacing an end point with an intersection?

   - [x] Recompute its region code and test again
   - [ ] Accept the line
   - [ ] Move on to the other end point without testing

   <details><summary>Answer</summary>

   Recompute its code and loop until accept or reject. Forgetting this is a common mistake.

   </details>

4. <!-- q: mcq id="f574a852" -->
   Why does midpoint subdivision suit hardware better than the slope formulas?

   - [x] It only adds coordinates and halves them — no division by a slope
   - [ ] It needs fewer lines of code
   - [ ] It finds the crossing exactly in one step

   <details><summary>Answer</summary>

   Each halving is an addition and a division by 2 (a shift in binary), with no slope division at all. It is not exact in one step — it converges over several levels, which is the price it pays.

   </details>

## Check your understanding: worked problems
<!-- bite: 1dc030db-7e90-4893-8181-8454d5a6d608 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="82246d79" answers="0010;1001" -->
   Fill in the gaps. Window [0, 10] × [0, 10], bits in TBRL order. The region code of (12, 5) is ___ and of (−3, 15) is ___.

   <details><summary>Answer</summary>

   (12, 5) is only beyond the right edge: 0010. (−3, 15) is above and to the left: 1001.

   </details>

2. <!-- q: exact id="3b4df1f9" answer="6" -->
   Cohen–Sutherland clips the line (2, 2) to (12, 7) against the right edge x = 10. What is y at the intersection?

   <details><summary>Answer</summary>

   6. m = 5/10 = 0.5, so y = 2 + 0.5 × (10 − 2) = 6. The new end point is (10, 6).

   </details>

3. <!-- q: exact id="da5e4df7" answer="5" -->
   The vertical line from (5, 0) to (5, 12) is clipped against the window [0, 10] × [2, 8] at the top edge y = 8. What is x at the intersection?

   <details><summary>Answer</summary>

   5. A vertical line has no slope, so there is no division to do: every point on it has x = 5, and the top cut is simply (5, 8). The slope formula $x = x_1 + (yw_{max} - y_1)/m$ cannot be used here at all.

   </details>

4. <!-- q: grid id="602dbd79" cols="9" rows="5" answer="2,1 3,2 4,2 5,3 6,3" line="0,0 8,4" axes="true" -->
   Bresenham draws (0, 0) to (8, 4), lighting (0,0) (1,1) (2,1) (3,2) (4,2) (5,3) (6,3) (7,4) (8,4). The window is 2 ≤ x ≤ 6. Light only the pixels that survive clipping.

   <details><summary>Answer</summary>

   (2,1) (3,2) (4,2) (5,3) (6,3). Point clipping keeps a pixel only if it is inside the window: here, x from 2 to 6.

   </details>

5. <!-- q: points id="acb6faa1" xmin="-2" xmax="16" ymin="1" ymax="12" step="1" answer="2,6.125 7,8" labels="A',B'" tolerance="0.2" ghost="2,2 12,2 12,8 2,8" polygon="true" -->
   The window (shown faintly) is [2, 12] × [2, 8]. Clip the line from (-1, 5) to (15, 11) with Cohen–Sutherland, and place the two end points of the visible part: the left cut A' first, then the top cut B'.

   <details><summary>Answer</summary>

   A' is (2, 6.125) and B' is (7, 8). m = 6/16 = 3/8. The left cut at x = 2 gives y = 5 + 3/8 × 3 = 6.125. The other end is still past Top and Right, so cut at y = 8: x = 15 + (8 − 11)/(3/8) = 7. Both codes are then 0000, so the visible part runs from A' to B'.

   </details>

6. <!-- q: sketch id="cedcda9b" -->
   The window is [4, 10] × [4, 8] and the line runs from (1, 5) to (4, 1). Sketch the window and the line on the same axes, mark the one cut Cohen–Sutherland makes before rejecting the line, and label its code. Say why the line is rejected.

   <details><summary>Answer</summary>

   ![Line from (1, 5) to (4, 1) passing near the corner (4, 4) of the window x from 4 to 10, y from 4 to 8 without entering it. The one cut, at x = 4, gives (4, 1) with code 0100; now both end points have the Bottom bit set, so the line is rejected.](images/sweep-clip-corner-reject.svg)

   What to check:
   - The window (4, 4) to (10, 8) is drawn, and the line passes *below* its bottom-left corner — nothing of the line is inside.
   - The cut point (4, 1) is marked on the line x = 4, below the window, and labelled with code 0100 (Bottom only: x = 4 is on the edge, so Left is 0).
   - The reason is stated: after the cut both end points have the Bottom bit set, so AND ≠ 0000 and the line is rejected — it is not enough to write "invisible".

   </details>

## Practice — independent tasks
<!-- bite: f706de3e-a1b3-4408-a4dc-cfaf9f1f678e -->

1. **Exam Q5b** — window from $A(-3,1)$ to $C(2,6)$; five lines. Codes first, accept/reject tests, intersections only for lines that pass neither. → [[computer-graphics/37-ssg-511-question-bank|question bank]]
2. **Assignment B-7.5** — $P_1(40,15)$–$P_2(75,45)$ and $P_3(70,20)$–$P_4(100,10)$ against window $(50,10)$–$(80,40)$.
3. **Write `midpoint_clip(x0, y0, x1, y1, xmin, ymin, xmax, ymax)`** beside the runnable check above: the same accept/reject tests, but halve instead of computing a crossing fraction, and return the outermost accepted end points (or `None`). **Done when** it agrees with `cohen_sutherland` from the runnable check on every worked example in this lesson, including `None` for the near-corner line of worked example 4.

**Done when** Exam Q5b's lines are coded and tested before any cutting is attempted, and `midpoint_clip` matches `cohen_sutherland` on all six worked examples.

## Before moving on
<!-- bite: 32140a39-43d7-4d08-a31f-c01e463dbc58 -->

You can code a point's region, accept or reject a line from its two codes, and clip the rest by hand — including lines that need several cuts, and near-corner lines that clip once and then reject. **Next:** [[computer-graphics/16-clipping-2|Clipping 2: Cyrus–Beck and Liang–Barsky]]. Cohen–Sutherland may cut a line several times and only works on rectangles; the parametric methods find both ends in one pass, on any convex window.

## Related
<!-- bite: cd3aec6e-0662-45fb-a063-50da27917b51 -->
- [[computer-graphics/16-clipping-2|Clipping 2]] — the parametric methods, 3D clipping and curves
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 6d7a6eaf-850f-4551-b06d-e39b29ca358d -->

**Level:** Intermediate. **Covers:** Removing everything outside the viewing window before it is drawn: point clipping, the three classes of line, Cohen–Sutherland region codes and loop (six worked examples, each traced level by level and pictured), midpoint subdivision, and a runnable `cohen_sutherland` check.

Part 1 of the course, after [[computer-graphics/14-2d-and-3d-transformations-1|2D transformations]]. [[computer-graphics/16-clipping-2|Clipping 2]] carries on with Cyrus–Beck, Liang–Barsky, the 3D frustum and Bézier curves.
