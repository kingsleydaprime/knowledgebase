---
id: e2dbba18-4d3e-43e3-ad08-8b7541284e42
---

# Wiring Dependencies

**Wiring dependencies means handing each part of your app the things it needs from the outside, instead of letting it grab them itself.** Django has no dependency-injection container and no per-request resolver: nothing runs your providers, caches their results, or swaps a part for a test. So this subject builds its long-lived pieces the plain way — one composition root function that constructs each part from its dependencies in order, and hands finished pieces to the parts that use them. This lesson moves the construction out of the views file into `mama_put_api/wiring.py`, and writes the subject's first test: the menu service, over a fake repository, with no server and no database.

## Before you start
<!-- bite: 037cb2d2-cbc6-46e2-a465-2b23dd3f82e8 -->

You should have the restructured app from [[backend/frameworks/django/02-the-core-backend/005-structuring-a-django-app|005 — Structuring a Django App]]: `menu/views.py` building `_service = MenuService(InMemoryMenuRepository())` at module level, `menu/services.py` holding the rules, `menu/repositories.py` holding the dishes, pin at 7. You should be able to name the one line in `views.py` that knows how the service is constructed.

After this lesson you will be able to:

1. Move construction into a composition root (`build_menu_service`) that builds the repository, then the service from it, in that order.
2. Say what Django does *not* give you here — no container, no resolver, no override table — and what plain Python replaces each piece with.
3. Write a test with a fake repository: build the real service over the fake, exercise found and missing dishes, and assert the exact calls the fake recorded.
4. Re-derive the pin after a wiring-only change: still 7.

## What wiring dependencies is
<!-- bite: f75ba9f1-13b5-408f-ae49-432a6f5800fc -->

In FastAPI, `Depends()` resolves per-request pieces and a test swaps them through an override table. Django's answer to "how does this part get its dependencies" is: imports, settings, and whatever you build yourself. That is not a missing feature to apologise for so much as a different centre of gravity — Django assumes the framework's own machinery (models, managers, settings globals) is the wiring, and expects application services, where they exist at all, to be constructed by ordinary Python. This subject takes that seriously and keeps the construction visible: **one function, in one module, builds the parts in dependency order**, and every other file receives finished pieces.

## Where we stopped
<!-- bite: 7284971b-a405-4037-b31a-4399ce74aeec -->

Structuring ended on this line in `menu/views.py`:

```python
# menu/views.py (005's state)
_service = MenuService(InMemoryMenuRepository())
```

Look at what that line knows: the concrete repository class, the concrete service class, and the order to build them in. Consequences, in increasing order of pain:

1. A test that wants `MenuService` over a fake must edit `views.py` — the file under test's neighbour becomes the thing you fight.
2. When the Data lessons give the repository a database to talk to, the views file is where that construction grows, mixing HTTP plumbing with persistence setup.
3. Nothing states, in one readable place, how the whole app fits together. The fit is smeared across whichever module imported something first.

The fix is the Next paragraph 005 promised: hand each piece what it needs, from one place.

## Think of it like this
<!-- bite: 2c92bad3-26d2-484d-906a-3b46f75acba4 -->

Think of a restaurant's opening checklist, written by the person who owns the whole kitchen. Pots are bought before the chef is hired, the chef is briefed before the first order, and nobody — waiter, chef, storeroom — procures their own equipment mid-service. If the storeroom changes supplier, the checklist changes in one line; the chef never notices.

**Where the picture stops working.** A checklist is advice a tired cook can skip. A composition root in code is stronger: if `views.py` never imports the repository class, it *cannot* silently build its own, whatever the deadline pressure. The structure holds because the imports hold.

## Terms used in wiring
<!-- bite: 9ff189c9-971a-42f2-9111-3c33304921ad -->

1. **Dependency**: A dependency is anything a part needs from outside itself to do its job — for `MenuService`, the repository object it asks for dishes.
2. **Composition root**: The composition root is the one place that builds the parts and connects them: here, `build_menu_service()` in `mama_put_api/wiring.py`. It is the only file that knows the whole graph.
3. **Fake**: A fake is a test double with a real, simple implementation of the same interface — here a repository that returns canned dishes and records its calls. It is not a mock with scripted expectations; it behaves, simply.
4. **Constructor**: The constructor is where a part receives its dependencies: `MenuService.__init__(self, repository)` stores what it was handed and grabs nothing itself. Receiving at construction is the habit this lesson moves into the open.
5. **Module-level instance**: A built object stored in a module variable (`_service` in the views) is shared by every request the process serves. Construction once at startup is right for repositories and services; the question is only *who* constructs, which is this lesson.

## Step 1: the composition root
<!-- bite: 6b7ccaf0-efac-4f57-859a-7bf453d907bc -->

Create `mama_put_api/wiring.py`. It lives in the project package because what it builds is the project's assembly, not the menu feature's internals — the same reason the middlewares live there:

```python
from menu.repositories import InMemoryMenuRepository
from menu.services import MenuService


def build_menu_service(repository=None):
    if repository is None:
        repository = InMemoryMenuRepository()
    return MenuService(repository)
```

Read it as the checklist: repository first (the default, real one unless a caller supplies another), service second, built *from* the repository, returned finished. The optional `repository` parameter is the seam tests use: `build_menu_service(fake)` builds the real service over a fake without touching construction order. Imports are absolute (`menu.repositories`) because the wiring module sits in the `mama_put_api` package while `menu` is its sibling at the project root; running from the project root — as `manage.py` does — is what makes those names importable, and that path behaviour is labelled written-not-run on the live check.

## Step 2: the views receive, they do not build
<!-- bite: 0032cac0-7fa6-463c-94ac-cb6dbec27c33 -->

Change the top of `menu/views.py` — remove the repository import and the inline construction, import the builder instead:

```python
import json

from django.http import HttpResponse, JsonResponse
from mama_put_api.wiring import build_menu_service
from menu.services import DishNotFound

_service = build_menu_service()
```

Everything below that block is unchanged from 005: the views use `_service` exactly as before. What changed is knowledge: `views.py` now knows *that* a finished menu service exists, built by the composition root, and nothing about what is inside it. When the Data lessons swap the repository implementation, the edit lands in `wiring.py` (which implementation to construct) plus the new repository class — the views file does not move.

One honest Django note on shape: there is no `Depends()`-style per-request injection to reach for here, because Django calls function views with the request (and URL keyword arguments) and nothing else. A module-level built service, imported from the composition root, is the plain-Python answer, and it fits Django's startup model: build once, serve many requests. Tests that need a different service build a second one through the same root — they do not override anything inside a running server.

**Done when** `menu/views.py` no longer imports `InMemoryMenuRepository`, the server still answers all seven operations as before, and the only file that names both concrete classes is `mama_put_api/wiring.py`.

## Step 3: the first test, with a fake
<!-- bite: 95054ac4-d4b0-4d95-99d7-75f4622c5b3f -->

Now the payoff. Create `tests/__init__.py` (empty) and `tests/test_menu_service.py` at the project root — a plain script, run as a module so the project root is on the import path:

```python
from mama_put_api.wiring import build_menu_service
from menu.services import DishNotFound


class FakeMenuRepository:
    def __init__(self, dishes):
        self._dishes = [dict(dish) for dish in dishes]
        self.calls = []

    def list_dishes(self):
        self.calls.append("list_dishes")
        return [dict(dish) for dish in self._dishes]

    def get_dish(self, dish_id):
        self.calls.append(("get_dish", dish_id))
        for dish in self._dishes:
            if dish["id"] == dish_id:
                return dict(dish)
        return None

    def add_dish(self, dish):
        self.calls.append("add_dish")
        return dict(dish)

    def replace_dish(self, dish_id, changes):
        self.calls.append("replace_dish")
        return None

    def delete_dish(self, dish_id):
        self.calls.append("delete_dish")
        return True


def main():
    fake = FakeMenuRepository([
        {"id": 7, "name": "Ofada rice", "price_naira": 2000, "available": True},
    ])
    service = build_menu_service(fake)

    found = service.get_dish(7)
    assert found["name"] == "Ofada rice", found

    try:
        service.get_dish(99)
    except DishNotFound:
        pass
    else:
        raise AssertionError("a missing dish must raise DishNotFound")

    assert fake.calls == [("get_dish", 7), ("get_dish", 99)], fake.calls
    print("menu service fake test: ok (found dish 7, missing dish 99 raised)")


if __name__ == "__main__":
    main()
```

Run it from the project root:

```bash
python -m tests.test_menu_service
# menu service fake test: ok (found dish 7, missing dish 99 raised)
```

Three honest labels on this step. It is a **script with asserts**, not Django's test framework: Django's `TestCase` wraps tests in database transactions (002's honest costs), and this subject's first test deliberately needs no database, no settings and no server — the Testing lessons (034–035 in the index) build the proper suites on this foundation. The `-m` module-run spelling and the import path are written-not-run here and checked live. And `add_dish`/`replace_dish`/`delete_dish` on the fake are minimal on purpose: the test exercises only the two methods the service calls for reads, and the fake's other three exist so the fake honestly implements the interface the service may call. Predict the `fake.calls` line before running: that prediction is worked example 2.

**Done when** the script prints its `ok` line from a clean terminal, with no server running, and removing the `else: raise AssertionError` guard would make a missing dish pass silently — which is how you know the guard is doing work.

![Wiring the menu app: one composition root in the project package builds the in-memory repository and hands it to the menu service, the views receive the finished service, and a test builds the same service over a fake repository that records its calls instead of touching dishes](../../../images/django1-wiring.svg)

## Counting again: wiring changes no pair
<!-- bite: a1895b34-c4c4-4228-8907-8fefcc20d022 -->

**What we know.** Structuring's pin: 7 public + 0 login + 0 permission = 7. This lesson moved construction between files and added a test. **What we want:** the pin.

$$\begin{aligned}
\text{new pairs} &= 0 &&\text{construction and tests answer no (method, path) pair} \\
\text{pin} &= 7 + 0 + 0 &&\text{put the values in} \\
\text{pin} &= 7 &&\text{add}
\end{aligned}$$

**Answer: 7, unchanged — 7 public + 0 login + 0 permission.** The batch's pin story in one line: 2 (first server) + 5 (routing) = 7, then middleware, structuring and wiring each re-derive 7 + 0 = 7 in the open, because a count nobody re-checks at boring moments is a count that is wrong at exciting ones.

## Worked example 1: building the app, in order
<!-- bite: bca49d5e-d054-48bd-a2ee-894225151581 -->

**What we know.** A server start reaches `menu/views.py`'s import of `build_menu_service`. **What we want.** Every construction, in order, and who knows what afterwards.

1. `build_menu_service()` is called with no argument, so `repository` is `None`.
2. The `if` is true, so `InMemoryMenuRepository()` is constructed — with no dishes argument, so it seeds itself from `SEED_DISHES`. Object one exists.
3. `MenuService(repository)` is constructed with that repository stored as `self._repository`. Object two exists, holding object one.
4. The finished service returns to `views.py` and is stored as `_service`, once, for the life of the process.
5. Afterwards: `wiring.py` knows both concrete classes; the service knows only the repository interface it was handed; the views know only that `_service` answers service methods. Three files, three knowledge scopes, no overlaps.

**Answer: two objects built in dependency order by one function, and every later construction question has exactly one address.** The test in Step 3 runs the same four steps with step 2 replaced by the fake — that is the entire trick, and it only works because construction moved.

## Worked example 2: the fake test, call by call
<!-- bite: 77052f30-b727-49fb-b1c0-7bd3a891ede7 -->

**What we know.** The test above, before it runs. **What we want.** The exact contents of `fake.calls` at the assert, and why the missing-dish case passes.

1. `build_menu_service(fake)` constructs the real `MenuService` over the fake. No fake method has been called yet: `fake.calls` is `[]`.
2. `service.get_dish(7)`: the service calls `self._repository.get_dish(7)`; the fake appends `("get_dish", 7)` and returns dish 7. The service returns it; the name assert passes. Calls: `[("get_dish", 7)]`.
3. `service.get_dish(99)`: the fake appends `("get_dish", 99)` and returns `None`; the service translates `None` into `raise DishNotFound(99)`; the test's `except DishNotFound` catches it and passes. Calls: `[("get_dish", 7), ("get_dish", 99)]`.
4. The final assert compares that exact list. One call per service operation, in order, nothing extra.

**Answer: `fake.calls == [("get_dish", 7), ("get_dish", 99)]` — two entries, and the missing case is proved by the exception, not by a return value.** Notice what the test never did: start a server, configure settings, touch a database, or call a view. The service's rules — including the not-found translation that the views' 404 depends on — are verified in isolation, which is the dividend 005's layering was saving up for.

## Why not a container?
<!-- bite: 9e95e3f6-3345-4a17-952a-2ee48d702031 -->

A fair question after FastAPI's `Depends()` and Spring's container: why does Django's subject hand-build? Because Django offers no built-in resolver to build *with*, and inventing a container framework inside a course would teach the course's own machinery instead of Django. The three jobs a container does elsewhere map to plain pieces here: per-request pieces (none yet — the service is process-long-lived, like the tray it replaces); construction order (one builder function); test substitution (build a second service through the same root with a fake — an explicit construction, not an override table). When a later lesson genuinely needs per-request pieces (the current user, per-request transactions), the mechanism will be named and argued then, in the open, the way the siblings argue theirs.

## The Python in this lesson
<!-- bite: 1bbea7f6-eab8-4d28-b37f-ed56748da369 -->

1. **`def build_menu_service(repository=None)`**: A defaulted parameter is the seam: production calls it empty and gets the real repository; the test passes a fake. One function, two constructions, no branching anywhere else.
2. **`_service = build_menu_service()`**: Module level runs once at import, so the service is built once per process and shared by all requests — correct for a service over a shared store, and the reason construction had to move *out* of the views rather than into each view.
3. **`self.calls.append(("get_dish", dish_id))`**: A tuple records *which* method and *with what argument*, so the assert checks the conversation, not just a count. Fakes that record honestly are auditable; fakes that return canned answers silently are not.
4. **`except DishNotFound: pass` / `else: raise AssertionError(...)`**: The `else` on a `try` runs only when nothing was raised — here, exactly the failure that must not pass quietly. Without it, a service that stopped raising would leave the test green and meaningless.
5. **`python -m tests.test_menu_service`**: Running as a module puts the project root where imports look for `menu` and `mama_put_api`. Running the file by path instead would put `tests/` first on the path and the same imports would fail — the module spelling is load-bearing.

## Common pitfalls
<!-- bite: 6260643c-6c1b-4835-9d6b-edb98cac808f -->

1. **Building a second service inside the test's head.** If the test constructs `MenuService(InMemoryMenuRepository(...))` directly, it tests 005's wiring, not today's, and the fake seam goes unused. Tests build through the composition root, with the fake as its argument.
2. **Importing the concrete repository in the views "for one quick check".** That single import re-couples the views to construction and silently breaks the Data-lessons swap. The views' imports are the architecture; keep them honest.
3. **Making the fake return `None` where the service expects a raise.** The fake mirrors the *repository interface* (which returns `None` for missing, as the real one does); the raise is the service's job. A fake that raises `DishNotFound` itself would test nothing about the service.
4. **Starting the server and calling the test "integration" afterwards.** This test's value is that no server runs. If it needs `runserver`, settings or a database to pass, the dependency that leaked in is the bug to find.
5. **Running the test file by path.** `python tests/test_menu_service.py` puts `tests/` at the front of the import path and `menu` stops resolving. The module spelling `python -m tests.test_menu_service` from the project root is the command.
6. **Hiding construction in settings.** Settings is a module of globals for configuration; using it as a service registry makes the graph invisible and import-order-dependent. Configuration in settings, construction in the root — two jobs, two files.

## Check your understanding
<!-- bite: 1419bc80-b85a-4095-a60b-4b915407cd85 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6db93eb4" -->
   After Step 2, which file names both `InMemoryMenuRepository` and `MenuService`?

   - [x] Only `mama_put_api/wiring.py`, the composition root
   - [ ] `menu/views.py`, where the service is used
   - [ ] `menu/services.py`, which defines the service
   - [ ] `settings.py`, which configures the project

   <details><summary>Answer</summary>

   The composition root is the only file that knows the whole graph. The views import the builder and the exception; the service knows the repository it was handed, never the concrete class.

   </details>

2. <!-- q: mcq id="b0e0e51b" -->
   The fake test calls `service.get_dish(7)` then `service.get_dish(99)`. What is `fake.calls` at the assert?

   - [x] `[("get_dish", 7), ("get_dish", 99)]`
   - [ ] `[("get_dish", 7)]`, because the missing case raises before recording
   - [ ] `[]`, because the service caches the repository internally
   - [ ] `[("get_dish", 99), ("get_dish", 7)]`, in reverse order

   <details><summary>Answer</summary>

   The fake records before it looks anything up, so both calls are recorded in order; the second's `None` becomes the service's `DishNotFound`. Worked example 2 traces both entries.

   </details>

3. <!-- q: exact id="aa22373f" answer="7" -->
   Wiring moved construction and added a test, adding no (method, path) pair. The pin was 7 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   7. No pair was added, so 7 + 0 + 0 = 7. The batch's whole pin story is 2 + 5 = 7, then three lessons re-deriving 7 unchanged.

   </details>

4. <!-- q: gap id="6989a1b3" answers="build_menu_service(fake)" -->
   The test builds the real service over its fake with one call: `service = ___`.

   <details><summary>Answer</summary>

   `build_menu_service(fake)`. The composition root's optional parameter is the seam: same construction order, fake inside, no other file touched.

   </details>

5. <!-- q: open id="e4aa0cfb" -->
   Django has no dependency container. What replaces each of a container's three jobs in this subject's design?

   <details><summary>Answer</summary>

   Per-request resolution: nothing yet needs it — the service is process-long-lived, built once at import. Construction order: the composition root function. Test substitution: building a second service through the same root with a fake, instead of an override table. Each replacement is plain Python, visible in one file.

   </details>

6. <!-- q: open id="2c6ac078" -->
   Why is `tests/test_menu_service.py` a plain script rather than a Django `TestCase`?

   <details><summary>Answer</summary>

   Django's `TestCase` wraps each test in a database transaction, which would drag settings and a database into a test whose whole point is needing neither. The plain script exercises the service's rules over a fake in isolation; the Testing lessons build proper suites (HTTP tests, database tests) on this foundation later.

   </details>

## Check your understanding: worked problems
<!-- bite: 68fcc8b3-6570-4f25-a799-2adb8db985e9 -->

Work each one before you open the answer.

1. <!-- q: exact id="ae950a3e" answer="1" -->
   In the fake test, `build_menu_service(fake)` is called once, with the fake already built by the test. How many objects does that call itself construct?

   <details><summary>Answer</summary>

   1. The fake already exists — the test built it — so the call constructs only the `MenuService` from it. Count constructions by the call, not participants in the result.

   </details>

2. <!-- q: exact id="5766963e" answer="2" -->
   Production startup calls `build_menu_service()` with no argument. How many objects does that call construct?

   <details><summary>Answer</summary>

   2. The default path constructs the `InMemoryMenuRepository` first, then the `MenuService` from it: worked example 1's two objects, in dependency order.

   </details>

3. <!-- q: exact id="170e0a64" answer="3" -->
   The construction graph now has these edges: wiring → repository class, wiring → service class, service → repository interface. How many edges is that?

   <details><summary>Answer</summary>

   3. Two edges out of the composition root (it builds both parts) and one from the service to the interface it was handed. The views add a fourth incoming edge from the builder's return, which this count deliberately excludes because it asks only about construction.

   </details>

4. <!-- q: exact id="eff1d433" answer="7" -->
   From the pin 7 = 7 public + 0 login + 0 permission, a composition root is introduced and a test added, with no route added, removed or re-gated. What is the pin?

   <details><summary>Answer</summary>

   7. Construction and tests answer no (method, path) pair: 7 + 0 + 0 = 7, the same re-derivation as middleware and structuring.

   </details>

## Practice — independent task
<!-- bite: 84f7e562-fa79-4cec-a1a3-d626c00399e4 -->

Extend the fake test before you run it:

1. Add a second case to `main()`: a fake holding two available dishes and one unavailable; call `service.specials()` and predict, in your notes, both the returned ids and the new entries in `fake.calls`.
2. Assert your prediction exactly (returned dish ids, then the full calls list), and print a second `ok` line.
3. Break it on purpose in a scratch copy: change the fake's `list_dishes` to return `[]` and confirm the test now fails by name, then restore.

**Done when** `python -m tests.test_menu_service` prints both `ok` lines with no server running, your predicted calls list matched the assert, and you saw the scratch breakage fail loudly rather than pass — which is the difference between a test and a hope.

## Tradeoffs, limits and extensions
<!-- bite: 932297fa-39b0-45f2-a201-39d86ff7ce40 -->

Hand-built wiring is honest about its limits. The module-level `_service` is one instance per process, built at import: correct for a shared in-memory tray, and a decision that later lessons (database-backed repositories, per-request state) must revisit explicitly rather than inherit silently. There is no per-request resolution, no lazy building, and no override table — if a future lesson needs a part built per request, it will argue for the mechanism then, the way the siblings argue `Depends()` and containers, instead of smuggling one in here.

What the plain approach buys is the thing this batch keeps spending: visibility. The whole graph is one function a reader can hold in their head, the test needed no framework's permission to exist, and the Data lessons inherit a single, obvious place to swap the repository's implementation. Django's own machinery remains available for everything Django-shaped; the subject's services are application-shaped, and are wired like it.

## Your project so far
<!-- bite: 233678e6-02df-4ba0-b588-496c6fdf7ac8 -->

```text
mama-put-api/
├── .venv/                  ← the project's Python environment (never commit)
├── manage.py               ← python manage.py runserver / startapp
├── tests/
│   └── test_menu_service.py← plain-script fake test: python -m tests.test_menu_service
└── mama_put_api/           ← the project package
    ├── settings.py         ← MIDDLEWARE (ours on top) + INSTALLED_APPS includes "menu"
    ├── middleware.py       ← RequestId + KitchenOnly (placeholder guard)
    ├── wiring.py           ← NEW: build_menu_service — the composition root
    ├── urls.py             ← open_shop + include("menu.urls") + handler404
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── urls.py             ← specials, item, collection patterns
    ├── views.py            ← HTTP only; _service = build_menu_service()
    ├── services.py         ← MenuService + DishNotFound (no Django imports)
    └── repositories.py     ← InMemoryMenuRepository (the ORM swaps in behind this)
```

Pin unchanged: 7 operations, 7 public + 0 login + 0 permission. Batch 1 ends here: a runnable, layered, guarded-at-the-hatch menu API with no database yet.

## Before moving on
<!-- bite: 7a1e889c-6c40-45db-a7c4-9f0704d6ee81 -->

**Done when** the composition root is the only file naming both concrete classes, the fake test passes with no server and asserts the exact two-entry calls list, and you can re-derive the batch's pin story (2 → 7 → 7 → 7 → 7) without looking.

**Next:** [[backend/frameworks/django/02-the-core-backend/007-validation-1|007 — Input Validation 1: Describing Good Input]]. The holes named since Routing — `available=maybe` falling through, nameless dishes stored at 201, prices of −5 — get a door that *you* write, in Django's plain way, before the data lessons give the tray a database.

## Related
<!-- bite: e4d05269-20e4-4cfd-8b5b-166813e11e85 -->

- [[backend/frameworks/django/02-the-core-backend/005-structuring-a-django-app|Previous: Structuring a Django App]]
- [[backend/frameworks/flask/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies in Flask]] — factories and closures where Django has one builder
- [[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|Wiring Dependencies in Spring Boot]] — the container Django declines to provide
- [[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection and Wiring]] — the idea in every language

## About this lesson
<!-- bite: 2351c14e-4b09-4755-98e5-2e1b5fa0e86f -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so the `python -m tests.test_menu_service` module spelling, absolute-import resolution from the project root, and server-startup construction order are written-not-run and queued on LIVE 168. The wiring builder, fake and test logic printed here need no Django at all and were run verbatim in scratch while writing (compiled against no stubs, exercised against the assembled 005 service and repository); the pin-stays-7 derivation and the two-objects construction count are asserted by `scripts/diagrams/django_batch1.py`. Django's `TestCase` database cost is stated from the index; proper test suites are the Testing lessons' work.
- **Level:** Beginner → Intermediate. Lesson 06 of [[backend/frameworks/django/index|Django]], closing batch 1. Covers building parts from their dependencies in the absence of a container, a composition root in `mama_put_api/wiring.py`, views receiving the built service, and a first test with a fake repository asserting exact recorded calls — with the pin re-derived unchanged at 7.
