---
id: 8acdb143-4d96-4148-b6cb-a24472ffc00b
---

# API Docs with OpenAPI 2: Building, Serving and Checking the Document

**An OpenAPI document is a contract only when it is counted, served where clients can read it, saved beside the code, and checked on every change, so that a break shows up as a failed check instead of a phone call.**

## Before you start
<!-- bite: 918d0130-d7bd-46d6-a8c5-5b8c2eb73a82 -->

You should have the two generated documents from [[backend/frameworks/aspnet-core/03-designing-the-api-properly/025-api-docs-1|025 — API Docs with OpenAPI 1]], with the pin at $32$, $35$ files and migrations $001$–$005$.

After this lesson you will be able to:

1. Count the operations in each document and show that they add up to the pin.
2. Serve both documents, with a browsable page for each, and v1 marked deprecated.
3. Save the documents as files at build time, and commit them.
4. Catch drift, lint mistakes and contract breaks with three small checks, and give the phone team typed code from the file.

## What an OpenAPI document holds
<!-- bite: 6c284a82-1b86-4e4e-aa71-40f94924465f -->

`/openapi/v2.json` exists while the app runs. But what exactly is in it, and how would anyone notice if tomorrow's change quietly removed a field? A document holds four things that matter here: `info` (title and version), `paths` (every operation), `components.schemas` (every shape), and flags like `deprecated`. Each of those can be counted, and anything that can be counted can be checked.

This is part $2$ of $2$. We count the documents against the pin, serve them, save them as files, and put three checks around them.

## Think of it like this
<!-- bite: 735e92c8-774e-4ed5-b848-663ce9d5443b -->

Mama has a menu board, and now she keeps a photo of it in the shop's book. Every evening her daughter takes a fresh photo and holds it beside yesterday's. If anything moved, a price or a dish, she asks "did you mean to change this?" before the regulars find out tomorrow.

**Where the picture stops working.** The daughter compares by eye and may miss a small change. A computer compares every character, so it never misses one, but it also cannot tell a good change from a bad one. It only says *something changed*, and a person decides. That split, machine notices and human decides, is the whole design of step $4$.

## Where we stopped
<!-- bite: 9794184b-c44f-4be8-b316-1400fbf424e3 -->

`AddMamaPutOpenApi` registers documents `v1` and `v2`, each mount carries its group name, and `MapOpenApi()` serves both. Handlers return typed results, and the records describe themselves. But nobody has counted what is in the documents, v1 does not say it is deprecated, the documents vanish when the app stops, and nothing fails when the contract changes.

## Terms used in this lesson
<!-- bite: d8eefeb9-fe27-4463-9962-c5a2fe256e02 -->

1. **Drift**: This is when the saved document and the code stop matching, because one changed without the other.
2. **Lint**: This is checking a file against style and correctness rules, without running anything. Spectral is a linter for OpenAPI documents.
3. **Contract test**: This is a test that checks the API's promised shape, not its behaviour.
4. **Exit code**: This is the number a command gives back when it finishes. `0` means success, and anything else means failure, which is how checks stop a build.
5. **Client types**: These are type definitions generated from the document, so the phone team's code knows every field's name and type.

## Step 1: count the operations before anyone pins them
<!-- bite: 571ee313-0cfc-4e95-b39b-737a595be853 -->

A number you cannot derive is a number you cannot defend. Count what each document should hold, from the mounts in `Program.cs`:

| Group | Operations | In v1 | In v2 |
|---|---|---|---|
| `/menu` (legacy, group `v1`) | $8$ | $8$ | — |
| `/v1/menu` (group `v1`) | $8$ | $8$ | — |
| `/v2/menu` (group `v2`) | $8$ | — | $8$ |
| `/orders` (no group) | $6$ | $6$ | $6$ |
| root `GET /`, `GET /health` (no group) | $2$ | $2$ | $2$ |
| **Total** | **$32$** | **$24$** | **$16$** |

**Excluded by name**, so the numbers mean something:

1. `/openapi/{documentName}.json`, the route `MapOpenApi` adds. It is documentation machinery. The built-in generator leaves it out of its own documents, and the pin leaves it out too.
2. The Swagger UI page from step $2$. It is middleware, not an endpoint, so it is in neither.
3. Routes that do not exist yet. Login arrives in the who-can-do-what arc, and each later arc counts its own routes when they land.

**Done when** you can say, before opening either document, that v1 should list $24$ operations and v2 $16$.

## Step 2: serve it, with v1 marked deprecated
<!-- bite: ad95490a-2561-4c57-8a87-a26f8905b8da -->

v1 is deprecated (Versioning 2), so its document should say so, on every v1 operation and in its description. Grow `OpenApiDocs.cs`:

```csharp
public static IServiceCollection AddMamaPutOpenApi(this IServiceCollection services)
{
    services.AddOpenApi("v1", options =>
    {
        options.AddDocumentTransformer((document, context, ct) =>
        {
            document.Info.Title = "Mama Put API";
            document.Info.Description =
                "Deprecated on 1 January 2027. Sunset 1 July 2027. Use v2.";
            return Task.CompletedTask;
        });
        options.AddOperationTransformer((operation, context, ct) =>
        {
            if (context.Description.GroupName == "v1")
            {
                operation.Deprecated = true;
            }
            return Task.CompletedTask;
        });
    });
    services.AddOpenApi("v2", options =>
        options.AddDocumentTransformer((document, context, ct) =>
        {
            document.Info.Title = "Mama Put API";
            return Task.CompletedTask;
        }));
    return services;
}
```

The check is on the **group name**, not the path. `/orders` sits in the v1 document too, but it has no group and is not deprecated, so it stays unmarked.

For a page people can click through, add the UI package only, not Swashbuckle's generator:

```bash
dotnet add package Swashbuckle.AspNetCore.SwaggerUI
```

```csharp
app.MapOpenApi();
if (app.Environment.IsDevelopment())
{
    app.UseSwaggerUI(options =>
    {
        options.SwaggerEndpoint("/openapi/v2.json", "v2");
        options.SwaggerEndpoint("/openapi/v1.json", "v1 (deprecated)");
    });
}
```

**Decided aloud:** the documents are served in every environment, because the phone team and partners need them in production. The clickable page is served in development only: it is a tool for us, and it would be one more thing to secure in production.

**Done when** `/swagger` shows a version picker with v2 first, every `/menu` and `/v1/menu` operation is struck through as deprecated, and `/orders` is not.

## Step 3: save it as files
<!-- bite: a81ca7e7-b29b-4180-bd32-1033a466bd19 -->

A document that exists only while the app runs cannot be reviewed in a pull request or compared with yesterday's. Generate it at **build time** and commit it. Add the build-time package:

```bash
dotnet add package Microsoft.Extensions.ApiDescription.Server
```

Then tell it where to write, in `<project>.csproj`:

```xml
<PropertyGroup>
  <OpenApiDocumentsDirectory>$(MSBuildProjectDirectory)/openapi</OpenApiDocumentsDirectory>
</PropertyGroup>
```

Now `dotnet build` starts your app's setup just far enough to read its endpoints, writes one file per document into `openapi/`, and stops. Expect the `v1` document under your project's name, like `openapi/<project>.json`, and the `v2` document as `openapi/<project>_v2.json`. List the folder and record the names you actually get.

**A trap this step finds for you.** Build-time generation runs `Program.cs`. If startup connects to the database, reads a secret that is not set, or runs migrations, the build fails here. Mama Put's startup does none of these: connections open per request, and migrations run only with `--migrate`. Keep it that way. Startup should *describe* the app, not *do* work.

Commit both files and treat them like code: a change to them shows up in review, line by line.

**Done when** `dotnet build` writes two JSON files into `openapi/`, and running it twice in a row changes nothing (`git status` stays clean).

## Step 4: three checks around the files
<!-- bite: 30b848b2-872d-4086-86dd-75f8e7d9de86 -->

Three checks, each catching a different mistake. Each one fails with a non-zero exit code, so any build script or CI job that runs it stops.

**1. Drift: did the contract change without the files?**

```bash
dotnet build
git diff --exit-code -- openapi/
```

`git diff` shows changes between the committed files and the ones the build just wrote. `--exit-code` makes it return `1` when there is any difference, and `-- openapi/` limits it to that folder. If someone renames a field in `DishV2` and forgets to commit the new document, this fails and shows the exact line.

**2. Lint: is the document well made?** Spectral checks it against OpenAPI's own rules. Add `.spectral.yaml` at the project root:

```yaml
extends: ["spectral:oas"]
```

```bash
npx @stoplight/spectral-cli lint openapi/*.json
```

`npx` runs a Node tool without installing it for good. Spectral flags things like two operations with the same `operationId` (Versioning's name suffix prevents that), a missing description, or a schema that points at nothing.

**3. Contract: does each version still say what it promised?** A test in `MamaPutApi.Tests` reads the committed files and counts them. Copy the files next to the tests by adding this to the **test** project's `.csproj`:

```xml
<ItemGroup>
  <None Include="../openapi/*.json" LinkBase="openapi" CopyToOutputDirectory="PreserveNewest" />
</ItemGroup>
```

```csharp
using System.Text.Json;

public class ContractTests
{
    private static readonly HashSet<string> Methods =
        ["get", "put", "post", "delete", "patch", "options", "head", "trace"];

    private static (int All, int Deprecated) Count(string file)
    {
        using var doc = JsonDocument.Parse(File.ReadAllText(file));
        int all = 0, deprecated = 0;
        foreach (var path in doc.RootElement.GetProperty("paths").EnumerateObject())
        {
            foreach (var op in path.Value.EnumerateObject().Where(p => Methods.Contains(p.Name)))
            {
                all++;
                if (op.Value.TryGetProperty("deprecated", out var d) && d.GetBoolean()) deprecated++;
            }
        }
        return (all, deprecated);
    }

    private static string V2 => Directory.GetFiles("openapi", "*_v2.json").Single();
    private static string V1 => Directory.GetFiles("openapi", "*.json").Single(f => f != V2);

    [Fact]
    public void Documents_add_up_to_the_pin()
    {
        Assert.Equal((24, 16), Count(V1));
        Assert.Equal((16, 0), Count(V2));
    }

    [Fact]
    public void Each_version_speaks_its_own_price()
    {
        Assert.Contains("priceNaira", File.ReadAllText(V1));
        Assert.DoesNotContain("priceNaira", File.ReadAllText(V2));
    }
}
```

The test finds the files by pattern, so it does not care what your project is called. When a later lesson adds a route, `Documents_add_up_to_the_pin` fails until the lesson updates the numbers, which is exactly the habit the pin has taught since lesson $003$: the route table and its arithmetic change in the same change.

**Done when** all three checks pass, and each one fails when you break its thing on purpose (an uncommitted rename, a duplicate `WithName`, `priceNaira` added to `DishV2`).

## Step 5: what the phone team gets for free
<!-- bite: 7f9ff8fc-8d45-4fd9-b23c-f42eaa7cba13 -->

The committed file is enough for another team to generate typed code, without ever reading our C#. For a TypeScript app:

```bash
npx openapi-typescript openapi/<project>_v2.json -o mama-put-v2.ts
```

That writes a TypeScript file in which `DishV2` has `price: { amount: number; currency: string }`, every path is typed, and every refusal is a problem shape. When v2 changes, they regenerate, and their compiler shows every place that needs updating. NSwag and Microsoft's Kiota can generate C# clients the same way. They are named and not chosen, because Mama Put's clients are a phone app and a kitchen screen, not other .NET services.

**Done when** `mama-put-v2.ts` exists and contains `priceNaira` nowhere.

## Worked example 1: two documents, one pin
<!-- bite: 6c5b49f1-f358-496d-9e73-932f5112bc04 -->

**Formula.** When two lists share some items, the number of different items is

$$\text{distinct} = |\text{v1}| + |\text{v2}| - |\text{shared}|$$

**Knowns.** $|\text{v1}| = 24$ and $|\text{v2}| = 16$ from step $1$. The shared operations are those with no group name: $6$ orders and $2$ root, so $|\text{shared}| = 8$. **Unknown:** $\text{distinct} = ?$

$$\begin{aligned}
\text{distinct} &= 24 + 16 - 8 \\
&= 40 - 8 = \mathbf{32}
\end{aligned}$$

$32$ is the pin from Versioning 2, reached a second way. Adding the two documents' counts gives $40$, which counts each shared operation twice. That is why subtracting the $8$ shared ones is not optional.

## Seeing the two documents
<!-- bite: 00bab29c-a2fb-4745-948c-135ccfe1fb25 -->

Two documents, one shared middle, one pin.

![Two documents, one app: v1 lists the 8 legacy /menu and 8 /v1/menu operations, all 16 marked deprecated, plus 8 shared, making 24; v2 lists 8 /v2/menu operations plus the same 8 shared, making 16; the shared 8 are the 6 orders and 2 root operations with no group name, and 24 plus 16 minus 8 is 32 distinct, the pin counted twice over.](../../../images/aspnet5-two-documents.svg)

## Worked example 2: what the contract test expects
<!-- bite: d2ad53cf-cbf3-4690-b750-efbcec423922 -->

`Documents_add_up_to_the_pin` asserts two pairs. Derive them instead of copying them:

| Document | All operations | Deprecated | Why deprecated |
|---|---|---|---|
| v1 | $8 + 8 + 6 + 2 = 24$ | $8 + 8 = 16$ | both v1 mounts carry group `v1` |
| v2 | $8 + 6 + 2 = 16$ | $0$ | no operation in group `v1` |

So the test expects $(24, 16)$ and $(16, 0)$. If someone moved the deprecation check from the group name to the path, say `path.StartsWith("/menu")`, then `/v1/menu` would lose its mark and v1 would read $(24, 8)$. The test catches that slip on its first run.

## The C# in this lesson
<!-- bite: e1c0b195-02bc-487f-b972-7d5a1c5fea4f -->

1. **`options.AddOperationTransformer((operation, context, ct) => ...)`**: A function the generator calls once per operation while building a document. `context.Description` is the endpoint's description, including its `GroupName`.
2. **`options.AddDocumentTransformer(...)`**: The same idea, once per document, for `info` and other top-level parts.
3. **`app.Environment.IsDevelopment()`**: True when `ASPNETCORE_ENVIRONMENT` is `Development`, which `dotnet run` sets by default.
4. **`JsonDocument.Parse(...)` with `using var`**: Reads JSON into a read-only tree. `using var` returns its pooled memory at the end of the method.
5. **`path.Value.EnumerateObject().Where(p => Methods.Contains(p.Name))`**: A path item also holds keys like `parameters` and `summary`, so the method-name filter makes sure only operations are counted.
6. **`HashSet<string> Methods = ["get", ...]`**: A collection expression filling a set. `Contains` on a set is a direct lookup.

## Common pitfalls and traps
<!-- bite: 53cc0a90-fa6d-4f3d-b427-cbc24027eb14 -->

1. **Counting `/openapi/...` or the UI as operations.** They are machinery; the pin and the documents exclude them by name.
2. **Marking deprecation by path instead of group.** It misses mounts (worked example $2$) or marks shared routes.
3. **Startup that does work.** Build-time generation runs `Program.cs`. A database call or required secret at startup breaks the build.
4. **Generated files not committed.** Then the drift check has nothing to compare, and reviewers never see contract changes.
5. **Trusting the number instead of deriving it.** A test that says `24` with no derivation is a rumour. Derive it from the mounts, as step $1$ does.
6. **The clickable page in production by accident.** Keep `UseSwaggerUI` inside the development check, and serve the JSON documents on purpose.

## Check your understanding
<!-- bite: e284631d-4201-4690-b742-dec5c7dbec43 -->

Try each one before you open the answer.

1. <!-- q: open id="e8a5c13f" -->
   Why does the v1 document mark deprecation by group name and not by path?

   <details><summary>Answer</summary>

   Both v1 mounts, `/menu` and `/v1/menu`, carry the group name `v1`, while their paths differ. And `/orders` appears in the v1 document with no group. Checking the group marks exactly the v1 menu operations and nothing shared.

   </details>

2. <!-- q: open id="f9b6d240" -->
   Why are the JSON documents served in production but the Swagger UI page only in development?

   <details><summary>Answer</summary>

   The documents are the contract that other teams and partners need wherever the API runs. The page is a convenience for Mama Put's own developers, and in production it would be one more thing to secure for no gain.

   </details>

3. <!-- q: open id="0ac7e351" -->
   Build-time generation fails after someone adds a database query to startup. Why?

   <details><summary>Answer</summary>

   `dotnet build` runs the app's setup to read its endpoints. With no database available at build time, the query fails, so the build fails. Startup should describe the app, not do work.

   </details>

4. <!-- q: open id="1bd8f462" -->
   What does `git diff --exit-code -- openapi/` catch that the lint and the contract test do not?

   <details><summary>Answer</summary>

   A contract change whose new document was not committed. The lint checks the document is well made, and the test checks fixed promises. Only the diff notices that today's code no longer matches the committed files.

   </details>

5. <!-- q: open id="2ce90573" -->
   Why does the contract test find files with `*_v2.json` instead of a fixed file name?

   <details><summary>Answer</summary>

   The generated names come from the project's name, which this subject never pins. Matching by pattern works whatever your project is called.

   </details>

6. <!-- q: open id="3dfa1684" -->
   What does the phone team gain from `openapi-typescript`?

   <details><summary>Answer</summary>

   A TypeScript file with every path and shape typed from the committed v2 document. When v2 changes they regenerate, and their compiler points at every line that needs updating, without anyone reading Mama Put's C#.

   </details>

## Check your understanding: worked problems
<!-- bite: 4a7d35f1-2929-4bfc-8e54-fcbf4f5f5ed1 -->

1. <!-- q: exact id="4e0b27a5" answer="44" -->
   An app has groups `v1` ($10$ operations), `v2` ($12$), `v3` ($9$), and $13$ operations with no group. Documents `v1`, `v2` and `v3` are registered. How many different operations does the app have?

   <details><summary>Answer</summary>

   $10 + 12 + 9 + 13 = 44$. Each grouped operation is in one document, and the $13$ shared ones appear in all three but are still only $13$ operations.

   </details>

2. <!-- q: exact id="5f1c38b6" answer="23" -->
   For the app in problem 1, how many operations does the `v1` document list?

   <details><summary>Answer</summary>

   Its own group plus everything with no group: $10 + 13 = 23$.

   </details>

3. <!-- q: exact id="6a2d49c7" answer="8" -->
   Mama Put's v1 document lists $24$ operations and $16$ are deprecated. If deprecation were wrongly checked with `path.StartsWith("/menu")`, how many would be marked?

   <details><summary>Answer</summary>

   Only the $8$ legacy `/menu` operations. `/v1/menu` does not start with `/menu`, so its $8$ would lose the mark.

   </details>

4. <!-- q: exact id="7b3e5ad8" answer="56" -->
   Mama Put adds a `/v3/menu` mount (group `v3`, $8$ operations) and a third document. v1 lists $24$ operations and v2 lists $16$. Adding up the listings in all three documents, how many operation entries are there?

   <details><summary>Answer</summary>

   v3 lists its own $8$ plus the $8$ shared ones: $16$. Entries: $24 + 16 + 16 = 56$. The shared $8$ are listed three times, so the distinct operations are $56 - 2 \times 8 = 40$, which is the pin with the new mount.

   </details>

## Practice — independent task
<!-- bite: fd06e29d-5661-41c7-8094-0e11bffffd07 -->

Put the three checks in one place and add a breaking-change detector.

1. Write `scripts/check-contract.sh` that runs the build, the drift check, the lint and the tests in order, and stops at the first failure (`set -e`).
2. Add a check that compares the committed v2 document with the one on your main branch using an OpenAPI diff tool such as `oasdiff`, and fails only on **breaking** changes, so adding a field passes and removing one fails.

**Done when** the script passes on a clean tree, adding an optional field to `DishV2` passes the breaking check, and removing `portionsLeft` from `DishV2` fails it with a message naming the field.

## Your project so far
<!-- bite: 7b3c1979-93f5-4bb5-87a1-b62c29d0f8d4 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── <project>.csproj            ← + ApiDescription.Server, + SwaggerUI, OpenApiDocumentsDirectory
    ├── Program.cs                  ← UseSwaggerUI in development, both documents listed
    ├── .spectral.yaml              ← NEW: extends spectral:oas
    ├── openapi/
    │   ├── <project>.json          ← NEW: v1, generated at build, committed
    │   └── <project>_v2.json       ← NEW: v2, generated at build, committed
    ├── Shared/
    │   └── OpenApiDocs.cs          ← titles, v1 description, deprecated by group name
    └── MamaPutApi.Tests/
        └── ContractTests.cs        ← NEW (test project, not counted): 24/16 and 16/0, price words
```

Files $35 + 3 = 38$, migrations still $5$, pin still $32$, now checked by a test as well as by hand.

## Tradeoffs, limits and extensions
<!-- bite: 3170811c-f943-44ee-a37c-d0d410f31aaf -->

Committing generated files means every contract change shows up in review, and the cost is a build step and a rule that the files must be regenerated and committed with the code. The drift check enforces that rule. The contract test pins exact counts, so every new route edits it. That friction is on purpose: the route table and its arithmetic move together. Named limits: generated file names follow your project's name, so record yours; the breaking-change detector is Practice, not main track; and the clickable page is development-only by decision, which a public developer portal would revisit.

## Before moving on
<!-- bite: a25d6159-3c87-47bd-8005-f056d69812b4 -->

Mama Put's API now has two versions, a public end date for the old one, and a contract that describes itself, is served, is saved beside the code and is checked on every change. Section $3$'s design work is done. But every write is still protected by one shared staff key in a header, and nobody knows *who* placed an order.

**Next:** [[backend/frameworks/aspnet-core/04-who-can-do-what/027-authentication-1|027 — Authentication 1: Passwords, Sessions and Tokens]]. Real accounts, hashed passwords, and the first login route.

## Related
<!-- bite: f7d16e2e-6e7b-4861-94c2-3455d0f185ab -->

- [[backend/frameworks/express/03-designing-the-api-properly/024-api-docs-2|API Docs 2 in Express]] — the same checks around a generated document
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs 2 in Spring Boot]] — springdoc, a saved spec and a contract test
- [[git/index|Git]] — `git diff` and exit codes, which the drift check stands on

## About this lesson
<!-- bite: 70fb4654-2afd-4344-9cfc-74647775af78 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the transformers, the Swagger UI wiring, build-time generation and its file names, the test project's file copy, and every count read from the generated files are what they should do, modelled in `scripts/diagrams/aspnet_batch5.py` (v1 $24$ with $16$ deprecated, v2 $16$ with $0$, shared $8$, $24 + 16 - 8 = 32$; files $35 + 3 = 38$), asserted there before drawing, not observed. LIVE entry $173$ queues the generated file names, whether `MapOpenApi`'s own route stays out of the documents, the deprecated marks, Spectral's first verdict, and the contract test's counts.
- **Level:** Intermediate. Lesson $026$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $2$ of $2$ on API docs — counting the documents against the pin, serving them with v1 deprecated, build-time files, and the drift, lint and contract checks.
- **Sources:** this stub's topic list (the document, Swagger UI for both versions, committed spec files, linting, client types), the Express and Spring Boot API Docs 2 lessons read for this batch, and lessons $003$ and $023$–$025$ here for the pin's exclusion rule, the mounts and the documents. Divergences stated in the open: build-time generation with `Microsoft.Extensions.ApiDescription.Server` where Spring saved the served document from a test, Swashbuckle used for its UI only, and NSwag and Kiota named and not chosen.
