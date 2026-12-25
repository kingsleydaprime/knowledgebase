---
id: 7a439dd0-c35a-44e1-b4b4-40e88112132b
---

# Optional 014c: Tortoise 1 — The Menu Store

**The Tortoise menu store is a `TortoiseMenuRepository` whose methods call model querysets (`Dish.all()`, `Dish.get_or_none(...)`, `Dish.create(...)`) instead of SQL strings or Core expressions.**

## Before you start
<!-- bite: 98b48a60-a682-4cfd-8c8f-8933d64f614f -->

You should have the SQLAlchemy detour's result or the asyncpg main track from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — either way you need the lesson-011 tables, the `MenuRepository` protocol, and `to_dish`'s boundary habit. [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|Lesson 014]]'s spectrum lesson is the reference for where Tortoise sits.

This lesson is **optional** (014c of 5). The main track continues at Transactions and Isolation 1 with asyncpg; this detour is independent of 014a–014b — take it instead of them, or after them, in your own project copy.

After this lesson you will be able to:

1. Describe your existing tables as hand-written Tortoise models, checked against the migration files.
2. Initialise Tortoise (`Tortoise.init`) in the lifespan and close it on shutdown — and say what `generate_schemas` would do that this detour refuses.
3. Implement the `MenuRepository` protocol on Tortoise querysets, bridging its wrapped integrity errors back to our 409.
4. Swap the menu repository in one construction line and count the queries it sends.

## What the Tortoise menu store is
<!-- bite: 93cdfc4d-6bca-4cad-910d-1d316d4bb087 -->

Second pair of the detour, opposite philosophy: no session, no Core expressions — models that save themselves, querysets you await, on the same asyncpg underneath. Same protocol, same boundary discipline. It maps model instances to `Dish` at the boundary. Tortoise is an **ActiveRecord** ORM: the model instance knows how to save itself (`await dish.save()`), there is no session and no unit of work, and every queryset is a lazy awaitable that executes when awaited. Underneath, it runs on asyncpg — the same driver as the main track, through its own connection handling.

## Where we stopped
<!-- bite: b1f6f216-b683-46a2-8dc4-f97959d6b2ea -->

Wherever the SQLAlchemy detour left your project copy — or the clean asyncpg app from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]]. The swap is the same shape either way: lifespan builds the data layer, `build_services` hands repositories to services, and only the menu construction line changes in this lesson. If your copy still has the SQLAlchemy engine wired, unwire it first (its `dispose` already runs at shutdown); nothing in this lesson needs both ORMs alive at once.

## Terms used in this lesson
<!-- bite: 2e629682-f0f8-45d3-8961-4411849334c2 -->

1. **Model**: This is Tortoise's description of one table: a class with typed fields (`fields.CharField(...)` and friends) and a `Meta.table` name. A model *instance* is one row, with methods like `save()` — the ActiveRecord shape.
2. **Queryset**: This is also called a **QuerySet**. It is a lazy description of a query (`Dish.filter(available=True).order_by("id")`) that sends nothing until you await it or iterate it. Awaiting the same queryset twice runs it twice.
3. **Tortoise.init**: This is the startup call that registers models and connections: `await Tortoise.init(db_url=..., modules={"app": [...]})`. Starting the app without it makes every queryset fail; the lifespan owns it.
4. **Generate schemas**: This is also called **schema generation**. `Tortoise.generate_schemas()` creates tables from models. This detour never calls it in app code — the lesson-011 runner owns the schema, as in both detours' rule.

## Step 1: install Tortoise
<!-- bite: dcc61963-9539-40ef-965c-aa9548dba80a -->

```bash
uv add tortoise-orm
```

Tortoise's PostgreSQL backend rides on asyncpg, which the project already has. Verify the import before writing models:

```bash
uv run python -c "import tortoise; print(tortoise.__version__)"
```

(Record the version; Tortoise's async edges — raw query helpers especially — are the part most likely to have moved between releases, and 014d flags them.)

## Step 2: the model, written by hand from the migration
<!-- bite: 864325ff-87fb-42e7-8267-2b0005a2245b -->

`app/menu/tortoise_models.py`:

```python
from tortoise import fields
from tortoise.models import Model


class Dish(Model):
    id = fields.BigIntField(pk=True)
    name = fields.CharField(max_length=80)
    price_naira = fields.IntField()
    available = fields.BooleanField(default=True)
    portions_left = fields.IntField(default=0)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "dishes"
```

Read it against `migrations/001_create_dishes.sql`: same table (`Meta.table`), same columns; `BigIntField` because asyncpg returns an exact Python `int` for `bigint` and our IDs are ints; `auto_now_add=True` mirrors the server's `DEFAULT now()` for rows Tortoise itself inserts (the column is not mapped into `Dish` either way). If Data with PostgreSQL 1's practice added `description`, it belongs here as `description = fields.CharField(max_length=300, null=True)` — the mirror rule again.

And the same honesty check as 014a, in Tortoise's dialect: a model definition is checked against nothing live. Rename `price_naira` in a throwaway database's migration and this module still imports; the first query fails at runtime. So check the description against the files: print the model's field-to-column map and compare it with `001` (the model keeps it under `Dish._meta.fields_db_columns` in current Tortoise — print `Dish._meta` once in a scratch run and read what your version exposes; the *comparison against the migration file* is the habit, the attribute path is version detail). Tortoise can also *generate* an entity description from a live database in its tooling — deliberately unused here: hand-written models checked against reviewed migrations are the detour's rule, because generated-from-live is how drift stops being visible.

What Tortoise must never do in this project: `await Tortoise.generate_schemas()` at startup or in init (the `init` call we're about to write takes no such flag — keep it that way). Schema creation stays with `scripts/migrate.py`. That is the aerich question answered the Diesel way: the ORM's own migration tool is not adopted; the runner owns the schema and the models mirror it.

## Step 3: initialise in the lifespan, bridge the errors
<!-- bite: d703c598-271a-4c4d-8ede-2951d00d2cfa -->

In `app/factory.py`'s lifespan, Tortoise takes over connection setup for this detour (your project copy keeps whichever data layer it is demonstrating; the main track is untouched):

```python
from tortoise import Tortoise

# inside lifespan(), before yield:
await Tortoise.init(
    db_url=os.environ["DATABASE_URL"],
    modules={"menu": ["app.menu.tortoise_models"], "orders": ["app.orders.tortoise_models"]},
)
menu_service = create_menu_service(TortoiseMenuRepository())
# ...orders as in your current track...
yield
await Tortoise.close_connections()
```

(The `"orders"` module entry arrives in 014d, when `app/orders/tortoise_models.py` exists — an app label pointing at a missing module fails init. In this lesson the modules dict holds just `"menu"`.)

The error bridge lives in the repository, as in 014a: Tortoise wraps asyncpg failures in its own `IntegrityError` (from `tortoise.exceptions`), with the driver error chained. The FK story from Data with PostgreSQL 2 (delete a dish that has orders → 409 `dish-has-orders`) checks the chained error's `sqlstate` ("23503") exactly as `is_fk_violation` did — one helper, reused shape:

```python
def _is_fk_violation(err) -> bool:
    cause = err.__cause__ or getattr(err, "orig", None)
    return getattr(cause, "sqlstate", None) == "23503"
```

## Step 4: the menu store, made by Tortoise
<!-- bite: 995aac58-ece7-4d25-ae4b-cb1f1c4f4588 -->

`app/menu/tortoise_repository.py`:

```python
from tortoise.exceptions import IntegrityError

from app.menu.models import Dish, NewDish
from app.menu.tortoise_models import Dish as DishModel
from app.shared.errors import conflict

COLUMNS = {
    "name": "name",
    "price_naira": "price_naira",
    "available": "available",
    "portions_left": "portions_left",
}

def to_dish(model: DishModel) -> Dish:
    return Dish(
        id=model.id,
        name=model.name,
        price_naira=model.price_naira,
        available=model.available,
        portions_left=model.portions_left,
    )

class TortoiseMenuRepository:
    async def list(self) -> list[Dish]:
        dishes = await DishModel.all().order_by("id")
        return [to_dish(dish) for dish in dishes]

    async def find_by_id(self, dish_id: int) -> Dish | None:
        dish = await DishModel.get_or_none(id=dish_id)
        return to_dish(dish) if dish is not None else None

    async def create(self, new_dish: NewDish) -> Dish:
        dish = await DishModel.create(
            name=new_dish.name,
            price_naira=new_dish.price_naira,
            portions_left=new_dish.portions_left,
        )
        return to_dish(dish)

    async def update(self, dish_id: int, changes: dict) -> Dish | None:
        dish = await DishModel.get_or_none(id=dish_id)
        if dish is None:
            return None
        allowed = {field: changes[field] for field in COLUMNS if field in changes}
        await dish.update_from_dict(allowed).save()
        return to_dish(dish)

    async def remove(self, dish_id: int) -> bool:
        try:
            deleted = await DishModel.filter(id=dish_id).delete()
            return deleted == 1
        except IntegrityError as err:
            if _is_fk_violation(err):
                raise conflict(
                    "dish-has-orders",
                    "This dish has orders, so it can't be deleted. Mark it unavailable instead.",
                )
            raise

def create_tortoise_menu_repository() -> TortoiseMenuRepository:
    return TortoiseMenuRepository()
```

Read it against `PgMenuRepository` and `SaMenuRepository`: same five methods, same answers, same 409. The differences are all in the middle layer's personality:

1. **No session, no explicit transaction per method.** Each queryset execution is its own statement(s); `create` is one `INSERT`, `update` here is a `SELECT` then an `UPDATE` (two round trips where Core/asyncpg did one — ActiveRecord's read-modify-write shape, with the race implications 014d confronts head-on).
2. **`update_from_dict` only applies the keys you give it**, filtered through our `COLUMNS` allow-list before they ever reach the model — a field the client invented cannot become a column, same protection as 012's dynamic `SET`.
3. **`delete()` returns the deleted count**, the queryset version of asyncpg's `"DELETE 1"` command tag.
4. **The model imports as `DishModel`** because `Dish` already means our Pydantic model everywhere above the repository. Two classes named Dish in one codebase is how boundaries leak; keep the alias embarrassing on purpose.

## Seeing the shape of it
<!-- bite: 0c8ff82d-08da-4546-8f40-5a162cb5d01c -->

The swap, pictured: Tortoise initialised in the lifespan, models checked against the migrations, one construction line changed.

![The Tortoise swap: Tortoise.init in the lifespan with models checked against the migration files, TortoiseMenuRepository meets the same MenuRepository protocol with Dish querysets, and only that construction line changes while services and routes carry on](../../../images/fa-tortoise-boundary.svg)

## Step 5: swap one line, walk the menu
<!-- bite: efcc9f29-b36f-4ca8-b09a-b424f421df19 -->

Wire the lifespan as in Step 3 (`"menu"` module only), restart, and run the same menu walk as 014a: list, create with the staff key, patch the price, delete a dish with orders (409 `dish-has-orders`), delete a dish without (204). Tortoise has a connection logger (`loggers.db_client_logger` at DEBUG prints statements in development) — turn it on for the walk and read what each queryset sent. Notice the `update` walk printing a `SELECT` before its `UPDATE`: that is ActiveRecord's shape, and it is exactly the pattern 014d refuses for the last plate.

## The Python in this lesson
<!-- bite: 6fe89e00-9449-408b-a57e-2373adcd093f -->

1. **`fields.BigIntField(pk=True)`**: Tortoise field declarations are class attributes; `pk=True` marks the primary key. Types map to Postgres types the way the migration file spells them — checked by eye against `001`, as established.
2. **`await DishModel.all().order_by("id")`**: `all()` builds a queryset (nothing sent), `order_by` refines it, `await` executes it and returns model instances. Querysets are lazy and re-execute on each await.
3. **`get_or_none(id=...)`**: The Tortoise idiom for find-or-nothing: `None` instead of raising `DoesNotExist`. `DishModel.get(...)` would raise; the repository's protocol wants the `None`.
4. **`await dish.update_from_dict(allowed).save()`**: `update_from_dict` sets attributes from a dict and returns the instance; `save()` persists the changed fields. Two statements (the preceding fetch plus this update) unless the instance was just created.
5. **`await DishModel.filter(id=dish_id).delete()`**: A filtered queryset delete; returns the number of deleted rows. No instance is loaded — the cheapest remove of the three stores so far.
6. **`err.__cause__`**: Python's exception chaining: when Tortoise raises its `IntegrityError` from the asyncpg error, the original is the `__cause__`. The bridge reads `sqlstate` there (or on an `orig` attribute, depending on version — check yours; the *story*, one chained driver error with a sqlstate, is stable).

## Your project so far
<!-- bite: f1419208-a510-4f5c-ae99-103f4dbd973c -->

```text
mama-put/
└── app/
    ├── factory.py                ← lifespan inits Tortoise (menu module; orders joins in 014d),
    │                                 closes connections on shutdown
    ├── menu/
    │   ├── tortoise_models.py    ← NEW: Dish model mirroring migrations/001 (never generate_schemas)
    │   ├── tortoise_repository.py ← NEW: TortoiseMenuRepository behind the protocol
    │   ├── pg_repository.py · sa_repository.py   ← the other detours' stores, kept as files
    │   └── service.py · routes.py · models.py    ← unchanged
    └── orders/, db/, shared/       ← unchanged in this lesson
```

## Common mistakes
<!-- bite: 3df99a71-fb44-4eaf-aa90-b2d59cbad734 -->

1. **Calling `Tortoise.generate_schemas()` anywhere.** The models mirror migrations; generation would make a second, competing schema owner and can alter a live database at startup. The runner from [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|lesson 011]] owns the schema in this detour, as in SQLAlchemy's.
2. **Leaking model instances past the repository.** A service holding a `DishModel` can call `.save()` on it — the boundary is `to_dish`, every time, exactly as with rows.
3. **Trusting the model because it imported.** Same lesson as 014a: rename a column in a throwaway DB and the model still loads; the first query dies at runtime. Check fields against `001`.
4. **Forgetting `Tortoise.init` (or closing).** Without init every queryset fails; without `close_connections()` at shutdown the process lingers on open connections. Both belong to the lifespan.
5. **Updating via fetch-modify-save where atomicity matters.** Fine for a menu patch; the last plate in 014d shows why ActiveRecord's shape cannot be trusted there, and what replaces it.

## Check your understanding
<!-- bite: 5480e63b-e93c-4f44-9e0b-a513acc5c934 -->

Try each one before you open the answer.

1. <!-- q: mcq id="36ea700d" -->
   What does `Tortoise.generate_schemas()` do, and why does this detour never call it?

   - [x] It creates tables from the models — a second schema owner competing with [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner, which this subject keeps as the owner in both detours
   - [ ] It generates the repository classes from the models
   - [ ] It seeds the menu dishes
   - [ ] Nothing harmful; it's how Tortoise starts

   <details><summary>Answer</summary>

   Generation makes the models the schema's owner. Here the migration files own the schema (reviewed SQL, applied once recorded), and models are descriptions checked against them — the same rule as SQLAlchemy's detour.

   </details>

2. <!-- q: mcq id="427e95b8" -->
   `DishModel.get_or_none(id=9)` returns `None` for a missing dish. Why use it instead of `DishModel.get(...)`?

   - [x] The `MenuRepository` protocol answers `Dish | None`; `get` would raise `DoesNotExist` for the normal missing case
   - [ ] `get` is synchronous-only in Tortoise
   - [ ] `get_or_none` skips the database
   - [ ] `get` only works inside a transaction

   <details><summary>Answer</summary>

   Find-or-nothing is a normal outcome the protocol models as `None`. `get_or_none` says exactly that; `get` reserves exceptions for impossible states, which a missing id is not.

   </details>

3. <!-- q: open id="f8e628d4" -->
   Tortoise's `update` does a fetch then a save — two statements where asyncpg/Core did one `UPDATE ... RETURNING`. When is that acceptable, and when does 014d refuse it?

   <details><summary>Answer</summary>

   For a menu patch where a concurrent change just means last-writer-wins on named fields, acceptable. For the last plate it is check-then-act across two statements — the race from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]] — so 014d replaces it with one guarded raw statement inside a transaction.

   </details>

4. <!-- q: gap id="b5dce140" answers="init" -->
   Tortoise querysets fail until startup runs `Tortoise.___` with the db_url and the model modules.

   <details><summary>Answer</summary>

   `Tortoise.init(...)`. It registers models and connections; in this app it lives in the lifespan, with `close_connections()` on shutdown.

   </details>

5. <!-- q: open id="39ca6d75" -->
   The same 409 (`dish-has-orders`) survives three different data layers now. What made that possible each time?

   <details><summary>Answer</summary>

   The foreign-key violation is translated at the repository boundary into our `conflict` AppError — asyncpg's `ForeignKeyViolationError` directly, SQLAlchemy's wrapped `IntegrityError.orig`, Tortoise's chained error — by checking the Postgres `sqlstate` 23503 each time. Services and clients only ever see the domain error.

   </details>

## Practice
<!-- bite: 5b9921c0-9de2-4939-a46a-cbdf0ca29545 -->

1. Run the menu walk with the connection logger on (DEBUG for `tortoise.db_client`): list, create, patch, find-one. For each request, write beside it how many statements Tortoise sent; mark the patch's extra `SELECT`.
2. Print `DishModel._meta` fields/columns in a scratch run and diff them, by eye, against `migrations/001_create_dishes.sql`. Fix any drift you find — in the model, never in a migration that has run.
3. Delete a dish with orders and a dish without; confirm 409 `dish-has-orders` and 204 respectively, through the Tortoise store.

**Done when** the walk works end to end on Tortoise, the statement counts are written down (patch = 2, create = 1), and the field check against `001` passes.

## Before moving on
<!-- bite: 02a3d037-2eae-4266-8979-0eb90dc6fe7b -->

The menu store is Tortoise's now, behind the unchanged protocol, with the runner still owning the schema and the 409 story intact through a third wrapping. Orders — transaction, guarded take, price guarantee — are the real test, as they were for SQLAlchemy.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/014d-tortoise-2-orders-relations-and-raw-sql|Optional 014d: Tortoise 2]]. **Next (main track, anytime):** [[backend/frameworks/fastapi/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: f8abc5e8-11a2-4935-99dc-96a039b5358b -->

- [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|Previous: Do You Need an ORM?]] — where Tortoise sits on the spectrum and why it got a pair
- [[backend/frameworks/fastapi/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|Optional 014a: SQLAlchemy 1]] — the same store, the other philosophy

## About this lesson
<!-- bite: 7d4f760e-6774-4a79-87a5-e34339085141 -->

- **Not run yet:** written from the Axum detour shape (hand-written descriptions checked against migration files, one error bridge, one swapped construction line, migration ownership restated) in Tortoise idiom, and not run. Live-check risks: `Tortoise.init` module-label requirements, `_meta` field/column attribute names in the installed version, `update_from_dict(...).save()` statement shape, `IntegrityError` chaining (`__cause__` vs `orig`) for the FK bridge, and db_client logger name/level for statement counting.
- **Level:** Intermediate, optional. Optional lesson 014c in [[backend/frameworks/fastapi/index|FastAPI]], taken after [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|lesson 014]] (independent of 014a–014b); the main track continues at 015 with asyncpg. Written against Tortoise ORM (asyncpg backend) and PostgreSQL 17.
