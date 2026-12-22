---
id: 7de13bd4-3c11-4dd1-8baf-210dfa584b3e
---

# Versioning 1: Breaking Changes and Presenters

**API versioning means keeping more than one shape of your API alive at once, so clients that were built against the old shape keep working while new clients use the new one.**

## Before you start
<!-- bite: 202b1cad-4012-4b5d-b7c6-7eeb3526c7ca -->

You should have the listing and index work from [[backend/frameworks/aspnet-core/03-designing-the-api-properly/022-indexes-and-query-plans-2|022 — Indexes and Query Plans 2]], with the pin at $16$, $28$ files and migrations $001$–$005$.

After this lesson you will be able to:

1. Say whether a change breaks clients that are already shipped, before you make it.
2. Name the four ways a client can ask for a version, and say why Mama Put asks in the path.
3. Build a presenter: a small record that decides how a dish looks on the wire, one per version.
4. Read a new version's input shape and turn it into the same `NewDish` the service already takes.

## What API versioning is
<!-- bite: 49cd7639-d205-4eb6-94b6-90cb76fbe8e4 -->

Mama Put's phone app is in people's pockets, and it reads `priceNaira` from every dish. The new app wants prices in kobo with a currency. How do you give the new app what it wants without breaking the phone that has not updated? You keep both shapes alive and let each client say which one it speaks.

This is part $1$ of $2$. Here we learn which changes break clients, choose how clients ask for a version, and build the two presenters that show one dish two ways. Part $2$ mounts the second version and retires the first.

## Think of it like this
<!-- bite: c50dc2f7-69fc-448b-9096-7f673d792b49 -->

Mama's menu board at the front of the shop has been the same for years. Regular customers read it from the road. One day she wants a new board with prices in kobo and the word "NGN" beside each one. If she pulls down the old board, the regulars stand there confused. So she hangs the new board beside the old one, cooks the same pot of jollof for both, and only takes the old board down when nobody reads it anymore.

**Where the picture stops working.** A board is read by eyes that can guess. A phone app reads by exact name and type, and it cannot guess. If `priceNaira` disappears, the app does not squint; it shows ₦0 or crashes. That is why the rule for what counts as "breaking" is strict.

## Where we stopped
<!-- bite: 5dc65d96-46c3-4fdb-a9e1-792bead3644f -->

Every menu route answers with the `Dish` record itself. `GET /menu/1` returns `{"id":1,"name":"Jollof rice","priceNaira":1500,"available":true,"portionsLeft":10}` because System.Text.Json writes `Dish`'s properties out in camelCase. That was fine while the wire and the database agreed. But it means the domain record *is* the contract: rename a property in `Dish.cs` for a database reason, and every shipped phone breaks. Before we add a second version, we pull those two apart.

## Terms used in this lesson
<!-- bite: 54a85abc-3835-46fa-92ee-2583449cf6fa -->

1. **Client**: This is any program that calls your API, like the phone app or the kitchen screen.
2. **Breaking change**: This is a change that makes a client which already works start failing, even though nobody changed the client.
3. **Version**: This is one fixed shape of the API that clients can rely on. Mama Put will have v1 (prices in naira) and v2 (prices in kobo).
4. **Presenter**: This is a small piece of code that turns an internal record into the shape one version sends. In this subject a presenter is a record with a `From` method.
5. **Kobo**: This is one hundredth of a naira. ₦1,500 is $150{,}000$ kobo.
6. **Tolerant reader**: This is a client that ignores fields it does not know. Adding a field is safe only because good clients read this way.

## Step 1: what breaks a client
<!-- bite: d3516925-d150-457e-94d8-ac662fccb2b4 -->

Before choosing *how* to version, know *when* you need to. Most changes need no new version at all.

**Safe inside the same version:**

1. Adding a new endpoint, like `GET /menu/popular`.
2. Adding a new **optional** field to a response, like `description`. Tolerant readers skip it.
3. Adding a new **optional** query parameter or body field.
4. Making a rule looser, like allowing names up to $120$ characters instead of $80$.

**Breaking, so it needs a new version:**

1. Removing or renaming a field (`priceNaira` becomes `price`).
2. Changing a field's type or meaning. Sending kobo under the name `priceNaira` is the most dangerous one, because nothing *looks* broken. The jollof just costs ₦150,000.
3. Making an optional input field required, or adding a new required one.
4. Making a rule stricter, like names now at most $40$ characters.
5. Changing status codes, error codes or the `{ data }` envelope. Errors 2's table is a contract too.
6. Changing what a filter or sort word means.

A good habit is **add, don't change.** If you can put the new thing *next to* the old thing, you do not need a new version. We could add `price` beside `priceNaira` in v1, and often that is the right call. We do a real v2 anyway, because one day you will need one, and because v2 also lets new clients *send* kobo when they create dishes.

## Step 2: the four ways to ask for a version
<!-- bite: cec824fd-0ad2-467d-8a04-f8e6a29afd91 -->

| Way | Looks like | Good | Costs |
|---|---|---|---|
| **In the path** | `GET /v2/menu` | easy to see, to test with `curl`, to route, to cache and to count in logs | the address changes between versions |
| **In a header** | `Api-Version: 2` | addresses stay clean | invisible in a browser; caches must be told with `Vary` |
| **By media type** | `Accept: application/vnd.mamaput.v2+json` | the most correct by HTTP's rules: same thing, different picture of it | awkward to type and test |
| **By query parameter** | `GET /menu?api-version=2` | easy to add to any address | mixes versions with filters; easy to drop by accident |

A fifth style is worth knowing: **dated versions**, like a payment company's `Version: 2026-11-01` header. Every breaking change gets a date, and each client stays on the date it signed up with. It is powerful, and a lot of work, so it suits big public APIs.

## Step 3: choosing the path, out loud
<!-- bite: 33f69ac1-dce6-4c00-a81c-341b66183e19 -->

Mama Put chooses **the path**, as the sibling subjects do. The reasons are this app's own: the request logger from Middleware already prints `GET /menu/1 -> 200`, so a path version shows up in every log line, and part $2$ counts those lines to decide when v1 can go. A bare `curl` can test it, and no cache needs teaching.

Two things are named and not chosen:

1. **The `Asp.Versioning.Http` package.** It adds version-aware routing that can read the path, a header, a query parameter or the media type, and it can report versions in headers. It is good. It is not chosen because this subject's path versioning needs nothing more than `MapGroup`, which you already know, and because every extra package is one more thing between you and what the framework is doing. If Mama Put ever needs header and path versions at full strength together, that package is the revisit.
2. **One route with a `{version}` segment.** `/{version}/menu` with a `switch` inside each handler would make the version arrive as data. Every handler would branch, `Location` headers and field lists would tangle, and the docs would describe one blurry route instead of two clear ones.

**Orders are not versioned in this arc.** Their shape does not change between v1 and v2. One `/orders` keeps serving everyone. That is a choice you can disagree with: Express mounted orders under both prefixes. Ours keeps the pin honest about what actually differs.

## Step 4: presenters, as records
<!-- bite: da07a13c-434d-40e5-b461-e5e7911d9a8b -->

Here is the key idea: **versions differ at the edge, not inside.** v1 and v2 share the same `MenuService`, the same rules, the same repository and the same database. Only two things change per version: how a dish is **shown** (the presenter) and how a request body is **read** (the input record).

Make a new file, `Features/Menu/DishViews.cs`:

```csharp
namespace MamaPutApi.Features.Menu;

public record Money(long Amount, string Currency);

public record DishV1(int Id, string Name, int PriceNaira, bool Available, int PortionsLeft)
{
    public static DishV1 From(Dish dish) =>
        new(dish.Id, dish.Name, dish.PriceNaira, dish.Available, dish.PortionsLeft);
}

public record DishV2(int Id, string Name, Money Price, bool Available, int PortionsLeft)
{
    public static DishV2 From(Dish dish) =>
        new(dish.Id, dish.Name, new Money(dish.PriceNaira * 100L, "NGN"),
            dish.Available, dish.PortionsLeft);
}
```

Why typed records and not dictionaries, like Listing 1's `Pick`? Both would print the same JSON. But a record's parameter list *is* its field list. The docs generator in API Docs 1 reads types, so a record is documented field by field, while a dictionary is documented as "some object". A rename in a record is a compile error in every place that builds it. A rename in a dictionary key is silent.

**Why `100L` and `long`.** `PriceNaira` is an `int`, and `NewDish` allows prices up to `int.MaxValue`, which is $2{,}147{,}483{,}647$. Times $100$ in `int` arithmetic, that number does not fit, and C# wraps it around without an error unless you ask it to check. Worked example $2$ shows exactly what comes out. Writing `100L` makes the multiplication happen in `long`, and `Money.Amount` is a `long`, so every price that v1 accepts has a kobo value in v2.

**Done when** `DishViews.cs` compiles and you can say, for jollof at ₦1,500, what each presenter returns.

## Step 5: reading v2's input
<!-- bite: 38e06e5c-3aab-4880-8bc7-99d99c3042a9 -->

Presenters handle the way out. On the way in, v2 clients send `{"name":"Jollof rice","price":{"amount":150000,"currency":"NGN"}}`. Make `Features/Menu/NewDishV2.cs`. It reads that shape and turns it into the same `NewDish` the service has always taken:

```csharp
using System.ComponentModel.DataAnnotations;
using MamaPutApi.Shared;

namespace MamaPutApi.Features.Menu;

public record MoneyInput(
    [property: Range(100L, 214_748_364_700L, ErrorMessage = "price.amount must be 100 to 214748364700 kobo")]
    long Amount,
    [property: RegularExpression("^NGN$", ErrorMessage = "price.currency must be NGN")]
    string Currency);

public record NewDishV2(
    [property: Required(ErrorMessage = "name is required")]
    [property: StringLength(80, MinimumLength = 1, ErrorMessage = "name must be 1 to 80 characters")]
    string Name,
    [property: Required(ErrorMessage = "price is required")]
    MoneyInput Price)
{
    public NewDish ToNewDish()
    {
        if (Price.Amount % 100 != 0)
        {
            throw AppError.InvalidRequest(
                [new InputProblem("price.amount", "price.amount must be whole naira for now (a multiple of 100)")]);
        }
        return new NewDish(Name, (int)(Price.Amount / 100));
    }
}
```

The upper bound, $214{,}748{,}364{,}700$, is `int.MaxValue` times $100$. Any amount inside it, divided by $100$, fits back into `NewDish`'s `int`, so the `(int)` cast can never lose anything. The `InputValidator` from Validation 1 checks only the attributes on the object it is given. It does not walk into nested records, so the handler validates `input` and then `input.Price`: two calls, as part $2$ prints.

Notice the honest limit in `ToNewDish`. The database still stores whole naira, so v2 can *show* kobo but only *accept* whole naira. A refusal names the field and says "for now". The real fix is a migration that stores kobo, after which both presenters read kobo. That is this lesson's Practice. Versioning the API first and the storage second is a normal, safe order.

The service never learns v2 exists. That is the whole trick: each version is a translator at the edge.

## Step 6: v1 routes present through DishV1
<!-- bite: 6def18e2-b8fc-4f06-8e55-d5681987eade -->

Now unhook the domain record from the wire. In `MenuEndpoints.cs`, every place that answered with a `Dish` answers with `DishV1.From(dish)` instead:

```csharp
menu.MapGet("/{dishId:int}", async (int dishId, MenuService svc) =>
    Results.Ok(new { data = DishV1.From(await svc.GetAsync(dishId)) }));

menu.MapPost("/", async (MenuService svc, NewDish input) =>
{
    InputValidator.Validate(input);
    var dish = await svc.CreateAsync(input);
    return Results.Created($"/menu/{dish.Id}", new { data = DishV1.From(dish) });
});
// list, specials, change, both restocks likewise: a Dish never leaves this file unpresented
```

`DishV1` has the same five properties, with the same names, in the same order, as `Dish`. So the bytes on the wire do not change at all, and no client notices. That is the test: a presenter added to an existing version must be invisible. Listing 1's `Pick` keeps working on the `Dish` for now; part $2$ gives each version its own field words.

**Done when** `GET /menu/1` answers exactly what it answered in lesson $022$, and no handler in `MenuEndpoints.cs` returns a bare `Dish`.

## Worked example 1: eight changes, sorted
<!-- bite: 77865f2a-e059-4454-99ce-c83b0d7a6105 -->

The kitchen team sends eight change requests in one week. Sort them, with one question for each: *does a client that is already shipped read, send or rely on this?*

| Change | Breaking? | Why |
|---|---|---|
| add `GET /menu/popular` | no | old clients never call it |
| add an optional `description` to each dish | no | tolerant readers skip it |
| rename `priceNaira` to `price` | **yes** | old clients read `priceNaira` |
| send kobo under the name `priceNaira` | **yes** | same name, new meaning: ₦150,000 jollof |
| allow names up to $120$ characters | no | looser: everything valid stays valid |
| make a new `category` field required on `POST /menu` | **yes** | old clients never send it, so every create fails |
| answer $400$ instead of $404$ for a missing dish | **yes** | clients branch on status codes |
| make `sort=priceNaira` mean most expensive first | **yes** | the same request now returns a different order |

$3$ safe, $5$ breaking. The three safe ones ship in v1 today. The five breaking ones wait for a version, or get redesigned as additions.

## Seeing the sort
<!-- bite: 97c2cf1b-55cd-4bcd-b3ca-499f4ee52945 -->

The question in the middle decides every change.

![Eight proposed changes sorted by one question: does a shipped client read, send or rely on it? Three are safe in v1 — a new route, an optional description, longer names — and five are breaking: the rename, kobo under the old name, a new required field, 404 becoming 400, and a flipped sort.](../../../images/aspnet5-breaking-changes.svg)

## Worked example 2: jollof in kobo, and the number that wraps
<!-- bite: fbe5f414-a29c-49d5-aae2-752c113bf88c -->

**Formula.** One naira is $100$ kobo, so

$$\text{amount} = \text{priceNaira} \times 100$$

**Knowns.** Jollof: $\text{priceNaira} = 1500$. The largest v1 price: $\text{priceNaira} = 2{,}147{,}483{,}647$ (`int.MaxValue`). **Unknown:** $\text{amount} = ?$ for each.

**Put in the values.**

$$\begin{aligned}
\text{jollof: } \text{amount} &= 1500 \times 100 = 150{,}000 \text{ kobo} \\
\text{largest: } \text{amount} &= 2{,}147{,}483{,}647 \times 100 = 214{,}748{,}364{,}700 \text{ kobo}
\end{aligned}$$

Jollof fits anywhere. The largest does not fit in an `int`, whose top is $2{,}147{,}483{,}647$. In unchecked `int` arithmetic, C# keeps only the low $32$ bits:

$$214{,}748{,}364{,}700 - 50 \times 4{,}294{,}967{,}296 = -100$$

So without the `L`, the dearest dish v1 accepts would show in v2 as **minus** $100$ kobo. With `100L`, the multiplication happens in `long` and gives $214{,}748{,}364{,}700$ exactly, which is why `MoneyInput`'s upper bound is that number.

Going the other way, `NewDishV2` divides: $250{,}000$ kobo becomes ₦$2{,}500$, while $250{,}050$ kobo is refused, because $250{,}050 \div 100$ leaves $50$.

## Seeing one dish, two ways
<!-- bite: 0fbffab2-3622-4221-a1ab-d9870d1356df -->

Here is jollof at ₦1,500 going out through both presenters.

![One service, two presenters: the same Dish with PriceNaira 1500 leaves v1 as priceNaira 1500 for the old phone app and leaves v2 as price amount 150000 currency NGN for the new one, computed in long so no int wraps.](../../../images/aspnet5-presenters.svg)

## The C# in this lesson
<!-- bite: d5528d68-9cc9-471d-8aee-faf4f7650ae0 -->

1. **`public static DishV1 From(Dish dish) => new(...)`**: A static factory on the record itself. The record names the shape, and `From` is the one place that knows how to fill it from a `Dish`. Target-typed `new(...)` reads the type from the return type.
2. **`dish.PriceNaira * 100L`**: The `L` suffix makes `100` a `long`, so C# widens `PriceNaira` to `long` before multiplying. Without it, the multiply happens in `int` and can wrap.
3. **`[property: Range(100L, 214_748_364_700L, ...)]`**: `Range` has a `long` overload, and the underscores are digit separators that make big numbers readable. They change nothing about the value.
4. **`(int)(Price.Amount / 100)`**: An explicit narrowing cast. It is safe here only because the `Range` bound has already guaranteed the result fits. A cast without that guarantee would silently cut bits off.
5. **`record MoneyInput(...)` nested in `NewDishV2`**: System.Text.Json reads the nested `price` object into the nested record by matching names, camelCase on the wire and PascalCase in C#.

## Common pitfalls and traps
<!-- bite: 6e992ea0-faae-4959-8e3f-d6cf71b5e65f -->

1. **Returning the domain record from a handler.** Then a database rename is an API break. Present through a version's record, even when the shapes are the same today.
2. **Breaking changes hidden as "fixes".** Changing kobo to naira, `404` to `400`, or a sort's direction all feel like bug fixes. To a shipped client they are breaks. Sort the change first.
3. **A new version for every small change.** Most changes are additions. Versions are expensive to run, so add when you can.
4. **Integer money multiplied in `int`.** It wraps without a word. Multiply in `long`, and bound the input so the way back fits.
5. **Branching on version inside the service.** If `MenuService` ever asks "which version is this?", the edge has leaked inward. Versions are translators at the edge only.

## Check your understanding
<!-- bite: d5f3e60f-e567-42fd-9909-4ffa194c2d89 -->

Try each one before you open the answer.

1. <!-- q: open id="a51c0e27" -->
   Why is adding an optional `description` field to every dish safe, but renaming `priceNaira` breaking?

   <details><summary>Answer</summary>

   Shipped clients are tolerant readers: they ignore fields they do not know, so a new optional field changes nothing for them. They do read `priceNaira` by name, so renaming it takes away something they rely on, and they fail.

   </details>

2. <!-- q: open id="b7e2d4a9" -->
   Why is sending kobo under the old name `priceNaira` called the most dangerous break?

   <details><summary>Answer</summary>

   Nothing fails loudly. The field is still there with the same type, so the client keeps working and shows jollof at ₦150,000. Errors you can see get fixed; wrong numbers that look fine reach customers.

   </details>

3. <!-- q: open id="c3f18b62" -->
   Name two reasons Mama Put asks for the version in the path instead of in a header.

   <details><summary>Answer</summary>

   Any two of: the request logger already prints the path, so every log line shows the version, and part 2 counts those lines to retire v1; a bare `curl` or browser can test it; and no cache needs a `Vary` header to keep versions apart.

   </details>

4. <!-- q: open id="d90a7c15" -->
   v1 and v2 share one `MenuService`. What exactly differs between the two versions?

   <details><summary>Answer</summary>

   Only the edge: the presenter that shows a dish (`DishV1` or `DishV2`) and the input record that reads a request body (`NewDish` or `NewDishV2`). Rules, repository and database are the same.

   </details>

5. <!-- q: open id="e6b4f30d" -->
   After step 6, `GET /menu/1` answers through `DishV1.From`. Why should no v1 client notice?

   <details><summary>Answer</summary>

   `DishV1` has the same five properties as `Dish`, with the same names and order, so System.Text.Json writes exactly the same JSON. A presenter added to an existing version must be invisible.

   </details>

6. <!-- q: open id="f2d85e7b" -->
   Why are the presenters typed records and not dictionaries like `Pick`?

   <details><summary>Answer</summary>

   A record's parameter list is its field list, so the docs generator can describe it field by field, and a rename is a compile error everywhere it is built. A dictionary prints the same JSON but documents as a generic object, and a renamed key drifts silently.

   </details>

## Check your understanding: worked problems
<!-- bite: 080005b3-36e3-49f9-97e7-645e4ae189ec -->

1. <!-- q: exact id="0a7d3e91" answer="420000" -->
   Egusi soup costs ₦4,200. What `price.amount` does `DishV2.From` send, in kobo?

   <details><summary>Answer</summary>

   $\text{amount} = \text{priceNaira} \times 100 = 4200 \times 100 = 420{,}000$ kobo.

   </details>

2. <!-- q: exact id="1b8e4fa2" answer="3" -->
   A week's change requests: (a) add `GET /orders/today`; (b) remove `portionsLeft` from dishes; (c) make the optional `q` search case-sensitive; (d) add an optional `spicy` field to dishes; (e) answer `201` instead of `200` for a restock. How many of the five are breaking?

   <details><summary>Answer</summary>

   $3$: (b) removes a field, (c) changes what a filter means, and (e) changes a status code. (a) is a new endpoint and (d) an optional field, both safe.

   </details>

3. <!-- q: exact id="2c9f50b3" answer="-100" -->
   In unchecked 32-bit `int` arithmetic, what is $2{,}147{,}483{,}647 \times 100$? (An `int` keeps the result minus a whole number of $4{,}294{,}967{,}296$s, landing between $-2{,}147{,}483{,}648$ and $2{,}147{,}483{,}647$.)

   <details><summary>Answer</summary>

   The true product is $214{,}748{,}364{,}700$. Subtract $50 \times 4{,}294{,}967{,}296 = 214{,}748{,}364{,}800$ to land in range: $214{,}748{,}364{,}700 - 214{,}748{,}364{,}800 = -100$.

   </details>

4. <!-- q: exact id="3da061c4" answer="1850" -->
   A v2 client sends `{"name":"Pepper soup","price":{"amount":185000,"currency":"NGN"}}`. What `PriceNaira` does `ToNewDish` pass to the service?

   <details><summary>Answer</summary>

   $185{,}000 \div 100 = 1{,}850$, with remainder $0$, so it is accepted as ₦1,850.

   </details>

## Practice — independent task
<!-- bite: 4c213d63-4414-4b92-bca8-63589ecc8a0a -->

Make the database store kobo, so v2 can accept any amount.

1. Write migration `006_price_kobo.sql`: add `price_kobo BIGINT`, backfill it as `price_naira * 100`, make it `NOT NULL`, and add a check that it is greater than $0$.
2. Give `Dish` a `PriceKobo` (`long`) and read it in the repository. Both presenters now read from kobo: `DishV2` directly, `DishV1` as `PriceKobo / 100`.
3. Decide aloud what v1 shows for a dish priced at $150{,}050$ kobo, and write the decision in `DishV1.From`.

**Done when** a v2 client can create a dish at $150{,}050$ kobo, `GET /v2/menu` (after part 2) shows exactly that amount, and v1 shows the number your decision promised.

## Your project so far
<!-- bite: cbbc8bd0-7ac9-4882-9321-b84b312c92e1 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    └── Features/
        └── Menu/
            ├── DishViews.cs      ← NEW: Money, DishV1, DishV2, each with From(Dish)
            ├── NewDishV2.cs      ← NEW: MoneyInput, NewDishV2.ToNewDish()
            └── MenuEndpoints.cs  ← every answer presented through DishV1.From
```

Files $28 + 2 = 30$, migrations still $5$, pin still $16$: presenters change bodies, not routes, and v1's bodies do not even change.

## Tradeoffs, limits and extensions
<!-- bite: cf47d78f-0372-436f-86d2-da7ca8516239 -->

Typed presenters cost one record per version per resource, and a `From` per record. For one resource and two versions that is cheap; for twenty resources it is a real tax, and teams reach for mapping libraries. This subject stays with hand-written `From` methods, because each one is short and a reader can see every field. Named limits: v2 can only accept whole naira until the Practice migration lands; `Pick` still reads `Dish` field names, which part $2$ fixes; and nothing serves v2 yet. The two records exist, and the routes arrive next.

## Before moving on
<!-- bite: fa3a09f2-7876-4062-8883-fc6c4bc1e497 -->

We now know which changes break clients, we chose the path, and we have two presenters and a v2 input record. But nothing serves v2 yet, and v1 has no end date.

**Next:** [[backend/frameworks/aspnet-core/03-designing-the-api-properly/024-versioning-2|024 — Versioning 2: Running Two Versions and Retiring One]]. A route group per version, the header way with `Vary`, and v1 retired with a sunset date.

## Related
<!-- bite: 52c605c5-a2a0-43a7-ae06-a32056a880a6 -->

- [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|Versioning 1 in Express]] — the same presenters, as functions
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/022-versioning-1|Versioning 1 in Spring Boot]] — the same presenters, as Java records
- [[backend/frameworks/aspnet-core/02-the-core-backend/011-errors-2|011 — Errors 2]] — the `{ data }` envelope and error codes that are part of the contract

## About this lesson
<!-- bite: 22b9dc1c-816c-4609-b56d-d794719e2f69 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the presenters, `NewDishV2` binding and refusals, and the unchanged v1 bytes are what they should do, modelled in `scripts/diagrams/aspnet_batch5.py` (3 safe and 5 breaking changes; $1500 \times 100 = 150{,}000$; `int.MaxValue` times $100$ wrapping to $-100$; $250{,}050$ refused; pin $16$ held; files $28 + 2 = 30$), asserted there before drawing, not observed. LIVE entry $173$ queues the nested-record binding, the `long` `Range` overload, and a byte-for-byte comparison of `GET /menu/1` before and after step $6$.
- **Level:** Intermediate. Lesson $023$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $1$ of $2$ on versioning — what breaks clients, the four ways to ask, the path chosen aloud, and typed presenters.
- **Sources:** this stub's topic list (what breaks clients, the four ways to ask for a version, one dish shown two ways), the Express and Spring Boot Versioning 1 lessons read for this batch, and lessons $008$–$022$ here for `NewDish`, the `{ data }` envelope and the error factories. Divergences stated in the open: orders stay unversioned (Express mounts them twice), `Money.Amount` is a `long` because this subject's `NewDish` allows prices up to `int.MaxValue`, and `Asp.Versioning.Http` is named and not chosen.
