---
id: 27d6b332-01a1-43df-8a05-b29d5c8c0aec
---

# Versioning: Changing an API Without Breaking Its Clients

**Versioning an API means you can make a breaking change for new clients while the old clients, which you can't update, keep working until they've moved.**

## What API versioning is
<!-- bite: 8280091e-4860-45fb-8442-92845afcc02a -->

Once an app is in people's pockets, you don't control when it updates. Some phones run last year's Mama Put app for months. If the API changes the shape they expect, those phones break, and you can't fix them from your side.

So most changes are made in a way that can't break anyone. For the few that must break, you publish a new **version** next to the old one. Old clients keep calling `/v1/`, new ones call `/v2/`, and the backend serves both from the same data. Then you tell every v1 caller it's going, wait until they've moved, and switch v1 off.

This lesson does that whole cycle for one real Mama Put change.

## Before you start
<!-- bite: 7469495f-8ba1-443a-a373-01b183f8a740 -->

You should have finished [[backend/03-api-engineering/02-rest-resources-2/index|REST Resources 2]]: `api/` has orders with problem+json errors.

After this lesson you will be able to:

1. Tell a breaking change from a safe one.
2. Choose where the version goes: the URL, a header, or a query parameter.
3. Serve two versions from one stored order.
4. Retire a version with the `Deprecation`, `Sunset` and `Link` headers, and know who still calls it.

## Where we stopped
<!-- bite: f44778a6-e10e-46fc-96fb-4cf451077b04 -->

`api/orders.ts` returns orders like `{"id":7,"dish":"jollof","plates":2,"price":4500}`. Two things now hurt. Prices are naira as a decimal number, and money as a decimal goes wrong: ₦4,500.10 can't be stored exactly as a JavaScript number. And an order can only hold one dish, but customers want jollof *and* chicken.

The fix is prices as whole kobo with a currency, and a list of items. Both change the shape the shipped app reads. Today we add `api/versions.ts` and serve that change as v2.

## Think of it like this
<!-- bite: c8e52ca8-5581-4f71-8280-9c9feff7e5a1 -->

The Mama Put board says "No. 3: jollof and chicken". Regulars just shout "number 3!". If you renumber the board, every regular gets the wrong food, and they'll never know why.

So you put up a new board and leave the old one where it is. You stick a note on the old board: "this board comes down at the end of June, please use the new one". You watch who still shouts old numbers and remind them. At the end of June the old board comes down.

**Where the picture stops working.** A regular can read the note. A program can't, unless the note is in a header it checks. And you can't see who's still using the old board unless you count calls per client: the server has to do the watching.

## Terms used in API versioning
<!-- bite: f7adeb5d-2a09-4376-af4c-d18605fd678d -->

1. **Breaking change**: This is a change that makes an existing client fail or misbehave, such as removing a field, renaming it, or changing its type or units.
2. **Additive change**: This is a change that only adds, such as a new optional field or a new endpoint. Old clients don't notice it.
3. **Tolerant reader**: This is a client that ignores fields it doesn't know. Additive changes are only safe if your clients are tolerant readers.
4. **Version**: This is a named, frozen shape of the API, such as `v1`, that clients choose.
5. **Deprecated**: This is a version that still works, but that you've announced is going.
6. **Sunset**: This is the date after which a deprecated version may stop answering.
7. **Successor**: This is the version that replaces a deprecated one.

## Breaking or not
<!-- bite: 3666a875-bd42-4708-b99d-740f76f645d1 -->

Most changes can be made without a new version. Here are Mama Put examples:

1. Add an optional `notes` field to orders: **safe**, if clients are tolerant readers.
2. Add a new endpoint `/riders`: **safe**.
3. Rename `plates` to `quantity`: **breaking**. Old clients read `plates` and get nothing.
4. Send `price` in kobo instead of naira: **breaking**, and the worst kind. Nothing fails; every app just shows prices 100 times too big.
5. Make a new request field required: **breaking**. Old clients don't send it and get 422.
6. Change the default sort of `/orders`: **breaking** for any client that took "the first one" as "the newest".

So the rule is: add freely, never change what's there. Only when you really can't avoid changing it do you need a version. Our change does 3 and 4 at once, so it needs one.

## Where the version goes
<!-- bite: 9f951dde-b28d-4cf4-ad22-f3819227d256 -->

There are three common places:

1. **In the URL**: `GET /v2/orders/7`. You can see it in every log line, every `curl` and every link, and a cache keys on it for free. It's the most common, and what Mama Put uses.
2. **In a header**: `GET /orders/7` with `API-Version: 2` (or `Accept: application/vnd.mamaput.v2+json`). The URL stays the same, which some say is "more REST". But you can't test it by pasting a link, and caches must be told (`Vary: API-Version`) or they'll mix versions up.
3. **In a query parameter**: `GET /orders/7?version=2`. Easy to try, but easy to drop when a client builds URLs.

Some large APIs, Stripe's for example, use a date instead of a number (`2024-06-20`) and pin each client account to the date it signed up. It's the same idea with finer steps.

Whichever you choose, version the **whole API**, not one endpoint at a time. A client that's on v2 for orders and v1 for menus is a mess to support.

## One order, two views
<!-- bite: 0018e21b-7cf7-4e4b-81cf-d3fd2ba51597 -->

The important design decision: you **don't** store v1 orders and v2 orders. You store one order, in the newest, most correct form (kobo), and each version is a function that shows it in its own shape.

![One order stored once, shown two ways: v1 as a naira price, v2 as kobo with a currency and a list of items](../../images/ba-two-views.svg)

That way a fix to the order is a fix for every version, and when v1 dies you delete one function.

## Step 1: the versions file
<!-- bite: 5a8a3aae-4526-4c07-add4-dd4ea5f6ad3f -->

In `api/`, create `versions.ts`:

```ts
// One order inside the backend. Each version is just a different view of it.
export type Order = { id: number; dish: string; plates: number; totalKobo: number };

export function toV1(o: Order) {
  return { id: o.id, dish: o.dish, plates: o.plates, price: o.totalKobo / 100 }; // naira, as v1 always sent it
}

export function toV2(o: Order) {
  return { id: o.id, items: [{ dish: o.dish, plates: o.plates }], total: { amount: o.totalKobo, currency: "NGN" } };
}

export const V1_DEPRECATED = new Date("2026-12-01T00:00:00Z");
export const V1_SUNSET = new Date("2027-06-30T23:59:59Z");

// Headers that tell every v1 caller, on every response, that v1 is going and where to go.
export function versionHeaders(version: "v1" | "v2"): Record<string, string> {
  if (version === "v2") return {};
  return {
    Deprecation: `@${V1_DEPRECATED.getTime() / 1000}`, // RFC 9745: seconds since 1970
    Sunset: V1_SUNSET.toUTCString(), // RFC 8594: after this, v1 may stop answering
    Link: '</v2/orders>; rel="successor-version"',
  };
}

// "/v1/orders/7" -> { version: "v1", path: "/orders/7" }. Anything else isn't a versioned route.
export function splitVersion(pathname: string): { version: "v1" | "v2"; path: string } | null {
  const m = pathname.match(/^\/(v1|v2)(\/.*)$/);
  return m ? { version: m[1] as "v1" | "v2", path: m[2] } : null;
}

// You can't retire v1 until you know who still calls it: count v1 calls per API key.
export const v1Callers = new Map<string, number>();
export function recordCall(version: "v1" | "v2", apiKey: string): void {
  if (version === "v1") v1Callers.set(apiKey, (v1Callers.get(apiKey) ?? 0) + 1);
}
```

## Step 1: what each piece does
<!-- bite: f72d3d49-c6b7-46a1-a928-9510ba580228 -->

1. **`Order`** is what the backend stores: the total in kobo, a whole number, so no money is lost to rounding. (Our stored order still has one dish; v2 shows it as a one-item list for now, and the list grows later without another version.)
2. **`toV1`** divides by 100 so old apps get the naira `price` they always got. **`toV2`** sends the kobo and says the currency.
3. **`splitVersion`** takes `/v1` or `/v2` off the front of the path, so the rest of the router doesn't care which version it is. `/v3/...` or no version at all returns `null`, which becomes a 404.
4. **`versionHeaders`** adds the retirement notice to every v1 response.
5. **`recordCall`** counts v1 calls per API key (each client app sends its own key). That table is how you know when it's safe to switch v1 off.

## Step 2: route by version
<!-- bite: e12e0810-9c94-476d-9be1-728602880571 -->

In `orders.ts`, split the version off first, then send the order through the matching view. The item branch becomes something like:

```ts
const v = splitVersion(new URL(req.url ?? "/", "http://x").pathname);
if (!v) return sendProblem(res, problems.notFound("use /v1/... or /v2/..."));
recordCall(v.version, String(req.headers["x-api-key"] ?? "anonymous"));
// ...find the order from v.path as before, then:
const view = v.version === "v1" ? toV1(order) : toV2(order);
res.writeHead(200, { "Content-Type": "application/json", ...versionHeaders(v.version) }).end(JSON.stringify(view));
```

Store `totalKobo` when an order is created: for now, the price of the dish times `plates`.

**Done when** `/v1/orders/7` and `/v2/orders/7` return the same order in the two shapes, and `/orders/7` and `/v3/orders/7` return a 404 problem.

## Retiring v1
<!-- bite: 3f72eb12-9f50-4136-bab9-9eefd839bcf8 -->

![Retiring v1: v2 goes live, v1 is marked deprecated on 1 December 2026, and its sunset is 30 June 2027](../../images/ba-retirement-timeline.svg)

From 1 December 2026, every v1 response carries three headers:

```http
Deprecation: @1796083200
Sunset: Wed, 30 Jun 2027 23:59:59 GMT
Link: </v2/orders>; rel="successor-version"
```

## The three retirement headers
<!-- bite: 6fd600ef-9e47-4e6b-8478-007591ca5401 -->

1. **`Deprecation`** says when v1 was deprecated, as `@` and the seconds since 1 January 1970. 1796083200 is midnight UTC on 1 December 2026.
2. **`Sunset`** says when v1 may stop answering, as an ordinary HTTP date.
3. **`Link`** with `rel="successor-version"` says where to go instead.

Client libraries and API gateways can warn developers when they see these. But headers alone aren't enough: email the developers, put it in the changelog, and give them time. Seven months (211 days here) suits a mobile app, because people update slowly.

## Who still calls v1
<!-- bite: 9aafaacb-89f9-47ba-bfb6-ec926d5cdc11 -->

As the sunset gets close, look at `v1Callers`. If the kitchen tablet still makes thousands of v1 calls a day, phone the branch before you switch it off. After the sunset, v1 answers `410 Gone` with a problem that points at v2.

## Step 3: predict, then run it
<!-- bite: a229559f-a433-4882-8e1a-a7fc43222651 -->

Predict which headers each response has, then run:

```bash
curl -i -H 'X-API-Key: chops-app' localhost:8080/v1/orders/1
curl -i -H 'X-API-Key: chops-app' localhost:8080/v2/orders/1
```

<details><summary>What you should see</summary>

1. `"price":4500` and the three headers `Deprecation`, `Sunset` and `Link`.
2. `"total":{"amount":450000,"currency":"NGN"}` and none of them.

Both are the same stored order, with `totalKobo` 450000.

</details>

**Done when** you see both, and printing `v1Callers` in the server shows one call for `chops-app`.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py versioning/typescript` runs the tests and checks this page still shows the same code.

## Check your understanding
<!-- bite: dd3684b7-c3a1-437b-93ef-e48badab420c -->

Try each one before you open the answer.

1. <!-- q: mcq id="2f7c9d14" -->
   Which change to the Mama Put orders API needs a new version?

   - [ ] adding an optional `notes` field to orders
   - [ ] adding a new `/riders` endpoint
   - [x] sending `price` in kobo instead of naira, under the same field name
   - [ ] adding a new optional query parameter `?status=paid`

   <details><summary>Answer</summary>

   Changing `price` to kobo. Old apps keep reading `price` as naira and show every price 100 times too big, with no error to warn anyone. The other three only add things.

   </details>

2. <!-- q: exact id="b04e6a87" answer="3250" -->
   A stored order has `totalKobo: 325000`. What `price` does `toV1` send?

   <details><summary>Answer</summary>

   3250, in naira: 325000 kobo divided by 100.

   </details>

3. <!-- q: mcq id="6d1f3e20" -->
   Your API puts the version in a header (`API-Version: 2`), and a CDN sits in front. What must the responses include so the CDN doesn't give a v1 client a cached v2 answer?

   - [ ] `Cache-Control: no-store` on v1 only
   - [x] `Vary: API-Version`
   - [ ] `Sunset` on every response
   - [ ] `Location` pointing at the version

   <details><summary>Answer</summary>

   `Vary: API-Version` tells caches the answer depends on that header, so they keep a copy per version. Without it, both versions share one cached copy of the URL. URL versioning avoids the problem altogether.

   </details>

4. <!-- q: gap id="e83a51bc" answers="Sunset;successor-version" -->
   A deprecated version's responses carry a ___ header with the date it may stop working, and a `Link` header with `rel="___"` pointing at its replacement.

   <details><summary>Answer</summary>

   `Sunset`, and `rel="successor-version"`.

   </details>

5. <!-- q: open id="47c2d9ae" -->
   It's two weeks before v1's sunset. What would you check before switching it off, and what would you do if a big client still calls v1?

   <details><summary>Answer</summary>

   Check the v1 calls per API key (who, how many a day, still going up or down). For a client still on v1, contact them directly, find out what's blocking them, and either help them move or move the sunset date for them (you can keep v1 open for one key). Switching off a version your biggest customer depends on is a business decision, not just a technical one. After the sunset, answer `410 Gone` with a problem pointing at v2.

   </details>

## Before moving on
<!-- bite: 13257300-c9e2-41c8-a6ba-301c89a5d3d0 -->

`GET /v2/orders` returns every order Mama Put has ever had, all at once. That's fine with ten orders. With two years of orders it's megabytes, slow on a phone, and heavy on the database. Next in this section, Pagination 1 sends orders a page at a time, and shows why the obvious way, page numbers, quietly skips and repeats orders.

## Related
<!-- bite: 8bd333d0-4d30-4241-9870-51c3f9d77bf9 -->

- [[backend/frameworks/express/03-designing-the-api-properly/020-versioning-1|Express: versioning]] · [[backend/frameworks/net-http/03-designing-the-api-properly/020-versioning-1|net/http: versioning]]: versioning the full Mama Put API in a framework.
- [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|REST, GraphQL and gRPC 2]]: how GraphQL and gRPC change an API without versions.
- [[concepts/01-best-practices/08-data-migrations|Data migrations]]: the same "old and new side by side" idea for your database.

## About this lesson
<!-- bite: 0b745b6a-ed83-4090-8960-1255b4b92ca5 -->

- **Level:** intermediate. Backend section 03, lesson 3.
- **Checked:** the lab checks one order shown in both shapes (4500 naira, 450000 kobo), the three retirement headers on v1 and none on v2, the version split for `/v1`, `/v2`, `/v3` and no version, and the per-key count of v1 calls; `scripts/diagrams/backend_api.py` asserts that 1796083200 is 1 December 2026 and that there are 211 days to the sunset. Headers follow RFC 9745 (`Deprecation`), RFC 8594 (`Sunset`) and RFC 5829 (`successor-version`).
