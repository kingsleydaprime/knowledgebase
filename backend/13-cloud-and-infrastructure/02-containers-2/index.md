---
id: 84927712-efa7-4a48-8bf3-89b7f5856c5c
---

# Containers 2: Running It Like Production

**A container should take its settings from the environment so one image runs everywhere, run as an ordinary user, and stop cleanly when told; Node running as the container's first process ignores the stop signal unless it handles it, so a careless image takes 10 seconds to stop and cuts every request in flight.**

## What running a container well means
<!-- bite: ee393033-e5a3-4590-bb67-ce22c203dbee -->

[[backend/13-cloud-and-infrastructure/01-containers-1/index|Containers 1]] built a small, clean image. The same image now has to run in staging and production, on a laptop and on Kubernetes, without being rebuilt for each. That means settings like the port, the database address and secrets come from **environment variables** set when the container starts, never from the image.

It also has to stop well. Every deploy stops every container. The platform sends `SIGTERM`, waits a grace period (10 seconds for podman and Docker, 30 for Kubernetes), then sends `SIGKILL`, which can't be caught. A server that drains on `SIGTERM`, as in [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]], stops in a moment and loses nothing. One that never sees the signal waits out the grace period and is killed mid-request.

Inside a container, the first process is **PID 1**, and Linux treats PID 1 specially: a signal it has no handler for is ignored. Node installs no `SIGTERM` handler of its own. This lesson measures what that costs.

## Before you start
<!-- bite: e8ff23ac-39f4-4f5f-8f3a-59de9ae3ea00 -->

You should have finished [[backend/13-cloud-and-infrastructure/01-containers-1/index|Containers 1]].

After this lesson you will be able to:

1. Configure one image for different environments with environment variables.
2. Explain why a process running as PID 1 can ignore `SIGTERM`.
3. Make a container stop in under a second without dropping a request.
4. Spot an entrypoint that stops signals reaching the server.

## Where we stopped
<!-- bite: 1cb307bb-ee41-4f5a-ac63-30ba3a42d8ae -->

`app/` has a multi-stage `Dockerfile`. Today `server.ts` reads `PORT`, `GREETING` and `HANDLE_SIGTERM` from the environment and can drain on `SIGTERM`, and `Dockerfile.wrapped` starts the same server through a shell, as many real images do.

## Think of it like this
<!-- bite: d68aba39-278e-4982-8257-dcfde115b9bb -->

Mama Put sends the same packed box to both kitchens, with a note pinned on the door of each: "this is the Yaba kitchen, open at 7". The box doesn't change; the note does.

At closing time, the manager knocks and says "we're closing". A good cook finishes the plates on the stove, then leaves. But the first cook in each kitchen has a strange rule: she ignores any instruction she hasn't been told how to handle. So the manager waits ten minutes, then drags her out, plates and all.

Sometimes there's a doorman between the manager and the cook. He hears "we're closing" and doesn't pass it on. Even a cook who knows what to do never hears it.

**Where the picture stops working.** The strange rule isn't the cook's personality. It's a rule Linux has for the first process in a container, and it applies to any program that doesn't set up its own handling.

## Terms used in this lesson
<!-- bite: 08c0c888-44d7-4a79-b0a0-0ccd1b21b9e8 -->

1. **Environment variable**: This is a named setting given to a process when it starts, such as `PORT=3000`.
2. **`SIGTERM`**: This is the signal that asks a process to stop. A process can catch it and finish its work first.
3. **`SIGKILL`**: This is the signal that ends a process at once. It can't be caught.
4. **Grace period**: This is how long the platform waits after `SIGTERM` before sending `SIGKILL`.
5. **PID 1**: This is the first process in a container. Signals it hasn't set a handler for are ignored, unlike for any other process.
6. **Init process**: This is a tiny program, such as `tini`, run as PID 1 to pass signals on to your server and tidy up finished child processes. `podman run --init` adds one.

## Step 1: a server configured by its environment
<!-- bite: 69eae8e6-1d4c-45ab-b0a2-7eb7f06026ae -->

Replace `app/server.ts`:

```ts
import { createServer } from "node:http";

// Mama Put's API from Containers 1, now with its settings read from the environment, and a clean stop.
//   PORT            where to listen (default 3000)
//   GREETING        a setting that differs between environments, to show the same image configured twice
//   HANDLE_SIGTERM  "1" to stop cleanly on SIGTERM; anything else leaves Node's default, to compare
const port = Number(process.env.PORT ?? 3000);
const greeting = process.env.GREETING ?? "hello";
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

const server = createServer(async (req, res) => {
  if (req.url === "/slow") await sleep(1500);   // a request still running when the stop arrives
  res.setHeader("content-type", "application/json");
  res.end(JSON.stringify({ greeting, pid: process.pid, uid: process.getuid?.() }));
});
server.listen(port, () => console.log(`listening on ${port} as pid ${process.pid}`));

if (process.env.HANDLE_SIGTERM === "1") {
  process.on("SIGTERM", () => {
    console.log("SIGTERM: finishing requests in flight, then exiting");
    server.close(() => process.exit(0));          // stop accepting; exit once the last request is answered
  });
}
```

**Done when** `server.ts` reads its settings from the environment.

## Step 2: a shell in front
<!-- bite: 9a6883f8-56f1-492a-b4f8-befec945bd99 -->

Create `app/Dockerfile.wrapped`:

```dockerfile
# The same image, started through a shell script, as many images are ("run migrations, then start").
# The shell becomes PID 1 and doesn't pass SIGTERM on to Node.
FROM docker.io/library/node:24-alpine
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY server.ts ./
USER node
CMD ["sh", "-c", "echo starting Mama Put; node server.ts"]
```

**Done when** `app/Dockerfile.wrapped` exists.

## Step 3: one image, two environments
<!-- bite: 812ca475-d432-4e16-9b6d-83b18a4ed340 -->

Build the image once and start it twice, with `GREETING=staging` and `GREETING=production`.

<details><summary>What you should see</summary>

The same image answers "staging" in one container and "production" in the other, running as a non-root user. In production the variables carry the database address and secrets, put there by the platform from a secret store, as in [[backend/08-cross-cutting/03-configuration-and-secrets/index|Configuration and Secrets]]. The image that passed testing is the image that ships, byte for byte.

</details>

**Done when** one image gave two greetings.

## Step 4: a stop that takes 10 seconds
<!-- bite: f97d575b-f7c3-44c4-92d0-47d022815b27 -->

Start the image with no `HANDLE_SIGTERM` and time `podman stop -t 10`.

<details><summary>What you should see</summary>

About 10 seconds. Node is PID 1 and has no `SIGTERM` handler, so the signal is ignored, and podman waits out the grace period and kills it. On your laptop that's an annoyance. In a rolling deploy of 20 containers, it's minutes added to every deploy, and every request in flight at the kill gets cut off.

</details>

![Stopping a container: with Node as PID 1 and no handler, SIGTERM is ignored and SIGKILL comes after the 10-second grace period; with --init or a handler, it stops in under a second](../../images/bk-stop.svg)

**Done when** the stop took about 10 seconds.

## Step 5: two fixes
<!-- bite: 3304db36-40f0-4b3e-8caa-49198ad2181a -->

Start it once with `podman run --init`, and once with `HANDLE_SIGTERM=1`, and time each stop.

<details><summary>What you should see</summary>

Both under a second. With `--init`, a small init process is PID 1 and passes `SIGTERM` to Node, which, not being PID 1, takes the default action and exits. With the handler, Node catches `SIGTERM` itself, closes the server and exits. Use the handler: only it lets the server finish what it's doing. `--init`, or `tini` in the image, is still worth having as well, because it also cleans up child processes that would otherwise pile up.

</details>

**Done when** both stopped in under 2 seconds.

## Step 6: the shell that swallows the signal
<!-- bite: 1969d613-b3bf-4294-8b6f-9db4eb3bce67 -->

Start the wrapped image with `HANDLE_SIGTERM=1` and time the stop.

<details><summary>What you should see</summary>

About 10 seconds again. The shell is PID 1; it gets `SIGTERM`, ignores it, and doesn't pass it on, so Node's handler never runs. Fix the script by ending it with `exec node server.ts`, which replaces the shell with Node so Node becomes PID 1, or run it under an init process. Look at the last line of every entrypoint script you're given.

</details>

**Done when** you've seen the handler fail to run behind the shell.

## Step 7: a request in flight
<!-- bite: e05eb055-52c8-4512-8620-a3c55d881b35 -->

With the handler on, start a 1.5-second request, stop the container 200 ms later, and look at the request's answer.

<details><summary>What you should see</summary>

`200`. `server.close()` stopped new connections and waited for the slow request to finish before the process exited. Without the handler, the same request is cut off by `SIGKILL` 10 seconds later, or immediately with a short grace period. In Kubernetes, combine this with the readiness check from Load Balancing 2, so traffic stops arriving before the server closes; the next lesson but one does that.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py containers-2/typescript` builds the images with podman, runs the checks, and checks this page still shows the same code. It needs `node:24-alpine` pulled once, and takes about 40 seconds, most of it waiting out grace periods on purpose.

**Done when** the request in flight was answered.

## Step 8: your turn
<!-- bite: 8e8c7c26-b8f7-47e3-b6bf-b3ee3004f172 -->

On your own, without the lab: write a `compose.yaml` that runs Mama Put's API with PostgreSQL and Redis beside it, the API waiting for PostgreSQL to be healthy before it starts, and its settings passed as environment variables.

<details><summary>What you should see</summary>

Three services. `db` uses `postgres:18` with `POSTGRES_PASSWORD` from an `.env` file (kept out of git) and a `healthcheck` running `pg_isready`; `cache` uses `redis:8`; `api` uses `build: ./app`, sets `DATABASE_URL: postgres://postgres:${POSTGRES_PASSWORD}@db:5432/postgres` and `REDIS_URL: redis://cache:6379`, publishes `3000:3000`, and has `depends_on: { db: { condition: service_healthy } }`. Service names are host names on compose's network, which is why the URL says `db`, not `localhost`. Compose is for development and small single-machine setups; the next two lessons do the same on Kubernetes.

</details>

**Done when** `podman compose up` (or `docker compose up`) would start all three.

## Check your understanding
<!-- bite: 72b982e1-6ab8-4a4a-8d5e-088a0b9cb329 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d697d814" -->
   Why should the database address come from an environment variable instead of being written into the image?

   - [ ] environment variables are faster to read
   - [x] so the same image, the one that was tested, can run in every environment, and secrets never sit in the image
   - [ ] images can't contain text files
   - [ ] the database requires it

   <details><summary>Answer</summary>

   Building a different image per environment means production runs something that was never tested, and secrets baked in leak with the image.

   </details>

2. <!-- q: exact id="fdac81cc" answer="30" -->
   A Kubernetes pod's container ignores `SIGTERM`, and the grace period is the default. About how many seconds does each pod take to stop?

   <details><summary>Answer</summary>

   Kubernetes waits `terminationGracePeriodSeconds`, 30 by default, before `SIGKILL`.

   </details>

3. <!-- q: mcq id="774e9593" -->
   A Dockerfile ends `CMD ["node", "server.ts"]` and the server has no `SIGTERM` handler. Why does `docker stop` take 10 seconds?

   - [ ] Node is slow to start
   - [x] Node is PID 1, and PID 1 ignores signals it has no handler for
   - [ ] Docker always waits 10 seconds
   - [ ] the exec form blocks signals

   <details><summary>Answer</summary>

   Outside a container the same Node process would exit on `SIGTERM` by default. As PID 1 it needs a handler, or an init process in front.

   </details>

4. <!-- q: mcq id="bd3b9343" -->
   An entrypoint script runs migrations and then `node server.ts`. The server has a `SIGTERM` handler, but stops still take the full grace period. What's the fix?

   - [ ] a longer grace period
   - [x] end the script with `exec node server.ts`, so Node replaces the shell as PID 1 and receives the signal
   - [ ] run the migrations in the server
   - [ ] use `SIGKILL` instead

   <details><summary>Answer</summary>

   The shell is PID 1 and doesn't forward the signal. `exec` hands PID 1 to Node.

   </details>

5. <!-- q: open id="01e3c5c6" -->
   After moving to containers, Mama Put's error dashboard shows a burst of failed requests on every deploy, and deploys take several minutes longer than before. Explain the likely cause and every change you'd make.

   <details><summary>Answer</summary>

   The server probably never receives `SIGTERM`: Node as PID 1 with no handler, or a shell entrypoint that doesn't forward it. So each container waits out the grace period (the extra minutes) and is then killed with requests in flight (the failures). Fixes: add a `SIGTERM` handler that marks the server not ready, waits for the load balancer to stop sending, calls `server.close()` and exits; make PID 1 either Node itself (exec form `CMD`, or `exec` at the end of scripts) or an init like `tini`; and check the platform's grace period is longer than the drain takes. Then confirm with a test like this lab's: time `stop`, and keep a request in flight across it.

   </details>

## Before moving on
<!-- bite: 3e98ee6e-f0ac-4911-b9be-fe02c69f5464 -->

One container stops cleanly. Mama Put needs several, restarted when they die, replaced one at a time on deploys, behind one address. [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]] hands that job to Kubernetes.

## Related
<!-- bite: 9a155dab-eecb-414a-81fb-c1cac0e39d04 -->

- [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]]: draining before a stop.
- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: a worker stopping on `SIGTERM`.
- [[devops/03-docker/index|Docker]]: running containers, in the DevOps subject.

## About this lesson
<!-- bite: a601d628-3d51-4a88-bc7e-1823dcb285c3 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on containers, backend section 13.
- **Checked (once run):** the lab builds the image and the wrapped image with podman and asserts: one image started with two `GREETING` values answers each, as a non-root user; with no handler, `stop -t 10` takes at least 9.5 seconds; with `--init` or `HANDLE_SIGTERM=1`, under 2 seconds; the wrapped image with the handler on takes at least 9.5 seconds; with the handler, a 1.5-second request in flight during the stop answers `200`. Step 8 is the learner's own and isn't in the lab.
