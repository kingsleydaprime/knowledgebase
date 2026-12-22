---
id: 42301c33-a05b-4755-8cea-ff032396ab80
---

# API Docs with OpenAPI 1: Schemas That Describe Themselves

**OpenAPI is a standard file format that describes an HTTP API: every path, what each one accepts, and what each one answers, written so both people and programs can read it.**

## Before you start
<!-- bite: a8e0403d-86c8-4577-9571-8fdab7430b03 -->

You should have both versions running from [[backend/frameworks/aspnet-core/03-designing-the-api-properly/024-versioning-2|024 — Versioning 2]], with the pin at $32$, $33$ files and migrations $001$–$005$.

After this lesson you will be able to:

1. Add ASP.NET Core's built-in OpenAPI generator and make one document per version.
2. Make handlers name their answer types with `TypedResults`, so the generator can describe the bodies.
3. Read how validation attributes become schema rules, and add a description where an attribute cannot say the rule.
4. Print a record's JSON Schema straight from the code, with no server running.

## What API docs and OpenAPI are
<!-- bite: 3ad7a342-7114-4953-823b-62ab5846d4c4 -->

The phone team wants to build against v2. Today the only way to learn what `POST /v2/menu` takes is to read `NewDishV2.cs`. What if the API could describe itself, from the same records the code already uses, so the description can never drift from the code? That is what an OpenAPI document generated from the code does: it reads the routes, the parameter types and the answer types, and writes them out as JSON.

This is part $1$ of $2$. Here we generate the documents and make our types describe themselves. Part $2$ serves the documents, saves them as files and checks them.

## Choosing the generator, out loud
<!-- bite: 4d5c49f9-2ef4-4874-a424-cca5e9c24a13 -->

ASP.NET Core has three common ways to make an OpenAPI document:

1. **`Microsoft.AspNetCore.OpenApi`**, built in since .NET 9. It reads minimal API endpoints and their types, and makes one or more named documents.
2. **Swashbuckle**, the older community generator. For years it came with the template; since .NET 9 the template uses the built-in one instead.
3. **NSwag**, which generates documents and also client code.

Mama Put uses **the built-in one**. It is the framework's own, it understands minimal APIs and route groups directly, and named documents map neatly onto our two versions. Swashbuckle is still the easiest way to get a browsable page, so part $2$ borrows only its **UI** package, not its generator. NSwag's client generation is named in part $2$ and not chosen.

## Think of it like this
<!-- bite: d6b469f1-03f6-40ce-b280-8fa83676a041 -->

Mama's recipe book was written by a cousin who watched her cook once. Now Mama cooks differently and the book is wrong. A better book would write itself while she cooks: every pot she lifts, every pinch of salt, noted down as it happens. Then the book is always right, because it is made from the cooking itself.

**Where the picture stops working.** The self-writing book only sees what Mama does with her hands. It cannot see what she thinks: "whole naira only for now" lives in her head. In code, that is a rule inside a method, which no generator can read. Step $3$ writes it down by hand, in a description.

## Where we stopped
<!-- bite: 7d487d26-7ce8-4608-b043-866cbf800881 -->

Both versions run. But every handler returns `Results.Ok(new { data = ... })`. `Results.Ok` returns `IResult`, which to the generator means "some answer", and `new { data = ... }` is an anonymous type with no name. So if we turned the generator on today, it would list all $32$ operations, with their paths and parameters, and know nothing about any answer body. The records we built in Versioning 1 would be invisible.

## Terms used in this lesson
<!-- bite: 22549bd7-4ffb-4112-9e64-c2c4757c059a -->

1. **OpenAPI document**: This is one JSON (or YAML) file describing an API: its paths, operations, parameters, request bodies and answers.
2. **Schema**: This is the part of the document that describes the shape of one piece of data, like a dish: which fields, which types, which rules.
3. **JSON Schema**: This is the general standard for describing JSON shapes. OpenAPI schemas are written in it.
4. **Typed result**: This is a result whose C# type says what it answers, like `Ok<Envelope<DishV2>>`, instead of the bare `IResult`.
5. **Operation**: This is one method on one path, like `GET /v2/menu/{dishId}`. The pin counts operations; so does the document.

## Step 1: two documents, one per version
<!-- bite: 366ad42b-fec2-44ed-b97f-c029213ddfaf -->

The `webapi` template may already have added the package and two lines (`AddOpenApi`, `MapOpenApi`) to your project. Check your `.csproj` for `Microsoft.AspNetCore.OpenApi`. If it is missing, add it:

```bash
dotnet add package Microsoft.AspNetCore.OpenApi
```

Record the version it adds in your notes, as lesson $001$ asked for the SDK. Then make `Shared/OpenApiDocs.cs`:

```csharp
namespace MamaPutApi.Shared;

public static class OpenApiDocs
{
    public static IServiceCollection AddMamaPutOpenApi(this IServiceCollection services)
    {
        services.AddOpenApi("v1");
        services.AddOpenApi("v2");
        return services;
    }
}
```

Each document has a name. Which operations land in which document comes from the **group name** on each endpoint. In `Program.cs`, add one call to each menu mount:

```csharp
builder.Services.AddMamaPutOpenApi();
// ...
MenuEndpoints.MapMenuV1(app.MapGroup("/menu").WithGroupName("v1")
    .AddEndpointFilter<V1Deprecation>(), "/menu");
MenuEndpoints.MapMenuV1(app.MapGroup("/v1/menu").WithGroupName("v1")
    .AddEndpointFilter<V1Deprecation>(), "/v1/menu");
MenuV2Endpoints.MapMenuV2(app.MapGroup("/v2/menu").WithGroupName("v2"));

app.MapOpenApi();   // serves /openapi/v1.json and /openapi/v2.json
```

The built-in rule is: an endpoint with **no** group name goes into **every** document, and an endpoint with a group name goes only into the document of that name. So `/orders` and the two root routes appear in both, and each menu mount appears in its own. Part $2$ counts the result.

`MapOpenApi` adds one route of its own. It is documentation machinery, not Mama Put's API, so it is **excluded from the pin by name**, as lesson $003$ promised the OpenAPI arc would. The pin stays $32$.

**Done when** `GET /openapi/v2.json` answers a JSON document whose `paths` include `/v2/menu` and `/orders` but not `/v1/menu`.

## Step 2: answers that name their types
<!-- bite: 1e343f1d-6acc-4eff-8814-e63b4e785a4b -->

The generator can only describe a body whose type it can see. Two changes make every body visible. First, replace the anonymous envelope with named records. Make `Shared/Envelope.cs`:

```csharp
namespace MamaPutApi.Shared;

public record Envelope<T>(T Data);

public record PageMeta(int Page, int Limit, int Total, int TotalPages);

public record ListPage<T>(IReadOnlyList<T> Data, PageMeta Meta);
```

`Envelope<DishV2>` serialises to exactly `{"data": {...}}`, the same bytes as before. Second, return `TypedResults` and say the return type in the lambda:

```csharp
menu.MapGet("/{dishId:int}", async Task<Ok<Envelope<DishV2>>> (int dishId, MenuService svc) =>
        TypedResults.Ok(new Envelope<DishV2>(DishV2.From(await svc.GetAsync(dishId)))))
    .WithName("GetDishV2")
    .WithSummary("One dish, with its price in kobo")
    .ProducesProblem(StatusCodes.Status404NotFound);

menu.MapPost("/", async Task<Created<Envelope<DishV2>>> (MenuService svc, NewDishV2 input) =>
    {
        InputValidator.Validate(input);
        InputValidator.Validate(input.Price);
        var dish = await svc.CreateAsync(input.ToNewDish());
        return TypedResults.Created($"/v2/menu/{dish.Id}", new Envelope<DishV2>(DishV2.From(dish)));
    })
    .WithName("CreateDishV2")
    .ProducesProblem(StatusCodes.Status400BadRequest)
    .ProducesProblem(StatusCodes.Status401Unauthorized);
```

`Ok<Envelope<DishV2>>` tells the generator "this answers $200$ with an envelope holding a `DishV2`". The refusals are **thrown**, not returned, and reach the exception handler, which the generator cannot see. So `.ProducesProblem(...)` says out loud which problem answers each route can give. `WithName` gives each operation a unique `operationId`, which client generators use as a method name. Two operations with the same name confuse every tool downstream, and `MapMenuV1` runs twice, so it cannot hard-code its names. Give it a third parameter, `string nameSuffix` (`"V1Legacy"` for `/menu`, `"V1"` for `/v1/menu`), and write `.WithName($"GetDish{nameSuffix}")`.

One route cannot name its type exactly: the list. With `fields=name`, `Pick` trims each item into a dictionary, so the list answers "a page of dishes, possibly trimmed". Keep that handler returning `IResult` and say what it usually answers:

```csharp
    .Produces<ListPage<DishV2>>(StatusCodes.Status200OK)
    .WithDescription("Each item may be trimmed to the fields named in `fields`.")
```

Do the same for v1 with `DishV1`, and for the orders routes with their records.

**Done when** `GET /openapi/v2.json` shows a `DishV2` schema and `GET /v2/menu/{dishId}`'s `200` answer refers to an envelope holding it.

## Step 3: inputs that describe themselves
<!-- bite: e0ec5dc2-1d4f-4c98-8b07-dc705eb85ee6 -->

Inputs need no new code. The validation attributes from Validation 1 are already on `NewDish` and `NewDishV2`, and the generator turns them into schema rules. For `NewDish`, expect something like this under `components.schemas` (the exact layout depends on your SDK; record yours):

```json
"NewDish": {
  "required": ["name"],
  "type": "object",
  "properties": {
    "name": { "type": "string", "minLength": 1, "maxLength": 80 },
    "priceNaira": { "type": "integer", "format": "int32", "minimum": 1, "maximum": 2147483647 }
  }
}
```

`priceNaira` is not in `required`, because no attribute says so. A missing `priceNaira` reads as $0$, and `Range` refuses $0$, so the API is still strict. The document is just less clear than the code, and Practice fixes that.

Now the rule no attribute can carry. `NewDishV2.ToNewDish()` refuses amounts that are not whole naira, and that check lives inside a method, where no generator looks. Write it where the document will show it, with `Description` from `System.ComponentModel`:

```csharp
public record MoneyInput(
    [property: Range(100L, 214_748_364_700L, ErrorMessage = "price.amount must be 100 to 214748364700 kobo")]
    [property: Description("Kobo. Whole naira only for now: a multiple of 100.")]
    long Amount,
    [property: RegularExpression("^NGN$", ErrorMessage = "price.currency must be NGN")]
    [property: Description("Always NGN.")]
    string Currency);
```

The generator copies a `Description` into the schema's `description`. A phone developer reading `amount` now learns the rule before their first `400`.

**Done when** the v2 document's `MoneyInput` schema shows `minimum`, `maximum`, the `pattern` for currency, and both descriptions.

## Step 4: the schema without a server
<!-- bite: 016c92c3-26dd-4368-9750-2fe690637ce3 -->

You do not need a running app to see a record's shape. .NET 9 added `JsonSchemaExporter`, which turns any type into JSON Schema using the same rules the serializer uses. Add a test to `MamaPutApi.Tests`:

```csharp
using System.Text.Json;
using System.Text.Json.Schema;
using MamaPutApi.Features.Menu;

public class SchemaTests
{
    [Fact]
    public void DishV2_speaks_kobo_not_naira()
    {
        var schema = JsonSchemaExporter.GetJsonSchemaAsNode(JsonSerializerOptions.Web, typeof(DishV2));
        var properties = schema["properties"]!.AsObject();

        Assert.True(properties.ContainsKey("price"));
        Assert.False(properties.ContainsKey("priceNaira"));
        Assert.True(properties["price"]!["properties"]!.AsObject().ContainsKey("amount"));
    }
}
```

`JsonSerializerOptions.Web` is camelCase, like the app, so the names in the schema are the names on the wire. This test fails the day someone adds `priceNaira` back to `DishV2`, which would be a quiet break of v2's contract.

**Done when** `dotnet test` passes `DishV2_speaks_kobo_not_naira`, and fails when you add a `PriceNaira` property to `DishV2` to check.

## Worked example 1: three attributes, five rules
<!-- bite: 6f01803b-1bea-4dab-828d-d277778d6200 -->

**Count.** Each attribute on `NewDish` becomes one or two schema keywords:

$$\begin{aligned}
\texttt{Required} &\to \texttt{required} &&1 \\
\texttt{StringLength(80, MinimumLength = 1)} &\to \texttt{minLength}, \texttt{maxLength} &&2 \\
\texttt{Range(1, int.MaxValue)} &\to \texttt{minimum}, \texttt{maximum} &&2 \\
\text{total} &= 1 + 2 + 2 = \mathbf{5} &&\text{from 3 attributes}
\end{aligned}$$

Read them back as the sentences they are: a name must be there, $1$ to $80$ characters long, and a price must be from $1$ to $2{,}147{,}483{,}647$. Every one of the five is a rule the code enforces, so the document cannot promise anything the API does not do.

## Seeing where the docs come from
<!-- bite: 5512a4f5-e834-4ffb-be83-49f914ed0e8b -->

The return type is the switch: `IResult` hides the body, a typed result names it.

![Docs read from types: a handler that returns IResult from Results.Ok tells the generator nothing about its body, 0 of 8 menu operations; returning TypedResults.Ok of Envelope of DishV2 names the body, so 7 of 8 gain a body schema, DELETE's 204 having no body; and NewDish's 3 attributes Required, StringLength and Range become 5 schema keywords.](../../../images/aspnet5-docs-from-types.svg)

## Worked example 2: how many menu answers gain a schema
<!-- bite: 0a814ac9-a9c8-4acb-b169-cc915773d3e9 -->

Before step $2$, every menu handler returned `IResult`, so $0$ of the $8$ menu operations per mount had a described body. After it:

| Operation | Success answer | Body schema |
|---|---|---|
| `GET /` (list) | `200` | `ListPage<DishV2>`, declared with `Produces` |
| `GET /specials` | `200` | `ListPage<DishV2>` |
| `GET /{dishId}` | `200` | `Envelope<DishV2>` |
| `POST /` | `201` | `Envelope<DishV2>` |
| `PATCH /{dishId}` | `200` | `Envelope<DishV2>` |
| `POST /{dishId}/restock` | `200` | `Envelope<DishV2>` |
| `POST /restock` | `200` | `Envelope<IReadOnlyList<DishV2>>` |
| `DELETE /{dishId}` | `204` | none: there is no body |

$7$ of $8$ now carry a body schema, and the eighth has no body to describe. That is the most a document can say, and the same holds for each v1 mount with `DishV1`.

## The C# in this lesson
<!-- bite: 02cb0b6d-6de2-4da3-8285-19158272a3c8 -->

1. **`async Task<Ok<Envelope<DishV2>>> (int dishId, MenuService svc) => ...`**: A lambda with an explicit return type, written before the parameter list. The generator reads it to describe the answer.
2. **`TypedResults.Ok(...)` versus `Results.Ok(...)`**: Same answer on the wire. `TypedResults` returns `Ok<T>`, which carries `T` in its type; `Results` returns plain `IResult`.
3. **`record Envelope<T>(T Data)`**: A generic record. Each use (`Envelope<DishV1>`, `Envelope<DishV2>`) is its own type, so each gets its own schema.
4. **`.ProducesProblem(StatusCodes.Status404NotFound)`**: Endpoint metadata that adds a problem answer to the document. It changes nothing at run time.
5. **`[property: Description("...")]`**: `System.ComponentModel.DescriptionAttribute`, aimed at the generated property. The generator copies it into the schema.
6. **`schema["properties"]!.AsObject()`**: `JsonNode` navigation. `!` tells the compiler "I know this is not null", and `AsObject()` lets you ask which keys exist.

## Common pitfalls and traps
<!-- bite: 8ec44ebd-b485-4180-89bc-a3d86b73ee6a -->

1. **Anonymous types in answers.** `new { data = dish }` has no name and no schema. Use a named record.
2. **`IResult` everywhere.** The document lists the route and nothing about its body. Return `TypedResults` with the type in the signature.
3. **Thrown errors left out.** The generator cannot see what the exception handler writes. Declare each problem answer with `ProducesProblem`.
4. **Duplicate operation names.** The same `WithName` on two mounts breaks client generators. Name each mount's operations differently.
5. **Rules hidden in methods.** Anything checked inside code, like "multiple of $100$", is invisible to the generator. Put it in a `Description`, or in the schema itself (Practice).
6. **Counting `/openapi/{documentName}.json` as an operation.** It is machinery and stays out of the pin.

## Check your understanding
<!-- bite: 6e249c1e-1e70-4d10-ae10-f98b24c6a0ba -->

Try each one before you open the answer.

1. <!-- q: open id="e2a61f7c" -->
   Why can a generated OpenAPI document not drift from the code the way a hand-written one can?

   <details><summary>Answer</summary>

   It is made from the code itself: the routes, the parameter types, the answer types and the attributes. Change a record and the next document changes with it. A hand-written document only changes when someone remembers to edit it.

   </details>

2. <!-- q: open id="f3b72a8d" -->
   Which endpoints appear in both the v1 and the v2 document, and why?

   <details><summary>Answer</summary>

   `/orders` and the two root routes. They have no group name, and the built-in rule puts an endpoint with no group name into every document.

   </details>

3. <!-- q: open id="04c83b9e" -->
   `Results.Ok(x)` and `TypedResults.Ok(x)` send the same bytes. Why does the choice matter?

   <details><summary>Answer</summary>

   `Results.Ok` returns `IResult`, which hides the body type from the generator. `TypedResults.Ok` returns `Ok<T>`, so the generator can see `T` and describe it as a schema.

   </details>

4. <!-- q: open id="15d94caf" -->
   Why does every route need `ProducesProblem` for its refusals?

   <details><summary>Answer</summary>

   The refusals are thrown and written by the exception handler, which the generator cannot see. Without `ProducesProblem`, the document would claim the route only ever succeeds.

   </details>

5. <!-- q: open id="26ea5db0" -->
   Why is the list route the one handler that keeps `IResult`?

   <details><summary>Answer</summary>

   With `fields`, `Pick` trims each dish into a dictionary, so the answer is not always a `ListPage<DishV2>`. The route declares the usual shape with `Produces` and says in its description that items may be trimmed.

   </details>

6. <!-- q: open id="37fb6dc1" -->
   What does the `DishV2_speaks_kobo_not_naira` test protect against?

   <details><summary>Answer</summary>

   Someone adding `priceNaira` back to `DishV2`, or renaming `price`. Either would quietly change v2's contract. The test reads the schema straight from the type and fails on either change, without a server.

   </details>

## Check your understanding: worked problems
<!-- bite: 13fca5e0-2df8-46ac-8e29-32d28a0e3bda -->

1. <!-- q: exact id="48a07dd2" answer="6" -->
   A record has `[Required]` on two properties, `[StringLength(50, MinimumLength = 2)]` on one, and `[Range(0, 500)]` on another. How many schema rules do these attributes produce? (Each required property counts as one rule.)

   <details><summary>Answer</summary>

   $\texttt{Required}$ on $2$ properties gives $2$; $\texttt{StringLength}$ gives $\texttt{minLength}$ and $\texttt{maxLength}$, $2$; $\texttt{Range}$ gives $\texttt{minimum}$ and $\texttt{maximum}$, $2$. Total $2 + 2 + 2 = 6$.

   </details>

2. <!-- q: exact id="59b18ee3" answer="10" -->
   An orders mount has $6$ operations: $5$ answer with a body and $1$ answers `204`. A shop has $2$ such mounts, both converted to `TypedResults`. How many operations carry a body schema?

   <details><summary>Answer</summary>

   $5 \times 2 = 10$. The two `204` answers have no body to describe.

   </details>

3. <!-- q: exact id="6ac290f4" answer="3" -->
   An app has endpoints in groups `"v1"` ($5$ of them), `"v2"` ($4$), and $3$ with no group name. Documents `"v1"` and `"v2"` are registered. How many endpoints appear in both documents?

   <details><summary>Answer</summary>

   Only the $3$ with no group name. Each grouped endpoint appears only in the document of its own name.

   </details>

4. <!-- q: exact id="7bd30a05" answer="32" -->
   Mama Put's pin is $32$. Adding `MapOpenApi()` serves two document addresses. What is the pin afterwards?

   <details><summary>Answer</summary>

   Still $32$. The document routes are documentation machinery, excluded from the pin by name.

   </details>

## Practice — independent task
<!-- bite: b03f7b48-f8d3-4b6f-a7da-a8dbdad853e1 -->

Make the schema say what the code checks.

1. Add a schema transformer with `options.AddSchemaTransformer(...)` inside `AddOpenApi("v2", ...)` that sets `multipleOf: 100` on `MoneyInput.amount`. The transformer's object model changed between `Microsoft.OpenApi` versions, so write it against the version your SDK brought in and note which one.
2. Make `priceNaira` required in the `NewDish` schema, without changing what the API accepts.

**Done when** the v2 document's `amount` shows `multipleOf: 100`, `NewDish`'s `required` lists both fields, and `POST /menu` answers exactly as it did before.

## Your project so far
<!-- bite: d7856212-38b3-4ce6-8b17-5db3018ae7c0 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── <project>.csproj           ← + Microsoft.AspNetCore.OpenApi (version recorded, not pinned)
    ├── Program.cs                 ← AddMamaPutOpenApi, WithGroupName on each mount, MapOpenApi
    ├── Shared/
    │   ├── OpenApiDocs.cs         ← NEW: documents v1 and v2
    │   └── Envelope.cs            ← NEW: Envelope<T>, PageMeta, ListPage<T>
    ├── Features/
    │   ├── Menu/                  ← TypedResults, WithName, ProducesProblem; Description on MoneyInput
    │   └── Orders/                ← TypedResults, WithName, ProducesProblem
    └── MamaPutApi.Tests/
        └── SchemaTests.cs         ← NEW (test project, not counted): DishV2 speaks kobo
```

Files $33 + 2 = 35$, migrations still $5$, pin still $32$: the documents describe operations, they do not add any.

## Tradeoffs, limits and extensions
<!-- bite: ddd1c13b-edcb-4bb8-a2a5-2f89a8d9903c -->

Generating the document from the code means it cannot drift, and the cost is that the code must carry everything the document says: typed results, names, problem declarations and descriptions. That is extra ceremony on every handler, and it is the price of a contract you never edit by hand. Named limits: the list's trimmed items are described in words, not in the schema; rules inside methods need a `Description` or a transformer; and which properties land in `required` depends on attributes and SDK options, so record what yours prints. The live check compares it with this lesson's sample.

## Before moving on
<!-- bite: b87ead82-eb8d-4f12-baee-b357bbe4c741 -->

The API now describes itself, version by version, from its own records. But the documents only exist while the app runs, nobody has counted what is in them, and nothing stops a change from quietly breaking the contract.

**Next:** [[backend/frameworks/aspnet-core/03-designing-the-api-properly/026-api-docs-2|026 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]. Count the operations, serve a browsable page, commit the files, and let a check catch the drift.

## Related
<!-- bite: ef4a05a7-972a-48e6-8caf-91c0d695c854 -->

- [[backend/frameworks/express/03-designing-the-api-properly/023-api-docs-1|API Docs 1 in Express]] — schemas written with a validation library that also describes them
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-1|API Docs 1 in Spring Boot]] — springdoc reading Java records
- [[backend/frameworks/aspnet-core/02-the-core-backend/008-validation-1|008 — Validation 1]] — the attributes that now become schema rules

## About this lesson
<!-- bite: 72304339-10ad-4622-99a9-70a3760dfa9d -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the package, the two named documents and their group-name split, every generated schema (including the `NewDish` sample and which properties land in `required`), the `Description` copy, and `JsonSchemaExporter`'s output are what they should do, modelled in `scripts/diagrams/aspnet_batch5.py` ($3$ attributes giving $5$ keywords; typed bodies $0 \to 7$ of $8$; pin $32$ held; files $33 + 2 = 35$), asserted there before drawing, not observed. LIVE entry $173$ queues the template's own OpenAPI lines, the document split, the schema layout and the `required` list against this lesson's sample.
- **Level:** Intermediate. Lesson $025$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $1$ of $2$ on API docs — the built-in generator chosen aloud, a document per version, typed results, attribute-made schema rules, and JSON Schema from the code.
- **Sources:** this stub's topic list (schemas that describe themselves, response schemas that type the presenters, JSON Schema from the code), the Express and Spring Boot API Docs 1 lessons read for this batch, and lessons $003$, $008$, $011$ and $023$–$024$ here for the pin's exclusion rule, the attributes, the envelope and the presenters. Divergences stated in the open: the generator is the framework's built-in one (Spring used springdoc), Swashbuckle is kept for its UI only, and the list route keeps `IResult` because field selection trims its items.
