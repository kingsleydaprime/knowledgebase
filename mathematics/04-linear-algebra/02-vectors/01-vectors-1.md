---
id: 4afcaeaf-20a5-4cd6-aace-de5f0201b37a
---

# Vectors 1: Points, Vectors and the Journey from A to B

A vector is a quantity with a size and a direction, like "walk 3 steps right and 4 steps up".

## Before you start
<!-- bite: 2bd52e96-e21b-4511-a991-bcf8be143b1e -->

You can plot a point like $(1, 2)$ on graph paper, and you know Pythagoras ($c^2 = a^2 + b^2$). [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate geometry]] covers both if you need a refresher.

**After this lesson you will be able to:**
1. Say the difference between a point and a vector, in one sentence each.
2. Find the vector from one point to another, and explain why it is "end minus start".
3. Find a vector's length and its unit vector, and the angle it makes with the x-axis.
4. Add vectors and scale them.

## What vectors are
<!-- bite: 75238731-2053-48df-bc31-d4decaaffb3b -->

A vector is a quantity with two parts: how far (its **magnitude**) and which way (its **direction**). A push of 5 newtons isn't the whole story until you say which way it pushes. A car's speed isn't its velocity until you say where it's heading. Vectors carry both.

They turn up everywhere: forces and velocities in physics, the corners of every shape in computer graphics, the rows of a table of data in machine learning. This topic is big, so it comes in four parts, listed next.

## The four parts of vectors
<!-- bite: e7339adb-fd28-47ec-9c33-ad7b53d10298 -->

Each part is one sitting, and each one needs the part before it:

1. **Points, vectors and the journey from A to B** (this part): what a vector is, and the vector from one point to another.
2. **The line between two points**: using that vector and a number $t$ to reach every point between A and B.
3. **The dot and cross products**: two ways to multiply vectors, and what each answer means.
4. **Vectors with any number of parts**: the same rules in 50 or 50,000 dimensions, projection, and comparing documents.

## Think of it like this
<!-- bite: d1508c38-f684-4223-b351-5c699402a1ac -->

Think of a vector as a set of instructions for getting from one place to another: "go 3 steps right and 4 steps up." It doesn't care where you start. It only describes the journey. A point is different: it is a place, like "the house is at $(1, 2)$." **Same instructions, different starting points, different destinations.**

**Where the analogy stops working.** Instructions on paper can say "go round the corner". A vector can only say "go straight": one direction, one distance, no turns. A trip with a turn in it is two vectors added together.

## Terms used in vectors
<!-- bite: 65233e15-dc72-4b15-8e12-35abaa0f2433 -->

1. **Point**: This is a location, written as coordinates like $(1, 2)$. It answers "where?".
2. **Vector**: This is a movement or a direction, also written as numbers like $(3, 4)$. It answers "how far, and which way?".
3. **Magnitude**: This is also known as the **length** of a vector, written $|v|$. This is how far the vector goes, as one number.
4. **Direction**: This is which way the vector points, with its length ignored.

## More terms used in vectors
<!-- bite: 3f711447-4459-4f36-ab12-68b27e924c9d -->

5. **Tail and head**: The tail is where a vector starts and the head (the arrowhead) is where it ends.
6. **Unit vector**: This is a vector whose length is exactly 1. It keeps only the direction.
7. **Normalising**: This is turning a vector into its unit vector, by dividing it by its own length.
8. **Scalar**: This is an ordinary single number, like 2 or 0.5, as opposed to a vector.

## Points and vectors
<!-- bite: 9b3ccca9-ef31-4651-a56c-1a35b5196a8e -->

Take two points on graph paper, $(1, 2)$ and $(4, 6)$. Each one is a **point**: a place. The move from one to the other is a **vector**.

The picture shows the same vector, $(3, 4)$, "3 right, 4 up", drawn from three different starting points. From $(1, 2)$ it lands on $(4, 6)$. From $(6, 0)$ it lands on $(9, 4)$. Same journey every time, different destination every time.

![The same vector (3, 4) drawn three times: from (1, 2) it lands on (4, 6), from (6, 0) it lands on (9, 4), and from the origin (0, 0) it lands on (3, 4).](../../images/vec-point-vs-vector.svg)

That's why a vector has two parts, how far and which way, and no "where".

## Why a vector can look like a point
<!-- bite: b8c78ac3-63f8-4e65-9251-8c75b4d44df9 -->

Look at the green arrow in that picture. It starts at the origin $(0, 0)$, and it lands on the point $(3, 4)$. The vector and the point have the same numbers.

That's the one special case where they look the same, and it's why it can feel like points and vectors are the same thing. They are not. As soon as you start anywhere else, the vector $(3, 4)$ and the point you land on are different numbers.

So now we know what a vector is. The question that comes up all the time is: I'm at one point and I want to get to another. What's the vector?

## The vector from A to B
<!-- bite: 0d0c3aa6-465e-4137-a351-7befa814a5f2 -->

Our running example: you are standing at $A = (1, 2)$ and want to reach $B = (4, 6)$. Ask: how far do I have to move in each direction?

- Horizontally, from 1 to 4, you move $4 - 1 = 3$.
- Vertically, from 2 to 6, you move $6 - 2 = 4$.

That's literally just "where I'm going minus where I am." If you're at 1 and want to get to 4, you walk $4 - 1 = 3$ steps. The vector does that for each axis at once.

The vector from A to B is the end point minus the start point, done on every coordinate:

$$\vec{AB} = B - A = (x_2 - x_1,\ y_2 - y_1) = (4 - 1,\ 6 - 2) = (3, 4)$$

## Seeing the vector from A to B
<!-- bite: 32209de9-f7e8-4b80-ad8d-bb52a680ab39 -->

The red arrow is $\vec{AB}$. The orange dashes are the 3 across, and the green dashes the 4 up. Together they make a right-angled triangle, and the arrow is its long side.

![The vector from A (1, 2) to B (4, 6): 3 across in orange and 4 up in green make a right triangle, the red arrow is its long side of length 5, and it makes about 53.1 degrees with the x-axis.](../../images/vec-a-to-b.svg)

A memory trick for the order: **head minus tail**. The arrowhead is the destination, the tail is where you start, and you always write head minus tail.

## Order matters
<!-- bite: 1682370c-d1b5-4cb9-bd58-1659ca729d86 -->

$\vec{AB}$ means "start at A, end at B". $\vec{BA}$ means "start at B, end at A". It is the same distance, but the opposite direction:

$$\vec{BA} = A - B = (1 - 4,\ 2 - 6) = (-3, -4) = -\vec{AB}$$

![Two panels. Left: A to B = B minus A = (3, 4), an arrow from A up to B. Right: B to A = A minus B = (minus 3, minus 4), an arrow from B down to A. Both have length 5.](../../images/vec-ab-vs-ba.svg)

Mix up the order and every sign comes out wrong, so always write it as end minus start.

## Adding it back: start + journey = destination
<!-- bite: c3c74c42-ed3a-4d9c-a3f7-82bf3894a90d -->

If you start at A and follow the instructions $\vec{AB}$, you land at B. So:

$$\text{start} + \text{journey} = \text{destination}, \qquad B = A + \vec{AB} = (1, 2) + (3, 4) = (4, 6)$$

Rearranged, journey = destination − start, which is $\vec{AB} = B - A$ again. Same idea, just flipped.

Remember this one: **subtract to find the journey, add to apply the journey.** Everything else (distance, direction, angles, lines) comes from those two moves. Adding a vector to a point is how you move a point along a direction.

## Length: how far
<!-- bite: 2ab74a48-d67a-4629-b08a-1cb25dedd1d5 -->

The length of $\vec{AB}$ is just the distance between the two points. The vector $(3, 4)$ is the long side of a right-angled triangle with sides 3 and 4 (look back at the picture), so Pythagoras gives it:

$$|\vec{AB}| = \sqrt{3^2 + 4^2} = \sqrt{25} = 5$$

In general, for a vector $(x, y)$ the length is $\sqrt{x^2 + y^2}$. In 3D, with a third coordinate $z$, you add one more square: $\sqrt{x^2 + y^2 + z^2}$. So $(2, 3, 6)$ has length $\sqrt{4 + 9 + 36} = \sqrt{49} = 7$.

**Length and direction are separate ideas.** The length is one number (5). The vector $(3, 4)$ is the length *and* the direction together. That pairing is what makes it a vector.

## Direction: the unit vector
<!-- bite: ab825cfc-f4c5-41bf-ab84-c0a6843b2a28 -->

Sometimes you care which way something points but not how far: which way a surface faces, or which way the wind blows. Then you divide the vector by its own length. What's left has length exactly 1, and it keeps only the direction:

$$\hat{v} = \frac{\vec{AB}}{|\vec{AB}|} = \frac{(3, 4)}{5} = (0.6,\ 0.8)$$

![The vector (3, 4) of length 5 drawn from the origin, and the unit vector (0.6, 0.8) along it, which ends on the circle of radius 1.](../../images/vec-unit-vector.svg)

Check: $\sqrt{0.6^2 + 0.8^2} = \sqrt{0.36 + 0.64} = 1$. ✓ This is called **normalising**. Part 3 shows why the angle formula needs it.

## The angle with the x-axis
<!-- bite: 96a19a09-c4a2-4dc7-a04c-4af00bedd18b -->

The same triangle gives the vector's angle from the x-axis. The side opposite the angle is 4 and the side next to it is 3, so:

$$\theta = \tan^{-1}\!\left(\frac{4}{3}\right) \approx 53.1^\circ$$

You can see that angle at A in the picture of $\vec{AB}$ above. (When the vector points left, $x < 0$, the calculator's $\tan^{-1}$ gives the wrong quarter of the circle. Programs use `atan2(y, x)`, which handles every direction.)

## Adding vectors and scaling them
<!-- bite: aae27060-8fd5-4b56-8e14-efb0ffa22e1f -->

Two more moves you'll use everywhere:

1. **Adding** two vectors means following one and then the other, tip to tail. You add the matching parts: $(3, 1) + (1, 2) = (4, 3)$.
2. **Scaling** a vector means multiplying every part by one number. $2 \times (1, 2) = (2, 4)$ goes twice as far the same way. $-1 \times (1, 2) = (-1, -2)$ turns it round.

![Left: u = (3, 1) followed tip to tail by v = (1, 2) reaches u + v = (4, 3). Right: v = (1, 2), 2v = (2, 4) twice as long, and minus v = (minus 1, minus 2) pointing the other way.](../../images/vec-add-and-scale.svg)

So "move 2× further along a direction" is just scaling, and a trip with a turn in it is two vectors added. Keep scaling in mind: part 2 is built on it.

## What vectors hold
<!-- bite: d18b077e-167f-4fb2-acea-089d464192e9 -->

Now you can see why so much is stored as vectors:

1. **Positions**: the corners of a shape, a robot arm's hand, a ship on a map.
2. **Directions**: the way a surface faces, the way the wind blows, the way a camera looks.
3. **Movements**: how far something moves, and its velocity.
4. **Lists of measurements**: a colour as (red, green, blue), a house as (rooms, size, age). The same maths works on them, even though they aren't arrows in space. Part 4 is about exactly this.

Each subject that uses vectors adds its own twist. Computer graphics, for example, keeps points and directions apart with a fourth number: see [[computer-graphics/11-vectors-in-graphics-1|Vectors in Graphics 1]].

## Common pitfalls
<!-- bite: 120e5b26-66b5-46a1-85b9-328bce81cb21 -->

1. **Start minus end.** $A - B$ gives the vector from B to A, pointing the wrong way. Always head minus tail.
2. **Treating the vector as a place.** $B - A = (3, 4)$ is a journey, not a point on the line from A to B. Part 2 shows this one in a picture.
3. **Forgetting to normalise.** When only the direction matters, divide by the length first, or the length sneaks into every answer.
4. **Using $\tan^{-1}(y/x)$ for a vector pointing left.** It gives the opposite direction. Use `atan2`.

## Check your understanding
<!-- bite: ac2a3f50-dc94-440f-b9fb-8e04ec26aa86 -->

Try each one before you open the answer.

1. <!-- q: gap id="4066fa7a" answers="5;3" -->
   Fill in the gaps. The vector from A = (2, 1) to B = (7, 4) is (___, ___).

   <details><summary>Answer</summary>

   (5, 3). Head minus tail: B − A = (7 − 2, 4 − 1) = (5, 3).

   </details>

2. <!-- q: mcq id="8f39cf14" -->
   P = (3, 5) and Q = (1, 2). Which is the vector from P to Q?

   - [ ] (2, 3)
   - [x] (−2, −3)
   - [ ] (4, 7)

   <details><summary>Answer</summary>

   (−2, −3). From P to Q is Q − P = (1 − 3, 2 − 5). The vector from Q to P would be (2, 3): same length, opposite way.

   </details>

3. <!-- q: exact id="f5ee08e6" answer="13" -->
   What is the length of the vector from (1, 1) to (6, 13)?

   <details><summary>Answer</summary>

   13. The vector is (5, 12), and √(25 + 144) = √169 = 13.

   </details>

4. <!-- q: gap id="a622528d" answers="0.8;0.6" -->
   Fill in the gaps. The unit vector of (8, 6) is (___, ___).

   <details><summary>Answer</summary>

   (0.8, 0.6). The length is √(64 + 36) = 10, and (8, 6) / 10 = (0.8, 0.6).

   </details>

5. <!-- q: open id="62236cc0" -->
   Why is the vector B − A not a point on the line from A to B? Use A = (1, 2), B = (4, 6) in your answer.

   <details><summary>Answer</summary>

   B − A = (3, 4) is a journey: 3 right and 4 up. It says how far and which way, but not where you start. The point (3, 4) is not on the line from (1, 2) to (4, 6) at all. To turn the journey into a place you add it to a starting point: A + (B − A) = B.

   </details>

6. <!-- q: mcq id="d2b29137" -->
   A boat's velocity is (0, 4) km/h and the current pushes it (3, 0) km/h. Which vector is the boat's real velocity over the ground?

   - [ ] (3, −4)
   - [x] (3, 4)
   - [ ] (0, 12)

   <details><summary>Answer</summary>

   (3, 4). Two pushes at once add tip to tail: (0, 4) + (3, 0) = (3, 4), which is 5 km/h over the ground.

   </details>

## Check your understanding: worked problems
<!-- bite: 294496c0-bf59-4bb4-ad00-650eb7b616c6 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="6a11638b" answer="7" -->
   A = (1, 2, 3) and B = (3, 5, 9). How far apart are A and B?

   <details><summary>Answer</summary>

   7. B − A = (2, 3, 6), and √(4 + 9 + 36) = √49 = 7.

   </details>

2. <!-- q: gap id="8af42e10" answers="9;3" -->
   Fill in the gaps. You start at (2, −1) and follow the vector (7, 4). You land at (___, ___).

   <details><summary>Answer</summary>

   (9, 3). Start + journey = destination: (2 + 7, −1 + 4).

   </details>

3. <!-- q: exact id="2d15540f" answer="36.87" sigfigs="3" -->
   What angle, in degrees, does the vector from (0, 0) to (8, 6) make with the x-axis?

   <details><summary>Answer</summary>

   About 36.9°. tan⁻¹(6/8) = tan⁻¹(0.75) ≈ 36.87°.

   </details>

4. <!-- q: points id="5b2054f9" xmin="-2" xmax="7" ymin="-2" ymax="7" step="1" snap="1" answer="5,2 4,6 -1,4" labels="u+v,2v,v−u" tolerance="0.3" -->
   u = (3, −1) and v = (2, 3). Starting from the origin each time, place the point you reach by following u + v, then 2v, then v − u.

   <details><summary>Answer</summary>

   u + v = (3 + 2, −1 + 3) = (5, 2). 2v = (4, 6). v − u = (2 − 3, 3 − (−1)) = (−1, 4).

   </details>

5. <!-- q: sketch id="a563e412" -->
   Draw the points A = (2, 1) and B = (5, 5) on squared paper. Draw the vector from A to B as an arrow, mark its across and up parts, and write its length.

   <details><summary>Answer</summary>

   ![The vector from A (1, 2) to B (4, 6) for comparison: 3 across, 4 up, length 5, an arrow from tail A to head B.](../../images/vec-a-to-b.svg)

   What to check:
   - The arrow starts at A (the tail) and its head is at B.
   - The across part is 5 − 2 = 3 and the up part is 5 − 1 = 4.
   - The length is √(9 + 16) = 5, the same as the picture above, because it is the same vector (3, 4) from a different start.

   </details>

## Practice: independent tasks
<!-- bite: 3401337b-5de3-4833-893c-b215b2ca4040 -->

1. **Pick three pairs of points** on squared paper, one pair where B is to the left of A. For each, find $B - A$, its length, its unit vector and its angle. **Done when** each unit vector checks out to length 1 and the left-pointing one has an angle between 90° and 270°.
2. **Write a five-line Python function** `vec(a, b)` that returns `b - a` for two tuples, and `length(v)`. Test it on $A = (1, 2)$, $B = (4, 6)$. **Done when** it prints `(3, 4)` and `5.0`.

## Before moving on
<!-- bite: a6a99396-0ca1-4c99-b43c-d5d0db7974e1 -->

You can tell a point from a vector, find the vector from A to B as head minus tail, add it back with start + journey = destination, and get its length, unit vector and angle. **Next:** [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|Vectors 2: The Line Between Two Points]]. $A + (B - A)$ only ever lands you on B. Part 2 adds one number, $t$, so you can stop anywhere along the way.

## Related
<!-- bite: 2418cf8c-f084-46b1-9917-ffdd28ba536c -->

- [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|Vectors 2]]: the line between two points
- [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and determinants]]: what moves vectors around
- [[computer-graphics/11-vectors-in-graphics-1|Vectors in Graphics 1]]: points, directions and $w$
- [[mathematics/04-linear-algebra/index|Linear algebra map]]

## About this lesson
<!-- bite: 7afd7d21-b7b4-4225-92cd-7d0f7e75f76f -->

**Level:** Beginner. **Covers:** points versus vectors; the vector from A to B (head minus tail); why order matters; start + journey = destination; length, unit vector and angle; adding and scaling vectors; what vectors hold.

Part 1 of 4 on vectors, in the linear algebra section, after [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|matrices and determinants]]. It was written in November 2026 as part of computer graphics, from a study conversation the author had while revising vectors, and moved here on 2026-12-01, when vectors became a maths topic that graphics links to. The running example $A = (1, 2)$, $B = (4, 6)$ comes from that conversation.
