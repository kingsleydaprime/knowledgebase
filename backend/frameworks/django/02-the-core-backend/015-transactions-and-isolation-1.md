---
id: 77890f20-d96b-47b1-87b4-348021e8e928
---

# Transactions and Isolation 1: Lost Updates and Consistent Reads

**Isolation is how much one transaction is allowed to see of the others running at the same time.**

## Before you start
<!-- bite: fe597f4c-652b-424d-bf90-aa5e1905afdd -->

You should have the last plate from [[backend/frameworks/django/02-the-core-backend/013-data-with-postgres-3|013 — Data with PostgreSQL 3: The Last Plate]]: `transaction.atomic()` around decrement and insert, `F()` arithmetic against stored values, both repositories on PostgreSQL, POST `/orders` answering, and the pin at 8. You should be able to say which single value in `create_taking_portions` carries the race decision.

After this lesson you will be able to:

1. Spot a lost update from a client sending totals, and fix it with a restock route that sends the change and adds it in the database.
2. Lock an order row with `select_for_update()` when the code must read it before deciding, inside one atomic block.
3. Read the kitchen summary's three numbers from one snapshot at Repeatable Read, with the level set by one helper in one place.
4. Re-derive the pin as it moves 8 to 11, three new public pairs in one lesson.

## What isolation is
<!-- bite: caf47d0f-57b7-416f-9a13-53b302d46d12 -->

The last plate now goes to exactly one customer. But what happens when two staff restock the same pot at once? That comes down to isolation. PostgreSQL lets you choose a level per transaction: Read Committed (the default), Repeatable Read, or Serializable. The higher the level, the more it behaves as if each transaction ran alone, and the more often PostgreSQL has to refuse one and ask you to try again. A transaction makes its own changes all-or-nothing. Isolation is about everyone else's changes, arriving in the middle of yours.

Part 1 of 2 fixes two races that Read Committed allows — a lost restock and a double-edited order — and gives the kitchen a summary whose numbers agree. Part 2 meets a rule no single row can protect, and Serializable.

## Think of it like this
<!-- bite: c1273513-f7f7-4a4c-9a6a-af84568bc5ac -->

Mama has one notebook where she writes how many plates are left. Tunde cooks 10 more plates of jollof. He looks: "3 left". He goes to wash his hands. Meanwhile Kemi cooks 5 more, looks ("3 left"), and writes "8". Tunde comes back and writes "13". The pot holds 18 plates; the notebook says 13. Five plates vanished from the books, though nobody ate them.

The fix is to stop writing the answer and start writing the change: "add 10", "add 5". Whoever writes second adds to what's there *now*.

**Where the picture stops working.** In Mama's notebook, Kemi can see Tunde's pen hovering. A database transaction can't see another one's work until it commits, and at Read Committed each statement sees the latest committed value, not the value your earlier statement saw. That gap between two statements is where every race in the next three steps lives.

## Where we stopped
<!-- bite: dafd2e65-ef12-4216-bfd1-584bb812fbd9 -->

Data with PostgreSQL 1–3 made Mama Put's data last, and the last-plate guarded update made look-and-take one step. PostgreSQL ran every statement at its default level, **Read Committed**, and for that one statement it was enough.

But Mama Put now has three more jobs that read and then write: staff restocking the pot through a PATCH that sends the new total, customers changing a pending order (a job with no route yet), and the kitchen reading its numbers for the day. Each one is a race the count at 8 has not met.

## Terms used in this lesson
<!-- bite: ec30fe2a-9463-47fb-a43c-8cb8b3851290 -->

1. **Isolation level**: This is the setting that decides what a transaction sees of other transactions' committed changes while it runs.
2. **Read Committed**: This is PostgreSQL's default level. Each statement sees everything committed before that statement started, so two statements in one transaction can see different data.
3. **Repeatable Read**: This is the level where the whole transaction sees one **snapshot**: the database as it was when the transaction's first statement ran.
4. **Lost update**: This is when two transactions read the same value, each computes a new one, and the second write silently replaces the first.
5. **Row lock**: This is a mark PostgreSQL puts on a row being changed, or read with `select_for_update()`. Another transaction that wants to change or lock the same row waits until the first commits or rolls back.

## Choosing where isolation is set, out loud
<!-- bite: 92fbf845-6062-4406-ba0c-e1ea97dec90e -->

Django decides the transaction boundary (`transaction.atomic()`) but offers no per-transaction isolation knob, and that limit is stated here rather than decorated around. Three ways exist to ask PostgreSQL for a level:

1. **`transaction.atomic()` alone, at the default level (chosen for Steps 1–2).** Restock-by-change needs no level at all: one statement serializes itself through the row lock. The order edit needs a row lock, not a snapshot: `select_for_update()` inside atomic holds the row through read, decision and writes. Raising the level for either would buy refusals without correctness.
2. **A connection-wide level in `DATABASES` `OPTIONS` (declined).** Django reuses one connection per thread (012), so that level would govern every transaction the thread runs. A summary needs three honest queries, not a forever-stricter thread.
3. **`SET TRANSACTION` first inside `atomic()` (chosen for Step 3, reused in 016).** One SQL statement on Django's connection, per transaction only — raw SQL beside the ORM, and PostgreSQL fixes a transaction's level at its first statement, so nothing may run before it. Contained in one helper, where the level text comes only from a fixed dictionary in code, never from a request.

## Step 1: the restock door
<!-- bite: a06bc8c4-4cc7-4f8f-b30f-bc6e5b7a6d63 -->

Today staff restock with `PATCH /menu/<id>` sending the new total, `{"portions_left": 13}`, worked out by the kitchen tablet from a value it read earlier. That is the notebook story exactly: two tablets, two reads of 3, two writes, one lost. Nothing is wrong with each request alone; **the client did the arithmetic on a value that was already stale when it arrived**, and no server isolation level can fix a read and a write split across two requests.

The fix sends the *change*. The door gains one function in `mama_put_api/validation.py`, strict-int and nonzero, a negative allowed so staff can correct a miscount:

```python
def validate_restock(data):
    issues = []
    add = None
    if "add" not in data:
        issues.append(_issue("body", "add", "add is required"))
    elif type(data["add"]) is not int:
        issues.append(_issue("body", "add", "add must be a whole number"))
    elif data["add"] == 0:
        issues.append(_issue("body", "add", "add must not be 0"))
    elif data["add"] < -200 or data["add"] > 200:
        issues.append(_issue("body", "add", "add must be between -200 and 200"))
    else:
        add = data["add"]
    if issues:
        raise ValidationFailed(issues)
    return {"add": add}
```

## Step 1: the route and the service
<!-- bite: b75b8e8c-9c5a-49af-ac41-16b69464f722 -->

A new view in `menu/views.py`, beside `dish_detail`, and one pattern beside the item pattern in `menu/urls.py`:

```python
def restock_dish(request, dish_id):
    if request.method != "POST":
        raise _method_not_allowed()
    cleaned = validate_restock(decode_body(request.body))
    dish = _service.restock(dish_id, cleaned["add"])
    return JsonResponse({"data": dish})
```

```python
    path("menu/<int:dish_id>/restock", views.restock_dish),
```

The answer is 200, not 201: no dish was born, one was updated. `PATCH` stays for name, price, availability and portions corrections made by a person who means an absolute — the tablet is what changes its instructions, not the route.

`MenuService.restock` in `menu/services.py`, beside `get_dish`, translates the repository's `None` exactly as `get_dish` does:

```python
    def restock(self, dish_id, add):
        dish = self._repository.restock(dish_id, add)
        if dish is None:
            raise not_found("Dish", dish_id)
        return dish
```

**Done when** `{"add": 0}` and `{"add": "ten"}` answer the door's 400, `{"add": -5}` passes the door, and the new route exists behind the kitchen key with the service delegating to a repository method still to write.

## Step 1: adding to the stored pot
<!-- bite: 42b5683a-a1b4-45ce-8fe1-4e25021f4c1d -->

`PostgresMenuRepository.restock`, appended in `menu/repositories.py`, is the mirror of 013's guard: the arithmetic happens in the database against the stored value, under the row lock the update takes, and a correction below zero meets the `dishes_portions_nonnegative` check from 011. The check's refusal is caught *outside* the atomic block — inside it, PostgreSQL has already aborted the transaction and no further statement may run — and spoken once as the 422 kind:

```python
from django.db import IntegrityError, transaction
from django.db.models import F

from mama_put_api.errors import rule_broken


    def restock(self, dish_id, add):
        try:
            with transaction.atomic():
                updated = Dish.objects.filter(id=dish_id).update(
                    portions_left=F("portions_left") + add
                )
                if updated == 0:
                    return None
                dish = Dish.objects.filter(id=dish_id).first()
                return dish_to_dict(dish)
        except IntegrityError:
            raise rule_broken(
                "not-enough-portions",
                f"That correction would take dish {dish_id} below 0 portions.",
            ) from None
```

If Tunde's update runs first, Kemi's waits for its row lock, then adds 5 to 13. Nothing is lost, and no snapshot of 3 ever participated.

The in-memory repository grows the same method name, sequential and single-process, labelled as the fake it is:

```python
    def restock(self, dish_id, add):
        dish = self.get_dish(dish_id)
        if dish is None:
            return None
        if dish["portions_left"] + add < 0:
            raise rule_broken(
                "not-enough-portions",
                f"That correction would take dish {dish_id} below 0 portions.",
            )
        return self.replace_dish(
            dish_id, {"portions_left": dish["portions_left"] + add}
        )
```

**Done when** two simultaneous `{"add": 10}` and `{"add": 5}` restocks from 3 portions always land on 18, a correction of −99 answers 422 `not-enough-portions` with the pot untouched, and a missing dish answers 404.

## Seeing the lost restock
<!-- bite: 6a95f0f0-9f68-4473-bc18-7f3afabd4721 -->

Tunde's and Kemi's restocks, sent as totals and sent as changes, with the pot starting at 3 portions so 3 + 10 + 5 = 18 stand there truly.

![Two staff restock jollof, which has 3 portions: sent as totals, both read 3, Tunde writes 13 and Kemi writes 8, so the pot shows 8 instead of 18; sent as changes, Kemi's update waits for Tunde's row lock, then adds 5 to 13, giving 18](../../../images/django3-lost-restock.svg)

## Step 2: reading before deciding, with a lock
<!-- bite: 385de6b2-39a9-44ca-8c00-37c7ec95496e -->

Some changes cannot be one update, because the code must look before it decides. Customers can now change a pending order — `PATCH /orders/<id>` with a new quantity. The work: read the order (its dish, its quantity, whether it is still pending), work out the difference, take or give back that many portions, save the new quantity and total. Two edits at once — a phone that sent twice, two family members on one account — both read "2 plates", both work out their difference from 2, and the pot ends up wrong. A lost update again, inside our own code this time.

The door checks only that quantity is a real positive integer, as 013's door did; the 20-plate house limit stays in the service:

```python
def validate_change_quantity(data):
    issues = []
    quantity = None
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
    return {"quantity": quantity}
```

## Step 2: the locked edit itself
<!-- bite: 2061d78e-0bd5-4f07-8dbc-c87c2a39dfb2 -->

`OrdersService.change_quantity` in `orders/services.py` checks the house limit, then delegates the decision to the repository, which raises the kinds directly as `create_taking_portions` already does in 013:

```python
    def change_quantity(self, order_id, quantity):
        if quantity > MAX_PLATES:
            raise rule_broken("too-many-plates", "You can order at most 20 plates at once.")
        return self._orders_repository.change_quantity(order_id, quantity)
```

The repository method is where the lock earns its keep. `select_for_update()` must run inside `transaction.atomic()` — outside one, Django refuses it and there is no transaction to hold a lock for. The status check sits inside the lock, the difference arithmetic reuses 013's guarded update (taking more needs availability and enough portions; giving back needs neither), and the order is re-priced at today's price, Mama's business decision carried over unchanged:

```python
from mama_put_api.errors import conflict, not_found, rule_broken


    def change_quantity(self, order_id, quantity):
        with transaction.atomic():
            order = Order.objects.select_for_update().filter(id=order_id).first()
            if order is None:
                raise not_found("Order", order_id)
            if order.status != "pending":
                raise conflict(
                    "order-not-pending",
                    f"Order {order_id} is no longer pending and cannot be changed.",
                )
            difference = quantity - order.quantity
            dish = Dish.objects.filter(id=order.dish_id).first()
            if difference > 0:
                updated = Dish.objects.filter(
                    id=order.dish_id, available=True, portions_left__gte=difference
                ).update(portions_left=F("portions_left") - difference)
                if updated == 0:
                    raise rule_broken(
                        "dish-unavailable",
                        f"{dish.name} cannot cover {difference} more plate(s) right now.",
                    )
            elif difference < 0:
                Dish.objects.filter(id=order.dish_id).update(
                    portions_left=F("portions_left") - difference
                )
            order.quantity = quantity
            order.total_naira = dish.price_naira * quantity
            order.save(update_fields=["quantity", "total_naira"])
            return order_to_dict(order)
```

Note `portions_left=F("portions_left") - difference` doing both directions: giving back 2 is `difference` −2, and subtracting −2 adds 2 back — one statement, as the sibling's was. The dish re-read cannot be `None`: the foreign key with `PROTECT` guarantees the order's dish exists.

## Step 2: the in-memory edit and the route
<!-- bite: ad5d2877-a047-4827-aa39-680b9eaa923c -->

The in-memory repository grows the same method over its stored dicts and its menu repository — safe in one process because sequential calls cannot interleave inside it, and labelled exactly that:

```python
    def change_quantity(self, order_id, quantity):
        order = next(
            (o for o in self._orders if o["id"] == order_id), None
        )
        if order is None:
            raise not_found("Order", order_id)
        if order["status"] != "pending":
            raise conflict(
                "order-not-pending",
                f"Order {order_id} is no longer pending and cannot be changed.",
            )
        dish = self._menu_repository.get_dish(order["dish_id"])
        difference = quantity - order["quantity"]
        if difference > 0 and (
            not dish["available"] or dish["portions_left"] < difference
        ):
            raise rule_broken(
                "dish-unavailable",
                f"{dish['name']} cannot cover {difference} more plate(s) right now.",
            )
        if difference != 0:
            self._menu_repository.replace_dish(
                order["dish_id"],
                {"portions_left": dish["portions_left"] - difference},
            )
        order["quantity"] = quantity
        order["total_naira"] = dish["price_naira"] * quantity
        return dict(order)
```

The view and its pattern in `orders/views.py` and `orders/urls.py`:

```python
def change_order_quantity(request, order_id):
    if request.method != "PATCH":
        raise AppError(
            "method_not_allowed", "method-not-allowed", "That method is not offered here."
        )
    cleaned = validate_change_quantity(decode_body(request.body))
    order = _orders_service.change_quantity(order_id, cleaned["quantity"])
    return JsonResponse({"data": order})
```

```python
    path("orders/<int:order_id>", views.change_order_quantity),
```

**Done when** a pending order edits 2 → 3 portions-correctly, an edit past the pot answers 422, and an order marked ready in the shell answers 409 `order-not-pending` — the lock bite below explains why the second clause of that test is the lock's doing.

## Step 2: what the lock does
<!-- bite: abdafc56-9ae1-460b-80b9-b7f97fea0186 -->

Three things in that code are worth slowing down for.

1. **The lock lasts for this transaction only.** It is released at commit or rollback. That is why the read and the writes must share one atomic block: a lock taken outside one protects nothing, and Django says so by refusing `select_for_update()` outside a transaction.
2. **The status check is inside the lock.** If the kitchen marks the order ready while the customer edits, one of them waits for the other. The edit either sees `pending` and finishes, or sees `ready` and answers 409. Never both, and never a half-edit.
3. **The second edit reads the winner's quantity.** Its `select_for_update()` waits until the first edit commits, then reads the new quantity — so its difference is worked out from the truth, not from the stale 2 both phones sent.

Ordinary reads are not blocked: the kitchen can still read the order while an edit locks it. Only another lock or write to that row waits.

## Seeing the order edit with a lock
<!-- bite: 3d14718c-81d7-4ca9-b464-5188dcd5d2fd -->

Two edits of one order at the same moment, without and with the lock. The order stands at 2 plates, the dish holds 10 portions, and the edits ask for 3 and for 4.

![An order for 2 plates is edited to 3 and to 4 at the same moment: without a lock both read 2, take 1 and 2 portions, 3 in all, while the order ends at 4 plates, which needed only 2 more; with select_for_update the second edit waits, reads 3, takes 1 more, so 2 portions are taken in all and the books match](../../../images/django3-order-edit-lock.svg)

## Step 3: setting the level, in one place
<!-- bite: e4528a44-1ab8-4c49-96c8-5501a0b1e2ea -->

The kitchen wants one screen at the start of a shift: orders waiting, plates that is, and today's takings. Three queries cannot agree at Read Committed — each statement gets a fresh view, so an order landing between queries makes each number true and the set of them false — so the summary runs at Repeatable Read. That level needs the chosen raw statement, and it lives in exactly one new file, `mama_put_api/transactions.py`:

```python
from django.db import connection, transaction

_LEVELS = {
    "repeatable read": "REPEATABLE READ",
    "serializable": "SERIALIZABLE",
}


def in_transaction_at(level, work, *, read_only=True):
    with transaction.atomic(durable=True):
        statement = f"SET TRANSACTION ISOLATION LEVEL {_LEVELS[level]}"
        if read_only:
            statement += " READ ONLY"
        with connection.cursor() as cursor:
            cursor.execute(statement)
        return work()
```

## Step 3: the guardrails on the helper
<!-- bite: c6ec6f5f-6f6b-4a65-adc1-240e42f91400 -->

Read the guardrails, because each one is a rule from Choosing, out loud. The level word in the SQL comes from a fixed two-entry dictionary keyed in code, so a mistyped level is a loud `KeyError` at the dictionary, never a request's text reaching SQL. `read_only=True` is this helper's default because its first job is a summary; a writing caller passes `read_only=False`, as 016 will. `durable=True` refuses to run nested inside another atomic block, where the outer block would be a savepoint and `SET TRANSACTION` could not mean what it says. And the cursor statement is the first statement in the block: put any ORM query before it, and PostgreSQL has already fixed the transaction's level — the setting arrives too late.

`work` is a plain callable with no arguments. Holding the transaction open around a callable, rather than a context manager the caller enters, is what lets 016 wrap the whole callable in a retry. Step 3's caller needs no retry: a read-only Repeatable Read transaction is never refused, because only transactions that *write* can hit a serialization refusal.

**Done when** the helper exists with its dictionary, its durable guard and its first-statement cursor, and no other file in the project contains the words `SET TRANSACTION`.

## Step 3: the summary from one snapshot
<!-- bite: 83f90350-3172-4f18-a751-997c24876c84 -->

Three queries, one snapshot. The summary lives in `PostgresOrdersRepository` — the transaction must wrap queries on one connection, and repositories are where this subject keeps database work; the service stays a pure delegate with no Django imports, as Structuring drew it. `dish_to_dict` is imported from `menu.repositories`, the one crossing 012 built:

```python
from datetime import datetime
from zoneinfo import ZoneInfo

from django.db.models import Count, Sum

from mama_put_api.transactions import in_transaction_at
from menu.repositories import dish_to_dict


    def summary(self):
        lagos_today = datetime.now(ZoneInfo("Africa/Lagos")).replace(
            hour=0, minute=0, second=0, microsecond=0
        )

        def work():
            pending = Order.objects.filter(status="pending").aggregate(
                orders=Count("id"), plates=Sum("quantity")
            )
            takings = Order.objects.filter(created_at__gte=lagos_today).aggregate(
                total=Sum("total_naira")
            )["total"]
            dishes = [
                dish_to_dict(dish)
                for dish in Dish.objects.filter(available=True).order_by("name")
            ]
            return {
                "pending_orders": pending["orders"],
                "pending_plates": pending["plates"] or 0,
                "takings_today_naira": takings or 0,
                "available_dishes": dishes,
            }

        return in_transaction_at("repeatable read", work, read_only=True)
```

Two honest details. "Today" is a Lagos day: the aware midnight in `Africa/Lagos` is handed to the ORM as a bound value, and the database compares it against the aware `created_at` stamps. And `pending["plates"] or 0` — an aggregate `Sum` over no rows is `None`, and a summary that says `None` plates helps nobody.

## Step 3: the summary route and the hatch
<!-- bite: fd15d5d5-fc5e-4284-ace8-983e7274cd11 -->

The in-memory summary counts its pending orders, sums their plates and every order's total, and lists available dishes from its menu repository. It diverges in one named place: its order dicts carry no `created_at`, so its takings is all orders ever, not today's. The fake keeps proving service rules; the day boundary is proved against PostgreSQL.

`OrdersService.summary` delegates, the view answers `{"data": ...}` at 200, and the pattern joins `orders/urls.py` — an `<int:order_id>` converter can never swallow the word `summary`, so the two patterns coexist in either order. The hatch grows two teeth in `KitchenOnlyMiddleware`: orders paths join the guarded writes (the PATCH above is a write and must not walk past keyless), and the summary read is guarded by name, because the hatch has only ever checked writes:

```python
        is_guarded = (
            request.path == "/menu"
            or request.path.startswith("/menu/")
            or request.path == "/orders"
            or request.path.startswith("/orders/")
        )
        is_summary_read = (
            request.method == "GET" and request.path == "/orders/summary"
        )
        if ((is_write and is_guarded) or is_summary_read) and request.headers.get("X-Kitchen-Key") != KITCHEN_KEY:
```

**Done when** `GET /orders/summary` with the key answers one dict with all four keys, keyless it answers 401 `kitchen-only`, and a keyless PATCH to an order is refused at the hatch rather than reaching the door.

## Seeing one snapshot
<!-- bite: fc3e9f14-0f45-4444-9f5f-f15965edbddd -->

The summary's three queries, with order 13 — 2 plates totalling 3000 naira — committed after the first query. Before it lands: 12 pending orders, 26 pending plates, takings today of 22500 naira.

![The summary's three queries with order 13 committed after the first one: at Read Committed the first says 12 orders waiting and 26 plates, the takings then include order 13 at 25500, and the dish list shows a pot 2 portions lower, so the numbers disagree; at Repeatable Read all three see the snapshot from the first query, and order 13 appears whole in the next summary](../../../images/django3-snapshot.svg)

## Counting again: the pin moves 8 → 11
<!-- bite: 056b4833-06c7-40f2-9e99-c2adcce0f4b7 -->

$\text{new pairs} = 3$ (POST `/menu/<id>/restock`, PATCH `/orders/<id>`, GET `/orders/summary`). $\text{public} = 8 + 3$ (put the values in). $\text{public} = 11$ (add). $\text{pin} = 11 + 0 + 0$ (put the values in). $\text{pin} = 11$ (add).

**Answer: the pin is now 11 — 11 public + 0 login + 0 permission.** Public, by 013's counting rule: the kitchen-key guard is still the placeholder hatch check, now covering orders writes and the summary read as well, and nothing moves into the login or permission classes until Authentication 1 builds the real gate. Three pairs were born in one lesson, and the count moves by exactly their number.

## Worked example 1: two restocks, totals lose and changes keep
<!-- bite: 84379ce8-05e8-4ccc-b180-dff069275d75 -->

**What we know.** The pot holds 3 portions. Tunde cooked 10 more, Kemi cooked 5 more, and both tablets worked from the same reading of 3. **What we want.** What the book shows each way, and what the pot truly holds.

1. As totals: Tunde sends 3 + 10 = **13**. Kemi sends 3 + 5 = **8**. Whichever write lands last is the stored number — 13 or 8 — and the other restock has vanished from the books.
2. Truly standing in the pot: 3 + 10 = 13, and 13 + 5 = **18**.
3. As changes: Tunde's `F("portions_left") + 10` updates 3 → **13** under the row lock. Kemi's update waits for that lock, then computes against the stored 13: 13 + 5 = **18**.
4. A staff correction of −99 against the stored 18: the check constraint `portions_left >= 0` refuses the row, the repository answers 422 `not-enough-portions`, and the pot still holds 18.

**Answer: totals show 13 or 8 and lose a restock; changes show 18, every time.** The arithmetic moved to where the lock is, beside the stored value, which is the whole lesson in one move.

## Worked example 2: editing one order twice, locked
<!-- bite: 849f1779-1684-4d4e-9709-9949b2e90842 -->

**What we know.** An order stands at 2 plates, its dish at 1500 naira a plate with 10 portions in the pot. Two edits arrive together: one to 3 plates, one to 4. **What we want.** Portions taken and the pot's final count, with and without the lock.

1. Without a lock, both edits read quantity 2. First difference: 3 − 2 = **1** portion taken. Second difference: 4 − 2 = **2** portions taken. Total taken: 1 + 2 = **3**.
2. The order ends at whichever quantity wrote last — say 4 plates — which needed only 4 − 2 = **2** more portions than it started with. One portion vanished from the pot: 10 − 3 = **7** stored, against books that say 8 should remain.
3. With `select_for_update()`, the first edit locks the row, reads 2, takes 1, writes quantity 3 (total 4500), commits.
4. The second edit waited at its locked read, now reads **3**, and takes 4 − 3 = **1** more. Total taken **2**, pot at **8**, order at 4 plates totalling 6000.

**Answer: unlocked takes 3 for a 2-portion change and strands the pot at 7; locked takes exactly 2 and lands at 8.** The lock did not make the edits agree with each other — it made the second one honest about the first.

## Worked example 3: the summary, with order 13 in the middle
<!-- bite: 079f58c0-773d-41f3-a4f2-b10dc072f0ec -->

**What we know.** Before order 13: 12 pending orders, 26 pending plates, today's takings 22500 naira. Order 13, for 2 plates totalling 3000 naira, commits after the summary's first query and before its second. **What we want.** The three numbers at each level, and the next summary.

1. At Read Committed, query 1 (before the commit): **12** orders, **26** plates. Query 2 (after): takings 22500 + 3000 = **25500**. Query 3 (after): the dish list shows order 13's dish **2 portions lower**. Each number was true at its own moment; together they never were.
2. At Repeatable Read, all three queries read the snapshot fixed at query 1: **12** orders, **26** plates, takings **22500**, pot unchanged in the list.
3. The next summary, whenever it runs: 12 + 1 = **13** orders, 26 + 2 = **28** plates, takings **25500** — order 13 appearing whole, in every number at once.

**Answer: Read Committed mixes two moments into one screen; Repeatable Read shows one moment, then the next moment whole.** Consistency here is not freshness — the Repeatable Read screen is deliberately a moment behind, and behind together.

## The Python in this lesson
<!-- bite: 0a2e94df-f687-4bb0-93a4-f23e5f1dd766 -->

1. **`portions_left=F("portions_left") + add`**: 013's relative update with the sign flipped. The database adds the change to the stored value under its row lock; no Python snapshot participates — the entire lost-update fix.
2. **`except IntegrityError` outside the atomic block**: Caught after rollback, not inside the aborted transaction that refuses every next statement — the placement is the lesson.
3. **`Order.objects.select_for_update().filter(id=order_id).first()`**: The read becomes a lock held to commit; `filter().first()` keeps missing as `None`, per 012.
4. **`_LEVELS[level]` inside an f-string**: Text reaches SQL only through two fixed level texts; an unknown key fails at lookup, before any SQL exists.
5. **`transaction.atomic(durable=True)`**: The top-level guard. Nested, Django would make a savepoint, which has no level to set — `durable` refuses instead of silently no-oping.
6. **`aggregate(orders=Count("id"), plates=Sum("quantity"))`**: One query, a dict of named aggregates. `Sum` over no rows is `None`, hence `or 0` — the summary's zero must be a number.

## Common pitfalls and traps
<!-- bite: 534a9716-4d97-4b21-bd73-7609a4ede9ba -->

1. **Sending totals for things changed by adding.** Two clients and one lost restock, however honest each tablet is. Send the change; add it where the lock is.
2. **Reading, deciding, then writing without a lock.** Another transaction changes the row in between, and the difference is computed from a ghost. Read with `select_for_update()`, inside the transaction whose commit releases it.
3. **Taking a lock outside a transaction.** The lock ends with its statement — and Django refuses `select_for_update()` outside atomic outright, which is the framework saving the lesson's hiding place.
4. **Setting the level after a query has run.** PostgreSQL fixes the transaction's characteristics at its first statement. The `SET TRANSACTION` cursor must be first in the block, before the callable runs any ORM query.
5. **Letting a request choose the level text.** The level enters SQL only from the helper's fixed dictionary — a caller-named level is injection in a settings costume.
6. **Reading related numbers in separate statements at Read Committed.** Each is true; together they may never have been. One Repeatable Read read-only transaction instead.

## Check your understanding
<!-- bite: ed996f49-eeac-4b3a-9298-06e76ebbb4e4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3b8f1345" -->
   Jollof has 3 portions. Tunde's tablet sends `{"portions_left": 13}` and Kemi's sends `{"portions_left": 8}`, both worked out from 3. How many portions does the database show, and how many are really in the pot?

   - [ ] Shows 18, because the database adds the two writes together
   - [x] Shows whichever was written last, 8 or 13; the pot really holds 18
   - [ ] Shows 21, because 13 + 8
   - [ ] Shows 3, because conflicting writes refuse each other

   <details><summary>Answer</summary>

   It shows whichever was written last, 8 or 13. The pot really holds 3 + 10 + 5 = 18. Each tablet did its sum on a value already out of date, so one restock was lost — worked example 1.

   </details>

2. <!-- q: mcq id="86eeea8e" -->
   Which restock is safe, whatever other staff do at the same moment?

   - [ ] `PATCH` with `{"portions_left": 8}` worked out from the last reading
   - [ ] Reading the dish, adding 5 in Python, then PATCHing the result
   - [x] `POST` restock with `{"add": 5}`, applied as `F("portions_left") + 5` in one update
   - [ ] The PATCH at Repeatable Read

   <details><summary>Answer</summary>

   The restock: the database adds 5 to the stored value while holding the row lock, so a second restock waits and adds to the new value. The others all write a number worked out from a value that may already be stale, and no level fixes a read and write split across requests.

   </details>

3. <!-- q: mcq id="692f9dde" -->
   Why does `change_quantity` read the order with `select_for_update()`?

   - [x] So a second edit of the same order waits, then reads the new quantity
   - [ ] So the order cannot be read by the kitchen at all
   - [ ] Because ordinary `SELECT` cannot run inside `transaction.atomic()`
   - [ ] So PostgreSQL checks the quantity is between 1 and 20 for free

   <details><summary>Answer</summary>

   The code works out its difference from the quantity it read. With the lock, a second edit's read waits until the first commits, so it works from the new quantity. Ordinary reads by the kitchen are not blocked.

   </details>

4. <!-- q: exact id="b0061abb" answer="11" -->
   Three public pairs are added — POST `/menu/<id>/restock`, PATCH `/orders/<id>`, GET `/orders/summary`. The pin was 8 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   11. Public becomes 8 + 3 = 11, and the pin is 11 + 0 + 0 = 11 — the derivation in "Counting again".

   </details>

5. <!-- q: gap id="0dba1c7e" answers="repeatable read" -->
   For the kitchen summary, all three queries should see one snapshot of the database. The isolation level that gives that is ___.

   <details><summary>Answer</summary>

   Repeatable Read. Every statement in the transaction sees the database as it was at the transaction's first query, and a read-only one is never refused for it.

   </details>

6. <!-- q: open id="da00cc12" -->
   The summary runs at Repeatable Read and `READ ONLY`, set by the helper as the first statement in its block. A busy lunch commits three orders while it runs. Can PostgreSQL refuse the summary? Why or why not?

   <details><summary>Answer</summary>

   No. A serialization refusal is for transactions that *write* something conflicting with another transaction's writes. The summary only reads its snapshot, so there is nothing to conflict with — it succeeds, showing the moment it started, and the next summary shows the three orders whole.

   </details>

## Check your understanding: worked problems
<!-- bite: f28072ec-d2ae-4c04-ba40-e884ebe1d53e -->

Work each one before you open the answer.

1. <!-- q: exact id="d10593bb" answer="17" -->
   A pot holds 7 portions. Two restocks arrive as changes: `{"add": 4}` and `{"add": 6}`, in either order. How many portions does the database show afterwards?

   <details><summary>Answer</summary>

   17. Each update adds its change to the stored value under its row lock: 7 + 4 = 11, then 11 + 6 = 17 — or the other way round to the same total. Changes commute; totals worked out from 7 would have shown 11 or 13.

   </details>

2. <!-- q: exact id="ab55fb58" answer="4" -->
   An order stands at 2 plates. Two edits arrive at the same moment, with no lock and a dish that can cover them: one to 5 plates, one to 3 plates. Both read 2 and work out their differences from 2. How many portions are taken from the pot in all?

   <details><summary>Answer</summary>

   4. The edit to 5 takes 5 − 2 = 3; the edit to 3 takes 3 − 2 = 1; 3 + 1 = 4 taken, while the order ends at 5 plates and needed only 3 more than its starting 2. One portion vanished from between the books and the pot.

   </details>

3. <!-- q: exact id="350ea9ad" answer="10000" -->
   A Repeatable Read read-only summary starts: 9 pending orders, 20 pending plates, today's takings 10000 naira. Between its first and second queries, an order for 3 plates totalling 4500 naira commits. What takings figure does the summary's second query show?

   <details><summary>Answer</summary>

   10000. All three queries see the snapshot fixed at the first one, so order and takings agree on the moment before it landed. The 4500 appears whole in the next summary: 14500 then.

   </details>

4. <!-- q: exact id="e2cedefe" answer="11" -->
   From the pin 8 = 8 public + 0 login + 0 permission, three public pairs are added. What is the pin?

   <details><summary>Answer</summary>

   11. Public 8 + 3 = 11, pin 11 + 0 + 0 = 11 — re-derived here and in the counting bite.

   </details>

## Practice — independent task
<!-- bite: 9b98aff6-d714-4cdf-8a43-5340ef357ad8 -->

Race the three new jobs, predicting each answer first:

1. Set dish 1's portions to 3 by PATCH, then fire `{"add": 10}` and `{"add": 5}` restocks together with `&`, ten times, resetting to 3 before each run. Repeat with the old totals 13 and 8.
2. Place an order of 2 plates, then fire two PATCH edits of that order — to 3 and to 4 — together, ten times. Check the pot against the final quantity each time.
3. Mark an order ready in the shell (`update(status="ready")` in `manage.py shell`) and PATCH its quantity: predict the status and code before sending. Set it back to pending afterwards.
4. Call `GET /orders/summary` with the key, then without it, and place an order between two keyed calls.

**Done when** ten change-restocks always added exactly 15 portions while totals lost one, ten locked edit pairs left the pot matching the final quantity, the ready order answered 409 `order-not-pending`, and the keyless summary answered 401.

## Tradeoffs, limits and extensions
<!-- bite: 987e7bc1-3f20-4898-b655-8ded756e47d8 -->

A relative update can only say "add this to what's stored". That is exactly enough for restocks and exactly why it cannot express "restock only if the pot is under half": richer conditions belong in the guard of a filtered update, as 013's `portions_left__gte` showed, or in a locked read like Step 2's.

Two limits stay visible. Locking waits: at lunch rush a slow edit holds its order row and every later edit queues behind it, which is correct and also a latency someone will one day measure. And the snapshot is a photograph, not a promise of freshness — the summary can be a whole order behind the pass, and the next lesson's limit check exploits precisely that blindness, which is why its fix needs Serializable rather than a steadier snapshot. Re-pricing edited orders at today's price is a business choice, stated where it lands; a different house rule is a different line in `change_quantity`, not a different mechanism.

## Your project so far
<!-- bite: d82c8885-8771-47af-a384-ac088a626627 -->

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
    ├── middleware.py       ← RequestId + ErrorHandler + KitchenOnly (menu, orders, summary read)
    ├── validation.py       ← the door, now including validate_restock and validate_change_quantity
    ├── errors.py           ← kinds + STATUS_FOR_KIND + problem_body
    ├── wiring.py           ← both builders construct Postgres repositories
    ├── urls.py             ← open_shop + include(menu) + include(orders) + handler404
    ├── transactions.py     ← NEW: in_transaction_at — SET TRANSACTION first, level from a fixed dict
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── migrations/         ← 0001_initial (Dish)
    ├── urls.py             ← specials, item, collection + restock-by-change pattern
    ├── views.py            ← restock_dish added
    ├── services.py         ← restock added; raises kinds
    ├── models.py           ← Dish proper — fields + three check constraints
    └── repositories.py     ← InMemory (grown restock) + PostgresMenuRepository.restock
orders/                     ← the app, at the project root
    ├── migrations/         ← 0001_initial (Order, depends on menu 0001)
    ├── urls.py             ← POST orders + PATCH order + GET summary (three pairs now)
    ├── views.py            ← create_order + change_order_quantity + order_summary
    ├── services.py         ← place + change_quantity + summary; repository decides
    ├── models.py           ← Order proper — foreign key PROTECT + three constraints
    └── repositories.py     ← InMemory (grown jobs) + PostgresOrdersRepository (locked edit, summary)

mama-put-db (container)     ← postgres, recorded tag; menu and orders both live here
```

$\text{files} = 23 + 1$ (put the values in: 23 files after 013, one new file). $\text{files} = 24$ (add). Ten existing files changed; the count moves only for the new helper, whose path the diagram script asserts beside the tree.

Pin moved: 11 operations, 11 public + 0 login + 0 permission — restock, order edit and summary born in this lesson.

## Before moving on
<!-- bite: 0cc08a27-c110-4d2e-a2c0-5a89ce953602 -->

**Done when** ten change-restocks added exactly 15 every time, locked edit pairs left pot and order agreeing, the ready order answered 409, the summary's three numbers were photographed at one moment, and you can re-derive the pin 8 → 11 without looking.

**Next:** [[backend/frameworks/django/02-the-core-backend/016-transactions-and-isolation-2|016 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]. A 30-plate rule across many rows, Serializable with a retry, and two batch restocks waiting for each other forever.

## Related
<!-- bite: 202d0caa-c43e-4d5e-9b89-cd6d94396b69 -->

- [[backend/frameworks/django/02-the-core-backend/013-data-with-postgres-3|Previous: Data with PostgreSQL 3]]
- [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1 in Flask]] — the same three races, with `BEGIN` and levels in hand-written SQL
- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]]: Read Committed and Repeatable Read, stepped through on two connections
- [[databases/index|Databases]] — what a snapshot is underneath the level names

## About this lesson
<!-- bite: 71b4f774-c5cf-447b-8269-699f1705360f -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so the HTTP races (parallel restocks and edits), `select_for_update()` inside `transaction.atomic()`, the cursor `SET TRANSACTION` first-statement behaviour, `durable=True`, the aggregate `Sum` returning `None` over no rows, the aware Lagos-midnight filter, and the middleware's guarded summary read are written-not-run and queued for the live run — recorded pin first. The restock, locked-edit and summary arithmetic printed here is asserted by `scripts/diagrams/django_batch3.py`, and the equivalent plain SQL was applied verbatim on the locally present, labelled scratch image `postgres:16-alpine` while writing: relative updates took the pot 3 → 13 → 18 and a below-zero correction was refused by the check constraint leaving 18, and two interleaved sessions via dblink showed both Repeatable Read queries seeing 12 orders and 26 plates while the main session committed order 13, which then made 13 orders and 28 plates. No version is pinned by the subject: the image tag printed in 011 is recorded-while-writing, per the stub and index stating none.
- **Level:** Intermediate. Lesson 15 of [[backend/frameworks/django/index|Django]], part 1 of 2 on transactions and isolation. Covers lost updates from totals sent by clients and fixed by changes added in the database, `select_for_update()` for read-decide-write, a Repeatable Read read-only summary with the level set by a first-statement cursor in one helper (Django's per-transaction limit stated aloud), and the pin moving 8 to 11, derived in-lesson. Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order.
