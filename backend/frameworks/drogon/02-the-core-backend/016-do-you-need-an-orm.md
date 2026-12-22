---
id: f97c3acc-cb7c-47b8-8bff-f5c00c1d74e5
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 1ee7e62e-37e4-49c9-9ae4-f074ec867f28 -->

You should have Mama Put's tables from [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|013 — Data with PostgreSQL 1]], and be able to read a Drogon coroutine handler. The examples add one column to `dishes`: `portions_left`, a whole number that can't go below $0$.

After this lesson you will be able to:

1. Tell Drogon's two database doors apart: the SQL client and the mapper.
2. Generate model classes from your tables, and say when they go stale.
3. Take the last plate through each door, and see what the mapper can't tell you.
4. Sort your queries between the two.
5. Say why an ORM costs less here than in other C++ frameworks.

## What an ORM is
<!-- bite: d8b8cb04-3aa4-41a3-b0fd-ca0cc5e5a3e7 -->

In most C++ frameworks, asking for an ORM means hunting for a library, a code generator and a way to wire both into CMake. Drogon already has one in the box. So the question changes: when do you use it, and when do you leave it alone?

Drogon has two doors to the same database:

- **`DbClient`** sends SQL that you write.
- **`CoroMapper`** is the **ORM**. You call methods on a model class, and it writes the SQL.

Both share the same connections, and neither blocks the event loop.

## Think of it like this
<!-- bite: 13951fde-79db-43f0-b3d9-b8608e90ba25 -->

Some cars let you switch between automatic and manual. Most of the time you leave it in automatic and watch the road. On a steep hill with a full load, you change to manual, because you know what's coming and the gearbox doesn't.

The mapper is automatic. `DbClient` is manual. It's one engine, and good drivers use both on one trip.

**Where the picture stops working:** a gearbox feels the hill. The mapper can't feel that a query is special, so the switching is your job.

## Terms used in this lesson
<!-- bite: 60a33c25-fa20-4a30-8db7-232635ede1d3 -->

1. **Model**: This is a C++ class for one table, written for you by `drogon_ctl`. `Dishes` is the model of `dishes`.
2. **Mapper**: This is the object that finds, inserts, updates and deletes models. `CoroMapper` is the one you can `co_await`.
3. **Criteria**: This is a condition written in C++, such as "id equals $4$". The mapper turns it into a `WHERE`.
4. **Affected rows**: This is how many rows a statement changed.
5. **Stale model**: This is a model generated before the table was last changed.

## The last plate through DbClient
<!-- bite: fad25033-0467-45e9-9a37-74015196949b -->

```cpp
auto db = drogon::app().getDbClient();
auto rows = co_await db->execSqlCoro(
    "UPDATE dishes SET portions_left = portions_left - $1 "
    " WHERE id = $2 AND available AND portions_left >= $1 "
    "RETURNING price_naira",
    quantity, dishId);

if (rows.empty()) {
    auto resp = HttpResponse::newHttpResponse();
    resp->setStatusCode(k422UnprocessableEntity);
    co_return resp;
}
const int priceNaira = rows[0]["price_naira"].as<int>();
```

One statement checks, takes and reports the price, so two customers can't win the same plate.

Match the C++ types to the columns: `quantity` is an `int` because the column is `integer`, and `dishId` is an `int64_t` because the column is `bigint`. Drogon sends numbers in binary, and Postgres refuses one of the wrong size.

## Getting your models
<!-- bite: b022e86e-ab25-4326-bec1-fc3f9d649729 -->

The mapper needs a class for each table. Put the connection details in `models/model.json`, then:

```bash
drogon_ctl create model models
```

`drogon_ctl` connects to the running database, reads the tables and writes `Dishes.h`, `Orders.h` and their `.cc` files. Never edit them, because the next run replaces them.

They're a photograph of your tables on the day you ran the command. After a migration, take a new one. Until you do, the code compiles happily against columns that may no longer exist.

## The plain work through the mapper
<!-- bite: 23cf2639-53e2-4230-8c5b-4135bcc31619 -->

```cpp
using namespace drogon::orm;
using drogon_model::mama_put::Dishes;

CoroMapper<Dishes> dishes(drogon::app().getDbClient());

auto onSale = co_await dishes.orderBy(Dishes::Cols::_id)
                  .findBy(Criteria(Dishes::Cols::_available, CompareOperator::EQ, true));
auto one = co_await dishes.findByPrimaryKey(dishId);
```

There's no SQL and no reading of columns by name. `findByPrimaryKey` throws `UnexpectedRows` when there's no such dish, which your error handler can turn into a 404.

## Seeing the two doors
<!-- bite: 1509ab7d-28ec-4b03-8a92-5af7bf7baafd -->

![Two ways to reach Postgres in Drogon through one set of connections: DbClient, where you write the SQL and read the rows, and CoroMapper, where you call methods on generated models and it writes the SQL](../../../images/orm-drogon-doors.svg)

## The last plate through the mapper
<!-- bite: 767861a7-6820-4cc2-9860-a8ed71398051 -->

The mapper can subtract safely. `increment` with a negative number writes `portions_left = portions_left - $1`, with your criteria as the guard:

```cpp
auto guard = Criteria(Dishes::Cols::_id, CompareOperator::EQ, dishId)
          && Criteria(Dishes::Cols::_available, CompareOperator::EQ, true)
          && Criteria(Dishes::Cols::_portions_left, CompareOperator::GE, quantity);

const size_t taken = co_await dishes.increment(
    std::vector<std::string>{Dishes::Cols::_portions_left}, guard, -quantity);
```

`taken` is $1$ if the customer got the plates and $0$ if not. The race is handled, with no SQL.

But a count is all you get. You still need the price to work out the total, and a second query could read a price that has changed since. So this one goes back through the other door.

## Worked example: which door for each query?
<!-- bite: e28022fe-4842-4c0f-83b7-f18ecb75eb9d -->

**What we know.** Mama Put needs $6$ database operations: list dishes, get a dish, add a dish, delete a dish, mark an order ready, and place an order.

**Unknown.** How many can the mapper do well?

**Ask one question of each:** is a model, or a count of changed rows, enough of an answer?

1. List, get, add and delete: yes. That's $4$.
2. Mark an order ready: yes. `updateBy` with the criterion "status is pending" gives $1$ for the first member of staff and $0$ for the second. The count is the whole answer.
3. Place an order: no. It needs the price from the same moment.

$$
\begin{aligned}
\text{mapper} &= 4 + 1 = 5 \\
\text{SQL} &= 6 - 5 = 1
\end{aligned}
$$

**In words.** The mapper takes $5$ of the $6$. The one left over is the one that handles money.

## Seeing the sorting
<!-- bite: ea2cac86-acbe-46ae-aefe-8394f8e8c544 -->

![Six Mama Put operations sorted between Drogon's two doors: list, get, add, delete and mark ready go through the mapper because a model or a count is enough, and place an order goes through SQL because it needs the price](../../../images/orm-drogon-sort.svg)

## What Drogon's ORM buys, and what it costs
<!-- bite: 2b8fddef-e798-4ba8-a9e7-8e5a90cb37ad -->

**It buys** you plain queries with no SQL, no copying of columns, and no extra library. In Crow or Boost.Beast, the same comfort means adding ODB and its own compiler.

**It costs** you:

1. Models that go stale after every migration, with no warning.
2. Queries it can't express. `RETURNING` from an update is one, and most reports are others.
3. A tie to Drogon. The models don't work outside it, so leaving the framework means rewriting your data code.

The strings in `execSqlCoro` have a cost too. Nothing checks them until they run.

## When teams use which
<!-- bite: 3a11277f-a4cb-42c5-a3e2-95a7c96607ef -->

**Use the mapper when** you touch one table by its key or a simple condition.

**Use SQL when** the statement is the safety, when you join or add up, or when you need something back from a write.

Mama Put uses both, behind one store class, so a controller calls `store.placeTakingPortions(...)` and never sees a mapper or a query. Start with SQL if you're unsure. It can always do the job, and moving a plain query to the mapper later is a small change.

## Common mistakes
<!-- bite: 3c6efdb3-f4cc-46a3-94cc-82000eb547a5 -->

1. **Find, subtract, `update(dish)`.** `update` saves the number you worked out in C++, without checking what's in the table now. Use `increment` with a guard.
2. **Ignoring the count.** `increment` and `updateBy` don't throw when nothing matched. $0$ is the answer.
3. **Not regenerating after a migration.** Make `drogon_ctl create model` part of the migration routine.
4. **Returning a model's `toJson()` to the customer.** It holds every column, including ones you add later. Choose the fields.

## Check your understanding
<!-- bite: 57436df0-117d-4ef2-bbb6-940d8b03ad32 -->

Try each one before you open the answer.

1. <!-- q: mcq id="36c9171d" -->
   What does `drogon_ctl create model` read to write your model classes?

   - [ ] Your C++ headers
   - [ ] Your `.sql` migration files
   - [x] The tables in a running database
   - [ ] The JSON your controllers return

   <details><summary>Answer</summary>

   It connects to the database and reads the tables as they are at that moment. Run the migration first, then generate.

   </details>

2. <!-- q: exact id="8439261a" answer="0" -->
   A cinema has $3$ seats left. A handler calls `increment` on `seats_left` with $-4$, guarded by "seats left is at least $4$". What number does it return?

   <details><summary>Answer</summary>

   $3 \ge 4$ is false, so no row matches and $\mathbf{0}$ rows change.

   </details>

3. <!-- q: mcq id="c15b740e" -->
   Two staff press "ready" on the same order. The code runs `updateBy` to set the status, with the criterion that the status is still `pending`. What do they get?

   - [ ] $1$ and $1$
   - [x] $1$ and $0$
   - [ ] $0$ and $0$
   - [ ] An exception for the second

   <details><summary>Answer</summary>

   The first changes the row, so the second finds nothing pending. The count is enough, and the mapper is the right door.

   </details>

4. <!-- q: exact id="4784b826" answer="7" -->
   A clinic app has $10$ operations. $2$ need columns back from an update, and $1$ is a report that joins three tables. The rest touch one table by a simple condition. How many suit the mapper?

   <details><summary>Answer</summary>

   $2 + 1 = 3$ need SQL, and $10 - 3 = \mathbf{7}$ suit the mapper.

   </details>

5. <!-- q: gap id="71751e55" answers="stale|out of date|outdated" -->
   After a migration, models you haven't regenerated are ___: they still describe the old table.

   <details><summary>Answer</summary>

   Stale. The build passes, and the mistake appears when a query runs.

   </details>

6. <!-- q: open id="095a15e9" -->
   Why is it easier to say yes to an ORM in Drogon than in Boost.Beast?

   <details><summary>Answer</summary>

   Drogon's ORM comes with the framework, shares its connections and works with coroutines, so it adds no library and never blocks the loop. In Beast you'd add ODB with its own compiler, and because it blocks you'd also need a thread pool around it. The remaining costs in Drogon are stale models and being tied to the framework.

   </details>

## Practice
<!-- bite: ac59c3e1-e956-4a0d-833e-933d770974d5 -->

Sort your own app.

1. List every database operation your controllers need.
2. For each one, write what must come back: a model, a count, or something else.
3. Write the mapper call for one that needs only a count, and the SQL for one that needs more.

**Done when** each operation has a door and a reason, and none of them is find, subtract, `update`.

## Before moving on
<!-- bite: 23226e55-3cfe-4171-ae74-2f15ba358f69 -->

You have two doors and a rule for choosing between them. What's left is running them for real users: how many connections to open, how to deploy, and what to watch.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/017-database-and-production|017 — Database and Production]].

## Related
<!-- bite: a8a24f11-f554-4c4e-896d-5aa00b92027f -->

- [[backend/frameworks/crow/02-the-core-backend/014-do-you-need-an-orm|The same question in Crow]] — libpqxx, sqlpp23 and ODB, for when the framework brings nothing
- [[backend/frameworks/django/02-the-core-backend/014-do-you-need-an-orm|The same question in Django]] — another framework with an ORM in the box
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — what a mapper call inside a loop costs

## About this lesson
<!-- bite: dec54be4-0e03-4757-ba12-60ee50fba5d2 -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9 source (`CoroMapper.h`). Check that `increment` with a guard returns $1$, then $0$, that the generated namespace is `drogon_model::mama_put`, and that an `int` sent for a `bigint` is refused. The sorting is asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 016 of [[backend/frameworks/drogon/index|Drogon]]. Covers `DbClient` against `CoroMapper`, generated models, the last plate through both, and sorting queries between them.
