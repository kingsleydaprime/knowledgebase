---
id: 83722b75-918b-494c-a37e-f5a6603820c0
---

# Wiring Dependencies

**Wiring dependencies is deciding, in the composition root, which object supplies each part's constructor needs — and building them in that order, once.**

## Before you start
<!-- bite: fef6d1c5-c446-498a-b8a7-d0f3addf38dc -->

You should already have the layered app from [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]: shapes, store, service and controller split into feature files, the pin at $8$, and one labelled seam standing in `MenuController.cpp` — the `menuService()` function-local static that builds the store and service behind the controller's back.

After this lesson you will be able to:

1. Put the store behind an interface, so the service depends on the operations it needs rather than on the one concrete class.
2. Build the store and service once, in `main.cpp` before `run()`, and install them where the controller reads them.
3. Build the service over a fake store in a standalone test, with no server and no real menu.
4. Recount constructions, files and operations, and show wiring changed no answer: still $8$.

## What wiring dependencies is
<!-- bite: 3a6d1255-e9e4-4ef9-bc35-693221c3f7ff -->

`MenuService` needs a store, so the root says which store it gets.

The controller needs the service, so the root builds that too and puts both where the controller can reach them without constructing anything itself. After wiring, no file below the root decides for itself which real objects exist: the root has already decided, the parts merely receive.

## Think of it like this
<!-- bite: fddfec6d-2abd-41a3-b515-cc5340cfd86c -->

Think of the cook again. In [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]] the cook kept his own market list and bought his own rice behind the kitchen door — Mama could not change the rice without changing the cook. Now Mama does the buying at the market stall by the door and hands the cook his ingredients when he arrives. A different rice is a different handover, not a different cook.

**Where the analogy stops working.** Ingredients are handed over every morning. Wiring happens once, when the program starts, before the first request: the same store and the same service then answer every journey until the process ends. That once-only is why the lifetime count in worked example 1 is $2$ objects for any number of requests.

## Where we stopped
<!-- bite: d35689b8-db04-45bb-921e-c5d1a989070a -->

[[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|Lesson 006]] ended with the right rooms and one dishonest door. Look at the seam again:

```cpp
MenuService &menuService()
{
    static MenuStore store;
    static MenuService service{store};
    return service;
}
```

Three problems come out of it. A test that wants the specials rule over controlled dishes must fight a process-wide static that already holds the seeded menu. The data lessons need the store's chair to hold a Postgres-backed object later, yet this accessor decides the concrete class from inside the controller file. And nothing in any signature says what the controller depends on — you learn it by reading the accessor's body.

## Terms used in wiring
<!-- bite: acf94a1d-82a3-4cbc-8ecb-57d9fd548b2b -->

1. **Dependency injection**: Building a part by handing it the parts it needs through its constructor, instead of letting it construct them itself. `MenuService(MenuStore &store)` already worked this way; wiring only changes who does the handing, and over which type.
2. **Interface**: The list of operations a part depends on, stated as pure virtual functions with no implementation. `IMenuStore` names the store's five operations; any class offering those five can stand in the store's chair.
3. **Composition root**: The one place where real objects are built and connected before the server starts — here, the top of `main.cpp`, before `run()`. Everything the running app *is* gets decided there.
4. **Holder**: The small named place the built objects are installed so framework-created parts can reach them. [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|Lesson 006]]'s composition-root term named the assembly; the holder is its storage half, defined in step 2.
## Terms used in wiring: continued
<!-- bite: e14f4b94-7e7f-4b88-9493-d361c97cb7a3 -->

The remaining two terms, numbering on from the first half.

5. **Lifetime**: How long a built instance is kept. Both objects here are process-long: built once in `main`, read by every request, destroyed when the process ends.
6. **Fake**: A test double that answers like the real part for the cases under test and refuses everything else, loudly. A fake store that throws on writes it does not implement is a feature, not a gap.

## Hand wiring, chosen out loud
<!-- bite: 5ab9e06f-b637-42aa-bce7-5993a5da8c67 -->

Drogon offers scenarios, and the choice is stated against its siblings. The ASP.NET Core sibling registers types with a built-in container before `Build()`, and the container assembles each request's service around the one store. The Express sibling wires by hand with factory functions in its root. Here the hand-wired road is taken, for one exact reason: the menu's handlers are controller methods the framework instantiates from the macro list, so there is no container in the chosen shape to resolve a service into a handler parameter — the object must be built by the root and installed where the controller reads it. That is a real cost and it is named in the pitfalls: the holder is one named accessor, however explicit its installation site. What hand wiring buys is that the whole graph is two constructions and one install line a reader can diff, with no registration syntax to learn and no scanning behaviour to guess at. The interface seam is kept from the container sibling wholesale, because it is what makes the fake test possible and the repository swap in [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]] a root-only change.

## Step 1: the seam — an interface for the store
<!-- bite: a0cab6f2-42a1-4c53-9573-171656549c36 -->

A fake can only stand where the service depends on an abstraction. `MenuStore` is concrete and `MenuService`'s constructor names it, so give the store's five operations an interface in the store header, mark the real store's methods as overrides, and point the service at the interface — nothing else in either body moves:

```cpp
// src/menu/MenuStore.h (interface added at the top; the class body is lesson 006's,
// with override on each of the five methods)
#pragma once

#include "menu/Dish.h"

#include <cstdint>
#include <mutex>
#include <optional>
#include <vector>

class IMenuStore
{
public:
    virtual ~IMenuStore() = default;

    virtual std::vector<Dish> list() const = 0;
    virtual std::optional<Dish> get(int64_t id) const = 0;
    virtual Dish add(const NewDish &input) = 0;
    virtual std::optional<Dish> replace(int64_t id, const Dish &dish) = 0;
    virtual bool remove(int64_t id) = 0;
};
```

## Step 1: the seam: point the service at it
<!-- bite: 8f5fb183-7180-4f39-a3c4-f5bd11b1d896 -->

The interface stands; now the service's constructor names it instead of the concrete store.

```cpp
// src/menu/MenuService.h (only the constructor and member types change)
class MenuService
{
public:
    explicit MenuService(IMenuStore &store);
    // list, specials, get, create, change, remove: unchanged from lesson 006

private:
    IMenuStore &store_;
};
```

The service now asks for five operations, not for `MenuStore`. The seed, the lock and the next id stay exactly where [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]] put them, behind the same class name — the interface is a doorway added to the store's room, not a new room.

**Done when** `IMenuStore` exists with its five pure virtuals, `MenuStore` implements it, `MenuService` depends on the interface, and every answer from [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s curl set still arrives unchanged.

## Step 2: the holder, built in the composition root
<!-- bite: 7f77fa18-508c-42e0-a3c3-8675d34ac3bb -->

Create `src/shared/AppServices.h` — one struct owning the two process-long objects, plus the install-once pointer the controller reads. The member order is the construction order: the store must exist before the service takes its reference, so the store is declared first and the service's constructor runs second, in declaration order:

```cpp
// src/shared/AppServices.h
#pragma once

#include "menu/MenuService.h"
#include "menu/MenuStore.h"

namespace shared {

struct AppServices
{
    MenuStore store;
    MenuService service;

    AppServices() : service(store)
    {
    }
};

// The one installed instance, set by main() before run() and read by controllers.
// Deliberately a plain pointer with no other doors: unset means the root forgot,
// and the controller's first use fails loudly instead of building a second menu.
inline AppServices *installed = nullptr;

inline void installAppServices(AppServices &services)
{
    installed = &services;
}

inline AppServices &appServices()
{
    return *installed;
}

}  // namespace shared
```

## Step 2: the root builds and installs it
<!-- bite: d0469ce2-1c05-4e8a-a1aa-88d3568ceebc -->

The holder header stands; now the composition root builds one instance and installs it before any filter line.

Now the root. In `src/main.cpp`, before the filter registrations and well before `run()`, build one `AppServices` on the stack of `main` itself — that stack frame lives as long as the server runs, which is exactly the lifetime the holder promises — and install it:

```cpp
// src/main.cpp (top of main(), before the addFilter lines)
#include "shared/AppServices.h"

int main()
{
    shared::AppServices services;
    shared::installAppServices(services);

    drogon::app().addFilter<LoggerFilter>();
    drogon::app().addFilter<StaffGuardFilter>();
    // ... the two root handlers, the listener lines and run(), exactly as lesson 006
}
```

Two constructions happened inside those two lines — the struct's store member, then its service member over that store — both in the root, in the open, before any filter, handler or listener line. There is no loose store or service beside the holder: [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s accessor built its pair inside the controller file, and that pair is gone.

**Done when** `main.cpp` builds and installs one `AppServices` before `run()`, contains no loose store or service construction, and the program still starts and answers the root routes.

## Step 3: the controller reads the holder
<!-- bite: 18b428b8-0b30-4e5c-aae1-076e54092477 -->

Delete the `menuService()` accessor from `MenuController.cpp` wholesale — all six handlers already call a free function named `menuService()`, so replace the accessor's body with a one-line forwarder to the holder and no handler body changes at all:

```cpp
// src/menu/MenuController.cpp (the anonymous-namespace seam, replaced)
#include "shared/AppServices.h"

namespace {

// Composition seam, lesson 007: the root built the objects and installed them;
// the controller only reads. No construction lives in this file any more.
MenuService &menuService()
{
    return shared::appServices().service;
}

// availableFilter unchanged from lesson 006

}  // namespace
```

Read what changed and what did not. The handlers' bodies are untouched — [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s translation code stands. What left the file is the decision: which store class, seeded how, shared with whom. That decision now sits in `shared::AppServices`' construction, executed once from `main`. The forwarder is kept as a named seam on purpose: when [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]] swaps the store's chair for Postgres, the change lands in the root's construction, and this line still reads the same.

## Step 3: the test target joins the build
<!-- bite: 8c2eb91b-a563-4439-813f-60fa86f605de -->

The controller reads the holder; the build file now gains the standalone test target beside the app.

Add the test executable to the build file while you are here — the service and store translation units, no Drogon link, because the test in step 4 never touches the framework:

```cmake
add_executable(mama-put-test
    tests/MenuServiceTest.cpp
    src/menu/MenuStore.cpp
    src/menu/MenuService.cpp)
target_include_directories(mama-put-test PRIVATE src)
```

The main target gains no line: both translation units were already in its list from [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]].

**Done when** `grep -c "static MenuStore" src/menu/MenuController.cpp` prints $0$, the app answers [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s whole curl set through the holder, and `CMakeLists.txt` names the test target beside the main one.

## Seeing the wiring
<!-- bite: cd965e22-daf8-41c4-a9e7-852e1b69c49f -->

The graph the root builds: two constructions, one install, and the controller reading downward through the holder to the service and the store.

![The wiring after lesson 007: main builds 1 MenuStore and 1 MenuService and installs them in the holder before run, the controller reads the holder with 6 operations and 0 statics of its own, the service depends on the IMenuStore interface over the store holding 3 seeded dishes with next id 4: 2 constructions and 3 edges in all](../../../images/drogon2-wiring-graph.svg)

## Step 4: a first test with a fake
<!-- bite: 5faa3e44-6fd8-431f-92bf-ad4eda13ae48 -->

The seam pays off immediately, and the test needs no Drogon at all. Create `tests/MenuServiceTest.cpp`: a fake store answering three controlled dishes and refusing the writes it does not implement, the real service constructed over it by hand — plain construction, the holder nowhere in sight — and the specials rule checked against the fake's prices:

```cpp
// tests/MenuServiceTest.cpp
#include "menu/MenuService.h"

#include <cassert>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {

class FakeMenuStore : public IMenuStore
{
public:
    std::vector<Dish> list() const override
    {
        return {{7, "Fake rice", 1400, true},
                {8, "Fake stew", 1600, true},
                {9, "Fake beans", 900, false}};
    }

    std::optional<Dish> get(int64_t id) const override
    {
        for (const auto &dish : list())
        {
            if (dish.id == id)
                return dish;
        }
        return std::nullopt;
    }

    Dish add(const NewDish &) override
    {
        throw std::runtime_error("fake is read-only");
    }

    std::optional<Dish> replace(int64_t, const Dish &) override
    {
        throw std::runtime_error("fake is read-only");
    }

    bool remove(int64_t) override
    {
        throw std::runtime_error("fake is read-only");
    }
};

}  // namespace

int main()
{
    FakeMenuStore fake;
    MenuService svc{fake};

    auto specials = svc.specials();
    assert(specials.size() == 2);
    assert(specials[0].id == 7 && specials[1].id == 9);

    std::cout << "specials over the fake: 2 (dishes 7 and 9)\n";
    return 0;
}
```

## Step 4: build and run the fake test
<!-- bite: 80ef2353-a8ac-4184-af5b-e0345f8a03fb -->

The test file stands; building both targets and running the test target is the check that the seam works.

Build and run it from the build folder: `cmake --build build` builds both targets, then `./build/mama-put-test` should print the specials line and exit $0$. No server starts, no port opens, no holder is installed, and the real store's seed is irrelevant — the test would still pass on a machine where the app's list held entirely different dishes. That independence is the point of the seam. On the authoring machine this file is written-not-run against real Drogon (it links no Drogon at all); the first real build is queued on LIVE entry 172, whose batch-2 items include this target's configure spelling.

**Done when** `mama-put-test` builds, prints the specials line over the fake alone, and exits $0$ — run it where your recorded toolchain builds; the app itself answers exactly as before.

## Seeing the fake test
<!-- bite: c72a7f02-6eb7-4049-80ba-c65a9f2c8230 -->

The test's whole world, pictured: three controlled prices in, the one rule applied, two specials out.

![The fake-store test: FakeMenuStore holds dishes 7, 8 and 9 priced 1400, 1600 and 900 naira, the real MenuService is constructed directly over the fake with no Drogon and no holder, and specials keeps the dishes under 1500, answering dishes 7 and 9 with count 2](../../../images/drogon2-fake-specials.svg)

## Worked example 1: counting constructions and instances
<!-- bite: c861f0da-d2de-4c2e-a6ac-daf38571c5f1 -->

Formula first. Constructions measure what the root builds; instances measure what requests reuse. They are different counts, kept apart on purpose:

$$\text{constructions} = \text{stores built} + \text{services built} \qquad \text{instances for } N \text{ requests} = 1 + 1$$

What we know: the root builds $1$ store and $1$ service, installed once before `run()`; the holder is process-long. What we want: constructions $=?$ and instances after $N = 10$ requests $=?$

$$\begin{aligned}
\text{constructions} &= 1 + 1 &&\text{one store, one service} \\
\text{constructions} &= \mathbf{2} &&\text{two objects in the whole graph} \\
\text{instances} &= 1 + 1 &&\text{the same two, reused at request } 10 \\
\text{instances} &= \mathbf{2} &&\text{not } 10 \text{ services: the holder is process-long} \\
\text{controller statics} &= 1 - 1 &&\text{the accessor's construction left the controller} \\
\text{controller statics} &= \mathbf{0} &&\text{step 3, grep-checked}
\end{aligned}$$

[[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|Lesson 006]]'s accessor also built $2$ objects — the count that changed is *where* the building is decided, not how much is built. A per-request lifetime would have built $10$ services for those $10$ requests; the holder's process-long pair builds $2$ and spends the difference on stronger sharing: one list, one lock, one menu every journey agrees on.

## Worked example 2: the pin after wiring
<!-- bite: 20cac577-de8c-4673-aa1d-8f3326079e5f -->

Count operations the [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] way, over the same declarations:

$$\text{pin} = \sum_{\text{templates}} (\text{operations on that template}) = 1 + 1 + 2 + 1 + 3$$

What we know: `/` carries $1$, `/health` carries $1$, `/menu` carries $2$, `/menu/specials` carries $1$, `/menu/{dishId}` carries $3$. The interface, the holder and the install line declare $0$ method-and-template pairs. What we want: $\text{pin} = ?$

$$\begin{aligned}
\text{pin} &= 1 + 1 + 2 + 1 + 3 &&\text{the five templates, lesson 004's sum} \\
\text{pin} &= 2 + 2 + 1 + 3 &&\text{add the first pair} \\
\text{pin} &= 4 + 1 + 3 &&\text{add the next} \\
\text{pin} &= 5 + 3 &&\text{add the next} \\
\text{pin} &= \mathbf{8} &&\text{eight operations, plus } 0 \text{ from wiring}
\end{aligned}$$

Classification, re-stated so this lesson carries it forward whole: $5$ reads $+$ $3$ writes $= 8$; by success status, $6 \times 200$, $1 \times 201$, $1 \times 204$. A reader who counts the two constructions or the install line into the pin has confused the market handover with the tickets it serves — the same category error as counting filters in [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]], one layer down. File count, for the other column: $12 + 2 = 14$ files, the holder header and the test file.


## Seeing the pin recounted
<!-- bite: 4e2cd8a9-76cb-4fcd-a059-a3d3cc4ee398 -->

The derivation as a picture, so this recount and the steps cannot drift apart.

![The pin re-derived after wiring: templates carry 1 plus 1 plus 2 plus 1 plus 3 operations for a pin of 8, classified 5 reads and 3 writes and 6 answers of 200, 1 of 201 and 1 of 204, with the interface, holder and install line each adding 0 operations](../../../images/drogon2-pin-recount.svg)

## Worked example 3: one request through the graph
<!-- bite: 0847fc5c-bb6d-445a-8e78-12cdc4c0eb61 -->

Trace `GET /menu/2` after wiring, layer by layer:

| Layer | Sees | Decides |
|---|---|---|
| holder | a read request for the service | hand over the one installed service — no construction on this journey |
| controller | the dish id $2$, the holder's service | delegate once; translate the optional |
| service | id $2$ over `IMenuStore` | ask the store, return the dish or absence |
| store | id $2$ | Beans and plantain at $1200$ from the one list, copy out |

Counts at the end: constructions on this journey $0$, dishes in the list $3$ (a read changes nothing), answer $200$ in `data`-less lesson-006 dress — the envelope itself is [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s work, and nothing here prejudges it. The graph was built once at startup; this journey only walked it.

## The C++ in this lesson
<!-- bite: e1dffad2-ed7b-4422-b5d8-9841fabbbe86 -->

1. **Pure virtual functions (`= 0`)**: `virtual std::vector<Dish> list() const = 0;` promises the operation and forbids instantiation of the interface itself. Any class standing in the chair must provide all five, or the compiler refuses it — the seam is checked at compile time, unlike a registration missed in a root block.
2. **`override` on every implementation**: Each `MenuStore` method and each fake method is marked `override`, so a signature drifting from the interface is a compile error at the method, not a silent non-implementation at runtime.
3. **Member declaration order (`MenuStore store; MenuService service;`)**: Members construct in declaration order, always. Declaring the store first is what lets the service's constructor safely take its reference — swap the two lines and the program still compiles and uses an unconstructed store. Order here is a correctness fact.
## The C++ in this lesson: continued
<!-- bite: a38fe45e-78ef-49d0-8edb-66d229e861d4 -->

The last three language points, numbering on from the first half.

4. **`explicit MenuService(IMenuStore &store)`**: [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|Lesson 006]]'s explicit constructor, now over the interface. Implicit conversion into a service stays refused; the reference member `IMenuStore &store_` names the seam type, so the service's header never includes the concrete store's header for its member.
5. **A fake that throws**: `throw std::runtime_error("fake is read-only")` on `add`, `replace` and `remove` turns "the test did not expect a write" into a loud failure instead of a silent wrong answer. A fake should refuse honestly outside its one job.
6. **Plain construction in tests**: `MenuService svc{fake};` builds the same graph the root builds, with the fake at the seam. The holder is a convenience for the running app, never a prerequisite for testing a part — the test target links no Drogon headers at all.

## Common pitfalls and traps
<!-- bite: 4792465c-accb-4e68-91a0-91635bf5b6a4 -->

1. **Forgetting the install line.** The holder pointer starts null; a controller read before `installAppServices` dereferences null on the first request. The root's three lines travel together — build, install, then filters — and a missing install fails loudly at first use, which is the designed behaviour, not a bug to soften with a fallback static.
2. **Swapping the member order in `AppServices`.** Service before store compiles and reads an unconstructed store. Declaration order is construction order; the store line stands first on purpose.
3. **Depending on the concrete store from a new part.** A second feature whose constructor names `MenuStore` cannot be tested over a fake and cannot swap implementations later. New dependencies take `IMenuStore`; the root stays the one place that names the real class.
## Common pitfalls and traps: continued
<!-- bite: 4346b474-9ed6-4512-aa4a-fa45204b930d -->

The remaining pitfalls, numbering on from the first half.

4. **Building per request.** Constructing a service inside a handler gives every request a fresh service — and, if the store construction travels with it, a fresh empty-seeded menu. Build once, at startup; the holder exists precisely so handlers never build.
5. **Counting wiring as operations.** Two constructions and one install are composition, not routes. The pin counts declared pairs: $8$ before wiring, $8$ after, re-derived in worked example 2.
6. **Testing through the holder when the seam suffices.** Reading the installed service in a unit test couples the test to root order for no gain. Construct over the fake directly; reserve holder tests for the wiring itself.

## Check your understanding
<!-- bite: 22865136-8c3d-49ca-9582-d2b7d69b3333 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b4c6f3f7" -->
   Which files may name the concrete `MenuStore` class after wiring (tests aside)?

   - [ ] `MenuController.cpp`, beside the holder read
   - [x] `src/shared/AppServices.h` and `src/main.cpp`'s root block — the construction sites
   - [ ] Any file that needs dishes

   <details><summary>Answer</summary>

   The construction sites only. The controller reads the holder's service; the service depends on the interface; deciding which real class stands in the chair is the root's whole job.

   </details>

2. <!-- q: exact id="71b322e7" answer="2" -->
   The root builds $1$ store and $1$ service, installed once. How many constructions in total?

   <details><summary>Answer</summary>

   $1 + 1 = 2$ constructions before `run()`, reused by every request after it.

   </details>

3. <!-- q: gap id="65944669" answers="override" -->
   A fake store method whose signature drifts from `IMenuStore` is caught at compile time by marking it `___`.

   <details><summary>Answer</summary>

   `override`. Without it the drifted method simply is not an implementation, and the missing pure virtual is discovered later and worse.

   </details>

4. <!-- q: mcq id="ddcd6784" -->
   `main.cpp` builds and installs the holder, but the install line is deleted by accident. What happens on the first menu request?

   - [ ] A fresh store is built on the spot as a fallback
   - [x] The holder read dereferences a null pointer — the designed loud failure
   - [ ] Nothing: the controller rebuilds its old static

   <details><summary>Answer</summary>

   The second. The holder starts null on purpose; there is no fallback construction anywhere, so the omission surfaces at first use instead of silently forking the menu.

   </details>

5. <!-- q: open id="d1ced896" -->
   Why does `AppServices` declare the store member before the service member?

   <details><summary>Answer</summary>

   Members construct in declaration order. The service's constructor takes the store by reference, so the store must already exist when that constructor runs — declaring the service first would leave it holding a reference to an unconstructed store.

   </details>

6. <!-- q: exact id="14e36c70" answer="8" -->
   After wiring, the templates still carry $1$, $1$, $2$, $1$ and $3$ operations, and wiring declares $0$ pairs. What is the pin?

   <details><summary>Answer</summary>

   $1 + 1 + 2 + 1 + 3 = 8$ operations, $5$ reads and $3$ writes. Constructions are composition, not operations.

   </details>

## Check your understanding: worked problems
<!-- bite: 215fc6bd-c346-4987-8fa3-1b552cd18c56 -->

1. <!-- q: exact id="bd304a03" answer="2" -->
   A holder-built service answers $10$ requests. How many `MenuStore` instances does the program hold across all $10$?

   <details><summary>Answer</summary>

   $1$. Process-long means one for the app's life — the $1$ in worked example 1's count, whatever the request total.

   </details>

2. <!-- q: exact id="4ba2e755" answer="14" -->
   [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|Lesson 006]] ended at $12$ files. The holder header and the test file join it. What is the file count now?

   <details><summary>Answer</summary>

   $12 + 2 = 14$ files, beside $8$ operations. The two counts answer different questions.

   </details>

3. <!-- q: open id="3dada151" -->
   A test needs `specials()` over dishes priced $2000$ and $700$ only. Name the seam, the fake's answer, and the expected result.

   <details><summary>Answer</summary>

   The seam is the `IMenuStore` constructor parameter. The fake's `list()` returns the two controlled dishes and its writes throw. Expected: specials keeps only the $700$ dish — $700 < 1500$ true, $2000 < 1500$ false — count $1$, with no holder built and no Drogon linked.

   </details>

4. <!-- q: mcq id="3b8f1f21" -->
   The test target links `MenuStore.cpp` and `MenuService.cpp` but no Drogon library. Why does that link succeed?

   - [ ] Drogon is header-only for this target
   - [x] The service and store layers contain no Drogon vocabulary — that is [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s boundary, spent here
   - [ ] The linker ignores missing libraries

   <details><summary>Answer</summary>

   The service and store speak plain C++ values only, so their translation units compile and link without the framework. The controller is the only layer that needs Drogon, and the test never builds it.

   </details>

## Practice — independent task
<!-- bite: 17f17fb2-6800-4d95-95c3-042f84b8a832 -->

1. Delete the install line, rebuild, and make one menu request against the running app. Record exactly what your recorded Drogon package does — the failure is the designed lesson, and your notes should say which line's absence caused it.
2. Restore the install line. Add a second assertion to the test over a differently priced fake: dishes at $1500$, $1499$ and $1501$ naira. State the expected specials ids before running.

**Done when** the deleted-install failure is recorded in your notes, the install line is restored, both test assertions pass with no server started for the test, and the pin re-derives to $8$ with files at $14$.

## Your project so far
<!-- bite: 65719b10-a240-4e04-8156-aead99b3b88e -->

```text
mama-put-api/
├── CMakeLists.txt              ← builds the app and the Drogon-free test target
├── DECISION-cpp.md             ← lesson 003's decision paragraph, unchanged
└── src/
    ├── main.cpp                ← composition root: builds + installs the holder, filters, handlers, run()
    ├── filters/
    │   └── RequestFilters.h    ← LoggerFilter, StaffGuardFilter (header-only, unchanged)
    ├── shared/
    │   ├── Responses.h         ← dishJson, dishListJson, dishNotFound, jsonError
    │   └── AppServices.h       ← NEW: the holder — 1 store, 1 service, installAppServices
    └── menu/
        ├── Dish.h              ← Dish, NewDish, DishChanges (plain shapes, no framework)
        ├── MenuStore.h         ← IMenuStore plus MenuStore behind it: list, next id, lock
        ├── MenuStore.cpp
        ├── MenuService.h       ← the rules, now over IMenuStore: no HTTP vocabulary
        ├── MenuService.cpp
        ├── MenuController.h    ← the macro list: 6 operations declared
        └── MenuController.cpp  ← translation only; reads the holder, builds nothing
└── tests/
    └── MenuServiceTest.cpp     ← NEW: FakeMenuStore plus the specials check, no server
```

Fourteen files on the main track, $8$ operations pinned, $2$ constructions in the root and $0$ in the controller. The fake test proves the service layer stands alone — which is exactly the layer the next lesson now guards at the door.

## Tradeoffs, limits and extensions
<!-- bite: d6de6c21-fc0f-4459-9886-6306b32756d5 -->

Hand wiring with a holder was chosen over a container in the ASP.NET sibling's style because the controller macro list leaves no handler-parameter seam in the chosen shape, at the cost of one named accessor however explicit its install site — a cost stated rather than hidden, and queued for the first live compile to confirm the framework's controller lifetime matches it. The interface seam costs one extra type in the menu feature and buys the fake test plus the repository swap [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]] will perform by changing the root's construction, not the service. Process-long objects spend shared state deliberately: one list under one lock is the invariant every journey must agree on, and [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|lesson 013]]'s database is what finally makes disagreeing copies impossible rather than merely unbuilt.

## Before moving on
<!-- bite: f7152b04-ebfe-4058-9942-c1259feab06f -->

The root now builds instead of the controller grabbing, the service is testable over a fake with nothing else started, and both counts are re-derived: **$2$ constructions, $14$ files, pin still $8$.**

But wiring made the inside of the app clean while the door still stands open. A `POST /menu` with no name and a price of `"free"` still creates a dish, because [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s handler reads whatever the body holds. Describing good input — and parsing it by hand, in C++ clothes — is next.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|008 — Input Validation 1: Describing Good Input]]. Hand-written descriptions of good input, stripped unknown fields, coerced query text, and one parse giving one trusted shape.

## Related
<!-- bite: 28a4cd80-248c-4643-834f-dc63ae8c3c78 -->

- [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|006 — Structuring a Drogon App]] — the accessor-static seam this lesson replaces
- [[backend/frameworks/aspnet-core/02-the-core-backend/007-wiring-dependencies|Wiring Dependencies in ASP.NET Core]] — the same seam found by a built-in container
- [[backend/frameworks/express/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies in Express]] — the same graph wired by hand with factories

## About this lesson
<!-- bite: 0bdd28d1-c173-4880-90da-a08e49ac6c9e -->

- **Not run against real Drogon yet:** every C++ file printed here was checked in scratch against hand-written fake Drogon headers in batch 1's exercise where the same shapes already stood (the controller handlers, the store and service bodies), and the new shapes of this batch — the `IMenuStore` interface with its overrides, the `AppServices` holder and its install-once pointer, the controller's holder read in place of a framework-instantiated constructor argument, and the standalone test target's configure spelling — are modelled in `scripts/diagrams/drogon_batch2.py` (constructions $2$, controller statics $1 - 1 = 0$, fake specials $[7, 9]$, pin $8$, files $12 + 2 = 14$), asserted there before drawing, not observed framework behaviour. First real compile, including whether the framework-created controller's lifetime matches the holder's process-long promise, is LIVE entry 172, the same entry batch 1 referenced, extended with this batch's items.
- **Level:** Beginner. Part of [[backend/frameworks/drogon/index|Drogon]]: building parts from their dependencies, the composition root, and a first test with a fake.
- **Sources:** this stub's topic list (building parts from their dependencies, a composition root, a first test with a fake), [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s layered state and its labelled `menuService()` seam, and the Express and ASP.NET Core wiring lessons read for this batch — with the Drogon divergence pinned in the open: hand wiring through an installed holder, against Express's factories and ASP.NET Core's container, because the macro-list controller offers no injection seam in the chosen shape.
