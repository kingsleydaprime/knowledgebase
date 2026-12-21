---
id: 525d6f37-bd43-4ac8-b5a0-95c81422d4e4
---

# Deployment Strategies 2: Blue-Green

**A blue-green deployment runs two complete copies of the app, blue (the live version) and green (the new one), checks green while nobody uses it, then switches every customer to green in one step, keeping blue running so switching back is one step too.**

## What a blue-green deployment is
<!-- bite: 3820104e-5f51-4f93-86b6-17c4410eda6c -->

A rolling deploy mixes v1 and v2 for most of the deploy, and going back means rolling again. What if v2 could be started and checked in full before any customer touched it, and the switch were a single step either way?

That's **blue-green**. Blue is what customers use today. You start green, the new version, beside it, with as many instances as blue. You check green directly, on its own address. Then you point the proxy at green: every new request goes there at once. Blue keeps running, untouched. If v2 misbehaves, you point the proxy back at blue, and in milliseconds everyone is on v1 again. When you're sure about green, you stop blue, and the next deploy goes to the colour that's now free.

The price: for the whole deploy you run two complete copies, and both copies share one database, which is where the hard part hides.

## Before you start
<!-- bite: 76c66a13-72dc-4ddc-8663-3259e66e09d5 -->

You should have finished [[devops/05-ci-cd/10-deployment-strategies-1/index|Deployment Strategies 1]]. The lab is TypeScript and needs only Node.

After this lesson you will be able to:

1. Do a blue-green deploy, and switch back in one step.
2. Stop a broken green before any customer reaches it.
3. Say what blue-green costs, and why the database makes it hard.
4. Set it up on a VPS with two containers and nginx.

## Where we stopped
<!-- bite: 9f749751-c4b6-40be-ac92-eb92485882a8 -->

Recreate failed about 50 requests; rolling failed none but mixed v1 and v2 for about 2 seconds. Today `blue-green.ts` uses the same `app.ts`, `proxy.ts` and `client.ts` to start a whole green, check it, and flip.

## Think of it like this
<!-- bite: 6214f5e3-e630-4c0f-9c3b-8f01fa9b43b6 -->

Mama Put runs two kitchens side by side. Today's customers are served from the blue kitchen. In the green kitchen, the new recipe is cooked and tasted by the staff while no customer is there. When it tastes right, the waiters are told: from now on, every order goes to green. Blue's fire stays on. If a customer complains, the waiters are told: back to blue.

**Where the picture stops working.** Two kitchens can each have their own pantry. Two versions of an app almost always share one database, so whatever green writes, blue must still be able to read after you switch back.

## Terms used in this lesson
<!-- bite: e74c30c7-cf32-47c5-bf77-489860cd6519 -->

1. **Blue**: This is the copy customers use now.
2. **Green**: This is the new copy, started beside blue and checked before it gets any customers.
3. **Flip**: This is pointing the proxy from one colour to the other, for every new request at once.
4. **Smoke test**: This is a quick check of the new copy on its own address before the flip: does it start, does the health check pass, does one real order work.
5. **Expand and contract**: This is changing a database in steps that both versions can live with: add the new column, move the code, then remove the old one.

## Step 1: blue-green in code
<!-- bite: 093188a6-5530-486f-b3cc-8f8a972515cc -->

Create `blue-green.ts`:

```ts
import { startApp, type App } from "./app.ts";
import type { Proxy } from "./proxy.ts";

// Point the proxy at one colour: every new request goes there, at once.
export const flip = (p: Proxy, to: App[]) => p.set(to.map((a) => ({ url: a.url, weight: 1 })));

// Blue-green: start the whole of green beside blue, check every green instance before any customer reaches it,
// then flip. Blue keeps running, so going back is the same single flip. A green that fails its check is
// stopped, and customers never see it. `start` is how an instance is started; the lab swaps it for a broken one.
export async function blueGreen(p: Proxy, blue: App[], version: string, bootMs: number,
                                check: (a: App) => Promise<boolean>, start = startApp) {
  const green = await Promise.all(blue.map(() => start(version, bootMs)));
  for (const g of green) {
    if (!(await check(g))) {
      await Promise.all(green.map((a) => a.stop()));
      throw new Error(`green failed its check at ${g.url}; blue is still live`);
    }
  }
  flip(p, green);
  return green;
}
```

Green's 3 instances boot together, so the deploy takes one boot time, not three. The check calls each green instance on its own address: customers only reach green through the proxy, and the proxy doesn't point there yet.

**Done when** `blue-green.ts` exists.

## Step 2: the flip, under traffic
<!-- bite: 0c952ec1-1736-4491-a8d6-a19de15158c1 -->

With customers sending a request every 20 ms, deploy v2 with `blueGreen`.

<details><summary>What you should see</summary>

None fail, and after the first `v2` answer there's no `v1` at all: every customer moved at the same moment. Compare rolling, where v1 kept answering for about 2 seconds after v2 first did.

</details>

![Blue-green: green is started and checked beside blue, then the proxy flips every request at once](../../images/dp-blue-green.svg)

**Done when** none failed and nothing answered v1 after the flip.

## Step 3: going back
<!-- bite: 3cbfd51b-a0ee-4dd0-a4ca-7e16785911b1 -->

After the deploy, flip the proxy back to blue and time how long until a customer gets `v1`.

<details><summary>What you should see</summary>

Under 100 ms: one change to the proxy. Blue was never stopped, so it's warm and ready. Going back with rolling or recreate means deploying v1 again: at least one boot time, 1 second here, often minutes in real life, while v2's bug keeps hurting customers.

</details>

**Done when** you got `v1` back in under 100 ms.

## Step 4: a broken green
<!-- bite: d7a0a721-beb5-49c2-93da-910b408f73d9 -->

Deploy a green whose every instance answers `500`, with customers still ordering.

<details><summary>What you should see</summary>

The check fails on the first green instance, green is stopped, and the deploy throws "green failed its check; blue is still live". Every customer answer was a working `v1`. The broken version never got a single customer request, because nothing pointed at it.

</details>

**Done when** the deploy failed and customers saw only v1.

## Step 5: what it costs
<!-- bite: 37b2f0c7-a23d-48ba-a571-3f5e21a8bfc5 -->

During a blue-green deploy, blue and green both run in full: for 3 instances, 6 at the busiest moment, against 4 for rolling and 3 for recreate. On one VPS that's twice the memory for a while. In the cloud it's twice the servers until blue is stopped.

![Instances running at the busiest moment of a deploy, for 3 instances of the app: recreate 3, rolling 4, blue-green 6](../../images/dp-peaks.svg)

**Done when** you can say how many instances a blue-green deploy of 5 needs at its peak.

## Step 6: the database catch
<!-- bite: 1c9847e3-dd27-4416-bcb7-2a3701613ced -->

Blue and green share one database. Say v2 renames the `price` column to `amount` and its migration runs before the flip. Blue, still live, asks for `price`, and every order fails. You flip to green; then v2 has a bug, so you flip back to blue, and blue still can't find `price`. The one-step rollback is gone.

Every database change in a blue-green world must work for both colours at once. That's **expand and contract**: release 1 adds `amount` beside `price` and writes both; release 2 reads `amount`; release 3, after blue is gone for good, removes `price`. [[backend/13-cloud-and-infrastructure/07-ci-cd-2/index|CI/CD 2]] in the backend subject does exactly this, with four releases and no errors.

**Done when** you can say why a migration that drops a column breaks the switch back.

## Step 7: two colours on a VPS
<!-- bite: ad5322fb-31e8-4deb-988d-48b34d9d4f4d -->

Run both colours as containers on different ports, and let nginx point at one:

```yaml
# compose.yaml: one service per colour; the image tag says which version each one runs
services:
  app-blue:
    image: ghcr.io/mamaput/api:${BLUE_TAG}
    ports: ["127.0.0.1:3001:3000"]
  app-green:
    image: ghcr.io/mamaput/api:${GREEN_TAG}
    ports: ["127.0.0.1:3002:3000"]
```

Each colour listens only on `127.0.0.1`, so customers can reach it only through nginx.

**Done when** both colours can run at once on their own ports.

## Step 8: the nginx switch
<!-- bite: 4049091b-ef44-4318-b66e-db42cb472153 -->

nginx sends `location /` to `proxy_pass http://mama_put;`, and one small file says where `mama_put` is. `switch.sh` rewrites that file and reloads nginx, which keeps every open connection:

```sh
#!/bin/sh
# switch.sh green|blue: point nginx at one colour, after checking it answers
set -eu
port=$([ "$1" = green ] && echo 3002 || echo 3001)
curl -fsS "http://127.0.0.1:$port/health" >/dev/null   # never flip to a colour that isn't answering
echo "upstream mama_put { server 127.0.0.1:$port; }" | sudo tee /etc/nginx/conf.d/mama-put-upstream.conf >/dev/null
sudo nginx -t && sudo nginx -s reload
echo "live: $1"
```

A deploy: `GREEN_TAG=v2 docker compose up -d app-green`, smoke-test `http://127.0.0.1:3002`, then `./switch.sh green`. Going back: `./switch.sh blue`. The next release goes to blue.

**Done when** you can name the command that flips and the one that flips back.

## Step 9: your turn
<!-- bite: a35f9a20-086b-476f-8376-1aa194f4ef18 -->

On your own, without the lab: Mama Put's v2 adds a `delivery_note` column to orders and starts writing it. Plan the blue-green deploy so that flipping back to v1 after an hour still works.

<details><summary>What you should see</summary>

Before the deploy, run a migration that only adds `delivery_note`, nullable, with no default that v1 would trip on. v1 ignores a column it doesn't know, so blue keeps working. Start green (v2), smoke-test, flip. If you flip back, v1 runs fine; the notes written in that hour stay in the column, unused until v2 returns. Only drop or rename anything in a later release, once blue is gone for good.

</details>

**Done when** your plan has the migration before the flip and nothing removed.

## Check your understanding
<!-- bite: 8b998a46-5090-4631-8b16-84460c5dd21b -->

Try each one before you open the answer.

1. <!-- q: mcq id="4a8c2e61" -->
   v2 is live after a blue-green flip, and its checkout starts failing. What's the fastest way back?

   - [ ] Redeploy v1 with a rolling update
   - [x] Flip the proxy back to blue, which is still running
   - [ ] Restart green
   - [ ] Roll back the database

   <details><summary>Answer</summary>

   Blue was never stopped, so one change to the proxy sends everyone back to v1 in milliseconds.

   </details>

2. <!-- q: exact id="b6d1f093" answer="10" -->
   Mama Put runs 5 instances. How many are running at the busiest moment of a blue-green deploy?

   <details><summary>Answer</summary>

   All of blue and all of green: 5 + 5 = **10**.

   </details>

3. <!-- q: mcq id="91c7e4b2" -->
   Before the flip, v2's migration drops the `phone` column. What happens?

   - [ ] Nothing: blue doesn't use migrations
   - [x] Blue, still live, fails on every query that reads `phone`, and flipping back to it can't help
   - [ ] Green fails its smoke test
   - [ ] nginx refuses to reload

   <details><summary>Answer</summary>

   Both colours share the database. Removing anything blue uses breaks blue at once, and breaks the way back. Drop it in a later release, once blue is gone.

   </details>

4. <!-- q: mcq id="d3e05a78" -->
   Why does the lab check each green instance on its own address, not through the proxy?

   - [ ] It's faster
   - [x] The proxy still points at blue, so a request through it would test blue, not green
   - [ ] Green has no proxy
   - [ ] The proxy can't reach green

   <details><summary>Answer</summary>

   Until the flip, customers, and anything going through the proxy, reach blue. Checking green directly is what lets you find a broken green before any customer can.

   </details>

## Before moving on
<!-- bite: b4f928fe-9f25-4bc1-ab84-0ccf6fac961a -->

Blue-green moves every customer at once and goes back in one step, at the cost of two full copies during the deploy and database changes both colours can live with. But the flip still sends everyone to v2 at once. If v2 has a bug only real traffic finds, every customer meets it. The next lesson sends v2 a small share first.

**Next:** [[devops/05-ci-cd/12-deployment-strategies-3/index|Deployment Strategies 3: Canary and Feature Flags]]: a tenth of the traffic first, and features turned on per user.

---

## Related
<!-- bite: c30aba9e-ee39-4509-9871-4cfa7f2699d8 -->

- [[devops/05-ci-cd/10-deployment-strategies-1/index|Deployment Strategies 1]]: recreate and rolling.
- [[backend/13-cloud-and-infrastructure/07-ci-cd-2/index|CI/CD 2]]: expand and contract, measured.
- [[devops/04-vps/vps-deployment-reference|VPS deployment reference]]: nginx and Docker Compose on the server.

## About this lesson
<!-- bite: ed572fec-e8a7-43bf-a718-d2b3e1753905 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". The VPS steps haven't been run either.
- **Level:** intermediate. DevOps CI/CD, part 2 of 3 on deployment strategies.
- **Checked (once run):** the lab asserts: a blue-green deploy under traffic fails none and answers no v1 after the first v2; flipping back answers v1 in under 100 ms; a green that answers 500 fails its check, the deploy throws, and every customer answer is a working v1. The peaks of 3, 4 and 6 instances are worked out and asserted by `scripts/diagrams/devops_deploy.py`.
