---
id: 1ae54d0e-9d5f-4201-8612-d598271832e4
---

# Your First Scene

**A scene is where everything in a Unity game lives.**

## Before you start
<!-- bite: f4fad1bb-35c9-4937-827f-7d4dbe6a2567 -->

You have the project from [[game-development/engines/unity/01-installing-and-setting-up-unity|Installing and Setting Up Unity]]: a Universal 2D project open in the editor, its template scene playing with F5's Unity equivalent — the **Play** button — and the Game view set to a fixed 640 × 352.

After this lesson you will be able to:

- explain what a GameObject and a component are, and find both in the Hierarchy and Inspector;
- set a camera's background colour and orthographic size so the view shows exactly 640 × 352 px of world;
- attach a C# script to a GameObject and make it print when the game starts.

## What a scene is
<!-- bite: cbc32b78-2353-446f-9027-7e3e696873ee -->

The template scene from [[game-development/engines/unity/01-installing-and-setting-up-unity|lesson 01]], `SampleScene`, is an empty world with a camera in it. Now we put something in it: a sky-blue background, a box for Ada, and a C# script that says hello.

Unity's editor is a **Hierarchy** editor. The Hierarchy panel is the list of GameObjects in the open scene: the Main Camera, a Global Light 2D from the template, and nothing else yet. Saving the scene writes that list, with every object's components and settings, into one file. Running the game means Unity loads that list in memory and starts every script in it.

Drawing happens per GameObject. A GameObject on its own draws nothing — it is an empty container with a **Transform** (position, rotation, scale). To draw, it needs a **SpriteRenderer** component holding a **Sprite** (a picture). So "draw the sky and Ada" becomes "colour the camera's background, and give one GameObject a sprite".

Unity's 2D maths differs from Godot's in two ways that matter all course. First, **y grows upwards**, and positions are in **world units**, not pixels: at the template's 100 pixels per unit, 640 px is 6.4 units. Second, objects sit at their **centre** unless a sprite's pivot says otherwise, so Ada's position means her middle, not her top-left corner.

## Terms used in this lesson
<!-- bite: 592e7a8b-97d2-4f4d-acbd-8e9f4dcded15 -->

1. **GameObject**: A GameObject is one thing in the scene — Ada, the camera, a tile. Every GameObject has a Transform and as many components as you attach. It draws and behaves only through its components.
2. **Component**: A component is a piece of behaviour or drawing attached to a GameObject: a SpriteRenderer draws it, a Rigidbody2D later moves it, your own script controls it. This composition model is [[game-development/engines/unity/index|the Unity model]].
3. **SpriteRenderer**: A SpriteRenderer draws the GameObject's sprite in the world. Its **Sprite** property is empty until a sprite is assigned — by you in the Inspector, or by code, as here.
4. **MonoBehaviour**: A MonoBehaviour is a C# script component. Unity calls its lifecycle functions for you: `Start()` runs once when the game starts, before the first frame.

## Step 1: the sky and the camera size
<!-- bite: 0b3b364b-e845-4a02-935a-d59dae7abdab -->

Open the template scene (`Assets/Scenes/SampleScene`) and rename the file to `Main` (right-click → Rename), so the project names its scenes after what they are. In the Hierarchy, select **Main Camera** and set:

- **Background** (under Projection): type **Solid Color**, then set the colour to hex `57A6FF`, a sky blue;
- **Projection**: Orthographic (it already is), **Size** to $1.76$;
- **Position** (Transform): $(3.2,\ 1.76,\ -10)$.

The Size is the half-height of the view in world units: $1.76 \times 2 = 3.52$ units tall, and at the template's 100 pixels per unit that is exactly the 352 px Game view height. The camera sits at the centre of the first screenful of level, 3.2 units right and 1.76 up from the world origin, looking down $-z$ at the 2D plane $z = 0$.

**Done when** the Game view is a full-screen blue rectangle, exactly one screenful wide.

## Step 2: draw Ada
<!-- bite: 04ec99fd-93e8-4fb9-8d38-9642d3e4d771 -->

1. In the Hierarchy, click **Create Empty** (the `+` button) and rename the new GameObject `Ada`.
2. With Ada selected, **Add Component → SpriteRenderer**. Leave its Sprite empty for now — Step 3 fills it in code.
3. Set Ada's **Position** to $(0.48,\ 1.10,\ 0)$.

$(0.48,\ 1.10)$ is Ada's centre: the Godot build's Ada box runs from pixel $(38, 228)$ from the top-left, and in Unity's y-up units her centre is 48 px right and $352 - 242 = 110$ px up from the bottom-left corner, which at 100 px per unit is $(0.48,\ 1.10)$. When the sprite appears in Step 3 it will be 20 × 28 px — 0.2 × 0.28 units — centred there.

**Done when** the Hierarchy holds `Ada` with a Transform and an empty SpriteRenderer, standing in the lower left of the blue view.

## Step 3: Ada's first script
<!-- bite: 0dfc533b-576c-4d5f-8e49-ed3b253830c2 -->

1. In the Project panel, right-click the `Assets` folder → **Create → MonoBehaviour Script**, name it `HelloAda`, and open it in your code editor.
2. Replace the whole file with:

```csharp
using UnityEngine;

public class HelloAda : MonoBehaviour
{
    void Start()
    {
        var texture = new Texture2D(20, 28);
        var pixels = new Color32[20 * 28];
        for (int i = 0; i < pixels.Length; i++)
            pixels[i] = new Color32(43, 108, 176, 255);
        texture.SetPixels32(pixels);
        texture.Apply();
        var sprite = Sprite.Create(texture, new Rect(0, 0, 20, 28),
            new Vector2(0.5f, 0.5f), 100f);
        GetComponent<SpriteRenderer>().sprite = sprite;
        Debug.Log("Ada is on the roof.");
    }
}
```

3. Save, go back to Unity, and drag `HelloAda` onto the `Ada` GameObject in the Hierarchy.

The script does two jobs. It builds Ada's placeholder picture — a solid blue 20 × 28 texture turned into a sprite at 100 pixels per unit, the same size every other build of this game uses — because a SpriteRenderer with no sprite assigned draws nothing, and dragging texture files in is next lesson's sprite-sheet work. And it prints: `Start()` is the function Unity calls once, just before the first frame, and `Debug.Log` sends a message to the **Console** panel at the bottom of the editor. This placeholder texture is a throwaway; [[game-development/engines/unity/08-sprites-and-animation|lesson 08]] replaces it with Ada's real sprite sheet and Animator.

Save the scene (Ctrl+S), press **Play**, and read the Console.

**Done when** the Game view shows the blue sky and Ada's blue box in the lower left, and the Console says `Ada is on the roof.`

## Your project so far
<!-- bite: d584d84d-a70c-4e87-b1f1-3fda906c2711 -->

```text
rooftop-runner/
├── Assets/Scenes/Main.unity   Main Camera, Global Light 2D, Ada
│                              Ada (Transform at 0.48, 1.10)
│                              └── SpriteRenderer + HelloAda.cs
│                                  (placeholder sprite built in Start)
└── Assets/HelloAda.cs
```

This script on Ada is temporary: next lesson Ada becomes a prefab of her own with a real controller script, and this file goes away. It exists to prove that scripts run before anything moves.

## Common pitfalls
<!-- bite: 3f72ebc6-8eae-4bbf-b1b9-e91d6e95f9fe -->

1. **The view shows too much world.** The camera's orthographic **Size** is still the template's 5, so the Game view shows 10 units of height instead of 3.52 — Ada is a speck. Size $1.76$ is half the view height in units; at 100 px per unit that is the 352 px screen.
2. **Ada is invisible though the script runs.** The SpriteRenderer is on a different GameObject from the script, so `GetComponent<SpriteRenderer>()` fails or changes the wrong thing. Script and renderer must be on the same object — here, both on `Ada`.
3. **Nothing prints.** The script was never dragged onto Ada, or Unity is still compiling: after saving a script change, watch the bottom-right of the editor for the compile to finish before pressing Play again.

## Check your understanding
<!-- bite: 19aee94a-328d-439d-b701-f3e08368b567 -->

Try each one before you open the answer.

1. <!-- q: mcq id="65d5d568" -->
   The Game view is 640 × 352 px and the template uses 100 pixels per unit. What orthographic Size shows exactly that height?

   - [x] $1.76$ units — half of 3.52
   - [ ] $3.52$ units
   - [ ] $352$ units
   - [ ] $5$ units, the template default

   <details><summary>Answer</summary>

   The view height is $352 \div 100 = 3.52$ units, and orthographic Size is the *half*-height: $3.52 \div 2 = 1.76$. The template's 5 shows 10 units — far more than one screenful.

   </details>

2. <!-- q: mcq id="eb77e860" -->
   Which function runs once, just before the first frame, when the scene starts?

   - [x] `Start()`
   - [ ] `Update()`
   - [ ] `FixedUpdate()`
   - [ ] `OnEnable()` is the only once-only function

   <details><summary>Answer</summary>

   `Start()` runs once before the first frame. `Update()` runs per rendered frame and `FixedUpdate()` per physics step; `OnEnable()` runs when the component is enabled, which can happen many times.

   </details>

3. <!-- q: open id="0b0e6ef5" -->
   Ada's centre is at $(0.48,\ 1.10)$ and her sprite is 0.2 × 0.28 units. In your own words, where does she appear on the 640 × 352 screen, and why is $y = 1.10$ in the lower part of it?

   <details><summary>Answer</summary>

   Model answer: $x = 0.48$ units is 48 px from the left edge, and $y$ grows upwards from the bottom, so $y = 1.10$ units is 110 px up from the bottom of a 352 px screen — the lower third, where she stands on the rooftops. In Godot's y-down pixels the same spot was written $(48,\ 242)$ from the top; Unity measures from the bottom instead.

   </details>

## Before moving on
<!-- bite: 28e8d873-0fc5-4672-b5b3-ee37084ec93e -->

You're done when Play shows the sky and Ada and the Console prints the message once.

**Next:** [[game-development/engines/unity/03-gameobjects-components-and-the-game-loop|GameObjects, Components and the Game Loop]]. Ada is one GameObject glued into the main scene; next she becomes a prefab of her own, and we meet the fixed-step function, `FixedUpdate`.

## About this lesson
<!-- bite: c93a76b3-6181-4951-8ba5-cf297673d0cd -->

- **Not run yet:** written from memory of Unity 6 and not run, so menu names may differ a little between versions.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
