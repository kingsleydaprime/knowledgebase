---
id: d337f179-7658-4371-b776-e533acc45b62
---

# Input Validation 2: Checking Every Request

**Checking every request means running its body, query and path through the descriptions from [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]] at the door of every handler, and answering 400 with every problem listed when any of it fails.**

## Before you start
<!-- bite: d1923da9-2785-49b6-ae65-50cfb94c6a13 -->

You should already have [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s parses: `parseNewDish`, `parseDishChanges` and `parseAvailableQuery` returning `Parsed<T>` values, tried in the test target and not yet called by any handler — plus [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]]'s holder and fake test still green.

After this lesson you will be able to:

1. Wire one validation helper into every handler that reads input, so each checks at its door in the same way.
2. Answer a failed parse with a 400 listing every issue, and prove the service was called $0$ times.
3. Draw the line between validation (400, malformed) and business rules (422, well-formed but refused), and state which side each of Mama Put's refusals sits on.
4. Recount handlers wired and the pin: still $8$.

## What checking a request means
<!-- bite: 5afab674-fa91-49cd-a847-77e6b00d6f9e -->

**Checking a request means parsing its input before the handler does anything else, and stopping with the 400 answer if the parse fails.** This is part 2 of 2 on validation. One response helper turns an issues list into the 400, the three input-reading handlers call their parse first, and the service below the controller then receives only trusted shapes — `NewDish` values whose names are trimmed and priced in range, `DishChanges` whose sent fields already passed, a filter that is genuinely `true`, `false` or absent.

## Think of it like this
<!-- bite: d7f40137-2ce3-4ad4-ac46-471ca22889ac -->

The helper at the counter now reads every order back before it reaches the kitchen — not just the specials she remembers to check. One plate with no name on it, a price written as words: she stops the ticket there, lists everything unclear, and the kitchen never sees the ticket at all.

**Where the analogy stops working.** The helper can settle one unclear order with a question. The API's 400 goes back to a program, so it must carry machine-readable fields — where, which field, what message — not just a person saying "please, which food?".

## Where we stopped
<!-- bite: f39cd936-417f-42d1-8567-c1375917382c -->

[[backend/frameworks/drogon/02-the-core-backend/008-validation-1|Lesson 008]] ended with descriptions that protect nothing yet. This request still creates its nameless dish — the handler reads the body unchecked, exactly as [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] left it:

```bash
curl -X POST http://localhost:8080/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: demo-staff-key" \
  -d '{"priceNaira": "free", "available": "maybe", "id": 999}'
```

By the end of this lesson the same request earns a 400 naming both problems, the smuggled fields go nowhere, and the service is never called.

## Terms used in this lesson
<!-- bite: e6880d83-b2a3-4f78-b6ee-f45f1367c8bc -->

1. **At the door**: In the controller, before the service call — the one place input is examined. Below that line, shapes are trusted because the door already checked them.
2. **Trusted shape**: The value a successful parse hands over — `NewDish`, `DishChanges`, `std::optional<bool>` for the filter. Handlers pass these downward; the raw `Json::Value` body never travels below the controller.
3. **400 Bad Request**: The malformed-request answer: the request could not be understood as a sensible instruction, so nothing was attempted. Its body here lists every issue.
4. **422 Unprocessable Content**: The well-formed-but-refused answer: the request parsed cleanly, then a business rule said no. No handler on the menu main track produces it yet — worked example 3 counts exactly where it would appear.
5. **Business rule**: A refusal needing knowledge beyond the request itself — the dish is finished, the kitchen's plate limit is reached. The request alone cannot answer it, which is why it lives in the service, not the parse.

## Step 1: one helper for every refusal
<!-- bite: c8aa9bbe-d4f1-40a2-bbc9-fc949ce513e5 -->

Every failed parse answers the same way, so write it once beside [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s other translations. Append to `src/shared/Responses.h`:

```cpp
// src/shared/Responses.h (appended inside namespace shared)
#include "shared/Validation.h"

inline drogon::HttpResponsePtr validationError(const std::vector<Issue> &issues)
{
    Json::Value json;
    json["error"] = "The request is not valid";
    Json::Value list{Json::arrayValue};
    for (const auto &issue : issues)
    {
        Json::Value entry;
        entry["in"] = issue.in;
        entry["path"] = issue.path;
        entry["message"] = issue.message;
        list.append(entry);
    }
    json["issues"] = list;
    auto resp = drogon::HttpResponse::newHttpJsonResponse(json);
    resp->setStatusCode(drogon::k400BadRequest);
    return resp;
}
```

## Step 1: an interim shape, labelled
<!-- bite: 4289c8c8-9ee5-4c52-a06c-e75942164c11 -->

The helper stands written; its interim status is stated here so the reshape in [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]] arrives as a promise kept.

The shape is interim, and it is labelled interim in the lesson rather than discovered later: [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]] chooses the one problem shape for every failure, and this `{ error, issues }` body becomes that shape's validation case. What does not change in [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]] is the collect-everything discipline — the list built here is the list that shape will carry.

**Done when** the helper compiles in the shared header, and you can state its contract: issues in, one $400$ out, the service untouched.

## Step 2: wire the create handler
<!-- bite: 1305e4bf-340e-4276-a8cb-d72e09699be9 -->

Replace `createDish`'s unchecked body reads with the parse, keeping its $201$ answer for the success path. The handler's new shape is the pattern every wiring in this lesson repeats — parse, refuse or proceed, nothing else:

```cpp
// src/menu/MenuController.cpp (createDish only; other handlers unchanged yet)
#include "menu/MenuSchemas.h"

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
    auto parsed = menu::parseNewDish(*body);
    if (!parsed.ok())
    {
        callback(shared::validationError(parsed.issues));
        co_return;
    }
    Dish dish = menuService().create(parsed.value.value());
    auto resp = drogon::HttpResponse::newHttpJsonResponse(shared::dishJson(dish));
    resp->setStatusCode(drogon::k201Created);
    resp->addHeader("Location", "/menu/" + std::to_string(dish.id));
    callback(resp);
    co_return;
}
```

## Step 2: two doors at the create handler
<!-- bite: 76f0cf36-1f69-4c34-b7a1-a5f0d4162e7d -->

The parse stands wired; the object check beside it is the second door, and both earn their place.

Two parses of the same sentence now stand at this door, and both earn their place: the `getJsonObject()` check answers "is there a JSON object at all" in [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s original words, the schema parse answers "is it a *sensible* dish" in [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s. [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|Lesson 010]] folds the first into the problem shapes; lesson 009 keeps both doors where they stand and says so.

Note what the service receives: `parsed.value.value()` — a `NewDish` whose name is trimmed, whose price is an integer in range, and which has no id field for a smuggled one to ride in. The handler never touches `(*body)["name"]` again.

**Done when** the bad POST from the start of this lesson answers $400$ with $2$ issues, a following `GET /menu` still lists the old count, and a good POST still answers $201$ with `Location`.

## Step 3: wire change and list
<!-- bite: f3cbf241-05d6-4a65-8c72-a2604296ace6 -->

Same pattern, two more doors. `changeDish` parses before merging — an invalid sent field refuses the whole change, including its valid neighbours — and `listMenu` parses the query text it previously compared blindly, so `available=maybe` now refuses instead of listing everything:

```cpp
// src/menu/MenuController.cpp (listMenu's head, replacing availableFilter's use)
drogon::Task<> MenuController::listMenu(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback)
{
    auto parsed = menu::parseAvailableQuery(req->getParameter("available"));
    if (!parsed.ok())
    {
        callback(shared::validationError(parsed.issues));
        co_return;
    }
    auto dishes = menuService().list(parsed.value.value());
    callback(drogon::HttpResponse::newHttpJsonResponse(shared::dishListJson(dishes)));
    co_return;
}
```

## Step 3: the change handler, wired
<!-- bite: 8ee34d5f-8284-4e58-a7c8-d687bde1a14d -->

Create stands wired; the change handler follows the same pattern over its sent fields.

```cpp
// src/menu/MenuController.cpp (changeDish's head, after its getJsonObject check)
    auto parsed = menu::parseDishChanges(*body);
    if (!parsed.ok())
    {
        callback(shared::validationError(parsed.issues));
        co_return;
    }
    auto dish = menuService().change(dishId, parsed.value.value());
```

The `availableFilter` helper from [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]] leaves the file with this change — its silent fall-through was the hole, and the parse is its replacement, stated in worked example 3's counts. `getDish` and `removeDish` gain nothing: their only input is the typed path slot, whose refusal is matching work counted in [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]], as [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]] decided aloud.

Try the whole set:

```bash
curl -s -X POST http://localhost:8080/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: demo-staff-key" \
  -d '{"priceNaira": "free", "available": "maybe", "id": 999}'
curl -s "http://localhost:8080/menu?available=maybe"
curl -s -X PATCH http://localhost:8080/menu/2 \
  -H "Content-Type: application/json" -H "X-Staff-Key: demo-staff-key" -d '{}'
```

Predict all three before running: $400$ with $2$ issues on the POST, $400$ with $1$ issue on the query, $400$ with $1$ issue ("send at least one field") on the empty change — $2 + 1 + 1 = 4$ issues across the set, $0$ service calls among them.

**Done when** all three curls answer the predicted $400$s, `availableFilter` no longer exists in the controller file, and the three wired handlers are create, change and list — $3$ of $6$ menu handlers reading input at the door, the other $3$ reading the typed slot alone.

## Seeing the wiring
<!-- bite: 069b3c36-595c-49ad-bfbd-47f455417d8a -->

The three wired doors and the one unwired slot as one picture.

![Validation wired into the handlers: create, change and list each parse before the service is called, a failure answering 400 listing every issue with 0 service calls, while GET /menu/abc still matches nothing through the typed slot refusal and earns the framework 404 with no handler run, handlers wired 3 and the pin unchanged at 8](../../../images/drogon2-validate-handlers.svg)

## Validation is not business rules
<!-- bite: 56b92c5d-e1ab-4b82-9a00-f60f5898dfc1 -->

Now the line this lesson exists to draw. Validation asks: *is this a sensible request?* — answerable from the request alone. Business rules ask: *can we do this, right now?* — needing the menu's state, the kitchen's limits, the database. The answers differ because the client's next move differs:

| Problem | Example | Status | Decided by |
|---|---|---|---|
| Malformed input | price `"free"`, quantity as text | $400$ | the parse, at the door |
| Thing does not exist | dish $99$ | $404$ | the service, over the store |
| Breaks a business rule | $25$ plates when the limit is $20$; a finished dish ordered | $422$ | the service |
| No staff key | a write without the header | $401$ | the guard filter ([[backend/frameworks/drogon/02-the-core-backend/005-middleware\|lesson 005]]) |

Count the menu main track honestly: its refusals today are $400$, $401$ and $404$ — $3$ kinds, and $422$ appears $0$ times, because the menu service holds no rule beyond existence. The $422$ side of the line arrives with a service that has a rule to break: the orders practice carries dish-existence ($404$), and Mama's plate limit, if her practice service adopts it, is the first $422$ — a rule added to a service, never to a parse, because rules change for business reasons and the parse must not be hunted through when she raises the limit for owambe season.

## Seeing which status
<!-- bite: 952c7173-2841-45a1-8fd3-a81603922fe5 -->

The check order as one picture: the door decides $400$, everything after it is the service's knowledge.

![The status line in check order: malformed input is 400 at the door from the parse, a well-formed request breaking a business rule is 422 in the service such as 21 plates or a finished dish, a missing dish is 404, and on the menu main track alone every refusal is 400, 401 or 404 with 0 business-rule refusals, stated out loud](../../../images/drogon2-status-line.svg)

## Worked example 1: the bad POST, traced
<!-- bite: bda4db5e-9536-46fc-aee6-1aa66f417f8d -->

`POST /menu` with `{"priceNaira": "free", "available": "maybe", "id": 999}` and the staff key, after wiring. Walk it:

$$\begin{aligned}
\text{filter visits} &= 2 &&\text{logger, then guard: key present, pass on} \\
\text{object parses} &= 1 &&\text{getJsonObject: a JSON object is there} \\
\text{issues from parseNewDish} &= 1 + 1 &&\text{name missing, price text} \\
\text{service calls} &= \mathbf{0} &&\text{the door refused; nothing below ran} \\
\text{status} &= \mathbf{400} &&\text{validationError lists both issues} \\
\text{dishes after} &= 3 &&\text{unchanged: } 3 + 0 = 3
\end{aligned}$$

The answer body carries `{"error": "The request is not valid", "issues": [{"in": "body", "path": "name", ...}, {"in": "body", "path": "priceNaira", ...}]}` — the smuggled `available` and `id` appear nowhere, because no parse read them. A client reading $400$ knows its own code sent garbage; that sentence is worth more than the status alone.

## Worked example 2: the good POST, and the empty change
<!-- bite: 6b98d24b-f6e0-4354-b476-9a0e42549921 -->

Two requests, one of each kind. First `{"name": "  Ofada rice ", "priceNaira": 2000}` with the key: parse issues $0$, service calls $1$, dish created with the trimmed name, answer $201$ with `Location: /menu/4`, list length $3 + 1 = 4$. Then the empty change `PATCH /menu/2` with `{}`:

$$\begin{aligned}
\text{fields sent} &= 0 &&\text{no name, price or available} \\
\text{issues} &= 0 + 1 &&\text{the at-least-one-field rule adds its} \\
\text{issues} &= \mathbf{1} &&\text{one issue, status } 400 \\
\text{price of dish 2} &= 1200 &&\text{unchanged: the merge never ran}
\end{aligned}$$

The pair is the lesson in miniature: $0$ issues lets the whole journey run, $1$ issue stops it at the door, and the count between them — $0$ versus $1$ — is decided by the parse alone, before any menu knowledge exists.


## Seeing the good and empty requests
<!-- bite: fb2de66d-5015-485f-9b1e-09ab15c8ec3c -->

The pair from worked example 2 as one picture: one journey runs, one stops at the door.

![Two create requests through the wired door: a valid body trimmed and stripped passes with 0 issues, 1 service call and a 201 with Location taking the list from 3 to 4, while an empty change body refuses with 1 issue, 0 service calls and the price staying 1200](../../../images/drogon2-good-bad-post.svg)

## Worked example 3: the pin, re-derived (wiring adds no operation)
<!-- bite: 8cf5c323-741a-44d0-bf04-3f454f99f3e3 -->

$$\text{pin} = \sum_{\text{templates}} (\text{operations on that template})$$

What we know: `/` carries $1$, `/health` carries $1$, `/menu` carries $2$, `/menu/specials` carries $1$, `/menu/{dishId}` carries $3$; three wired parses declare $0$ pairs. What we want: $\text{pin} = ?$

$$\begin{aligned}
\text{pin} &= 1 + 1 + 2 + 1 + 3 &&\text{the five templates} \\
\text{pin} &= 2 + 2 + 1 + 3 &&\text{add the first pair} \\
\text{pin} &= 4 + 1 + 3 &&\text{add the next} \\
\text{pin} &= 5 + 3 &&\text{add the next} \\
\text{pin} &= \mathbf{8} &&\text{eight operations, plus } 0 \text{ from validation}
\end{aligned}$$

Classification carried whole: $5$ reads $+$ $3$ writes $= 8$, and by success status $6 \times 200$, $1 \times 201$, $1 \times 204$. Refusals by kind on the main track: $400$, $401$, $404$ — $3$ kinds, $422$ at $0$, as the status-line section counted aloud. Files unchanged: $17$.


## Seeing the pin recounted
<!-- bite: d0e83107-ac4b-4892-a6e5-777fb4b70ba2 -->

The derivation as a picture, so this recount and the steps cannot drift apart.

![The pin re-derived after wiring the parses: templates carry 1 plus 1 plus 2 plus 1 plus 3 operations for a pin of 8, classified 5 reads and 3 writes and 6 answers of 200, 1 of 201 and 1 of 204, with the three wired parses each adding 0 operations](../../../images/drogon2-pin-recount.svg)

## The C++ in this lesson
<!-- bite: b24a9228-21bd-43ad-a5a4-6ceac1bf11e0 -->

1. **Parse before service, refuse before proceed**: Each wired handler's first act after its object check is the parse, and its second branch is the refusal. The pattern is three lines long and identical in all three handlers — sameness here is the point, because a door that checks differently per handler is a door some handler forgets.
2. **`parsed.value.value()`**: The double unwrap — optional inside the result wrapper, then the shape inside that. Verbose, and deliberately so: the type at the service call says `NewDish`, never `Json::Value`, so the compiler enforces the trust boundary the parse established.
3. **A helper returning a response (`validationError`)**: [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|Lesson 006]]'s `jsonError` generalised from one message to a list. It lives in the shared header with the other translations, so the $400$'s shape is written once and [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]] can reshape it in one file.
## The C++ in this lesson: continued
<!-- bite: 11761c08-c4c4-4e34-807b-a40baf6b43e7 -->

The last two language points, numbering on from the first half.

4. **Deleting `availableFilter`**: The lesson-006 helper compared raw text and fell through on `maybe`. Its deletion is the wiring made visible: the query now passes through a description with an issues list, and a grep for the old name should find $0$ hits.
5. **No parse in `getDish`/`removeDish`**: Inputs arriving through the typed slot need no description — conversion already refused the shapes a parse would refuse. Restraint here is the lesson-008 decision spent: two mechanisms for one refusal would only disagree about the status.

## Common pitfalls and traps
<!-- bite: c287bac2-ea8d-4d01-ae6f-8f49c86e181b -->

1. **Passing the raw body past the parse.** Using `(*body)["name"]` after validating is the untrimmed name and the smuggled id walking back in. The trusted value is what the parse returned — pass `parsed.value.value()`, never the body.
2. **Validating inside the service as well.** A second check below the door either duplicates the parse or, worse, disagrees with it. Pick the door; inside, trust the shapes.
3. **Putting business rules in parses.** A $20$-plate limit written into `parseQuantity` makes Mama's owambe-season change a hunt through descriptions, and breaks the moment orders arrive from a GraphQL route or a background job that never parses. Rules live in services.
## Common pitfalls and traps: continued
<!-- bite: 4d46c215-8d7c-486f-84e3-fe1dac8f478f -->

The remaining pitfalls, numbering on from the first half.

4. **Answering $422$ for malformed input, or $400$ for a broken rule.** The client branches on the difference — fix the code, versus show the user why not. Swapping them teaches the client the wrong move.
5. **Stopping the issues list at one.** The collect-everything parse exists so the $400$ lists all problems at once. A helper that truncates the list to the first entry spends the parse's whole advantage.
6. **Wiring two handlers and forgetting the third.** Create and change wired, list still comparing raw text: the `maybe` hole survives in the one place nobody retested. Step 3's set tries all three doors for exactly this reason.

## Check your understanding
<!-- bite: ae33f4c1-981b-470a-89c1-2d99c4024125 -->

Try each one before you open the answer.

1. <!-- q: mcq id="209d7838" -->
   After wiring, `POST /menu` with `{"priceNaira": "free"}` and the staff key — what does the client get, and how many times was the service called?

   - [x] $400$ listing $2$ issues, service calls $0$
   - [ ] $400$ listing $1$ issue (the name), service calls $1$
   - [ ] $201$ with a dish whose price conversion guessed

   <details><summary>Answer</summary>

   The first. The parse collects both issues, the helper answers $400$, and the handler returns before any service call — the list still holds its old count.

   </details>

2. <!-- q: exact id="5086f346" answer="400" -->
   An order for $21$ plates (the plate limit is $20$, a service rule) arrives at a practice orders service whose parse accepts any positive whole quantity. What status does the client get?

   <details><summary>Answer</summary>

   $422$: $21$ is a sensible quantity, so it passes the door; the plate limit is a business rule, and the service refuses it there.

   </details>

3. <!-- q: gap id="9406445b" answers="parsed.value.value()" -->
   After a successful parse, the handler passes `___` to the service — never the raw body.

   <details><summary>Answer</summary>

   `parsed.value.value()`: the trusted shape the parse produced. The body still holds the untrimmed name and any smuggled fields.

   </details>

4. <!-- q: mcq id="16e590d1" -->
   Why does `getDish` call no parse function in this lesson?

   - [ ] Its input was forgotten by oversight
   - [x] Its only input is the typed `{dishId}` slot, whose refusal is matching work — a parse would check a shape that cannot arrive
   - [ ] Reads never need their input checked

   <details><summary>Answer</summary>

   The slot arrives as `int64_t`; `/menu/abc` matched nothing in [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]. The second mechanism would only disagree with the first about the status.

   </details>

5. <!-- q: open id="720b95e7" -->
   A classmate puts Mama's $20$-plate limit into the quantity parse "so it fails earlier". Give the two reasons this lesson teaches against it.

   <details><summary>Answer</summary>

   The limit needs business knowledge, not the request alone — it belongs where such rules live, in the service, so changing it for owambe season touches one line there, not a hunt through descriptions. And only the service's refusal holds for every caller: orders arriving without this route's parse would bypass a rule buried in it.

   </details>

6. <!-- q: exact id="947e40ae" answer="0" -->
   On the menu main track after this lesson, how many refusal kinds answer $422$?

   <details><summary>Answer</summary>

   $0$. The menu's refusals are $400$, $401$ and $404$ — no service rule on the main track breaks well-formed input, counted aloud in the status-line section.

   </details>

## Check your understanding: worked problems
<!-- bite: 47bca400-e240-4a82-bb04-8054783805da -->

1. <!-- q: exact id="1e786709" answer="4" -->
   Three refusals are tried in step 3's set: the bad POST ($2$ issues), the `maybe` query ($1$), the empty change ($1$). How many issues across the set?

   <details><summary>Answer</summary>

   $2 + 1 + 1 = 4$ issues, each answered $400$, with $0$ service calls among the three.

   </details>

2. <!-- q: open id="fe101170" -->
   `PATCH /menu/2` arrives with `{"priceNaira": 1400, "available": "yes"}` and the staff key. For each part: parse verdict, service calls, status, and dish $2$'s price afterwards.

   <details><summary>Answer</summary>

   The price passes, `available` as text fails its bool check — $1$ issue, so the whole change refuses at the door: service calls $0$, status $400$, price stays $1200$. Valid fields do not ride along with an invalid neighbour.

   </details>

3. <!-- q: exact id="e582ef1b" answer="3" -->
   Of the $6$ menu handlers, how many read input through a parse after this lesson (create, change, list — the rest read the typed slot)?

   <details><summary>Answer</summary>

   $3$: create, change and list. Specials reads nothing, and get/remove read the slot alone.

   </details>

4. <!-- q: mcq id="4c691120" -->
   A client sends a quantity of `"two"` to the practice orders route. Which status, and decided where?

   - [x] $400$, at the door — the parse requires a whole number
   - [ ] $422$, in the service — quantity rules live there
   - [ ] $404$, from the dish lookup

   <details><summary>Answer</summary>

   $400$ at the door. Text where a number belongs is malformed before it is anything else; the service's rules are only ever asked about well-formed quantities.

   </details>

## Practice — independent task
<!-- bite: a955eb4d-38fd-447b-96ad-e410a52220c7 -->

1. Re-run step 3's three curls plus a good POST and a good list, and record each status with its issue count — predict first, $400/400/400/201/200$ in that order.
2. If you built [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s orders practice: add Mama's plate limit as a service rule (orders over $20$ plates refused in the service, in business words, with the $422$ the status-line table promises) and a quantity parse at its door. If you did not build the practice, write the two requests — $21$ plates, quantity `"two"` — and their verdicts ($422$, $400$) in your notes with the deciding layer named for each.

**Done when** the five statuses match their predictions, a grep for `availableFilter` in the controller prints $0$, the practice (or the written verdicts) shows the $400$/$422$ line held by two different layers, and the pin re-derives to $8$ with files at $17$.

## Your project so far
<!-- bite: ff184e2e-5e8c-4480-b4d5-475090eda920 -->

```text
mama-put-api/
├── CMakeLists.txt              ← builds the app (with MenuSchemas.cpp) and the test target
├── DECISION-cpp.md             ← lesson 003's decision paragraph, unchanged
└── src/
    ├── main.cpp                ← composition root: holder, filters, handlers, run()
    ├── filters/
    │   └── RequestFilters.h    ← LoggerFilter, StaffGuardFilter (header-only)
    ├── shared/
    │   ├── Responses.h         ← dishJson, dishListJson, dishNotFound, jsonError,
    │   │                         validationError (NEW: the 400 issues list)
    │   ├── AppServices.h       ← the holder: 1 store, 1 service, install-once
    │   └── Validation.h        ← Issue, Parsed<T>
    └── menu/
        ├── Dish.h              ← Dish, NewDish, DishChanges (plain shapes)
        ├── MenuStore.h         ← IMenuStore plus MenuStore behind it
        ├── MenuStore.cpp
        ├── MenuService.h       ← the rules, over IMenuStore: unchanged by wiring
        ├── MenuService.cpp
        ├── MenuSchemas.h       ← the three descriptions of good input
        ├── MenuSchemas.cpp     ← parseNewDish, parseDishChanges, parseAvailableQuery
        ├── MenuController.h    ← the macro list: 6 operations declared
        └── MenuController.cpp  ← every input-reading handler parses at its door first
└── tests/
    └── MenuServiceTest.cpp     ← fake-store checks plus the parse checks
```

Seventeen files, $8$ operations, three doors guarded by parses and one slot guarded by matching. But look at the failure shapes: validation says `{ error, issues }`, a missing dish says `{ error }`, the guard says `{ error }`, a crash says whatever the framework says. Four ways of saying no — the next lesson chooses one shape and teaches services to speak in business words.

## Tradeoffs, limits and extensions
<!-- bite: 229cd711-ee24-4d4c-b719-727e400e6874 -->

Parsing at the door in every handler spends a visible three lines per handler on refusal plumbing that a framework validation hook would hide — in C++ there is no hook worth the name in the chosen shape, so the pattern's sameness is the discipline, and step 3's deletion of `availableFilter` is the audit that the sameness holds. The interim `{ error, issues }` $400$ shape is kept for exactly one lesson: [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]] reshapes every failure at once, and accepting two shapes for a lesson's length buys a wiring lesson that changes one thing at a time. The $422$ line's main-track emptiness ($0$ cases) is stated rather than filled with an invented rule, because a business rule adopted to illustrate a status would teach the status and misstate the menu.

## Before moving on
<!-- bite: 43008481-9879-4e9d-82d0-8fc9798d876d -->

Every request is now checked at its door, the refusals list every problem, and the status line is drawn with its empty $422$ cell counted honestly: **$3$ handlers wired, $4$ issues across step 3's set, $0$ service calls on refusal, pin still $8$.**

But the answers still say no in four different ways, and every handler still unpacks `std::optional` absences into its own $404$ translation. One shape for success and one for failure, and services that throw in business words instead of returning absences for handlers to translate, are next.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|010 — Errors and Structured Responses 1: One Shape, in Business Words]]. The `{ data, meta }` envelope, problem details, and services raising app errors with kinds instead of statuses.

## Related
<!-- bite: e6edcf18-b994-477d-ac0d-53ea408cd67a -->

- [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|008 — Input Validation 1: Describing Good Input]] — the parses wired here
- [[backend/frameworks/express/02-the-core-backend/008-validation-2|Input Validation 2 in Express]] — the same door with zod's `validate` helper
- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea in any framework

## About this lesson
<!-- bite: 46a74be0-5c0d-4c7c-8e1b-150db4f147e0 -->

- **Not run against real Drogon yet:** the wired handlers, the `validationError` helper and its interim `{ error, issues }` shape are written-not-run in this subject's chosen spelling, modelled in `scripts/diagrams/drogon_batch2.py` (bad POST $2$ issues with $0$ service calls, step-3 set $2 + 1 + 1 = 4$ issues, menu refusals $400/401/404$ with $422$ at $0$, pin $8$, files $17$), asserted there before drawing, not observed framework behaviour. The exact wording any message carries is this subject's own, as [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s About states; the shape's replacement by problem details is [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s work, stated in step 1. First real compile is LIVE entry 172, extended with this batch's handler spellings.
- **Level:** Beginner. Part of [[backend/frameworks/drogon/index|Drogon]]: one validation helper, a 400 listing every problem, and the line between validation (400) and business rules (422).
- **Sources:** this stub's topic list (one validation helper, a 400 listing every problem, validation against business rules), [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s parses and path-slot decision, and the Express validation-2 lesson read for this batch — with the Drogon divergence pinned in the open: the menu main track holds no $422$ case yet, counted at $0$ rather than filled with an invented rule.
