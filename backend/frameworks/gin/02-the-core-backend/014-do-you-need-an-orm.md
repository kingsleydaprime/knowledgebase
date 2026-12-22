---
id: 81009ca5-dd4e-4f4a-8fea-d27c17d8b2f8
---

# Do You Need an ORM?

**An ORM (object–relational mapper) is a library that turns rows into structs in your language and back, and writes the SQL for you.**

## Before you start
<!-- bite: a2546eb0-65be-4334-ba7b-9f1507228980 -->

You should be able to write a Gin handler that binds a JSON body, and to read an SQL `UPDATE` with a `WHERE`. If the database half is new, [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]] to [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|3]] build it in the same language, with Go's standard library in Gin's place.

After this lesson you will be able to:

1. Say who writes the SQL in pgx, sqlc and GORM.
2. Sell the last plate once, in each of the three.
3. Spot the ORM code that looks right and sells the same plate twice.
4. Keep GORM's models out of your Gin handlers.
5. Give a reason for switching, and a reason for staying.

## What an ORM is
<!-- bite: fd1bd94c-4336-4a9b-9f85-5712c6a14c8a -->

Your handler has a struct and Postgres has a row. Somebody has to carry the values between them, and somebody has to write the query. Who should that be?

With an **ORM**, the library does both. You ask for a `Dish`, it writes the `SELECT`, runs it and fills the struct. In Go the best-known one is **GORM**.

Gin has no opinion here. It gives you routing, binding and validation, and it stops at the request. Nothing in it knows what a table is, so this choice is yours.

## Think of it like this
<!-- bite: 165ae47d-8eae-41d6-b8c0-c7f942133d09 -->

You need to get from Yaba to Ikeja. You can drive yourself, and choose every turn. You can write out the route and hand it to a driver, who follows it exactly. Or you can enter a taxi, say "Ikeja", and let the driver pick the road.

Writing SQL with pgx is driving yourself. sqlc is the driver following your written route. GORM is the taxi.

**Where the picture stops working:** you can look out of a taxi window and see a bad road. An ORM gives you the right answer by a bad road, and you only find out if you read its log.

## Terms used in this lesson
<!-- bite: 26a5ade4-8c9c-4353-87bc-6912d0b83155 -->

1. **Driver**: This is the library that speaks to the database. It sends your SQL and brings back rows. pgx is the usual PostgreSQL driver in Go.
2. **Code generator**: This is a tool that writes source code for you before you build. sqlc reads your SQL files and writes Go functions.
3. **Model**: This is the struct that describes one table to GORM.
4. **Struct tag**: This is the text in backticks after a field, such as `json:"name"`. Gin reads `binding` tags and GORM reads `gorm` tags.
5. **Guarded update**: This is an `UPDATE` whose `WHERE` also checks the rule, so it changes nothing when the rule fails.

## The last plate with pgx
<!-- bite: 46200a34-9fc0-4c1f-ade8-344422db0993 -->

A menu page is easy in any tool. The hard query is the last plate, so judge each tool by that one. The `dishes` table has `id`, `price_naira`, `available` and `portions_left`.

```go
const takePortions = `
    UPDATE dishes SET portions_left = portions_left - $2
     WHERE id = $1 AND available AND portions_left >= $2
    RETURNING price_naira`

var price int
err := pool.QueryRow(c.Request.Context(), takePortions, dishID, quantity).Scan(&price)
if errors.Is(err, pgx.ErrNoRows) {
    c.AbortWithStatusJSON(http.StatusUnprocessableEntity, gin.H{"error": "not enough left"})
    return
}
```

The check and the change are one statement, so nobody can get between them. `RETURNING` hands back the price at that same moment. No row back means not enough was left.

## Seeing the three choices
<!-- bite: a706769d-0214-4a56-814a-5cddc0cbfbc5 -->

All three reach the same Postgres. Going down, you write less SQL and see less of it.

![Three ways to reach Postgres from Gin: pgx, where you write the SQL and scan each column; sqlc, where you write the SQL and it writes the Go; and GORM, where you write Go and it writes the SQL](../../../images/orm-gin-choices.svg)

## sqlc: you write the SQL, it writes the Go
<!-- bite: 203aadf0-8aec-4320-ba5e-826eb697ec79 -->

You put the same query in a `.sql` file, with a name on top:

```sql
-- name: TakePortions :one
UPDATE dishes SET portions_left = portions_left - @quantity::int
 WHERE id = @dish_id AND available AND portions_left >= @quantity::int
RETURNING price_naira;
```

Run `sqlc generate`, and you call it like any Go function:

```go
price, err := q.TakePortions(ctx, db.TakePortionsParams{Quantity: 2, DishID: dishID})
```

`:one` means one row comes back, so a sold-out dish is still `pgx.ErrNoRows`. sqlc also checks the query against your table files. If you misspell `price_naira`, `sqlc generate` fails before any customer meets it. sqlc isn't an ORM, because the SQL is still yours.

## GORM: the version that looks right
<!-- bite: ae7a4d72-9cd1-4341-a50a-ac9107c442a4 -->

Here is how most people first write it in GORM:

```go
var dish Dish
db.First(&dish, dishID)
if dish.PortionsLeft < quantity {
    return ErrNotEnough
}
dish.PortionsLeft -= quantity
db.Save(&dish)
```

It reads beautifully, and it's broken. The check happens in Go and the save happens later. Another request can read the same number in between.

## Worked example: two customers, three moi moi
<!-- bite: 5050fd09-84bc-48d6-b4a1-203b86f757ba -->

**What we know.** $3$ portions are left. Ada wants $2$ and Bayo wants $2$, at the same moment.

**Unknown.** How many plates are promised?

**Read, check, save.** Both requests read $3$, and both pass the check because $3 \ge 2$. Then each saves its own answer:

$$
\begin{aligned}
\text{Ada saves} &= 3 - 2 = 1 \\
\text{Bayo saves} &= 3 - 2 = 1 \\
\text{promised} &= 2 + 2 = 4
\end{aligned}
$$

**In words.** Mama promised $4$ plates from a pot of $3$, and the table says $1$ is still left.

**The guarded update.** Ada's goes first and leaves $3 - 2 = 1$. Bayo's waits, then checks again: $1 \ge 2$ is false, so it changes nothing. Ada eats, Bayo gets an honest no, and $1$ portion really is left.

## Seeing the race
<!-- bite: 86ca48e5-59e9-41f4-ba02-168f27ad9c1b -->

The top row is the version that looks right. The bottom row is the guarded update.

![Two requests for 2 plates each from a pot of 3: with read, check, save both read 3 and 4 plates are promised, while with the guarded update Ada takes 2, Bayo matches no row, and 1 portion is left](../../../images/orm-gin-race.svg)

## GORM: the version that is right
<!-- bite: 690e0ac9-ef9c-4f55-8844-9305c62d6d44 -->

GORM can write the guarded update too. You have to ask for it:

```go
var dish Dish
res := db.WithContext(ctx).Model(&dish).
    Clauses(clause.Returning{Columns: []clause.Column{{Name: "price_naira"}}}).
    Where("id = ? AND available AND portions_left >= ?", dishID, quantity).
    Update("portions_left", gorm.Expr("portions_left - ?", quantity))
if res.Error != nil {
    return 0, res.Error
}
if res.RowsAffected == 0 {
    return 0, ErrNotEnough
}
return dish.PriceNaira, nil
```

One statement goes out, and the price comes back into `dish`. Count what you wrote, though: the guard and the subtraction are still SQL. For this query GORM saved you very little.

## What GORM buys and what it costs
<!-- bite: 1fcd6bd1-f060-4184-b552-7f2fe1f2077b -->

**It buys** you the plain work. `db.Create(&dish)`, `db.First(&dish, id)` and `db.Find(&dishes)` need no SQL and no `Scan`, and `Preload("Dish")` fetches the dishes for a list of orders.

**It costs** you three surprises worth knowing by name:

1. `db.Updates(Dish{Available: false})` changes nothing. GORM skips zero values in a struct, and `false` is one. Pass a map, or use `Select("available")`.
2. A `db.First` inside a loop sends one query for every turn of the loop.
3. `AutoMigrate` changes your tables when the app starts, with no file for anyone to review.

Add `.Debug()` to a call while you're learning, and GORM prints the SQL it sent.

## One struct with three jobs
<!-- bite: fd8b42c1-dc21-49dc-935c-7723a06dc29a -->

Gin makes one mistake very easy. A single struct can carry `json`, `binding` and `gorm` tags together:

```go
type Dish struct {
    ID         int64  `json:"id" gorm:"primaryKey"`
    Name       string `json:"name" binding:"required,max=80"`
    CostNaira  int    `json:"costNaira"`
    PriceNaira int    `json:"priceNaira" binding:"gt=0"`
}
```

Now `c.ShouldBindJSON(&dish)` lets a customer set `id`, and `c.JSON(200, dish)` tells the world what the dish costs Mama to cook. Add a column to the table and it appears in your API the same day.

Keep a request struct for Gin, a model for GORM, and copy between them inside the store.

## When teams switch, and when they stay
<!-- bite: 0af7bf09-266a-48f2-a35b-3dbe80614fb0 -->

**Switch when** most of your code is the same create, read, update and delete over many tables, or when `Scan` lines in the wrong order keep causing bugs. sqlc fixes the second one without taking your SQL away.

**Stay when** you have few tables, and your important queries are special ones.

Mama Put stays on pgx. It has two tables, and you've just seen that its hardest query is SQL in all three tools. Many teams mix: generated or ORM code for the plain queries, handwritten SQL for the few that matter. Put them all behind a store interface, and the Gin handler never knows which one answered.

## Common mistakes
<!-- bite: 39265263-250d-45b3-9976-91e92761c11c -->

1. **Read, check, save.** The race above. Put the check in the `WHERE`.
2. **Ignoring `RowsAffected`.** An update that matched nothing isn't an error in GORM. `res.Error` is `nil`.
3. **Pasting values into `Raw` or `Where` with `fmt.Sprintf`.** That's SQL injection. Use the `?` placeholders.
4. **Passing `c` to the store.** Pass `c.Request.Context()`, so the query stops when the customer leaves and the store never imports Gin.

## Check your understanding
<!-- bite: c509341f-8054-4093-84c3-f89bc91c3a5f -->

Try each one before you open the answer.

1. <!-- q: mcq id="c66885d3" -->
   Which of these writes the SQL for you?

   - [ ] pgx
   - [ ] sqlc
   - [x] GORM
   - [ ] Gin

   <details><summary>Answer</summary>

   GORM. With pgx and sqlc you write every query. sqlc writes Go code around your SQL, and Gin never touches the database.

   </details>

2. <!-- q: exact id="d4056d57" answer="10" -->
   A bakery has $6$ loaves. Two requests each want $5$, and both run read, check, save at the same moment. How many loaves are promised?

   <details><summary>Answer</summary>

   Both read $6$ and both pass $6 \ge 5$, so $5 + 5 = \mathbf{10}$ loaves are promised from a shelf of $6$.

   </details>

3. <!-- q: exact id="1aa06dd8" answer="1" -->
   The same bakery has $6$ loaves, and two requests for $5$ arrive together. This time each runs a guarded `UPDATE … WHERE loaves >= 5`. How many loaves are left at the end?

   <details><summary>Answer</summary>

   The first leaves $6 - 5 = 1$. The second checks $1 \ge 5$, which is false, and changes nothing. So $\mathbf{1}$ is left.

   </details>

4. <!-- q: mcq id="20e8b7b6" -->
   A kitchen runs `db.Model(&dish).Updates(Dish{Available: false})` in GORM to take a dish off the menu. What happens?

   - [ ] The dish becomes unavailable
   - [x] `available` isn't changed, because GORM skips zero values in a struct
   - [ ] GORM returns an error
   - [ ] Every dish becomes unavailable

   <details><summary>Answer</summary>

   `false` is Go's zero value for a bool, and GORM can't tell it from a field you left out. A map, or `Select("available")`, says you mean it.

   </details>

5. <!-- q: gap id="7bad1271" answers="binding" -->
   In a Gin app, `gorm` tags describe a column to GORM, and ___ tags tell Gin how to validate the request.

   <details><summary>Answer</summary>

   `binding`. When both sit on one struct, your table and your API change together, whether you want that or not.

   </details>

6. <!-- q: open id="b8f6a4fc" -->
   A teammate wants GORM so that "nobody has to know SQL". Give both sides.

   <details><summary>Answer</summary>

   GORM removes the SQL and the `Scan` lines from plain queries, which is a real saving over many tables. But the queries that protect stock still need SQL ideas: a guard in the `WHERE` and one statement. Without them, people write read, check, save and sell the same plate twice. You also need SQL to read GORM's log when a page is slow.

   </details>

## Practice
<!-- bite: cfaadcae-980a-498b-8617-1fa52019435b -->

Take the broken GORM version and prove it's broken on paper.

1. Write two columns, one per request. Fill in what each reads, checks and saves when $5$ jollof are left and each wants $3$.
2. Do it again with the guarded update.
3. Split the one-struct-three-jobs `Dish` into a request struct, a response struct and a model.

**Done when** your first table promises $6$ plates, your second leaves $2$ and refuses one customer, and `CostNaira` appears in the model only.

## Before moving on
<!-- bite: c1f4c22c-ce32-4939-bc6f-2fbdf505bf47 -->

You can now say who writes the SQL in each tool, and you know that all of them need the guard. One statement protected the plate here. An order also has to be written, though, and that makes two statements that must both happen or neither.

**Next:** [[backend/frameworks/gin/02-the-core-backend/015-transactions-and-isolation-1|015 — Transactions and Isolation 1]].

## Related
<!-- bite: d300220b-e36d-4bc9-a385-abe3995a107a -->

- [[backend/frameworks/net-http/02-the-core-backend/014-do-you-need-an-orm|The same question in net/http]] — Bun and Ent as well
- [[backend/frameworks/net-http/02-the-core-backend/014a-gorm-1-the-menu-store|GORM 1]] and [[backend/frameworks/net-http/02-the-core-backend/014c-sqlc-1-dish-queries|sqlc 1]] — the same stores built in full
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — the query in a loop, measured

## About this lesson
<!-- bite: 43cafef8-8b31-44a2-b21e-9d1c15860247 -->

- **Not run yet:** written on 2026-12-22 from the pgx v5, sqlc 1.31 and GORM 1.31 docs. Check that the GORM update fills `PriceNaira` and reports `RowsAffected` $1$, then $0$. The race is worked out in `scripts/diagrams/backend_orm.py`.
- **Level:** Intermediate. Lesson 014 of [[backend/frameworks/gin/index|Gin]]. Covers pgx, sqlc and GORM, the last-plate race, GORM's zero values and struct tags shared with Gin.
