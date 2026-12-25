---
id: 0184ebb8-85ac-4a73-a3dd-a2500b7434a0
---

# Structuring a Drogon App

**Structuring a Drogon app means splitting one program into a composition root, controllers that speak HTTP, services that hold the rules and stores that hold the data, so each file changes for one reason.**

## Before you start
<!-- bite: 96cec1d0-85f9-46e8-a5d3-1174c5be7236 -->

You should already have [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s chain running: eight operations pinned at $8$, writes refused without the staff key, and the three answer doors named.

After this lesson you will be able to:

1. Split the menu into feature files: shapes, store, service, controller, plus one shared responses header.
2. Read a request's journey through the layers on paper before running it.
3. Say where the app is built and where the server starts, and count the lines on each side of that line.
4. Recount files and operations after the refactor, and audit that no HTTP vocabulary leaked into the service or the store.

## What structuring is
<!-- bite: 076e98b1-6629-475a-b6ae-f5f0e585e304 -->

**Structuring is deciding which file owns which knowledge, so a change lands in exactly one place.** The controller owns HTTP knowledge: methods, paths, headers, statuses, JSON in and out. The service owns the menu's rules: what "specials" means, how a patch merges, which absence is a 404-shaped fact. The store owns the dishes themselves: the list, the next id, and the lock that makes sharing it safe. The composition root (`main.cpp`) owns assembly: filters registered, root handlers registered, listener named, server started — in that order, all before `run()`.

The discipline that makes the split worth drawing: **HTTP vocabulary stops at the controller.** Below it, no `HttpRequestPtr`, no status constants, no JSON — the service returns dishes and `std::optional` absences, and the controller translates. [[backend/frameworks/drogon/02-the-core-backend/004-routing|Lesson 004]]'s one file knew everything; after this lesson each file knows one thing, and the worked examples recount the cost of proving it: files grow, operations do not move.

## Think of it like this
<!-- bite: e2a22940-5475-4d67-a879-c4cdb422df53 -->

Think of a restaurant kitchen divided by station. The pass window is where orders arrive and finished plates leave — that is the controller, speaking the dining room's language. Behind it, the grill station decides how each order is actually cooked — the service, speaking only about food. The cold room holds the ingredients, labelled and locked — the store. Nobody at the grill takes orders from the dining room directly, and nobody in the cold room decides what is on the menu.

**Where the analogy stops working.** Stations in a kitchen hand plates across a counter in one direction. Code layers hand *values* both ways, and the boundary that matters is vocabulary, not direction: the moment the grill station starts quoting dining-room prices, the stations have merged again. The grep audit in step 5 is how you check the stations stayed separate — in code, the check is mechanical.

## Where we stopped
<!-- bite: 71ec7976-7df5-4648-992b-2dbf11c054c5 -->

Remember [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]? The chain refused strangers' writes and logged every matched request. Look at the project with fresh eyes:

1. `MenuController.cpp` holds the seed list, the next id, six handlers, the filter rules' neighbours and every JSON shape — one file, four jobs.
2. `main.cpp` holds assembly and the two root handlers, which is fine, and will stay fine.
3. The store is a function-local static with no lock, shared by whichever event loops call it.

Three smells, one remedy each: the store gets its own files and a lock, the rules move down into a service, and the controller shrinks to translation. [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|Lesson 007]] then replaces the one remaining smell — where the service object itself comes from.

## Terms used in structuring
<!-- bite: 2aeda4ca-301e-47df-a23f-0eef88cae0ab -->

1. **Feature folder**: A folder owning one slice of the domain — `src/menu/` here — holding that slice's shapes, store, service and controller together. Features, not layers, are the top-level cut, so a new feature (orders, in the practice) arrives as a new folder rather than edits everywhere.
2. **Controller**: The HTTP-speaking layer: route declarations, request reading, response building, status codes. It delegates every rule downward and owns no rule itself.
3. **Service**: The rules layer: specials means under 1500, a patch merges only sent fields, an absent dish is an absence. It speaks in plain C++ values — dishes, optionals, booleans — and never in HTTP.
4. **Store (repository)**: The data layer: the list itself, the next id, the lock. It copies values out and takes values in, so no caller ever holds the list itself.
5. **Composition root**: Where objects are assembled and wired before the server starts — here, `main.cpp`'s registrations plus the listener lines. Everything the running app *is* gets decided there and in the one service accessor (step 3, replaced properly in [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]]).
6. **App versus server**: The built app is everything registered before `run()`; the server is the listening process `run()` starts. Code before `run()` can be read and checked without a port; code after it never executes until the process ends.

## Step 1: the shapes and the store
<!-- bite: f6c0be0d-b8a9-4619-b2a8-1f6738341da6 -->

Create `src/menu/Dish.h` (the data shapes, plain C++ with no framework include at all) and the store pair. Note the patch shape: three `has*` flags beside the values, because the service must tell "field not sent" from "field sent" — the membership test that [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] did against the JSON body now happens in the controller, once, and arrives here as data:

```cpp
// src/menu/Dish.h
#pragma once

#include <cstdint>
#include <string>

struct Dish
{
    int64_t id;
    std::string name;
    int priceNaira;
    bool available;
};

struct NewDish
{
    std::string name;
    int priceNaira;
};

struct DishChanges
{
    bool hasName = false;
    std::string name;
    bool hasPrice = false;
    int priceNaira = 0;
    bool hasAvailable = false;
    bool available = false;
};
```

```cpp
// src/menu/MenuStore.h
#pragma once

#include "menu/Dish.h"

#include <cstdint>
#include <mutex>
#include <optional>
#include <vector>

class MenuStore
{
public:
    MenuStore();

    std::vector<Dish> list() const;
    std::optional<Dish> get(int64_t id) const;
    Dish add(const NewDish &input);
    std::optional<Dish> replace(int64_t id, const Dish &dish);
    bool remove(int64_t id);

private:
    mutable std::mutex mutex_;
    std::vector<Dish> dishes_;
    int64_t nextId_ = 4;
};
```

```cpp
// src/menu/MenuStore.cpp
#include "menu/MenuStore.h"

MenuStore::MenuStore()
    : dishes_{{1, "Jollof rice", 1500, true},
              {2, "Beans and plantain", 1200, true},
              {3, "Pounded yam and egusi", 2500, false}}
{
}

std::vector<Dish> MenuStore::list() const
{
    std::lock_guard<std::mutex> lock(mutex_);
    return dishes_;  // a copy leaves; the list itself never does
}

std::optional<Dish> MenuStore::get(int64_t id) const
{
    std::lock_guard<std::mutex> lock(mutex_);
    for (const auto &dish : dishes_)
    {
        if (dish.id == id)
            return dish;
    }
    return std::nullopt;
}

Dish MenuStore::add(const NewDish &input)
{
    std::lock_guard<std::mutex> lock(mutex_);
    Dish dish{nextId_, input.name, input.priceNaira, true};
    ++nextId_;
    dishes_.push_back(dish);
    return dish;
}

std::optional<Dish> MenuStore::replace(int64_t id, const Dish &dish)
{
    std::lock_guard<std::mutex> lock(mutex_);
    for (auto &held : dishes_)
    {
        if (held.id == id)
        {
            held = dish;
            return held;
        }
    }
    return std::nullopt;
}

bool MenuStore::remove(int64_t id)
{
    std::lock_guard<std::mutex> lock(mutex_);
    for (size_t i = 0; i < dishes_.size(); ++i)
    {
        if (dishes_[i].id == id)
        {
            dishes_.erase(dishes_.begin() + static_cast<long>(i));
            return true;
        }
    }
    return false;
}
```

Every method locks, copies out, and touches nothing outside the class. That is the whole store contract, and it is also why the seed lives in the constructor now instead of a function-local static: the object's lifetime is the list's lifetime, owned in one visible place.

**Done when** the three files exist, the store compiles as part of the project (add its `.cpp` to the build in step 4), and you can say what `list()` hands out: a copy, never the list.

## Step 2: the service, holding the rules
<!-- bite: e97dd063-b99c-4bde-8c6d-e5f3332ddfd1 -->

Create the service pair. Every rule from [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] lives here now, stated over plain values: the available filter takes a `std::optional<bool>` (no query text below this line), specials is the under-1500 test, and a patch merges only the fields whose `has*` flag is set, then writes the result back through the store:

```cpp
// src/menu/MenuService.h
#pragma once

#include "menu/Dish.h"
#include "menu/MenuStore.h"

#include <cstdint>
#include <optional>
#include <vector>

class MenuService
{
public:
    explicit MenuService(MenuStore &store);

    std::vector<Dish> list(std::optional<bool> available) const;
    std::vector<Dish> specials() const;
    std::optional<Dish> get(int64_t id) const;
    Dish create(const NewDish &input);
    std::optional<Dish> change(int64_t id, const DishChanges &input);
    bool remove(int64_t id);

private:
    MenuStore &store_;
};
```

```cpp
// src/menu/MenuService.cpp
#include "menu/MenuService.h"

MenuService::MenuService(MenuStore &store) : store_(store)
{
}

std::vector<Dish> MenuService::list(std::optional<bool> available) const
{
    std::vector<Dish> kept;
    for (const auto &dish : store_.list())
    {
        if (available.has_value() && dish.available != available.value())
            continue;
        kept.push_back(dish);
    }
    return kept;
}

std::vector<Dish> MenuService::specials() const
{
    std::vector<Dish> kept;
    for (const auto &dish : store_.list())
    {
        if (dish.priceNaira < 1500)
            kept.push_back(dish);
    }
    return kept;
}

std::optional<Dish> MenuService::get(int64_t id) const
{
    return store_.get(id);
}

Dish MenuService::create(const NewDish &input)
{
    return store_.add(input);
}

std::optional<Dish> MenuService::change(int64_t id, const DishChanges &input)
{
    auto dish = store_.get(id);
    if (!dish.has_value())
        return std::nullopt;
    if (input.hasName)
        dish->name = input.name;
    if (input.hasPrice)
        dish->priceNaira = input.priceNaira;
    if (input.hasAvailable)
        dish->available = input.available;
    return store_.replace(id, dish.value());
}

bool MenuService::remove(int64_t id)
{
    return store_.remove(id);
}
```

Absence travels as `std::nullopt` — the service never invents a status code for a missing dish. Translating "no such dish" into a 404 body is the controller's vocabulary, and it happens in exactly one place (step 3's shared helper), which is the audit step 5 will run.

**Done when** the service pair exists, contains no `drogon::` text anywhere, and you can state all three rules it owns: the filter, the specials boundary, the patch merge.

## Step 3: the thin controller, and the shared responses
<!-- bite: 139e7f65-bc44-476c-81be-e617feca1673 -->

Create `src/shared/Responses.h` — the two translations every handler needs, written once: dish to JSON, absence to a 404. Then replace `MenuController.cpp` wholesale with the thin version. The header keeps [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s macro list and declarations unchanged (the routes did not move); only the bodies shrink to delegation:

```cpp
// src/shared/Responses.h
#pragma once

#include <drogon/drogon.h>

#include "menu/Dish.h"

#include <string>
#include <vector>

namespace shared {

inline Json::Value dishJson(const Dish &dish)
{
    Json::Value json;
    json["id"] = dish.id;
    json["name"] = dish.name;
    json["priceNaira"] = dish.priceNaira;
    json["available"] = dish.available;
    return json;
}

inline Json::Value dishListJson(const std::vector<Dish> &dishes)
{
    Json::Value json{Json::arrayValue};
    for (const auto &dish : dishes)
        json.append(dishJson(dish));
    return json;
}

inline drogon::HttpResponsePtr dishNotFound()
{
    Json::Value json;
    json["error"] = "Dish not found";
    auto resp = drogon::HttpResponse::newHttpJsonResponse(json);
    resp->setStatusCode(drogon::k404NotFound);
    return resp;
}

inline drogon::HttpResponsePtr jsonError(drogon::HttpStatusCode status,
                                         const std::string &message)
{
    Json::Value json;
    json["error"] = message;
    auto resp = drogon::HttpResponse::newHttpJsonResponse(json);
    resp->setStatusCode(status);
    return resp;
}

}  // namespace shared
```

```cpp
// src/menu/MenuController.cpp (replaces lesson 004's file)
#include "menu/MenuController.h"

#include "menu/MenuService.h"
#include "shared/Responses.h"

#include <optional>
#include <string>

namespace {

// Composition seam, replaced properly in lesson 007: one store, one service,
// process-long-lived. The controller does not construct its own rules.
MenuService &menuService()
{
    static MenuStore store;
    static MenuService service{store};
    return service;
}

std::optional<bool> availableFilter(const drogon::HttpRequestPtr &req)
{
    const std::string text = req->getParameter("available");
    if (text == "true")
        return true;
    if (text == "false")
        return false;
    return std::nullopt;  // absent or unrecognised: unfiltered (lesson 008's hole)
}

}  // namespace

drogon::Task<> MenuController::listMenu(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback)
{
    auto dishes = menuService().list(availableFilter(req));
    callback(drogon::HttpResponse::newHttpJsonResponse(shared::dishListJson(dishes)));
    co_return;
}

drogon::Task<> MenuController::listSpecials(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback)
{
    auto dishes = menuService().specials();
    callback(drogon::HttpResponse::newHttpJsonResponse(shared::dishListJson(dishes)));
    co_return;
}

drogon::Task<> MenuController::getDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback,
    int64_t dishId)
{
    auto dish = menuService().get(dishId);
    if (!dish.has_value())
    {
        callback(shared::dishNotFound());
        co_return;
    }
    callback(drogon::HttpResponse::newHttpJsonResponse(shared::dishJson(dish.value())));
    co_return;
}

drogon::Task<> MenuController::createDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback)
{
    auto body = req->getJsonObject();
    if (!body)
    {
        callback(shared::jsonError(drogon::k400BadRequest,
                                    "Request body must be a JSON object"));
        co_return;
    }
    NewDish input{(*body)["name"].asString(),
                  static_cast<int>((*body)["priceNaira"].asInt64())};
    Dish dish = menuService().create(input);
    auto resp = drogon::HttpResponse::newHttpJsonResponse(shared::dishJson(dish));
    resp->setStatusCode(drogon::k201Created);
    resp->addHeader("Location", "/menu/" + std::to_string(dish.id));
    callback(resp);
    co_return;
}

drogon::Task<> MenuController::changeDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback,
    int64_t dishId)
{
    auto body = req->getJsonObject();
    if (!body)
    {
        callback(shared::jsonError(drogon::k400BadRequest,
                                    "Request body must be a JSON object"));
        co_return;
    }
    DishChanges input;
    if (body->isMember("name"))
    {
        input.hasName = true;
        input.name = (*body)["name"].asString();
    }
    if (body->isMember("priceNaira"))
    {
        input.hasPrice = true;
        input.priceNaira = static_cast<int>((*body)["priceNaira"].asInt64());
    }
    if (body->isMember("available"))
    {
        input.hasAvailable = true;
        input.available = (*body)["available"].asBool();
    }
    auto dish = menuService().change(dishId, input);
    if (!dish.has_value())
    {
        callback(shared::dishNotFound());
        co_return;
    }
    callback(drogon::HttpResponse::newHttpJsonResponse(shared::dishJson(dish.value())));
    co_return;
}

drogon::Task<> MenuController::removeDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback,
    int64_t dishId)
{
    if (!menuService().remove(dishId))
    {
        callback(shared::dishNotFound());
        co_return;
    }
    auto resp = drogon::HttpResponse::newHttpResponse();
    resp->setStatusCode(drogon::k204NoContent);
    callback(resp);
    co_return;
}
```

Read one handler end to end (`changeDish` is the longest): read the body into a plain shape, call the service once, translate the optional, answer. That is the controller's whole job, six times. The `menuService()` accessor at the top is a labelled smell — a process-wide static seam, exactly what [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]]'s composition root replaces with explicit wiring. It is kept visible here so the replacement has something honest to replace.

**Done when** the shared header and the new controller file exist, [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s handler-thick implementation is gone, and you can trace `changeDish`'s one service call from body shape to answer.

## Step 4: the composition root, and the final build file
<!-- bite: 3ecccef7-57ca-4a51-8b72-28c2d1d0fbd4 -->

Replace `src/main.cpp` with the assembled program — filters first (logger, then guard, [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s order), then the two root handlers, then the listener lines, then `run()`. Replace `CMakeLists.txt` with the version below, which adds the two new translation units and puts `src/` on the include path so `"menu/..."`, `"filters/..."` and `"shared/..."` resolve (the header-only files need no build line):

```cpp
// src/main.cpp
#include <drogon/drogon.h>

#include "filters/RequestFilters.h"

#include <functional>

int main()
{
    drogon::app().addFilter<LoggerFilter>();
    drogon::app().addFilter<StaffGuardFilter>();

    drogon::app().registerHandler(
        "/",
        [](const drogon::HttpRequestPtr &req,
           std::function<void(const drogon::HttpResponsePtr &)> &&callback) {
            auto resp = drogon::HttpResponse::newHttpResponse();
            resp->setStatusCode(drogon::k200OK);
            resp->setBody("Mama Put is open!");
            callback(resp);
        });
    drogon::app().registerHandler(
        "/health",
        [](const drogon::HttpRequestPtr &req,
           std::function<void(const drogon::HttpResponsePtr &)> &&callback) {
            auto resp = drogon::HttpResponse::newHttpResponse();
            resp->setStatusCode(drogon::k200OK);
            resp->setBody("ok");
            callback(resp);
        });

    drogon::app()
        .addListener("0.0.0.0", 8080)
        .setThreadNum(0)  // 0 = one event loop per CPU core
        .run();
    return 0;
}
```

```cmake
# CMakeLists.txt (final form for this batch; carry over the floor line you added
# in lesson 001 -- newer CMake refuses to configure without one)
project(mama-put-api LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Drogon CONFIG REQUIRED)

add_executable(mama-put-api
    src/main.cpp
    src/menu/MenuController.cpp
    src/menu/MenuStore.cpp
    src/menu/MenuService.cpp)
target_include_directories(mama-put-api PRIVATE src)
target_link_libraries(mama-put-api PRIVATE Drogon::Drogon)
```

Build, run, and re-run [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s whole curl set — with the staff key now required on writes, because [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s guard is part of the assembled app:

```bash
cmake --build build
./build/mama-put-api
# second terminal:
curl http://localhost:8080/menu
curl "http://localhost:8080/menu?available=false"
curl http://localhost:8080/menu/specials
curl -i -X POST http://localhost:8080/menu -H "X-Staff-Key: demo-staff-key" \
  -H "Content-Type: application/json" -d '{"name":"Ofada rice","priceNaira":2000}'
curl -X PATCH http://localhost:8080/menu/2 -H "X-Staff-Key: demo-staff-key" \
  -H "Content-Type: application/json" -d '{"priceNaira":1400}'
curl -i -X DELETE http://localhost:8080/menu/3 -H "X-Staff-Key: demo-staff-key"
```

**Done when** every answer matches [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s set (counts $3/2/1$ on the reads, 201 with `Location` on the create, the merge on PATCH, 204 on DELETE), now arriving through the layers and the chain together.

## Step 5: recount both numbers, and audit the boundary
<!-- bite: bd3fee86-8523-475e-9f8f-322b1d6e91d9 -->

A refactor must prove it changed shape without changing behaviour. Two recounts and one grep:

```bash
grep -c "ADD_METHOD_TO" src/menu/MenuController.h
grep -c "registerHandler" src/main.cpp
grep -n "drogon::" src/menu/MenuService.cpp src/menu/MenuStore.cpp src/menu/Dish.h || echo "clean"
grep -n "HttpRequestPtr\|HttpResponsePtr\|Json::" src/menu/MenuService.* src/menu/MenuStore.* || echo "clean"
```

Predict before running: $6$ macro declarations plus $2$ handler registrations $= 8$ operations — the pin, unchanged by moving the code. The greps should print nothing (the `|| echo` fires): below the controller, HTTP vocabulary count is $0$. If a grep hits, the layer boundary leaked and the fix belongs in the file that hit, not in the audit.

**Done when** the operation recount reads $6 + 2 = 8$, both vocabulary greps come back clean, and your notes state the file count from worked example 1 beside the operation count.

## Seeing the layers
<!-- bite: 4df4249b-5eff-4fd6-982a-4eddb29c73e9 -->

The menu feature as a picture: each layer delegating downward, the store at the bottom holding the seeded dishes behind its lock.

![The menu feature in layers: MenuController declaring 6 operations and speaking HTTP, MenuService holding the rules (specials under 1500, the available filter, the patch merge), and MenuStore holding 3 seeded dishes with next id 4 and copies out under a lock](../../../images/drogon1-layers.svg)

## Worked example 1: recounting after the refactor
<!-- bite: 26038672-ec0a-4844-9aa5-4234bb68236f -->

Formula first. Two different counts, kept apart on purpose — files measure shape, operations measure the contract:

$$\text{files} = \sum_{\text{groups}} (\text{files in that group}) \qquad \text{pin} = \sum_{\text{templates}} (\text{operations on that template})$$

What we know: root group $3$ (`CMakeLists.txt`, `DECISION-cpp.md`, `src/main.cpp`), menu group $7$ (`Dish.h`, store pair, service pair, controller pair), filters $1$, shared $1$. Operations by template: $1 + 1 + 2 + 1 + 3$. What we want: $\text{files} = ?$ and $\text{pin} = ?$

$$\begin{aligned}
\text{files} &= 3 + 7 + 1 + 1 &&\text{the four groups} \\
\text{files} &= 10 + 1 + 1 &&\text{add the first pair} \\
\text{files} &= 11 + 1 &&\text{add the next} \\
\text{files} &= \mathbf{12} &&\text{twelve files, one more than the code-only count of eleven} \\
\text{pin} &= 1 + 1 + 2 + 1 + 3 = \mathbf{8} &&\text{lesson 004's sum, recomputed}
\end{aligned}$$

The cross-check that matters: the file count moved ($6 \rightarrow 12$ paths in the tree) while the pin did not ($8 \rightarrow 8$). A refactor whose pin moved changed behaviour, whatever its author intended — the two counts together are how you prove otherwise.

## Worked example 2: one PATCH through the layers
<!-- bite: 6fd8cc61-8982-4f34-be63-011e59b6c384 -->

`PATCH /menu/2` with `{"priceNaira":1400}` and the staff key. Trace the value, layer by layer:

| Layer | Sees | Decides |
|---|---|---|
| chain | method PATCH + path `/menu/2` + key header | pass on (guard satisfied) |
| controller | body JSON, `isMember("priceNaira")` true, name absent | `DishChanges{hasPrice=true, 1400}`; name flag stays false |
| service | the changes shape and dish $2$ at $1200$ | merge: price becomes $1400$, name untouched |
| store | the merged dish | replace in place under the lock, copy out |

Counts at the end: price $1200 \rightarrow 1400$ (one field changed), name "Beans and plantain" (unchanged), list length $3$ (unchanged), answer $200$ with the merged dish. Each layer touched exactly its own knowledge — the controller knew membership, the service knew merging, the store knew the list — and no layer needed to know another's.

## Worked example 3: app versus server, counted
<!-- bite: f4ca6206-f23e-45fa-a641-0f9783bd122f -->

Count the statements in `main.cpp` on each side of `run()`:

| Side | Statements | Count |
|---|---|---|
| Before `run()` (the app is built) | $2$ filter registrations $+$ $2$ handler registrations | $2 + 2 = 4$ |
| At `run()` (the server starts) | the listener call chain | $1$ |
| After `run()` | `return 0` — reached only when the server stops | $1$ |

The controller's $6$ operations are declared by the macro list in its header, registered by the framework when the program links — part of "the app" even though no line in `main` names them, which is why the operation audit in step 5 greps the header instead of trusting `main`. Total accounted: $4$ assembly lines $+$ $6$ declared operations $= 10$ declarations, of which the pin counts the $6 + 2$ operations and the filters count $0$ — the same numbers as [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] and [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]], now visible as a shape.

## Seeing app and server apart
<!-- bite: 581f8421-69cc-4e32-9791-e1d249ff65e4 -->

The built app and the started server as a picture: everything before `run()` happens with no port open; `run()` alone listens.

![Building the app and starting the server as different steps: 4 registration lines before run (2 filters and the / and /health handlers) build what the app will do, the controller macro list declares 6 more operations, and run alone starts listening, with no run meaning no listener](../../../images/drogon1-app-vs-server.svg)

## Worked example 4: what copy-out buys
<!-- bite: 18247c49-3414-449e-8255-2cb86dcdbc4c -->

The store's `list()` returns a copy. Predict, then check the counts in a scratch-main of your own (the next lesson's test does this properly):

| Act | Calls `list()` | Store's own dishes |
|---|---|---|
| Fresh store | — | $3$ |
| Caller sorts and clears its copy | $1$ | $3$ |
| Caller pushes a fake dish into its copy | $1$ | $3$ |
| Next real `list()` | $1$ | $3$, ids $[1, 2, 3]$ |

Copy-out costs a copy per call — $3$ dishes today, real money at $500{,}000$ rows, which is the data lessons' problem to price — and buys the invariant that no caller can mutate the store except through its five methods. The pin does not feel it; the thread story does, and [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s unlocked static is precisely what this replaces.

## The C++ in this lesson
<!-- bite: 1f969634-6a1a-4f6c-966a-3d80ee4c4bf2 -->

1. **`std::lock_guard<std::mutex>`**: RAII for locks — the constructor locks, the destructor unlocks, on every return path including exceptions. Every store method is one guard long; there is no unlock to forget. `mutex_` is `mutable` so the read methods can lock it while being `const`.
2. **`std::optional<Dish>`**: A value that may be absent, with `has_value()` and `value()` as its only doors. Absence is a *result*, not an error code and not a null pointer — the service returns it, the controller translates it, once, in `shared::dishNotFound()`.
3. **Value shapes (`Dish`, `NewDish`, `DishChanges`)**: Plain structs with no behaviour. `DishChanges`' `has*` flags are the type-level version of "field not sent": the JSON membership test happened in the controller and arrived at the service as data.
4. **`explicit MenuService(MenuStore &store)`**: The constructor takes the store by reference and refuses implicit conversion into a service. Who owns the store stays visible at the one construction site — [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]] builds that site properly.
5. **Header-only helpers in a namespace (`shared::dishJson`)**: Small translations with no state, written `inline` in the header so every includer gets its own copy of the code and the linker never sees a duplicate. The namespace keeps the shared vocabulary from colliding with the feature's.
6. **The accessor-static seam (`menuService()`)**: A function-local static pair giving one process-wide service. It is the honest minimum for this lesson — and a labelled debt, because statics like it are why tests reach for globals. [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|Lesson 007]] is its replacement.

## Common pitfalls and traps
<!-- bite: 53e6d861-fcee-44d3-bf46-52bb0527ee93 -->

1. **HTTP vocabulary below the controller.** A status constant or a `Json::Value` in the service means the translation boundary moved. The step 5 greps are the audit; a hit is fixed in the file that hit.
2. **Returning the store's list by reference.** `const std::vector<Dish> &` out of `list()` hands callers the shared list to read unsynchronised while another loop writes it. Copy-out plus the lock is the invariant — worked example 4.
3. **Forgetting the lock on the read paths.** `get()` and `list()` are `const` and still lock (`mutable` mutex). A lock on writes only is a race with extra steps.
4. **Letting absence grow a second spelling.** The service returns `std::nullopt`; the controller's one helper turns it into the 404 body. Handlers inventing their own absence bodies is how one API grows four error shapes.
5. **Counting the refactor by files moved.** Files went $6 \rightarrow 12$ paths and the pin stayed $8$: shape changed, contract did not. A pin that moves during a refactor is a behaviour change wearing a disguise — recount before celebrating.
6. **Treating `main.cpp` as the whole app.** The controller's $6$ operations exist via the macro list, not via `main`. Audits that only read `main` undercount by $6$ — step 5 greps the header for exactly this reason.

## Check your understanding
<!-- bite: e6fd5276-71ad-473b-9868-cd7a06d88be7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f668e254" -->
   The specials rule (under 1500) changes to under 1200. Which single file changes?

   - [ ] `MenuController.cpp`
   - [x] `MenuService.cpp` — the rule owns no HTTP vocabulary, so only its test changes
   - [ ] `RequestFilters.h`

   <details><summary>Answer</summary>

   `MenuService.cpp`. The boundary at exactly 1500 is a menu rule; the controller only translates, and the filters never knew it existed.

   </details>

2. <!-- q: exact id="f913b4c6" answer="12" -->
   Count the main-track files by group: root $3$, menu $7$, filters $1$, shared $1$. What is the total?

   <details><summary>Answer</summary>

   $3 + 7 + 1 + 1 = 12$ files. Operations stayed at $8$ — a different count, measuring the contract, not the shape.

   </details>

3. <!-- q: gap id="c92052ba" answers="std::nullopt" -->
   Below the controller, a missing dish travels as `___`, never as a status code.

   <details><summary>Answer</summary>

   `std::nullopt`. The controller's one helper translates it into the 404 body.

   </details>

4. <!-- q: mcq id="2bafc7ca" -->
   Step 5's grep for HTTP vocabulary in the service and store prints a hit in `MenuService.cpp`. What is the correct response?

   - [ ] Widen the grep's exclusion list so the audit passes
   - [x] Fix the file that hit — the boundary leaked, and the audit did its job
   - [ ] Move the service's file under `src/menu/` and re-grep

   <details><summary>Answer</summary>

   Fix the file. The grep is the lesson's mechanical check that vocabulary stops at the controller; silencing the check keeps the leak.

   </details>

5. <!-- q: open id="88518eb2" -->
   A classmate says the refactor "added four operations" because the file count grew. Correct them in two sentences, with the two counts named.

   <details><summary>Answer</summary>

   Files measure shape and operations measure the contract, and they are different counts: the tree went from $6$ paths to $12$ files while the operation pin stayed at $8$, recomputed in step 5 as $6$ macro declarations plus $2$ handler registrations. A refactor whose pin moves has changed behaviour, whatever the file count did.

   </details>

6. <!-- q: exact id="45637a59" answer="4" -->
   In `main.cpp`, how many registration lines stand before `run()` (filters plus root handlers)?

   <details><summary>Answer</summary>

   $2 + 2 = 4$: two `addFilter` lines and two `registerHandler` lines. The controller's $6$ operations are declared in its header, not in `main`.

   </details>

## Check your understanding: worked problems
<!-- bite: 592edb58-513e-4130-ab14-7dff352128c7 -->

1. <!-- q: exact id="56a9ae3f" answer="19" -->
   The main track holds $12$ files. The orders practice feature adds $7$ files (`Order.h`, an orders store pair, an orders service pair, an orders controller pair). What is the practice-complete file count?

   <details><summary>Answer</summary>

   $12 + 7 = 19$ files, beside $8 + 3 = 11$ operations. The two counts grow independently, which is the point of keeping both.

   </details>

2. <!-- q: open id="ad4f130f" -->
   `PATCH /menu/99` with the key arrives. Walk it through the layers: which layer answers the 404, and what does each layer below the controller contribute?

   <details><summary>Answer</summary>

   The chain passes it (key present), the controller reads the body shape, the service's `change` asks the store, the store finds $0$ dishes with id $99$ and returns nothing, the service returns `std::nullopt`, and the controller — the only HTTP-speaking layer — turns that absence into the $404$ via `shared::dishNotFound()`. Below the controller, nothing knew a status code existed.

   </details>

3. <!-- q: exact id="ad9a40cb" answer="3" -->
   A caller takes the store's `list()` copy (ids $[1,2,3]$), clears its copy, and pushes a fake dish into it. How many dishes does the store itself then hold?

   <details><summary>Answer</summary>

   $3$. Copy-out means the caller's edits touched its own copy: the store's list is unchanged, ids $[1, 2, 3]$.

   </details>

4. <!-- q: mcq id="f4758916" -->
   Where does the server actually start listening?

   - [ ] At the first `registerHandler` call
   - [ ] At `addListener`
   - [x] At `run()` — everything before it builds the app; nothing listens yet

   <details><summary>Answer</summary>

   At `run()`. Registration builds the app that a later test can exercise without a port; `addListener` only names the address `run()` will open.

   </details>

## Practice — independent task
<!-- bite: dccf8a3f-c3fe-4577-a7a9-a35c81d399e5 -->

Build the orders feature folder from [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s practice, now in layers: create `src/orders/` with `Order.h` (the order shape plus its changes shape), an orders store pair (seeded empty, next id $1$), an orders service pair (the dish-existence rule, the pending-to-ready status change), and an orders controller pair declaring the same three operations — POST `/orders`, GET `/orders/{orderId}`, PATCH `/orders/{orderId}/status` — through the shared responses pattern (an order-not-found helper beside the dish one). Add the new `.cpp` files to the build, register nothing in `main.cpp` beyond what the macro list does automatically, and re-run step 5's greps over the new folder.

**Done when** you can create an order with the key, fetch it, mark it ready, fetch it again to see `ready`, state both recounts — $12 + 7 = 19$ files and $8 + 3 = 11$ operations ($6$ reads, $5$ writes) — and show a clean vocabulary grep for the new service and store.

## Your project so far
<!-- bite: 99e8fe8c-745d-47c2-b551-e1a340b797a1 -->

```text
mama-put-api/
├── CMakeLists.txt              ← builds 4 translation units, src/ on the include path
├── DECISION-cpp.md             ← lesson 003's decision paragraph
└── src/
    ├── main.cpp                ← composition root: 2 filters, 2 root handlers, listener, run()
    ├── filters/
    │   └── RequestFilters.h    ← LoggerFilter, StaffGuardFilter (header-only)
    ├── shared/
    │   └── Responses.h         ← dishJson, dishListJson, dishNotFound, jsonError
    └── menu/
        ├── Dish.h              ← Dish, NewDish, DishChanges (plain shapes, no framework)
        ├── MenuStore.h         ← the list, the next id, the lock: copy-out contract
        ├── MenuStore.cpp
        ├── MenuService.h       ← filter, specials, merge: the rules, no HTTP vocabulary
        ├── MenuService.cpp
        ├── MenuController.h    ← the macro list: 6 operations declared
        └── MenuController.cpp  ← translation only; if you did the Practice, src/orders/ too
```

Twelve files on the main track, $8$ operations pinned, $0$ HTTP vocabulary below the controller. The one labelled seam left is `menuService()`'s static accessor — [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]] wires it properly.

## Tradeoffs, limits and extensions
<!-- bite: fea559cd-4053-4a11-8462-814dc832e755 -->

Copy-out is the deliberate first choice at this scale: $3$ dishes copied per call is nothing, and the lock-plus-copy invariant is what makes a multi-loop server safe to share a store with. The same choice at $500{,}000$ orders is real money per request, which is why the data lessons price row-mapping and connection pools before anyone optimises a copy that small numbers made free. The accessor-static seam is the other deliberate debt: explicit wiring in `main` is [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]]'s work, and keeping the seam visible in one annotated function is what makes that lesson a replacement instead of a rewrite. The macro list itself is Drogon's declaration style — compact at six operations, and the place to watch when the count reaches the dozens in Part 2.

## Before moving on
<!-- bite: 3e05d47e-9f61-41d3-8fdd-6aa7b1ed0c7b -->

You can split a feature into shapes, store, service and controller, keep HTTP vocabulary above the translation line, and prove a refactor changed only the shape: **$12$ files, $8$ operations, $0$ leaked vocabulary, and the app built in $4$ lines before `run()` starts anything.**

**Next:** [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|007 — Wiring Dependencies]]. One smell was left standing on purpose: `menuService()` reaches a static from inside the controller. Building the service in the composition root, where it can be swapped for a fake in a test, is next.

## Related
<!-- bite: fc6df41e-435e-4bb7-8a70-04261430da6e -->

- [[backend/frameworks/drogon/02-the-core-backend/004-routing|004 — Routing]] — the eight operations, before the split
- [[backend/frameworks/drogon/02-the-core-backend/005-middleware|005 — Middleware]] — the chain whose registration `main.cpp` still owns
- [[backend/frameworks/aspnet-core/02-the-core-backend/006-structuring-an-aspnet-core-app|Structuring an ASP.NET Core App]] — the same four-layer split in a sibling subject

## About this lesson
<!-- bite: 84e9a336-a879-4395-962f-21624a5aafca -->

- **Not run against real Drogon yet:** every file printed in full here (and in steps 1–4) was extracted from this lesson text and compiled in scratch against hand-written fake Drogon headers, then exercised by a harness main calling the controller handlers and the store/service directly (seed counts $3$, specials $[2]$, create id $4$, the worked-example-2 patch, copy-out, the lock paths in a threaded smoke). What the fake cannot prove is queued in LIVE entry 172: the macro list's real registration effect (step 5's grep counts declarations, and whether the framework registers them as read is a live item), `addFilter` order semantics from [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]], and the header include-path behaviour of a real configure. The file and operation recounts ($12$ files, pin $8$; $19$ and $11$ with the practice feature) are modelled in `scripts/diagrams/drogon_batch1.py`, asserted before drawing.
- **Level:** Beginner. Part of [[backend/frameworks/drogon/index|Drogon]]: feature folders, controller/service/store layers, the composition root, and the app-versus-server line.
- **Sources:** this stub's topic list (feature folders, routes, services and repositories, app versus server), the index's structuring line, [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]–[[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s route table, pin and filter chain, and the sibling structuring lessons for the recount-and-audit shape.
