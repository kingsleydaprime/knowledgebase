---
id: 4f1ddd98-417b-43fc-b59a-5565358e78a8
---

# Data with PostgreSQL 3: The Last Plate

**The last plate problem is two requests deciding from the same stale reading — and the fix is letting the database arbitrate with one conditional update inside one transaction.**

## Before you start
<!-- bite: abdb0e41-75e5-4fe5-a1a4-83f4faa8e43a -->

You should have the real menu repository from [[backend/frameworks/django/02-the-core-backend/012-data-with-postgres-2|012 — Data with PostgreSQL 2: The Pool and a Real Repository]]: dishes served from PostgreSQL with `portions_left` on every dict, the orders service from Errors 1 still over its in-memory repository, no orders route, pin at 7. You should be able to say which single line in `mama_put_api/wiring.py` swapped the menu store.

After this lesson you will be able to:

1. Show the race in read-check-write: two takers, one portion, two orders — each step reasonable, the outcome wrong.
2. Take portions with one conditional `UPDATE` guarded by `portions_left__gte`, inside `transaction.atomic()` with the order insert.
3. Grow the in-memory orders repository the same job, and rewrite `OrdersService.place` so the repository's guard is the authority.
4. Swap the orders repository in the composition root with one line, add the POST `/orders` route, and re-derive the pin as it moves 7 to 8.

## What the last plate is
<!-- bite: 54b0a8de-c5c6-4d91-b430-a3cbb93d1306 -->

The last plate is a race condition at the counter: one portion left in the pot, two orders arriving together. Each order, checked on its own, sees enough — the pot holds 1, the order wants 1 — and each proceeds. Together they sell one plate twice. The bug is not in any single check; it is in the gap between checking and writing, during which the world the check described stops being true. Closing the gap means the database decides atomically: decrement only if enough remains, in the same breath as inserting the order, both or neither.

## Think of it like this
<!-- bite: 5b580236-f18b-4524-8d24-941d5c5527bd -->

Think of the last piece of suya on the tray. Ada points at it; Bayo points at it; Mama looks at the tray, sees one piece, and — being human and fast — hands one to each before the tray can change. The tray now owes a piece that does not exist.

The fix Mama actually uses: she does not look and then decide. She takes the piece *conditionally* — hand moves only while a piece is there, in one motion — and writes the sale on the same slip. Whoever's hand lands first eats; the other hand closes on empty tray, and the slip in the other hand is never written.

**Where the picture stops working.** Hands in a kitchen are sequential; requests in a server are interleaved by threads and processes, and "one motion" needs a mechanism a database enforces even across two server copies. That mechanism is the conditional update: the guard and the decrement are a single statement, so there is no gap for another request to stand in.

## Where we stopped
<!-- bite: 77b15f31-92cf-4b7e-aee2-66a67687d167 -->

Orders run on `InMemoryOrdersRepository` with no route at all, and the menu's portions move only by PATCH. The orders service built in Errors 1 checks availability and creates the order — it knows nothing of portions, decrements nothing. A customer cannot place an order over HTTP yet, the pot count cannot be spent, and the naive way to connect them (read the dish, check the count, write the order, write the count back) is a race waiting for its first busy lunch.

## Terms used in the last plate
<!-- bite: d935e82e-5e7d-4240-b870-025aa0f51cda -->

1. **Race condition**: A race condition is a bug whose outcome depends on timing: two requests interleaving between a check and the write that relied on it. Works at quiet lunch, fails exactly when busy.
2. **Conditional update**: A conditional update is one `UPDATE` whose `WHERE` carries the condition the decision needs — update the row *only if* `portions_left` still covers the order. Zero rows matched means the condition failed; the database has already decided.
3. **Transaction**: A transaction is a group of statements that succeed or fail together: started, run, then committed to keep everything or rolled back to undo everything. Here: decrement and order insert, both or neither.
4. **`F()` expression**: `F("portions_left") - quantity` tells the ORM to compute from the column's current value in the database, not from a Python value read earlier. The arithmetic happens where the lock is.
5. **Friendly read**: The friendly read is the service's early lookup of the dish — for its price, its name, and a kind refusal message. It informs; it never authorises. The conditional update authorises.

## Choosing where the transaction lives, out loud
<!-- bite: ad2fb95d-cf0b-4f6d-8d96-e6a928d674de -->

Django offers the transaction boundary in two spellings, and the narrower one earns this job. A decorator — `@transaction.atomic` on `OrdersService.place` — would wrap the whole service method, friendly read included, pinning a database connection from the first lookup. The job that must be atomic is smaller: decrement-if-enough plus insert-order, both inside the orders repository, on one connection Django guarantees within the block. Transactions and Isolation 1 will need boundaries that span reads and writes across repositories and will argue for the wider spelling there, with `select_for_update` in hand. Here, the boundary sits at the job: `with transaction.atomic():` inside the repository method that performs it.

Is it odd that the *orders* repository updates the *dishes* table? A little, and it is a real trade-off, shared with the siblings. The alternative — a unit of work the service opens and hands connections through — is cleaner on paper and heavier in code: the service would know about database connections, against everything Structuring built. For one operation crossing two tables, keeping the transaction inside one repository method is simpler and common. Many cross-table jobs are the moment the unit of work earns its keep; one job is not that moment.

## Step 1: the naive shape, and its race
<!-- bite: a00a5f25-764f-4790-b1ef-e877602e2044 -->

Portrait of the obvious implementation, assembled from parts that already exist — the service reads the dish, checks the pot, creates the order, writes the count back from the value it read:

```python
# the naive shape — NOT the implementation; shown so its race can be named
dish = menu_service.get_dish(dish_id)              # both takers read portions_left = 1
if not dish["available"] or dish["portions_left"] < quantity:
    raise ...                                     # both pass: 1 >= 1
total = dish["price_naira"] * quantity
order = orders_repository.create(dish_id, quantity, total)   # both create
menu_repository.replace_dish(
    dish_id, {"portions_left": dish["portions_left"] - quantity}
)                                                 # both write 0
```

Trace it with one portion and two simultaneous takers: Ada reads 1, Bayo reads 1; both checks pass; both orders are created; both write `1 - 1 = 0`. Two orders, one plate, pot at 0 — and every individual step was correct. No exception fires, no constraint trips (0 is allowed), no log line looks wrong. That is what makes race conditions expensive: the system does everything it was told, in an order nobody chose.

**Done when** you can trace both takers through the portrait and name the exact gap — between the read and the final write — where the second taker stands.

## Step 2: the conditional update, with the insert in one transaction
<!-- bite: 0181f729-e1b0-468c-87e1-aa0c0ffe6240 -->

Append `PostgresOrdersRepository` to `orders/repositories.py`, with the mapping function beside it:

```python
from django.db import transaction
from django.db.models import F

from mama_put_api.errors import not_found, rule_broken
from menu.models import Dish
from orders.models import Order


def order_to_dict(order):
    return {
        "id": order.id,
        "dish_id": order.dish_id,
        "quantity": order.quantity,
        "total_naira": order.total_naira,
        "status": order.status,
    }


class PostgresOrdersRepository:
    def create(self, dish_id, quantity, total_naira):
        order = Order.objects.create(
            dish_id=dish_id, quantity=quantity, total_naira=total_naira, status="pending"
        )
        return order_to_dict(order)

    def find_by_id(self, order_id):
        order = Order.objects.filter(id=order_id).first()
        return None if order is None else order_to_dict(order)

    def list_all(self):
        return [order_to_dict(order) for order in Order.objects.order_by("id")]

    def create_taking_portions(self, dish_id, quantity, total_naira):
        with transaction.atomic():
            updated = (
                Dish.objects.filter(id=dish_id, available=True, portions_left__gte=quantity)
                .update(portions_left=F("portions_left") - quantity)
            )
            if updated == 0:
                dish = Dish.objects.filter(id=dish_id).first()
                if dish is None:
                    raise not_found("Dish", dish_id)
                raise rule_broken(
                    "dish-unavailable",
                    f"{dish.name} cannot cover {quantity} plate(s) right now.",
                )
            order = Order.objects.create(
                dish_id=dish_id, quantity=quantity, total_naira=total_naira, status="pending"
            )
            return order_to_dict(order)
```

Read the guard as one sentence the database executes atomically: *update this dish's portions, subtracting the quantity from the stored value, only where the dish is available and its stored portions still cover the order.* `F("portions_left") - quantity` keeps the arithmetic in the database against the current stored value — no Python snapshot participates. `.update(...)` returns how many rows matched: **1** means this taker won and the decrement is done; **0** means the guard failed, and only then does the code re-read the dish — inside the same transaction — to learn *why* (no such dish: `not_found`; anything else: the pot cannot cover this order, `dish-unavailable` in business words). The re-read classifies the refusal; it never authorises anything. And both statements live inside `transaction.atomic()`: if the insert fails, the decrement rolls back with it — the pot never shows a plate taken for an order that does not exist.

![The last plate: Ada and Bayo both see one portion left, the naive read then check then write lets both orders through, while the conditional update guarded by portions_left greater-or-equal lets exactly one win and leaves zero, never negative, with the order insert in the same transaction as the decrement](../../../images/django2-last-plate.svg)

**Done when** the class exists with all four methods, and you can say which single value — the `.update()` return count — carries the race decision.

## Step 3: the in-memory repository grows the same job
<!-- bite: 4ce1f3a9-a21d-47ab-b511-3c0356f05be6 -->

The in-memory implementation keeps honest pace, because tests and the fake seam use it. Its constructor gains the menu repository it will spend from, and it grows the same method name:

```python
# orders/repositories.py — InMemoryOrdersRepository, changed constructor
# and the new method; create/find_by_id/list_all unchanged
    def __init__(self, menu_repository=None):
        self._menu_repository = menu_repository
        self._orders = []
        self._next_id = 1

    # ... create, find_by_id, list_all as they stand ...

    def create_taking_portions(self, dish_id, quantity, total_naira):
        dish = self._menu_repository.get_dish(dish_id)
        if dish is None:
            raise not_found("Dish", dish_id)
        if not dish["available"] or dish["portions_left"] < quantity:
            raise rule_broken(
                "dish-unavailable",
                f"{dish['name']} cannot cover {quantity} plate(s) right now.",
            )
        self._menu_repository.replace_dish(
            dish_id, {"portions_left": dish["portions_left"] - quantity}
        )
        return self.create(dish_id, quantity, total_naira)
```

In one process, sequential calls cannot interleave inside the method, so check-and-take in plain code is safe here — and is labelled as exactly that: a single-process fake of the job, not a proof about concurrent servers. The proof lives in Step 5, against Postgres.

## Step 4: the service asks, the repository decides
<!-- bite: 15ec9bc1-962e-43e2-9d0d-7e8817f9421e -->

Rewrite `OrdersService.place` in `orders/services.py` (the `get` method unchanged):

```python
from mama_put_api.errors import not_found, rule_broken

MAX_PLATES = 20


class OrdersService:
    def __init__(self, orders_repository, menu_service):
        self._orders_repository = orders_repository
        self._menu_service = menu_service

    def place(self, dish_id, quantity):
        if quantity > MAX_PLATES:
            raise rule_broken("too-many-plates", "You can order at most 20 plates at once.")
        dish = self._menu_service.get_dish(dish_id)
        if not dish["available"] or dish["portions_left"] < quantity:
            raise rule_broken(
                "dish-unavailable",
                f"{dish['name']} cannot cover {quantity} plate(s) right now.",
            )
        total_naira = dish["price_naira"] * quantity
        return self._orders_repository.create_taking_portions(dish_id, quantity, total_naira)
```

The order of checks is the lesson in miniature. The house limit first (a business rule, decidable without the world). Then the friendly read: price for the total, name for the message, and the missing-dish 404 the menu service already raises. Then the friendly availability-and-portions check — which another taker can invalidate the instant after it passes, and which is therefore *not* the authority. The authority is the next line: `create_taking_portions`, where the guarded update re-decides against stored values, atomically, in both implementations. Two layers check the same condition because they answer different questions: the friendly check explains refusals in the common case with a name the service already holds; the guard makes the explanation *true* under concurrency.

## Step 5: one line in wiring, one new route — and the pin moves
<!-- bite: 7806591a-bb6b-4220-96da-f3991b3ee220 -->

The door gains its place-order function in `mama_put_api/validation.py`:

```python
def validate_place_order(data):
    issues = []
    dish_id = None
    quantity = None
    if "dish_id" not in data:
        issues.append(_issue("body", "dish_id", "dish_id is required"))
    elif type(data["dish_id"]) is not int:
        issues.append(_issue("body", "dish_id", "dish_id must be a whole number"))
    elif data["dish_id"] < 1:
        issues.append(_issue("body", "dish_id", "dish_id must be above 0"))
    else:
        dish_id = data["dish_id"]
    if "quantity" not in data:
        issues.append(_issue("body", "quantity", "quantity is required"))
    elif type(data["quantity"]) is not int:
        issues.append(_issue("body", "quantity", "quantity must be a whole number"))
    elif data["quantity"] < 1:
        issues.append(_issue("body", "quantity", "quantity must be above 0"))
    else:
        quantity = data["quantity"]
    if issues:
        raise ValidationFailed(issues)
    return {"dish_id": dish_id, "quantity": quantity}
```

Note what is *not* here: no maximum on quantity. Twenty is a business rule in the service (Input Validation 2's line), so the door checks only that the numbers are real, positive integers.

Create `orders/views.py`, `orders/urls.py`, and the two one-line joins — the guarded path in the kitchen middleware, and the include in the root URLconf:

```python
# orders/views.py
from django.http import JsonResponse

from mama_put_api.errors import AppError
from mama_put_api.validation import decode_body, validate_place_order
from mama_put_api.wiring import build_menu_service, build_orders_service

_orders_service = build_orders_service(build_menu_service())


def create_order(request):
    if request.method != "POST":
        raise AppError(
            "method_not_allowed", "method-not-allowed", "That method is not offered here."
        )
    order_in = validate_place_order(decode_body(request.body))
    order = _orders_service.place(order_in["dish_id"], order_in["quantity"])
    response = JsonResponse({"data": order}, status=201)
    response["Location"] = f"/orders/{order['id']}"
    return response
```

```python
# orders/urls.py
from django.urls import path

from . import views

urlpatterns = [
    path("orders", views.create_order),
]
```

In `mama_put_api/urls.py`, add a second empty-prefix include beside the menu one — `path("", include("orders.urls"))` — so the app's own `orders` pattern answers at `/orders`, exactly as `menu/urls.py` patterns answer under their empty-prefix include. And in `KitchenOnlyMiddleware.__call__`, the guarded-path test gains orders, so keyless order writes are refused at the hatch like menu writes:

```python
        is_write = request.method in ("POST", "PATCH", "DELETE")
        is_guarded = (
            request.path == "/menu"
            or request.path.startswith("/menu/")
            or request.path == "/orders"
        )
        if is_write and is_guarded and request.headers.get("X-Kitchen-Key") != KITCHEN_KEY:
```

Finally, the composition root — the stub's one line, plus its import. In `build_orders_service`, the default repository becomes the Postgres one:

```python
from orders.repositories import InMemoryOrdersRepository, PostgresOrdersRepository
from orders.services import OrdersService


def build_orders_service(menu_service, repository=None):
    if repository is None:
        repository = PostgresOrdersRepository()
    return OrdersService(repository, menu_service)
```

Restart, set dish 1 to exactly one portion, and take it twice at once:

```bash
curl -s -X PATCH http://127.0.0.1:8000/menu/1 -H "Content-Type: application/json" \
  -H "X-Kitchen-Key: mama-kitchen" -d '{"portions_left": 1}'

curl -s -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" \
  -H "X-Kitchen-Key: mama-kitchen" -d '{"dish_id": 1, "quantity": 1}' &
curl -s -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" \
  -H "X-Kitchen-Key: mama-kitchen" -d '{"dish_id": 1, "quantity": 1}'
# one answers 201 {"data": {"id": ..., "dish_id": 1, "quantity": 1, ...}}
# the other answers 422, code dish-unavailable
```

Predict before running: how many 201s? Exactly one, every time — run it ten times. Then `GET /menu/1` shows `portions_left: 0`, and `psql` counts one order row for the winner. Restart the server: `GET /menu/1` still shows 0, and the order row is still in the table. (There is deliberately no `GET /orders/<id>` route yet — order reads arrive with the listing work; persistence here is proved at the table and through the dish.)

**Done when** only one of the two simultaneous orders answered 201, the loser answered 422 `dish-unavailable`, dish 1 shows zero portions after a restart, and the wiring diff for the orders repository was one line.

## Counting again: the pin moves 7 → 8
<!-- bite: d2e32cba-0a30-4ff0-9fd2-5ad65b3d269d -->

$\text{new pairs} = 1$ (POST `/orders` — the batch's first new pair since Routing). $\text{public} = 7 + 1$ (put the values in), so $\text{public} = 8$ (add). $\text{pin} = 8 + 0 + 0$ (put the values in). $\text{pin} = 8$ (add).

**Answer: the pin is now 8 — 8 public + 0 login + 0 permission.** Public, by batch 1's counting rule: the kitchen-key guard is still the placeholder hatch check, not a login, and nothing moves into the login or permission classes until Authentication 1 builds the real gate. Seven lessons re-derived 7 while shapes, doors and stores changed underneath; the count moves exactly when a pair is born, and here is the birth, derived in the open.

## Worked example 1: one portion, two takers, one winner
<!-- bite: eedf3f97-529c-4297-8da6-7a71263d5680 -->

**What we know.** Dish 1 holds `portions_left` 1 and is available. Ada and Bayo place quantity-1 orders at the same moment; both services run the friendly read before either reaches the repository. **What we want.** Both outcomes and the final stored count.

1. Ada's friendly read: dish 1 available, 1 portion, price 1500. Friendly check passes; total 1500 computed.
2. Bayo's friendly read, before Ada's update lands: the same stored 1. Friendly check passes; total 1500 computed. (The naive portrait died here — both snapshots say *enough*.)
3. Ada's `create_taking_portions` opens the atomic block and runs the guarded update: stored 1 satisfies `available AND portions_left >= 1`, so the row updates to 0 and the update count is **1**. The order inserts; the block commits. Ada: **201**.
4. Bayo's guarded update runs against stored 0: the condition `portions_left >= 1` is false, **0 rows** match, nothing changes. The re-read inside his transaction finds dish 1 exists and is available — so the refusal is the pot: `rule_broken("dish-unavailable", "Jollof rice cannot cover 1 plate(s) right now.")`. His transaction rolls back (nothing was written), and the handler answers **422**.

**Answer: one 201, one 422, stored portions 0, one order row.** The friendly reads agreed with each other and were both honestly stale; the guarded update, executed against stored values in one statement per taker, serialized the decision without any lock the code manages by hand.

## Worked example 2: five portions, two orders of three
<!-- bite: a111a6e5-d1cb-4f5f-bc8f-8949208c373e -->

**What we know.** A dish holds 5 portions and is available. Two quantity-3 orders race. **What we want.** Each outcome, the stored count after each, and the classification if the second had asked for a missing dish instead.

1. First guarded update: stored 5 ≥ 3 and available, so portions become 5 − 3 = **2**, count 1, order inserted, commit. **201**, total three times the price.
2. Second guarded update: stored 2 ≥ 3 is false, count **0**, nothing written. Re-read: dish exists, available, 2 portions — cannot cover 3. Refusal: **422 `dish-unavailable`**, message naming the dish and the 3 plates asked for.
3. Had the second order named dish 99 instead: guarded update matches 0 rows (no such id), re-read finds `None`, and the refusal classifies upward: `not_found("Dish", 99)` — **404 `dish-not-found`**, decided inside the same atomic block.

**Answer: 201 then 422 with portions left at 2; a missing dish in the same slot would have answered 404.** The zero-row branch is a classifier, not just a refusal — guard first, then let the stored row say which of the three stories is true.

## Do you need an ORM?
<!-- bite: 8698e5e6-0db2-4680-899f-ac2e194375ab -->

Django's answer runs opposite to Flask's. Flask's subject built raw SQL by hand for two lessons and then *asked* whether an ORM was needed; here the ORM has been the main track since the models landed — migrations derived from them, repositories querying through them, this lesson's guard expressed as a filtered `.update()` with an `F()` expression. That is the batteries-included trade stated in 002, collected: one framework source for the shape, queries and transactions.

What the ORM does not abolish is the SQL underneath, and this lesson leaned on knowing it: the guarded update is one `UPDATE ... WHERE` statement whose row count carries the decision, the transaction block is one connection's `BEGIN`…`COMMIT`, and placeholders did the injection work in the last lesson. Django's raw escape hatches — a manager `raw()` queryset, or a cursor from `django.db.connection` with bound parameters — stay named and unused on the main track, for the rare query the ORM cannot say honestly. Alternative data-access styles, if a detour ever builds them, slot behind these same two repository interfaces; the services and views above them would not move. That option is deferred, not denied.

## The Python in this lesson
<!-- bite: 5d7b34d1-3c8f-4e98-bfe6-e879871a8143 -->

1. **`Dish.objects.filter(id=dish_id, available=True, portions_left__gte=quantity)`**: One filter carrying the whole guard — identity, availability, and sufficiency — so the `.update()` that follows is conditional by construction.
2. **`.update(portions_left=F("portions_left") - quantity)`**: `F()` defers the arithmetic to the database against the stored value. A Python-computed `dish.portions_left - quantity` would reintroduce the snapshot race inside the guard itself.
3. **`with transaction.atomic():`**: Every query inside the block runs on one connection; clean exit commits, any exception rolls back both statements. The guard, the classification re-read and the insert share one fate.
4. **`updated == 0` as the branch**: The row count from the update *is* the decision. Checking the snapshot again instead would ask the stale question a second time.
5. **`hasattr`-free dispatch**: Both repositories expose `create_taking_portions` with the same signature, so the service calls one name and the wiring chooses the implementation — the interface discipline from 005, extended by one method.

## Common pitfalls
<!-- bite: 270e0077-044f-4e8a-b282-c0cdb5fea563 -->

1. **Decrementing from the friendly snapshot.** `dish["portions_left"] - quantity` computed in Python and written back races even inside an atomic block if the write is a plain replace. The subtraction belongs in the `F()` expression, against the stored value.
2. **Checking-then-writing in two statements without the guard.** Read, check, create, write-back feels atomic in quiet tests and sells the last plate twice at lunch. The guard must be in the `UPDATE`'s `WHERE`.
3. **Inserting the order outside the transaction.** A failed insert after a successful decrement strands a taken plate with no order. Both statements, one block, both or neither.
4. **Treating the friendly check as the authority.** It exists for price, name and message. Under concurrency it is stale by the time it matters; the repository guard decides, its re-read only classifies.
5. **Swallowing the zero-row case as one refusal.** Missing dish (404), unavailable dish and insufficient pot (422) are different stories the re-read can tell apart. Collapsing them teaches clients the wrong fix.
6. **Proving the race against the in-memory job.** One process cannot interleave inside the method, so the fake can never lose the race the servers can. Concurrency is proved against Postgres, with two requests in flight.

## Check your understanding
<!-- bite: f9dcb8ca-3bea-439c-96de-507d58545c34 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f167bbe1" -->
   One portion remains; two quantity-1 orders race through the new repository. What is the outcome?

   - [x] Exactly one 201; the other gets 422 `dish-unavailable`, and portions end at 0
   - [ ] Both 201, portions at 0, because the second overwrote the first decrement
   - [ ] Both 422, because the guard refuses whenever a race is possible
   - [ ] One 201 and one 500, because the loser raises outside the transaction

   <details><summary>Answer</summary>

   The first guarded update matches 1 row (1 → 0) and inserts its order; the second matches 0 rows, classifies by re-read, and raises the 422 kind inside its rolled-back block. Worked example 1 traces both takers.

   </details>

2. <!-- q: mcq id="455ad5c9" -->
   Which layer's check is the authority on portions, and what is the friendly read for?

   - [x] The repository's guarded update authorises; the service's friendly read supplies price, name and the common-case refusal message
   - [ ] The service's friendly check authorises; the repository only records its decision
   - [ ] The door authorises, because quantity was validated there
   - [ ] Neither: authority comes from the client not racing itself

   <details><summary>Answer</summary>

   The door proves the numbers are integers; the friendly read proves nothing under concurrency. The conditional update against stored values is the only check that cannot be stale, so it decides.

   </details>

3. <!-- q: exact id="713c8e80" answer="8" -->
   POST `/orders` is added as a new public pair. The pin was 7 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   8. Public becomes 7 + 1 = 8, and the pin is 8 + 0 + 0 = 8 — the derivation in "Counting again".

   </details>

4. <!-- q: gap id="37e675ee" answers="transaction.atomic()" -->
   The decrement and the order insert are kept together by wrapping them in `with ___:`.

   <details><summary>Answer</summary>

   `transaction.atomic()`. One connection, commit on clean exit, rollback on any exception — both statements or neither.

   </details>

5. <!-- q: open id="1b8d239f" -->
   The guarded update matches 0 rows. How does the repository decide between a 404 and a 422 refusal?

   <details><summary>Answer</summary>

   It re-reads the dish inside the same transaction: no row means the dish does not exist (`not_found`, 404); a row means it exists but is unavailable or cannot cover the quantity (`rule_broken`, 422). The guard decides *that* it failed; the re-read only classifies *why*.

   </details>

6. <!-- q: open id="53d95565" -->
   Why is the subtraction written as `F("portions_left") - quantity` instead of using the friendly read's value?

   <details><summary>Answer</summary>

   The friendly value is a snapshot another taker may already have invalidated. `F()` computes from the stored column inside the same guarded statement, so the arithmetic and the condition inspect the same current value — the race has nowhere to stand.

   </details>

## Check your understanding: worked problems
<!-- bite: b3a88b4f-ae7a-404d-a335-5886bfe8ea0d -->

Work each one before you open the answer.

1. <!-- q: exact id="82ee63a9" answer="1" -->
   Dish 1 holds 1 portion. Two quantity-1 takers race through `create_taking_portions`. How many order rows exist afterwards for dish 1?

   <details><summary>Answer</summary>

   1. The first taker's insert commits with its decrement; the second's guard matches 0 rows and its transaction rolls back writing nothing — worked example 1.

   </details>

2. <!-- q: exact id="5bc9d768" answer="2" -->
   A dish holds 5 portions. A quantity-3 order lands first, then a quantity-3 order races behind it. What is `portions_left` afterwards?

   <details><summary>Answer</summary>

   2. First update: 5 − 3 = 2. Second guard: 2 ≥ 3 is false, 0 rows, nothing changes. Worked example 2.

   </details>

3. <!-- q: exact id="0da1e58f" answer="404" -->
   A well-formed order for dish 99 (which does not exist) reaches the repository guard and matches 0 rows; the re-read finds nothing. What status does the refusal carry?

   <details><summary>Answer</summary>

   404. The re-read finding no dish raises `not_found("Dish", 99)` — kind `not_found`, code `dish-not-found` — which the handler maps to 404. The guard decided *that* it failed; the re-read classified it as missing rather than insufficient.

   </details>

4. <!-- q: exact id="73aa02d4" answer="8" -->
   From the pin 7 = 7 public + 0 login + 0 permission, one public pair (POST /orders) is added. What is the pin?

   <details><summary>Answer</summary>

   8. Public 7 + 1 = 8, pin 8 + 0 + 0 = 8.

   </details>

## Practice — independent task
<!-- bite: e9cae2e9-ce62-4723-8088-b030591f2d65 -->

Run the family of races and refusals, predicting each answer first:

1. The last-plate race from Step 5, ten times. Count the 201s across all ten runs (each run needs the portion reset to 1 by PATCH first).
2. Order quantity 21 of an available dish: predict 400 or 422 before sending — the door passes it, so it must be the service's 422 `too-many-plates`.
3. Order quantity `"two"`: predict the door's 400 with the issue at `quantity`.
4. Order the unavailable dish (Pounded yam in the database seed) and a missing dish 99: predict both codes before sending.

**Done when** ten races produced exactly ten winners total with portions never negative, each refusal matched its predicted status and code, and `GET /menu/1` after a restart still shows the spent pot.

## Tradeoffs, limits and extensions
<!-- bite: bc5cda24-c78c-4d0d-867b-941ce50121fd -->

The conditional update buys correctness without anyone holding a lock by hand: the guard, the arithmetic and the decision are one statement, and the row count is the verdict. The cost is expressiveness — the update can only say "decrement if enough", and richer rules (check the customer, price dynamically, touch a third table) outgrow one statement and belong to the wider transactions of the next lessons, where `select_for_update` and isolation levels are argued in the open.

Two limits stay visible. The friendly read still runs before the guard, so a refusal can be raised twice over in principle — the guard's kind wins under race, the friendly kind wins in the quiet common case, and both carry the same code. And there is still no way to *read* an order back over HTTP: placement exists, retrieval waits for the listing lessons, and persistence until then is proved at the table.

## Your project so far
<!-- bite: 28d4d685-80f8-42bd-8eb9-e13d00405f52 -->

```text
mama-put-api/
├── .venv/                  ← the project's Python environment (never commit)
├── .env                    ← POSTGRES_* values (never commit) · .env.example committed
├── manage.py               ← runserver / startapp / makemigrations / migrate / shell
├── check_door.py           ← throwaway scratch proof (delete it)
├── tests/
│   ├── test_menu_service.py← fake test with settings lines; still no server
│   └── test_orders_service.py← orders kinds over the menu service (009 practice)
└── mama_put_api/           ← the project package
    ├── settings.py         ← DATABASES PostgreSQL + CONN_MAX_AGE 60, from .env
    ├── middleware.py       ← RequestId + ErrorHandler + KitchenOnly (menu + orders)
    ├── validation.py       ← the door, now including validate_place_order
    ├── errors.py           ← kinds + STATUS_FOR_KIND + problem_body
    ├── wiring.py           ← both builders now construct Postgres repositories
    ├── urls.py             ← open_shop + include(menu) + include(orders) + handler404
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── migrations/         ← 0001_initial (Dish)
    ├── urls.py             ← specials, item, collection patterns
    ├── views.py            ← raises only; envelope successes
    ├── services.py         ← portions_left through add/change; raises kinds
    ├── models.py           ← Dish proper — fields + three check constraints
    └── repositories.py     ← InMemory (tests) + PostgresMenuRepository
orders/                     ← the app, at the project root
    ├── migrations/         ← 0001_initial (Order, depends on menu 0001)
    ├── urls.py             ← NEW: POST orders (the batch's one new pair)
    ├── views.py            ← NEW: create_order — door, service, 201 + Location
    ├── services.py         ← place: limit, friendly read, repository decides
    ├── models.py           ← Order proper — foreign key PROTECT + three constraints
    └── repositories.py     ← InMemory (grown job) + PostgresOrdersRepository

mama-put-db (container)     ← postgres, recorded tag; menu and orders both live here
```

Pin moved: 8 operations, 8 public + 0 login + 0 permission — POST /orders born in this lesson. Batch 2 ends here: a checked, shaped, remembered API whose last plate cannot be sold twice.

## Before moving on
<!-- bite: ecd6d59b-a471-44e4-bfd1-6af17751c854 -->

**Done when** ten last-plate races produced ten winners and no negative pot, a quantity-21 order answered 422 while a text quantity answered 400, the composition-root diff for orders was one line, and you can re-derive the pin's whole batch story — 7 held through six lessons, 8 at the orders route — without looking.

**Next:** [[backend/frameworks/django/02-the-core-backend/014-do-you-need-an-orm|014 — Do You Need an ORM?]]. What the ORM behind these two repositories has been doing for you, how many queries it sends, and when to write one yourself.

## Related
<!-- bite: 50cdd6d0-c3d3-42cb-b91d-064e11742092 -->

- [[backend/frameworks/django/02-the-core-backend/012-data-with-postgres-2|Previous: Data with PostgreSQL 2]]
- [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3 in Flask]] — the same guarded update in hand-written SQL, where Django filters and `F()`s
- [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3 in Spring Boot]] — the transaction boundary chosen at the repository there too
- [[databases/index|Databases]] — transactions and conditional writes underneath

## About this lesson
<!-- bite: c2a9ff6f-594d-4d93-a747-bff530bfc440 -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so the HTTP race (two simultaneous POSTs), `transaction.atomic()` behaviour, the filtered `.update()` row count, `F()` arithmetic, and the two-file route inclusion are written-not-run and queued on LIVE 171. The service, both repositories and the guard trace printed here were compiled and exercised against hand-written fake ORM managers in scratch while writing (one winner from one portion, 5−3=2 with the second refused, missing-dish classification, rollback leaving no order row), and the equivalent conditional SQL was applied verbatim on the labelled scratch `postgres:16-alpine` (first taker updated 1 row, second updated 0, portions at 0, one order row); the race arithmetic is asserted by `scripts/diagrams/django_batch2.py`.
- **Level:** Beginner → Intermediate. Lesson 13 of [[backend/frameworks/django/index|Django]], part 3 of 3 on PostgreSQL. Covers the race in read-check-write, the conditional update with `F()` inside `transaction.atomic()`, the in-memory job grown to match, the friendly read versus the repository guard, one wiring line and the POST /orders route — and the pin moving 7 to 8, derived in-lesson. Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order.
