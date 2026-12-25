---
id: 54c910ff-2d9b-404c-b1b5-0e7a80f70b2d
---

# Optional 014b: SQLAlchemy 2: Orders, Relations and Raw SQL

**Orders on SQLAlchemy are the second storekeeper behind `OrdersRepository`, built on SQLAlchemy models instead of hand-written SQL.**

## Before you start
<!-- bite: 919398e5-b6b5-4568-84d9-7240489612ce -->

You should have `db`, the checked `Dish` model and `SqlaMenuRepository` from [[backend/frameworks/flask/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|Optional 014a: SQLAlchemy 1]].

After this lesson you will be able to:

1. Map the order model and its dish relation, and keep model instances from leaking past the repository.
2. Show the naive ORM decrement losing the last-plate guarantee — then restore it with one guarded `text()` statement inside the session transaction.
3. Count statements for a relation load: lazy 51, `selectinload` 2, `joinedload` 1 — and say when the identity map changes the answer.

## What orders on SQLAlchemy are
<!-- bite: 9ca13286-af89-483d-948c-2b0bb68654a9 -->

The menu moved behind its protocol without the service noticing. Now orders: a relation to load, a last plate to protect, and queries to count. This is where the ORM earns its keep — and where you reach for the escape hatch without apology. This store has two new ingredients the menu didn't have: a **relationship** (each order points at a dish) and a **guarantee** (portions taken and order written happen together, exactly once). The relationship is where ORMs shine and where they quietly send 51 queries. The guarantee is where [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s raw SQL turns out to be irreplaceable without thought.

This is part 2 of 2 on the SQLAlchemy detour. Part 1 was plain CRUD; everything here is about the two hard parts.

## Where we stopped
<!-- bite: 14920df4-092a-4a00-8c79-860927398389 -->

014a left `SqlaMenuRepository` serving dishes through `db.session`, models checked against migrations, foreign keys bridged. The orders side still runs the psycopg `PgOrdersRepository` from Data with PostgreSQL 3 — pool-built, transaction-wrapped, race-proof. This lesson rebuilds it on the session, breaks it the obvious ORM way, and puts it back together the production way.

## Terms used in this lesson
<!-- bite: a0350813-351d-4fd4-a70c-c978a9d002a9 -->

1. **Relationship**: This is a mapped attribute that follows a foreign key for you: `order.dish` loads the dish row. It is a convenience with a query attached, which is why counting (below) follows it around.
2. **Unit of work**: This is the session's tracking of loaded objects: changes are flushed as `UPDATE`s on commit. Convenient for CRUD; treacherous for read-modify-write arithmetic, as the lost decrement below shows.
3. **Eager loading**: This is asking for related rows up front, in bulk: `selectinload` (a second query with `WHERE id IN (...)`) or `joinedload` (one `JOIN`). The opposite of lazy loading, chosen per query.
4. **Statement counter**: This is a `before_cursor_execute` event listener that counts every SQL statement the engine sends. It is how 014b's numbers stop being opinions.

## Step 1: the order model
<!-- bite: ca9676b8-b443-457f-b0fe-661bec168bb9 -->

`app/orders/models.py`, mirroring `002_create_orders.sql` the same way 014a mirrored `001` — throwaway-check it the same way before trusting it:

```python
from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import db


class Order(db.Model):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    dish_id: Mapped[int] = mapped_column(ForeignKey("dishes.id"))
    quantity: Mapped[int] = mapped_column(Integer)
    total_naira: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(Text, default="pending")
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=db.text("now()"))
    dish: Mapped["Dish"] = relationship(back_populates="orders")
```

And in `app/menu/models.py`, the other half of the pointing:

```python
    orders: Mapped[list["Order"]] = relationship(back_populates="dish")
```

`to_order` maps at the boundary, exactly as `to_dish` does — model instances never cross into services:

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

## Step 2: the naive version, losing the guarantee
<!-- bite: 2f6c7c43-ddb3-481a-9420-ae9a308f3794 -->

The obvious ORM translation of the last plate:

```python
def place_taking_portions_naive(dish_id, quantity):
    dish = db.session.get(Dish, dish_id)
    if dish is None or not dish.available or dish.portions_left < quantity:
        return None
    dish.portions_left = dish.portions_left - quantity      # read-modify-write via the unit of work
    order = Order(dish_id=dish_id, quantity=quantity,
                  total_naira=dish.price_naira * quantity)
    db.session.add(order)
    db.session.commit()
    return to_order(order)
```

Read it as the database experiences it: `SELECT` the dish (in *this* session), compute, `UPDATE dishes SET portions_left = %s` with the computed total, `INSERT` the order. Two threads, one portion: both `SELECT`s see 1, both compute 0, both `UPDATE` to 0, both `INSERT`. Two orders, one plate — the lost update from Transactions and Isolation 1, wearing ORM clothes. Nothing raised; the unit of work did exactly what it was told, twice, from two stale snapshots. (The `CHECK (portions_left >= 0)` doesn't save you: nobody ever writes a negative number. The loss is invisible in the columns.)

This is the honest centre of the lesson: **the ORM did not break the guarantee; the read-modify-write shape did** — the same shape that was already wrong in raw SQL before [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]] fixed it with one statement. SQLAlchemy's object layer makes the wrong shape *look* like the safe one (`dish.portions_left -= quantity` reads like arithmetic, not like a race).

## Step 3: restore it with the escape hatch
<!-- bite: fe0cccab-d1d7-4735-8c08-e8bbc5a35031 -->

The production pattern from 014: ORM for the plain work, `text()` for the query that must be one statement. Inside the session's transaction (`with db.session.begin():` commits on clean exit, rolls back on raise):

```python
from sqlalchemy import text


def place_taking_portions(self, dish_id, quantity):
    with db.session.begin():
        taken = db.session.execute(
            text(
                """
                UPDATE dishes
                   SET portions_left = portions_left - :q
                 WHERE id = :id AND available AND portions_left >= :q
                RETURNING price_naira
                """
            ),
            {"q": quantity, "id": dish_id},
        ).fetchone()
        if taken is None:
            return None

        order = Order(
            dish_id=dish_id,
            quantity=quantity,
            total_naira=taken[0] * quantity,
        )
        db.session.add(order)
        db.session.flush()
        return to_order(order)
```

Slow down for the parts that carry the guarantee:

1. **One statement does look-and-take**, byte-for-byte the SQL from Data with PostgreSQL 3, with named binds (`:q`, `:id`) instead of psycopg's `%s`. Bound, never pasted — [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s rule survives the ORM.
2. **The row lock is Postgres's**, taken by the `UPDATE` itself. A second thread's identical statement waits on the row, re-checks `portions_left >= :q` against the committed value, matches nothing, and `fetchone()` is `None`. Exactly one order per portion, verified with ten threads in this subject's scratch checks.
3. **`db.session.begin()` is the transaction boundary.** Returning `None` from inside the block commits an empty transaction (harmless — nothing was written). Raising rolls back both statements together: portions and order stand or fall together, as in 013.
4. **The price still comes from `RETURNING`** — the price at the moment of ordering, inside the transaction. The ORM insert afterwards is plain work, exactly where the hybrid line belongs.

Could Core's `update(Dish).where(...).values(portions_left=Dish.portions_left - q)` express the same statement without `text()`? Yes — one `UPDATE`, same lock semantics. `text()` is chosen here because it is *literally* [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s SQL: the guarantee you audited by hand is the guarantee you ship, and nobody has to wonder whether the expression builder emitted the `WHERE` you meant. That inspectability is the point of the escape hatch.

## Step 4: counting the relation load
<!-- bite: 17dd82b2-7477-499a-a7a8-3fcc011dd7de -->

The kitchen list wants each order with its dish's name. Three ways to ask, three statement counts — measured, not guessed. The counter is eight lines, registered on the engine inside an app context:

```python
from sqlalchemy import event

counter = {"n": 0}


@event.listens_for(db.engine, "before_cursor_execute")
def _count(conn, cursor, statement, parameters, context, executemany):
    counter["n"] += 1
```

Seed 50 dishes and one order apiece (50 *different* dishes — same-dish orders would be answered by the identity map, see below), then count each shape in its own fresh session (`db.session.remove()` between runs):

| Shape | Statements | Why |
|---|---|---|
| lazy (`order.dish` in a loop) | **51** | 1 for the orders + 1 `SELECT` per dish |
| `selectinload(Order.dish)` | **2** | orders, then one `WHERE dishes.id IN (...)` |
| `joinedload(Order.dish)` | **1** | a single `JOIN` |

![Counting statements for 50 orders with their dish names: lazy loading sends 51 statements, selectinload sends 2, joinedload sends 1 joined query; the demo uses 50 different dishes so the identity map cannot hide a load](../../../images/fl-counted-queries.svg)

```python
    def list_with_dishes(self):
        orders = db.session.scalars(
            db.select(Order)
            .order_by(Order.id)
            .options(selectinload(Order.dish))
        ).all()
        return [(to_order(order), order.dish.name) for order in orders]
```

Two honest wrinkles, both verified while writing:

1. **The identity map caveat.** If all 50 orders pointed at *one* dish, lazy loading costs 2 statements, not 51 — the first touch loads it, the other 49 find it tracked. The 51 figure is real for the demo's 50-dish shape and for any list where dishes differ per row. Count *your* query shape, not a slogan.
2. **`joinedload` returns duplicates without `.unique()`.** A join multiplies order rows (and scalar results need deduplication). `selectinload`'s two-batched-queries shape is usually the safer default for collections; `joinedload` shines for many-to-one like this one. Either way: count first, then choose.

Lazy loading is *allowed* here — sync Flask, no greenlet bridge, no `MissingGreenlet`. Allowed is not the same as free, and now you have the instrument to see the price.

## Step 5: the rest of the orders repository
<!-- bite: 0af0043f-fbe8-49eb-a1cf-b97364c84ca1 -->

`app/orders/sqla_repository.py`, completed — the same protocol, the same dicts:

```python
class SqlaOrdersRepository:
    def place_taking_portions(self, dish_id, quantity):
        pass  # Step 3 above, verbatim

    def find_by_id(self, order_id):
        order = db.session.get(Order, order_id)
        return to_order(order) if order is not None else None

    def update_status(self, order_id, status):
        order = db.session.get(Order, order_id)
        if order is None:
            return None
        order.status = status
        db.session.commit()
        return to_order(order)
```

`find_by_id` through `db.session.get` may be answered by the identity map with no query at all — fine here (same request, same session), surprising only if you expected a fresh read of a row another copy of the app just changed. That's session semantics, named plainly: within one request you see one consistent object graph.

**Migration ownership, restated as the rule (014's promise):** `app/db/database.py` never calls `db.create_all()` at startup, and no Alembic history starts here. The lesson-011 runner (`001`–`002`, and `004` when listing adds it) remains the only schema owner on this branch too; the models are checked against it (014a's throwaway ritual) and otherwise stay its mirrors.

## The Python in this lesson
<!-- bite: 8b1a26fc-2344-4ea7-ae61-c22ffa2a6fa8 -->

1. **`with db.session.begin():`**: The scoped session as a transaction context: commit on clean exit, rollback-and-reraise on exception. Returning early from inside commits whatever was flushed — which is safe here precisely because the miss path wrote nothing.
2. **`text("... :q ...")` with a params dict**: Named binds. SQLAlchemy sends values separately exactly as psycopg's `%s` does; the statement text never contains your data. Core `update()` expressions and `text()` binds are the two honest ways to build this statement; f-strings are neither.
3. **`result.rowcount` / `fetchone()` on the guarded update**: `RETURNING price_naira` gives the price row when the update matched; no row means the condition failed under the lock. The guarantee test is `taken is None`, never a pre-read.
4. **`selectinload(Order.dish)`**: "Load orders, then load all their dishes in one batched `IN` query and stitch them in memory." Two statements total, no duplicate parent rows — the eager shape that replaces 51 lazy ones.
5. **`@event.listens_for(db.engine, "before_cursor_execute")`**: A per-statement hook on the engine. Counting with it is how these lessons' numbers were produced — and how you'd catch a regression page in development.

## Your project so far
<!-- bite: e5c08c85-c88c-4fcb-82dc-3576c788d39e -->

```text
mama-put/
└── app/
    ├── db/
    │   └── database.py            ← db + init_database (unchanged from 014a)
    ├── menu/
    │   ├── models.py              ← Dish; gains the orders relationship backref
    │   └── sqla_repository.py
    └── orders/
        ├── models.py            ← NEW: Order mapped class + dish relationship
        └── sqla_repository.py   ← NEW: place_taking_portions (text() guard), find/update, list_with_dishes
    migrations/ · scripts/          ← unchanged: the runner still owns the schema
```

## Common mistakes
<!-- bite: 46aad323-929f-4d99-af1d-0772bea5e0e8 -->

1. **Read-modify-write through the model.** `dish.portions_left -= quantity; commit()` is the race in ORM clothing. One guarded statement, or it didn't happen safely.
2. **Lazy-loading in a loop without counting.** Sync Flask allows it; your database bill will notice before your tests do. Count with the listener.
3. **Quoting the “51” when the identity map applies.** One dish repeated 50 times lazy-loads in 2 statements. Count your shape.
4. **Forgetting `.unique()` care with `joinedload`** on collections — duplicates appear. `selectinload` avoids the whole class of problem for this query.
5. **Pasting values into `text()`.** Named binds or positional params, always. The escape hatch keeps [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s lock; f-strings pick it.
6. **Starting an Alembic history "while you're here".** Two schema owners drift. The runner owns it; models mirror it (014a's check).

## Check your understanding
<!-- bite: c21c58c1-94e4-464a-b02e-919025a0b9f3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="50e9b259" -->
   Two threads run the naive ORM decrement against a dish with 1 portion. What happens, and why doesn't the `CHECK (portions_left >= 0)` save either order?

   - [x] Both read 1, both write 0, both insert: two orders for one portion. Neither ever writes a negative number, so the CHECK never fires — the loss is in the arithmetic nobody rechecked
   - [ ] The second commit fails with the CHECK violation
   - [ ] The identity map serialises them into one decrement
   - [ ] The session lock makes the second read wait

   <details><summary>Answer</summary>

   Read-modify-write across two sessions is check-then-act again. The fix is [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s shape: one conditional `UPDATE`, where Postgres locks the row and the second statement re-evaluates the condition against the committed value.

   </details>

2. <!-- q: exact id="5f2a76e7" answer="51" -->
   A kitchen list loads 50 orders (50 different dishes) and then reads `order.dish.name` for each, with no eager loading. How many SQL statements run in total?

   <details><summary>Answer</summary>

   51: one for the orders, one per dish on first touch. `selectinload` makes it 2, `joinedload` makes it 1 — the counter listener in the lesson is how these numbers were measured.

   </details>

3. <!-- q: mcq id="2c85d614" -->
   The same list, but all 50 orders point at the *same* dish. Lazy loading now costs how many statements, and why?

   - [x] 2: the first touch loads the dish; the other 49 find it in the session's identity map
   - [ ] 51, always — counts never change
   - [ ] 1: lazy loading is disabled in one session
   - [ ] 100: each touch queries twice

   <details><summary>Answer</summary>

   The identity map is one object per primary key per session. Quoting "51" for a same-dish list would be wrong — count the shape you actually run.

   </details>

4. <!-- q: open id="4235f5b5" -->
   Why does the restored `place_taking_portions` use `text()` named binds instead of the ORM object decrement, when a Core `update()` expression could also emit one statement?

   <details><summary>Answer</summary>

   Both emit the same single guarded `UPDATE` with the same lock semantics. `text()` is chosen because it is literally [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s audited SQL — the guarantee you verified by hand is the statement you ship, with named binds keeping values out of the text. The point of the escape hatch is inspectability where it matters most.

   </details>

5. <!-- q: gap id="35783856" answers="selectinload" -->
   To load 50 orders and all their dishes in 2 statements (one for orders, one batched `IN` query), the option is `___(Order.dish)`.

   <details><summary>Answer</summary>

   `selectinload`. `joinedload` does it in 1 joined statement but can duplicate parent rows on collections; `selectinload` is the safer default shape.

   </details>

6. <!-- q: mcq id="5fd71bf7" -->
   Who owns the schema on this detour branch — the models or the migrations?

   - [x] The lesson-011 migration runner; models mirror it and are checked against it on throwaway databases, never the reverse
   - [ ] The models, via `db.create_all()` at startup
   - [ ] Alembic, started beside the runner
   - [ ] Whichever was edited most recently

   <details><summary>Answer</summary>

   One schema, one history. `create_all()` in these lessons only ever builds throwaway check databases. The moment two tools can change the schema, they will disagree about one that already shipped.

   </details>

## Practice
<!-- bite: 98de4ee4-552c-4d69-ac48-56db9a38aaa6 -->

1. Seed the 50-dish counted demo in a scratch script (inside `app.app_context()`), count lazy vs `selectinload` vs `joinedload` with the event listener, and print all three numbers.
2. Re-run the count with all 50 orders on *one* dish and explain the lazy number you get.
3. Run ten threads through the restored `place_taking_portions` against a 1-portion dish and count successes.

**Done when** the three counts print as 51 / 2 / 1 for the 50-dish shape, the same-dish lazy count is 2 with an explanation you can say out loud, and exactly one thread wins the plate.

## Before moving on
<!-- bite: 245933fb-60a2-415f-9e09-d47d301a6a51 -->

Orders now run on SQLAlchemy behind the same protocol: relation counted, guarantee restored with raw SQL inside the session transaction, migrations still owned by the runner. The service noticed nothing.

There is a second, lighter road to the same protocols — one with no session at all. That's the Peewee pair.

**Next:** [[backend/frameworks/flask/02-the-core-backend/014c-peewee-1-the-menu-store|Optional 014c: Peewee 1]]. **Next (main track, anytime):** [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 4cb2de91-41fa-4c77-8932-dcab00e2e3fa -->

- [[backend/frameworks/flask/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|Previous: Optional 014a]]
- [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the raw guarded update this lesson restores through `text()`
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — counting, in any framework

## About this lesson
<!-- bite: 4decd857-a1b4-4e71-8e14-62ad5b55c287 -->

- **Not run yet:** written from the SQLAlchemy detour pattern in [[backend/frameworks/fastapi/02-the-core-backend/014b-sqlalchemy-2-orders-relations-and-raw-sql|the FastAPI subject]] in Flask-SQLAlchemy idiom, and verified in scratch while writing against Flask-SQLAlchemy 3.1.1 / SQLAlchemy 2.1.10 on a scratch Postgres: counted statements 51 (lazy, 50 distinct dishes) / 2 / 1, identity-map dedupe on a repeated dish, the naive decrement's lost update under two threads, and the `text()` guarded update admitting exactly 1 of 10 threads. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Intermediate, optional. Optional lesson 014b in [[backend/frameworks/flask/index|Flask]], taken after [[backend/frameworks/flask/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|Optional 014a]]; the main track continues at 015 with psycopg. Migration ownership stays with [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner.
