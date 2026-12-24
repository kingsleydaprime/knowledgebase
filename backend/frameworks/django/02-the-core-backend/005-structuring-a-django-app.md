---
id: bcdfd8ac-1445-4c1c-808e-80921778f350
---

# Structuring a Django App

**Structuring an app means deciding which code goes in which file, so each file has one job and you can find, change and test things without reading everything.**

## Before you start
<!-- bite: 9e0b3535-207d-4e7a-a782-714bab2a512c -->

You should have the whole working API from [[backend/frameworks/django/02-the-core-backend/004-middleware|004 — Middleware]]: seven operations in `mama_put_api/urls.py`, two middlewares registered in settings, the JSON 404 handler, pin still 7. You should be able to point at the one list, `DISHES`, that every view in that file reads and writes.

After this lesson you will be able to:

1. Make a Django app with `python manage.py startapp menu`, register it, and include its `urls.py` from the project URLconf.
2. Split one feature into three layers with one job each — views talk HTTP, the service holds rules, the repository holds dishes — and keep the arrows pointing one way.
3. Say where the missing-dish rule lives after the split, and which files change (and which do not) when the store stops being a list.
4. Separate the app from the server: what the project package owns, what the menu app owns, and what loads what.

## What structuring an app is
<!-- bite: 74204577-f500-450b-9cc6-5a5bceb44aef -->

Django will happily run a 2,000-line `urls.py`. It gives you the outer shape — project, apps, a URLconf per app — and then trusts you inside each app, which is why the same project can be a tidy modular monolith or a junk drawer with a settings file. In this lesson Mama Put gets one Django app, `menu`, holding three layer files of our own (`views.py`, `services.py`, `repositories.py`) plus Django's `urls.py` and the placeholder files `startapp` generates, which this lesson leaves alone until the Data lessons give `models.py` a job.

One honest sentence about the grain, carried from 002: Django's own convention would put the rules on a fat model that is also the repository. This subject keeps the course layers — a service you can test with a fake in 006, a repository interface the ORM later implements — and accepts the small friction of writing `services.py` where Django expected `models.py` to grow. The Data lessons will fill `models.py`; the layers built here are the seam they fill behind.

The menu's views talk only HTTP, a service holds the rules, and a repository holds the dishes. The project package keeps the server-shaped pieces: settings, the root URLconf and the WSGI application. The pin stays at 7 operations, because moving code adds none.

## Where we stopped
<!-- bite: 1d5bc354-929e-4f55-9a7d-b3dc43185ac8 -->

Open `mama_put_api/urls.py`. Everything is in there: the `DISHES` list, `find_dish`, four views, the route list, and the 404 handler. It works. Try to answer these in one minute each:

1. Where is the rule "a missing dish answers 404"?
2. If Mama moves the menu into a database, which lines change?
3. How would you test the available filter without starting a server?

In one file the answers are "everywhere the id is used", "the same lines, all over", and "you can't, really". Good structure turns each answer into one file. That is the whole motivation for today.

## Think of it like this
<!-- bite: bec05b9f-eec2-4c0b-bb8c-f98c8a8877f8 -->

Think of a restaurant kitchen organised by station. The pass talks to customers and hands out plates; the chef's station decides what goes on each plate; the storeroom holds the ingredients and nothing else. A waiter who walks into the storeroom to hunt for yams, or a storeroom keeper who starts seasoning plates, breaks the station every other station relies on.

**Where the picture stops working.** Stations are staffed by people who can improvise; files cannot. If `views.py` never imports the repository, the arrow cannot quietly grow in production — the structure is enforced by what each file is allowed to import, which is stronger and less forgiving than a kitchen rota.

## Terms used in structuring
<!-- bite: 55894b8d-8846-446e-8e55-101b65eca059 -->

1. **Django app**: An app is a self-contained feature folder inside a project — here `menu/` — with its own views, urls and (later) models. "App" in Django means feature module, not the whole project and not a menu entry.
2. **Project**: The project is the whole deployable thing: the `mama_put_api` package with `settings.py`, the root `urls.py` and `wsgi.py`, plus every app included from it. One project can hold many apps; this one holds one so far.
3. **`include()`**: `include` is how the root URLconf delegates a slice of the address space to an app's URLconf. `path("", include("menu.urls"))` hands every path the app patterns claim to `menu/urls.py`, in the order written there.
4. **`INSTALLED_APPS`**: The settings list naming the apps Django should know about. `startapp` creates the folder but does not register it; Step 4 adds `"menu"` by hand.
5. **Repository**: The repository is the layer that holds dishes today — an in-memory list behind a small interface (`list_dishes`, `get_dish`, `add_dish`, `replace_dish`, `delete_dish`). Views and services never see the list itself.
6. **Service**: The service holds a feature's rules with no HTTP in it: filtering, not-found translated into an exception, what fields a change may touch. It receives the repository and knows nothing about requests or responses.

## Seeing the layers
<!-- bite: 031bb778-bda6-4322-971e-22bc0143d168 -->

![The menu app in Django: the project package holds settings, the root urls and the wsgi application the server loads, the menu app is one feature folder whose urls are included by the project, and inside the app the views talk HTTP only to the service, which alone talks to the repository where dishes live today](../../../images/django1-layers.svg)

Two boundaries in one picture. Outer boundary: project package (settings, root urls, `wsgi.py`'s `application` object) delegating by `include()` to the menu app. Inner boundary: inside the app, `views.py` talks only to `MenuService`, and only the service talks to `MenuRepository` — where "repository" today means the in-memory implementation in `repositories.py`, and in the Data lessons means the ORM behind the same interface.

## Step 1: make the app
<!-- bite: 6c8acb32-9e49-4c7b-9ee3-5cb3408d26fc -->

From inside `mama-put-api`:

```bash
python manage.py startapp menu
```

`startapp` creates the `menu/` folder with placeholder modules, including an empty `views.py` waiting for our code and a `models.py` this lesson deliberately leaves empty of ORM work. Labelled written-not-run: the exact placeholder set is generator output and the live check confirms it on a current release; what this lesson relies on is only that the folder and its `views.py` exist afterwards. If your project's newer generator also offers extra files, ignore them until a lesson names them.

**Done when** a `menu/` folder exists beside `mama_put_api/`, containing at least a `views.py`.

## Step 2: the repository — where dishes live today
<!-- bite: c0d6b0e5-46fd-4014-85dd-c45cddd2f538 -->

Create `menu/repositories.py`. The list from `urls.py` moves here, behind an interface, and comes back out as copies so no caller can mutate the store by accident:

```python
SEED_DISHES = [
    {"id": 1, "name": "Jollof rice", "price_naira": 1500, "available": True},
    {"id": 2, "name": "Beans and plantain", "price_naira": 1200, "available": True},
    {"id": 3, "name": "Suya", "price_naira": 1800, "available": False},
]


class InMemoryMenuRepository:
    def __init__(self, dishes=None):
        source = SEED_DISHES if dishes is None else dishes
        self._dishes = [dict(dish) for dish in source]

    def list_dishes(self):
        return [dict(dish) for dish in self._dishes]

    def get_dish(self, dish_id):
        for dish in self._dishes:
            if dish["id"] == dish_id:
                return dict(dish)
        return None

    def add_dish(self, dish):
        stored = dict(dish)
        stored["id"] = max((d["id"] for d in self._dishes), default=0) + 1
        self._dishes.append(stored)
        return dict(stored)

    def replace_dish(self, dish_id, changes):
        for dish in self._dishes:
            if dish["id"] == dish_id:
                dish.update(changes)
                return dict(dish)
        return None

    def delete_dish(self, dish_id):
        before = len(self._dishes)
        self._dishes = [d for d in self._dishes if d["id"] != dish_id]
        return len(self._dishes) < before
```

One naming honesty note: the class is `InMemoryMenuRepository`, and everything else in this subject talks to the *methods*, never to the list. When the Data lessons swap in a PostgreSQL-backed implementation, they keep these method names and shapes — that promise is why the interface is boring on purpose. A fake in 006 implements the same five methods and nothing else.

**Done when** `menu/repositories.py` exists with the seed and the five methods, and contains no import of Django at all.

## Step 3: the service — where the rules live
<!-- bite: 5e5e724a-14db-42ae-82ad-df94dbc83840 -->

Create `menu/services.py`. The available filter, the not-found rule and the patchable-field rule move out of the views into one class that knows the repository and nothing about HTTP:

```python
class DishNotFound(Exception):
    pass


class MenuService:
    def __init__(self, repository):
        self._repository = repository

    def list_menu(self, available_text=None):
        dishes = self._repository.list_dishes()
        if available_text == "true":
            return [dish for dish in dishes if dish["available"]]
        if available_text == "false":
            return [dish for dish in dishes if not dish["available"]]
        return dishes

    def get_dish(self, dish_id):
        dish = self._repository.get_dish(dish_id)
        if dish is None:
            raise DishNotFound(dish_id)
        return dish

    def add_dish(self, data):
        dish = {
            "name": data.get("name"),
            "price_naira": data.get("price_naira"),
            "available": data.get("available", True),
        }
        return self._repository.add_dish(dish)

    def change_dish(self, dish_id, data):
        self.get_dish(dish_id)
        changes = {field: data[field] for field in ("name", "price_naira", "available") if field in data}
        return self._repository.replace_dish(dish_id, changes)

    def remove_dish(self, dish_id):
        self.get_dish(dish_id)
        self._repository.delete_dish(dish_id)

    def specials(self):
        return [dish for dish in self._repository.list_dishes() if dish["available"]]
```

Two decisions to notice. Missing is an **exception** (`DishNotFound`), not a `None` the caller must remember to check: the view catches it once and answers 404, in one place, instead of every branch re-deriving it. And the service speaks in plain values — the filter arrives as text-or-`None` (the view's reading of the query string) and dishes leave as dictionaries. No `request`, no `JsonResponse`, no status codes anywhere in this file: that absence is what lets 006 test it with a fake and no server.

**Done when** `menu/services.py` exists, imports nothing from Django, and `DishNotFound` is defined in it.

## Step 4: views, the app's urls, and the project's delegation
<!-- bite: 136be040-6157-4ec1-b25f-137a9eb65a6f -->

Replace `menu/views.py` with thin HTTP adapters over one service instance. For this one lesson the instance is built at module level in the views file — 006 is precisely about replacing that with a composition root:

```python
import json

from django.http import HttpResponse, JsonResponse

from .repositories import InMemoryMenuRepository
from .services import DishNotFound, MenuService

_service = MenuService(InMemoryMenuRepository())


def _json_body(request):
    return json.loads(request.body) if request.body else {}


def list_menu(request):
    if request.method == "GET":
        dishes = _service.list_menu(request.GET.get("available"))
        return JsonResponse(dishes, safe=False)
    if request.method == "POST":
        dish = _service.add_dish(_json_body(request))
        response = JsonResponse(dish, status=201)
        response["Location"] = f"/menu/{dish['id']}"
        return response
    return JsonResponse({"detail": "Method not allowed"}, status=405)


def specials(request):
    if request.method != "GET":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    return JsonResponse(_service.specials(), safe=False)


def dish_detail(request, dish_id):
    try:
        if request.method == "GET":
            return JsonResponse(_service.get_dish(dish_id))
        if request.method == "PATCH":
            return JsonResponse(_service.change_dish(dish_id, _json_body(request)))
        if request.method == "DELETE":
            _service.remove_dish(dish_id)
            return HttpResponse(status=204)
    except DishNotFound:
        return JsonResponse({"detail": "Dish not found"}, status=404)
    return JsonResponse({"detail": "Method not allowed"}, status=405)
```

Create `menu/urls.py` with the same patterns, in the same written order as Routing (specials first, then the item, then the collection):

```python
from django.urls import path

from . import views

urlpatterns = [
    path("menu/specials", views.specials),
    path("menu/<int:dish_id>", views.dish_detail),
    path("menu", views.list_menu),
]
```

Now the project side shrinks to delegation. Replace `mama_put_api/urls.py` with the root view, the included app, and the 404 handler from 004:

```python
from django.http import JsonResponse
from django.urls import include, path


def open_shop(request):
    return JsonResponse({"message": "Mama Put is open!"})


def not_found(request, exception=None):
    return JsonResponse({"detail": "Not found"}, status=404)


handler404 = not_found

urlpatterns = [
    path("", open_shop),
    path("", include("menu.urls")),
]
```

And register the app: in `mama_put_api/settings.py`, add `"menu"` to the `INSTALLED_APPS` list (a fragment step, like 004's `MIDDLEWARE` additions: the generated list stays otherwise untouched, and the live check confirms it). Restart the server and rerun Routing's and Middleware's curls: every answer — menu, specials, 201 with `Location`, keyed and keyless writes, JSON 404 — must be exactly as before.

**Done when** all seven operations answer as they did in 004, `/suya` still gets the JSON 404, and `mama_put_api/urls.py` no longer contains the word `DISHES`.

## The app versus the server
<!-- bite: 2a0f00cd-11b3-4a83-9559-7d8c0a004bee -->

The picture at the top of this lesson deserves its own bite, because confusing these two nouns is the classic Django beginner wound. The **server-shaped** pieces live in the project package: `settings.py` (including `MIDDLEWARE` and `INSTALLED_APPS`), the root `urls.py` that delegates, and `wsgi.py`, whose `application` object is what a WSGI server loads and calls. `manage.py` beside the package is how you run commands against that project. The **app-shaped** piece is `menu/`: one feature, its own `urls.py`, replaceable in principle by another feature with the same routes.

A useful test of the split: could a second project reuse the menu app by including the same `menu.urls`? Yes — that is what apps are *for* in Django's design, and the reason `startapp` exists. Could the menu app run as a server by itself? No: it has no settings, no `application` object and no process. Deployment, in the production lessons, always loads the project. Keeping that sentence straight — apps are features, the project is the deployable — prevents a family of errors where feature code grows server configuration, or settings grow menu rules.

## Worked example 1: one request after the move
<!-- bite: 727b2219-9ca5-4582-9499-2128980975c8 -->

**What we know.** The restructured project, server restarted. The request is `GET /menu/2`. **What we want.** Every file the request touches, in order.

1. The server loads `wsgi.application`; the middleware list runs in its written order (request-id, kitchen guard), passing the GET through.
2. The root resolver tries `path("", open_shop)`: no match for `menu/2`.
3. It tries `path("", include("menu.urls"))`: the empty prefix delegates, and `menu/urls.py` is consulted in *its* written order — `menu/specials` fails, `menu/<int:dish_id>` converts `2` and matches.
4. `menu/views.py`'s `dish_detail(request, 2)` runs, calls `_service.get_dish(2)`.
5. `MenuService.get_dish` calls `self._repository.get_dish(2)`; the repository returns a copy of dish 2.
6. The view wraps it in `JsonResponse`, status 200; the response unwinds through both middlewares to curl.

**Answer: dish 2 at 200, through six handoffs, and the project package's `urls.py` decided only delegation.** The route count did not change, but the *address* of every decision did: pattern order inside the app is the app's business now, and the root file could be read by someone who has never seen the menu.

## Worked example 2: where the missing-dish rule lives now
<!-- bite: 925ab778-6863-4ad9-80a7-6d51a3f73876 -->

**What we know.** The request is `PATCH /menu/99`; dish 99 does not exist. **What we want.** Who decides 404, and what would change if the store became a database tomorrow.

1. `dish_detail` calls `_service.change_dish(99, data)`.
2. `change_dish` first calls `self.get_dish(99)`, which asks the repository and gets `None`.
3. The service raises `DishNotFound(99)`. No status code exists in this file; the exception *is* the rule "missing means not found", stated once.
4. The view's `except DishNotFound` catches it and answers `JsonResponse({"detail": "Dish not found"}, status=404)` — the only place the HTTP meaning is attached.
5. Database tomorrow: step 2's repository implementation changes (SQL behind `get_dish`), and steps 1, 3, 4 and every view stay byte-for-byte identical. The request-id and kitchen middlewares also stay, untouched.

**Answer: the service owns "missing", the view owns "404", the repository owns "where dishes are" — and a database swap touches exactly one of the three.** That is the payoff the "Where we stopped" questions promised, and it is also the seam 006's fake test pulls on: if the rule lives in the service, a fake repository can exercise it with no server at all.

## Counting again: a move is not an addition
<!-- bite: 7458e83c-73cd-49ea-8a2f-7174e532b1c4 -->

**What we know.** Middleware's pin: 7 public + 0 login + 0 permission = 7. This lesson moved the menu patterns (three entries answering six pairs) from the project URLconf into `menu/urls.py` and added none. **What we want:** the pin.

One line at a time: $\text{operations before} = 7$ (1 root pair (GET /) + 6 menu pairs, as counted in Routing). $\text{operations after} = 7$ (the same 7: 1 in the project URLconf, 6 reached through the app's urls). $\text{pin} = 7 + 0 + 0$ (put the values in). $\text{pin} = 7$ (add).

**Answer: 7, unchanged — 7 public + 0 login + 0 permission.** The counting rule from 002 does the work: we count (method, path) pairs our URLconfs answer, and `include()` delegates pairs without creating new ones. If a future lesson's App-versus-server confusion ever produces a duplicate pattern in both URLconfs, this count is how it gets noticed.

## The Python in this lesson
<!-- bite: ae8873ed-5466-44d1-a6bd-2c0dc91e5682 -->

1. **`python manage.py startapp menu`**: `manage.py` is the project's command runner; `startapp` writes the feature folder. The folder name is a Python package name, underscores and all, because it is imported.
2. **`from .repositories import InMemoryMenuRepository`**: The leading dot is a *relative import*: "the sibling module in this package". Inside one app, relative imports keep the feature folder movable as a unit.
3. **`self._repository = repository`**: The service stores what it was handed and touches nothing else to find dishes. That one stored reference is the whole dependency story until 006 makes the handing explicit and central.
4. **`raise DishNotFound(dish_id)`**: Raising with the id keeps the missing value in the exception, so logs and tests can say *which* dish was missing without the service knowing about HTTP.
5. **`path("", include("menu.urls"))`**: `include` takes a dotted module path as text and imports that URLconf's `urlpatterns` as the continuation of the resolver's walk. Written order now exists at two levels: project first, then inside the app.

## Common pitfalls
<!-- bite: 50045b59-b913-4185-b3b2-5f140cf0b34e -->

1. **Forgetting `INSTALLED_APPS`.** `startapp` makes the folder; it does not register it. Without `"menu"` in settings, Django does not know the app exists as an app, and later lessons (models, admin) will fail confusingly. Register it in Step 4, every time you make an app.
2. **Views reaching past the service.** A view that imports `InMemoryMenuRepository` to "just check the list" breaks the layer arrow, and the database swap stops being one file. Views import the service type and `DishNotFound`; nothing else from the layers below.
3. **HTTP leaking into the service.** A `JsonResponse` or a status code in `services.py` makes the rules untestable without a server and pins them to HTTP. The service raises exceptions and returns values; the view translates.
4. **Copying patterns instead of including them.** Leaving the old menu patterns in the project URLconf *and* adding the include answers the same (method, path) twice, with whichever copy is written first winning. Move means move: delete from one, include from the other, count still 7.
5. **Filling `models.py` early because it is there.** The placeholder invites ORM work a full six lessons before the Data lessons. An empty `models.py` is this batch's correct state; the repository interface is the seam the ORM will fill.
6. **Growing a second root URLconf by habit.** Every feature does not need the project's `urls.py` edited again beyond one `include` line. If a feature lesson starts rearranging the root file, the app boundary has leaked.

## Check your understanding
<!-- bite: 29ad6e4e-0908-4a6d-920a-2d8aa74870e5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7a9ccc69" -->
   After the restructure, `GET /menu/2` is decided by which pattern list?

   - [x] `menu/urls.py`, reached through `include("menu.urls")` in the project URLconf
   - [ ] The project `urlpatterns`, which still list every menu pattern directly
   - [ ] `settings.py`'s `INSTALLED_APPS` order
   - [ ] The middleware list, which rewrites the path

   <details><summary>Answer</summary>

   The project URLconf delegates with `include`, and the app's own `urlpatterns` — specials, item, collection — decide the match in their written order. Worked example 1 traces all six handoffs.

   </details>

2. <!-- q: mcq id="17469f43" -->
   `DishNotFound` is raised by the service and caught by the view. Why is the exception the service's, but the 404 the view's?

   - [x] "Missing" is a business rule; "404" is HTTP, and the service must stay free of HTTP so it can be tested without a server
   - [ ] Because Django forbids status codes below the view layer
   - [ ] Because exceptions are faster than return values, so all rules should raise
   - [ ] It is arbitrary; either layer could do both jobs equally well

   <details><summary>Answer</summary>

   The service owns the rule "a missing dish is not found" without knowing HTTP exists; the view owns translating that fact into a 404 response. That separation is what 006's fake test exploits.

   </details>

3. <!-- q: exact id="d0e72961" answer="7" -->
   This lesson moved the menu patterns into the app and added no pair. The pin was 7 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   7. `include()` delegating the same (method, path) pairs creates none: 7 + 0 + 0 = 7, as the "Counting again" bite derives.

   </details>

4. <!-- q: gap id="35f991a0" answers="menu" -->
   `startapp` creates the folder, but settings must still name it: add `"___"` to `INSTALLED_APPS`.

   <details><summary>Answer</summary>

   `"menu"`. The folder existing and Django knowing the app are two different facts; registration is the second, done by hand in settings.

   </details>

5. <!-- q: open id="babf987b" -->
   In one sentence each: what does the menu app own, and what does the project own?

   <details><summary>Answer</summary>

   The app owns the feature: its patterns, views, service, repository and (later) models. The project owns the deployable server shape: settings, the root URLconf that includes apps, and the `wsgi.py` application object a server loads. Apps are features; the project is what gets deployed.

   </details>

6. <!-- q: open id="9730d095" -->
   A teammate proposes putting the available-filter rule in `dish_detail` "because that's where the query string is read". What does this lesson's structure say?

   <details><summary>Answer</summary>

   Reading the query text is the view's job; deciding what the text *means* for which dishes come back is the service's rule. The view reads `request.GET.get("available")` and hands the text over; `MenuService.list_menu` owns the comparison. Moving the rule into the view would make it untestable with a fake and would duplicate it the moment a second caller (a GraphQL resolver, a job) needs the same list.

   </details>

## Check your understanding: worked problems
<!-- bite: 6488bb7b-7df8-40b1-ad0e-bae6ff634dc6 -->

Work each one before you open the answer.

1. <!-- q: exact id="f49c8590" answer="2" -->
   Inside the menu app the arrows are: views → service, service → repository. How many layer-to-layer edges is that?

   <details><summary>Answer</summary>

   2. Views to service is one, service to repository is the second, and there is deliberately no third edge from views straight to the repository — that absence is the structure.

   </details>

2. <!-- q: exact id="351f3811" answer="4" -->
   Inside `menu/`, this lesson created three files of our own (`repositories.py`, `services.py`, `urls.py`) and replaced the generated `views.py` with our own. Counting created and replaced together, how many files in the app now carry our code?

   <details><summary>Answer</summary>

   4. Three created plus one replaced: 3 + 1 = 4 files — `repositories.py`, `services.py`, `urls.py` and `views.py`.

   </details>

3. <!-- q: exact id="6638487c" answer="7" -->
   The project URLconf answers `GET /` itself (1 pair) and delegates to the app, whose patterns answer 6 pairs (specials GET; item GET, PATCH, DELETE; collection GET, POST). Login is still 0 and permission 0. What is the pin?

   <details><summary>Answer</summary>

   7. Count pairs, not files: 1 + 6 = 7 public, and the pin is 7 + 0 + 0 = 7.

   </details>

4. <!-- q: exact id="40a1d072" answer="1" -->
   `GET /menu/99` runs after the move. In how many files does the string `404` (as a status) need to appear for that answer? Consider only the menu app's request path: service, repository, view.

   <details><summary>Answer</summary>

   1. Only `views.py` writes a status code, in its `except DishNotFound` branch. The service raises, the repository returns `None`, and neither mentions 404.

   </details>

## Practice — independent task
<!-- bite: 47dfb276-3a34-43bb-8929-21d6125e4866 -->

Give the service one new rule, and keep it in the service:

1. Add a `name_text` parameter to `MenuService.list_menu`: when provided, keep only dishes whose `name` contains it, case-insensitively. Compose it with the existing available filter (both apply when both are given).
2. Wire it in `list_menu`'s GET branch as `request.GET.get("name")`, exactly as `available` is wired — reading is the view's, meaning is the service's.
3. Check `GET /menu?name=jollof`, `GET /menu?name=JOLLOF&available=true` and `GET /menu?name=suya&available=true`.

**Done when** the first two return Jollof rice, the third returns an empty list (Suya exists but is unavailable, and both filters applied), `services.py` still imports nothing from Django, and the pin is still 7.

## Tradeoffs, limits and extensions
<!-- bite: 81ac46c1-43fe-4276-97ec-2c1f3c83a071 -->

The app split buys the things the "Where we stopped" questions asked for — the missing rule in one file, a database swap in one file, a testable service — at a real cost Django users feel immediately: more files, more imports, and a service layer the framework neither provides nor rewards. Django's own path (rules on the model, queries through the manager) is shorter for a classic server-rendered CRUD app, and this subject's deviation is a deliberate, stated trade for testability and a clean ORM seam later, not a claim that the grain is wrong.

Two limits. The repository is still a list in one process, copied per call; the Data lessons replace its internals, not its interface. And the service instance is still built at module level inside `views.py`, which means the views file quietly knows how the service is constructed — the exact smell the next lesson removes by moving construction into one composition root.

## Your project so far
<!-- bite: ad3eb0f3-6521-445d-b9e3-eb6515cf217d -->

```text
mama-put-api/
├── .venv/                 ← the project's Python environment (never commit)
├── manage.py              ← python manage.py runserver / startapp
└── mama_put_api/          ← the project: settings, root urls, wsgi application
    ├── settings.py        ← MIDDLEWARE (ours on top) + INSTALLED_APPS now includes "menu"
    ├── middleware.py      ← RequestId + KitchenOnly (unchanged this lesson)
    ├── urls.py            ← open_shop + include("menu.urls") + handler404
    └── wsgi.py            ← untouched: the application object a server loads
menu/                      ← the app, sibling of the project package at the project root
├── urls.py                ← specials, item, collection patterns (6 operations)
├── views.py               ← HTTP only; _service built at module level (fixed next lesson)
├── services.py            ← MenuService + DishNotFound: the rules, no Django imports
└── repositories.py        ← InMemoryMenuRepository over SEED_DISHES: where dishes live
```

Pin unchanged: 7 operations, 7 public + 0 login + 0 permission — a move, counted as a move.

## Before moving on
<!-- bite: 81003698-7875-4b12-8d6e-1248448004e9 -->

**Done when** all seven operations answer exactly as they did in 004 from their new homes, the missing-dish rule lives in the service and nowhere else, and you can name the one file that changes when the store becomes a database.

**Next:** [[backend/frameworks/django/02-the-core-backend/006-wiring-dependencies|006 — Wiring Dependencies]]. The views file currently builds its own service at import time; that lesson hands every piece its dependencies from one composition root, and writes this subject's first test with a fake — no server, no database.

## Related
<!-- bite: 151bebf1-4235-4f7a-b57c-ce063874f63e -->

- [[backend/frameworks/django/02-the-core-backend/004-middleware|Previous: Middleware]]
- [[backend/frameworks/flask/02-the-core-backend/005-structuring-a-flask-app|Structuring a Flask App]] — the same three layers without a framework-mandated outer shape
- [[backend/frameworks/spring-boot/02-the-core-backend/006-structuring-a-spring-boot-app|Structuring a Spring Boot App]] — feature packages where Django has apps
- [[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]] — the idea in every language

## About this lesson
<!-- bite: 23fd5898-844d-491c-b3de-45f02f505ad6 -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so `startapp`'s generated folder, the `INSTALLED_APPS` registration step and `include()` resolution are written-not-run and queued on LIVE 168. The repository, service and view logic printed here was compiled and exercised against hand-written fake `django.http` / `django.urls` stubs in scratch while writing (the service and repository need no fakes at all), and the layer-edge and pin models are asserted by `scripts/diagrams/django_batch1.py`. `models.py` is deliberately left empty of ORM work: the Data lessons fill it behind the same repository interface.
- **Level:** Beginner → Intermediate. Lesson 05 of [[backend/frameworks/django/index|Django]]. Covers feature folders as Django apps, routes/services/repositories inside the app, the app-versus-server split (project package with settings, root urls and `wsgi.py` versus the `menu` app), and the pin re-derivation for a pure move: still 7.

