---
id: 7d024e87-851e-409f-a45b-ff2cc6dcb68a
---

# Horizontal Scaling 2: State That Stops You Scaling

**A server can be copied freely only if it keeps nothing about a customer in its own memory between requests; anything it must remember, such as a cart, a login or a counter, goes in a store every copy shares.**

## What state is, and why it matters now
<!-- bite: b8cf3f58-be7c-4d76-9b57-ba1ac5250a35 -->

**State** is anything a server remembers after a request ends: a customer's cart, who is logged in, how many orders a phone has placed this minute, a file someone uploaded. With one server, keeping it in a variable works. With three copies, each copy has its own variables. The customer's first request lands on copy A and the second on copy B, which has never heard of them.

A server that keeps no state of its own is called **stateless**. It can still use state; it just keeps it somewhere shared, a database or Redis, so any copy can answer any request. That's the condition under which [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]]'s copies are free to add.

This lesson keeps a cart and a rate limit in memory, runs three copies, and measures what goes wrong. Then it moves both to Redis.

## Before you start
<!-- bite: d0c3c998-cb06-4176-bc19-0b323828b4be -->

You should have finished [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]] and know Redis lists and `INCR` from [[backend/09-caching/01-redis-1/index|Redis 1]].

After this lesson you will be able to:

1. Find the state a server keeps in its own memory.
2. Explain what each kind breaks when the server is copied.
3. Move a cart and a rate limit into Redis so every copy shares them.
4. Say what sticky sessions do, and why they're a weaker fix.

## Where we stopped
<!-- bite: 1adba38a-7d89-4947-90f4-c5111ea95aab -->

`scale/fleet.ts` starts copies of `serve.ts` on one port. Today it grows to start any server script, and we add `cart.ts`: a server with a cart and an order rate limit (10 a phone per window), which can keep both in memory or in Redis.

## Think of it like this
<!-- bite: 41a0c2b5-0297-4efa-b03e-9fc93d2b980d -->

Three cooks share the counter now. Ada tells the first cook "jollof, please", then comes back and tells the second cook "and egusi". The second cook never heard about the jollof. When Ada asks what she's ordered, the answer depends on which cook she asks.

Mama Put also told each cook "no customer gets more than 10 plates". Each cook counts on her own fingers, so a customer who spreads her orders gets 30.

The fix is a board on the wall. Every cook writes orders on it and reads from it. Any cook can serve anyone.

**Where the picture stops working.** Walking to the board takes a moment. Redis is about a millisecond away over the network, which is slower than a variable, though much faster than a database query.

## Terms used in this lesson
<!-- bite: a710826b-5ab4-46b5-bd15-576e90a03a37 -->

1. **State**: This is anything a server remembers between requests, such as a cart, a login session or a counter.
2. **Stateless server**: This is a server that keeps no state of its own between requests, so any copy can answer any request.
3. **Shared store**: This is a store every copy uses for state, here Redis.
4. **Sticky sessions**: This is a load balancer always sending one customer to the same copy, so that copy's memory "works".
5. **Atomic**: An operation is atomic when it happens all at once, with nothing able to run between its parts. `INCR` reads, adds 1 and writes as one step.

## Step 1: a cart that can live in two places
<!-- bite: c3d2b9d6-1da4-429e-96a1-f3f9618c14e9 -->

Create `cart.ts`:

```ts
import { createServer } from "node:http";
import { createClient } from "redis";

// Where a server keeps what it remembers between requests.
export type Store = {
  add(session: string, dish: string): Promise<void>;
  items(session: string): Promise<string[]>;
  hit(phone: string, window: string): Promise<number>; // orders from this phone in this window, counting this one
};

// Inside this process: fast, and invisible to every other copy.
export function memoryStore(): Store {
  const carts = new Map<string, string[]>();
  const hits = new Map<string, number>();
  return {
    async add(s, d) { carts.set(s, [...(carts.get(s) ?? []), d]); },
    async items(s) { return carts.get(s) ?? []; },
    async hit(p, w) { const n = (hits.get(`${p}:${w}`) ?? 0) + 1; hits.set(`${p}:${w}`, n); return n; },
  };
}

// One Redis that every copy shares. A cart is a list that expires a day after its last change; the counter is
// INCR, which Redis does one at a time, so two copies can't both read 9 and both write 10.
export async function redisStore(url: string): Promise<Store> {
  const r = createClient({ url });
  await r.connect();
  return {
    async add(s, d) { await r.rPush(`cart:${s}`, d); await r.expire(`cart:${s}`, 86_400); },
    async items(s) { return r.lRange(`cart:${s}`, 0, -1); },
    async hit(p, w) {
      const n = await r.incr(`orders:${p}:${w}`);
      if (n === 1) await r.expire(`orders:${p}:${w}`, 120);
      return n;
    },
  };
}

export const LIMIT = 10; // orders a phone may place in one window

// POST /cart?session=&dish=  adds a dish;  GET /cart?session=  lists it;  POST /order?phone=&window=  places an order,
// refused with 429 after LIMIT in one window. Every answer says which process gave it.
export function cartServer(store: Store) {
  return createServer(async (req, res) => {
    const u = new URL(req.url!, "http://mama-put");
    const q = (k: string) => u.searchParams.get(k)!;
    let body: object = {};
    if (req.method === "POST" && u.pathname === "/cart") {
      await store.add(q("session"), q("dish"));
    } else if (u.pathname === "/cart") {
      body = { items: await store.items(q("session")) };
    } else if (u.pathname === "/order") {
      const n = await store.hit(q("phone"), q("window"));
      res.statusCode = n > LIMIT ? 429 : 200;
      body = { n };
    }
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify({ pid: process.pid, ...body }));
  });
}

// Run on its own as a child process: node cart.ts <port> memory|redis
if (process.argv[1] === import.meta.filename) {
  const [port, kind] = process.argv.slice(2);
  const store = kind === "redis" ? await redisStore(process.env.REDIS_URL!) : memoryStore();
  cartServer(store).listen({ port: Number(port), host: "127.0.0.1", reusePort: true }, () => process.send?.("ready"));
}
```

The two stores have the same three methods, so the server code doesn't change between them; only `node cart.ts <port> memory` or `redis` does. The window is passed in so the lab's counts don't depend on when a minute starts. A real limit would use the current minute.

**Done when** `cart.ts` exists.

## Step 2: a fleet that starts any server
<!-- bite: 56f55821-06da-4d5c-a085-2724448c290f -->

Replace `fleet.ts`:

```ts
import { fork, type ChildProcess } from "node:child_process";
import { request } from "node:http";

// Start `n` copies of `script` with the same arguments, each its own process, and wait until all are listening.
// Grown from lesson 01: it now takes the script, so every later lesson can start its own server.
export async function startFleet(script: string, n: number, args: string[]) {
  const procs: ChildProcess[] = [];
  for (let i = 0; i < n; i++) {
    const p = fork(new URL(script, import.meta.url).pathname, args);
    await new Promise<void>((ok, fail) => { p.once("message", () => ok()); p.once("exit", fail); });
    procs.push(p);
  }
  const stop = () => Promise.all(procs.map((p) => new Promise((ok) => { p.once("exit", ok); p.kill(); })));
  return { pids: procs.map((p) => p.pid!), stop };
}

// One request on a new connection, so the kernel can hand each one to a different copy.
export function call(method: string, url: string): Promise<{ status: number; body: any }> {
  return new Promise((ok, fail) => {
    request(url, { method, agent: false }, (res) => {
      let body = "";
      res.on("data", (c) => (body += c));
      res.on("end", () => ok({ status: res.statusCode!, body: JSON.parse(body) }));
    }).on("error", fail).end();
  });
}
```

**Done when** `startFleet("./cart.ts", 3, [port, "memory"])` starts three cart servers.

## Step 3: a cart kept in memory
<!-- bite: 46d9f7dd-a7dd-4743-8a40-76fb0a4995ec -->

Start three copies with `memory`. Add 6 dishes to Ada's cart, one request each, then read her cart 6 times.

<details><summary>What you should see</summary>

Each read shows some of her dishes, probably about 2, and which ones depends on which copy answered. Each add landed on one of the three copies, and only that copy remembers it. Nothing errors: every request got a `200`. In production this shows up as "my cart keeps changing" in support messages, and it's nearly impossible to reproduce on a laptop running one copy.

</details>

![Six adds to one cart spread over three copies: each copy holds two dishes in its own memory, so a read shows two of six](../../images/bs-cart-memory.svg)

**Done when** a read showed fewer than 6 dishes.

## Step 4: the same cart in Redis
<!-- bite: a4fbbe8f-2673-43e3-b3a7-18a8da84e074 -->

Start three copies with `redis` and do the same for Bola.

<details><summary>What you should see</summary>

Every read shows all 6, in the order added, whichever of the 3 copies answered. The copies now remember nothing themselves; Redis does.

</details>

![The same six adds with the cart in Redis: every copy writes to and reads from one list, so every read shows all six](../../images/bs-cart-redis.svg)

**Done when** all 6 reads showed all 6 dishes.

## Step 5: a limit counted on three hands
<!-- bite: f42bb203-cc71-4b72-ba4a-415c63954d08 -->

Send 30 orders at once from one phone, first to `memory` copies, then to `redis` copies. The limit is 10.

<details><summary>What you should see</summary>

In memory, close to 30 accepted. Each copy counted only the orders that reached it, about 10 each, and each allowed up to 10. In Redis, exactly 10 accepted and 20 refused with `429`. `INCR` is atomic, so 30 requests arriving together still get 1 to 30, one each.

</details>

![30 orders from one phone with a limit of 10: three copies counting in memory accept close to 30; one counter in Redis accepts exactly 10](../../images/bs-rate-limit.svg)

A rate limit that triples when you scale is a security bug: it's the limit that protects a login form from password guessing, or an SMS endpoint from someone running up your bill.

**Done when** Redis accepted exactly 10.

## Step 6: a restart
<!-- bite: 83c51813-3410-4865-867c-6e5859948a5c -->

Stop the copies and start new ones, once with `memory` and once with `redis`, and read a cart filled before the restart.

<details><summary>What you should see</summary>

Memory: 0 dishes. Redis: 6. Every deploy restarts every copy, so with state in memory, each deploy empties every cart and logs everyone out.

</details>

**Sticky sessions** are the other common answer: the load balancer sends each customer to the same copy every time, so memory seems to work. It helps a little and breaks often. A copy that restarts or is removed still loses its customers' state, the copies get uneven loads, and a counter like the rate limit is still split per copy. Use them when you can't move the state yet, not as the design.

Look through the rest of a server for state the same way: files saved to the server's own disk (put them in object storage), a WebSocket connection to one copy ([[backend/11-system-design/08-event-driven-architecture-1/index|lesson 08]]'s events reach every copy), and scheduled timers in memory (use section 10's job table).

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py horizontal-scaling-2/typescript` starts a throwaway Redis, runs the checks, and checks this page still shows the same code.

**Done when** you've seen the memory cart empty after a restart and the Redis one survive.

## Step 7: your turn
<!-- bite: 4b750fa6-7ec9-4b80-950c-c7ed55542dc3 -->

On your own, without the lab: list every piece of state in one of your own servers, or in Mama Put's from earlier sections (the menu cache from section 09, login sessions from section 07, the job workers from section 10, uploaded photos). For each, write where it lives now and where it should live so any copy can answer.

<details><summary>What you should see</summary>

Something like: login sessions in a signed cookie or Redis, not a `Map`; the menu cache can stay local, because each copy holding its own copy of a cache is fine as long as it expires, as in [[backend/09-caching/07-distributed-caching-1/index|Distributed Caching 1]]; jobs already live in PostgreSQL; photos in object storage such as S3, not `./uploads`. A cache is the one kind of state a copy can keep for itself, because losing it costs a slower request, not a wrong answer.

</details>

**Done when** each piece of state has a home that every copy can reach.

## Check your understanding
<!-- bite: e3f78231-dcad-46d8-8577-c483df56a068 -->

Try each one before you open the answer.

1. <!-- q: mcq id="43e35c8c" -->
   Mama Put runs 4 copies, and login sessions are kept in a `Map` in each one. A customer logs in and then opens their orders page. What's most likely to happen?

   - [ ] it always works
   - [x] about 3 times in 4 they're asked to log in again, because the copy answering never saw the login
   - [ ] the copies share the `Map` automatically
   - [ ] the server crashes

   <details><summary>Answer</summary>

   The login lives only in the copy that handled it. With connections shared out at random, each later request has about a 1 in 4 chance of reaching that copy. Keep sessions in Redis, or in a signed cookie that any copy can check.

   </details>

2. <!-- q: exact id="65b54220" answer="50" -->
   A login form allows 10 attempts a minute per account, counted in each copy's memory, and Mama Put runs 5 copies. At most how many guesses a minute can an attacker make on one account?

   <details><summary>Answer</summary>

   Each copy allows 10 on its own: 5 × 10 = 50. That's why a limit has to be counted in one shared place.

   </details>

3. <!-- q: mcq id="3fca5afa" -->
   Which of these is fine to keep in each copy's own memory?

   - [ ] a customer's cart
   - [ ] how many SMS a phone has been sent today
   - [x] a cached copy of the menu that expires after 30 seconds
   - [ ] which customers are logged in

   <details><summary>Answer</summary>

   A cache can be rebuilt from the database, so a copy losing it or holding a slightly older version costs a slower or slightly stale answer, not a wrong one. The others are facts only that copy knows.

   </details>

4. <!-- q: mcq id="00c00296" -->
   Two copies keep a counter in Redis with `GET`, add 1 in code, then `SET`. Both handle a request at the same moment, when the counter is 9. What can happen?

   - [ ] it becomes 11
   - [x] both read 9 and both write 10, so one request isn't counted
   - [ ] Redis refuses the second `SET`
   - [ ] it can only happen with three copies

   <details><summary>Answer</summary>

   The read, add and write are three steps, and the other copy can run between them: a lost update. `INCR` does all three as one step inside Redis, so it can't be split.

   </details>

5. <!-- q: open id="e8c12a74" -->
   A teammate fixes the vanishing carts by turning on sticky sessions at the load balancer. A week later, after a deploy, support gets a burst of "my cart is empty" messages. Explain why, and what you'd do instead.

   <details><summary>Answer</summary>

   Sticky sessions send each customer back to the same copy, but the cart still lives only in that copy's memory. A deploy restarts every copy, so every cart is lost at once. The same happens on a crash or when a copy is removed to save money, and customers on a busy copy stay there even while others are idle. Move the cart into a shared store, Redis with an expiry or a `carts` table, so every copy reads the same cart and a restart loses nothing. Then sticky sessions can be turned off.

   </details>

## Before moving on
<!-- bite: 48e0d74d-deb3-4392-b8d8-ac43376dbd52 -->

Both halves of the fix rely on something sharing out the requests. So far that's the kernel, choosing a copy almost at random. [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]] writes a load balancer that chooses on purpose, and shows what choosing badly costs when one copy is slower than the rest.

## Related
<!-- bite: 05893ae5-4aeb-450b-b557-89bc3ec6817b -->

- [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]]: copies on one port.
- [[backend/09-caching/01-redis-1/index|Redis 1]]: lists, `INCR` and expiry.
- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: sessions and tokens.

## About this lesson
<!-- bite: 694f9e2f-c8f7-4aae-9e4a-c729c40ed9a4 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on horizontal scaling, backend section 11.
- **Checked (once run):** the lab starts 3 copies of `cart.ts` on one port with `reusePort`, against a throwaway Redis with `redis` 6.3.1, and asserts: with carts in memory, at least one of 6 reads after 6 adds shows fewer than 6 dishes; with carts in Redis, all 6 reads show all 6 in order; 30 orders at once from one phone with a limit of 10 are accepted more than 10 and at most 30 times in memory, and exactly 10 times in Redis; after restarting the copies, a memory cart is empty and a Redis cart still has 6. "About 2 dishes a read" and "close to 30" are worked out, not measured. Step 7 is the learner's own and isn't in the lab.
