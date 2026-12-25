---
id: 88620109-1e36-463a-9f33-ef01f8954d71
---

# The Market from a Map

**Drawing the market as letters is quicker than placing every stall by hand.**

## Before you start
<!-- bite: 024e4263-a203-48a1-9521-6901268abff0 -->

You have [[game-development/engines/unity/13-into-3d|lesson 13]]'s `Market.unity`: sky, sun, ground plane, camera, spinning cube. The Canvas build's [[game-development/libraries/canvas-threejs/22-the-market-as-a-grid/index|lesson 22]] builds this same map in Three.js; here Unity builds it from a prefab.

After this lesson you will be able to:

- convert map cells to world metres with a half-cell offset and a centred origin;
- build a stall **prefab** (mesh + collider, shared materials) and instance it from code;
- parse one text file into geometry plus named positions for later lessons.

## What the market map file builds
<!-- bite: 359c2752-4d83-4dce-ad1b-7ef916ccd4bf -->

How does one text file become a 3D market?

![The market map as a 12 by 10 grid: 63 stalls, 5 shopping items, Ada's start, the goat and the exit](../../images/gd3-market-map.svg)

`market.txt` is 12 columns × 10 rows. `#` is a stall (63 of them), `.` open floor, `P` Ada's start, `G` the goat, `E` the exit, and `T`, `Y`, `O`, `R`, `F` the five shopping items. The file has to produce two things: **geometry** (stalls you can see and bump into) and **data** (positions later lessons reuse — the player's spawn, the goat's wander cells, the items). Parsing it once, at startup, into both is the whole lesson.

Each cell is 2 m square ([[game-development/27-game-ai-1-pathfinding|the same CELL the Canvas build uses]]), so the market is 24 m × 20 m, centred on the origin: cell $(x, y)$ maps to world $(2x + 1 - 12,\ 0,\ 2y + 1 - 10)$ metres — the $+1$ is the half-cell to the cell's centre, and the $-12$, $-10$ are half the map's size in metres.

Where the Godot build constructs every stall body in code, Unity's idiom is a **prefab**: define the stall once in the editor (its meshes, collider, awning), then instance it 63 times and vary only what varies — position and shared material. Prefab instances and code-built `StaticBody3D`s are the same idea at different grain; the prefab is the Unity-native spelling.

`Market.cs` does the reading. It's the same text-map pattern as Rooftop Runner's level, with one more dimension.

## Terms used in this lesson
<!-- bite: 2a70a908-92ac-4bad-867c-657195d3f938 -->

1. **Stall prefab**: A prefab holding the stall's root, its `Body` cube (mesh + collider) and its `Awning` cube. Instances share the definition; per-instance slots (position, shared material) are the only differences.
2. **BoxCollider**: A BoxCollider is the collision box (size in metres, following its GameObject's scale). A stall needs a mesh *and* a collider of the same size, or it looks solid and feels ghostly — or the reverse.
3. **Shared material**: Assigning `renderer.sharedMaterial` uses the material asset itself for every instance — no per-instance copy. One material shared by 63 stalls is one resource; 63 copies waste memory for nothing.
4. **Cell to world**: Cell-to-world conversion turns grid coordinates into metres: centre $= (x + 0.5) \times \text{CELL} - \text{half map size}$, per axis.

## Step 1: get the map, clear the test props, make the materials
<!-- bite: fe1d7dde-c66e-46dc-848b-2e840a144e90 -->

Download the shared map into `Assets`:

```bash
curl -o Assets/market.txt https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/market.txt
```

In `Market.unity`, delete `SpinBox` and the lesson-13 `Ground` plane (the code-built ground replaces both). Keep the Directional Light and Main Camera.

Make six URP Lit materials in `Assets/Materials` (Create → Material, Albedo hex as in [[game-development/engines/unity/13-into-3d|lesson 13]]): `StallA` `B85C3D`, `StallB` `3D8588`, `StallC` `C79E47`, `AwningA` `D94D40`, `AwningB` `EBC24D`, `AwningC` `599966`. One more, `GroundMat` already exists from [[game-development/engines/unity/13-into-3d|lesson 13]] (`8FA382`) — reuse it.

**Done when** `market.txt` is in the Project panel as a TextAsset, the scene holds only sky, sun and camera, and the six materials exist.

## Step 2: build the stall prefab
<!-- bite: fd267184-6a7f-48fa-9e4e-2952b8eff59c -->

In `Market.unity` (the prefab is assembled in-scene, then saved and deleted):

1. Create an empty GameObject `Stall` at the origin.
2. Child `Body`: **GameObject → 3D Object → Cube**, renamed `Body`, **Position** $(0,\ 1.3,\ 0)$, **Scale** $(1.7,\ 2.6,\ 1.7)$. Its built-in BoxCollider scales with it — mesh and collider same size by construction.
3. Child `Awning`: Cube, **Position** $(0,\ 2.75,\ 0)$, **Scale** $(1.9,\ 0.15,\ 1.9)$ (no collider needed — delete its BoxCollider component; Ada walks under awnings, not into the sky). Drag any material onto both for now; Step 3 assigns the shared set per instance (and [[game-development/engines/unity/19-performance-and-shipping-market-maze|lesson 19]] re-assigns for instancing).
4. Drag `Stall` into `Assets/Prefabs` to save `Stall.prefab`, then delete the scene copy.

The root sits at the stall's floor centre: Body's centre at $y = 1.3$ is half its 2.6 height, so its base rests on $y = 0$.

**Done when** `Stall.prefab` holds root → Body (cube + collider) and Awning (cube, no collider).

## Step 3: build the market in code
<!-- bite: c1fe5adc-d416-435e-ae4d-a1c2d7feb12d -->

Replace `Market.cs` with the whole file ([[game-development/engines/unity/13-into-3d|lesson 13]]'s look-at camera now frames the whole market for inspection; [[game-development/engines/unity/15-a-third-person-character-and-camera|lesson 15]] replaces it with a follow rig):

```csharp
using System.Collections.Generic;
using UnityEngine;

public class Market : MonoBehaviour
{
    const float CELL = 2.0f;

    public TextAsset marketFile;              // drag Assets/market.txt
    public GameObject stallPrefab;            // drag Stall.prefab
    public Material[] stallMaterials = new Material[3];
    public Material[] awningMaterials = new Material[3];
    public Material groundMaterial;

    public Vector3 SpawnPosition { get; private set; }
    public Vector3 ExitPosition { get; private set; }
    public Vector3 GoatPosition { get; private set; }
    public readonly List<Vector3> FloorPoints = new();
    public readonly List<ItemMarker> Items = new();

    public class ItemMarker
    {
        public string Code;
        public Vector3 World;
    }

    int _cols;
    int _rows;
    int _stallCount;

    void Start()
    {
        _place_market();
        Camera.main.transform.position = new Vector3(0f, 20f, 16f);
        Camera.main.transform.LookAt(Vector3.zero);
        Debug.Log($"Stalls: {_stallCount}");
    }

    Vector3 _cell_to_world(int x, int y)
    {
        return new Vector3(
            (x + 0.5f) * CELL - _cols * CELL * 0.5f,
            0f,
            (y + 0.5f) * CELL - _rows * CELL * 0.5f);
    }

    void _place_market()
    {
        string[] lines = marketFile.text.Trim().Split('\n');
        _rows = lines.Length;
        _cols = lines[0].TrimEnd('\r').Length;

        _make_ground();

        for (int y = 0; y < _rows; y++)
        {
            string row = lines[y].TrimEnd('\r');
            for (int x = 0; x < _cols; x++)
            {
                Vector3 world = _cell_to_world(x, y);
                switch (row[x])
                {
                    case '#':
                        _make_stall(world, (x + y) % 3, (x * 2 + y) % 3);
                        _stallCount++;
                        break;
                    case 'P':
                        SpawnPosition = world;
                        FloorPoints.Add(world);
                        break;
                    case 'G':
                        GoatPosition = world;
                        FloorPoints.Add(world);
                        break;
                    case 'E':
                        ExitPosition = world;
                        FloorPoints.Add(world);
                        break;
                    case 'T': case 'Y': case 'O': case 'R': case 'F':
                        Items.Add(new ItemMarker { Code = row[x].ToString(), World = world });
                        FloorPoints.Add(world);
                        break;
                    case '.':
                        FloorPoints.Add(world);
                        break;
                }
            }
        }
    }

    void _make_ground()
    {
        var ground = GameObject.CreatePrimitive(PrimitiveType.Cube);
        ground.name = "Ground";
        ground.transform.position = new Vector3(0f, -0.5f, 0f);
        ground.transform.localScale = new Vector3(_cols * CELL, 1f, _rows * CELL);
        ground.GetComponent<MeshRenderer>().sharedMaterial = groundMaterial;
        ground.transform.SetParent(transform);
    }

    void _make_stall(Vector3 world, int stallMat, int awningMat)
    {
        var stall = Instantiate(stallPrefab, transform);
        stall.transform.position = world;
        stall.transform.Find("Body").GetComponent<MeshRenderer>().sharedMaterial =
            stallMaterials[stallMat];
        stall.transform.Find("Awning").GetComponent<MeshRenderer>().sharedMaterial =
            awningMaterials[awningMat];
    }
}
```

Read the flow. `_place_market()` reads the file once, sizes the ground cube from the real dimensions (its primitive BoxCollider comes with it, top face at $y = 0$), then walks every cell exactly once: `#` becomes a stall prefab instance (three shared materials cycled by cell, so the market is striped but only six materials exist), and every non-`#` cell is recorded — spawn, exit, goat home, item positions, and every walkable cell centre in `FloorPoints` for the goat's wandering in [[game-development/engines/unity/17-goats-that-find-their-way|lesson 17]]. `Start()` then lifts the lesson-13 camera to $(0, 20, 16)$ looking down at the whole market for inspection.

Then select `market.txt`, `Stall.prefab`, the six materials and `GroundMat` and drag them into `Market`'s Inspector slots (the arrays take their three elements in order A, B, C). Save and press **Play**.

**Done when** the overhead view shows the full market from `market.txt` — border stalls, inner maze — and the Console reads `Stalls: 63`.

## Worked example: two cells to world
<!-- bite: 78c6578f-c95d-4efa-9b26-4d111273a980 -->

**Formula:** world $x = (x_{\text{cell}} + 0.5) \times 2 - 12$, world $z = (y_{\text{cell}} + 0.5) \times 2 - 10$

**Case 1 — Ada's start `P` at cell $(1, 1)$:**

$$x = 1.5 \times 2 - 12 = -9, \qquad z = 1.5 \times 2 - 10 = -7$$

Spawn: $(-9, 0, -7)$, nine metres west and seven north of centre — top-left area of the map, as drawn.

**Case 2 — tomatoes `T` at cell $(10, 1)$:**

$$x = 10.5 \times 2 - 12 = 9, \qquad z = 1.5 \times 2 - 10 = -7$$

Tomatoes: $(9, 0, -7)$, east end of the same row. The $+0.5$ is the part everyone forgets: without it, positions land on cell corners, half a cell (1 m) off from where the stall was drawn.

## Your project so far
<!-- bite: bcb9af7c-7bc3-44b0-9db1-c3d71ecd3907 -->

```text
rooftop-runner/
├── Assets/market.txt          12 × 10: 63 stalls, 5 items, P, G, E
├── Assets/Prefabs/Stall.prefab
└── Assets/Scenes/Market.unity
    ├── Market (Market.cs)
    ├── Directional Light, Main Camera (overview)
    ├── Ground cube  (code: mesh + collider, top at y = 0)
    └── 63 Stall instances (Body + Awning each, shared materials)
    SpawnPosition, ExitPosition, GoatPosition, FloorPoints, Items
        all parsed and stored for lessons 15–18
```

## Common pitfalls
<!-- bite: 2818cff3-adf9-46d7-a145-75c4a906e6ab -->

1. **Stalls you can walk through (next lesson's bug, this lesson's cause).** The Body cube's BoxCollider was deleted with its mesh, or the awning's collider was kept and the Body's removed — check which child carries the collider (Body yes, Awning no). Shape and mesh sizes match here by construction (one scaled cube); that identity is load-bearing.
2. **Everything is shifted half a cell.** The $+0.5$ in `_cell_to_world` was dropped: positions sit on corners, Ada spawns half a metre off, later the goat's target points sit on stall edges.
3. **63 stalls, 63 materials, memory creep.** Assigning `renderer.material` (which instances a copy per renderer) instead of `sharedMaterial`, or creating materials in `_make_stall`. The lesson assigns six shared assets; share resources by asset, not by instance.

## Check your understanding
<!-- bite: d1d215af-6d4b-4560-8b1c-90dda20d470d -->

Try each one before you open the answer.

1. <!-- q: mcq id="12d0fd12" -->
   Using the lesson's conversion, which world position is cell $(0, 0)$?

   - [x] $(-11, 0, -9)$
   - [ ] $(0, 0, 0)$
   - [ ] $(-12, 0, -10)$
   - [ ] $(1, 0, 1)$

   <details><summary>Answer</summary>

   $x = 0.5 \times 2 - 12 = -11$, $z = 0.5 \times 2 - 10 = -9$: the centre of the top-left cell, one metre in from each corner.

   </details>

2. <!-- q: mcq id="4697f884" -->
   Why does the stall need both a mesh cube and a BoxCollider of the same size on `Body`?

   - [x] The collider is what bodies collide with; the mesh is only what is drawn — one without the other is a ghost stall or an invisible wall
   - [ ] Unity requires paired mesh and collider components on a prefab
   - [ ] The mesh is copied into the collider automatically for physics
   - [ ] Shadows need the collider

   <details><summary>Answer</summary>

   Rendering and physics are separate systems. The cube's MeshRenderer draws, its BoxCollider collides. They must match, or the market looks solid where you can walk, or blocks where nothing shows.

   </details>

3. <!-- q: open id="39db7aa5" -->
   `FloorPoints` collects every non-`#` cell centre. What is it for, and why cell centres rather than corners?

   <details><summary>Answer</summary>

   Model answer: [[game-development/engines/unity/17-goats-that-find-their-way|lesson 17]]'s goat wanders by picking a random point from `FloorPoints` and pathing there. Centres are guaranteed inside open cells, a metre from any stall face, so a wander target never sits inside geometry; corners could be inside a stall's footprint.

   </details>

## Before moving on
<!-- bite: 29c6567d-6b9a-4ecb-9e3c-459b408d366a -->

You're done when Play shows the whole market from overhead, the Console reads `Stalls: 63`, and you can convert any cell to its world position on paper.

**Next:** [[game-development/engines/unity/15-a-third-person-character-and-camera|A Third-Person Character and Camera]]. The market stands empty; next Ada gets a body and the camera that follows her through it.

## About this lesson
<!-- bite: 51220ba1-e440-4342-baff-2e9acc8f127b -->

- **Not run yet:** written from memory of Unity 6 and not run in the editor, so menu names may differ a little between versions. The map statistics (63 stalls, 12 × 10, item cells) are counted from `market.txt` itself, the shared file every build uses.
- **Level:** beginner. Part of [[game-development/engines/unity/index|Unity]].
- **Written:** 2026-12-12.
