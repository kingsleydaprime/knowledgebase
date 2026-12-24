---
id: cb3762e8-3bb2-4682-89d1-87f3b9723716
---

# Structuring a Spring Boot App

**Structuring an app means deciding which code goes in which package, so that each class has one job and you can find, change and test things without reading everything.**

## Before you start
<!-- bite: fb8431b1-a9d9-41b7-943e-7e8c80fcb52b -->

You should have the flat package from [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]]: two controllers, the dishes list inside `MenuController`, `DishNotFoundException` at the root, and the `shared` package with the filter, interceptor, config and advice.

After this lesson you will be able to:

1. Split the app into feature packages (`menu/`, `orders/`), one controller, service and repository per feature.
2. Explain the job of a controller, a service and a repository in Boot's vocabulary, and keep each to its job.
3. Separate "build the object graph" (the container Spring creates at startup) from "the server `main` starts", and say why the application class's package decides what the scan can see.

## What structuring an app is
<!-- bite: 04e7d65a-4fdb-4f7b-87d3-2bc8028ac2bc -->

Everything we've built lives in one flat package, and it's getting crowded. Boot will happily run it like that forever — its scan finds sibling classes anywhere in the package. So how should the code be split up, and who decides? Boot doesn't decide this for you. It will run a flat package of sibling classes just as happily as a tidy one, so the structure is your job, and the earlier you do it, the cheaper it is.

In this lesson Mama Put gets feature packages (`menu/`, `orders/`), three layers in each (controller, service, repository), and its existing `shared` package keeps the pieces both features use. Boot already told us the layer names in Spring Boot & Scheduling — `@RestController`, `@Service`, `@Repository` — and this lesson gives each of those annotations a class of its own to sit on.

## Where we stopped
<!-- bite: dcb6a4b2-6675-4a19-a157-08cebd6174ce -->

Open the root package. Everything is in there: the dishes list and its lock inside `MenuController`, the orders list inside the Practice's controller, the exception, and `shared/` beside them. It works. But try to answer these quickly:

1. Where is the rule "you can't order a dish that isn't available"?
2. If Mama moves the menu into a database, which lines change?
3. How would you test the price total without starting a server?

In one flat package, the answers are "nowhere yet" (the rule doesn't exist — the Practice's orders controller never asked the menu), "the controller, probably", and "you can't, cleanly". Good structure turns each answer into one class. The orders service below is where answer 1 lands.

## Think of it like this
<!-- bite: 3fbe7726-7e05-4285-bfbf-7346b18890f1 -->

Mama Put has grown. She now has a proper kitchen with three people:

1. **The waiter** takes the order from the customer and brings back the plate. He doesn't cook and doesn't know where the rice is stored.
2. **The cook** knows the rules: how much a plate costs, that you can't sell jollof once the pot is finished, that nobody gets 50 plates at once.
3. **The storekeeper** knows where everything is kept and fetches it. He doesn't care who ordered or why.

When Mama buys a bigger freezer, only the storekeeper's job changes. The waiter and the cook carry on as before.

**Where the picture stops working.** Real staff can talk to anyone. In code, we'll be strict: the waiter only talks to the cook, and the cook only talks to the storekeeper. That one-way line is what keeps changes small. (In Boot the waiter is a `@RestController`, the cook a `@Service` and the storekeeper a `@Repository` — and the annotations are not decoration: they are what the startup scan looks for, so the structure and the wiring are the same decision here.)

## Terms used in structuring
<!-- bite: 4a84a71c-0748-4a26-9f09-c50b4429138f -->

1. **Layer**: This is a group of code with one kind of job. We'll use three layers, and each one only calls the layer below it.
2. **Controller**: This is the waiter. It declares the paths, reads the request arguments Spring bound for it, calls a service, and turns the result into a response. It knows about HTTP (hypertext transfer protocol) — statuses, headers, problem bodies by exception. It doesn't know business rules.
3. **Service**: This is the cook. It holds the business rules ("total is price times quantity", "can't order an unavailable dish"). It knows nothing about requests, responses or status codes — not even `ResponseEntity`.
4. **Repository**: This is the storekeeper. It saves and fetches data, behind an interface. Today that's an in-memory list class; in Data with PostgreSQL 2 it's PostgreSQL. Nothing above it should care which.
5. **Feature package**: This is one package per part of the business (`menu/`, `orders/`), holding that feature's controller, service, repository and records together, under the application package.
6. **Stereotype annotation**: A marker annotation that tells the scan what kind of bean a class is: `@RestController`, `@Service`, `@Repository`, `@Component`. Spring treats them as typed specialisations of "make me a bean", and layers above may look beans up by stereotype.

[[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]] explains these ideas for any framework. Here we do them the Boot way.

## Seeing the layers
<!-- bite: 76af7950-f6a6-49ab-b6b4-bfca6d7194b6 -->

Here are the three layers for both features. Each one only calls the one below it, and only the bottom ones know where anything is really kept.

![Feature packages in Spring Boot: each controller talks only to its service and each service only to its repository, one-way arrows; the orders service asks the menu service for dishes, never the menu repository; only repositories know where data really lives.](../../../images/sb1-layers.svg)

## The shape we're aiming for
<!-- bite: 50d97bfa-85e9-4216-b900-d36cc71f34af -->

```text
src/main/java/com/mamaput/mamaput/
├── MamaPutApplication.java     ← stays at the root: its package is the scan base
├── menu/
│   ├── Dish.java               ← the record responses speak
│   ├── NewDish.java            ← the record a POST binds
│   ├── DishChanges.java        ← the boxed-field record a PATCH binds
│   ├── DishNotFoundException.java
│   ├── MenuController.java     ← @RestController @RequestMapping("/menu")
│   ├── MenuService.java        ← @Service: the menu rules
│   ├── MenuRepository.java     ← the interface
│   └── InMemoryMenuRepository.java  ← @Repository: the list, today
├── orders/
│   ├── Order.java
│   ├── PlaceOrder.java
│   ├── StatusChange.java
│   ├── OrderNotFoundException.java
│   ├── DishUnavailableException.java
│   ├── BadQuantityException.java
│   ├── OrdersController.java   ← @RestController @RequestMapping("/orders")
│   ├── OrdersService.java      ← @Service: the ordering rules
│   ├── OrdersRepository.java   ← the interface
│   └── InMemoryOrdersRepository.java  ← @Repository: the list, today
└── shared/
    ├── Problem.java            ← unchanged since Middleware
    ├── ApiErrors.java          ← gains the orders handlers below
    ├── LogRequestsFilter.java  ← unchanged
    ├── KitchenOnlyInterceptor.java  ← unchanged
    └── WebConfig.java          ← unchanged
```

Why packages by **feature** and not by layer (one `controllers/` folder, one `services/` folder)? Because when Mama asks "change how orders work", everything you need is in `orders/`. With layer packages you'd open three folders to change one feature. [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature]] has the full argument. And why does `MamaPutApplication` stay at the root, untouched? Because of where the scan starts — the last section of this lesson is exactly that.

Let's build it from the bottom up, starting with the storekeeper.

## The repository: where data lives
<!-- bite: ab23e874-fd15-4eba-842f-c7846d3f9da9 -->

First the records stop being nested inside the controller and become the feature's own types, in `menu/` beside the classes that use them:

```java
// menu/Dish.java
package com.mamaput.mamaput.menu;

public record Dish(long id, String name, int priceNaira, boolean available) {
}

// menu/NewDish.java
package com.mamaput.mamaput.menu;

public record NewDish(String name, int priceNaira) {
}

// menu/DishChanges.java
package com.mamaput.mamaput.menu;

public record DishChanges(String name, Integer priceNaira, Boolean available) {
}
```

`Dish` was already a file; `NewDish` and `DishChanges` were nested types in Routing's controller, and in the open they can be imported, tested and reused without qualifying them through the controller. The boxed fields in `DishChanges` are Routing's PATCH decision, kept.

Now the repository. The interface states what a menu store must do; the in-memory class is today's only implementation, and `synchronized` methods take over the controller lock's job, because the repository — not a controller — is the thing concurrent threads now share:

```java
// menu/MenuRepository.java
package com.mamaput.mamaput.menu;

import java.util.List;
import java.util.Optional;

public interface MenuRepository {

    List<Dish> list();

    Optional<Dish> findById(long dishId);

    Dish create(String name, int priceNaira);

    boolean replace(Dish dish);

    boolean remove(long dishId);
}
```

```java
// menu/InMemoryMenuRepository.java
package com.mamaput.mamaput.menu;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Repository;

@Repository
public class InMemoryMenuRepository implements MenuRepository {

    private final List<Dish> dishes = new ArrayList<>();
    private long nextId = 4;

    public InMemoryMenuRepository() {
        dishes.add(new Dish(1, "Jollof rice", 1500, true));
        dishes.add(new Dish(2, "Beans and plantain", 1200, true));
        dishes.add(new Dish(3, "Pounded yam and egusi", 2500, false));
    }

    public synchronized List<Dish> list() {
        return List.copyOf(dishes);
    }

    public synchronized Optional<Dish> findById(long dishId) {
        return dishes.stream().filter(dish -> dish.id() == dishId).findFirst();
    }

    public synchronized Dish create(String name, int priceNaira) {
        Dish dish = new Dish(nextId++, name, priceNaira, true);
        dishes.add(dish);
        return dish;
    }

    public synchronized boolean replace(Dish dish) {
        for (int i = 0; i < dishes.size(); i++) {
            if (dishes.get(i).id() == dish.id()) {
                dishes.set(i, dish);
                return true;
            }
        }
        return false;
    }

    public synchronized boolean remove(long dishId) {
        return dishes.removeIf(dish -> dish.id() == dishId);
    }
}
```

Notice what it **doesn't** do: no request, no `ResponseEntity`, no status codes, no rules. Just save and fetch, returning an `Optional` — Java's type for "a value, or an honest empty" — where absence is a normal outcome instead of a null to trip over. And `DishNotFoundException` moves here with its feature, package line changed, body identical:

```java
// menu/DishNotFoundException.java
package com.mamaput.mamaput.menu;

public class DishNotFoundException extends RuntimeException {

    public DishNotFoundException(long dishId) {
        super("Dish not found");
    }
}
```

## The service: where the rules live
<!-- bite: eb416626-d7c4-4467-b137-2955b9aac3c6 -->

`menu/MenuService.java`. The constructor takes the repository *interface*, so this class knows what a menu store does and nothing about lists:

```java
package com.mamaput.mamaput.menu;

import java.util.List;
import org.springframework.stereotype.Service;

@Service
public class MenuService {

    private final MenuRepository menuRepository;

    public MenuService(MenuRepository menuRepository) {
        this.menuRepository = menuRepository;
    }

    public List<Dish> list(Boolean onlyAvailable) {
        List<Dish> dishes = menuRepository.list();
        if (onlyAvailable == null) {
            return dishes;
        }
        return dishes.stream()
                .filter(dish -> dish.available() == onlyAvailable)
                .toList();
    }

    public List<Dish> specials() {
        return menuRepository.list().stream()
                .filter(dish -> dish.priceNaira() < 1500)
                .toList();
    }

    public Dish getOrThrow(long dishId) {
        return menuRepository.findById(dishId)
                .orElseThrow(() -> new DishNotFoundException(dishId));
    }

    public Dish add(NewDish input) {
        return menuRepository.create(input.name(), input.priceNaira());
    }

    public Dish change(long dishId, DishChanges changes) {
        Dish current = getOrThrow(dishId);
        Dish updated = new Dish(
                current.id(),
                changes.name() != null ? changes.name() : current.name(),
                changes.priceNaira() != null ? changes.priceNaira() : current.priceNaira(),
                changes.available() != null ? changes.available() : current.available());
        menuRepository.replace(updated);
        return updated;
    }

    public void remove(long dishId) {
        getOrThrow(dishId);
        menuRepository.remove(dishId);
    }
}
```

Routing's merge logic — the boxed-null care about which PATCH fields were sent — lives here now, where a rule belongs, instead of inside a handler method. And `getOrThrow` is Routing's `findDish` with its proper name: find it or throw the feature's exception, whose problem shape the advice already knows.

## The controller: talking HTTP
<!-- bite: 5be415f8-0ad3-4fbd-996c-7df208de4a9a -->

`menu/MenuController.java`. Routing's handler methods, unchanged in shape, now delegate: the list, the merge and the storage are all someone else's job:

```java
package com.mamaput.mamaput.menu;

import java.util.List;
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

@RestController
@RequestMapping("/menu")
public class MenuController {

    private final MenuService menuService;

    public MenuController(MenuService menuService) {
        this.menuService = menuService;
    }

    @GetMapping
    public List<Dish> listMenu(@RequestParam(required = false) Boolean available) {
        return menuService.list(available);
    }

    @GetMapping("/specials")
    public List<Dish> specials() {
        return menuService.specials();
    }

    @GetMapping("/{dishId}")
    public Dish getDish(@PathVariable long dishId) {
        return menuService.getOrThrow(dishId);
    }

    @PostMapping
    public ResponseEntity<Dish> addDish(@RequestBody NewDish input) {
        Dish dish = menuService.add(input);
        return ResponseEntity.status(201)
                .header("Location", "/menu/" + dish.id())
                .body(dish);
    }

    @PatchMapping("/{dishId}")
    public Dish changeDish(@PathVariable long dishId, @RequestBody DishChanges changes) {
        return menuService.change(dishId, changes);
    }

    @DeleteMapping("/{dishId}")
    public ResponseEntity<Void> removeDish(@PathVariable long dishId) {
        menuService.remove(dishId);
        return ResponseEntity.noContent().build();
    }
}
```

Read the imports as a layer diagram: the controller imports its service and the `ResponseEntity` vocabulary, nothing about storage. The routes, the 201-and-`Location` sentence and the 204 are this class's whole personality — everything it says, it says about HTTP.

## The orders feature: same rooms, second feature
<!-- bite: bbfd7017-e6a2-477f-a2ec-0bb07a31afee -->

`orders/` mirrors `menu/`, and this time the service earns its keep: the ordering rules live in one place, and they ask the *menu service* for the dish — never the menu repository, so the menu's rules can't be skipped by accident. First its records and its three refusal exceptions, all small enough to show together:

```java
// orders/Order.java
package com.mamaput.mamaput.orders;

public record Order(long id, long dishId, int quantity, int totalNaira, String status) {
}

// orders/PlaceOrder.java
package com.mamaput.mamaput.orders;

public record PlaceOrder(long dishId, int quantity) {
}

// orders/StatusChange.java
package com.mamaput.mamaput.orders;

public record StatusChange(String status) {
}

// orders/OrderNotFoundException.java
package com.mamaput.mamaput.orders;

public class OrderNotFoundException extends RuntimeException {

    public OrderNotFoundException(long orderId) {
        super("Order not found");
    }
}

// orders/DishUnavailableException.java
package com.mamaput.mamaput.orders;

public class DishUnavailableException extends RuntimeException {

    public DishUnavailableException() {
        super("Dish is finished");
    }
}

// orders/BadQuantityException.java
package com.mamaput.mamaput.orders;

public class BadQuantityException extends RuntimeException {

    public BadQuantityException() {
        super("Quantity must be between 1 and 20");
    }
}
```

The repository pair mirrors the menu's:

```java
// orders/OrdersRepository.java
package com.mamaput.mamaput.orders;

import java.util.List;
import java.util.Optional;

public interface OrdersRepository {

    Order create(long dishId, int quantity, int totalNaira);

    Optional<Order> findById(long orderId);

    List<Order> listAll();

    boolean replace(Order order);
}
```

```java
// orders/InMemoryOrdersRepository.java
package com.mamaput.mamaput.orders;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Repository;

@Repository
public class InMemoryOrdersRepository implements OrdersRepository {

    private final List<Order> orders = new ArrayList<>();
    private long nextId = 1;

    public synchronized Order create(long dishId, int quantity, int totalNaira) {
        Order order = new Order(nextId++, dishId, quantity, totalNaira, "pending");
        orders.add(order);
        return order;
    }

    public synchronized Optional<Order> findById(long orderId) {
        return orders.stream().filter(order -> order.id() == orderId).findFirst();
    }

    public synchronized List<Order> listAll() {
        return List.copyOf(orders);
    }

    public synchronized boolean replace(Order order) {
        for (int i = 0; i < orders.size(); i++) {
            if (orders.get(i).id() == order.id()) {
                orders.set(i, order);
                return true;
            }
        }
        return false;
    }
}
```

Now the cook — the class where Where we stopped's first question gets its answer:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import org.springframework.stereotype.Service;

@Service
public class OrdersService {

    private final OrdersRepository ordersRepository;
    private final MenuService menuService;

    public OrdersService(OrdersRepository ordersRepository, MenuService menuService) {
        this.ordersRepository = ordersRepository;
        this.menuService = menuService;
    }

    public Order place(PlaceOrder input) {
        if (input.quantity() < 1 || input.quantity() > 20) {
            throw new BadQuantityException();
        }
        Dish dish = menuService.getOrThrow(input.dishId());
        if (!dish.available()) {
            throw new DishUnavailableException();
        }
        int totalNaira = dish.priceNaira() * input.quantity();
        return ordersRepository.create(input.dishId(), input.quantity(), totalNaira);
    }

    public Order getOrThrow(long orderId) {
        return ordersRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    public Order changeStatus(long orderId, String status) {
        Order current = getOrThrow(orderId);
        Order updated = new Order(current.id(), current.dishId(), current.quantity(),
                current.totalNaira(), status);
        ordersRepository.replace(updated);
        return updated;
    }
}
```

"No more than 20 plates" is in one place. "Total is price times quantity" is in one place. "You can't order a finished dish" is in one place. And there isn't a single status code here. The service says *what went wrong* by throwing a named exception, and leaves it to the advice to decide how to say that in HTTP — a status is an HTTP idea, and services have none.

And the waiter for orders, turning service outcomes into statuses exactly as Routing taught:

```java
package com.mamaput.mamaput.orders;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/orders")
public class OrdersController {

    private final OrdersService ordersService;

    public OrdersController(OrdersService ordersService) {
        this.ordersService = ordersService;
    }

    @PostMapping
    public ResponseEntity<Order> placeOrder(@RequestBody PlaceOrder input) {
        Order order = ordersService.place(input);
        return ResponseEntity.status(201)
                .header("Location", "/orders/" + order.id())
                .body(order);
    }

    @GetMapping("/{orderId}")
    public Order getOrder(@PathVariable long orderId) {
        return ordersService.getOrThrow(orderId);
    }

    @PatchMapping("/{orderId}/status")
    public Order changeStatus(@PathVariable long orderId, @RequestBody StatusChange input) {
        return ordersService.changeStatus(orderId, input.status());
    }
}
```

Delete the Practice's flat orders controller — its routes now live here, with a service that knows the menu. (This whole lesson's code was compiled and its service rules run in a scratch harness while writing: 3 plates of beans at 1200 totals 3600, a finished dish and a quantity of 21 are refused by name, and the specials list is exactly the sub-1500 dishes. No Boot app ran; the wiring a container does with these constructors is Wiring Dependencies' live check.)

## Shared pieces move once, and gain three handlers
<!-- bite: c56ca8e7-98c8-440c-a82c-4a9ef6d1ac2f -->

`shared/` was already its own package in Middleware, so `Problem`, `LogRequestsFilter`, `KitchenOnlyInterceptor` and `WebConfig` move *nowhere* — same files, same package, still found by the scan from the root. Only `ApiErrors` changes, and only by addition: the orders exceptions it must now shape, inserted above the `ResponseStatusException` handler, with their imports:

```java
import com.mamaput.mamaput.menu.DishNotFoundException;
import com.mamaput.mamaput.orders.BadQuantityException;
import com.mamaput.mamaput.orders.DishUnavailableException;
import com.mamaput.mamaput.orders.OrderNotFoundException;
// ...the Middleware imports unchanged...

    @ExceptionHandler(OrderNotFoundException.class)
    public ResponseEntity<Problem> orderNotFound(OrderNotFoundException ex) {
        return problem(404, "order-not-found", "Order not found", ex.getMessage());
    }

    @ExceptionHandler(DishUnavailableException.class)
    public ResponseEntity<Problem> dishUnavailable(DishUnavailableException ex) {
        return problem(422, "dish-unavailable", "Dish unavailable", ex.getMessage());
    }

    @ExceptionHandler(BadQuantityException.class)
    public ResponseEntity<Problem> badQuantity(BadQuantityException ex) {
        return problem(422, "bad-quantity", "Bad quantity", ex.getMessage());
    }
```

(The `DishNotFoundException` import changes package with the class; the `problem(...)` helper and the other handlers stay byte-for-byte.) Now `POST /orders` with `{"dishId":3,"quantity":1}` — pounded yam, finished — answers 422 `dish-unavailable` in the problem dialect, and a quantity of 21 answers 422 `bad-quantity`, without a single status code written outside `shared/`. [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1]] turns these one-off exceptions into one `kind` vocabulary; the layering that makes that possible is this lesson's.

## Building the app vs the server main starts
<!-- bite: e2b5a8e7-1c3f-4702-b833-840a13e1a877 -->

`MamaPutApplication` did not move, and that is a load-bearing choice. `@SpringBootApplication` starts its component scan at the package the class sits in and everything below it. At the root (`com.mamaput.mamaput`), the scan reaches `menu/`, `orders/` and `shared/` — every bean in this app. Move that one class into `menu/` and the scan's world shrinks to `menu/` alone: orders and every shared piece silently stop existing, the app starts, and its routes answer 404. The flat package accidentally taught this rule by having nowhere to hide; the feature layout relies on it, so the root placement is policy, not tidiness.

And the building/starting split, the Boot spelling of Flask's factory lesson: `SpringApplication.run(...)` does two jobs in one call. It **builds** — creates the application context, scans, instantiates every bean here and wires the constructors — and then, because the web starter is present, it **starts** the embedded Tomcat inside that same call. With neither web starter (Web Frameworks' `none` option), the identical `main` builds the context and the JVM (Java virtual machine) simply exits: proof the two jobs are separable, and the reason a test can build the object graph with no port at all. Which beans exist, with which dependencies filled, is decided entirely by the scan plus the constructors you wrote — Spring's container is the composition root, assembled from your class declarations. Naming exactly that, and writing this subject's first test by constructing the pieces by hand with a fake, is the next lesson.

## The Java in this lesson
<!-- bite: bfab0e5a-9a9a-4a71-b2c1-142dc84702b4 -->

1. **`@Service`, `@Repository`, `@RestController` as stereotypes**: All three mean "scan-me bean"; the different names are for humans and for layer-scoped lookups. The wiring is identical — what changes is what a reader (and a future `@Qualifier`-free tool) expects the class to do.
2. **Constructor injection against an interface**: `MenuService` declares `MenuRepository`, and the one scanned implementation satisfies it. With exactly one candidate bean of that type, Spring injects it without being asked which. (Two candidates would need a decision — the test lesson's fake is built by hand precisely so the container never sees it.)
3. **`Optional<Dish>` returns**: `findById` says "maybe absent" in the type, and the service converts absence to its exception with `orElseThrow`. No `null` crosses the repository boundary.
4. **`synchronized` moved down a layer**: The lock now guards the list where the list lives, and every caller — controller, service, future jobs — shares the safety without knowing about it. One lock per repository, held for one method call, is the whole interim concurrency story.
5. **Top-level records**: `NewDish` as its own file loses the `MenuController.` qualifier everywhere it appears, and can be imported by tests and other features without importing the controller to get it.

## Common pitfalls
<!-- bite: 4ad10efc-8771-4913-a1e6-1e2731960804 -->

1. **Business rules in controllers.** If you see `if (quantity > 20)` next to a status code, it's in the wrong layer — move the rule to the service and let the exception carry it to the advice.
2. **`ResponseEntity` or `HttpServletRequest` inside a service.** The service then only works inside a request, and can't be called from a test or a background job. Services return values and throw named exceptions; controllers and advice turn them into responses.
3. **One feature reaching into another's repository.** `OrdersService` touching `MenuRepository` would skip the menu's rules and couple orders to storage. Ask the other feature's service instead — the arrow in the picture is the rule.
4. **Moving the application class.** One package down and the scan loses siblings silently: the app starts, shared pieces vanish, routes 404. The root placement is load-bearing — see the last section but one.
5. **Circular constructor dependencies.** If `menu` needed `orders` while `orders` needs `menu`, neither constructor can ever be called and startup fails naming the cycle. The one-way feature arrow (orders → menu service) is what keeps the graph buildable; a ring means a missing shared piece, not a bigger constructor.
6. **A `util/` dumping ground.** "Shared" is only for things used by several features — the filter, the guard, the advice. A miscellaneous bucket hides ownership and becomes everyone's dependency.
7. **Two implementations, no plan.** The day a second `MenuRepository` bean appears (a caching decorator, a test profile), constructor injection by interface alone is ambiguous and startup fails. That day needs a deliberate choice — which is Wiring Dependencies' territory, arriving on purpose.

## Check your understanding
<!-- bite: 7c396697-2034-4ad3-bd02-3bb5bab7058d -->

Try each one before you open the answer.

1. <!-- q: mcq id="ca0d48f7" -->
   Mama decides orders over 10 plates get 10% off. In this structure, which class changes?

   - [x] `orders/OrdersService`
   - [ ] `orders/OrdersController`
   - [ ] `orders/InMemoryOrdersRepository`
   - [ ] `shared/ApiErrors`

   <details><summary>Answer</summary>

   It's a business rule, and business rules live in the service. The controller and repository don't change, and neither does the problem shape — the service throws the same exceptions for the same refusals.

   </details>

2. <!-- q: mcq id="78b06748" -->
   The menu moves from the in-memory list to PostgreSQL, behind an implementation of the same `MenuRepository` interface. Which existing classes change?

   - [x] Only the repository implementation — the service still sees the same interface with the same five methods
   - [ ] The repository and the menu service
   - [ ] The repository, the service and the controller
   - [ ] Every class that mentions a dish

   <details><summary>Answer</summary>

   Only the storekeeper changes. The interface was the contract from day one, so a PostgreSQL implementation drops in behind it and the constructor wiring is untouched — the one-line swap inside the composition is Wiring Dependencies' subject.

   </details>

3. <!-- q: open id="e0eca01f" -->
   `OrdersService.place` throws `DishUnavailableException` instead of returning a 422 response itself. Why is that the right split?

   <details><summary>Answer</summary>

   A service doesn't know about HTTP. It says what went wrong in business terms — this exception type — and the advice decides that "unavailable" means 422 `dish-unavailable`. The same service can then be called from a test or a background job, where there's no response at all; a `ResponseEntity` built inside the service would be meaningless there and would pin the rule to the web layer forever.

   </details>

4. <!-- q: mcq id="363e243b" -->
   `MamaPutApplication`, annotated `@SpringBootApplication`, is moved from `com.mamaput.mamaput` into `com.mamaput.mamaput.menu`. The app still starts. What breaks?

   - [x] The scan base shrinks to the `menu` package, so `orders` and `shared` beans — the filter, the advice, the guard — are never created, and their routes and behaviour silently vanish
   - [ ] Nothing; the scan always covers the whole project
   - [ ] Only the menu routes break, because they moved with it
   - [ ] Boot refuses to start without a class in the root package

   <details><summary>Answer</summary>

   Component scan starts at the application class's package and goes down, never sideways. At the root it reaches every subpackage; one level down it loses its siblings. The app starting cleanly is exactly what makes this mistake nasty — nothing complains, things just answer 404.

   </details>

5. <!-- q: gap id="44a65074" answers="Service" -->
   `@___` on `OrdersService` is the stereotype annotation that makes it a bean the scan wires into the controller.

   <details><summary>Answer</summary>

   `@Service`. The stereotype family — `@Service`, `@Repository`, `@RestController` — all mean "bean", named by layer so readers and tools know each class's job.

   </details>

6. <!-- q: open id="0fdf3d25" -->
   `OrdersService` needs to know a dish's price and availability. Why does it depend on `MenuService` and not `MenuRepository`?

   <details><summary>Answer</summary>

   Features talk through services. The menu service owns menu rules — today just "find it or throw", later availability semantics — and going through it guarantees those rules apply. Reaching into the menu repository would fetch storage-shaped answers, skip any rule the service layer adds, and weld orders to the menu's persistence choice.

   </details>

7. <!-- q: mcq id="963ff87b" -->
   A second `MenuRepository` implementation is added as a scanned bean, with no other change. What happens at startup?

   - [x] Injection becomes ambiguous — two candidate beans for one constructor parameter — and startup fails until a choice is declared
   - [ ] Spring silently picks the first one the scan found
   - [ ] The interface stops working and must be deleted
   - [ ] Both are injected, alternating per request

   <details><summary>Answer</summary>

   Constructor injection by type works because exactly one candidate exists. A second scanned implementation breaks that uniqueness, and Boot refuses to guess — a deliberate naming choice is required. This lesson's test fake avoids the problem structurally: it is constructed by hand and never scanned.

   </details>

8. <!-- q: exact id="aced4f82" answer="20" -->
   `OrdersService.place` refuses a quantity above `__`, throwing `BadQuantityException`. Which number is the kitchen's per-order plate limit in this subject?

   <details><summary>Answer</summary>

   `20`. The rule is written once, in the service, and asserted here because every later lesson builds on the same limit — the 21-plate order is the canonical refusal from this lesson on.

   </details>

9. <!-- q: open id="149cf1ac" -->
   Suppose someone adds a `MenuService` dependency on `OrdersService` "for symmetry". What happens when the app starts, and what is the correct reading of that failure?

   <details><summary>Answer</summary>

   Startup fails with a circular-dependency error: each constructor needs the other bean first, and neither can be built. The correct reading is architectural, not mechanical — the feature arrows must form a one-way graph (orders → menu), and a ring means the shared need belongs in a third place, not in two constructors pointing at each other. (Boot also offers lazy injection as an escape hatch; using it here would hide the design smell instead of fixing it.)

   </details>

10. <!-- q: mcq id="e11b94a0" -->
    How is building the app different from starting the server, in Boot's `SpringApplication.run`?

    - [x] Run builds the bean graph in the context and, with a web starter present, also starts the embedded server; with no web starter the identical main builds the context and exits, so tests can have the graph with no port
    - [ ] Run only starts the server; beans are built by Maven at compile time
    - [ ] The context is built by the first request, never at startup
    - [ ] Building and starting are the same event in every configuration

    <details><summary>Answer</summary>

    One call, two separable jobs: scan, instantiate, inject — then, if Tomcat is on the classpath, listen. The `none` web-application-type proves the split mechanically, and the next lesson's hand-built test objects prove it usefully.

    </details>

## Practice
<!-- bite: 440cddad-0f6e-4350-a570-5959b46ef4d4 -->

1. Add the status-transition rule to `orders/OrdersService.changeStatus`: an order can only go `pending → ready → collected`, never backwards. Throw a new `BadTransitionException` (your class, in `orders/`, following the other three) for a backwards or skipped move, and add its `@ExceptionHandler` to `shared/ApiErrors` following the pattern above, answering **409** with code `bad-transition`.
2. Add `GET /orders` returning every order, through the service and the repository's `listAll` — controller, service, repository, each adding only its own layer's line.

**Done when** marking a collected order as `pending` gets the 409 problem, `POST /orders` with 21 plates still gets `bad-quantity`, `GET /orders` lists what you placed, and `grep -rn "ResponseEntity" src/main/java/com/mamaput/mamaput/orders/OrdersService.java src/main/java/com/mamaput/mamaput/menu/MenuService.java` finds nothing.

## Your project so far
<!-- bite: c2249dfe-8a69-48b6-9bec-31b76158a1f1 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── MamaPutApplication.java      ← root package: the scan base; main runs Boot
    ├── menu/
    │   ├── Dish.java                ← the record responses speak
    │   ├── NewDish.java             ← the record a POST binds
    │   ├── DishChanges.java         ← boxed fields for PATCH
    │   ├── DishNotFoundException.java
    │   ├── MenuController.java      ← @RestController: HTTP in and out
    │   ├── MenuService.java         ← @Service: list, specials, merge, rules
    │   ├── MenuRepository.java      ← interface: the store contract
    │   └── InMemoryMenuRepository.java  ← @Repository: synchronized list, seeds
    ├── orders/
    │   ├── Order.java, PlaceOrder.java, StatusChange.java  ← records
    │   ├── OrderNotFoundException.java, DishUnavailableException.java,
    │   │   BadQuantityException.java                       ← named refusals
    │   ├── OrdersController.java    ← @RestController: place, get, status
    │   ├── OrdersService.java       ← @Service: quantity, availability, total
    │   ├── OrdersRepository.java    ← interface
    │   └── InMemoryOrdersRepository.java  ← @Repository: synchronized list
    └── shared/
        ├── Problem.java             ← type, title, status, detail, code
        ├── ApiErrors.java           ← @RestControllerAdvice: 404/404/422/422/500
        ├── LogRequestsFilter.java   ← @Component filter: stamp + log
        ├── KitchenOnlyInterceptor.java  ← the write-route guard
        └── WebConfig.java           ← interceptor registration
```

Plus the unchanged root files from before (`pom.xml`, `mvnw`, `application.properties` with the explicit `servlet` choice, the generated test). Each feature's rules now sit in one service class a test can construct directly — which is exactly the next lesson's door.

## Before moving on
<!-- bite: 95542db5-a269-4fd7-aac3-9fe9d1a8f257 -->

Each class now has one job: controllers talk HTTP, services hold rules, repositories hold data, and `shared/` holds what wraps them all. The constructors declare the whole wiring diagram — but *who* calls those constructors, with what, in what order? In this framework the answer is the container Spring builds from your scan, and understanding that sentence is worth one lesson of its own, because it is also what makes a first real test with a fake possible: construct the service by hand, and the container is simply not in the room.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|Wiring Dependencies]]. Building parts from their dependencies, the composition root as the application context, and a first test with a fake menu service — no server, no port, no container.

## Related
<!-- bite: 62dd25fd-7877-41b2-86f4-24df8c5f5829 -->

- [[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]]
- [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature]]
- [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Previous: Middleware]]

## About this lesson
<!-- bite: c3f63db4-56cb-4369-9a30-90078e82e290 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 and Java 21.0.13. The full project was built from the blocks above and every route was called: 3 plates of beans cost 3600, a finished dish and 21 plates were refused with 422, and an unknown order answered 404.
- **Level:** Intermediate. Lesson 06 of [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers feature packages, the controller/service/repository layers with stereotype annotations, constructor injection against interfaces, services throwing named exceptions the advice shapes, and the application class as scan base — building the graph versus starting the server.
