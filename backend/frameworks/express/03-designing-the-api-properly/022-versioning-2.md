---
id: b8e93f39-d8e0-4199-a9bb-b9783f67ab38
---

# Versioning 2: Running Two Versions and Retiring One

**Running two versions means mounting one router per version (`/v1`, `/v2`) built from the same services, each with its own presenter and input schema, so old and new clients are both served correctly at the same time.**

## Before you start
<!-- bite: 823bd050-f34f-4510-8b3e-c3ffc3b60605 -->

You should have `menu.versions.ts` with `menuV1` and `menuV2` from [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|Versioning 1]].

After this lesson you will be able to:

1. Run v1 and v2 side by side in one Express app, sharing every service and repository.
2. Choose a version from a header, a media type or a query parameter, and tell caches with `Vary`.
3. Deprecate a version properly: headers, a sunset date, usage tracking, and finally switching it off.

## What running two versions means
<!-- bite: 5b512175-71e8-401b-8b99-6e39e314bb90 -->

In part 1 we wrote a presenter for each version. So how do v1 and v2 run side by side in one Express app, and how do you switch v1 off without stranding anyone?

This is part 2 of 2. We build the routers, try the header way, then retire v1 with a date everyone can see.

## Where we stopped
<!-- bite: 228adf1c-d983-4255-995a-e025270a44f9 -->

Part 1 gave us `menuV1` and `menuV2`. Right now every route still answers in one shape, and there's no `/v2` at all.

## Terms used in this lesson
<!-- bite: 62197d65-b470-4975-a25a-a4b384590a36 -->

1. **Deprecation**: This is announcing that a version is old and will go away, while it still works.
2. **Sunset**: This is the date a deprecated version stops working.

## Step 1: routers that take a version
<!-- bite: 3c3a89c1-c7d8-4cfd-9182-933f74506d8d -->

The menu router receives its version like any other dependency:

```ts
// src/menu/menu.routes.ts
export function createMenuRouter(deps: {
  menuService: MenuService;
  kitchenOnly: express.RequestHandler;
  version: MenuVersion;
}) {
  const { menuService, kitchenOnly, version } = deps;
  const router = express.Router();

  router.get("/", async (req, res) => {
    const { fields, ...options } = validate(ListMenuQuerySchema, req.query, "query");
    const page = await menuService.list(options);
    res.json({
      data: page.items.map((dish) => pick(version.presentDish(dish), fields)),
      meta: { page: options.page, limit: options.limit, total: page.total, totalPages: Math.ceil(page.total / options.limit) },
    });
  });

  router.get("/:id", async (req, res) => {
    const { id } = validate(DishIdSchema, req.params, "params");
    res.json({ data: version.presentDish(await menuService.get(id)) });
  });

  router.post("/", kitchenOnly, async (req, res) => {
    const input = validate(version.NewDishBody, req.body, "body");
    const dish = await menuService.add(input);
    res.status(201).location(`${req.baseUrl}/${dish.id}`).json({ data: version.presentDish(dish) });
  });

  // PATCH and DELETE the same way
  return router;
}
```

`req.baseUrl` is the path the router was mounted at, `/v1/menu` or `/v2/menu`, so the `Location` header always points into the version the client used.

(Field selection: `fields=priceNaira` makes sense in v1 and `fields=price` in v2. The practice makes each version carry its own allowed fields.)

Then each version is one router that holds its features. `src/api.ts`:

```ts
import express from "express";
import type { AppDeps } from "./app.ts";
import type { MenuVersion } from "./menu/menu.versions.ts";
import { createMenuRouter } from "./menu/menu.routes.ts";
import { createOrdersRouter } from "./orders/orders.routes.ts";

export function createApiRouter(deps: AppDeps, versions: { menu: MenuVersion }) {
  const api = express.Router();
  api.use("/menu", createMenuRouter({ ...deps, version: versions.menu }));
  api.use("/orders", createOrdersRouter(deps));
  return api;
}
```

And `app.ts` mounts both:

```ts
app.use("/v1", deprecated(v1Policy), createApiRouter(deps, { menu: menuV1 }));
app.use("/v2", createApiRouter(deps, { menu: menuV2 }));
```

```bash
curl -s http://localhost:3000/v1/menu/1
# {"data":{"id":"1","name":"Jollof rice","priceNaira":1500,...}}

curl -s http://localhost:3000/v2/menu/1
# {"data":{"id":"1","name":"Jollof rice","price":{"amount":150000,"currency":"NGN"},...}}
```

Same dish, same database row, two shapes. Old phones keep working; new phones get kobo.

What about the old, unversioned paths like `/menu` that last month's app calls? Mount v1 there too, as an alias, so nothing breaks today:

```ts
app.use("/", deprecated(v1Policy), createApiRouter(deps, { menu: menuV1 }));
```

Put it **after** `/v1` and `/v2`, so those match first. (Remember: first match wins.)

## Step 2: the header way
<!-- bite: fc626fd3-fa59-4150-a386-31926c1e738f -->

If you'd rather keep URLs clean, here's the same thing, choosing the version from a header. A small middleware decides, and remembers its choice:

```ts
// src/shared/choose-version.ts
import type { Request, Response, NextFunction } from "express";
import { AppError } from "./errors.ts";

const SUPPORTED = ["1", "2"] as const;
type Version = (typeof SUPPORTED)[number];

export function chooseVersion(defaultVersion: Version) {
  return (req: Request, res: Response, next: NextFunction) => {
    const fromHeader = req.get("Api-Version");
    const fromAccept = req.get("Accept")?.match(/application\/vnd\.mamaput\.v(\d+)\+json/)?.[1];
    const fromQuery = typeof req.query["api-version"] === "string" ? req.query["api-version"] : undefined;
    const asked = fromHeader ?? fromAccept ?? fromQuery ?? defaultVersion;

    if (!SUPPORTED.includes(asked as Version)) {
      next(new AppError("invalid", "unsupported-version", `API version ${asked} is not supported. Use one of: ${SUPPORTED.join(", ")}.`));
      return;
    }
    res.locals.apiVersion = asked;
    res.vary("Api-Version");
    res.vary("Accept");
    next();
  };
}
```

It reads the header way, the media type way and the query way, in that order, and falls back to a default. That one middleware covers three of the four styles.

Then the router picks the presenter for each request instead of being given one:

```ts
const versions = { "1": menuV1, "2": menuV2 };
// inside a handler:
const version = versions[res.locals.apiVersion as "1" | "2"];
```

`res.vary(...)` matters more than it looks. It adds a `Vary` header to the response, telling any cache in between (a CDN, a proxy, the phone's own cache) "the answer depends on this request header". Without it, a cache could store the v2 answer and hand it to a v1 client. With path versioning you don't need `Vary`, because the URLs are different. That's one of the quiet reasons path versioning is popular.

What should the default be when a client sends no version? **The oldest supported version**, so clients that never heard of versioning keep getting what they always got. Defaulting to "latest" means every new version breaks them.

## Step 3: deprecating v1
<!-- bite: 51698e33-502b-48e9-978e-04a8777512dc -->

A version you never retire is a version you maintain forever. Retiring one well is four things.

**1. Tell clients, in every response.** Two standard headers do this. `Deprecation` says when the version was deprecated, and `Sunset` says when it stops working. A `Link` points to the migration guide.

```ts
// src/shared/deprecated.ts
import type { Request, Response, NextFunction } from "express";

export type DeprecationPolicy = {
  deprecatedAt: Date;
  sunsetAt: Date;
  guide: string;
};

export function deprecated(policy: DeprecationPolicy) {
  return (req: Request, res: Response, next: NextFunction) => {
    if (Date.now() >= policy.sunsetAt.getTime()) {
      res.status(410).type("application/problem+json").json({
        type: "https://mamaput.example/problems/version-retired",
        title: "Version retired",
        status: 410,
        detail: `This API version stopped working on ${policy.sunsetAt.toDateString()}. See ${policy.guide}`,
        code: "version-retired",
      });
      return;
    }
    res.set("Deprecation", `@${Math.floor(policy.deprecatedAt.getTime() / 1000)}`);
    res.set("Sunset", policy.sunsetAt.toUTCString());
    res.set("Link", `<${policy.guide}>; rel="deprecation"`);
    console.info({ event: "deprecated-version-used", version: "v1", path: req.originalUrl, client: req.get("User-Agent") });
    next();
  };
}
```

And the policy:

```ts
const v1Policy = {
  deprecatedAt: new Date("2026-12-01T00:00:00Z"),
  sunsetAt: new Date("2027-06-01T00:00:00Z"),
  guide: "https://mamaput.example/docs/moving-to-v2",
};
```

```bash
curl -si http://localhost:3000/v1/menu/1 | head -8
# HTTP/1.1 200 OK
# Deprecation: @1796083200
# Sunset: Tue, 01 Jun 2027 00:00:00 GMT
# Link: <https://mamaput.example/docs/moving-to-v2>; rel="deprecation"
```

**2. Measure who's still on it.** That `console.info` line is a log event for every v1 request, with the client's user agent. In [[backend/frameworks/express/08-production/076-observability-2|Observability 2]] it becomes a proper metric: "v1 requests per day". You switch v1 off when that number is near zero, not when the calendar says so.

**3. Tell people directly.** Headers are for programs. Humans need an email, a changelog entry, a note in the docs. If the phone app is yours, ship an update that moves to v2 *before* the sunset, and maybe a "please update" screen when v1 calls start returning deprecation headers.

**4. Switch it off kindly.** After the sunset date, the middleware answers **410 Gone** with a problem that says what happened and where to go. A clear 410 is far better than a confusing 404 or, worse, quietly returning v2 data to a v1 client.

## Seeing v1 retired
<!-- bite: dc035e3a-be92-4e0d-9e28-125471fb0671 -->

The dates Mama Put uses, as a timeline.

![Retiring v1: from 1 December 2026 every v1 answer carries Deprecation, Sunset and Link headers and usage is counted per version; from 1 June 2027, 182 days later, v1 answers 410 Gone with a problem pointing to the migration guide](../../../images/ex-deprecation.svg)

## The same idea everywhere
<!-- bite: 3f742d1e-17e7-4fb8-a4ed-62f41f2209eb -->

Versioning isn't only for REST routes. Anything other programs depend on has a shape, and shapes need versions:

1. **Webhooks you send** (Payments and Webhooks 3): partners' code reads your payloads, so version them too.
2. **Events between services** (Splitting Out a Microservice 3): the notifications service reads `order.placed`. Change its shape, and you break it. Events carry a version number.
3. **gRPC** (gRPC 2): Protocol Buffers have their own rules for safe changes, and you'll see they're the same rules as Step 1.

## The TypeScript in this lesson
<!-- bite: e9733567-39fe-409d-b2bf-4baf09b0fe58 -->

1. **`{ ...deps, version: versions.menu }`**: Spread `deps` into a new object and add one more field. `deps` itself isn't changed.
2. **`(typeof SUPPORTED)[number]`**: `typeof SUPPORTED` is the type of the array `["1", "2"]`. Indexing it with `[number]` means "the type of any item in it": `"1" | "2"`. So the allowed versions are written once, as a value, and the type comes from it.
3. **`req.get("Accept")?.match(...)?.[1]`**: `?.` is **optional chaining**: if the thing before it is `undefined`, stop and give `undefined` instead of crashing. Here: no `Accept` header, or no match, both just give `undefined`. `[1]` is the first bracketed group in the pattern, the version digits.
4. **`fromHeader ?? fromAccept ?? fromQuery ?? defaultVersion`**: A chain of `??`: take the first one that isn't `undefined`.
5. **`typeof req.query["api-version"] === "string"`**: A query value could be text, a list (`?api-version=1&api-version=2`), or missing. Checking `typeof` makes sure it's one piece of text before we use it.
6. **`new Date("2026-12-01T00:00:00Z")`, `.getTime()`, `.toUTCString()`**: A `Date` is a moment in time. The `Z` means UTC. `getTime()` gives milliseconds since 1970; dividing by 1000 gives the seconds the `Deprecation` header wants. `toUTCString()` gives the HTTP date format the `Sunset` header wants.

## Your project so far
<!-- bite: 52d1938f-2e05-4991-a3b3-01042eb5f14c -->

```text
mama-put-api/
├── .env  ·  .env.example  ·  .gitignore  ·  package.json  ·  tsconfig.json
├── migrations/   001 … 007
└── src/
    ├── server.ts
    ├── app.ts                    ← mounts /v1 (deprecated), /v2, and / as a v1 alias
    ├── api.ts                    ← NEW: createApiRouter(deps, versions), one router per version
    ├── db/        pool.ts · transaction.ts · migrate.ts · seed.ts
    ├── menu/
    │   ├── menu.versions.ts      ← NEW: MenuVersion, menuV1, menuV2 (presenters and input schemas)
    │   ├── menu.routes.ts        ← takes a version; presents every dish through it
    │   └── menu.schemas.ts · menu.types.ts · menu.repository.ts · menu.pg-repository.ts · menu.service.ts
    ├── orders/    (unchanged)
    └── shared/
        ├── deprecated.ts         ← NEW: Deprecation, Sunset and Link headers; 410 after sunset
        ├── choose-version.ts     ← NEW: the header / media type / query alternative
        └── cursor.ts · pick.ts · errors.ts · request-id.ts · validate.ts
            log-requests.ts · kitchen-only.ts · not-found.ts · error-handler.ts
```

## Common mistakes
<!-- bite: 346437d3-100f-497f-ae3c-5ce7282962cc -->

1. **Defaulting to the latest version.** Clients that send no version break on every release. Default to the oldest supported one.
2. **Header versioning without `Vary`.** Caches serve one version's answer to the other version's clients.
3. **No sunset date.** "Deprecated" with no end date means nobody moves.
4. **Switching off a version nobody measured.** Log or count usage per version, and look before you pull the plug.

## Check your understanding
<!-- bite: 390e2c8d-f9a4-48d7-b6f9-21de56bb6862 -->

Try each one before you open the answer.

1. <!-- q: open id="de6a59aa" -->
   Mama Put switches to header versioning and forgets `res.vary("Api-Version")`. Describe a bug a customer might see.

   <details><summary>Answer</summary>

   A cache stores the v2 answer for `GET /menu/1`, then serves it to an old phone. The old app looks for `priceNaira`, finds nothing, and shows "₦undefined" or crashes.

   </details>

2. <!-- q: mcq id="4607491d" -->
   v1's sunset date is 1 June 2027. A v1 request arrives on 2 June 2027. What should it get?

   - [x] 410 Gone, with a problem linking the migration guide
   - [ ] 200, with a Deprecation header
   - [ ] 404 Not Found
   - [ ] 301 redirect to v2

   <details><summary>Answer</summary>

   The `deprecated` middleware answers 410 Gone with a problem explaining v1 was retired, and links the migration guide.

   </details>

3. <!-- q: mcq id="ff3c3081" -->
   A client sends no version at all (no path prefix, no header). Which version should it get?

   - [x] The oldest supported version
   - [ ] The newest version
   - [ ] A 400 asking for a version
   - [ ] A random version

   <details><summary>Answer</summary>

   Defaulting to the latest breaks every client that never sent a version, on every release.

   </details>

4. <!-- q: exact id="19167268" answer="182" -->
   v1 is deprecated on 1 December 2026 and switched off on 1 June 2027. How many days do clients have to move?

   <details><summary>Answer</summary>

   182 days: December 31, January 31, February 28 (2027 isn't a leap year), March 31, April 30 and May 31, which add up to 182.

   </details>

5. <!-- q: open id="a6c8de0a" -->
   Why log or count requests per version before switching v1 off?

   <details><summary>Answer</summary>

   So you know who is still on it. Switching off a version nobody measured strands real customers; the numbers tell you when it's safe, or who to contact first.

   </details>

## Practice
<!-- bite: 619a4006-0d8d-4cb7-a4d7-feea0f0ad367 -->

1. Move prices to kobo for real. Write `migrations/007_price_kobo.sql` that adds `price_kobo integer`, fills it with `price_naira * 100`, makes it `NOT NULL`, and drops `price_naira`. Do the same for orders (`total_naira` → `total_kobo`, `Order.totalKobo`). Change `Dish` to `priceKobo`, update both presenters (v1 divides by 100, v2 shows it as is), and drop v2's `multipleOf(100)`. From here on, the lessons use kobo.
2. Give each version its own allowed `fields` and sort fields (`priceNaira` in v1, `price` in v2), so `GET /v2/menu?fields=priceNaira` is a 400.
3. Turn on the header way on a separate path, `/menu-h`, using `chooseVersion("1")`, and check all three styles give v2: `-H "Api-Version: 2"`, `-H "Accept: application/vnd.mamaput.v2+json"`, and `?api-version=2`.

**Done when** v1 and v2 show the same dish correctly after the kobo migration, ₦1,499.50 can be created through v2 and shows as `1499.5` in v1, v1 responses carry `Deprecation` and `Sunset` headers, and setting `sunsetAt` to yesterday makes v1 answer 410.

## Before moving on
<!-- bite: 21c63384-0676-4908-aec3-4ad1e5b7b5a6 -->

Mama Put API can now change without breaking anyone: breaking changes go in a new version, versions differ only at the edge, and old versions are announced, measured and retired properly.

But how does the phone app team *know* what v2 looks like? Right now they read our code, or ask us on WhatsApp. Every field, every query parameter, every error code exists only in TypeScript files they can't see. They need documentation, and it must never fall out of date with the code. That's OpenAPI.

**Next:** [[backend/frameworks/express/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]]. The zod schemas learn to describe themselves, so the docs can be printed from the code.

## Related
<!-- bite: 65ecc454-4c98-4aff-9517-2bc638b76e3b -->

- [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|Previous: Versioning 1]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing an API that needs fewer versions
- [[backend/frameworks/nestjs/index|NestJS]] — has URI, header and media-type versioning built in, for comparison

## About this lesson
<!-- bite: 1f93b24b-cd8b-4480-a50a-55e401c67160 -->

**Level:** Intermediate. Lesson 22, part 2 of 2 on versioning, in [[backend/frameworks/express/index|Express]]. Covers a router per version, choosing a version from headers with `Vary`, defaulting to the oldest version, the `Deprecation` (RFC 9745), `Sunset` (RFC 8594) and `Link` headers, usage logging, and 410 after the sunset date. Split from the single "Versioning" lesson on 2026-12-09.
