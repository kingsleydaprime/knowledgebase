---
id: 8453efe9-f6db-490b-9b59-df328fc5fb4a
---

# Deployment Strategies 3: Canary and Feature Flags

**A canary deployment sends a small share of real traffic, such as 10%, to the new version first and watches its errors, so a bad release hurts a few customers and is taken out before it reaches the rest; a feature flag does the same for one feature inside a running version, turned on per user.**

## What canaries and feature flags are
<!-- bite: 61b3a56e-5f55-42a2-916b-c86fdd005f41 -->

Blue-green moves every customer to v2 at once. Some bugs only show up with real customers, real data and real phones. What if v2 met a tenth of the customers first?

A **canary** does that. The proxy sends 10% of requests to v2 and 90% to v1. You watch v2's error rate and speed beside v1's. If v2 is worse, you set its share to 0 and only that 10% was hurt, for only as long as you watched. If it's fine, you raise the share step by step: 10%, 25%, 50%, 100%.

A **feature flag** moves the same idea inside the code. v2 ships with the new checkout switched off. A flag service, or a few lines of code, turns it on for 10% of users, each user always getting the same answer. Deploying the code and releasing the feature become two separate steps, and turning a feature off needs no deploy at all.

## Before you start
<!-- bite: 9340a4d2-6d0b-45e6-baaf-486a187dedb7 -->

You should have finished [[devops/05-ci-cd/11-deployment-strategies-2/index|Deployment Strategies 2]]. The lab is TypeScript and needs only Node.

After this lesson you will be able to:

1. Send an exact share of traffic to a new version.
2. Take a broken canary out by its error rate, and count what it cost.
3. Turn a feature on for a share of users so each user always sees the same thing.
4. Choose between recreate, rolling, blue-green, canary and feature flags.

## Where we stopped
<!-- bite: 80555a1f-7734-4e2f-bbfc-f28118df4f92 -->

Blue-green flipped every customer at once and back in under 100 ms. Today `canary.ts` gives a new instance a weight in the same `proxy.ts`, and `flags.ts` decides per user whether a feature is on.

## Terms used in this lesson
<!-- bite: 5655a9b5-b525-43b0-8f83-7d195fa02cda -->

1. **Canary**: This is a new version that gets a small share of real traffic first. The name comes from the canaries miners took underground to warn them of gas.
2. **Weight**: This is a backend's share of the traffic in the proxy. Weights 90 and 10 send 9 of every 10 requests to the first.
3. **Error rate**: This is failed requests ÷ all requests, for one version.
4. **Feature flag**: This is a switch in the code that turns one feature on or off without a deploy.
5. **Bucket**: This is a number from 0 to 99 worked out from a user's id, always the same for that user. A flag at 10% is on for buckets 0 to 9.

## Step 1: a canary in code
<!-- bite: 2722aa5d-9468-489f-a378-0f305647c3d3 -->

Create `canary.ts`:

```ts
import type { App } from "./app.ts";
import type { Proxy } from "./proxy.ts";

// Canary: the new version gets `percent` of the requests; the stable instances share the rest.
export function canary(p: Proxy, stable: App[], next: App, percent: number) {
  const each = (100 - percent) / stable.length;
  p.set([...stable.map((a) => ({ url: a.url, weight: each })), { url: next.url, weight: percent }]);
}

// The check: the canary's error rate in what customers got. Over the limit, it's taken out at once.
export function judge(p: Proxy, stable: App[], answers: string[], version: string, limit = 0.01) {
  const mine = answers.filter((a) => a.startsWith(version));
  const rate = mine.filter((a) => a.endsWith("FAIL")).length / mine.length;
  if (rate > limit) p.set(stable.map((a) => ({ url: a.url, weight: 1 })));
  return rate;
}
```

With 3 stable instances and a 10% canary, the weights are 30, 30, 30 and 10. The proxy's weighted round robin turns that into exactly 10 of every 100 requests for the canary.

**Done when** `canary.ts` exists.

## Step 2: exactly a tenth
<!-- bite: 6394bc8e-9c4d-4369-a4e9-a2bb6bbd9be4 -->

Send 1,000 requests through a 10% canary.

<details><summary>What you should see</summary>

Exactly 100 answered `v2`. Real proxies pick at random, so you'd see about 100, a few more or fewer; this one counts in turn, so it's exact. Either way, 1 in 10 customers meet v2.

</details>

**Done when** v2 answered 100.

## Step 3: a broken canary
<!-- bite: ba585943-664d-4f5e-bf85-31b99fe59205 -->

Make v2 answer every request with a `500`. Send 200 requests through the 10% canary, judge it, then send 800 more. Then send 200 straight to v2, as a full rollout would.

<details><summary>What you should see</summary>

The canary's error rate is 1, every one of its requests: far over the 1% limit, so it's taken out. In all 1,000 requests, 20 failed: the canary's 10% of the first 200. The full rollout failed all 200 of its 200. The canary didn't stop the bug from reaching customers; it stopped it reaching most of them.

</details>

![A broken v2 as a 10% canary, checked after 200 requests: 20 failed, against 200 for a full rollout](../../images/dp-canary.svg)

**Done when** you've counted 20 against 200.

## Step 4: a feature flag in code
<!-- bite: 26d0ddc3-523d-4a79-b2ef-c265c746076a -->

Create `flags.ts`:

```ts
// Is this feature on for this user? Each user hashes to a bucket from 0 to 99, the same one every time, so a
// user never flips between old and new from one page to the next, and raising the percent only adds users.
export function isOn(feature: string, userId: string, percent: number) {
  return bucket(`${feature}:${userId}`) < percent;
}

// FNV-1a, 32 bits: a fast hash that spreads similar ids like user-1 and user-2 far apart.
export function bucket(key: string) {
  let h = 0x811c9dc5;
  for (const ch of key) {
    h ^= ch.charCodeAt(0);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h % 100;
}
```

The feature's name goes into the hash with the user id, so a user in the first 10% for one feature isn't in the first 10% for every feature.

**Done when** `flags.ts` exists.

## Step 5: rolling out a flag
<!-- bite: 54aef7eb-c1c7-43a9-9917-19feee0b1ce8 -->

Check `new-checkout` for users `user-1` to `user-1000` at 10% and at 50%.

<details><summary>What you should see</summary>

107 users at 10%, 509 at 50%: close to a tenth and a half, as a hash gives. Every one of the 107 is among the 509, because raising the percent only adds buckets. And each user gets the same answer every time, so nobody's checkout changes from one page to the next. `user-1` is in bucket 63: they'll see it from 64%.

</details>

![The new checkout flag for 1,000 users: on for 107 at 10% and 509 at 50%](../../images/dp-flags.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py deployment-strategies-3/typescript` runs the checks and checks this page still shows the same code. It needs no services.

**Done when** you've counted both and seen the 107 inside the 509.

## Step 6: choosing a strategy
<!-- bite: 77f47213-a39f-44ac-a948-c43fd9e38e23 -->

| Strategy | Errors while deploying | Old and new mixed | Peak servers | Going back |
|---|---|---|---|---|
| Recreate | yes, for the boot time | no | same | redeploy |
| Rolling | no | yes, most of the deploy | +1 | redeploy |
| Blue-green | no | no | double | one flip |
| Canary | only the canary's share, if broken | yes, on purpose | +1 or more | weight to 0 |
| Feature flag | none from the deploy | yes, per user, on purpose | same | flag off |

Recreate suits internal tools that can be down. Rolling is the everyday default, and what Kubernetes does. Blue-green suits releases you want switched all at once with a fast way back. Canary suits busy services where you want real traffic to test a release. Feature flags suit big features you want to release, or take back, without a deploy. Many teams use two together: rolling or blue-green for the code, flags for the features.

**Done when** you can pick one for a given service and say why.

## Step 7: your turn
<!-- bite: 2a90f113-cca7-4d5c-9144-10e3834d3eaf -->

On your own, without the lab: Mama Put's new payment provider goes live next week. Payments fail rarely, but each failure loses an order. Plan the release with the strategies from these three lessons.

<details><summary>What you should see</summary>

Ship the code with the new provider behind a feature flag, off, using a normal rolling or blue-green deploy: nothing changes for customers. Turn the flag on for staff accounts first, then 1% of customers, and watch the payment failure rate beside the old provider's. Raise it to 10%, 50%, 100% over days, each step only if the rate holds. If it gets worse, turn the flag off: every customer is back on the old provider in seconds, with no deploy. Keep the old provider's code until the new one has run at 100% for a while.

</details>

**Done when** your plan has the flag, the steps, and what makes you turn it off.

## Check your understanding
<!-- bite: 4a9974ea-a812-47d1-ac22-05d22f5532f0 -->

Try each one before you open the answer.

1. <!-- q: exact id="5c0e8f27" answer="40" -->
   A canary has weight 5 and two stable backends have weight 95 between them. Out of 800 requests, how many reach the canary?

   <details><summary>Answer</summary>

   The canary's share is 5 ÷ (5 + 95) = 0.05, and 0.05 × 800 = **40**.

   </details>

2. <!-- q: exact id="a2f6b318" answer="15" -->
   A broken v2 runs as a 5% canary for 300 requests before it's taken out. Every v2 request fails. How many requests failed?

   <details><summary>Answer</summary>

   0.05 × 300 = **15**. A full rollout would have failed all 300.

   </details>

3. <!-- q: mcq id="7e4d1c90" -->
   Why does `isOn` hash the user id instead of choosing at random on each request?

   - [ ] Hashing is faster than random numbers
   - [x] So the same user always gets the same answer, instead of the feature appearing and disappearing between pages
   - [ ] So the feature reaches exactly 10%
   - [ ] So no user ever gets the feature

   <details><summary>Answer</summary>

   A user's bucket is fixed, so their experience is steady, and raising the percent only adds users.

   </details>

4. <!-- q: mcq id="0b9a5e36" -->
   A team wants to release a new search page and be able to take it back without a deploy. Which fits best?

   - [ ] Recreate
   - [ ] Rolling
   - [ ] Blue-green
   - [x] A feature flag

   <details><summary>Answer</summary>

   With a flag, the code is already deployed; turning the page on or off is a setting change, per user if you like.

   </details>

## Before moving on
<!-- bite: 4d2d35bc-4783-4930-bbe1-53e82489ab0f -->

You can now measure all five ways of shipping a change and choose between them: recreate's gap, rolling's mix, blue-green's flip, a canary's share and a flag's switch. A pipeline that ships like this holds the keys to production, so the next lesson locks it down.

**Next:** [[devops/05-ci-cd/13-pipeline-security|Securing the Pipeline]]: least privilege, OIDC, and the supply chain.

---

## Related
<!-- bite: cbde6cb5-b90d-4f55-b957-472d838b0125 -->

- [[devops/05-ci-cd/11-deployment-strategies-2/index|Deployment Strategies 2]]: blue-green.
- [[backend/13-cloud-and-infrastructure/10-service-mesh-2/index|Service Mesh 2]]: a canary split by a mesh on Kubernetes.
- [[devops/11-delivery-and-advanced/index|Delivery and Advanced]]: GitOps and progressive delivery tools such as Argo Rollouts.

## About this lesson
<!-- bite: b745169c-519d-4992-bc0d-359f4eb2c52d -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. DevOps CI/CD, part 3 of 3 on deployment strategies.
- **Checked (once run):** the lab asserts: a 10% canary gets exactly 100 of 1,000 requests; a canary answering 500 has an error rate of 1 after 200 requests, is taken out, and 20 of 1,000 fail in all against 200 of 200 for a full rollout; `new-checkout` is on for 107 of 1,000 users at 10% and 509 at 50%, every one of the 107 among the 509. The same counts, and user-1's bucket of 63, are worked out and asserted by `scripts/diagrams/devops_deploy.py`.
