---
id: 8a39337f-a129-4b4b-9f7f-9393ba9dfc85
---

# Installing and Setting Up TypeScript

**TypeScript is installed as a project dependency with npm, configured by one `tsconfig.json` file, and run through the local `tsc` compiler.**

## Before you start
<!-- bite: 38e92ea0-f635-4514-9960-707e9c7bd916 -->

You need the orientation in [[languages/14-typescript/00-introduction|00 — Introduction to TypeScript]] and JavaScript from [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules, ESM and CJS]]. Nothing here needs a framework, an account or a database.

After this lesson you will be able to:

- install Node.js and npm, and prove both run with version numbers
- create the `menu-card` project with TypeScript and `@types/node` as local development dependencies
- write a `tsconfig.json` with `strict` on, and say what `strict` switches on
- compile a first file with the local `tsc` and read the JavaScript it emits

## What installing TypeScript is
<!-- bite: def310e9-985e-4d84-b6b2-9fa42669908e -->

TypeScript is not a runtime you adopt; it is a compiler you install beside your code. `npm install --save-dev typescript` puts the compiler, all of it, inside the project's `node_modules`, and the project's own `tsc` binary is the one every later command should use. A globally installed `tsc` is the classic source of "works on my machine" drift.

Node.js is the other half of the setup, because the compiled JavaScript needs something to run it and npm needs somewhere to live. The editor finishes the picture: VS Code ships TypeScript support built in, and other editors take an extension, but the command line `tsc` is the authority this subject checks against.

## Think of it like this
<!-- bite: cd339079-ecab-440d-b421-605ddac38016 -->

Think of it as fitting a proofreading desk inside the bookshop you already work in. Node is the building the shop stands in; npm is the delivery bay that brings furniture in; the compiler is the desk itself, installed locally so every shop proofs with the same desk. You do not rebuild the shop. You add a station to it.

**Where the picture stops working.** A desk in a shop is shared by everyone. A local install is per project: two projects can pin two different compiler versions side by side, which is a feature until you forget which desk you are sitting at. The check is always the version printed by the project's own `tsc`.

## Where we stopped
<!-- bite: aaa5c5a8-9f7a-4bcc-be80-d025ff4dab56 -->

Nothing exists yet. By the end of this lesson `menu-card` holds `package.json`, a `tsconfig.json` with strict mode on, one source file, and a compiled output folder, and `npx tsc --version` run inside the project prints the project's own compiler version.

## Terms used in this lesson
<!-- bite: 7d134d31-c7a3-4e2c-8bc1-01753fc9ccf6 -->

1. **Node.js**: Node.js is the JavaScript runtime that runs the compiled output outside a browser. It also ships npm, the package manager used below.
2. **npm**: npm is Node's package manager. `npm install` reads `package.json`, downloads packages into `node_modules`, and records exact versions in `package-lock.json`.
3. **`typescript` package**: The `typescript` npm package is the compiler itself, exposed as the `tsc` command. Installed locally, it travels with the project instead of depending on whatever a machine happens to have.
4. `**@types/node**`: `@types/node` is the declaration package for Node's built-in modules, the type-level companion to the runtime. Without it the checker knows nothing about `node:test` or `node:fs`.
5. **`tsconfig.json`**: `tsconfig.json` is the project configuration file: compiler options, which files belong to the project, and how strict the checker is. `tsc` reads it automatically when you run it with no file arguments.
6. **Local versus global**: A local install lives in one project's `node_modules` and is pinned by its lockfile. A global install lives on the machine and silently serves every project with one version.

## Step 1: install Node.js and npm
<!-- bite: 1be71914-33d0-4410-a5cb-8db7d0549a37 -->

Install the current LTS release of Node.js from nodejs.org, or with your system package manager. LTS matters: it is the line that receives maintenance fixes, and it is what tutorials and CI images assume.

On every operating system the check afterwards is the same two commands:

```bash
node --version
npm --version
```

Both print a version and exit quietly. If either prints an error, the install did not land on your PATH yet; fix that before anything else, because every later command assumes both.

## Step 2: create the project and install the compiler locally
<!-- bite: d392df0e-74c4-40ee-8820-a0986b94a473 -->

Make the folder and install TypeScript as a development dependency, pinned by the lockfile:

```bash
mkdir menu-card
cd menu-card
npm init -y
npm install --save-dev typescript @types/node
```

`--save-dev` records both packages under `devDependencies` in `package.json`: needed to build and check, not shipped to whoever runs the output. Now prove which compiler this project uses:

```bash
npx tsc --version
```

`npx` resolves the project's own `node_modules/.bin/tsc` first. The printed version is the project's compiler version, and it is the number every later claim in this subject was checked against.

## Step 3: write tsconfig.json with strict mode on
<!-- bite: 188f5e72-72fa-47e2-bfdf-5344eaceef78 -->

Create `tsconfig.json` with the options this subject runs under. `strict` is the switch that turns on null checks, strict function parameters and the rest of the family; [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]] prices each flag.

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "skipLibCheck": true,
    "outDir": "dist"
  },
  "include": ["src", "tests"]
}
```

`target` picks the JavaScript dialect to emit, `module` picks the module syntax, and `outDir` says where emitted files land. `skipLibCheck` skips re-checking declaration files inside `node_modules`, which keeps everyday compiles fast; the trade is named again in [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]].

## Step 4: write one file and compile it
<!-- bite: fcd2e989-d1a7-4ffe-9715-732efecf5743 -->

Create `src/menu.ts` with the smallest honest program, and compile the project:

```ts
const dishName: string = "Jollof rice";
const priceNaira: number = 1500;
console.log(dishName, priceNaira);
```

```bash
npx tsc
```

`tsc` with no arguments reads `tsconfig.json`, checks every file under `include`, and writes `dist/menu.js` with the annotations erased:

```js
const dishName = "Jollof rice";
const priceNaira = 1500;
console.log(dishName, priceNaira);
```

Read the emitted file. That erasure is the whole runtime story of this subject, seen on day one: the checker had its say, and the program that runs is plain JavaScript, exactly as [[languages/13-javascript/15-modules-esm-and-cjs|the JavaScript course]] writes it.

## Step 5: the editor, and what it is for
<!-- bite: b041f9a7-8271-4e02-b4d4-ee4487730fcc -->

Open the project in your editor. In VS Code, TypeScript support is built in: hovering shows inferred types, and the Problems panel mirrors `tsc` errors as you type. That immediacy is for feedback while writing; it is not the authority, because the editor's bundled compiler version can differ from the project's pinned one.

The rule that keeps everyone honest: hover freely, but let `npx tsc` inside the project have the final word. [[languages/14-typescript/15-tooling-emit-and-testing|Lesson 15]] returns to versions.

## Worked example 1: which compiler answered
<!-- bite: 48c3cae6-7642-4376-9f59-09e290a89bc5 -->

**What we know.** You run `npx tsc --version` inside `menu-card`, and separately in an old project with no local install.

Trace it one step at a time. Inside `menu-card`, `npx` finds `node_modules/.bin/tsc` and prints the project's pinned version. In the old project, no local binary exists, so `npx` falls back to downloading or to a global install, and prints somebody else's version.

**Answer: the same command, two different compilers.** That is why this subject always runs `tsc` from inside the project and records the printed version.

## Worked example 2: reading a tsconfig, option by option
<!-- bite: 4a625776-b4b8-41d9-a339-8e2f925188c6 -->

**What we know.** The file from Step 3, with `strict: true` on line one of the options that matter.

Work through the options in order. `target` ES2022 chooses modern JavaScript output. `module` ESNext keeps import and export syntax untouched. `strict: true` switches on the family [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]] opens up, starting with null checks. `outDir` sends emitted files to `dist`. `include` limits the project to `src` and `tests`.

**Answer: five options, one sentence each, and `strict` is the one that changes what the checker refuses.**

## Worked example 3: a first refusal, before any run
<!-- bite: 745b1036-32d5-48e0-acfc-012424f230d0 -->

**What we know.** Step 4's file, with one line changed to `const priceNaira: number = "1500";`.

Predict before compiling: the annotation promises a number, the value is a string, so `tsc` refuses the file and prints an error naming that line, and no JavaScript is emitted for it. Run it and compare. That refusal, at the desk instead of at run time, is the entire reason the desk is installed.

## Seeing the picture
<!-- bite: 09081135-d6fa-4dd8-a958-8653d1a38e8e -->

Look at the three outcomes. Two declarations vanish, one annotation is erased from its variable, and the enum alone survives as runtime code.

![What tsc emits from one TypeScript file: an interface and a type alias vanish, a variable annotation is erased leaving plain JavaScript, and a numeric enum survives as a real runtime object.](images/ts-emit.svg)

## The TypeScript in this lesson
<!-- bite: 19f5f64c-a16b-4336-ab0b-0d8ba3c0e35d -->

1. `npm install --save-dev typescript` — the compiler becomes a project dependency, pinned by the lockfile, run through `npx tsc` from inside the project.
2. `"strict": true` — one switch that turns on the strict family, including null checks; [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]] opens the family flag by flag.
3. `"target": "ES2022"` — the JavaScript dialect `tsc` emits, chosen so modern syntax survives compilation untouched.
4. `"outDir": "dist"` — where emitted JavaScript lands, kept separate from sources so the two never blur.
5. `const dishName: string = "Jollof rice"` compiles to `const dishName = "Jollof rice"` — the annotation did its checking work and was erased.

## Common pitfalls and traps
<!-- bite: 8dfe9a64-add2-4ec1-96ac-0ab4b466d5dd -->

1. **Running a bare `tsc` and trusting it.** Outside the project, `tsc` may be another project's compiler, a global install, or not exist at all. Run `npx tsc` inside `menu-card` and record its version.
2. **Installing TypeScript globally only.** A machine-wide compiler drifts from the lockfile, and two projects silently check with different rules. Local install, every time.
3. **Forgetting `@types/node` and blaming the checker.** Without it, Node built-ins read as errors or `any`. The types package is part of the setup, not an optional extra.
4. **Treating editor squiggles as the verdict.** The editor's bundled TypeScript can be a different version from the project's. `npx tsc` in the project folder is the authority.
5. **Committing `node_modules` or `dist`.** Both are regenerated from `package.json` and `tsconfig.json`. They belong in `.gitignore`, and the lockfile is what gets committed.
6. **Editing `dist` output by hand.** The next compile overwrites it. Fix the `.ts` source, recompile, and read the regenerated JavaScript.

## Check your understanding
<!-- bite: 5c79546d-6817-4a72-9776-b0021c4b2b6e -->

Try each one before you open the answer.

1. <!-- q: mcq id="05e0bda1" -->
   Why is TypeScript installed with `npm install --save-dev typescript` inside the project?

   - [x] So the project's pinned compiler version travels with the lockfile and every machine checks identically
   - [ ] So the compiler runs in the browser for end users
   - [ ] So TypeScript becomes part of the shipped runtime
   - [ ] So npm can skip checking the project

   <details><summary>Answer</summary>

   A local install pins the version per project. A global install serves every project with one drifting version, which is the classic source of disagreement between machines.

   </details>

2. <!-- q: exact id="7f62c12b" answer="local" accept="project|project's own" -->
   Step 2 runs `npx tsc --version` inside `menu-card`. What does `npx` resolve first?

   <details><summary>Answer</summary>

   npx finds the project's own `node_modules/.bin/tsc` before any global. Answer: local.

   </details>

3. <!-- q: gap id="70da09a1" answers="family" -->
   The compiler option `"strict": true` switches on the strict ___ of checks, starting with null checks.

   <details><summary>Answer</summary>

   Family: strict is one switch for a set of related checks, with strict null checks among them.

   </details>

4. <!-- q: open id="6db76da4" -->
   Your editor shows no error, but `npx tsc` inside the project refuses a line. Which verdict do you trust, and why?

   <details><summary>Answer</summary>

   Model answer: Trust `npx tsc` inside the project. The editor may bundle a different TypeScript version; the project's pinned compiler, run with the project's tsconfig, is the authority this subject checks against.

   </details>

5. <!-- q: mcq id="26154c79" -->
   What does `tsc` with no file arguments do?

   - [x] Reads tsconfig.json, checks the included files, and emits JavaScript into outDir
   - [ ] Downloads the latest TypeScript and installs it globally
   - [ ] Runs the compiled program immediately
   - [ ] Prints the handbook

   <details><summary>Answer</summary>

   Bare `tsc` is project mode: configuration, checking and emitting in one run, which is the command every later lesson uses.

   </details>

6. <!-- q: open id="0079d3c2" -->
   `dist/menu.js` contains a bug. Where do you fix it?

   <details><summary>Answer</summary>

   Model answer: In `src/menu.ts`, then recompile. Hand edits to emitted JavaScript are overwritten by the next `tsc` run, and the source is the only place the checker can see.

   </details>

## Check your understanding: worked problems
<!-- bite: add4d452-e68c-4228-badd-6fddcc0981d8 -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="30d901b9" answer="devDependencies" -->
   `npm init -y` creates `package.json`. `npm install --save-dev typescript` adds the package under which key?

   <details><summary>Answer</summary>

   Development-only tools live under devDependencies, so they are installed for building but not shipped. Answer: devDependencies.

   </details>

2. <!-- q: mcq id="a5fc32e4" -->
   A project pins TypeScript 5.9.3 locally. A teammate has a global 5.4. Inside the project, `npx tsc --version` prints for the teammate:

   - [x] 5.9.3, the project's pinned version
   - [ ] 5.4, their global version
   - [ ] Nothing, because npx refuses
   - [ ] Both versions, one after the other

   <details><summary>Answer</summary>

   npx resolves the local binary first, so the lockfile version wins regardless of what is global.

   </details>

3. <!-- q: exact id="78831aea" answer="dist/menu.js" -->
   `tsconfig.json` sets `"outDir": "dist"`. Compiling `src/menu.ts` emits which file?

   <details><summary>Answer</summary>

   The source folder is replaced by the output folder and the extension becomes .js: dist/menu.js.

   </details>

4. <!-- q: mcq id="4bb16d7a" -->
   Step 4 emits `const dishName = "Jollof rice";` from an annotated source line. The annotation was:

   - [x] Checked, then erased
   - [ ] Kept as a comment in the output
   - [ ] Moved into a separate types file shipped to users
   - [ ] Ignored entirely, never checked

   <details><summary>Answer</summary>

   The checker verified the string matched the annotation, then erased it. Ignoring it entirely would mean no refusal ever happens, which example 3 disproved.

   </details>

## Practice — independent task
<!-- bite: 322f82d4-1a5f-40d1-8bb8-7ca768048160 -->

Now prove your own setup, rather than trusting this lesson's:

1. Run `node --version`, `npm --version` and `npx tsc --version` inside `menu-card`, and write the three printed versions in your notes.
2. Change `priceNaira` to the string `"1500"`, run `npx tsc`, and write down the first line of the error together with the file and line it names.
3. Restore the number, recompile, and read `dist/menu.js` line by line, marking the line where the annotation was erased.

**Done when** the three versions are recorded, you have seen one real refusal error from your own compiler, and `dist/menu.js` matches the emitted JavaScript shown here.

## Tradeoffs, limits and extensions
<!-- bite: 4ae66288-b905-4e0d-8c2b-ee8ad71cf1cb -->

Pinning the compiler locally costs a `node_modules` folder per project and an occasional deliberate upgrade. It buys the property this whole subject leans on: a claim like "this is refused" means the same thing on every machine, because the same checker with the same flags read it.

`skipLibCheck: true` is the same kind of trade in miniature: checking every declaration file inside every dependency is slow and mostly re-litigates other people's code, so the subject skips it and checks only its own files. [[languages/14-typescript/15-tooling-emit-and-testing|Lesson 15]] names the cases where that choice can hide a problem.

## Your project so far
<!-- bite: c772821f-b7b3-49e1-8fa9-c17416fee4ac -->

```text
menu-card/
├── package.json             ← scripts and pinned devDependencies (typescript)
├── package-lock.json        ← exact resolved versions, committed
├── tsconfig.json            ← strict on, target ES2022, outDir dist
├── src/
│   └── menu.ts              ← first annotated source file
└── dist/
    └── menu.js              ← emitted plain JavaScript, annotations erased
```

## Before moving on
<!-- bite: 367f6741-9873-4a57-a3e5-d3f48e789a62 -->

**Done when** `npx tsc --version` inside `menu-card` prints your project's compiler version, the project compiles clean, and you have read the erased annotation in `dist/menu.js` with your own eyes.

**Next:** [[languages/14-typescript/02-why-types-what-ts-adds|02 — Why Types: What TypeScript Adds]]. It puts the checker to work on the JavaScript you already know, and names what it deliberately does not check.

## Related
<!-- bite: 37d97b9e-c55e-4905-a2ab-1b2976263134 -->

- - [[languages/14-typescript/00-introduction|00 — Introduction to TypeScript]] — what the checker is, before installing it.
- - [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules, ESM and CJS]] — the module syntax the emitted JavaScript keeps.
- - [[languages/13-javascript/16-the-event-loop|16 — The Event Loop]] — the runtime driving the compiled output.

## About this lesson
<!-- bite: 9043a0ba-a8e8-460b-927e-0376c5f89483 -->

- **Level:** Beginner. **Covers:** installing Node and npm, the local compiler install, a strict tsconfig.json, a first compile and the emitted JavaScript, and the editor's proper place.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: install and emit probes: cases4/default2.ts compiled clean, emit probe /tmp/opencode/tsprobe/emit/a.ts emitted the interface-erased, enum-surviving JavaScript shown). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook installation and tsconfig pages, and the npm documentation for local installs.*
