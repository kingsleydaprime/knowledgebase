---
id: 7a0f73dd-fa04-461b-8cf7-0bc7edc6b7a6
---

# Moments of Inertia

**A moment of inertia measures how far the parts of a shape or a body are spread out from a line.**

## Before you start
<!-- bite: 5a2f41fb-5101-4aa9-aeab-8f744ec16ada -->

- You can work out a simple integral with limits: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]].

**What you will be able to do after this lesson:**

1. Say why the same ruler is easy to bend one way and hard to bend the other.
2. Work out the second moment of area of rectangles, circles, and shapes made from them.
3. Move to a different line with the parallel-axis theorem.
4. Find a radius of gyration.

## What a moment of inertia is
<!-- bite: 468ebe4d-09a3-4086-bb8b-5073b5fe2c65 -->

Hold a plastic ruler flat and press down on it. It bends easily. Now turn it on its edge and press again. It hardly moves! It is the same ruler, with the same plastic. So what changed?

Only **where the plastic is**. On its edge, most of the plastic is far from the middle line, and material that is far away fights bending much harder.

> **The second moment of area of a shape about an axis is the sum of each small piece of area multiplied by the square of its distance from the axis: $I = \displaystyle\int y^2\,dA$.**

An **axis** is just the line that you measure from. $dA$ is a tiny piece of area, and $y$ is how far it is from the line. So: take each tiny piece, multiply it by its distance squared, and add everything up. Engineers also call it the **area moment of inertia**, or simply $I$.

## Seeing the ruler two ways
<!-- bite: b768ca67-6417-443a-b0cc-c8b31468100a -->

![Two rectangles with the same area. The ruler lying flat is 30 mm wide and 3 mm tall, with everything close to the middle line. On its edge it is 3 mm wide and 30 mm tall, with most of it far from the middle line.](../mathematics/images/inertia-ruler.svg)

Both rectangles have an area of 90 mm². In the first one, no part is more than 1.5 mm from the dashed line. In the second, some parts are 15 mm away. We will soon show that the second one is **100 times** stiffer.

## Think of it like this
<!-- bite: e039858f-e2c0-40dc-abb4-cd3e5e4438c4 -->

You are carrying two buckets of water. Hold them close to your body and you can turn round easily. Now stretch out your arms and try to turn. It's much harder, although the water weighs the same.

Now the "squared" part. If a bucket is twice as far away, it isn't 2 times harder to swing. It is $2^2 = 4$ times harder. At 3 times the distance, it is 9 times harder.

**Where the picture stops matching.** The buckets are about **turning a mass**. The ruler is about **bending a shape**. They are two different jobs with the same sum in them, and we will do both. For bending we use area, and for turning we use mass.

## The balance point
<!-- bite: 112162ce-13ee-4b61-9008-730427b7659d -->

Most of our lines pass through the middle of the shape, so we need a proper name for "the middle".

> **The centroid of a shape is the point at which its area balances.**

Cut the shape out of cardboard, and the centroid is where it would balance on the tip of your finger. For a rectangle or a circle, it is the centre. For a triangle, it is one third of the way up from the base.

For a shape made of simple pieces, take the average height of the pieces, letting bigger pieces count more:

$$\bar{y} = \frac{A_1y_1 + A_2y_2}{A_1 + A_2}$$

Here $A_1$ and $A_2$ are the areas, and $y_1$ and $y_2$ are the heights of their centroids.

## Worked example 1: a rectangle, through its centre
<!-- bite: 8adac9fc-f192-482d-908f-2c463d872bee -->

**Find $I$ for a rectangle of width $b$ and height $h$, about the flat line through its centroid.**

Cut it into thin flat strips. A strip at distance $y$ from the line has width $b$ and thickness $dy$, so its area is $dA = b\,dy$. The strips go from $-\dfrac h2$ to $\dfrac h2$.

$$\begin{aligned}
I &= \int y^2\,dA &&\text{put } dA = b\,dy \\
&= \int_{-h/2}^{h/2} by^2\,dy &&\text{integrate} \\
&= b\left[\frac{y^3}{3}\right]_{-h/2}^{h/2} &&\text{put the limits in} \\
&= b\left(\frac{h^3}{24} + \frac{h^3}{24}\right) &&\text{add} \\
&= \mathbf{\frac{bh^3}{12}}
\end{aligned}$$

![A rectangle with width b and height h, the dashed line through its centre, and a thin strip at distance y with thickness dy.](../mathematics/images/inertia-strip.svg)

The height is **cubed**. Double the width, and $I$ doubles. Double the height, and $I$ becomes 8 times bigger.

## Worked example 2: the ruler
<!-- bite: 15c4d58f-57cf-4cb5-a1ae-fb4bd6eb6f19 -->

**A ruler is 30 mm by 3 mm. Compare $I$ when it lies flat and when it stands on its edge.**

Flat: $b = 30$ and $h = 3$.

$$\begin{aligned}
I &= \frac{bh^3}{12} &&\text{put the values in} \\
&= \frac{30 \times 27}{12} &&\text{multiply, then divide} \\
&= \mathbf{67.5 \text{ mm}^4}
\end{aligned}$$

On its edge: $b = 3$ and $h = 30$.

$$\begin{aligned}
I &= \frac{bh^3}{12} &&\text{put the values in} \\
&= \frac{3 \times 27000}{12} &&\text{multiply, then divide} \\
&= \mathbf{6750 \text{ mm}^4}
\end{aligned}$$

$6750 \div 67.5 = 100$, so the edge is 100 times stiffer. That is why floor beams stand on their edges.

![Two bars showing I: a tiny one, 67.5, for the flat ruler, and one 100 times longer, 6750, for the ruler on its edge.](../mathematics/images/inertia-ruler-bars.svg)

And the unit? A length squared times an area is mm² × mm² = **mm⁴**. It looks strange, but nobody expects you to picture it.

## Common shapes
<!-- bite: 3c606146-7e2d-4f02-9a2b-a661b0e1f7dd -->

You don't integrate every time. These are the ones to know, each about a flat line:

| Shape | Through the centroid | Along the base |
|---|---|---|
| Rectangle, width $b$, height $h$ | $\dfrac{bh^3}{12}$ | $\dfrac{bh^3}{3}$ |
| Triangle, base $b$, height $h$ | $\dfrac{bh^3}{36}$ | $\dfrac{bh^3}{12}$ |
| Circle, radius $r$ | $\dfrac{\pi r^4}{4}$ | |

![A rectangle, a triangle and a circle, each with a dashed line through its centroid.](../mathematics/images/inertia-shapes.svg)

The base column is always bigger, because more of the shape is far from the line. The centroid line always gives the **smallest** $I$ of all the lines in that direction.

## Moving the line
<!-- bite: 32cd2529-c436-409c-acae-381415f13187 -->

Suppose you know $I$ about the centroid, but you need it about another line, such as the base. You don't have to start again.

> **The parallel-axis theorem: $I = I_c + Ad^2$, where $I_c$ is the second moment of area about the axis through the centroid, $A$ is the area, and $d$ is the distance between the two parallel axes.**

**Parallel** means running side by side and never meeting, like railway lines. So: start from the centroid value, and add "area times distance squared" for the move.

**Quick test on the rectangle.** From the centre to the base, $d = \dfrac h2$, and $A = bh$:

$$\begin{aligned}
I &= I_c + Ad^2 &&\text{put the values in} \\
&= \frac{bh^3}{12} + bh \times \frac{h^2}{4} &&\text{put them over 12} \\
&= \frac{bh^3 + 3bh^3}{12} &&\text{add, then cancel} \\
&= \frac{bh^3}{3} \quad ✓
\end{aligned}$$

## Worked example 3: a circle about its edge
<!-- bite: fcde5012-9b3e-4fdb-b3c5-bd00c090a425 -->

**Find $I$ for a circle of radius 2 cm about a line that just touches it.**

What we know: $r = 2$. The line is one radius from the centre, so $d = 2$. What we want: $I = \;?$

First the two pieces: $I_c = \dfrac{\pi r^4}{4} = \dfrac{16\pi}{4} = 4\pi$, and $A = \pi r^2 = 4\pi$.

$$\begin{aligned}
I &= I_c + Ad^2 &&\text{put the values in} \\
&= 4\pi + 4\pi \times 2^2 &&\text{multiply} \\
&= 4\pi + 16\pi &&\text{add} \\
&= 20\pi \approx \mathbf{62.8 \text{ cm}^4}
\end{aligned}$$

![A circle of radius 2 with a dashed line through its centre and another line that touches the bottom, 2 cm below.](../mathematics/images/inertia-ex3.svg)

Moving the line made $I$ five times bigger.

## Worked example 4: an I-beam
<!-- bite: 0a4221b6-c29d-44d4-9f93-9780a4a0f473 -->

**An I-shaped steel beam is 100 mm wide and 200 mm tall. Its steel is 10 mm thick everywhere. Find $I$ about the flat line through its centre.**

Here is a neat trick. Start with the full 100 by 200 rectangle, and **take away** the two empty parts at the sides. Each is 45 mm wide and 180 mm tall, so together they are 90 mm wide. All of them have their centres on the same line, so the pieces can be subtracted directly.

$$\begin{aligned}
I &= \frac{b_1h_1^3}{12} - \frac{b_2h_2^3}{12} &&\text{put the values in} \\
&= \frac{100 \times 200^3}{12} - \frac{90 \times 180^3}{12} &&\text{work out each part} \\
&= 66\,666\,667 - 43\,740\,000 &&\text{subtract} \\
&= \mathbf{22\,926\,667 \text{ mm}^4}
\end{aligned}$$

![An I-beam 100 mm wide and 200 mm tall, made by taking two empty rectangles, 45 mm by 180 mm, out of a full one.](../mathematics/images/inertia-ibeam.svg)

It uses only 19% of the material of the solid block, but keeps 34% of the stiffness. That is why bridges are full of I-beams.

## Worked example 5: a T-shape, the balance point
<!-- bite: a813b6e6-2227-4b46-99a9-3d53cc320034 -->

**A T-shape has a top plate 60 mm wide and 20 mm thick, standing on a leg 20 mm wide and 60 mm tall. Find its centroid.**

Measure every height from the bottom of the leg.

- **Leg:** $A_1 = 20 \times 60 = 1200$ mm², with its centre at $y_1 = 30$ mm.
- **Plate:** $A_2 = 60 \times 20 = 1200$ mm², with its centre at $y_2 = 60 + 10 = 70$ mm.

$$\begin{aligned}
\bar{y} &= \frac{A_1y_1 + A_2y_2}{A_1 + A_2} &&\text{put the values in} \\
&= \frac{1200 \times 30 + 1200 \times 70}{2400} &&\text{multiply, then add} \\
&= \frac{120\,000}{2400} &&\text{divide} \\
&= \mathbf{50 \text{ mm}}
\end{aligned}$$

![A T-shape. The leg's centre is 30 mm up, the plate's centre is 70 mm up, and the dashed line through the balance point is 50 mm up.](../mathematics/images/inertia-tee.svg)

The two pieces have the same area, so the balance point is halfway between them.

## Worked example 5: a T-shape, the second moment
<!-- bite: e7098aff-4bd2-4faa-92b5-fd0cbb160afc -->

The T-shape's line is 50 mm up. The leg (20 wide, 60 tall) has its centre at 30 mm, and the plate (60 wide, 20 tall) has its centre at 70 mm. So each piece is $d = 20$ mm from the line, and each has an area of 1200 mm².

Use $I = \dfrac{bh^3}{12} + Ad^2$ on each piece.

$$\begin{aligned}
I_{\text{leg}} &= \frac{20 \times 60^3}{12} + 1200 \times 20^2 &&\text{work out each part} \\
&= 360\,000 + 480\,000 &&\text{add} \\
&= 840\,000
\end{aligned}$$

$$\begin{aligned}
I_{\text{plate}} &= \frac{60 \times 20^3}{12} + 1200 \times 20^2 &&\text{work out each part} \\
&= 40\,000 + 480\,000 &&\text{add} \\
&= 520\,000
\end{aligned}$$

Both are about the same line now, so add them: $I = 840\,000 + 520\,000 = \mathbf{1\,360\,000 \text{ mm}^4}$.

![Four bars: the leg's own 360,000 and the 480,000 for moving it, and the plate's own 40,000 and the 480,000 for moving it. Together they make 1,360,000.](../mathematics/images/inertia-tee-bars.svg)

## The radius of gyration
<!-- bite: 32c64b07-a598-4c38-a003-693c0a21036a -->

$I$ mixes two things: how **much** material there is, and how **far** it is spread. The radius of gyration keeps only the second one.

> **The radius of gyration, $k$, is the distance from the axis at which the whole area could be concentrated without changing its second moment: $k = \sqrt{\dfrac{I}{A}}$.**

**Concentrated** means squeezed together into one thin line. So imagine squeezing the shape into a thin line, at a distance $k$ from the axis, that has the same $I$. Then $I = Ak^2$, and that gives the formula.

"Gyration" just means turning round. A bigger $k$ means the material is spread further out. A tall column buckles, or folds sideways, in the direction where its $k$ is smallest.

## Worked example 6: two radii of gyration
<!-- bite: a1e4b8a1-648c-444a-b562-0fd33127da19 -->

**(i) The ruler on its edge** has $I = 6750$ mm⁴ and $A = 90$ mm².

$$\begin{aligned}
k &= \sqrt{\frac IA} &&\text{put the values in} \\
&= \sqrt{\frac{6750}{90}} &&\text{divide} \\
&= \sqrt{75} &&\text{take the root} \\
&= \mathbf{8.66 \text{ mm}}
\end{aligned}$$

**(ii) The I-beam** has $I = 22\,926\,667$ mm⁴. Its area is $100 \times 200 - 90 \times 180 = 3800$ mm².

$$k = \sqrt{\frac{22\,926\,667}{3800}} = \sqrt{6033.3} = \mathbf{77.7 \text{ mm}}$$

![The ruler on its edge squeezed into two thin lines, each 8.66 mm from the middle line, with the same second moment.](../mathematics/images/inertia-gyration.svg)

The I-beam's edge is 100 mm from the line, and $k$ is 77.7 mm. So its steel is, in effect, far out near the edges, where it works hardest.

## When a mass is turning
<!-- bite: 4e3a9999-8f05-4281-b3a6-57aa3bd774b5 -->

Now the buckets. For a body that spins, we use **mass** in place of area.

> **The moment of inertia of a body about an axis is the sum of each mass multiplied by the square of its distance from the axis: $I = \sum mr^2$.**

The sign $\sum$ means "add them all up". $m$ is a mass and $r$ is its distance from the axis. The unit is kg m². It tells you how hard it is to start or stop the turning, just as ordinary mass tells you how hard it is to push something.

Two results to know, for a thin rod of mass $M$ and length $L$: about its centre, $I = \dfrac{ML^2}{12}$, and about one end, $I = \dfrac{ML^2}{3}$. The parallel-axis theorem and the radius of gyration work here too, with $M$ in place of $A$.

## Worked example 7: a rod, and two buckets
<!-- bite: d3a91c81-452e-47d9-935d-44534244be5a -->

**(i) Find $I$ for a thin rod of mass 6 kg and length 2 m, about one end. Find $k$ too.**

Each metre of rod has a mass of $6 \div 2 = 3$ kg. So a tiny piece $dx$ at a distance $x$ has a mass of $3\,dx$.

$$\begin{aligned}
I &= \int x^2\,dm &&\text{put } dm = 3\,dx \\
&= \int_0^2 3x^2\,dx &&\text{integrate} \\
&= \Big[x^3\Big]_0^2 &&\text{put the limits in} \\
&= \mathbf{8 \text{ kg m}^2}
\end{aligned}$$

**Check:** $\dfrac{ML^2}{3} = \dfrac{6 \times 4}{3} = 8$ ✓. Then $k = \sqrt{\dfrac IM} = \sqrt{\dfrac86} = \mathbf{1.15}$ **m**.

**(ii) Two 10 kg buckets, held 0.3 m and then 0.9 m from your body.** Close in, $I = 2 \times 10 \times 0.3^2 = \mathbf{1.8}$ kg m². Far out, $I = 2 \times 10 \times 0.9^2 = \mathbf{16.2}$ kg m². At three times the distance, it is nine times harder to turn.

![A person seen from above with two buckets, first 0.3 m away with I = 1.8, then 0.9 m away with I = 16.2.](../mathematics/images/inertia-buckets.svg)

## Common pitfalls and traps
<!-- bite: 97a92ae1-b9df-4d90-aafc-d125bbd4f252 -->

1. **Swapping $b$ and $h$.** $h$ is always the side that points **away** from the line. It is the one that gets cubed.
2. **Adding pieces measured from different lines.** Move every piece to the same line first.
3. **Using the parallel-axis theorem from a line that isn't through the centroid.** $I_c$ must be the centroid value.
4. **Forgetting to square $d$.**
5. **Mixing units.** Change everything to mm, or everything to m, before you start.
6. **Mixing up the two kinds.** Bending uses area, and the unit is mm⁴. Spinning uses mass, and the unit is kg m².

## Check your understanding
<!-- bite: a28e9f13-5a41-4ebb-8f45-82a7a92b0003 -->

1. <!-- q: mcq id="40c57fa9" -->
   A wooden plank is 200 mm by 50 mm. How should it be placed to bend the least when people walk on it?

   - [ ] Flat, with the 200 mm side across
   - [x] On its edge, with the 200 mm side upright
   - [ ] It makes no difference, because the area is the same
   - [ ] It depends only on its mass

   <details><summary>Answer</summary>

   On its edge, $h = 200$ mm, and $h$ is cubed in $\dfrac{bh^3}{12}$. More of the wood is far from the middle line.

   </details>

2. <!-- q: mcq id="eb7509da" -->
   You double the height of a rectangular beam and keep its width the same. What happens to $I$ about its centroid?

   - [ ] It doubles
   - [ ] It becomes 4 times bigger
   - [x] It becomes 8 times bigger
   - [ ] It stays the same

   <details><summary>Answer</summary>

   $I = \dfrac{bh^3}{12}$, and $2^3 = 8$.

   </details>

3. <!-- q: open id="f863a47e" -->
   In your own words, what does the radius of gyration of a shape tell you?

   <details><summary>Answer</summary>

   It is the distance from the line at which you could squeeze all the area into one thin line and still have the same $I$. A bigger one means that the material is spread further out.

   </details>

4. <!-- q: mcq id="d2585aea" -->
   About which of these parallel lines is $I$ the smallest?

   - [ ] The one along the bottom edge
   - [ ] The one along the top edge
   - [x] The one through the centroid
   - [ ] They are all equal

   <details><summary>Answer</summary>

   $I = I_c + Ad^2$, and $Ad^2$ is never negative. So any move away from the centroid makes $I$ bigger.

   </details>

## Check your understanding: worked problems
<!-- bite: 44bf8888-cfd4-4bfd-b6e0-c9a571ebdc91 -->

1. <!-- q: exact id="3065622b" answer="288" -->
   Find the second moment of area, in cm⁴, of a rectangle 4 cm wide and 6 cm tall, about its base.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   I &= \frac{bh^3}{3} &&\text{put the values in} \\
   &= \frac{4 \times 216}{3} &&\text{multiply, then divide} \\
   &= \mathbf{288 \text{ cm}^4}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="896cd3d3" answer="5000" -->
   A shape has an area of 50 cm², and $I_c = 200$ cm⁴ about its centroid. Find $I$, in cm⁴, about a parallel line that is $\sqrt{96}$ cm away.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   I &= I_c + Ad^2 &&\text{put the values in} \\
   &= 200 + 50 \times 96 &&\text{multiply} \\
   &= 200 + 4800 &&\text{add} \\
   &= \mathbf{5000 \text{ cm}^4}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="40e5d021" answer="2" -->
   Find the radius of gyration, in cm, of a circle of radius 4 cm about a line through its centre.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   k &= \sqrt{\frac IA} &&\text{put in } I = \tfrac{\pi r^4}{4} \text{ and } A = \pi r^2 \\
   &= \sqrt{\frac{\pi r^4}{4\pi r^2}} &&\text{cancel} \\
   &= \frac r2 &&\text{put } r = 4 \\
   &= \mathbf{2 \text{ cm}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="5ac9a231" -->
   A hollow square tube is 60 mm by 60 mm outside and 40 mm by 40 mm inside. Find $I$ about the flat line through its centre, and find $k$.

   <details><summary>Answer</summary>

   Take the hole away from the full square:

   $$\begin{aligned}
   I &= \frac{60 \times 60^3}{12} - \frac{40 \times 40^3}{12} &&\text{work out each part} \\
   &= 1\,080\,000 - 213\,333 &&\text{subtract} \\
   &= \mathbf{866\,667 \text{ mm}^4}
   \end{aligned}$$

   The area is $3600 - 1600 = 2000$ mm², so $k = \sqrt{\dfrac{866\,667}{2000}} = \mathbf{20.8}$ **mm**.

   </details>

## Flashcards
<!-- bite: 20635d22-9df8-40d9-996a-f1b89fa9f065 -->

1. <!-- card: id="d813283b" --> What is the second moment of area of a rectangle about its centroid?

   <details><summary>Answer</summary>

   $\dfrac{bh^3}{12}$, where $h$ is the side that points away from the line.

   </details>

2. <!-- card: id="23a358d0" --> What is the parallel-axis theorem?

   <details><summary>Answer</summary>

   $I = I_c + Ad^2$.

   </details>

3. <!-- card: id="67b20f07" --> What is the radius of gyration?

   <details><summary>Answer</summary>

   $k = \sqrt{\dfrac IA}$ for an area, or $\sqrt{\dfrac IM}$ for a mass.

   </details>

4. <!-- card: id="b9976760" --> What is the centroid of a shape?

   <details><summary>Answer</summary>

   The point at which its area balances.

   </details>

5. <!-- card: id="f9fee7b0" --> Why is an I-beam shaped like that?

   <details><summary>Answer</summary>

   It puts most of the steel far from the middle line, where it resists bending the most.

   </details>

## Before moving on
<!-- bite: 6ee324b1-051b-4589-b522-4029fee1fdca -->

You are done when you can, with the lesson closed:

- [ ] Show that $I = \dfrac{bh^3}{12}$ for a rectangle.
- [ ] Find the centroid and $I$ of a T-shape.
- [ ] Say what $k$ means without using a formula.

A beam doesn't stand alone. Join several bars at their ends and you get a bridge or a roof, and then the question is which bar carries what. **Next:** [[statics/08-trusses-and-structures|Trusses and Structures]].

## Related
<!-- bite: 77a07e80-9c5b-4b00-bea2-3c17c0f1ef41 -->

- [[statics/06-centroids-and-centres-of-gravity|Centroids and Centres of Gravity]]
- [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]]
- [[mechatronics/16-rotational-systems|Rotational Systems]]

## About this lesson
<!-- bite: 984147e5-10dc-4a99-9353-bed6571c8679 -->

**Level:** Foundation. **Covers:** second moment of area, centroids of simple shapes, the parallel-axis theorem, built-up sections, the radius of gyration, and the moment of inertia of a mass. Every number is checked, and every picture drawn, by `scripts/diagrams/integrals_100.py`.
