---
id: c56aeb74-ee7c-4c3c-9062-3d653e635f30
---

# Data with PostgreSQL 2: The Pool and a Real Repository

**A repository on Postgres is a class with the same functions the menu repository already promises, but each one runs SQL against PostgreSQL instead of touching a list.**

## Before you start
<!-- bite: dfc20149-11b1-4c49-acae-666b6c30bd78 -->

You should have the `dishes` and `orders` tables from [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]], built by Flyway migrations, with Mama's menu seeded in the database and the datasource settings in `application.properties`.

After this lesson you will be able to:

1. Explain the connection pool Boot auto-configured, size it for this process, and say what the eleventh concurrent request does.
2. Write a repository that meets the same `MenuRepository` interface on Postgres, mapping rows to our own shape with named binds.
3. Swap implementations with profiles — one candidate per run — and say why a bound value can never become SQL.

## What a repository on Postgres is
<!-- bite: ff3b6e9e-f401-4cde-b066-90e56d8816d7 -->

In part 1 we built the tables, but the app still reads its lists. So how does a Boot app talk to Postgres, quickly and safely, without any other file noticing the change? It is the same storekeeper from Structuring a Spring Boot App, with a real storeroom: `list`, `findById`, `create`, `replace` and `remove` all stay, and each one now borrows a connection from a shared pool. The service above it cannot tell the difference, because the interface never changed — that is the promise Wiring Dependencies made, kept.

This is part 2 of 3. We size the pool, give dishes their `portions_left` everywhere, write the menu repository for real, and switch it on. Part 3 writes the orders repository, fixes the last-plate race with a transaction, and makes the same one-profile move for orders.

## Where we stopped
<!-- bite: ddf9f242-471f-4e3b-84c6-bcce3e2c4a05 -->

Part 1 left the tables built and seeded, the pool configured in a properties line, and the app still serving its in-memory lists — two menus, deliberately, until this lesson's swap. Opening a fresh connection per request would work, slowly: each takes tens of milliseconds to establish, and Postgres struggles with hundreds open at once. And every query from now on carries values from the outside world, which is exactly where SQL injection comes from.

## Terms used in this lesson
<!-- bite: 139b3df9-dab0-442f-8fb8-0033f479ee4c -->

1. **Connection**: This is an open line between your app and the database. Opening one takes time, so you do not want a new one per request.
2. **Connection pool**: This is a small set of connections opened once and reused. A thread borrows one, runs its queries, and gives it back. Boot auto-configures the HikariCP pool from `spring-boot-starter-jdbc`; `maximum-pool-size` caps it per process.
3. **Named bind**: This is a placeholder with a name (`:id`, `:priceNaira`) in the SQL text, with the value travelling separately in a parameter map. The database never mixes the value into the SQL, so a value can never be run as SQL. This is what stops **SQL injection**.
4. **Row mapping**: This is translating a database row — snake_case columns, JDBC types — into our own record shape, in one place in the repository. Nothing above the repository ever sees a row.
5. **Profile** (from Wiring Dependencies): This is the named switch choosing which beans exist in a run. Today it earns its keep: `postgres` selects the database repositories, its absence selects the in-memory ones, and exactly one candidate satisfies each constructor either way.

## Step 1: the pool, sized for one process
<!-- bite: 18b01458-0db8-4265-8abd-ffe1f9ea8e24 -->

No pool code appears anywhere in this subject, and that absence is the lesson: `spring-boot-starter-jdbc` puts HikariCP on the classpath, and Boot auto-configures a pool from the `spring.datasource.*` properties part 1 wrote — including the cap it stated out loud:

```properties
spring.datasource.hikari.maximum-pool-size=10
```

`10` means at most ten connections **in this process**. Tomcat's request threads borrow from it per query and return connections automatically when the template call ends — there is no manual release to forget, the property Flask's sync pool lacks. If eleven threads need the database at the same instant, the eleventh waits a few milliseconds for the first returned connection. That wait is a feature: Postgres slows down badly with too many connections, and the pool protects it.

Size it honestly for this stack, which differs from the siblings'. Flask's arithmetic was workers × pool-size, because each gunicorn worker is a process with its own pool. Here there is one process today: ten connections total, however many threads Tomcat runs. When Scaling Out later runs three copies of this app, the total is 3 × 10 = 30 connections, comfortably under Postgres's default limit of 100, with headroom for a human in psql. Past that, the levers are the cap, the copy count, and eventually a dedicated pooler — Production's arithmetic to redo then, with these numbers as its starting point. Sixty-four threads do not mean sixty-four connections; threads borrow, queries run, connections return.

## Seeing the pool
<!-- bite: bc9f6845-13f3-42a0-823b-178879dec93f -->

What the cap means when the kitchen gets busy.

![The Hikari connection pool Boot auto-configures, capped at 10 in this process: ten requests borrow a connection and give it back, an eleventh waits a few milliseconds for the first one returned, and the cap protects Postgres, which slows down badly with too many open connections.](../../../images/sb2-pool.svg)

## Step 2: dishes gain portions_left, everywhere
<!-- bite: f0421f26-ee00-416f-97ab-0ecfe3d3da3c -->

The column has existed since part 1; now the Java catches up, in one sweep. `Dish` gains the component last (JSON field order follows declaration order):

```java
public record Dish(long id, String name, int priceNaira, boolean available, int portionsLeft) {
}
```

`NewDish` gains it as a required, ranged input — the kitchen states how much it cooked:

```java
@JsonIgnoreProperties(ignoreUnknown = true)
public record NewDish(
        @NotBlank @Size(max = 80) String name,
        @Min(1) @Max(100_000) int priceNaira,
        @Min(0) @Max(500) int portionsLeft) {

    public NewDish {
        if (name != null) {
            name = name.trim();
        }
    }
}
```

`DishChanges` gains the boxed version — with the one constraint choice worth arguing about. `@Min(0)`, not `@Positive`: a finished pot is exactly `0`, and PATCHing a dish to zero portions is a real kitchen action. `@Positive` here would refuse the most meaningful value the field has. (A real catch from this subject's own drafting, kept in print so the pattern sticks: check what zero *means* before reaching for `@Positive`.)

```java
@JsonIgnoreProperties(ignoreUnknown = true)
public record DishChanges(
        @Size(max = 80) String name,
        @Positive Integer priceNaira,
        Boolean available,
        @Min(0) Integer portionsLeft) {
}
```

The service changes are two lines. `add` passes the new component through, and `change` gains one merge line in Structuring's pattern:

```java
    public Dish add(NewDish input) {
        return menuRepository.create(input.name(), input.priceNaira(), input.portionsLeft());
    }

    // in change(...), after the available line:
                changes.portionsLeft() != null ? changes.portionsLeft() : current.portionsLeft());
```

And the in-memory repository — kept, for the default profile and for tests — grows the same component: its `create` signature becomes `create(String name, int priceNaira, int portionsLeft)`, its seeds carry `40`, `25`, `0`. The interface changed its `create` in lockstep; that is the whole blast radius, which is what an interface behind a seam is for.

## Step 3: the menu repository, for real
<!-- bite: 67743ea0-4275-4d86-978c-d377b91bc1df -->

`menu/PgMenuRepository.java`, in full:

```java
package com.mamaput.mamaput.menu;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgMenuRepository implements MenuRepository {

    private static final String COLUMNS = "id, name, price_naira, available, portions_left";

    private final NamedParameterJdbcTemplate jdbc;

    public PgMenuRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    static Dish toDish(ResultSet rs) throws SQLException {
        return new Dish(
                rs.getLong("id"),
                rs.getString("name"),
                rs.getInt("price_naira"),
                rs.getBoolean("available"),
                rs.getInt("portions_left"));
    }

    @Override
    public List<Dish> list() {
        return jdbc.query(
                "SELECT " + COLUMNS + " FROM dishes ORDER BY id",
                Map.of(),
                (rs, rowNum) -> toDish(rs));
    }

    @Override
    public Optional<Dish> findById(long dishId) {
        List<Dish> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM dishes WHERE id = :id",
                Map.of("id", dishId),
                (rs, rowNum) -> toDish(rs));
        return rows.stream().findFirst();
    }

    @Override
    public Dish create(String name, int priceNaira, int portionsLeft) {
        return jdbc.queryForObject(
                "INSERT INTO dishes (name, price_naira, available, portions_left) "
                        + "VALUES (:name, :priceNaira, true, :portionsLeft) "
                        + "RETURNING " + COLUMNS,
                Map.of("name", name, "priceNaira", priceNaira, "portionsLeft", portionsLeft),
                (rs, rowNum) -> toDish(rs));
    }

    @Override
    public boolean replace(Dish dish) {
        int changed = jdbc.update(
                "UPDATE dishes SET name = :name, price_naira = :priceNaira, "
                        + "available = :available, portions_left = :portionsLeft WHERE id = :id",
                Map.of("name", dish.name(),
                        "priceNaira", dish.priceNaira(),
                        "available", dish.available(),
                        "portionsLeft", dish.portionsLeft(),
                        "id", dish.id()));
        return changed == 1;
    }

    @Override
    public boolean remove(long dishId) {
        try {
            int changed = jdbc.update(
                    "DELETE FROM dishes WHERE id = :id",
                    Map.of("id", dishId));
            return changed == 1;
        } catch (DataIntegrityViolationException ex) {
            if ("23503".equals(sqlStateOf(ex))) {
                throw new DishHasOrdersException();
            }
            throw ex;
        }
    }

    private static String sqlStateOf(Throwable thrown) {
        for (Throwable cause = thrown; cause != null; cause = cause.getCause()) {
            if (cause instanceof SQLException sql && sql.getSQLState() != null) {
                return sql.getSQLState();
            }
        }
        return null;
    }
}
```

Go through it slowly. Each method does the same thing the in-memory version did, and satisfies the same interface. Five things to notice:

1. **`:name` binds, never pasting.** SQL text and values travel separately in the parameter map. The one piece of concatenation, `COLUMNS`, is a constant this class wrote — no request byte ever reaches the SQL text. (See why the distinction matters, next section.)
2. **`RETURNING` hands back the written row**, so `create` needs no second query to learn the generated id. The identity column picks the id; the row comes home with it.
3. **`toDish` is the only translator.** `price_naira` becomes `priceNaira` here and nowhere else; routes and services speak records. The explicit column list (never `SELECT *`) is also why `created_at` is absent: no record carries it yet, so we do not fetch what we do not map. The column waits for the presenters arc, as in the sibling subjects.
4. **`replace` is a fixed `SET` list.** Structuring's design merges the dish in the service and hands the repository a whole `Dish`, so the update needs no dynamic column building. Express's repository takes *changes* instead, and must build its `SET` clause from an allow-list — same safety rule, different seam. Here the merged record is the allow-list.
5. **`remove` speaks SQLSTATE `23503`.** Deleting a dish that orders reference violates the foreign key. Spring's template translates database failures into its own exception family (`DataIntegrityViolationException`); the helper walks the cause chain to the underlying `SQLException` and reads its two-digit-class state code. `23503` (foreign key violation) becomes our `CONFLICT` kind from Errors 1 — a 409 with advice — instead of a 500. Any other integrity failure rethrows untouched. The new exception is one small file in `menu/`:

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DishHasOrdersException extends ApiException {

    public DishHasOrdersException() {
        super(ErrorKind.CONFLICT, "dish-has-orders",
                "This dish has orders, so it cannot be deleted. Mark it unavailable instead.");
    }
}
```

One dependency note: the constructor asks for `NamedParameterJdbcTemplate`, and Boot supplies it — auto-configured from the datasource, pool included. No `@Bean` method, no factory: the container wiring from Wiring Dependencies carrying a new collaborator without a blink.

## Step 4: switch it on with a profile
<!-- bite: 25f36433-9500-457d-aef9-892c150ccdb4 -->

The swap Wiring Dependencies previewed, now executed. `InMemoryMenuRepository` gains the negated default profile; the PostgreSQL one carries `postgres` (already in the print above). Two lines changed in one file, one annotation added in the other:

```java
@Repository
@Profile("!postgres")
public class InMemoryMenuRepository implements MenuRepository {
```

Run with the profile:

```bash
export SPRING_PROFILES_ACTIVE=postgres
./mvnw spring-boot:run
```

Boot activates the `postgres` profile from the environment (relaxed binding again: `SPRING_PROFILES_ACTIVE` onto `spring.profiles.active`), so `PgMenuRepository` is the one scanned candidate and the in-memory class is not instantiated at all. Unset the variable and restart: the lists are back, seeded as always, no database needed to boot. Exactly one candidate per run — the ambiguity failure from Wiring Dependencies cannot occur in either mode.

Say the hybrid state plainly: orders still run on their in-memory list, because the orders repository is part 3's work (its transaction is the hard half). For one lesson the app is half database, half lists, and `POST /orders` still validates dishes against whichever menu profile is active — the menu service does not know or care. The sibling Express subject defers *both* swaps to its part 3, because its composition root is one function switched in one place; a profile per bean lets Boot switch menu first, orders in part 3 with the same one-line move. Different mechanism, same seam, stated so the difference reads as design rather than drift.

## Why placeholders matter: SQL injection
<!-- bite: c0fef52a-e698-4129-a7c6-962900495280 -->

Here is what you must never write:

```java
// NEVER — do not paste values into SQL text
jdbc.query("SELECT " + COLUMNS + " FROM dishes WHERE id = " + dishId, ...);
```

Validation already checks ids at the door. But imagine one route forgot. A value reaching SQL text becomes *syntax*: `1; DROP TABLE orders` pasted into a statement is two instructions, and Postgres obligingly runs both. Every order is gone. With `:id` binds, Postgres receives the SQL and the value **separately**; the database parses the text first, with the value as data only. The same string is then just a strange id that matches no row. Validation and placeholders together: two locks on the same door, each sufficient alone, neither trusted alone.

## Seeing the two ways
<!-- bite: 22e3786d-4017-4790-9ea7-43830a173c29 -->

The same hostile value, sent the two ways.

![SQL injection, two ways: pasting a client value like 1;DROP TABLE orders into the SQL text makes two statements and deletes every order, while a named placeholder sends the SQL and the value separately so the same text is just a strange id that matches no dish.](../../../images/sb2-injection.svg)

## Trying it
<!-- bite: 7f9d0443-4d84-4eab-9b13-63e07e13451d -->

With the `postgres` profile active:

```bash
curl -s http://localhost:8080/menu
# {"data":[{"id":1,"name":"Jollof rice","priceNaira":1500,"available":true,"portionsLeft":40}, ...]}

curl -s -X POST http://localhost:8080/menu -H "Content-Type: application/json" \
  -H "X-Staff-Key: jollof123" \
  -d '{"name":"Ofada rice","priceNaira":2000,"portionsLeft":30}'
# 201, the stored row echoed back with its generated id and portionsLeft
```

The menu now answers from Postgres: restart the app and the ofada dish survives, because the notebook stays at the shop. For the 409: give dish 1 a database order first (orders still live in memory, so this row is psql-only for now), then delete through the API:

```bash
docker exec -it mama-put-db psql -U postgres -d mama_put \
  -c "INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 2, 3000);"

curl -s -X DELETE http://localhost:8080/menu/1 -H "X-Staff-Key: jollof123"
# 409 dish-has-orders — "Mark it unavailable instead."
```

And the honest contrast run: unset `SPRING_PROFILES_ACTIVE`, restart, and `GET /menu` answers the seeded lists again, portions and all (the in-memory seeds grew them in Step 2). Two implementations, one interface, zero service changes between the runs.

## The Java in this lesson
<!-- bite: 5fc08481-33bc-4afb-831c-7573b7bcd355 -->

1. **The row-mapper lambda `(rs, rowNum) -> toDish(rs)`**: Spring's `RowMapper` functional interface. The template calls it once per result row with a cursor positioned on that row; our `toDish` reads the named columns off it. Explicit getters, no reflection, no annotation ceremony — the mapping is code a reader can audit.
2. **`Map.of("id", dishId)` as the parameter source**: An immutable map from bind names to values. A typo'd name fails loudly at query time (no value bound), which is the named spelling paying rent over anonymous `?` positions.
3. **`queryForObject` with `RETURNING`**: Runs the insert and maps the single returned row. If the statement returned no row, the template throws rather than handing back `null` — a created dish that cannot be read back is an error worth shouting about.
4. **`cause instanceof SQLException sql` in a loop**: Pattern variables again, walking `getCause()` until a database exception with a state code appears. Translation layers wrap; the programming task is reaching the root cause honestly.
5. **`@Profile("!postgres")`**: The negated profile — active in every run *except* when `postgres` is. That one character is what keeps the one-candidate rule true with no launcher flags in the default run.

## Common pitfalls
<!-- bite: 87d55efc-6e0f-46e6-952f-48180741288e -->

1. **Forgetting the profile on the old implementation.** Add `PgMenuRepository` without gating `InMemoryMenuRepository`, and startup fails ambiguous — the container refusing to guess, exactly as Wiring Dependencies promised. The negated profile is not decoration.
2. **`@Positive` on portions.** Zero portions is the finished pot, a value the kitchen PATCHes to deliberately. `@Min(0)` is the right constraint; `@Positive` refuses the one update that matters.
3. **Pasting values into SQL.** String-concatenating a value into a statement is injection waiting for one forgotten validation. Binds for values, constants for columns, always.
4. **Letting rows leak.** If a response ever shows `price_naira`, a mapping was skipped. Every row passes through `toDish` before it leaves the repository.
5. **`SELECT *` by habit.** Explicit columns keep `created_at` (unmapped, today) and any future column out of the row unread; a widened table then cannot silently change what the mapper receives.
6. **Catching integrity errors too broadly.** Only `23503` becomes the polite 409. Every other database failure rethrows to the catch-all 500 door, logged in full — narrowing the catch is what keeps bugs visible.

## Check your understanding
<!-- bite: 2b002320-0032-425c-bb16-0fc43d00ee61 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d7df9877" -->
   The pool caps at 10 and fifteen requests need the database at the same moment. What happens?

   - [x] Ten borrow connections and run; five wait for a returned connection
   - [ ] All fifteen get their own connection
   - [ ] Five are refused with database errors
   - [ ] The pool quietly grows to fifteen

   <details><summary>Answer</summary>

   The cap is per process and hard. Waiting requests queue briefly for a returned connection — a few milliseconds of patience protecting Postgres from connection overload, which is the right trade.

   </details>

2. <!-- q: mcq id="a462d151" -->
   Which of these is safe to send to Postgres?

   - [x] `jdbc.query("SELECT ... WHERE name = :name", Map.of("name", name), ...)`
   - [ ] `"SELECT ... WHERE name = '" + name + "'"`
   - [ ] `"SELECT ... WHERE name = " + name`
   - [ ] Building the SQL with `String.format` around the name

   <details><summary>Answer</summary>

   Only the bound version keeps the value apart from the SQL text. Every pasted variant lets a value become syntax — validation at the door is the second lock, never the only one.

   </details>

3. <!-- q: gap id="ab403f35" answers="Min(0)" -->
   `portionsLeft` in `DishChanges` takes `@___`, not `@Positive`, because `0` — the finished pot — is a value the kitchen legitimately sends.

   <details><summary>Answer</summary>

   `@Min(0)`. The constraint must admit the meaningful zero; `@Positive` would refuse exactly the PATCH that marks a dish finished.

   </details>

4. <!-- q: open id="2964f3b0" -->
   With the `postgres` profile active, a client deletes dish 1, which has an order row in the database. Walk the outcome from the SQLSTATE to the HTTP answer.

   <details><summary>Answer</summary>

   The delete violates the foreign key; Postgres reports state `23503`, Spring's template translates it to `DataIntegrityViolationException`, and `sqlStateOf` walks the causes to that code. `PgMenuRepository` turns it into `DishHasOrdersException` — kind `CONFLICT`, code `dish-has-orders` — and Errors 1's table answers 409 with the "mark it unavailable" advice. No 500 ever reaches the client.

   </details>

5. <!-- q: mcq id="d9f202e9" -->
   `SPRING_PROFILES_ACTIVE` is unset. Which `MenuRepository` bean does the container inject?

   - [x] `InMemoryMenuRepository`, via its negated `@Profile("!postgres")` — the PostgreSQL one is not registered
   - [ ] `PgMenuRepository`, because `@Repository` stereotypes always win
   - [ ] Both, alternating per call
   - [ ] Neither; startup fails for a missing bean

   <details><summary>Answer</summary>

   Profiles decide existence per run. Without the profile, the negated annotation is satisfied and `postgres` is not, leaving exactly one candidate — the rule Wiring Dependencies chose profiles to keep.

   </details>

6. <!-- q: exact id="0afb48dd" answer="RETURNING" -->
   `create` learns the generated id without a second query because the INSERT ends with `RETURNING`, handing back the ___ row.

   <details><summary>Answer</summary>

   The inserted row itself: `queryForObject` maps it through `toDish`, id and all. One round trip, no read-after-write race.

   </details>

7. <!-- q: open id="33ec5802" -->
   A route answers with `"price_naira"` in its JSON. What boundary was crossed, and where is the fix?

   <details><summary>Answer</summary>

   A database row escaped the repository unmapped. The fix is in `toDish` — every row becomes a `Dish` before it leaves `PgMenuRepository`, and no other layer knows snake_case exists.

   </details>

8. <!-- q: mcq id="52faca0e" -->
   Why is `created_at` in the table but not in `COLUMNS` or the `Dish` record?

   - [x] No record carries it yet, so fetching it would be unread data; the column precedes its Java field until the presenters arc needs it
   - [ ] Postgres cannot return timestamps through JDBC
   - [ ] `timestamptz` values break Jackson
   - [ ] The mapper cannot read a column it did not insert

   <details><summary>Answer</summary>

   The explicit column list maps exactly what the record holds. `created_at` exists in the schema from part 1 — cheap now, painful to add under a live table later — and joins the mapping when a lesson first needs to show it.

   </details>

## Practice
<!-- bite: 1963cfe8-6ba2-4d45-96ea-019627fca391 -->

1. Both-mode check: with `SPRING_PROFILES_ACTIVE=postgres`, `POST` a dish with `portionsLeft: 30` and note its id; restart the app under the same profile and confirm the dish survives `GET /menu`. Then unset the profile, restart, and confirm the lists answer instead (and the new dish is absent there — the two stores are independent until part 3 joins orders).
2. The refusal drill: insert a database order for dish 2 in psql, `DELETE /menu/2` with the staff key, and predict the 409's code before running it. Then PATCH dish 2's `portionsLeft` to `0` and confirm the finished pot is accepted cleanly.

**Done when** the profiled run serves the seeded menu from Postgres with `portionsLeft` everywhere, the created dish survives a restart under the profile, the delete answers 409 `dish-has-orders`, and the no-profile run still boots and serves its lists.

## Your project so far
<!-- bite: e0ab1747-c764-46e6-bc7b-c0d382d90bf4 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── menu/
    │   ├── Dish.java                     ← gains portionsLeft
    │   ├── NewDish.java                  ← + portionsLeft @Min(0) @Max(500)
    │   ├── DishChanges.java              ← + portionsLeft @Min(0) (zero is meaningful)
    │   ├── DishHasOrdersException.java   ← NEW: CONFLICT dish-has-orders
    │   ├── MenuRepository.java           ← create gains portionsLeft
    │   ├── InMemoryMenuRepository.java   ← @Profile("!postgres"): the default run
    │   └── PgMenuRepository.java         ← NEW: @Profile("postgres"), named binds, toDish
    ├── orders/                           ← unchanged: lists until part 3
    └── shared/                           ← unchanged
```

The menu now has two honest implementations behind one interface, selected by profile, and the pool underneath is Boot's own work. What remains of the database move is the hard half: orders, portions as a guarded decrement, and the last plate.

## Before moving on
<!-- bite: b2d5ac1a-74bf-4fb2-9336-78da70209fec -->

The menu has a real repository on Postgres behind the same interface the list had, values travel as binds, and a profile line switches stores. Two things are still missing. The orders repository — with the `portions_left` decrement and the transaction that makes the last plate atomic — and, after the core backend part finishes, an optional detour arc (lessons 015 to 015d, coming next batch) that argues the ORM question against this raw-SQL track and swaps JPA in behind these same interfaces if you follow it. Driver first, detour second, exactly as the sibling subjects sequence it.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]]. A race condition, a conditional `UPDATE`, a transaction, and one line in the composition root — profile swap for orders, and the pot that cannot be oversold.

## Related
<!-- bite: 97ec7f4d-6717-4c9c-b11c-ba0be6aeefaf -->

- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]] — pools measured, leaks and all
- [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|Previous: Data with PostgreSQL 1]]

## About this lesson
<!-- bite: 6da8bf4a-eaf8-4c88-a6d0-8c89885f5ab7 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]] in Spring idiom (Hikari auto-configured with a stated cap instead of a hand-built pool, `NamedParameterJdbcTemplate` named binds, explicit row mapping, profiles as the composition-root swap, `23503` bridged to the conflict kind), against the migrated-tables state Data with PostgreSQL 1 created, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 as the full tree of this lesson's end state (30 files), and the row mapping, service refusals and portion-merge were executed in a scratch harness — Hikari sizing behaviour, template exception translation and its SQLSTATE cause chain, profile activation from the environment, and every HTTP answer are not observed and are on this batch's live-check list. The SQL shapes were additionally exercised on the labelled scratch `postgres:16-alpine`; lessons pin `postgres:17`.
- **Level:** Intermediate. Lesson 13, part 2 of 3 on PostgreSQL, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the auto-configured pool and its per-process arithmetic, `portionsLeft` arriving on records and both repositories, a `NamedParameterJdbcTemplate` menu repository with explicit row mapping, named-bind injection safety, the profile swap, and foreign-key refusal as a 409 conflict.
