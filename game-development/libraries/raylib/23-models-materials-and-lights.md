---
id: 13c6255d-e0d2-4f04-ae93-8654e413e0e1
---

# Models, Materials and Lights

**A model is a mesh plus a material, and lighting is a shader working out how bright each surface is from the direction of the light.**

## Before you start
<!-- bite: d9bd3b24-1d44-4a17-bffe-b0740a907bb8 -->

You have [[game-development/libraries/raylib/22-the-market-as-a-grid|The Market as a Grid]]: the market built from `market.txt`, drawn as flat cubes. Read [[game-development/24-graphics-for-games-2-shaders-and-tricks|Graphics for Games 2]] in the core subject — Lambert lighting and shadow maps, explained once.

After this lesson you will be able to:

- write the Lambert sum in `lighting.c` and test it without a window;
- give a model a material colour and the market's lighting shader;
- say what a real shadow map costs, and why this game fakes shadows with blobs instead.

## What models, materials and lights are
<!-- bite: 476984b6-16f9-4054-b764-d4a459f93db6 -->

Every cube in the market is one flat colour today — a stall's top and its shaded side look the same. How do we light it like a real place, with a sun?

## Terms used in this lesson
<!-- bite: 4b8bc905-6aa6-4090-b158-69b82cc18cf9 -->

1. **Material**: A model's material is its look: the diffuse colour every face is multiplied by, and which shader draws it. One shared model, one material, 63 stalls.
2. **Lambert**: Lambert lighting says a face shows the sun's light in proportion to how directly it faces the sun: the dot product of its normal (which way it points) with the direction to the sun, clamped at 0. Head-on is 1, side-on is 0, facing away is 0.
3. **Ambient**: Ambient light is the floor under everything — light bounced off walls and sky that reaches even a face turned away from the sun. Ours is 0.25: no face ever shows less than a quarter of its colour.
4. **Blob shadow**: A blob shadow is a flat dark circle drawn on the floor under an object, nudged away from the sun. It is the fake every small 2D game uses, and — honestly — what this game ships, for reasons costed below.

## Where we stopped
<!-- bite: 12ef457b-aaf4-4ca2-90e4-bc23cc5c71b0 -->

The whole market from above: flat brown cubes, coloured spheres, no sun, no shade, no shadows.

## Step 1: the lighting module
<!-- bite: c69f9c85-6214-4694-9761-600aa07b907f -->

Make `lighting.h`:

```c
#ifndef LIGHTING_H
#define LIGHTING_H

#include "space3d.h"

/* Lambert lighting with an ambient floor: the sum the shader in main.c works out per pixel. */

#define LIGHTING_AMBIENT 0.25f    /* light that reaches every face, bounced off everything else */

/* How directly a surface faces the light: 1 head-on, 0 side-on or facing away. */
float lighting_lambert(Vec3 normal, Vec3 to_light);

/* The share of the surface's colour that shows. */
float lighting_shade(Vec3 normal, Vec3 to_light);

#endif
```

and `lighting.c` — the whole module is two sums:

```c
#include "lighting.h"

float lighting_lambert(Vec3 normal, Vec3 to_light) {
    Vec3 n = vec3_normalize(normal);
    Vec3 l = vec3_normalize(to_light);
    float d = n.x * l.x + n.y * l.y + n.z * l.z;
    return d > 0.0f ? d : 0.0f;
}

float lighting_shade(Vec3 normal, Vec3 to_light) {
    return LIGHTING_AMBIENT + (1.0f - LIGHTING_AMBIENT) * lighting_lambert(normal, to_light);
}
```

![Lambert: a face shows light in proportion to how directly it faces the sun; the ambient floor keeps the dark side at a quarter](../../images/gd3-lambert.svg)

Add both files to the Makefile (`lighting.c` to `SOURCES`, `lighting.h` to `HEADERS`).

## Step 2: test it, then put the sum in a shader
<!-- bite: c117d1ea-174e-4177-8fe4-a5cbbf9bdd7a -->

Make `test_lighting.c`. The sun in this game points the way (0.6, 0.8, 0) — mostly overhead, leaning from the east:

```c
#include <math.h>
#include <stdio.h>
#include "lighting.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static int closef(float a, float b) {
    return fabsf(a - b) < 0.001f;
}

int main(void) {
    /* The sun's direction in main.c: mostly overhead, a little from the side. */
    Vec3 sun = vec3_make(0.6f, 0.8f, 0.0f);
    Vec3 up = vec3_make(0.0f, 1.0f, 0.0f);
    Vec3 east = vec3_make(1.0f, 0.0f, 0.0f);
    Vec3 west = vec3_make(-1.0f, 0.0f, 0.0f);

    expect(closef(lighting_lambert(up, sun), 0.8f), "a floor facing the sun gets 0.8");
    expect(closef(lighting_lambert(east, sun), 0.6f), "an east face gets 0.6");
    expect(closef(lighting_lambert(west, sun), 0.0f), "a west face gets nothing: it faces away");
    expect(closef(lighting_lambert(up, up), 1.0f), "head-on is 1");
    expect(closef(lighting_lambert(vec3_make(0.0f, 5.0f, 0.0f), sun), 0.8f),
           "an unnormalised normal still gets 0.8");

    /* Shade is the floor plus the rest: never fully black. */
    expect(closef(lighting_shade(up, sun), 0.85f), "the floor shows 0.85 of its colour");
    expect(closef(lighting_shade(west, sun), 0.25f), "a face away from the sun shows the 0.25 floor");
    expect(closef(LIGHTING_AMBIENT, 0.25f), "the ambient floor is 0.25");

    if (failures == 0) printf("all lighting tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_lighting.c lighting.c space3d.c -o test_lighting -lm
./test_lighting
```

**Done when** it prints `all lighting tests passed`: floor 0.85 of its colour, west face 0.25, and an unnormalised normal (0, 5, 0) still right, because the module normalises first.

## Step 3: models wearing the shader
<!-- bite: 0cc6ee59-1961-4f90-9415-a303d7b0fde2 -->

raylib's default material is unlit — flat colour, no sun. (Three.js and Godot get Lambert materials and shadow toggles built in; raylib makes you bring your own shader, which is this lesson.) The shader is the test's sum as GLSL: the vertex shader passes each pixel its surface normal in world space (raylib fills `matNormal` for custom shaders), the fragment shader does `0.25 + 0.75 × max(dot, 0)` and multiplies by the material colour.

In `main.c`, add two colour constants with the existing ones — `AWNING` after `STALL`, and `BLOB` (black, mostly see-through) after `EXIT_COLOUR`. Then add the shader strings after the colour constants, and the `lit_model` helper after `item_colour`:

```c
/* The market's light, as GLSL 330 shader strings (raylib's LoadShaderFromMemory).
   The vertex shader hands each pixel the surface normal (turned into world space by
   raylib's matNormal); the fragment shader does lighting.c's sum per pixel:
   ambient 0.25, plus 0.75 times how directly the surface faces the sun. */
static const char *LIGHT_VS =
    "#version 330\n"
    "in vec3 vertexPosition;\n"
    "in vec3 vertexNormal;\n"
    "in vec4 vertexColor;\n"
    "out vec3 fragNormal;\n"
    "out vec4 fragColor;\n"
    "uniform mat4 mvp;\n"
    "uniform mat4 matModel;\n"
    "uniform mat4 matNormal;\n"
    "void main() {\n"
    "    fragNormal = normalize(mat3(matNormal) * vertexNormal);\n"
    "    fragColor = vertexColor;\n"
    "    gl_Position = mvp * vec4(vertexPosition, 1.0);\n"
    "}\n";

static const char *LIGHT_FS =
    "#version 330\n"
    "in vec3 fragNormal;\n"
    "in vec4 fragColor;\n"
    "out vec4 finalColor;\n"
    "uniform vec3 lightDir;\n"
    "uniform vec4 colDiffuse;\n"
    "void main() {\n"
    "    float d = max(dot(normalize(fragNormal), normalize(lightDir)), 0.0);\n"
    "    float shade = 0.25 + 0.75 * d;\n"
    "    finalColor = vec4(fragColor.rgb * colDiffuse.rgb * shade, fragColor.a * colDiffuse.a);\n"
    "}\n";
```

```c
/* A model wearing the lighting shader and one flat colour. */
static Model lit_model(Mesh mesh, Color colour, Shader shader) {
    Model model = LoadModelFromMesh(mesh);
    model.materials[0].shader = shader;
    model.materials[0].maps[MATERIAL_MAP_DIFFUSE].color = colour;
    return model;
}
```

Then, after the camera setup in `main`, load the shader, point it at the sun, and make the three lit models (floor, stall, awning). `colDiffuse` is raylib's own uniform name for the material colour — that's the `colour` argument arriving in the fragment shader:

```c
    Shader light_shader = LoadShaderFromMemory(LIGHT_VS, LIGHT_FS);
    Vector3 sun_dir = (Vector3){0.6f, 0.8f, 0.0f};    /* direction TO the sun, already unit length */
    int sun_loc = GetShaderLocation(light_shader, "lightDir");
    SetShaderValue(light_shader, sun_loc, &sun_dir, SHADER_UNIFORM_VEC3);

    Model floor_model = lit_model(GenMeshPlane(24.0f, 20.0f, 1, 1), FLOOR, light_shader);
    Model stall_model = lit_model(GenMeshCube(1.8f, 1.8f, 1.8f), STALL, light_shader);
    Model awning_model = lit_model(GenMeshCube(2.0f, 0.12f, 2.0f), AWNING, light_shader);
```

And replace the flat floor-and-stall drawing with the models — stall plus a tilted awning slab on top. The items stay bright unlit spheres on purpose: you should be able to spot shopping from across the market.

```c
        DrawModel(floor_model, (Vector3){12.0f, 0.0f, 10.0f}, 1.0f, WHITE);
        for (int i = 0; i < market.stall_count; i++) {
            Vector3 centre = to_raylib(market_cell_to_world(market.stalls[i]));
            draw_blob(centre.x, centre.z, 1.3f);
            Vector3 stall_pos = centre;
            stall_pos.y = 0.9f;
            DrawModel(stall_model, stall_pos, 1.0f, WHITE);
            Vector3 awning_pos = centre;
            awning_pos.y = 1.95f;
            DrawModelEx(awning_model, awning_pos, (Vector3){1.0f, 0.0f, 0.0f}, 15.0f,
                        (Vector3){1.0f, 1.0f, 1.0f}, WHITE);
        }
```

(`draw_blob` is Step 4, just below — add it now or the build won't link.) At the end of `main`, unload what you loaded, as always:

```c
    UnloadModel(floor_model);
    UnloadModel(stall_model);
    UnloadModel(awning_model);
    UnloadShader(light_shader);
```

**Done when** the floor is paler than the stalls' shaded sides, the east faces of stalls are lighter than the west, and the numbers match Step 2: floor at 0.85 of `FLOOR`'s colour, west faces at 0.25 of `STALL`'s.

## Step 4: shadows, honestly
<!-- bite: 0f57026e-a564-46e9-a5b8-0d93c42fbf6b -->

raylib has no shadow switch — no `castShadow` to flip the way Three.js and Godot have. A real shadow map (draw the scene from the sun's view into a depth texture, then test each pixel against it) is a second full render of the scene plus a shader the size of this lesson, which is why the core subject teaches it as its own topic:

![Shadow mapping: draw depth from the light, then each pixel compares its distance to the light with the stored depth](../../images/gd3-shadow-map.svg)

So this game ships the honest cheap version: a blob under every stall. Add the helper next to `lit_model` (the sun leans from +x, so shadows fall towards −x):

```c
/* A blob shadow: a dark flat circle on the floor, nudged away from the sun.
   The sun here leans from +x, so shadows fall towards -x. Honest fake, costed in the lesson. */
static void draw_blob(float x, float z, float radius) {
    DrawCircle3D((Vector3){x - 0.35f * radius, 0.02f, z}, radius,
                 (Vector3){1.0f, 0.0f, 0.0f}, 90.0f, BLOB);
}
```

`DrawCircle3D`'s circle stands in the xy plane; turning it 90 degrees about x lays it flat on the floor. At `y = 0.02` it sits above the floor plane, so it isn't z-fought away.

What a real shadow map would cost, for the comparison: a 1024 × 1024 depth texture at 4 bytes a pixel is 4 MiB, redrawn every frame from the sun's side — in a game whose whole draw is 63 stalls. The blob costs one circle draw per stall and looks right from a follow camera that never goes to ground level. [[game-development/libraries/raylib/30-the-3d-frame-budget|Lesson 30]] counts those draws; whether they earn their place is a measured decision, not a taste one.

**Done when** every stall sits on a soft dark disc falling to its west side, and the market reads as sunlit.

## Your project so far
<!-- bite: 14bf2010-0cac-484f-911d-be6bce62e1f7 -->

```text
market-maze-raylib/
├── Makefile          ← lighting.c joined SOURCES
├── main.c            ← lit models (floor, stalls, awnings), blob shadows
├── lighting.h, lighting.c
└── test_lighting.c
```

## Common pitfalls
<!-- bite: b1e3b517-2a19-428a-bb33-7b89243e04bd -->

1. **A black market.** The shader compiled but `matNormal` or `colDiffuse` isn't the name yours uses, so the uniform is 0. Check the names against raylib's shader examples, and check the console: raylib logs shader compile failures at startup.
2. **The sun backwards.** `lightDir` is the direction *to* the sun. Pass the direction the light travels and the east/west faces swap — the test's 0.6-east / 0.25-in-shade numbers are how you tell.
3. **Forgetting to normalise.** Mesh normals are unit length, but a scaled or turned model can still hand the fragment shader a non-unit normal. Both the C module and the GLSL normalise; copy that paranoia.
4. **Blobs z-fighting the floor.** At `y = 0` exactly, the circle and floor fight for the same pixels. 0.02 m up fixes it.

## Check your understanding
<!-- bite: 41266f93-568f-47e9-ae8a-39d7d55b0ed4 -->

1. <!-- q: exact id="6b5979c0" answer="4" -->
   A real shadow map of 1024 × 1024 pixels stores 4 bytes per pixel. How many MiB is it? (1 MiB = 1,048,576 bytes.)

   <details><summary>Answer</summary>

   **Formula:** pixels × bytes ÷ MiB. **What we know:** 1024 × 1024 × 4 = 4,194,304 bytes; 4,194,304 / 1,048,576 = **4 MiB** — redrawn every frame, which is why the blobs ship instead.

   </details>

2. <!-- q: mcq id="0df40d6d" -->
   The floor's normal is (0, 1, 0) and the sun's direction is (0.6, 0.8, 0). What share of its colour does the floor show?

   - [ ] 0.8 — the Lambert term alone
   - [x] 0.85 — the 0.25 ambient floor plus 0.75 × 0.8
   - [ ] 1.0 — faces are either lit or not

   <details><summary>Answer</summary>

   `lighting_shade` is $0.25 + 0.75 \times \max(\text{dot}, 0) = 0.25 + 0.75 \times 0.8 = 0.85$. The test asserts exactly this.

   </details>

3. <!-- q: exact id="67a6c09e" answer="0.25" tolerance="0.001" -->
   A stall's west face has normal (−1, 0, 0). What share of the stall colour does it show?

   <details><summary>Answer</summary>

   The dot product with (0.6, 0.8, 0) is −0.6, clamped to 0 — so only the ambient floor remains: **0.25**. Facing away costs you the sun, never the floor.

   </details>

## Before moving on
<!-- bite: 6eddbefa-5920-46f4-9275-8cacd6be8a1c -->

You're done when the market has a sun, dim but visible shady sides, and blob shadows under the stalls.

**Next:** [[game-development/libraries/raylib/24-a-third-person-camera|A Third-Person Camera]] — with light settled, get off the rooftop view and behind Ada.

## About this lesson
<!-- bite: c0634c2d-1066-4e96-a73e-547008d0c396 -->

- **Not run yet:** the test and the game are yours to run; if the market comes out black, the console tells you which shader failed — read it before changing numbers. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]].
- **Checked:** the Lambert numbers are asserted by `test_lighting.c` (and by `scripts/diagrams/gamedev3d.py` for the shared pictures); the shader strings here compile under raylib 5.5.
- **Written:** 2026-12-12.
