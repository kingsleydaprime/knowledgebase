---
id: f34e3d25-06e7-494b-a0d0-efab9e4b3900
---

# Versioning 2: Running Two Versions and Retiring One

**Running two versions means mounting one blueprint per version (`/v1`, `/v2`) built from the same services, each with its own presenter and input model, so old and new clients are both served correctly at the same time.**

## Before you start
<!-- bite: 89bb4d88-0444-4c0e-9708-c3ff39da31a2 -->

You should have `present_dish_v1`, `present_dish_v2` and `NewDishV2` from [[backend/frameworks/flask/03-designing-the-api-properly/021-versioning-1|Versioning 1]].

After this lesson you will be able to:

1. Run v1 and v2 side by side in one Flask app, sharing every service and repository.
2. Choose a version from a header, a media type or a query parameter, and tell caches with `Vary`.
3. Deprecate a version properly: headers, a sunset date, usage tracking, and finally switching it off.

## What running two versions means
<!-- bite: 9d6378f5-b426-411c-81f9-4d3f13cb9481 -->

In part 1 we wrote a presenter for each version. So how do v1 and v2 run side by side in one Flask app, and how do you switch v1 off without stranding anyone?

This is part 2 of 2. We build the blueprints, try the header way, then retire v1 with a date everyone can see.

## Where we stopped
<!-- bite: 60670d57-bc23-45b6-b08f-3060a8bac636 -->

Part 1 gave us `present_dish_v1` and `present_dish_v2`. Right now every route still answers in one shape, and there's no `/v2` at all.

## Terms used in this lesson
<!-- bite: f6781118-1504-4b75-b68e-3fdf113ed900 -->

1. **Deprecation**: This is announcing that a version is old and will go away, while it still works.
2. **Sunset**: This is the date a deprecated version stops working.
3. **410 Gone**: This is the status for "this thing existed and has been deliberately removed" — different from 404, which means "never here". A retired version answers 410 so clients can tell *retired* from *typo*.

## Step 1: blueprint factories that take a version
<!-- bite: dd7c94d1-c265-4fb7-8d37-055390c83f19 -->

The menu blueprint factory receives its version like any other dependency. One factory, three registrations (legacy, `/v1`, `/v2`) — the views close over the presenter and prefix they were built with:

```python
def create_menu_blueprint(menu_service, *, prefix="", present=present_dish_v1,
                          new_dish_model=NewDish, deprecated=False):
    menu_bp = Blueprint(
        f"menu_{prefix or 'legacy'}", __name__,
        url_prefix=f"/{prefix}/menu" if prefix else "/menu",
    )

    # ...hooks and views as before, presenting through `present`...

    @menu_bp.get("<int:dish_id>")
    def get_dish(dish_id):
        return ok(present(menu_service.get(dish_id)))
    return menu_bp
```

(`<int:dish_id>` here is written relative to the blueprint's prefix; the full path is `/menu/<int:dish_id>`, `/v1/menu/<int:dish_id>` or `/v2/menu/<int:dish_id>` depending on the registration.) The `Location` on a created dish uses the registration's own prefix — the closure variable, Flask's equivalent of Express's `req.baseUrl`:

```python
    @menu_bp.post("")
    @kitchen_only
    def add_dish():
        dish_in = parse_body(new_dish_model)
        if isinstance(dish_in, NewDishV2):
            dish_in = dish_in.to_new_dish()
        dish = menu_service.add(dish_in.name, dish_in.price_naira, dish_in.portions_left)
        location = f"/{prefix}/menu/{dish['id']}" if prefix else f"/menu/{dish['id']}"
        return ok(present(dish), status=201, headers={"Location": location})
```

(One honest wart in that snippet: `isinstance` branching on the parsed model. The cleaner shape is a small `parse_new_dish(model)` helper in the factory that always returns an internal `NewDish` — same translator seam, less type-sniffing in the view. Either way the service sees one internal shape.)

Field selection note: `fields=price_naira` makes sense in v1 and `fields=price` in v2. The practice makes each version carry its own allowed fields; until then, `pick()` runs *after* presenting, on the version's own keys.

Then `create_app()` mounts all three registrations on the same service:

```python
    app.register_blueprint(create_menu_blueprint(
        menu_service, prefix="v1", present=present_dish_v1, deprecated=True))
    app.register_blueprint(create_menu_blueprint(
        menu_service, prefix="v2", present=present_dish_v2))
    app.register_blueprint(create_menu_blueprint(
        menu_service, prefix=""))   # legacy alias = v1 shape, header-chosen (Step 2)
    app.register_blueprint(create_orders_blueprint(orders_service))
```

Orders are not versioned in this arc: their shape doesn't change between v1 and v2, so one orders blueprint serves every mount. Version where the shape breaks, nowhere else.

```bash
curl -s http://127.0.0.1:5000/v1/menu/1
# {"data":{"id":1,"name":"Jollof rice","price_naira":1500,...}}

curl -s http://127.0.0.1:5000/v2/menu/1
# {"data":{"id":1,"name":"Jollof rice","price":{"amount":150000,"currency":"NGN"},...}}
```

Same dish, same database row, two shapes. Old phones keep working; new phones get kobo.

What about the old, unversioned paths like `/menu` that last month's app calls? The legacy registration above is v1 there too, so nothing breaks today. Registration order does not matter here — Werkzeug ranks by specificity (Routing's lesson), and `/v1/menu/1` and `/menu/1` are different prefixes entirely, not rivals for one path.

## Step 2: the header way
<!-- bite: cd1f28cb-600d-4f20-aa6a-2900885320f9 -->

If you'd rather keep URLs clean, here's the same thing, choosing the version from a header. A before-request hook decides and remembers its choice on `g` (per-request scratch space — exactly its job, from Wiring Dependencies):

```python
# app/shared/choose_version.py
import re

from flask import g, request

from app.shared.errors import AppError

SUPPORTED = ("1", "2")
_MEDIA = re.compile(r"application/vnd\.mamaput\.v(\d+)\+json")


def choose_version():
    from_header = request.headers.get("Api-Version")
    match = _MEDIA.search(request.headers.get("Accept", ""))
    from_accept = match.group(1) if match else None
    from_query = request.args.get("api-version")
    asked = from_header or from_accept or from_query or "1"

    if asked not in SUPPORTED:
        raise AppError(
            "invalid",
            "unsupported-version",
            f"API version {asked} is not supported. Use one of: {', '.join(SUPPORTED)}.",
        )
    g.api_version = asked
    g.vary_headers = True
```

It reads the header way, the media type way and the query way, in that order, and falls back to **"1"**. That one hook covers three of the four styles. Register it in `create_app()` as a before hook **after** `request_id_start` and `log_start` (`app.before_request(choose_version)` third), and have the stamper add `Vary: Api-Version, Accept` whenever the flag is set. The position is load-bearing: before hooks run in registration order, and a hook that raises (`unsupported-version`) skips every later before hook — including the logger's start-time stamp that its after hook partner reads back. Put anything later hooks depend on *before* a hook that can raise, or the error path itself becomes a 500.

Then the *legacy* blueprint's views pick the presenter per request instead of being given one at registration:

```python
VERSIONS = {"1": present_dish_v1, "2": present_dish_v2}
present = VERSIONS[g.api_version]
```

`Vary` matters more than it looks. It tells any cache in between (a CDN, a proxy, the phone's own cache) "the answer depends on this request header". Without it, a cache could store the v2 answer and hand it to a v1 client. With path versioning you don't need `Vary`, because the URLs are different. That's one of the quiet reasons path versioning is popular.

What should the default be when a client sends no version? **The oldest supported version**, so clients that never heard of versioning keep getting what they always got. Defaulting to "latest" means every new version breaks them.

## Step 3: deprecating v1
<!-- bite: 6b675f55-5d44-43d2-b2d8-0e71cc307dac -->

A version you never retire is a version you maintain forever. Retiring one well is four things.

**1. Tell clients, in every response.** Two standard headers do this. `Deprecation` says when the version was deprecated (as `@<epoch seconds>`), and `Sunset` says when it stops working (as an HTTP date). A `Link` points to the migration guide. In Flask these ride the after-request machinery from Middleware: a blueprint-scoped after hook stamps them on legacy and v1 responses, and a blueprint-scoped *before* hook answers 410 once the sunset has passed — returning a response from a before hook short-circuits the view, exactly the guard shape from Middleware:

```python
# app/shared/deprecated.py
from datetime import datetime, timezone
from email.utils import format_datetime

from flask import g, request

from app.shared.responses import problem

DEPRECATED_AT = datetime(2026, 12, 1, tzinfo=timezone.utc)
SUNSET_AT = datetime(2027, 6, 1, tzinfo=timezone.utc)
GUIDE = "https://mamaput.example/docs/moving-to-v2"


def deprecated_before():
    if datetime.now(timezone.utc) >= SUNSET_AT:
        return problem(
            410,
            "version-retired",
            "Version retired",
            f"This API version stopped working on {SUNSET_AT.date().isoformat()}. See {GUIDE}",
        )


def deprecated_after(response):
    response.headers["Deprecation"] = f"@{int(DEPRECATED_AT.timestamp())}"
    response.headers["Sunset"] = format_datetime(SUNSET_AT, usegmt=True)
    response.headers["Link"] = f'<{GUIDE}>; rel="deprecation"'
    print({
        "event": "deprecated-version-used",
        "version": "v1",
        "path": request.path,
        "user_agent": request.headers.get("User-Agent"),
        "request_id": getattr(g, "request_id", None),
    })
    return response
```

Registered on the legacy and v1 blueprints only (`menu_bp.before_request(deprecated_before)`, `menu_bp.after_request(deprecated_after)` inside the factory when `deprecated=True`), so v2 responses carry none of this.

```bash
curl -si http://127.0.0.1:5000/v1/menu/1 | head -8
# HTTP/1.1 200 OK
# Deprecation: @1796083200
# Sunset: Tue, 01 Jun 2027 00:00:00 GMT
# Link: <https://mamaput.example/docs/moving-to-v2>; rel="deprecation"
```

**2. Measure who's still on it.** That log line fires for *every* legacy and v1 request, with the user agent and the request ID from Errors 2. In [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]] it becomes a proper metric: "v1 requests per day". You switch v1 off when that number is near zero, not when the calendar says so.

**3. Tell people directly.** Headers are for programs. Humans need an email, a changelog entry, a note in the docs. If the phone app is yours, ship an update that moves to v2 *before* the sunset, and maybe a "please update" screen when v1 calls start returning deprecation headers.

**4. Switch it off kindly.** After the sunset date, the before hook answers **410 Gone** with a problem that says what happened and where to go. A clear 410 is far better than a confusing 404 or, worse, quietly returning v2 data to a v1 client.

## Seeing v1 retired
<!-- bite: 72871864-6a62-4bf3-bd34-fca2fa7a809c -->

The dates Mama Put uses, as a timeline.

![Retiring v1: from 1 December 2026 every legacy and v1 answer carries Deprecation, Sunset and Link headers and usage is counted per version; from 1 June 2027, 182 days later, v1 answers 410 Gone with a problem pointing to the migration guide](../../../images/fl-deprecation.svg)

## The same idea everywhere
<!-- bite: a6d9f443-641c-4c68-b256-16aa01386fdd -->

Versioning isn't only for REST routes. Anything other programs depend on has a shape, and shapes need versions:

1. **Webhooks you send** (Payments and Webhooks 3): partners' code reads your payloads, so version them too.
2. **Events between services** (Splitting Out a Microservice 3): the notifications service reads `order.placed`. Change its shape, and you break it. Events carry a version number.
3. **gRPC** (gRPC 2): Protocol Buffers have their own rules for safe changes, and you'll see they're the same rules as Step 1.

## The Python in this lesson
<!-- bite: ba009bcb-7106-4b52-a696-9575a2e0c81d -->

1. **`Blueprint(name, __name__, url_prefix=f"{prefix}/menu")`**: Each registration is a *separate* Blueprint object built by calling the factory again — same view functions' code, distinct endpoint names (`menu_v1.list_menu`, `menu_v2.list_menu`, …), which is what lets Flask register all three without endpoint collisions.
2. **`g.api_version`**: The chosen version rides per-request scratch space from the before hook to the view — the legitimate `g` use (per-request value), as opposed to anchoring services on it (Wiring Dependencies).
3. **`menu_bp.before_request(deprecated_before)`**: A blueprint-scoped before hook: it runs only for this blueprint's routes, after app-wide before hooks (Middleware's order rule). Returning a `problem(...)` response short-circuits the view — the 410 path.
4. **`format_datetime(SUNSET_AT, usegmt=True)`**: Renders the HTTP-date the `Sunset` header wants (`Tue, 01 Jun 2027 00:00:00 GMT`). The `Deprecation` header by contrast takes epoch seconds with an `@` prefix — two standard formats, both one-liners.
5. **`_MEDIA.search(...)` with a compiled regex**: One compiled pattern matched against the `Accept` header; the version is capture group 1. No match means "not the media-type style", and the chain falls through to the next source.

## Your project so far
<!-- bite: 05b29015-40a2-43ac-9568-b41938b5c3b3 -->

```text
mama-put/
└── app/
    ├── main.py                 ← choose_version first; mounts legacy (v1 alias), /v1 (deprecated), /v2
    ├── menu/
    │   ├── presenters.py       ← present_dish_v1/v2, Money, NewDishV2
    │   ├── routes.py           ← factory takes (prefix, present, new_dish_model, deprecated)
    │   └── schemas.py · repository.py · pg_repository.py · service.py
    ├── orders/                 ← unchanged: one blueprint, both versions' clients use it
    └── shared/
        ├── deprecated.py       ← NEW: Deprecation/Sunset/Link headers; 410 after sunset; usage log
        └── choose_version.py   ← NEW: header / media type / query version choice + Vary flag
    migrations/   001 … 005
```

## Common mistakes
<!-- bite: 13300596-ddec-4e5c-a985-30454b347acd -->

1. **Defaulting to the latest version.** Clients that send no version break on every release. Default to the oldest supported one.
2. **Header versioning without `Vary`.** Caches serve one version's answer to the other version's clients.
3. **No sunset date.** "Deprecated" with no end date means nobody moves.
4. **Switching off a version nobody measured.** Log or count usage per version, and look before you pull the plug.
5. **Registering the same blueprint object three times.** Endpoint names collide. Call the factory per mount — that's what it's for.

## Check your understanding
<!-- bite: 4d993e80-fc20-457b-a0f8-36e1a312212a -->

Try each one before you open the answer.

1. <!-- q: open id="8b1f0463" -->
   Mama Put switches to header versioning and forgets the `Vary` header. Describe a bug a customer might see.

   <details><summary>Answer</summary>

   A cache stores the v2 answer for `GET /menu/1`, then serves it to an old phone. The old app looks for `price_naira`, finds nothing, and shows "₦undefined" or crashes.

   </details>

2. <!-- q: mcq id="5bbfb1c5" -->
   v1's sunset date is 1 June 2027. A v1 request arrives on 2 June 2027. What should it get?

   - [x] 410 Gone, with a problem linking the migration guide
   - [ ] 200, with a Deprecation header
   - [ ] 404 Not Found
   - [ ] 301 redirect to v2

   <details><summary>Answer</summary>

   The `deprecated_before` hook answers 410 with a `version-retired` problem explaining v1 was retired, and links the migration guide — before the view ever runs.

   </details>

3. <!-- q: mcq id="3deab457" -->
   A client sends no version at all (no path prefix, no header). Which version should it get?

   - [x] The oldest supported version
   - [ ] The newest version
   - [ ] A 400 asking for a version
   - [ ] A random version

   <details><summary>Answer</summary>

   Defaulting to the latest breaks every client that never sent a version, on every release. `choose_version` falls back to `"1"` for exactly this reason.

   </details>

4. <!-- q: exact id="59dee289" answer="182" -->
   v1 is deprecated on 1 December 2026 and switched off on 1 June 2027. How many days do clients have to move?

   <details><summary>Answer</summary>

   182 days: December 31, January 31, February 28 (2027 isn't a leap year), March 31, April 30 and May 31, which add up to 182 — asserted in this subject's diagram script.

   </details>

5. <!-- q: open id="5706425e" -->
   Why log or count requests per version before switching v1 off?

   <details><summary>Answer</summary>

   So you know who is still on it. Switching off a version nobody measured strands real customers; the `deprecated-version-used` log lines (later, the Observability 2 metric) tell you when it's safe, or who to contact first.

   </details>

6. <!-- q: mcq id="e2eb1342" -->
   Why is the menu blueprint factory *called three times* (legacy, v1, v2) instead of registering one blueprint under three prefixes?

   - [x] Each registration needs its own endpoint names and its own presenter/prefix closure; separate Blueprint objects from one factory give exactly that, with no collisions
   - [ ] Flask forbids registering one blueprint twice under any circumstances
   - [ ] Three calls make the views run faster
   - [ ] The presenter is chosen by the URL map at request time automatically

   <details><summary>Answer</summary>

   A blueprint's views close over the presenter they were built with. Three factory calls produce three blueprints (`menu_legacy`, `menu_v1`, `menu_v2`) sharing one service — the Wiring Dependencies factory pattern doing versioning work.

   </details>

## Practice
<!-- bite: c3530093-4c67-4fd7-8c77-95f6b8de52fd -->

1. Move prices to kobo for real. Write `migrations/006_price_kobo.sql` that adds `price_kobo integer`, fills it with `price_naira * 100`, makes it `NOT NULL`, and drops `price_naira`. Do the same for orders (`total_naira` → `total_kobo`). Change the repositories' dicts to `price_kobo`, update both presenters (v1 divides by 100, v2 shows it as is), and drop the whole-naira validator. From here on, the lessons use kobo.
2. Give each version its own allowed `fields` and sort fields (`price_naira` in v1, `price` in v2), so `GET /v2/menu?fields=price_naira` is a 400.
3. Turn on the header way on the legacy mount and check all three styles give v2: `-H "Api-Version: 2"`, `-H "Accept: application/vnd.mamaput.v2+json"`, and `?api-version=2` — and that the responses carry `Vary`.

**Done when** v1 and v2 show the same dish correctly after the kobo migration, ₦1,499.50 can be created through v2 and shows as `1499.5` in v1, v1 responses carry `Deprecation` and `Sunset` headers, and setting `SUNSET_AT` to yesterday makes v1 answer 410.

## Before moving on
<!-- bite: 6577138b-2a6f-48fa-a47f-fd664023ca60 -->

Mama Put API can now change without breaking anyone: breaking changes go in a new version, versions differ only at the edge, and old versions are announced, measured and retired properly.

But how does the phone app team *know* what v2 looks like? Right now they read our code, or ask us on WhatsApp. Every field, every query parameter, every error code exists only in Python files they can't see. They need documentation, and it must never fall out of date with the code. That's OpenAPI — and Flask, unlike FastAPI, generates none of it for free. Part 1 chooses the generator out loud.

**Next:** [[backend/frameworks/flask/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]]. Choosing how Flask gets an OpenAPI document at all, and the coupling failure mode that choice carries.

## Related
<!-- bite: 2286d12c-51fd-4ee0-9d05-6bb3096686e4 -->

- [[backend/frameworks/flask/03-designing-the-api-properly/021-versioning-1|Previous: Versioning 1]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing an API that needs fewer versions

## About this lesson
<!-- bite: 9fc3045d-da36-4ad9-a0ae-649739307520 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/022-versioning-2|Versioning 2]] in Flask idiom (blueprint factories per mount, a before-request version chooser on `g`, blueprint-scoped deprecation hooks), and not run as a whole. Verified in scratch while writing: legacy/v1/v2 mounts serving both dish shapes from one service, `Deprecation`/`Sunset`/`Link` headers with the 182-day sunset arithmetic asserted in the diagram script, header/media-type/query selection with `Vary`, and the 410 `version-retired` problem when the sunset is in the past. The kobo-storage migration in Practice is the learner's to run; official checks are on this batch's live-check list.
- **Level:** Intermediate. Lesson 22, part 2 of 2 on versioning, in [[backend/frameworks/flask/index|Flask]]. Covers a blueprint per version, choosing a version from headers with `Vary`, defaulting to the oldest version, the `Deprecation` (RFC 9745), `Sunset` (RFC 8594) and `Link` headers, usage logging, and 410 after the sunset date.
