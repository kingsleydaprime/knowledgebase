---
id: b06170af-dbf4-4d55-ae9d-cbdcf95c6745
---

# Load Testing 3: Soaks, Token Pools and WebSockets

**Some failures need hours of ordinary load to show, so a soak test runs normal traffic for a long time and watches memory and pools; realistic load also needs many logged-in customers without spending the test on password hashing, and real-time features need their own test: many open connections, and how fast a message reaches all of them.**

## What a soak test is
<!-- bite: 6b6af8f6-6e2c-4e8d-b534-366ae6acf36a -->

[[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]]'s tests lasted seconds. A **soak test** runs an ordinary load for hours, even a day, because some problems grow slowly: a leak adding a few megabytes an hour, a pool that loses a connection every time a request times out, a log file filling a disk, a table without cleanup. None of them shows in a five-minute test; each takes production down on a Sunday.

Two more things make load realistic. Real customers are logged in, so the test needs many valid tokens, without logging in on every request and turning the test into a test of the password hash. And Mama Put's order tracking uses **WebSockets**, long-lived connections, where the questions are how many can stay open and how fast one update reaches them all. This lesson soaks a leaking menu, builds a token pool, and opens 500 WebSockets.

## Before you start
<!-- bite: a89d3991-2ca7-4c16-b0cb-5a627dbc0c58 -->

You should have finished [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]], and know WebSockets from [[backend/02-networking-and-protocols/index|section 02]].

After this lesson you will be able to:

1. Run a soak test and tell a slow leak from normal memory use.
2. Estimate from a short soak when a leak would hit a memory limit.
3. Load test as many logged-in customers with a pre-made token pool.
4. Load test WebSockets: connections held, and broadcast latency.

## Where we stopped
<!-- bite: b2239498-e597-43a7-b05d-0e005f346c0f -->

`stages.ts` ran rates for seconds. Today `server.ts` adds a login that hashes with scrypt, a menu that can leak, and a WebSocket endpoint with a broadcast; `pool.ts` holds a token pool and a helper that opens many WebSockets.

## Think of it like this
<!-- bite: 35fe123f-73fc-4bc0-8642-c69844180d76 -->

The kitchen handles Friday lunch fine for an hour. But one cook drops a spoon behind the stove every few minutes and never picks it up. After an hour nobody notices; after a week of lunches, the stove is surrounded by spoons and the cooks can't get to it. Only a long practice shows it.

When Mama Put rehearses with cousins, she doesn't make each cousin write out a membership form before every order; they each get a card at the door once. And for the order-tracking board, she checks that when she shouts "order 512 is on its way", every one of the 500 people watching hears it.

**Where the picture stops working.** Spoons can be seen. A leak only shows in measurements over time, which is why the soak records memory every few seconds.

## Terms used in this lesson
<!-- bite: 9f4adab4-633d-4de6-a2e4-87aec240840f -->

1. **Soak test**: This is ordinary load held for a long time, to find problems that grow slowly.
2. **Token pool**: This is a set of login tokens made before a load test, handed out in turn so the load looks like many logged-in customers.
3. **WebSocket**: This is a connection that stays open so the server can send messages whenever it likes, such as order updates.
4. **Fan-out**: This is one message sent to many connections, such as one order update to everyone watching.
5. **Broadcast latency**: This is how long until the last connection receives a fanned-out message.

## Step 1: a server for long tests
<!-- bite: 226a31f1-c054-47f3-a1e0-c5c6ff7c0698 -->

Create `server.ts` (it's the lab's target, so it isn't repeated in full here): `POST /login` checks a password with scrypt (about 50 ms of CPU, deliberately), `GET /menu` needs a token and, with `LEAK=1`, keeps a line for every request it serves, `GET /stats` reports live heap and open sockets, and `/live` is a WebSocket endpoint with `POST /broadcast`.

**Done when** the server is in place.

## Step 2: the token pool
<!-- bite: 6f4bb453-4278-4091-8521-f134531e5ef1 -->

Create `pool.ts`:

```ts
// Log in N test customers once, before the load starts, and hand out their tokens in turn during it. The
// load then measures the menu, not the password hashing, and looks like N customers, not one.
export async function tokenPool(base: string, customers: number) {
  const tokens: string[] = [];
  for (let i = 0; i < customers; i++) {
    const r = await fetch(`${base}/login`, { method: "POST" });
    tokens.push((await r.json()).token);
  }
  let next = 0;
  return () => tokens[next++ % tokens.length];
}

// Open `n` WebSocket connections to /live and resolve once all are open. Each records when it got a message.
export async function connectMany(wsUrl: string, n: number) {
  const received: number[] = [];
  const sockets = await Promise.all(Array.from({ length: n }, () => new Promise<WebSocket>((ok, fail) => {
    const s = new WebSocket(wsUrl);
    s.onopen = () => ok(s);
    s.onerror = fail;
    s.onmessage = () => received.push(Date.now());
  })));
  return { received, close: () => sockets.forEach((s) => s.close()) };
}
```

**Done when** `pool.ts` exists.

## Step 3: logging in on every request
<!-- bite: c8cb5327-1fac-4148-8b22-043c99c95d5a -->

Make 20 menu requests, logging in before each, then 20 more using the token pool.

<details><summary>What you should see</summary>

Logging in each time: about 55 ms a request, almost all of it the password hash. From the pool: about 1 ms. A test that logs in on every iteration measures how fast the server hashes passwords and trips the login rate limit, and calls the result the menu's performance. In k6, make the tokens in `setup()`, which runs once before the virtual users start, and give each user one. Test login on its own, at the rate customers really log in.

</details>

**Done when** the pooled requests were more than five times faster.

## Step 4: a soak
<!-- bite: c3431556-db8a-4837-aac5-ed7b8778c94d -->

With `LEAK=1`, send 100 menu requests a second for 60 seconds using the pool, sampling live heap every 5 seconds.

<details><summary>What you should see</summary>

After 10 seconds, about half a megabyte more, which looks like noise. After 60, a few megabytes, climbing every sample, never falling. At that rate it's a couple of hundred megabytes an hour: a 512 MB container is `OOMKilled` in a few hours, every day, and restarts hide it. A real soak runs for hours at the normal peak and graphs memory, open connections, pool use, queue lengths and disk, looking for anything that only goes up.

</details>

![Live heap during the soak: after 10 seconds the growth is lost in noise; over 60 seconds it climbs in a straight line that, extended, reaches a 512 MB limit in hours](../../images/bt-soak.svg)

**Done when** the soak showed memory only going up.

## Step 5: 500 WebSockets
<!-- bite: 2cc0a1e0-6e61-48e0-b673-5b3b21c5706a -->

Open 500 WebSocket connections, check the server counts them, broadcast one order update, and time until all 500 have it.

<details><summary>What you should see</summary>

500 open, each costing some kilobytes of heap on the server, and the broadcast reaching all of them in well under a second on one machine. Real limits come from elsewhere: each connection holds a file descriptor (`ulimit -n`, often 1,024 by default), the load balancer must allow long-lived connections and its idle timeout must be longer than your ping interval, and with several copies of the server, a broadcast must reach connections on every copy, through Redis pub/sub or a broker, as [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]] warned. A WebSocket load test should also reconnect them all at once, which is what happens after every deploy.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py load-testing-3/typescript` runs the checks and checks this page still shows the same code. It needs Node and the `ws` package, and takes about two minutes.

**Done when** the broadcast reached all 500.

## Step 6: your turn
<!-- bite: c4656b1d-c543-4c13-8eff-1b5c1bee6517 -->

On your own, without the lab: plan a soak test for Mama Put's whole system before a long holiday weekend. Write the load, the duration, what you'd graph, and the pass mark for each graph.

<details><summary>What you should see</summary>

The load: the normal peak's arrival rate for each journey (menu, cart, order, tracking sockets), from a token pool of a few thousand test customers, against a staging copy sized like production. The duration: at least 8 hours, ideally 24 to cover any nightly jobs. Graphs and pass marks: p99 per endpoint stays within the SLO for the whole run (no upward drift); memory per service levels off within the first hour; database connections in use stay below the pool size and don't creep up; queue lengths and the outbox's unsent rows stay near zero; disk use grows no faster than logs and data you expect; no pod restarts. Any line that only goes up is a failure, even if it's still under its limit at the end.

</details>

**Done when** every graph has a pass mark.

## Check your understanding
<!-- bite: 4d89cfd3-8648-475a-bfd9-57219e159ec2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2d6ff94e" -->
   Why do soak tests run for hours instead of minutes?

   - [ ] to measure throughput more precisely
   - [x] some problems, like leaks and creeping pools, grow slowly and only show after hours of ordinary load
   - [ ] the database needs time to warm up
   - [ ] load generators are slow to start

   <details><summary>Answer</summary>

   A few megabytes an hour is invisible in five minutes and fatal in a day.

   </details>

2. <!-- q: exact id="1989694d" answer="8" -->
   A service leaks 60 MB an hour and starts at 32 MB in a container with a 512 MB limit. After about how many hours is it `OOMKilled`?

   <details><summary>Answer</summary>

   It has 512 − 32 = 480 MB of room; 480 ÷ 60 = 8 hours.

   </details>

3. <!-- q: mcq id="48a82e9a" -->
   Why make login tokens before a load test instead of logging in inside each virtual user's loop?

   - [ ] tokens expire
   - [x] the password hash is slow on purpose, so the test would measure hashing and hit the login rate limit instead of measuring the endpoints under test
   - [ ] k6 can't send POST requests
   - [ ] to save memory

   <details><summary>Answer</summary>

   Test login separately at its real rate; give the main test a pool of ready tokens.

   </details>

4. <!-- q: mcq id="73823a25" -->
   Mama Put runs 3 copies of the server, each holding some of the WebSocket connections. An order update is sent from the copy that handled the payment. What's needed for every watcher to get it?

   - [ ] nothing: WebSockets reach every copy
   - [x] the update published through something every copy listens to, such as Redis pub/sub or a broker, so each copy sends it to its own connections
   - [ ] sticky sessions
   - [ ] a bigger server

   <details><summary>Answer</summary>

   Each copy only knows its own connections. A shared channel fans the message out to all copies.

   </details>

5. <!-- q: open id="1a9e66b4" -->
   After every deploy, Mama Put's order-tracking screen freezes for about a minute, and the servers' CPU spikes. Explain what's likely happening with the WebSockets, and how you'd test and fix it.

   <details><summary>Answer</summary>

   A deploy closes every WebSocket, and every client reconnects at the same moment: thousands of handshakes, logins and "send me the current state" requests at once, a spike the servers weren't sized for, landing on the few new copies that are up first. Test it: open the normal number of connections, close them all, and measure how long until they're all back and receiving updates, and the CPU during that time. Fix it: clients reconnect with exponential backoff and jitter (not instantly), the server drains connections gradually on `SIGTERM` (closing them in batches, with a "reconnect" message), the first message after connecting is small, and rolling deploys replace a few copies at a time, as in [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]].

   </details>

## Before moving on
<!-- bite: 4def35ec-6596-4bef-9bce-af6388fa510c -->

That's the load-testing half of the section. The rest breaks Mama Put one feature at a time, in the ways real users do. [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]] starts with signing up twice at once, guessing passwords, and reset links.

## Related
<!-- bite: edfb9e38-0328-437e-a2d9-7bc62e622a7d -->

- [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]]: stress, spikes and the breakpoint.
- [[backend/14-production-engineering/06-profiling/index|Profiling]]: finding what a leak keeps.
- [[backend/02-networking-and-protocols/14-real-time-5/index|Real-Time 5]]: WebSockets across several servers.

## About this lesson
<!-- bite: 4acd11db-b788-462a-b9ca-cdbe44c4e923 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 3 of 3 on load testing, backend section 15. The token-pool section comes from the earlier single "Load and Performance Testing" lesson.
- **Checked (once run):** the lab runs `server.ts` as a child process with `--expose-gc` and `ws` 8.18.3, and asserts: 20 menu requests from a token pool are more than five times faster each than 20 that log in first; with `LEAK=1`, 100 requests a second for 60 seconds grow live heap by more than 1 MB and by more than three times the first 10 seconds' growth, with no sample falling more than 0.2 MB; 500 WebSocket connections are all counted by the server and all receive one broadcast within 1,000 ms. "About 55 ms", "about 1 ms" and "a couple of hundred megabytes an hour" are worked out, not measured. Step 6 is the learner's own and isn't in the lab.
