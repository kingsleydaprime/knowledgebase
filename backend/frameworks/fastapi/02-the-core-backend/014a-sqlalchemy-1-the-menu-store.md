---
id: b565fb1b-2938-4522-a44b-2f93d86d7804
---

# Optional 014a: SQLAlchemy 1 — The Menu Store

**The SQLAlchemy menu store is a `SaMenuRepository` that keeps the identical `MenuRepository` protocol but builds its queries with SQLAlchemy Core instead of writing SQL strings.**

## Before you start
<!-- bite: 81c1f484-d106-4baf-a9e5-348127f19260 -->

You should have the asyncpg repositories from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the lifespan in `app/factory.py` building a pool and the two Postgres repositories, and the migration files `001`–`002` (plus `003` if you did Data with PostgreSQL 1's practice).

This lesson is **optional** (014a of 5). The main track continues at Transactions and Isolation 1 with asyncpg; this detour changes only the menu store, and 014b does orders.

After this lesson you will be able to:

1. Describe your existing tables as hand-written SQLAlchemy Core `Table` objects — and check them against the migration files, not a live database.
2. Build an async engine and session factory with SQLAlchemy's asyncio support, query logging on.
3. Implement the `MenuRepository` protocol on Core expressions, converting SQLAlchemy's wrapped errors back into our domain errors where the story must survive (the 409 on deleting a dish with orders).
4. Swap the menu repository in the lifespan and watch the generated SQL in the log.

## What the SQLAlchemy menu store is
<!-- bite: 58d41b1e-162d-4035-b7ca-56ffc1faec0f -->

The choosing lesson is done. Now build the SQLAlchemy version of the menu store, behind the same `MenuRepository` protocol — Core tables by hand, one error conversion, and one changed line in the lifespan. It is the same storekeeper with a different toolbox: it speaks SQLAlchemy Core (`select`, `insert`, `update`, `delete` expressions over hand-written `Table` objects) on its own async engine, and maps rows to `Dish` at the boundary exactly as `PgMenuRepository.to_dish` does. Above it — `MenuService`, routes, handlers, tests — nothing can tell the difference, because nothing is allowed to see SQLAlchemy types.

## Where we stopped
<!-- bite: 0b503fd1-91ae-4824-b234-ee38ce1063f1 -->

[[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Lesson 013]] left the app on asyncpg: pool in the lifespan, `PgMenuRepository` and `PgOrdersRepository` behind their protocols, migrations owned by the runner in `scripts/migrate.py`. This detour keeps all of that except one construction line. If you find yourself editing a service or a route in this lesson, stop: that is the detour leaking.

## Terms used in this lesson
<!-- bite: c4ec1af5-8382-4bff-a66b-3cd0a9dcdde0 -->

1. **Table object**: This is SQLAlchemy Core's description of one database table: a name, a `MetaData` it belongs to, and `Column`s with types. It is not a model instance and not a live connection — it is a *description* you build queries from. Everything in this lesson queries through it.
2. **Expression**: This is a SQLAlchemy Core query built in Python: `select(dishes).where(dishes.c.id == dish_id)`. Nothing runs until a session executes it; then SQLAlchemy renders `$1`-style binds for asyncpg underneath.
3. **Engine**: This is SQLAlchemy's connection factory and pool for one database. `create_async_engine(...)` makes it (without connecting); the first query opens connections. It is the asyncpg pool's replacement for this detour's stores, and it must be disposed at shutdown.
4. **Session factory**: This is an `async_sessionmaker` — a callable that makes one `AsyncSession` per call. Each repository method opens a short-lived session, does its work, commits if it wrote, and closes it. Sessions are per-operation here, never shared across requests.
5. **Mapping row**: This is also called a **row mapping**. It is the result row as a dictionary-like object keyed by column (`row["price_naira"]`), from `result.mappings()`. It is what `to_dish` consumes, the same boundary as `PgMenuRepository`.

## Step 1: install, with the query log on
<!-- bite: 35f87d3e-6ead-48c3-89fd-b5a1d716c624 -->

```bash
uv add "sqlalchemy[asyncio]"
```

The `[asyncio]` extra pulls in `asyncpg` (already present) and `greenlet`, the bridge from [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|lesson 014]]. Check the import works before writing anything else:

```bash
uv run python -c "import sqlalchemy; print(sqlalchemy.__version__)"
```

(Record the printed version in your project notes; SQLAlchemy moves fast, and every name in this lesson is checked against the installed one on the live run.)

One switch to know now: engines take `echo=True` to print every statement they send. Keep it on while you learn (next lesson counts statements with it), off in production.

## Step 2: the tables, written by hand from the migrations
<!-- bite: 8d7764a6-a88c-42bf-b106-8213119c5bfa -->

`app/menu/sa_tables.py`:

```python
from sqlalchemy import BigInteger, Boolean, Column, DateTime, Integer, MetaData, Table, Text

metadata = MetaData()

dishes = Table(
    "dishes",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("name", Text, nullable=False),
    Column("price_naira", Integer, nullable=False),
    Column("available", Boolean, nullable=False, default=True),
    Column("portions_left", Integer, nullable=False, default=0),
    Column("created_at", DateTime(timezone=True), nullable=False),
)
```

Read it against `migrations/001_create_dishes.sql` line by line: same names, same types for everything this repository touches (`created_at` rides along for completeness; the repository never maps it into `Dish`). If Data with PostgreSQL 1's practice gave you a `description` column, it belongs here too — the rule is the same: **the Table object mirrors the migration files.**

Now the check that keeps that promise honest, because unlike sqlx in Axum there is no compiler asking a live database whether `price_naira` exists. A `Table` is just a description; nothing connects it to Postgres until a query runs. Prove it to yourself once, in a throwaway database: rename `price_naira` to `price_naira_old` in a scratch copy, migrate it, and run this lesson's repository against it. The Python still imports, the expressions still build — and the first `list()` fails at runtime with an undefined-column error from Postgres. The mirror can drift silently. So check it the way Diesel's `schema.rs` is checked in Axum: against the files, in code you can rerun:

```bash
uv run python -c "from app.menu.sa_tables import dishes; print([(c.name, str(c.type)) for c in dishes.columns])"
```

Compare the printed list with `001_create_dishes.sql` by eye (or assert it in a test — as a formal schema test grows up, that one line becomes the guard). Either way, the habit is the point: **models are checked against migrations, never trusted because they compiled.**

## Step 3: engine, sessions, and one error conversion
<!-- bite: 6ca8f9be-49b0-4949-b6e2-8ca839a4538e -->

`app/db/sqlalchemy.py` owns SQLAlchemy setup for the detour, in one place:

```python
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.exc import IntegrityError

def _database_url(database_url: str) -> str:
    # SQLAlchemy names its asyncpg dialect postgresql+asyncpg; the .env DSN keeps postgres://
    return database_url.replace("postgres://", "postgresql+asyncpg://", 1)

def create_sessionmaker(database_url: str, echo: bool = False):
    engine = create_async_engine(_database_url(database_url), echo=echo, pool_size=5, max_overflow=5)
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
    return engine, sessionmaker

def is_fk_violation(err: IntegrityError) -> bool:
    return getattr(err.orig, "sqlstate", None) == "23503"
```

Two things to understand before using it:

1. **`expire_on_commit=False`** is the FastAPI setting from [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|lesson 014]]: values stay readable after a commit instead of expiring into a lazy reload (which async would refuse). Without it, returning a mapped `Dish` built from an expired row is a `MissingGreenlet` waiting to happen.
2. **Errors arrive wrapped.** SQLAlchemy catches the asyncpg exception and re-raises it inside its own `IntegrityError`; the original sits at `err.orig`, with the same `sqlstate`. `is_fk_violation` is the one conversion the menu store needs — the exact counterpart of catching `ForeignKeyViolationError` in Data with PostgreSQL 2, one layer of wrapping further out.

## Step 4: the menu store, made by SQLAlchemy Core
<!-- bite: ffbcd33e-cfd5-4c14-a374-218a87c74e51 -->

`app/menu/sa_repository.py`:

```python
from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError

from app.db.sqlalchemy import is_fk_violation
from app.menu.models import Dish, NewDish
from app.menu.sa_tables import dishes
from app.shared.errors import conflict

COLUMNS = {
    "name": "name",
    "price_naira": "price_naira",
    "available": "available",
    "portions_left": "portions_left",
}

def to_dish(row) -> Dish:
    return Dish(
        id=row["id"],
        name=row["name"],
        price_naira=row["price_naira"],
        available=row["available"],
        portions_left=row["portions_left"],
    )

class SaMenuRepository:
    def __init__(self, sessionmaker):
        self._sessionmaker = sessionmaker

    async def list(self) -> list[Dish]:
        async with self._sessionmaker() as session:
            result = await session.execute(select(dishes).order_by(dishes.c.id))
            return [to_dish(row) for row in result.mappings().all()]

    async def find_by_id(self, dish_id: int) -> Dish | None:
        async with self._sessionmaker() as session:
            result = await session.execute(select(dishes).where(dishes.c.id == dish_id))
            row = result.mappings().first()
            return to_dish(row) if row is not None else None

    async def create(self, new_dish: NewDish) -> Dish:
        async with self._sessionmaker() as session:
            result = await session.execute(
                insert(dishes)
                .values(
                    name=new_dish.name,
                    price_naira=new_dish.price_naira,
                    portions_left=new_dish.portions_left,
                )
                .returning(dishes)
            )
            dish = to_dish(result.mappings().first())
            await session.commit()
            return dish

    async def update(self, dish_id: int, changes: dict) -> Dish | None:
        values = {COLUMNS[field]: value for field, value in changes.items() if field in COLUMNS}
        async with self._sessionmaker() as session:
            result = await session.execute(
                update(dishes).where(dishes.c.id == dish_id).values(**values).returning(dishes)
            )
            row = result.mappings().first()
            await session.commit()
            return to_dish(row) if row is not None else None

    async def remove(self, dish_id: int) -> bool:
        try:
            async with self._sessionmaker() as session:
                result = await session.execute(delete(dishes).where(dishes.c.id == dish_id))
                await session.commit()
                return result.rowcount == 1
        except IntegrityError as err:
            if is_fk_violation(err):
                raise conflict(
                    "dish-has-orders",
                    "This dish has orders, so it can't be deleted. Mark it unavailable instead.",
                )
            raise

def create_sa_menu_repository(sessionmaker) -> SaMenuRepository:
    return SaMenuRepository(sessionmaker)
```

Go through it with Data with PostgreSQL 2 in mind. Same five protocol methods, same `Dish` answers, same allow-list discipline (`COLUMNS`), same 409 story on a dish with orders — bridged through `IntegrityError.orig` instead of caught directly. What changed is only the middle: expressions instead of SQL strings, `session.execute` instead of `conn.fetchrow`, a session per method instead of a borrowed connection. And what *didn't* change is the point of the detour: `MenuService` and everything above it are untouched.

One honest difference to notice while reading `create`: the insert relies on server defaults for `available` and `created_at`, exactly as the asyncpg version did — `RETURNING` brings the completed row back either way.

## Seeing the shape of it
<!-- bite: 94406969-c513-4c0c-8eae-0ac5293a259c -->

The swap, pictured: one construction line in the lifespan changes, everything above the repository is identical.

![The SQLAlchemy swap: the lifespan builds an async engine and sessionmaker, SaMenuRepository meets the same MenuRepository protocol with Core expressions, and only that construction line changes while services and the asyncpg orders store carry on](../../../images/fa-sa-boundary.svg)

## Step 5: connect it, swap one line, watch the log
<!-- bite: e4b258c0-a277-4541-aca9-e3cd0f98dd13 -->

In `app/factory.py`'s lifespan, the engine joins the pool (two connection holders, briefly — the budget point from [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|lesson 014]], and harmless at this scale; the detour's whole purpose is comparing, and 014b finishes the switch):

```python
# inside lifespan(), after the pool is created
engine, sessionmaker = create_sessionmaker(os.environ["DATABASE_URL"], echo=True)
app.state.engine = engine
menu_service = create_menu_service(create_sa_menu_repository(sessionmaker))
# orders_service still built from PgOrdersRepository(pool), as before
yield
await engine.dispose()
await pool.close()
```

`build_services` grows a `sessionmaker` parameter for the menu half; its orders half is unchanged. Restart the app and run the menu walk from Data with PostgreSQL 2's practice (`GET /menu`, create a dish with the staff key, patch its price, try deleting dish 1 which has orders if any exist). With `echo=True` the terminal prints each generated statement with its bound parameters — read a few. The delete that hits the foreign key should answer the same 409 `dish-has-orders` problem as the asyncpg version, which is the bridge in Step 3 earning its keep. Turn `echo` off again before moving on.

## The Python in this lesson
<!-- bite: 1c54bb7a-905d-408a-825d-071fb5424f77 -->

1. **`Table("dishes", metadata, Column(...), ...)`**: A Core table definition. `metadata` is the registry the table belongs to; this detour uses one `MetaData` per feature module and never calls `metadata.create_all` — migrations stay the lesson-011 runner's job.
2. **`dishes.c.id == dish_id`**: `dishes.c` is the column collection; comparing a column builds a SQLAlchemy expression object, not a boolean. Nothing runs until a session executes it.
3. **`result.mappings()`**: Turns result rows into dict-like mappings keyed by column (or table). `to_dish` reads `row["price_naira"]` exactly as it read asyncpg rows — the mapping boundary is the same shape.
4. **`async with self._sessionmaker() as session:`**: Calling the sessionmaker makes one session; the context manager closes it on exit (rolling back anything uncommitted). A session is never shared between requests or methods.
5. **`await session.commit()` after a write**: Core statements don't autocommit; the commit is explicit, which is also where a deferred constraint error would surface. Reads need no commit.
6. **`err.orig`**: SQLAlchemy's wrapped driver error. The asyncpg exception — `sqlstate` and all — lives there, which is what `is_fk_violation` checks.
7. **`create_async_engine(url, pool_size=5, max_overflow=5)`**: The async engine's own pool, sized 5 + 5 overflow here to mirror the asyncpg pool's 10 alongside it during the staged swap.

## Your project so far
<!-- bite: e28db7e6-06d2-4f15-9de1-7c541dc57e18 -->

```text
mama-put/
├── pyproject.toml                ← now also depends on sqlalchemy[asyncio] (greenlet included)
└── app/
    ├── db/
    │   ├── pool.py               ← the asyncpg pool (orders still use it)
    │   └── sqlalchemy.py         ← NEW: create_sessionmaker(), is_fk_violation()
    ├── factory.py                ← lifespan also builds the SQLAlchemy engine/sessionmaker
    ├── menu/
    │   ├── sa_tables.py          ← NEW: the hand-written dishes Table, checked vs migrations/001
    │   ├── sa_repository.py      ← NEW: SaMenuRepository behind the MenuRepository protocol
    │   ├── pg_repository.py      ← still there; the detour swaps construction, not files
    │   └── service.py · routes.py · models.py   ← unchanged
    └── orders/, shared/          ← unchanged in this lesson
```

## Common mistakes
<!-- bite: 7e9f41af-22b5-4dca-af6d-a3a86c2db82e -->

1. **Letting SQLAlchemy rows leak past the repository.** If a service receives a mapping row or a `Table` object, the protocol stopped protecting you. Map with `to_dish`, as before.
2. **Trusting the Table because it imported.** Nothing checks it against Postgres. Rename a column in a throwaway database and it still compiles — the check is the printed column list against `migrations/001`, every time the schema changes.
3. **Sharing one session across requests.** Sessions track state and expire attributes; a session per operation (short-lived, in a context manager) is the pattern. A global session is a race between requests wearing a trench coat.
4. **Reading attributes after commit without `expire_on_commit=False`.** Expired attributes reload lazily, and in async that raises `MissingGreenlet`. The sessionmaker setting is not decoration.
5. **Catching `IntegrityError` and guessing.** Check `err.orig`'s `sqlstate` (`23503` here); re-raise what you don't recognise, or every database bug becomes a misleading 409.

## Check your understanding
<!-- bite: 7b2a6650-3134-4063-bf28-f8589ed4eb78 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3ec8750c" -->
   You rename `price_naira` in a throwaway database and run the SQLAlchemy menu repository against it. What happens, and what does that teach?

   - [x] It still imports and builds queries; the first query fails at runtime — Table objects are checked against nothing live, so check them against the migration files
   - [ ] Compilation fails, naming the renamed column
   - [ ] SQLAlchemy silently maps the new name for you
   - [ ] The migration runner refuses to run

   <details><summary>Answer</summary>

   A `Table` is a description, not a connection. Nothing validates it against Postgres until a statement executes, so the guard is the printed column list compared with `migrations/001` — the same discipline as Diesel's hand-written `schema.rs` in Axum.

   </details>

2. <!-- q: mcq id="6f3084ac" -->
   `SaMenuRepository.remove` catches `IntegrityError`. What is `err.orig`, and why check its `sqlstate`?

   - [x] The original asyncpg exception; `sqlstate == "23503"` proves the foreign-key story (dish has orders) behind the 409
   - [ ] The SQL text SQLAlchemy generated, to show the client
   - [ ] The session that failed, to reuse it
   - [ ] Irrelevant; all integrity errors become the same conflict

   <details><summary>Answer</summary>

   SQLAlchemy wraps driver errors; the asyncpg `ForeignKeyViolationError` sits at `err.orig` with its `sqlstate` intact. Only `23503` means "dish has orders" — other integrity errors must re-raise as the bugs they are.

   </details>

3. <!-- q: open id="4c690ef3" -->
   Which files changed when the menu store switched from asyncpg to SQLAlchemy Core, and which did not?

   <details><summary>Answer</summary>

   Changed: the new `sa_tables.py`/`sa_repository.py`/`db/sqlalchemy.py`, and the construction lines in the lifespan (`build_services` gains a sessionmaker). Unchanged: `MenuService`, the routes, the models, the protocol, and the tests. That is the detour's whole claim, kept.

   </details>

4. <!-- q: gap id="2db871fb" answers="expire_on_commit=False" -->
   To stop committed values expiring into lazy reloads (which async refuses with `MissingGreenlet`), the sessionmaker is created with ___.

   <details><summary>Answer</summary>

   `expire_on_commit=False`. Loaded attributes stay readable after commit; the session is short-lived per operation either way.

   </details>

5. <!-- q: open id="3446404c" -->
   Why does this detour keep two pools (asyncpg's and SQLAlchemy's engine) during 014a?

   <details><summary>Answer</summary>

   Because the switch is staged: the menu store moves first while orders stay on asyncpg, so both connection holders exist until 014b. It is also the general warning — mixing styles means counting both pools against Postgres's connection budget.

   </details>

## Practice
<!-- bite: 1a830dee-5489-4567-b9a1-ce2991252cf4 -->

1. With `echo=True`, run the menu walk (list, create, patch price, find one) and save the printed statements. For each, write the asyncpg equivalent from Data with PostgreSQL 2 beside it, and note any statement where SQLAlchemy's version surprises you.
2. Make the column check a test: in `tests/test_sa_tables.py` (run as a module script like the orders test), assert `[c.name for c in dishes.columns]` equals the column list from `migrations/001_create_dishes.sql`, types included for the fields the repository uses.
3. Try deleting a dish that has orders (order one first, as in Data with PostgreSQL 3's walk) and confirm the answer is still 409 `dish-has-orders` — then delete a dish with no orders and confirm `204`.

**Done when** the menu walk works on SQLAlchemy with the log showing generated SQL, the column-list test passes, and both deletes answer as the asyncpg version did.

## Before moving on
<!-- bite: 6a649719-0f7f-4b00-b7e8-194210b38238 -->

The menu store is SQLAlchemy's now, behind the unchanged protocol, and the 409 story survived the wrapping. But orders — with the transaction, the guarded `UPDATE`, and the price-at-taking guarantee — are still on asyncpg, and relations are where ORMs earn or lose their keep.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/014b-sqlalchemy-2-orders-relations-and-raw-sql|Optional 014b: SQLAlchemy 2]]. **Next (main track, anytime):** [[backend/frameworks/fastapi/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 14f6faf1-6f0c-4315-a093-c628a0c1aee6 -->

- [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|Previous: Do You Need an ORM?]]
- [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — the asyncpg store this one mirrors, method for method
- [[backend/frameworks/axum/02-the-core-backend/014a-seaorm-1-the-menu-store|The same detour in Axum]] — SeaORM's hand-written entity and its one error conversion

## About this lesson
<!-- bite: d225c9e0-0e1c-4137-acfc-3f28139265df -->

- **Not run yet:** written from the Axum detour's shape (hand-written table descriptions checked against migration files, one error bridge, one swapped construction line) in SQLAlchemy Core/asyncio idiom, and not run. Live-check risks: `sqlalchemy[asyncio]` extra contents and version, `create_async_engine` pool argument names, `result.mappings()` behaviour on `RETURNING`, `IntegrityError.orig` sqlstate access, and the `postgres://` → `postgresql+asyncpg://` rewrite.
- **Level:** Intermediate, optional. Optional lesson 014a in [[backend/frameworks/fastapi/index|FastAPI]], taken after [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|lesson 014]]; the main track continues at 015 with asyncpg. Written against SQLAlchemy 2.x async (the `[asyncio]` extra) and PostgreSQL 17.
