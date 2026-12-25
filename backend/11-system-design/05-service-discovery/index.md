---
id: 8d2be6cc-7ce0-443a-b30f-f633db49c4d3
---

# Service Discovery: Servers That Come and Go

**Service discovery is how a load balancer, or any client, finds the current addresses of a service's instances: each instance adds itself to a shared list and keeps renewing its entry, and the client re-reads the list as instances start, stop and die.**

## What service discovery is
<!-- bite: 12d5379c-244e-4ece-93d4-1de7d6e30963 -->

[[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]]'s balancer had its backends written into it. That's fine for three machines that never change. It isn't fine when instances start on new machines with new addresses at every deploy, when a busy afternoon adds three more and the evening removes them, or when one dies and is replaced somewhere else.

**Service discovery** keeps a live list instead. Each instance **registers** itself: "menu service, at 10.0.0.14:3000". It renews its entry with a **heartbeat** every second or so, and the entry has a **TTL**, so if the heartbeats stop, the entry runs out on its own. The balancer reads the list every half second and sends traffic to whatever is on it.

This lesson builds that registry in Redis, then watches the balancer follow a new instance, a clean stop and a crash.

## Before you start
<!-- bite: 3faba3b5-295c-4f0a-97e6-18126cad820d -->

You should have finished [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]] and know Redis sorted sets, or be ready to meet one here.

After this lesson you will be able to:

1. Explain registration, heartbeats and TTLs, and what each is for.
2. Build a registry where a dead instance removes itself.
3. Make a load balancer follow the registry.
4. Work out how long a crashed instance stays on the list, and what covers that gap.

## Where we stopped
<!-- bite: 50aea06d-e69a-47de-ab62-9524ed62a560 -->

`balancer.ts` has health checks and a fixed list of backends. Today it gains `update()`, which replaces the list while it runs, and we add `registry.ts` with `register`, `instances` and `follow`. The lab registers menu servers with a 3-second TTL and has the balancer re-read the list every 500 ms.

## Think of it like this
<!-- bite: a75e3748-a8b7-4196-b9e3-ffeb77de6aca -->

Mama Put has more cooks than kitchens now, and they move around. So there's a board by the door: each cook writes "Ada, kitchen 3, until 1:05" and, every twenty minutes, crosses it out and writes a later time. The waiter reads the board every few minutes and sends orders to whoever is on it.

A cook who goes home properly rubs her name off. A cook who faints in the storeroom just stops updating her time, and when 1:05 comes, the waiter ignores her name.

**Where the picture stops working.** Between the faint and 1:05, the waiter still sends orders to her kitchen. The board can't know she fainted; only the time running out tells it. Health checks, from [[backend/11-system-design/04-load-balancing-2/index|lesson 04]], are what notice sooner.

## Terms used in this lesson
<!-- bite: 37d0233b-972b-4bd7-b172-4d094f797b11 -->

1. **Service discovery**: This is finding the current addresses of a service's instances from a shared, live list.
2. **Registry**: This is the shared list itself. Here it's a Redis sorted set; Consul, etcd and Kubernetes are common real ones.
3. **Register and deregister**: An instance registers to add its address to the list, and deregisters to remove it on a clean stop.
4. **Heartbeat**: This is a small message an instance sends regularly to say it's still alive, here renewing its entry.
5. **TTL (time to live)**: This is how long an entry stays valid without being renewed.
6. **Sorted set**: This is a Redis set where every member has a number, its score, and members can be read by score range.

## Step 1: the registry
<!-- bite: 79465cb6-81ec-444d-96b0-2aa2a515abd2 -->

Create `registry.ts`:

```ts
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;

// The list of a service's instances is one Redis sorted set: each member is an instance's address, and its
// score is the time its entry runs out. Heartbeats push that time forward, so nobody has to delete a dead
// instance: it stops beating, and its entry runs out on its own.
export async function register(r: Redis, service: string, url: string, ttlMs: number) {
  const beat = () => r.zAdd(`svc:${service}`, { score: Date.now() + ttlMs, value: url });
  await beat();
  const timer = setInterval(beat, ttlMs / 3);
  return {
    // A clean shutdown: stop beating and take the entry off the list at once.
    async stop() { clearInterval(timer); await r.zRem(`svc:${service}`, url); },
    // A crash: the process just stops beating, and nothing else happens.
    crash() { clearInterval(timer); },
  };
}

// The instances whose entries haven't run out yet, tidying away the ones that have.
export async function instances(r: Redis, service: string) {
  const now = Date.now();
  await r.zRemRangeByScore(`svc:${service}`, "-inf", now);
  return r.zRangeByScore(`svc:${service}`, now, "+inf");
}

// Read the list every `everyMs` and hand it to `update`, the balancer's, so the balancer follows the instances
// as they come and go. Returns a function that stops following.
export function follow(r: Redis, service: string, everyMs: number, update: (urls: string[]) => void) {
  const read = async () => update((await instances(r, service)).sort());
  read();
  const timer = setInterval(read, everyMs);
  return () => clearInterval(timer);
}
```

1. **`register`** adds the address with a score of "now + TTL" and renews it every third of the TTL, so two missed heartbeats in a row still leave it on the list.
2. **`stop`** removes the entry at once. Call it on `SIGTERM`, before draining.
3. **`crash`** does nothing but stop the heartbeat, which is all a dead process can do.
4. **`instances`** reads the members whose time hasn't run out, and tidies away those whose has.

The scores are times from each machine's clock, so the machines' clocks need to agree to within much less than the TTL, which NTP gives you.

**Done when** `registry.ts` exists.

## Step 2: a balancer whose list can change
<!-- bite: 32b8e6c5-c693-4220-8784-7eb78d884156 -->

Add `update` to the balancer from [[backend/11-system-design/03-load-balancing-1/index|lesson 03]], and answer `503` when the list is empty:

```ts
  // Replace the list of backends, keeping the counts of the ones that stay.
  function update(urls: string[]) {
    const known = new Map(backends.map((b) => [b.url.href, b]));
    const next = urls.map((u) => known.get(new URL(u).href) ?? { url: new URL(u), active: 0, served: 0 });
    backends.splice(0, backends.length, ...next);
  }
```

`follow(r, "menu", 500, lb.update)` then keeps the balancer's list in step with the registry. The balancer starts with no backends at all.

**Done when** the balancer starts empty and fills from the registry.

## Step 3: a new instance
<!-- bite: 42fb1b30-fa63-46c1-a49d-fd5b345c3b50 -->

Register two menu servers, start the balancer following the list, then start and register a third. Time how long until a request through the balancer reaches it.

<details><summary>What you should see</summary>

About 500 ms at most, one poll. Nobody edited the balancer. On a busy day, the platform starts more instances and they get traffic as soon as they register, which is what autoscaling relies on.

</details>

![The registry as a sorted set of addresses with expiry times; instances renew their entries, and the balancer re-reads the list every 500 ms](../../images/bs-registry.svg)

**Done when** the new instance answered within a second.

## Step 4: a clean stop and a crash
<!-- bite: f62d4f55-6b2f-42a0-8454-209989122a71 -->

Register two entries. Stop one cleanly, then make the other "crash" and time how long each stays on the list.

<details><summary>What you should see</summary>

The clean stop is gone at once. The crash stays on the list for between 2 and 3 seconds: its last heartbeat set its time to "now + 3 s", and that heartbeat was up to a third of the TTL before the crash.

</details>

![A clean stop leaves the list at once; after a crash the entry stays until its time runs out, between 2 and 3 seconds later, and the balancer notices on its next read](../../images/bs-leave-list.svg)

**Done when** the clean stop left at once and the crash within the TTL.

## Step 5: the gap after a crash
<!-- bite: 4ade6679-e4c5-4157-9720-600d5db44d7c -->

Run two menu servers behind the following balancer, crash one (stop its heartbeat and close it), and keep sending requests until the entry has run out.

<details><summary>What you should see</summary>

Dozens of failures, about every other request, for up to 3.5 seconds (the TTL plus one poll), then none. The registry only learns of a crash when the time runs out. That's why real setups use both: the registry says which instances exist, and the balancer's health checks or a retry from [[backend/11-system-design/04-load-balancing-2/index|lesson 04]] cover the seconds after one dies.

</details>

A shorter TTL closes the gap but means more heartbeats, and an instance that pauses for a moment (a long garbage collection, a busy machine) drops off the list and comes back. A few seconds to a few tens of seconds is usual.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py service-discovery/typescript` starts a throwaway Redis, runs the checks, and checks this page still shows the same code.

**Done when** you've seen the failures stop once the entry ran out.

## Step 6: your turn
<!-- bite: 07a5c5bd-5cc9-4d58-b423-c96dc6365db0 -->

On your own, without the lab: you'll rarely build a registry. Read how one of these does the same three jobs (register, heartbeat or health, read the list), and write one sentence for each: DNS, Consul, and a Kubernetes Service.

<details><summary>What you should see</summary>

**DNS**: a name like `menu.internal` returns several addresses; entries are changed by whoever runs the DNS, the TTL is how long clients may cache an answer, and many clients cache it longer, so DNS is slow to follow change. **Consul**: instances register with a local agent that runs health checks and removes failing ones; clients ask over HTTP or DNS. **Kubernetes Service**: the platform itself knows which pods are running and passing their readiness check, and keeps the Service's list of endpoints up to date; your code just calls `http://menu`, and nobody registers by hand. This lesson's registry is the Consul idea with Redis as the store.

</details>

**Done when** you have a sentence for each.

## Check your understanding
<!-- bite: 181d63f5-f97e-4c97-b591-15a8eb85b23d -->

Try each one before you open the answer.

1. <!-- q: mcq id="87201d75" -->
   Why does an instance's entry have a TTL, instead of the instance deleting it when it stops?

   - [ ] Redis can't delete members of a sorted set
   - [x] a crashed instance can't delete anything, so its entry has to run out on its own
   - [ ] to save memory
   - [ ] so the balancer reads the list less often

   <details><summary>Answer</summary>

   A clean stop does deregister. The TTL is for the stops that aren't clean: a crash, a lost machine, a cut network. Nothing would ever remove those entries otherwise.

   </details>

2. <!-- q: exact id="03796ddd" answer="12" -->
   Entries have a TTL of 10 seconds and the balancer re-reads the list every 2 seconds. An instance crashes right after a heartbeat. At most how many seconds until the balancer stops sending it traffic, if it has no health checks?

   <details><summary>Answer</summary>

   The entry runs out 10 seconds after the last heartbeat, and the balancer can take up to 2 more seconds to read the list again: 12.

   </details>

3. <!-- q: mcq id="a3adc4fd" -->
   Heartbeats are sent every third of the TTL. What does that buy?

   - [ ] faster registration
   - [x] an instance can miss a heartbeat or two without falling off the list
   - [ ] the balancer notices crashes three times faster
   - [ ] fewer writes to Redis

   <details><summary>Answer</summary>

   One late or lost heartbeat still leaves time on the entry. Renewing only as often as the TTL would drop instances on every small delay.

   </details>

4. <!-- q: mcq id="245611ff" -->
   Mama Put's servers find the payment service through DNS. The payment service moves to new machines, and for 20 minutes some servers keep calling the old addresses. What's the most likely cause?

   - [ ] DNS can't hold more than one address
   - [x] the servers or their libraries cached the old DNS answer for longer than the change took
   - [ ] the payment service didn't send heartbeats
   - [ ] the load balancer was using round robin

   <details><summary>Answer</summary>

   DNS answers are cached by resolvers, operating systems and often by the client library for its whole life. Discovery that relies on DNS follows change slowly. Short TTLs help, and so does a registry or platform that clients read directly.

   </details>

5. <!-- q: open id="8da153bb" -->
   During a network problem, Redis can't be reached for 15 seconds. The registry's TTL is 5 seconds. Describe what happens to the balancer's list, to traffic, and how you'd make the balancer safer against this.

   <details><summary>Answer</summary>

   Heartbeats fail, so every entry's time runs out, and when Redis comes back (or if the balancer can still read a replica) the list is empty or nearly so: the balancer has no backends and answers `503` to everything, even though every instance is fine. The safer rule is that a failed read of the registry changes nothing: keep the last good list when `instances` throws, and never replace a list of many with an empty one without a check, such as requiring health checks to fail too. Real systems do the same: Kubernetes keeps endpoints when its control plane is unreachable, and Envoy keeps the last configuration it got. The registry tells you about change; it shouldn't be able to switch everything off.

   </details>

## Before moving on
<!-- bite: 60b45539-49b0-4986-b82d-7956a735a5a7 -->

The first five lessons spread one service over many copies. The next four change the shape of the service itself. [[backend/11-system-design/06-cqrs-1/index|CQRS 1]] starts with a screen whose query has grown slow because the tables are shaped for writing orders, not reading them, and gives that screen a table of its own.

## Related
<!-- bite: c249bcb4-c586-44ed-9116-dd3d723f35b3 -->

- [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]]: health checks, which notice a crash before the TTL does.
- [[backend/09-caching/01-redis-1/index|Redis 1]]: keys with expiry.
- [[architecture/04-distributed-systems/09-coordination-services|Coordination Services]]: etcd, ZooKeeper and Consul.

## About this lesson
<!-- bite: 219be856-f972-4cdf-939c-89e5c1635aca -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 11.
- **Checked (once run):** the lab runs menu servers and a round-robin balancer in one Node process against a throwaway Redis with `redis` 6.3.1, with a TTL of 3,000 ms and a poll every 500 ms, and asserts: a newly registered instance answers through the balancer within 1,000 ms; a clean stop leaves the list within 100 ms; a crash leaves it between about 1,900 and 3,200 ms; after a crash, at least one request fails and the last failure is within 3,700 ms. "Dozens of failures" is worked out, not measured. Step 6 is the learner's own and isn't in the lab.
