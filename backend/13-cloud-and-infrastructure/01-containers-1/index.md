---
id: 3b6a9532-6109-413c-86de-8f42e8821742
---

# Containers 1: An Image for Mama Put

**A container image is your server packed with everything it needs to run, so it runs the same on any machine; how you write the Dockerfile decides whether that image is 1.1 GB with your secrets inside or a fraction of that with nothing but what runs.**

## What a container image is
<!-- bite: 4bcbf771-af47-4fb9-838b-706ca825988f -->

On your laptop, Mama Put's API runs because Node 24, the `pg` package and the right files happen to be there. On a server they may not be. A **container image** packs the program with its runtime, its dependencies and its files into one thing that runs the same everywhere. A **container** is one running copy of an image.

An image is built from a **Dockerfile**, a list of steps. Each step makes a **layer**, and the builder reuses a layer from its cache if that step and everything before it are unchanged. So the order of the steps decides how fast every rebuild is, and what you copy in decides what ships.

This lesson builds Mama Put's image two ways, the first way most people write it and a **multi-stage** build, and measures size, what's inside, and rebuild time.

## Before you start
<!-- bite: 47ae32e5-51c1-4947-acb8-624b63d4d502 -->

You should have finished [[backend/12-microservices/index|section 12, Microservices]], and have podman or Docker installed. [[devops/03-docker/index|Docker]] in the DevOps subject covers the commands in depth.

After this lesson you will be able to:

1. Explain images, layers and the build cache.
2. Write a multi-stage Dockerfile that ships only what runs.
3. Keep secrets and junk out of an image with `.dockerignore`.
4. Order Dockerfile steps so a code change rebuilds in seconds.

## Where we stopped
<!-- bite: e2af373e-f250-40b3-837c-08aca0a53a3b -->

Mama Put is several services that so far run only as Node processes on a laptop. Today we add an `app/` folder holding the API (`server.ts`, its `package.json` and lockfile, a `tsconfig.json`), two Dockerfiles and a `.dockerignore`. The lab builds both images with podman.

## Think of it like this
<!-- bite: 85698272-c22c-4e43-99d9-858b41e4642f -->

Mama Put is opening a second kitchen across town. She could send the new cook a note saying "you'll need a pot, some oil, the rice we use". Half of it would be wrong.

Instead she packs a box: the pot, the oil, the exact rice, the recipe. Whoever opens the box can cook the same jollof. That's the image.

The first time, she throws in the whole storeroom: spare pots, the broom, the till with the day's money in it. The box needs four people to carry. The second time, she packs only what cooking jollof needs, and leaves the till at home.

**Where the picture stops working.** A box gets packed once. An image is rebuilt every time the code changes, so how quickly the packing goes matters as much as what goes in.

## Terms used in this lesson
<!-- bite: 6777df79-21c0-4e48-be26-91b3fa331d78 -->

1. **Image**: This is a packed, read-only copy of a program with everything it needs to run.
2. **Container**: This is one running copy of an image, with its own processes and file system.
3. **Layer**: This is the change one Dockerfile step makes to the files. An image is a stack of layers.
4. **Build cache**: This is the builder keeping layers it has made, and reusing one when its step and everything before it are unchanged.
5. **Multi-stage build**: This is a Dockerfile with several `FROM` stages, where the last stage copies only what it needs from earlier ones.
6. **Build context**: This is the folder sent to the builder, which `COPY` copies from. `.dockerignore` leaves files out of it.

## Step 1: the first Dockerfile
<!-- bite: 8e37989a-e601-4d10-a82c-96b9cdaaf049 -->

Create `app/Dockerfile.naive`:

```dockerfile
# The first Dockerfile most people write. It works, and it's about 1.1 GB.
FROM docker.io/library/node:24
WORKDIR /app
COPY . .
RUN npm install
CMD ["npm", "start"]
```

**Done when** `app/Dockerfile.naive` exists.

## Step 2: a multi-stage Dockerfile
<!-- bite: c7da16d0-fa7f-41d1-9850-f603be04dd7a -->

Create `app/Dockerfile`:

```dockerfile
# Stage 1: everything needed to check the code, including TypeScript and the type definitions.
FROM docker.io/library/node:24-alpine AS check
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY tsconfig.json server.ts ./
RUN npx tsc

# Stage 2: only what's needed to run it. The dependencies are copied before the code, so a code change
# reuses the cached `npm ci` layer instead of installing everything again.
FROM docker.io/library/node:24-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY --from=check /app/server.ts ./
USER node
EXPOSE 3000
CMD ["node", "server.ts"]
```

1. **The `check` stage** installs everything, including TypeScript, and type-checks the code. If that fails, the build fails, and nothing ships.
2. **The final stage** starts again from a small base and installs only production dependencies. Nothing from the `check` stage comes along except the file it copies.
3. **`package.json` and the lockfile are copied before the code**, so `npm ci` is a layer that only changes when the dependencies do.
4. **`USER node`** runs the server as an ordinary user, not root.

**Done when** `app/Dockerfile` exists.

## Step 3: what not to send
<!-- bite: d440bdcf-330f-4379-9e55-fd757be569d2 -->

Create `app/.dockerignore`:

```text
node_modules
.env
*.test.ts
Dockerfile*
.git
```

**Done when** `app/.dockerignore` exists.

## Step 4: size
<!-- bite: 876f6797-a18c-4437-93b5-c8afd888fb42 -->

Build both from a copy of the app folder with a `.env` file in it, as a real working folder has. The naive build gets no `.dockerignore`. Compare their sizes.

<details><summary>What you should see</summary>

Naive: about 1.1 GB. Multi-stage: about 170 MB, more than 6 times smaller. The naive image is the full `node:24` base, a Debian with compilers and tools, plus TypeScript and the type definitions. The multi-stage one is the Alpine base plus `pg`. Every deploy pulls the image onto every server, so size is time on every deploy and every new server.

</details>

![Image sizes: the naive build is about 1.1 GB; the multi-stage build on Alpine is about 170 MB](../../images/bk-size.svg)

**Done when** the multi-stage image was under a quarter of the naive one.

## Step 5: what's inside
<!-- bite: 90d4a16f-e4db-4bc2-8d8e-af46446f6752 -->

List `/app` in both images.

<details><summary>What you should see</summary>

The naive image has `.env`, with the payment provider's secret key in it, plus the Dockerfiles and everything else in the folder. Anyone who can pull the image can read the key, and images get pushed to registries, cached on build machines and shared. The multi-stage image has `node_modules`, the two package files and `server.ts`, and its `node_modules` has no TypeScript. A secret that reached an image has leaked: rotate it, don't just rebuild.

</details>

**Done when** you've found `.env` in the naive image and not in the other.

## Step 6: rebuilding after a code change
<!-- bite: 2f235c7e-0c12-4038-adc7-bfed65c4241d -->

Build each once, change one line of `server.ts`, and build again.

<details><summary>What you should see</summary>

Naive: tens of seconds. `COPY . .` comes before `npm install`, so changing any file changes that layer and every layer after it, and `npm install` runs again from scratch. Multi-stage: a second or two. Its `npm ci` layers come before the code is copied, so they're reused from the cache, and only the last copy is redone.

</details>

![A one-line code change: in the naive Dockerfile it invalidates COPY . . and the npm install after it; in the multi-stage one the npm ci layers are reused and only the code is copied again](../../images/bk-cache.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py containers-1/typescript` builds the images with podman, runs the checks, and checks this page still shows the same code. It needs `node:24` (about 1.1 GB) and `node:24-alpine` pulled once.

**Done when** the multi-stage rebuild was faster.

## Step 7: your turn
<!-- bite: e47fd55c-bd88-40eb-b177-67542447d1cc -->

On your own, without the lab: Mama Put's image is now 170 MB. Find out what a `distroless` Node base image is, and what you'd gain and lose by using it for the final stage instead of Alpine.

<details><summary>What you should see</summary>

A distroless image (such as `gcr.io/distroless/nodejs24-debian12`) contains Node and the libraries it needs, and no shell, no package manager, no `ls`. Gain: a smaller image with far fewer packages that could have security holes, and nothing for an attacker to run if they get in. Lose: you can't `exec` into it to look around, and steps like this lab's `ls` and `id` checks don't work, so debugging needs other tools (a debug variant of the image, or ephemeral debug containers in Kubernetes). Alpine is a good default; distroless suits teams that have their debugging sorted.

</details>

**Done when** you have one gain and one loss.

## Check your understanding
<!-- bite: 9e396ded-83f4-480d-b983-9da555e731d9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="eab05218" -->
   A Dockerfile has `COPY . .` and then `RUN npm install`. You change one line in `server.ts`. What does the next build redo?

   - [ ] nothing: the code isn't a dependency
   - [x] the copy and the install, because the copy's layer changed and every layer after it is rebuilt
   - [ ] only the copy
   - [ ] the base image

   <details><summary>Answer</summary>

   A layer is reused only if its step and everything before it are unchanged. Copying the package files first, installing, then copying the code keeps the install cached.

   </details>

2. <!-- q: mcq id="c33ac6e5" -->
   A developer's `.env` with live keys was in the folder when the image was built without a `.dockerignore`. What should happen?

   - [ ] rebuild the image with a `.dockerignore`
   - [x] treat the keys as leaked: rotate them, then rebuild with a `.dockerignore`, and remove the old image from the registry
   - [ ] delete the file from the folder
   - [ ] nothing, since the image is private

   <details><summary>Answer</summary>

   Anyone or anything that pulled the image has the keys. Rebuilding stops new copies; only rotating makes the old keys useless.

   </details>

3. <!-- q: exact id="b75753c9" answer="0" -->
   A multi-stage Dockerfile's first stage installs TypeScript, about 25 MB. The final stage starts from a fresh base and copies only `server.ts` from the first. How many MB of TypeScript are in the final image?

   <details><summary>Answer</summary>

   0. Only the last stage is the image, and it contains only what it installed itself or copied in. Earlier stages exist during the build and are then thrown away.

   </details>

4. <!-- q: mcq id="6d9458f7" -->
   Why run the server as `USER node` instead of root?

   - [ ] it's faster
   - [x] if someone breaks into the server, they have an ordinary user's powers inside the container, not root's
   - [ ] Node refuses to run as root
   - [ ] to save memory

   <details><summary>Answer</summary>

   A container's root is close to the host's root in many setups. Running as an ordinary user limits what a break-in can do.

   </details>

5. <!-- q: open id="a0927470" -->
   Mama Put's deploys take 6 minutes, most of it pulling the image onto 4 servers. The image is 1.2 GB. Explain three changes to the Dockerfile that would cut that, and why each helps.

   <details><summary>Answer</summary>

   Use a small base for the final stage, such as `node:24-alpine` instead of `node:24`, which removes most of a gigabyte of operating system and compilers. Use a multi-stage build so build-only tools (TypeScript, test libraries, compilers for native modules) stay in an earlier stage, and install with `npm ci --omit=dev`. Add a `.dockerignore` so local `node_modules`, logs, `.git` and test data don't get copied in. Ordering the steps so dependencies are installed before the code is copied doesn't shrink the image, but makes layers shared between deploys, so servers often already have every layer but the last, small one, and pull only that.

   </details>

## Before moving on
<!-- bite: 8139ae5b-0aa6-44a7-ac22-d4d778cee54d -->

The image is small and clean. Running it well is the next part: settings from the environment, not baked in; a shutdown that drains as in section 11, which a common Dockerfile line silently breaks; and the database next to it. [[backend/13-cloud-and-infrastructure/02-containers-2/index|Containers 2]] runs Mama Put's container like production.

## Related
<!-- bite: 6cc33850-6ffc-4848-9e77-4e20b0352693 -->

- [[devops/03-docker/04-multi-stage-builds|Multi-Stage Builds]]: more on stages in the DevOps subject.
- [[backend/08-cross-cutting/03-configuration-and-secrets/index|Configuration and Secrets]]: keeping secrets out of code, and now out of images.
- [[backend/13-cloud-and-infrastructure/02-containers-2/index|Containers 2]]: running the image.

## About this lesson
<!-- bite: 4a0a471e-9207-40d5-9d0e-fbba090af77f -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on containers, backend section 13.
- **Checked (once run):** the lab builds both Dockerfiles with podman from copies of `app/` containing a `.env`, and asserts: the multi-stage image is under a quarter of the naive one's size; the naive image's `/app` has `.env` and the multi-stage one's is exactly `node_modules`, `package-lock.json`, `package.json` and `server.ts`, with no TypeScript in `node_modules`; after a one-line change, the multi-stage rebuild reuses its cached layers and is faster than the naive rebuild; the multi-stage image runs as a non-root user. "About 1.1 GB and 170 MB", "tens of seconds" and "a second or two" are worked out, not measured. Step 7 is the learner's own and isn't in the lab.
