---
id: a111d655-1791-4d51-8284-24ff9edfbe22
---

# Installing and Setting Up JavaScript

**Node is the JavaScript runtime that runs your files from a terminal, so installing Node and checking it runs one file is the whole setup this course needs.**

## Before you start
<!-- bite: 51fab9dd-80a0-4ec6-a0f2-786d160ecca3 -->

You should be able to open a terminal and change directory with `cd`, as in [[languages/13-javascript/00-introduction|00 — Introduction to JavaScript]]. You need permission to install software on your machine, or a machine where Node is already installed.

After this lesson you will be able to:

1. Say what is installed and why: Node for running JavaScript, and npm, which arrives with it, for packages you may add later.
2. Check your Node version and record it, instead of assuming one.
3. Run your first `.mjs` file and confirm its exact output.

## What a working Node setup is
<!-- bite: 52343041-94dd-4058-97af-28ee14f20253 -->

What happens between typing `node hello.mjs` and seeing text on the screen, and which piece would you reinstall if it failed?

A working setup has three pieces: Node itself, which reads a file and runs it; npm, the package runner that ships beside Node and is only needed when a lesson names a package; and an editor for writing the files. This course needs no other download. Every lesson file is a plain `.mjs` file run with `node`, so the setup is finished when that one command works and you have recorded which version answered.

## Think of it like this
<!-- bite: 57e79dd8-004f-42cc-9244-3825d9eafb07 -->

Think of setting up a kitchen stall. You need the stove lit (Node, the thing that runs the cooking), a rider who can fetch ingredients from the market (npm, only called when a recipe needs something special), and a chopping board (your editor). Most days you cook with what is already on the stall; the rider waits outside.

**Where the picture stops working.** A stall works the same at every market. Node versions differ in edge behaviour — when these lessons measured something version-shaped, they said so — so your recorded version is part of your setup, not a detail to skip.

## Where we stopped
<!-- bite: 22bae011-9c49-471e-ad5d-0054c38c263c -->

[[languages/13-javascript/00-introduction|Lesson 00]] left you a `js-lab` folder plan and a preview file. This lesson creates the real folder used by every later lesson:

```text
js-lab/
├── hello.mjs      ← the first ran file: one console line, checked below
└── preview.mjs    ← lesson 00's three-line preview, carried over
```

Later lessons add one file each, named by lesson, so the folder at lesson 23 is the whole course runnable.

## Terms used in this lesson
<!-- bite: c1263ad5-e875-484b-9c29-4adb1a0a809d -->

1. **Node**: This is the runtime that executes JavaScript files from a terminal. The course runs every example with it.
2. **npm**: This is Node's package manager. It installs packages into a project folder when a lesson asks for one. No lesson in this course needs a package installed from the network except where it says so and shows the run.
3. **Module**: This is the modern way to split JavaScript between files with `import` and `export`. [[languages/13-javascript/15-modules-esm-and-cjs|Lesson 15]] teaches both module systems; this lesson only needs the `.mjs` extension that selects the modern one.
4. **Working directory**: This is the folder your terminal is currently in. `node hello.mjs` looks for the file there, so the folder in the command is part of the command.

## Step 1: install Node
<!-- bite: fa39c51d-5a58-4841-81d2-70ed283aaee8 -->

Install Node from its official download for your operating system, or with your system's package manager. On Windows use the installer from nodejs.org; on macOS use the same installer or a package manager such as Homebrew (`brew install node`); on Linux use your distribution's Node package or the official binary tarball. Take the current LTS line unless a project you join pins another: this course pins no version, and lesson behaviour that depends on one is flagged where it was measured.

npm arrives bundled with Node. You do not install it separately, and you do not need to run `npm init` for any file in this course: a single `.mjs` file runs without a project file.

**Done when** the `node` command answers in a new terminal window opened after installing.

## Step 2: check and record the version
<!-- bite: ea2fa974-c2e7-4c81-be58-b11fd4ac7113 -->

```bash
node --version
```

On the authoring machine this printed `v26.13.1` while the course was written. Yours will print your installed version. Write that exact line in your lab folder, in a file called `VERSION.txt`, with today's date. That file is your record; when a lesson says an output was measured, it means measured on the recorded version, and a difference on yours is a finding to note, not a failure to hide.

**Done when** `VERSION.txt` holds your `node --version` output and you can say it back without looking.

## Worked example 1 (Step 3): run your first file
<!-- bite: 8b8f48ab-906d-41c1-a4d0-bb28924520eb -->

In `js-lab`, create `hello.mjs`:

```js
console.log("hello from node");
```

Run it from inside `js-lab`:

```bash
node hello.mjs
```

```text
hello from node
```

If Node answers `command not found`, the install did not reach your terminal's path: reopen the terminal, and if it still fails, reinstall and check there as your installer directs. If it answers that `hello.mjs` cannot be found, you are in the wrong folder: `cd` into `js-lab` and run it again. The file name in the command is a path relative to where you stand.

**Done when** `node hello.mjs` prints exactly `hello from node` and `VERSION.txt` sits beside it.

## Seeing your first run
<!-- bite: 06855283-c2dc-4af3-a2b6-e36832eec9ba -->

![One file named hello.mjs run with node prints hello from node, and the version check beside it records which Node answered](images/js-hello-node.svg)

## Step 4: the editor, briefly
<!-- bite: 65916859-733c-4039-ab4e-86d76903bfd9 -->

Use any editor you already know. If you have none, install a current editor (Visual Studio Code is the common choice) and open the `js-lab` folder in it. Nothing in this course needs an extension to run a file; syntax highlighting is enough. Run everything from the terminal, so the editor, the terminal and the recorded version always agree about which file ran.

**Done when** you can create a file in the editor, save it in `js-lab`, and run it in the terminal without leaving the folder.

## The JavaScript in this lesson
<!-- bite: 917da3d7-2e49-4099-9933-85df25130937 -->

1. **`console.log("hello from node")`**: This writes one line to the terminal. It is the output tool every lesson uses, and its formatting of objects and arrays is part of what several lessons measure.
2. **The `.mjs` extension**: This tells Node to treat the file as an ES module, the modern `import` system, with no project file needed. [[languages/13-javascript/15-modules-esm-and-cjs|Lesson 15]] contrasts it with CommonJS `.cjs` files.
3. **`node hello.mjs`**: This is the whole run command for every single-file lesson in the course. Multi-file lessons say so and name every file.

## Common pitfalls and traps
<!-- bite: b1496064-b069-487b-b6f7-12963d378b52 -->

1. **Running before recording.** An output you cannot tie to a version cannot be checked later. `node --version` first, every machine, every course.
2. **Wrong folder, right file.** `node hello.mjs` searches where you stand. Most "file not found" errors in lesson 01 are the working directory, not the file.
3. **Installing packages by habit.** No lesson here runs `npm install` for decoration. A package appears only where its run is shown, so nothing needs the network to check the course.
4. **Pinning somebody else's version.** Do not copy a version number from a tutorial. Record yours, run the lessons, and let differences surface where they are flagged.

## Check your understanding
<!-- bite: 21964b68-dd08-461e-a02f-a84ac40cadf7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="44085f90" -->
   What is installed in this lesson, and why?

   - [x] Node, to run JavaScript files; npm arrives with it for later packages
   - [ ] A browser, to open web pages
   - [ ] TypeScript, needed before any file can run
   - [ ] A database server for the lab files

   <details><summary>Answer</summary>

   Node runs the files. npm ships beside it and is used only when a lesson names and runs a package.

   </details>

2. <!-- q: exact id="3234b97f" answer="hello from node" -->
   `hello.mjs` containing one `console.log` line is run with `node hello.mjs` from its own folder. What does it print?

   <details><summary>Answer</summary>

   `hello from node`. That exact line is the check that the install, the folder and the file all agree.

   </details>

3. <!-- q: mcq id="85de2be8" -->
   `node hello.mjs` answers that the file cannot be found, but the file exists in `js-lab`. What is the likeliest cause?

   - [ ] Node is the wrong version
   - [x] The terminal is standing in a different folder than `js-lab`
   - [ ] The `.mjs` extension needs a project file first
   - [ ] `console.log` is unavailable outside a browser

   <details><summary>Answer</summary>

   The working directory. `node hello.mjs` resolves the name where the terminal stands, so change into the folder and run it again.

   </details>

4. <!-- q: gap id="7ab10e42" answers="version" -->
   Before trusting any measured output, record your Node ___ with `node --version`.

   <details><summary>Answer</summary>

   Version. The course pins no version; your recorded one is what ties your runs to the measured outputs.

   </details>

5. <!-- q: mcq id="a6d17c63" -->
   Why does every lesson file use the `.mjs` extension?

   - [ ] It compiles faster than `.js`
   - [x] It selects ES modules in Node with no project file needed
   - [ ] It is required by browsers for all scripts
   - [ ] It hides the file from `node` until imported

   <details><summary>Answer</summary>

   It selects the modern module system, `import` and `export`, for that file. [[languages/13-javascript/15-modules-esm-and-cjs|Lesson 15]] contrasts it with `.cjs`.

   </details>

6. <!-- q: open id="a0a8bcd0" -->
   Your `node --version` differs from the version recorded while the course was written. What do you do?

   <details><summary>Answer</summary>

   Record yours in `VERSION.txt`, run the lessons, and note any output that differs where a lesson flags a version-shaped observation. A differing version is expected; pretending otherwise is the trap.

   </details>

## Check your understanding: worked problems
<!-- bite: 7a7d5b6b-ed78-43fb-9bf0-80eef5966ecf -->

Work each one before you open the answer.

1. <!-- q: exact id="12f19b6e" answer="1" -->
   You stand in `js-lab` and run `node hello.mjs`. Node prints one line and exits. How many files in that folder did the command need to exist, counting `hello.mjs` itself and any project files?

   <details><summary>Answer</summary>

   One file needed, zero project files. A single `.mjs` file runs with no `package.json`.

   </details>

2. <!-- q: mcq id="ff294c1c" -->
   Predict: a terminal in the wrong folder runs `node hello.mjs` where `hello.mjs` exists only in `js-lab`.

   - [ ] It finds the file anywhere on disk
   - [x] It cannot find `hello.mjs` there
   - [ ] It runs the newest `.mjs` file instead

   <details><summary>Answer</summary>

   It cannot find it. The name resolves against the working directory, which is why the command includes where you stand.

   </details>

3. <!-- q: exact id="52ae7ddb" answer="1" -->
   `VERSION.txt` should contain the output of one command. How many lines does `node --version` print?

   <details><summary>Answer</summary>

   One line: the version, such as the `v26.13.1` recorded on the authoring machine while writing.

   </details>

4. <!-- q: open id="95f4cd46" -->
   Why is no `npm init` needed before running `hello.mjs`?

   <details><summary>Answer</summary>

   The `.mjs` extension selects ES modules for that file by itself. A project file mainly matters for packages and for `.js` files, neither of which this course's single files need.

   </details>

## Practice — independent task
<!-- bite: 26395c9b-09a9-41f0-8e72-7d99c0455ace -->

Create `practice.mjs` in `js-lab` that prints your name and, on the next line, the result of `typeof 42`. Predict both lines before running.

**Done when** the file prints your name then `number`, and `VERSION.txt` beside it holds your recorded version.

## Tradeoffs, limits and extensions
<!-- bite: f9ba9d37-c85e-4d68-9dc8-bfbf2072960b -->

A single environment, recorded once, keeps every lesson reproducible. The cost is that a second machine, a container, or a browser can differ in edge behaviour; lessons flag the observations where that happened during writing, notably in [[languages/13-javascript/16-the-event-loop|lesson 16]] and [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]], rather than smoothing them into a false universal rule.

## Before moving on
<!-- bite: b70fdb16-e677-4f0f-a176-98ecd105e7b6 -->

**Done when** `node hello.mjs` prints `hello from node`, your version is recorded in `VERSION.txt`, and you can run a new file from the `js-lab` folder without hunting for it.

**Next:** [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]]. With Node running, the first question is what kind of thing each value is.

## Related
<!-- bite: 6d33e969-0f94-4c1f-a6dc-cbedcef410fe -->

- [[languages/13-javascript/00-introduction|Previous: Introduction to JavaScript]]
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|Installing and Setting Up Express]] — the same Node install, taken on to a server project

## About this lesson
<!-- bite: 1b105878-d58e-49ed-a6ac-a7036db39c0f -->

- **Level:** Beginner. Part of [[languages/13-javascript/index|JavaScript]]: installing Node, recording the version instead of pinning one, and running the first file.
- The commands and outputs here were run on the authoring machine while writing, where `node --version` printed `v26.13.1`. Record yours in `VERSION.txt` and run every lesson against that record.
