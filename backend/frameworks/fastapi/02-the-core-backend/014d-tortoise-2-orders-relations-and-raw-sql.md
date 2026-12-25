---
id: ca6b15fd-43e2-4582-9041-b84b3d81606d
---

# Optional 014d: Tortoise 2 — Orders, Relations and Raw SQL

**The Tortoise orders store is the same `OrdersRepository` protocol implemented on Tortoise models.**

## Before you start
<!-- bite: ffbb5741-e641-4df0-b37f-8bc2cdd844e0 -->

You should have `app/menu/tortoise_models.py` and `TortoiseMenuRepository` from [[backend/frameworks/fastapi/02-the-core-backend/014c-tortoise-1-the-menu-store|Optional 014c: Tortoise 1]], initialised in the lifespan with only the `"menu"` module registered.

This lesson is **optional** (014d of 5, the last). The main track continues at Transactions and Isolation 1 with asyncpg.

After this lesson you will be able to:

1. Model the orders→dish relation as a Tortoise `ForeignKeyField`, checked against `migrations/002`.
2. Implement `place_taking_portions` the ActiveRecord way — and name the guarantee from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]] it loses.
3. Restore the guarantee with one guarded raw `UPDATE` on the transaction connection, inside `in_transaction`.
4. Count eager (`prefetch_related`: 2 statements) vs per-order fetching (51 over 50 orders), and say who owns migrations when the dust settles.

## What the Tortoise orders store is
<!-- bite: 66910433-c90a-4d8d-bec9-146debb57bb4 -->

Orders on Tortoise: the foreign key as a fetched relation, the last-plate guarantee lost the ActiveRecord way and restored raw inside `in_transaction`, and the counted queries that decide whether the easy code is fast enough. It has an `Order` model with a real foreign key to `Dish`, a transaction from `tortoise.transactions.in_transaction`, and one raw guarded statement where ActiveRecord's read-modify-write cannot keep [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s price guarantee. Above it, nothing changes — again.

## Where we stopped
<!-- bite: b75c5c21-a12d-4e96-92eb-e93a6ebf1c75 -->

014c left the menu on Tortoise, orders still on the previous track's store, `Tortoise.init` holding only the `"menu"` module. This lesson adds the orders model, registers it, and faces the last plate in Tortoise's idiom.

## Step 1: the orders model, with its foreign key
<!-- bite: dff024f2-615b-4e42-80a7-71e3cf863aa3 -->

`app/orders/tortoise_models.py`:

```python
from tortoise import fields
from tortoise.models import Model


class Order(Model):
    id = fields.BigIntField(pk=True)
    dish = fields.ForeignKeyField("menu.Dish", related_name="orders", db_column="dish_id")
    quantity = fields.IntField()
    total_naira = fields.IntField()
    status = fields.CharField(max_length=20, default="pending")
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "orders"
```

Three things to read slowly:

1. **`"menu.Dish"`** is the app label from `Tortoise.init`'s modules dict plus the class name — Tortoise needs both to resolve the relation.
2. **`db_column="dish_id"`** says the physical column keeps the migration's name, while Python code gets the relation object as `order.dish` and the raw id as `order.dish_id`.
3. **`related_name="orders"`** is the reverse side: from a dish instance, `dish.orders` is its orders queryset. Naming both sides is what makes `prefetch_related` work in Step 4.

Check it against `migrations/002_create_orders.sql` as in 014c (printed field/column map vs the file; the foreign key's target table and column included). Then register the module in the lifespan — now the dict has both apps:

```python
await Tortoise.init(
    db_url=os.environ["DATABASE_URL"],
    modules={
        "menu": ["app.menu.tortoise_models"],
        "orders": ["app.orders.tortoise_models"],
    },
)
```

## Step 2: the orders store, the ActiveRecord way
<!-- bite: f97ff74d-823c-40ef-9154-8d3f62d211c5 -->

`app/orders/tortoise_repository.py`, first version — pure Tortoise:

```python
from tortoise.transactions import in_transaction

from app.menu.tortoise_models import Dish as DishModel
from app.orders.tortoise_models import Order as OrderModel
from app.orders.models import Order

def to_order(model: OrderModel) -> Order:
    return Order(
        id=model.id,
        dish_id=model.dish_id,
        quantity=model.quantity,
        total_naira=model.total_naira,
        status=model.status,
        created_at=model.created_at,
    )

class TortoiseOrdersRepository:
    async def place_taking_portions(self, dish_id: int, quantity: int) -> Order | None:
        async with in_transaction("default") as tx:
            dish = await DishModel.get_or_none(id=dish_id, using_db=tx)
            if dish is None or not dish.available or dish.portions_left < quantity:
                return None
            price = dish.price_naira
            dish.portions_left -= quantity
            await dish.save(using_db=tx)
            order = await OrderModel.create(
                dish_id=dish_id,
                quantity=quantity,
                total_naira=price * quantity,
                using_db=tx,
            )
            return to_order(order)

    async def find_by_id(self, order_id: int) -> Order | None:
        order = await OrderModel.get_or_none(id=order_id)
        return to_order(order) if order is not None else None

    async def update_status(self, order_id: int, status: str) -> Order | None:
        order = await OrderModel.get_or_none(id=order_id)
        if order is None:
            return None
        order.status = status
        await order.save()
        return to_order(order)
```

It reads beautifully. It also has exactly the hole Optional 014b found in SQLAlchemy's ORM version, in ActiveRecord dress: `price` is read at the `get`, the decrement saves later, and a price PATCH committing in between is charged at the stale price. The transaction makes the two writes atomic together; it does not make read-and-take one act.

## Step 3: restore the guarantee, raw, inside the transaction
<!-- bite: ed87edc4-a4b5-41f2-adaf-0492e4bb2193 -->

Replace the body of `place_taking_portions` — same transaction, same protocol, one statement doing the look-and-take:

```python
from tortoise import connections

async def place_taking_portions(self, dish_id: int, quantity: int) -> Order | None:
    async with in_transaction("default") as tx:
        rows = await tx.execute_query_dict(
            """UPDATE dishes
                  SET portions_left = portions_left - $2
                WHERE id = $1 AND available AND portions_left >= $2
                RETURNING price_naira""",
            [dish_id, quantity],
        )
        if not rows:
            return None
        order = await OrderModel.create(
            dish_id=dish_id,
            quantity=quantity,
            total_naira=rows[0]["price_naira"] * quantity,
            using_db=tx,
        )
        return to_order(order)
```

Read the moving parts:

1. **`in_transaction("default")`** is Tortoise's transaction context manager: clean exit commits, any exception rolls back — the analogue of asyncpg's `conn.transaction()` and `session.begin()`, third dialect of the same idea in one subject.
2. **`tx.execute_query_dict(sql, params)`** runs raw SQL on the *transaction's* connection with `$n` placeholders sent separately — the escape hatch, parameterised exactly as [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|lesson 012]] requires. It returns a list of dicts; an empty list means the guarded `UPDATE` matched nothing, which is the "too late" signal, same as asyncpg's `fetchrow` returning `None`.
3. **The `INSERT` still goes through the model** (`Order.create(..., using_db=tx)`) because nothing about it needs a guarantee the ORM can't keep — the hybrid line drawn per statement, as in 014b.

(The exact raw-query entry point on a transaction proxy is the most version-mobile name in this lesson — check it against your installed Tortoise first on the live run; the shape "raw parameterised statement on the transaction connection" is the contract.)

Swap the lifespan's orders line to `create_orders_service(TortoiseOrdersRepository(), menu_service)` and the detour is complete: both stores on Tortoise, migrations still the runner's, services untouched.

## Step 4: orders with their dishes, counted
<!-- bite: 009456bd-aadd-42bc-8155-f1e66e62d444 -->

Same kitchen question as 014b, Tortoise dialect. A demonstration method (not part of the protocol):

```python
async def list_with_dish_names(self, eager: bool) -> list[tuple[int, str]]:
    if eager:
        orders = await OrderModel.all().limit(50).prefetch_related("dish")
        return [(order.id, order.dish.name) for order in orders]

    orders = await OrderModel.all().limit(50)
    pairs = []
    for order in orders:
        await order.fetch_related("dish")       # one query per order
        pairs.append((order.id, order.dish.name))
    return pairs
```

With the db_client logger on and 50 seeded orders: eager sends **2** statements (orders, then one batched dish fetch for all their ids); the loop sends **51**. Unlike SQLAlchemy's async, Tortoise will happily lazy-fetch (`fetch_related` is explicit and legal) — the trap here is not an exception but a silently expensive page. The counting habit is the same either way, and it is the whole lesson of [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] wearing a third costume.

![Counted queries over 50 orders: prefetch_related fetches orders then all their dishes in 2 statements, while fetching each dish in a loop sends 1 plus 50 statements](../../../images/fa-tortoise-counted.svg)

## Step 5: who owns migrations? Still the runner — final word
<!-- bite: 77ad09d3-d4a5-4c7d-b67a-47e6de1ba191 -->

Tortoise's companion migration tool is `aerich`; SQLAlchemy's is Alembic. This detour adopts neither, for the same stated rule in both pairs: **[[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner owns the schema.** Models in `tortoise_models.py` mirror `migrations/001` and `002`, checked by eye and by the printed field map; `generate_schemas` is never called; aerich's history is never started against this database. If a real project standardised on Tortoise, adopting aerich would mean migrating the runner's recorded history deliberately — a planned cutover, not a side effect of installing a package. The detour's last word on ownership is the same as the SQLAlchemy pair's, because it was never really about the ORM: one owner, named out loud.

## The Python in this lesson
<!-- bite: 70b9c800-f39f-4041-be74-96abda7018a0 -->

1. **`fields.ForeignKeyField("menu.Dish", related_name="orders", db_column="dish_id")`**: The relation declaration. The string is resolved at `Tortoise.init` time against registered app labels; `db_column` keeps the physical column name from the migration while Python sees `dish` (object) and `dish_id` (raw key).
2. **`async with in_transaction("default") as tx:`**: Tortoise's transaction context manager for the named connection. Everything using `using_db=tx` inside joins it; anything without that argument runs outside it — forgetting `using_db` on one statement is the classic way to split a transaction in two.
3. **`tx.execute_query_dict(sql, params)`**: Raw SQL on the transaction connection, params bound as `$1`, `$2` separately — the escape hatch still parameterises. Returns dict rows, asyncpg-style.
4. **`await OrderModel.all().limit(50).prefetch_related("dish")`**: A queryset chain: `all()` → `limit` → `prefetch_related` (one extra batched query for the relation) → await executes. After it, `order.dish` is already loaded; touching it sends nothing.
5. **`await order.fetch_related("dish")`**: Loads one relation for one instance, one query. Legal, explicit, and — in a loop — the 51-statement page.
6. **`dish.save(using_db=tx)`**: ActiveRecord persistence with the transaction pinned. The ActiveRecord shape (fetch, mutate, save) is what Step 2 used and Step 3 replaced for the guarded take.

## Your project so far
<!-- bite: 02fb5dfb-c6c6-4c75-83fb-edf2daaeb629 -->

```text
mama-put/
└── app/
    ├── factory.py                ← lifespan inits Tortoise with menu + orders modules;
    │                                 both detour repositories wired; close_connections on shutdown
    ├── menu/
    │   ├── tortoise_models.py    ← Dish model (014c)
    │   └── tortoise_repository.py
    └── orders/
        ├── tortoise_models.py    ← NEW: Order model, ForeignKeyField("menu.Dish")
        └── tortoise_repository.py ← NEW: place_taking_portions restored raw in in_transaction;
                                     counted eager/lazy demo method
```

## Common mistakes
<!-- bite: 6413e07f-4451-4128-a6ba-6c6e3acffe35 -->

1. **Forgetting `using_db=tx` on one statement.** That statement runs outside the transaction on its own connection: the decrement commits even if the insert rolls back. In a transaction block, every call names the transaction.
2. **Believing ActiveRecord's save kept the guarantee because portions are right.** The portions were never the fragile part; the *price* was. Read-then-save charges the read-time price.
3. **Lazy `fetch_related` in a loop by default.** It works, quietly, 51 statements at a time. `prefetch_related` in the queryset is the habit; the logger is the witness.
4. **Reaching for aerich (or `generate_schemas`) mid-detour.** A second migration history starts the moment you do, describing the same tables the runner already owns. One owner, named out loud.
5. **Letting `OrderModel` instances leak upward.** `order.dish` on a leaked instance is a query waiting to happen in a service. `to_order` copies the six fields the API owns; the relation stays inside.

## Check your understanding
<!-- bite: 600645da-0004-4374-b8eb-e3e45021238c -->

Try each one before you open the answer.

1. <!-- q: mcq id="7e1e6dc1" -->
   In the ActiveRecord version, a price PATCH commits between `DishModel.get_or_none(...)` and `dish.save(...)`. What happens to the order's charge?

   - [x] It charges the price read at the `get` — the at-the-moment-of-taking guarantee is lost, though portions stay correct
   - [ ] The save re-reads the price, so the new price is charged
   - [ ] The transaction is refused with a serialization error
   - [ ] The order is not created

   <details><summary>Answer</summary>

   `price` was captured from the loaded instance; `save()` writes only the changed `portions_left`. The raw guarded `UPDATE ... RETURNING price_naira` has no such window because the take and the price read are one statement.

   </details>

2. <!-- q: exact id="1172ad18" answer="2" accept="two" -->
   Over 50 seeded orders, how many statements does the `prefetch_related("dish")` version send to list each order with its dish's name?

   <details><summary>Answer</summary>

   2: one for the orders, one batched fetch for all their dishes. The per-order `fetch_related` loop sends 51 (1 + 50).

   </details>

3. <!-- q: mcq id="d7b8f3fa" -->
   Inside `in_transaction`, `OrderModel.create(...)` is called *without* `using_db=tx`. What goes wrong?

   - [x] The insert runs outside the transaction on another connection: if anything later in the block fails and rolls back, the order exists with no portions taken
   - [ ] Tortoise refuses create without using_db
   - [ ] The insert is silently skipped
   - [ ] It uses the asyncpg pool instead

   <details><summary>Answer</summary>

   `using_db` pins the statement to the transaction's connection. Omit it and the statement autocommits independently — the atomicity the transaction exists for is gone, invisibly.

   </details>

4. <!-- q: open id="63a6f94b" -->
   Why does the raw restoration use `execute_query_dict` with `$1`/`$2` placeholders instead of interpolating the dish id into the SQL string?

   <details><summary>Answer</summary>

   The escape hatch still parameterises: `tx.execute_query_dict(sql, [dish_id, quantity])` sends SQL and values separately, so no value can become SQL — [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s rule inside the ORM's raw door. Interpolating would rebuild the injection the detour exists to avoid.

   </details>

5. <!-- q: mcq id="1f3d7da5" -->
   After both detour pairs, who owns Mama Put's schema migrations?

   - [x] [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|Lesson 011]]'s hand-written runner, in both pairs; neither Alembic nor aerich is adopted
   - [ ] Each ORM owns the migrations for the stores it serves
   - [ ] `generate_schemas` at startup
   - [ ] SQLAlchemy's Alembic, since it was built first

   <details><summary>Answer</summary>

   The runner, stated as the detour's rule in 014 and restated at each pair's end. Models mirror the migration files and are checked against them; adopting Alembic or aerich would be a deliberate, planned cutover of the recorded history.

   </details>

## Practice
<!-- bite: a7400014-ce56-4325-915e-3954884e7381 -->

1. Seed the same 50 orders as in SQLAlchemy 2's practice (`INSERT ... generate_series` in `psql`), then run a scratch script calling `list_with_dish_names(eager=True)` and `(eager=False)` with the db_client logger on, counting statements for each.
2. Reproduce the lost guarantee once: two sessions/transactions by hand — transaction A reads the dish (ActiveRecord version), transaction B patches the price and commits, A saves and creates the order; print the charged total. Repeat against the raw version.
3. Run the last-plate walk from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|lesson 013]] against the Tortoise-wired app (two parallel orders for 1 portion), and the dish-with-orders delete (409).

**Done when** eager counts 2 statements and the loop 51 with identical output, the ActiveRecord version demonstrably charges the stale price while the raw version charges the new one, and the parallel walk still gives exactly one 201.

## Before moving on
<!-- bite: 1d823149-bd9a-4f2c-b90e-8e0b2b5da09a -->

Both detours are done, and both proved the same sentence twice: swap the repositories behind their protocols, keep the services, routes, tests and migration runner, and lose nothing above the store except one guarantee you have to restore raw on purpose. You now have three ways to reach the same Postgres and the judgement to choose among them — which was the point of having a main track at all.

**Next:** (detour complete) [[backend/frameworks/fastapi/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] — the main track resumes on asyncpg, where the transaction work gets deeper.

## Related
<!-- bite: fa6071c8-039a-49f0-a68f-dfa8a6e1859d -->

- [[backend/frameworks/fastapi/02-the-core-backend/014c-tortoise-1-the-menu-store|Previous: Optional 014c — Tortoise 1]]
- [[backend/frameworks/fastapi/02-the-core-backend/014b-sqlalchemy-2-orders-relations-and-raw-sql|Optional 014b: SQLAlchemy 2]] — the same guarantee lost and restored, second dialect
- [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the asyncpg original both detours had to match

## About this lesson
<!-- bite: 19bd5e3e-f559-4170-b2d2-25d5be35836f -->

- **Not run yet:** written from the Axum detour shape (ORM version first, guarantee lost, raw restoration, counted relations, migration ownership restated) in Tortoise idiom, and not run. Live-check risks: `ForeignKeyField` app-label resolution, `in_transaction` + `using_db` pinning, `execute_query_dict` availability/shape on the transaction proxy in the installed Tortoise (first thing to verify), `prefetch_related` statement count with logging on, and `DishModel.get_or_none(..., using_db=tx)` argument acceptance.
- **Level:** Intermediate, optional. Optional lesson 014d in [[backend/frameworks/fastapi/index|FastAPI]], taken after Optional 014c; the main track continues at 015 with asyncpg. Written against Tortoise ORM (asyncpg backend) and PostgreSQL 17.
