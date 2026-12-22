---
id: edbe9a5b-71cb-4f53-9dda-d40b0332323c
---

# Routing

**Routing is how your app decides which method should answer a request, by looking at its method (like GET or POST) and its path (like `/menu/2`).**

## Before you start
<!-- bite: c735c497-a519-41d4-b6a6-5f1052fd6007 -->

You should have the running controller from [[backend/frameworks/spring-boot/02-the-core-backend/003-web-frameworks|Web Frameworks]], with the explicit `servlet` choice in `application.properties`.

After this lesson you will be able to:

1. Write routes for all the common methods: GET, POST, PATCH and DELETE.
2. Read an ID from the path, filters from the query string, and data from the body — in Spring's way, where conversion to your declared types happens for you.
3. Choose the right status code for each answer, including the ones Spring's conversion refuses for you.
4. Group a resource's routes on one controller with a class-level `@RequestMapping`.

## What routing is
<!-- bite: b519ac5a-831d-466e-9865-1069652ad65a -->

Our first controller answered two fixed addresses. But a real menu needs one dish by its ID, new dishes, changes and removals. So how does Spring MVC (model-view-controller) decide which method answers which request, and where does each piece of the request land? You meet routing every time you use a website: `/menu` shows the whole menu, `/menu/2` shows one dish, and the same address can mean "show it" or "delete it" depending on the method.

In this lesson the menu gets all five jobs a resource needs, reads data from the three places a request carries it (path, query string and body), answers with the right status, and groups them on one controller class. One honest difference from the Flask subject to watch for: Spring converts what it can from your method signature. A `@PathVariable long dishId` receives a parsed number — or a 400 if the text isn't one. A `@RequestParam Boolean available` receives `true`, the boolean. The query string's `?available=maybe`, silently misread as false in Flask, is a conversion error here. What Spring still does not check is the *sense* of a body — that remains yours, and [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1]] does it properly.

## Where we stopped
<!-- bite: e3684756-d770-465e-9b65-20e96068a75f -->

Remember our menu from Spring Boot & Scheduling? It was two records written straight into a method, and the only thing a client could do was ask for all of it. Mama's kitchen needs more than that:

1. See the whole menu, or only what's available today.
2. See one dish.
3. Add a new dish (she's started selling ofada rice).
4. Change a dish (the price of beans went up again).
5. Remove a dish.

Five jobs. Each one is a route, and in Spring each piece of the request — the ID, the filter, the body — arrives as a method argument whose type you declared.

## Terms used in routing
<!-- bite: 64e59de2-1341-4f89-9a2d-1fb2de5e88cc -->

1. **Method**: This is also called the **HTTP verb**. HTTP stands for **hypertext transfer protocol**, the request format everything here speaks. The method is the word at the front of a request that says what kind of action the client wants. GET means "give me", POST means "create this", PATCH means "change part of this", PUT means "replace this", and DELETE means "remove this".
2. **Path**: This is the part of the address after the domain, like `/menu/2`.
3. **Path variable**: This is also called a **path parameter**. It is a named slot in a mapping, written in braces like `/menu/{dishId}`. When a request for `/menu/2` arrives, Spring calls the method with `dishId` as its argument — a `long` 2, because the parameter's declared type is `long` and Spring converts the text to it.
4. **Query parameter**: This is the part after a `?` in an address, like `?available=true`. It carries optional extras such as filters and page numbers. In Spring you declare it with `@RequestParam` and a type, and Spring converts: a `Boolean` parameter receives the boolean `true` from the text `"true"`, and text that converts to no boolean is a 400.
5. **Body**: This is the data a client sends inside the request, usually as JSON (JavaScript object notation), when it creates or changes something. In Spring you declare a `@RequestBody` parameter of a record type, and Jackson binds the JSON fields to its components before your method runs.
6. **Resource**: This is one kind of thing your API (application programming interface) is about. The menu is a resource. Each dish is one item of it, with its own path.
7. **Conversion**: This is also called **type conversion** here. It is Spring turning request text into the Java type your signature declared — `"2"` into the `long` 2, `"true"` into `Boolean.TRUE` — and refusing, with a 400, when the text is not that type.

## The menu as a resource
<!-- bite: 07cc8eb1-109f-4cb9-9c75-ed00a6f159e1 -->

The usual way to design these routes is around the resource, not the action. One path for the whole collection, one path for a single item, and the method says what to do:

| Method | Path | What it does | Status on success |
|---|---|---|---|
| GET | `/menu` | list dishes | 200 OK |
| GET | `/menu/{dishId}` | get one dish | 200 OK |
| GET | `/menu/specials` | today's specials | 200 OK |
| POST | `/menu` | add a dish | 201 Created |
| PATCH | `/menu/{dishId}` | change some fields of a dish | 200 OK |
| DELETE | `/menu/{dishId}` | remove a dish | 204 No Content |

## Seeing the menu as a resource
<!-- bite: b3f6fc21-fc7f-45b9-aa59-b4fc7e2d8fb4 -->

The same routes as a picture: two paths, and the method decides what happens to each.

![The menu as a resource: /menu/{dishId} is one dish, where GET returns it (200), PATCH changes some fields (200) and DELETE removes it (204); /menu is the collection, where GET lists dishes (200) and POST adds one (201 Created with a Location header).](../../../images/sb1-menu-resource.svg)

Notice there's no `/addDish` or `/deleteDish`. The method already says "add" or "delete", so the path only needs to say *what*. This is the style called REST (representational state transfer, the resource-and-method design rules), and [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] explains it properly. Here we just use it.

## A place to keep the dishes
<!-- bite: 777b130e-368c-4b09-bf74-e25432cf092a -->

We don't have a database yet; that comes in [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]]. For now, a list in the controller will do. It resets every time the app restarts, which is fine while we're learning.

Replace `MenuController.java` with this start (the two read-only methods from Spring Boot & Scheduling are rewritten as part of the resource; the input records sit inside the controller for now, and Structuring a Spring Boot App files them properly):

```java
package com.mamaput.mamaput;

import java.util.ArrayList;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/menu")
public class MenuController {

    public record NewDish(String name, int priceNaira) {
    }

    public record DishChanges(String name, Integer priceNaira, Boolean available) {
    }

    private final List<Dish> dishes = new ArrayList<>(List.of(
            new Dish(1, "Jollof rice", 1500, true),
            new Dish(2, "Beans and plantain", 1200, true),
            new Dish(3, "Pounded yam and egusi", 2500, false)));
    private long nextId = 4;

    private Dish findDish(long dishId) {
        return dishes.stream()
                .filter(dish -> dish.id() == dishId)
                .findFirst()
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND, "Dish not found"));
    }
}
```

`throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Dish not found")` stops the method on the spot and Boot answers 404 (its default error JSON, for now — Middleware gives it your shape). This is a different 404 from the set-up lesson's: there, *no route* matched. Here the route matched fine, but the dish doesn't exist. Both mean "not found", and the client doesn't need to know which.

One thread-per-request fact this in-memory list forces on you: several requests run at once on different threads, and an `ArrayList` is not safe for concurrent use. Every handler method below that touches the list is `synchronized` — one at a time through the controller's own lock. Crude, correct, and temporary: Structuring moves the list behind a synchronized repository, and the database removes the question entirely.

## Reading the query string: listing dishes
<!-- bite: 3fa07fdb-5b49-4b69-88fd-0b20ad6d2577 -->

```java
    @GetMapping
    public synchronized List<Dish> listMenu(@RequestParam(required = false) Boolean available) {
        if (available == null) {
            return List.copyOf(dishes);
        }
        return dishes.stream()
                .filter(dish -> dish.available() == available)
                .toList();
    }
```

```bash
curl http://localhost:8080/menu
curl "http://localhost:8080/menu?available=true"
```

Two things to notice, both Spring-honest. First, the conversion is yours to declare and Spring's to perform: `available` arrives as a `Boolean`, so `?available=true` is the boolean `true` in your method, and `available == null` means the key was absent — `required = false` is what makes the same route answer both requests. Ask for `?available=maybe` and there is no boolean to convert to, so Spring answers **400** before your method runs — where Flask's subject silently treated it as false. That refusal is asserted in this subject's diagram script and is a live check to re-confirm on the pinned Boot line, but it is the designed behaviour of typed parameters: bad shapes are refused at the door, good shapes arrive typed.

Second, the `DishChanges` record in the controller above uses boxed types — `Integer`, `Boolean` — because for PATCH, "not sent" must be distinguishable from a sent value, and only a reference type can be `null`. The primitive `int priceNaira` in `NewDish` makes the opposite choice on purpose: a missing price binds as `0`, a hole Input Validation 1 names and closes. Types are policy here; choose them like it.

## Reading a path variable: one dish
<!-- bite: 91b46db3-7c75-4299-bc4d-947dcd8ca8f3 -->

```java
    @GetMapping("/{dishId}")
    public synchronized Dish getDish(@PathVariable long dishId) {
        return findDish(dishId);
    }
```

```bash
curl http://localhost:8080/menu/2
curl -i http://localhost:8080/menu/99
curl -i http://localhost:8080/menu/specials
```

`{dishId}` is a slot with a declared type: for `/menu/2`, Spring passes `dishId` as the `long` 2, because the parameter says `long` and the text converts. For `/menu/99` nothing matches in our list, so `findDish` throws and Boot answers the 404. For `/menu/specials` — hold that thought until "The order of routes matters" below, where the word meets its literal route.

## Reading the body: adding a dish
<!-- bite: 43eb91d4-65eb-4e6d-bfa6-21eb5b5c3aca -->

```java
    @PostMapping
    public synchronized ResponseEntity<Dish> addDish(@RequestBody NewDish input) {
        Dish dish = new Dish(nextId++, input.name(), input.priceNaira(), true);
        dishes.add(dish);
        return ResponseEntity.status(201)
                .header("Location", "/menu/" + dish.id())
                .body(dish);
    }
```

```bash
curl -i -X POST http://localhost:8080/menu \
  -H "Content-Type: application/json" \
  -d '{"name":"Ofada rice","priceNaira":2000}'
```

`-X POST` sets the method, `-H` says "this body is JSON", and `-d` is the body itself. The answer is `201 Created`, not 200, because something new now exists — the status is in the `ResponseEntity` you return, where it belongs. The `Location` header tells the client where to find it. Good APIs do both, and clients rely on them.

Two Spring facts about that body, stated honestly. Jackson binds the JSON into the `NewDish` record before your method's first line — but if the body is malformed JSON, or missing entirely, binding fails and Boot answers **400** before the method runs. And what binding does *not* check is the sense of the values: send no `name` at all and `input.name()` is `null`, stored happily in a dish with a null name. Checking every value properly is [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1]]. Keep the hole in mind; we'll close it.

## Changing and removing a dish
<!-- bite: c426cd1e-203f-4dd8-9ca5-9423f0281202 -->

```java
    @PatchMapping("/{dishId}")
    public synchronized Dish changeDish(@PathVariable long dishId,
                                        @RequestBody DishChanges changes) {
        for (int i = 0; i < dishes.size(); i++) {
            Dish current = dishes.get(i);
            if (current.id() == dishId) {
                Dish updated = new Dish(
                        current.id(),
                        changes.name() != null ? changes.name() : current.name(),
                        changes.priceNaira() != null ? changes.priceNaira() : current.priceNaira(),
                        changes.available() != null ? changes.available() : current.available());
                dishes.set(i, updated);
                return updated;
            }
        }
        throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Dish not found");
    }

    @DeleteMapping("/{dishId}")
    public synchronized ResponseEntity<Void> removeDish(@PathVariable long dishId) {
        dishes.remove(findDish(dishId));
        return ResponseEntity.noContent().build();
    }
```

PATCH only changes the fields the client sent: each `!= null` check is the whole trick, so sending `{"priceNaira":1400}` leaves the name alone — which is why `DishChanges` wraps its numbers and booleans, as the listing section above said. Records are immutable, so "changing" a dish means building a successor record and replacing it in the list with `dishes.set(i, updated)`. PUT would replace the whole dish, so the client would have to send every field. DELETE answers `204 No Content`: it worked, and there's nothing more to say — `ResponseEntity.noContent()` carries no body at all.

```bash
curl -X PATCH http://localhost:8080/menu/2 \
  -H "Content-Type: application/json" -d '{"priceNaira":1400}'
curl -i -X DELETE http://localhost:8080/menu/3
```

## Path variables or query parameters?
<!-- bite: 2593bffb-1694-4cd0-9ac6-8691d1c074b7 -->

You've now used both, so here's the rule for choosing.

1. **A path variable says *which thing*.** `/menu/2` is dish 2. Take the `2` away and you're asking for something else. If it identifies the resource, it goes in the path.
2. **A query parameter says *how you want it*.** `/menu?available=true` is still the menu, just filtered. Take the query away and you still get the menu. Filters, searches, sorting, page numbers and "which fields to include" all go in the query.

So `GET /orders?customer=ada&status=pending` is the orders list, filtered. And `GET /customers/ada/orders` is "Ada's orders" as its own resource. Both are fine REST. Pick one and use it everywhere.

Query parameters get a whole lesson later, [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]], because once the menu has 500 dishes, "give me everything" stops working.

One more thing you may have noticed: success answers are a bare list, a dish, or a 204, and failures are Boot's default error JSON. A client has to guess what it'll get. In [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1]] every response, good or bad, gets one predictable shape.

## The order of routes matters
<!-- bite: 07075dc3-a25b-4bb1-8d8c-62a18c7da929 -->

Mama wants a "today's specials" page. You add it below the one-dish route, in the same controller:

```java
    @GetMapping("/specials")
    public synchronized List<Dish> specials() {
        return dishes.stream()
                .filter(dish -> dish.priceNaira() < 1500)
                .toList();
    }
```

Before you try it, predict: what does `GET /menu/specials` return?

It returns the specials, even down here — and this is where Spring differs from both Express and Flask. Express walks its routes in the order you wrote them, first match wins. Spring MVC **ranks** its mappings by specificity, and a literal path segment outranks a variable one: `/menu/specials` is more specific than `/menu/{dishId}`, so the literal handler answers whatever the code order. This subject's diagram script asserts exactly that ranking, in both orders; the live run re-confirms it against the pinned Boot line.

Now the Spring edge of the same rule, the one Flask's subject met from the other side. Suppose there were *no* specials route. Flask's string slot would swallow `"specials"` and the dish lookup would answer 404. Here the slot is typed `long`, `"specials"` does not convert to a `long`, and Spring answers **400** — a type mismatch refused at the mapping layer, before any lookup runs. Two lessons in one: typed path variables turn nonsense segments into door refusals, and a literal route is the only thing that makes `/menu/specials` mean specials. `GET /menu/2` still reaches the one-dish method, with `dishId` as the `long` 2; `GET /menu/99` converts fine and the lookup answers 404.

## Seeing the route order
<!-- bite: 8cabe340-b087-4204-b18a-56faebc4181a -->

Here are both cases side by side. On the left, the literal route wins over the typed variable in either code order. On the right, the trap with no literal route: the word cannot convert, and the answer is a 400, not a lookup.

![Route order in Spring MVC: a literal path segment beats a typed path variable in either registration order, so a specials route answers even written below the dishId route; with no specials route, the word specials cannot convert to a long dishId and Spring answers 400; a numeric id converts and the dish lookup answers 404 if the dish is absent.](../../../images/sb1-route-order.svg)

The habit is still: put fixed paths **before** paths with variables. Spring's ranking rescues you more often than Express's first-match walk would, but fixed-first costs nothing, reads clearly, and keeps working when an ID shape changes (a string slug, a long random identifier) and the ranking stops protecting you. This "most specific mapping wins" rule comes back again and again. Keep it close.

## Grouping routes on a controller
<!-- bite: 31eb0ac9-80f8-4547-8b20-1135f7db5e41 -->

Look at our file. Every menu route starts with `/menu`, because the class says so once:

```java
@RestController
@RequestMapping("/menu")
public class MenuController {
```

`@RequestMapping` on the class is the prefix; `@GetMapping` with no path on `listMenu` means `/menu` itself, and `"/{dishId}"` means `/menu/{dishId}`. That class-level grouping is Spring's answer to Flask's Blueprint: one controller class per resource, its methods at module level in spirit — plain public methods on a bean — and no registration call to forget, because Boot's scan finds the class. When a second resource arrives (the Practice's orders), it gets a second controller class, not a second file of routes in this one. [[backend/frameworks/spring-boot/02-the-core-backend/006-structuring-a-spring-boot-app|Structuring a Spring Boot App]] takes the grouping further, into one package per feature.

## The Java in this lesson
<!-- bite: 9cd3bee2-2fdf-4a7b-8257-75475c568ff0 -->

1. **`public record NewDish(String name, int priceNaira)` nested in the controller**: A record declared inside a class is a static nested type, written `MenuController.NewDish`. It is a private shape with a public name — temporary housing until structuring gives it a file.
2. **`Integer` and `Boolean` beside `int` and `boolean`**: The boxed types can be `null`; the primitives cannot. PATCH needs "absent" as a value, so its record wraps — and the ternary chain `changes.name() != null ? changes.name() : current.name()` is the merge, field by field.
3. **`dishes.stream().filter(...).toList()`**: A stream pipeline: walk the list, keep what passes, collect to an unmodifiable list. No loop variable to keep in sync, and the result cannot be mutated by the caller back into your store.
4. **`synchronized` on the handler methods**: All of them share the controller object's monitor, so one request at a time touches `dishes`. Records handed out are immutable, so a returned `Dish` can never be edited under a reader — the list is the only shared mutable thing, and the lock guards it.
5. **`ResponseEntity.status(201).header("Location", "/menu/" + dish.id()).body(dish)`**: A fluent builder sentence: status, header, body, in the order you think them. `ResponseEntity.noContent().build()` is the same builder ending at the status alone.
6. **`orElseThrow(() -> new ResponseStatusException(...))`**: The stream found nothing, so the supplier builds the exception that ends the method. Throwing *is* the control flow — nothing after it in the method runs.

## Common pitfalls
<!-- bite: fb9ce6c4-0299-45a1-a3ab-6a2318bb9406 -->

1. **Verbs in paths.** `/getDish/2` instead of `GET /menu/2`. The method is already the verb.
2. **Always answering 200.** Created things are 201, empty answers are 204, missing things are 404. Clients make decisions from the status — and in Spring the status lives in the `ResponseEntity` you return, not in a prayer at the end of the method.
3. **Untyped path variables by habit.** A bare `String dishId` accepts `"specials"`, `"abc"` and `"-5"` alike and pushes nonsense into your lookup. Declaring `long` converts the nonsense into a 400 at the mapping layer, where it belongs.
4. **Assuming code order decides (the Express habit).** Spring ranks literal above variable in either order. The trap that remains is having no literal route at all: the word hits the typed variable and answers 400, which looks like a bug until you read it as the door refusing.
5. **Shared mutable state without the lock.** Thread-per-request means concurrent calls into one controller bean. An unguarded `ArrayList` field corrupts quietly under load; `synchronized` here, a database later, is the whole interim answer.
6. **PATCH that overwrites with nulls.** Copying every field, sent or not, erases the fields the client didn't mention. The boxed `null` check is the whole fix — and note it means a client *cannot* deliberately set a field to null by PATCH; that is a PUT conversation.

## Check your understanding
<!-- bite: a85b2438-3fa1-4af8-9f03-9f9769a521f9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="36668492" -->
   A client wants all the dishes that are available today. Which request fits a REST design?

   - [x] `GET /menu?available=true`
   - [ ] `GET /menu/available`
   - [ ] `POST /menu/filter` with `{ "available": true }`
   - [ ] `GET /getAvailableDishes`

   <details><summary>Answer</summary>

   It's still the menu, just filtered, so the filter goes in the query string — and here Spring converts the text to the declared `Boolean` for you, unlike Flask, where the view compared text by hand.

   </details>

2. <!-- q: mcq id="8e8604e9" -->
   Where does each piece of this request land in the method? `GET /menu/5?available=true`, against `getDish(@PathVariable long dishId)` with an additional `@RequestParam Boolean available` parameter.

   - [x] `dishId` is the `long` 5 converted from the path, and `available` is the boolean `true` converted from the query
   - [ ] `dishId` is the text `"5"` from the query, `available` is `Boolean.TRUE` from the path
   - [ ] Both stay as text; Spring never converts declared types
   - [ ] The path part stays in the address and only the query reaches the method

   <details><summary>Answer</summary>

   Declared types are conversion instructions. The path variable's text becomes a `long`, the query parameter's text becomes a `Boolean`, and text that converts to neither is refused with a 400 before the method runs — the behaviour the listing and route-order sections assert for the live run to re-confirm.

   </details>

3. <!-- q: exact id="6a6d3931" answer="201" -->
   A `POST /orders` succeeds and a new order now exists. What status code should the API answer with?

   <details><summary>Answer</summary>

   201 Created, with a `Location` header saying where the new order lives. In Spring that status is explicit: `ResponseEntity.status(201).header("Location", ...).body(order)`. 200 only means "it went fine".

   </details>

4. <!-- q: exact id="d5c4ff07" answer="204" -->
   A `DELETE /menu/3` succeeds and there's nothing more to say. What status code fits?

   <details><summary>Answer</summary>

   204 No Content: it worked, and the response has no body. The method returns `ResponseEntity.noContent().build()`.

   </details>

5. <!-- q: open id="bc8b7597" -->
   An app declares `GET /menu/{dishId}` with a `long` variable above `GET /menu/specials`. A request for `GET /menu/specials` arrives. What runs, and what would change if the specials route did not exist?

   <details><summary>Answer</summary>

   The specials method runs: Spring MVC ranks a literal segment above a variable one, so code order does not decide — the asserted rule in this subject's diagram script. Without the literal route, `"specials"` reaches the typed variable, fails conversion to `long`, and Spring answers 400 at the mapping layer — where Flask's string slot answered a lookup 404. Fixed paths first, either way; the ranking is a rescue, not a design.

   </details>

6. <!-- q: mcq id="c5f21c61" -->
   A request to `GET /menu?available=maybe` arrives, against `@RequestParam(required = false) Boolean available`. What should the client observe?

   - [x] A 400: the text converts to no boolean, so the method never runs
   - [ ] The unavailable dishes, treating anything not `"true"` as false
   - [ ] All dishes, because an unconvertible value is ignored like an absent one
   - [ ] A 404, because no route matches the value

   <details><summary>Answer</summary>

   Absent and unconvertible are different states: absent gives `null` (that is what `required = false` buys), unconvertible text against a declared `Boolean` is a conversion failure answered 400. This is the typed-parameter door working as designed; the live run re-confirms it on the pinned Boot line.

   </details>

7. <!-- q: gap id="58016d70" answers="RequestParam" -->
   `@___(required = false) Boolean available` declares an optional query parameter Spring converts for the method.

   <details><summary>Answer</summary>

   `@RequestParam`. The type after it — here `Boolean` — is the conversion instruction, and `required = false` is what lets the same route answer with the parameter absent, as `null`.

   </details>

8. <!-- q: mcq id="9b0d1e3e" -->
   `DishChanges` declares `Integer priceNaira`, not `int priceNaira`. Why?

   - [x] So "the client did not send a price" is `null`, distinguishable from a sent `0`, which PATCH needs to leave the field alone
   - [ ] Because Jackson cannot bind JSON numbers into primitive record components
   - [ ] Because `int` cannot be a record component
   - [ ] To make the JSON field name nullable in the response

   <details><summary>Answer</summary>

   A primitive cannot be absent: a missing JSON field binds as `0`, indistinguishable from a sent `0`. Boxed types carry `null` for absent, and the merge logic checks for exactly that. The cost, named in the lesson: PATCH then cannot deliberately null a field out.

   </details>

9. <!-- q: open id="ba42e018" -->
   A `POST /menu` sends `{}` — valid JSON, no fields. What is stored, and which later lesson owns the refusal?

   <details><summary>Answer</summary>

   A dish with a `null` name and a `0` price: Jackson binds what is there, missing reference fields arrive as `null` and the missing primitive as `0`, and binding checks shape, not sense. Input Validation 1 owns refusing it; here the hole is named, not hidden.

   </details>

10. <!-- q: mcq id="834f92f6" -->
    Why is every handler that touches the in-memory list `synchronized` in this lesson?

    - [x] Thread-per-request serving calls the one controller bean concurrently, and an unguarded `ArrayList` corrupts under concurrent writes
    - [ ] Because records are mutable and need locking to read
    - [ ] Because Spring requires handler methods to be synchronized to register them
    - [ ] To make the methods run faster under load

    <details><summary>Answer</summary>

    One bean, many request threads. Synchronizing on the controller serialises list access — crude, correct, and explicitly temporary until the repository in Structuring and the database after it take the job over.

    </details>

## Practice
<!-- bite: b41e68f0-61e5-41ac-bb64-f29b2cfa2cdf -->

Mama Put API needs orders. Using a second `@RestController` class in the same package, with its own list of order records, add:

1. `POST /orders` with a body like `{ "dishId": 1, "quantity": 2 }`. Answer 201 with the new order, which has an `id`, the `dishId`, the `quantity`, and `status: "pending"`, plus a `Location` header.
2. `GET /orders/{orderId}` returns one order, or a 404 in the same `ResponseStatusException` style as the menu.
3. `PATCH /orders/{orderId}/status` with `{ "status": "ready" }` changes the status.

Edge case to note, not to fix yet: this orders controller cannot yet ask the menu whether the dish exists — the two classes share nothing. Structuring a Spring Boot App is where that conversation starts, through a service.

**Done when** you can create an order with `curl`, fetch it, mark it ready, and fetch it again to see the new status.

## Your project so far
<!-- bite: 15fd5e15-e266-4d08-81a8-d144abaac54d -->

```text
mama-put/
├── pom.xml
├── mvnw
├── src/
│   ├── main/
│   │   ├── java/com/mamaput/mamaput/
│   │   │   ├── MamaPutApplication.java   ← @SpringBootApplication; main runs Boot
│   │   │   ├── MenuController.java       ← @RestController @RequestMapping("/menu"):
│   │   │   │                               the dishes list, findDish, list (with the
│   │   │   │                               available filter), specials, get one, add,
│   │   │   │                               change, remove (the orders Practice adds a
│   │   │   │                               second controller beside it)
│   │   │   └── Dish.java                 ← the record every menu route speaks
│   │   └── resources/
│   │       └── application.properties    ← spring.application.name=mama-put, servlet stack
│   └── test/java/com/mamaput/mamaput/
│       └── MamaPutApplicationTests.java  ← the generated context test
└── target/            ← build output from ./mvnw runs (never commit)
```

## Before moving on
<!-- bite: 839f1ecf-5012-4836-ae1f-4cec11416ae2 -->

You can now design a resource's routes, read the three places a request carries data (typed path variable, converted query parameter, Jackson-bound body) in Spring's way, answer with the right status, and keep related routes together on one controller class.

But look at what we keep repeating. Every route that takes an ID does the same "find it or 404". Every write route will soon need "is this person kitchen staff?". And the request passes through work that isn't any route's business — logging it, timing it. In Spring that around-the-route work has three homes with different scopes, outside the controller in a servlet **filter**, around the handler in an **interceptor**, and around every failure in a `@ControllerAdvice` that finally gives the 404 your own shape. [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]] is about all of them.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]]. How one piece of work (logging every request, guarding the write routes, shaping every error as problem details) runs around many routes without being copied into each, and why the order of that work is the behaviour.

## Related
<!-- bite: cb1a3a8c-dd4a-47ea-a452-e813f1bb1ddc -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — the design ideas behind these routes
- [[backend/frameworks/spring-boot/02-the-core-backend/003-web-frameworks|Previous: Web Frameworks]]

## About this lesson
<!-- bite: 551d8bf5-23d7-4666-9738-280e57d7c9d4 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/003-routing|Routing]] in Spring idiom, against the flat controller Spring Boot & Scheduling created, and not run as a whole. The code shown was compiled while writing against hand-written Spring stubs with the local Java 21 (the full controller, records and `ResponseEntity` sentences all type-check), but no real Boot app ran: the route-ranking claim (literal segment beats typed variable in either order), the typed-conversion refusals (`?available=maybe` and `/menu/specials` against a `long` variable, both designed as 400s), the malformed/missing-body 400, and the `null`-name storage hole are modelled in `scripts/diagrams/spring_batch1.py` and are first on this batch's live-check list to confirm against the pinned Boot line. The `synchronized` handlers as printed are the scratch-compiled shape with `getDish` synchronized likewise.
