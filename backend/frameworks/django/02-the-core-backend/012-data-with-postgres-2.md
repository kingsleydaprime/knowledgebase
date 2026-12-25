---
id: 2cdbb06f-c029-4036-943b-f29d9096eff7
---

# Data with PostgreSQL 2: The Pool and a Real Repository

**A real repository means the same five methods the in-memory tray always answered, now implemented against PostgreSQL through the ORM — with every row mapped to a plain dict in one place.**

## Before you start
<!-- bite: 4845b8d1-8743-41dd-b198-d2564222e203 -->

You should have the migrated database from [[backend/frameworks/django/02-the-core-backend/011-data-with-postgres-1|011 — Data with PostgreSQL 1: Tables and Migrations]]: `dishes` and `orders` tables with constraints, three seeded dishes, `.env` wiring in settings — and an API still serving the in-memory tray, because `build_menu_service` still constructs `InMemoryMenuRepository`. Pin at 7.

After this lesson you will be able to:

1. Say what Django's connection "pool" actually is — one persistent connection per thread, reused within `CONN_MAX_AGE` — and how that differs from a sized pool object.
2. Add `portions_left` to every dish shape: door, in-memory seeds, service.
3. Implement `PostgresMenuRepository` behind the unchanged interface, mapping rows to dicts in one function.
4. Swap it in with one line in the composition root, and prove a dish survives a restart.
5. Re-derive the pin: still 7.

## What a repository on Postgres is
<!-- bite: 20de5681-4a6d-43cb-8692-fe8be9a7662b -->

A repository on Postgres is the same job the in-memory repository always did — list, get, add, replace, delete — with the list replaced by table queries. Nothing above it changes its mind: the service still speaks dicts, the views still speak HTTP, and the interface between them still has five methods with the same shapes. What changes is inside the repository: Django's ORM builds the SQL, bound parameters carry the values, and each model instance is translated back into the plain dict the rest of the app expects, in exactly one function.

## Think of it like this
<!-- bite: 7992c151-6066-46dc-b09d-549e636ab26e -->

Think of the storeroom again, now with a real store instead of Mama's memory. The waiter (view) still asks the chef (service) for plates; the chef still asks the storeroom keeper (repository) for ingredients. The keeper now walks to labelled shelves in a locked store room and brings back exactly what was asked for, written on the same kind of slip as always. The kitchen never learns where the shelves are.

**Where the picture stops working.** A keeper can hand over the wrong yam and be corrected. The ORM assembles SQL from the call — field names, filters, ordering — and a wrong call assembles wrong SQL just as fluently. Reading the queries a repository call generates is this lesson's audit habit, stated where it matters: every method below is short enough to read its own SQL in your head.

## Where we stopped
<!-- bite: 006b32b2-7c3c-4771-a41a-324bf0a6031a -->

The tables are seeded and ignored. Restart the server and the API serves the in-memory seed — Jollof, Beans, Suya — while the database holds Jollof, Beans and Pounded yam, and POSTs go to the tray that forgets. Two menus, one API, no connection between them: the wiring line still reads `InMemoryMenuRepository()`, and no dish anywhere carries `portions_left` yet, the pot count the last-plate lesson will spend.

## Terms used in the real repository
<!-- bite: b1d63590-f83b-410b-af24-aa9351db619a -->

1. **Connection reuse**: Django keeps one database connection open per thread and hands it to request after request, closing it after `CONN_MAX_AGE` seconds idle. There is no pool object to build or size in this subject — reuse is a settings value.
2. **Manager**: A manager is the model's query entry point: `Dish.objects` builds and runs queries for the dish table. Repositories talk to managers; views talk to nobody's manager.
3. **Row mapping**: Row mapping is translating one result row — a model instance here — into the app's own dict shape, in one function (`dish_to_dict`). Nothing above the repository ever sees a model instance.
4. **Placeholder**: A placeholder is the `%s` slot in generated SQL where a value is bound separately from the statement text. Values travel as parameters, never pasted into the SQL — which is why injection cannot happen through them.
5. **Protected delete**: A protected delete is a delete the foreign key refuses: `PROTECT` on the order's dish key turns "delete this dish" into a named refusal when orders reference it.

## Choosing the pool, out loud
<!-- bite: 4ce53282-62cd-44e9-ab8b-d3020a0ce22f -->

The lesson title promises a pool, and Django's honest answer starts with what does not exist. Flask's subject builds a `psycopg_pool.ConnectionPool` and Spring's configures Hikari to a stated maximum: both own a queue of connections and hand them out per use. Django owns no such queue. Its PostgreSQL backend keeps **one persistent connection per thread**, opened on first use and reused until `CONN_MAX_AGE` seconds pass or the process ends; the development server's threads each hold their own, and there is no maximum-pool-size knob to tune because there is no pool — the thread count is the ceiling, set by the server, not by settings.

That is a real difference with a real consequence, stated rather than papered over: under a threaded server, concurrent requests are bounded by threads and each thread's connection, so database pressure shows up as thread waiting, not pool exhaustion. The one setting this lesson writes is the reuse lifetime, added to the `DATABASES` dict from Data 1:

```python
# mama_put_api/settings.py — the DATABASES dict gains one key
        "PORT": os.environ["POSTGRES_PORT"],
        "CONN_MAX_AGE": 60,
```

Sixty seconds: a connection idle longer than a minute is closed and reopened on next use, which keeps stale connections from haunting a restarted database. The exact lifetime is a production tuning question (Production Config revisits settings wholesale); the teaching point is that the knob *is* the pool story in Django. A raw psycopg pool bolted beside the ORM is named here only to be declined: two connection regimes for one database is how transaction bugs are born, and the ORM's unit-of-work in the next lesson assumes Django's own connections throughout.

## Step 1: portions_left arrives everywhere
<!-- bite: 243aa0c0-67f9-46ed-8ce3-63c01f88cfec -->

The pot count enters every dish shape before the repository lands, so the swap changes no dict the API returns. Three small edits. In `mama_put_api/validation.py`, add the checker and thread it through both doors:

```python
def _clean_portions(data, issues):
    if "portions_left" not in data:
        return None
    value = data["portions_left"]
    if type(value) is not int:
        issues.append(_issue("body", "portions_left", "portions_left must be a whole number"))
        return None
    if value < 0:
        issues.append(_issue("body", "portions_left", "portions_left must not be below 0"))
        return None
    return value
```

In `validate_new_dish`, call it beside the other three checkers and add `"portions_left": 0 if portions is None else portions` to the clean dict. In `validate_dish_changes`, call it the same way and copy `"portions_left"` into `cleaned` when present, beside `available`. A new dish with no pot count starts at 0 portions — Mama cooks a pot before it can be ordered from, never the reverse.

In `menu/repositories.py`, the in-memory seeds gain the field (`40`, `25`, `0` for Jollof, Beans and Suya). In `menu/services.py`, two lines change: `add_dish`'s built dict gains `"portions_left": data.get("portions_left", 0)`, and `change_dish`'s field list becomes `("name", "price_naira", "available", "portions_left")`. The fake in 006's test needs no change: its dishes are built by the test itself, and the service only reads the fields it is handed.

**Done when** `GET /menu` shows `portions_left` on every dish from the in-memory tray, a PATCH of `{"portions_left": 5}` sticks, and a POST with `"portions_left": -1` answers the door's 400.

## Step 2: the Postgres menu repository
<!-- bite: fe649f24-ce74-452e-b81d-0b5a0527edbb -->

Append to `menu/repositories.py` — the in-memory class stays, for tests. The imports sit with the new code because importing models at module top would make every plain import of this file need Django settings configured; in the server and the swapped wiring those settings always exist, and the cost is named in Step 3:

```python
from django.db.models import ProtectedError

from mama_put_api.errors import conflict
from menu.models import Dish


def dish_to_dict(dish):
    return {
        "id": dish.id,
        "name": dish.name,
        "price_naira": dish.price_naira,
        "available": dish.available,
        "portions_left": dish.portions_left,
    }


class PostgresMenuRepository:
    def list_dishes(self):
        return [dish_to_dict(dish) for dish in Dish.objects.order_by("id")]

    def get_dish(self, dish_id):
        dish = Dish.objects.filter(id=dish_id).first()
        return None if dish is None else dish_to_dict(dish)

    def add_dish(self, dish):
        created = Dish.objects.create(
            name=dish["name"],
            price_naira=dish["price_naira"],
            available=dish.get("available", True),
            portions_left=dish.get("portions_left", 0),
        )
        return dish_to_dict(created)

    def replace_dish(self, dish_id, changes):
        dish = Dish.objects.filter(id=dish_id).first()
        if dish is None:
            return None
        for field in ("name", "price_naira", "available", "portions_left"):
            if field in changes:
                setattr(dish, field, changes[field])
        dish.save()
        return dish_to_dict(dish)

    def delete_dish(self, dish_id):
        try:
            deleted, _by_model = Dish.objects.filter(id=dish_id).delete()
        except ProtectedError:
            raise conflict(
                "dish-has-orders",
                f"Dish {dish_id} has orders and cannot be deleted.",
            ) from None
        return deleted > 0
```

Read it against the in-memory class method by method: same five names, same returns, `None` for missing exactly where the tray returned `None`. Three Django-honest choices inside. `filter(...).first()` instead of `get(...)`: `get` raises the model's `DoesNotExist` exception, and this interface's contract is `None` — `first()` keeps the contract without a try in every caller. `delete()` returns a `(count, {model: count})` tuple, and the bool the interface promises is `deleted > 0` derived from it. And the protected delete raises the shared `conflict` kind from the repository — the one place a database refusal is translated into business words, so the handler answers it as the 409 problem `dish-has-orders` with no view change. The in-memory `delete_dish` knows nothing of orders and still succeeds; that divergence between the two implementations is stated, and the interface's bool-returning happy path is unchanged.

`created_at` never leaves the repository: the mapping names five fields, and the timestamp stays a database fact, not an API field. Every row passes through `dish_to_dict` — a field added to the model later joins the API here, in one place, or nowhere.

**Done when** the class exists beside the in-memory one and `menu/services.py` is untouched by this step — the seam from Structuring holds with no service edit at all.

## Step 3: one line in the composition root
<!-- bite: e8d55fb1-aa51-42e6-8a3c-d616ae93376a -->

In `mama_put_api/wiring.py`, the default repository changes — one line, plus its import:

```python
from menu.repositories import InMemoryMenuRepository, PostgresMenuRepository
from menu.services import MenuService
from orders.repositories import InMemoryOrdersRepository
from orders.services import OrdersService


def build_menu_service(repository=None):
    if repository is None:
        repository = PostgresMenuRepository()
    return MenuService(repository)


def build_orders_service(menu_service, repository=None):
    if repository is None:
        repository = InMemoryOrdersRepository()
    return OrdersService(repository, menu_service)
```

(`build_orders_service` is shown whole because the file is read whole; its line does not change here — orders go to Postgres in the next lesson.)

Restart the server and the tray is the database's now: three seeded dishes (Pounded yam where Suya was, both trays being development data), `portions_left` on every row. The persistence proof:

```bash
curl -s -X POST http://127.0.0.1:8000/menu -H "X-Kitchen-Key: mama-kitchen" \
  -H "Content-Type: application/json" \
  -d '{"name": "Ofada rice", "price_naira": 2000, "portions_left": 12}'
# {"data": {"id": 4, "name": "Ofada rice", "price_naira": 2000, "available": true, "portions_left": 12}}
```

Restart the server, then `GET /menu/4` — still there. That restart is the whole lesson in one gesture: the store finally outlives the process.

One honest cost, from Step 2's import placement: importing `menu.repositories` now imports `menu.models`, which needs Django settings configured. The views module always has them (the server configured settings before importing anything), but 006's plain-script fake test imports the wiring, which imports this file. Its header gains two lines so the test keeps running with no server:

```python
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mama_put_api.settings")

import django

django.setup()
```

at the top of `tests/test_menu_service.py`, before the wiring import. The test still needs no database connection — setup configures models without connecting — but it now needs settings to exist. That friction is Django's model import machinery stating its price in the open; the fake seam itself is untouched.

![The menu repository on Postgres: views still talk only to the service, the service still talks only to the repository interface, and PostgresMenuRepository implements that interface with the Dish model, mapping each row to a plain dict in one function while Django reuses one persistent connection per thread](../../../images/django2-real-repository.svg)

**Done when** a POSTed dish survives a server restart, `GET /menu` shows the database seed with portions, and `python -m tests.test_menu_service` still passes with no server running.

## Why placeholders stop injection
<!-- bite: 90008830-e17b-4a79-8a1f-9ae4807158b0 -->

Every value in Step 2 reaches PostgreSQL as a bound parameter, never as pasted SQL text. When the repository calls `Dish.objects.filter(id=dish_id)`, Django compiles a statement shaped like `SELECT ... FROM menu_dish WHERE id = %s` and sends `dish_id` beside it as a parameter; the server receives the statement structure and the value separately, so a value can never be re-read as SQL syntax. That separation is the whole defence, and it holds however hostile the value is: a dish named `x'; DROP TABLE dishes; --` (legal input — trimmed text within 80 characters) is stored as a name, listed as a name, and the table stands. The Practice sends exactly that name.

**NEVER** — do not paste values into SQL text, in an f-string or by concatenation, in a raw query or anywhere else:

```python
# NEVER — shown only to be refused
"SELECT * FROM menu_dish WHERE price_naira > " + min_price
```

Django's raw escape hatches (a manager's `raw()` queryset, a cursor from `django.db.connection`) exist for queries the ORM cannot say, and the honest form of either binds parameters the same way — `cursor.execute("... WHERE id = %s", [dish_id])`, params in a list, never formatted in. This subject's main track needs no raw SQL in these lessons; the hatches are named so that reaching for one later is a decision, not a reflex.

## Counting again: the swap is not an addition
<!-- bite: a84d94af-a8f8-4561-890d-255c6261b7bd -->

$\text{new pairs} = 0$ (the repository behind existing pairs answers no new pair). $\text{public} = 7 + 0$ (put the values in). $\text{pin} = 7 + 0 + 0$ (put the values in). $\text{pin} = 7$ (add).

**Answer: 7, unchanged — 7 public + 0 login + 0 permission.** Persistence changed; the count, counting answers, did not.

## Worked example 1: one creation, shelf to slip
<!-- bite: 3885f153-12af-444a-a20b-7085037677b0 -->

**What we know.** The swapped wiring, the seeded table (next dish id 4), and a keyed POST of Ofada rice at 2000 with 12 portions. **What we want.** Every handoff, and where the row is born.

1. The guard passes the keyed write; the resolver matches `menu`; the view runs the door — clean dict out, `available` defaulted true.
2. `_service.add_dish(cleaned)` builds its dish dict, now including `portions_left: 12`, and calls the repository.
3. `PostgresMenuRepository.add_dish` calls `Dish.objects.create(...)` with four keyword values. Django compiles one `INSERT` with four placeholders and binds the values beside it.
4. PostgreSQL checks the constraints as the row lands (price positive, portions non-negative, name non-empty), assigns identity id **4**, and the ORM returns the instance.
5. `dish_to_dict` copies five fields into a plain dict; the service returns it; the view wraps `{"data": ...}` at 201 with `Location: /menu/4`.

**Answer: id 4 in the table, the same dict shape the tray always returned, and a restart away from proof.** Nothing between view and repository learned that a database exists — the swap's entire blast radius was the wiring line and the new class.

## Worked example 2: deleting a dish with orders
<!-- bite: 9b7fc2f1-61f2-41fb-ba0b-0a78e2b0d9ec -->

**What we know.** Dish 1 has an order row referencing it (inserted in the shell for this trace). A keyed `DELETE /menu/1` arrives. **What we want.** The status, the code, and why the in-memory tray would have answered differently.

1. Guard passes, resolver matches the item pattern, `dish_detail` calls `_service.remove_dish(1)`.
2. The service confirms the dish exists, then calls `repository.delete_dish(1)`.
3. The repository's `filter(id=1).delete()` reaches PostgreSQL, whose foreign key — created by migration 0001 with Django's `PROTECT` — refuses: orders still reference dish 1. Django surfaces the refusal as `ProtectedError`.
4. The repository translates it once: `conflict("dish-has-orders", ...)` raised as an `AppError`, kind `conflict`.
5. The error handler maps kind to status: **409**, problem body, code `dish-has-orders`.

**Answer: 409 `dish-has-orders`, dish and orders both intact.** The in-memory repository, knowing no orders, would have deleted the dish and answered 204. That divergence is the honest price of a fake that models only its own tray — and the reason the protected behaviour is proved against Postgres, while the fake keeps proving the service's rules.

## The Python in this lesson
<!-- bite: b7fcfa28-7f20-4a90-9c56-f6d0fdbe7915 -->

1. **`Dish.objects.filter(id=dish_id).first()`**: `filter` builds a query, `first()` runs it for one row or `None`. The repository interface promises `None` for missing, so the `None`-returning call is the honest one — `get()` would raise instead.
2. **`setattr(dish, field, changes[field])` in a loop over known fields**: The door already described which fields may change; the loop copies exactly those, so a stray key in `changes` can never become a column.
3. **`deleted, _by_model = ...delete()`**: Django's delete returns a tuple — total count first. The interface's bool is derived, `deleted > 0`, in the repository where the tuple is understood.
4. **`"CONN_MAX_AGE": 60`**: Seconds of idle connection reuse per thread. The whole pool story in one settings key, because Django has no pool object to size.
5. **`os.environ.setdefault("DJANGO_SETTINGS_MODULE", ...)` then `django.setup()`**: The two lines a plain script needs before importing code that imports models. Setup configures the app registry without opening a connection.

## Common pitfalls
<!-- bite: 5bace6ba-eb56-4144-97ee-46d214f5df8d -->

1. **Expecting a pool object to tune.** There is no `max_size` to set; threads are the ceiling and `CONN_MAX_AGE` is the knob. Bolting a separate psycopg pool beside the ORM creates two connection regimes for one database.
2. **Using `get()` in a repository that promises `None`.** `Dish.DoesNotExist` escaping upward turns a missing dish into a 500 at the handler's bug door. `filter().first()` keeps the interface's contract.
3. **Letting model instances leak above the repository.** A view serialising a `Dish` directly couples HTTP to the ORM and breaks the fake seam. `dish_to_dict` is the only crossing.
4. **Pasting values into raw SQL "just here".** The moment a value is formatted into statement text, placeholders stop protecting anything. Raw means bound parameters or nothing.
5. **Forgetting the settings lines in plain-script tests.** Importing models without `DJANGO_SETTINGS_MODULE` fails before any test runs. Two lines at the top of the script, as in Step 3.
6. **Assuming the fake delete matches the real one.** The in-memory tray deletes dishes with orders happily; Postgres refuses. Know which implementation a test exercised before trusting its 204.

## Check your understanding
<!-- bite: df171941-1d6d-4034-9475-cda1ab081149 -->

Try each one before you open the answer.

1. <!-- q: mcq id="441b1557" -->
   What is Django's connection "pool" in this subject's design?

   - [x] One persistent connection per thread, reused for up to `CONN_MAX_AGE` seconds — no pool object exists to size
   - [ ] A `ConnectionPool` capped at 10, configured in settings like Hikari
   - [ ] A new connection opened per request and closed after it
   - [ ] The `psycopg_pool` pool the repository builds at import

   <details><summary>Answer</summary>

   Django's backend reuses one connection per thread; `CONN_MAX_AGE` is the only knob. Flask and Spring own sized pools — Django's story is reuse, stated in "Choosing the pool, out loud".

   </details>

2. <!-- q: mcq id="c104fb49" -->
   A dish named `x'; DROP TABLE dishes; --` is POSTed through the door (it fits the name rules). What happens?

   - [x] It is stored and listed as a dish with that name; the value travelled as a bound parameter, never as SQL text
   - [ ] The table is dropped, because the ORM pastes values into the statement
   - [ ] The door refuses it for containing punctuation
   - [ ] PostgreSQL executes the second statement and errors

   <details><summary>Answer</summary>

   Placeholders separate statement structure from values, so hostile text is inert data. The door's rules govern length and type; safety against injection comes from binding, not from censoring names.

   </details>

3. <!-- q: exact id="39008284" answer="7" -->
   The repository swapped underneath every menu route. No pair was added, removed or re-gated; the pin was 7 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   7. Implementations behind pairs are not pairs: 7 + 0 + 0 = 7.

   </details>

4. <!-- q: gap id="68b17295" answers="CONN_MAX_AGE" -->
   Django's one connection-reuse setting, added to `DATABASES` in this lesson, is `___`.

   <details><summary>Answer</summary>

   `CONN_MAX_AGE` — seconds a thread's connection is reused while idle. It is the whole pool story here because Django builds no pool object.

   </details>

5. <!-- q: open id="8cbed086" -->
   Why does `get_dish` use `filter(...).first()` rather than `get(...)`?

   <details><summary>Answer</summary>

   The repository interface promises `None` for a missing dish, and the service builds its not-found kind from that `None`. `get()` raises `Dish.DoesNotExist` instead, which would escape as a bug-door 500 unless every caller caught it. `first()` keeps the contract in one place.

   </details>

6. <!-- q: open id="4e02584e" -->
   `DELETE /menu/1` answers 409 `dish-has-orders` on Postgres but would answer 204 over the in-memory tray. Is the interface broken?

   <details><summary>Answer</summary>

   No — the interface is the five methods and their happy-path shapes; the implementations diverge on a case only one of them can know about. The tray has no orders to protect. The divergence is named in worked example 2, and protected behaviour is proved against the real repository.

   </details>

## Check your understanding: worked problems
<!-- bite: aa585041-6ab8-4b29-9ed3-aa4c720bfd4f -->

Work each one before you open the answer.

1. <!-- q: exact id="69da583a" answer="1" -->
   Five sequential GETs run on one server thread with `CONN_MAX_AGE` of 60 seconds and no idle gap over a second. How many database connections does Django open in total for them?

   <details><summary>Answer</summary>

   1. One connection per thread, reused across requests within the reuse lifetime — the arithmetic behind the pool decision.

   </details>

2. <!-- q: exact id="b1bf135a" answer="5" -->
   `dish_to_dict` returns the API dict for a dish. How many keys does it carry?

   <details><summary>Answer</summary>

   5 — `id`, `name`, `price_naira`, `available`, `portions_left`. `created_at` stays inside the repository by construction.

   </details>

3. <!-- q: exact id="8fded3cf" answer="409" -->
   The shell inserts an order for dish 1, then a keyed DELETE for dish 1 is sent. What status answers?

   <details><summary>Answer</summary>

   409. The foreign key's `PROTECT` refuses, the repository raises kind `conflict`, and the handler maps it: 409 `dish-has-orders` — worked example 2.

   </details>

4. <!-- q: exact id="0fcd4d29" answer="7" -->
   From the pin 7 = 7 public + 0 login + 0 permission, the menu repository is swapped for its Postgres implementation with no route change. What is the pin?

   <details><summary>Answer</summary>

   7. Same pairs, same classes: 7 + 0 + 0 = 7.

   </details>

## Practice — independent task
<!-- bite: 65e160d4-cceb-4caf-8cda-dfb14fb9eb1d -->

Attack the new repository, then prove it remembers:

1. POST the injection name `x'; DROP TABLE dishes; --` as a dish (price 100, portions 1). List the menu: the dish appears under that exact name. Then `psql` `\d dishes` and a count — table and rows intact. DELETE the dish afterwards.
2. POST a normal dish, restart the server, and GET it by id. Record the restart proof in your notes.
3. PATCH a dish's `portions_left` to 7, restart again, and confirm the value persisted — behaviour the tray never had.

**Done when** the hostile name is stored as inert data with the table provably intact, both restart checks found their rows, and `python -m tests.test_menu_service` still passes.

## Tradeoffs, limits and extensions
<!-- bite: 5cb20cb1-0efc-4ba4-a0a0-91e72b95d744 -->

The ORM repository trades visible SQL for generated SQL. The gain is the one Structuring promised: five methods, one mapping function, and a swap whose blast radius was a wiring line. The cost is Django's import machinery — models need configured settings before any import touches them, which the plain-script tests now pay for with two lines — and a connection regime (per-thread reuse) chosen by the framework, not by this subject.

Two limits. Queries are read from the ORM's calls, not written: the listing lessons will meet `select_related` and query counts precisely because generated placement has costs. And `CONN_MAX_AGE` is a development lifetime, stated at 60 seconds; production connection budgeting across processes belongs to the production arc, where the arithmetic is done per process and multiplied honestly.

## Your project so far
<!-- bite: 7f940855-6d8b-4027-8182-0a3ef1cf8d81 -->

```text
mama-put-api/
├── .venv/                  ← the project's Python environment (never commit)
├── .env                    ← POSTGRES_* values (never commit) · .env.example committed
├── manage.py               ← runserver / startapp / makemigrations / migrate / shell
├── check_door.py           ← throwaway scratch proof (delete it)
├── tests/
│   ├── test_menu_service.py← fake test; settings.setup() lines added, still no server
│   └── test_orders_service.py← orders kinds over the menu service (009 practice)
└── mama_put_api/           ← the project package
    ├── settings.py         ← DATABASES PostgreSQL + CONN_MAX_AGE 60; POSTGRES_* from .env
    ├── middleware.py       ← RequestId + ErrorHandler + KitchenOnly
    ├── validation.py       ← the door, now including portions_left
    ├── errors.py           ← kinds + STATUS_FOR_KIND + problem_body
    ├── wiring.py           ← build_menu_service now PostgresMenuRepository (one line)
    ├── urls.py             ← open_shop envelope + handler404 problem
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── migrations/         ← 0001_initial (Dish)
    ├── urls.py             ← specials, item, collection patterns
    ├── views.py            ← raises only; envelope successes
    ├── services.py         ← portions_left through add/change; raises kinds
    ├── models.py           ← Dish proper — fields + three check constraints
    └── repositories.py     ← InMemory (tests) + PostgresMenuRepository + dish_to_dict
orders/                     ← app: service + in-memory repository, no route yet
    ├── migrations/         ← 0001_initial (Order, depends on menu 0001)
    ├── models.py           ← Order proper — foreign key PROTECT + three constraints
    ├── services.py         ← OrdersService raising kinds
    └── repositories.py     ← InMemoryOrdersRepository

mama-put-db (container)     ← postgres, recorded tag; the menu now lives here
```

Pin unchanged: 7 operations, 7 public + 0 login + 0 permission. The menu survives restarts; orders still run on the in-memory repository, and no route can place one.

## Before moving on
<!-- bite: fd1608ba-54ba-48f4-a8b0-d16b818f9b3e -->

**Done when** a POSTed dish survives a restart, every dish dict carries `portions_left`, the hostile-name dish was stored inert with the table intact, the protected delete answers 409 in the shell trace, and the fake test still passes headless.

**Next:** [[backend/frameworks/django/02-the-core-backend/013-data-with-postgres-3|013 — Data with PostgreSQL 3: The Last Plate]]. Two customers, one portion: the race in read-check-write, the conditional update that lets exactly one win, and the transaction that keeps decrement and order together.

## Related
<!-- bite: 9d193809-9c83-42ff-a9fc-ef64b9bb1347 -->

- [[backend/frameworks/django/02-the-core-backend/011-data-with-postgres-1|Previous: Data with PostgreSQL 1]]
- [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2 in Flask]] — a sized psycopg pool where Django reuses per-thread connections
- [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2 in Spring Boot]] — Hikari's pool behind the templates
- [[databases/index|Databases]] — placeholders and what the ORM generates

## About this lesson
<!-- bite: 49b50be2-c667-493c-8121-62f6eb9e5223 -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so manager query behaviour (`filter().first()`, `create`, the `delete()` tuple, `ProtectedError`), per-thread connection reuse under `CONN_MAX_AGE`, and the settings-lines test header over HTTP are written-not-run and queued on LIVE 171. The repository, mapping and wiring logic printed here was compiled and exercised against hand-written fake ORM managers in scratch while writing (five-method round trip, protected-delete conflict kind, portions through add/change), and the connection and mapping claims are asserted by `scripts/diagrams/django_batch2.py`. The placeholder claim is stated from Django's documented parameter binding; generated SQL text itself is a live check.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/django/index|Django]], part 2 of 3 on PostgreSQL. Covers the pool decided aloud as per-thread connection reuse with `CONN_MAX_AGE`, `portions_left` arriving on every dish shape, the menu repository on Postgres behind the unchanged interface with one-function row mapping, placeholders as the injection defence, and the pin re-derived unchanged at 7. Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order.
