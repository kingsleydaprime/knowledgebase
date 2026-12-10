---
id: d3aa1d26-fea6-4054-b58c-68c2c6cd88e4
---

# Clipping 1: Region Codes and Cohen–Sutherland

Clipping is cutting away the parts of a picture that fall outside the area being shown.

## Before you start
<!-- bite: 3ecde42b-45e9-4619-9022-f3b67694ccde -->

You can find where two lines cross and use a slope $m$.

**After this note you will be able to:**
1. Clip a point against a window.
2. Sort a line into visible, non-visible, or needing clipping.
3. Compute 4-bit region codes and apply Cohen–Sutherland's accept/reject/clip loop by hand.
4. Explain how midpoint subdivision finds the same crossing by halving.

## What clipping is
<!-- bite: 7a469752-13bd-4725-91dd-2586389de84d -->

Clipping is cutting away every part of a picture that falls outside the area being shown, before it gets drawn. When you zoom into a map on your phone, the roads that run off the edge of the screen are clipped so the computer does not waste time drawing them. This lesson does it with region codes; [[computer-graphics/16-clipping-2|Clipping 2]] does it with a parameter $t$.

Next: an everyday picture, then the words you need.

## Think of it like this
<!-- bite: f8dd9604-dabf-4b4b-83ee-e5b1219e77e6 -->

You're looking at a big drawing through a small window cut in a piece of card. Only what shows through the hole matters, so before you bother tracing anything, you throw away the parts outside the hole. Some lines are completely inside (keep them), some are completely off to one side (bin them without a thought), and only the ones that poke through the edge of the hole need scissors.

**Where the analogy stops working.** A line can pass *near* a corner of the window without going through it. By eye you'd spot that instantly; the algorithm may have to cut it once or twice before it can prove nothing is left.

## Terms used in clipping
<!-- bite: bcc2d02e-c333-4576-82c4-2f431e65aaae -->

1. **Clipping**: This is the removal of objects, lines or parts of lines that lie outside the viewing window, before the view is drawn. It saves work and guarantees only the visible part is drawn.
2. **Clipping window**: This is also known as the **window**. This is the rectangle with edges $xw_{min}$, $xw_{max}$, $yw_{min}$, $yw_{max}$ that the picture is clipped to.
3. **Region code**: This is also known as an **outcode**. This is the 4-bit code that says which side(s) of the window a point is beyond.
4. **Trivial accept**: This is keeping a whole line without calculation, because both its end points are inside.
5. **Trivial reject**: This is discarding a whole line without calculation, because both end points are beyond the same edge.

## 1. Point clipping
<!-- bite: 38b5f364-2d9d-4033-9539-c07045aeaa79 -->

**A point is kept only if it is inside the window in both directions.** If either condition fails, it is removed.

$$xw_{min} \le x \le xw_{max} \qquad\text{and}\qquad yw_{min} \le y \le yw_{max}$$

Other kinds of clipping exist too: line, polygon, curve and text clipping.

## Seeing point clipping
<!-- bite: 25acd98d-02fb-487a-8793-976af17c2a3d -->

![Point clipping against the window x from 10 to 50, y from 10 to 40. A (20, 30) is inside and kept. D (50, 40) is on the corner and kept, because the tests use less-than-or-equal. B (60, 20) fails x ≤ 50, C (30, 5) fails y ≥ 10, and E (5, 45) fails both, so all three are removed](images/sweep-point-clipping.svg)

Both tests must pass. A and D are kept (D sits on the corner, and the tests use $\le$); B, C and E each fail at least one, so they are removed.

## 2. The three classes of line
<!-- bite: 77af227a-cb0f-47ee-b28c-de67753ccd65 -->

1. **Visible** — both end points inside the window. Drawn as is.
2. **Non-visible** — the whole line is outside. Rejected. *Sufficient* condition: both end points are beyond the same side ($x_1, x_2 > x_{max}$; or both $< x_{min}$; or both $> y_{max}$; or both $< y_{min}$).
3. **Partially visible** (the clipping case) — neither of the above. This is where an algorithm is needed.

The algorithms covered: **Cohen–Sutherland** and **midpoint subdivision** here, **Cyrus–Beck** and **Liang–Barsky** in [[computer-graphics/16-clipping-2|Clipping 2]].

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

![The clipping window in the middle with code 0000, surrounded by eight regions labelled with their four-bit Top, Bottom, Right, Left codes.](images/cohen-sutherland-region-codes.svg)

## Cohen–Sutherland step 2: the loop
<!-- bite: 402ffb14-c38c-4086-ae11-cb5df05f3b50 -->

1. Compute codes $r_1$, $r_2$ for the end points.
2. **If $r_1 \mathbin{\text{OR}} r_2 = 0000$** — both inside — **accept** the whole line. Stop.
3. **Else if $r_1 \mathbin{\text{AND}} r_2 \ne 0000$** — both beyond the same edge — **reject** the whole line. Stop.
4. **Otherwise** (AND is 0000 but the line was not accepted) part of the line **may** be inside, so clip:
   1. Pick an end point that is outside (code not 0000).
   2. Find where the line crosses the edge named by a 1 bit in that code.
   3. **Replace that end point with the intersection and recompute its code.**
   4. Go back to step 2.

> **"AND = 0000" means the line *may* be inside, not that it is.** A line can pass near a corner without entering; it gets clipped once or twice and then rejected when the new end point's code still shows it outside.

## Cohen–Sutherland: intersection formulas
<!-- bite: b6cfa79c-d7c1-4396-b06b-8fd29ecb494a -->

With slope $m = \frac{y_1 - y_0}{x_1 - x_0}$, taking an outside end point:

| Edge | Fixed | The other coordinate |
|---|---|---|
| Top | $y = y_{max}$ | $x = x_1 + (y_{max} - y_1)/m$ |
| Bottom | $y = y_{min}$ | $x = x_1 + (y_{min} - y_1)/m$ |
| Right | $x = x_{max}$ | $y = y_1 + m(x_{max} - x_1)$ |
| Left | $x = x_{min}$ | $y = y_1 + m(x_{min} - x_1)$ |

## Cohen–Sutherland worked: window x from 2 to 8, y from 2 to 6
<!-- bite: 05f0e785-01b7-4921-8bdf-de8dd9aa08ad -->

| Line | Start code | End code | Test | Result |
|---|---|---|---|---|
| (3,3) to (6,5) | 0000 | 0000 | Both 0000 | **Accept as is** |
| (0,0) to (1,5) | 0101 | 0001 | AND = 0001 | **Reject** |
| (0,4) to (6,8) | 0001 | 1000 | AND = 0000 | **Clip** |

**Clipping $(0,4)$ to $(6,8)$**, $m = 4/6 = 2/3$:

| Step | What happens | Result |
|---|---|---|
| 1 | Start (0,4) is Left. Cut at $x = 2$: $y = 4 + \tfrac23(2 - 0) = 5.33$ | New start (2, 5.33), code 0000 |
| 2 | End (6,8) is Top. Cut at $y = 6$: $x = 6 + (6 - 8)/\tfrac23 = 3$ | New end (3, 6), code 0000 |
| 3 | Both codes 0000 | **Accept: (2, 5.33) to (3, 6)** |

## Cohen–Sutherland worked: window (4,4) to (10,8)
<!-- bite: 04d1dd35-d910-45fc-a2a4-5ffacb135322 -->

| Line | End points | Codes | OR | AND | Result |
|---|---|---|---|---|---|
| 1 | (5,5), (7,7) | 0000, 0000 | 0000 | 0000 | Visible |
| 2 | (7,9), (11,4) | 1000, 0010 | 1010 | 0000 | Clipping case |
| 3 | (1,5), (4,1) | 0001, 0100 | 0101 | 0000 | Clipping case → rejected |

**Line 2:** $m = (4 - 9)/(11 - 7) = -5/4$. Top: $x = 7 + (8 - 9)/(-5/4) = 7.8$, giving $(7.8, 8)$. Right: $y = 4 + (10 - 11)(-5/4) = 5.25$, giving $(10, 5.25)$. **Clipped line: $(7.8, 8)$ to $(10, 5.25)$.** Starting from the other end point gives the same $y = 5.25$.

**Line 3 is the subtle one.** The conclusion "invisible" is right, **but the AND test does not reject it at once (AND = 0000).** The algorithm clips against Left: $m = -4/3$, $y = 5 + (4 - 1)(-4/3) = 1$, giving $(4, 1)$ with code 0100. **Now both end points have the Bottom bit set, so AND ≠ 0000 and it is rejected.** In an exam, show that step.

## Cohen–Sutherland worked: several clips
<!-- bite: 55cbce49-3bd6-4e32-a594-3e05e1ec7328 -->

| Line | Codes | Steps | Result |
|---|---|---|---|
| (−1,5) to (15,11) | 0001, 1010 | Clip Left at $x = 2$ → (2, 6.125), 0000. Other end still 1010: clip Top at $y = 8$ → (7, 8), 0000 | (2, 6.125) to (7, 8) |
| (0,10) to (14,−2) | 1001, 0110 | Clip Top → (2.33, 8). Clip Bottom for the other end → (9.33, 2) | (2.33, 8) to (9.33, 2) |
| (−3,9) to (1,12) | 1001, 1001 | AND = 1001 | Rejected immediately |

**The first line shows why it is a loop:** after the Left clip the line is still not accepted, because the other end point is beyond both Top and Right and needs its own clip. **Recompute the code after every clip, and keep going until accept or reject.** Testing bits in a different order gives the same final line.

## 4. Midpoint subdivision
<!-- bite: b9fe626d-ecb9-434e-bfea-c2b8092ce421 -->

**Do Cohen–Sutherland's accept/reject tests, but find the intersection by repeated halving instead of the slope formula.** It needs only additions and division by 2 (a shift), which is why it suits hardware.

1. Compute codes. OR = 0000 → accept. AND ≠ 0000 → reject.
2. Otherwise find the midpoint $M = \left(\frac{x_1 + x_2}{2}, \frac{y_1 + y_2}{2}\right)$ and treat $P_1M$ and $MP_2$ as separate lines. Repeat on each.
3. Stop splitting a piece when it is shorter than about a pixel — it is then a point, accepted or rejected by its own code.
4. The visible pieces join into the clipped line; the outermost accepted end points are the clipped end points.

On Line 2 above it converges to about $(7.80, 8.00)$ and $(10, 5.25)$ — matching the slope method.

## Common pitfalls
<!-- bite: a01a82f9-a8b6-4bc9-b127-0d120443bf2c -->

1. **Treating AND = 0000 as "visible".** It is "maybe".
2. **Forgetting to recompute the code** after each clip.
3. **Garbled point-clipping conditions.** Both $xw_{min} \le x \le xw_{max}$ *and* $yw_{min} \le y \le yw_{max}$ must hold.
4. **Bits in the wrong order.** The order is Top, Bottom, Right, Left. Writing them in another order gives a different code for the same point.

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

3. <!-- q: grid id="602dbd79" cols="9" rows="5" answer="2,1 3,2 4,2 5,3 6,3" line="0,0 8,4" axes="true" -->
   Bresenham draws (0, 0) to (8, 4), lighting (0,0) (1,1) (2,1) (3,2) (4,2) (5,3) (6,3) (7,4) (8,4). The window is 2 ≤ x ≤ 6. Light only the pixels that survive clipping.

   <details><summary>Answer</summary>

   (2,1) (3,2) (4,2) (5,3) (6,3). Point clipping keeps a pixel only if it is inside the window: here, x from 2 to 6.

   </details>

## Practice — independent tasks
<!-- bite: f706de3e-a1b3-4408-a4dc-cfaf9f1f678e -->

1. **Exam Q5b** — window from $A(-3,1)$ to $C(2,6)$; five lines. Codes first, accept/reject tests, intersections only for lines that pass neither. → [[computer-graphics/37-ssg-511-question-bank|question bank]]
2. **Assignment B-7.5** — $P_1(40,15)$–$P_2(75,45)$ and $P_3(70,20)$–$P_4(100,10)$ against window $(50,10)$–$(80,40)$.
3. **Write `cohen_sutherland(x0, y0, x1, y1, xmin, ymin, xmax, ymax)`** returning the clipped end points, or `None` for a rejected line. **Done when** it gives every result in the three worked bites above, including the rejection of Line 3 after one clip.

## Before moving on
<!-- bite: 32140a39-43d7-4d08-a31f-c01e463dbc58 -->

You can code a point's region, accept or reject a line from its two codes, and clip the rest by hand. **Next:** [[computer-graphics/16-clipping-2|Clipping 2: Cyrus–Beck and Liang–Barsky]]. Cohen–Sutherland may cut a line several times; the parametric methods find both ends in one go.

## Related
<!-- bite: cd3aec6e-0662-45fb-a063-50da27917b51 -->
- [[computer-graphics/16-clipping-2|Clipping 2]] — the parametric methods, 3D clipping and curves
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 6d7a6eaf-850f-4551-b06d-e39b29ca358d -->

**Level:** Intermediate. **Covers:** Removing everything outside the viewing window before it is drawn: point clipping, the three classes of line, Cohen–Sutherland and midpoint subdivision.

Part 1 of the course, after [[computer-graphics/14-2d-and-3d-transformations-1|2D transformations]]. [[computer-graphics/16-clipping-2|Clipping 2]] carries on with Cyrus–Beck, Liang–Barsky, the 3D frustum and Bézier curves.
