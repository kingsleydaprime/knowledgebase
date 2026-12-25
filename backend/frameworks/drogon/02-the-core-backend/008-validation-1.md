---
id: b8b3d55a-933d-406d-91fb-c4dbb1454682
---

# Input Validation 1: Describing Good Input

**Input validation means describing what good input looks like and parsing every request against that description before any of it is trusted, refusing the request if it does not fit.**

## Before you start
<!-- bite: a93e5930-50de-49fb-a0c0-d97d45f0227c -->

You should already have [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]]'s wired app: the service built over `IMenuStore` in the composition root, a fake test passing with no server, and the pin at $8$. You should also remember [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s open hole: its create handler read `(*body)["name"].asString()` and `(*body)["priceNaira"].asInt64()` with no gate at all, and [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] named that hole for this lesson.

After this lesson you will be able to:

1. Describe good input as hand-written parse functions that return a trusted shape or a list of every issue.
2. Strip unknown fields, trim text, and enforce limits at parse time, so smuggled fields never reach the service.
3. Coerce URL query text into a real boolean on purpose — or refuse it with an issue instead of silently ignoring it.
4. Say why the dish id in the path needs no schema of its own here, and recount files and the pin.

## What input validation is
<!-- bite: d3d721b6-ab3e-4782-b71f-04a71e3edc26 -->

**Input validation is checking everything a client sends — body, path and query — against a written description of what good input is, before your code uses any of it.** This is part 1 of 2. Here the descriptions get written, as parse functions, and tried on their own. In part 2 they are wired into every handler, and the refusal becomes a 400 that lists every problem at once.

There is no schema library doing this work in C++ — no reflection to enumerate a struct's fields, no `z.object` to declare them against — so the description is a function: read each named field, check its type and its limits, and either hand back a clean shape or the full list of what was wrong. Writing it by hand is the price [[backend/frameworks/drogon/02-the-core-backend/012-json-and-serialisation|lesson 012]] prices properly; the discipline — check once, at the door, then trust the shape everywhere inside — is the same as every sibling subject's.

## Think of it like this
<!-- bite: a987f101-4d19-4eb5-af6f-756a938551ed -->

Mama Put has a helper at the counter. Before an order goes to the kitchen she reads it back: "One plate of jollof, two meat, no pepper — is that right?" If the customer says "one plate of… something nice", the helper does not send that to the kitchen. She asks for a proper order and lists everything unclear in one breath.

Parsing is that helper. The kitchen — the service — only ever sees orders that already make sense.

**Where the analogy stops working.** The helper can ask follow-up questions and wait for answers. An API answers once, so its refusal must name *everything* wrong in a single reply, or the client retries blind, one guess at a time.

## Where we stopped
<!-- bite: 726bb667-8469-4332-ab11-8265414f6f12 -->

Remember [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s POST? It still works today:

```bash
curl -X POST http://localhost:8080/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: demo-staff-key" \
  -d '{"priceNaira": "free", "available": "maybe", "id": 999}'
```

Predict what lands on the menu, then look with `GET /menu`. A dish with an empty name, a price read from the text `"free"` by whatever conversion the handler's unchecked read happens to perform, and a smuggled id ignored only by luck — the handler never asked for one. Our code believed every word. Wiring in [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]] cleaned the inside of the app. Validation now guards the door.

## Terms used in validation
<!-- bite: b48f449b-2c13-4ccd-8400-60791c236438 -->

1. **Parse**: Checking a value against the description of good input and, if it passes, handing back a clean typed copy. Parsing returns new data you can trust, not a yes or no.
2. **Issue**: One thing wrong with the input, carrying where it was (`body`, `params` or `query`), which field (`path`), and a human message. A failed parse returns the whole list.
3. **Stripping**: Dropping fields the description does not mention. If a client sneaks in `"id": 999` on a create, the parsed shape simply has no id to carry it.
4. **Coercion**: Turning a value from one type into another on purpose, like the query text `"true"` into the boolean `true`. Everything in a URL is text until something converts it.
5. **Trusted shape**: The plain struct — `NewDish`, `DishChanges` from [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]] — that only a successful parse produces. Below the controller, functions receiving it may assume the name is trimmed text within its limits and the price a whole number in range.
6. **400 Bad Request**: The status for "your request is malformed; fix it before sending again". Its full shape arrives in [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|lesson 009]]; here the issues list is what it will carry.

## Step 1: the result type — a value or every issue
<!-- bite: f3c8b520-6983-4a67-ae43-019c03b1d3c8 -->

Create `src/shared/Validation.h`. One issue record, and one result wrapper every parse function returns: either the clean value, or every issue found — never a half-trusted value beside a complaint:

```cpp
// src/shared/Validation.h
#pragma once

#include <optional>
#include <string>
#include <vector>

namespace shared {

struct Issue
{
    std::string in;       // "body", "params" or "query"
    std::string path;     // the field name, e.g. "priceNaira"
    std::string message;  // for a human
};

template <typename T>
struct Parsed
{
    std::optional<T> value;
    std::vector<Issue> issues;

    bool ok() const
    {
        return issues.empty() && value.has_value();
    }
};

}  // namespace shared
```

## Step 1: why not std::expected, out loud
<!-- bite: 68a2dd26-c378-4824-bbdb-6732e39c2040 -->

The wrapper stands; the standard-version decision behind its shape is stated here rather than discovered at a compile error.

Why a hand-rolled wrapper instead of `std::expected`? Stated out loud: `std::expected` is a C++23 type, and this project's build file — [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s final form — pins C++20. Switching the standard number is a toolchain decision this subject does not make silently mid-arc, so the two-member struct above carries the same contract in C++20 clothes: `value` present exactly when `issues` copies nothing. [[backend/frameworks/drogon/02-the-core-backend/012-json-and-serialisation|Lesson 012]] returns to this choice when it prices the JSON story whole.

**Done when** the header exists, and you can say what `ok()` guarantees: a value is there, and the issues list behind it is empty.

## Step 2: parse a new dish, by hand
<!-- bite: e9562f1a-9729-4a38-a539-f6e2688f938f -->

Create the menu's parse pair. Declare the three descriptions first — create, change, and the list query — in `src/menu/MenuSchemas.h`:

```cpp
// src/menu/MenuSchemas.h
#pragma once

#include "menu/Dish.h"
#include "shared/Validation.h"

#include <drogon/drogon.h>

#include <optional>
#include <string>

namespace menu {

shared::Parsed<NewDish> parseNewDish(const Json::Value &body);
shared::Parsed<DishChanges> parseDishChanges(const Json::Value &body);
shared::Parsed<std::optional<bool>> parseAvailableQuery(const std::string &text);

}  // namespace menu
```

## Step 2: the create parse, field by field
<!-- bite: e7746215-038c-41c1-951e-2ac4378b2ea8 -->

The declarations stand; the implementation now reads the helper's script, field by field.

Then implement the create parse in `src/menu/MenuSchemas.cpp`. Read it as the helper at the counter, field by field — presence and type first, then the trimmed length, then the numeric range — collecting *every* issue instead of stopping at the first:

```cpp
// src/menu/MenuSchemas.cpp
#include "menu/MenuSchemas.h"

#include <string>

namespace menu {
namespace {

std::string trimmed(const std::string &text)
{
    const size_t first = text.find_first_not_of(" \t\r\n");
    if (first == std::string::npos)
        return "";
    const size_t last = text.find_last_not_of(" \t\r\n");
    return text.substr(first, last - first + 1);
}

void checkName(const Json::Value &body, const char *field,
               std::string &out, std::vector<shared::Issue> &issues)
{
    if (!body.isMember(field) || !body[field].isString())
    {
        issues.push_back({"body", field, std::string(field) + " must be a string"});
        return;
    }
    std::string name = trimmed(body[field].asString());
    if (name.empty())
        issues.push_back({"body", field, std::string(field) + " is required"});
    else if (name.size() > 80)
        issues.push_back({"body", field, std::string(field) + " is too long"});
    else
        out = name;
}

void checkPrice(const Json::Value &body, const char *field,
                int &out, std::vector<shared::Issue> &issues)
{
    if (!body.isMember(field) || !body[field].isIntegral())
    {
        issues.push_back({"body", field, std::string(field) + " must be an integer"});
        return;
    }
    const int64_t price = body[field].asInt64();
    if (price < 1)
        issues.push_back({"body", field, std::string(field) + " must be positive"});
    else if (price > 100000)
        issues.push_back({"body", field, std::string(field) + " is too large"});
    else
        out = static_cast<int>(price);
}

}  // namespace

shared::Parsed<NewDish> parseNewDish(const Json::Value &body)
{
    shared::Parsed<NewDish> result;
    if (!body.isObject())
    {
        result.issues.push_back({"body", "", "request body must be a JSON object"});
        return result;
    }

    NewDish dish;
    checkName(body, "name", dish.name, result.issues);
    checkPrice(body, "priceNaira", dish.priceNaira, result.issues);
    if (result.issues.empty())
        result.value = dish;
    return result;
}

// parseDishChanges and parseAvailableQuery follow in step 3

}  // namespace menu
```

Read the discipline inside the checks: type before value, every time. `isString()` runs before `asString()` is ever called, `isIntegral()` before `asInt64()` — an unchecked read of the wrong JSON type is exactly the hole [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] left, and the parse closes it by never performing one. Unknown fields (`id`, `available` on a create) are never read, so they cannot ride into the shape; that is stripping, done by omission.

**Done when** the pair compiles as part of the build (step 4 adds the file), and you can recite the create rules in order: object, name trimmed $1$–$80$, price integer $1$–$100000$.

## Step 3: changes, and the query text
<!-- bite: dfc5022c-2f77-43a4-b8ff-b1e6d26814eb -->

Append the other two descriptions to the same implementation file. A change body reuses the same field checks over whichever fields were sent — membership decides which fields exist, and an empty body is itself one issue — while the query parse coerces the available text or refuses it, closing the `available=maybe` fall-through [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] left unfiltered:

```cpp
// src/menu/MenuSchemas.cpp (appended inside namespace menu)

shared::Parsed<DishChanges> parseDishChanges(const Json::Value &body)
{
    shared::Parsed<DishChanges> result;
    if (!body.isObject())
    {
        result.issues.push_back({"body", "", "request body must be a JSON object"});
        return result;
    }

    DishChanges changes;
    bool sentAny = false;

    if (body.isMember("name"))
    {
        sentAny = true;
        checkName(body, "name", changes.name, result.issues);
        changes.hasName = result.issues.empty();
    }
    if (body.isMember("priceNaira"))
    {
        sentAny = true;
        const size_t before = result.issues.size();
        checkPrice(body, "priceNaira", changes.priceNaira, result.issues);
        changes.hasPrice = result.issues.size() == before;
    }
    if (body.isMember("available"))
    {
        sentAny = true;
        if (!body["available"].isBool())
        {
            result.issues.push_back(
                {"body", "available", "available must be a boolean"});
        }
        else
        {
            changes.hasAvailable = true;
            changes.available = body["available"].asBool();
        }
    }
    if (!sentAny)
    {
        result.issues.push_back(
            {"body", "", "send at least one field to change"});
    }
    if (result.issues.empty())
        result.value = changes;
    return result;
}

shared::Parsed<std::optional<bool>> parseAvailableQuery(const std::string &text)
{
    shared::Parsed<std::optional<bool>> result;
    if (text.empty())
    {
        result.value = std::nullopt;  // absent: unfiltered, no issue
    }
    else if (text == "true")
    {
        result.value = true;
    }
    else if (text == "false")
    {
        result.value = false;
    }
    else
    {
        result.issues.push_back(
            {"query", "available", "available must be true or false"});
    }
    return result;
}
```

## Step 3: the honesty note on hasName
<!-- bite: 9d108e70-3d69-44b1-a8e9-d713b1f5f705 -->

All three parses stand written; one coupling inside the changes parse is named before it can be mistaken for a clean split.

One honesty note on `hasName`: it is set from the name check's outcome by re-reading the issues list, which couples the flag to check order. The cleaner split — each check returning its own success — is [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|lesson 009]]'s rewrite if it ever bites; here the rule that matters is already visible: a flag is never set beside an issue for its field.

**Done when** all three parse functions exist, and you can state the query contract cold: absent unfiltered, `true`/`false` coerced, anything else one issue.

## Step 4: try the parses before wiring them
<!-- bite: 4fd55192-794b-4673-b7af-107191171a8f -->

A description nobody has run protects nothing, so try the three parses on their own before any handler calls them. Add the implementation file to the main build, let the test target link Drogon for its JSON values (the service test itself still needs none — the parser does, and the link line says so), and append three checks to `tests/MenuServiceTest.cpp`'s `main`:

```cmake
# main target gains the parser translation unit
add_executable(mama-put-api
    src/main.cpp
    src/menu/MenuController.cpp
    src/menu/MenuStore.cpp
    src/menu/MenuService.cpp
    src/menu/MenuSchemas.cpp)
```

```cmake
# test target: JSON values now come from Drogon, the service checks do not care
target_link_libraries(mama-put-test PRIVATE Drogon::Drogon)
```

## Step 4: the parse checks in the test
<!-- bite: 17808019-c8d1-4d1a-b46d-b3852c475f47 -->

The build lines stand; the three parse checks now join the test target's main.

```cpp
// tests/MenuServiceTest.cpp (appended before the final return in main)
{
    Json::Value body;
    body["name"] = "  Ofada rice ";
    body["priceNaira"] = 2000;
    body["id"] = 999;
    auto parsed = menu::parseNewDish(body);
    assert(parsed.ok());
    assert(parsed.value->name == "Ofada rice");
    assert(parsed.value->priceNaira == 2000);

    Json::Value bad;
    bad["priceNaira"] = "free";
    auto failed = menu::parseNewDish(bad);
    assert(!failed.ok() && failed.issues.size() == 2);

    auto query = menu::parseAvailableQuery("maybe");
    assert(!query.ok() && query.issues.size() == 1);
}
```

## Step 4: predict, then build
<!-- bite: 47f03f33-71e5-43e9-93e6-3e9f04554290 -->

The build lines stand; the three verdicts are predicted in words before any target runs.

Predict the three verdicts before building: trimmed name with the smuggled id stripped and $0$ issues; $2$ issues (name, then price) on the bad body; $1$ issue on `maybe`, where [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] silently listed everything. Worked examples 1–3 trace exactly these, with the boundary cases added.

**Done when** both targets build, `mama-put-test` runs all its checks green, and no handler calls a parse function yet — that wiring is [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|lesson 009]], deliberately next.

## Seeing the parses
<!-- bite: e2b4b51c-e2c2-440c-a1ce-777777810aba -->

The door as one picture: body in, checks field by field, clean shape or the whole issue list out.

![Hand parsing at the door: a create body with a smuggled id is checked field by field, the name trimmed and the price ranged, unknown fields stripped, so either a clean NewDish with name Ofada rice at 2000 reaches the service or every issue is listed once with 2 issues and 0 service calls, with no schema library and no reflection anywhere](../../../images/drogon2-parse-door.svg)

## Worked example 1: a valid body, trimmed and stripped
<!-- bite: d3f70110-2063-4d9a-b00d-24898bc1c5c2 -->

Formula first — the issue count is the parse's whole verdict, counted field by field:

$$\text{issues} = \text{name issues} + \text{price issues} \qquad \text{value present} \iff \text{issues} = 0$$

What we know: the body is `{"name": "  Ofada rice ", "priceNaira": 2000, "id": 999, "available": false}`. What we want: the parsed shape, and $\text{issues} = ?$

$$\begin{aligned}
\text{name present and string} &= 1 &&\text{check passes} \\
\text{trimmed name} &= \text{Ofada rice} &&\text{two spaces each side removed} \\
\text{name length in range} &= 10 \le 80 &&\text{1 to 80, passes} \\
\text{price integer in } 1..100000 &= 2000 &&\text{passes} \\
\text{issues from name} + \text{issues from price} &= 0 + 0 &&\text{copy the counts} \\
\text{issues} &= \mathbf{0} &&\text{value present: NewDish}\{\text{Ofada rice}, 2000\}
\end{aligned}$$

The smuggled fields deserve their own line in this trace: `id` and `available` were never read, so the shape carries $4 - 2 = 2$ fields, not $4$ — stripping by omission, no field list to maintain beyond the two the description names.

## Worked example 2: every problem at once
<!-- bite: b33ffbd8-1423-431c-8b1d-17ed9a6e5885 -->

Same formula, hostile body — `{"priceNaira": "free"}`, no name at all:

$$\begin{aligned}
\text{name issues} &= 1 &&\text{missing: must be a string} \\
\text{price issues} &= 1 \text{ more} &&\text{text, not an integer} \\
\text{issues} &= 1 + 1 &&\text{collect, do not stop early} \\
\text{issues} &= \mathbf{2} &&\text{both named, in field order}
\end{aligned}$$

The helper at the counter lists everything unclear in one breath — that completeness is the entire reason parsing collects instead of returning at the first failure. [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|Lesson 009]] turns this list into the 400 body; here it is already the parse's verdict.

## Seeing the outcomes side by side
<!-- bite: 901131e0-26b5-4e8d-a6f8-ef18807fabe3 -->

The valid, invalid and boundary verdicts as one picture — look for the counts $0$, $2$ and $1$.

![Three parse results and their boundaries: a valid body trimmed and stripped with 0 issues, a body with a text price listing 2 issues at once, and the query available maybe refused with 1 issue instead of an unfiltered list, with name lengths 80 passing and 81 failing and prices 100000 passing and 100001 failing](../../../images/drogon2-parse-outcomes.svg)

## Worked example 3: boundaries and the query
<!-- bite: ad52bef1-0da7-402c-9580-a5bdc95530c3 -->

Four fresh verdicts, each decided by one comparison:

| Input | Test | Verdict |
|---|---|---|
| name of $80$ characters | $80 \le 80$ | passes |
| name of $81$ characters | $81 > 80$ | $1$ issue: too long |
| price $100000$ | $100000 \le 100000$ | passes |
| price $100001$ | $100001 > 100000$ | $1$ issue: too large |
| `available` absent | empty text | unfiltered, $0$ issues |
| `available=maybe` | neither `true` nor `false` | $1$ issue at the query door |

Counts, one operation per line where they combine: the two boundary pairs each contribute $1$ passing and $1$ failing verdict, $2 + 2 = 4$ decisions; the query rows contribute $0 + 1 = 1$ issue between them. [[backend/frameworks/drogon/02-the-core-backend/004-routing|Lesson 004]]'s menu answered `maybe` with all $3$ dishes and no complaint; the parse answers with one issue and no list at all — the hole, closed at the description rather than in a handler branch.

## The path id needs no schema here, out loud
<!-- bite: 4673d980-52d7-4a14-811d-1041eae938fe -->

The Express sibling validates its path parameter with a digits-only schema, because its `:id` arrives as text and anything — letters included — reaches the handler. Drogon's typed slot already decided this case in [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]: `{dishId}` arrives as `int64_t`, converted before the handler runs, and `/menu/abc` matches no template at all, earning the framework's 404 without visiting a filter. Writing a `DishId` parse on top of that would check a value that cannot arrive in the bad shape — a second door on a wall the slot already built. So this subject's validation covers body and query, and the path slot's matching refusal stays matching work, counted where [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] counted it. The divergence is stated, not smoothed over: where a sibling's bad id is a 400 with an issue, ours is a framework 404 with no handler run, and [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]] keeps that door exactly as it stands.

## Worked example 4: the pin, re-derived (validation adds no operation)
<!-- bite: 480ab890-8aaa-4b5e-92ca-a648e6876e2c -->

$$\text{pin} = \sum_{\text{templates}} (\text{operations on that template})$$

What we know: `/` carries $1$, `/health` carries $1$, `/menu` carries $2$, `/menu/specials` carries $1$, `/menu/{dishId}` carries $3$; three parse functions declare $0$ pairs. What we want: $\text{pin} = ?$

$$\begin{aligned}
\text{pin} &= 1 + 1 + 2 + 1 + 3 &&\text{the five templates} \\
\text{pin} &= 2 + 2 + 1 + 3 &&\text{add the first pair} \\
\text{pin} &= 4 + 1 + 3 &&\text{add the next} \\
\text{pin} &= 5 + 3 &&\text{add the next} \\
\text{pin} &= \mathbf{8} &&\text{eight operations, plus } 0 \text{ from parsing}
\end{aligned}$$

Classification carried whole: $5$ reads $+$ $3$ writes $= 8$; $6 \times 200$, $1 \times 201$, $1 \times 204$ by success status. Files, the other column: $14 + 3 = 17$ — `Validation.h`, `MenuSchemas.h`, `MenuSchemas.cpp`.


## Seeing the pin recounted
<!-- bite: a3bc73ae-5a02-49c4-8e0b-34dcff17c46d -->

The derivation as a picture, so this recount and the steps cannot drift apart.

![The pin re-derived after the parses: templates carry 1 plus 1 plus 2 plus 1 plus 3 operations for a pin of 8, classified 5 reads and 3 writes and 6 answers of 200, 1 of 201 and 1 of 204, with the three parse functions each adding 0 operations](../../../images/drogon2-pin-recount.svg)

## The C++ in this lesson
<!-- bite: a8433d91-929b-4ec2-9901-2d15ac6f9e4e -->

1. **A template result (`Parsed<T>`)**: One wrapper shape for every parse, parameterised on the trusted type it may produce. `Parsed<NewDish>`, `Parsed<DishChanges>` and `Parsed<std::optional<bool>>` share the contract — value if and only if no issues — without a macro or a base class.
2. **Type check before conversion (`isString()`, `isIntegral()`, `isBool()`)**: Each JSON accessor runs only after its guard passes. An unchecked `asString()` on a numeric field is undefined territory in the library's terms; the parse's order — guard, then read — is the whole safety story.
3. **`find_first_not_of` / `substr` trimming**: Hand-trimming with the string algorithms the standard library already carries. No regex engine is needed to remove four whitespace characters, and none is introduced.
## The C++ in this lesson: continued
<!-- bite: 3c8ee6d0-56f3-41cd-928e-d77d0352cc6b -->

The last three language points, numbering on from the first half.

4. **Check functions writing through references (`checkName(..., std::string &out, ...&issues)`)**: Small single-field descriptions composed by the parse functions. Each appends its own issues and writes its output only on success, so composition order never hides a failure.
5. **Membership as existence (`isMember`)**: PATCH semantics from [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]], kept: sent fields are the ones checked and copied, unsent fields keep the changes struct's flags unset. The parse decides "sent but invalid" from "not sent" by membership first, value second.
6. **No exceptions in parsing**: Failures travel as data in the issues list, collected to the end. Throwing at the first bad field would lose every later field's verdict — the exact behaviour worked example 2 exists to prevent.

## Common pitfalls and traps
<!-- bite: 7c0f8e90-98a1-4b61-be79-9b5cedd0838a -->

1. **Reading before checking.** `body[field].asString()` on a numeric field trusts the client to have sent the right type. Guard first, read second, every field — the parse's order is not a style preference.
2. **Stopping at the first issue.** Returning early on a bad name hides the bad price behind it, and the client fixes one problem per round trip. Collect all, then answer once.
3. **Validating the path id anyway.** The typed slot already refuses non-integer text by matching. A schema on top checks a shape that cannot arrive and teaches the wrong lesson about which door refused.
## Common pitfalls and traps: continued
<!-- bite: 86b2fde4-9772-41d6-b69f-31a4d593f4f2 -->

The remaining pitfalls, numbering on from the first half.

4. **Letting unknown fields ride along.** Copying the whole body into the shape — id included — is mass assignment wearing a parse's clothes. The description names its fields; everything else is stripped by never being read.
5. **No maximum on text.** A name check with a minimum and no maximum accepts a megabyte of letters into every list answer. Every text field gets its ceiling here, stated where the client can read it.
6. **Treating present-but-invalid query text as absent.** `available=maybe` silently unfiltered was [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s hole. Absent means unfiltered; present means coerced or refused, with nothing in between.

## Check your understanding
<!-- bite: 98faa3ed-857c-4465-8bbc-285c86d50e70 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1a3e5eb5" -->
   A create body is `{"name": " Suya ", "priceNaira": 800, "available": false}`. What does the parse hand back?

   - [x] A `NewDish` with name `Suya` and price $800$ — trimmed, `available` stripped
   - [ ] The body unchanged, spaces and all
   - [ ] A failure, because `available` is not part of a create

   <details><summary>Answer</summary>

   The first. The description names two fields: the name is trimmed, the price checked, and the smuggled `available` is never read.

   </details>

2. <!-- q: exact id="90de9668" answer="2" -->
   The body `{"priceNaira": "free"}` is parsed for a create. How many issues come back?

   <details><summary>Answer</summary>

   $2$: the missing name and the text price — collected together, not stopped at the first.

   </details>

3. <!-- q: gap id="1294e268" answers="isString()" -->
   Before any `asString()` read on a JSON field, the parse first calls `___` on that field.

   <details><summary>Answer</summary>

   `isString()` — type check before conversion, every field. The same order holds for `isIntegral()` and `isBool()`.

   </details>

4. <!-- q: mcq id="f0ffdee0" -->
   `GET /menu?available=maybe` arrives after this lesson's parses exist (wiring is next lesson). What does the query parse verdict say?

   - [ ] Unfiltered, $0$ issues — as [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] behaved
   - [x] $1$ issue at the query door: `available` must be `true` or `false`
   - [ ] `false`, coerced by default

   <details><summary>Answer</summary>

   One issue. Present-but-invalid is refused at the description; only absent text means unfiltered.

   </details>

5. <!-- q: open id="95b2963d" -->
   Why does this subject write no `DishId` parse for `/menu/{dishId}`, when a sibling subject does?

   <details><summary>Answer</summary>

   The slot arrives typed as `int64_t` — non-integer text matches no template and earns the framework 404 before any handler runs. A parse would check a shape that cannot arrive; the refusal is matching work, already counted in [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]].

   </details>

6. <!-- q: exact id="0dd592d3" answer="8" -->
   Three parse functions now exist and declare $0$ operations, over templates carrying $1 + 1 + 2 + 1 + 3$. What is the pin?

   <details><summary>Answer</summary>

   $1 + 1 + 2 + 1 + 3 = 8$ operations, $5$ reads and $3$ writes. Descriptions are not operations.

   </details>

## Check your understanding: worked problems
<!-- bite: 24cc6b3c-cf3d-4e2d-ab05-2335b4ad48a6 -->

1. <!-- q: exact id="9d3cb84c" answer="1" -->
   A changes body is `{"priceNaira": 100001}`. The name and available fields are absent. How many issues come back?

   <details><summary>Answer</summary>

   $1$: the price is over its maximum. Absent optional fields in a change body are not issues — only sent-and-invalid ones are.

   </details>

2. <!-- q: exact id="ec0a8d77" answer="1" -->
   An empty changes body `{}` is parsed. How many issues come back, and what is the single rule behind the count?

   <details><summary>Answer</summary>

   $1$ issue: "send at least one field to change". An empty change would change nothing, so the description refuses it as a whole.

   </details>

3. <!-- q: open id="e761d867" -->
   A body carries `{"name": "Ofada rice", "priceNaira": 2000, "id": 999}` to the create parse. Walk the three fields: which two reach the shape, and what happens to the third?

   <details><summary>Answer</summary>

   Name and price pass their checks and form the `NewDish`. The `id` is never read — stripping by omission — so the shape has no id field to smuggle, and the store assigns the real next id on creation.

   </details>

4. <!-- q: mcq id="b655e6e2" -->
   Why a hand-rolled `Parsed<T>` instead of `std::expected<T, ...>` in this project?

   - [ ] `std::expected` cannot hold a vector of issues
   - [x] `std::expected` is C++23, and the build file pins C++20 — the struct carries the same contract without a silent standard change
   - [ ] Templates are banned above the controller

   <details><summary>Answer</summary>

   The second. The wrapper's contract — value exactly when no issues — is spelled in the header in C++20 clothes, and [[backend/frameworks/drogon/02-the-core-backend/012-json-and-serialisation|lesson 012]] revisits the choice with the standard question in the open.

   </details>

## Practice — independent task
<!-- bite: d8e1ec89-13b8-48f0-a248-fcf514edcae9 -->

Extend the test target's checks, predicting each verdict before running:

1. A name of $81$ characters with an otherwise valid body: expect exactly $1$ issue.
2. A changes body `{"available": "yes"}`: expect exactly $1$ issue, at `available`.
3. The query texts `true`, `false` and `` (absent): expect values `true`, `false` and no filter, each with $0$ issues.

**Done when** all three predictions match the run, the test target still exits $0$ overall, and your notes state the three query verdicts with their issue counts ($0$, $0$, $0$ on the passes; $1$ on `maybe`).

## Your project so far
<!-- bite: 71885f2e-1c4c-42ef-a4b5-06fcb2ad46b8 -->

```text
mama-put-api/
├── CMakeLists.txt              ← builds the app (with MenuSchemas.cpp) and the test target
├── DECISION-cpp.md             ← lesson 003's decision paragraph, unchanged
└── src/
    ├── main.cpp                ← composition root: holder, filters, handlers, run()
    ├── filters/
    │   └── RequestFilters.h    ← LoggerFilter, StaffGuardFilter (header-only, unchanged)
    ├── shared/
    │   ├── Responses.h         ← dishJson, dishListJson, dishNotFound, jsonError
    │   ├── AppServices.h       ← the holder: 1 store, 1 service, install-once
    │   └── Validation.h        ← NEW: Issue, Parsed<T> — value or every issue
    └── menu/
        ├── Dish.h              ← Dish, NewDish, DishChanges (plain shapes, no framework)
        ├── MenuStore.h         ← IMenuStore plus MenuStore behind it
        ├── MenuStore.cpp
        ├── MenuService.h       ← the rules, over IMenuStore: unchanged by parsing
        ├── MenuService.cpp
        ├── MenuSchemas.h       ← NEW: the three descriptions of good input
        ├── MenuSchemas.cpp     ← NEW: hand parses — checks, trims, strips, coerces
        ├── MenuController.h    ← the macro list: 6 operations declared
        └── MenuController.cpp  ← translation only; parses nothing yet (lesson 009 wires)
tests/
└── MenuServiceTest.cpp         ← service checks over the fake, plus the parse checks
```

Seventeen files on the main track, $8$ operations pinned, descriptions written and tried — and not one handler calls them yet. A schema in a file protects nothing, which is [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|lesson 009]]'s whole point.

## Tradeoffs, limits and extensions
<!-- bite: 3e88c648-692c-49cc-a73d-4ab90319d70c -->

Hand-written parses cost lines where a schema library costs a declaration: each field's type guard, range check and message is spelled in the implementation, and the spelling must be maintained with the struct it describes — add a field to `Dish` and forget the parse, and the field is stripped from every create, silently. That is the reflection gap priced in full in [[backend/frameworks/drogon/02-the-core-backend/012-json-and-serialisation|lesson 012]]; the compensation kept here is that stripping-by-omission makes the failure mode *absence* rather than a smuggled value, and the test target's parse checks are where a forgotten field gets caught. The `Parsed<T>` wrapper spends one template where `std::expected` would spend a standard number; the build file's C++20 pin is the deciding fact, stated in step 1 rather than discovered at a compile error.

## Before moving on
<!-- bite: 49f421d3-385d-4293-928b-94dd9050984e -->

You can describe good input as parse functions, trim and strip and bound every field by hand, coerce query text or refuse it, and state why the path id needs no description of its own: **valid $0$ issues, hostile $2$, `maybe` $1$, pin still $8$, files $17$.**

But a description in a file protects nothing: no handler calls these parses, so the bad POST from the start of this lesson still creates its nameless dish. Checking every request at the door — and drawing the line between a malformed request and a broken business rule — is next.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|009 — Input Validation 2: Checking Every Request]]. One validation helper in the controller, a 400 listing every problem, and validation (400) against business rules (422).

## Related
<!-- bite: 5b9563bf-dab5-4d6e-a042-720f8497c873 -->

- [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|007 — Wiring Dependencies]] — the holder and interface seam these parses feed
- [[backend/frameworks/express/02-the-core-backend/007-validation-1|Input Validation 1 in Express]] — the same descriptions as zod schemas
- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea in any framework

## About this lesson
<!-- bite: 9436b336-385c-481e-a450-b458bad94389 -->

- **Not run against real Drogon yet:** the parse functions, the `Parsed<T>` wrapper and the test-target link change are written-not-run shapes in this subject's chosen spelling, built from the JSON accessors [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]–[[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]] already use (`isMember`, `asString`, `asInt64`, `asBool`) plus their type guards (`isString`, `isIntegral`, `isBool`, `isObject`), whose exact behaviour on your recorded package is a live item. What is modelled and asserted is the logic: valid body $0$ issues with trimming and stripping, hostile body $2$ issues, query `maybe` $1$ issue, boundaries $80/81$ and $100000/100001$, pin $8$, files $14 + 3 = 17$ — in `scripts/diagrams/drogon_batch2.py`, asserted before drawing. First real compile and the test target's first run are LIVE entry 172, the batch-1 entry extended with this batch's items.
- **Level:** Beginner. Part of [[backend/frameworks/drogon/index|Drogon]]: describing good input by hand — stripping, coercion, and one parse giving one trusted shape.
- **Sources:** this stub's topic list (describing good input, stripping unknown fields, coercing URL text, one schema giving one type), [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] and [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s named validation hole and typed-slot decision, and the Express validation lesson read for this batch — with Drogon divergences pinned in the open: hand-written parse functions instead of zod, a C++20 `Parsed<T>` instead of C++23 `std::expected`, and no path-id schema because the typed slot already refuses by matching.
