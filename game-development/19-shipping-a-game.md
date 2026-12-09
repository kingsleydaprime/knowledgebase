---
id: 2735216c-1d76-403e-86e0-6ac12b730e39
---

# Shipping a Game

A game on your laptop is a project. A game a stranger plays from a link is a game. What's in between?

## Before you start
<!-- bite: 3f56e33f-d104-49d3-a331-744bfeaf9262 -->

You've done [[game-development/18-performance-and-the-frame-budget|Performance and the Frame Budget]]: Rooftop Runner is complete and measured.

After this lesson you will be able to:

- explain what a release build is and why it differs from what you run while developing;
- prepare a game for a web page on itch.io (or a desktop download);
- run a short pre-release check so the first player doesn't find the obvious bug.

## What shipping is
<!-- bite: 6ad0c4eb-59e7-4e8f-931a-38fe397dbfa1 -->

**Shipping** a game is turning your project into something other people can run without your tools, and putting it where they can find it. For a browser game that's a folder of plain HTML, JavaScript and images, zipped and uploaded. For a desktop game it's an executable for each operating system. Every engine and library has a "build" or "export" step that makes these.

**itch.io** is the usual first home for small and indie games: free to upload, it plays web games right in the page, and it's where game jams happen.

## Think of it like this
<!-- bite: b2b91293-48a0-4c3f-8cd8-14d3c8900f84 -->

Cooking for your family, you can serve from the pot, with the recipe open and the cooker on. Selling food at a stall, it goes into packs that travel without you: sealed, labelled, the right size. A release build is the food pack: the same meal, packed to travel. Where the picture stops working: food doesn't need different packs for Windows and Mac.

## Terms used in this lesson
<!-- bite: 9b9ba827-e801-48aa-9d9e-1f9b769b843e -->

1. **Release build**: A release build is the version made for players: code bundled and shrunk, debug tools and overlays off, file paths fixed for wherever it will be hosted.
2. **Build step**: The build step is the command that makes the release build (for example `npm run build`, Godot's Export, Unity's Build).
3. **Relative path**: A relative path, like `./assets/sheet.svg`, is found from wherever the page is. An absolute path, like `/assets/sheet.svg`, is found from the top of the website, which on itch.io is the wrong place.
4. **Viewport**: The viewport is the size the game is shown at on the page, here 640 × 352 or a whole multiple of it.

## 1. From project to page
<!-- bite: 4e455bac-a90e-497c-a475-69dcb64ef158 -->

![Shipping: the source is built into a dist folder, zipped, and uploaded to an itch.io HTML page](images/gd-ship-pipeline.svg)

## 1. From project to page: the five steps
<!-- bite: 39f582f3-723f-41d8-80d0-d54aa0cf5a0f -->

In order:

1. **Build** the release version.
2. **Test the build**, not the development version: open the built files from a simple local server and play to the flag.
3. **Zip** the build folder, with `index.html` at the top of the zip, not inside another folder.
4. **Upload** to a new itch.io project: kind "HTML", tick "This file will be played in the browser", set the viewport to the game's size.
5. **Fill in the page**: a title, a short description, the controls, one screenshot or short clip.

## 2. The three classic web-build bugs
<!-- bite: d59a3df4-1769-47f7-8f36-02f5e0d33eb8 -->

1. **Blank page.** The build uses absolute paths, so on itch.io (where your game lives in a subfolder) it looks for its files in the wrong place. Use relative paths: in Vite, `base: "./"`.
2. **No sound.** The autoplay rule ([[game-development/15-game-audio|Game Audio]]): audio must start from the player's first key press.
3. **The page scrolls when you jump.** The arrow keys and Space scroll the page around the game. The game must tell the browser it has handled those keys.

## 3. A pre-release check
<!-- bite: 6d54f4da-7c06-45a3-8939-3d29a1f3a198 -->

Play the **release build**, start to finish, and tick:

1. The title screen shows, and Enter starts the game.
2. Ada runs, jumps and lands; a stomp, a hurt and a fall off a roof each do the right thing.
3. Pause freezes and resumes; game over and winning both return to the title.
4. Sound plays after the first key; music is quieter than effects.
5. The best time survives closing and reopening the page.
6. The worst frame on a slower machine (or a phone) stays under budget.
7. Someone who has never seen the game can start playing without asking you how.

The last one matters most. Watch someone play without helping; every question they ask is a fix.

## 4. Scope: why shipping small matters
<!-- bite: 63aa87d2-0dc6-455a-a324-2e3dc443b43b -->

Most first games are never finished, because they keep growing. Rooftop Runner is one level on purpose. Shipping it teaches the parts nobody enjoys (builds, paths, store pages) on something small, so the next game ships too. [[game-development/30-tools-and-production|Tools and Production]] and [[game-development/31-getting-started|Getting Started]] say more about keeping scope small.

## Common pitfalls
<!-- bite: c9482d38-d715-48b5-a20f-d1294ad1e91f -->

1. **Testing only the development version.** The release build is a different thing; it's the one players get.
2. **`index.html` one folder down in the zip.** itch.io can't find it and shows an error.
3. **No controls on the page.** Players leave in seconds if they can't tell how to move.
4. **Waiting until it's perfect.** Ship, watch people play, then update. itch.io lets you upload new builds any time.

## Check your understanding
<!-- bite: c25ccd00-0baf-48d1-8716-2bdb3b1ae51a -->

1. <!-- q: mcq id="a6c7e8f0" -->
   A web game works on your laptop but shows a blank page on itch.io. What's the most likely cause?

   - [x] the build uses absolute paths, so it looks for its files in the wrong place
   - [ ] itch.io doesn't support JavaScript
   - [ ] the game is too big
   - [ ] the canvas is the wrong size

   <details><summary>Answer</summary>

   Absolute paths. On itch.io the game lives in a subfolder; relative paths (`./`) find the files wherever the page is.

   </details>

2. <!-- q: mcq id="b8d9f0a2" -->
   Which version of the game should the pre-release check be played on?

   - [ ] the development version
   - [x] the release build
   - [ ] either, they're the same

   <details><summary>Answer</summary>

   The release build: it's bundled differently and it's what players get.

   </details>

3. <!-- q: open id="c0e1a2b4" -->
   Why does watching someone else play, without helping, belong in a pre-release check?

   <details><summary>Answer</summary>

   You know how your game works, so you can't see what's confusing. A new player shows you at once: every question they ask or place they get stuck is something the game itself should explain.

   </details>

## Before moving on
<!-- bite: 4f5f92cf-6340-4d66-847d-4f0549ea31f7 -->

You can list the steps from project to itch.io page, name the three classic web-build bugs, and run the pre-release check.

**Next:** [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games]]. Rooftop Runner is done. Before the 3D game, a look at what drawing costs and how games fake what they can't afford.

## Do it in your tool
<!-- bite: e4965209-9f91-478d-9378-a20c6f71fc01 -->

- [[game-development/libraries/canvas-threejs/18-shipping-rooftop-runner|Canvas and Three.js: Shipping Rooftop Runner]]

## About this lesson
<!-- bite: 69b069d4-b385-4a43-910b-5ce0a4698804 -->

- **Level:** beginner. Core lesson 19 of [[game-development/index|Game Development]].
- **Written:** 2026-12-09.
