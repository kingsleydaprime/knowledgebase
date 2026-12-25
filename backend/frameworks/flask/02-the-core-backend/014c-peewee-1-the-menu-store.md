---
id: 1861ca4d-3b3a-4c70-9255-5a01523b2c33
---

# Optional 014c: Peewee 1: The Menu Store

**A menu store on Peewee is the same `MenuRepository` protocol built on a `Dish` model whose classmethods query and whose instances save themselves, over connections Peewee keeps per-thread.**

## Before you start
<!-- bite: f315a88f-d4f0-47a3-b582-820cbc26fcb5 -->

You should have the spectrum from [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] and either detour pair's end state in mind: `MenuRepository` and `OrdersRepository` protocols, dicts at the boundary, migrations owned by [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner.

After this lesson you will be able to:

1. Say why Peewee is this subject's second pair — and why Tortoise, the FastAPI subject's second pair, is the wrong shape here.
2. Bind Peewee's database proxy inside `create_app()` and close its connections with the app context.
3. Build the same `MenuRepository` on ActiveRecord models, with foreign-key errors bridged to our domain conflict.

## What a menu store on Peewee is
<!-- bite: 3ac049b2-56c6-48ee-9096-ecf6fec136e6 -->

SQLAlchemy brought a session, a unit of work and an identity map. Peewee brings none of that: model classes that save themselves, over thread-local connections — the oldest sync shape in Python web work, and still the one Flask microservices reach for. Same protocols, opposite machinery. It is the same storekeeper a third time, with the lightest machinery yet. No session to scope, no identity map, no unit of work — and, in exchange, no automatic tracking either: a Peewee model instance is a snapshot you carry, and `save()` writes its current fields back.

This is part 1 of 2 on the Peewee detour. Here: the proxy, the dish model, the menu repository. Part 2 does orders, the restored guarantee inside `db.atomic()`, and counted queries.

## Where we stopped
<!-- bite: 2ef8d87b-b314-4a7e-92af-19a5d953644d -->

The SQLAlchemy pair left `SqlaMenuRepository` serving dishes through an app-context-scoped session, models checked against migrations. It works, and its session is also a new lifecycle to reason about in every script and test. Peewee asks: what if the model *is* the storage handle — `Dish.get_by_id(7)`, `dish.save()` — and Flask's only job is handing it connections?

## Choosing Peewee as the second pair, out loud
<!-- bite: 233ac667-effb-4e32-a053-9c80805bd701 -->

The obvious second candidate is **Tortoise ORM**, because the FastAPI subject built it — and it is the wrong shape here, for a reason worth saying once clearly: Tortoise is async-only. Every query is a coroutine. In threaded Flask that means running an event loop to await each one — `asyncio.run()` dies inside a running loop, loops per thread multiply failure modes, and the "sync repository" becomes coroutine plumbing wearing a costume. The FastAPI subject chose it *because* its world is async; choosing it here would teach adapter glue, not data access.

**Peewee** is sync-native — written years before async Python, over blocking drivers, with thread-local connections as its first design idea. It is lightweight (one import, no extension ceremony), Flask-typical (it is the ORM small Flask services actually carry), and philosophically opposite to SQLAlchemy: ActiveRecord models that save themselves, queries built by chaining classmethods, transactions as context managers. That opposition is the teaching value: same protocols, same dicts at the boundary, same migration owner — different machinery underneath, so the *protocol* is what's being learned.

The honest price list comes in part 2 (lazy queries, per-instance caching only, raw SQL through `execute_sql`) and in this lesson's model check: Peewee models are hand-written mirrors too, with nothing checking them against the migrations except you.

## Terms used in this lesson
<!-- bite: 28deb53c-bed3-4f37-bffe-3b6e5e882630 -->

1. **ActiveRecord**: This is the pattern where a model class carries its own persistence: `Dish.create(...)`, `dish.save()`, `Dish.get_by_id(7)`. The object and its row are the same handle. (SQLAlchemy's session instead tracks separate objects *about* rows.)
2. **Database proxy**: This is Peewee's unbound placeholder for "the database, decided later." Models point at the proxy at import time; `create_app()` binds real connection settings once at startup. It is how models defined at module level stay importable before any app exists.
3. **Query**: This is also called a **Select**. A chained builder (`Dish.select().where(...).order_by(...)`) that runs *lazily* — building it sends nothing; iterating it executes exactly one statement.
4. **Thread-local connection**: This is one connection per thread, kept open and reused. Flask's worker threads each get their own; the pool question becomes "how many threads, each with one connection" instead of a pool object — with the same arithmetic at the end (workers × threads ≤ Postgres's budget).

## Step 1: install, the proxy, and binding in the factory
<!-- bite: 882cf76d-75a0-4fcc-8b7f-a0beb6ee0c2a -->

```bash
uv add peewee
```

`app/db/peewee_database.py`:

```python
import os

from peewee import DatabaseProxy, PostgresqlDatabase
from psycopg.conninfo import conninfo_to_dict

db = DatabaseProxy()


def init_peewee(app, database_url: str):
    params = conninfo_to_dict(database_url)
    params["database"] = params.pop("dbname")  # peewee calls it database, psycopg calls it dbname
    database = PostgresqlDatabase(**params)
    db.initialize(database)

    @app.teardown_appcontext
    def close_peewee_connection(exc):
        if not db.is_closed():
            db.close()

    return database
```

Slow down — three choices are packed in there. First, **the proxy**: models import `db` and declare `Meta.database = db` before any connection exists; `initialize` later points the proxy at a real `PostgresqlDatabase`, and every model bound to the proxy follows. Second, **settings from the same `DATABASE_URL`** the migrations use, parsed by psycopg's own conninfo helper into the kwargs Peewee wants (`database`, `host`, `port`, `user`, `password` — note the rename: psycopg's dict says `dbname`, Peewee's constructor says `database`). One settings story for the whole project. (Passing the URL string straight to Peewee does *not* work the way you'd hope; it is treated as a unix-socket path. Verified the hard way while writing.) Third, **teardown closes the thread's connection** when the app context pops: thread-local connections are returned by closing them at context end, the Peewee analogue of Flask-SQLAlchemy's session removal.

![Peewee in a Flask factory: a DatabaseProxy created unbound, Dish and Order models pointing at it, create_app binding real Postgres settings once at startup, and Dish.select() staying lazy until iterated](../../../images/fl-peewee-bind.svg)

In the detour wiring, `create_app()` calls `init_peewee(app, os.environ["DATABASE_URL"])` beside where `register_error_handlers(app)` sits; the bound proxy then serves every thread's queries in that process.

## Step 2: the dish model, checked like the others
<!-- bite: dad98a7b-1495-46c2-88e1-d7be6dcf154b -->

`app/menu/peewee_models.py`:

```python
from peewee import BooleanField, DateTimeField, IntegerField, Model, TextField

from app.db.peewee_database import db


class Dish(Model):
    name = TextField()
    price_naira = IntegerField()
    available = BooleanField(default=True)
    portions_left = IntegerField(default=0)
    created_at = DateTimeField()

    class Meta:
        database = db
        table_name = "dishes"
```

Same honesty ritual as 014a, Peewee edition: point the bound database at a throwaway database, create the tables from the models *there only*, and compare `information_schema.columns` (or Peewee's own `db.get_columns("dishes")`) with the migrated database's list. Six columns, same names, or the mirror is lying. And the rule from 014 restated for this pair: **the lesson-011 runner still owns the schema**; Peewee's `create_tables` never runs against the real database in this subject.

## Step 3: the menu repository, ActiveRecord style
<!-- bite: de9a276f-852b-424e-a21c-caa0a90167d3 -->

`app/menu/peewee_repository.py`:

```python
from peewee import IntegrityError

from app.menu.peewee_models import Dish
from app.shared.errors import conflict


def to_dish(dish: Dish) -> dict:
    return {
        "id": dish.id,
        "name": dish.name,
        "price_naira": dish.price_naira,
        "available": dish.available,
        "portions_left": dish.portions_left,
    }


class PeeweeMenuRepository:
    """The MenuRepository protocol, on Peewee."""

    def list(self):
        return [to_dish(dish) for dish in Dish.select().order_by(Dish.id)]

    def find_by_id(self, dish_id):
        dish = Dish.get_or_none(Dish.id == dish_id)
        return to_dish(dish) if dish is not None else None

    def create(self, name, price_naira, portions_left):
        dish = Dish.create(
            name=name, price_naira=price_naira, portions_left=portions_left
        )
        return to_dish(dish)

    def update(self, dish_id, changes):
        dish = Dish.get_or_none(Dish.id == dish_id)
        if dish is None:
            return None
        for field, value in changes.items():
            setattr(dish, field, value)
        dish.save()
        return to_dish(dish)

    def remove(self, dish_id):
        try:
            deleted = Dish.delete().where(Dish.id == dish_id).execute()
            return deleted == 1
        except IntegrityError:
            raise conflict(
                "dish-has-orders",
                "This dish has orders, so it can't be deleted. Mark it unavailable instead.",
            ) from None


def create_peewee_menu_repository() -> PeeweeMenuRepository:
    return PeeweeMenuRepository()
```

What to notice, against the two previous pairs:

1. **Queries are lazy values.** `Dish.select().order_by(Dish.id)` builds SQL and sends nothing; the list comprehension iterates it and *that* is the one statement. Building a query and printing it is a classic Peewee surprise — nothing ran yet.
2. **`save()` writes the whole instance's fields.** Where SQLAlchemy's unit of work emitted updates for changed attributes only, Peewee's `save()` on a loaded instance writes its current column values. `update()` here loads, sets the patch fields, saves: correct, and slightly more chatty — counted behaviour, not a bug.
3. **No session, no app-context requirement for the object itself** — the connection is thread-local, bound once. Scripts still need the binding (and a close), but there is no `RuntimeError: Working outside of application context` waiting for a bare `Dish.get_by_id` the way `db.session` has one. The Flask tie-in here is connection *closing* (teardown), not context *creation*.
4. **The FK bridge looks the same from outside.** `Dish.delete()...execute()` raises Peewee's `IntegrityError` wrapping psycopg's refusal; the repository rolls nothing back explicitly (Peewee's autocommit-per-statement outside `atomic()` leaves no poisoned session) and raises the same domain `conflict("dish-has-orders", ...)`. Same 409, third machinery.

## The Python in this lesson
<!-- bite: b906d538-5341-4b38-bb3f-f4d2e4e21745 -->

1. **`db = DatabaseProxy()`**: An unbound stand-in with the database's interface. Models can reference it at import; `initialize(database)` later attaches the real `PostgresqlDatabase`, and every model query goes through the proxy to it.
2. **`conninfo_to_dict(url)`**: psycopg's parser turning a `DATABASE_URL` string into the `dbname/host/port/user/password` mapping Peewee's constructor wants. One settings format (`DATABASE_URL`) for migrations, psycopg pool, SQLAlchemy and Peewee alike.
3. **`Dish.get_or_none(Dish.id == dish_id)`**: A filtered fetch returning `None` instead of raising `DoesNotExist` — the ActiveRecord spelling of `fetchone()`-or-`None`.
4. **`setattr(dish, field, value)` + `dish.save()`**: The patch shape. Peewee also offers `Dish.update(**changes).where(...)` as a single statement (used where? — in part 2's spirit: when you *know* the row exists and want one round trip). The load-modify-save form here mirrors the protocol's `update` contract (return the dish or `None`) readably.
5. **`@app.teardown_appcontext`**: Flask runs this when the app context pops — per request in a server. Closing the thread-local connection there is what stops connections accumulating across requests.

## Your project so far
<!-- bite: 4cb8a4bc-67a6-45c8-98ae-a9e22654c522 -->

```text
mama-put/
└── app/
    ├── db/
    │   ├── peewee_database.py     ← NEW: db proxy + init_peewee(app, url) with teardown close
    │   ├── database.py            ← SQLAlchemy's db (014a branch)
    │   └── pool.py                ← psycopg pool (main track)
    ├── menu/
    │   ├── peewee_models.py       ← NEW: Dish ActiveRecord model, mirror of 001
    │   ├── peewee_repository.py   ← NEW: PeeweeMenuRepository behind MenuRepository
    │   ├── models.py · sqla_repository.py · repository.py · pg_repository.py
    │   └── schemas.py · service.py · routes.py
    └── main.py                    ← Peewee branch: init_peewee(app, ...) in create_app
    migrations/ · scripts/          ← unchanged: the runner still owns the schema
```

## Common mistakes
<!-- bite: 1be0371c-9f7c-472a-8d6d-f92fe9b00112 -->

1. **Passing the URL string to `PostgresqlDatabase`.** It is treated as a socket path and the connection fails confusingly. Parse with `conninfo_to_dict` (or pass host/port/db/user kwargs).
2. **Building a query and expecting it to have run.** Peewee queries execute on iteration. Print a query, get its SQL text, not its rows.
3. **Forgetting to close thread-local connections.** Without the teardown close (or `db.close()` in scripts), connections linger per thread. Bind once, close at context end.
4. **Leaking model instances past the repository.** A service holding a `Dish` holds a snapshot with a `save()` button. Map with `to_dish` and hand over dicts.
5. **Running `create_tables` against the real database.** Throwaway check databases only — [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner owns the schema in this pair too.

## Check your understanding
<!-- bite: ab380b07-94af-4cb2-8197-fdb0ce6c3780 -->

Try each one before you open the answer.

1. <!-- q: mcq id="15d8f687" -->
   Why is Peewee this subject's second detour pair, instead of Tortoise (the FastAPI subject's second)?

   - [x] Tortoise is async-only: in threaded Flask every query would need an event loop to await it, which is adapter glue with failure modes; Peewee is sync-native over blocking drivers, matching how Flask workers already run
   - [ ] Tortoise doesn't support Postgres
   - [ ] Peewee is faster than every other ORM
   - [ ] Flask cannot import Tortoise

   <details><summary>Answer</summary>

   The choice is about shape, not quality. Peewee was built for sync, threaded Python — the exact concurrency model this subject runs — and its ActiveRecord style is the philosophical opposite of SQLAlchemy's session, which is what a second pair is for.

   </details>

2. <!-- q: open id="a88686e0" -->
   `query = Dish.select().order_by(Dish.id)` runs, and no SQL appears in the log. Is Peewee broken?

   <details><summary>Answer</summary>

   No — Peewee queries are lazy. Building the query sends nothing; iterating it (a loop, `list(...)`, `.execute()`) runs exactly one statement. The same laziness is why counting in 014d counts executions, not constructions.

   </details>

3. <!-- q: mcq id="a5db95c2" -->
   What does `db.initialize(database)` on the `DatabaseProxy` accomplish, and why not create the real database at import time?

   - [x] It attaches the real connection settings once, at app startup, so models defined at import can reference the proxy before any app exists — and tests/scripts can initialise it differently
   - [ ] It creates the tables
   - [ ] It opens ten pooled connections
   - [ ] It registers the models with Flask's routing

   <details><summary>Answer</summary>

   Import-time safety plus startup initialisation: `app/menu/peewee_models.py` is importable with no database present, and `create_app()` decides the real settings (from `DATABASE_URL`) in one place.

   </details>

4. <!-- q: gap id="ebfba0d8" answers="close" -->
   Peewee connections are thread-local. In the Flask wiring, they are returned by calling `db.___()` from an app-context teardown handler.

   <details><summary>Answer</summary>

   `close()`. The teardown runs when the app context pops (per request), so no thread accumulates stale open connections.

   </details>

5. <!-- q: open id="a46f540f" -->
   `PeeweeMenuRepository.remove` catches `IntegrityError` and raises our `conflict(...)`. What must *not* happen after that catch, compared to the SQLAlchemy repository?

   <details><summary>Answer</summary>

   No session rollback is needed: outside `atomic()` Peewee runs statements in autocommit, so a refused `DELETE` leaves no poisoned transaction behind. (Contrast 014a, where the failed commit leaves the scoped session unusable until `db.session.rollback()`.) The domain bridge — same code, same 409 — is what stays constant.

   </details>

6. <!-- q: exact id="b299ba47" answer="1" -->
   Iterating `Dish.select().order_by(Dish.id)` once sends how many SQL statements?

   <details><summary>Answer</summary>

   One. The whole filtered, ordered select is a single statement; laziness delays it to iteration time, it does not split it.

   </details>

## Practice
<!-- bite: 4e02c28c-f21d-42ef-9714-6496954ba337 -->

1. Run the throwaway check for the Peewee model: initialise the proxy against a scratch database, `Dish.create_table()` *there only*, and compare `db.get_columns("dishes")` with the migrated database.
2. In a scratch script, initialise the proxy, create a dish through `PeeweeMenuRepository`, list it, update its price, and print the dicts.
3. Delete a dish that has orders through the repository and print the `AppError` code.

**Done when** the column lists match, the CRUD round-trip prints dicts, and the delete answers `dish-has-orders`.

## Before moving on
<!-- bite: 17a54edf-bae8-4126-9983-2304f78e0f05 -->

The menu store now runs on Peewee behind the same protocol — proxy-bound, teardown-closed, errors bridged — and the service noticed nothing a third time.

Orders bring the guarantee and the counting, Peewee style: `atomic()` instead of a session transaction, `execute_sql` instead of `text()`, `prefetch` instead of `selectinload`.

**Next:** [[backend/frameworks/flask/02-the-core-backend/014d-peewee-2-orders-relations-and-raw-sql|Optional 014d: Peewee 2]]. **Next (main track, anytime):** [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: f6966cd6-1047-4b39-9516-72e30a7a8b12 -->

- [[backend/frameworks/flask/02-the-core-backend/014b-sqlalchemy-2-orders-relations-and-raw-sql|Optional 014b]] — the session-shaped pair this one contrasts with
- [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] — the spectrum and the migration-ownership rule
- [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — the hand-written repository underneath all three pairs

## About this lesson
<!-- bite: 7f6386a6-64e6-4187-bab6-d975208635a6 -->

- **Not run yet:** written from the second-pair detour pattern in [[backend/frameworks/fastapi/02-the-core-backend/014c-tortoise-1-the-menu-store|the FastAPI subject]] in Peewee idiom, and verified in scratch while writing against Peewee 4.5.3 on a scratch Postgres: proxy initialisation via `conninfo_to_dict` kwargs with the `dbname`→`database` rename (the URL-string form fails as a socket path — taught in the lesson), lazy iteration executing one statement, CRUD round-trips, and the FK `IntegrityError` bridge. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Intermediate, optional. Optional lesson 014c in [[backend/frameworks/flask/index|Flask]], taken after [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] (014a–014b may be skipped; the pairs are independent); the main track continues at 015 with psycopg. Migration ownership stays with [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner.
