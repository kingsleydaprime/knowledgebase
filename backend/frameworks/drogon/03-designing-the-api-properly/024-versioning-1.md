---
id: 75b17a96-6ff8-4f4a-8725-10023875457f
---

# Versioning 1: Breaking Changes and Presenters

**API versioning is keeping an old shape of your API working while you offer a new one.**

## Before you start
<!-- bite: 69f7b95d-8e23-414a-ab97-65a0f469913b -->

You should have the menu's list from [[backend/frameworks/drogon/03-designing-the-api-properly/020-listing-1|020 — Pagination, Filtering, Searching, Sorting and Field Selection 1]], `MenuSchemas` from [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|008 — Input Validation 1]], and the API at $16$ operations after [[backend/frameworks/drogon/03-designing-the-api-properly/023-indexes-and-query-plans-2|023 — Indexes and Query Plans 2]].

After this lesson you will be able to:

1. Tell a change that breaks clients from one that doesn't.
2. Compare the four ways to ask for a version, and choose one.
3. Send one dish in two shapes, from two small functions.
4. Read a new kind of input without changing the service.

## What API versioning is
<!-- bite: eb2b98d4-996b-4836-a5d6-8322720687ca -->

A phone app shows Mama's prices by reading `priceNaira`. The payments team works in **kobo**, the smaller unit, and wants every price as `{"amount": 150000, "currency": "NGN"}`.

If you rename the field, the new clients are happy and every phone with the old app shows an empty price. You can't make people update their phones. If you don't rename it, the payments team is stuck.

So you keep both. The old clients ask for version 1 and get exactly what they always got. The new ones ask for version 2.

The trick is to do it without writing Mama Put twice. The rules, the store and the database stay as they are. Only the **shape at the door** changes.

## Think of it like this
<!-- bite: 232c36ce-fccf-44da-886f-ee2af00369be -->

Mama speaks Yoruba and English. A customer asks in Yoruba and is answered in Yoruba. The next one asks in English. It's the same pot, the same price and the same Mama. She only changes the words.

She doesn't keep two kitchens, one for each language.

**Where the picture stops working:** Mama can hear which language you're speaking. An API can't guess. The client has to say which version it wants, every time.

## Terms used in this lesson
<!-- bite: 27040009-1b6e-4936-b7fd-44a86832b231 -->

1. **Breaking change**: This is a change that makes a correct old client stop working.
2. **Version**: This is a shape of the API that you promise to keep.
3. **Presenter**: This is a function that turns your own object into the shape one version sends.
4. **Kobo**: This is a hundredth of a naira, so ₦1 is $100$ kobo.

## Step 1: what breaks a client?
<!-- bite: e13b2943-00ef-491a-98f1-8498b1799b58 -->

Most changes don't need a new version. Ask one question: **would a client written last year still work?**

![Safe changes add something a client can ignore, and breaking changes remove, rename or tighten something it relies on](../../../images/drogon4-breaking.svg)

The dangerous one is the change that looks like nothing. Suppose `priceNaira` keeps its name but starts to hold kobo. No client crashes. The app just shows jollof for ₦150,000.

So the first rule is **add, don't change**. If a new field beside the old one is enough, do that, and don't make a version at all. We'll build a real version 2 because payments also needs to **send** prices in kobo, and because one day you'll need to know how.

## Step 2: four ways to ask
<!-- bite: 5bd81234-e138-48db-adbb-87ba058ac6d6 -->

| Way | Example | Good | Not so good |
|---|---|---|---|
| In the path | `/v2/menu` | you can see it in every log and browser | the address changes |
| In a header | `Api-Version: 2` | one address | easy to forget, and caches must be told |
| In the media type | `Accept: application/vnd.mamaput.v2+json` | closest to how HTTP was designed | hard to type and to test |
| In the query | `/menu?version=2` | simple | gets mixed up with the filters |

We'll use the **path**. When something goes wrong at midnight, you can read the version in the log line.

Orders stay as they are. Their shape isn't changing, so giving them a `/v2` would only make two addresses for the same thing.

In this lesson we make the two shapes. The addresses come in the next one.

## Step 3: one dish, two presenters
<!-- bite: aab0d5ec-03ea-498d-bcbc-d305992d96eb -->

`dishJson` has been writing the only shape we had. Now it becomes one of two, in a new file, `src/menu/MenuVersions.cpp`:

```cpp
Json::Value dishV1(const Dish &dish)
{
    return shared::dishJson(dish);  // exactly what it always was
}

Json::Value dishV2(const Dish &dish)
{
    Json::Value json = shared::dishJson(dish);
    json.removeMember("priceNaira");
    json["price"]["amount"] = static_cast<int64_t>(dish.priceNaira) * 100;  // kobo
    json["price"]["currency"] = "NGN";
    return json;
}
```

`Dish` hasn't changed, and the database still keeps whole naira.

The cast comes **before** the multiplication. Two `int`s multiplied give an `int`, which may be too small for the answer, as worked example 2 shows.

## Seeing one dish, two ways
<!-- bite: 9bd56bf5-7777-46c8-9153-35ead1b319ff -->

![One stored dish costing 1500 naira goes to version 1 as priceNaira 1500 and to version 2 as 150000 kobo with a currency](../../../images/drogon4-two-shapes.svg)

Each presenter is a translator at the door. If you change how `Dish` is stored, you change the presenters, and no client notices.

It also protects you from yourself. A field gets into the API only when somebody writes a line that puts it there.

## Step 4: reading version 2's price
<!-- bite: b24575a9-f999-4567-91dd-5b8aab7917f1 -->

Clients of version 2 also **send** the new shape. This goes beside `checkPrice` in `MenuSchemas.cpp`:

```cpp
void checkMoney(const Json::Value &body, int &naira, std::vector<shared::Issue> &issues)
{
    const Json::Value &price = body["price"];
    if (!price.isObject() || !price["amount"].isInt64() || price["currency"] != "NGN")
    {
        return issues.push_back({"body", "price", "price needs an amount in kobo, and NGN"});
    }
    const int64_t kobo = price["amount"].asInt64();
    if (kobo < 100 || kobo > 10'000'000)
        issues.push_back({"body", "price.amount", "amount must be from 100 to 10000000"});
    else if (kobo % 100 != 0)
        issues.push_back({"body", "price.amount", "amount must be a multiple of 100"});
    else
        naira = static_cast<int>(kobo / 100);
}
```

`parseNewDishV2` is `parseNewDish` with `checkMoney` in place of `checkPrice`. Both give back the same `NewDish`, so the service never learns that version 2 exists. `parseDishChangesV2` works the same way.

## Why refuse 150,050 kobo?
<!-- bite: e2e1ff8e-a647-4c1f-bbad-eeb01a78d4cd -->

That's ₦1500.50, and our column holds whole naira. We have three choices:

1. **Round it.** The client sends one price and reads back another. Nobody trusts an API that changes their numbers.
2. **Store kobo.** This is the best long-term answer, but it means a migration, and a change to every total.
3. **Refuse it, and say why.** The client finds out at once, and nothing is lost.

We take the third for now. Mama doesn't sell anything for fifty kobo.

Notice that we never use `double` for money. A computer can't hold $0.1$ exactly, and small errors add up. Whole kobo in an integer is always exact.

## Step 5: everything that differs, in one place
<!-- bite: 19c02c8a-0445-445d-a376-be65f8ca2565 -->

What's different between the versions? The shape going out, the two shapes coming in, and the words used for sorting and for `fields`. Put them together in `src/menu/MenuVersions.h`:

```cpp
struct MenuVersion
{
    Json::Value (*present)(const Dish &);
    shared::Parsed<NewDish> (*readNew)(const Json::Value &);
    shared::Parsed<DishChanges> (*readChanges)(const Json::Value &);
    std::map<std::string, std::string> sortable;  // the client's word, our column
    std::vector<std::string> fields;              // what ?fields= may name
    int priceUnit;                                // how many units make one naira
};

extern const MenuVersion kV1;
extern const MenuVersion kV2;
```

The first three lines are **function pointers**: variables that hold a function. Read `Json::Value (*present)(const Dish &)` as "`present` is a function that takes a dish and returns JSON".

## Step 5: the two versions
<!-- bite: ad49b769-5c17-490f-a10f-fbfd9910ccf5 -->

```cpp
// src/menu/MenuVersions.cpp
const MenuVersion kV1{
    dishV1, menu::parseNewDish, menu::parseDishChanges,
    {{"id", "id"}, {"name", "name"}, {"priceNaira", "price_naira"}},
    {"id", "name", "priceNaira", "available", "portionsLeft"},
    1};

const MenuVersion kV2{
    dishV2, menu::parseNewDishV2, menu::parseDishChangesV2,
    {{"id", "id"}, {"name", "name"}, {"price", "price_naira"}},
    {"id", "name", "price", "available", "portionsLeft"},
    100};
```

Look at `sortable`. A client of version 2 says `sort=price`, and one of version 1 says `sort=priceNaira`. Both words lead to the same column. The allow-list from [[backend/frameworks/drogon/03-designing-the-api-properly/020-listing-1|020 — Pagination, Filtering, Searching, Sorting and Field Selection 1]] was already a small translator.

If you ever make a version 3, you'll write one more block like these, and nothing else in the app will move.

## Step 5: a handler that doesn't ask
<!-- bite: 04e2ed4e-2ab9-4223-a20e-342f2a74aa1f -->

A handler now receives the version and uses it, without looking at which one it is:

```cpp
drogon::Task<drogon::HttpResponsePtr> createDish(const MenuVersion &version,
                                                 drogon::HttpRequestPtr req)
{
    const auto body = req->getJsonObject();
    if (!body)
        throw shared::ValidationError({{"body", "", "request body must be a JSON object"}});
    const auto input = version.readNew(*body);
    if (!input.ok()) throw shared::ValidationError(input.issues);
    const Dish dish = co_await menuService().create(*input.value);
    auto resp = drogon::HttpResponse::newHttpJsonResponse(
        shared::dataJson(version.present(dish)));
    resp->setStatusCode(drogon::k201Created);
    resp->addHeader("Location", req->path() + "/" + std::to_string(dish.id));
    co_return resp;
}
```

There's no `if (version == 2)` anywhere. It returns its answer instead of calling a `callback`. Drogon accepts both.

**Done when** all eight handlers have this form, the controller calls them with `kV1`, and no answer has changed.

## Worked example 1: safe or breaking?
<!-- bite: 3b1adc05-4969-47e3-bc5b-d6b30b93cdd2 -->

| Change | Would last year's client still work? | |
|---|---|---|
| Add `spicy` to a dish | It ignores the new field | Safe |
| Rename `available` to `onSale` | It looks for `available` | **Breaking** |
| Allow $120$ characters, not $80$ | All it sends is still accepted | Safe |
| Allow only $40$ characters | Some names are now refused | **Breaking** |
| Answer 202 instead of 201 for a new order | It checks for 201 | **Breaking** |
| Add `GET /menu/popular` | It never calls it | Safe |

![Of six changes, three are safe and three are breaking](../../../images/drogon4-six-changes.svg)

**In words.** A looser rule is safe, and a tighter one isn't.

## Worked example 2: a number that doesn't fit
<!-- bite: c88242f1-886d-47c0-a253-66cc03ecc6d6 -->

**What we know.** A catering order costs ₦$30{,}000{,}000$. The biggest `int` is $2{,}147{,}483{,}647$.

**Unknown.** The price in kobo, and whether it fits in an `int` $= ?$

$$
\begin{aligned}
\text{kobo} &= 30000000 \times 100 \\
&= \mathbf{3000000000} \\
3000000000 &> 2147483647 \quad \text{so it doesn't fit}
\end{aligned}
$$

![Thirty million naira is three billion kobo, which is more than an int can hold but easy for an int64](../../../images/drogon4-too-big.svg)

**In words.** In C++ this is **undefined behaviour**: you may see a negative price, or anything else. An `int64_t` has plenty of room. So cast first, then multiply.

## Worked example 3: which amounts are accepted?
<!-- bite: 51f98279-2723-4049-8f44-6d726ccfdc8a -->

A client of version 2 sends these amounts:

| `amount` | In naira | Answer |
|---|---|---|
| $250000$ | $250000 \div 100 = 2500$ | accepted, stored as $2500$ |
| $250050$ | $2500.5$ | refused: $250050 \bmod 100 = 50$ |
| $99$ | $0.99$ | refused: below $100$ |
| $10000000$ | $100000$ | accepted: the biggest allowed |

![250000 and 10000000 kobo are accepted, and 250050 and 99 are refused](../../../images/drogon4-amounts.svg)

**In words.** The limits are the same as version 1's, ₦1 to ₦100,000, written in kobo.

## Common mistakes
<!-- bite: d62504f6-8331-4282-aa5e-7631efea7e8b -->

1. **Changing what a field means and keeping its name.** Nothing fails, and every number is wrong.
2. **Writing `if (version == 2)` in the service.** Soon every rule has two copies. Versions belong at the door.
3. **Multiplying before the cast.** `static_cast<int64_t>(a * b)` is too late. Cast one of them first.
4. **Making a version for every small change.** Each one is a promise you have to keep. Add fields instead.
5. **Using `double` for money.** Use whole kobo.

## Check your understanding
<!-- bite: db63d24f-c93c-4f8c-8578-6a01fca5f256 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ad3f80c7" -->
   A weather API makes these changes. Which ones can break an old client? Choose all that apply.

   - [x] `temp` changes from Celsius to Fahrenheit
   - [ ] A new field, `humidity`, is added
   - [x] The parameter `city` used to be optional and is now required
   - [ ] A new route, `/forecast`, is added

   <details><summary>Answer</summary>

   A new meaning and a new requirement both break correct old clients. New fields and new routes can be ignored.

   </details>

2. <!-- q: mcq id="14b9e6d0" -->
   What is the job of a presenter?

   - [ ] To check what the client sent
   - [x] To turn the app's own object into the shape one version sends
   - [ ] To choose the version from the URL
   - [ ] To save the object in the database

   <details><summary>Answer</summary>

   There's one presenter for each version, and they all start from the same object. That's how one service can answer in two shapes.

   </details>

3. <!-- q: mcq id="e25c7af8" -->
   In C++, `int grams = 3000000;`. Which line safely gives the number of milligrams?

   - [ ] `int64_t mg = grams * 1000;`
   - [ ] `int64_t mg = static_cast<int64_t>(grams * 1000);`
   - [x] `int64_t mg = static_cast<int64_t>(grams) * 1000;`
   - [ ] `int mg = grams * 1000;`

   <details><summary>Answer</summary>

   Three billion doesn't fit in an `int`. The other lines multiply two `int`s first, so the damage is done before the result becomes 64 bits wide.

   </details>

4. <!-- q: gap id="70f6b13d" answers="add" -->
   The first rule of changing an API: ___, don't change.

   <details><summary>Answer</summary>

   Add. A new field beside the old one keeps old clients working, so you often don't need a new version at all.

   </details>

5. <!-- q: open id="b9e2045a" -->
   A bank's API returns `balance` in dollars. The team wants cents and says, "let's keep the name, clients will read the release notes". What would happen, and what would you do?

   <details><summary>Answer</summary>

   Nothing would crash. Every app that hasn't changed would show a balance a hundred times too big, and the first people to notice would be customers. Add a new field such as `balanceCents`, or make a new version. Never give an old name a new meaning.

   </details>

## Check your understanding: worked problems
<!-- bite: 0ed7df07-0d25-465b-a727-6026ae2a06de -->

1. <!-- q: exact id="3f7ad1c4" answer="425000" -->
   A shop stores a price of $4250$ in whole naira. What `amount` does an API that sends kobo return?

   <details><summary>Answer</summary>

   $4250 \times 100 = \mathbf{425000}$.

   </details>

2. <!-- q: exact id="c60e9b25" answer="50" -->
   A client sends $87650$ kobo to an API that only stores whole naira. What is the remainder that makes it refuse?

   <details><summary>Answer</summary>

   $87650 \bmod 100 = \mathbf{50}$. It's ₦876.50.

   </details>

3. <!-- q: exact id="9a48f2e7" answer="21474836" -->
   The biggest `int` is $2{,}147{,}483{,}647$. What is the largest whole number of naira you can multiply by $100$ and still fit in an `int`?

   <details><summary>Answer</summary>

   $2147483647 \div 100 = 21474836.47$. Round down to $\mathbf{21474836}$.

   </details>

4. <!-- q: exact id="51d3c8b6" answer="2" -->
   In one week a team adds two response fields, removes one, loosens one limit and changes one status code. How many of the five changes are breaking?

   <details><summary>Answer</summary>

   Removing a field and changing a status code break clients. That's $\mathbf{2}$.

   </details>

## Practice
<!-- bite: eb6fa33f-0ac3-4d02-b86d-7bb3c76040f4 -->

1. **Write the changes parser.** `parseDishChangesV2` should accept a body with no `price`, but check it if it's there.
2. **Test the presenters.** In `MenuServiceTest.cpp`, make one `Dish` and check both shapes. Check that version 2 has **no** `priceNaira`.
3. **Sort a list.** Look at your last five changes to any project. Which ones would break a client?

**Done when** both tests pass, and `mama-put-test` still builds without a database.

## Your project so far
<!-- bite: 5ddd386e-1cec-4379-b290-c669f429c3f1 -->

```text
mama-put-api/src/menu/
├── MenuVersions.h               ← NEW: MenuVersion, kV1, kV2
├── MenuVersions.cpp             ← NEW: the two presenters and the two bundles
├── MenuSchemas.*                ← checkMoney, parseNewDishV2, parseDishChangesV2
├── MenuHandlers.h, .cpp         ← NEW: the eight handlers, each taking a version
├── MenuController.h, .cpp       ← one line each: call the handler with kV1
└── Dish.h, MenuStore.h, PostgresMenuStore.*, MenuService.*   ← unchanged
```

Only `menu/` changed. There are still $16$ operations, because nobody can reach version 2 yet.

## Before moving on
<!-- bite: 01df5787-0e3f-4778-8732-a3e34f807521 -->

Both versions exist, but only one has an address. How do you open `/v2/menu` without copying eight routes? And how do you tell the old clients, politely, that version 1 won't be here for ever?

**Next:** [[backend/frameworks/drogon/03-designing-the-api-properly/025-versioning-2|025 — Versioning 2: Running Two Versions and Retiring One]].

## Related
<!-- bite: e248cf6e-ddb4-45b5-ad95-38d5b540a8d8 -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|The same step in Go]] — also moves the stored prices to kobo
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/023-versioning-1|The same step in ASP.NET Core]] — a record for each version
- [[backend/frameworks/drogon/02-the-core-backend/012-json-and-serialisation|012 — JSON and Serialisation]] — how `dishJson` writes a dish by hand

## About this lesson
<!-- bite: fc444a5e-a661-4a4c-82e9-fc53a58fa64c -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`FunctionTraits.h`, which accepts handlers that return `Task<HttpResponsePtr>`). Still to check: the code compiles, version 1's answers are the same byte for byte, and `250050` gets a 400. The numbers are asserted in `scripts/diagrams/drogon_batch4.py`.
- **Level:** Intermediate. Lesson 024 of [[backend/frameworks/drogon/index|Drogon]]. Covers what breaks clients, the four ways to ask for a version, and one dish shown two ways.
