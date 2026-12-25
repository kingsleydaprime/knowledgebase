---
id: b3bc002e-2b4f-4c7f-b853-54fd98d3ae5b
---

# Optional 014b: SQLAlchemy 2 — Orders, Relations and Raw SQL

**The SQLAlchemy orders store is the same `OrdersRepository` protocol (`place_taking_portions`, `find_by_id`, `update_status`) implemented on SQLAlchemy's async session.**

## Before you start
<!-- bite: d601ab87-508c-4f3e-ba6f-36f658ea1e7e -->

You should have `app/menu/sa_tables.py`, `app/db/sqlalchemy.py` and the swapped-in `SaMenuRepository` from [[backend/frameworks/fastapi/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|Optional 014a: SQLAlchemy 1]], with the engine built in the lifespan and query echo working.

This lesson is **optional** (014b of 5). The main track continues at Transactions and Isolation 1 with asyncpg; this detour finishes the orders swap.

After this lesson you will be able to:

1. Model the orders→dish relation as SQLAlchemy ORM classes, checked against `migrations/002` like the menu tables were.
2. Implement `place_taking_portions` the ORM way — and name the exact guarantee from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]] that it loses.
3. Restore that guarantee with a guarded Core/raw `UPDATE ... RETURNING` via `text()` named binds, inside the same `OrdersRepository` protocol.
4. Count queries for eager vs per-item loading (`selectinload`: 2 statements; the loop: 51 over 50 orders) and say why the lazy version is not merely slow in async.

## What the SQLAlchemy orders store is
<!-- bite: 070016bc-25e9-4838-b416-f6c36d4db954 -->

The menu store is SQLAlchemy's. Now orders: the relation SQLAlchemy is famous for, the one guarantee the ORM version quietly loses, and the raw `text()` that restores it — counted, not claimed. It uses ORM classes for the relation, a transaction via `async with session.begin():`, and — for the one statement that must stay exact — a raw `text()` guarded `UPDATE` with named binds. The service above it does not change a line.

## Where we stopped
<!-- bite: 123b0b15-661d-4ced-9815-5289078287b5 -->

014a left the menu on SQLAlchemy Core, orders still on asyncpg, two pools alive briefly, and the lifespan building both. This lesson moves orders too, meets the relationship, and ends the detour's swaps: when it finishes, the asyncpg pool is retired *inside the detour* (the main track keeps it), and migrations still belong to [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner.

## Step 1: the orders models, with their relation
<!-- bite: 91935321-c47b-48e6-b353-21a60eb16aaf -->

`app/orders/sa_tables.py` — the Core table first, mirroring `migrations/002_create_orders.sql` exactly as 014a did for dishes:

```python
from sqlalchemy import BigInteger, CheckConstraint, Column, DateTime, ForeignKey, Index, Integer, MetaData, Table, Text

orders_metadata = MetaData()

orders = Table(
    "orders",
    orders_metadata,
    Column("id", BigInteger, primary_key=True),
    Column("dish_id", BigInteger, ForeignKey("dishes.id"), nullable=False),
    Column("quantity", Integer, nullable=False),
    Column("total_naira", Integer, nullable=False),
    Column("status", Text, nullable=False, default="pending"),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Index("orders_dish_id_idx", "dish_id"),
)
```

Then the ORM classes in `app/orders/sa_models.py`. Yes — a second description of the same two tables (014a's Core `dishes` table still serves the menu repository). That duplication is a real cost of mixing Core and ORM in one codebase, and it is why production teams usually pick one description style per project. For a detour, seeing both is the point:

```python
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class DishRow(Base):
    __tablename__ = "dishes"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    price_naira: Mapped[int] = mapped_column(Integer, nullable=False)
    available: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    portions_left: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    orders: Mapped[list["OrderRow"]] = relationship(back_populates="dish")


class OrderRow(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    dish_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("dishes.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    total_naira: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    dish: Mapped[DishRow] = relationship(back_populates="orders")
```

(The relationship is the teaching point: `OrderRow.dish` and `DishRow.orders` are two sides of one foreign key, and naming both is what lets either direction eager-load.)

Check the printed columns of both tables against `001` and `002` as in 014a before going further. The models know nothing about a live database until a session executes.

## Step 2: the orders store, the ORM way
<!-- bite: 86b37143-fc73-425a-9a49-eac0b622d36d -->

`app/orders/sa_repository.py`, first version — pure ORM:

```python
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.orders.models import Order
from app.orders.sa_models import DishRow, OrderRow
from app.orders.sa_tables import orders

def to_order(row) -> Order:
    return Order(
        id=row.id,
        dish_id=row.dish_id,
        quantity=row.quantity,
        total_naira=row.total_naira,
        status=row.status,
        created_at=row.created_at,
    )

class SaOrdersRepository:
    def __init__(self, sessionmaker):
        self._sessionmaker = sessionmaker

    async def place_taking_portions(self, dish_id: int, quantity: int) -> Order | None:
        async with self._sessionmaker() as session:
            async with session.begin():
                dish = await session.get(DishRow, dish_id)
                if dish is None or not dish.available or dish.portions_left < quantity:
                    return None
                price = dish.price_naira
                dish.portions_left -= quantity
                order = OrderRow(
                    dish_id=dish_id,
                    quantity=quantity,
                    total_naira=price * quantity,
                )
                session.add(order)
                await session.flush()
                await session.refresh(order)
                return to_order(order)

    async def find_by_id(self, order_id: int) -> Order | None:
        async with self._sessionmaker() as session:
            order = await session.get(OrderRow, order_id)
            return to_order(order) if order is not None else None

    async def update_status(self, order_id: int, status: str) -> Order | None:
        async with self._sessionmaker() as session:
            async with session.begin():
                order = await session.get(OrderRow, order_id)
                if order is None:
                    return None
                order.status = status
                await session.flush()
                await session.refresh(order)
                return to_order(order)
```

It reads cleanly — which is precisely the danger. Keep this version running for a moment, honestly, and then look at what it just gave up.

## Step 3: the one guarantee this version loses — and restoring it raw
<!-- bite: 808a287a-d8d2-428f-9922-72a35b84ef71 -->

[[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Lesson 013]]'s guarantee was not "portions are taken safely". It was sharper: **the price charged is the price at the moment of taking**, read by the same guarded `UPDATE` that takes the portion, inside the transaction. Now look at Step 2:

1. `session.get(DishRow, dish_id)` reads the dish — price included — at time T1.
2. Somewhere between T1 and the flush, Mama (or another request) patches the price.
3. The order is charged `price` from T1, while the portion decrement commits later.

In the asyncpg version that window does not exist: one statement reads-and-takes atomically and returns the price *as of the take*. The ORM version reintroduced check-then-act through the session's identity map. It usually works. The guarantee is gone anyway.

Restore it the hybrid way — the guarded statement verbatim, as `text()` with named binds, inside the same `session.begin()` transaction. Named binds are written in the SQL in textual order and filled from a dict by name, so placeholder numbering is never something to count:

```python
from sqlalchemy import insert, text

async def place_taking_portions(self, dish_id: int, quantity: int) -> Order | None:
    async with self._sessionmaker() as session:
        async with session.begin():
            taken = await session.execute(
                text(
                    """
                    UPDATE dishes
                       SET portions_left = portions_left - :quantity
                     WHERE id = :dish_id AND available AND portions_left >= :quantity
                    RETURNING price_naira
                    """
                ),
                {"dish_id": dish_id, "quantity": quantity},
            )
            row = taken.mappings().first()
            if row is None:
                return None
            inserted = await session.execute(
                insert(orders)
                .values(
                    dish_id=dish_id,
                    quantity=quantity,
                    total_naira=row["price_naira"] * quantity,
                )
                .returning(orders)
            )
            return to_order(inserted.mappings().first())
```

Same semantics as [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]], word for word in SQL: the row lock serialises takers, the loser updates nothing and gets `None` (→ the service's `not-enough-portions`), and the price is the one `RETURNING` produced at the take. `find_by_id` and `update_status` may stay ORM-style — the hybrid line is drawn per *statement*, not per file. That is the production pattern from [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|lesson 014]], demonstrated where it bites.

## Step 4: orders with their dishes, counted
<!-- bite: 092418ab-4846-4564-b9e2-7546bdf0cbad -->

The kitchen list wants each order with its dish's name. Two honest ways to write it, one dishonest-looking one to avoid. Add a demonstration method to the repository (not part of the protocol; a scratch script calls it):

```python
async def list_with_dish_names(self, eager: bool) -> list[tuple[int, str]]:
    async with self._sessionmaker() as session:
        if eager:
            result = await session.execute(
                select(OrderRow).options(selectinload(OrderRow.dish)).limit(50)
            )
            orders = result.scalars().unique().all()
            return [(order.id, order.dish.name) for order in orders]

        result = await session.execute(select(OrderRow).limit(50))
        orders = result.scalars().all()
        pairs = []
        for order in orders:
            dish = await session.get(DishRow, order.dish_id)   # one query per order
            pairs.append((order.id, dish.name if dish else "?"))
        return pairs
```

Count the statements with `echo=True` over 50 seeded orders (the Practice seeds them): the eager version sends **2** statements (orders, then one batched dish lookup for all their ids); the loop sends **51** (1 + 50). Identical output, wildly different cost — and note the loop version had to fetch each dish with an explicit `session.get`: writing `order.dish.name` in the loop instead would raise `MissingGreenlet`, because async SQLAlchemy refuses implicit lazy loads outright. The eager option is not an optimisation here; it is the only way the attribute access is legal at all.

![Counted queries over 50 orders: selectinload fetches orders then all their dishes in 2 statements, while loading each dish lazily in a loop sends 1 plus 50 statements; in async SQLAlchemy the lazy loop raises MissingGreenlet](../../../images/fa-sa-counted.svg)

Finish the swap in the lifespan: `orders_service` is now built on `SaOrdersRepository(sessionmaker)`, the asyncpg pool creation and close come out (the engine's `dispose()` replaces them), and the menu walk from 014a plus the last-plate walk from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]] both still pass. The detour's repositories now run on one engine; the main track's still run on asyncpg. Same protocols above both.

## Step 5: who owns migrations now? Still the runner — on purpose
<!-- bite: a3d57893-33c1-40da-9d2d-a0b9b8df3857 -->

SQLAlchemy can create tables (`Base.metadata.create_all`) and, with Alembic, own a migration history. This detour uses neither, stated as a rule: **the lesson-011 runner owns the schema in both detours.** The `Table` objects and mapped classes are descriptions checked against `migrations/001`/`002` (014a's check); `create_all` appears nowhere in app code, so starting the app can never mutate a production schema behind anyone's back. If a real project adopts SQLAlchemy as its main track, Alembic is the usual companion — that is a decision to make with the team, with the existing runner's history migrated deliberately, not a default to drift into.

## The Python in this lesson
<!-- bite: ab52b13d-8543-42f3-b78f-c876032b11c3 -->

1. **`Mapped[int]` + `mapped_column(...)`**: The declarative typing style: the annotation says the Python type, `mapped_column` says the database type and constraints. `relationship(back_populates=...)` wires the two-way navigation between `DishRow.orders` and `OrderRow.dish`.
2. **`async with session.begin():`**: The session transaction as a context manager — commits on clean exit, rolls back on exception. The ORM analogue of asyncpg's `conn.transaction()`, and the unit inside which `place_taking_portions` must live.
3. **`session.get(DishRow, dish_id)`**: Identity-map lookup by primary key: returns the tracked instance if this session already loaded it, else one `SELECT`. It is explicit fetching — unlike attribute access on an unloaded relationship, which async refuses.
4. **`await session.flush()`**: Writes pending changes to the database *inside* the transaction without committing, so generated ids and defaults appear on the objects. The ORM version uses it to get `order.id` before refresh.
5. **`text("... :quantity ...")` + a params dict**: Raw SQL with named binds. Names bind by key, so the order params appear in the dict is presentation; the order names appear *in the SQL* is what a reader audits against the statement.
6. **`result.scalars().unique().all()`**: `scalars()` gives the first column/entity from each row; `unique()` deduplicates after a join-style eager load can repeat parents; `all()` collects. With `selectinload` there are no joins, but the habit is harmless and protects the day you switch to `joinedload`.
7. **`selectinload(OrderRow.dish)`**: "Load `dish` for all these orders with one extra `WHERE id IN (...)` statement" — the batching that turns 51 into 2.

## Your project so far
<!-- bite: 1b2f8015-cf3c-4ba7-92e8-74573879dab8 -->

```text
mama-put/
└── app/
    ├── factory.py          ← lifespan builds the engine only now (pool retired in-detour);
    │                         dispose() on shutdown; SaMenu- and SaOrdersRepository wired
    ├── db/
    │   ├── pool.py         ← still the main track's; unused while the detour is active
    │   └── sqlalchemy.py   ← create_sessionmaker(), is_fk_violation()
    ├── menu/
    │   ├── sa_tables.py    ← Core dishes table (014a)
    │   └── sa_repository.py
    └── orders/
        ├── sa_tables.py    ← NEW: Core orders table mirroring migrations/002
        ├── sa_models.py    ← NEW: DishRow/OrderRow ORM classes with the relationship
        └── sa_repository.py ← NEW: place_taking_portions restored raw via text();
                                 counted eager/lazy demo method
```

## Common mistakes
<!-- bite: 9d31abbb-61dd-438a-9a2c-a6701197e7ea -->

1. **Believing the ORM version kept [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s guarantee because the tests pass.** The lost window is between the `get` and the flush; single-threaded tests never see it. The guarantee is a property of the statement, not of the test run.
2. **Touching `order.dish` without loading it.** In async SQLAlchemy that is `MissingGreenlet`, every time. `selectinload`/`joinedload` in the query, or an explicit fetch — never hope.
3. **Counting queries by feel.** Turn `echo` on, seed 50 orders, count lines. 51 statements for one screen is a finding, not a vibe.
4. **Calling `create_all` at startup "for convenience".** The runner owns the schema; startup that mutates it makes every deploy a migration nobody reviewed.
5. **Two descriptions drifting apart.** `sa_tables.py` and `sa_models.py` describe the same columns twice. The column-list check from 014a covers both, or the drift starts exactly here.

## Check your understanding
<!-- bite: 81731ff2-0055-4038-a3a9-d09e430ad6f8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1a179b9d" -->
   In the ORM version of `place_taking_portions`, a price PATCH commits between `session.get(DishRow, ...)` and the flush. What is charged?

   - [x] The price read at the `get` — the guarantee ("price at the moment of taking") is lost
   - [ ] The new price, because the flush re-reads the row
   - [ ] Nothing; the transaction is refused
   - [ ] The price is irrelevant because portions are locked

   <details><summary>Answer</summary>

   `price` was captured from the loaded object at read time; the flush only writes the changed `portions_left`. The asyncpg version had no window because one guarded `UPDATE ... RETURNING` read-and-took atomically — which is what the `text()` restoration reinstates.

   </details>

2. <!-- q: exact id="07a2c443" answer="2" accept="two" -->
   Over 50 seeded orders, how many statements does the `selectinload` version send to list each order with its dish's name?

   <details><summary>Answer</summary>

   2: one for the orders, one batched `WHERE id IN (...)` for all their dishes. The per-order loop sends 51 (1 + 50).

   </details>

3. <!-- q: mcq id="4933f27c" -->
   In the loop version, why fetch each dish with `session.get(DishRow, order.dish_id)` instead of reading `order.dish.name`?

   - [x] Attribute access on an unloaded relationship would lazy-load, which async SQLAlchemy refuses (`MissingGreenlet`); the explicit get is legal but sends a query per order
   - [ ] `order.dish` doesn't exist on ORM objects
   - [ ] `session.get` is faster than attribute access
   - [ ] Relationships only work after commit

   <details><summary>Answer</summary>

   Lazy loading needs implicit I/O inside your coroutine; async SQLAlchemy forbids it outright. The explicit loop compiles and runs — at 51 statements — which is why `selectinload` is the real fix, not the loop.

   </details>

4. <!-- q: open id="02caae65" -->
   Why does the `text()` restoration bind `:quantity` twice in the SQL text (in `SET` and in `WHERE`) from one dict entry?

   <details><summary>Answer</summary>

   Named binds reference by name, not by position: `:quantity` in the text is filled from `params["quantity"]` wherever it appears. The dict has one `quantity` (and one `dish_id`); the statement repeats the name, and the server receives one value for both mentions.

   </details>

5. <!-- q: mcq id="38d76913" -->
   Who owns the schema migrations after this detour, and what never appears in app code?

   - [x] [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|Lesson 011]]'s runner still owns them; `create_all` never runs at startup
   - [ ] SQLAlchemy owns them via `create_all` on startup
   - [ ] Alembic, automatically adopted with SQLAlchemy
   - [ ] Nobody; the models are the schema

   <details><summary>Answer</summary>

   The hand-written runner from Data with PostgreSQL 1, in both detours, stated as the rule. Models here are descriptions checked against the migration files; a startup that creates tables would mutate production schema unreviewed.

   </details>

## Practice
<!-- bite: 0b852072-8476-45ca-85a5-4ede26244b1d -->

1. Seed 50 orders in the database with one SQL statement (`INSERT INTO orders (dish_id, quantity, total_naira) SELECT 1 + (g % 3), 1, 1500 FROM generate_series(1, 50) g;` in `psql`), then run a scratch script calling `list_with_dish_names(eager=True)` and `list_with_dish_names(eager=False)` with `echo=True`, counting printed statements for each.
2. Reproduce the lost guarantee once: in a scratch script, open two sessions; in session A read the dish price and pause (a breakpoint or `asyncio.sleep`); in session B patch the price and commit; let A finish placing the order with the ORM version and print the charged total. Then repeat against the `text()` version and compare.
3. Run the last-plate walk from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]] against the switched app (two parallel orders for 1 portion).

**Done when** the eager count prints 2 statements and the loop prints 51 with identical output, the ORM version demonstrably charges the stale price while the `text()` version charges the new one, and the parallel last-plate walk still gives exactly one 201.

## Before moving on
<!-- bite: 250472b8-8719-400c-bd55-414637cfa16d -->

Orders now run on SQLAlchemy too — Core where it counts, ORM where it's plain, raw `text()` where a guarantee lives — behind the same protocol, with migrations still owned by `scripts/migrate.py`. The detour's claim is intact: switch the repositories, keep everything above them.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/014c-tortoise-1-the-menu-store|Optional 014c: Tortoise 1]]. **Next (main track, anytime):** [[backend/frameworks/fastapi/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 5fdcab49-1842-4482-9184-86bc7717b52a -->

- [[backend/frameworks/fastapi/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|Previous: Optional 014a — SQLAlchemy 1]]
- [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the guarantee this lesson loses the ORM way and restores the raw way
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — the count behind Step 4

## About this lesson
<!-- bite: 708b69f2-e904-47a5-a4c3-0a06077def57 -->

- **Not run yet:** written from the Axum SeaORM detour's shape (ORM version first, guarantee lost, raw restoration, counted relations, migration ownership restated) in SQLAlchemy async idiom, and not run. Live-check risks: `Mapped`/`mapped_column`/`relationship` signatures in the installed SQLAlchemy, `session.get` identity-map behaviour, `text()` named-bind rendering for asyncpg (`$n` translation), `selectinload` statement counts with `echo`, and the duplicated Core/ORM table descriptions drifting if edited carelessly.
- **Level:** Intermediate, optional. Optional lesson 014b in [[backend/frameworks/fastapi/index|FastAPI]], taken after Optional 014a; the main track continues at 015 with asyncpg. Written against SQLAlchemy 2.x async and PostgreSQL 17.
