---
id: d773bef2-9bd4-4848-a4f2-2ed8dcdfbcb6
---

# Space and Transforms

A 2D game needs two numbers to place a thing. A 3D game needs three, plus which way it faces. How do we say where a stall's sign is, when the stall can be anywhere and turned any way?

## Before you start
<!-- bite: c49c96a5-c5a0-4d0f-9708-270f4f1694e3 -->

You've finished the 2D lessons up to [[game-development/19-shipping-a-game|Shipping a Game]]. Vectors from [[mathematics/04-linear-algebra/index|Linear Algebra]] help but aren't needed: this lesson explains the pieces it uses.

After this lesson you will be able to:

- say where a point is in 3D with x, y and z, and which way each axis points;
- find a distance and a direction between two points;
- turn a point about the y axis by an angle;
- work out where a child (a sign on a stall) is in the world from its parent's position, turn and size.

## What a transform is
<!-- bite: a146c0b8-a935-47ca-ac5d-eaae2fd19bda -->

A **transform** is the three things that place an object in a 3D world: its **position** (where it is), its **rotation** (which way it faces) and its **scale** (how big it is). Every object in a 3D game carries one.

Our second game, **Market Maze**, happens in a market seen from behind Ada's shoulder. The market is a grid of stalls 2 m square. Each stall has a sign above its front. If we move or turn the stall, the sign must come with it. Transforms are how that happens without us moving the sign by hand.

## Think of it like this
<!-- bite: ba76e8aa-cd7f-4664-838f-27d9fcec5641 -->

Stand in a market and describe where the tomato seller's signboard is. You wouldn't give its distance from the market gate. You'd say "it's on top of Mama Titi's stall, at the front". That's a **local** position: relative to something else. The gatekeeper, who only knows positions from the gate, needs the **world** position, so he adds where Mama Titi's stall is. If Mama Titi turns her stall to face the other aisle, the sign turns with it.

Where the picture stops working: a real signboard is nailed on. In a game, the "nail" is just a rule: child position = parent's transform applied to the local position, recomputed every frame.

## Terms used in this lesson
<!-- bite: e446111d-2c45-4580-b853-2b0c7d1be253 -->

1. **Axis**: An axis is one direction you can measure along. 3D has three: x, y and z.
2. **Vector**: A vector is a list of numbers, here three, that means either a position or a direction with a length.
3. **Local position**: A local position is where something is measured from its parent.
4. **World position**: A world position is where something is measured from the world's origin, (0, 0, 0).
5. **Yaw**: Yaw is turning about the up axis (y), the way you turn your head to look left or right.
6. **Scene graph**: A scene graph is the tree of parents and children in a game: the market holds the stalls, each stall holds its sign.

## 1. Three axes
<!-- bite: d120c335-7f3d-4e32-a8bf-499cd64b9938 -->

Three.js, which Market Maze uses, has **x to the right, y up and z towards you** (out of the screen). That means looking "forward" into the screen is looking along **−z**. Godot uses the same; Unity has z pointing away from you, so check your tool.

![Three.js axes: x to the right, y up, z towards you; a stall at (7, 0, 5) with its sign at local (0, 1.8, 1) ends up at world (7, 1.8, 6)](images/gd3-axes-and-parent.svg)

Market Maze is in metres. The floor is the plane y = 0. A cell at column $c$, row $r$ of the market map has its centre at $x = 2c + 1$, $z = 2r + 1$, so the stall in column 3, row 2 stands at (7, 0, 5).

## 2. Distance and direction
<!-- bite: d6faf83a-7903-4679-94c4-42ab2411304b -->

The **length** of a vector $(x, y, z)$ is

$$|v| = \sqrt{x^2 + y^2 + z^2}$$

In words: square each part, add them, take the square root. That's Pythagoras in 3D.

Ada stands at (3, 0, 3) and a goat at (7, 0, 6). The vector from Ada to the goat is goat − Ada = (4, 0, 3). Its length is $\sqrt{16 + 0 + 9} = 5$ m.

To **normalise** a vector is to divide it by its length, which keeps its direction and makes its length 1: (4, 0, 3) / 5 = (0.8, 0, 0.6). A length-1 vector is a pure direction. Multiply it by a speed and you get a velocity. The picture of the axes above shows the directions; Pythagoras's picture is the right triangle with sides 4 and 3.

## 3. Turning about y
<!-- bite: 9b52647c-36e5-45fa-9b90-382699e4b16f -->

Turning a point $(x, y, z)$ by an angle $\theta$ about the y axis:

$$x' = x\cos\theta + z\sin\theta, \qquad y' = y, \qquad z' = -x\sin\theta + z\cos\theta$$

In words: y doesn't change (we're turning about it), and x and z swap their shares according to the angle. A positive angle turns anticlockwise when you look down from above, so +z turns towards +x.

![Seen from above: turning the stall by 0, 90 and 180 degrees about y carries its sign from (7, 6) to (8, 5) to (7, 4)](images/gd3-turning.svg)

Code needs the angle in **radians**: radians = degrees × π / 180, so 90° is π/2 = 1.5708.

## 4. Worked examples: parent and child
<!-- bite: f8d23c09-b2d9-4149-ac18-e3ae074dbf07 -->

The stall is at (7, 0, 5). Its sign's local position is (0, 1.8, 1): 1.8 m up, 1 m to the front (the +z face, the edge of its 2 m square). The rule:

**world = parent position + turn(parent scale × local)**

**Example 1: no turn.** world = (7, 0, 5) + (0, 1.8, 1) = **(7, 1.8, 6)**.

**Example 2: stall turned 90°.** Turn (0, 1.8, 1): $x' = 0 + 1 \times 1 = 1$, $z' = -0 + 1 \times 0 = 0$, so (1, 1.8, 0). Add the stall: **(8, 1.8, 5)**. The sign is now on the +x side.

**Example 3: turned 180°.** $\cos 180° = -1$, $\sin 180° = 0$: (0, 1.8, −1). World **(7, 1.8, 4)**: the back.

## 4. Worked examples: scale and odd angles
<!-- bite: 40c4bbb5-ea73-4a36-985c-be136d887af9 -->

**Example 4: scale 1.5, no turn.** 1.5 × (0, 1.8, 1) = (0, 2.7, 1.5). World **(7, 2.7, 6.5)**: a bigger stall carries its sign higher and further out.

**Example 5: turned 30°.** $\sin 30° = 0.5$, $\cos 30° = 0.866$. $x' = 1 \times 0.5 = 0.5$, $z' = 1 \times 0.866 = 0.866$. World **(7.5, 1.8, 5.866)**.

The checks: in every example the sign stays 1.8 m up, because turning about y never changes y.

## 5. Why the order matters
<!-- bite: d8e6cf87-d510-4c65-82da-d1f515a91204 -->

The rule always goes **scale, then rotate, then translate (move)**. Do it in another order and you get a different point.

![Order matters: scale, then turn, then move gives (8, 1.8, 5); moving first and then turning about the world origin gives (6, 1.8, -7)](images/gd3-order.svg)

Move the sign to (7, 1.8, 6) first and then turn 90°, and the turn happens about the **world's** origin, swinging the sign to (6, 1.8, −7): outside the market. Engines combine scale, rotation and position into one 4 × 4 **matrix** per object so the order is built in; [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] shows how.

## 6. The scene graph
<!-- bite: 4ce91af9-90e0-44b3-8658-93e5936c11ca -->

A game keeps its objects in a tree. Market Maze's looks like this:

```text
scene
├── floor
├── market
│   ├── stall (7, 0, 5)
│   │   └── sign (local 0, 1.8, 1)
│   └── … 62 more stalls
├── Ada
└── goat
```

Each object stores only its **local** transform. Its world transform is its parent's world transform applied to its local one, all the way up the tree. Move the market and every stall and sign moves with it, for free. That's the whole point.

## Common pitfalls
<!-- bite: db76b9ea-4090-4e3e-8ef1-b154b3b77aef -->

1. **Degrees where radians are wanted.** `Math.sin(90)` is sin of 90 radians, about 0.894, not 1.
2. **Moving before turning.** The object swings round the world's origin instead of turning in place.
3. **Setting a child's world position by hand.** Next frame the parent moves and the child is left behind. Set the local position and let the tree do the rest.
4. **Forgetting which way z points.** In Three.js forward is −z. A character walking along +z walks towards the camera.

## Check your understanding
<!-- bite: cb706d4b-93d4-4c4a-9202-6e48bcc3035a -->

1. <!-- q: exact id="b4fdb9b4" answer="(10, 1, 6)" accept="10,1,6|10, 1, 6" -->
   A stall stands at (10, 0, 4) with no turn and scale 1. Its lamp's local position is (0, 1, 2). Where is the lamp in the world?

   <details><summary>Answer</summary>

   (10, 0, 4) + (0, 1, 2) = (10, 1, 6).

   </details>

2. <!-- q: exact id="1be8e3f0" answer="10" -->
   How far apart are the points (2, 0, 1) and (8, 0, 9)?

   <details><summary>Answer</summary>

   The difference is (6, 0, 8). $\sqrt{36 + 64} = \sqrt{100} = 10$.

   </details>

3. <!-- q: mcq id="5a6cc876" -->
   A parent object at (5, 0, 5) is turned 90° about y. Its child's local position is (1, 0, 0). Where is the child in the world?

   - [ ] (6, 0, 5)
   - [x] (5, 0, 4)
   - [ ] (5, 0, 6)
   - [ ] (4, 0, 5)

   <details><summary>Answer</summary>

   Turn (1, 0, 0) by 90°: $x' = 1 \times 0 + 0 = 0$, $z' = -1 \times 1 + 0 = -1$, so (0, 0, −1). Add the parent: (5, 0, 4).

   </details>

4. <!-- q: open id="2f0b5259" -->
   Why does a game store a sign's position relative to its stall instead of in world coordinates?

   <details><summary>Answer</summary>

   So that when the stall moves or turns, the sign comes with it automatically. Its world position is worked out from the stall's transform every frame; nobody has to update it by hand.

   </details>

## Check your understanding: worked problems
<!-- bite: a3155f73-a43d-4672-a104-8f7db6d5ebc6 -->

1. <!-- q: exact id="683d61eb" answer="(3, 4, 5)" accept="3,4,5|3, 4, 5" -->
   A crate at (3, 0, 3) has scale 2 and no turn. A label on it has local position (0, 2, 1). Where is the label in the world?

   <details><summary>Answer</summary>

   Scale first: 2 × (0, 2, 1) = (0, 4, 2). No turn. Add the crate: (3, 4, 5).

   </details>

2. <!-- q: exact id="6f46f854" answer="0.7854" tolerance="0.0001" -->
   What is 45° in radians, to four decimal places?

   <details><summary>Answer</summary>

   45 × π / 180 = π / 4 = 0.7854.

   </details>

3. <!-- q: exact id="b1f13c6f" answer="(0, 0, -1)" accept="0,0,-1|0, 0, -1|(0,0,-1)" -->
   Normalise the vector (0, 0, −5).

   <details><summary>Answer</summary>

   Its length is 5. (0, 0, −5) / 5 = (0, 0, −1): straight forward, into the screen.

   </details>

## Before moving on
<!-- bite: 3e2a1e22-e8ca-4ae8-ab38-a56924e083b0 -->

You can place a point in 3D, find the distance and direction between two points, turn a point about y, and find a child's world position from its parent's transform, in the right order.

**Next:** [[game-development/21-the-3d-rendering-pipeline|The 3D Rendering Pipeline]]. We know where every corner of every stall is in the world. How do those corners become pixels on a flat screen?

## Do it in your tool
<!-- bite: b460db58-ab06-47d3-8e57-996293e116fd -->

- [[game-development/libraries/canvas-threejs/20-transforms-and-the-scene-graph/index|Canvas and Three.js: Transforms and the Scene Graph]]

## About this lesson
<!-- bite: 07a191b1-0c66-40f6-9696-e5b5d5095883 -->

- **Level:** intermediate. Core lesson 20 of [[game-development/index|Game Development]], the first of the 3D lessons.
- **Checked:** every position, distance and radian value here is asserted by `scripts/diagrams/gamedev3d.py` before it draws the pictures.
- **Written:** 2026-12-09.
