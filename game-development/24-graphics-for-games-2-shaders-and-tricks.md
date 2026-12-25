---
id: 88c66b73-d155-4ada-a44d-000437654ce2
---

# Graphics for Games 2: Shaders and Tricks

**A shader is a small program that runs on the graphics card, millions of times a frame, once for every vertex or every pixel.**

## Before you start
<!-- bite: 59553603-a2f1-49b7-a6ff-029c2e167a91 -->

You've done [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games 1: The 3D Frame Budget]] and the Lambert rule in [[game-development/21-the-3d-rendering-pipeline|The 3D Rendering Pipeline]].

After this lesson you will be able to:

- say what a vertex shader and a fragment shader each do, and why the fragment shader costs more;
- read a short fragment shader that lights a surface;
- explain shadow maps, baked lighting and normal maps, and what each one gives up.

## What a shader is
<!-- bite: 7753ff9d-e3bd-46e4-bbd3-6ceeb3970a2c -->

Real light bounces round a market many times before it reaches your eye. No game can work that out sixty times a second. So how do games look lit at all? You write it once for a single vertex or pixel; the card runs thousands of copies side by side. Games use shaders to decide where corners go and what colour every pixel is.

Almost every good-looking effect in a game is a shader doing something cheap that *looks* like something expensive. Games don't simulate light properly; they **approximate it convincingly**. A wrong answer is fine if nobody notices.

## Think of it like this
<!-- bite: 29572423-a7e3-4a52-812f-34040d3c1c1a -->

Think of a Nollywood set. The "house" is one wall with a painted window; the "night" is filmed in the day with a blue filter; the "rain" is a hose. From where the camera stands, it all looks real. Games build their light the same way: from the player's point of view only, with whatever trick is cheapest.

Where the picture stops working: a film set is seen from one place. A game's player can walk round the back, so every trick has to survive a moving camera.

## Terms used in this lesson
<!-- bite: 334c6d6b-b341-42ef-b2e8-08a9bcfd6ead -->

1. **Vertex shader**: A vertex shader is the program that runs once per vertex and works out where it lands on the screen.
2. **Fragment shader**: A fragment shader (or pixel shader) is the program that runs once per pixel a triangle covers and works out its colour.
3. **GLSL**: GLSL (OpenGL Shading Language) is the language WebGL shaders, and so Three.js shaders, are written in.
4. **Texture**: A texture is an image the shader can read from, such as the pattern on a stall's cloth.
5. **Shadow map**: A shadow map is a picture of distances, drawn from the light's point of view, used to tell which pixels the light can't reach.

## 1. Why the fragment shader is where the cost is
<!-- bite: 3eded675-ba30-42f9-88f4-b8db30b3848b -->

![One cube 200 by 200 pixels on screen: the vertex shader runs 24 times, the fragment shader about 40,000 times](images/gd3-shader-counts.svg)

A stall box has 24 vertices. If it covers 200 × 200 pixels on screen, the vertex shader runs 24 times and the fragment shader runs **40,000** times, more than 1,600 times as often. A slow line in the fragment shader costs over a thousand times more than the same line in the vertex shader. Rule of thumb: work out what you can per vertex, and keep the fragment shader short.

The GPU runs copies in lockstep groups. An `if` that sends neighbouring pixels down different branches makes the group run both branches, one after the other. That's why shader code avoids branches where it can, the same thinking as vectorised NumPy in [[languages/06-python/14-performance-and-the-runtime|Python performance]].

## 2. A fragment shader, line by line
<!-- bite: 70f36c39-cc16-4fac-b05a-c7afaa44cbe6 -->

The Lambert rule from [[game-development/21-the-3d-rendering-pipeline|lesson 21]], in GLSL:

```glsl
uniform vec3 lightDir;     // direction to the sun, length 1 (same for every pixel)
uniform vec3 baseColour;   // the stall cloth's colour
varying vec3 vNormal;      // this pixel's normal, passed on from the vertex shader

void main() {
  float light = max(dot(normalize(vNormal), lightDir), 0.0);
  float ambient = 0.25;                          // a floor, so shadowed sides aren't black
  gl_FragColor = vec4(baseColour * (ambient + 0.75 * light), 1.0);
}
```

A **uniform** is the same for every pixel in the draw call; a **varying** is blended across the triangle from its three corners. The `ambient` term is the first trick: real shadowed sides are lit by light bouncing off everything else, and instead of working that out, we add a constant.

**Example.** The cloth's normal is (0, 1, 0) and the sun's direction (0.6, 0.8, 0). `light` = 0.8, so the colour is baseColour × (0.25 + 0.6) = **0.85** × baseColour. A wall facing away gets 0.25 × baseColour: dark, not black.

## 3. Shadows: the shadow map
<!-- bite: e571a62f-b727-4fe1-a81a-afdd95026470 -->

![Shadow mapping: draw depth from the light, then each pixel compares its distance to the light with the stored depth](images/gd3-shadow-map.svg)

1. Draw the scene once **from the light**, storing only distances: the shadow map.
2. Draw it from the camera. For each pixel, work out its distance to the light and look up the shadow map at the same spot.
3. If the pixel is further than the stored distance, something nearer to the light is in the way: **shadow**.

What it gives up: the map has limited pixels, so shadow edges come out blocky up close; and comparing two nearly equal distances causes speckled "shadow acne". Games tune a small offset (bias) to hide it, and use several maps at different sizes for big outdoor scenes.

## 4. Three more tricks
<!-- bite: 910929de-c0ca-4e1b-8879-b190883ff3d9 -->

**Baked lighting.** Work out the light, bounces and all, once, before the game ships, and save it into textures (lightmaps). At run time it's free, and it looks better than anything real-time. What it gives up: it can't change. A lamp that moves or a stall that falls won't update its baked light.

**Normal maps.** A texture that stores a normal for every pixel instead of a colour. The fragment shader lights each pixel with its own normal, so a flat wall lights up like rough cement or woven cloth, with no extra triangles. What it gives up: the outline is still flat, which shows at the edges and at low angles. It's the best value trick in real-time graphics.

**Billboards.** A distant tree or crowd drawn as a flat picture that always turns to face the camera. What it gives up: walk close or look from above and it's obviously cardboard.

Some newer games ray-trace parts of the frame (reflections, shadows) on cards built for it, and clean up the noisy result. The full theory of light, rays and materials is in [[computer-graphics/index|Computer Graphics]].

## Common pitfalls
<!-- bite: 34af33c9-bec9-46d4-95e3-b818f0ce3c34 -->

1. **Heavy work per pixel.** A loop over 20 lights in the fragment shader runs 20 × every pixel. Bake what doesn't move, or limit lights per object.
2. **No ambient.** Faces turned from the sun go pure black, which no real place looks like.
3. **Shadow acne.** Speckles on lit surfaces: the shadow map's bias is too small.
4. **Baking moving things.** A goat with baked light keeps the light of where it stood when you baked.

## Check your understanding
<!-- bite: 7636fe73-9019-4528-8666-c76d14811681 -->

1. <!-- q: mcq id="4a55006a" -->
   A shader effect is too slow. Which move usually helps most?

   - [ ] move work from the vertex shader to the fragment shader
   - [x] move work from the fragment shader to the vertex shader
   - [ ] add more triangles
   - [ ] add an `if` to skip some pixels

   <details><summary>Answer</summary>

   The fragment shader runs once per pixel, far more often than once per vertex, so moving work to the vertex shader cuts how many times it runs.

   </details>

2. <!-- q: exact id="79e821cc" answer="0.85" tolerance="0.001" -->
   In the shader above, ambient is 0.25 and `light` is 0.8. What number is baseColour multiplied by?

   <details><summary>Answer</summary>

   0.25 + 0.75 × 0.8 = 0.25 + 0.6 = 0.85.

   </details>

3. <!-- q: open id="dd72ea0e" -->
   Why can't a game use baked lighting for a lamp the player carries?

   <details><summary>Answer</summary>

   Baked lighting is worked out once, before the game runs, for lights and objects that don't move. A carried lamp moves, so its light has to be worked out every frame.

   </details>

## Check your understanding: worked problems
<!-- bite: 1f011f51-0109-48a8-ba6c-7dad68b70ded -->

1. <!-- q: exact id="41eed2b5" answer="1666" accept="1,666|1667|1,667" -->
   A box with 24 vertices covers 200 × 200 pixels. How many times does the fragment shader run for each run of the vertex shader, to the nearest whole number (round down)?

   <details><summary>Answer</summary>

   40,000 / 24 = 1,666.7, so about 1,666 times.

   </details>

2. <!-- q: exact id="12daf243" answer="0.25" -->
   Same shader: ambient 0.25. A wall faces exactly away from the sun. What number is its baseColour multiplied by?

   <details><summary>Answer</summary>

   `dot` is negative, clamped to 0, so 0.25 + 0.75 × 0 = 0.25.

   </details>

## Before moving on
<!-- bite: d7c884d4-088e-4b24-bece-1c3f5bbf63f3 -->

You can say why fragment work is the expensive kind, read a lighting shader, and name what shadow maps, baked light, normal maps and billboards each fake and give up.

**Next:** [[game-development/25-game-physics|Game Physics]]. The market looks right. Now things in it need to fall, bounce and not pass through each other.

## Do it in your tool
<!-- bite: b3c1e0ca-5ab1-4f61-8622-34c012e1b2c8 -->

- [[game-development/libraries/canvas-threejs/23-meshes-materials-and-lights/index|Canvas and Three.js: Meshes, Materials and Lights]]

## About this lesson
<!-- bite: bc2147fd-1748-49f7-8e9d-10fb05eb90b8 -->

- **Level:** intermediate. A core lesson of [[game-development/index|Game Development]].
- **Rewritten:** 2026-12-09, from the second half of the August 2026 note "Graphics for Games".
- **Checked:** the 24 against 40,000 runs and the shader's 0.85 are asserted by `scripts/diagrams/gamedev3d.py`.
- **Source:** checked against the [roadmap.sh game developer roadmap](https://roadmap.sh/game-developer).
