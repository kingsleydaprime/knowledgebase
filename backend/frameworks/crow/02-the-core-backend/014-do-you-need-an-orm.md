---
id: 44f6d8e4-9474-4c0e-ad4a-f579be87e9b8
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 21384cb5-28ad-41a2-a329-560c65320ea2 -->

You should be able to write a Crow route that reads a JSON body, and to read an SQL `UPDATE`. If you haven't designed tables yet, [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|Data with PostgreSQL 1]] in Drogon builds Mama Put's, in SQL that doesn't care which framework you use.

After this lesson you will be able to:

1. Compare libpqxx, sqlpp23 and ODB by who writes the SQL.
2. Take the last plate from a Crow route, and roll back safely when it fails.
3. Say when each library notices a renamed column.
4. Explain why ORMs are rare in C++.
5. Choose a library for a small Crow service.

## What an ORM is
<!-- bite: 6157fd2a-74d4-45f2-9743-c41137a2ff92 -->

Crow is one header and it stops at HTTP. So what goes between a Crow handler and Postgres?

Most C++ programs use **libpqxx**, the C++ library for PostgreSQL. You write the SQL. An **ORM** goes further: with **ODB**, you mark up an ordinary C++ class and it writes the SQL to load and save it. **sqlpp23** is in between. You write the query, but as C++ expressions that the compiler checks.

## Think of it like this
<!-- bite: a7008f3e-a977-4587-8f41-0555341f4b15 -->

You have pepper to grind. A grinding stone is slow, and you control every turn. A hand grinder is quicker, and a pepper that doesn't fit won't go in. A blender does it all behind a lid, once you've read the manual and found a socket.

libpqxx is the stone, sqlpp23 is the hand grinder, and ODB is the blender, with its own compiler to install first.

**Where the picture stops working:** all three give you ground pepper. With databases, the lid also hides *how many times* the machine ran.

## Terms used in this lesson
<!-- bite: c1d03134-ca27-461f-87ca-262668b1678d -->

1. **RAII (resource acquisition is initialization)**: This is C++'s habit of cleaning up in a destructor. When the object goes out of scope, the cleaning happens, even after an exception.
2. **Transaction object**: This is libpqxx's `pqxx::work`. If it's destroyed before `commit()`, everything it did is undone.
3. **Reflection**: This is a program's ability to list the fields of its own classes. ORMs in Java and C# are built on it.
4. **Code generation**: This is a tool writing C++ for you before the build. ODB and sqlpp23 both need it.
5. **Guard**: This is the part of the `WHERE` that checks the rule before anything changes.

## The last plate with libpqxx
<!-- bite: 0be4d6ea-dcfc-490c-becd-00e962fab3f8 -->

```cpp
constexpr auto kTakePortions = R"(
    UPDATE dishes SET portions_left = portions_left - $2
     WHERE id = $1 AND available AND portions_left >= $2
    RETURNING price_naira)";

pqxx::work tx{conn};
auto taken = tx.query01<int>(kTakePortions, pqxx::params{dish_id, quantity});
if (!taken) {
    return crow::response(422, "not enough left");
}
auto [price_naira] = *taken;
tx.commit();
```

`query01` means "zero rows or one". It gives you a `std::optional`, so the sold-out case is right there in the type. The guard and the change are one statement, and two customers can't share the last plate.

Look at the early `return`. Nobody wrote a rollback, and none is needed. `tx` is destroyed there, and that undoes whatever it had done.

## Seeing the three choices
<!-- bite: 3bf9c7a5-dad7-4a15-bd65-23e13c9df2b2 -->

![Three ways to reach Postgres from Crow: libpqxx, where you write the SQL and read typed values; sqlpp23, where you write C++ expressions that the compiler checks; and ODB, where you mark up a class and it writes the SQL](../../../images/orm-crow-choices.svg)

Drogon's ORM isn't here. It belongs to Drogon, and pulling it into a Crow program would mean carrying a second framework.

## The last plate with sqlpp23
<!-- bite: b0eec38e-0e7f-4b9b-8340-c800ef8c12f5 -->

A tool called `sqlpp23-ddl2cpp` reads your `CREATE TABLE` file and writes a header. Then the query is C++:

```cpp
namespace sql = sqlpp::postgresql;

std::optional<int> price;
for (const auto& row : db(sql::update(dishes)
        .set(dishes.portionsLeft = dishes.portionsLeft - quantity)
        .where(dishes.id == dish_id and dishes.available
               and dishes.portionsLeft >= quantity)
        .returning(dishes.priceNaira))) {
    price = row.priceNaira;
}
```

It's the same statement word for word, and now a wrong column name or type stops the build. You pay with a recent compiler (it needs C++23, so GCC 14.2 or Clang 20), a generation step, and long error messages.

## The last plate with ODB
<!-- bite: 4cfc032d-928a-4b02-828f-9c7fb4e9d69b -->

ODB is the real ORM of the three. You mark up a class and run the `odb` compiler on it:

```cpp
#pragma db object table("dishes")
class Dish {
    friend class odb::access;
    #pragma db id auto
    long long id_;
    int price_naira_;
    bool available_;
    int portions_left_;
};
```

`db.load<Dish>(id)` and `db.update(dish)` then need no SQL. But load, subtract, update is not safe when two people are buying. ODB's answer is a version number on the object: add `#pragma db object optimistic` and a `version` field, and the second writer gets an `odb::object_changed` exception and must try again.

That works. It also isn't the guarded update. For that you'd call `db.execute(...)` with your own SQL text, and it returns only how many rows changed.

## Why ORMs are rare in C++
<!-- bite: 0359426f-a63b-4efc-9e2c-6af1569c9cf1 -->

A Java ORM can ask a class for its fields while the program runs. C++ couldn't answer that question until reflection was accepted into C++26, and compilers are only beginning to support it.

So every C++ library needs another way to learn about your columns. libpqxx makes you say the types at each query. sqlpp23 and ODB run a tool before the build. That extra step, plus CMake wiring for it, is why most C++ teams stop at libpqxx.

## Worked example: renaming a column
<!-- bite: 6a8388ac-5cc6-4893-9ba4-4edd54c9267b -->

**What we know.** Mama wants `price_naira` renamed to `unit_price_naira`. In the code, $7$ queries use that column. Your tests run $5$ of them.

**Unknown.** Who finds the queries you forgot?

**With libpqxx,** each query is a string, and the compiler doesn't read strings:

$$
\begin{aligned}
\text{found by the build} &= 0 \\
\text{found by tests} &= 5 \\
\text{found by customers} &= 7 - 5 = 2
\end{aligned}
$$

**With sqlpp23,** you regenerate the header, the old name disappears, and all $7$ stop compiling.

**In words.** sqlpp23 moves $2$ failures from lunchtime to your desk. A search for `price_naira` across the project would also have found them. That's the honest comparison: a tool that can't forget, against a habit that can.

## Seeing who finds the mistake
<!-- bite: 76bb61ef-47f6-453d-b52f-33342c38000c -->

![A renamed column used by 7 queries: with libpqxx the build finds 0, the tests find 5 and customers find 2, while with sqlpp23 the build finds all 7 once the header is regenerated](../../../images/orm-crow-rename.svg)

## Blocking is fine in Crow
<!-- bite: 27a34f55-ad4a-4582-8cd2-7f19243b2635 -->

libpqxx, sqlpp23 and ODB all block: the thread waits until Postgres answers. In Crow that's acceptable, because `multithreaded()` gives you a pool of threads, and one of them waiting leaves the others working.

What isn't acceptable is sharing one connection between them. A `pqxx::connection` may be used by one thread at a time, so keep a small pool, and let each request borrow a connection and give it back.

## When teams switch, and when they stay
<!-- bite: c707625e-5f2c-4d34-bb40-6b1cb299907b -->

**Move to sqlpp23 when** column names change often, your compilers are recent, and the team is comfortable with heavy templates.

**Move to ODB when** you're saving a large set of existing C++ classes, and you've read its licence. It's GPL, with a commercial licence for closed products.

**Stay on libpqxx when** you'd like to finish today.

Mama Put on Crow stays with libpqxx. People choose Crow because it's one header they can drop in. A code generator would undo that.

## Common mistakes
<!-- bite: ccfd6e2a-3e5d-4948-8352-e48bed1590d9 -->

1. **Forgetting `tx.commit()`.** The code runs, the price comes back, and nothing is saved.
2. **Building SQL with `+`.** `"… WHERE id = " + id` is injection. Use `$1` and `pqxx::params`.
3. **Catching `std::exception` inside the transaction and carrying on.** After an error, Postgres refuses everything else in that transaction. Let it end, then answer.
4. **Regenerating nothing.** sqlpp23 and ODB check against files made from your tables. After a migration, stale files check the wrong thing.

## Check your understanding
<!-- bite: 6dfb094e-cd93-462b-acd1-b021b36bb8c2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8e6df783" -->
   A Crow handler creates a `pqxx::work`, runs one `UPDATE`, and returns early without calling `commit()`. What happens to the update?

   - [ ] It's saved
   - [x] It's rolled back when the object is destroyed
   - [ ] It stays locked until the server restarts
   - [ ] The program doesn't compile

   <details><summary>Answer</summary>

   The destructor of `pqxx::work` rolls back anything that wasn't committed. That's RAII, and it's why the sold-out branch needs no cleanup code.

   </details>

2. <!-- q: exact id="f374ddda" answer="3" -->
   A column is used by $11$ libpqxx queries. The tests run $8$ of them. After a rename that nobody searched for, how many broken queries reach customers?

   <details><summary>Answer</summary>

   The build finds none, the tests find $8$, and $11 - 8 = \mathbf{3}$ are left.

   </details>

3. <!-- q: mcq id="67a004a7" -->
   Which of these is an ORM?

   - [ ] libpqxx
   - [ ] sqlpp23
   - [x] ODB
   - [ ] Crow

   <details><summary>Answer</summary>

   ODB loads and saves C++ objects and writes the SQL. In sqlpp23 you still write every query, only in C++.

   </details>

4. <!-- q: gap id="1cd9dbcc" answers="optional|std::optional" -->
   `query01` returns a `std::___`, so "no row matched" is part of the type instead of an exception.

   <details><summary>Answer</summary>

   `std::optional`. An empty one means the guard refused.

   </details>

5. <!-- q: open id="fd845f2a" -->
   Why did Java get popular ORMs long before C++ did?

   <details><summary>Answer</summary>

   A Java program can list a class's fields while it runs, so a library can match them to columns with no extra step. C++ had no such ability, so an ORM needs a separate tool that reads the class or the table and writes code before the build. That step makes setup harder, and many teams prefer to write the SQL.

   </details>

## Practice
<!-- bite: 29ab0c11-63bc-4a29-a4e1-c330017b3fa0 -->

Your Crow app has a `POST /dishes/<int>/orders` route.

1. Write its body with libpqxx: open a transaction, take the portions, answer 422 or 201.
2. Mark the line where a rollback happens without you writing one.
3. List every place in your code where a column name sits inside a string.

**Done when** the sold-out path has no `commit()`, and you've decided whether your list is long enough to be worth sqlpp23.

## Before moving on
<!-- bite: f6ff752b-71bc-4e7d-a516-93d1f06e4db0 -->

You have one safe statement, inside a transaction object that cleans up after itself. Next you use that object for what it's really for: two statements that must succeed together.

**Next:** [[backend/frameworks/crow/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1]].

## Related
<!-- bite: 3a888002-1f42-418b-b4e9-cfc109c0cdf4 -->

- [[backend/frameworks/drogon/02-the-core-backend/016-do-you-need-an-orm|The same question in Drogon]] — where the framework brings its own ORM
- [[backend/frameworks/boost-beast/02-the-core-backend/015-do-you-need-an-orm|The same question in Boost.Beast]] — where a blocking library is a problem
- [[languages/05-cpp/09-templates-and-concepts|C++: Templates and Concepts]] — how sqlpp23 checks a query at build time
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]

## About this lesson
<!-- bite: 8078f10a-2a69-4cf3-9f85-483d2f863403 -->

- **Not run yet:** written on 2026-12-22 from the libpqxx 8, sqlpp23 0.70 and ODB 2.6 docs. Check that the three snippets compile, that `query01` is empty when sold out, and which names `sqlpp23-ddl2cpp` gives the columns. The rename counts are asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 014 of [[backend/frameworks/crow/index|Crow]]. Covers libpqxx, sqlpp23 and ODB, rollback by destructor, and who notices a renamed column.
