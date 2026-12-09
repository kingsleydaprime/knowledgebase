---
id: b633fc74-3aef-4d90-b45e-faf362fafad8
---

# Tile Maps

Ada can jump, but she's falling through empty sky. How do you build a whole level without placing every block in code?

## Before you start
<!-- bite: bdbdac48-062a-4a44-a328-3dd5088b629e -->

You've done [[game-development/06-movement-and-gravity|Movement and Gravity]].

After this lesson you will be able to:

- describe a level as a grid of tiles written as text;
- turn a pixel position into the tile it's in, and a tile into its pixel corner;
- decide what's solid, including outside the edges of the map.

## What a tile map is
<!-- bite: 5dc873fb-1f6b-44a6-83f1-5594af85f0b4 -->

A **tile map** is a level made of equal squares called **tiles**, laid out on a grid, like floor tiles in a kitchen. Each square is one kind of thing: rooftop, empty sky, a puff-puff, a goat's starting spot. Rooftop Runner's tiles are 32 × 32 pixels, and its first level is 40 tiles wide and 11 high.

## The level as text
<!-- bite: 42f08296-ffb7-4d35-9dbf-d00cd9fcaf57 -->

Because the grid is regular, the level can be written as plain text, one character per tile, and edited in any text editor:

```text
........................................
........................................
................*.*.....................
...............#####.........*..........
........*.............###...###.......F.
.......###.......................######.
..*...........................*.........
.P...####...G..##.........#####.........
########..##########...########...######
########..##########...########...######
########..##########...########...######
```

`#` is a rooftop, `.` is empty, `P` is where Ada starts, `*` a puff-puff, `G` a goat, `F` the flag.

## Think of it like this
<!-- bite: b02ef20f-0106-4516-8588-7c231215f0c2 -->

Think of a page of squared exercise paper. To say where something is, you don't measure in millimetres; you say "third square across, sixth down". A tile map does the same: the game measures Ada in pixels, but asks the map questions in squares. Where the picture stops working: on paper you count from 1; in code, tiles are counted from 0, so the first column is column 0.

## Terms used in this lesson
<!-- bite: 5d0883a9-16ff-44e9-b283-69421b9a18c0 -->

1. **Tile**: A tile is one square of the grid, here 32 × 32 px.
2. **Tile coordinates**: Tile coordinates (tx, ty) say which column and row a tile is in, counting from 0 at the top-left.
3. **Pixel coordinates**: Pixel coordinates (x, y) say where something is in the level in pixels, also from the top-left.
4. **Solid**: A tile is solid if things can't pass through it. Here only `#` is solid.

## 1. The level, drawn
<!-- bite: 8421293d-baa5-420c-96fb-d7ae11c43526 -->

![Level 1 as a 40 by 11 grid of 32 px tiles, with rooftops, puff-puff, a goat, the flag and Ada's start marked; pixel (100, 200) falls in tile (3, 6)](images/gd-level-grid.svg)

The whole level is 40 × 32 = 1280 px wide and 11 × 32 = 352 px high. The screen is 640 px wide, so you see half the level at a time; the camera comes later.

## 2. From pixels to tiles
<!-- bite: 8a6529f1-1e34-4f8e-b771-632ed79b85f4 -->

To find which tile a pixel is in, divide by the tile size and round **down**:

```ts
const toTile = (px: number) => Math.floor(px / 32);
```

"Round down" matters. Pixel 31.9 is still in tile 0, because tile 0 covers 0 up to (not including) 32. Pixel 32 is the first pixel of tile 1.

And back: the top-left corner of tile (tx, ty) is at pixel (tx × 32, ty × 32).

## 3. Worked examples
<!-- bite: 942fa9de-cd3a-4d67-b13f-a30240ffd26f -->

**Example 1: the point in the picture.** Pixel (100, 200): 100 ÷ 32 = 3.125, round down to 3; 200 ÷ 32 = 6.25, round down to 6. **Tile (3, 6).**

**Example 2: an edge.** Pixel (32, 64): 32 ÷ 32 = 1 and 64 ÷ 32 = 2 exactly. **Tile (1, 2)**: an edge pixel belongs to the tile it starts.

**Example 3: just before an edge.** Pixel (31.9, 0): 31.9 ÷ 32 = 0.997, round down to 0. **Tile (0, 0).**

**Example 4: tile to pixels.** The `#` at tile (5, 8) has its top-left at (5 × 32, 8 × 32) = **(160, 256)** and covers x from 160 to 192, y from 256 to 288.

**Example 5: placing Ada on her start tile.** `P` is at tile (1, 7). Ada's box is 20 wide and 28 tall. Centre her across the tile and stand her on its floor:

- x = 1 × 32 + (32 − 20) ÷ 2 = 32 + 6 = **38**
- y = (7 + 1) × 32 − 28 = 256 − 28 = **228**

Her feet are at 228 + 28 = 256, the top of the rooftop in row 8.

## 4. Outside the map
<!-- bite: cbb7d8b7-300e-4e1d-b9a7-a7bed8de78f3 -->

What's at tile (−1, 3) or (5, 11)? The map has to answer, because Ada will ask. Rooftop Runner decides:

1. **Left and right of the map are solid,** so Ada can't run off the sides.
2. **Above the map is empty,** so a high jump doesn't hit an invisible ceiling.
3. **Below the map is empty,** so falling into a gap means falling out of the level, which costs a life.

These are game-design decisions written as code. A different game might wrap around, or put a floor under everything.

## Common pitfalls
<!-- bite: e8ea396d-5c6e-472c-8b07-3f76d7afeebc -->

1. **Rounding instead of rounding down.** `Math.round(31.9 / 32)` is 1, the wrong tile. Always floor.
2. **Negative pixels.** `Math.floor(-1 / 32)` is −1, which is right; cutting off the decimal (`Math.trunc`) gives 0, which is wrong.
3. **Rows of different lengths.** One missing `.` shifts a whole row. Check every row has the same length when loading.
4. **Mixing up (row, column).** The text is stored row by row, so the lookup is `rows[ty][tx]`: y first.

## Check your understanding
<!-- bite: 2c72e8ae-9e17-4944-869e-b9fcef6eb8ea -->

1. <!-- q: exact id="d1e2f3a4" answer="(4, 2)" accept="4,2|4, 2" -->
   Tiles are 32 px. Which tile, written (tx, ty), contains pixel (150, 70)?

   <details><summary>Answer</summary>

   150 ÷ 32 = 4.69 → 4; 70 ÷ 32 = 2.19 → 2. Tile (4, 2).

   </details>

2. <!-- q: exact id="b5c6d7e8" answer="(224, 96)" accept="224,96|224, 96" -->
   Tiles are 32 px. Where is the top-left corner of tile (7, 3), in pixels?

   <details><summary>Answer</summary>

   (7 × 32, 3 × 32) = (224, 96).

   </details>

3. <!-- q: exact id="f9a0b1c2" answer="0" -->
   Tiles are 16 px. Which column contains pixel x = 15.99?

   <details><summary>Answer</summary>

   15.99 ÷ 16 = 0.999, round down to 0.

   </details>

4. <!-- q: open id="d3e4f5a6" -->
   Why does Rooftop Runner treat the area left and right of the map as solid, but the area below it as empty?

   <details><summary>Answer</summary>

   Solid sides keep Ada inside the level without building walls into every map. Empty space below means a gap in the rooftops is a real drop: she falls out of the level and loses a life, which is the danger the gaps are there to create.

   </details>

## Check your understanding: worked problems
<!-- bite: 3ca2bc36-93b2-4cbb-8c72-850023d39d1c -->

1. <!-- q: exact id="b7c8d9e0" answer="36" -->
   Tiles are 32 px and a box 24 px wide starts on tile column 1, centred across the tile. What is the box's x?

   <details><summary>Answer</summary>

   x = 1 × 32 + (32 − 24) ÷ 2 = 32 + 4 = 36.

   </details>

2. <!-- q: exact id="f1a2b3c4" answer="160" -->
   Tiles are 32 px. A box 32 px tall stands on the top of a rooftop in row 6. What is its y?

   <details><summary>Answer</summary>

   The top of row 6 is at 6 × 32 = 192. The box's top is 192 − 32 = 160.

   </details>

## Before moving on
<!-- bite: 50cae983-3ce9-47f1-86f5-833338695161 -->

You can turn pixels into tiles and back, and say what the map answers outside its edges.

**Next:** [[game-development/08-collision-detection|Collision Detection]]. The map knows which tiles are solid; next we need to know when Ada's box is touching one.

## Do it in your tool
<!-- bite: dec8c5ba-a80c-403f-9c5b-1980226e541c -->

- [[game-development/libraries/canvas-threejs/06-the-level-as-a-grid/index|Canvas and Three.js: The Level as a Grid]]

## About this lesson
<!-- bite: 9075f294-0a06-436f-95aa-d8f21efe4635 -->

- **Level:** beginner. Core lesson 7 of [[game-development/index|Game Development]].
- **Checked:** the level, the tile and pixel conversions and Ada's start (38, 228) are asserted by `scripts/diagrams/gamedev.py`; the level file is [`game-development/data/level1.txt`](https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/level1.txt).
- **Written:** 2026-12-09.
