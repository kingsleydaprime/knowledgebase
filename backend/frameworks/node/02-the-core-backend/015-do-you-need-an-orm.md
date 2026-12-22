---
id: 50e09265-5486-4720-9a8e-d8059e478171
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into objects in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: c9539fcd-7907-42a2-a987-a83fa614add2 -->

You should be able to answer a request with `node:http` and `await` a promise, and to read an SQL `UPDATE`. [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] in Express builds a full `pg` repository, and since a repository never sees the request, the same file works without Express.

After this lesson you will be able to:

1. Say who writes the SQL in `pg`, Drizzle and Prisma.
2. Take the last plate, with its price, in one statement in each.
3. Work out what a customer is overcharged when the price is read separately.
4. List what each choice adds to a project that started with no dependencies.
5. Choose, and give your reason.

## What an ORM is
<!-- bite: 35d97355-2e81-40b1-8357-8b5dae20fc15 -->

You've been building on Node with almost nothing installed. The database is where that stops, because Node has no PostgreSQL client of its own. You will install something. The question is how much.

The least is **`pg`**, a driver: you write SQL and get rows. The most is an **ORM** like **Prisma**: you call methods on objects, and it writes the SQL. **Drizzle** sits between them. You describe tables in JavaScript and write queries that look like SQL.

## Think of it like this
<!-- bite: 359cc00f-3250-4bdd-8467-11b165370db9 -->

You need things from the market for a pot of egusi. You can go yourself and pick every item. You can send someone with an exact list: two cups of egusi, one bunch of ugu. Or you can say "get what we need for egusi" to someone who knows.

`pg` is going yourself, Drizzle is the exact list, and Prisma is the last one.

**Where the picture stops working:** a person who forgets the pepper comes back and you notice. A query that fetches too much still gives you your soup. You only see the waste if you check the receipts, which here means the query log.

## Terms used in this lesson
<!-- bite: 0376dcec-f2e3-4de8-93ad-7c817fc4449b -->

1. **Driver**: This is the package that speaks PostgreSQL's language over the network. `pg` is the usual one.
2. **Schema file**: This is where you describe your tables to the library: `schema.js` for Drizzle, `schema.prisma` for Prisma.
3. **Generated client**: This is code that Prisma writes from your schema file. You run a command to make it, and again after every schema change.
4. **Parameter**: This is a value sent beside the SQL instead of inside it, such as `$1`. It can never be read as SQL.
5. **Guard**: This is the part of a `WHERE` that checks your rule, such as "enough portions are left".

## The last plate with pg
<!-- bite: d986fe0e-d261-45c5-91d2-f231c78670e0 -->

Two people want the last plate, and one of them must hear no. That's the query to judge every tool by:

```js
const { rows } = await pool.query(
  `UPDATE dishes SET portions_left = portions_left - $1
    WHERE id = $2 AND available AND portions_left >= $1
   RETURNING price_naira`,
  [quantity, dishId],
);
if (rows.length === 0) {
  res.writeHead(422, { 'content-type': 'application/json' });
  res.end(JSON.stringify({ error: 'not enough left' }));
  return;
}
const priceNaira = rows[0].price_naira;
```

The guard and the change travel together, so nobody can buy the plate in between. The price comes back in the same answer. Remember that part, because it's about to matter.

## Seeing the three choices
<!-- bite: 30be99be-71e7-4d1f-949f-952de6dd6892 -->

![Three ways to reach Postgres from Node: pg, where you write the SQL and get plain rows; Drizzle, where you write JavaScript shaped like SQL; and Prisma, where you call methods on a generated client and it writes the SQL](../../../images/orm-node-choices.svg)

Kysely belongs beside Drizzle: typed queries, with no schema file or relations. TypeORM and Sequelize are older ORMs that you'll meet in existing projects.

## The last plate with Drizzle
<!-- bite: 2fd20f5c-ba8a-44aa-a41a-af0ba012fd6e -->

```js
const [taken] = await db
  .update(dishes)
  .set({ portionsLeft: sql`${dishes.portionsLeft} - ${quantity}` })
  .where(and(
    eq(dishes.id, dishId),
    eq(dishes.available, true),
    gte(dishes.portionsLeft, quantity),
  ))
  .returning({ priceNaira: dishes.priceNaira });
```

Read it aloud and you can hear the SQL. If nothing matched, the array is empty and `taken` is `undefined`. The `` sql`…` `` part looks like pasted text, but Drizzle turns `${quantity}` into a parameter.

## The last plate with Prisma
<!-- bite: 7f85a2f0-99ef-4bb9-b03a-0bfb1ebc089e -->

```js
const [taken] = await prisma.dish.updateManyAndReturn({
  where: { id: dishId, available: true, portionsLeft: { gte: quantity } },
  data: { portionsLeft: { decrement: quantity } },
  select: { priceNaira: true },
});
```

No SQL in sight. The name says "many" because the guard isn't a unique key, though `id` still limits it to one dish.

You'll see older code use `updateMany` instead. That one answers `{ count: 1 }` and no price, so the price needs a second query. What could go wrong with that?

## Worked example: the price that changed in between
<!-- bite: 422a846f-13a3-49ff-a309-59994388fdbb -->

**What we know.** Tolu orders $3$ plates of ofada at ₦$1{,}500$. The code takes the portions with `updateMany`, then reads the price. Between the two, Mama changes the price to ₦$1{,}800$.

**Unknown.** What is Tolu charged, and by how much is it wrong?

$$
\begin{aligned}
\text{charged} &= 3 \times 1800 = 5400 \\
\text{agreed} &= 3 \times 1500 = 4500 \\
\text{difference} &= 5400 - 4500 = 900
\end{aligned}
$$

**In words.** Tolu pays ₦$900$ more than the price when the plates were taken. Nothing failed and nothing was logged. Two correct queries gave a wrong bill, because the world moved between them.

## Seeing the gap between two queries
<!-- bite: bd1e11dc-dace-4cf5-b0e0-bfccb1bfc4b7 -->

![A timeline of two separate queries: 3 plates are taken while the price is 1500 naira, Mama changes it to 1800, then the price is read and the customer is charged 5400 instead of 4500, which is 900 too much](../../../images/orm-node-gap.svg)

`RETURNING` closes the gap, and all three tools can ask for it.

## What each choice adds to your project
<!-- bite: 026b690e-201f-493e-83b8-d7e71c39cf56 -->

You started with no dependencies, so look at what arrives.

| | `pg` | Drizzle | Prisma |
|---|---|---|---|
| Packages | `pg` | `drizzle-orm`, `drizzle-kit`, plus `pg` | `prisma`, `@prisma/client`, an adapter, plus `pg` |
| Extra files | your `.sql` files | table definitions in JS | `schema.prisma`, a generated client |
| Extra step | none | generate migrations | generate the client and migrations |
| Orders with dishes | you write the join | a join or `with` | `include` |

None of these is wrong. Each row is something a new teammate has to learn, and something you have to upgrade.

## What an ORM buys, and what it costs
<!-- bite: 45ade011-7964-4482-8863-2fcae99c8b6d -->

**It buys** you less typing for plain reads and writes, no more turning `price_naira` into `priceNaira` by hand, and an editor that knows your columns.

**It costs** you SQL you didn't write, a schema file that must agree with the real tables, and one more tool that wants to own your migrations. Let only one own them.

One thing it doesn't buy is escape from SQL. When a page is slow, you'll be reading a query plan whichever one you chose.

## When teams switch, and when they stay
<!-- bite: 29f7a127-cbe2-46ce-81d5-72d42523d422 -->

**Move to Prisma when** there are many related tables and most screens read and write them plainly.

**Move to Drizzle or Kysely when** you like SQL but you're tired of wrong column names.

**Stay on `pg` when** the queries fit on a page or two.

Mama Put stays on `pg`. One driver, two repositories, and every query in plain sight. The functions that call the repositories don't know which package is inside, so the decision can be changed later in one place.

## Common mistakes
<!-- bite: 5c673603-9653-4f05-bb69-ac70b73f8080 -->

1. **Building SQL with a template string.** `` pool.query(`… WHERE id = ${id}`) `` pastes the value in, and that's SQL injection. The same shape is safe in Drizzle's `` sql`…` ``, so check which one you're holding.
2. **Prisma's `$queryRawUnsafe` with user input.** The name is a warning. `` $queryRaw`…` `` sends parameters.
3. **An `await` inside a `for` loop over rows.** One query per row. Use a join, `include`, or `= ANY($1)`.
4. **A new client per request.** Make one pool or one `PrismaClient` when the server starts, and share it.

## Check your understanding
<!-- bite: 7b56f483-0f65-4caa-81b5-90857a0b400d -->

Try each one before you open the answer.

1. <!-- q: mcq id="c6973e05" -->
   In which of these do you write a query as JavaScript that closely follows the shape of SQL?

   - [ ] `pg`
   - [x] Drizzle
   - [ ] Prisma
   - [ ] `node:http`

   <details><summary>Answer</summary>

   Drizzle, with `.update().set().where().returning()`. In `pg` you write SQL text, and in Prisma you pass an object that describes what you want.

   </details>

2. <!-- q: exact id="0c9054b3" answer="800" -->
   A shop takes $4$ bags of rice while the price is ₦$2{,}000$, then reads the price in a second query. By then it's ₦$2{,}200$. How many naira too much is the customer charged?

   <details><summary>Answer</summary>

   Charged $4 \times 2200 = 8800$, agreed $4 \times 2000 = 8000$, so $8800 - 8000 = \mathbf{800}$.

   </details>

3. <!-- q: mcq id="44eb527c" -->
   Which of these pastes the value into the SQL, so an attacker can change the query?

   - [ ] `` prisma.$queryRaw`SELECT * FROM dishes WHERE id = ${id}` ``
   - [ ] `` db.execute(sql`SELECT * FROM dishes WHERE id = ${id}`) `` in Drizzle
   - [x] `` pool.query(`SELECT * FROM dishes WHERE id = ${id}`) `` in `pg`
   - [ ] `pool.query('SELECT * FROM dishes WHERE id = $1', [id])` in `pg`

   <details><summary>Answer</summary>

   The third. It's an ordinary template string, so JavaScript builds the text before `pg` sees it. The first two are tagged templates, and the library receives the value separately.

   </details>

4. <!-- q: gap id="ad3ed239" answers="count" -->
   Prisma's `updateMany` returns only a ___, while `updateManyAndReturn` returns the changed rows.

   <details><summary>Answer</summary>

   A count. That's enough to know whether the guard passed, but not to know the price.

   </details>

5. <!-- q: open id="ac44c090" -->
   A friend has a small Node API with two tables and no framework. They ask whether to add Prisma. What do you tell them?

   <details><summary>Answer</summary>

   Probably not yet. Prisma would remove a little repeated SQL and give good editor help. In exchange they'd take on a schema file, a generated client, a generate step and a second idea of who owns the migrations. With two tables there isn't much repetition to remove. If the repositories sit behind a few functions, they can add it when the tables multiply.

   </details>

## Practice
<!-- bite: c01c3890-1194-409f-854b-321f1ac525a0 -->

1. Write the last-plate query for `pg` from memory, then check that the guard, the subtraction and the `RETURNING` are all there.
2. Write it again in Drizzle or Prisma, without looking.
3. List every new package, file and command your second version brought in.

**Done when** both versions refuse an order for more than is left, and your list is honest enough to show a teammate.

## Before moving on
<!-- bite: 653ac52c-866d-4069-89e1-123160cf5335 -->

One statement now takes the plate and reports its price, whichever package sends it. The order row still has to be written after that, and a crash in between would lose it.

**Next:** [[backend/frameworks/node/02-the-core-backend/016-transactions-and-isolation-1|016 — Transactions and Isolation 1]].

## Related
<!-- bite: c931c688-96e0-4db8-b257-70c58fa78166 -->

- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|The same question in Express]] — with [[backend/frameworks/express/02-the-core-backend/014a-prisma-1-the-menu-repository|Prisma]] and Drizzle repositories built in full
- [[backend/frameworks/nestjs/02-the-core-backend/015-do-you-need-an-orm|The same question in NestJS]] — where TypeORM is common
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — the `await` in a loop, counted

## About this lesson
<!-- bite: 48a8b38d-0d58-4d52-bf6c-15d3ad659945 -->

- **Not run yet:** written on 2026-12-22 from the docs for `pg` 8, Drizzle 0.45 and Prisma 7. Check in the query log that `updateManyAndReturn` sends one `UPDATE … RETURNING`, and install the same major version of `prisma` and `@prisma/client`. The bill is asserted in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 015 of [[backend/frameworks/node/index|Node]]. Covers `pg`, Drizzle and Prisma, the last plate in each, the gap between two queries, and what each adds to a project.
