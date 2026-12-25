---
id: f56b96e6-5d2b-40c0-a6fa-43bd655fc7e6
---

# Installing and Setting Up Express

**Express is a small web framework for Node.js.**

## Before you start
<!-- bite: 89bc5998-0e42-46dd-87fd-117c8e48b581 -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You don't need to know TypeScript yet; each lesson explains the TypeScript it uses. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

After this lesson you will be able to:

1. Install Node.js and check that it runs TypeScript files directly.
2. Make the `mama-put-api` project with Express, TypeScript and the right settings.
3. Install Docker and get the PostgreSQL image the app will need from Data with PostgreSQL 1.
4. Prove each piece works with a short check.

## What Express is
<!-- bite: c77cf17c-e223-4cc6-ad23-a4168b6cf0d4 -->

Every lesson in this subject adds to one app, the Mama Put API. But before we cook, we need a kitchen. So what do we install, and how do we know it all works before we write a single route? **Express gives you a router and a chain of middleware, and nothing else.** You say "when someone asks for this address, run this function", and Express does the rest. Everything else (how the code is organised, how input is checked, how the pieces are wired together) you choose and build yourself. That's freedom when you know what you're building, and a mess when you don't. This subject shows you how to build it well.

Express is the most used backend framework in JavaScript. Many companies run it, and many newer frameworks copy its shape, so what you learn here carries over.

It runs on **Node.js**, the program that runs JavaScript outside a browser. So Node is the first thing we install.

## Seeing the set-up
<!-- bite: db8b580d-9d7d-408a-8ac8-67465e9268c9 -->

Here's everything we'll install and check, in order. The blue boxes are the checks: if each one passes, you're ready for Your First Express App.

![Setting up for Express: Node 24 LTS, VS Code and curl, the mama-put-api folder with Express and TypeScript, package.json scripts and tsconfig.json, a check, then Docker and the PostgreSQL 17 image with a check of their own](../../../images/ex-setup.svg)

## Terms used in this lesson
<!-- bite: 018afb42-ca4d-41b1-9730-7fb87023165b -->

1. **Node.js**: Node.js is the program that runs JavaScript (and, since version 23.6, TypeScript) on your computer instead of in a browser. Your backend is a Node program.
2. **npm**: npm is the **Node package manager**. It comes with Node. It downloads libraries ("packages") such as Express into your project and records them in `package.json`.
3. **TypeScript**: TypeScript is JavaScript with **types**, labels that say what kind of value each thing holds, so your editor catches mistakes before the code runs.
4. **LTS**: LTS stands for **long-term support**. An LTS version of Node gets fixes for about three years, so it's the safe one to build on.
5. **Docker**: Docker runs programs in **containers**, small sealed boxes with everything the program needs. We use it to run PostgreSQL without installing it on your laptop.
6. **Image**: An image is the packed-up program a container starts from, like `postgres:17`. You download it once and start as many containers from it as you like.

## Step 1: install Node.js
<!-- bite: 54fb19bb-b9d3-4e16-b5c1-7b55a0ef1019 -->

Install **Node.js 24 LTS** or newer. Any version from 23.6 works, because that's when Node started running `.ts` files directly, with no build step.

- **Windows:** `winget install OpenJS.NodeJS.LTS` in PowerShell, or the LTS installer from nodejs.org.
- **macOS:** `brew install node@24`, or the LTS installer from nodejs.org.
- **Linux:** your distribution's package may be old, so use a version manager. With **fnm**: `curl -fsSL https://fnm.vercel.app/install | bash`, open a new terminal, then `fnm install 24`.

A version manager (fnm, nvm, or nvm-windows) is worth it on every system: it lets you switch Node versions per project.

Check it, in a **new** terminal:

```bash
node --version   # v24.x.x (anything from v23.6.0 works)
npm --version    # 10 or newer
```

**Done when** both commands print a version, and Node's is 23.6 or later.

## Step 2: an editor and curl
<!-- bite: cba169dd-b1da-4d60-9432-b0fa23a66baa -->

Use **VS Code** (code.visualstudio.com). It understands TypeScript out of the box, so there's nothing extra to install for these lessons. Open your projects with **File → Open Folder**, and open a terminal inside it with **Terminal → New Terminal**.

To send requests to your app you'll use **curl**, a command-line program that sends one request and prints the answer.

- **macOS and Linux:** it's already there. Check with `curl --version`.
- **Windows 10 and 11:** it's there too, as `curl.exe`. In PowerShell, type `curl.exe`, not `curl`, because in older PowerShell `curl` is another command with different options.

**Done when** `curl --version` (or `curl.exe --version`) prints a version.

## Step 3: make the project
<!-- bite: fec9bda5-12a8-4410-b352-309a4b8c22b8 -->

Now the project folder. Every lesson after this one works inside it.

```bash
mkdir mama-put-api
cd mama-put-api
npm init -y
npm install express
npm install --save-dev @types/express @types/node typescript
```

`express` is the library. The `@types/...` packages only teach your editor what Express and Node look like, so it can catch mistakes. `typescript` gives us the `tsc` command for checking types. `--save-dev` marks them as tools for development, not part of the running app.

Express 5 is what `npm install express` gives you today. Check with `npm ls express`: it should say `express@5.x`.

**Done when** `npm ls express` shows version 5 and there's a `node_modules/` folder.

## Step 4: the package.json settings
<!-- bite: 70f6ad1e-3a96-4189-b880-5b813922a4e6 -->

Open `package.json` and add two things: `"type": "module"`, so we can use `import`, and two scripts:

```json
{
  "name": "mama-put-api",
  "type": "module",
  "scripts": {
    "dev": "node --watch src/server.ts",
    "check": "tsc --noEmit"
  }
}
```

(Keep the `dependencies` and `devDependencies` that `npm install` added; only add these lines.)

`node --watch` restarts the app every time you save a file. `npm run check` asks TypeScript to look for type mistakes without producing any files.

## Step 5: the TypeScript settings
<!-- bite: f49900f5-6903-4ac4-9544-5411ce6445c6 -->

Last, a small `tsconfig.json` in the project folder, so TypeScript understands how Node is running our code:

```json
{
  "compilerOptions": {
    "target": "es2023",
    "module": "nodenext",
    "strict": true,
    "noEmit": true,
    "allowImportingTsExtensions": true,
    "verbatimModuleSyntax": true,
    "erasableSyntaxOnly": true
  },
  "include": ["src"]
}
```

You don't need to understand every line yet. The last three are there because Node runs TypeScript by simply **removing** the types. So we must write imports with the `.ts` ending, mark type-only imports with `import type`, and avoid the few TypeScript features (like `enum`) that can't be removed that simply.

Then add a `.gitignore` file with one line, `node_modules/`, so the installed packages never go into git.

**Done when** `package.json` has `"type": "module"` and both scripts, and `tsconfig.json` and `.gitignore` exist.

## Step 6: check that it all runs
<!-- bite: dad8fa8e-12dc-405f-81b9-e6735252ecee -->

Make a folder `src/` and a throwaway file `src/check.ts`:

```ts
import express from "express";

const dish: string = "Jollof rice";
console.log(`Node ${process.version} runs TypeScript, and Express is ready (${typeof express}). ${dish}!`);
```

Run it, then ask TypeScript to check it:

```bash
node src/check.ts
# Node v24.x.x runs TypeScript, and Express is ready (function). Jollof rice!

npm run check
# (no output means no type mistakes)
```

Before you run the second one, change `"Jollof rice"` to `42` and predict what `npm run check` says. (It complains that a number can't go in a `string`. Node itself would still run it, because Node only removes types; checking them is TypeScript's job.) Put the text back.

Then delete `src/check.ts`. Your First Express App writes the real `src/server.ts`.

**Done when** `node src/check.ts` prints that line and `npm run check` is quiet.

## Step 7: Docker and PostgreSQL
<!-- bite: 65b72431-a4fe-4cd0-a379-5d61746f7787 -->

Mama Put stores its menu and orders in **PostgreSQL** from [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], and later uses Redis too. Rather than install each one, we run them in Docker containers. Install it now, so the big downloads are done before you need them.

- **Windows and macOS:** install **Docker Desktop** from docker.com and start it. On Windows it asks to turn on WSL 2; say yes.
- **Linux:** install **Docker Engine** from your distribution's instructions on docs.docker.com, then add yourself to the `docker` group (`sudo usermod -aG docker $USER`) and log out and in again. **Podman** works too: write `podman` wherever the lessons say `docker`.

Check Docker, then fetch the PostgreSQL image and ask it its version:

```bash
docker run --rm hello-world
# Hello from Docker! ...

docker pull postgres:17
docker run --rm postgres:17 psql --version
# psql (PostgreSQL) 17.x
```

`--rm` deletes each container as soon as it stops, so nothing is left running. Data with PostgreSQL 1 starts the real database container, called `mama-put-db`.

**Done when** `hello-world` prints its greeting and `psql --version` prints a 17.x version.

## Your project so far
<!-- bite: 2292203e-ca10-4def-8489-4608d9e6733e -->

```text
mama-put-api/
├── node_modules/        ← packages npm installed (never edit, never commit)
├── package.json         ← "type": "module", the dev and check scripts, dependencies
├── package-lock.json    ← the exact package versions installed (commit it)
├── tsconfig.json        ← how TypeScript checks the code
├── .gitignore           ← node_modules/
└── src/                 ← empty for now; Your First Express App writes server.ts here
```

Plus, on your computer: Node 24, VS Code, curl, Docker and the `postgres:17` image.

## Common pitfalls
<!-- bite: 47d5615d-a68f-442b-968d-0e4e98460cdd -->

1. **An old Node.** Before 23.6, `node src/check.ts` fails with "Unknown file extension .ts". Check `node --version` in a *new* terminal after installing.
2. **Forgetting `"type": "module"`.** Node then refuses `import express from "express"`.
3. **`curl` in Windows PowerShell.** It may run a different command. Type `curl.exe`.
4. **Docker installed but not running.** "Cannot connect to the Docker daemon" means Docker Desktop isn't started (Windows, macOS) or the service is stopped (Linux: `sudo systemctl start docker`).
5. **`permission denied` on Linux.** You're not in the `docker` group yet, or you haven't logged out and in since adding yourself.

## Check your understanding
<!-- bite: a23900bb-132c-44b1-a98d-b60d4c642435 -->

1. <!-- q: mcq id="0bd4c566" -->
   Why does this subject need Node.js 23.6 or later?

   - [x] From 23.6, Node runs `.ts` files directly by removing the types, so there's no build step
   - [ ] Express 5 refuses to install on older Node
   - [ ] Older Node versions can't use npm
   - [ ] Only 23.6 and later can listen on a port

   <details><summary>Answer</summary>

   Node 23.6 turned on type stripping by default: it deletes the type labels and runs what's left as JavaScript. That's why `node src/server.ts` works with no compile step.

   </details>

2. <!-- q: mcq id="f1e2463b" -->
   `src/check.ts` says `const dish: string = 42;`. What happens when you run `node src/check.ts`, and then `npm run check`?

   - [x] Node runs it; `npm run check` reports a type error
   - [ ] Node refuses to run it; `npm run check` passes
   - [ ] Both report the error
   - [ ] Neither notices anything

   <details><summary>Answer</summary>

   Node only removes types, it never checks them, so the file runs. TypeScript's `tsc` (run by `npm run check`) is what checks types, and a number can't go in a `string`.

   </details>

3. <!-- q: gap id="1f5ef1f4" answers="module" -->
   For `import express from "express"` to work, `package.json` needs `"type": "___"`.

   <details><summary>Answer</summary>

   `"type": "module"` tells Node to use the modern `import` style instead of the older `require(...)`.

   </details>

4. <!-- q: open id="8301b87a" -->
   Why do these lessons run PostgreSQL in a Docker container instead of installing it on your laptop?

   <details><summary>Answer</summary>

   A container is the same on every computer, starts and stops with one command, and leaves nothing behind when it's removed. The same image runs on your laptop and, from Production Config and Docker 2, on the server, so "it works on my machine" problems don't creep in.

   </details>

## Before moving on
<!-- bite: e532a11d-ca42-47cc-ad6f-0f0f8050562d -->

You're done when `node src/check.ts` printed its line, `npm run check` was quiet, and `docker run --rm postgres:17 psql --version` printed a version.

**Next:** [[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|Your First Express App]]. The kitchen is ready; next we light the fire: a server that answers its first request, and what happens inside Express when it does.

## Related
<!-- bite: 83431056-591d-49f5-8a18-a1140070c153 -->

- [[backend/frameworks/node/index|Node.js]]: the runtime Express sits on
- [[backend/01-foundations/02-http-servers/index|HTTP Servers]]: what's underneath every framework

## About this lesson
<!-- bite: 6bd11f29-2975-44bd-b4b4-d81b43a8e7f3 -->

- **Not run yet:** written from the install steps of Node 24, Express 5, Docker Desktop and Docker Engine, and not run on a fresh machine, so menu names and printed versions may differ a little.
- **Level:** beginner. Part of [[backend/frameworks/express/index|Express]]: installing and setting up, before the project is built from Your First Express App.
- **Written:** 2026-12-09. The project setup (package.json, tsconfig.json) moved here from Your First Express App.
