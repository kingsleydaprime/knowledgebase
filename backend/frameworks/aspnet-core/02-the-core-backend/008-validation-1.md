---
id: 674b8199-1f66-4436-a076-9277b0aa2906
---

# Input Validation 1: Describing Good Input

**Describing good input is writing, on the input record itself, the rules a value must satisfy to be trusted by the service.**

## Before you start
<!-- bite: 21d77be1-74af-4e71-ad23-300fa2a0c989 -->

You should have the wired app from [[backend/frameworks/aspnet-core/02-the-core-backend/007-wiring-dependencies|007 — Wiring Dependencies]]: `MenuService` registered scoped over the singleton `IMenuStore`, endpoints receiving the service by parameter, pin at $8$ operations. You should also have routing's coercion already shaping requests: `{dishId:int}` slots and the `available` query flag arrive typed, or not at all.

After this lesson you will be able to:

1. Read the rules on `NewDish` and `DishChanges` and say, for any body, whether it satisfies the description.
2. Explain what happens to JSON fields the record does not declare: stripped at binding, never stored.
3. Sort URL text into the values it coerces to and the shapes it refuses, at the route slot and in the query.
4. Say why one described record gives one trusted type to everything downstream.

## What describing good input is
<!-- bite: 7a423293-712d-46e3-b0b8-1c5aac620a53 -->

**Input validation describes what good input looks like before anything acts on it.** The description lives on the input record — which fields exist, which are required, what lengths and ranges they must keep — written once, where the shape is declared. A body that matches the description is trusted: the service receives a `NewDish` whose name is present and short enough and whose price is positive, because the record definition says so. A body that does not match is refused at the door, in [[backend/frameworks/aspnet-core/02-the-core-backend/009-validation-2|009 — Input Validation 2: Checking Every Request]], where one helper runs these descriptions on every request.

## Think of it like this
<!-- bite: 4a1ab774-1441-41e4-9a15-ccb86a883b4e -->

Think of the order pad by the till, with the house rules printed at the top: a dish name of at least one letter and at most eighty characters, a price above zero naira. A ticket that breaks a printed rule is sent back without reaching the kitchen — not because the cook is suspicious, but because the pad already said what a usable ticket looks like. The cook cooks from tickets that carry the house's guarantee.

**Where the analogy stops working.** The pad's rules are checked by a person who can also be berated into exceptions. The record's rules are checked by code that never negotiates: an absent field is absent, a zero price is refused, every time, in the same words.

## Where we stopped
<!-- bite: 4474a97a-df59-46f6-bf48-2e720ed6f21b -->

Wiring left the door wide open. The create handler takes a `NewDish` and the service happily stores whatever binds: an empty name, a price of $0$, a negative price, a name of ninety characters. The store's next id still advances and the menu still grows. Nothing in the records says any of that is wrong, because nothing in the records says anything at all — they are three bare type declarations from routing. Describing good input writes the rules onto those declarations, so the next lesson's enforcement has something exact to enforce.

## Terms used in this lesson
<!-- bite: 9b32ea81-8f00-4b3e-8490-db58a59a0f17 -->

1. **Description**: The rules written on an input record — required fields, lengths, ranges — stating what a trusted value of that type must satisfy. The description and the shape are one declaration here.
2. **Binding**: Turning request text into typed values: JSON into a record, route text into an `int`, query text into a `bool?`. Binding runs before any rule is checked, and text that cannot bind never reaches a handler.
3. **Unknown field**: A JSON property the record does not declare, such as `id` or `available` on a create body. Binding strips unknown fields silently; they are not stored, echoed or refused.
4. **Coercion**: Binding's text-to-type step for URL values — `"2"` in a route slot becoming the integer $2$, `"true"` in the query becoming the boolean `true`. Coercion either succeeds completely or the request is refused at the door.
5. **Trusted type**: What a described record becomes once its rules pass: downstream code may assume the name is present and the price positive, without re-checking. One description giving one type is the whole economy of the door.
6. **Attribute**: A bracketed declaration on a record property, such as `[Range(1, int.MaxValue)]`, carrying one rule into the description. Attributes are data the checking helper reads; they do not execute by themselves.

## Choosing where the description lives, out loud
<!-- bite: 5a1af65d-67fb-4666-b2a3-7e68183b88d9 -->

Three homes were argued for the rules. A separate fluent-validation package would state them in a second DSL in a second file — expressive, and a dependency this app does not need at two records. Hand-written `if` checks scattered through handlers would work, and rot: every new handler re-decides the rules, and the description ends up nowhere readable. The subject's choice is **attributes on the records**, read by one helper in the next lesson. The reasons are local: the rules sit beside the fields they govern, in the file a reader already opened; the attribute vocabulary (`Required`, `StringLength`, `Range`) is the framework's built-in description language, used by controllers and Minimal APIs alike; and the helper stays honest in both hosting styles, because it runs the description explicitly instead of trusting either pipeline to run it for us. Spring's sibling annotates Java records the same way; Express's sibling writes a schema object beside the type it infers. Here the record is the schema, like Spring's, and that sameness is deliberate across the subjects.

## Step 1: describe NewDish
<!-- bite: 607c1747-a1b0-4ed7-9b5a-63c9a5afd736 -->

`Dish.cs` gains attributes on the create record — presence, length and a positive price, three rules in all:

```csharp
using System.ComponentModel.DataAnnotations;

namespace MamaPutApi.Features.Menu;

public record Dish(int Id, string Name, int PriceNaira, bool Available);

public record NewDish(
    [property: Required(ErrorMessage = "name is required")]
    [property: StringLength(80, MinimumLength = 1, ErrorMessage = "name must be 1 to 80 characters")]
    string Name,
    [property: Range(1, int.MaxValue, ErrorMessage = "priceNaira must be greater than 0")]
    int PriceNaira);
```

Read the three rules as sentences the record now tells the truth about. `name` must be present (a missing or empty name fails the first rule, and a whitespace-only name is caught by the helper's trim in the next lesson — the description states the length; the helper's reading of it is pinned there). The trimmed name runs $1$ to $80$ characters. The price is at least $1$ naira: `Range` starts at $1$, so $0$ and negative prices both fail the same rule. `int.MaxValue` is the framework's name for the largest `int`; the upper bound is "any price the type can hold", stated so the rule says one thing — positive.

**Done when** `NewDish` carries its three rules and a reader can predict the verdict for `{"name":"","priceNaira":0}` — refused, twice over — without running anything.

## Step 2: describe DishChanges — optional is not unvalidated
<!-- bite: 9ef92928-0d7c-48a4-8ef6-eb999bd763a8 -->

The change record's fields are all optional, because a PATCH may send any subset. Optional describes presence, not permission: a field that *is* sent must still obey its rule:

```csharp
public record DishChanges(
    [property: StringLength(80, MinimumLength = 1, ErrorMessage = "name must be 1 to 80 characters")]
    string? Name,
    [property: Range(1, int.MaxValue, ErrorMessage = "priceNaira must be greater than 0")]
    int? PriceNaira,
    bool? Available);
```

Two rules live here: a present name is $1$ to $80$ characters (the length rule tolerates an absent — `null` — name, because absent is the PATCH meaning of "leave it"), and a present price is positive. `Available` carries no rule: both `true` and `false` are good values, and absent means unchanged, which the merge in `MenuService` already honours. Total described rules so far: $3$ on `NewDish` plus $2$ on `DishChanges` equals $5$.

**Done when** `{"priceNaira":0}` reads as refused (one broken rule), `{"available":false}` reads as good (zero broken rules), and the count $5$ has been said out loud.

## Step 3: unknown fields are stripped, not stored
<!-- bite: 665d44ca-a0fc-4fed-bc55-4cac0c9f410c -->

Binding a body to `NewDish` reads the two declared fields and ignores the rest of the JSON object. Send:

```bash
curl -s -X POST http://localhost:<printed-port>/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"id":999,"available":false,"name":"Ofada rice","priceNaira":2000,"extra":"x"}'
```

What reaches the service is `NewDish("Ofada rice", 2000)` — two fields bound, three sent fields stripped. The store still assigns the next id ($4$ on a fresh seed, never the sent $999$) and still sets `available` to `true`, because the create path owns those values and the body never carried them into the record. Stripping is silent by design: the client sent extra words, the record has no place to put them, and the answer is the created dish with id $4$ — the same answer as the clean body from routing. (Whether the JSON reader in your run ignores or refuses unknown properties under the template's default options is a first-run check on LIVE 170; the subject's shape assumes the ignoring reader, and the lesson's counts are over that shape.)

**Done when** the stripped body creates the same dish as the clean body, and no sentence in the service mentions `999`.

## Step 4: coercing URL text
<!-- bite: 28398da7-9267-4858-9717-fe9850a40402 -->

Body fields are not the only text at the door. Route slots and query values arrive as text and must coerce to their declared types — routing's `{dishId:int}` and the list handler's `bool? available` parameter. Four cases settle the pattern:

1. `/menu/2` — the slot text `2` coerces to the integer $2$; dish $2$ answers.
2. `/menu/abc` — `abc` is not int-shaped; no template matches, the framework answers $404$ and no handler runs (routing's no-route case, unchanged).
3. `/menu?available=true` — query text `true` coerces to the boolean `true`; the two available seed dishes answer.
4. `/menu?available=maybe` — `maybe` is not bool-shaped; binding refuses the request at the door before the handler, answered $400$ in the next lesson's door counting.

Two coercions accepted, two refused. The lesson inside the count: coercion failures are not validation failures. `maybe` never becomes a value the helper could rule on — there is no boolean to check — which is why the next lesson counts three different door moments instead of one.

**Done when** each of the four cases predicts its outcome — typed value, no-route $404$, typed value, door refusal — before any curl is sent.

## Seeing the described records
<!-- bite: ada3a4ee-66af-4585-a57a-bb6a4fc41075 -->

The create journey with its description attached: binding strips the smuggled fields, the three rules stand on the record, and the store's own values win.

![Describing good input on the records: a POST body carrying id 999, available false and an extra field binds to NewDish with only name and priceNaira kept, the record's description requires a name of 1 to 80 characters and a price above 0, and the store assigns id 4 with available true, so the sent values are stripped at binding](../../../images/aspnet2-validation-rules.svg)

## Worked example 1: the pin after describing
<!-- bite: 377ba1f4-ea05-4043-8c0a-6ff161c8137a -->

Attributes live on existing records and declare no routes. Count operations the routing way over the unchanged declarations:

$$\begin{aligned}
\text{operations} &= 2 + 6 &&\text{root maps plus menu Map calls}
\\ \text{added by attributes} &= 0 &&\text{rules describe values, they answer nothing}
\\ \text{pin} &= \mathbf{8} &&\text{still } 5 \text{ reads and } 3 \text{ writes}
\end{aligned}$$

The description changed what may enter, not what exists. A reader who counts five attribute lines into the pin has mistaken the order pad's printed rules for extra tickets.

## Worked example 2: verdicts, rule by rule
<!-- bite: de488492-c38a-4f49-a5ab-0c7b1936b816 -->

Predict each body against the $5$ described rules, rule by rule:

1. `{"name":"Ofada rice","priceNaira":2000}` — name present ✓, length $10$ within $1$–$80$ ✓, price $2000 > 0$ ✓. Problems: $0$. Trusted.
2. `{"name":"","priceNaira":0}` — name present ✗, price positive ✗. Problems: $2$ — the worked bad dish fixed for the next lesson.
3. `{"priceNaira":1800}` — name absent ✗, price ✓. Problems: $1$.
4. PATCH `{"priceNaira":1400}` — present price positive ✓, absent fields skipped. Problems: $0$, and routing's merge applies the one sent field.
5. PATCH `{"name":"x"}` repeated to $81$ characters — length rule ✗. Problems: $1$, by length arithmetic $81 > 80$.

Enforcement of these verdicts — the helper, the $400$, the list naming every problem — is the next lesson's work. The description's job ends here: a correct prediction table, written before the code that runs it.

## Seeing the coercion cases
<!-- bite: c4ded54c-c450-4293-8e28-b124b3421a57 -->

The four URL-text cases side by side: two become typed values and reach handlers, two are refused at the door in two different ways.

![Coercing URL text at the door in four cases: /menu/2 coerces the slot text to the integer 2 and answers dish 2, ?available=true coerces to boolean true listing 2 dishes, /menu/abc fits no integer slot so no route matches and the framework answers 404, and ?available=maybe cannot become a boolean so the door refuses it with 400](../../../images/aspnet2-coercion-cases.svg)

## Worked example 3: one schema, one type
<!-- bite: bd95485f-6a6a-4222-a332-dca44cfd2a83 -->

Trace the clean create's `NewDish` from door to store and count the types it wears: the JSON arrives as text, binds to one record type, carries its description on that same type, and the service signature asks for `NewDish` — one type at every station. There is no second schema type to keep in step, no infer step, no mapping between "the validation shape" and "the service shape". When Mama adds a fifth rule, it is written once, on the record, and every reader of the type inherits it. The count that proves the economy: $2$ input records, $5$ rules, $1$ type per record — against a design where each record needed a twin schema, $4$ types for the same $5$ rules.

## The C# in this lesson
<!-- bite: ca61f255-02e5-4e7c-a7fc-87660504ed06 -->

1. **Attributes on positional record parameters**: `[property: Required(...)]` before a constructor parameter pins the attribute to the generated property. The bracketed words are declarations read later by a validator, not code that runs when the record is built.
2. **`StringLength(80, MinimumLength = 1)`**: One attribute stating both bounds of the name rule. Minimum $1$ forbids the empty string; the maximum is the house's eighty characters. Absent (`null`) values on the change record pass this attribute, by the validator's convention for optional fields.
3. **`Range(1, int.MaxValue)`**: The positive-price rule as one attribute. `0` and negatives fail it alike, which is why the bad dish collects exactly one price problem, not one per sin.
4. **Nullable fields on `DishChanges`**: `string?` and `int?` carry "not sent" as an honest absence the merge already understands. Optional in the type, ruled when present — the two ideas are independent, and both are written.
5. **Stripping by construction**: A record with two properties simply has nowhere to put a third JSON field. The ignoring is done by the shape of the type, not by a filter anyone must remember to write.

## Common pitfalls and traps
<!-- bite: 94fbfca3-1bfb-4412-9fa6-e2d547dec472 -->

1. **Expecting the attributes to enforce themselves.** Bracketed words on a record execute nothing. Until the next lesson's helper runs them, `{"name":"","priceNaira":0}` still creates a dish — try it, count the menu at $4$, and remember which lesson owns the enforcement.
2. **Treating unknown-field stripping as validation.** The sent `"id":999` binds to nothing, so no rule ever sees it and no problem is reported. Stripping answers "wrong shapes are ignored"; validation answers "right shapes, wrong values". Confusing them sends clients hunting for a $400$ that correctly never comes.
3. **Forgetting that coercion failure is not a validation failure.** `available=maybe` and `priceNaira:"free"` never become typed values, so the description has nothing to rule on. A helper that only checks bound records will never see these requests; the door has three moments, counted next lesson.
4. **Marking change fields `Required`.** A `[Required]` on `DishChanges.Name` would refuse every PATCH that omits the name — which is most of them. Optional presence with ruled-when-present values is the shape; the length and range attributes already tolerate `null`.
5. **Duplicating the description in a second type.** A hand-kept twin schema drifts from the record it mirrors: one says $80$, the other says $100$, and the door enforces the wrong one confidently. One record, one description, $5$ rules.
6. **Trusting length rules to trim.** `StringLength` counts characters as sent; a name of three spaces has length $3$. The helper in the next lesson trims before ruling, and the description is written knowing that reading — state your own reading where your helper lands, or whitespace walks through the door spelled as a name.

## Check your understanding
<!-- bite: 5cb3e180-2bda-48f3-a4a6-a88b2c2903ae -->

Try each one before you open the answer.

1. <!-- q: mcq id="11a468f1" -->
   A POST body sends `"id":999` and `"available":false` with a good name and price. What does the store create?

   - [x] A dish with the next id, available true — both sent fields stripped at binding
   - [ ] A dish with id $999$, never available
   - [ ] Nothing: the request is refused for unknown fields

   <details><summary>Answer</summary>

   The first. `NewDish` has two properties, so the extra JSON fields bind to nothing; the store assigns id and availability itself — worked example 3's stripped journey.

   </details>

2. <!-- q: exact id="2351e4a0" answer="5" -->
   `NewDish` carries $3$ rules and `DishChanges` carries $2$. How many described rules in all?

   <details><summary>Answer</summary>

   $3 + 2 = 5$ rules over $2$ records — the count stated in step 2.

   </details>

3. <!-- q: gap id="9ceab20e" answers="[Range(1, int.MaxValue)]" -->
   The positive-price rule on `NewDish.PriceNaira` is the attribute `___`.

   <details><summary>Answer</summary>

   `[Range(1, int.MaxValue)]` — starting at $1$ refuses $0$ and negatives with the one rule.

   </details>

4. <!-- q: mcq id="7bec35d7" -->
   `GET /menu?available=maybe` reaches no handler. Which moment refused it?

   - [ ] Validation, by the rules on a record
   - [x] Coercion at binding: `maybe` cannot become a boolean, so no typed value exists to rule on
   - [ ] The service, applying the available filter

   <details><summary>Answer</summary>

   Coercion. Binding failures happen before any description runs — one of the door's three moments, separated in the next lesson.

   </details>

5. <!-- q: open id="8bedd6cf" -->
   Why does `DishChanges` carry length and range rules if every field is optional?

   <details><summary>Answer</summary>

   Optional governs presence, not permission. A sent name of $81$ characters or a sent price of $0$ must still be refused, while an absent field passes both attributes and means "unchanged" to the merge. The $2$ rules on the change record state exactly that.

   </details>

6. <!-- q: exact id="dc1fcd2b" answer="2" -->
   Bodies: `{"name":"Ofada rice","priceNaira":2000}`, `{"name":"","priceNaira":0}`, `{"priceNaira":1800}`. How many of the three satisfy the `NewDish` description?

   <details><summary>Answer</summary>

   $1$: only the first. The second breaks $2$ rules, the third breaks $1$ (absent name) — worked example 2's verdicts.

   </details>

## Check your understanding: worked problems
<!-- bite: f1015754-c212-4baa-88b6-ba2e73772985 -->

1. <!-- q: exact id="059836df" answer="1" -->
   A PATCH sends `{"name":"` followed by $81$ copies of `x`, `"priceNaira":900}`. How many problems does the description predict?

   <details><summary>Answer</summary>

   $1$: the name length rule fails ($81 > 80$); the price $900 > 0$ passes, and absent `available` is not a problem.

   </details>

2. <!-- q: exact id="cafa5d7b" answer="2" -->
   Four URL cases: `/menu/7`, `/menu/seven`, `?available=false`, `?available=perhaps`. How many coerce successfully?

   <details><summary>Answer</summary>

   $2$: the slot $7$ and the query `false` coerce; `seven` fits no int slot and `perhaps` is not bool-shaped — step 4's pattern with fresh words.

   </details>

3. <!-- q: exact id="c17673ef" answer="2" -->
   A create body binds to `NewDish` after stripping. How many of its sent JSON fields survive into the record if the body sent `id`, `available` and `extra` beside `name` and `priceNaira`?

   <details><summary>Answer</summary>

   $2$ survive — `name` and `priceNaira`, the record's two properties. The $3$ strangers bind to nothing and the store assigns id $4$ on a fresh seed.

   </details>

4. <!-- q: open id="dd5ff806" -->
   Name the moment each refusal belongs to: `priceNaira` sent as `"free"`; `priceNaira` sent as $0$; `available=maybe` in the query.

   <details><summary>Answer</summary>

   `"free"` and `available=maybe` are coercion/binding failures — no typed value ever exists, refused before the description runs. Price $0$ binds cleanly to an `int` and is refused by the description's range rule. Three requests, two different door moments — the distinction the next lesson's helper and counts are built on.

   </details>

## Practice — independent task
<!-- bite: da0f40df-3bef-4090-a2f9-7f5d67bd809f -->

1. Write the description for a restock record before any code uses it: `RestockDish` with a dish id slot and `portions` of $1$ to $50$ — state the rules as attributes on the record, count them, and predict the verdict for portions $0$ and $51$.
2. Send the stripped create body from step 3 and the unruled bad dish `{"name":"","priceNaira":0}`; record both answers. The first creates dish $4$; the second, still unenforced, also creates a dish — count the menu at $5$ and then restart the app to reset the seed.

**Done when** the five rules are stated on the two records, the stripped body's dish carries id $4$ and `available` true on a fresh seed, the four coercion cases predict correctly, and the pin re-derives to $8$.

## Your project so far
<!-- bite: 503a1629-20b9-4ff9-a0b5-c514943b5524 -->

```text
mama-put-api/
├── <project>.csproj          ← the template's one project file from lesson 001
├── Program.cs                ← 2 registrations before Build(), the 3 middleware lines,
│                                 2 root declarations, MapMenuEndpoints(app), Run()
├── appsettings.json          ← template configuration, still untouched
├── Features/
│   └── Menu/
│       ├── Dish.cs           ← Dish; NewDish (3 rules) and DishChanges (2 rules) described
│       ├── MenuStore.cs      ← IMenuStore plus MenuStore: list, next id 4, the lock
│       ├── MenuService.cs    ← the rules over IMenuStore, still trusting every input
│       └── MenuEndpoints.cs  ← MapGroup /menu: handler parameters carry the service
├── Shared/
│   └── ErrorBodies.cs        ← DishNotFound(): the one temporary error body, shared
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore plus the specials test, no server
```

The file inventory stands where wiring left it and the pin stands at $8$: what grew is five rules written on two records, waiting for an enforcer.

## Tradeoffs, limits and extensions
<!-- bite: b3568113-1672-4291-965c-c1f2a282f3b6 -->

Attributes on records were chosen over a fluent-validation package and over handler-local checks, because the description then lives where readers look — on the shape — at the cost of a helper that must explicitly run the attributes before trusting them. Coercion is framework-owned and unbargainable: the door's three-moment structure (bind, then describe-check, then business) is pinned next, with the framework's moments named rather than wished away.

## Before moving on
<!-- bite: 2a2fba90-8fe4-4baf-9d43-23bfff6c020d -->

Good input is now written down exactly: $5$ rules on $2$ records, unknown fields stripped by the type's shape, URL text coerced or refused in $4$ counted cases — and every downstream signature trusts the described records. But a description nobody runs refuses nothing: the empty-name, zero-price dish still stores, because no code calls the rules. One helper, run at every door, with a $400$ that lists every problem at once, is next.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/009-validation-2|009 — Input Validation 2: Checking Every Request]]. One validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422).

## Related
<!-- bite: e6fa9cdb-7b1b-48e9-8ec1-e9c937a17ea0 -->

- [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1 in Spring Boot]] — the same described-record choice in Java annotations
- [[backend/frameworks/express/02-the-core-backend/007-validation-1|Input Validation 1 in Express]] — the schema-object version, one schema giving one type
- [[backend/frameworks/aspnet-core/02-the-core-backend/003-routing|003 — Routing]] — the slots and query flag whose coercion is counted here

## About this lesson
<!-- bite: 727a2c70-3e6a-4a15-9572-142c36ec62be -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine, so the attribute spellings, the unknown-field stripping under the template's default JSON options, and the `available=maybe` binding refusal are what they should do, modelled in `scripts/diagrams/aspnet_batch2.py` (rules $3 + 2 = 5$; coercion cases $2$ accepted, $2$ refused; stripped body binds $2$ fields and creates id $4$ available true; pin $8$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the JSON reader's unknown-field behaviour and the query-binding refusal among its first checks.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: describing good input on the records, stripping, and coercion.
- **Sources:** this stub's topic list (describing good input, stripping unknown fields, coercing URL text, and one schema giving one type), the index line for 008, and the Spring Boot and Express validation lessons read for this batch — with the ASP.NET divergence pinned in the open: attributes describing the records themselves, enforced by an explicit helper rather than trusted to either hosting pipeline.
