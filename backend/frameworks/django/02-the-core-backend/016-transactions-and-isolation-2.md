---
id: 47066636-b552-4f2f-9600-aa2cf1550b64
---

# Transactions and Isolation 2: Write Skew, Serializable and Deadlocks

**Write skew is when two transactions read the same rows, each decides from what it read that its own change is allowed, and each writes something different.**

## Before you start
<!-- bite: cfa42ba9-a2e6-488a-a947-2c7d6c639d5a -->

You should have the three races from [[backend/frameworks/django/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `select_for_update()` inside `transaction.atomic()`, and the summary's helper `in_transaction_at` setting its level as the first statement in a durable block. Pin at 11.

After this lesson you will be able to:

1. Recognise write skew: two transactions that each check the 30-plate rule, both pass, and together break it.
2. Run a placement at Serializable through a retry helper, whole transaction each try, and answer `busy-try-again` when the tries run out.
3. Explain a deadlock between two batch restocks, and prevent it by always locking dishes in id order.
4. Prove the refusal with a two-thread race probe, and re-derive the pin as it moves 11 to 12.

## What write skew is
<!-- bite: f7f065d8-cb26-4012-82b0-6b6955ca2789 -->

Mama's kitchen can only have 30 plates waiting at once. So what do you lock when the order that would break the rule doesn't exist yet? Neither overwrites the other, so no row lock notices, but together they break a rule that each one checked. It's the race that Read Committed and even Repeatable Read let through.

Part 2 of 2 adds Mama's kitchen limit, watches it break, fixes it with Serializable and a retry, and then meets the other way two transactions trip over each other: a deadlock.

## Think of it like this
<!-- bite: 955bcb91-e2d8-4f6c-af35-b048b40b19f6 -->

Mama's rule: no more than 30 plates on the pass at once, or food goes cold before anyone collects it. Two waiters each glance at the pass. Each counts 28 plates. Each thinks "2 more is fine" and puts down 2. Now there are 32.

Neither waiter moved the other's plates. Neither did anything wrong by their own count. The rule broke in the gap between counting and putting down, and it broke because they counted the same thing and added different things.

**Where the picture stops working.** In a kitchen, the second waiter would see the first one's plates land. Two transactions at Repeatable Read each see their own snapshot, taken before the other's plates landed, until both have committed. Only Serializable notices that their two counts can't both have been true.

## Where we stopped
<!-- bite: 36d9a33e-5f3d-43c7-8f42-02a6c75aa933 -->

Part 1 fixed lost updates by writing changes instead of totals, and by locking a row with `select_for_update()` before deciding. Both worked because there was one row that everyone touched: the dish, or the order. `create_taking_portions` still has no kitchen limit in it — it serializes the pot, and says nothing about the pass.

## Terms used in this lesson
<!-- bite: 564f4096-711b-46e3-984e-b3d39d519644 -->

1. **Write skew**: This is two transactions reading overlapping data, writing different rows, and together breaking a rule each one checked.
2. **Serializable**: This is the isolation level where PostgreSQL guarantees the result is the same as if the transactions had run one after another, in some order. When it can't order them, it refuses one of them.
3. **Serialization failure**: This is the error PostgreSQL gives the transaction it refuses, with code `40001`. It means "nothing was saved; run me again".
4. **Deadlock**: This is two transactions each holding a lock the other is waiting for. Neither can go on, so PostgreSQL stops one with code `40P01`.
5. **Kitchen limit**: This is Mama's rule of 30 plates pending at once, checked inside the placement transaction against the sum of every pending order's quantity. It is a rule about many rows — including rows not yet inserted — which is why no single row lock can hold it.

## Choosing how the 30-plate rule is protected, out loud
<!-- bite: 09332277-7356-486e-9fba-f4b9437d7b4d -->

Three protections could hold a rule across many rows:

1. **Serializable with a whole-transaction retry (chosen).** PostgreSQL watches what each Serializable transaction read and wrote, and refuses any pair it cannot order as if run one after another. The refusal is expected traffic; the re-run re-reads the sum and tells the truth. No bookkeeping exists to fall out of sync.
2. **One counter row (declined here).** A `kitchen` row holding the pending count, moved by the last-plate trick, puts the rule on one row and plain locks suffice. Faster when refusals are frequent — but every path that changes pending plates must remember to move it, and a forgotten path silently unprotects the rule. At this traffic, remembering is the expensive part.
3. **Locking pending orders with `select_for_update()` (rejected).** The danger is the order that doesn't exist yet, and PostgreSQL refuses `FOR UPDATE` beside an aggregate such as `SUM`, so the check cannot take the lock it would need. Repeatable Read changes nothing — both snapshots say 28.

Serializable's price: refusals are normal, a refusal means a retry, and a retry runs the whole transaction again. Step 2 follows from those three facts.

## Step 1: the kitchen limit in the transaction
<!-- bite: 5d8cebe8-281f-4ae3-b9d0-d0d2831f23d4 -->

The rule goes into `create_taking_portions` from 013, before the portions are taken. For this step it sits inside the same plain `transaction.atomic()` block, to isolate exactly what the block cannot do:

```python
from django.db.models import Sum

KITCHEN_LIMIT = 30


    def create_taking_portions(self, dish_id, quantity, total_naira):
        with transaction.atomic():
            pending = Order.objects.filter(status="pending").aggregate(
                plates=Sum("quantity")
            )["plates"] or 0
            if pending + quantity > KITCHEN_LIMIT:
                raise rule_broken(
                    "kitchen-full",
                    "The kitchen is full right now. Try again in a few minutes.",
                )
            # ...013's guarded update and insert, unchanged...
```

The in-memory repository grows the same check over its stored orders: sum the quantities of its pending dicts, refuse `kitchen-full` past 30. In one process that is already safe — sequential calls cannot interleave — and it stays a labelled fake: no snapshots, no refusals, no retry.

## Step 1: the race itself
<!-- bite: b1e8387f-67b4-4580-af7e-ad9e13f17486 -->

Now the lunch rush. 28 plates are waiting. Ada orders 2 jollof and Bayo orders 2 rice at the same moment, in two transactions:

1. Ada's transaction sums the pending plates: 28. 28 + 2 is fine.
2. Bayo's transaction sums the pending plates: 28. Ada hasn't committed, so he can't see her order. Fine.
3. Ada's takes 2 jollof and inserts her order. Commits.
4. Bayo's takes 2 rice and inserts his order. Commits.

32 plates are waiting. The two transactions touched **different** dish rows and inserted **different** order rows, so no row lock ever made one wait for the other. Every step of Step 1's code ran exactly as written.

**Done when** you can trace both orders to 32 pending plates and name why neither lock nor level noticed — the rows they wrote never met.

## Seeing write skew
<!-- bite: ca3e586c-7882-48fc-b09b-df1ea694bec4 -->

Ada's and Bayo's orders against the 30-plate limit, at Read Committed and at Serializable. 28 + 2 + 2 = 32 is the break; the Serializable path ends at exactly 30.

![28 plates waiting and a limit of 30: at Read Committed, Ada and Bayo each count 28, each add 2 to different rows, both commit, and 32 plates are waiting; at Serializable, Ada commits, Bayo's commit is refused with 40001, his retry counts 30, and he is told the kitchen is full](../../../images/django3-write-skew.svg)

## Step 2: Serializable, and the retry helper
<!-- bite: 1ca271c4-b292-4fe1-8e7f-b4a5c6f59e1f -->

At **Serializable**, PostgreSQL watches what each transaction read and what each one wrote. If Ada's writes change what Bayo read — his sum — and the two can't be put in an order that gives the same result, it refuses one with `40001`. Nothing of that transaction is saved. That refusal is not a bug; it's PostgreSQL saying "run me again". When Bayo's transaction runs again, Ada's order has committed, the sum says 30, and he gets `kitchen-full`. Correct.

`mama_put_api/transactions.py` from 015 grows the retry. Two additions: a reader for PostgreSQL's error code — Django wraps the driver error, so the code is found by walking the exception's `__cause__` chain for a `sqlstate` — and the loop that re-runs the whole callable:

```python
import random
import time

RETRYABLE_PG_CODES = {"40001", "40P01"}  # serialization failure, deadlock


def pg_error_code(error):
    current = error
    while current is not None:
        code = getattr(current, "sqlstate", None)
        if code:
            return code
        current = current.__cause__
    return None


def in_serializable_transaction(work, tries=3):
    for attempt in range(1, tries + 1):
        try:
            return in_transaction_at("serializable", work, read_only=False)
        except Exception as err:
            if pg_error_code(err) not in RETRYABLE_PG_CODES or attempt == tries:
                raise
            delay = 0.02 * (2 ** attempt)
            time.sleep(delay / 2 + random.uniform(0, delay))
```

The first refused try waits on a 40 ms base (attempt 1: `0.02 × 2`), the second on 80 ms, each with up to half again in random jitter, so two refused transactions don't retry in lockstep and clash again. A refusal that is not one of the two codes — and every `AppError` kind this subject raises, which carries no `sqlstate` at all — propagates at once: the retry exists for PostgreSQL's refusals, not for business answers.

## Step 2: the placement through the helper
<!-- bite: 57611891-ad2f-41ad-b599-59060a4206a9 -->

`create_taking_portions` now wraps its whole body as the callable, and translates a refusal that survives all three tries into the 409 kind a client can retry:

```python
    def create_taking_portions(self, dish_id, quantity, total_naira):
        def work():
            pending = Order.objects.filter(status="pending").aggregate(
                plates=Sum("quantity")
            )["plates"] or 0
            if pending + quantity > KITCHEN_LIMIT:
                raise rule_broken(
                    "kitchen-full",
                    "The kitchen is full right now. Try again in a few minutes.",
                )
            updated = Dish.objects.filter(
                id=dish_id, available=True, portions_left__gte=quantity
            ).update(portions_left=F("portions_left") - quantity)
            if updated == 0:
                # ...013's classification re-read, unchanged...
                raise rule_broken("dish-unavailable", "...")
            order = Order.objects.create(
                dish_id=dish_id, quantity=quantity, total_naira=total_naira, status="pending"
            )
            return order_to_dict(order)

        try:
            return in_serializable_transaction(work)
        except Exception as err:
            if pg_error_code(err) in RETRYABLE_PG_CODES:
                raise conflict(
                    "busy-try-again",
                    "Lots of orders right now. Please try again.",
                ) from None
            raise
```

`change_quantity` from 015 gets the same wrap, with one added check inside its locked block: when the edit *increases* the quantity, `pending + difference > KITCHEN_LIMIT` refuses `kitchen-full` — the pending sum includes this order's current quantity, so the difference is exactly what the edit adds to the pass. Giving plates back never trips the limit. The in-memory versions keep their plain sequential checks: one process has no snapshots to refuse and no retry to run, and the fake says so by simply not having the machinery.

**Done when** a refused placement re-read the sum on its second try and answered `kitchen-full` — never a bare 500 for a `40001` that three tries could have absorbed — and every non-retryable refusal still propagates on its first try.

## Step 2: the rules for the retry
<!-- bite: 6f017780-a57e-49be-ad6c-b4be638cb9f9 -->

The retry is simple, but it has rules, and breaking them brings the races back.

1. **The whole transaction runs again, from `BEGIN`.** Not just the last statement. The sum must be read again, or the retry decides from the old 28. That is why the callable, not a statement, is the unit of retry — and why each try re-enters `in_transaction_at` and re-issues its `SET TRANSACTION` as the first statement of a fresh block.
2. **Nothing outside the database happens inside `work`.** No email, no payment call, no message to a queue. A retried transaction would do it twice. Do those after the commit; the background-jobs arc shows the safe shapes for deferring them.
3. **Few tries, with a growing, random wait.** Three tries here. Two busy transactions retrying at the same instant just clash again — the jitter is what separates them.
4. **Every transaction that can break the rule must be Serializable.** PostgreSQL only checks Serializable transactions against each other. Placement and quantity edits both add plates, so both run through the helper. A future path that only *lowers* the pending count — collecting orders, say — breaks no rule by running at the default level.

## Step 3: batch restock, locked in id order
<!-- bite: 4977b6ab-453f-459b-be22-3f8f09d871cc -->

The kitchen tablet restocks several dishes at once at the start of a shift: `POST /menu/restock`, one transaction, one update per dish. The body is `{"items": [{"dish_id": 1, "add": 10}, {"dish_id": 2, "add": 5}]}` — an object wrapping the list, because the door's `decode_body` reads JSON objects and has since 008; a bare-list top level would be refused as a non-object body before any checker ran. The door, `validate_restock_batch` in `mama_put_api/validation.py`, checks the list and every item inside it, stripping unknown keys by building clean dicts:

```python
def validate_restock_batch(data):
    issues = []
    items = None
    if "items" not in data:
        issues.append(_issue("body", "items", "items is required"))
    elif type(data["items"]) is not list:
        issues.append(_issue("body", "items", "items must be a list"))
    elif len(data["items"]) == 0:
        issues.append(_issue("body", "items", "items must not be empty"))
    else:
        items = []
        for index, raw in enumerate(data["items"]):
            if type(raw) is not dict:
                issues.append(_issue("body", f"items[{index}]", "each item must be an object"))
                continue
            dish_id, add = None, None
            if "dish_id" not in raw:
                issues.append(_issue("body", f"items[{index}].dish_id", "dish_id is required"))
            elif type(raw["dish_id"]) is not int:
                issues.append(_issue("body", f"items[{index}].dish_id", "dish_id must be a whole number"))
            elif raw["dish_id"] < 1:
                issues.append(_issue("body", f"items[{index}].dish_id", "dish_id must be above 0"))
            else:
                dish_id = raw["dish_id"]
            if "add" not in raw:
                issues.append(_issue("body", f"items[{index}].add", "add is required"))
            elif type(raw["add"]) is not int:
                issues.append(_issue("body", f"items[{index}].add", "add must be a whole number"))
            elif raw["add"] == 0:
                issues.append(_issue("body", f"items[{index}].add", "add must not be 0"))
            elif raw["add"] < -200 or raw["add"] > 200:
                issues.append(_issue("body", f"items[{index}].add", "add must be between -200 and 200"))
            else:
                add = raw["add"]
            if dish_id is not None and add is not None:
                items.append({"dish_id": dish_id, "add": add})
    if issues:
        raise ValidationFailed(issues)
    return {"items": items}
```

The service sorts before the repository ever sees the items — `sorted` on the clean dicts copies rather than mutating the door's list, and sorting the ids as integers (the door already proved them ints) puts 9 before 10, where text sort would not:

```python
    def restock_many(self, items):
        ordered = sorted(items, key=lambda item: item["dish_id"])
        return self._repository.restock_many(ordered)
```

The view answers 200 with `{"data": [...updated dishes...]}`; the pattern `path("menu/restock", views.restock_batch)` joins `menu/urls.py`, and the `<int:dish_id>` converter on the item patterns means the word `restock` can never be swallowed as an id.

**Done when** a batch with one bad item answers one 400 listing that item's issue at its `items[<index>]` path, and a good batch answers the updated dishes in id order whatever order the tablet sent them in.

## Step 3: the circle
<!-- bite: ee9b73b1-d643-47d2-ac28-3e4cf36e910a -->

Tunde's tablet sends jollof then rice, Kemi's sends rice then jollof. Without the sort, at the same moment: Tunde's transaction updates jollof and holds its row lock; Kemi's updates rice and holds its; Tunde's now wants rice and waits; Kemi's now wants jollof and waits. Each waits for the other, forever — until PostgreSQL's deadlock timeout, about a second, finds the circle and stops one transaction with `40P01`. The retry helper would cope, since `40P01` is retryable; better is never to deadlock.

## Step 3: the sorted loop
<!-- bite: de0df2ea-b02b-488c-a728-275e3e25d6c0 -->

The repository loop itself is 015's relative update per dish, inside one atomic block, with one deliberate batch decision: a missing dish or a below-zero correction refuses the *whole* batch and rolls it back, rather than quietly restocking the dishes that exist. A shift-start tablet wants to be told which id was wrong, with nothing half-applied:

```python
    def restock_many(self, items):
        try:
            with transaction.atomic():
                dishes = []
                for item in items:
                    updated = Dish.objects.filter(id=item["dish_id"]).update(
                        portions_left=F("portions_left") + item["add"]
                    )
                    if updated == 0:
                        raise not_found("Dish", item["dish_id"])
                    dish = Dish.objects.filter(id=item["dish_id"]).first()
                    dishes.append(dish_to_dict(dish))
                return dishes
        except IntegrityError:
            raise rule_broken(
                "not-enough-portions",
                "That batch would take a dish below 0 portions.",
            ) from None
```

Now both tablets lock jollof (id 1) first. Kemi's transaction waits at jollof, *before* it holds rice, so Tunde can finish. Waiting, not deadlocking. The in-memory loop walks the same sorted items through its own restock logic and raises the same kinds; single-process, it cannot deadlock and cannot prove that it can't — the proof is the sorted Postgres loop under two simultaneous batches, in Practice.

**Done when** two opposite-order batches fired together ten times all answered 200, with no `40P01` refused transaction anywhere in the server's output.

## Seeing the deadlock
<!-- bite: 8670a8e4-0f70-44db-8d93-a615b007822f -->

Two batch restocks, in opposite orders and in the same order.

![Tunde's batch locks jollof then wants rice while Kemi's locks rice then wants jollof: each waits for the other in a circle until Postgres stops one with 40P01 after a second; sorted by dish id, both lock jollof first, so Kemi waits before holding anything and Tunde finishes](../../../images/django3-deadlock.svg)

## Step 4: proving it with two threads
<!-- bite: 5bc3b4af-2025-451e-a216-83b5968d8635 -->

A race needs two connections and a pause in the middle, or it passes by luck. Each server thread owns one Django connection (012), so two threads are two transactions. The probe is a plain script in `tests/test_kitchen_limit_race.py`, in the house style of 012's fake test — settings lines, then code. First seed the state it assumes, in `manage.py shell`: no pending orders except one of 28 plates (`Order.objects.create(dish_id=1, quantity=28, total_naira=42000, status="pending")` after clearing pending rows).

```python
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mama_put_api.settings")

import django

django.setup()

import threading

from django.db import connection, transaction
from django.db.models import Sum

from mama_put_api.transactions import pg_error_code
from orders.models import Order

barrier = threading.Barrier(2)
outcomes = {}


def place(name, dish_id):
    pending = None
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
            pending = Order.objects.filter(status="pending").aggregate(
                plates=Sum("quantity")
            )["plates"] or 0
            barrier.wait(timeout=10)
            Order.objects.create(
                dish_id=dish_id, quantity=2, total_naira=3000, status="pending"
            )
        outcomes[name] = ("placed", pending)
    except Exception as err:
        outcomes[name] = ("refused", pg_error_code(err))
    finally:
        connection.close()


threads = [
    threading.Thread(target=place, args=("ada", 1)),
    threading.Thread(target=place, args=("bayo", 2)),
]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()

print(outcomes)
assert sorted(kind for kind, _ in outcomes.values()) == ["placed", "refused"]
refused_code = next(value for kind, value in outcomes.values() if kind == "refused")
assert refused_code == "40001", refused_code
print("one placed from 28, one refused 40001: the refusal the retry helper absorbs")
```

The barrier is the pause that makes the race deterministic: both sums (28 and 28) happen before either insert, exactly the interleaving that breaks the rule. Which thread wins is not deterministic and is not asserted. Note the probe does *not* use the retry helper — it runs each transaction once and asserts the refusal itself, which is the event the helper exists to absorb; the helper's retry is proved over HTTP in Practice.

Run it (`python tests/test_kitchen_limit_race.py` from the project root): one thread places, the other is refused `40001`. Then reseed to 28 and change the one word in the cursor statement to `READ COMMITTED`: both place, the assert fails, and 32 plates stand pending. That failing version is worth seeing once. Restore `SERIALIZABLE` afterwards, and reseed before any rerun — the winner's order stays in the table (28 + 2 = 30 pending after a pass), and the testing arc later gives each test a clean database.

**Done when** the probe passes at Serializable, fails at Read Committed with 32 pending plates standing as evidence, and the level word is restored.

## Counting again: the pin moves 11 → 12
<!-- bite: bf15772b-22fa-4383-b948-6bd5a81560a8 -->

$\text{new pairs} = 1$ (POST `/menu/restock` — the kitchen limit changes answers on existing pairs, and births none). $\text{public} = 11 + 1$ (put the values in). $\text{public} = 12$ (add). $\text{pin} = 12 + 0 + 0$ (put the values in). $\text{pin} = 12$ (add).

**Answer: the pin is now 12 — 12 public + 0 login + 0 permission.** Public, by 013's counting rule, the hatch still being the placeholder guard. Behavior changed more than in any lesson since the last plate — refusals, retries, a protected limit — and the count again counts only pairs: one born, one added.

## Worked example 1: 28 plates, two orders of 2, both pass
<!-- bite: 0d9c665b-8189-4bd8-a932-65e06cd61d1f -->

**What we know.** 28 plates pending against a limit of 30. Ada orders 2 jollof, Bayo orders 2 rice, at the same moment, before Step 2's helper exists. **What we want.** Each check's reading, and the pending total afterwards.

1. Ada's sum: 28. Check: 28 + 2 = 30, and 30 > 30 is false. Pass.
2. Bayo's sum, before Ada commits: 28 — her order is invisible to him. Check: 28 + 2 = 30. Pass.
3. Ada's guarded update takes 2 jollof portions; her order inserts; commit. Pending now truly 30.
4. Bayo's guarded update takes 2 rice portions — a different dish row, held by nobody; his order inserts; commit. Pending now truly 32.

**Answer: 32 plates pending against a limit of 30, with no lock ever contended and no check ever false.** Write skew is not a wrong check; it is two right checks performed on the same snapshot of the world.

## Worked example 2: the retry recounts 30, and three refusals answer busy
<!-- bite: ff7b66fd-c588-428d-b49c-874eb25a709d -->

**What we know.** The same 28 pending plates and the same two orders, now through `in_serializable_transaction`. **What we want.** Bayo's final answer, the waits behind it, and the answer had every try been refused.

1. Try 1: Bayo sums 28, passes his check, takes portions, inserts — and PostgreSQL refuses the transaction, `40001`, because Ada's committed insert changed what his sum read and the pair cannot be ordered serially. Nothing of Bayo's try 1 is saved. Wait: base delay 0.02 × 2¹ = 0.04 seconds, sleeping half of it plus a random share of it.
2. Try 2, whole transaction from `BEGIN`: Bayo sums again — now **30**, Ada's committed order included. Check: 30 + 2 = 32 > 30. Refusal spoken in the business kind: 422 `kitchen-full`. No third try runs; a business refusal is not a retryable code.
3. Had lunch rush refused all three tries at the database level instead: try 3 raises out of the helper, the repository catches the surviving `40001` and raises `conflict("busy-try-again", ...)`. **409**, the one refusal a client may simply send again.

**Answer: one `kitchen-full` 422 by re-reading, and a 409 only when the database refuses three times running.** The retry did not weaken the check — it is what made the check's second reading possible.

## Worked example 3: two batch restocks, opposite orders and sorted
<!-- bite: 3152daad-3539-455e-8aec-df4306143923 -->

**What we know.** Dish 1 (jollof) and dish 2 (rice). Tunde's batch adds 10 to dish 1 and 5 to dish 2; Kemi's adds 5 to dish 2 and 10 to dish 1; both tablets fire together. **What we want.** The waits, unsorted and sorted.

1. Unsorted: Tunde's first update locks dish 1. Kemi's first update locks dish 2. Tunde's second update wants dish 2 — held — and waits. Kemi's second wants dish 1 — held — and waits. A circle: each holds what the other waits for.
2. After about a second PostgreSQL's deadlock detector finds the circle and stops one transaction, `40P01`. The other's two updates commit alone.
3. Sorted, both batches become [1, 2]. Tunde locks 1 then 2 and commits; Kemi waited at dish 1 from the start, holding nothing, then proceeds 1, then 2.
4. Both batches' adds land exactly once: dish 1 gains 10 + 10, dish 2 gains 5 + 5.

**Answer: unsorted can deadlock and lose a transaction to `40P01`; sorted only ever waits, and waiting ends.** The sort didn't speed anything up — it made the circle structurally impossible.

## The Python in this lesson
<!-- bite: 26cb28a4-1b60-465c-9395-df85be93da30 -->

1. **`getattr(current, "sqlstate", None)` walking `__cause__`**: Django wraps the driver error; its cause chain carries PostgreSQL's code. Errors with no code come back `None` and are never retried.
2. **`for attempt in range(1, tries + 1)` with `attempt == tries` re-raising**: The last try must not sleep into a fourth. Raising hands the exhausted refusal to `busy-try-again` exactly once.
3. **`delay / 2 + random.uniform(0, delay)`**: Half the doubled base is certain, half is jitter — two refused transactions draw different waits, which stops the retry convoy.
4. **`sorted(items, key=lambda item: item["dish_id"])`**: The door's clean dicts by proven-integer id; `sorted` copies, so the view's list is not mutated.
5. **`for index, raw in enumerate(data["items"])`**: Issues named by position — `items[1].add` — so the tablet learns which item was malformed.
6. **`threading.Barrier(2)` and `barrier.wait(timeout=10)`**: Both threads park until both have summed, then race together. The timeout makes a broken probe fail loudly instead of hanging.

## Common pitfalls and traps
<!-- bite: 20e17d62-0224-4b1c-8f7c-471ae7a36283 -->

1. **Using Serializable without a retry.** Refusals are normal at Serializable; without the loop they reach customers as 500s.
2. **Retrying only the last statement.** The decision came from an earlier read — re-run the whole transaction, sum included, or it decides from the old 28.
3. **Side effects inside a transaction that may be retried.** The email goes out twice for an order that was refused. Anything outside the database happens after the commit.
4. **Making only some of the rule's transactions Serializable.** PostgreSQL only checks Serializable transactions against each other — every path that can add plates must check the limit inside one.
5. **Locking the same rows in different orders.** That is how deadlocks are made, one tablet's [1, 2] against another's [2, 1]. Sort by id before the first lock is taken.
6. **Reading the sum outside the transaction, then checking inside.** A check is only as fresh as its read. The sum, the decision and the writes share one transaction or the gap reopens.

## Check your understanding
<!-- bite: 4a69ab9c-7fb2-43ab-ab4c-4e0e8708bc71 -->

Try each one before you open the answer.

1. <!-- q: open id="f4c1e5d8" -->
   28 plates are waiting, and the limit is 30. Ada orders 2 jollof and Bayo orders 2 rice at the same moment, at Read Committed. Why doesn't a row lock stop them both getting through?

   <details><summary>Answer</summary>

   They lock different rows: Ada's takes the jollof row and inserts her own order, Bayo's takes the rice row and inserts his. Neither ever waits for the other. Each counted 28 before the other committed, so each check passed, and 32 plates end up waiting — worked example 1.

   </details>

2. <!-- q: mcq id="61feb47b" -->
   At Serializable, Bayo's transaction is refused with `40001`. What should the code do?

   - [x] Run the whole transaction again from `BEGIN`, a few times at most
   - [ ] Run only the failed insert again
   - [ ] Tell Bayo his order was placed, because the refusal is advisory
   - [ ] Switch to Read Committed and try again, since it never refuses

   <details><summary>Answer</summary>

   Run the whole transaction again. Nothing was saved, and the retry must read the sum again: it will now see Ada's order, count 30, and answer `kitchen-full` — worked example 2.

   </details>

3. <!-- q: open id="921e07fa" -->
   Why must no email be sent inside the function passed to `in_serializable_transaction`?

   <details><summary>Answer</summary>

   Because that function can run more than once. If the first try sends an email and is then refused with `40001`, the retry sends it again, even though only one order was saved. Anything outside the database happens after the commit succeeds.

   </details>

4. <!-- q: mcq id="8c6f0d47" -->
   Tunde's batch locks jollof then rice. Kemi's locks rice then jollof. What stops them deadlocking?

   - [x] Sorting each batch by dish id, so both lock jollof first
   - [ ] Running both at Serializable
   - [ ] A longer deadlock timeout in PostgreSQL settings
   - [ ] Using `select_for_update()` on both dishes

   <details><summary>Answer</summary>

   A deadlock needs the same locks taken in different orders. Sorted, both take jollof first, so Kemi waits before she holds anything, and Tunde can finish. Serializable or a lock would still take the locks in opposite orders — worked example 3.

   </details>

5. <!-- q: gap id="9dc94129" answers="40001" -->
   The PostgreSQL error code for a serialization failure, which means "nothing was saved; run me again", is ___.

   <details><summary>Answer</summary>

   `40001`. A deadlock is `40P01`. The retry helper retries both, and walks Django's cause chain to find either code.

   </details>

6. <!-- q: exact id="502d9a31" answer="12" -->
   One public pair is added, POST `/menu/restock`; the kitchen limit changes answers on existing pairs only. The pin was 11 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   12. Public becomes 11 + 1 = 12, and the pin is 12 + 0 + 0 = 12 — the derivation in "Counting again".

   </details>

## Check your understanding: worked problems
<!-- bite: 6cb8f670-9372-49f8-ae74-deabb0614d27 -->

Work each one before you open the answer.

1. <!-- q: exact id="f7be3ee1" answer="31" -->
   25 plates are pending against a limit of 30. Two orders of 3 plates each arrive at the same moment at Read Committed; both sum 25, both checks pass, both commit. How many plates are pending afterwards?

   <details><summary>Answer</summary>

   31. Each check read 25 + 3 = 28, within the limit — comparing against a snapshot the other order had not yet joined. Together: 25 + 3 + 3 = 31, one over the limit no single check ever saw.

   </details>

2. <!-- q: exact id="a7ed236e" answer="422" -->
   At Serializable, Ada's order for 4 plates commits, taking the pending total from 25 to 29. Bayo's transaction, which had summed 25, is refused `40001` and retries whole. His order is for 3 plates. What status answers his retry?

   <details><summary>Answer</summary>

   422. The retry re-reads the sum as 29, and 29 + 3 = 32 > 30, so it raises the `kitchen-full` kind — `rule_broken`, which the handler maps to 422. A business refusal is not retried further.

   </details>

3. <!-- q: exact id="fb425289" answer="3" -->
   Two batch restocks are sorted by dish id before locking. One batch names dishes 7 and 3, in that order. Which dish does its first update lock?

   <details><summary>Answer</summary>

   3. Sorted ascending by integer dish id, the batch becomes [3, 7] and dish 3's row lock is taken first — the same first lock every other sorted batch touching dish 3 takes, so no circle can form.

   </details>

4. <!-- q: exact id="73eb14a8" answer="12" -->
   From the pin 11 = 11 public + 0 login + 0 permission, one public pair (POST /menu/restock) is added. What is the pin?

   <details><summary>Answer</summary>

   12. Public 11 + 1 = 12, pin 12 + 0 + 0 = 12.

   </details>

## Practice — independent task
<!-- bite: b5e44d52-7f7a-4e4d-bf5c-3bbe9f148cd0 -->

Break it, fix it, then flood it:

1. Run the race probe at Serializable (passes), reseed, switch its level word to `READ COMMITTED` (fails, 32 pending), restore `SERIALIZABLE`.
2. Seed exactly 28 pending plates. Fire 10 orders of 2 plates at once with `curl ... &`, mixing dish 1 and dish 2. Predict before sending: how many 201s, and what the rest answer.
3. Fire two opposite-order batch restocks together — `{"items": [{"dish_id": 1, "add": 10}, {"dish_id": 2, "add": 5}]}` and its reverse — ten times. Watch the server output.

**Done when** the probe passed at Serializable and failed at Read Committed; the ten parallel orders left exactly 30 plates pending, with the winners answered 201 and the rest `kitchen-full` (422) or `busy-try-again` (409) and no 500 among them; and the twenty batch restocks all answered 200 with no `40P01` refused transaction in the output.

## Tradeoffs, limits and extensions
<!-- bite: 1e93fa15-9dca-4cca-a030-21911d5243aa -->

Serializable buys the rule with no bookkeeping: any future path that adds plates inherits protection the moment it runs through the helper, and the refusal traffic at Mama Put's scale is a handful of cheap re-reads. The cost lands under load that hurts: sustained contention turns refusals into retries, retries into latency, and the third refusal into a 409 the client must send again — honest answers, but answers a counter row would never need to give, since one guarded update on one row serializes without refusing anyone.

Two limits stay visible. The helper's retry is only as safe as the callable's purity: one `print`, one webhook, one queue push inside `work` is one duplicate per refusal, and nothing in the helper can see it happen. And `pg_error_code` reads a `sqlstate` off Django's wrapped error cause chain — driver behaviour the live run verifies on the recorded pin, written here as the shape the code must handle, not as a promise the wrapper never changes.

## Your project so far
<!-- bite: e98c6ccc-bc5c-4a63-af33-19a9b4fd86cc -->

```text
mama-put-api/
├── .venv/                  ← the project's Python environment (never commit)
├── .env                    ← POSTGRES_* values (never commit) · .env.example committed
├── manage.py               ← runserver / startapp / makemigrations / migrate / shell
├── check_door.py           ← throwaway scratch proof (delete it)
├── tests/
│   ├── test_menu_service.py← fake test with settings lines; still no server
│   ├── test_orders_service.py← orders kinds over the menu service (009 practice)
│   └── test_kitchen_limit_race.py← NEW: two threads, barrier, one refused 40001
└── mama_put_api/           ← the project package
    ├── settings.py         ← DATABASES PostgreSQL + CONN_MAX_AGE 60, from .env
    ├── middleware.py       ← RequestId + ErrorHandler + KitchenOnly (menu, orders, summary read)
    ├── validation.py       ← the door, now including validate_restock_batch
    ├── errors.py           ← kinds + STATUS_FOR_KIND + problem_body
    ├── wiring.py           ← both builders construct Postgres repositories
    ├── urls.py             ← open_shop + include(menu) + include(orders) + handler404
    ├── transactions.py     ← in_transaction_at + in_serializable_transaction + pg_error_code
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── migrations/         ← 0001_initial (Dish)
    ├── urls.py             ← specials, item, collection, restock, batch restock patterns
    ├── views.py            ← restock_dish + restock_batch added
    ├── services.py         ← restock + restock_many (sorted); raises kinds
    ├── models.py           ← Dish proper — fields + three check constraints
    └── repositories.py     ← restock + restock_many (sorted loop locks in id order)
orders/                     ← the app, at the project root
    ├── migrations/         ← 0001_initial (Order, depends on menu 0001)
    ├── urls.py             ← POST orders + PATCH order + GET summary
    ├── views.py            ← create/change/summary views
    ├── services.py         ← place + change_quantity + summary
    ├── models.py           ← Order proper — foreign key PROTECT + three constraints
    └── repositories.py     ← kitchen limit at Serializable in place and change_quantity

mama-put-db (container)     ← postgres, recorded tag; menu and orders both live here
```

$\text{files} = 24 + 1$ (put the values in: 24 files after 015, one new file). $\text{files} = 25$ (add). Eight existing files changed; the count moves only for the race probe, asserted beside the tree in the diagram script.

Pin moved: 12 operations, 12 public + 0 login + 0 permission — batch restock born in this lesson. The core backend's data races are closed: single-plate, restock, edit, summary, limit and deadlock each have their mechanism, stated in the open.

## Before moving on
<!-- bite: 1872f0b7-b5e7-4ed8-8bff-794d15a8e5c8 -->

**Done when** the probe refused one thread with `40001` at Serializable and placed both at Read Committed, ten parallel 2-plate orders left exactly 30 pending with no 500 among the refusals, twenty opposite batch restocks finished with no `40P01`, and you can re-derive the pin's pair story — 8 at the last plate, 11 at restock/edit/summary, 12 at batch restock — without looking.

**Next:** [[backend/frameworks/django/03-designing-the-api-properly/017-listing-1|017 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]. Filters, search, sort, field selection and page numbers, built safely on top of the ORM — and soon thousands of orders for the kitchen screen to ask after.

## Related
<!-- bite: 2465a87c-cc9e-4a46-b571-89c03cdb17af -->

- [[backend/frameworks/django/02-the-core-backend/015-transactions-and-isolation-1|Previous: Transactions and Isolation 1]]
- [[backend/frameworks/flask/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2 in Flask]] — the same limit and deadlock, with the retry around hand-written transactions
- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]]: write skew and the retry, stepped through on two connections
- [[databases/index|Databases]]: how PostgreSQL's Serializable watches reads and writes

## About this lesson
<!-- bite: 07005137-3cbc-422b-8c03-ee8fe0c325c2 -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so the two-thread probe (per-thread connections, the barrier interleaving, the `40001` surfacing through commit), the serializable retry loop's sleeping and jitter, `pg_error_code`'s walk of Django's wrapped cause chain, the `busy-try-again` translation after three refusals, and the deadlock detector's timing are written-not-run and queued for the live run — recorded pin first. The write-skew, retry and lock-order arithmetic printed here is asserted by `scripts/diagrams/django_batch3.py`, and the equivalent plain SQL was applied verbatim on the locally present, labelled scratch image `postgres:16-alpine` while writing, with two interleaved sessions via dblink: both Serializable transactions summed 28 pending plates, the first committed its 2 plates, the second transaction's insert was refused with a serialization failure and rolled back, leaving 30 pending. No version is pinned by the subject: the image tag printed in 011 is recorded-while-writing, per the stub and index stating none.
- **Level:** Intermediate → Advanced. Lesson 16 of [[backend/frameworks/django/index|Django]], part 2 of 2 on transactions and isolation. Covers write skew on a rule across many rows (the 30-plate kitchen limit), Serializable with a whole-transaction retry and its rules, the single-counter-row alternative declined aloud, deadlocks and locking in dish-id order with batch restock, and a two-thread race probe — and the pin moving 11 to 12, derived in-lesson. Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order.
