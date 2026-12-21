# Unreal Engine

## What Unreal Engine is

**Unreal Engine is a game engine you program in C++ and Blueprints (code drawn as boxes and wires), known for the best-looking 3D.**

> C++ and Blueprints, AAA-grade rendering out of the box, and an engine with strong opinions you should not fight.

## Lessons

This subject builds the same two games as [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]], the Unreal way, in Blueprints and C++. It has 21 lessons: Rooftop Runner (01–13) and Market Maze (14–21), both shipped to itch.io in the lessons. The ideas behind each step are taught once in [[game-development/index|Game Development]].

### Rooftop Runner (2D)

0. [[game-development/engines/unreal/00-introduction|00 — Introduction to Unreal Engine]]: what this subject is about and what you will be learning in it.
1. [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|01 — Installing and Setting Up Unreal Engine]]: Installing everything and checking it runs.
2. [[game-development/engines/unreal/02-your-first-level|02 — Your First Level]]: The sky and Ada placed in a level, and a first Blueprint.
3. [[game-development/engines/unreal/03-actors-components-and-the-game-loop|03 — Actors, Components and the Game Loop]]: Actors and components, `BeginPlay` and `Tick`, and delta time.
4. [[game-development/engines/unreal/04-blueprints-and-cpp|04 — Blueprints and C++]]: The same small behaviour written both ways, and when to use each.
5. [[game-development/engines/unreal/05-input-and-running|05 — Input and Running]]: Enhanced Input, and a Paper2D character that runs.
6. [[game-development/engines/unreal/06-jumping-that-feels-good|06 — Jumping That Feels Good]]: The Character Movement settings, coyote time and the jump cut.
7. [[game-development/engines/unreal/07-the-level-as-a-tile-map|07 — The Level as a Tile Map]]: A Paper2D tile set and tile map with collision.
8. [[game-development/engines/unreal/08-the-camera|08 — The Camera]]: A side-on orthographic camera that follows Ada.
9. [[game-development/engines/unreal/09-flipbooks-and-animation|09 — Flipbooks and Animation]]: Paper2D flipbooks from Ada's sprite sheet.
10. [[game-development/engines/unreal/10-goats|10 — Goats: Patrol, Chase and Stomp]]: A goat Blueprint, a state machine, and who wins a collision.
11. [[game-development/engines/unreal/11-sound-and-volume|11 — Sound and Volume]]: Sound cues, sound classes and a mix.
12. [[game-development/engines/unreal/12-menus-the-hud-and-saving|12 — Menus, the HUD and Saving]]: UMG widgets for menus and the HUD, and a SaveGame object.
13. [[game-development/engines/unreal/13-shipping-rooftop-runner|13 — Shipping Rooftop Runner]]: Packaging for Windows or Linux, and an itch.io download page.

### Market Maze (3D)

14. [[game-development/engines/unreal/14-into-3d-with-the-third-person-template|14 — Into 3D with the Third Person Template]]: Unreal's ready-made third-person character and camera.
15. [[game-development/engines/unreal/15-the-market-from-a-map|15 — The Market from a Map]]: Spawning stalls from `market.txt` in a Blueprint or C++.
16. [[game-development/engines/unreal/16-materials-and-lights|16 — Materials and Lights]]: Materials, a directional light, and Lumen.
17. [[game-development/engines/unreal/17-crates-and-chaos-physics|17 — Crates and Chaos Physics]]: Simulated crates, and the three kinds of body.
18. [[game-development/engines/unreal/18-goats-that-find-their-way|18 — Goats That Find Their Way]]: A Nav Mesh Bounds Volume and AI MoveTo.
19. [[game-development/engines/unreal/19-behaviour-trees|19 — Behaviour Trees]]: The goat's behaviour in Unreal's own behaviour tree editor.
20. [[game-development/engines/unreal/20-the-shopping-list-and-the-clock|20 — The Shopping List and the Clock]]: The round's rules and the HUD.
21. [[game-development/engines/unreal/21-performance-and-shipping-market-maze|21 — Performance and Shipping Market Maze]]: Unreal Insights, instanced static meshes, and packaging.

## The model

**Actor + Component**, similar in shape to Unity, with a heavier framework around it:

- **`AActor`** — anything placeable in a level
- **`UActorComponent`** — behaviour attached to an actor
- **`APawn`** — an actor that can be possessed by a controller
- **`ACharacter`** — a pawn with a capsule, movement component and networking already wired
- **`AController`** / **`APlayerController`** — the "brain", separate from the body
- **`AGameMode`** — the rules; server-authoritative
- **`UGameInstance`** — persists across level loads

**The pawn/controller split is the design worth understanding.** It exists so that a body can be driven by a player *or* by AI without changing the body — and because in multiplayer the controller is where authority lives → [[game-development/29-multiplayer-and-networking|networking]].

## The C++ is a dialect

**This is not the C++ in [[languages/05-cpp/index|the C++ course]].** Unreal uses its own macro-driven system:

```cpp
UCLASS()
class MYGAME_API AMyActor : public AActor
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stats")
    float Health = 100.f;

    UFUNCTION(BlueprintCallable)
    void TakeDamage(float Amount);
};
```

- **`UCLASS`/`UPROPERTY`/`UFUNCTION`** feed a reflection system C++ doesn't natively have — that's what makes properties editable in the editor, serialisable, garbage-collected and network-replicated
- **`UObject`-derived classes are garbage collected** — you don't `delete` them. Raw pointers to `UObject`s must be `UPROPERTY` or the GC will collect underneath you
- **`FString`, `TArray`, `TMap`** replace the STL
- **Header/source split, plus generated headers**, with `#include "MyActor.generated.h"` last — always

**Practical consequence: your C++ knowledge transfers about half.** The language is the same; the idioms, memory model and standard library are not.

## Blueprints

A visual scripting graph, and **not a toy** — shipped AAA games use them heavily.

**The mature convention:** systems and performance-critical work in **C++**, then expose it (`BlueprintCallable`, `BlueprintImplementableEvent`) so designers compose gameplay in **Blueprints**.

**Why that split:** it's the [[game-development/30-tools-and-production|iteration-time argument]] — designers change behaviour without a programmer and without a 10-minute compile.

**Where Blueprints go wrong:** large graphs become unreadable ("blueprint spaghetti"), they diff badly in version control (binary assets → [[game-development/30-tools-and-production|why games broke git]]), and tight per-frame loops are meaningfully slower than C++.

## What you get for free

**This is the actual reason to choose Unreal:** the default visual quality is extremely high before you configure anything.

**Lumen** (real-time global illumination), **Nanite** (virtualised micropolygon geometry — film-quality meshes without manual LODs), **Chaos** physics, a mature animation and cinematics toolset, and a **networking/replication system** that is genuinely the best available out of the box.

If the goal is photorealism, you would spend years reproducing that.

## What it does badly

**It is enormous.** The engine download is tens of GB; a project's derived data is more. Compile times are long, and a full shader compile can take hours.

**The learning curve is steep and wide** — the C++ dialect, the framework's opinions, the asset pipeline, and the editor all at once.

**Overkill for 2D and for small games.** Paper2D exists and is not competitive with Godot or Unity for 2D work.

**Build sizes are large**, which matters for mobile and web.

**The royalty:** 5% of gross revenue above a threshold (currently $1M per title), after which it's a real cost — and worth modelling in the trade study rather than discovering later → [[systems-engineering/08-trade-studies|trade studies]].

## About this subject

- **Level:** advanced.
- **Source:** the Unreal Engine documentation.
- **Not run yet:** none of the lessons has been built and run in the editor yet; each one says so in its About section, and `labs/README.md` lists them.

## Related
- [[game-development/engines/index|engines/]] · [[game-development/engines/unity/index|Unity]]
- [[languages/05-cpp/index|C++]] — the language it deviates from
- [[game-development/23-graphics-for-games-1-the-3d-frame-budget|graphics for games]] — what Lumen and Nanite are solving
