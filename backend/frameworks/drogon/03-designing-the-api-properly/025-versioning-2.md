---
id: b8123566-6393-4745-be40-9ebad8324e8a
---

# Versioning 2: Running Two Versions and Retiring One

**Retiring a version is announcing the date it will stop, watching who still uses it, and then switching it off.**

## Before you start
<!-- bite: 481e8941-fedb-4c2b-b9c9-67c73ff337cb -->

You should have `kV1`, `kV2` and the eight handlers that take a version from [[backend/frameworks/drogon/03-designing-the-api-properly/024-versioning-1|024 — Versioning 1]].

After this lesson you will be able to:

1. Open the same routes at several addresses with one function.
2. Let a client choose a version with a header, and keep caches honest.
3. Mark a version as old, with a date a program can read.
4. Switch it off without surprising anyone.

## What running two versions means
<!-- bite: b48abcad-5895-4bed-b0b4-d11cbe246e83 -->

You have two shapes and one address. Now `/v2/menu` has to exist, and so does `/v1/menu`. And the old address, `/menu`, must go on working, because that's the one in last year's app.

That's the same eight routes at three addresses. Copy them, and every bug will need fixing three times. So we'll write them **once**, as a function that receives the address and the version.

Then comes the part people forget. Keeping a version costs you something every week, so it has to end one day. We'll tell the clients when, in a way their programs can read.

## Think of it like this
<!-- bite: 24c8f30b-94d2-4d2f-92f0-c43c51cc60bd -->

The road to the market is being moved. For six months both roads are open. There's a sign on the old one: "This road closes on 1 July. Use the new one." Somebody counts the cars still using it, and visits the shops whose drivers haven't changed.

On 1 July there's a barrier with a clear notice. Not a hole.

**Where the picture stops working:** drivers read signs. Programs don't, unless you put the sign where a program looks. For an API, that's the response headers.

## Terms used in this lesson
<!-- bite: 8fe0dcff-1385-4d61-b348-65b0ccf5ac17 -->

1. **Mount**: This is attaching a group of routes under one starting address, such as `/v2/menu`.
2. **Deprecated**: This means it still works, but don't build anything new on it.
3. **Sunset**: This is the date when it stops working.
4. **Middleware**: This is code that runs around a handler. Unlike a filter, it can also change the answer on its way out.
5. **`Vary`**: This is a response header that tells a cache which request headers change the answer.

## Step 1: one function, any address
<!-- bite: 8fa0bebb-d5d2-4ad7-abed-ebb21eee91e0 -->

`registerHandler` does what `ADD_METHOD_TO` does, but as an ordinary function call, so the path can be a variable. In `src/menu/MenuRoutes.cpp`:

```cpp
void mountMenu(const std::string &prefix, const MenuVersion &version)
{
    using Rules = std::vector<drogon::internal::HttpConstraint>;
    using Answer = drogon::Task<drogon::HttpResponsePtr>;
    using drogon::HttpRequestPtr;

    const auto add = [&](const std::string &path, Rules rules, auto handler) {
        if (version.old) rules.push_back("OldVersion");
        drogon::app().registerHandler(prefix + path, std::move(handler), rules);
    };
    // the eight routes go here
}
```

`rules` holds the method and the names of the filters, just like the end of an `ADD_METHOD_TO`. `old` is a new `bool` at the end of `MenuVersion`: `true` for `kV1`, `false` for `kV2`. `OldVersion` comes in step 4.

## Step 1: the eight routes
<!-- bite: cf8e5f5e-f944-4ba8-9d3c-39b9e0795b71 -->

```cpp
    add("", {drogon::Get}, [&version](HttpRequestPtr req) -> Answer {
        co_return co_await listMenu(version, req);
    });
    add("/{dishId}", {drogon::Get}, [&version](HttpRequestPtr req, int64_t id) -> Answer {
        co_return co_await getDish(version, req, id);
    });
    add("", {drogon::Post, "KitchenOnly"}, [&version](HttpRequestPtr req) -> Answer {
        co_return co_await createDish(version, req);
    });
    add("/restock", {drogon::Post, "KitchenOnly"}, [&version](HttpRequestPtr req) -> Answer {
        co_return co_await restockMany(version, req);
    });
```

The other four look the same: `/specials`, then `PATCH` and `DELETE` on `/{dishId}`, then `/{dishId}/restock`.

Each lambda keeps a reference to `version`. That's safe only because `kV1` and `kV2` live as long as the program does. Never pass a `MenuVersion` you made inside a function.

## Step 1: three mounts
<!-- bite: a204e4df-5b3e-4a54-bc09-0b153f31ed77 -->

`MenuController.h` and `.cpp` can go. In `main.cpp`, before `run()`:

```cpp
mountMenu("/menu", kV1);     // last year's app
mountMenu("/v1/menu", kV1);  // the same, with its version in the name
mountMenu("/v2/menu", kV2);
```

![One function mounts the same eight routes at three addresses, and all of them use one MenuService](../../../images/drogon4-mounts.svg)

Every staff route now names `KitchenOnly`, so delete `StaffGuardFilter`. It only guarded paths starting with `/menu`, and `/v2/menu` doesn't, so anyone could have deleted a dish there.

**Done when** `curl -i -X DELETE localhost:8080/v2/menu/1` gives a 401, and both versions show dish 1's price in their own words.

## Step 2: each version's own words
<!-- bite: 256f7c7e-478a-455d-9a5c-c6de832846b6 -->

The filters need translating too. When a client of version 2 sends `maxPrice=200000`, it means kobo. The column holds naira.

`priceUnit` does the sum, inside `parseDishQuery`:

```cpp
const int unit = version.priceUnit;  // 1 for naira, 100 for kobo
if (const auto low = reader.number("minPrice", 1, 100000 * unit))
    query.minPrice = (*low + unit - 1) / unit;  // round up
if (const auto high = reader.number("maxPrice", 1, 100000 * unit))
    query.maxPrice = *high / unit;              // round down
```

Why two directions? "At least ₦1500.50" must not include a dish at ₦1500, so the lower limit goes up. "At most ₦1500.50" may include ₦1500 but not ₦1501, so the upper limit goes down.

`sort` and `fields` use `version.sortable` and `version.fields` in the same way.

## Step 3: the header way
<!-- bite: cb2c45ef-f0ac-48f2-a29d-864e07c16b1d -->

Some clients can't change the address easily, but they can add a header. Let them send `Api-Version: 2` to the old address. This runs before Drogon chooses a route:

```cpp
drogon::app().registerPreRoutingAdvice(
    [](const drogon::HttpRequestPtr &req, drogon::AdviceCallback &&answer,
       drogon::AdviceChainCallback &&next) {
        const std::string path = req->path();
        if (path != "/menu" && !path.starts_with("/menu/")) return next();
        req->attributes()->insert("chosenByHeader", true);
        const std::string version = req->getHeader("Api-Version");
        if (version == "2") req->setPath("/v2" + path);
        else if (!version.empty() && version != "1")
            return answer(shared::answerFor(
                shared::ValidationError({{"header", "Api-Version", "must be 1 or 2"}}), ""));
        next();
    });
```

An **advice** is a function Drogon calls at a fixed moment for every request. This one changes the path from `/menu/3` to `/v2/menu/3`, and the normal routes do the rest.

## Step 3: tell the caches
<!-- bite: 34c5590b-deb8-4f22-b062-2eb788ad7b94 -->

Now one address has two answers, and a cache in between could mix them up.

![Without Vary a cache gives the stored version 2 answer to an old client, and with Vary it keeps one answer for each version](../../../images/drogon4-vary.svg)

`Vary: Api-Version` tells it to keep a copy for each value of that header:

```cpp
drogon::app().registerPreSendingAdvice(
    [](const drogon::HttpRequestPtr &req, const drogon::HttpResponsePtr &resp) {
        if (req->attributes()->find("chosenByHeader"))
            resp->addHeader("Vary", "Api-Version");
    });
```

It goes on **every** answer from `/menu`. With the version in the path, you need none of this.

## Step 4: mark version 1 as old
<!-- bite: 954b31b5-12fc-4853-9843-5effede4cdd5 -->

Mama decides: version 1 is old from 1 January 2027, and stops on 1 July 2027. Two standard headers say so, and a third points to the new address:

```cpp
class OldVersion : public drogon::HttpCoroMiddleware<OldVersion>
{
public:
    drogon::Task<drogon::HttpResponsePtr> invoke(
        const drogon::HttpRequestPtr &req, drogon::MiddlewareNextAwaiter &&next) override
    {
        auto resp = co_await next;  // run the handler first
        resp->addHeader("Deprecation", "@1798761600");
        resp->addHeader("Sunset", "Thu, 01 Jul 2027 00:00:00 GMT");
        resp->addHeader("Link", "</v2/menu>; rel=\"successor-version\"");
        LOG_INFO << "old version: " << req->path() << " from " << req->getHeader("User-Agent");
        co_return resp;
    }
};
```

`co_await next` runs the handler and gives you its answer, and then you add to it. A filter can't do that, because it only runs before.

## Step 4: read the three headers
<!-- bite: 3c6ee53e-8669-4c01-ae7e-ca2597c9cc67 -->

1. **`Deprecation: @1798761600`** is the moment it became old. The number is seconds since 1970, and the `@` says it's a date.
2. **`Sunset: Thu, 01 Jul 2027 00:00:00 GMT`** is the moment it stops. It's written the way HTTP writes dates.
3. **`Link`** with `successor-version` says where to go.

Yes, the two dates are written in different ways. The two headers were made standard years apart.

```bash
curl -si localhost:8080/v1/menu/1 | grep -i -E 'deprecation|sunset|link'
curl -si localhost:8080/v2/menu/1 | grep -i -c deprecation    # 0
```

**Done when** both old addresses have the three headers, also on a 404, and version 2 has none.

## Step 5: retire it in order
<!-- bite: 2d01b2f7-5250-46eb-8892-6af602262232 -->

1. **Announce it.** Send an email, put it in the docs, and send the headers. Give people months, not days.
2. **Watch the log.** `OldVersion` writes a line for each call. Count them by `User-Agent`, and you'll know which app to chase.
3. **Practise.** Switch version 1 off for ten minutes on a quiet morning, and see who phones you. Say when you'll do it.
4. **Switch it off.** After the date, answer without running the handler.
5. **Delete the code** in a later release, when the calls have stopped.

![Version 1 goes from normal, to deprecated in January, to switched off in July, and then its code is deleted](../../../images/drogon4-retire.svg)

## Step 5: the day it stops
<!-- bite: 8a10a617-1b35-4418-bb9e-392f101f0647 -->

At the top of `invoke`, before `co_await next`:

```cpp
const auto now = std::chrono::system_clock::now();
if (now >= std::chrono::sys_days{std::chrono::July / 1 / 2027})
    co_return shared::problemResponse(
        shared::AppError(shared::ErrorKind::NotFound, "version-gone",
                         "Version 1 stopped on 1 July 2027. Please use /v2/menu."),
        requestIdOf(req), 410);
```

**410 Gone** means "this was here, and we removed it on purpose". A 404 would only say "there's nothing here", and the developer would look for a typing mistake.

To try it today, change the date to yesterday, look at the answer, and change it back.

## Worked example 1: count the operations
<!-- bite: 92af96ea-3229-4885-b4c7-8ef28e85c8bf -->

**What we know.** The menu has $8$ operations, and it's mounted at $3$ addresses. Orders have $6$. The two root routes are $2$.

**Unknown.** The number of operations $= ?$

$$
\begin{aligned}
\text{menu} &= 8 \times 3 = 24 \\
\text{all} &= 24 + 6 + 2 = \mathbf{32}
\end{aligned}
$$

![Three mounts of 8 menu operations, 6 for orders and 2 root routes make 32](../../../images/drogon4-count-32.svg)

**In words.** It was $16$ and now it's $32$, but we didn't write any new rules. After July, two mounts go: $32 - 16 = 16$ again.

## Worked example 2: how long do clients have?
<!-- bite: 044dda0d-9faa-46f3-81d5-a5a8a5c1dab8 -->

**What we know.** Version 1 is old from 1 January 2027 and stops on 1 July 2027.

**Unknown.** The days they have to change $= ?$

$$
\begin{aligned}
\text{days} &= 31 + 28 + 31 + 30 + 31 + 30 \\
&= \mathbf{181}
\end{aligned}
$$

![January to June 2027 is 181 days between the deprecation date and the sunset date](../../../images/drogon4-window.svg)

**In words.** That's nearly six months. An app in a phone shop may need a week just to be approved, and then people have to install it. Thirty days would not be enough.

## Worked example 3: a price range in kobo
<!-- bite: 45da8bb0-d7a8-45a7-90e7-587e115e4035 -->

**What we know.** A client of version 2 sends `minPrice=120050&maxPrice=199990`. The unit is $100$, and dividing whole numbers in C++ drops the rest.

**Unknown.** The range in naira $= ?$

$$
\begin{aligned}
\text{lowest} &= (120050 + 99) \div 100 = 1201.49 \to \mathbf{1201} \\
\text{highest} &= 199990 \div 100 = 1999.9 \to \mathbf{1999}
\end{aligned}
$$

![120050 kobo rounds up to 1201 naira and 199990 kobo rounds down to 1999 naira](../../../images/drogon4-range.svg)

**In words.** A dish at ₦1200 is $120000$ kobo, which is below the minimum, so it's rightly left out.

## Common mistakes
<!-- bite: b0afd1e8-87ae-4a8f-aa32-b488fbdd45ba -->

1. **Protecting routes by their path.** A new address walks past the guard. Name the filter on the route.
2. **Forgetting `Vary`.** It works on your laptop, where there's no cache.
3. **A sunset date with no counting.** You'll switch off your biggest customer and find out by phone.
4. **Fixing a bug only in version 2.** Until July, version 1 is still a promise. The shared service helps here.
5. **Answering 404 after the sunset.** Say 410, with the new address.

## Check your understanding
<!-- bite: 47100e13-c629-40ca-a400-b8b528849462 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2d9c06f4" -->
   A Drogon app needs to add a header to an answer after the handler has run. What should it use?

   - [ ] An `HttpFilter`
   - [x] An `HttpCoroMiddleware` that awaits `next`, then changes the response
   - [ ] A new controller for each header
   - [ ] A pre-routing advice

   <details><summary>Answer</summary>

   A filter and a pre-routing advice both run before the handler, so there's no answer to change yet. Middleware wraps the handler and gets its answer back.

   </details>

2. <!-- q: mcq id="f8517bea" -->
   An API uses `Accept-Language` to choose French or English at one address. Which header stops a cache from giving French text to an English reader?

   - [ ] `Sunset: Accept-Language`
   - [ ] `Link: Accept-Language`
   - [x] `Vary: Accept-Language`
   - [ ] `Deprecation: Accept-Language`

   <details><summary>Answer</summary>

   `Vary` names the request headers that change the answer, so the cache keeps a copy for each value.

   </details>

3. <!-- q: mcq id="06ae43d9" -->
   Version 1 of a taxi API was removed last month, on purpose. What's the best answer for `GET /v1/rides`?

   - [ ] 200 with an empty list
   - [ ] 404 Not Found
   - [x] 410 Gone, with the new address in the message
   - [ ] 500

   <details><summary>Answer</summary>

   410 says it was removed on purpose. The empty list is the worst choice, because the app would show "no rides" and nobody would know why.

   </details>

4. <!-- q: gap id="bc72e5a1" answers="sunset" -->
   The date when a deprecated version stops working is called its ___.

   <details><summary>Answer</summary>

   Sunset. The response header has the same name.

   </details>

5. <!-- q: open id="73f0d98c" -->
   A guard protects every path that starts with `/admin`. The team mounts the same routes again at `/v2/admin`. What goes wrong, and how do you stop it from happening again?

   <details><summary>Answer</summary>

   `/v2/admin` doesn't start with `/admin`, so the guard lets everybody in. Nothing fails, so nobody notices. Name the guard on each route, inside the function that mounts them. Then a new address always brings its protection with it.

   </details>

## Check your understanding: worked problems
<!-- bite: bf47e796-41da-4498-8ad5-14c6f6cfe7d2 -->

1. <!-- q: exact id="ea6b31f7" answer="43" -->
   A shop has $9$ product routes mounted at $4$ addresses, and $7$ other routes. How many operations does it have?

   <details><summary>Answer</summary>

   $9 \times 4 = 36$, and $36 + 7 = \mathbf{43}$.

   </details>

2. <!-- q: exact id="40c8a2d5" answer="92" -->
   A version is deprecated on 1 March and its sunset is 1 June of the same year. How many days do clients have?

   <details><summary>Answer</summary>

   March has $31$, April $30$ and May $31$: $31 + 30 + 31 = \mathbf{92}$.

   </details>

3. <!-- q: exact id="98e1f7b3" answer="751" -->
   A client sends `minPrice=75025` in cents. The database holds whole dollars. Which whole number should the lower limit use?

   <details><summary>Answer</summary>

   It's $750.25$ dollars, and a lower limit rounds up: $(75025 + 99) \div 100 = 751.24$, which C++ makes $\mathbf{751}$.

   </details>

4. <!-- q: exact id="5fb40c6e" answer="15" -->
   Last week $1200$ of $8000$ calls went to the old version. What percentage is that?

   <details><summary>Answer</summary>

   $1200 \div 8000 = 0.15$, which is $\mathbf{15}\%$.

   </details>

## Practice
<!-- bite: 31b92ab4-44d0-43e7-8c68-b2e5b7dda876 -->

1. **Use the header.** Ask `/menu/1` with `Api-Version: 2`, with `1`, with `7` and without it. Predict the status, the price field and the `Vary` header each time.
2. **Count.** Make twenty calls to both versions, then count the log lines with `grep -c "old version"`.
3. **Jump to July.** Move the sunset to yesterday. Check that `/v2/menu` still works.

**Done when** all four answers match your predictions, your count is right, and only the two old addresses say 410.

## Your project so far
<!-- bite: 0135439b-be1b-45aa-90e5-3610720c7f0f -->

```text
mama-put-api/src/
├── main.cpp                     ← three mounts and the two advices
├── filters/
│   ├── RequestFilters.h         ← StaffGuardFilter is gone
│   └── OldVersion.h             ← NEW: headers now, 410 after the sunset
└── menu/
    ├── MenuRoutes.h, .cpp       ← NEW: mountMenu
    ├── MenuVersions.*           ← gains old
    ├── MenuSchemas.*            ← parseDishQuery uses the version
    └── MenuController.*         ← deleted
```

Only the changed files are shown. The API has $32$ operations, and still one `MenuService`.

## Before moving on
<!-- bite: 26bd5c84-1a31-4100-925b-27eea7c1d875 -->

Two versions, thirty-two operations, and the only complete description of them is your C++ code. The payments team can't read C++. How do you give them something they, and their tools, can read, and how do you keep it true?

**Next:** [[backend/frameworks/drogon/03-designing-the-api-properly/026-api-docs-1|026 — API Docs with OpenAPI 1: Schemas That Describe Themselves]].

## Related
<!-- bite: b86a0898-f681-4054-8cd9-b19c5986568e -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/023-versioning-2|The same step in Go]] — each version gets its own small router
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/024-versioning-2|The same step in ASP.NET Core]] — route groups do the mounting
- [[backend/frameworks/drogon/03-designing-the-api-properly/024-versioning-1|024 — Versioning 1]] — the two shapes and the bundle that holds them

## About this lesson
<!-- bite: 1df5c670-154d-4e8e-9a45-114a1b5bc5c3 -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`HttpAppFramework.h` for `registerHandler` and the advices, `HttpMiddleware.h` for `HttpCoroMiddleware`, `HttpServer.cc`, where the route is chosen after the pre-routing advice). The headers follow RFC 9745 (`Deprecation`) and RFC 8594 (`Sunset`). Still to check: the coroutine lambdas compile and stay alive, the three headers also appear on a 404, and `setPath` in the advice reaches version 2. The numbers are asserted in `scripts/diagrams/drogon_batch4.py`.
- **Depends on [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]–[[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]:** `requestIdOf` and the request ID come from [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]], whose filters still have to be checked against Drogon 1.9.14.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]. Covers mounting the menu for each version, the header way with `Vary`, and deprecating version 1 with a sunset date.
