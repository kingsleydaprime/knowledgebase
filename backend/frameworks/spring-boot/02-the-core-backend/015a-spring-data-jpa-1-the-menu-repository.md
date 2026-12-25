---
id: 2d870008-8544-428f-8966-400a08e8c293
---

# Optional 015a: Spring Data JPA 1: The Menu Repository

**Spring Data JPA is Spring's ORM layer: you write entity classes mapped to tables and declare repository interfaces, and Spring Data and Hibernate write the SQL.**

## Before you start
<!-- bite: e5a9b7f1-a9c8-439e-adf1-bdb5bb993e92 -->

You should have read [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]], and have the finished project from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]: `PgMenuRepository` and `PgOrdersRepository` working on Postgres, and tables made by the Flyway migrations `V001` to `V003`.

This is a side road. Work on a copy of the project or on a Git branch, because the main track ([[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|lesson 016]] onwards) carries on from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]] without any of these files.

After this lesson you will be able to:

1. Describe the `dishes` table in a JPA entity class, and have Hibernate check it against the real table.
2. Let Spring Data build a repository from an interface, and put it behind our own `MenuRepository`.
3. Switch the menu to JPA with a profile name.
4. Turn "this dish has orders" from the database into our 409.

## What Spring Data JPA is, in this lesson
<!-- bite: d6b4e27d-4af7-4feb-87f4-f6f612205fa4 -->

So far you wrote every SQL statement yourself. With JPA you describe the table once, as a Java class, and the library writes the SQL. Three parts work together:

1. **Entities**: classes you write, one for each table.
2. **Spring Data repositories**: interfaces you declare. Spring Data writes the class behind them when the app starts.
3. **Hibernate**: the library underneath, which writes the SQL and sends it.

Hibernate can also create tables from your classes. We don't let it. Flyway already owns our tables, so we set Hibernate to `validate`: when the app starts, it compares our class with the real table, and refuses to start if a mapped column is missing. It never creates or changes a table.

## Where we stopped
<!-- bite: 1cb7fc3b-8f02-4701-be07-de2d69282a21 -->

The app talks to Postgres through Spring JDBC. A profile picks the repositories: `PgMenuRepository` and `PgOrdersRepository` run under `postgres`, and the in-memory ones run without it.

In this lesson only the menu moves to JPA. Orders stay on JDBC until 015b. Both can run side by side, because JPA uses the same connection pool as JDBC, so there are still only 10 connections.

## Terms used in this lesson
<!-- bite: 49199397-29b6-47b3-abb3-0059f6394323 -->

1. **Entity**: This is a class mapped to one table. One object of the class is one row. `DishEntity` below is the `dishes` table.
2. **`JpaRepository`**: This is Spring Data's ready-made interface with `findAll`, `findById`, `save`, `deleteById` and more. You extend it, and Spring Data writes the working class.
3. **Derived query**: This is a query Spring Data makes from a method's name. `findByAvailableTrue()` becomes "select the dishes that are available".
4. **Persistence context**: This is Hibernate's working memory during one transaction. It remembers every entity it loaded, and notices when you change one.
5. **Managed and detached**: An entity is **managed** while its transaction is open, so Hibernate saves your changes to it. After the transaction ends it is **detached**: just an ordinary object, and changes to it go nowhere.
6. **Flush**: This is the moment Hibernate sends its waiting changes to the database. It normally happens just before the transaction commits.

## Step 1: install, and make room in the profiles
<!-- bite: 8a6995b1-8438-4ac0-960e-5e82f1255dc2 -->

Add one starter to `pom.xml`. Keep the JDBC starter, because orders still use it:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-data-jpa</artifactId>
</dependency>
```

There is no version number, because Boot picks one that fits (Hibernate 7.4 for Boot 4.2). Then two lines in `application.properties`:

```properties
spring.jpa.hibernate.ddl-auto=validate
spring.jpa.open-in-view=false
```

The first is the check from above. The second ends Hibernate's working memory with the transaction, instead of keeping it open for the whole web request. That makes mistakes with lazy loading fail loudly, and 015b needs that.

Now the profiles. We want a new one, `jpa`, where the menu uses JPA and orders use JDBC. Today the in-memory classes run whenever `postgres` is off, so they would also run under `jpa`. Change three annotations:

```java
@Profile("!postgres & !jpa")   // InMemoryMenuRepository and InMemoryOrdersRepository
@Profile("postgres | jpa")     // PgOrdersRepository
```

`!` means "not", `&` means "and", `|` means "or". Leave `PgMenuRepository` alone.

## Step 2: the dish entity, checked against the migration
<!-- bite: 9f9a90d5-a51d-4d7e-8ca9-8d01aab9dbbb -->

Open `V001__create_dishes.sql` beside you, and write `menu/DishEntity.java`:

```java
package com.mamaput.mamaput.menu;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "dishes")
public class DishEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String name;

    @Column(name = "price_naira")
    private int priceNaira;

    private boolean available;

    @Column(name = "portions_left")
    private int portionsLeft;

    public DishEntity() {
    }

    public DishEntity(String name, int priceNaira, boolean available, int portionsLeft) {
        this.name = name;
        this.priceNaira = priceNaira;
        this.available = available;
        this.portionsLeft = portionsLeft;
    }

    public Dish toDish() {
        return new Dish(id, name, priceNaira, available, portionsLeft);
    }

    public Long getId() {
        return id;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public int getPriceNaira() {
        return priceNaira;
    }

    public void setPriceNaira(int priceNaira) {
        this.priceNaira = priceNaira;
    }

    public boolean isAvailable() {
        return available;
    }

    public void setAvailable(boolean available) {
        this.available = available;
    }

    public int getPortionsLeft() {
        return portionsLeft;
    }

    public void setPortionsLeft(int portionsLeft) {
        this.portionsLeft = portionsLeft;
    }
}
```

Compare it with the table:

1. **Names.** `@Table` gives the table's name. `@Column(name = "price_naira")` links the Java name `priceNaira` to the column. `name` and `available` are spelt the same on both sides, so they need nothing.
2. **The id.** `IDENTITY` means "the database makes the id". Hibernate leaves it out of the `INSERT` and reads it back.
3. **A class, not a record.** Hibernate makes an empty object first and fills it in afterwards, so it needs a constructor with no arguments and fields that can change. A record has neither. So `Dish` stays as it is, and `toDish()` turns an entity into one.
4. **The rules stay in the table.** The `CHECK`s from `V001` still do their job. The entity doesn't repeat them.
5. **Two columns are left out.** `created_at` and `description` have no field here, and `validate` doesn't mind. It only checks the fields you wrote.

What does a failed check look like? We renamed the column in the database to `price_ngn` and started the app. It stopped with:

```text
Schema validation: missing column [price_naira] in table [dishes]
```

## Step 3: the repository Spring Data builds for you
<!-- bite: e0b9b08c-23d7-47f3-b44c-b55facc1a082 -->

`menu/JpaDishRepository.java` is an empty interface:

```java
package com.mamaput.mamaput.menu;

import org.springframework.data.jpa.repository.JpaRepository;

public interface JpaDishRepository extends JpaRepository<DishEntity, Long> {
}
```

The two types in the brackets say "rows of `DishEntity`, whose id is a `Long`". When the app starts, Spring Data finds this interface and writes the class behind it. You get `findAll`, `findById`, `save`, `deleteById` and more, with no code.

You can add methods just by naming them. We added `List<DishEntity> findByAvailableTrue();` and Hibernate sent this:

```sql
select de1_0.id,de1_0.available,de1_0.name,de1_0.portions_left,de1_0.price_naira
from dishes de1_0 where de1_0.available=true
```

That is convenient, but notice that you never saw the SQL until you asked for it. In 015b that matters.

## Step 4: our adapter, the same interface
<!-- bite: 5df4b10d-2467-44c5-adec-6a3a791b91fb -->

The services know `MenuRepository`, not JPA. So `menu/JpaMenuRepository.java` sits between them. It is an **adapter**: it has our interface on one side and Spring Data's on the other.

```java
package com.mamaput.mamaput.menu;

import java.util.List;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Repository;

@Repository
@Profile("jpa")
public class JpaMenuRepository implements MenuRepository {

    private final JpaDishRepository dishes;

    public JpaMenuRepository(JpaDishRepository dishes) {
        this.dishes = dishes;
    }

    @Override
    public List<Dish> list() {
        return dishes.findAll(Sort.by("id")).stream()
                .map(DishEntity::toDish)
                .toList();
    }

    @Override
    public Optional<Dish> findById(long dishId) {
        return dishes.findById(dishId).map(DishEntity::toDish);
    }

    @Override
    public Dish create(String name, int priceNaira, int portionsLeft) {
        DishEntity entity = new DishEntity(name, priceNaira, true, portionsLeft);
        return dishes.save(entity).toDish();
    }

    @Override
    public boolean replace(Dish dish) {
        return dishes.findById(dish.id()).map(entity -> {
            entity.setName(dish.name());
            entity.setPriceNaira(dish.priceNaira());
            entity.setAvailable(dish.available());
            entity.setPortionsLeft(dish.portionsLeft());
            return dishes.save(entity).toDish();
        }).isPresent();
    }

    @Override
    public boolean remove(long dishId) {
        if (!dishes.existsById(dishId)) {
            return false;
        }
        try {
            dishes.deleteById(dishId);
            return true;
        } catch (DataIntegrityViolationException ex) {
            throw new DishHasOrdersException();
        }
    }
}
```

The column lists, the SQL strings and `toDish(ResultSet)` are gone. Three places need care.

**1. `replace` must call `save`.** Each call to `dishes` runs in its own small transaction. When `findById` returns, that transaction is over and the entity is detached. The setters then change an ordinary object, and only `save` sends it to the database. We took `save` out to see: the `PATCH` answered 200 with the new name, and the database still had the old one.

**2. `deleteById` says nothing when the dish isn't there.** We called it with id 9999: no error, no result. But our interface promises `false` when nothing was removed, so `remove` asks `existsById` first.

**3. The refusal comes from the flush.** `deleteById` only marks the dish for deletion. The `DELETE` is sent when its small transaction ends, which is still inside our `try`. Postgres refuses because of the foreign key, Spring turns that into `DataIntegrityViolationException`, and we turn it into `DishHasOrdersException`: the same 409 as before.

The price of convenience: `replace` sends three statements. `findById` selects, `save` selects again, then it updates. The JDBC version sends one.

## Seeing the shape of it
<!-- bite: 73d70f23-b3f6-41c5-85e0-65e957a44fff -->

The entity feeds the repository Spring Data builds, our adapter wraps it, and the service sees the interface it always saw.

![Spring Data JPA in Mama Put: DishEntity, written by hand against the Flyway tables, is turned by Spring Data into a repository bean at startup; JpaMenuRepository implements the same MenuRepository interface and maps entities back to Dish records, so services and routes never notice; Hibernate validates the mapping and never creates the tables.](../../../images/sb3-jpa-map.svg)

## Step 5: swap, then look at the startup
<!-- bite: 8cad2f33-75b4-4a02-ab38-63362b19a3e8 -->

Run with the new profile, and only that one:

```bash
export SPRING_PROFILES_ACTIVE=jpa
./mvnw spring-boot:run
```

Order a plate of jollof, then try to delete the dish:

```bash
curl -s -X POST http://localhost:8080/orders \
  -H "Content-Type: application/json" -d '{"dishId":1,"quantity":1}'
curl -s -X DELETE http://localhost:8080/menu/1 -H "X-Staff-Key: jollof123"
```

The delete answers 409 `dish-has-orders`. Create a dish, restart the app, and list the menu: your dish is still there, because it's the same table as before.

Now guess what happens with both profiles, `SPRING_PROFILES_ACTIVE=postgres,jpa`. Then try it:

```text
Parameter 0 of constructor in com.mamaput.mamaput.menu.MenuService required a single bean, but 2 were found:
	- jpaMenuRepository: ...
	- pgMenuRepository: ...
```

Spring won't guess which one you want. Use one database profile at a time.

## The Java in this lesson
<!-- bite: 3e590d40-5c55-4f1b-a887-064cc178bf64 -->

1. **`JpaRepository<DishEntity, Long>`**: The types in the brackets are filled in by you. The first says which entity, the second says the type of its id.
2. **`dishes.save(entity).toDish()`**: `save` returns the saved entity, with the id the database made. `toDish()` copies it into our record.
3. **`DishEntity::toDish`**: This is short for `entity -> entity.toDish()`.
4. **`Optional.map(...).isPresent()`**: The code inside `map` runs only if the dish was found. `isPresent()` then answers "did we find it?".
5. **`Sort.by("id")`**: Without it, Postgres may return the rows in any order. The name is the Java field, not the column.

## Your project so far
<!-- bite: 8001b5ea-c9ef-487e-83e8-35d229e6a348 -->

```text
mama-put/
├── pom.xml                                  ← + spring-boot-starter-data-jpa
├── src/main/resources/
│   └── application.properties               ← + ddl-auto=validate, open-in-view=false
└── src/main/java/com/mamaput/mamaput/
    ├── menu/
    │   ├── DishEntity.java                  ← NEW: the dishes table as a class
    │   ├── JpaDishRepository.java           ← NEW: empty; Spring Data builds the class
    │   ├── JpaMenuRepository.java           ← NEW: our MenuRepository, on JPA
    │   └── InMemoryMenuRepository.java      ← profile changed
    └── orders/
        ├── PgOrdersRepository.java          ← profile changed: also runs under jpa
        └── InMemoryOrdersRepository.java    ← profile changed
```

No service, controller or test changed. The tests still pass as they are.

## Common pitfalls
<!-- bite: 0076997e-27ce-44b8-b11d-65d66a3ccfd1 -->

1. **Letting Hibernate change the tables.** `ddl-auto=update` or `create` makes a second owner beside Flyway. We tried `create`: the dish with orders was deleted with a 204, because Hibernate's own tables didn't have our foreign key.
2. **Changing an entity and forgetting `save`.** Outside a transaction, the change is lost and nothing complains.
3. **Trusting `deleteById` to tell you.** It is silent when the row isn't there.
4. **Putting `@Entity` on the `Dish` record.** Records can't be entities. Keep two types and one `toDish()`.
5. **Returning entities from a controller.** Turn them into records inside the repository. In 015b an entity can hold a link that breaks when it's touched too late.
6. **Forgetting to change the orders profile.** With `PgOrdersRepository` still on `postgres` only, the `jpa` run has no orders repository and doesn't start.

## Check your understanding
<!-- bite: bdb3fd10-4e62-40ae-9638-f49823e40629 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bd43a54b" -->
   A client deletes a dish that has orders, through `JpaMenuRepository`. Which exception reaches the adapter's `catch`, and what does the client see?

   - [x] `DataIntegrityViolationException`, turned into `DishHasOrdersException`: the same 409 `dish-has-orders` as with JDBC
   - [ ] A raw `SQLException` with state `23503`, answered 500
   - [ ] Nothing; Hibernate deletes the orders first
   - [ ] None; `deleteById` returns `false`

   <details><summary>Answer</summary>

   Postgres refuses the `DELETE`, Spring turns the refusal into `DataIntegrityViolationException`, and the adapter turns that into our own exception. The client can't tell that JPA is there.

   </details>

2. <!-- q: open id="58b3387e" -->
   Why does this lesson run Hibernate in `validate` mode instead of letting it create the tables from the entities?

   <details><summary>Answer</summary>

   Flyway already made the tables, with rules (`CHECK`s, the foreign key) that the entities don't mention. With `validate`, a mismatch stops the app at startup. With `create` or `update`, Hibernate would be a second owner changing the tables behind Flyway's back.

   </details>

3. <!-- q: mcq id="39214d4a" -->
   `SPRING_PROFILES_ACTIVE=jpa`, and the in-memory menu class still carries only `@Profile("!postgres")`. What happens at startup?

   - [x] Spring finds two `MenuRepository` beans and refuses to start
   - [ ] Spring silently prefers the bean created last
   - [ ] The in-memory bean is skipped, because JPA beans always win
   - [ ] Nothing; profiles only affect `@Bean` methods

   <details><summary>Answer</summary>

   `postgres` is off, so `!postgres` is true and the in-memory class runs too. `!postgres & !jpa` keeps it out.

   </details>

4. <!-- q: gap id="5ae8f990" answers="IDENTITY" -->
   `@GeneratedValue(strategy = GenerationType.___)` tells Hibernate that the database makes the id, matching `GENERATED ALWAYS AS IDENTITY` in `V001`.

   <details><summary>Answer</summary>

   `IDENTITY`. Hibernate leaves the id out of the `INSERT` and reads back the one the database made, which is why `save(...).toDish()` already has it.

   </details>

5. <!-- q: open id="ebad87c7" -->
   A teammate says: "Hibernate notices changes to entities by itself, so we can delete the `save` call in `replace`." Are they right about this adapter?

   <details><summary>Answer</summary>

   No. Hibernate only notices changes to a *managed* entity, while its transaction is open. Here the transaction ended when `findById` returned, so the entity is detached and the setters change nothing in the database. The teammate would be right if `replace` itself carried `@Transactional`, because then one transaction would cover the whole method.

   </details>

## Practice
<!-- bite: 61f3199d-ffe9-4e5b-bbd6-cb602d587365 -->

1. Set `spring.jpa.show-sql=true` for one run and change a dish's price with `PATCH`. Write down every statement you see. One `SELECT` comes from the service, which reads the dish first; the rest come from `replace`.
2. Add `@Transactional` (from `org.springframework.transaction.annotation`) to `replace`, and count again. Which statement disappeared, and why?
3. Run once with `postgres`, once with `jpa` and once with no profile, and call `GET /menu` each time. Which two show the same dishes?

**Done when** you have both lists of statements, you can explain the difference, and deleting an ordered dish gives 409 under `jpa`.

## Before moving on
<!-- bite: e5bfd334-7ec2-4b21-96f0-8043de3bb059 -->

The menu runs on JPA, and nothing above the repository noticed. That was the easy half. Orders have the last plate, where two customers want the same row at the same moment. JPA's usual way of writing that code looks fine and sells the plate twice.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/015b-spring-data-jpa-2-orders-relations-and-raw-sql|Optional 015b: Spring Data JPA 2]]. **Back to the main track, any time:** [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 86dbf42e-cfe1-404c-aaad-4d396f1c32ff -->

- [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]]: when a team should switch, and when it should stay
- [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]: the JDBC repository this one replaces
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: counting the queries an ORM sends

## About this lesson
<!-- bite: bbf4b84b-5300-4079-839d-f6c0e135e787 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 (Hibernate 7.4), Java 21.0.13 and PostgreSQL 18.6. Every menu route was called under the `jpa` profile, with orders on JDBC, and the 409, the startup messages and the SQL quoted above are from those runs. Three things were broken on purpose and the checks noticed each one: no `save` in `create`, `ddl-auto=create`, and the old profile on the orders repository. Practice task 2 was run too.
- **Level:** Intermediate, optional. Part 1 of 2 on Spring Data JPA, in [[backend/frameworks/spring-boot/index|Spring Boot]]. It branches off [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]].
