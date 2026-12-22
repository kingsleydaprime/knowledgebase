---
id: e3a90030-311a-45a8-9885-e05ee7cd25d2
---

# Django

**Django is a Python framework for building full web applications, and it comes with nearly everything.** It ships an ORM for the database, migrations, user accounts, and an admin site generated from your models, so you assemble almost nothing — and in return you build things the Django way. This lesson starts the Mama Put server the project from 001 makes possible, derives this subject's first operation count, and then walks the furnished rooms honestly, including the ones this subject does not move into yet.

## Before you start
<!-- bite: 9e77c4d6-5d2e-4013-91c5-585917d8063d -->

You should have the `mama-put-api` project from [[backend/frameworks/django/01-getting-set-up/001-installing-and-setting-up-django|001 — Installing and Setting Up Django]], with its `.venv` activated and `python manage.py check` passing. You should be able to read a Python function that takes an argument and returns a value, and say in one sentence what a request and a response are.

After this lesson you will be able to:

1. Write two views and wire them in the root URLconf with `path()`, and return JSON with `JsonResponse`.
2. Start the development server with `python manage.py runserver`, and say what happens for an unknown path and for a known path with the wrong method.
3. Derive this subject's initial operation pin — 2 public, 0 login-gated, 0 permission-gated — with the arithmetic shown.
4. Name Django's furnished parts (ORM, migrations, admin, auth, forms, templates), what this subject uses now, and what arrives in later lessons.

## What Django is
<!-- bite: 361c21fb-c067-4791-b95b-1118237f77af -->

Django is the **maximalist** end of the Python backend trade. Where a minimalist framework gives you routing and leaves the rest to you, Django ships an ORM (object-relational mapping: code that connects database tables to program objects), migrations (recorded steps for changing the database shape), an admin interface, auth with permissions, forms, templates, caching, security middleware and a test framework. Its bet is that most web applications need the same things, so providing them integrated beats assembling them. When the bet pays off, a working authenticated CRUD application with a database and an admin is an afternoon's work. When it does not, you fight the framework.

Its concurrency model is **WSGI, blocking**, with async support arriving piece by piece. WSGI is Python's standard interface between web server and app: requests arrive as an environment dictionary, apps answer with status, headers and body. Blocking means one request occupies one worker while it waits, rather than the worker moving on to another request. [[backend/frameworks/django/02-the-core-backend/003-routing|003 — Routing]] and the middleware lesson work inside that model; the production lessons deploy it.

## Think of it like this
<!-- bite: ca4dd19e-2650-4010-aeb0-a06667a4c356 -->

Think of renting a restaurant that already has the kitchen fitted, the till programmed, the storeroom labelled and a duty manager's office downstairs. You bring a menu and you cook. You do not wire the building, and fighting its layout to cook a different cuisine would cost more than it saves.

**Where the picture stops working.** A fitted building does not care how you organise the recipes. Django does: its project layout, its settings module and its fat-model convention shape where code lives and what it can easily do. That shaping is the trade underneath every section below — most web applications need the same things, so Django provides them, opinionated and integrated, and when your application needs something else you are working with, or against, a framework that has already decided some of it for you.

## Where we stopped
<!-- bite: 1fd9a2d9-302c-41e6-b204-7cff4454a9e7 -->

The project from 001 passes `python manage.py check` and answers nothing at all: it has a settings module, a root URLconf nobody has written for Mama Put yet, and a `wsgi.py` the server will load. Today we write the first two views into `mama_put_api/urls.py`, replacing whatever the generator put there, and start the server that loads them.

## Terms used in this lesson
<!-- bite: c0314439-7fbb-4f20-a9d1-d1257d202108 -->

1. **View**: A view is Django's name for the controller of this application: a Python function that takes a request and returns a response. It may be a plain function, as here, or a class; this subject writes function views for its API subset.
2. **URLconf**: The URLconf is the list, in a module conventionally called `urls.py`, of `path()` entries mapping an address pattern to a view. The root URLconf of this project is `mama_put_api/urls.py`; feature apps get their own `urls.py` in 005.
3. **`JsonResponse`**: This is Django's helper that turns a dictionary into a JSON response with the right content type. A top-level list needs `safe=False`, because by default `JsonResponse` insists on a dictionary.
4. **WSGI application**: The object a WSGI server loads and calls for every request. `startproject` writes ours in `mama_put_api/wsgi.py` as a variable named `application`; this lesson does not edit it, and production lessons put a real server in front of it.
5. **`runserver`**: `runserver` is `manage.py`'s development server command. It serves the project for learning and local checks, and warns that it is not for production; that warning is honest and worth reading once.
6. **Operation pin**: The operation pin is this subject's running count of the (method, path) pairs our own URLconfs answer, classified by gate: **public** needs no login, **login** needs any logged-in caller, **permission** needs a specific permission. Later lessons re-derive it whenever routes are added or re-gated, with the arithmetic shown. Paths the framework serves by itself are not counted.

## Step 1: your first two views, in the root URLconf
<!-- bite: 6de84d17-403d-49dc-9868-52ca4fad0a44 -->

Replace the contents of `mama_put_api/urls.py` with this. The views live in the URLconf module itself for exactly one lesson; 005 gives them their own app and stops that being true.

```python
from django.http import JsonResponse
from django.urls import path


def open_shop(request):
    return JsonResponse({"message": "Mama Put is open!"})


def list_menu(request):
    dishes = [
        {"id": 1, "name": "Jollof rice", "price_naira": 1500, "available": True},
        {"id": 2, "name": "Beans and plantain", "price_naira": 1200, "available": True},
        {"id": 3, "name": "Suya", "price_naira": 1800, "available": False},
    ]
    return JsonResponse(dishes, safe=False)


urlpatterns = [
    path("", open_shop),
    path("menu", list_menu),
]
```

Three things to notice before running anything. First, patterns have no leading slash: Django matches what follows the host, so `""` is the root path and `"menu"` is `/menu`. Second, a view takes the whole `request` and returns the whole response; there is no decorator registering it, because the registration is the `path()` entry that names it. Third, nothing here checks the method: `open_shop` ignores `request.method`, so Django will call it for POST as happily as for GET. Worked example 2 makes you predict the consequence before Routing fixes it properly.

## Step 2: start the server and ask it questions
<!-- bite: 85034e32-ef2b-429e-93e1-8f8fa78406c2 -->

From inside `mama-put-api`, environment activated:

```bash
python manage.py runserver
```

It prints the address it is listening on (written-not-run here: the development server's default address is part of the live check for this batch, LIVE 168). Leave it running, open a second terminal, and ask:

```bash
curl http://127.0.0.1:8000/
# {"message": "Mama Put is open!"}

curl http://127.0.0.1:8000/menu
# [{"id": 1, "name": "Jollof rice", "price_naira": 1500, "available": true}, {"id": 2, "name": "Beans and plantain", "price_naira": 1200, "available": true}, {"id": 3, "name": "Suya", "price_naira": 1800, "available": false}]
```

Then the two questions every framework subject asks first. For a path you never wrote:

```bash
curl -i http://127.0.0.1:8000/suya
```

Predict before you run it: no pattern fully matches `suya`, so no view is ever called, and Django's resolver answers **404** itself — in development, a debug page listing what did match, not your JSON. That default shape is Django's, and it is version- and settings-sensitive, so it is labelled written-not-run and checked live. The app's own 404 shape is [[backend/frameworks/django/02-the-core-backend/004-middleware|004 — Middleware]]'s business, and the one error shape for everything is the Errors lessons'.

And for a known path with the wrong method — `curl -i -X POST http://127.0.0.1:8000/menu` — predict 405 if you are carrying that instinct from Flask or Spring. Django's function views do not work that way: the resolver matched the path, the view was called, and the view must look at `request.method` itself. Today `list_menu` does not look, so POST gets the menu with status 200. That is not a bug to be embarrassed about in lesson 2; it is the honest Django starting point that Routing turns into explicit method handling with a hand-answered 405.

**Done when** the server is running, both `curl` calls above printed the JSON shown, and you have seen the 404 for `/suya` and still got 200 for `POST /menu` — and can say why each happened.

## Worked example 1: one request's trip, step by step
<!-- bite: 07b2614d-f4a1-4060-a6c0-b97bfee42e20 -->

**What we know.** You run `curl http://127.0.0.1:8000/menu`. **What we want.** Every hand the request passes through, and where the answer is decided.

![One request, GET menu: curl reaches the development server, the WSGI application runs the middleware list, the root URLconf matches the path to a view, and the view returns a JsonResponse; an unknown path is answered 404 before any view runs and a known path with the wrong method reaches the view, which must answer 405 itself](../../../images/django1-request-path.svg)

1. **curl sends** method GET, path `/menu`, to the development server's port.
2. **The server accepts the connection** and hands the request to the WSGI application in `mama_put_api/wsgi.py` — in this lesson, Django's own development server in front of that same application.
3. **The middleware list runs on the way in.** `settings.py`'s `MIDDLEWARE` list is nearly untouched by us so far, but it already wraps every request: that is why 004 can add two middlewares of our own and change behaviour everywhere without touching a view.
4. **The resolver walks `urlpatterns` in written order.** Pattern `""` does not match `menu`. Pattern `"menu"` does. First full match wins, and its view is `list_menu`.
5. **`list_menu(request)` runs** in the worker the server gave this request, builds the list of dictionaries, and returns `JsonResponse(dishes, safe=False)`.
6. **Django serialises** that list to JSON bytes, sets status 200 and the JSON content type, the response unwinds back through the middleware list, and curl prints it.

**Answer: the view decides the body; the resolver decided which view, and would have decided the 404 had no pattern matched.** Note what the trip does *not* contain: no decorator registration (Flask), no dispatcher ranking (Spring). Django's order is written order, which is why the next lesson's route-order bite matters.

## Worked example 2: predicting POST and an unknown path before running them
<!-- bite: 1998d934-bf90-453e-b83c-59690cc7c854 -->

**What we know.** The URLconf above, and nothing else changes — no method check in either view. **What we want.** The status for `POST /menu` and for `GET /suya`.

Trace each one operation at a time. For `POST /menu`: the resolver matches paths, and the pattern `"menu"` matches regardless of method, so it calls `list_menu`. `list_menu` never reads `request.method`, so it builds the same list and returns the same `JsonResponse`. Status **200**, menu body — the wrong-method request is answered as if it were a read. For `GET /suya`: pattern `""` does not match, pattern `"menu"` does not match, the list ends, and the resolver answers **404** before any view or any of our code runs (the middleware on the way out still sees that response, which 004 uses).

**Answer: POST /menu → 200 with the menu (a hole Routing closes), GET /suya → 404 from the resolver (correct, but Django's shape, not ours).** Two different failures, two different owners: the method hole belongs to the view, the 404 shape belongs to the app's error handling. Keeping those owners separate is how you avoid fixing the first by accident while chasing the second.

## Counting what we have built: the initial pin
<!-- bite: a61bd642-b679-47aa-959e-dd6a2e605f26 -->

Every subject in this vault that grows operations also grows a count of them, so that later additions can be checked instead of remembered. Django's count starts here, derived rather than asserted. The formula, in words first: the pin is the number of our (method, path) pairs, split by gate — public plus login-gated plus permission-gated. In symbols: $\text{pin} = \text{public} + \text{login} + \text{permission}$.

**What we know.** Our URLconf answers two pairs: `GET /` and `GET /menu`. No login exists anywhere in this subject yet — Authentication 1 is lesson 025 — so nothing can be login-gated or permission-gated today. **What we want:** $\text{pin} = ?$.

One line at a time: $\text{public} = 2$ (two pairs, both ungated). $\text{login} = 0$ (no accounts exist yet). $\text{permission} = 0$ (no permissions exist yet). $\text{pin} = 2 + 0 + 0$ (put the values in). $\text{pin} = 2$ (add).

**Answer: the initial pin is 2, classified 2 public + 0 login + 0 permission.** Two counting rules travel with it. First, we count only patterns in our own URLconfs — paths Django might serve itself outside them are not our operations. Second, classifications are by gate, not by method: a POST counted public today becomes permission-gated the day Authentication and Authorization lessons put a real gate on it, and that lesson re-derives the split in the open. The pin is small on purpose; its job is to be checkable when it is not.

## The concepts, translated
<!-- bite: 087e4016-f89d-404a-bf63-4a67870b1a4a -->

| Course concept | Django |
|---|---|
| **Controller** | view (function or class-based) |
| **Model / entity** | `models.Model` — also the repository, when we reach the ORM |
| **Repository** | the model's `Manager` / `QuerySet`, when we reach the ORM |
| **Validation** | a Form, or DRF's `Serializer` (both later, or our own door) |
| **Middleware** | the `MIDDLEWARE` list in settings — genuine onion layering |
| **Dependency injection** | **none built in** — imports, settings, and wiring of our own |
| **Router** | `urls.py`, `path()` |

The honest deviation in this subject sits in rows two and three. Django's grain puts the repository inside the model (the "fat model" below), and a subject that followed that grain everywhere would have no service layer to teach. This subject keeps the course layers — views, services, repositories of our own over an in-memory store, then the ORM behind the same repository interface — and reaches for Django's model as the persistence mechanism in the Data lessons. That is fighting the grain a little, on purpose, and the tradeoffs section at the end names the cost.

## The furnished rooms you are not moving into yet
<!-- bite: 9aa3770d-d4bb-4794-a059-caf5ec259513 -->

The rest of Django is real, and this lesson's job is to say what each room is and when this subject enters it — not to furnish it early. Models and migrations proper arrive in the Data lessons (011 onwards); the admin is Django's generated staff interface over those models; neither is run, migrated or registered in this batch.

```text
mama-put-api/
├── manage.py
├── mama_put_api/          ← settings, root urls, wsgi/asgi: the project package
└── menu/                  ← an app (arrives in 005): one feature folder
    ├── models.py          ← schema, in the Data lessons
    ├── views.py           ← request handlers
    ├── urls.py
    └── migrations/
```

One structural fact to carry away: Django splits a project into **apps** — self-contained feature modules — and inside each app the split is by *layer* file. That is closer to a modular monolith than it first looks, and 005 builds Mama Put's menu app exactly that way, with services and repositories of our own in place of the fat model for now.

## The ORM and migrations, in outline
<!-- bite: b5e48ccc-1420-471c-ba8b-bb836dbddb8f -->

Django's ORM is **Active Record**: the model class is the schema, the query interface and the domain object at once. This fragment is the stub outline of the room the Data lessons will furnish — read it as a picture, not as code this batch runs:

```python
class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices)
    created = models.DateTimeField(auto_now_add=True)
```

Migrations are generated by comparing those models against the recorded migration history, and the standing rule is: **read generated migrations before applying them.** A rename the generator reads as drop-and-create loses data. The Data lessons run `makemigrations` and `migrate` for real, review the output, and teach the N+1 discipline the index names (`select_related` / `prefetch_related`, or you have an N+1) with query counts to prove it. One piece of that arithmetic fits here because it needs no database: the stub's example of 100 orders printed one by one costs 1 query for the orders plus 1 per order for its customer — 101 queries — where one joined query costs 1. The worked problems drill it; the Data lessons measure it.

## The admin, DRF and async, in outline
<!-- bite: 990e43ef-632c-4109-8fa0-8d91319c2d45 -->

**The admin** is a production-usable CRUD interface with search, filtering, permissions and audit history, generated from your models with a handful of lines per model. Nothing in any ecosystem comes close for staff tools, and it is frequently the deciding reason to pick Django. Its limit is the mirror of its strength: it is for staff, modelled on your tables, and bending it into a customer-facing surface is a well-worn path to regret. This subject builds its API by hand and meets the admin in the later lessons its index promises, if at all — it is not part of the route a customer takes.

**Django REST Framework (DRF)** is the de-facto standard for JSON APIs on Django: serializers, viewsets with full CRUD, pagination, filtering and auth in a class hierarchy that takes real time to learn ("which method do I override" is its recurring question). This subject deliberately does not adopt it in the core lessons: the same layers — routing, a validation door, one error shape, services — are taught in plain Django views so the concepts stay visible, and DRF remains the named alternative a Django shop would reach for. Django's own JSON support, which you just used, is minimal by design.

**Async** is partial, honestly so: Django supports an async server interface (ASGI) and async views, some async ORM operations exist, and most third-party packages are still synchronous — calling the sync ORM from an async view raises `SynchronousOnlyOperation` unless wrapped. The index's verdict stands for this subject: **WSGI, blocking**, run sync unless a specific reason appears. If heavy async I/O becomes the requirement, that is a point for FastAPI, not a retrofit here.

## What it does badly, honestly
<!-- bite: 9387a215-a7be-44de-9949-1cdc10ceb51d -->

Four costs come with the furnished flat. The first: **fat models** tie business logic to the database — productive when small, a 2,000-line `models.py` coupling rules to persistence when large, with the remedy (a service layer) fighting the grain. **Settings are a Python module of globals**, imported everywhere, so environment-specific configuration is a solved-by-convention problem with several competing conventions. **Testing touches the database by default**: Django's `TestCase` wraps each test in a transaction, which makes most Django suites integration tests wearing a unit-test label — 006's first test with a fake avoids that on purpose. And **it is large**: for a JSON API and nothing else, most of Django is weight you carry and configure. This subject accepts the weight for the ORM, migrations and admin it gets later, and says so in the open.

## The Python in this lesson
<!-- bite: ef4a6e7d-b338-442e-88a8-eddf4c215ee1 -->

1. **`def open_shop(request): ... return JsonResponse({...})`**: A view is an ordinary function. Its one argument is the request object Django built for this call; its return value is the response. There is no base class to inherit and no decorator needed to exist.
2. **`JsonResponse(dishes, safe=False)`**: `JsonResponse` serialises a dictionary by default and refuses a top-level list unless `safe=False` says the programmer meant it. The parameter exists because a JSON list at the top level is valid JSON but was historically a footgun; here the menu *is* a list, so we say so.
3. **`path("menu", list_menu)`**: `path` pairs a pattern string with the view to call. Patterns are matched against the path with no leading slash, in written order, first full match wins — Routing drills the converters that live inside the string.
4. **`urlpatterns = [...]`**: A list of those pairs. The resolver walks it top to bottom for every request; order is therefore behaviour, and 003's specials pattern is placed with that in mind.

## Common pitfalls
<!-- bite: 6621592b-fecf-4d3a-84b8-b3965fb6f264 -->

1. **Starting the server from the wrong folder.** `python manage.py runserver` must run from `mama-put-api`, beside `manage.py`. From its parent it cannot find the file, and the fix is `cd`, not a flag.
2. **Expecting automatic 405s.** Django calls your function view for any method the path matches; if the view ignores `request.method`, POST gets the GET answer with 200. Method handling is the view's job here — Routing makes it explicit.
3. **Forgetting `safe=False` for a top-level list.** `JsonResponse([...])` raises `ValueError` at runtime. It is Django refusing on purpose; pass `safe=False` when the list is really the document.
4. **Leading slashes in patterns.** `path("/menu", ...)` never matches, because the resolver matches against the path without its leading slash. Patterns are written `"menu"`, `""`, never `"/menu"`.
5. **Leaving the server running from a stale edit.** `runserver` reloads on file changes in development, but a server started before you activated the right environment keeps serving the old process. Check the prompt shows `.venv` before blaming the code.
6. **Treating the development server as production.** `runserver` says plainly that it is not for production. Production runs a real WSGI server in front of `mama_put_api.wsgi` — the production lessons, not this one.

## Check your understanding
<!-- bite: 1f9b7380-851d-4387-ae3c-05d41dc3d79d -->

Try each one before you open the answer.

1. <!-- q: mcq id="1b1637de" -->
   With the URLconf from Step 1, what does `POST /menu` return today?

   - [x] 200 with the menu: the resolver matched the path and the view never checked the method
   - [ ] 405 Method Not Allowed with an `Allow` header, automatically
   - [ ] 404, because no POST pattern exists
   - [ ] The `open_shop` message, because POST routes to the root view

   <details><summary>Answer</summary>

   Django's resolver matches the path; the method is the view's concern. `list_menu` ignores `request.method`, so POST receives the same 200 menu as GET. Routing turns that into explicit method branches with a hand-answered 405.

   </details>

2. <!-- q: mcq id="c0d664a2" -->
   What answers `GET /suya` in this lesson's state?

   - [x] Django's resolver, with its default 404, before any view runs
   - [ ] `open_shop`, because it is first in `urlpatterns`
   - [ ] `list_menu`, returning an empty list
   - [ ] Nothing: the server closes the connection

   <details><summary>Answer</summary>

   No pattern fully matches `suya`, the list ends, and the resolver answers 404 itself. Our own 404 shape arrives with the middleware and errors lessons; today the shape is Django's default.

   </details>

3. <!-- q: exact id="0e8199c6" answer="2" -->
   This lesson derives the subject's initial operation pin. How many operations does it count, with 2 public, 0 login and 0 permission?

   <details><summary>Answer</summary>

   2. The formula is public + login + permission = 2 + 0 + 0 = 2: `GET /` and `GET /menu`, both ungated because no login exists in the subject yet.

   </details>

4. <!-- q: gap id="15ef8f00" answers="safe=False" -->
   A view returning a top-level list must write `JsonResponse(dishes, ___)`, or Django raises `ValueError` at runtime.

   <details><summary>Answer</summary>

   `safe=False`. By default `JsonResponse` insists the document is a dictionary; the menu is a list, so the view says so explicitly.

   </details>

5. <!-- q: open id="699f5afc" -->
   In your own words, what is Django's bet, and what does it cost when the bet fails?

   <details><summary>Answer</summary>

   The bet: most web applications need the same things — database access, migrations, users, an admin, security — so a framework should provide them integrated and opinionated. When it pays off you assemble almost nothing; when your application needs a different shape, you are fighting a framework that has already decided, including its fat-model grain and settings-as-globals.

   </details>

6. <!-- q: open id="8659af14" -->
   Why does this subject keep its own service and repository layers instead of putting Mama Put's rules on Django models?

   <details><summary>Answer</summary>

   Django's grain puts logic on the model, which is also the persistence layer — productive when small, coupled when large, and hard to test without a database. Keeping services and repositories of our own behind the views makes the rules testable with a fake (006) and lets the ORM arrive later behind the same repository interface (the Data lessons), at the admitted cost of working slightly against the framework's grain.

   </details>

## Check your understanding: worked problems
<!-- bite: bcab246b-4d44-415e-a1fe-cdda225ea0e8 -->

Work each one before you open the answer, with the method on paper: one operation per line.

1. <!-- q: exact id="7005b054" answer="251" -->
   A page prints the customer name for each of 250 orders, touching `order.customer.name` lazily, so each order costs one extra query after the first. How many queries is that in total?

   <details><summary>Answer</summary>

   1 query for the orders, then 250 more, one per order: 1 + 250 = 251. That is the stub's N+1 arithmetic with fresh numbers: 100 orders cost 101 the same way.

   </details>

2. <!-- q: exact id="75ac9b5a" answer="1" -->
   The same 250 orders, fetched with `select_related("customer")` so the customer joins the first query. How many queries in total?

   <details><summary>Answer</summary>

   1: the join folds each per-order query into the single first query, leaving exactly one query in total.

   </details>

3. <!-- q: exact id="e2c33011" answer="3" -->
   A later lesson adds one ungated route to this lesson's state, before any login exists. Public was 2, login 0, permission 0. What is the new pin?

   <details><summary>Answer</summary>

   3. Public becomes 2 + 1 = 3, and the pin is 3 + 0 + 0 = 3. The method is the derivation in this lesson with one added operation.

   </details>

4. <!-- q: exact id="7cfeaa2c" answer="404" -->
   With Step 1's URLconf unchanged, a request arrives for `GET /jollof`. No view checks anything. What status answers it?

   <details><summary>Answer</summary>

   404. Neither pattern fully matches, so the resolver answers before any view runs — the same owner as `/suya` in worked example 2.

   </details>

## Practice — independent task
<!-- bite: 59610a0c-5c03-4699-8bce-ca1197fdac8e -->

Change what the menu *is*, not how many operations answer it:

1. Add a fourth dish to `list_menu`'s list: id 4, "Ofada rice", price 2000, available true.
2. Predict, in your notes, the status and body of `POST /menu` after the change, and of `GET /menu`.
3. Run both with `curl -i` and compare.

**Done when** `GET /menu` shows four dishes including Ofada rice, your prediction for `POST /menu` (still 200, same four dishes, because the view ignores the method) matched what curl printed, and the pin is still 2 — you changed data, not operations.

## Tradeoffs, limits and extensions
<!-- bite: ea49247b-5cb8-4418-aed3-3cde9c31b443 -->

This lesson teaches the API subset of a full-stack framework, and the boundary is deliberate. Django's own JSON support is minimal, its templates, forms and admin are for server-rendered and staff surfaces, and its ORM arrives in the Data lessons; none of that is missing by accident. The cost of staying in the subset is carrying weight (settings, middleware, WSGI plumbing) that a minimalist framework would not ask for. The gain is that the same project grows into the ORM, migrations and admin without a rewrite when the Data lessons enter those rooms.

Two limits stated plainly. The views ignore the method, the query string and the body: reads work, writes do not exist yet, and Routing is the fix. And the menu is three dictionaries rebuilt on every request: correct for a first server, and exactly the thing the repository in 005 and the database in the Data lessons replace in stages.

## Your project so far
<!-- bite: f8a7f348-341f-4d9f-8e37-e6d94795872a -->

```text
mama-put-api/
├── .venv/                 ← the project's Python environment (never commit)
├── manage.py              ← python manage.py runserver / check, and later commands
└── mama_put_api/          ← the project package
    ├── settings.py        ← settings module, generator's version (middleware list lives here)
    ├── urls.py            ← OUR root URLconf: open_shop and list_menu, 2 operations
    └── wsgi.py            ← the application object a server loads (untouched)
```

## Before moving on
<!-- bite: 4bb649c8-e3f1-4071-a1dc-cacec1467455 -->

**Done when** the server answers `GET /` and `GET /menu` with the JSON above, you have seen the resolver's 404 and the view's method-blind 200, and you can re-derive the pin 2 = 2 + 0 + 0 without looking.

**Next:** [[backend/frameworks/django/02-the-core-backend/003-routing|003 — Routing]]. The menu gets its other jobs — one dish, add, change, remove, specials — read from the path, the query string and the body in Django's way, and the pin moves with the arithmetic shown.

## Related
<!-- bite: a19261d9-6896-4a55-9fe0-7ecf4ec32ba4 -->

- [[backend/frameworks/django/01-getting-set-up/001-installing-and-setting-up-django|Previous: Installing and Setting Up Django]]
- [[backend/frameworks/flask/02-the-core-backend/002-flask|Your First Flask Server]] — the minimalist Python twin of this lesson
- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot & Scheduling]] — the other batteries-included framework
- [[backend/frameworks/index|Choosing a Python framework]] — how to choose

## About this lesson
<!-- bite: 7b72ee7f-df43-4ad5-90a1-e2057b146811 -->

- **Not run yet:** brought to the standard on 2026-12-15 from the overview note that sat in this slot (its structure, concepts table, ORM/admin/DRF/async outline and honest costs kept, in outline only where the Data lessons will furnish them), without a real Django to run against: Django is not installed on the authoring machine, so the `runserver`, resolver, 404-shape and `JsonResponse` behaviours are written-not-run, the printed views were compiled and exercised against hand-written fake `django.http` / `django.urls` stub modules in scratch while writing, and every live behaviour is queued on LIVE 168 (checks-first: `runserver`, the default 404, method-blind views). The pin arithmetic (2 = 2 + 0 + 0) and the route model are asserted by `scripts/diagrams/django_batch1.py`.
- **Level:** Beginner → Intermediate. Lesson 02 of [[backend/frameworks/django/index|Django]]. Covers the first server (two function views, the root URLconf, `JsonResponse`, `runserver`), the request's trip through server, WSGI application, middleware list and resolver, the initial operation pin, and Django's furnished parts in outline — ORM and migrations, admin, DRF and async — each placed where the index's later lessons actually use it.
- *Source: [reference] — from the Django and DRF documentation, and the overview note this lesson replaces.*
