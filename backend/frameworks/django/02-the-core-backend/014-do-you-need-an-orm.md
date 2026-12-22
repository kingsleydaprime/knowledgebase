---
id: e6ab079f-602d-4960-8d19-d8b7f7d6947c
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 12cc4ca8-ef19-4e90-9963-0e4a6b1564f9 -->

You should have finished [[backend/frameworks/django/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/django/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/django/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: models and their migrations, two repositories on Postgres, and the last plate going to exactly one customer.

After this lesson you will be able to:

1. Say what Django's ORM has been doing for you, and what it costs.
2. Say why leaving it is a bigger decision in Django than in Flask or Express.
3. Count the queries a loop sends, and bring the number down.
4. Spot a query the ORM can't say, and write that one in SQL safely.
5. Decide, method by method, where the line sits.

## What an ORM is
<!-- bite: 73f1c3fb-8f35-4c21-9f75-32ffa41dab89 -->

In most frameworks you start with hand-written SQL and ask whether to add an ORM. In Django you've had one since your first model. `Dish.objects.filter(id=7)` is a query you never wrote: Django built the SQL, ran it, and handed you a `Dish`.

So the question here turns round. You already have an ORM. When is it the right tool, and when should you step outside it?

Think of it like washing plates. Django's ORM is a dishwasher that came with the kitchen. You load it, press start, and clean plates come out. It would be strange to wash everything by hand beside it. But a delicate glass still goes in the sink. **Where the picture stops working:** a dishwasher that goes wrong leaves dirty plates you can see. An ORM that sends too many queries still returns the right answer, only slowly, so you have to count.

## Where we stopped
<!-- bite: 3bd37b76-fea2-4304-b173-dba7cfcf2ae3 -->

`PostgresMenuRepository` has $5$ methods and `PostgresOrdersRepository` has $4$. All $9$ go through the ORM, and none of them contains a line of SQL. Even the guarded update that saves the last plate is `filter(…).update(…)` with an `F()`.

The services above them only ever see dictionaries. That matters in a moment, because it means you can change how one method talks to Postgres and nobody else finds out.

## Terms used in this lesson
<!-- bite: de61f602-05ec-4b61-9e39-d3af6427fcde -->

1. **ORM**: This is a library that writes SQL for you from your classes, and turns the rows that come back into objects.
2. **Lazy loading**: This is fetching a related row only when you first touch it. `order.dish` sends a query the first time you read it.
3. **N+1**: This is one query for a list, followed by one more query for every item in it.
4. **`select_related`**: This tells Django to bring a single related row along in the same query, using a join.
5. **Escape hatch**: This is the door an ORM leaves open for your own SQL. In Django it is `Model.objects.raw(…)` or a cursor from `django.db.connection`.
6. **Bound parameter**: This is a value sent to Postgres separately from the SQL text, so it can never be read as SQL.

## Seeing the choices
<!-- bite: 2f69c4d4-737d-471e-b319-34931599f672 -->

Three ways to reach the same Postgres from Django. The rest of Django is built on the first one.

![Three ways to reach Postgres from Django: the ORM, where Django writes the SQL and which migrations, the admin and login all use, raw on a model, where you write a SELECT and still get model objects, and a cursor, where you write any SQL and get plain rows](../../../images/django3-orm-choices.svg)

## Why leaving is expensive in Django
<!-- bite: e65603e6-5984-4352-93fb-cded923ed9ab -->

In Flask, an ORM is one library among many. In Django, other parts stand on it:

1. **Migrations** are made by comparing your models with what was there before. No models, no `makemigrations`.
2. **The admin site** builds its pages from your models.
3. **Login, permissions and sessions** are stored through models that come with Django.
4. **Forms** can be built straight from a model.

You could put SQLAlchemy beside all that. Then you'd describe every table twice and hold two sets of database connections, and a transaction opened by one would not cover the other. So the useful choice in Django isn't "ORM or no ORM". It is "ORM, or one query in SQL".

## What it buys you, and what it costs
<!-- bite: 8a486f35-5135-44f5-bd55-8577343f5c64 -->

**What it buys.** You don't write the plain queries. Your values are always bound parameters. Tables, models and migrations come from one description. And `Order.objects.select_related("dish")` gets orders with their dishes without a join written by hand.

**What it costs.** You don't see the SQL unless you look. A harmless loop can send a query per row. And some things Postgres can do have no ORM spelling, so you either do without them or write them yourself.

## Worked example 1: the loop that sends 13 queries
<!-- bite: adbf8f39-ce20-422a-8409-465318697b9d -->

The kitchen screen lists $12$ orders with the name of each dish:

```python
for order in Order.objects.order_by("id"):
    print(order.id, order.dish.name)
```

**What we know.** There are $12$ orders. The loop's query gets the orders. Each `order.dish` sends one more.

**Unknown.** How many queries is that?

$$
\begin{aligned}
\text{queries} &= 1 + N \\
&= 1 + 12 \\
&= \mathbf{13}
\end{aligned}
$$

It is still $13$ if every order is for jollof. Django doesn't remember that it already loaded that dish for a different order.

**The fix** is to say up front that you'll need the dishes:

```python
for order in Order.objects.select_related("dish").order_by("id"):
    print(order.id, order.dish.name)
```

Now it is $1$ query with a join. `prefetch_related("dish")` would send $2$: the orders, then all their dishes together.

**In words.** The slow version isn't wrong, and it won't raise an error. At $12$ orders nobody notices. At $1{,}000$ orders it sends $1{,}001$ queries.

![Queries sent to list 12 orders with their dish names: 13 when each order's dish is loaded lazily, 2 with prefetch_related and 1 with select_related](../../../images/django3-orm-counts.svg)

## Counting instead of guessing
<!-- bite: f09a87f0-8bdd-4108-ba71-c6079472f734 -->

A test can hold the number still, so nobody brings the loop back by accident:

```python
def test_kitchen_list_is_one_query(self):
    with self.assertNumQueries(1):
        rows = [
            (order.id, order.dish.name)
            for order in Order.objects.select_related("dish").order_by("id")
        ]
```

If someone removes `select_related`, this fails and prints every query that ran. To look at one query's SQL without a test, `print(Order.objects.select_related("dish").query)`.

## Worked example 2: a query the ORM can't say
<!-- bite: 293d3e27-76d7-4279-a842-22cd036eb87c -->

Placing an order reads the dish first, for its price. Then the guarded update takes the portions. Those are two separate moments.

**What we know.** Jollof costs ₦$1{,}500$. Ada orders $2$ plates. After her order reads the price, and before it takes the portions, Mama raises it to ₦$1{,}800$.

**Unknown.** What is Ada charged, and what would it be if the price came from the moment the plates were taken?

$$
\begin{aligned}
\text{total} &= \text{price} \times \text{quantity} \\
\text{price read early} &: 1{,}500 \times 2 = 3{,}000 \\
\text{price when taken} &: 1{,}800 \times 2 = 3{,}600 \\
\text{difference} &= 3{,}600 - 3{,}000 = \mathbf{600}
\end{aligned}
$$

**In words.** Charging the price Ada saw may well be the rule Mama wants. But right now the code does it by accident. If the rule is "the price at the moment the plates are taken", the take and the price have to come from one statement. Postgres has that: `UPDATE … RETURNING`. Django's `.update()` gives back only how many rows changed, so there is no way to ask it for the price.

![Two moments in one order: the price is read as 1,500 naira, Mama raises it to 1,800, then 2 plates are taken, so the early price gives a total of 3,000 and the price returned by the UPDATE itself gives 3,600](../../../images/django3-orm-returning.svg)

## Stepping outside, safely
<!-- bite: eb10acaa-98f9-41ab-8647-c0502b15dcb3 -->

That one statement goes through a cursor. Everything around it stays Django:

```python
from django.db import connection, transaction

def take_portions(dish_id, quantity):
    """Take the portions and return the price at that moment, or None."""
    with connection.cursor() as cursor:
        cursor.execute(
            "UPDATE menu_dish SET portions_left = portions_left - %s "
            "WHERE id = %s AND available AND portions_left >= %s "
            "RETURNING price_naira",
            [quantity, dish_id, quantity],
        )
        row = cursor.fetchone()
    return None if row is None else row[0]

with transaction.atomic():
    price = take_portions(dish_id, quantity)
    if price is not None:
        Order.objects.create(
            dish_id=dish_id, quantity=quantity,
            total_naira=price * quantity, status="pending",
        )
```

## What keeps the cursor safe
<!-- bite: fc285d52-9fd0-4969-9392-0838d437b807 -->

Three things keep that code safe:

1. **The values are in the list, not in the text.** Each `%s` is a bound parameter. Never build that string with an f-string.
2. **It uses Django's own connection,** so `transaction.atomic()` covers the cursor and the ORM together. If the insert fails, the portions come back.
3. **It lives inside the repository.** The service still calls one method and gets a dictionary.

This is a pattern to know, not a change to make today. Mama Put keeps its ORM version.

## Where the line sits
<!-- bite: 3850d816-a62f-4fd6-bb16-2c34f1983fe9 -->

Use the ORM when the query is plain: create, get, list, filter, delete, or a guarded `update()` where a row count is enough. That is all $9$ of Mama Put's repository methods.

Write SQL when you need something the ORM has no words for, such as `RETURNING` on an update, or when a report has grown so tangled in ORM calls that the SQL would be easier to read.

Before you do, try the ORM's own tools first: `select_related`, `prefetch_related`, `F()`, and `values()` when you only need a few columns. Most slow Django pages need one of those, not raw SQL.

## The Python in this lesson
<!-- bite: 0a820e2f-6826-4c0b-809b-10968815d6ec -->

1. **`order.dish`**: This looks like reading an attribute, but the first read sends a query. After that, this one `order` object remembers the answer.
2. **`with connection.cursor() as cursor:`**: This opens a cursor and closes it at the end of the block, even if an error is raised inside.
3. **`cursor.fetchone()`**: This gives the next row as a tuple, or `None` when no row came back. That is why the price is `row[0]`.
4. **`self.assertNumQueries(1)`**: This is a Django test helper used with `with`. It counts the queries sent inside the block and fails if the number is different.

## Common mistakes
<!-- bite: 60c4d540-c655-4c79-b89d-6db953bd8702 -->

1. **Thinking Django hides N+1 from you.** It makes it easy to write and says nothing. Count.
2. **Reaching for raw SQL to fix a slow page.** The usual cause is a missing `select_related`.
3. **Writing `f"… WHERE id = {dish_id}"` inside `execute`.** That is SQL injection, and the ORM isn't there to stop you any more.
4. **Reading, changing and saving the pot.** `dish.portions_left -= 1` then `dish.save()` is the last-plate race again. Use `F()` with a guard.
5. **Adding a second ORM.** You'd describe the same tables twice, and nothing would keep the two in step.

## Check your understanding
<!-- bite: eb8f5697-44ac-4636-b423-5f27b95d78d3 -->

Try each one before you open the answer.

1. <!-- q: exact id="4f97f3fd" answer="26" accept="twenty-six" -->
   A page loops over $25$ deliveries and prints `delivery.rider.name` for each, with no `select_related`. How many queries does it send?

   <details><summary>Answer</summary>

   $1 + 25 = \mathbf{26}$: one for the deliveries, and one for each rider.

   </details>

2. <!-- q: mcq id="e29c8914" -->
   A page lists $40$ invoices and shows each one's single customer. Which change makes it exactly $1$ query?

   - [ ] `Invoice.objects.prefetch_related("customer")`
   - [x] `Invoice.objects.select_related("customer")`
   - [ ] `Invoice.objects.all()`
   - [ ] Wrapping the loop in `transaction.atomic()`

   <details><summary>Answer</summary>

   `select_related` joins the customer into the same query. `prefetch_related` sends $2$, and `atomic()` doesn't change how many queries run.

   </details>

3. <!-- q: mcq id="61b145a3" -->
   Why is replacing the ORM a bigger decision in Django than in Flask?

   - [ ] Django can't run raw SQL
   - [ ] Postgres only accepts Django's ORM
   - [x] Migrations, the admin and login are all built on Django's models
   - [ ] Flask has no ORMs to choose from

   <details><summary>Answer</summary>

   In Flask the ORM is a library you add. In Django other parts stand on it, so removing it means replacing them too.

   </details>

4. <!-- q: exact id="84a59841" answer="450" -->
   A buyer orders $3$ loaves. The price is read as ₦$900$, then changed to ₦$1{,}050$ before the loaves are taken. How many naira apart are the total from the early price and the total from the price at the moment of taking?

   <details><summary>Answer</summary>

   Early: $900 \times 3 = 2{,}700$. When taken: $1{,}050 \times 3 = 3{,}150$. The difference is $3{,}150 - 2{,}700 = \mathbf{450}$ naira.

   </details>

5. <!-- q: mcq id="fcd17a09" -->
   Which line is safe when `name` comes from a customer?

   - [ ] `cursor.execute(f"SELECT id FROM shop_item WHERE name = '{name}'")`
   - [ ] `cursor.execute("SELECT id FROM shop_item WHERE name = '" + name + "'")`
   - [x] `cursor.execute("SELECT id FROM shop_item WHERE name = %s", [name])`
   - [ ] `cursor.execute("SELECT id FROM shop_item WHERE name = '%s'" % name)`

   <details><summary>Answer</summary>

   Only the third sends the name separately from the SQL. The other three paste it into the text, where a quote mark can end the string and start new SQL.

   </details>

6. <!-- q: open id="0a65eed2" -->
   A teammate finds a slow page and wants to rewrite its repository in raw SQL. What do you ask them to do first?

   <details><summary>Answer</summary>

   Count the queries, with `assertNumQueries` or by logging them. If the count grows with the number of rows, it is an N+1, and `select_related` or `prefetch_related` fixes it in one line. Raw SQL is worth it only when the ORM truly can't say the query, and then only for that one query, with bound parameters, inside the repository.

   </details>

## Practice
<!-- bite: ca073cc6-9410-41b6-97e6-6153b830ce23 -->

Find out what your own code sends.

1. Write a test that creates $3$ orders and loops over them printing each dish's name, inside `assertNumQueries(1)`. Run it and read the failure: it should report $4$ queries.
2. Add `select_related("dish")` and run it again.
3. List your $9$ repository methods. Beside each one, write "ORM" or "SQL", with a reason.

**Done when** the test fails with $4$, then passes with $1$, and every method on your list has a reason beside it.

## Before moving on
<!-- bite: 5bdb7bd4-6719-4d4c-b8ca-592bed36ba81 -->

You already had an ORM. Now you know what it does for you, how to count what it sends, and how to step outside it for one query without losing your transaction.

**Next:** [[backend/frameworks/django/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]. Restocks that never get lost, a lock before deciding, and a kitchen summary whose numbers agree.

## Related
<!-- bite: a0979b1a-af18-468a-bd4a-19af5fc8baff -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — how one innocent loop becomes hundreds of queries
- [[backend/frameworks/django/02-the-core-backend/013-data-with-postgres-3|013 — Data with PostgreSQL 3]] — the guarded update, in the ORM's words
- [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|The same question in Flask]] — where the starting point is hand-written SQL

## About this lesson
<!-- bite: a1a1ad1e-a8ca-49e5-9a92-9f791df0787a -->

- **Not run yet:** written on 2026-12-22 without Django installed. Check on a real project that the loop sends $13$ queries for $12$ orders, that `assertNumQueries` fails at $4$ and then passes at $1$, and that the cursor's update rolls back with a failed insert. The counts and naira totals are asserted in `scripts/diagrams/django_batch3.py`.
- **Level:** Beginner → Intermediate. Lesson 14 of [[backend/frameworks/django/index|Django]]. Covers what Django's ORM does and what stands on it, N+1 with `select_related` and `prefetch_related`, counting with `assertNumQueries`, and one `UPDATE … RETURNING` through a cursor inside `transaction.atomic()`.
