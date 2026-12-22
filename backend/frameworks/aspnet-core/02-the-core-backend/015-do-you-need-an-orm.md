---
id: 4ab32bef-a397-4e06-8a85-eebfef873ebe
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: 3130cbdf-fc94-42bb-9419-b6c113c6d380 -->

You should have finished [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/aspnet-core/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]: tables from your own `.sql` migrations, two repositories writing their SQL through Dapper, and the last plate going to exactly one customer.

After this lesson you will be able to:

1. Place raw Npgsql, Dapper and EF Core on the line from "you write every query" to "the library writes the SQL".
2. Say what EF Core would take off your hands in Mama Put, and what it would cost.
3. Sort a repository's methods into plain ones an ORM handles well and special ones it doesn't.
4. Name the signals that say a team should switch, and the ones that say it should stay.
5. Say exactly what does not change when you switch.

## What an ORM is
<!-- bite: fd38345a-37d5-4b4a-ad5a-45558ebdcefe -->

You now have repositories that write their own SQL by hand. So why not let a library write it for you? Instead of `SELECT id, name, price_naira … FROM dishes WHERE id = @id`, you ask for a dish, and the library builds the query, runs it and hands you the object. In .NET that library is almost always **EF Core**.

Dapper, which Mama Put already uses, is not one. It copies columns into a record for you, but every word of SQL is still yours. People call it a micro-ORM, and that name hides the difference that matters here: who writes the query.

Think of it like washing plates. Raw Npgsql is washing by hand with a bare cloth. Dapper hands you a good sponge, but you still wash. EF Core is a dishwasher: you load it, press start, and clean plates come out. You don't see inside while it runs, and a delicate glass still needs washing by hand. **Where the picture stops working:** a dishwasher that goes wrong leaves dirty plates you can see. An ORM that sends too many queries still returns the right answer, only slowly, so you have to count.

## Where we stopped
<!-- bite: 6fd92db6-0985-45cb-aca7-ec42a5602864 -->

`PostgresMenuRepository` has $5$ methods and `PostgresOrdersRepository` has $3$, each one holding SQL you can read. The services above them ask for `IMenuRepository` and `IOrdersRepository`, and they have never learned that Postgres exists.

That last part is why this question is cheap to ask now. Whatever you choose, only the inside of those two classes can change.

## Terms used in this lesson
<!-- bite: ad3489b5-4a5d-4c2e-a0bc-5c03c4cdf7b6 -->

1. **ORM**: This is a library that writes SQL for you from your classes, and turns the rows that come back into objects.
2. **Micro-ORM**: This is a library that only does the second half. You write the SQL, it fills the objects. Dapper is one.
3. **Entity**: This is a class that describes one table to the ORM: its columns, its types, and which other entities it points at.
4. **LINQ**: This is C#'s way of writing queries as ordinary code, such as `Where(d => d.Available)`. EF Core reads that code and turns it into SQL.
5. **Escape hatch**: This is the door an ORM leaves open for your own SQL, for the times its way is awkward or wrong.
6. **N+1**: This is one query for a list, followed by one more query for every item in it.

## Seeing the three choices
<!-- bite: e69d3ace-5adc-4649-a091-ad2fd5a48375 -->

The same Postgres, reached three ways. Moving right, you write less SQL and see less of it.

![Three ways to reach Postgres from ASP.NET Core, from most SQL written by hand to least: raw Npgsql where you write the SQL and copy every column, Dapper where you write the SQL and it fills the record, which Mama Put uses, and EF Core where you write LINQ and it writes the SQL](../../../images/aspnet3-orm-choices.svg)

## One query, three ways
<!-- bite: 7e380fb4-fc03-43b1-a8f6-a67aebf1fbc3 -->

Here is "the dishes on sale" in each.

**Raw Npgsql.** You write the SQL, then copy every column yourself:

```csharp
await using var cmd = new NpgsqlCommand(
    "SELECT id, name FROM dishes WHERE available ORDER BY id", connection);
await using var reader = await cmd.ExecuteReaderAsync();
while (await reader.ReadAsync())
    names.Add((reader.GetInt32(0), reader.GetString(1)));
```

**Dapper.** You write the SQL, and it fills the record:

```csharp
var dishes = await connection.QueryAsync<Dish>(
    "SELECT " + DishColumns + " FROM dishes WHERE available ORDER BY id");
```

**EF Core.** You describe what you want, and it writes the SQL:

```csharp
var dishes = await db.Dishes.Where(d => d.Available).OrderBy(d => d.Id).ToListAsync();
```

Rename `Available` in C# and only the third one stops compiling. The first two keep a column name inside a string, where the compiler can't look.

## What an ORM buys you
<!-- bite: d2d95464-9808-48dc-bee0-5ad98296ee4e -->

1. **No SQL for the plain work.** Create, read by id, list and delete are the same few lines for every table. EF Core writes them.
2. **The compiler checks your queries.** They are C#, so a wrong property name is a build error instead of a failure at lunchtime. It checks against your entity classes, though, not the real database. Keeping those two in step is still your job.
3. **Related rows in one call.** `Include(o => o.Dish)` brings each order's dish along, without a join written by hand.
4. **One shape for a whole team.** Twenty repositories written by twenty people come out looking alike.

## What it costs you
<!-- bite: eceee0df-bf72-4a0d-ab7c-6c229cdce3e7 -->

1. **SQL you didn't write.** The queries that matter most are the ones you most want to read, and now you read them in a log.
2. **N+1 made easy.** A loop that asks for each order's dish looks harmless and can send a query per order.
3. **Work you didn't ask for.** EF Core remembers every object it loads, so it can work out what changed. On a read that nobody will save, that memory is wasted.
4. **A second claim on your schema.** EF Core has its own migrations. Mama Put already has `migrations/001` to `003` and a runner. Two tools changing one database will drift apart, so one of them must own it.
5. **More to learn.** You still need SQL to read what it sends, and now you need EF Core as well.

## The last plate, through an ORM
<!-- bite: 8a6a5c7e-eb11-48a8-9b1a-5d625d00fb1b -->

This is where the choice stops being about typing. The guarded update from Data with PostgreSQL 3 does two things in one statement: it takes the portions only if enough are left, and it returns the price at that moment.

EF Core can do the first:

```csharp
var taken = await db.Dishes
    .Where(d => d.Id == dishId && d.Available && d.PortionsLeft >= quantity)
    .ExecuteUpdateAsync(s => s.SetProperty(d => d.PortionsLeft, d => d.PortionsLeft - quantity));
```

`taken` is the number of rows changed, so $0$ still means "not enough left". But a count is all you get. The price needs a second query, and Mama can change it in between.

## Taking the plate and the price together
<!-- bite: d8b59853-21c9-46b8-85c7-108c7732a260 -->

You need both answers from one statement, so you use the escape hatch, with the same SQL as before:

```csharp
var prices = await db.Database.SqlQuery<int>($"""
    UPDATE dishes SET portions_left = portions_left - {quantity}
     WHERE id = {dishId} AND available AND portions_left >= {quantity}
    RETURNING price_naira AS "Value"
    """).ToListAsync();
```

It looks like pasted text, but `SqlQuery` takes each `{…}` out and sends it as a parameter. `SqlQueryRaw` does not: give it the same `$"…"` string and the values are pasted into the SQL, which is injection again.

## Worked example: which methods would you hand over?
<!-- bite: b1f9b183-38f3-4e39-a294-97b1b6aedd3f -->

**What we know.** `IMenuRepository` has $5$ methods: list, get, create, replace and delete. `IOrdersRepository` has $3$: place, get and update status.

**Unknown.** How many are plain work an ORM does well, and how many are special?

**Sort them.** A method is special when its safety lives inside the SQL statement.

1. The menu's $5$ are all plain. Each one touches one table and decides nothing.
2. Getting an order is plain.
3. Placing an order is special: the guard and the price must come from one statement.
4. Updating a status is special: `AND status = 'pending'` is what stops two staff moving the same order.

$$
\begin{aligned}
\text{plain} &= 5 + 1 = 6 \\
\text{special} &= 3 - 1 = 2
\end{aligned}
$$

**In words.** An ORM would take over $6$ of the $8$ methods. The other $2$ carry the rules that protect Mama's pot, and you would still want to read their SQL.

![The 8 repository methods sorted: 6 plain ones an ORM does well, the menu's list, get, create, replace and delete plus get an order, and 2 special ones whose safety lives in the SQL, place an order and update its status](../../../images/aspnet3-orm-audit.svg)

## When teams switch, and when they stay
<!-- bite: 8cb517ab-0054-4430-a2cc-1b27f47e518a -->

**Switch when** the repositories are mostly the same create-read-update-delete repeated for table after table, when columns change often and strings keep breaking, or when new people need one way to do things.

**Stay when** there are few tables, the important queries are special ones, or the team reads SQL more easily than it reads an ORM's log. "It hasn't hurt yet" is a complete reason.

**Most production teams do both.** EF Core does the plain work, and Dapper or the escape hatch does the few queries that matter. The repository interface is what makes that comfortable: the service calls `PlaceTakingPortionsAsync` and can't tell which one answered.

Mama Put stays on Dapper. It has two tables, and its hardest queries are exactly the ones you want to see.

## What does not change
<!-- bite: a00c989d-f41b-4bfb-be1a-58a41a3e61a3 -->

Whichever way you go, these stay as they are:

1. `IMenuRepository` and `IOrdersRepository`.
2. `MenuService`, `OrdersService` and every endpoint above them.
3. The tables, and the `.sql` files that own them.

What changes is the class behind the interface, and the line in `Program.cs` that registers it. That only holds if EF Core's entities stop at the repository. Return one from a service, and every layer above has met the ORM.

## Common mistakes
<!-- bite: a268859f-da34-4573-9bde-06f5739a0363 -->

1. **Calling Dapper an ORM, then arguing past each other.** Ask who writes the SQL. That settles which one you mean.
2. **Choosing one to avoid learning SQL.** Its slow queries are still SQL, and you'll be reading them when something is already wrong.
3. **Letting both tools migrate the database.** Pick one owner. In Mama Put it is the numbered `.sql` files.
4. **Swapping the guarded update for read, check, save.** `dish.PortionsLeft -= quantity` followed by `SaveChangesAsync()` is the last-plate race again, in nicer clothes.

## Check your understanding
<!-- bite: 1427bfd0-f27a-4233-ba41-0ad05d0f0826 -->

Try each one before you open the answer.

1. <!-- q: mcq id="92e2bb5e" -->
   Which of these libraries writes the SQL for you?

   - [ ] Npgsql
   - [ ] Dapper
   - [x] EF Core
   - [ ] All three

   <details><summary>Answer</summary>

   EF Core turns LINQ into SQL. Npgsql only sends what you write, and Dapper only fills your objects from the rows that come back.

   </details>

2. <!-- q: exact id="3f0b668a" answer="7" accept="seven" -->
   A delivery app has $3$ repositories with $4$ methods each. $5$ of all those methods keep their safety inside the SQL statement. How many plain methods could an ORM take over?

   <details><summary>Answer</summary>

   $3 \times 4 = 12$ methods in all, and $12 - 5 = \mathbf{7}$ are plain.

   </details>

3. <!-- q: mcq id="037387e5" -->
   A shop's code runs `ExecuteUpdateAsync` to take $2$ loaves only where at least $2$ are left. It answers $0$. What happened?

   - [ ] The update failed with an error
   - [x] No row matched, so nothing was taken
   - [ ] $0$ loaves are left after a successful update
   - [ ] The change is waiting for `SaveChangesAsync`

   <details><summary>Answer</summary>

   The answer is the number of rows changed. $0$ means the `WHERE` matched nothing: too few loaves, or no such product. `ExecuteUpdateAsync` runs straight away, so there is nothing to save afterwards.

   </details>

4. <!-- q: mcq id="cab59089" -->
   A bakery takes stock with `ExecuteUpdateAsync`, then reads the price with a second query to work out the total. What can go wrong?

   - [ ] The stock can go below zero
   - [x] The price can change between the two, so the total uses a price from a different moment
   - [ ] The second query always waits forever for the first
   - [ ] Nothing, two queries behave like one

   <details><summary>Answer</summary>

   The guard still protects the stock. The price is read later, though, and someone may have changed it. An `UPDATE … RETURNING` hands back both in one statement.

   </details>

5. <!-- q: open id="d80bd264" -->
   A teammate says: "We have two tables. Let's add EF Core now so nobody has to think about SQL." Give both sides.

   <details><summary>Answer</summary>

   EF Core would remove the plain SQL and let the compiler check property names, and both are real wins. But two tables is very little plain SQL to remove, the special queries would still be written by hand, and you would have to decide who owns the migrations. People would also still need SQL to read what it sends. Waiting until the repetition hurts costs nothing, because the repository interfaces keep the door open.

   </details>

6. <!-- q: gap id="e840d2dc" answers="interface|interfaces" -->
   A service can't tell whether Dapper or EF Core answered it, because it only knows the repository's ___.

   <details><summary>Answer</summary>

   Its interface. The service asks for `IMenuRepository`, and the registration in `Program.cs` decides which class stands behind it.

   </details>

## Practice
<!-- bite: 6d9cf3d2-a05b-406a-92c3-d060f8744d29 -->

Open your own two repository files and make the choice for yourself.

1. List all $8$ methods, and mark each one plain or special.
2. For each special one, underline the part of the SQL that keeps it safe.
3. For each plain one, write the LINQ you think would replace it. One line is enough.

**Done when** every method has a mark, both special ones have their guard underlined, and you can say in one sentence why Mama Put stays on Dapper today.

## Before moving on
<!-- bite: d39b4ac9-5bde-4fa5-973c-0d3fa3c1a9ce -->

You can now say who writes the SQL in each tool, what EF Core would take over in Mama Put, and which two methods you would never hand to it unwatched. So far that is an argument. Next you build it and count.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/016-data-access|016 — Data Access]]. EF Core behind the same `IMenuRepository`, and the three mistakes it makes easy, each with its cost counted.

## Related
<!-- bite: 17c4313b-98b5-4107-b91d-a45565afce9a -->

- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — how one innocent loop becomes hundreds of queries
- [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|014 — Data with PostgreSQL 3]] — the guarded update this lesson keeps coming back to
- [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|The same question in Spring Boot]] — Spring Data JPA and jOOQ
- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|The same question in Express]] — Prisma and Drizzle

## About this lesson
<!-- bite: c3ed0f5a-c182-4116-ac17-be0c9050e573 -->

- **Not run yet:** written on 2026-12-22 without a .NET SDK. Check on a real project that `ExecuteUpdateAsync` returns the row count, and that `SqlQuery<int>` accepts an `UPDATE … RETURNING` with the column named `"Value"`. The method counts ($5 + 3 = 8$, split $6$ and $2$) are asserted in `scripts/diagrams/aspnet_batch3.py`.
- **Level:** Intermediate. Lesson 015 of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]. Covers raw Npgsql, Dapper and EF Core side by side, what an ORM buys and costs, the guarded update through EF Core, sorting methods into plain and special, and the signals for switching or staying.
