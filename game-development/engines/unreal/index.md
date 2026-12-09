# Unreal Engine

## What Unreal Engine is

**Unreal Engine is a game engine you program in C++ and Blueprints (code drawn as boxes and wires), known for the best-looking 3D. This subject's lessons are coming soon.**

> **[Advanced]** · C++ and Blueprints, AAA-grade rendering out of the box, and an engine with strong opinions you should not fight.

## This subject is coming soon

**More is coming.** This subject will teach the whole [[game-development/index|game development course]] the Unreal Engine way, in C++ and Blueprints. The lessons aren't written yet; what's below is the plan, and the overview after it is what you can read today.

**The project:** one game, built step by step from the first lesson to the last: **a small 2D platformer** with a player who runs and jumps, enemies, sound, menus and saving, shipped on itch.io at the end. Every engine subject builds the same game, so you can compare how each engine does the same job.

Unreal is strongest in 3D, so this subject adds one project of its own after the platformer: **a small 3D scene** you can walk around, lit and dressed, to see what the engine is known for.

### Lesson plan

1. **01 — Installing Unreal Engine and your first scene**: the editor, a project, and something on screen.
2. **02 — The game loop and input**: `Tick` and the fixed physics step, reading the keyboard and a controller.
3. **03 — Movement and feel**: running and jumping, then the small tricks (coyote time, jump buffering) that make a platformer feel good.
4. **04 — Collisions and the level**: solid ground, walls, platforms and a level built from tiles.
5. **05 — Enemies**: an enemy that patrols, notices you and chases you.
6. **06 — Animation**: idle, run and jump animations that follow what the player does.
7. **07 — Sound**: music and sound effects, and mixing them so nothing drowns the rest.
8. **08 — Menus and the HUD**: a title screen, a pause menu, health and score on screen.
9. **09 — Saving**: saving progress and loading it back.
10. **10 — Shipping it**: building the game for desktop and the web and putting it on itch.io.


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

## What it does badly, honestly

**It is enormous.** The engine download is tens of GB; a project's derived data is more. Compile times are long, and a full shader compile can take hours.

**The learning curve is steep and wide** — the C++ dialect, the framework's opinions, the asset pipeline, and the editor all at once.

**Overkill for 2D and for small games.** Paper2D exists and is not competitive with Godot or Unity for 2D work.

**Build sizes are large**, which matters for mobile and web.

**The royalty:** 5% of gross revenue above a threshold (currently $1M per title), after which it's a real cost — and worth modelling in the trade study rather than discovering later → [[systems-engineering/08-trade-studies|trade studies]].

## Related
- [[game-development/engines/index|engines/]] · [[game-development/engines/unity/index|Unity]]
- [[languages/05-cpp/index|C++]] — the language it deviates from
- [[game-development/23-graphics-for-games-1-the-3d-frame-budget|graphics for games]] — what Lumen and Nanite are solving

*Source: [reference] — from the Unreal Engine documentation, Aug 2026.*
