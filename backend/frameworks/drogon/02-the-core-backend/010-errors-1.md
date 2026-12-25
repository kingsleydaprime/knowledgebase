---
id: 0e33ea0a-8ce7-4dd7-b9de-49160e322ad8
---

# Errors and Structured Responses 1: One Shape, in Business Words

**Structured responses mean every answer, good or bad, has one predictable shape, and services state failures in business words — kinds and codes, never HTTP statuses.**

## Before you start
<!-- bite: 5bae63ef-9fcf-417a-a3a2-db24159c36b9 -->

You should already have validation wired at every door from [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|lesson 009]] — parses in create, change and list, the interim `{ error, issues }` $400$, and the status line drawn with its main-track $422$ cell counted at $0$.

After this lesson you will be able to:

1. State the two shapes every answer takes — the success envelope and the problem object — and say what each field is for.
2. Replace `std::optional` absence travelling up from services with thrown app errors carrying a kind and a code.
3. Keep every HTTP status out of the service layer: kinds travel down, statuses are chosen in one lookup.
4. Recount the pin and the kinds table, and say what part of this lesson is deliberately interim until [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]].

## What structured responses are
<!-- bite: a0489976-7df8-4fda-908c-c08a00a48e76 -->

**A structured response means every answer your API gives, good or bad, has the same predictable shape, so a client handles all of them with one piece of code.** Error handling is the part for bad answers: what each problem is called, which status it gets, what the client is told, and what only you see in the logs. This is part 1 of 2. Here the two shapes are chosen and the services learn to throw in business words. In part 2 one handler turns those throws into the shapes at a single door.

## Think of it like this
<!-- bite: c36cfee6-edc8-4bfc-bf5a-d712590042a9 -->

When a customer's order cannot be served, Mama's helpers used to each say it their own way. One says "e don finish". Another just shakes her head. Another writes "NO" on a paper. Customers got confused.

So Mama made a rule: every problem is told the same way — "Sorry, [what happened]. [What you can do]." — and she keeps a notebook behind the counter with the full story ("the gas finished at 2pm because the cylinder was faulty"), which the customer never needs to hear.

**Where the analogy stops working.** Mama can see the customer's face and explain more if they look lost. An API cannot, so the shape must carry enough for a program to decide what to do — a code it can check with an `if`, not just words for a human.

## Where we stopped
<!-- bite: c60a2553-6e37-4f2c-a33f-00d99d7a1bf2 -->

Validation 2 ended with this list of how the app says no:

| Situation | What the client gets now |
|---|---|
| bad input | $400$ `{ error, issues }` |
| dish missing | $404$ `{ error: "Dish not found" }` |
| no staff key | $401$ `{ error: "staff key required" }` |
| not an object | $400$ `{ error: "Request body must be a JSON object" }` |
| a bug in our code | whatever the framework does with an uncaught throw |

And success is a bare dish here, a bare list there. Put yourself in the shoes of the person building Mama Put's phone app: for every request they guess which shape returns. Then look inside a handler — every one unpacks an optional absence and hand-builds its own $404$ body. Forget one translation in one handler and a failure is mis-shaped for exactly the clients who trusted the shape.

## Terms used in error handling
<!-- bite: aa815557-3b38-4eb3-8ce2-a5e549998c98 -->

1. **Response envelope**: A fixed outer shape wrapping every successful answer, here `{ "data": ... }` with room beside it for extras such as a count (`meta`) when lists paginate in the listing lessons.
2. **Problem details**: The standard error shape from RFC 9457 — `type`, `title`, `status`, `detail` — served as `application/problem+json`. Using a standard means clients and tools already know how to read it; this subject adds `code` and `requestId` as its own extra fields.
3. **App error**: The thrown object services raise instead of returning absences: a kind in business words, a machine-readable code, a human detail, and optionally the validation issues. It carries no HTTP status.
4. **Kind**: The business category of a failure — invalid, unauthenticated, forbidden, not found, conflict, rule broken. One lookup turns kinds into statuses; the lookup lives with the handler, not the service.
## Terms used in error handling: continued
<!-- bite: 615036f5-2655-4e16-9516-ffa0e460af90 -->

The remaining two terms, numbering on from the first half.

5. **Operational error**: A failure you expected — bad input, a missing dish, a finished pot. Part of normal life, told to the client clearly in the problem shape.
6. **Programmer error**: Also called a **bug** — a failure nobody expected. The client gets a plain $500$ problem; the full story stays in your logs. [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|Lesson 011]] builds that door; here it is named so the shapes make sense.

## Step 1: choose the shapes
<!-- bite: 1dd800ba-8ad4-4e1c-b66f-180a6efe5eed -->

**Success** always looks like this:

```json
{ "data": { "id": 2, "name": "Beans and plantain", "priceNaira": 1200, "available": true } }
```

Lists carry their count beside the data, in a `meta` object whose later lessons add paging fields in the same seat:

```json
{ "data": [ { "id": 1, "...": "..." } ], "meta": { "count": 2 } }
```

**Errors** follow problem details, with this subject's two extra fields:

```json
{
  "type": "https://mamaput.example/problems/dish-not-found",
  "title": "Dish not found",
  "status": 404,
  "detail": "Dish 99 was not found.",
  "code": "dish-not-found",
  "requestId": "filled by lesson 011"
}
```

## Step 1: reading the problem fields
<!-- bite: c1ffeaf6-0b53-4c98-b12b-180991de4f56 -->

Both shapes stand written; each problem field's job is named here.

Read the fields as jobs. `type` names the kind of problem as a link; `title` is the short same-for-every-case phrase; `status` repeats the HTTP status so the body makes sense alone in a log; `detail` explains *this* case for a human; `code` is the short fixed word a program checks; `requestId` ties the answer to one log line. Validation failures add a seventh field, `errors`, carrying [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s issues list.

Is an envelope the only right way? No — many good APIs send bare objects and standardise only errors. The envelope is chosen here because `meta` needs a permanent seat for paging, and "it is always in `data`" is one less thing for the app developer to remember. Whichever shape a project chooses, the rule is the same: **choose once, never mix**.

**Done when** you can write both shapes from memory, name all six problem fields plus the validation seventh, and say which field a program branches on.

## Seeing the two shapes
<!-- bite: e7c8cfa0-969b-4034-9088-4a90c5beb7ca -->

Both shapes side by side — the client checks the status first, then reads `data` on success or the problem's `code` on failure.

![One shape for every answer: success is the data envelope with meta count on lists, and every error is one problem details object with type, title, status, detail, code and request id, validation adding its issues as a seventh field, where the phone app checks the status then reads data or problem code](../../../images/drogon2-two-shapes.svg)

## Step 2: one error class, in business words
<!-- bite: c960f825-9d25-4cd8-81a2-eb0c6963af7f -->

Create `src/shared/Errors.h`. Note what is missing before what is present: **no status code anywhere in the class.** The kind says what went wrong in the menu's own language; turning kinds into statuses is the handler's lookup (step 4's table, spent fully in [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]):

```cpp
// src/shared/Errors.h
#pragma once

#include "shared/Validation.h"

#include <cctype>
#include <exception>
#include <optional>
#include <string>
#include <vector>

namespace shared {

enum class ErrorKind
{
    Invalid,
    Unauthenticated,
    Forbidden,
    NotFound,
    Conflict,
    RuleBroken
};

class AppError : public std::exception
{
public:
    AppError(ErrorKind kind, std::string code, std::string message,
             std::optional<std::vector<Issue>> issues = std::nullopt)
        : kind_(kind), code_(std::move(code)),
          message_(std::move(message)), issues_(std::move(issues))
    {
    }

    ErrorKind kind() const { return kind_; }
    const std::string &code() const { return code_; }
    const std::string &message() const { return message_; }
    const std::optional<std::vector<Issue>> &issues() const { return issues_; }
    const char *what() const noexcept override { return message_.c_str(); }

private:
    ErrorKind kind_;
    std::string code_;
    std::string message_;
    std::optional<std::vector<Issue>> issues_;
};

class ValidationError : public AppError
{
public:
    explicit ValidationError(std::vector<Issue> issues)
        : AppError(ErrorKind::Invalid, "invalid-request",
                   "The request is not valid.", std::move(issues))
    {
    }
};

inline AppError notFound(const std::string &what, int64_t id)
{
    std::string lower = what;  // "Dish" -> "dish"; the only callers are these names
    if (!lower.empty())
        lower[0] = static_cast<char>(std::tolower(lower[0]));
    return AppError(ErrorKind::NotFound,
                    lower + "-not-found",
                    what + " " + std::to_string(id) + " was not found.");
}

inline AppError ruleBroken(const std::string &code, const std::string &message)
{
    return AppError(ErrorKind::RuleBroken, code, message);
}

inline AppError conflict(const std::string &code, const std::string &message)
{
    return AppError(ErrorKind::Conflict, code, message);
}

}  // namespace shared
```

## Step 2: the factories, and validation joins
<!-- bite: 16a04fd3-bbae-47c0-83c4-a547adbbf9df -->

The class stands; the code strings and the validation subclass are finished here.

The code string is built by lowercasing the name's first letter (`"Dish"` becomes `"dish"`, hence `dish-not-found`) — the only callers are `notFound("Dish", id)` and its practice siblings, so one plain transform in the factory is the whole mechanism, with a test in the test target asserting the code string. `ValidationError` is an `AppError` with kind `Invalid`, so [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]'s handler needs no special case for it: validation failures and business failures enter through the same door, told apart only by their kind.

**Done when** the header compiles, `AppError` carries kind, code, message and optional issues with no status field, and the grep `grep -n "404\|422\|401" src/shared/Errors.h` prints nothing.

## Step 3: services throw instead of returning absences
<!-- bite: 8dadcfe1-f749-41a5-bd6e-74a7b0595b46 -->

`MenuService` changes its absence contract. The store still answers `std::optional` — absence *inside* the data layer is a fact, not a failure — but the service translates that one absence into one thrown business error, so no handler ever unpacks a missing dish again:

```cpp
// src/menu/MenuService.h (absence-returning signatures change; the rest stand)
std::optional<Dish> get(int64_t id) ...;                 // becomes:
//   Dish get(int64_t id);            // throws AppError not_found
std::optional<Dish> change(int64_t id, const DishChanges &input);  // becomes:
//   Dish change(int64_t id, const DishChanges &input);  // throws as well
bool remove(int64_t id);                                // becomes:
//   void remove(int64_t id);         // throws as well
```

## Step 3: the three translated methods
<!-- bite: 04bce9b1-4f09-4eac-a793-24684e2dcae6 -->

The new signatures stand declared; the three methods now translate absence into throws.

```cpp
// src/menu/MenuService.cpp (the three translated methods; list, specials, create unchanged)
#include "shared/Errors.h"

Dish MenuService::get(int64_t id)
{
    auto dish = store_.get(id);
    if (!dish.has_value())
        throw shared::notFound("Dish", id);
    return dish.value();
}

Dish MenuService::change(int64_t id, const DishChanges &input)
{
    Dish dish = get(id);  // absence already translated, once
    if (input.hasName)
        dish.name = input.name;
    if (input.hasPrice)
        dish.priceNaira = input.priceNaira;
    if (input.hasAvailable)
        dish.available = input.available;
    return store_.replace(id, dish).value();
}

void MenuService::remove(int64_t id)
{
    if (!store_.remove(id))
        throw shared::notFound("Dish", id);
}
```

Count the translations: [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s handlers each turned absence into a $404$ body — $3$ handler translations for get, change and remove. Now the count is $1$ service translation per method, written where the absence is first known, and the HTTP vocabulary still stops above the controller: `notFound` speaks of dishes, never of statuses. The `replace(...).value()` in `change` leans on `get` having just proven the dish exists — the store's own optional there is an invariant, not a failure, and if that assumption ever stops holding the `value()` throws the stdlib's own exception into [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]'s bug door, which is the right place for an invariant break.

**Done when** the three methods throw `AppError` kinds instead of returning absence, `grep -n "optional" src/menu/MenuService.h` shows absence only where the store returns it, and the fake test from [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]] still passes (its `specials()` path never touched absence).

## Step 4: the interim catch, and the envelope helpers
<!-- bite: 5873ae38-fb98-4048-9755-9b9d22611e62 -->

Services throw; somebody must answer. [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|Lesson 011]] builds the one handler at the chain's door — for this lesson, the catch lives at each handler's own boundary, in one shared helper, so the move next lesson is mechanical. Append the two envelope builders and the problem builder to `src/shared/Responses.h`, plus the kind-to-status lookup the handler will own:

```cpp
// src/shared/Responses.h (appended inside namespace shared)
#include "shared/Errors.h"

inline Json::Value dataJson(const Json::Value &content)
{
    Json::Value json;
    json["data"] = content;
    return json;
}

inline Json::Value dishListDataJson(const std::vector<Dish> &dishes)
{
    Json::Value json;
    json["data"] = dishListJson(dishes);
    Json::Value meta;
    meta["count"] = static_cast<int64_t>(dishes.size());
    json["meta"] = meta;
    return json;
}

inline int statusFor(ErrorKind kind)
{
    switch (kind)
    {
    case ErrorKind::Invalid: return 400;
    case ErrorKind::Unauthenticated: return 401;
    case ErrorKind::Forbidden: return 403;
    case ErrorKind::NotFound: return 404;
    case ErrorKind::Conflict: return 409;
    case ErrorKind::RuleBroken: return 422;
    }
    return 500;
}

inline drogon::HttpResponsePtr problemResponse(const AppError &err,
                                                const std::string &requestId)
{
    const int status = statusFor(err.kind());
    Json::Value json;
    json["type"] = "https://mamaput.example/problems/" + err.code();
    json["title"] = err.code();  // titleFor lands with lesson 011's handler
    json["status"] = status;
    json["detail"] = err.message();
    json["code"] = err.code();
    json["requestId"] = requestId;
    if (err.issues().has_value())
    {
        Json::Value list{Json::arrayValue};
        for (const auto &issue : err.issues().value())
        {
            Json::Value entry;
            entry["in"] = issue.in;
            entry["path"] = issue.path;
            entry["message"] = issue.message;
            list.append(entry);
        }
        json["errors"] = list;
    }
    auto resp = drogon::HttpResponse::newHttpJsonResponse(json);
    resp->setStatusCode(static_cast<drogon::HttpStatusCode>(status));
    resp->setContentTypeCode(drogon::CT_APPLICATION_JSON);  // problem+json lands in 011
    return resp;
}
```

## Step 4: reshape the handlers to the pattern
<!-- bite: 0adfb0bb-d9d7-4cb4-9ec8-716fb8058c60 -->

The helpers stand ready; two handlers now try the work and catch the one error type, to be generalised in [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]].

Now reshape two handlers to the pattern [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]] generalises — try the work, catch the one error type, answer through the helper — and throws replace [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|lesson 009]]'s validation helper calls:

```cpp
// src/menu/MenuController.cpp (getDish reshaped; the other five follow the same pattern)
drogon::Task<> MenuController::getDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback,
    int64_t dishId)
{
    try
    {
        Dish dish = menuService().get(dishId);
        callback(drogon::HttpResponse::newHttpJsonResponse(
            shared::dataJson(shared::dishJson(dish))));
    }
    catch (const shared::AppError &err)
    {
        callback(shared::problemResponse(err, ""));  // requestId filled in lesson 011
    }
    co_return;
}
```

Every JSON success now wears the envelope; $204$ answers stay empty, because no content means exactly that; the two text roots stay plain text, because they are not JSON resources — both exemptions stated, not slipped. The `""` request id is the interim scar, labelled in the comment: [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]'s outermost filter mints the id and the same helper receives it for real. [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|Lesson 009]]'s `validationError` helper is deleted in this step — validation failures now throw `ValidationError` into the same catch, and its issues list rides as the problem's seventh field.

**Done when** all six handlers follow the try/catch pattern, every JSON success is enveloped, dish $99$ answers the $404$ problem with code `dish-not-found`, the bad POST answers the $400$ problem with its `errors` list, and the pin recounts to $8$.

## Seeing kinds become statuses
<!-- bite: 98b1c2c9-1abd-43ab-8380-22681b785723 -->

Services throw kinds; one lookup turns each into its status. Here is the whole table the handler owns.

![Services throw error kinds in business words with no statuses stored on the errors; one lookup by kind gives invalid 400, unauthenticated 401, forbidden 403, not found 404, conflict 409 and rule broken 422, 6 kinds for 6 statuses, while services translate each store absence into exactly 1 thrown not found so handlers unwrap 0 result objects](../../../images/drogon2-kinds-status.svg)

## Worked example 1: counting kinds, fields and translations
<!-- bite: 9eea3f02-4121-4de0-8607-5c903199e4b3 -->

Formula first — three small counts, each answering a different question:

$$\text{kinds} = 6 \qquad \text{problem fields} = 6 \text{ (} + 1 \text{ for validation)} \qquad \text{translations} = 3 - 3$$

What we know: the enum lists Invalid, Unauthenticated, Forbidden, NotFound, Conflict, RuleBroken; the problem body carries type, title, status, detail, code, requestId, and validation adds errors; handlers previously translated absence in get, change and remove. What we want: each count $=?$

$$\begin{aligned}
\text{kinds} &= 1 + 1 + 1 + 1 + 1 + 1 &&\text{six enum values} \\
\text{kinds} &= \mathbf{6} &&\text{400, 401, 403, 404, 409, 422: six statuses} \\
\text{problem fields} &= 6 &&\text{type through requestId} \\
\text{validation fields} &= 6 + 1 &&\text{errors joins as field seven} \\
\text{validation fields} &= \mathbf{7} \\
\text{handler translations} &= 3 - 3 &&\text{get, change, remove hand theirs to the service} \\
\text{handler translations} &= \mathbf{0} &&\text{handlers catch one type instead}
\end{aligned}$$

The third count is the refactor's receipt: $3$ hand-written $404$ translations became $0$, replaced by $3$ service throws wearing one kind. A missing kind in the lookup switch has nowhere to hide — the compiler warns on an unhandled enum value in a `switch` over `ErrorKind`, which is the C++ spelling of the sibling subjects' exhaustive record.

## Worked example 2: one missing dish, end to end
<!-- bite: 983a4ce0-0a65-4231-bc2f-75b42808fbfa -->

`GET /menu/99` after this lesson. Trace the throw:

| Step | Layer | Sees | Decides |
|---|---|---|---|
| $1$ | store | id $99$ | nothing there: `std::nullopt` |
| $2$ | service `get` | the absence | throw `notFound("Dish", 99)` — kind `NotFound`, code `dish-not-found` |
| $3$ | handler catch | one `AppError` | `problemResponse` — no shape logic lives here |
| $4$ | lookup | kind `NotFound` | status $404$ |

The answer: $404$, `application/problem+json`-destined body (its content type is corrected in [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]], stated in step 4), `detail` "Dish 99 was not found.", `code` `dish-not-found`, `requestId` interim-empty. Visits and log lines are [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s chain unchanged: logger $1$, guard passes the read, endpoint $1$.

## Worked example 3: the pin, re-derived (shapes add no operation)
<!-- bite: 77a5c3cd-f6ae-4b91-814c-cab80f130779 -->

$$\text{pin} = \sum_{\text{templates}} (\text{operations on that template})$$

What we know: `/` carries $1$, `/health` carries $1$, `/menu` carries $2$, `/menu/specials` carries $1$, `/menu/{dishId}` carries $3$; an error class and two envelope builders declare $0$ pairs. What we want: $\text{pin} = ?$

$$\begin{aligned}
\text{pin} &= 1 + 1 + 2 + 1 + 3 &&\text{the five templates} \\
\text{pin} &= 2 + 2 + 1 + 3 &&\text{add the first pair} \\
\text{pin} &= 4 + 1 + 3 &&\text{add the next} \\
\text{pin} &= 5 + 3 &&\text{add the next} \\
\text{pin} &= \mathbf{8} &&\text{eight operations, plus } 0 \text{ from shapes}
\end{aligned}$$

Classification carried whole: $5$ reads $+$ $3$ writes $= 8$; $6 \times 200$, $1 \times 201$, $1 \times 204$. Files, the other column: $17 + 1 = 18$, the errors header joining the shared folder.


## Seeing the pin recounted
<!-- bite: 13d5a662-4118-4ea6-8e99-645caa136c24 -->

The derivation as a picture, so this recount and the steps cannot drift apart.

![The pin re-derived after the shapes: templates carry 1 plus 1 plus 2 plus 1 plus 3 operations for a pin of 8, classified 5 reads and 3 writes and 6 answers of 200, 1 of 201 and 1 of 204, with the error class and envelope builders each adding 0 operations](../../../images/drogon2-pin-recount.svg)

## The C++ in this lesson
<!-- bite: 44274989-fbc8-4adc-bde6-4cf78ca01571 -->

1. **Exceptions as the service contract (`throw shared::notFound(...)`)**: A service promising a `Dish` either returns one or throws — there is no third state for a handler to forget to check. In C++ the promise is in the signature: `Dish get(int64_t)` has no optional to unpack.
2. **An enum class for kinds (`enum class ErrorKind`)**: Scoped names (`ErrorKind::NotFound`), no implicit conversion to integers leaking into code. The lookup `switch` over it is exhaustive by construction — add a seventh kind and forget its status, and the compiler's warning is the reminder.
3. **Deriving from `std::exception` (`class AppError : public std::exception`)**: `what()` carries the human message for logs and for any catch-all that only knows the base. `noexcept` on the override is required by the base's contract — a throwing `what()` would terminate the program mid-answer.
## The C++ in this lesson: continued
<!-- bite: b2c73f98-e755-4ddb-aa99-9d2697c28a94 -->

The last three language points, numbering on from the first half.

4. **A derived validation error (`ValidationError : AppError`)**: Catching `AppError` catches validation too, with the issues riding in the base's optional field. One catch, two producers — the interim handler already has [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]'s shape.
5. **Factory helpers (`notFound`, `ruleBroken`, `conflict`)**: Small functions building the common errors, so call sites read in business words and the code strings (`dish-not-found`) are built in exactly one place each.
6. **RAII is untouched by throwing**: The store's `lock_guard` unlocks on the throw path exactly as on returns — the destructor runs during unwinding. [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|Lesson 006]]'s lock discipline survives the contract change for free, which is half of why throwing fits C++ services.

## Common pitfalls and traps
<!-- bite: 36bd8d9c-15cf-4d29-98e0-a36c030b4152 -->

1. **Status codes in services.** A `throw AppError(404, ...)` rebuilds the coupling this lesson deletes — the same error thrown in a background job would carry an HTTP status into a place with no HTTP. Kinds down here; statuses at the handler.
2. **Keeping the optional and throwing beside it.** A service returning `std::optional<Dish>` *and* throwing on absence gives handlers two contracts to honour and guarantees one is forgotten. Pick the throw; the optional stays inside the store where absence is a fact.
3. **Catching `AppError` and doing nothing useful.** An empty catch, or one that answers success, hides the failure the throw was carrying. Catch to answer through the helper — or, in [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]], do not catch at all and let the one handler answer.
## Common pitfalls and traps: continued
<!-- bite: c2457b8d-9e1a-4a84-a2cd-668c7c3bd6b1 -->

The remaining pitfalls, numbering on from the first half.

4. **Mixing shapes during the transition.** One handler left bare while five wear envelopes breaks every client that trusts the shape. Step 4 reshapes all six in one step for exactly this reason.
5. **Letting the interim request id become permanent.** The `""` in step 4's catch is labelled scar tissue. [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|Lesson 011]]'s first act is replacing it; a problem body with an empty id in production is a log line nobody can find.
6. **Counting the error class as an operation.** `AppError` declares no route. The pin counts declared pairs: $8$ before, $8$ after, re-derived in worked example 3.

## Check your understanding
<!-- bite: a6885c6e-81fc-4e0b-a2c5-027fc8f41b3c -->

Try each one before you open the answer.

1. <!-- q: mcq id="34f12ce2" -->
   Why does `AppError` store a kind instead of an HTTP status code?

   - [x] Services throw it, and services do not know about HTTP; the one lookup picks the status
   - [ ] C++ exceptions cannot carry integers
   - [ ] Every app error is answered $500$ regardless

   <details><summary>Answer</summary>

   The kind says what went wrong in business words. The same error thrown from a background job has no status at all — the status exists only where HTTP exists.

   </details>

2. <!-- q: exact id="023dad48" answer="404" -->
   The lookup maps NotFound to $404$. A service throws `notFound("Dish", 99)`. What status does the client get?

   <details><summary>Answer</summary>

   $404$, with code `dish-not-found` — the kind chose the status, the code names the case.

   </details>

3. <!-- q: gap id="985286f0" answers="code" -->
   Of the problem fields, the one a program checks with an `if` is `___` (`"dish-not-found"`), while `detail` is for humans.

   <details><summary>Answer</summary>

   `code`. It is short, fixed, and stable; `detail` and `title` are words that may be reworded freely.

   </details>

4. <!-- q: mcq id="d673b7b5" -->
   [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|Lesson 006]]'s service returned `std::optional<Dish>` for a missing dish. What does it return now, and where did the $404$ translation go?

   - [ ] Still the optional; each handler builds its $404$
   - [x] A promised `Dish` or a thrown `AppError`; the service translates absence to `notFound`, once
   - [ ] A dish with id $0$ as a sentinel

   <details><summary>Answer</summary>

   The throw. Three handler translations became three service throws wearing one kind — worked example 1's $3 - 3 = 0$.

   </details>

5. <!-- q: open id="98e55622" -->
   A handler reshaped in step 4 passes `""` as the request id. Is that the finished design? Answer in two sentences naming what replaces it and when.

   <details><summary>Answer</summary>

   No — it is labelled interim scar tissue for exactly one lesson. [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|Lesson 011]]'s outermost filter mints a real id per request and the same helper receives it, so the field stops being empty everywhere at once.

   </details>

6. <!-- q: exact id="0e0b88a2" answer="7" -->
   A validation failure's problem body carries the $6$ standard fields plus one more. How many fields in total?

   <details><summary>Answer</summary>

   $6 + 1 = 7$: `errors` joins as the seventh, carrying the issues list.

   </details>

## Check your understanding: worked problems
<!-- bite: 40b8ea1c-d376-4bc5-b24c-3b0865e6f880 -->

1. <!-- q: exact id="134081e9" answer="422" -->
   A practice orders service throws `conflict`'s sibling `ruleBroken("too-many-plates", ...)`. The lookup maps RuleBroken to $422$. What status does the client get?

   <details><summary>Answer</summary>

   $422$: well-formed input, business rule broken — the status line [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|lesson 009]] drew, now thrown as a kind.

   </details>

2. <!-- q: open id="a2df8905" -->
   `DELETE /menu/99` with the staff key reaches the store, finds nothing, and the service throws. Walk the throw: which layer translated, which kind and code ride, and what does the handler contribute beyond the catch?

   <details><summary>Answer</summary>

   The store returns absence, the service translates it once into `notFound("Dish", 99)` (kind NotFound, code `dish-not-found`), and the handler contributes only the catch calling `problemResponse` — no shape logic of its own. Status $404$ by lookup.

   </details>

3. <!-- q: exact id="1c441275" answer="0" -->
   How many handler-side absence translations (hand-built $404$ bodies) remain after step 3's service change?

   <details><summary>Answer</summary>

   $0$: $3 - 3 = 0$ — get, change and remove all throw from the service now.

   </details>

4. <!-- q: mcq id="2eef2693" -->
   The lookup `switch` gains no case for a newly added eighth kind. In this subject's spelling, what catches the omission?

   - [ ] Nothing; the status defaults silently
   - [x] The compiler's unhandled-enum warning at the switch — the missing row is visible before any request
   - [ ] A runtime assert in the handler

   <details><summary>Answer</summary>

   The compiler. Exhaustiveness over a scoped enum is checked at build time, which is this lesson's substitute for the sibling subjects' exhaustive record types.

   </details>

## Practice — independent task
<!-- bite: e3e23a3e-fb28-4b52-b4d3-9630feab735c -->

1. Reshape any handler you left bare in step 4 (all six must wear the envelope), then update the fake test: `specials()` is unchanged, but add a check that `get(7)` over the real store's seed throws `AppError` with code `dish-not-found` for id $99$ — predict the code before running.
2. Trigger each problem kind you can reach with curl (validation $400$, missing dish $404$, no key $401$ still in the guard's old shape) and record status plus `code` for each. The guard's $401$ is next lesson's door to fold in — note its current shape beside the others.

**Done when** `grep -rn "Dish not found" src` finds no hand-built $404$ bodies outside `Errors.h`'s factory, the test's new throw check passes, every JSON success wears `data`, and the pin re-derives to $8$ with files at $18$.

## Your project so far
<!-- bite: 11287d80-cde8-46f8-8c21-c8795778ab8c -->

```text
mama-put-api/
├── CMakeLists.txt              ← builds the app (with MenuSchemas.cpp) and the test target
├── DECISION-cpp.md             ← lesson 003's decision paragraph, unchanged
└── src/
    ├── main.cpp                ← composition root: holder, filters, handlers, run()
    ├── filters/
    │   └── RequestFilters.h    ← LoggerFilter, StaffGuardFilter (old { error } shape still)
    ├── shared/
    │   ├── Responses.h         ← dishJson, dishListJson, dataJson, dishListDataJson,
    │   │                         problemResponse, statusFor, jsonError
    │   ├── Errors.h            ← NEW: ErrorKind (6), AppError, ValidationError, factories
    │   ├── AppServices.h       ← the holder: 1 store, 1 service, install-once
    │   └── Validation.h        ← Issue, Parsed<T>
    └── menu/
        ├── Dish.h              ← Dish, NewDish, DishChanges (plain shapes)
        ├── MenuStore.h         ← IMenuStore plus MenuStore behind it (absence stays optional)
        ├── MenuStore.cpp
        ├── MenuService.h       ← the rules; get/change/remove now throw AppError kinds
        ├── MenuService.cpp
        ├── MenuSchemas.h       ← the three descriptions of good input
        ├── MenuSchemas.cpp     ← hand parses, unchanged
        ├── MenuController.h    ← the macro list: 6 operations declared
        └── MenuController.cpp  ← try/catch per handler (interim), enveloped successes
tests/
└── MenuServiceTest.cpp         ← fake-store checks, parse checks, throw check
```

Eighteen files, $8$ operations, $6$ kinds with $0$ statuses stored below the handler. What stands between this and one door is plumbing: six identical catches, an empty request id, and a guard still speaking the old shape.

## Tradeoffs, limits and extensions
<!-- bite: 715396d7-5a8a-407c-b087-73823f1f8463 -->

Throwing from services spends exception machinery on expected failures — missing dishes are normal life in an API — where the optional contract spent handler translations instead. The trade is chosen because C++ exceptions unwind through RAII scopes cleanly (the store's locks release on the throw path by construction), and because one catch shape at the handler boundary is what [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]'s single door needs: six interim catches today, one filter catch tomorrow, zero per-handler logic either way. The interim empty request id and the still-JSON content type are named debts with a one-lesson term, stated in step 4 rather than left for a reader to discover in a log. The `title` field currently repeats the code; [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]'s handler derives the human title in the one place titles are made.

## Before moving on
<!-- bite: 2b96cba0-e470-491c-9184-afd4f1609149 -->

Services now speak in business words — kinds, codes, details, no statuses — and every JSON answer wears one of the two chosen shapes: **$6$ kinds, $6$ problem fields ($7$ with validation), $0$ handler translations, pin still $8$.**

But nothing yet turns those throws at a single door: six catches repeat the pattern, the request id is empty, the guard still answers in the old shape, and a genuine bug falls wherever the framework drops an uncaught throw. One handler with three doors, a request id on every request, and `{ data }` finished are next.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|011 — Errors and Structured Responses 2: One Error Handler]]. Request IDs, the outermost catch filter, the guard folded into the problem shape, and every success enveloped for good.

## Related
<!-- bite: a5e67198-d2f0-4e41-8c84-039a62bdf232 -->

- [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|009 — Input Validation 2: Checking Every Request]] — the interim $400$ shape this lesson replaces
- [[backend/frameworks/express/02-the-core-backend/009-errors-1|Errors and Structured Responses 1 in Express]] — the same shapes and kinds in a sibling subject
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea in any framework

## About this lesson
<!-- bite: 1eaabcc3-95ec-43f0-8e4c-3a08fedca96f -->

- **Not run against real Drogon yet:** `AppError`, its factories, `statusFor` and `problemResponse` are written-not-run in this subject's chosen spelling, modelled in `scripts/diagrams/drogon_batch2.py` (kinds $6$ mapping to $400/401/403/404/409/422$, problem fields $6$ and $7$ with validation, translations $3 - 3 = 0$, pin $8$, files $17 + 1 = 18$), asserted there before drawing, not observed framework behaviour. Two spellings are explicitly interim — the empty request id and the JSON content type where the finish is [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]'s `application/problem+json` — and both are stated in step 4. First real compile, including whether a throw inside a coroutine handler reaches the interim catch as modelled, is LIVE entry 172, extended with this batch's items.
- **Level:** Beginner. Part of [[backend/frameworks/drogon/index|Drogon]]: the `{ data, meta }` envelope, problem details, and services raising app errors with kinds instead of statuses.
- **Sources:** this stub's topic list (the envelope, problem details, services raising app errors with kinds), [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]–[[backend/frameworks/drogon/02-the-core-backend/009-validation-2|lesson 009]]'s optional-absence contract and interim $400$ shape, and the Express errors-1 lesson read for this batch — with the C++ divergences pinned in the open: exceptions through RAII scopes as the throw mechanism, an exhaustive enum switch as the status lookup, and no `instanceof` — validation joins `AppError` by inheritance.
