---
id: acfe731d-e293-4be1-b50c-652c3d4a1ff2
---

# Installing Node and Vite

**We're installing Node, which runs JavaScript and TypeScript outside the browser, Vite, which makes the project and serves the game while you work, and VS Code, the editor.**

## Before you start
<!-- bite: 4aa69ff3-a55c-4281-8bdf-cab0775f824f -->

You know TypeScript or JavaScript basics: variables, functions, objects, `if` and loops → [[languages/14-typescript/index|TypeScript]]. You can open a terminal and run a command → [[devops/01-linux/index|Linux and the shell]].

After this lesson you will be able to:

- install Node 22.18 or later, with npm, on Windows, macOS or Linux;
- make a Vite project for a TypeScript game and open it in the browser;
- check that Node runs a TypeScript test, and set up VS Code for the project.

## What we're installing
<!-- bite: ac08e74f-20f1-4f8d-97fe-670eec2b25a2 -->

Before we draw a single frame of Rooftop Runner, the computer needs Node, a fresh Vite project and an editor that understands TypeScript. How do we set that up so it works the same on Windows, macOS and Linux? **Node** runs JavaScript and TypeScript outside the browser; we use it for the tools and for the lab tests, and it brings **npm**, which installs packages. **Vite** makes the project and serves the game to the browser while you work, reloading the page each time you save. **VS Code** is the editor; it understands TypeScript without any extension.

The game itself runs in the browser, so there is nothing to install for drawing: the canvas, and later Three.js, come with the page.

## Seeing the set-up
<!-- bite: a88ad9df-15e1-470e-81f8-8c00b7fb9ee5 -->

![Setting up for Canvas and Three.js: Node and npm, a Vite project, a check that the page opens, a check that Node runs a TypeScript test, and an editor](../../images/gd-setup-canvas.svg)

## Terms used in this lesson
<!-- bite: 551ec136-6479-4b96-ad68-5253ccffc42c -->

1. **Node**: Node is the program that runs JavaScript, and TypeScript from version 22.18, outside the browser.
2. **npm**: npm is Node's package installer. It downloads packages into the project's `node_modules` folder and records them in `package.json`.
3. **Vite**: Vite is a tool that serves your TypeScript to the browser while you work, reloading the page when you save, and later packs it into plain files for the web.
4. **Dev server**: The dev server is the small web server Vite runs on your computer, at an address such as `http://localhost:5173/`, while you work.

## Step 1 on Windows
<!-- bite: 1b909a1b-5ab4-4096-94b0-d86044d3ea76 -->

Download the **LTS** installer from nodejs.org and run it with the default choices.

Open a new terminal (PowerShell) and check:

```powershell
node --version
npm --version
```

**Done when** `node --version` prints `v22.18.0` or later.

## Step 1 on macOS
<!-- bite: fa6abe59-016d-4737-a21d-f661afcc45f5 -->

Install Node with [Homebrew](https://brew.sh), or with the LTS installer from nodejs.org:

```bash
brew install node
node --version
```

**Done when** `node --version` prints `v22.18.0` or later.

## Step 1 on Linux
<!-- bite: 24c71a93-3ff3-4b37-9115-91657a9b651a -->

Check what your distribution has first:

```bash
node --version
sudo dnf install nodejs npm      # Fedora
sudo apt install nodejs npm      # Debian and Ubuntu
```

Some distributions ship an older Node. If yours prints anything below 22.18, install the current LTS with [nvm](https://github.com/nvm-sh/nvm) instead, following its README.

**Done when** `node --version` prints `v22.18.0` or later.

## Step 2: make the project
<!-- bite: 7bbf082a-6032-46be-9cb9-e4ef6dcfa7d3 -->

In a terminal, in the folder where you keep projects:

```bash
npm create vite@latest rooftop-runner -- --template vanilla-ts
cd rooftop-runner
npm install
```

Vite makes a small starter app. Delete what you don't need: `src/counter.ts`, `src/typescript.svg`, `public/vite.svg` and everything in `src/style.css`.

**Done when** `npm run dev` prints a local address such as `http://localhost:5173/` and the page opens.

## Step 3: check that Node runs a test
<!-- bite: 49706ab5-da50-4ba8-b0b0-5055f9365dd2 -->

Every lab in this subject is a TypeScript file with a test, run by Node. Make `src/setup.test.ts`:

```ts
import { test } from "node:test";
import assert from "node:assert/strict";

test("Node runs TypeScript", () => {
  const tiles: number = 640 / 32;
  assert.equal(tiles, 20);
});
```

Run it from the project folder:

```bash
node --test
```

**Done when** it prints one passing test. Delete `src/setup.test.ts` afterwards; [[game-development/libraries/canvas-threejs/02-your-first-frame|lesson 02]] starts from a clean `src` folder.

## Step 4: the editor
<!-- bite: df3fa448-91bb-4033-9274-ea180320d8c1 -->

Install [VS Code](https://code.visualstudio.com) and open the `rooftop-runner` folder. TypeScript support is built in, so `src/main.ts` shows types and red underlines as you type.

Vite's starter already has a `.gitignore` that leaves out `node_modules` and `dist`: `package.json` is enough to rebuild them with `npm install`.

**Done when** hovering over a variable in `src/main.ts` shows its type.

## Your project so far
<!-- bite: 15c0c689-f6d1-4692-9440-4ff465ebec6c -->

```text
rooftop-runner/
├── index.html        Vite's starter page
├── package.json      the project and its packages
├── tsconfig.json     TypeScript settings
├── node_modules/     installed packages, never committed
└── src/
    ├── main.ts       Vite's starter code, replaced in lesson 02
    └── style.css     empty
```

## Common pitfalls
<!-- bite: 4bacc4c3-7a00-4ae4-b1ca-b97639e27c60 -->

1. **An old Node.** Below 22.18, Node refuses `.ts` files and `node --test` finds no tests. Check `node --version` first.
2. **Running commands outside the project folder.** `npm run dev` and `node --test` work only inside `rooftop-runner`, next to `package.json`.
3. **Forgetting `npm install`.** A fresh project has no `node_modules` yet, so `npm run dev` fails until you run it.

## Check your understanding
<!-- bite: a94320cc-9176-4f6f-b5a1-ce2aec67334d -->

1. <!-- q: mcq id="a7fb92b5" -->
   Rooftop Runner draws in the browser. Why do you still install Node?

   - [x] Node runs the tools, such as Vite, and the lab tests
   - [ ] The browser can't show a canvas without Node
   - [ ] Node draws the game faster than the browser
   - [ ] Players need Node to play the finished game

   <details><summary>Answer</summary>

   Node runs on your computer while you build: Vite's dev server and the `node --test` labs. Players only need a browser.

   </details>

2. <!-- q: mcq id="986f7901" -->
   `npm run dev` prints `Missing script: "dev"`. What's the likeliest cause?

   - [x] The terminal isn't in the project folder
   - [ ] Node is too new
   - [ ] VS Code is closed
   - [ ] The canvas has no size

   <details><summary>Answer</summary>

   npm looks for `package.json` in the current folder. `cd rooftop-runner` first.

   </details>

3. <!-- q: gap id="33418df9" answers="22.18" -->
   Node runs `.ts` files directly from version ___ onwards.

   <details><summary>Answer</summary>

   22.18. Older versions need an extra tool to run TypeScript, so the labs won't run on them.

   </details>

## Before moving on
<!-- bite: 6e22125a-4bad-4bbf-89ae-64bc7c420ea3 -->

You're done when the Vite page opens from `npm run dev`, `node --test` passed the setup test, and VS Code shows types in `src/main.ts`.

**Next:** [[game-development/libraries/canvas-threejs/02-your-first-frame|Your First Frame]]. Everything is installed; next we put a canvas on the page and draw the sky and Ada.

## About this lesson
<!-- bite: 4fe26dd2-5750-420d-9bbc-0432fb107417 -->

- **Not run yet:** written from memory and not run on each system, so installer screens and version numbers may differ a little. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. In [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-19. Step 2 moved here from Your First Frame. The set-up picture comes from `scripts/diagrams/gamedev_setup.py`.
