---
id: 74cae5dc-8fe7-40f9-91ee-38c494118c20
---

# Routing

**Routing is the matching of a request's method and path against the templates a controller declared, so the framework can run exactly one handler — or none.**

## Before you start
<!-- bite: 68f9d37c-095a-46fd-b5b5-f35d7c24b089 -->

You should already have [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s app running: `GET /` answering 200 with "Mama Put is open!", every other address earning the framework's own answer. [[backend/frameworks/drogon/02-the-core-backend/003-when-to-choose-cpp|Lesson 003]] added one note file and no code. If your `main.cpp` does not yet answer `GET /health`, add its registration right after the `/` handler now:

```cpp
drogon::app().registerHandler(
    "/health",
    [](const drogon::HttpRequestPtr &req,
       std::function<void(const drogon::HttpResponsePtr &)> &&callback) {
        auto resp = drogon::HttpResponse::newHttpResponse();
        resp->setStatusCode(drogon::k200OK);
        resp->setBody("ok");
        callback(resp);
    });
```

After this lesson you will be able to:

1. Declare the menu's routes for GET, POST, PATCH and DELETE on one controller class.
2. Read a dish id from a typed path slot, a filter from the query string, and new data from the body.
3. Answer each success with its right status — 200, 201 with a `Location`, 204 — and each missing dish with a handler 404.
4. Count the operations declared, classify them, and pin the total with arithmetic anyone can re-run.

## What routing is
<!-- bite: edc4f3b7-c4c8-4e46-891f-406019a69be5 -->

In Drogon the declaration lives on a controller class: a macro list names each method, its path template and its HTTP method, and the path slots arrive in the handler as typed arguments (`int64_t dishId`), parsed and converted before your code runs — the same idea as Axum's extractors, done with template machinery instead of traits. `/menu` is the collection, `/menu/{dishId}` is one item of it, and the same path can mean "list it" or "add to it" depending on the method.

In this lesson the menu gets all the jobs a resource needs, data is read from the three places a request carries it — path, query string and body — and every declaration is counted. The count is this subject's pin, derived here in the open and carried unchanged through the next two lessons.

## Think of it like this
<!-- bite: 5f5fbb91-6d00-4fcf-b7c6-0fc43e674960 -->

Think of a post office with labelled pigeonholes. An envelope arrives with an address and an intention — deliver, collect, return — and the clerk drops it in the hole whose label matches both, or into the returns tray if none does. Nobody opens your envelope to guess which hole you meant.

**Where the analogy stops working.** One of our holes has a typed slot: the dish hole only accepts integer-shaped text, converted to `int64_t` before the handler sees it. `/menu/specials` therefore never falls into the dish hole demanding a dish called "specials" — the slot's conversion refuses the text, and the literal specials route, declared first, answers instead. That typed refusal, and the framework 404 it produces for `/menu/abc`, is the first thing this lesson makes you predict.

## Where we stopped
<!-- bite: 0b847622-556c-44e5-8178-0d2be6df86ca -->

Remember [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]? One handler answered one fixed address, and everything else met the framework's own answer. Mama's kitchen needs more than a welcome message:

1. See the whole menu, or only what is available today, or only today's specials.
2. See one dish, by its number.
3. Add a new dish — she has started selling ofada rice.
4. Change a dish — the price of beans went up again.
5. Remove a dish.

Five jobs on the menu, plus the two root answers already running. Each job is a route, and method plus path tell them apart.

## Terms used in routing
<!-- bite: c24f3294-d274-4743-ba05-fa7225536aa6 -->

1. **Method**: This is also called the **HTTP verb**. It is the word at the front of a request saying what action the client wants: GET means "give me", POST means "create this", PATCH means "change part of this", DELETE means "remove this".
2. **Path template**: The declared shape of a path, like `/menu/{dishId}`. Text after the domain must fit the template for the route to match.
3. **Path parameter**: A named slot in a template, written in braces. `{dishId}` is a slot; the request's text for that segment arrives in the handler as a typed argument — here `int64_t dishId`, converted before the handler runs.
4. **Query string**: The part after a `?` in an address, like `?available=true`. It carries optional extras that change how you get the resource, not which resource. Everything in a URL is text until something converts it.
5. **Body**: The data a client sends inside the request, usually JSON, to create or change something. In a handler it is read as a JSON object and each field is read out by name.
6. **Resource, collection, item**: A **resource** is one kind of thing the API is about — here, the menu. The **collection** path is `/menu`; an **item** path is `/menu/{dishId}`, one dish of it.
7. **Controller**: A class whose declared methods answer routes. The macro list at the top of the class is the declaration; the method bodies are the handlers. Grouping routes on one controller is how Drogon code says "these six belong together" — the same grouping instinct as a `MapGroup` in a sibling subject, in C++ clothes.

## The menu as a resource
<!-- bite: 27866b12-79c7-4ec6-b84d-94f2d8b3ea61 -->

Design the routes around the resource, not the action. One template for the collection, one literal for specials, one typed slot for an item — and the method says what to do. The two root routes from [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]] stand first, because they already exist and the count at the end of this lesson must include them:

| Method | Path template | What it does | Status on success |
|---|---|---|---|
| GET | `/` | welcome text | 200 OK |
| GET | `/health` | `ok` | 200 OK |
| GET | `/menu` | list dishes, optionally filtered | 200 OK |
| GET | `/menu/specials` | dishes under 1500 naira | 200 OK |
| GET | `/menu/{dishId}` | one dish | 200 OK |
| POST | `/menu` | add a dish | 201 Created |
| PATCH | `/menu/{dishId}` | change some fields | 200 OK |
| DELETE | `/menu/{dishId}` | remove a dish | 204 No Content |

Notice there is no `/addDish` or `/deleteDish`: the method already says "add" and "delete", so the path only says *what*. That is the REST style [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] explains properly; here we just use it, the same table the Express and Spring Boot subjects reach in their routing lessons.

One divergence from those siblings is pinned here, aloud. Their early dish ids are text (`"2"` in Express). Ours are integers from this lesson on, because the item template's slot arrives as `int64_t` — the slot and the id type are one decision, and changing either later would re-derive the pin in the open rather than drift.

## Seeing the menu as a resource
<!-- bite: e87ef5d5-6770-4d27-8f62-d6f92b40239a -->

The same eight operations as a picture: two root reads, then three menu templates carrying six operations between them.

![The menu as a resource on the main track: GET / and GET /health as root reads, /menu holding GET list 200 and POST create 201, /menu/specials as one read, and /menu/{dishId} holding GET 200, PATCH 200 and DELETE 204: 8 operations, 5 reads and 3 writes](../../../images/drogon1-menu-resource.svg)

## Step 1: the controller declaration, and a place to keep the dishes
<!-- bite: 6e14e305-d790-4e00-93bd-6df766745cc4 -->

Create `src/menu/MenuController.h`. The class derives from `drogon::HttpController<MenuController>`, and the macro list is the route table as code: six declarations, specials declared *before* the typed slot, because readable order costs nothing and will matter the day a slot accepts text. The methods are coroutine handlers from [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s rule — request by value, `drogon::Task<>` return — with the dish id as a typed final argument where the template has a slot:

```cpp
// src/menu/MenuController.h
#pragma once

#include <drogon/drogon.h>
#include <cstdint>
#include <functional>

class MenuController : public drogon::HttpController<MenuController>
{
public:
    METHOD_LIST_BEGIN
        ADD_METHOD_TO(MenuController::listMenu, "/menu", drogon::Get);
        ADD_METHOD_TO(MenuController::listSpecials, "/menu/specials", drogon::Get);
        ADD_METHOD_TO(MenuController::getDish, "/menu/{dishId}", drogon::Get);
        ADD_METHOD_TO(MenuController::createDish, "/menu", drogon::Post);
        ADD_METHOD_TO(MenuController::changeDish, "/menu/{dishId}", drogon::Patch);
        ADD_METHOD_TO(MenuController::removeDish, "/menu/{dishId}", drogon::Delete);
    METHOD_LIST_END

    drogon::Task<> listMenu(drogon::HttpRequestPtr req,
                            std::function<void(const drogon::HttpResponsePtr &)> callback);
    drogon::Task<> listSpecials(drogon::HttpRequestPtr req,
                                std::function<void(const drogon::HttpResponsePtr &)> callback);
    drogon::Task<> getDish(drogon::HttpRequestPtr req,
                           std::function<void(const drogon::HttpResponsePtr &)> callback,
                           int64_t dishId);
    drogon::Task<> createDish(drogon::HttpRequestPtr req,
                              std::function<void(const drogon::HttpResponsePtr &)> callback);
    drogon::Task<> changeDish(drogon::HttpRequestPtr req,
                              std::function<void(const drogon::HttpResponsePtr &)> callback,
                              int64_t dishId);
    drogon::Task<> removeDish(drogon::HttpRequestPtr req,
                              std::function<void(const drogon::HttpResponsePtr &)> callback,
                              int64_t dishId);
};
```

## Step 1: a place to keep the dishes
<!-- bite: 0fa35ba9-26ba-4d7d-a897-03ee9a46acbf -->

Now the top of `src/menu/MenuController.cpp`: the seed menu in a function-local static list, the next id, and two helpers every handler below reuses — one turns a dish into a JSON value, one builds the handler 404. No database yet — that arc starts at [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|Data with PostgreSQL 1]] — so the list resets on every restart, which is fine while learning. Add the new source file to the build in `CMakeLists.txt` while you are here:

```cmake
add_executable(mama-put-api src/main.cpp src/menu/MenuController.cpp)
target_include_directories(mama-put-api PRIVATE src)
```

```cpp
// src/menu/MenuController.cpp (top; handlers are added below in steps 2-5)
#include "menu/MenuController.h"

#include <string>
#include <vector>

namespace {

struct Dish
{
    int64_t id;
    std::string name;
    int priceNaira;
    bool available;
};

std::vector<Dish> &dishes()
{
    static std::vector<Dish> all{
        {1, "Jollof rice", 1500, true},
        {2, "Beans and plantain", 1200, true},
        {3, "Pounded yam and egusi", 2500, false}};
    return all;
}

int64_t &nextDishId()
{
    static int64_t next = 4;
    return next;
}

Json::Value dishJson(const Dish &dish)
{
    Json::Value json;
    json["id"] = dish.id;
    json["name"] = dish.name;
    json["priceNaira"] = dish.priceNaira;
    json["available"] = dish.available;
    return json;
}

drogon::HttpResponsePtr dishNotFound()
{
    Json::Value json;
    json["error"] = "Dish not found";
    auto resp = drogon::HttpResponse::newHttpJsonResponse(json);
    resp->setStatusCode(drogon::k404NotFound);
    return resp;
}

}  // namespace
```

The seed list has a hole you are meant to notice: nothing is checked, and the list is shared with no lock. Validation closes the first hole at [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]; [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]] gives the store its lock and its own file. Keep both holes in mind and in the open.

**Done when** the header and the top of the implementation file exist, the build file names the new source file, and the program still runs its two root answers.

## Step 2: list the menu, with the available filter from the query
<!-- bite: 4dab5edc-4df0-44fe-b9d6-b580a8ee4499 -->

Append the collection handler to the implementation file:

```cpp
drogon::Task<> MenuController::listMenu(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback)
{
    std::string available = req->getParameter("available");
    Json::Value json{Json::arrayValue};
    for (const auto &dish : dishes())
    {
        if (available == "true" && !dish.available)
            continue;
        if (available == "false" && dish.available)
            continue;
        json.append(dishJson(dish));
    }
    callback(drogon::HttpResponse::newHttpJsonResponse(json));
    co_return;
}
```

```bash
curl http://localhost:8080/menu
curl "http://localhost:8080/menu?available=true"
curl "http://localhost:8080/menu?available=false"
```

Predict each answer before running: no query gives all $3$ dishes; `available=true` gives dishes $1$ and $2$; `available=false` gives dish $3$ alone. The query value arrives as text — `getParameter` hands you the string `"true"` — and the handler compares text on purpose, because no typed conversion was declared for it. Text that is neither, like `available=maybe`, matches neither `continue` and falls through unfiltered: that hole is validation's job at [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]], named here so nobody mistakes it for a feature.

**Done when** the three curls answer 3, 2 and 1 dishes respectively.

## Step 3: specials, and one dish by its typed slot
<!-- bite: 64b3ef4d-720e-428e-837e-fbbe861cd055 -->

Append both handlers:

```cpp
drogon::Task<> MenuController::listSpecials(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback)
{
    Json::Value json{Json::arrayValue};
    for (const auto &dish : dishes())
    {
        if (dish.priceNaira < 1500)
            json.append(dishJson(dish));
    }
    callback(drogon::HttpResponse::newHttpJsonResponse(json));
    co_return;
}

drogon::Task<> MenuController::getDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback,
    int64_t dishId)
{
    for (const auto &dish : dishes())
    {
        if (dish.id == dishId)
        {
            callback(drogon::HttpResponse::newHttpJsonResponse(dishJson(dish)));
            co_return;
        }
    }
    callback(dishNotFound());
    co_return;
}
```

```bash
curl http://localhost:8080/menu/specials
curl -i http://localhost:8080/menu/2
curl -i http://localhost:8080/menu/99
curl -i http://localhost:8080/menu/abc
```

Predict all four. Specials: dishes under 1500 naira — dish $2$ at 1200 alone, because dish $1$ costs exactly 1500 and "under" excludes its own boundary. `/menu/2`: the slot converts `"2"` to `int64_t 2` before the handler runs, the handler finds Beans and plantain, 200. `/menu/99`: the conversion succeeds, the lookup finds nothing, and our handler answers its own 404 — a different journey from [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s. `/menu/abc`: `"abc"` is not integer-shaped, the conversion refuses it, the template matches nothing, no handler runs, and the framework answers its 404. Two 404s, two journeys: route-matched-but-missing (ours) against no-route-at-all (the framework's). Whether Drogon's conversion refuses exactly this way on your recorded package is the first routing item on this batch's live-check list — the trace above is the contract this lesson promises.

**Done when** you can say, for each of the four, which journey answered — before running the curl that proves it.

## Step 4: add a dish from the body
<!-- bite: 64f82bce-3cfc-41fb-9058-ee58fc77c5c9 -->

Append the create handler:

```cpp
drogon::Task<> MenuController::createDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback)
{
    auto body = req->getJsonObject();
    if (!body)
    {
        Json::Value json;
        json["error"] = "Request body must be a JSON object";
        auto resp = drogon::HttpResponse::newHttpJsonResponse(json);
        resp->setStatusCode(drogon::k400BadRequest);
        callback(resp);
        co_return;
    }

    const int64_t id = nextDishId();
    nextDishId() = id + 1;
    Dish dish{id, (*body)["name"].asString(),
              static_cast<int>((*body)["priceNaira"].asInt64()), true};
    dishes().push_back(dish);

    auto resp = drogon::HttpResponse::newHttpJsonResponse(dishJson(dish));
    resp->setStatusCode(drogon::k201Created);
    resp->addHeader("Location", "/menu/" + std::to_string(id));
    callback(resp);
    co_return;
}
```

```bash
curl -i -X POST http://localhost:8080/menu \
  -H "Content-Type: application/json" \
  -d '{"name":"Ofada rice","priceNaira":2000}'
```

Read the id lines slowly: `nextDishId()` starts at $4$; the new dish takes that value, then the stored next becomes $4 + 1 = 5$. The answer is **201 Created**, not 200, because something new now exists, and `Location: /menu/4` tells the client where to find it — built from the id just taken, so it cannot point at the wrong dish. The list has grown $3 \rightarrow 4$. There is the named hole again: send `{"priceNaira": "free"}` with no name and the reads above are the only gate today. Validation closes it at [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]], not by wishful thinking here.

**Done when** the POST answers 201 with a `Location` header, and `GET /menu/4` returns the Ofada rice you just made.

## Step 5: change some fields, remove a dish
<!-- bite: f2161108-9885-48a8-b7b8-eb7b3fcad2e7 -->

Append both handlers:

```cpp
drogon::Task<> MenuController::changeDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback,
    int64_t dishId)
{
    auto body = req->getJsonObject();
    if (!body)
    {
        Json::Value json;
        json["error"] = "Request body must be a JSON object";
        auto resp = drogon::HttpResponse::newHttpJsonResponse(json);
        resp->setStatusCode(drogon::k400BadRequest);
        callback(resp);
        co_return;
    }

    for (auto &dish : dishes())
    {
        if (dish.id != dishId)
            continue;
        if (body->isMember("name"))
            dish.name = (*body)["name"].asString();
        if (body->isMember("priceNaira"))
            dish.priceNaira = static_cast<int>((*body)["priceNaira"].asInt64());
        if (body->isMember("available"))
            dish.available = (*body)["available"].asBool();
        callback(drogon::HttpResponse::newHttpJsonResponse(dishJson(dish)));
        co_return;
    }
    callback(dishNotFound());
    co_return;
}

drogon::Task<> MenuController::removeDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback,
    int64_t dishId)
{
    auto &all = dishes();
    for (size_t i = 0; i < all.size(); ++i)
    {
        if (all[i].id == dishId)
        {
            all.erase(all.begin() + static_cast<long>(i));
            auto resp = drogon::HttpResponse::newHttpResponse();
            resp->setStatusCode(drogon::k204NoContent);
            callback(resp);
            co_return;
        }
    }
    callback(dishNotFound());
    co_return;
}
```

```bash
curl -X PATCH http://localhost:8080/menu/2 \
  -H "Content-Type: application/json" -d '{"priceNaira":1400}'
curl -i -X DELETE http://localhost:8080/menu/3
```

PATCH merges by membership: only fields the body actually carries are replaced, checked one by one with `isMember`, so beans rises $1200 \rightarrow 1400$ naira and keeps its name. DELETE answers **204 No Content**: it worked, and there is nothing more to say — after removal the list holds $2$ dishes.

**Done when** PATCH changes the price and nothing else, DELETE answers 204, and both answer the handler 404 for dish 99.

## Step 6: count the operations, and pin the number
<!-- bite: 845bfbcd-35f1-4535-a40a-b6c1c1eefeda -->

Now the habit this subject keeps for its whole life: count what you declared, classify the count, and pin it with arithmetic a reader can re-run. List every declaration in the project by template, counting one operation per method-and-template pair:

| Template | Operations on it | Running total |
|---|---|---|
| `/` | GET: $1$ | $1$ |
| `/health` | GET: $1$ | $1 + 1 = 2$ |
| `/menu` | GET, POST: $2$ | $2 + 2 = 4$ |
| `/menu/specials` | GET: $1$ | $4 + 1 = 5$ |
| `/menu/{dishId}` | GET, PATCH, DELETE: $3$ | $5 + 3 = 8$ |

**The pin: 8 operations**, on the main track. Classify it two more ways, because each classification will matter in a later arc. By method: GET $5$ (the two roots, list, specials, one dish), POST $1$, PATCH $1$, DELETE $1$ — and $5 + 1 + 1 + 1 = 8$. By effect: reads $5$, writes $3$, and $5 + 3 = 8$. By success status: $200$ six times (five GETs and the PATCH), $201$ once, $204$ once — $6 + 1 + 1 = 8$.

What the pin excludes, by name: the framework's no-route 404 is not an operation (nothing was declared), the two reading fragments of [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]] were never wired and count $0$, and documentation machinery does not exist in this project yet — when the OpenAPI arc arrives it will be excluded by name the same way, in its own lesson. When the route table changes, this arithmetic changes in the same change, or the pin is a rumour. Practice below adds three orders operations; a project that did it carries $8 + 3 = 11$, classified there.

## Worked example 1: deriving the pin
<!-- bite: 21452d50-bee0-4bd5-9dcb-4b66a4fcfbd6 -->

Formula first, as the standard requires. The pin is the sum over templates of the methods declared on each:

$$\text{pin} = \sum_{\text{templates}} (\text{operations on that template})$$

What we know: `/` carries $1$, `/health` carries $1$, `/menu` carries $2$, `/menu/specials` carries $1$, `/menu/{dishId}` carries $3$. What we want: $\text{pin} = ?$

$$\begin{aligned}
\text{pin} &= 1 + 1 + 2 + 1 + 3 &&\text{the five templates, in table order} \\
\text{pin} &= 2 + 2 + 1 + 3 &&\text{add the first pair} \\
\text{pin} &= 4 + 1 + 3 &&\text{add the next} \\
\text{pin} &= 5 + 3 &&\text{add the next} \\
\text{pin} &= \mathbf{8} &&\text{eight operations}
\end{aligned}$$

Cross-check by effect, one line: $\text{reads} + \text{writes} = 5 + 3 = 8$. Two classifications agreeing is not redundancy; it is how a later reader catches a miscounted table.

## Seeing the pin counted
<!-- bite: 14036b1e-cb05-4a20-bd22-d35038fa4477 -->

The derivation as a picture: the main-track sum, its classifications, and the practice project's larger sum under the same counting rule.

![Counting the operations before anyone pins them: the main track sums 1 + 1 + 2 + 1 + 3 over 5 templates to a pin of 8 operations, classified 5 reads and 3 writes and 6 answers of 200, 1 of 201 and 1 of 204, while the orders practice adds 3 operations for a pin of 11](../../../images/drogon1-pin-counts.svg)

## Worked example 2: matching three paths
<!-- bite: bc9820fe-8494-4c69-979f-f0af805cc32b -->

Fresh seed, three requests. For each: does a template match, and if so which handler runs?

| Request | Segment test | Journey | Answer |
|---|---|---|---|
| `GET /menu/specials` | `specials` read literally; not integer-shaped, so the typed slot never claims it | literal route's handler | 200, specials $[2]$ |
| `GET /menu/2` | `2` converts to `int64_t 2` in the slot | one-dish handler, dish found | 200, Beans and plantain |
| `GET /menu/abc` | `abc` is not integer-shaped and equals no literal | no route: no handler runs | 404 from the framework |

The Express sibling needed route order to solve its specials problem, because its slot accepted any text. Here the typed slot solves this case by conversion before order is consulted — and step 1 declared specials first anyway, because readable order costs nothing and will matter the day a slot accepts text. Whether the conversion refusal really answers 404 with no handler run, on your recorded Drogon package, heads this batch's live-check list.

## Seeing the matching decided
<!-- bite: a14221ba-ce55-4689-9ac7-3007e457a62b -->

The three journeys and the create that follows them, side by side. Look for the empty box: `/menu/abc` is the one with no handler in it.

![How three menu paths are decided: /menu/specials answered by its literal route because specials is not integer-shaped, /menu/2 fitted to the dishId int64 slot reaching dish 2, /menu/abc fitting no template so the framework answers 404, and POST /menu creating dish 4 with 201 and Location /menu/4](../../../images/drogon1-route-matching.svg)

## Worked example 3: the filter over the seed menu
<!-- bite: eb26e1a2-6155-45c2-b3ba-0463a82e718b -->

Seed, reset: dish $1$ Jollof rice 1500 available, dish $2$ Beans and plantain 1200 available, dish $3$ Pounded yam and egusi 2500 not available.

| Query | Test per dish | Kept ids | Count |
|---|---|---|---|
| *(absent)* | no test | $[1, 2, 3]$ | $3$ |
| `available=true` | `available == dish.available` true only | $[1, 2]$ | $2$ |
| `available=false` | `available == dish.available` false only | $[3]$ | $1$ |

Counts, one operation per line: absent keeps $3 - 0 = 3$; true drops dish $3$, keeping $3 - 1 = 2$; false keeps only the dropped one, $1$. The specials test from step 3 over the same seed: $1500 < 1500$ is false, $1200 < 1500$ is true, $2500 < 1500$ is false — kept $[2]$, count $1$. Boundary values are where slips live, so the boundary is the worked example.

## Worked example 4: create, change, remove — counted
<!-- bite: 34f92dfc-8bad-4c31-844f-6e0fa42f5c64 -->

From the fresh seed, three operations in sequence:

1. **Create.** `nextDishId()` is $4$. The new dish takes id $4$, then $\text{nextDishId} = 4 + 1 = 5$. List length: $3 + 1 = 4$. Answer work: $201$ with `Location: /menu/4` — the path is built from the id just taken, so it cannot point at the wrong dish.
2. **Change.** PATCH dish $2$ with `{"priceNaira":1400}`. The sent price $1400$ replaces $1200$; the unsent name has no `isMember` hit and keeps "Beans and plantain"; the unsent available keeps `true`. Length unchanged: $4$.
3. **Remove.** DELETE dish $3$. Length: $4 - 1 = 3$. Answer work: $204$, no body — the changed state, not a copy of it, is the reply.

Each step changed exactly one thing — the count, the price, the membership — and the list after all three is $[1, 2, 4]$ at prices $1500, 1400, 2000$.

## The C++ in this lesson
<!-- bite: 172e6138-b84e-4706-957d-929a4b548cc3 -->

1. **Function-local statics (`static std::vector<Dish> all{...}`)**: One list, created on first call and kept for the program's life. It is the smallest honest store there is — and [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]] moves it behind a lock in its own file, because a static inside a handler file is a seam, not a structure.
2. **`Json::Value json{Json::arrayValue}`**: An empty JSON array to append to. The object form is the default-constructed `Json::Value json;` with named fields assigned in — the two shapes every handler here builds.
3. **`for (const auto &dish : dishes())`**: A range-for over the seed list. `auto` lets the compiler name the element type; `const &` borrows each dish without copying it.
4. **`(*body)["name"].asString()`**: The request body is a shared pointer to a JSON value; `*body` reaches the value, `["name"]` reaches the field, `asString()` converts it. Each field is read by name, on purpose — [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]] decides which fields are allowed at all.
5. **`body->isMember("priceNaira")`**: Membership test without conversion. PATCH is built on it: sent fields change, unsent fields keep their values, and "not sent" stays distinguishable from "sent as a value".
6. **`resp->addHeader("Location", ...)`**: Attaches a response header. The create handler's `Location` is built from the id it just took, character by character with `std::to_string` — the header cannot drift from the dish it points at.

## Common pitfalls and traps
<!-- bite: 95d8416e-db1e-4cac-9ece-d47f02121cd7 -->

1. **Calling the conversion refusal validation.** `/menu/abc` matching nothing and earning 404 (on the promised contract) is the slot's conversion doing matching work. Validation — refusing well-shaped but senseless input — is a later lesson's job, with its own status.
2. **Expecting `/menu/abc` to reach the handler.** No handler ran on that journey; there is nowhere to put a breakpoint that fires. If your debugging assumes the handler saw it, the trace in worked example 2 is the correction.
3. **Treating query text as already-typed values.** `available=true` arrives as text and the handler compares strings on purpose. Declare a conversion or compare text deliberately — guessing at the text is the Express beginner trap wearing C++ clothes.
4. **Answering 200 for everything.** Created is 201 with `Location`, removed is 204 empty, missing dish is the handler's 404. Clients branch on these; a flat 200 forces them to guess.
5. **Verbs in paths.** `/menu/delete/3` duplicates what DELETE already says. The template is the noun; the method is the verb.
6. **Declaring the typed slot before the literal.** It works while the slot is typed, and it becomes a silent route-stealing bug the day any slot accepts text. Specials first, in the declaration and in your head.

## Check your understanding
<!-- bite: f8237b82-6341-4440-8533-081b7cde44d9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3657327f" -->
   A client wants today's available dishes only. Which request fits?

   - [x] `GET /menu?available=true`
   - [ ] `GET /menu/available`
   - [ ] `POST /menu/filter` with `{ "available": true }`

   <details><summary>Answer</summary>

   The first: still the menu, filtered — the filter belongs in the query string, where `getParameter("available")` picks it up as text.

   </details>

2. <!-- q: exact id="523af558" answer="8" -->
   Count the main track by template: `/` $1$, `/health` $1$, `/menu` $2$, `/menu/specials` $1$, `/menu/{dishId}` $3$. What is the pin?

   <details><summary>Answer</summary>

   $1 + 1 + 2 + 1 + 3 = 8$ operations. The full derivation is worked example 1.

   </details>

3. <!-- q: exact id="51685492" answer="201" -->
   `POST /menu` succeeds and dish 4 now exists. What status fits, and what header points at it?

   <details><summary>Answer</summary>

   $201$ Created, with `Location: /menu/4` — built from the id just taken, so it cannot point elsewhere.

   </details>

4. <!-- q: mcq id="7d626676" -->
   `GET /menu/abc` arrives, on the contract this lesson promises. What happens?

   - [x] The slot's conversion refuses the segment, no template matches, and the framework answers 404 with no handler running
   - [ ] The one-dish handler runs with `dishId` set to the text `"abc"` and answers its dish-not-found 404
   - [ ] Conversion refuses the text with a 400 naming the parameter

   <details><summary>Answer</summary>

   The first. The typed slot is a matching rule: `/menu/abc` matched nothing, unlike `/menu/99`, which matched and reached the handler.

   </details>

5. <!-- q: open id="bb7c64bb" -->
   The one-dish handler answers dish 99 a 404, and `/menu/abc` also answers 404. Explain, in two sentences, why these are different journeys with the same status.

   <details><summary>Answer</summary>

   For 99 the template matched, the slot converted, and our handler looked, found nothing, and answered its own 404 body. For abc no template matched at all — the conversion refused the segment before any handler existed on that journey — so the framework itself answered, with no code of ours run.

   </details>

6. <!-- q: exact id="35a0186e" answer="204" -->
   `DELETE /menu/3` succeeds. What status fits an answer with no body?

   <details><summary>Answer</summary>

   $204$ No Content: the removal worked, and the changed list — not a copy of it — is the reply.

   </details>

## Check your understanding: worked problems
<!-- bite: ba1ca639-64e9-429d-b0df-eb1ffbff92a6 -->

1. <!-- q: exact id="cdcab463" answer="1" -->
   Seed dishes cost 1500, 1200 and 2500 naira. Today's specials are the dishes under 1500 naira. How many specials are there, and which ids?

   <details><summary>Answer</summary>

   $1500 < 1500$ is false; $1200 < 1500$ is true; $2500 < 1500$ is false. Exactly $1$ special: dish $2$ alone. The boundary dish at exactly 1500 is this problem's trap.

   </details>

2. <!-- q: exact id="a711becb" answer="11" -->
   The main-track pin is $8$. A project adds `POST /orders`, `GET /orders/{orderId}` and `PATCH /orders/{orderId}/status`. What is its pin, re-derived?

   <details><summary>Answer</summary>

   $8 + 3 = 11$: eight main-track operations plus three orders operations, one per new method-and-template pair. Classification: $6$ reads and $5$ writes, since the orders additions split $1$ read and $2$ writes.

   </details>

3. <!-- q: exact id="dea67c3f" answer="2" -->
   A fresh menu holds dishes at prices 900, 1600, 1400 and 2000 naira, ids 5, 6, 7, 8, all available. How many dishes does `GET /menu/specials` return, specials being under 1500 naira?

   <details><summary>Answer</summary>

   $900 < 1500$ true; $1600 < 1500$ false; $1400 < 1500$ true; $2000 < 1500$ false. Kept: ids $5$ and $7$ — a count of $2$.

   </details>

4. <!-- q: open id="46c5f38d" -->
   `GET /menu/7` and `GET /menu/seven` both arrive at an app whose templates are exactly this lesson's table. For each, name the journey and the status. Then say what one change to the template would do to both answers.

   <details><summary>Answer</summary>

   `/menu/7`: slot converts $7$, handler runs, dish found or handler-404 — not a framework 404 either way. `/menu/seven`: conversion refuses, no template matches, framework 404. Dropping the typed slot to free text would let `seven` reach the handler as a string to fail against — changing both the journey and the type story, which is why this subject pins integer `int64_t` ids with their slot in the open.

   </details>

## Practice — independent task
<!-- bite: 155cc0b2-76d1-4996-af9e-5bb75a5bb31b -->

Mama Put needs orders. Add a second static store beside the dishes in the implementation file (its own `orders()` list, `nextOrderId()` starting at $1$, and an `Order` struct: id, dishId, quantity, status text), extend `MenuController`'s macro list and declarations with three operations, and implement:

1. `POST /orders` with a body like `{"dishId":1,"quantity":2}`. Answer 201 with the new order — `id`, `dishId`, `quantity`, `status: "pending"` — and a `Location` of `/orders/<id>`.
2. `GET /orders/{orderId}` returns one order, or the handler 404.
3. `PATCH /orders/{orderId}/status` with `{"status":"ready"}` changes the status.

Edge case: ordering a dish that does not exist (try dishId 99) must answer the handler 404 and create nothing.

**Done when** you can create an order with curl, fetch it, mark it ready, fetch it again to see `ready`, and state your project's pin re-derived: $8 + 3 = 11$ operations, $6$ reads and $5$ writes.

## Your project so far
<!-- bite: 50af165b-41a4-473f-a2d5-b1fbe2ca04e8 -->

```text
mama-put-api/
├── CMakeLists.txt          ← now builds src/main.cpp and src/menu/MenuController.cpp
├── DECISION-cpp.md         ← lesson 003's decision paragraph
└── src/
    ├── main.cpp            ← the two root handlers (GET / and GET /health), listener lines
    └── menu/
        ├── MenuController.h    ← the macro list: 6 menu operations on one class
        └── MenuController.cpp  ← seed store plus all 6 handlers; if you did the Practice,
                                  the orders store and its 3 handlers too
```

Main-track files: five. What grew is the inside of `MenuController.cpp` — every rule, every query and every store in one file, which is precisely the complaint the structuring lesson takes up next.

## Tradeoffs, limits and extensions
<!-- bite: 3db05161-134d-4325-99d7-0a38afff0e93 -->

Integer ids bought the typed slot and its clean specials story, at the cost of a divergence from the text-id siblings that must be carried consciously: when the Postgres arc assigns database ids, any type change is a route-table change whose pin is re-derived, not a silent edit. The in-memory list bought zero setup, at the cost of forgetting everything on restart and of a shared list whose thread story this lesson has not yet earned — the structuring lesson gives the store a lock, and the data lessons replace the list entirely. The specials rule, "under 1500", is Mama's current wish frozen in code; the day she means "under 1500, available only", the service layer — not the route — is where that sentence changes.

## Before moving on
<!-- bite: 30553261-a8d2-4a77-9fde-78bfebf3cb68 -->

You can now declare a resource's routes on a controller, read the path slot, the query and the body in their proper places, answer with the right statuses, and pin the count: **8 operations on the main track ($5$ reads $+$ $3$ writes), 11 in a practice-complete project**, with both classifications stated.

But look at the project. Every request hits the handler directly: nothing stamps it, logs it, or keeps a stranger's POST away from the menu. The layer that does those three jobs around every handler — in an order you choose, where the order *is* the behaviour — is next.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/005-middleware|005 — Middleware]]. Same pin, same handlers; filters now wrap them, and a write without the staff key will be refused before any handler runs.

## Related
<!-- bite: 588ac414-e0fc-49df-8aeb-e18a4fc705a1 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — the design ideas behind these routes
- [[backend/frameworks/express/02-the-core-backend/003-routing|Routing in Express]] — the same menu table where ids are text and order does the specials work
- [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|Routing in Spring Boot]] — the same table where conversion refuses for you
- [[backend/frameworks/drogon/02-the-core-backend/002-drogon|002 — Drogon and the C++ Landscape]] — the callback and coroutine shapes these handlers use

## About this lesson
<!-- bite: f4e8e93d-7d29-4087-ad3e-915d451ceff8 -->

- **Not run against real Drogon yet:** the assembled implementation file (step 1's top plus steps 2–5's handlers, concatenated in order) was compiled and exercised in scratch against hand-written fake Drogon headers — there, `GET /menu/abc` against a declared `int64_t` slot, the macro list's registration effect, the `getJsonObject`/`isMember` body reads, the `Location` header spelling and every status constant are the fake's behaviour, not observed framework behaviour. The menu counts — pin $1+1+2+1+3=8$ with classifications $5{+}3$ and $6{\times}200{+}1{\times}201{+}1{\times}204$, $11$ with orders, specials $[2]$, filter counts $3/2/1$, create id $4$ — are modelled in `scripts/diagrams/drogon_batch1.py`, asserted before drawing. LIVE entry 172 queues first: the typed-slot refusal journey, literal-versus-slot matching on the real package, and the body-read spellings.
- **Level:** Beginner. Part of [[backend/frameworks/drogon/index|Drogon]]: the menu resource over an in-memory list, operation pin derived and classified in-lesson.
- **Sources:** this stub's topic list (resources, methods, parameters, bodies, statuses, grouping), the index's route-constraint carrying point (a typed slot gives a 404, not a 400), the earlier reference note's controller macro list and typed-argument shape, and the Express and Spring Boot routing lessons for the shared menu table.
