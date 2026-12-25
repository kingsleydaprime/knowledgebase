---
id: 7d607066-78d4-4f31-ba39-833bb3063c92
---

# Optional 014a: SQLAlchemy 1: The Menu Store

**A menu store on SQLAlchemy is the same `MenuRepository` protocol with mapped model classes describing the `dishes` table and Flask-SQLAlchemy's `db.session` writing the SQL.**

## Before you start
<!-- bite: d3fc9f74-33a8-47d6-9638-82fa501f134c -->

You should have the psycopg pool and `PgMenuRepository` from [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]], the spectrum from [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]], and your audit list from its practice.

After this lesson you will be able to:

1. Say why this pair leads with Flask-SQLAlchemy rather than bare SQLAlchemy Core — and what Core keeps that we'd give up.
2. Write hand-made models that mirror the migration files, and check them against a throwaway database.
3. Build the same `MenuRepository` protocol on `db.session`, with foreign-key errors bridged back to our domain conflict.

## What a menu store on SQLAlchemy is
<!-- bite: 44f795f5-3c14-42eb-a9c5-f840140b853d -->

You wrote the menu repository by hand in Data with PostgreSQL 2: explicit columns, `dict_row`, a hand-built patch `SET`, a caught foreign-key error. So what does the same store look like when SQLAlchemy writes the SQL — and which SQLAlchemy, Core or Flask-shaped, earns its place in a Flask app? A menu store on SQLAlchemy is the same storekeeper again with a different engine room; `db.session` is Flask-SQLAlchemy's app-context-scoped session. The service above it cannot tell the difference, which is the point Weeks 005–006 bought.

This is part 1 of 2 on the SQLAlchemy detour. Here: the database object, the dish model checked against the migrations, and the menu repository. Part 2 does orders, the last plate, and counted queries.

## Where we stopped
<!-- bite: 3f275787-99d6-4b52-9e5f-4e4efbde5e76 -->

[[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Lesson 012]]'s `PgMenuRepository` is honest, visible work: `SELECT_DISH` naming every column, `dict_row` mapping, `COLUMNS` allow-listing the patch `SET`, `conn.commit()` after writes, and a caught `ForeignKeyViolation` turned into our 409. Every line is yours. The question this detour asks is what you get to delete — and what quietly changes shape underneath.

## Choosing Flask-SQLAlchemy over bare Core, out loud
<!-- bite: 4d5dee1a-d8ef-480f-ba79-c76d44029fc8 -->

SQLAlchemy is two libraries in one install: **Core** (typed table and statement expressions over a connection you manage) and the **ORM** (mapped classes and sessions). Flask-SQLAlchemy is the ORM wearing Flask clothes. This pair leads with **Flask-SQLAlchemy**, for three Flask-shaped reasons:

1. **The session already fits the factory.** Our `create_app()` builds everything once; `db.init_app(app)` slots into that same shape, and the scoped `db.session` is born and dies with the app context Flask pushes per request. Bare Core would have us thread an `Engine` and `Connection`s through the composition root by hand — machinery this subject's readers must then also reason about in every repository signature.
2. **Teardown is handled.** Flask-SQLAlchemy registers app-context teardown that removes the scoped session (rolling back anything uncommitted). With bare Core + a hand-rolled sessionmaker, that lifecycle is ours to wire in `create_app()` and ours to forget.
3. **It is the idiom Flask codebases actually use**, which is worth something in a detour whose job is "what would production Flask do here."

What bare Core would keep, honestly: statements closer to the raw SQL of [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|lesson 012]] (`select(dishes)`, `update(dishes).values(...)`) with no unit-of-work surprises — no identity map, no expiry refreshes, no delete-nullification behaviour (014b meets that one). If this subject were teaching the library rather than the swap, Core-first would win. As a *detour behind protocols*, the model base is the part worth meeting. You met Core's `text()` escape hatch in part 2 either way.

## Terms used in this lesson
<!-- bite: 816b4852-0154-4451-acd5-52c7965ffc41 -->

1. **Mapped class**: This is also called a **model**. It is a Python class bound to one table: each mapped attribute is a column. `Dish.id` in a query is not a string — it *is* the column, which is what lets typos become editor errors.
2. **Session**: This is SQLAlchemy's unit of work. It tracks loaded objects, flushes changes on `commit()`, and owns the transaction. `db.session` here is Flask-SQLAlchemy's scoped proxy — one real session per app context.
3. **Flush**: This is sending pending changes to the database inside the current transaction, without committing. `commit()` flushes, then commits.
4. **Inspector**: This is SQLAlchemy's read-only view of a live database's schema: table names, column names and types. It is how we check our hand-written models against reality.

## Step 1: install, and the database object
<!-- bite: 848aeb28-6022-47d5-b979-a7549ef27b7e -->

```bash
uv add flask-sqlalchemy
```

One new file keeps the extension object importable without cycles — `app/db/database.py`:

```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def init_database(app, database_url: str):
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    return db
```

No engine is created at import; `init_app` binds the extension to this app, and the engine (with its own pool — the budget note from 014) appears when the first query runs in a context. In the detour wiring, `create_app()` calls `init_database(app, os.environ["DATABASE_URL"])` before registering blueprints, exactly where `register_error_handlers(app)` sits — the extension joins by the same pattern as everything else the factory builds.

## Step 2: hand-written models, checked against the migrations
<!-- bite: bd18db65-f138-447f-92ea-0618863c1966 -->

`app/menu/models.py`:

```python
from sqlalchemy import Boolean, DateTime, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import db


class Dish(db.Model):
    __tablename__ = "dishes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price_naira: Mapped[int] = mapped_column(Integer)
    available: Mapped[bool] = mapped_column(Boolean, default=True)
    portions_left: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=db.text("now()"))
```

Read it against `migrations/001_create_dishes.sql` line by line: same table, same columns, same names — including `created_at`, which the repository will *select past* when mapping to dicts, exactly as `SELECT_DISH` did. (`Text`, not `String(80)`: the migration's column is unbounded `text` with a `CHECK` on length, and the model should mirror the schema that exists, not invent a second opinion.)

Now the check, because Python has no compiler for SQL — in this detour, *you* are the compiler's substitute. Models and migrations can drift silently (rename a column in one and nothing complains until runtime), so prove they agree, on a throwaway database:

```bash
docker exec mama-put-db psql -U postgres -c "CREATE DATABASE mama_put_modelcheck"
```

```python
# scratch_models_check.py (throwaway; delete after)
import os

from flask import Flask
from sqlalchemy import inspect

from app.db.database import db, init_database
from app.menu.models import Dish

app = Flask(__name__)
init_database(app, os.environ["DATABASE_URL"].replace("mama_put", "mama_put_modelcheck"))
with app.app_context():
    db.create_all()                      # ONLY ever against the throwaway database
    inspector = inspect(db.engine)
    print([c["name"] for c in inspector.get_columns("dishes")])
    # ['id', 'name', 'price_naira', 'available', 'portions_left', 'created_at']
```

The printed list must match the migrated database's columns, in order. Drop the throwaway database when done (`DROP DATABASE mama_put_modelcheck`). This two-minute ritual is the detour's answer to "hand-written SQL has no checker": the ORM checks queries against *models*, so the models themselves get checked against *migrations*, mechanically.

![Checking hand-written models against the migration files: create_all builds the model schema on a throwaway database, and the inspector compares its columns with the migrated database — equal lists mean the models are honest](../../../images/fl-model-check.svg)

**Migration ownership, stated as the rule:** the lesson-011 runner still owns this schema. `db.create_all()` appears in this subject only against throwaway databases, never at app startup. Alembic exists and is fine software; adopting it here would split the schema's story across two histories for no gain inside a detour.

## Step 3: the menu repository on db.session
<!-- bite: d084c611-c951-4910-93e8-fbf3c7c648f7 -->

`app/menu/sqla_repository.py`:

```python
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError

from app.db.database import db
from app.menu.models import Dish
from app.shared.errors import conflict


def to_dish(dish: Dish) -> dict:
    return {
        "id": dish.id,
        "name": dish.name,
        "price_naira": dish.price_naira,
        "available": dish.available,
        "portions_left": dish.portions_left,
    }


class SqlaMenuRepository:
    """The MenuRepository protocol, on Flask-SQLAlchemy."""

    def list(self):
        dishes = db.session.scalars(db.select(Dish).order_by(Dish.id)).all()
        return [to_dish(dish) for dish in dishes]

    def find_by_id(self, dish_id):
        dish = db.session.get(Dish, dish_id)
        return to_dish(dish) if dish is not None else None

    def create(self, name, price_naira, portions_left):
        dish = Dish(name=name, price_naira=price_naira, portions_left=portions_left)
        db.session.add(dish)
        db.session.commit()
        return to_dish(dish)

    def update(self, dish_id, changes):
        dish = db.session.get(Dish, dish_id)
        if dish is None:
            return None
        for field, value in changes.items():
            setattr(dish, field, value)
        db.session.commit()
        return to_dish(dish)

    def remove(self, dish_id):
        try:
            result = db.session.execute(
                delete(Dish).where(Dish.id == dish_id)
            )
            db.session.commit()
            return result.rowcount == 1
        except IntegrityError as err:
            db.session.rollback()
            if getattr(err.orig, "sqlstate", None) == "23503":
                raise conflict(
                    "dish-has-orders",
                    "This dish has orders, so it can't be deleted. Mark it unavailable instead.",
                ) from None
            raise


def create_sqla_menu_repository() -> SqlaMenuRepository:
    return SqlaMenuRepository()
```

Go through what changed, slowly:

1. **No pool argument.** The repository reaches the scoped `db.session` directly — which is why every call must run inside an app context. In requests Flask pushes one for you; in scripts and tests, `with app.app_context():` (the context-locals rule from Your First Flask Server, now with an ORM attached).
2. **`to_dish` is still yours.** The model instance never leaves the repository; the dict the service expects is built here, field by field, `created_at` excluded — same boundary as `dict_row` gave us in 012, now explicit.
3. **`update` deletes the hand-built `SET`.** Setting attributes on the tracked object and committing is the unit of work doing what `COLUMNS` + f-string did. The changes dict still arrives pre-validated by the door model — the ORM does not change who guards the door.
4. **`remove` is a statement, not an object delete — on purpose.** `db.session.delete(dish)` would make the unit of work *nullify* the children's foreign keys first (and trip the `NOT NULL` as a confusing 23502). Executing a `delete(Dish)` statement goes straight to Postgres, which refuses with the real foreign-key error, 23503 — the same fact the psycopg repository caught, now bridged from SQLAlchemy's `IntegrityError.orig`. One bridge, written once, in the repository.
5. **The rollback is not optional.** After a failed commit the session is in a failed state; the next statement would raise `PendingRollbackError`. Catch, roll back, *then* translate.

## Wiring it in (detour branch only)
<!-- bite: 7b3b01e9-dd28-4755-bd11-7a67ae46d491 -->

In the detour's `build_services()` variant, the menu line swaps and `create_app()` initialises the extension:

```python
    init_database(app, os.environ["DATABASE_URL"])   # in create_app, before blueprints
    ...
    menu_repository = create_sqla_menu_repository()  # was create_pg_menu_repository(pool)
```

Nothing else moves: the same protocol, the same service, the same tests. (The psycopg pool from 012 is simply not built on this branch — one pool per wiring, as 014's budget note demands. Running *both* repositories against one database in one process, for comparison, means two pools; do it in scratch scripts, not in the shipped wiring.)

## The Python in this lesson
<!-- bite: 7cdd3017-e696-4b21-8d32-69760df5dfa4 -->

1. **`db.Model` and `Mapped[int]`**: The declarative base Flask-SQLAlchemy provides, and the typing spelling for "this attribute is an int column." `mapped_column(primary_key=True)` is what makes `id` the key SQLAlchemy tracks objects by (the identity map from 014).
2. **`db.session.scalars(db.select(Dish)...)`**: Build a `SELECT`, execute it in the scoped session, get model objects back. `db.select` is SQLAlchemy Core's select, re-exported — the ORM and Core share the statement language, which is why the escape hatch in 014b feels familiar.
3. **`db.session.get(Dish, dish_id)`**: Primary-key lookup. It checks the identity map first (a second `get` in one context costs no query), then the database. Returns `None` if absent — the same contract as psycopg's `fetchone()`.
4. **`setattr(dish, field, value)` in a loop**: The unit-of-work patch. Each set marks the object dirty; `commit()` flushes all of them as one `UPDATE`. Compare 012's string-built `SET`: same statement at the wire, none of the string surgery.
5. **`err.orig.sqlstate`**: SQLAlchemy wraps the driver error; `.orig` is psycopg's exception underneath, which carries the SQLSTATE. Branching on the *class* we can name (`IntegrityError`) and the *code* we saved (`23503`) is the bridge pattern both detour pairs use.
6. **`inspect(db.engine).get_columns("dishes")`**: Reads the live schema through SQLAlchemy's reflection. Used only for the throwaway check — production code never introspects its own schema at startup.

## Your project so far
<!-- bite: c78bbe97-72e2-4441-9cd3-83d1ed616dfd -->

```text
mama-put/
├── app/
│   ├── db/
│   │   ├── database.py          ← NEW: db = SQLAlchemy() + init_database(app, url)
│   │   ├── pool.py              ← the psycopg pool (main track, unused on this branch)
│   │   └── __init__.py
│   ├── menu/
│   │   ├── models.py            ← NEW: Dish mapped class, mirroring 001 (checked on a throwaway DB)
│   │   ├── sqla_repository.py   ← NEW: SqlaMenuRepository behind MenuRepository
│   │   ├── repository.py · pg_repository.py · schemas.py · service.py · routes.py
│   └── main.py                  ← detour branch: init_database(app, ...) in create_app
└── migrations/ · scripts/       ← unchanged: the runner still owns the schema
```

## Common mistakes
<!-- bite: d38c01ba-44b3-4724-aa0f-e0fec7a7e556 -->

1. **Calling `db.create_all()` at startup.** Against a migrated production database it is at best a no-op and at worst a second, silent schema opinion. Throwaway databases only — the lesson-011 runner owns the real schema.
2. **Letting model instances escape the repository.** A service holding a `Dish` object holds a session hostage. Map to dicts at the boundary (`to_dish`), every time.
3. **Forgetting the rollback after a failed commit.** The scoped session stays poisoned for the rest of the request. Catch, `db.session.rollback()`, then translate.
4. **Using `db.session.delete(obj)` for the FK case.** The unit of work nullifies children first and you get the wrong error (23502) with the wrong advice. A `delete()` statement gets Postgres's true refusal (23503).
5. **Running repository code outside an app context.** In scripts and tests: `with app.app_context():`. The `RuntimeError` is Flask's context rule, not a bug.

## Check your understanding
<!-- bite: 654cadcb-0d4a-4bc8-9b44-7c748aea01f4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2ee1d6aa" -->
   Why does this detour lead with Flask-SQLAlchemy rather than bare SQLAlchemy Core?

   - [x] `db.session` is scoped to the app context Flask already pushes per request, and `db.init_app(app)` fits the `create_app()` factory — lifecycle and teardown come with the extension; Core would make us thread engines and connections by hand
   - [ ] Core cannot run inside Flask
   - [ ] Flask-SQLAlchemy generates faster SQL than Core
   - [ ] Core has no parameterised queries

   <details><summary>Answer</summary>

   The choice is about fit, not capability. Bare Core keeps statements closer to [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s raw SQL and has no unit-of-work surprises — a real virtue, named in the lesson. But the scoped session plus factory integration is the Flask-shaped machinery, and this detour's job is the swap behind protocols, not the library tour.

   </details>

2. <!-- q: open id="5c590b30" -->
   A renamed column (`price` → `price_naira`) is made in `migrations/` but not in `models.py`. Nothing fails at import. When does it fail, and how does this lesson's ritual catch it in seconds?

   <details><summary>Answer</summary>

   At the first query touching that column — a runtime database error, exactly like hand-written SQL. The throwaway-database check runs `db.create_all()` from the models on an empty database and compares inspector columns with the migrated database; the mismatch is a printed list difference, found before any query runs.

   </details>

3. <!-- q: mcq id="2b075cc0" -->
   `SqlaMenuRepository.remove` executes a `delete(Dish)` *statement* instead of `db.session.delete(dish)`. Why?

   - [x] The unit-of-work delete nullifies the children's foreign keys first (tripping NOT NULL, 23502); the statement goes straight to Postgres and gets the true foreign-key refusal, 23503, which we bridge to the 409
   - [ ] `db.session.delete` doesn't exist
   - [ ] Statements are always faster than object deletes
   - [ ] Flask-SQLAlchemy forbids object deletes

   <details><summary>Answer</summary>

   Same guarantee, honest error. The ORM object delete has opinions about dependent rows; the statement delete asks Postgres directly, and Postgres answers with the constraint that actually applies.

   </details>

4. <!-- q: gap id="2c285414" answers="identity" -->
   In one session, `db.session.get(Dish, 7)` twice costs one query total, because the second load finds the object in the session's ___ map.

   <details><summary>Answer</summary>

   The identity map: one in-memory object per primary key per session. It is also why the counted demo in 014b uses 50 different dishes — repeat one dish and the map makes lazy loading look free.

   </details>

5. <!-- q: open id="35a8d590" -->
   After `db.session.commit()` raises an `IntegrityError`, the next line touches `db.session` again and raises `PendingRollbackError`. What went wrong, and what is the repository's one-job fix?

   <details><summary>Answer</summary>

   A failed commit leaves the session's transaction broken; it must be rolled back before reuse. The repository pattern in this lesson: catch, `db.session.rollback()`, then translate to the domain error (`conflict("dish-has-orders")`) — rollback first, always, or every later fault in the request is really this one wearing a mask.

   </details>

6. <!-- q: exact id="7d10e183" answer="2" -->
   The throwaway check prints the migrated `dishes` columns. How many columns must the list have for the models to be honest?

   <details><summary>Answer</summary>

   Six: `id`, `name`, `price_naira`, `available`, `portions_left`, `created_at` — the model mirrors all of 001, including `created_at`, even though `to_dish` deliberately does not expose it.

   </details>

## Practice
<!-- bite: 28866e54-404b-4660-b113-a3c6949ccf16 -->

1. Rename `price_naira` to `price` in the model only, run the throwaway check, and watch the column lists disagree. Rename it back.
2. In a scratch script inside `app.app_context()`, use `SqlaMenuRepository` to create, list, update and remove a dish, printing each dict.
3. Delete a dish that has an order through the repository and print the `AppError` code you get.

**Done when** the check catches the rename, the CRUD round-trip prints plain dicts (no model objects), and the delete answers `dish-has-orders`.

## Before moving on
<!-- bite: 23aedb77-0242-4ef2-b234-0986218c7980 -->

The menu store is now ORM-backed behind the same protocol, models checked against migrations, errors bridged to domain kinds — and the service above noticed nothing.

Orders are harder. The naive ORM version of the last plate loses its guarantee, relations tempt you into 51 queries, and the fix is the escape hatch. That's part 2.

**Next:** [[backend/frameworks/flask/02-the-core-backend/014b-sqlalchemy-2-orders-relations-and-raw-sql|Optional 014b: SQLAlchemy 2]]. **Next (main track, anytime):** [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 27b03925-a5ad-47f9-b417-a4b5f7cba286 -->

- [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|Previous: Do You Need an ORM?]]
- [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — the hand-written repository this one replaces behind the protocol
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — the counting habit part 2 uses

## About this lesson
<!-- bite: 9d59633e-a6c8-4798-9810-cb07ce0eac7d -->

- **Not run yet:** written from the SQLAlchemy detour pattern in [[backend/frameworks/fastapi/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|the FastAPI subject]] in Flask-SQLAlchemy idiom, and verified in scratch while writing against Flask-SQLAlchemy 3.1.1 / SQLAlchemy 2.1.10 on a scratch Postgres: model columns inspector-compared with the migrated schema, statement-delete FK refusal at SQLSTATE 23503 (and the 23502 nullification trap of object delete), and session rollback bridging. The `uv add flask-sqlalchemy` command and the throwaway-database ritual are on this batch's live-check list; scratch verification ran on `postgres:16-alpine`, lessons pin `postgres:17`.
- **Level:** Intermediate, optional. Optional lesson 014a in [[backend/frameworks/flask/index|Flask]], taken after [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]; the main track continues at 015 with psycopg. Migration ownership stays with [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner.
