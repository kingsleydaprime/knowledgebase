---
id: 723976ef-8018-40bd-ab4a-29665512108d
---

# Tools and Production

Market Maze has one market, five items and a goat, and one person made all of it. A big studio game has hundreds of people making art, sound and levels. How does all of that get into one game without everyone waiting on the programmers?

## Before you start
<!-- bite: 9391a3b5-6600-4480-b0e1-9038543865a4 -->

You've done [[game-development/19-shipping-a-game|Shipping a Game]] and [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games 1]].

After this lesson you will be able to:

- follow an asset from an artist's file to the shipped game;
- work out texture memory before and after compression;
- explain why the time to see a change matters so much;
- put game values in data files that designers can change;
- say why big games use file locking instead of merging, and how a game is built in stages.

## What production is
<!-- bite: b9709f10-f658-4777-9d07-9a1ed8057ac3 -->

**Production** is everything around the code that turns a game idea into a shipped game: the pipeline that converts art into game files, the tools people use to make levels and tune numbers, version control for huge files, the stages a project goes through, and playtesting. On a big team, much of the engineering goes into making *other people* faster.

## Think of it like this
<!-- bite: c3cb9b88-b02e-4060-b56e-1f6716816ce2 -->

Think of a big party's catering. The food that reaches the guests isn't what came from the market: yams were peeled, cut, boiled; peppers blended; everything portioned into coolers. Nobody serves raw yam. And the head cook's real job on the day is keeping twenty helpers busy, not cooking one pot. Game production is the peeling, blending and portioning, and keeping the helpers busy.

Where the picture stops working: food is cooked once. A game's art goes through the pipeline again every time someone changes it.

## Terms used in this lesson
<!-- bite: f9fcf3bb-3684-4d60-a9ac-cb88a3d7aa54 -->

1. **Asset**: An asset is any file the game uses that isn't code: a model, a texture, a sound, a level.
2. **Content pipeline**: The content pipeline is the set of steps that converts assets from the formats artists work in to the formats the game loads.
3. **Iteration time**: Iteration time is how long it takes from making a change to seeing it in the game.
4. **Data-driven**: A game is data-driven when its numbers and content live in files that can change without changing code.
5. **Vertical slice**: A vertical slice is one small part of the game finished to the quality of the final game.

## 1. The content pipeline
<!-- bite: 8aedfc9a-a168-4b30-87a9-6c5cdbe72a3a -->

![The content pipeline: author files are imported, processed and packed for each platform before they ship](images/gd3-content-pipeline.svg)

An artist works in Blender or Photoshop. Nothing they save is what the game loads. The pipeline imports it, then processes it: compresses textures into formats the graphics card reads directly, makes the low-detail versions for [[game-development/23-graphics-for-games-1-the-3d-frame-budget|LOD]], bakes lighting, builds colliders, and packs everything for each platform.

Every step is a build step that can be slow or break. That's why studios have build engineers, and why "the build is broken" stops everyone.

## 2. Worked example: texture memory
<!-- bite: 1289caf9-71c4-414d-a43e-12dd3168fe04 -->

A texture 4096 × 4096 pixels, 4 bytes a pixel (red, green, blue, alpha):

- uncompressed: 4096 × 4096 × 4 = 67,108,864 bytes = **64 MiB**;
- compressed to a GPU format at 1 byte a pixel (BC7 on PCs, ASTC on phones, roughly): **16 MiB**;
- with mipmaps, the smaller copies for distance (1/2, 1/4, … size), which add about a third: 16 × 4/3 = **21.3 MiB**.

A phone game might have a few hundred MiB for all its textures. Halving a texture's width and height (2048 × 2048) quarters it: 16 MiB uncompressed. That's the first thing to try when memory runs out, and why the pipeline makes different sizes for different platforms.

## 3. Iteration time
<!-- bite: 3ba25295-aff1-4f53-ba5f-e397011b2334 -->

The most important number on a game project is how long it takes to see a change.

![In an 8-hour day, a 4-minute wait allows 120 tries; a 4-second wait allows 7,200](images/gd3-iteration.svg)

**Example.** A designer tuning the goat's speed. If each change needs a 4-minute rebuild, an 8-hour day allows at most 8 × 60 / 4 = **120** tries. At 4 seconds, **7,200**. Real numbers are lower, because thinking takes time too, but the gap is what decides how well tuned a game ends up. That's why tools work attacks this number: reloading changed files while the game runs, playing inside the editor, changing values live. Vite reloading Rooftop Runner on save is the same idea.

## 4. Data-driven design
<!-- bite: b706e713-e094-47fc-b82a-d9e86bf9f306 -->

If the goat's speed is written in the code, a programmer has to change it every time. Put it in a data file instead:

```json
{ "goat": { "speed": 2.5, "notice": 10, "replanEvery": 0.5 }, "round": { "seconds": 120, "hitPenalty": 10 } }
```

**Designers change numbers; programmers change systems.** The far end of this is a scripting language (Lua, GDScript, Unreal's Blueprints) where designers write gameplay without rebuilding the engine. The cost: mistakes in data aren't caught by the compiler. A typo like `"sped"` fails silently at run time. So check data files against a schema when the game loads them, as strictly as you'd check types.

## 5. Version control for huge files
<!-- bite: 98c094bb-e7d0-4e5b-a923-660607bb5aba -->

Games are full of big binary files: textures, models, audio. Git struggles with them: they can't be diffed, every version is stored whole, and the repository grows to hundreds of gigabytes. And two people editing the same level file can't be merged; one person's work is lost.

So games use **file locking**: you check a file out and nobody else can edit it until you're done. That's foreign to Git's way of working ([[git/index|Git]]) and necessary when merging is impossible. **Perforce** is the industry standard for that reason; **Git LFS** with locking works for small teams. It's a real case where general software practice doesn't carry over: the merge operation doesn't exist for that kind of file.

## 6. How a game gets made
<!-- bite: 74b161d6-73fa-4b32-b8f7-f7bf8f52953c -->

1. **Prototype**: is the core idea fun? Grey boxes, no art.
2. **Vertical slice**: one level finished to final quality. If it isn't fun now, more content won't make it fun, and it shows what each level really costs to make.
3. **Alpha**: every feature is in.
4. **Beta**: all the content is in; only fixing from here.
5. **Release**.

**Playtest** all the way through: watch someone play without helping. What players do has little to do with what you expected. And **scope** kills more games than lack of skill. The common rule of thumb: plan the game, then cut it to a third, and ship the third.

## Common pitfalls
<!-- bite: 2642fdff-3051-4ec7-9ca3-68e9e3c070a6 -->

1. **Slow iteration accepted as normal.** Every minute added to seeing a change is paid hundreds of times a day.
2. **Numbers in code.** Tuning waits on programmers.
3. **Unchecked data files.** Typos in data break the game at run time, far from the cause.
4. **No vertical slice.** Content is made for months before anyone learns the game isn't fun.

## Check your understanding
<!-- bite: a5defb7f-2d36-41f4-bbda-aeb76dbcb226 -->

1. <!-- q: exact id="35df8ae4" answer="16" -->
   A 2048 × 2048 texture at 4 bytes a pixel, uncompressed, is how many MiB? (1 MiB = 1,048,576 bytes.)

   <details><summary>Answer</summary>

   2048 × 2048 × 4 = 16,777,216 bytes = 16 MiB.

   </details>

2. <!-- q: mcq id="f16a46c1" -->
   Two artists edit the same 3D model file at once. What does Git do with their work?

   - [ ] merges it line by line
   - [x] can't merge it: one version has to win
   - [ ] keeps both inside one file
   - [ ] compresses them together

   <details><summary>Answer</summary>

   A binary model file can't be merged. One version wins and the other's work is lost, which is why games lock files.

   </details>

3. <!-- q: open id="cb27e674" -->
   Why build a vertical slice before making most of the content?

   <details><summary>Answer</summary>

   It proves the game is fun at final quality and shows what each piece of content really costs, before months go into making content for a game that might not work.

   </details>

## Check your understanding: worked problems
<!-- bite: 1c1ac59a-68ab-4253-b999-ff4bb495fc97 -->

1. <!-- q: exact id="599c6cc4" answer="240" -->
   Each change takes 2 minutes to see. How many tries fit in an 8-hour day, at most?

   <details><summary>Answer</summary>

   8 × 60 / 2 = 240.

   </details>

2. <!-- q: exact id="799a9afa" answer="5.3" tolerance="0.1" -->
   A compressed texture is 4 MiB. Mipmaps add a third. How many MiB is it with mipmaps, to one decimal place?

   <details><summary>Answer</summary>

   4 × 4/3 = 5.33, so 5.3 MiB.

   </details>

## Before moving on
<!-- bite: 5b122475-7a07-4b8f-ad86-315fa9204266 -->

You can trace an asset through the pipeline, work out texture memory, explain why iteration time and data files matter, and say why games lock files and build in stages.

**Next:** [[game-development/31-getting-started|Getting Started]]. You've seen the whole field. Where should *you* start, and what should you skip?

## About this lesson
<!-- bite: 59b05d88-4661-408a-b499-21dc3f781866 -->

- **Level:** intermediate. Core lesson 30 of [[game-development/index|Game Development]].
- **Rewritten:** 2026-12-09, from the August 2026 note (note 07, then 29).
- **Checked:** the texture sizes and the tries per day are asserted by `scripts/diagrams/gamedev3d.py`. The 4 minutes and 4 seconds are made-up examples, not studio measurements.
- **Source:** checked against the [roadmap.sh game developer roadmap](https://roadmap.sh/game-developer).
