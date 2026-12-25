---
id: 18329fc8-dfb3-451f-bbf8-0bc81b21fc06
---

# Optional 015c: jOOQ 1: The Menu Repository

**A menu repository on jOOQ is the menu repository rewritten with jOOQ, a typed SQL builder whose tables and columns are classes generated from the live schema.**

## Before you start
<!-- bite: 68577a26-172e-4417-af20-82003a6bd1de -->

You should have read [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]], and have the finished project from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]], started at least once so that Flyway has made the tables.

Start from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]] again, on a new copy or branch. Nothing here needs the JPA lessons.

After this lesson you will be able to:

1. Generate Java classes from your real tables, and say why you never edit them.
2. Write the menu repository in jOOQ, where the compiler checks every column name.
3. Switch the menu to jOOQ with a profile name.

## What a menu repository on jOOQ is
<!-- bite: e0201811-33e7-4336-92d8-fc49d59ba364 -->

In `PgMenuRepository` the SQL is text. Write `price_niara` by mistake and Java compiles it happily. You find out when a customer opens the menu.

jOOQ fixes that. First it reads your database and writes a Java class for each table. Then you write SQL with those classes:

```java
dsl.select(DISHES.NAME).from(DISHES).where(DISHES.ID.eq(1L))
```

You still decide every query, as with JDBC. But `DISHES.PRICE_NIARA` doesn't exist, so the mistake is a compile error. jOOQ isn't an ORM: there are no entities, no lazy loading, and nothing is saved behind your back.

## Where we stopped
<!-- bite: 5e23d7e7-34cb-41f5-86c8-60ee2a594cd0 -->

At the end of [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]] the app ran on Spring JDBC under the `postgres` profile, with in-memory versions for when it's off. Here we add a third choice, `jooq`. The menu moves in this lesson, and orders stay on JDBC until 015d.

## Choosing jOOQ as the second pair, out loud
<!-- bite: 6afcd99b-306d-41f1-9ca1-f9a7408418d8 -->

The other well-known choice is MyBatis, where the SQL lives in separate mapper files. It's a solid tool, but the compiler doesn't check those files, so a misspelt column still fails only when it runs. That's the weakness we have already.

jOOQ also teaches the most, because it's the opposite of JPA. JPA hides the SQL and gives you objects. jOOQ shows you the SQL and checks it.

## Terms used in this lesson
<!-- bite: c24672c9-76bd-4556-bb17-ec573560080d -->

1. **DSL**: This stands for **domain-specific language**, a small language made for one job. jOOQ's DSL is Java methods that read like SQL.
2. **`DSLContext`**: This is the jOOQ object you start every query from. Boot makes it for you, on the same connection pool as everything else.
3. **Code generator**: This is the part of jOOQ that reads the tables and writes the Java classes. It only reads. It never changes the database.
4. **Generated classes**: These are the classes it writes, such as `Dishes`. You never edit them. When a table changes, you generate them again.

## Step 1: install, and generate from the migrated schema
<!-- bite: 938f23b0-3874-4a79-9abd-90b268ad9ba8 -->

Add the starter to `pom.xml`:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-jooq</artifactId>
</dependency>
```

Tell the generator where your database is. These go inside `<properties>`, under `<java.version>`:

```xml
		<db.url>jdbc:postgresql://localhost:5432/mama_put</db.url>
		<db.user>postgres</db.user>
		<db.password>mamaput</db.password>
```

And add the generator to `<build><plugins>`:

```xml
<plugin>
    <groupId>org.jooq</groupId>
    <artifactId>jooq-codegen-maven</artifactId>
    <dependencies>
        <dependency>
            <groupId>org.postgresql</groupId>
            <artifactId>postgresql</artifactId>
            <version>${postgresql.version}</version>
        </dependency>
    </dependencies>
    <configuration>
        <jdbc>
            <url>${db.url}</url>
            <user>${db.user}</user>
            <password>${db.password}</password>
        </jdbc>
        <generator>
            <database>
                <inputSchema>public</inputSchema>
                <includes>dishes|orders</includes>
            </database>
            <target>
                <packageName>com.mamaput.mamaput.generated</packageName>
                <directory>src/main/java</directory>
            </target>
        </generator>
    </configuration>
</plugin>
```

Boot already knows the right version of this plugin (3.21.10 for Boot 4.2.1), so we don't write one. The plugin needs its own copy of the Postgres driver, because plugins can't see your project's dependencies.

Now generate:

```bash
./mvnw jooq-codegen:generate
```

If your database has another address or password, add for example `-Ddb.password=...` to the command. Never write a real password in `pom.xml`, because that file goes into Git.

Open the new `generated/` folder and find `tables/Dishes.java`. Each column is a constant with a type: `PRICE_NAIRA` is an `Integer`, `NAME` is a `String`. Commit these files with your code, so the project compiles without a database.

## Seeing the shape of it
<!-- bite: b8ef3b05-90ce-49f6-994c-484facd72c31 -->

Flyway makes the tables, the generator reads them, and our repository uses the classes it wrote.

![jOOQ in Mama Put: Flyway migrates the schema first, the code generator reads that database and writes typed table classes for dishes and orders, and JooqMenuRepository uses the generated DSL against the same MenuRepository interface, so queries are checked by the compiler against the generated classes while you still write every query yourself.](../../../images/sb3-jooq-map.svg)

## Step 2: make room in the profiles
<!-- bite: 3fb7974e-3004-4e32-b58a-844c21634662 -->

Under the new `jooq` profile, the menu uses jOOQ and orders use JDBC. Change three annotations:

```java
@Profile("!postgres & !jooq")   // InMemoryMenuRepository and InMemoryOrdersRepository
@Profile("postgres | jooq")     // PgOrdersRepository
```

`!` means "not", `&` means "and", `|` means "or". Leave `PgMenuRepository` on `postgres`. Now each profile gives exactly one menu repository and one orders repository.

## Step 3: the menu repository, made by the DSL
<!-- bite: fb466732-fad6-4bae-847f-788ff7388758 -->

`menu/JooqMenuRepository.java`:

```java
package com.mamaput.mamaput.menu;

import static com.mamaput.mamaput.generated.Tables.DISHES;

import java.util.List;
import java.util.Optional;
import org.jooq.DSLContext;
import org.jooq.Field;
import org.jooq.Record;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.stereotype.Repository;

@Repository
@Profile("jooq")
public class JooqMenuRepository implements MenuRepository {

    private static final List<Field<?>> COLUMNS = List.of(DISHES.ID, DISHES.NAME,
            DISHES.PRICE_NAIRA, DISHES.AVAILABLE, DISHES.PORTIONS_LEFT);

    private final DSLContext dsl;

    public JooqMenuRepository(DSLContext dsl) {
        this.dsl = dsl;
    }

    static Dish toDish(Record row) {
        return new Dish(
                row.get(DISHES.ID),
                row.get(DISHES.NAME),
                row.get(DISHES.PRICE_NAIRA),
                row.get(DISHES.AVAILABLE),
                row.get(DISHES.PORTIONS_LEFT));
    }

    @Override
    public List<Dish> list() {
        return dsl.select(COLUMNS)
                .from(DISHES)
                .orderBy(DISHES.ID)
                .fetch(row -> toDish(row));
    }

    @Override
    public Optional<Dish> findById(long dishId) {
        return dsl.select(COLUMNS)
                .from(DISHES)
                .where(DISHES.ID.eq(dishId))
                .fetchOptional(row -> toDish(row));
    }

    @Override
    public Dish create(String name, int priceNaira, int portionsLeft) {
        return dsl.insertInto(DISHES)
                .set(DISHES.NAME, name)
                .set(DISHES.PRICE_NAIRA, priceNaira)
                .set(DISHES.AVAILABLE, true)
                .set(DISHES.PORTIONS_LEFT, portionsLeft)
                .returning(COLUMNS)
                .fetchOne(row -> toDish(row));
    }

    @Override
    public boolean replace(Dish dish) {
        int changed = dsl.update(DISHES)
                .set(DISHES.NAME, dish.name())
                .set(DISHES.PRICE_NAIRA, dish.priceNaira())
                .set(DISHES.AVAILABLE, dish.available())
                .set(DISHES.PORTIONS_LEFT, dish.portionsLeft())
                .where(DISHES.ID.eq(dish.id()))
                .execute();
        return changed == 1;
    }

    @Override
    public boolean remove(long dishId) {
        try {
            int changed = dsl.deleteFrom(DISHES)
                    .where(DISHES.ID.eq(dishId))
                    .execute();
            return changed == 1;
        } catch (DataIntegrityViolationException ex) {
            throw new DishHasOrdersException();
        }
    }
}
```

Put it next to `PgMenuRepository`. The shape is the same: a list of columns, a `toDish`, and one statement in each method. Here is what changed:

1. **Names are checked.** `row.get(DISHES.PRICE_NAIRA)` gives an `Integer`, because the generated class says so. `rs.getInt("price_naira")` only trusted the text.
2. **Values are still bound.** In `DISHES.ID.eq(dishId)`, jOOQ sends `dishId` separately from the SQL, so SQL injection has no way in.
3. **The refusal has Spring's name.** jOOQ has its own exception, `org.jooq.exception.DataAccessException`. But inside a Spring Boot app, Boot turns database errors into Spring's exceptions first. So we catch `DataIntegrityViolationException`, as in [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|lesson 013]]. We tried catching jOOQ's own exception, and deleting an ordered dish gave a 500 instead of a 409.

## Step 4: swap, then rename something on purpose
<!-- bite: 4cf11ffd-4f43-4b62-a780-7e898e902bf0 -->

```bash
export SPRING_PROFILES_ACTIVE=jooq
./mvnw spring-boot:run
```

Try the menu routes. They answer as they did on JDBC, including the 409 for a dish with orders.

Now see what the generated classes are for. Rename a column in your development database, with `psql`:

```sql
ALTER TABLE dishes RENAME COLUMN price_naira TO price_ngn;
```

Generate again, then run `./mvnw compile`. The build stops, and names every line that used the old column:

```text
[ERROR] .../menu/JooqMenuRepository.java:[19,19] cannot find symbol
[ERROR] .../menu/JooqMenuRepository.java:[31,31] cannot find symbol
[ERROR] .../menu/JooqMenuRepository.java:[56,28] cannot find symbol
[ERROR] .../menu/JooqMenuRepository.java:[67,28] cannot find symbol
```

`PgMenuRepository` uses the same column, but it isn't in the list. Its SQL is text, so the compiler can't help. That's the whole argument for jOOQ.

Rename the column back and generate again:

```sql
ALTER TABLE dishes RENAME COLUMN price_ngn TO price_naira;
```

## The Java in this lesson
<!-- bite: bc695be6-bc06-47fe-af51-1b99d3b55a48 -->

1. **`import static ...Tables.DISHES`**: A static import brings in one constant, so you can write `DISHES` instead of `Tables.DISHES`.
2. **`List<Field<?>>`**: A list of columns of different types. `?` means "some type, and here it doesn't matter which".
3. **`.fetch(...)`, `.fetchOne(...)`, `.fetchOptional(...)`**: They run the query. `fetch` gives a list, `fetchOne` gives one row or `null`, and `fetchOptional` gives an `Optional`.
4. **`row -> toDish(row)`**: jOOQ calls this once for each row, so only `Dish` objects leave the repository.
5. **`.returning(COLUMNS)`**: The same as `RETURNING` in SQL. The insert gives back the new row with its id.

## Your project so far
<!-- bite: 6e1331c9-4646-4e89-825a-b0142be7aa82 -->

```text
mama-put/
├── pom.xml                                  ← + the jOOQ starter, the generator, db.* properties
└── src/main/java/com/mamaput/mamaput/
    ├── generated/                           ← NEW: written by jOOQ, never by you
    ├── menu/
    │   ├── JooqMenuRepository.java          ← NEW: our MenuRepository, on jOOQ
    │   └── InMemoryMenuRepository.java      ← profile changed
    └── orders/
        ├── PgOrdersRepository.java          ← profile changed: also runs under jooq
        └── InMemoryOrdersRepository.java    ← profile changed
```

No service, controller or test changed.

## Common pitfalls
<!-- bite: eaf8d4e7-4d27-447f-99cb-bdb8cc83e818 -->

1. **Editing a generated class.** Your change disappears the next time you generate. Change the table with a Flyway file, then generate.
2. **Generating from an empty database.** Maven still says `BUILD SUCCESS`, but it writes no classes, and it removes the old ones. Start the app once first, so that Flyway makes the tables.
3. **Forgetting to generate after a migration.** The classes still describe the old table. Migrate, generate, compile, in that order.
4. **Catching jOOQ's exception in a Boot app.** Boot has already turned it into Spring's.
5. **Two database profiles at once.** `postgres,jooq` gives two menu repositories, and the app won't start.

## Check your understanding
<!-- bite: b4b001f0-313e-414f-96b8-ea2f15bf99c5 -->

Try each one before you open the answer.

1. <!-- q: gap id="6b32243e" answers="string|text" -->
   The compiler checks `DISHES.PRICE_NAIRA`, because it's a constant in a class. It can't check a column name in hand-written SQL, because there the name is only part of a ___.

   <details><summary>Answer</summary>

   A string (text). Java doesn't look inside it, so a wrong name is found only when the query runs.

   </details>

2. <!-- q: open id="daf493cd" -->
   You run the generator against a fresh, empty database, where Flyway has never run. What do you get, and what is the fix?

   <details><summary>Answer</summary>

   Maven reports success, but no classes are written, so your repository doesn't compile: `DISHES` can't be found. Start the app once so Flyway makes the tables, then generate again.

   </details>

3. <!-- q: mcq id="76cc31c5" -->
   A client deletes a dish with orders, through jOOQ in this app. What happens?

   - [x] Postgres refuses, Boot turns jOOQ's error into `DataIntegrityViolationException`, and the adapter throws `DishHasOrdersException`: a 409
   - [ ] jOOQ deletes the orders first, then the dish
   - [ ] The delete returns 0 rows and the service invents a 409
   - [ ] The client receives jOOQ's exception message

   <details><summary>Answer</summary>

   The foreign key does the refusing, whichever library sends the `DELETE`. Because Boot translates the error, the `catch` looks the same as in the JDBC version.

   </details>

4. <!-- q: mcq id="facdcc30" -->
   Why does Flyway still own the tables, even though we have a generator?

   - [x] The generator only reads the tables and writes classes; the migration files are the only thing that can build the tables
   - [ ] Generators cannot read Postgres tables
   - [ ] Flyway is faster than the generator
   - [ ] jOOQ classes cannot be generated twice

   <details><summary>Answer</summary>

   Information flows one way: migration files make the tables, and the tables make the classes.

   </details>

5. <!-- q: open id="2d234931" -->
   A query selects only `DISHES.ID` and `DISHES.NAME`. Later code calls `row.get(DISHES.PORTIONS_LEFT)` on the result. Does the compiler catch it? What is the fix?

   <details><summary>Answer</summary>

   Not in our style. The compiler checks that the column exists in the table, but not that this query selected it, because `toDish` takes a plain `Record`. You find out when it runs. The fix is to select the column. That's also why our `COLUMNS` list and `toDish` sit next to each other: they must match.

   </details>

## Practice
<!-- bite: 3b7960fa-1312-45bc-b274-b9715381a0ab -->

1. Do the rename from Step 4, and save the compiler's list of errors. Then put the name back and make the build pass again.
2. Run with `--logging.level.org.jooq=DEBUG` and open `GET /menu/1`. Find the two lines jOOQ logs: the query, and the query with its values filled in.

   ```bash
   ./mvnw spring-boot:run -Dspring-boot.run.arguments=--logging.level.org.jooq=DEBUG
   ```

3. Misspell a column in `JooqMenuRepository`, and one in `PgMenuRepository`. Which one stops the build?

**Done when** the menu works under `jooq`, you've read a compile error caused by a changed table, and you can say why the JDBC version didn't give one.

## Before moving on
<!-- bite: f6cbfd7d-08f4-4426-b1d8-b38556fe9aa3 -->

The menu runs on SQL that you wrote and the compiler checked. Next come orders: the last plate again, and the kitchen list in one join.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/015d-jooq-2-orders-joins-and-raw-sql|Optional 015d: jOOQ 2]]. **Back to the main track, any time:** [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 59525c0e-1284-47f7-b9df-13a161e829dd -->

- [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]]: where jOOQ sits between JDBC and JPA
- [[backend/frameworks/spring-boot/02-the-core-backend/015a-spring-data-jpa-1-the-menu-repository|Optional 015a]]: the same repository on JPA
- [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]: the hand-written original

## About this lesson
<!-- bite: 6f23310b-9134-475a-a446-3882fa13a930 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 (jOOQ 3.21.10), Java 21.0.13 and PostgreSQL 18.6. The generator, every menu route under the `jooq` profile, the rename in Step 4 and the empty database in pitfall 2 were all run. Two things were broken on purpose and the checks noticed: catching jOOQ's own exception, and a migration that no longer matches the saved classes.
- **Level:** Intermediate, optional. Part 1 of 2 on jOOQ, in [[backend/frameworks/spring-boot/index|Spring Boot]]. It branches off [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]].
