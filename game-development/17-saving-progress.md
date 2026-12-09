---
id: f00cd07a-f478-46f5-8e83-95668d6ee570
---

# Saving Progress

A personal best, and closing the tab loses it. What happens when the game updates, or the save breaks?

## Before you start
<!-- bite: b699f40c-f143-4006-9ee9-ff693d62449f -->

You've done [[game-development/16-game-states-and-menus|Game States and Menus]] (saving happens when the level is won).

After this lesson you will be able to:

- design a save file with a version number;
- upgrade an old save to the new shape when the game changes;
- load safely, so a missing, broken or unknown save never crashes the game.

## What saving is
<!-- bite: d577027f-deb7-4209-939b-dd7866bdd02f -->

**Saving** is writing what should outlive the game session (best times, puff-puff collected over all runs, the player's volume settings) somewhere that lasts, and reading it back next time. Rooftop Runner saves a small JSON object: a browser keeps it in `localStorage`, Pygame or raylib in a file, Godot in `user://`, Unity in `persistentDataPath`.

The data is the easy part. The real job is making the save **survive change**: the game will be updated, and players will still have saves from older versions.

## Think of it like this
<!-- bite: 205f1126-4c80-45ca-aadf-4d7c03f61286 -->

A school keeps student records. One year the form changes: "phone number" becomes "parent's phone number" and "email". The school doesn't throw away last year's records, and doesn't crash when it opens one. It recognises the old form by its date, copies the old phone number into the new box, and leaves email blank. That's a save **migration**. Where the picture stops working: a clerk can phone a parent to fix a smudged record; a game must decide on its own what to do with a broken one.

## Terms used in this lesson
<!-- bite: d39e42f6-818c-48e4-82b1-6e085b563aca -->

1. **Save version**: The save version is a number stored inside the save that says which shape it has.
2. **Migration**: A migration is code that turns a save of an old version into the current version.
3. **Fresh save**: A fresh save is the default for a new player: no best times, nothing collected, default volumes.
4. **Serialise**: To serialise is to turn data in memory into text or bytes that can be stored (here, JSON), and to deserialise is to read it back.

## 1. Two versions of Rooftop Runner's save
<!-- bite: 6fd48168-bfd4-41a3-9857-489160293a88 -->

Version 1, the first release, only had one level and saved one number:

```json
{ "version": 1, "bestTime": 41.3 }
```

Version 2 adds more levels, puff-puff and volume settings:

```json
{ "version": 2, "bestTimes": { "level1": 41.3 }, "puffPuff": 17, "volume": { "music": -12, "sfx": 0 } }
```

The version number is the first thing the loader looks at. Without it, the loader would have to guess the shape from which fields happen to exist, and guesses go wrong.

## 2. Loading safely
<!-- bite: 7c4a81ea-118a-454e-acc9-b4b13a88c8ed -->

![Loading a save: nothing saved gives a fresh save, version 2 is used, version 1 is upgraded, and anything broken or unknown gives a fresh save](images/gd-save-flow.svg)

1. Nothing saved (a new player)? **Fresh save.**
2. Read the text and parse it. Broken JSON (a crash during writing, a player editing it)? **Fresh save**, not a crash.
3. Version 2? **Use it.**
4. Version 1? **Upgrade it**: start from a fresh v2 save and copy `bestTime` into `bestTimes.level1`.
5. Any other version (a save from a newer game, opened in an older one)? **Fresh save.**

## 2. Loading safely: one step per version
<!-- bite: 60ce705e-62ed-487f-bac8-0b032fa591ff -->

Each migration only knows the step from one version to the next. When version 3 comes, add a v2 → v3 step; a v1 save goes v1 → v2 → v3.

## 3. Worked examples
<!-- bite: 4892caa9-ac87-4efb-af13-512468913d85 -->

1. **A v1 save** `{ "version": 1, "bestTime": 41.3 }` loads as v2 with `bestTimes.level1` = **41.3**, `puffPuff` = 0 and the default volumes.
2. **A v1 save with no best time** `{ "version": 1, "bestTime": null }` loads as a fresh v2 save: **`bestTimes` is empty**.
3. **The text `{"version": 2, "bestTi`**, cut off mid-write, fails to parse: **fresh save**, and the game starts normally.
4. **Recording a finish.** Best for level1 is 41.3. A run of 39.8 is better: store **39.8**, report "new best". A run of 44.0 isn't: the best **stays 41.3**.

## 4. When to save
<!-- bite: d4b6549d-1b5e-477a-8ef4-384b7e8b0f04 -->

Save at clear moments: reaching the flag, changing a setting, leaving to the title. Not every frame: writing storage is slow compared with a 16.67 ms frame, and a save in the middle of a jump has nothing worth keeping.

## Common pitfalls
<!-- bite: e1ac483c-4cc5-4869-8751-26cfbffee88b -->

1. **No version number.** The first update that changes the shape can't tell old saves from new ones.
2. **Crashing on a bad save.** One broken file and the game never starts again for that player. Always fall back to a fresh save.
3. **Deleting fields instead of migrating them.** Players lose progress on update, and they notice.
4. **Trusting the save.** A player can edit their save to give themselves a 1-second best time. Fine for a single-player game; never for anything with a leaderboard or money, where the server must check.

## Check your understanding
<!-- bite: 56aff366-de92-49bb-9df7-5d26dd675e8d -->

1. <!-- q: mcq id="d2e3a4b6" -->
   Why does a save file store its own version number?

   - [x] so the loader knows its shape and can upgrade old saves
   - [ ] to make the file smaller
   - [ ] so players can see which version they have
   - [ ] to encrypt it

   <details><summary>Answer</summary>

   The version says which shape the data has, so the loader can use it or run the right migration instead of guessing.

   </details>

2. <!-- q: mcq id="f6a7c8d0" -->
   The loader finds a save with version 5, but this game only knows versions 1 and 2. What should it do?

   - [ ] crash with an error
   - [x] start with a fresh save
   - [ ] treat it as version 2
   - [ ] delete the game

   <details><summary>Answer</summary>

   A fresh save. It can't safely read a shape it doesn't know, and crashing would lock the player out.

   </details>

3. <!-- q: exact id="b0c1e2f4" answer="38.2" -->
   The saved best time for a level is 40.5 s. The player finishes in 38.2 s. What best time is stored now?

   <details><summary>Answer</summary>

   38.2, because it's lower (faster) than 40.5.

   </details>

4. <!-- q: open id="d4e5a6b8" -->
   Why is a single-player game's save safe to trust, but a leaderboard's isn't?

   <details><summary>Answer</summary>

   The save lives on the player's own machine, so they can edit it. In a single-player game they only cheat themselves. A leaderboard compares players, so a server has to check scores instead of believing what the player's game sends.

   </details>

## Before moving on
<!-- bite: df3ed312-11f9-4dbc-b951-16fcf132f030 -->

You can say what the loader does with each kind of save, and write the v1 → v2 upgrade in words.

**Next:** [[game-development/18-performance-and-the-frame-budget|Performance and the Frame Budget]]. The game is complete. Now check it keeps to 16.67 ms a frame, on a slow laptop too.

## Do it in your tool
<!-- bite: 061e735b-e4ee-4e61-964d-6dd23ea3e696 -->

- [[game-development/libraries/canvas-threejs/16-saving-progress/index|Canvas and Three.js: Saving Progress]]

## Related
<!-- bite: 3a9dbb7a-0118-415a-abb3-546f7e951579 -->

- [[databases/index|Databases]]: schema migrations, the same idea for a whole database.
- [[game-development/29-multiplayer-and-networking|Multiplayer and Networking]]: why servers never trust the client.

## About this lesson
<!-- bite: b17e9529-627d-42b4-9563-b0df16bbb74b -->

- **Level:** beginner. Core lesson 17 of [[game-development/index|Game Development]].
- **Written:** 2026-12-09.
