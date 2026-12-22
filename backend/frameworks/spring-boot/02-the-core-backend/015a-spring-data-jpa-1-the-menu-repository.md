---
id: 2d870008-8544-428f-8966-400a08e8c293
---

# Optional 015a: Spring Data JPA 1: The Menu Repository

**Spring Data JPA is Spring's ORM layer: you write entity classes mapped to tables and declare repository interfaces, and Spring Data and Hibernate write the SQL.**

## Before you start
<!-- bite: e5a9b7f1-a9c8-439e-adf1-bdb5bb993e92 -->

You should have [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]] and the finished project from Data with PostgreSQL 3: Boot's pool in `application.properties`, `PgMenuRepository` and `PgOrdersRepository` working on Postgres behind their interfaces, tables created by Flyway migrations `V001` and `V002`. (Data with PostgreSQL 3 is lesson 014 in this subject; see lesson 015's numbering note. This lesson starts from that state, on a branch of it — the main track keeps its JDBC files untouched.)

After this lesson you will be able to:

1. Describe the existing `dishes` table in a hand-written JPA entity — a mapping of `V001`, not a new schema.
2. Let Spring Data build a repository bean from an interface, and implement the same `MenuRepository` on top of it.
3. Swap the menu repository with a profile name, with exactly one candidate per run.
4. Translate the dish-with-orders refusal back into our 409, from JPA's exception family.

## What Spring Data JPA is, in this lesson
<!-- bite: d6b4e27d-4af7-4feb-87f4-f6f612205fa4 -->

Lesson 015 put Spring Data JPA at the far end of the spectrum. What does that look like inside Mama Put? There are three moving parts you will touch: **entities** (classes you write, mapped to tables), **Spring Data repositories** (interfaces you declare, implementations Spring Data builds at startup), and **Hibernate** underneath (the JPA implementation that writes the SQL, owns the persistence context, and flushes changes at transaction boundaries). Our tables already exist, created by Flyway. So in this detour the entities are a *description* of `V001`, Hibernate runs with `ddl-auto=validate` — it checks the description against the real tables at startup and refuses to start if they disagree, and it never creates or alters a table — and Flyway stays the schema's owner. That check is this subject's version of the sibling subjects' "models checked against migrations": drift fails loudly at startup, in either direction.

## Where we stopped
<!-- bite: 1cb7fc3b-8f02-4701-be07-de2d69282a21 -->

The app runs on Spring JDBC: `PgMenuRepository` under `@Profile("postgres")`, `InMemoryMenuRepository` under `@Profile("!postgres")`, the same pair for orders. Adding the JPA starter does not disturb any of that — Boot wires JPA onto the *same* auto-configured `DataSource` and Hikari pool (lesson 015's twist 5), so there is one pool of 10 connections per process whichever repository answers. The menu swaps first; orders stay on JDBC until 015b, and a mixed kitchen — JPA menu, JDBC orders — is normal, because each repository is just an implementation of its interface to the layer above.

## Terms used in this lesson
<!-- bite: 49199397-29b6-47b3-abb3-0059f6394323 -->

1. **Entity**: This is a class mapped to one table. `DishEntity` below is `dishes`, field by field. Entities are ordinary mutable classes, not records — Hibernate needs a no-argument constructor and field access to build and change them.
2. **`JpaRepository`**: This is Spring Data's ready-made repository interface (`findAll`, `findById`, `save`, `deleteById`, and friends). You declare an interface extending it; Spring Data generates the implementation bean at startup. You never write that bean.
3. **Derived query**: This is a finder Spring Data builds from a method name: `findByAvailableTrue()` becomes a query for available dishes, no SQL written anywhere. Powerful, and (015b) a place where the generated SQL still needs counting.
4. **Flush**: This is Hibernate writing pending changes to the database. It happens at transaction commit by default — so a constraint refusal can surface at commit time, far from the line that caused it. Remember the word; the delete trap is made of it.
5. **`validate` mode**: This is `spring.jpa.hibernate.ddl-auto=validate`: Hibernate compares entity mappings to the live tables at startup and fails if they disagree. It is the smallest setting that keeps Flyway the only schema owner.

## Step 1: install, and make room in the profiles
<!-- bite: 8a6995b1-8438-4ac0-960e-5e82f1255dc2 -->

One starter in `pom.xml`, beside the JDBC starter from Data with PostgreSQL 1 (leave that starter in — the orders repository and the pool still use it, and removing it is a decision for a project that has fully migrated, not a detour):

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-data-jpa</artifactId>
</dependency>
```

The Boot parent manages the Hibernate and Spring Data versions, exactly as it manages everything else in this `pom.xml` — no version written, no version to drift. (That Boot *also* auto-configures the JPA machinery from this starter's mere presence, and the exact module behaviour on the pinned 3.5 line, are live-check items; see About.)

Two settings join `application.properties`, and both are detour policy written in the subject's settings idiom:

```properties
spring.jpa.hibernate.ddl-auto=validate
spring.jpa.open-in-view=false
```

The first keeps Flyway owner (above). The second is lesson 015's twist 2 made concrete: the persistence context's lifetime is the transaction's, so a lazy touch outside one fails loudly instead of holding a pooled connection open for a whole request. If you skip this line, everything in the next lessons still *works* — and the boundary lesson stops being true. That is how masking settings earn their keep: by hiding exactly the failure you needed to see.

Then the profile arithmetic. Today the in-memory classes carry `@Profile("!postgres")` — active whenever the `postgres` profile is absent. Under a `jpa` run that clause is satisfied too, so the in-memory menu and a new JPA menu would both be candidates and startup would refuse to guess. The fix is one expression on each in-memory class (menu shown; orders gets the identical line in 015b's branch, or now if you prefer symmetry):

```java
@Profile("!postgres & !jpa")
```

Exactly one data profile (`postgres`, `jpa`, `jooq` in 015c, or none for the lists) now selects exactly one candidate per interface. Profiles are expressions, not just names — Wiring Dependencies chose them as the switch mechanism, and this is the switch growing a second position.

## Step 2: the dish entity, checked against the migration
<!-- bite: 9f9a90d5-a51d-4d7e-8ca9-8d01aab9dbbb -->

`menu/DishEntity.java`, written by hand against `V001__create_dishes.sql` — read the migration beside it as you write:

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

Read it against `V001` with the sibling subjects' checklist in mind:

1. **Names.** Java fields are `camelCase` (`priceNaira`), `@Column(name = ...)` gives the column (`price_naira`), `@Table(name = "dishes")` gives the table. The database never changed; only the description did. Fields with no `@Column` (`name`, `available`) map to the identically-named column by convention.
2. **The identity.** `@GeneratedValue(strategy = IDENTITY)` tells Hibernate the database generates the id (`GENERATED ALWAYS AS IDENTITY` in `V001`) and it will not send one — the same contract the JDBC repository used by not naming `id` in its `INSERT`.
3. **A class, not a record.** Hibernate instantiates entities through the no-argument constructor and mutates fields through accessors as it loads and flushes. A record — immutable, constructor-only — cannot be a JPA entity. Our `Dish` record stays exactly as it is; the entity is a second type whose whole job is to be translatable, and `toDish()` is the translation, at the repository edge.
4. **The `CHECK`s stay behind.** `price_naira > 0`, the name length, `portions_left >= 0` — JPA annotations have no honest way to say those, and the table already enforces them. The database remains the guard of last resort; validation at the door and the `CHECK`s in `V001` do not move.
5. **`created_at` is simply not mapped.** No field, no column reference. Hibernate's `validate` checks the fields you *have* against the table; unmapped columns are the table's business. (When an entity does need a column it must never write — `orders.created_at` in 015b — the field appears with `insertable = false, updatable = false`.)

## Step 3: the repository Spring Data builds for you
<!-- bite: e0b9b08c-23d7-47f3-b44c-b55facc1a082 -->

`menu/JpaDishRepository.java` is an empty interface, and the emptiness is the lesson:

```java
package com.mamaput.mamaput.menu;

import org.springframework.data.jpa.repository.JpaRepository;

public interface JpaDishRepository extends JpaRepository<DishEntity, Long> {
}
```

At startup Spring Data reads that declaration, finds the `DishEntity` and its `Long` id, and registers a bean implementing it — `findAll(Sort)`, `findById`, `save`, `deleteById`, `count`, and the rest of `JpaRepository`'s surface, with Hibernate writing the SQL. Add a method name and the surface grows: `List<DishEntity> findByAvailableTrue()` is a derived query generated from the name, no SQL written or reviewed by you — which is both the convenience and the hazard lesson 015 promised. This lesson's adapter uses only the inherited surface, so every statement it sends is one you can predict from the method name.

Note what did *not* happen: no generated source file to gitignore (compare the sibling subjects' generated clients), no factory, no registration. The bean exists because the interface is in a scanned package and Spring Data's repository scan — Boot enables it — finds interfaces extending `JpaRepository`. Deleting the interface deletes the bean; the startup log's bean count is the only trace.

## Step 4: our adapter, the same interface
<!-- bite: 5df4b10d-2467-44c5-adec-6a3a791b91fb -->

`menu/JpaMenuRepository.java` implements the interface the services already use, and translates at the boundary in both directions:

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
        try {
            dishes.deleteById(dishId);
            return true;
        } catch (DataIntegrityViolationException ex) {
            throw new DishHasOrdersException();
        }
    }
}
```

Stand back and compare with part 2's JDBC version. Gone: the column lists, the binds, `toDish(ResultSet)`, the SQLSTATE walk. New: entity mapping (`DishEntity::toDish`), generator-provided persistence, and one trap worth its own paragraph.

**The delete trap.** `deleteById` does not delete anything when you call it; it schedules the deletion in the persistence context, and the `DELETE` runs at flush — which, for `JpaRepository`'s own methods, is the commit of the small transaction each repository call runs in. So the foreign-key refusal arrives *inside* this `try`, at the `deleteById` call, from Hibernate's flush, translated by Spring into the same `DataIntegrityViolationException` family the JDBC template threw in part 2. One `catch`, one conversion to the existing `DishHasOrdersException`, the same 409 the client has always gotten. The trap is not the exception — it is forgetting the flush exists: code that deletes and then reads in the same method, expecting the row gone, is reading a scheduled deletion, not a fact. In this adapter every method is one repository call, so the flush always lands inside the method that caused it. Keep it that way, and say so in review.

One honesty note on `replace`: because the entity is managed inside the repository call's transaction, calling the setters alone would flush the changes at commit even without `save`. The explicit `save` is kept anyway — it makes the write visible at the call site, and the day this adapter grows a second step (015b's guarded update), "dirty checking did it" is not an explanation you ever want to give.

## Seeing the shape of it
<!-- bite: 73d70f23-b3f6-41c5-85e0-65e957a44fff -->

The entity becomes a repository bean, the bean becomes our adapter, and the adapter is the same interface the services already use.

![Spring Data JPA in Mama Put: DishEntity, written by hand against the Flyway tables, is turned by Spring Data into a repository bean at startup; JpaMenuRepository implements the same MenuRepository interface and maps entities back to Dish records, so services and routes never notice; Hibernate validates the mapping and never creates the tables.](../../../images/sb3-jpa-map.svg)

## Step 5: swap, then look at the startup
<!-- bite: 8cad2f33-75b4-4a02-ab38-63362b19a3e8 -->

Run with the new profile — and only that profile:

```bash
export SPRING_PROFILES_ACTIVE=jpa
./mvnw spring-boot:run
```

Exactly one `MenuRepository` candidate exists (`JpaMenuRepository`); the JDBC one is not registered because `postgres` is not active, and the in-memory one is excluded by the amended expression. Walk the menu routes: list, get one, create with `portionsLeft`, `PATCH` a dish to unavailable, try to delete a dish that has an order row (seed one in psql, as part 2 did) and confirm the same 409 `dish-has-orders`, now arriving via flush-time translation. Restart and confirm your created dish survived — it is the same table Flyway owns.

Predict before you look, once: run it with *both* profiles (`SPRING_PROFILES_ACTIVE=postgres,jpa`) and read the startup refusal. Two candidates for one constructor parameter is the ambiguity failure Wiring Dependencies promised, and Boot refusing to guess is the correct outcome — the fix is never "whichever bean wins", it is one profile per run, which is why the expressions in Step 1 are worth their length.

## The Java in this lesson
<!-- bite: 3e590d40-5c55-4f1b-a887-064cc178bf64 -->

1. **Entities are classes with a no-argument constructor**: Hibernate builds them reflectively and drives them through getters and setters (or field access). Records, being immutable constructor-only values, cannot participate — the API's `Dish` record and the `DishEntity` are deliberately two types with one translation between them.
2. **`JpaRepository<DishEntity, Long>`**: The two type arguments say "rows of this entity, identified by this type". Everything Spring Data generates — finders, save, delete-by-id — is parameterised by that declaration alone.
3. **`dishes.save(entity).toDish()`**: `save` persists (new entity) or merges (detached one) and returns the managed instance, id populated — `IDENTITY` generation inserts at persist time, so the id is known before flush. The `toDish()` call is the boundary crossing: fields copied to the record here, and nowhere else.
4. **`@Profile("!postgres & !jpa")`**: Profiles compose as boolean expressions. One candidate per run is a property of the *expression*, not of any single annotation — which is why adding `jpa` meant editing the in-memory classes and not the services.
5. **`Sort.by("id")`**: `findAll` unsorted would leave the row order to Postgres's mood; the explicit sort keeps the JDBC repository's `ORDER BY id` promise, and `id` is the tie-breaker instinct from Listing 1 applied at entity scale.

## Your project so far
<!-- bite: 8001b5ea-c9ef-487e-83e8-35d229e6a348 -->

```text
mama-put/
├── pom.xml                                  ← + spring-boot-starter-data-jpa (managed versions)
├── src/main/resources/
│   └── application.properties               ← + ddl-auto=validate, open-in-view=false (detour only)
└── src/main/java/com/mamaput/mamaput/
    └── menu/
        ├── DishEntity.java                  ← NEW: @Entity against V001, toDish() at the edge
        ├── JpaDishRepository.java           ← NEW: empty interface; Spring Data builds the bean
        ├── JpaMenuRepository.java           ← NEW: @Profile("jpa"), our MenuRepository on JPA
        ├── InMemoryMenuRepository.java      ← @Profile("!postgres & !jpa"): detour branch only
        └── (PgMenuRepository, Dish, services, controllers unchanged)
```

Only the detour branch's changes are shown. On the main track, none of these files exist and nothing above the repositories knows a detour happened — which is the claim 015b now tests against the hard job.

## Common pitfalls
<!-- bite: 0076997e-27ce-44b8-b11d-65d66a3ccfd1 -->

1. **Running two data profiles at once.** `postgres,jpa` gives two candidates and a refused startup. One profile per run; the expression on the in-memory classes is what keeps "none" meaning the lists.
2. **Letting `ddl-auto` create or update.** `update` and `create-drop` make Hibernate a second schema owner fighting Flyway — silently in development, catastrophically when both "fix" the tables differently. This detour runs `validate` or it does not run.
3. **Making the record the entity.** `@Entity` on `Dish` fails at startup (no no-argument constructor, final components). Two types, one translation — that is the shape, not ceremony.
4. **Leaking entities past the adapter.** A controller returning `DishEntity` serialises through getters — including any lazy collections 015b adds — outside any transaction. With open-session-in-view off that is an exception; with it on, a connection held hostage. Map to records inside, always.
5. **Expecting the delete to have happened.** Flush is at commit: read-your-delete within one repository call reads the schedule, not the fact. One repository call per adapter method keeps the trap shut.
6. **`equals`/`hashCode` by all fields on a mutable entity.** Two managed copies compare by identity in the context anyway; hand-rolled equality over mutable fields breaks in hash collections as fields change. This detour compares ids, in the adapter, explicitly.

## Check your understanding
<!-- bite: bdb3fd10-4e62-40ae-9638-f49823e40629 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bd43a54b" -->
   A client deletes a dish that has orders, through `JpaMenuRepository`. Which exception reaches the adapter's `catch`, and what does the client see?

   - [x] `DataIntegrityViolationException` from the flush inside `deleteById`, converted to `DishHasOrdersException` — the same 409 `dish-has-orders` as the JDBC repository gave
   - [ ] A raw `SQLException` with state `23503`, answered 500
   - [ ] Nothing; Hibernate deletes the orders first
   - [ ] `P2003`, Prisma's code

   <details><summary>Answer</summary>

   Spring translates the flush-time constraint failure into its own `DataIntegrityViolationException` family — the same family part 2 caught from JDBC — and the adapter converts it to the existing conflict exception. Same client answer, different accent.

   </details>

2. <!-- q: open id="58b3387e" -->
   Why does this lesson run Hibernate in `validate` mode instead of letting it create the tables from the entities?

   <details><summary>Answer</summary>

   The tables already exist under Flyway's history, with `CHECK`s and defaults the entities do not restate. `validate` turns drift between the two descriptions into a startup refusal; `create`/`update` would make Hibernate a second owner rewriting the schema underneath Flyway's.

   </details>

3. <!-- q: mcq id="39214d4a" -->
   `SPRING_PROFILES_ACTIVE=jpa`, and the in-memory class still carried only `@Profile("!postgres")`. What happens at startup?

   - [x] Two `MenuRepository` candidates (`JpaMenuRepository` and the in-memory one) — startup fails ambiguous until the expression excludes the in-memory class under `jpa` too
   - [ ] Spring silently prefers the bean created last
   - [ ] The in-memory bean is skipped because JPA beans always win
   - [ ] Nothing; profiles only affect `@Bean` methods

   <details><summary>Answer</summary>

   `!postgres` is satisfied in a `jpa` run, so both classes register. The amended expression `!postgres & !jpa` is what keeps exactly-one-candidate true with two data profiles available.

   </details>

4. <!-- q: gap id="5ae8f990" answers="IDENTITY" -->
   `@GeneratedValue(strategy = GenerationType.___)` tells Hibernate the database generates the id — the same contract as `V001`'s `GENERATED ALWAYS AS IDENTITY`.

   <details><summary>Answer</summary>

   `IDENTITY`. Hibernate inserts without naming the id and reads the generated value back, which is why `save(...).toDish()` can carry the new id immediately.

   </details>

5. <!-- q: open id="ebad87c7" -->
   `replace` calls every setter on the managed entity and then `save`. A reviewer notes dirty checking would flush the setters at commit even without `save`, and proposes deleting the call. Argue both sides in two sentences.

   <details><summary>Answer</summary>

   The reviewer is right mechanically: a managed entity's changes flush at commit with no explicit save. Keeping `save` anyway makes the write visible at the call site and keeps the adapter's "one repository call per method" discipline readable — the day a second step joins the method, invisible dirty checking is the explanation nobody wants to give.

   </details>

## Practice
<!-- bite: 61f3199d-ffe9-4e5b-bbd6-cb602d587365 -->

1. Add the derived finder `List<DishEntity> findByAvailableTrue()` to `JpaDishRepository`. Call it from a scratch test (or a temporary endpoint you delete afterwards) with `spring.jpa.show-sql=true` on for this run only, and write down the `SELECT` Hibernate generated. Compare it, word for word, with the JDBC `list()` query from Data with PostgreSQL 2 — including which columns each one asks for.
2. Run both profiles (`postgres` and `jpa`) and the no-profile run, walking `GET /menu` each time. Confirm the same three seeded dishes answer in the two database runs (same table) and the lists answer in the third.

**Done when** the derived finder's SQL is written down beside the JDBC version's, the 409 on deleting an ordered dish reproduces under `jpa`, and the both-profiles run fails startup with the ambiguity you predicted — with the fix (one profile per run) stated in your notes.

## Before moving on
<!-- bite: e5bfd334-7ec2-4b21-96f0-8043de3bb059 -->

The menu runs on JPA; orders still run on the JDBC transaction from Data with PostgreSQL 3. The hard question lesson 015 promised is next: the last plate inside JPA — where dirty checking, flush timing and lazy loading stop being vocabulary and start being the lesson.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/015b-spring-data-jpa-2-orders-relations-and-raw-sql|Optional 015b: Spring Data JPA 2]]. **Next (main track, anytime):** [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 86dbf42e-cfe1-404c-aaad-4d396f1c32ff -->

- [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]]: the spectrum and the switch/stay signals
- [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]: the JDBC repository this one replaces, line for line
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: counting the queries a fetch join saves you from

## About this lesson
<!-- bite: bbf4b84b-5300-4079-839d-f6c0e135e787 -->

- **Not run yet:** written without running against a real Spring Boot application (no Maven and no Spring jars locally, and no network installs were made). Every class printed here was compiled while writing against hand-written stubs for the Spring Data JPA API with the local Java 21 — stubs prove syntax, types and the adapter's logic, NOT Hibernate's behaviour. Startup validation against `V001`, repository bean generation, flush-time exception translation, profile activation from the environment, and the logged SQL are on this batch's live-check list in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`, entry 151: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and that row.

**Level:** Intermediate, optional. Optional lesson 015a in [[backend/frameworks/spring-boot/index|Spring Boot]], part 1 of 2 on Spring Data JPA, taken after lesson 015 (and Data with PostgreSQL 3). Written against the Boot 3.5.x line's managed Spring Data JPA and Hibernate versions, on the same auto-configured `DataSource` and pool from Data with PostgreSQL 2, PostgreSQL 17. The orders repository, the last plate inside JPA, counted relation loads, and migration ownership are in 015b.
