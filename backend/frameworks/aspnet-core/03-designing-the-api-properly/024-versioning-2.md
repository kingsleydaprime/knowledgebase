---
id: 05d32a05-a783-4cb5-b88c-2f79819759f8
---

# Versioning 2: Running Two Versions and Retiring One

**Running two versions means serving the old and the new shape side by side from one app, then retiring the old one on a date every client was told about in advance.**

## Before you start
<!-- bite: 2f716c73-299d-4c6f-adee-3f73642e4df0 -->

You should have the presenters and the v2 input record from [[backend/frameworks/aspnet-core/03-designing-the-api-properly/023-versioning-1|023 — Versioning 1]], with the pin at $16$, $30$ files and migrations $001$–$005$.

After this lesson you will be able to:

1. Mount the same menu operations under `/menu`, `/v1/menu` and `/v2/menu` with route groups, and count what that does to the pin.
2. Give each version its own query words, so `sort=price` means something in v2 and nothing in v1.
3. Let a client choose the version with an `Api-Version` header, and tell caches with `Vary`.
4. Deprecate v1 with `Deprecation`, `Sunset` and `Link` headers, count who still calls it, and switch it off.

## What running two versions means
<!-- bite: a1f820e7-11f4-4ef1-ba03-060aa2b3066d -->

Part $1$ built two presenters, but every route still answers in v1. How does one app serve both shapes, at two addresses, without copying the service? And how do you switch the old one off without stranding anybody? Each version gets its own route group, all of them call the same `MenuService`, and v1 announces its own end date in every answer.

This is part $2$ of $2$. We mount the versions, give each its own query words, add the header way, and retire v1.

## Think of it like this
<!-- bite: 80d37e67-edc6-49e2-a1b4-c1841e000ab1 -->

Mama has two menu boards now, hanging side by side over one pot. Customers who read the old board still get served. Beside the old board she pins a note: "This board comes down on 1 July." Every week she counts how many people still order off the old board. When almost nobody does, she phones the last few regulars, and on 1 July the old board comes down and a sign points to the new one.

**Where the picture stops working.** Mama can see who reads which board. An API sees only requests, and only if it logs the path. That is why path versioning and the request logger work together: the log line *is* the count.

## Where we stopped
<!-- bite: 36dc91a2-271f-4ef4-b4e7-09995a1e38cd -->

`MenuEndpoints.MapMenuEndpoints` maps the eight menu operations onto one `/menu` group, each presenting through `DishV1`. `DishV2` and `NewDishV2` exist, but no route uses them. Two other things are about to matter. First, the staff guard from Middleware checks `path.StartsWith("/menu")` to decide what is a write, so a new `/v2/menu` prefix would walk straight past it. Second, `ListMenuQuery` knows only v1's words, `priceNaira` among them.

## Terms used in this lesson
<!-- bite: a6e53339-863b-4cb8-83cd-d738feac426e -->

1. **Mount**: This is the address prefix a group of routes is served under, like `/v2/menu`.
2. **Legacy alias**: This is the old unversioned address, `/menu`, kept working as v1 so shipped clients do not break.
3. **`Vary` header**: This is a response header that tells caches which request headers changed the answer. `Vary: Api-Version` means "do not hand a v1 answer to someone who asked for v2".
4. **Deprecated**: This means still working, but scheduled to go. Clients should move off.
5. **Sunset**: This is the date a deprecated version stops working.
6. **`410 Gone`**: This is the status code for "this used to exist and has been removed on purpose", which is more honest than `404`.

## Step 1: one mapping method, three mounts
<!-- bite: 12c4964f-5d5d-4d84-b245-70590dd244f4 -->

In ASP.NET Core a route group is just a value, so the same mapping method can be called on two groups. That is the whole mechanism. Change `MenuEndpoints` so it takes the group and its prefix instead of making `/menu` itself:

```csharp
public static class MenuEndpoints
{
    public static void MapMenuV1(RouteGroupBuilder menu, string prefix)
    {
        menu.MapGet("/{dishId:int}", async (int dishId, MenuService svc) =>
            Results.Ok(new { data = DishV1.From(await svc.GetAsync(dishId)) }));

        menu.MapPost("/", async (MenuService svc, NewDish input) =>
        {
            InputValidator.Validate(input);
            var dish = await svc.CreateAsync(input);
            return Results.Created($"{prefix}/{dish.Id}", new { data = DishV1.From(dish) });
        });
        // list (step 2), specials, change, remove, both restocks: as lesson 023 left them
    }
}
```

The `prefix` exists for one reason: `Location`. A dish created through `/v1/menu` must point back to `/v1/menu/7`, not to the legacy address. Make `Features/Menu/MenuV2Endpoints.cs` the same way, with v2's records:

```csharp
namespace MamaPutApi.Features.Menu;

public static class MenuV2Endpoints
{
    public static void MapMenuV2(RouteGroupBuilder menu)
    {
        menu.MapGet("/{dishId:int}", async (int dishId, MenuService svc) =>
            Results.Ok(new { data = DishV2.From(await svc.GetAsync(dishId)) }));

        menu.MapPost("/", async (MenuService svc, NewDishV2 input) =>
        {
            InputValidator.Validate(input);
            InputValidator.Validate(input.Price);
            var dish = await svc.CreateAsync(input.ToNewDish());
            return Results.Created($"/v2/menu/{dish.Id}", new { data = DishV2.From(dish) });
        });
        // list (step 2), specials, change, remove, both restocks: DishV2.From on every answer
    }
}
```

And in `Program.cs`, three mounts over the one service:

```csharp
MenuEndpoints.MapMenuV1(app.MapGroup("/menu").AddEndpointFilter<V1Deprecation>(), "/menu");
MenuEndpoints.MapMenuV1(app.MapGroup("/v1/menu").AddEndpointFilter<V1Deprecation>(), "/v1/menu");
MenuV2Endpoints.MapMenuV2(app.MapGroup("/v2/menu"));
```

(`V1Deprecation` arrives in step 4. Write the lines now, and the build goes green when it does.)

**Now fix the guard.** It decides "is this a write to something staff own?" from the path's start. Give it the full list of prefixes it guards, so a new mount cannot slip past:

```csharp
string[] guarded = ["/menu", "/v1/menu", "/v2/menu", "/orders"];
var isWrite = context.Request.Method != "GET"
    && guarded.Any(prefix => context.Request.Path.StartsWithSegments(prefix));
```

`StartsWithSegments` matches whole segments, so `/menu` guards `/menu/7` but not a future `/menuitems`.

**Done when** `POST /v2/menu` without the staff key answers `401` like `POST /menu` does, and with the key answers `201` with `Location: /v2/menu/<id>` and a `price` object in the body.

## Step 2: each version's own words
<!-- bite: 273e3cff-e8ae-432b-a053-1a6c9f8f406a -->

`GET /v2/menu?sort=priceNaira` must not work: v2 has no field by that name. And `maxPrice=2500` means ₦2,500 in v1, but v2 speaks kobo everywhere, so in v2 it must mean $2{,}500$ kobo. Changing what a filter means is a break (part $1$, step $1$), so each version gets its own words. Add this record to `ListMenuQuery.cs`:

```csharp
public sealed record MenuVocabulary(string PriceWord, int KoboPerUnit)
{
    public static readonly MenuVocabulary V1 = new("priceNaira", 1);  // prices in naira
    public static readonly MenuVocabulary V2 = new("price", 100);     // prices in kobo

    public string[] SortFields => ["name", PriceWord];
    public string[] PickFields => ["id", "name", PriceWord, "available", "portionsLeft"];

    // The table stores whole naira. Round so the same dishes match as in exact kobo.
    public int? MinNaira(long? min) => min is null ? null
        : (int)Math.Min((min.Value + KoboPerUnit - 1) / KoboPerUnit, int.MaxValue);  // up
    public int? MaxNaira(long? max) => max is null ? null
        : (int)Math.Min(max.Value / KoboPerUnit, int.MaxValue);                      // down
}
```

`ListMenuQuery.Parse` takes the vocabulary as its first argument, checks `sort` and `fields` against its lists, maps `vocabulary.PriceWord` to the `price_naira` column, and turns the price filters into naira with `MinNaira` and `MaxNaira`. Its price parameters widen from `int?` to `long?`, because a kobo filter can be $100$ times bigger. v1's handler passes `MenuVocabulary.V1`, v2's passes `MenuVocabulary.V2`, and v2 gets its own small `PickV2(DishV2, fields)`, whose `price` case writes the `Money` object.

Why round *up* for the minimum and *down* for the maximum? Take `minPrice=120001` kobo. A dish at ₦1,200 is $120{,}000$ kobo, which is too cheap, and a dish at ₦1,201 is $120{,}100$, which is fine. So the smallest whole naira that passes is $1{,}201$, which is $120{,}001 \div 100$ rounded up. In the same way, `maxPrice=250050` lets ₦2,500 through but not ₦2,501, so it rounds down to $2{,}500$. Over dishes at ₦1,200, ₦1,201, ₦1,500, ₦2,500 and ₦2,501, both filters together keep ₦1,201, ₦1,500 and ₦2,500. That is exactly the set a kobo comparison with no rounding keeps.

**Done when** `GET /v2/menu?sort=priceNaira` answers `400` naming `sort`, `GET /v2/menu?sort=price` works, and `GET /menu?sort=price` answers `400`.

## Step 3: the header way
<!-- bite: a4c69dfb-f0ec-4236-86b9-0f5c95a3a1e5 -->

Some clients would rather keep one address and send a header. Mama Put can offer that on the legacy `/menu` address: no header, or `Api-Version: 1`, means v1, and `Api-Version: 2` means v2. Make `Shared/ApiVersionHeader.cs`:

```csharp
namespace MamaPutApi.Shared;

public static class ApiVersionHeader
{
    public static IApplicationBuilder UseApiVersionHeader(this IApplicationBuilder app) =>
        app.Use(async (context, next) =>
        {
            var path = context.Request.Path;
            if (path.StartsWithSegments("/menu"))
            {
                context.Response.Headers.Append("Vary", "Api-Version");
                var asked = context.Request.Headers["Api-Version"].ToString();
                if (asked == "2")
                {
                    context.Request.Path = new PathString("/v2").Add(path);
                }
                else if (asked is not ("" or "1"))
                {
                    throw AppError.InvalidRequest(
                        [new InputProblem("Api-Version", "Api-Version must be 1 or 2")]);
                }
            }
            await next(context);
        });
}
```

It rewrites `/menu/1` to `/v2/menu/1`, and routing then finds the v2 endpoint. **The order matters, and it is the one ASP.NET-specific trap here.** If you never call `UseRouting()`, the framework puts routing at the very start of the pipeline. Routing would then pick the v1 endpoint *before* your rewrite runs, and the rewrite would change nothing. So say where routing goes:

```csharp
app.UseExceptionHandler();   // outermost, as before
app.Use(/* the logger */);
app.UseApiVersionHeader();   // NEW: rewrite first
app.UseRouting();            // NEW: then choose the endpoint
app.Use(/* the staff guard */);
```

`Vary: Api-Version` tells every cache between Mama Put and the phone that two requests for `/menu/1` with different `Api-Version` headers have different answers. Without it, a cache could store a v1 answer and hand it to a v2 client.

**Done when** `curl -H "Api-Version: 2" .../menu/1` answers with a `price` object and a `Vary: Api-Version` header, and `Api-Version: 3` answers `400` naming the header.

## Step 4: deprecating v1
<!-- bite: b33471ce-cd0b-4213-b220-65d878780036 -->

A version you never retire is a version you maintain forever. Retiring one well takes four things, and the first is to tell clients in every answer. Three standard headers do it:

1. `Deprecation: @1798761600` says when v1 was deprecated, as seconds since 1970 after an `@`. That number is 1 January 2027, 00:00 UTC.
2. `Sunset: Thu, 01 Jul 2027 00:00:00 GMT` says when it stops working, as an HTTP date.
3. `Link: <https://mamaput.example/docs/migrate-to-v2>; rel="deprecation"` points to the guide.

An endpoint filter adds them to every v1 and legacy answer. It is a group-level filter, so `/v2/menu` and `/orders` never see it. Make `Shared/V1Deprecation.cs`:

```csharp
namespace MamaPutApi.Shared;

public sealed class V1Deprecation(TimeProvider clock) : IEndpointFilter
{
    public static readonly DateTimeOffset Deprecated = new(2027, 1, 1, 0, 0, 0, TimeSpan.Zero);
    public static readonly DateTimeOffset Sunset = new(2027, 7, 1, 0, 0, 0, TimeSpan.Zero);
    private const string Guide = "https://mamaput.example/docs/migrate-to-v2";

    public async ValueTask<object?> InvokeAsync(
        EndpointFilterInvocationContext context, EndpointFilterDelegate next)
    {
        if (clock.GetUtcNow() >= Sunset)
        {
            return TypedResults.Problem(
                statusCode: StatusCodes.Status410Gone,
                title: "v1 has been retired",
                detail: $"Use /v2/menu. Guide: {Guide}");
        }
        var headers = context.HttpContext.Response.Headers;
        headers["Deprecation"] = $"@{Deprecated.ToUnixTimeSeconds()}";
        headers["Sunset"] = Sunset.ToString("r");
        headers.Append("Link", $"<{Guide}>; rel=\"deprecation\"");
        return await next(context);
    }
}
```

Register the clock once: `builder.Services.AddSingleton(TimeProvider.System);`. A test can hand the filter a fake clock set to 2 July 2027 and see the `410` without waiting six months.

The other three things are human, not code. **Second**, announce it: email, changelog, and the docs page marked deprecated (API Docs 2 does that). **Third**, watch the numbers (step 5). **Fourth**, switch off on the date. After the sunset the filter answers `410 Gone` without running any handler. A later release deletes the two v1 mount lines, and the pin drops by $16$ in the same change.

**Done when** every answer from `/menu` and `/v1/menu` carries the three headers, `/v2/menu` answers carry none, and a fake clock past the sunset makes `/v1/menu/1` answer `410`.

## Step 5: counting who still calls v1
<!-- bite: a8991028-1549-4715-aa96-8eb49b9bc931 -->

You cannot retire a version people still use, so measure. The logger from Middleware prints each request's path *after* the answer, which means after the header rewrite too. So a header-chosen v2 request logs as `/v2/menu/...`, and a v1 request logs as `/menu/...` or `/v1/menu/...`. Save a day of output to `requests.log` and count:

```bash
grep -cE '^/(v1/)?menu' requests.log    # v1: legacy address or /v1
grep -cE '^/v2/menu' requests.log       # v2
```

`grep -c` prints how many lines matched instead of the lines themselves. `-E` turns on extended patterns, where `(v1/)?` means "`v1/` once or not at all" and `^` pins the match to the start of the line. When the v1 count is near zero, look up who the last callers are, contact them, then let the sunset happen.

**Done when** you can print today's v1 and v2 counts with the two commands above.

## Worked example 1: the pin, mounted three times
<!-- bite: b9b53a4c-b4a6-4cd2-8bc8-938cb891089e -->

Three mounts of the same eight menu operations are twenty-four operations, because each is a different method and path that a client can call. Count it aloud:

$$\begin{aligned}
\text{menu} &= 8 \times 3 = 24 &&\text{/menu, /v1/menu, /v2/menu} \\
\text{pin} &= 24 + 6 + 2 = \mathbf{32} &&\text{orders and root unchanged} \\
\text{reads} &= 2 + 3 \times 3 + 3 = \mathbf{14} &&\text{root, 3 menu reads per mount, 3 orders reads} \\
\text{writes} &= 5 \times 3 + 3 = \mathbf{18} &&\text{5 menu writes per mount, 3 orders writes} \\
\text{files} &= 30 + 3 = \mathbf{33} &&\text{MenuV2Endpoints, ApiVersionHeader, V1Deprecation}
\end{aligned}$$

Check: $14 + 18 = 32$. By status: $200$ answers $6 \times 3 + 5 + 2 = 25$ times, $201$ answers $3 + 1 = 4$ times and $204$ answers $3$ times, and $25 + 4 + 3 = 32$. The header way adds no operation: it changes which existing one answers.

## Seeing the mounts
<!-- bite: 841db732-d6e3-45e4-a82e-d5b1687528c3 -->

Three groups, one service, and the count at the bottom.

![Three mounts, one service: the v1 mapping method is called on /menu and on /v1/menu, the v2 method on /v2/menu, 8 operations each, all over one MenuService; with 6 unversioned orders operations and 2 root operations the pin is 8 times 3 plus 6 plus 2, which is 32, made of 14 reads and 18 writes.](../../../images/aspnet5-mounts.svg)

## Worked example 2: the deprecation window and the falling share
<!-- bite: e5eb27e9-d1e9-48b0-8944-fede37326698 -->

**Formula.** The share of menu traffic still on v1 is

$$\text{share} = \frac{\text{v1 requests}}{\text{all menu requests}} \times 100\%$$

**Knowns.** Week $1$: $840$ v1 of $1{,}200$. Week $8$: $300$ of $1{,}500$. Week $20$: $12$ of $1{,}600$. **Unknown:** each week's share, and the days from deprecation to sunset.

$$\begin{aligned}
\text{week 1: } & \tfrac{840}{1200} \times 100\% = 70\% \\
\text{week 8: } & \tfrac{300}{1500} \times 100\% = 20\% \\
\text{week 20: } & \tfrac{12}{1600} \times 100\% = 0.75\% \\
\text{window: } & 31 + 28 + 31 + 30 + 31 + 30 = 181 \text{ days, January to June}
\end{aligned}$$

At week $20$ the twelve remaining requests are a few clients, not a crowd. That is the moment to look them up and write to them, not the moment to switch off early.

## Seeing v1 retired
<!-- bite: bd9383e0-4527-4a2e-9352-3e9f02e20c55 -->

The headers start the clock, the log shows the share falling, and the sunset ends it.

![Retiring v1: Deprecation at 1 January 2027 with Sunset and Link headers on every v1 answer; the access log shows v1 traffic at 840 of 1200 requests or 70 percent in week 1, 300 of 1500 or 20 percent in week 8, and 12 of 1600 or 0.75 percent in week 20, when the last callers are emailed; on 1 July 2027, 181 days on, v1 answers 410 Gone.](../../../images/aspnet5-retiring-v1.svg)

## The C# in this lesson
<!-- bite: 83e33149-5b81-409d-8740-8b059cfa2dfe -->

1. **`app.MapGroup("/v1/menu").AddEndpointFilter<V1Deprecation>()`**: A group returns a `RouteGroupBuilder`, and anything added to the group (filters, names, metadata) applies to every route mapped into it, including routes mapped after.
2. **`PathString.StartsWithSegments` and `new PathString("/v2").Add(path)`**: `PathString` compares and joins by whole segments, so you never build paths with string `+` and a stray slash.
3. **`asked is not ("" or "1")`**: A pattern: true when `asked` is neither the empty string nor `"1"`. It reads as the sentence it means.
4. **`sealed class V1Deprecation(TimeProvider clock) : IEndpointFilter`**: A primary constructor. `AddEndpointFilter<T>` builds the filter from the service container, so `clock` arrives by injection.
5. **`TimeProvider`**: .NET's replaceable clock. Code that asks `clock.GetUtcNow()` instead of `DateTimeOffset.UtcNow` can be tested at any date.
6. **`Sunset.ToString("r")`**: The `"r"` format writes the RFC 1123 HTTP date, `Thu, 01 Jul 2027 00:00:00 GMT`, always in GMT.

## Common pitfalls and traps
<!-- bite: b65543fd-02d5-4023-8227-af74445b1f44 -->

1. **A path-based guard that does not know the new prefix.** Middleware's guard checked `/menu` only, so `POST /v2/menu` would have skipped the staff key. Every new mount is a security question.
2. **Rewriting the path after routing has run.** Without an explicit `UseRouting()` after the rewrite, the endpoint is already chosen and the header does nothing.
3. **Forgetting `Vary`.** A cache can then serve a v1 answer to a v2 client.
4. **`Location` pointing at the wrong mount.** A v1 create through `/v1/menu` must point to `/v1/menu/7`. That is why `MapMenuV1` takes its prefix.
5. **Retiring with no warning and no numbers.** Send the headers from day one, count the callers, then switch off on the announced date, not before.
6. **Expecting error answers to carry the deprecation headers.** When a handler throws, the exception handler clears the response before writing the problem. A v1 `404` may arrive without `Deprecation`. This is stated as a limit, and the live check confirms it.

## Check your understanding
<!-- bite: bf66a251-cabe-4a94-81f4-ccb7f701fccb -->

Try each one before you open the answer.

1. <!-- q: open id="4e0b72d5" -->
   How does ASP.NET Core serve the same eight menu operations at both `/menu` and `/v1/menu` without copying them?

   <details><summary>Answer</summary>

   `MapMenuV1` takes a `RouteGroupBuilder`, and `Program.cs` calls it twice, once on `app.MapGroup("/menu")` and once on `app.MapGroup("/v1/menu")`. A group is just a value, so one mapping method can fill two groups.

   </details>

2. <!-- q: open id="5f1c83e6" -->
   Why did the staff guard need changing when `/v2/menu` was mounted?

   <details><summary>Answer</summary>

   It decided what was a staff write by checking `path.StartsWith("/menu")`. `/v2/menu` does not start with `/menu`, so `POST /v2/menu` would have skipped the key check. The guard now lists every guarded prefix.

   </details>

3. <!-- q: open id="6a2d94f7" -->
   The header rewrite works only if `app.UseRouting()` comes after it. Why?

   <details><summary>Answer</summary>

   Routing is the step that chooses the endpoint from the path. If you do not place it yourself, the framework runs it at the start of the pipeline, before the rewrite, so the v1 endpoint is already chosen and changing the path afterwards does nothing.

   </details>

4. <!-- q: open id="7b3ea508" -->
   What does `Vary: Api-Version` protect against?

   <details><summary>Answer</summary>

   A cache storing the answer for `/menu/1` and handing it to every caller. With `Vary: Api-Version`, the cache keeps separate answers per `Api-Version` value, so a v2 client never gets the v1 body.

   </details>

5. <!-- q: open id="8c4fb619" -->
   Why does v2 round `minPrice` up and `maxPrice` down when it turns kobo into naira?

   <details><summary>Answer</summary>

   The table holds whole naira. Rounding the minimum up keeps out a dish that is a little too cheap, and rounding the maximum down keeps out one a little too dear, so the dishes kept are exactly those whose kobo price is inside the kobo range asked for.

   </details>

6. <!-- q: open id="9d50c72a" -->
   After the sunset, why answer `410 Gone` instead of `404 Not Found`?

   <details><summary>Answer</summary>

   `404` says the thing was never found, which sends a developer hunting for a typo. `410` says it existed and was removed on purpose, and the problem body points to `/v2/menu` and the guide.

   </details>

## Check your understanding: worked problems
<!-- bite: 2364cb3d-a9e4-4cdf-8aac-1d9960a3e6c2 -->

1. <!-- q: exact id="ae61d83b" answer="40" -->
   An app has $8$ menu operations mounted at `/menu`, `/v1/menu`, `/v2/menu` and a new `/v3/menu`, plus $6$ unversioned orders operations and $2$ root operations. What is the pin?

   <details><summary>Answer</summary>

   $8 \times 4 + 6 + 2 = 32 + 8 = 40$.

   </details>

2. <!-- q: exact id="bf72e94c" answer="899" -->
   A v2 client sends `minPrice=89801` (kobo). Prices are stored in whole naira. What naira value does `MinNaira` pass to the query?

   <details><summary>Answer</summary>

   Round up: $89{,}801 \div 100 = 898.01$, so $899$. A dish at ₦898 is $89{,}800$ kobo, below the minimum; ₦899 is $89{,}900$, inside it.

   </details>

3. <!-- q: exact id="c083fa5d" answer="5" -->
   On one day the log holds $2{,}000$ menu lines: $100$ start with `/menu`, $0$ with `/v1/menu`, and the rest with `/v2/menu`. What percentage of menu traffic is still on v1?

   <details><summary>Answer</summary>

   $\tfrac{100 + 0}{2000} \times 100\% = 5\%$. The legacy address counts as v1.

   </details>

4. <!-- q: exact id="d194b06e" answer="92" -->
   v1 is deprecated on 1 April and its sunset is 2 July of the same year. How many days is the window? (April has $30$ days, May $31$, June $30$.)

   <details><summary>Answer</summary>

   $30 + 31 + 30 = 91$ days to 1 July, plus $1$ to 2 July: $92$.

   </details>

## Practice — independent task
<!-- bite: 895e5ad6-0790-410e-8192-2e36cbd36dec -->

Add the media-type way beside the header way.

1. Extend `ApiVersionHeader` so `Accept: application/vnd.mamaput.v2+json` on `/menu` also selects v2. When both the header and the media type are sent and they disagree, answer `400`.
2. Add `Accept` to the `Vary` header, since it now changes the answer too.
3. Write a test for `V1Deprecation` with a fake `TimeProvider` set to 30 June 2027, 23:59:59 UTC, and another at 1 July 2027, 00:00:00 UTC.

**Done when** all three ways (path, header, media type) reach v2, disagreeing headers answer `400`, and the two clock tests show one second's difference between the headers and the `410`.

## Your project so far
<!-- bite: 0ca1d8e1-6193-45f9-9e0c-e59514e12d6a -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── Program.cs                   ← three mounts, UseApiVersionHeader, UseRouting, TimeProvider, guard prefixes
    ├── Features/
    │   └── Menu/
    │       ├── MenuEndpoints.cs     ← MapMenuV1(group, prefix): called for /menu and /v1/menu
    │       ├── MenuV2Endpoints.cs   ← NEW: MapMenuV2 with DishV2, NewDishV2, PickV2
    │       └── ListMenuQuery.cs     ← + MenuVocabulary (V1 naira words, V2 kobo words)
    └── Shared/
        ├── ApiVersionHeader.cs      ← NEW: Api-Version on /menu, Vary, rewrite to /v2
        └── V1Deprecation.cs         ← NEW: Deprecation, Sunset, Link; 410 after the sunset
```

Files $30 + 3 = 33$, migrations still $5$, pin $16 \to 32$, as worked example $1$ derives.

![The operation pin across batch 5: presenters hold it at 16 through lessons 022 and 023 with files 28 then 30, three menu mounts take it to 32 operations of 14 reads and 18 writes with 33 files, and the documentation lessons describe those 32 without adding any.](../../../images/aspnet5-pin-counts.svg)

## Tradeoffs, limits and extensions
<!-- bite: d47c0c3a-d264-4f56-bac3-6a740a8396ad -->

Path versions are easy to see, route, cache and count, and the cost is two addresses for one dish. The header way, offered here only on the legacy address, keeps one address and costs a rewrite that must sit before routing, plus `Vary` on every answer. Named limits: error answers may lose the deprecation headers (pitfall $6$, live check queued); deleting the v1 mounts after the sunset is a later release, and its pin change ($32 \to 16$) belongs to that change; and if Mama Put ever needs several version schemes at once, with version reporting, `Asp.Versioning.Http` is the revisit named in part $1$.

## Before moving on
<!-- bite: 97924418-3ec8-4f3b-bf00-cc9da5016d73 -->

Mama Put now runs two versions over one service, lets clients choose by path or header, and has a public end date for v1. But nothing tells a new developer what either version looks like, short of reading the C#.

**Next:** [[backend/frameworks/aspnet-core/03-designing-the-api-properly/025-api-docs-1|025 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]. The records we wrote turn into a written contract.

## Related
<!-- bite: db254695-125a-48bc-bb16-b3a43441ff1d -->

- [[backend/frameworks/express/03-designing-the-api-properly/022-versioning-2|Versioning 2 in Express]] — a router per version
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Versioning 2 in Spring Boot]] — controllers per version and an interceptor for the headers
- [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|005 — Middleware]] — the logger and the guard this lesson leans on

## About this lesson
<!-- bite: b75de7a0-f096-43bb-b043-dc836e647430 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the three mounts, the guard's prefix list, the vocabulary rounding, the header rewrite with explicit `UseRouting()`, and the deprecation filter's headers and `410` are what they should do, modelled in `scripts/diagrams/aspnet_batch5.py` (pin $8 \times 3 + 6 + 2 = 32$, $14$ reads and $18$ writes, $200 \times 25$, $201 \times 4$, $204 \times 3$; kobo filters $120{,}001 \to 1{,}201$ and $250{,}050 \to 2{,}500$ keeping $3$ of $5$; epoch $1798761600$; $181$ days; shares $70\%$, $20\%$, $0.75\%$; files $33$), asserted there before drawing, not observed. LIVE entry $173$ queues the rewrite-before-routing order, whether error answers keep the deprecation headers, the logger printing the rewritten path, and the filter's injection of `TimeProvider`.
- **Level:** Intermediate. Lesson $024$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $2$ of $2$ on versioning — a route group per version, each version's own query words, the header way with `Vary`, and v1 retired with a sunset date.
- **Sources:** this stub's topic list (a router per version, the header way with `Vary`, deprecating v1 with a sunset date), the Express and Spring Boot Versioning 2 lessons read for this batch, and lessons $005$, $011$ and $019$ here for the guard, the logger, the error handler and the listing door. Divergences stated in the open: the header way is offered only on the legacy address, a group endpoint filter carries the deprecation headers (Spring used an interceptor), and the guard's prefix list is a fix this subject needed because its guard matched paths by their start.
