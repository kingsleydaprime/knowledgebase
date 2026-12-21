# Godot

## What Godot is

**Godot is a free, open-source game engine you program in GDScript, a language close to Python.**

> MIT-licensed, small enough to understand, and the engine to start in if you have no other reason to pick one.

## Lessons

This subject builds the same two games as [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]], the Godot way, in GDScript. It has 19 lessons: Rooftop Runner (01–12) and Market Maze (13–19), both shipped to itch.io in the lessons. The ideas behind each step are taught once in [[game-development/index|Game Development]].

### Rooftop Runner (2D)

0. [[game-development/engines/godot/00-introduction|00 — Introduction to Godot]]: what this subject is about and what you will be learning in it.
1. [[game-development/engines/godot/01-installing-and-setting-up-godot|01 — Installing and Setting Up Godot]]: Installing everything and checking it runs.
2. [[game-development/engines/godot/02-your-first-scene|02 — Your First Scene]]: The sky and Ada built from nodes, and a first GDScript script.
3. [[game-development/engines/godot/03-nodes-scenes-and-the-game-loop|03 — Nodes, Scenes and the Game Loop]]: Ada as a scene of her own, and `_process` vs `_physics_process`.
4. [[game-development/engines/godot/04-input-and-running|04 — Input and Running]]: The Input Map, and a CharacterBody2D that runs.
5. [[game-development/engines/godot/05-jumping-that-feels-good|05 — Jumping That Feels Good]]: Gravity, `move_and_slide`, coyote time, jump buffering and the jump cut.
6. [[game-development/engines/godot/06-the-level-as-a-tilemap|06 — The Level as a TileMap]]: A TileSet built in code with collision polygons, and the level placed from `level1.txt`.
7. [[game-development/engines/godot/07-the-camera|07 — The Camera]]: Camera2D with limits and drag margins.
8. [[game-development/engines/godot/08-sprites-and-animation|08 — Sprites and Animation]]: AnimatedSprite2D from Ada's sprite sheet.
9. [[game-development/engines/godot/09-goats|09 — Goats: Patrol, Chase and Stomp]]: An enemy scene, a state machine, and who wins a collision.
10. [[game-development/engines/godot/10-sound-and-volume|10 — Sound and Volume]]: AudioStreamPlayer, and audio buses for music and effects.
11. [[game-development/engines/godot/11-menus-the-hud-and-saving|11 — Menus, the HUD and Saving]]: Control nodes for menus and the HUD, and a save file in `user://`.
12. [[game-development/engines/godot/12-shipping-rooftop-runner|12 — Shipping Rooftop Runner]]: Exporting for the web and desktop, and an itch.io page.

### Market Maze (3D)

13. [[game-development/engines/godot/13-into-3d|13 — Into 3D]]: Node3D, a Camera3D, meshes and a sun.
14. [[game-development/engines/godot/14-the-market-from-a-map|14 — The Market from a Map]]: Building the market from `market.txt` with a GridMap or a script.
15. [[game-development/engines/godot/15-a-third-person-character-and-camera|15 — A Third-Person Character and Camera]]: CharacterBody3D, a SpringArm3D camera, and moving relative to it.
16. [[game-development/engines/godot/16-crates-and-physics|16 — Crates and Physics]]: RigidBody3D crates, and the three kinds of body.
17. [[game-development/engines/godot/17-goats-that-find-their-way|17 — Goats That Find Their Way]]: A navigation mesh and NavigationAgent3D.
18. [[game-development/engines/godot/18-the-shopping-list-and-the-clock|18 — The Shopping List and the Clock]]: The round's rules, the goat's behaviour, and the HUD.
19. [[game-development/engines/godot/19-performance-and-shipping-market-maze|19 — Performance and Shipping Market Maze]]: Godot's profiler, MultiMesh for the stalls, and exporting the game.

## Why it's the recommendation

**MIT licence, no revenue conditions, no per-seat fee, no royalty.** Nothing you build can be taxed or withdrawn later — which matters more than it sounds after Unity's 2023 runtime-fee episode → [[game-development/02-engines-and-the-game-loop|note 02]].

**The editor is written in Godot.** The engine is legible in a way Unity and Unreal are not: you can read the source of the thing you're using, and the whole download is ~100 MB.

**GDScript is close to Python** → [[languages/06-python/index|Python]], so if you've done [[programming-fundamentals/index|programming fundamentals]] you can be productive immediately.

## The model: everything is a node

```text
Player (CharacterBody2D)
├── Sprite2D
├── CollisionShape2D
├── AnimationPlayer
└── Camera2D
```

A **node** does one thing. A **scene** is a tree of nodes — and **a scene can be instanced inside another scene**, which is how Godot does prefabs. There is no separate prefab concept; **a scene *is* the prefab**, which is unusually clean.

```gdscript
extends CharacterBody2D

@export var speed := 300.0        # @export shows it in the inspector

func _physics_process(delta: float) -> void:
    var dir := Input.get_vector("left", "right", "up", "down")
    velocity = dir * speed
    `move_and_slide`()
```

**`_physics_process` is the fixed-timestep callback; `_process` is per-frame.** Movement and physics go in the first → [[game-development/02-engines-and-the-game-loop|note 02]].

## Signals — the idiom that defines Godot

Godot's observer pattern, and it's a first-class language feature:

```gdscript
signal health_changed(new_value: int)

func take_damage(amount: int) -> void:
    health -= amount
    health_changed.emit(health)      # anyone listening reacts
```

**Why it matters architecturally: signals point *upward*.** A child emits; a parent connects. That keeps children ignorant of their context, so a health bar doesn't need to know what a player is — which is exactly the coupling argument from [[systems-engineering/07-architecture-and-interfaces|interfaces]].

**The Godot idiom is "call down, signal up."** Get that and the architecture mostly writes itself.

## GDScript vs C#

**GDScript** — built in, fast iteration, tight engine integration, no build step. Typed since 4.0 (`var x: int`), and **use the types** — they catch errors and speed up execution.

**C#** — available via the .NET build, better performance for heavy computation, and a real type system → [[languages/07-csharp/index|C#]]. The cost: a build step, slightly rougher tooling, and **no web export** on some versions.

**Start with GDScript.** Use C# where you have a genuine CPU-bound hotspot, or you already know it.

## What it does badly

**3D is behind Unity and Unreal.** Godot 4 improved it enormously, but the tooling, rendering features and third-party asset support are not comparable. **For 2D it's arguably the best option available; for 3D it's a real trade.**

**A smaller ecosystem.** Fewer plugins, fewer tutorials, fewer Stack Overflow answers. You'll read the (excellent) docs rather than find someone who hit your exact problem.

**Console export is not first-party** — it goes through third-party porting houses. A real constraint if consoles are the goal.

**Fewer jobs.** Growing, and still far behind Unity → [[game-development/01-what-game-development-actually-is|the industry, honestly]].

## About this subject

- **Level:** beginner to intermediate.
- **Source:** the Godot documentation.
- **Not run yet:** none of the lessons has been built and run in the editor yet; each one says so in its About section, and `labs/README.md` lists them.

## Related
- [[game-development/engines/index|engines/]] · [[game-development/engines/unity/index|Unity]]
- [[game-development/31-getting-started|getting started]] — the project ladder
- [[languages/06-python/index|Python]] — the closest neighbour to GDScript
