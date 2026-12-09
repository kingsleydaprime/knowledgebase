---
id: 841695d9-648b-4bc7-a9e7-6c46230435b7
---

# The 3D Rendering Pipeline

Every stall has corners at known places in the world. The screen is flat and 1280 pixels wide. Which pixel does each corner land on, and what colour is it?

## Before you start
<!-- bite: 93db5b01-c73a-4d78-b607-4c51467ac24a -->

You've done [[game-development/20-space-and-transforms|Space and Transforms]].

After this lesson you will be able to:

- say what a mesh is, and count its vertices and triangles;
- name the stages that turn triangles into pixels;
- project a point in front of the camera onto the screen by hand;
- say how the depth buffer decides which surface is in front;
- work out how bright a surface is from the angle of the light.

## What the rendering pipeline is
<!-- bite: 1ef1a764-7eac-4aa7-80df-fdeca93742ce -->

The **rendering pipeline** is the fixed list of steps a graphics card follows, every frame, to turn the triangles of a 3D world into the coloured pixels of one picture. Two of the steps are small programs you write, called **shaders**; the rest the card does by itself.

In Market Maze, Three.js runs this pipeline for us. We still need to know it, because every slow frame, every flickering wall and every "why is it black?" is one of these steps.

## Think of it like this
<!-- bite: 5d24b90b-4b06-4561-b5e5-46ee700bc367 -->

Think of painting the market through a window. Hold your head still, close one eye, and trace on the glass the outline of each stall as you see it. Far stalls trace small, near stalls trace big. Where a near stall hides a far one, you paint only the near one. Then you colour each patch by how much sunlight falls on it. That's the pipeline: **trace (project), hide (depth test), colour (shade)**.

Where the picture stops working: you trace whole stalls; the card traces only triangles, millions of them, one at a time.

## Terms used in this lesson
<!-- bite: 1ef7b02f-aac9-4198-8ccc-b13c9f27d0f3 -->

1. **Vertex**: A vertex is one corner of a triangle, with a position and usually a direction (its normal) and a texture position.
2. **Mesh**: A mesh is a shape made of triangles, stored as a list of vertices and which three vertices make each triangle.
3. **Normal**: A normal is a length-1 vector pointing straight out of a surface. It says which way the surface faces.
4. **Fragment**: A fragment is one pixel's worth of one triangle: a candidate colour for one pixel.
5. **Field of view (FOV)**: The field of view is the angle from the bottom to the top of what the camera sees.
6. **Depth buffer**: The depth buffer is a second picture, the same size as the screen, that stores how far away the nearest thing drawn at each pixel is.

## 1. Meshes are triangles
<!-- bite: ddc6b9b9-5fca-40b4-b5b8-4c9f0f1cd637 -->

Every 3D shape a game draws is triangles. A stall is a box. A box has 6 faces; each square face is 2 triangles, so **12 triangles**. It has 8 corners, but each face needs its own normal for the lighting, so a box mesh stores **24 vertices** (4 per face) and lists 12 × 3 = **36** corner numbers to say which vertices make each triangle. That's exactly what Three.js's `BoxGeometry` builds.

## 2. The stages
<!-- bite: a3d55caf-78db-4023-8876-33732f2373d2 -->

![The 3D pipeline: vertices go through the vertex shader, the perspective divide, rasterising, the fragment shader and the depth test to become pixels](images/gd3-pipeline.svg)

1. The **vertex shader** runs once per vertex. It applies the object's transform (local → world), then the camera's (world → camera space, where the camera sits at the origin looking along −z), then the projection.
2. The **perspective divide** shrinks far things.
3. **Rasterising** finds which pixels each triangle covers.
4. The **fragment shader** runs once per covered pixel and works out its colour.
5. The **depth test** keeps the nearest fragment at each pixel.

## 3. Perspective: divide by distance
<!-- bite: 84f56bbb-c918-4e64-b509-457ff7b34280 -->

A point at camera-space $(x, y, z)$ is in front of the camera when $z$ is negative. Its distance ahead is $-z$. The divide:

$$x_{\text{ndc}} = \frac{f}{a}\cdot\frac{x}{-z}, \qquad y_{\text{ndc}} = f\cdot\frac{y}{-z}, \qquad f = \frac{1}{\tan(\text{FOV}/2)}$$

In words: divide sideways and up positions by distance, so far things move towards the centre. $f$ zooms for the field of view and $a$ (width ÷ height) stops a wide screen stretching things. The results run from −1 (left, bottom) to +1 (right, top). Then to pixels:

$$p_x = \frac{x_{\text{ndc}} + 1}{2}\,W, \qquad p_y = \frac{1 - y_{\text{ndc}}}{2}\,H$$

![Seen from the side: points (1, 0, -5) and (2, 0, -10) lie on the same line through the camera, so both land at screen x 764.7](images/gd3-perspective.svg)

## 4. Worked examples: projecting
<!-- bite: 2c2a88de-e1a9-4690-bba1-3abc3be21c85 -->

Camera FOV 60°, screen 1280 × 720, so $a = 1.7778$ and $f = 1/\tan 30° = 1.7321$.

**Example 1: straight ahead.** (0, 0, −5): both ndc values are 0. Pixel **(640, 360)**, the centre.

**Example 2: 1 m right, 5 m ahead.** (1, 0, −5): $x/-z = 0.2$; $x_{\text{ndc}} = 1.7321 / 1.7778 \times 0.2 = 0.1949$. $p_x = 1.1949 / 2 \times 1280 = $ **764.7**.

**Example 3: twice as far, twice as wide.** (2, 0, −10): $x/-z$ is still 0.2, so **764.7** again. Same line from the eye, same pixel.

**Example 4: half as far.** (1, 0, −2.5): $x/-z = 0.4$, $x_{\text{ndc}} = 0.3897$, $p_x = $ **889.4**. Nearer means further from the centre: bigger.

**Example 5: 1 m up.** (0, 1, −5): $y_{\text{ndc}} = 1.7321 \times 0.2 = 0.3464$. $p_y = (1 - 0.3464)/2 \times 720 = $ **235.3**. Up on screen is a smaller $p_y$, as on the canvas.

## 5. The depth buffer
<!-- bite: 606195a3-8bc7-4075-9f00-1c3e41ca2891 -->

Two stalls overlap on screen; which one shows? Before drawing a fragment, the card looks up the depth buffer at that pixel. If the new fragment is nearer, it's drawn and its depth stored; otherwise it's thrown away.

**Example:** a goat's fragment at depth 7.9 m arrives at pixel (700, 400) first and is drawn. Then a stall's fragment at 4.2 m arrives at the same pixel: 4.2 < 7.9, so the stall replaces the goat. A third fragment at 9.0 m is thrown away. The order you draw in doesn't matter for solid objects; the depth buffer sorts it out per pixel.

The depth buffer has limited precision. Two surfaces at almost the same depth (a poster painted flat on a wall) flicker between each other as the camera moves. That's **z-fighting**; the fix is to move one surface a little off the other.

## 6. Light: the Lambert rule
<!-- bite: 61eb0bb0-edca-49b1-ad3d-239f71fc9240 -->

The simplest lighting says a surface is as bright as the cosine of the angle between its normal $n$ and the direction to the light $l$:

$$\text{brightness} = \max(0,\; n \cdot l) = \max(0,\; \cos\theta)$$

In words: facing the light straight on, full brightness; tilted away, dimmer; facing away, black (not negative). $n \cdot l$ (the **dot product**) is $n_x l_x + n_y l_y + n_z l_z$, which equals $\cos\theta$ when both have length 1.

![Lambert lighting: a floor facing up, lit from 60 degrees off vertical, gets cos 60 = 0.5 of the full light](images/gd3-lambert.svg)

## 7. Worked examples: brightness
<!-- bite: 5415da96-2767-4c41-8ccc-cee95fb6f604 -->

**Example 1: noon.** Floor normal (0, 1, 0), sun straight up (0, 1, 0). $n \cdot l = 1$: **full**.

**Example 2: afternoon.** Sun 60° from vertical: $l = (\sin 60°, \cos 60°, 0) = (0.866, 0.5, 0)$. $n \cdot l = 0.5$: **half**.

**Example 3: one sun, two faces.** $l = (0.6, 0.8, 0)$. A stall's top, $n = (0, 1, 0)$: **0.8**. Its +x side, $n = (1, 0, 0)$: **0.6**. That difference is what makes a box look like a box.

**Example 4: the sun below.** $l = (0, -1, 0)$, floor facing up: $n \cdot l = -1$, clamped to **0**. Without the clamp, the floor would be lit with negative light.

## Common pitfalls
<!-- bite: 7f4b66c1-a191-4879-b09f-f224bc64f570 -->

1. **Everything black.** A lit material with no light in the scene, or the normals pointing inwards.
2. **The camera inside the object.** Nothing nearer than the camera's *near* distance is drawn, so a camera pushed into a stall sees through it.
3. **Stretched on wide screens.** The aspect $a$ wasn't updated when the window changed size.
4. **Z-fighting.** Two faces at the same depth; offset one.

## Check your understanding
<!-- bite: b3422148-8ea8-4508-8cd8-5dd2c3a96faa -->

1. <!-- q: exact id="4f4d4b19" answer="764.7" tolerance="0.1" -->
   FOV 60°, screen 1280 × 720. A point at camera-space (3, 0, −15) lands at what pixel x?

   <details><summary>Answer</summary>

   $x/-z = 3/15 = 0.2$, the same as (1, 0, −5). So 764.7.

   </details>

2. <!-- q: mcq id="8c2d54ce" -->
   Which stage decides which of two overlapping triangles you see at a pixel?

   - [ ] the vertex shader
   - [ ] rasterising
   - [x] the depth test
   - [ ] the perspective divide

   <details><summary>Answer</summary>

   The depth test compares each fragment's depth with the nearest one stored so far at that pixel.

   </details>

3. <!-- q: exact id="643e1dce" answer="0" -->
   A wall faces +x, normal (1, 0, 0). The light direction is (−1, 0, 0). What is its Lambert brightness?

   <details><summary>Answer</summary>

   $n \cdot l = -1$, clamped to 0. The wall faces away from the light.

   </details>

4. <!-- q: open id="f6a0c5c0" -->
   A box has 8 corners. Why does its mesh store 24 vertices?

   <details><summary>Answer</summary>

   Each face needs its own normal for lighting, and a vertex carries one normal. A corner is shared by three faces pointing three different ways, so it's stored three times: 8 × 3 = 24, or 4 per face × 6 faces.

   </details>

## Check your understanding: worked problems
<!-- bite: 06bfe948-a854-47c5-8ccd-aca9f2353d08 -->

1. <!-- q: exact id="408b0761" answer="484.7" tolerance="0.1" -->
   FOV 60°, screen 1280 × 720. A point at camera-space (0, −1, −5) lands at what pixel y?

   <details><summary>Answer</summary>

   $y_{\text{ndc}} = 1.7321 \times (-1/5) = -0.3464$. $p_y = (1 + 0.3464)/2 \times 720 = 484.7$. Below the centre.

   </details>

2. <!-- q: exact id="fd736e84" answer="0.8" -->
   A surface's normal is (0, 0, 1). The light direction is (0, 0.6, 0.8). How bright is it?

   <details><summary>Answer</summary>

   $n \cdot l = 0 + 0 + 0.8 = 0.8$.

   </details>

3. <!-- q: exact id="6d814883" answer="921600" accept="921,600" -->
   At 1280 × 720, how many pixels does the fragment shader colour when one quad covers the whole screen once?

   <details><summary>Answer</summary>

   1280 × 720 = 921,600.

   </details>

## Before moving on
<!-- bite: 1f481473-fc00-4deb-a26f-8a7730a7e747 -->

You can count a mesh's triangles and vertices, name the pipeline's stages, project a point to a pixel by hand, explain the depth test, and light a surface with the Lambert rule.

**Next:** [[game-development/22-3d-cameras-and-character-controllers|3D Cameras and Character Controllers]]. The camera is where the picture is taken from. In Market Maze it follows Ada, and the keys move her the way the camera faces.

## Do it in your tool
<!-- bite: cb68ea75-62ee-4ddf-ba9d-1dd2b95d5d12 -->

- [[game-development/libraries/canvas-threejs/19-into-3d|Canvas and Three.js: Into 3D]]
- [[game-development/libraries/canvas-threejs/22-meshes-materials-and-lights/index|Canvas and Three.js: Meshes, Materials and Lights]]

## About this lesson
<!-- bite: c8e99270-a0f6-40c3-95ca-1c8fc913b21c -->

- **Level:** intermediate. Core lesson 21 of [[game-development/index|Game Development]]. The full theory (matrices, clipping, rasterising) is in [[computer-graphics/index|Computer Graphics]].
- **Checked:** the projected pixels (640, 764.7, 889.4, 235.3, 484.7) and the brightness values are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
