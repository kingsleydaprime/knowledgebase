---
id: 1fa5755b-f80d-42e8-9908-241e394b4c2c
---

# Optional 014d: Peewee 2: Orders, Relations and Raw SQL

**Orders on Peewee are the second storekeeper behind `OrdersRepository`, built ActiveRecord style on Peewee models.**

## Before you start
<!-- bite: e1be6a38-5afe-4ff7-a9a2-f66b314f8fe1 -->

You should have the bound proxy, the `Dish` model and `PeeweeMenuRepository` from [[backend/frameworks/flask/02-the-core-backend/014c-peewee-1-the-menu-store|Optional 014c: Peewee 1]].

After this lesson you will be able to:

1. Map the order model and its dish foreign key, keeping instances inside the repository.
2. Restore the last-plate guarantee with one raw guarded `UPDATE` inside `db.atomic()`, where the naive model decrement loses it.
3. Count relation loads: lazy per-order queries versus `prefetch`'s two statements.

## What orders on Peewee are
<!-- bite: c8155e38-9574-4972-85b2-2a75ebbd00e8 -->

The menu moved behind its protocol without a session in sight. Now orders: a foreign key to traverse, a last plate to protect inside `atomic()`, and queries to count with `prefetch`. Same guarantees as 014b, third machinery. It has an `Order` model with a `ForeignKeyField` to `Dish`, classmethod queries, and — for the one method that must be a single statement — a drop to `db.execute_sql` inside `db.atomic()`. No session transaction to open, no unit of work to flush: the block *is* the transaction.

This is part 2 of 2 on the Peewee detour, and the last of the ORM arc. Everything below the protocols has now been built three ways; the protocols never changed.

## Where we stopped
<!-- bite: b420c607-b3c8-4a7a-98e7-329044f1ee6c -->

014c left `PeeweeMenuRepository` serving dishes through thread-local connections, the proxy bound in `create_app()`, foreign keys bridged to our 409. The orders side still runs Data with PostgreSQL 3's psycopg repository. This lesson rebuilds it ActiveRecord-style, breaks it the obvious way, and restores the guarantee with raw SQL — the hybrid pattern, third verse.

## Terms used in this lesson
<!-- bite: 2c2c5b0b-b80f-4e55-ad49-0df125b4d14b -->

1. **Atomic block**: This is Peewee's transaction context manager, `with db.atomic():`. Clean exit commits; an exception rolls back. Nested uses become savepoints, which this subject doesn't need.
2. **ForeignKeyField**: This is the field that points one model at another's primary key. `order.dish` follows it (lazily, one query on first touch); `order.dish_id` is the raw key.
3. **Prefetch**: This is Peewee's eager loader: run the base query, then one `IN` query for all referenced rows, and stitch them in memory. Two statements where lazy access pays one per order.
4. **Raw query cursor**: This is what `db.execute_sql(sql, params)` returns: a DB-API cursor over *your* statement, `%s` binds and all. `rowcount` and `fetchone()` on it are how the guarded update reports its verdict.

## Step 1: the order model
<!-- bite: 220de539-9455-48ee-9e87-fc75b3953081 -->

`app/orders/peewee_models.py`, mirroring `002_create_orders.sql` (throwaway-check it as in 014c before trusting it):

```python
from peewee import DateTimeField, ForeignKeyField, IntegerField, Model, TextField

from app.db.peewee_database import db
from app.menu.peewee_models import Dish


class Order(Model):
    dish = ForeignKeyField(Dish, field="id")
    quantity = IntegerField()
    total_naira = IntegerField()
    status = TextField(default="pending")
    created_at = DateTimeField()

    class Meta:
        database = db
        table_name = "orders"
```

`to_order` maps at the boundary, as everywhere in this arc:

```python
def to_order(order: Order) -> dict:
    return {
        "id": order.id,
        "dish_id": order.dish_id,
        "quantity": order.quantity,
        "total_naira": order.total_naira,
        "status": order.status,
        "created_at": order.created_at,
    }
```

## Step 2: the naive version, losing the guarantee (again)
<!-- bite: 7aa395aa-336d-44d0-8b11-6872b3932b50 -->

```python
def place_taking_portions_naive(dish_id, quantity):
    dish = Dish.get_or_none(Dish.id == dish_id)
    if dish is None or not dish.available or dish.portions_left < quantity:
        return None
    dish.portions_left -= quantity
    dish.save()
    order = Order.create(
        dish=dish_id, quantity=quantity, total_naira=dish.price_naira * quantity
    )
    return to_order(order)
```

Same shape, third costume: read the dish, check in Python, write the decremented total back, insert. Two threads both read 1 portion, both pass, both `save()` a 0, both insert. Two orders, one plate. Peewee didn't break anything — the read-modify-write *pattern* is the bug, in raw SQL (pre-013), in SQLAlchemy (014b), and here. The dish row also isn't locked by the read, and `save()` writes all loaded fields, so a concurrent price change can be overwritten by the stale snapshot too. ActiveRecord makes this especially easy to write by accident, because `dish.portions_left -= quantity` *feels* like arithmetic on a number, not a race on a row.

## Step 3: restore it with atomic() + raw SQL
<!-- bite: b0407941-5a93-41bd-bffe-69202c7375ae -->

```python
def place_taking_portions(self, dish_id, quantity):
    with db.atomic():
        cursor = db.execute_sql(
            """
            UPDATE dishes
               SET portions_left = portions_left - %s
             WHERE id = %s AND available AND portions_left >= %s
            RETURNING price_naira
            """,
            [quantity, dish_id, quantity],
        )
        taken = cursor.fetchone()
        if taken is None:
            return None

        order = Order.create(
            dish=dish_id, quantity=quantity, total_naira=taken[0] * quantity
        )
        return to_order(order)
```

![Peewee restores the last-plate guarantee inside db.atomic(): one raw guarded UPDATE takes portions only if enough remain, then the order insert runs in the same transaction; a miss rolls back and the service raises not-enough-portions](../../../images/fl-peewee-atomic.svg)

1. **`db.atomic()` is the transaction.** Clean exit commits both statements; the early `return None` on a miss commits an empty transaction (nothing written — harmless, as in 014b).
2. **`execute_sql` with `%s` binds** is the escape hatch: your statement, parameters bound separately, `RETURNING` giving the price row exactly as psycopg did. [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Lesson 012]]'s rule — values bound, never pasted — holds verbatim.
3. **The guard is Postgres's row lock plus the `WHERE`**, identical to 013/014b. Verified in scratch with ten threads on a 1-portion dish: exactly one `Order.create` survives, nine return `None`.
4. **The insert after the guard is plain ORM work** (`Order.create`), inside the same `atomic()` block — the hybrid line drawn exactly where the guarantee lives.

## Step 4: counting the relation load
<!-- bite: bbc5b0da-44de-43b5-af14-8654d990eb35 -->

The kitchen list again: 50 orders, each with its dish's name. Peewee's foreign key loads lazily on first touch *per instance* — there is no identity map to save you when dishes differ — and `prefetch` batches:

```python
def list_with_dishes(self):
    orders = prefetch(Order.select().order_by(Order.id), Dish)
    return [(to_order(order), order.dish.name) for order in orders]
```

| Shape | Statements (50 orders, 50 dishes) |
|---|---|
| lazy (`order.dish` in a loop) | **51** — 1 orders query + 1 dish query per order |
| `prefetch(...)` | **2** — orders, then one `WHERE id IN (...)` for all dishes |

![Peewee bind: a DatabaseProxy created unbound, models pointing at it, create_app binding real Postgres settings once, and Dish.select() staying lazy until iterated — the same two-statement prefetch counted here](../../../images/fl-peewee-bind.svg)

Counting in Peewee is logging: enable the `peewee` logger (or wrap `db.execute_sql`) and count executed statements per shape, in development, exactly the habit from 014. These numbers were reproduced in scratch while writing (100-order seed: 100 lazy dish loads, 2 prefetch statements; the 50-order demo above is the same arithmetic at lesson scale).

One asymmetry with SQLAlchemy worth naming: there is no `joinedload` equivalent needed here — an explicit `.join(Dish)` select is one statement for many-to-one, at the cost of assembling rows yourself. `prefetch` is the two-statement default because it returns model instances directly.

## Step 5: the rest of the orders repository
<!-- bite: b9e764a6-0d90-4696-994c-70f0a46a2706 -->

`app/orders/peewee_repository.py`, completed — same protocol, same dicts:

```python
class PeeweeOrdersRepository:
    def place_taking_portions(self, dish_id, quantity):
        pass  # Step 3 above, verbatim

    def find_by_id(self, order_id):
        order = Order.get_or_none(Order.id == order_id)
        return to_order(order) if order is not None else None

    def update_status(self, order_id, status):
        order = Order.get_or_none(Order.id == order_id)
        if order is None:
            return None
        order.status = status
        order.save()
        return to_order(order)
```

**Migration ownership, restated as the rule (014's promise, Peewee pair):** `Dish.create_table()` / `db.create_tables(...)` appear in this subject only against throwaway check databases. The lesson-011 runner remains the schema's only owner on this branch too — the third machinery, the same rule.

## The Python in this lesson
<!-- bite: 6dd1a579-f4e2-4781-a455-859b5402ed30 -->

1. **`with db.atomic():`**: Opens a transaction on this thread's connection; commits on clean exit, rolls back on exception. There is no session to begin or expire — the block boundary *is* the lifecycle.
2. **`db.execute_sql(sql, params)`**: Runs your statement with bound parameters and returns a cursor. With `RETURNING`, `fetchone()` yields the price row; without it, `cursor.rowcount` counts affected rows. Same DB-API shape as psycopg, called through Peewee's database object.
3. **`order.dish` vs `order.dish_id`**: The first is the related model (lazy-loaded on first touch, then cached *on that instance*); the second is the plain key, free. Templates and loops reach for the first reflexively — which is where the 51 comes from.
4. **`prefetch(Order.select()..., Dish)`**: Runs the orders query, collects their dish ids, runs one `IN` query for the dishes, and attaches them. Two statements, instances ready.
5. **`Order.create(dish=dish_id, ...)`**: ActiveRecord insert: builds the instance and `INSERT`s it in one call. Inside `atomic()` it joins the raw update's transaction because both run on the same thread-local connection.

## Your project so far
<!-- bite: 51a80e1e-2d97-4a35-809e-20ea0e39bb24 -->

```text
mama-put/
└── app/
    ├── db/
    │   └── peewee_database.py     ← db proxy + init_peewee (unchanged from 014c)
    ├── menu/
    │   ├── peewee_models.py
    │   └── peewee_repository.py
    └── orders/
        ├── peewee_models.py       ← NEW: Order ActiveRecord model, mirror of 002
        └── peewee_repository.py   ← NEW: atomic() guarded place, find/update, list_with_dishes (prefetch)
    migrations/ · scripts/          ← unchanged: the runner still owns the schema
```

## Common mistakes
<!-- bite: 1f41eb40-589a-4b65-b69d-cda0e77f7e18 -->

1. **Read-modify-write through the model.** `dish.portions_left -= q; dish.save()` is the race in ActiveRecord clothing. One guarded statement inside `atomic()`, or it didn't happen safely.
2. **Touching `order.dish` in a loop uncounted.** Lazy is legal here; 51 statements is the price tag. `prefetch` when the list displays names.
3. **Pasting values into `execute_sql`.** `%s` binds, always — the escape hatch keeps [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s lock.
4. **Assuming a second thread shares your instance cache.** Peewee caches the loaded dish *on that order instance* only. Another order object loads it again. Count accordingly.
5. **Calling `create_tables` in the app factory.** Throwaway databases only; the runner owns the schema (014's rule, third pair, same words).

## Check your understanding
<!-- bite: 862941a4-86af-4c2f-abb0-993c592947cc -->

Try each one before you open the answer.

1. <!-- q: mcq id="fa498ad6" -->
   Two threads run the naive Peewee `place_taking_portions` against a 1-portion dish. What happens?

   - [x] Both read 1 portion, both save 0, both insert: two orders for one plate — the read-modify-write pattern is the bug, in any ORM's clothes
   - [ ] The second `save()` fails on the CHECK constraint
   - [ ] `atomic()` serialises the two reads
   - [ ] Thread-local connections make reads atomic

   <details><summary>Answer</summary>

   Nothing raises: both write the absolute value 0 (never negative, so no CHECK fires) and both insert. The restored version makes look-and-take one statement whose `WHERE` Postgres re-checks under the row lock.

   </details>

2. <!-- q: exact id="1d8774aa" answer="51" -->
   A kitchen list loads 50 orders (50 different dishes) with `Order.select()`, then reads `order.dish.name` for each without `prefetch`. How many statements run in total?

   <details><summary>Answer</summary>

   51: one for the orders, one lazy dish load per order instance. `prefetch` batches the dishes into a single `IN` query: 2 statements total.

   </details>

3. <!-- q: mcq id="6666b1f4" -->
   Why does the restored version put the raw `UPDATE` *and* `Order.create` inside one `with db.atomic():` block?

   - [x] So portions-taken and order-written commit or roll back together, on the one thread-local connection the transaction exists on
   - [ ] Because `execute_sql` only works inside atomic blocks
   - [ ] To make `Order.create` faster
   - [ ] Because Peewee requires atomic for raw SQL

   <details><summary>Answer</summary>

   Atomicity is the point: if the insert failed after the update outside a transaction, a portion would vanish with no order. One connection, one transaction, both statements — the same shape as psycopg's `conn.transaction()` in [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]].

   </details>

4. <!-- q: open id="4103a6aa" -->
   In the guarded `execute_sql`, the code checks `cursor.fetchone()` after the `UPDATE ... RETURNING`. Why is that check — not a prior `SELECT` — the authority on whether portions were taken?

   <details><summary>Answer</summary>

   The `UPDATE` itself re-evaluates `portions_left >= %s` under the row lock against the latest committed value. A row comes back only if the take actually happened; a prior `SELECT` would be the stale read that caused the race. No row back means someone else took the last portions while this statement waited.

   </details>

5. <!-- q: gap id="3da642dc" answers="prefetch" -->
   To load orders and their dishes in 2 statements instead of 51, wrap the queryset in Peewee's `___(orders_qs, Dish)`.

   <details><summary>Answer</summary>

   `prefetch`. It runs the orders query, collects the dish ids, runs one `IN` query, and attaches each dish to its order instance.

   </details>

6. <!-- q: mcq id="238d8294" -->
   Who owns the schema on the Peewee branch?

   - [x] [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|Lesson 011]]'s migration runner — Peewee models mirror it and are checked on throwaway databases; `create_tables` never runs against the real database
   - [ ] Peewee, via `create_tables()` in `init_peewee`
   - [ ] The models, since they save themselves
   - [ ] Whichever file changed last

   <details><summary>Answer</summary>

   One schema, one history — the rule from 014, kept for the third machinery in a row. The detour proves the protocols survive an ORM swap; it does not move schema ownership.

   </details>

## Practice
<!-- bite: 2d71104d-943c-452b-af3a-5ecab86e81b7 -->

1. In a scratch script with the proxy bound, enable `peewee` logging, run the lazy kitchen list over your seeded orders, and count the statements; then run it with `prefetch` and count again.
2. Run ten threads through the restored `place_taking_portions` against a 1-portion dish and count successes.

**Done when** the lazy count is one-per-order and `prefetch` prints 2 statements for the whole list, and exactly one thread wins the plate.

## Before moving on
<!-- bite: 0f47a7f2-c973-4927-8ef7-7a1856eb4734 -->

Orders now run on Peewee behind the same protocol: guarantee restored with raw SQL inside `atomic()`, relation counted and prefetched, migrations still owned by the runner. Three machineries — psycopg, SQLAlchemy, Peewee — one protocol, one service, one set of tests. That was the detour's whole claim, now built three times.

The main track returns to raw psycopg, where the remaining database problems are not about *which* library writes the SQL, but about what concurrent transactions do to each other.

**Next:** [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] (main track, whenever you're ready). The ORM detour may be revisited in any order; it changes nothing above the repositories.

## Related
<!-- bite: 20f32e45-d135-40ea-bdc7-f615c76bd193 -->

- [[backend/frameworks/flask/02-the-core-backend/014c-peewee-1-the-menu-store|Previous: Optional 014c]]
- [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] — the spectrum, and why Tortoise is not this subject's second pair
- [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the raw guarded update restored here through `execute_sql`

## About this lesson
<!-- bite: 5027259a-18ed-4d12-9c10-60935527e060 -->

- **Not run yet:** written from the second-pair detour pattern in [[backend/frameworks/fastapi/02-the-core-backend/014d-tortoise-2-orders-relations-and-raw-sql|the FastAPI subject]] in Peewee idiom, and verified in scratch while writing against Peewee 4.5.3 on a scratch Postgres: lazy FK access costing one statement per order instance, `prefetch` at 2 statements, and the `atomic()` + raw guarded update admitting exactly 1 of 10 threads. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Intermediate, optional. Optional lesson 014d in [[backend/frameworks/flask/index|Flask]], taken after [[backend/frameworks/flask/02-the-core-backend/014c-peewee-1-the-menu-store|Optional 014c]]; the main track continues at 015 with psycopg. Migration ownership stays with [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner.
