---
id: b71cfc13-98f5-49b0-8f7a-393c965ef67d
---

# Blueprints and C++

**In Unreal you can program with boxes and wires, or with typed code.**

## Before you start
<!-- bite: 5e9e34b5-9287-4550-9172-75bb73caff26 -->

You have [[game-development/engines/unreal/03-actors-components-and-the-game-loop|lesson 03]]'s project: `BP_Ada` marching right in `Tick`. [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|Lesson 01]] installed the C++ toolchain (Visual Studio 2022 with the Game development workload on Windows, Xcode on macOS, the bundled clang on Linux) — this is the first lesson that needs it.

After this lesson you will be able to:

- add a C++ class to a Blueprint project and compile it;
- read Unreal's macro dialect — `UCLASS`, `UPROPERTY`, `GENERATED_BODY` — and say what each one buys;
- explain the standard split: C++ for systems, Blueprints for composing gameplay on top.

## What Blueprints and C++ are each for
<!-- bite: ccb927c6-e637-4433-a093-1635aa49ee6d -->

Why does Unreal have two languages? The boxes and wires are **Blueprints**, and the typed code is **C++**.

Blueprints are fast to change and impossible to type-check: a misspelled node or a wrong pin type fails quietly or not at all, and a big graph becomes spaghetti that diffs as binary noise in version control. C++ is the opposite: slow to compile, unreadable to a designer, but typed, searchable, and fast.

Real Unreal projects use both, on purpose: programmers write the system in C++ — movement, spawning from files, save formats — expose hooks to Blueprints, and designers assemble behaviour in graphs without waiting for a compile. This subject follows that split: Builders and systems in C++, characters and UI in Blueprints.

Ada's walk to the right from [[game-development/engines/unreal/03-actors-components-and-the-game-loop|lesson 03]] gets written in both, which is the quickest way to learn what each one is for.

## Terms used in this lesson
<!-- bite: 0ab5eb3e-a585-4b71-8840-4f4f1a4cc44b -->

1. **Blueprint**: A Blueprint is a visual script asset. It can *call* C++ functions and override C++ events, and C++ can expose functions to it with `BlueprintCallable`.
2. **UCLASS**: `UCLASS()` marks a C++ class as an Unreal class the reflection system knows about. Without it the editor cannot see the class at all.
3. **UPROPERTY**: `UPROPERTY(...)` exposes a member variable to the editor, to Blueprints, to garbage collection, or to networking, depending on the specifiers inside the brackets.
4. **GENERATED_BODY**: `GENERATED_BODY()` pastes in boilerplate the header tool generated for the class. It must sit inside the class, and the generated header must be included last in the header file.
5. **Module**: A module is a compiled chunk of C++ with its own API macro. Our project's module is `RooftopRunner`, so its classes carry `ROOFTOPRUNNER_API`.

## Step 1: add a C++ class
<!-- bite: d88c9b3b-a834-4ee6-9100-5f376b7f9071 -->

1. In the Content Browser, right-click `BP_Ada` → **Add C++ Class** (or right-click empty space → **New C++ Class**).
2. Choose parent class **Actor**, name it `AdaMover`, and click **Create and Add to Project** (the exact wording varies).
3. Unreal compiles the new module. On Windows it launches Visual Studio's build in the background and may restart the editor; on Linux it calls the bundled clang. Wait for the editor to reopen with no compile errors in the Output Log.

**Done when** `AdaMover.h` and `AdaMover.cpp` exist under `Source/RooftopRunner/` and the editor is back.

## Step 2: the same walk, in C++
<!-- bite: 197f5f68-abf3-4e11-8330-683506c92bbb -->

Replace `AdaMover.h` with:

```cpp
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AdaMover.generated.h"

class UStaticMeshComponent;

UCLASS()
class ROOFTOPRUNNER_API AAdaMover : public AActor
{
	GENERATED_BODY()

public:
	AAdaMover();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Ada")
	float Speed = 220.f;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

private:
	UPROPERTY(VisibleAnywhere)
	UStaticMeshComponent* Body;
};
```

And `AdaMover.cpp` with:

```cpp
#include "AdaMover.h"
#include "Components/StaticMeshComponent.h"

AAdaMover::AAdaMover()
{
	PrimaryActorTick.bCanEverTick = true;

	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	RootComponent = Body;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(
		TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeMesh.Succeeded())
	{
		Body->SetStaticMesh(CubeMesh.Object);
	}
	Body->SetRelativeScale3D(FVector(0.2f, 0.2f, 0.28f));
	Body->SetMobility(EComponentMobility::Movable);
}

void AAdaMover::BeginPlay()
{
	Super::BeginPlay();
	UE_LOG(LogTemp, Warning, TEXT("Ada is on the roof."));
}

void AAdaMover::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	AddActorWorldOffset(FVector(Speed * DeltaTime, 0.f, 0.f));
}
```

Say the difference out loud. `Body` is created in code, not dragged in a panel; `Speed` is a typed variable the editor shows because of `UPROPERTY(EditAnywhere)`; `BeginPlay` and `Tick` override the same events `BP_Ada` wires. The macros are not decoration: `UCLASS` and `UPROPERTY` feed Unreal's reflection system, which is what makes the class placeable, serialisable and garbage-collected. `GENERATED_BODY()` and `#include "AdaMover.generated.h"` (last, always) are the generated wiring that system needs.

Compile: **Tools → Compile**, watch the Output Log, then save both files.

**Done when** the module compiles with no errors and `AAdaMover` appears in Place Actors under your C++ classes.

## Step 3: race the two Adas
<!-- bite: cd34a345-b5cf-436e-b80d-95b97aa64fbe -->

1. In `L_RooftopRunner`, place an `AdaMover` instance beside `BP_Ada`, 60 cm above her ($z = 170$) so you can watch both.
2. Press **Play**. Both print `Ada is on the roof.` and march right at 220 cm/s, in lockstep.
3. Select the C++ Ada. In Details, under **Ada → Speed**, change `Speed` to `110`. Play again: the C++ Ada now walks at half speed. Ruthless types: you cannot fat-finger that property name, because the compiler would have stopped the build.

**Done when** both Adas move together at 220, and editing the C++ one's `Speed` in Details changes only hers.

## Worked example: choosing wrong, priced once
<!-- bite: 85e2dd92-110a-4bc2-b8ed-31462d4d7003 -->

The choice is not taste; it is iteration cost on the thing you touch most.

Price the two jobs concretely:

- A designer tuning jump feel 30 times in an afternoon: in Blueprints, 30 saves, no compile, seconds each. In C++, 30 recompiles of even one file — the editor stalls every time.
- A builder reading `level1.txt` and spawning 121 tiles ([[game-development/engines/unreal/07-the-level-as-a-tile-map|lesson 07]]): in C++, a loop over lines. In Blueprints, a graph of file, string-split and spawn nodes that nobody can review.

Same behaviour, opposite tools. That is why the split exists: C++ where the *system* is the hard part, Blueprints where the *tuning* is.

## Your project so far
<!-- bite: 58dc5b95-d8bc-42d1-9aea-d47d1c4070fd -->

```text
RooftopRunner/
├── RooftopRunner.uproject
├── Config/
├── Source/
│   └── RooftopRunner/
│       ├── AdaMover.h          AAdaMover: UCLASS, Speed property, generated header last
│       └── AdaMover.cpp        Body created in code, BeginPlay print, Tick walk
└── Content/
    ├── Maps/
    │   └── L_RooftopRunner    Sky, BP_Ada, AdaMover, CameraActor
    ├── Blueprints/
    │   └── BP_Ada             the lesson-03 Blueprint walk (kept for now)
    └── Materials/             M_Sky (57A6FF), M_Ada (2B6CB0)
```

The two Adas are a demonstration, not a design: [[game-development/engines/unreal/05-input-and-running|lesson 05]] deletes the C++ one and grows `BP_Ada` into a real character. C++ returns when a system — reading the level file, building the market — is loop-shaped and miserable to draw as a graph.

## Common pitfalls
<!-- bite: 20bf4848-1810-4f08-b6b9-f663c5d467b8 -->

1. **The compile fails with a generated-header error.** `#include "AdaMover.generated.h"` is not last in the header, or `GENERATED_BODY()` is missing. Both are required, in that order, every time.
2. **The editor will not reopen the project.** The C++ toolchain from [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|lesson 01]] is missing or its workload unticked, so the module cannot build. Finish that install first; a Blueprint-only project from [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|lesson 01]] becomes a C++ project only now.
3. **Raw pointers vanishing at runtime.** Unreal objects are garbage-collected. A `UStaticMeshComponent*` member must be a `UPROPERTY` (as `Body` is) or the collector may free it under you. Never `delete` Unreal objects.

## Check your understanding
<!-- bite: c68226b4-3c33-4201-a745-fe7071a3c9eb -->

Try each one before you open the answer.

1. <!-- q: mcq id="1943c6f6" -->
   What do `UCLASS` and `UPROPERTY` actually do in Unreal C++?

   - [x] They feed a reflection system, making the class and its properties visible to the editor, Blueprints, serialisation and garbage collection
   - [ ] They are comments the compiler strips out
   - [ ] They speed the code up by inlining it
   - [ ] They turn C++ into Blueprint graphs automatically

   <details><summary>Answer</summary>

   Without `UCLASS` the editor cannot place `AAdaMover`; without `UPROPERTY(EditAnywhere)` the `Speed` field would not appear in Details. Reflection is also what tracks `UObject` pointers for garbage collection and replication — things plain C++ does not have.

   </details>

2. <!-- q: mcq id="aa5c42d2" -->
   A designer will tune jump feel dozens of times a day. Where does the mature Unreal convention put that tuning?

   - [x] In Blueprints, over C++ systems exposed with `BlueprintCallable` hooks
   - [ ] In C++, recompiling after every tweak
   - [ ] In the level map, as loose cube settings
   - [ ] In a text config file the engine reads at launch

   <details><summary>Answer</summary>

   Iteration time is the argument: Blueprints change in seconds with no compile, so tuning lives there, while the typed, loop-shaped systems underneath stay in C++.

   </details>

3. <!-- q: open id="6fef1045" -->
   `BP_Ada` and `AAdaMover` do the same job. In your own words, name one thing the C++ version can do that the Blueprint version cannot reasonably do, and one thing the Blueprint version does better.

   <details><summary>Answer</summary>

   Model answer: C++ wins at systems — loops over files and arrays, typed refactoring, per-frame cost — like reading `level1.txt` and spawning every tile. Blueprints win at iteration: dragging nodes, tweaking constants and recompiling nothing, which is why gameplay tuning and UI live there.

   </details>

## Before moving on
<!-- bite: 0aec0a49-316e-4078-9c7f-ec71a7e62ed0 -->

You're done when both Adas march in lockstep, the C++ one's `Speed` edits live in Details, and you can say what each macro in the header buys.

**Next:** [[game-development/engines/unreal/05-input-and-running|Input and Running]]. Delete the demonstration C++ Ada; BP_Ada becomes a Character with a capsule body, Enhanced Input, and keys that move her.

## About this lesson
<!-- bite: ad942848-671a-4bbf-a9a2-c6abdff18093 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so menu names and module macros may differ a little between versions. The project name was chosen with no spaces in [[game-development/engines/unreal/01-installing-and-setting-up-unreal-engine|lesson 01]] precisely so `ROOFTOPRUNNER_API` exists.
- **Level:** beginner. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
