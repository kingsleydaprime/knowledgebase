---
id: e8499149-6c41-4e5f-adc1-0c15df57e9da
---

# Into 3D

**A 3D world can't be seen without a camera standing in it.**

## Before you start
<!-- bite: aa2559f9-9a2a-4e7b-8bec-b0dc75d3d8a9 -->

You have [[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]]'s shipped Rooftop Runner in Unity. [[game-development/20-space-and-transforms|Core lesson 20]] explained 3D space and transforms, and the Canvas build's Market Maze ([[game-development/libraries/canvas-threejs/20-into-3d|lesson 20]] to [[game-development/libraries/canvas-threejs/31-shipping-market-maze|lesson 31]]) is the reference design: same market map, same speeds, same round rules — built the Unity way here.

After this lesson you will be able to:

- switch a 2D project's render pipeline asset to the 3D Universal Renderer and say what changes;
- create a 3D scene with a skybox, a shadow-casting directional light and lit materials;
- place a mesh with a material and rotate it in `Update`.

## What changes in 3D
<!-- bite: e1e606f8-6ed3-47de-b0b0-21f0ace742d2 -->

Market Maze begins as a second scene in the same project, with a sky, a sun and one spinning cube. Rooftop Runner stays the scene the game starts with. To run the new one, open it and press Play.

![The 3D rendering pipeline: from a corner in the world through the camera to a pixel on the screen](../../images/gd3-pipeline.svg)

2D Unity drew sprites where they sat. 3D Unity places every object in a three-dimensional world — position, rotation, scale — and the camera renders whatever its view frustum contains. The scene's **Environment Lighting** skybox supplies the sky and ambient light the whole scene shares; a **Directional Light** is the sun, its parallel rays casting the shadows.

The project renderer changes at exactly this boundary. [[game-development/engines/unity/01-installing-and-setting-up-unity|Lesson 01]]'s template uses the **2D Renderer** asset (built for `SpriteRenderer` and 2D lights); a 3D scene wants the **Universal Renderer** asset (built for lit meshes). Rooftop Runner is already shipped ([[game-development/engines/unity/12-shipping-rooftop-runner|lesson 12]]), so swapping the project's renderer now costs nothing that has not been archived: sprites still draw under the Universal Renderer (their materials are unlit), but the Global Light 2D in `Main.unity` stops doing anything there — 2D lights are a 2D-renderer feature. If Rooftop Runner is ever rebuilt under the new renderer, Ada still renders; the per-sprite lighting does not. One project, two games, one renderer at a time — made once, here.

## Terms used in this lesson
<!-- bite: 5f664d55-3de9-40cc-a18d-d48c012f0f19 -->

1. **Transform (3D)**: The same Transform component, now with three axes that matter: position Vector3, rotation (Euler degrees in the Inspector), scale. Every 3D object hangs under one.
2. **Skybox**: The skybox material is the scene-wide background and ambient light source, set in Render Settings (the lighting gear of the Scene view, Environment tab). Ours is a procedural gradient sky.
3. **Directional Light**: A Directional Light is a sun: parallel light from its rotation direction, with optional shadows. Rotating it moves every shadow in the scene at once. It needs no position — direction is its whole transform.
4. **URP Lit material**: A Universal Render Pipeline/Lit material sets a mesh's surface look: albedo colour, smoothness, metallic. One material asset is shared by every mesh assigned it.

## Step 1: the renderer swap and the scene
<!-- bite: 762d8a92-fca1-43b6-8693-e1db5feabc3a -->

1. In the Project panel, right-click `Assets/Settings` (or create it) → **Create → Rendering → URP Renderer Asset**. Name it `UniversalRendererData`; Unity creates its paired pipeline asset beside it.
2. **Project Settings → Graphics → Scriptable Render Pipeline Settings**: assign the new pipeline asset. (Its **Renderer List** already references the new renderer data.)
3. Create the scene: **File → New Scene → Empty Scene**, save it as `Assets/Scenes/Market.unity`. It arrives with a Main Camera and nothing else. Add `Market` to **File → Build Settings → Scenes In Build** now (Open Scene → Add) — [[game-development/engines/unity/18-the-shopping-list-and-the-clock|lesson 18]]'s restart reloads it by index, and a scene missing from the build list reloads wrong.

**Done when** opening `Market.unity` shows the 3D Scene view (grid floor, gizmo axes) with the Universal Renderer active — the Console may warn that `Main.unity`'s Global Light 2D is inert under it. Expected, and harmless there; Rooftop Runner's shipped build is unaffected.

## Step 2: sky, sun, ground and box
<!-- bite: 64a2f298-43c1-438c-93b8-f15e8ed82056 -->

1. **Sky**: open the Scene view's lighting gear → **Environment** tab → **Skybox Material**: pick the built-in `Default-Skybox` (type it in the object field's search). The Scene view fogs to a blue gradient.
2. **Sun**: **GameObject → Light → Directional Light**. Set **Rotation** to $(-48°, -35°, 0)$ in degrees, and under **Shadow Type** choose **Soft Shadows**. Rotating a directional light moves every shadow at once — that is the sun.
3. **Ground**: **GameObject → 3D Object → Plane**, rename `Ground`, set **Scale** to $(2.4,\ 1,\ 2)$ — 24 × 20 m, the market's real size next lesson.
4. **SpinBox**: **GameObject → 3D Object → Cube**, set **Scale** $(1.5,\ 1.5,\ 1.5)$ and **Position** $(0,\ 0.75,\ 0)$ — centre half its size above the ground, so it rests on the plane.
5. **Materials**: right-click in `Assets/Materials` (create the folder) → **Create → Material**, twice: `GroundMat` and `SpinBoxMat`. Both keep the default shader **Universal Render Pipeline/Lit**; click each **Albedo** colour swatch and type the hex — ground `8FA382`, spin box `E6731A`. Drag `GroundMat` onto the Ground plane and `SpinBoxMat` onto SpinBox.
6. **Camera**: select **Main Camera**, set **Position** $(7,\ 5,\ 9)$.

**Done when** the Scene view shows the orange cube on the ground under a gradient sky, lit from the sun's angle (use the Scene view's own camera to orbit — the Game view camera is placed in Step 3).

## Step 3: aim and spin
<!-- bite: 13a0a8e1-4be1-45c6-b648-e948adf9954b -->

Attach a script to a new empty GameObject named `Market` in the scene — **Add Component → New script**, name it `Market`:

```csharp
using UnityEngine;

public class Market : MonoBehaviour
{
    Transform _spinBox;
    Camera _cam;

    void Start()
    {
        _spinBox = GameObject.Find("SpinBox").transform;
        _cam = Camera.main;
        _cam.transform.LookAt(new Vector3(0f, 1f, 0f));
    }

    void Update()
    {
        _spinBox.Rotate(0f, 0.8f * Time.deltaTime, 0f, Space.World);
    }
}
```

`LookAt` points the camera's forward axis (where a camera looks, $+Z$ in Unity's convention — cameras look down their $+Z$ here, opposite of Godot's −Z) at the target; it must be called once the camera exists, which `Start` guarantees. `Rotate` in `Update` is a purely visual spin — no physics body, so the per-frame function is exactly right, unlike Ada's movement in [[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|lesson 03]].

Save the scene, then press **Play** (the open scene runs — Market is not the startup scene yet, and Play always runs what is open).

**Done when** the market scene runs alone: sky, sun shadows, ground, and the orange cube turning slowly in the middle of the frame.

## Your project so far
<!-- bite: dd79cd3d-8f5d-46a8-a466-6cb646a5647f -->

```text
rooftop-runner/            (one Unity project, two games, one renderer at a time)
├── Assets/Scenes/Main.unity     Rooftop Runner (the startup scene)
├── Assets/Scenes/Market.unity   Market (Market.cs) — new
│   ├── Main Camera              at 7, 5, 9, aimed at the box (replaced in lesson 15)
│   ├── Directional Light        sun, soft shadows
│   ├── Ground                   Plane 24 × 20 (deleted next lesson)
│   └── SpinBox                  Cube, spins in Update
└── Assets/Materials/            GroundMat, SpinBoxMat (URP Lit)
```

## Common pitfalls
<!-- bite: 8162c340-cb17-4bf9-bf99-6bd9ed22de73 -->

1. **A grey void instead of sky.** The skybox material was never assigned in Render Settings — the Scene view's Environment tab is where the scene's sky lives, per-scene, not on the camera. Assign `Default-Skybox` there.
2. **Black Game view, correct Scene view.** The Market scene's Main Camera is fine, but **Project Settings → Graphics** still points at the 2D renderer asset, or **Quality** settings override the pipeline per quality level with the old 2D asset. The swap in Step 1 is project-wide by design; check both Graphics and Quality if the view stays black.
3. **The box floats or is half-buried.** Its centre is not half its size above the ground. For a 1.5 m cube resting on $y = 0$, the centre sits at $y = 0.75$ (position minus half-size = bottom = 0). Centre at 0 buries half the box; at 1.5 it floats 0.75 m in the air.

## Check your understanding
<!-- bite: 513eba0f-1deb-4ebd-ab4c-9e44eade7cbd -->

Try each one before you open the answer.

1. <!-- q: mcq id="827daff4" -->
   The scene runs black even though the box, ground and lights all exist. What is the most likely cause after Step 1?

   - [x] The project's Scriptable Render Pipeline Settings (or a Quality override) still reference the 2D Renderer asset, which cannot light the 3D scene as set up
   - [ ] The sun's shadows are enabled
   - [ ] The cube has a Lit material instead of a Sprite material
   - [ ] `Update` rotates the box

   <details><summary>Answer</summary>

   Rendering is decided by the pipeline asset the project points at, not by the objects. The Godot reason was "no current camera"; the Unity reason to check first is the renderer asset — meshes and lights can all be correct and invisible behind the wrong pipeline.

   </details>

2. <!-- q: mcq id="6b1b54af" -->
   Why switch to the Universal Renderer for Market Maze instead of keeping the 2D Renderer Rooftop Runner shipped on?

   - [x] The 3D Universal Renderer is the one built for lit meshes, directional-light shadows and 3D materials; the 2D Renderer is built for sprites and 2D lights
   - [ ] The 2D Renderer cannot draw cubes at all
   - [ ] Unity forces a switch when a second scene is added
   - [ ] The market map needs the Universal Renderer specifically

   <details><summary>Answer</summary>

   Rooftop Runner is already shipped on the 2D Renderer; Market Maze's needs (lit stalls, sun shadows, materials) are the Universal Renderer's job. The tradeoff — Global Light 2D goes inert in `Main.unity` under the swap — is accepted deliberately at the boundary between games, not discovered mid-game.

   </details>

3. <!-- q: open id="a3e02f84" -->
   The spinning box uses `Update`, but Ada's movement uses `FixedUpdate`. What decides which one a rotation belongs in?

   <details><summary>Answer</summary>

   Model answer: whether a physics body is involved. The box is a visual only — `Update` at render rate is fine and smooth. Ada is a physics body whose steps must match the physics tick exactly, so her movement belongs in `FixedUpdate`, the fixed-step function.

   </details>

## Before moving on
<!-- bite: a819c75e-dcf3-411b-ba83-9545ea423ab9 -->

You're done when Play runs the market scene alone — sky, shadows, ground, spinning cube — and you can say which project setting must point at the Universal Renderer for any of it to be lit.

**Next:** [[game-development/engines/unity/14-the-market-from-a-map|The Market from a Map]]. The empty ground becomes the real market: 63 stalls built from `market.txt`, with a collider under every one.

## About this lesson
<!-- bite: 862de185-1671-4831-ace7-685f3b489128 -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
