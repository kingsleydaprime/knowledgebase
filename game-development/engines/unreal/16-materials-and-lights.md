---
id: 3e4d523c-01f1-46f3-88ad-0a28d1b89ea5
---

# Materials and Lights

**Light is what turns a model into a place.**

## Before you start
<!-- bite: 7178d1cf-a923-4bd2-a5c7-bed9dc5aa17d -->

You have [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]]'s market: 63 stalls from `market.txt` under flat colour, Ada standing on `P`. [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Core lesson 23]] covered the frame budget these features spend from.

After this lesson you will be able to:

- set roughness on a Material graph and say what it changes in the light;
- place a directional light, sky atmosphere and sky light, and enable Lumen;
- predict a shadow's length from the sun's angle and a stall's height.

## What light does to a surface
<!-- bite: 49634e71-5709-49b9-8540-9cc3f66a240b -->

![A shadow map: the light renders depth from its point of view, then each pixel asks whether anything sits between it and the sun](../../images/gd3-shadow-map.svg)

A Material's Base Color says what colour the surface *is*; roughness says how *spread out* its reflection is. Roughness $0$ is a mirror — one sharp highlight. Roughness $1$ is chalk — light scattered everywhere, no glare. Everything a surface does with light sits between those.

The DirectionalLight is the sun: parallel light from one direction for the whole level. It casts shadows by rendering the scene's depth from the sun's point of view (the picture above) and darkening whatever that depth says is hidden. The SkyLight fills what the sun misses, and **Lumen** — Unreal 5's real-time global illumination — bounces light off the ground and stalls into the shade, so an awning's underside glows faintly with the colour of the ground under it. No lightmaps, no baking step.

## Terms used in this lesson
<!-- bite: e279d4c9-ad7e-4d0d-afd2-0ba9f7d90fa7 -->

1. **Roughness**: Roughness is a Material input from $0$ (mirror) to $1$ (chalk) controlling how spread the surface's reflection is. Stall wood at $0.85$ takes a soft sheen; the ground at $1.0$ takes none.
2. **DirectionalLight**: A DirectionalLight actor is parallel sunlight for the whole level, with a direction set by its rotation and shadows cast along it.
3. **SkyLight**: A SkyLight captures the sky (and, with Lumen, the scene) and floods the level with soft ambient light from it — the shade-filler.
4. **Lumen**: Lumen is Unreal 5's dynamic global illumination and reflections: light bounces in real time as objects and the sun move. Enabled in Project Settings; on by default in template projects.
5. **Nanite** (a note, not a step): Nanite is Unreal 5's virtualised-geometry renderer — film-quality meshes without hand-made LODs. Our stalls are cubes; Nanite changes nothing here, and [[game-development/engines/unreal/21-performance-and-shipping-market-maze|lesson 21]]'s instancing is the optimisation this market actually needs.

## Step 1: roughness on the seven materials
<!-- bite: 090ed82b-349c-4e70-9c97-b67cfb01e9d9 -->

For each of `M_StallA/B/C`, `M_AwningA/B/C` and `M_Ground`:

1. Open the Material. Add a **Constant** node (a scalar), set its value: stalls $0.85$, awnings $0.6$, ground $1.0$.
2. Connect it to the **Roughness** input pin. **Metallic** stays unconnected (0 — nothing here is metal).
3. Apply and save.

One material at a time is dull; the point is that seven tiny graphs now answer light instead of emitting flat colour. The awnings at $0.6$ will catch a highlight the stalls at $0.85$ smear.

**Done when** all seven materials route a Constant into Roughness (stalls 0.85, awnings 0.6, ground 1.0).

## Step 2: sun, sky and fill
<!-- bite: 46dfc7d3-d243-460f-9798-a0d3a27ab794 -->

In `L_Market`:

1. Place a **DirectionalLight** actor. Set **Rotation** Pitch $-50°$, Yaw $30°$ (a mid-morning sun slanting across the aisles), tick **Atmosphere Sun Light**, and set its **Light Component → Mobility** to **Movable** (so moving it in play updates shadows live). Intensity $3$ in the template's default units is the starting point most UE5 outdoor scenes use.
2. Place a **SkyAtmosphere** actor (the physical sky the sun disc belongs to, giving the horizon its colour).
3. Place a **SkyLight** actor, **Source Type** → Capture Scene, Mobility Movable.

**Done when** the level holds a directional light angled at $(-50°, 30°)$, a sky atmosphere, and a capturing sky light.

## Step 3: Lumen on, confirmed
<!-- bite: 6cbec569-e9f1-4fe9-9e4f-d5aba161868d -->

**Edit → Project Settings → Rendering**: under **Global Illumination**, set **Dynamic Global Illumination Method** to **Lumen**; under **Reflections**, **Reflection Method** to **Lumen**. (Template projects ship this way; a Blank-derived project may need it set — which is a reason MarketMaze started from the template.) Restart the editor if it asks.

**Done when** both methods read Lumen in Project Settings.

## Step 4: watch the bounce
<!-- bite: f070d89f-23fe-4522-9b28-f3efb6743bcd -->

Save and press **Play**. Walk Ada through an aisle:

1. Stall faces toward the sun are bright; faces away sit in ambient fill, not black.
2. Under an awning, the ground is shaded but still readable — bounce from the sunlit ground beside it.
3. While playing, select the DirectionalLight in the editor and swing its Yaw: shadows sweep the market and the bounce follows, live. Swing it back when done.

Drag Time of day to taste later; the mechanism is what this lesson is about.

**Done when** sunlit and shaded faces read differently, awning shade shows ground bounce, and rotating the sun moves both shadows and light live.

## Worked example: how long is a stall's shadow
<!-- bite: a5cb8ed6-9f6f-46db-a54a-c3176b2188b0 -->

A shadow's length is the object's height divided by the tangent of the sun's elevation (its angle above the horizon).

**Formula:** shadow length $= \dfrac{\text{height}}{\tan(\text{elevation})}$

**What we know:** stall height $h = 2.6$ m (260 cm, [[game-development/engines/unreal/15-the-market-from-a-map|lesson 15]]), sun elevation $= 40°$ (a Pitch of $-50°$ puts the sun $40°$ above the horizon — the direction's pitch and the elevation are complements).

**What we want:** shadow length $= ?$

$$\frac{2.6}{\tan 40°} = \frac{2.6}{0.839} \approx 3.1 \text{ m}$$

A stall's shadow reaches about 3.1 m — one and a half market cells. Lower the sun to a $20°$ elevation and the same stall throws $\frac{2.6}{\tan 20°} \approx 7.1$ m of shadow, over three cells: morning and evening markets are long-shadowed places, and the aisles between stalls (2 m cells minus 1.7 m stalls leave gaps under a metre) go dark early. That is a lighting decision with gameplay consequences — where Ada can be seen is where the light is.

## Your project so far
<!-- bite: 5ca4dbbe-0aac-48a0-80fc-4507598a78d4 -->

```text
MarketMaze/
├── MarketMaze.uproject
├── market.txt
├── Config/                    rendering: Lumen GI + reflections
├── Source/
│   └── MarketMaze/
│       └── MarketBuilder.h/.cpp
└── Content/
    ├── Maps/
    │   └── L_Market           builder + spawned stalls; DirectionalLight,
    │                          SkyAtmosphere, SkyLight actors added
    ├── Materials/
    │   └── M_StallA/B/C (rough. 0.85), M_AwningA/B/C (0.6), M_Ground (1.0)
    └── Characters/
        └── Blueprints/
            └── ThirdPersonCharacter   (still the template pawn)
```

The market looks like a place now. Next lesson puts physics we can shove into it — simulated crates under Chaos — and teaches the three kinds of body the market is made of.

## Common pitfalls
<!-- bite: ff7812da-5853-4c0f-922d-c772742b22f7 -->

1. **The scene went black after an edit.** A material's Base Color wire was disconnected while adding Roughness (the graph re-layout dropped it), so stalls shade as black. Reconnect Constant3Vector → Base Color and apply. Black surfaces are almost always an unconnected Base Color, never the lights.
2. **Shadows never move when the sun rotates.** The DirectionalLight's Mobility is Static, so its light is baked into the lighting scene. Set the component Mobility to **Movable** (Step 2) — movable lights update shadows live.
3. **No bounce under the awnings.** Lumen is off (Step 3 not done on this project) or the Scalability quality is set below the level Lumen needs. Check both Lumen settings read Lumen and quality is at least Medium.

## Check your understanding
<!-- bite: eca4ea57-4672-4ecf-9dfe-848b40539b3f -->

Try each one before you open the answer.

1. <!-- q: mcq id="092b5ee9" -->
   A stall is 2.6 m tall and the sun's elevation is 40°. About how long is its shadow?

   - [x] 3.1 m
   - [ ] 2.6 m
   - [ ] 7.1 m
   - [ ] 0.4 m

   <details><summary>Answer</summary>

   $\text{shadow} = \dfrac{2.6}{\tan 40°} = \dfrac{2.6}{0.839} \approx 3.1$ m. The 7.1 m figure is the same stall at a $20°$ elevation — lower sun, longer shadow.

   </details>

2. <!-- q: mcq id="871d6054" -->
   What does raising a Material's Roughness from 0.6 toward 0.85 do to its highlight?

   - [x] Spreads it out — a broader, softer sheen instead of a tight glare spot
   - [ ] Makes the surface a mirror
   - [ ] Turns the surface black
   - [ ] Changes its Base Color

   <details><summary>Answer</summary>

   Roughness controls reflection spread: low is mirror-sharp, high is chalk-scattered. The awnings at 0.6 catch a defined highlight; the stalls at 0.85 smear the same light into a sheen.

   </details>

3. <!-- q: open id="62368594" -->
   The light under an awning is shaded but not black, and it shifts colour with the ground nearby. In your own words, what is doing that, and what would a baked-lighting pipeline have needed instead?

   <details><summary>Answer</summary>

   Model answer: Lumen's dynamic global illumination — light from the sunlit ground and stall faces is traced and bounced into the shade in real time. A baked pipeline would precompute that bounce into lightmaps in an offline bake whenever geometry or sun position changed; move the sun and the bake is wrong until re-run.

   </details>

## Before moving on
<!-- bite: 4d6d865d-12ea-4555-9683-bedc1b51309c -->

You're done when the stalls take light with roughness, the sun casts sweeping shadows, awning shade shows bounce, and you can predict a shadow's length from its angle.

**Next:** [[game-development/engines/unreal/17-crates-and-chaos-physics|Crates and Chaos Physics]]. The market gets six simulated crates that tumble and settle, and Ada learns to shove them.

## About this lesson
<!-- bite: 25d219c6-0af1-45c1-b481-770af50a4564 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so editor names may differ a little between versions. Lumen and shadow behaviour depend on quality settings the lesson tells you to check.
- **Level:** intermediate. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
