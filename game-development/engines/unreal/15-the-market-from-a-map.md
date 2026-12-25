---
id: 832a1960-a108-4bb4-b79d-12114c0cb504
---

# The Market from a Map

**Repeating the same job sixty-three times is work for code, not for hands.**

## Before you start
<!-- bite: af579a42-1ec0-4cf1-adf2-52cdcbbd076f -->

You have [[game-development/engines/unreal/14-into-3d-with-the-third-person-template|lesson 14]]'s `MarketMaze` project: `L_Market` with a bare slab and the template character running on it (placed by hand for now). [[game-development/27-game-ai-1-pathfinding|Core lesson 27]] used this same map; every other build spawns the identical market.

After this lesson you will be able to:

- convert map cells to world centimetres with a half-cell offset and a centred origin;
- build a market in C++: read a text file, spawn static stall Actors with mesh, collision and shared materials;
- record spawn, goat, exit, item and floor points for the lessons that use them.

## What the market map file builds
<!-- bite: f3fb643a-ec10-489f-83b3-b7afabafc32e -->

How does one text file become a 3D market?

![The market map as a 12 by 10 grid: 63 stalls, 5 shopping items, Ada's start, the goat and the exit](../../images/gd3-market-map.svg)

`market.txt` is 12 columns × 10 rows. `#` is a stall (63 of them), `.` open floor, `P` Ada's start, `G` the goat, `E` the exit, and `T`, `Y`, `O`, `R`, `F` the five shopping items. Each cell is 2 m square (200 cm, the same CELL the Canvas build uses), so the market is $24 \times 20$ m, centred on the origin: cell $(c, r)$ becomes world $x = (c + 0.5) \times 200 - 1200$, $y = (r + 0.5) \times 200 - 1000$, $z$ up from the floor. In Unreal's axes the map's rows run along $+y$ — the conversion is a naming choice, kept identical in every lesson that touches this map.

A small C++ builder Actor reads the file, and the Level Blueprint only calls it. That is the split from [[game-development/engines/unreal/04-blueprints-and-cpp|lesson 04]] at work.

## Terms used in this lesson
<!-- bite: 1c0bfef8-72b1-44de-8669-65f0ca184b45 -->

1. **StaticMeshActor**: A StaticMeshActor is a placed Actor whose component draws one static mesh with collision. A stall is one (cube mesh scaled to stall size, mobility Static) — immovable, collidable, drawn.
2. **Builder Actor**: A builder Actor is a C++ `AActor` subclass whose `BeginPlay` constructs a piece of level from data and exposes the results as variables. `AMarketBuilder` builds the stalls once at start and keeps the point arrays.
3. **Cell to world**: Cell-to-world conversion turns grid coordinates into centimetres: centre $= (c + 0.5) \times 200 - 1200$ on $x$, $(r + 0.5) \times 200 - 1000$ on $y$. The $+0.5$ lands on cell centres, not corners.
4. **Shared material**: A shared material is one Material asset used by many meshes. Six materials cycled over 63 stalls is six shader programs, not sixty-three.

## Step 1: get the map, clear the test props
<!-- bite: 92177c88-2454-41e2-893a-3419d9f285aa -->

Download the map next to `MarketMaze.uproject`:

```bash
curl -O https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/market.txt
```

In `L_Market`, delete [[game-development/engines/unreal/14-into-3d-with-the-third-person-template|lesson 14]]'s hand-placed ground slab and character instance: the builder spawns the ground, and Step 4 spawns Ada exactly on the `P` cell.

**Done when** `market.txt` sits beside the `.uproject` and `L_Market` holds neither slab nor mannequin.

## Step 2: six materials and a ground colour
<!-- bite: 96d3d2e1-5243-4c64-854a-ddeeb0f5a126 -->

Create Material assets in `Content/Materials/` the lesson-02 way (Constant3Vector → Base Color, Apply): `M_StallA` amber `B45309`, `M_StallB` teal `0F766E`, `M_StallC` plum `7E22CE`; `M_AwningA` red `DC2626`, `M_AwningB` green `059669`, `M_AwningC` blue `2563EB`; and `M_Ground` grey `6B7280`. [[game-development/engines/unreal/16-materials-and-lights|Lesson 16]] revisits these with roughness and light; this lesson needs only honest colours and the exact asset paths the C++ loads.

**Done when** seven material assets exist under those names.

## Step 3: AMarketBuilder, in C++
<!-- bite: 73ad2318-1e04-42a5-8efb-0aa51edafa2b -->

Add a C++ class (the lesson-04 route: Content Browser → **Add C++ Class** → parent **Actor**, name `MarketBuilder`), wait for the compile, then replace its files.

`MarketBuilder.h`:

```cpp
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MarketBuilder.generated.h"

UCLASS()
class MARKETMAZE_API AMarketBuilder : public AActor
{
	GENERATED_BODY()

public:
	AMarketBuilder();

	UPROPERTY(BlueprintReadOnly, Category = "Market")
	TArray<FVector> FloorPoints;

	UPROPERTY(BlueprintReadOnly, Category = "Market")
	TArray<FString> ItemCodes;

	UPROPERTY(BlueprintReadOnly, Category = "Market")
	TArray<FVector> ItemPoints;

	UPROPERTY(BlueprintReadOnly, Category = "Market")
	FVector SpawnPoint = FVector::ZeroVector;

	UPROPERTY(BlueprintReadOnly, Category = "Market")
	FVector GoatPoint = FVector::ZeroVector;

	UPROPERTY(BlueprintReadOnly, Category = "Market")
	FVector ExitPoint = FVector::ZeroVector;

	UPROPERTY(BlueprintReadOnly, Category = "Market")
	int32 StallCount = 0;

protected:
	virtual void BeginPlay() override;
};
```

`MarketBuilder.cpp`:

```cpp
#include "MarketBuilder.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "HAL/FileManagerGeneric.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

AMarketBuilder::AMarketBuilder()
{
	PrimaryActorTick.bCanEverTick = false;
}

namespace
{
	constexpr float CellCm = 200.f;

	FVector CellToWorld(int32 Col, int32 Row)
	{
		return FVector((Col + 0.5f) * CellCm - 1200.f,
			(Row + 0.5f) * CellCm - 1000.f, 0.f);
	}

	template <typename T>
	T* LoadAsset(const TCHAR* Path)
	{
		return LoadObject<T>(nullptr, Path);
	}
}

void AMarketBuilder::BeginPlay()
{
	Super::BeginPlay();

	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	UStaticMesh* Cube = LoadAsset<UStaticMesh>(TEXT("/Engine/BasicShapes/Cube.Cube"));
	UMaterialInterface* StallMats[3] = {
		LoadAsset<UMaterialInterface>(TEXT("/Game/Materials/M_StallA.M_StallA")),
		LoadAsset<UMaterialInterface>(TEXT("/Game/Materials/M_StallB.M_StallB")),
		LoadAsset<UMaterialInterface>(TEXT("/Game/Materials/M_StallC.M_StallC")) };
	UMaterialInterface* AwningMats[3] = {
		LoadAsset<UMaterialInterface>(TEXT("/Game/Materials/M_AwningA.M_AwningA")),
		LoadAsset<UMaterialInterface>(TEXT("/Game/Materials/M_AwningB.M_AwningB")),
		LoadAsset<UMaterialInterface>(TEXT("/Game/Materials/M_AwningC.M_AwningC")) };
	UMaterialInterface* GroundMat =
		LoadAsset<UMaterialInterface>(TEXT("/Game/Materials/M_Ground.M_Ground"));

	auto SpawnCube = [&](FVector Loc, FVector Scale, UMaterialInterface* Mat, bool Collide)
	{
		AStaticMeshActor* Actor = World->SpawnActor<AStaticMeshActor>(Loc, FRotator::ZeroRotator);
		if (!Actor || !Cube)
		{
			return;
		}
		UStaticMeshComponent* Comp = Actor->GetStaticMeshComponent();
		Comp->SetStaticMesh(Cube);
		Comp->SetMobility(EComponentMobility::Static);
		Comp->SetWorldScale3D(Scale);
		if (Mat)
		{
			Comp->SetMaterial(0, Mat);
		}
		if (!Collide)
		{
			Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		}
	};

	// Ground slab: the whole market, top at z = 0.
	SpawnCube(FVector(0.f, 0.f, -50.f), FVector(24.f, 20.f, 1.f), GroundMat, true);

	FString Text;
	const FString Path = FPaths::ProjectDir() / TEXT("market.txt");
	if (!FFileHelper::LoadFileToString(Text, *Path))
	{
		UE_LOG(LogTemp, Error, TEXT("MarketBuilder: cannot read %s"), *Path);
		return;
	}

	TArray<FString> Rows;
	Text.ParseIntoArrayLines(Rows);
	for (int32 Row = 0; Row < Rows.Num(); ++Row)
	{
		const FString& Line = Rows[Row];
		for (int32 Col = 0; Col < Line.Len(); ++Col)
		{
			const FVector At = CellToWorld(Col, Row);
			const TCHAR Ch = Line[Col];
			if (Ch == TEXT('#'))
			{
				SpawnCube(At + FVector(0.f, 0.f, 130.f), FVector(1.7f, 1.7f, 2.6f),
					StallMats[(Col + Row) % 3], true);
				SpawnCube(At + FVector(0.f, 0.f, 275.f), FVector(1.9f, 1.9f, 0.15f),
					AwningMats[(Col * 2 + Row) % 3], false);
				++StallCount;
			}
			else
			{
				FloorPoints.Add(At);
				if (Ch == TEXT('P')) SpawnPoint = At;
				else if (Ch == TEXT('G')) GoatPoint = At;
				else if (Ch == TEXT('E')) ExitPoint = At;
				else if (Ch == TEXT('T') || Ch == TEXT('Y') || Ch == TEXT('O')
					|| Ch == TEXT('R') || Ch == TEXT('F'))
				{
					ItemCodes.Add(FString().AppendChar(Ch));
					ItemPoints.Add(At);
				}
			}
		}
	}

	UE_LOG(LogTemp, Warning, TEXT("Stalls: %d"), StallCount);
}
```

Read the flow. `BeginPlay` loads one cube mesh and seven materials once, spawns the ground, then walks every cell exactly once: `#` becomes a stall pair (a colliding body $170 \times 170 \times 260$ cm centred at $z = 130$, and a collision-free awning $190 \times 190 \times 15$ at $z = 275$), three shared materials cycled by cell so the market stripes but only six materials exist. Every non-`#` cell centre is recorded — spawn, goat home, exit, items, and every walkable centre in `FloorPoints` for the goat's wandering in [[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]].

Compile (**Tools → Compile**). A material path that resolves to nothing leaves that surface on the default material — the log prints the stall count either way, so check Output Log for missing-asset warnings too.

**Done when** the module compiles and `MarketBuilder` appears in Place Actors under C++ classes.

## Step 4: place the builder, spawn Ada on P
<!-- bite: 8975a89e-fb17-4945-8e0c-869cf2158ae3 -->

1. Place a `MarketBuilder` Actor in `L_Market` (anywhere; it spawns the world at its own BeginPlay — move it to the origin for tidiness).
2. In the **Level Blueprint**, **Event BeginPlay**:
   - **Get All Actors Of Class** `MarketBuilder` → first element → cast → read its `SpawnPoint`.
   - **Spawn Actor** (class = the template's `ThirdPersonCharacter`) at `SpawnPoint + (0, 0, 96)` — the capsule's centre a body-height over the `P` cell floor.
   - **Get Player Controller (0)** → **Possess** that spawned pawn. (The template pawn's Auto Possess only covers editor-placed instances; an explicitly possessed spawn is unambiguous.)
3. Save and press **Play**. Overhead is hard to judge from the follow camera — the Output Log is the check: `Stalls: 63`.

**Done when** Play shows the full market from `market.txt` — border stalls, inner maze — Ada standing on the `P` cell, and the Output Log reads `Stalls: 63`.

## Worked example: two cells to world
<!-- bite: 294cbe25-2e31-42df-b81b-ca33155fbe55 -->

**Formula:** world $x = (c + 0.5) \times 200 - 1200$, world $y = (r + 0.5) \times 200 - 1000$ (centimetres)

**Case 1 — Ada's start `P` at cell $(1, 1)$:**

$$x = 1.5 \times 200 - 1200 = -900, \qquad y = 1.5 \times 200 - 1000 = -700$$

Spawn: $(-900, -700, 0)$, nine metres west and seven south of centre — top-left area of the map, as drawn.

**Case 2 — tomatoes `T` at cell $(10, 1)$:**

$$x = 10.5 \times 200 - 1200 = 900, \qquad y = 1.5 \times 200 - 1000 = -700$$

Tomatoes: $(900, -700, 0)$, east end of the same row. The $+0.5$ is the part everyone forgets: without it, positions land on cell corners, a metre (100 cm) off from where the stall was drawn.

## Your project so far
<!-- bite: bca82636-c393-433b-8476-1b6d59f413be -->

```text
MarketMaze/
├── MarketMaze.uproject
├── market.txt                 12 × 10: 63 stalls, 5 items, P, G, E
├── Config/
├── Source/
│   └── MarketMaze/
│       └── MarketBuilder.h/.cpp   reads market.txt, spawns ground + 63 stalls,
│                                  exposes FloorPoints, Spawn/Goat/Exit, items
└── Content/
    ├── Maps/
    │   ├── <template map>     the Third Person demo level (kept, unused)
    │   └── L_Market           MarketBuilder actor; Level BP spawns the template
    │                          character at SpawnPoint and possesses it
    ├── Materials/
    │   └── M_StallA/B/C, M_AwningA/B/C, M_Ground
    └── Characters/
        └── Blueprints/
            └── ThirdPersonCharacter   (spawned at runtime; edited from lesson 17)
```

Ada stands in a real, solid market — under flat, unlit-looking colour. Next lesson gives the stalls their surface and the scene its sun: materials with roughness, a directional light, and Lumen.

## Common pitfalls
<!-- bite: 6849fe2b-9a44-403c-8b56-2d8bf5491c38 -->

1. **Stalls you can walk through.** The mesh was spawned but collision was disabled (the `Collide` flag off), or the stall cube's scale was set only on the mesh component's relative scale *after* SetMaterial in a way that reset it — check each stall in the Outliner: StaticMeshComponent collision must be Query and Physics, mobility Static.
2. **Everything is shifted half a cell.** The $+0.5$ in `CellToWorld` was dropped: positions sit on corners, Ada spawns a metre off, later the goat's target points sit inside stalls.
3. **`Stalls: 0` and an empty floor.** `LoadFileToString` failed — `market.txt` is not beside the `.uproject`, or the path was built with `Content/` in it. The error log names the exact path it tried; put the file there.

## Check your understanding
<!-- bite: b51fd605-ac02-472e-a9bc-1a4a210f253d -->

Try each one before you open the answer.

1. <!-- q: mcq id="c1d02844" -->
   Using the lesson's conversion, which world position (cm) is cell $(0, 0)$?

   - [x] $(-1100, -900)$
   - [ ] $(-1200, -1000)$
   - [ ] $(0, 0)$
   - [ ] $(-1000, -1100)$

   <details><summary>Answer</summary>

   $x = 0.5 \times 200 - 1200 = -1100$; $y = 0.5 \times 200 - 1000 = -900$. The corner cell's centre is half a cell in from both edges — the $+0.5$ at work.

   </details>

2. <!-- q: mcq id="97df2c2e" -->
   Why does the builder use three stall materials cycled by cell instead of one material per stall?

   - [x] One shared material asset is one shader; 63 copies would mean 63 programs and the same look for more memory
   - [ ] Materials cannot be created per actor in C++
   - [ ] Stalls with unique materials do not collide
   - [ ] The engine limits actors to six materials

   <details><summary>Answer</summary>

   Sharing is the lesson: cycles of three give the striped market look from three assets. A material created inside the loop per stall would compile the same shader dozens of times — the cost [[game-development/engines/unreal/21-performance-and-shipping-market-maze|lesson 21]] profiles properly.

   </details>

3. <!-- q: open id="04146b71" -->
   `FloorPoints` records every non-stall cell centre, including Ada's spawn and the items. In your own words, why centres — and why does [[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]]'s goat want this array?

   <details><summary>Answer</summary>

   Model answer: [[game-development/engines/unreal/18-goats-that-find-their-way|lesson 18]]'s goat wanders by picking a random point from `FloorPoints` and pathing there. Centres are guaranteed inside open cells, a metre from any stall face, so a wander target can never start inside solid geometry. Corners — the no-$+0.5$ positions — could sit inside the neighbouring stall.

   </details>

## Before moving on
<!-- bite: d26c2d3c-a470-44b4-aca6-503bb63b48fb -->

You're done when Play shows the whole market, the Output Log reads `Stalls: 63`, and you can convert any cell to its world position on paper.

**Next:** [[game-development/engines/unreal/16-materials-and-lights|Materials and Lights]]. The market is solid but flat-lit; next the stalls get roughness and the scene gets a sun, a sky, and Lumen's bounce.

## About this lesson
<!-- bite: a82c3736-db36-46e4-b962-6d2b001b4326 -->

- **Not run yet:** written from memory of Unreal Engine 5 and not run, so menu names may differ a little between versions. The map statistics (63 stalls, 12 × 10) are counted from `market.txt` itself.
- **Level:** intermediate. Part of [[game-development/engines/unreal/index|Unreal Engine]].
- **Written:** 2026-12-12.
