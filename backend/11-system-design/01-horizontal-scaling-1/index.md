---
id: 341c140f-ba72-4a91-8803-aa3d06266c50
---

# Horizontal Scaling 1: One Process's Limit, Then Three

**Scaling horizontally means running several copies of the same server and sharing the requests between them, instead of buying one bigger machine; it works only up to the number of cores, machines or databases behind it.**

## What horizontal scaling is
<!-- bite: 8bbae555-0375-403d-ba42-e4482c992d4b -->

A Node server runs your code on one thread. While it works on one request, every other request waits its turn. If a price lookup takes 20 ms of CPU, one process can answer at most 50 a second, and the 51st customer in that second waits.

There are two ways out. **Vertical scaling** is a bigger machine: more cores, more memory. **Horizontal scaling** is more copies of the server, each answering some of the requests. For a single-threaded process the first does nothing on its own: a Node process on 8 cores still uses one of them. The second uses all of them, and then more machines.

This lesson measures one process's limit, then runs three copies of Mama Put's server on one port and watches them share the work.

## Before you start
<!-- bite: e1dcc37e-1824-496d-876c-b84c32a2c37f -->

You should have finished [[backend/10-messaging-and-async/index|section 10, Messaging and Async]], or at least know what a process and a port are from [[backend/02-networking-and-protocols/index|section 02]].

After this lesson you will be able to:

1. Work out how many requests a second one process can answer from its CPU time per request.
2. Say why a bigger machine doesn't help a single-threaded server on its own.
3. Run several copies of a server on one port and measure what they buy.
4. Say where adding copies stops helping.

## Where we stopped
<!-- bite: 444a1c2a-9d1e-4fea-80a7-46f402b8a7f2 -->

Sections 09 and 10 made Mama Put's server faster per request (a cache) and moved slow work out of it (jobs). Today we start `scale/` with three files: `serve.ts`, one server that spends about 20 ms of CPU on each `GET /price`; `fleet.ts`, which starts several copies and fires requests at them; and a test that measures 1, 3 and many copies.

## Think of it like this
<!-- bite: f5d4588e-1d54-4d0f-a733-db9fb2d75f5e -->

Mama Put has one cook. Each plate takes her two minutes. Sixty customers arrive at lunch, and the last one waits two hours. Buying her a bigger kitchen with six stoves doesn't help: she still has two hands.

So Mama Put hires two more cooks and puts them at the same counter. Customers queue at one door and go to whichever cook is free. Sixty plates now take forty minutes.

**Where the picture stops working.** Hire twenty cooks for a kitchen with eight stoves and most of them stand waiting for a stove. A machine's cores are the stoves.

## Terms used in this lesson
<!-- bite: 5e5edacf-6010-452f-ab68-e345c0b8af34 -->

1. **Vertical scaling**: This is making one machine bigger, with more cores, memory or a faster disk.
2. **Horizontal scaling**: This is running more copies of the server, on one machine or many, and sharing the requests between them.
3. **Instance**: This is one running copy of the server. Here each instance is one process.
4. **Throughput**: This is how many requests are answered per second.
5. **`reusePort`**: This is a socket option (`SO_REUSEPORT` on Linux) that lets several processes listen on the same port. The kernel gives each new connection to one of them.

## Step 1: one server, 20 ms a request
<!-- bite: 93e4007a-060d-441d-8ffc-d4bbde058dd9 -->

Create `serve.ts`:

```ts
import { createServer } from "node:http";

// `ms` milliseconds of pure CPU work: the stand-in for what really keeps a process busy (building JSON,
// rendering, pricing rules). While it runs, this process can't do anything else. It counts the CPU time this
// process has used, not the time on the clock, so a process waiting its turn for a core gets nothing done.
export function busy(ms: number) {
  const start = process.cpuUsage();
  let used = 0;
  while (used < ms * 1000) {
    const { user, system } = process.cpuUsage(start);   // in microseconds
    used = user + system;
  }
}

// One Mama Put server. GET /price does `cpuMs` of work and says which process answered.
// reusePort lets several processes listen on the same port; Linux shares new connections out between them.
export function serve(port: number, cpuMs: number) {
  const server = createServer((req, res) => {
    busy(cpuMs);
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify({ pid: process.pid, price: 1500 }));
  });
  return new Promise<typeof server>((ok) =>
    server.listen({ port, host: "127.0.0.1", reusePort: true }, () => ok(server)));
}

// Run on its own as a child process: node serve.ts <port> <cpuMs>
if (process.argv[1] === import.meta.filename) {
  await serve(Number(process.argv[2]), Number(process.argv[3]));
  process.send?.("ready");
}
```

**Done when** `serve.ts` exists.

## Step 2: start copies and load them
<!-- bite: a79bb226-3918-4de8-804b-35b5dda18bc1 -->

Create `fleet.ts`:

```ts
import { fork, type ChildProcess } from "node:child_process";
import { request } from "node:http";

// Start `n` copies of serve.ts on one port, each its own process, and wait until every one is listening.
export async function startFleet(n: number, port: number, cpuMs: number) {
  const procs: ChildProcess[] = [];
  for (let i = 0; i < n; i++) {
    const p = fork(new URL("./serve.ts", import.meta.url).pathname, [String(port), String(cpuMs)]);
    await new Promise<void>((ok, fail) => { p.once("message", () => ok()); p.once("exit", fail); });
    procs.push(p);
  }
  const stop = () => Promise.all(procs.map((p) => new Promise((ok) => { p.once("exit", ok); p.kill(); })));
  return { pids: procs.map((p) => p.pid!), stop };
}

// One GET on a new connection (agent: false), so the kernel can hand each request to a different process.
export function get(url: string): Promise<any> {
  return new Promise((ok, fail) => {
    request(url, { agent: false }, (res) => {
      let body = "";
      res.on("data", (c) => (body += c));
      res.on("end", () => ok(JSON.parse(body)));
    }).on("error", fail).end();
  });
}

// Send `count` requests at once. Returns how long they all took and how many each process answered.
export async function load(url: string, count: number) {
  const start = performance.now();
  const answers = await Promise.all(Array.from({ length: count }, () => get(url)));
  const byPid: Record<number, number> = {};
  for (const a of answers) byPid[a.pid] = (byPid[a.pid] ?? 0) + 1;
  return { ms: Math.round(performance.now() - start), byPid };
}
```

1. **`startFleet`** forks `serve.ts` `n` times with the same port. Each copy is its own process with its own thread and memory.
2. **`get`** opens a new connection for each request. With one shared connection, every request would go to the same process.
3. **`load`** sends all the requests at once and counts which process answered each.

**Done when** `fleet.ts` exists.

## Step 3: one process's limit
<!-- bite: d67ed1f7-ab48-4e57-9cdc-ae9e5bc0ed62 -->

Start one copy and send 60 requests at once. Before you run it, work it out: 60 requests at 20 ms each, one at a time.

<details><summary>What you should see</summary>

About 1,250 ms, and every answer from the same process. 60 × 20 ms is 1,200 ms of CPU, and one process can only do it one after another, so the last request waits for the 59 before it. That's 50 requests a second, whatever the machine. `cpus().length` on this laptop is 8, and 7 of them sat idle.

</details>

![60 requests on one process: each waits for the ones before it, so they finish one after another over about 1,250 ms](../../images/bs-one-process.svg)

**Done when** you've seen 60 requests take at least 1,200 ms.

## Step 4: three copies on one port
<!-- bite: 50343e16-a842-414c-b99b-8b03386d8954 -->

Start three copies and send the same 60 requests.

<details><summary>What you should see</summary>

About 450 ms, a little over a third, with the answers shared between three process ids, roughly 20 each. The kernel gave each new connection to one of the three listeners. Each process still does one request at a time; there are just three of them working at once, on three cores.

</details>

![Three processes listening on one port: the kernel gives each new connection to one of them, and each answers about 20 of the 60 requests](../../images/bs-shared-port.svg)

The split is rarely exactly 20, 20, 20. The kernel picks a listener by a hash of each connection's addresses and ports, which is close to random. [[backend/11-system-design/03-load-balancing-1/index|Lesson 03]] replaces it with a load balancer that chooses on purpose.

**Done when** three processes finished in under 60% of one's time.

## Step 5: where it stops
<!-- bite: 04bbd3c4-def2-415c-9e71-3403b6db0675 -->

Run as many copies as the machine has cores, then twice as many.

<details><summary>What you should see</summary>

With 8 copies, about 200 ms. With 16, about the same: twice the processes, and no faster. Once every core is busy, a new process only takes turns on a core another one needed, and switching between them costs a little. Past that point, more copies need more machines.

</details>

![Time for 60 requests against the number of processes: 1,250 ms with 1, about 450 with 3, about 200 with 8, and no better with 16 on an 8-core machine](../../images/bs-copies.svg)

On real servers the limit is usually something they all share long before the cores run out: the one PostgreSQL every copy talks to, its connection limit from [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]], or a provider's rate limit. Three copies make three times the database connections. Scaling the servers moves the bottleneck; it doesn't remove it.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py horizontal-scaling-1/typescript` starts the processes, runs the checks, and checks this page still shows the same code. It needs no database and at least 4 cores.

**Done when** you've found the number of copies after which it stops getting faster.

## Step 6: your turn
<!-- bite: 1d6768f3-109c-4554-921c-6db1869bf499 -->

On your own, without the lab: Mama Put's lunch peak is 300 price lookups a second, each taking 20 ms of CPU. Work out how many processes that needs at the very least, how many 8-core machines you'd use, and why you'd run more than the minimum.

<details><summary>What you should see</summary>

One process answers 1,000 ÷ 20 = 50 a second, so 300 a second needs 6 processes at 100% busy. Running a process at 100% means every new request queues, so plan for about 60–70%: 9 or 10 processes. That's 2 machines of 8 cores, not 1, so that losing one machine (a crash, a deploy) leaves the other able to carry the peak alone, or close to it. [[backend/11-system-design/04-load-balancing-2/index|Lesson 04]] is about what happens to requests during that loss.

</details>

**Done when** you have a number of processes and machines, and a reason for each.

## Check your understanding
<!-- bite: 7a4cc7a0-8b2f-4ddc-a541-326a3fe0fd20 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ba9ddd93" -->
   A Node server spends 25 ms of CPU on each request. It runs as one process on a new 32-core machine. What's the most it can answer per second?

   - [ ] 1,280
   - [x] 40
   - [ ] 32
   - [ ] it depends on the memory

   <details><summary>Answer</summary>

   One process uses one core: 1,000 ms ÷ 25 ms = 40 requests a second. The other 31 cores sit idle until you run more processes.

   </details>

2. <!-- q: exact id="ae399e7d" answer="8" -->
   Each request takes 10 ms of CPU, and the peak is 600 requests a second. You want each process at most 75% busy. How many processes do you need?

   <details><summary>Answer</summary>

   One process at 100% answers 100 a second, so at 75% it answers 75. 600 ÷ 75 = 8.

   </details>

3. <!-- q: mcq id="6da84dee" -->
   Three copies of a server finish 60 requests in about a third of the time one took. What did the copies not change?

   - [ ] how many requests are answered at once
   - [x] how long each single request takes to work out
   - [ ] how many cores are used
   - [ ] the throughput

   <details><summary>Answer</summary>

   Each request still takes 20 ms of CPU. Copies cut the waiting, not the work: more requests run at once, so fewer wait behind others. A request that's slow on its own stays slow.

   </details>

4. <!-- q: mcq id="15d3fbf3" -->
   Mama Put goes from 2 server copies to 10, each with a pool of 20 database connections, and PostgreSQL allows 100. What happens?

   - [ ] nothing: the database scales with the servers
   - [x] the copies want 200 connections, so some can't connect and requests fail or wait
   - [ ] PostgreSQL starts more copies of itself
   - [ ] each copy gets 10 connections automatically

   <details><summary>Answer</summary>

   Every copy opens its own pool, so connections multiply with copies: 10 × 20 = 200 against a limit of 100. Scaling the servers moved the bottleneck to the database. Smaller pools, a pooler such as PgBouncer, or read replicas from section 06 are the usual fixes.

   </details>

5. <!-- q: open id="4654294a" -->
   A teammate says: "Our API is slow, so let's move from a 4-core to a 16-core machine." The API is one Node process, and its slow endpoint takes 900 ms because it waits for a payment provider. Explain whether the bigger machine helps, and what you'd look at instead.

   <details><summary>Answer</summary>

   It doesn't help. A single Node process uses one core, so 12 more cores sit idle. And the endpoint isn't slow because of CPU at all: it spends 900 ms waiting on the network, and Node already serves other requests while it waits. More cores or more copies won't make the provider answer faster. Look at the wait instead: a timeout, a cache of the answer if that's allowed, or moving the call into a job as in section 10 and answering the customer straight away. Horizontal scaling helps when the server itself is the busy part (CPU per request), and more copies are useful then.

   </details>

## Before moving on
<!-- bite: 20aecc47-17fd-4819-ba4c-9a89127496d5 -->

Three copies sharing a port worked because each request stood alone: any copy could answer any request. That stops being true the moment a server remembers something about a customer in its own memory. [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]] puts a cart in memory, runs three copies, and watches items vanish.

## Related
<!-- bite: dcb748e4-b278-411f-b26e-5fcb9e3dd9cb -->

- [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]]: state that stops you scaling.
- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]]: why more copies means more connections.
- [[backend/frameworks/node/index|Node.js]]: the event loop, and why one process uses one core.

## About this lesson
<!-- bite: ac966c82-cb63-4cd3-a224-f8b61f771f08 -->

- **Level:** intermediate. Part 1 of 2 on horizontal scaling, backend section 11.
- **Checked:** the lab starts copies of `serve.ts`, each spending 20 ms of CPU per request, as child processes sharing one port with `reusePort` (Node 23.1 or later, Linux), sends 60 requests at once on new connections after 5 to warm up, and asserts: one process takes at least 1,200 ms and answers all 60; three processes each answer at least 5 and finish in under 60% of one's time (on a machine with 4 cores or more); twice as many processes as cores (best of 3 each) is no more than 30% faster than one per core. One quiet run on a laptop with 4 cores and 8 threads measured 1,235, 450, 205 and 207 ms; with other programs busy, the times go up. Step 6 is the learner's own and isn't in the lab.
