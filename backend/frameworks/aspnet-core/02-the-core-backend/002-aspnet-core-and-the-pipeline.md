---
id: fdf347d1-ccc2-41a4-a496-c28bbc759870
---

# ASP.NET Core and the Pipeline

**A first ASP.NET Core app is a short program that builds an app object, declares which requests it answers, and then starts the server.**

## Before you start
<!-- bite: 56052ca5-aad4-4636-9d4e-8c0571041d8d -->

You should have the ready project from [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|001 — Installing and Setting Up ASP.NET Core]]: the SDK answering `dotnet --version`, the template starting with `dotnet run`, and your recorded folder contents.

After this lesson you will be able to:

1. Read a Minimal API program as two phases separated by `Build()`, and say which phase each line belongs to.
2. Replace the template program with one endpoint of your own, `GET /`, and answer it with curl.
3. Predict what an unclaimed path gets, and say why no handler runs for it.
4. Say, in one sentence, what a pipeline is — the middleware lessons will fill it in.

## What a first ASP.NET Core app is
<!-- bite: 24df01ae-cd73-4f0b-99aa-14bf7b219f3c -->

[[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|Lesson 001]] left a template program running and proved the folder works. But what is that program actually made of, and why does every ASP.NET Core program, however large it grows, keep the same shape? There is no separate server file to wire up and no framework class to subclass: the template's `Program.cs` is already the whole shape — build, declare, run — and this lesson replaces its sample contents with Mama Put's first answer, "Mama Put is open!", so every later lesson grows the same program instead of replacing it.

That shape has a name you will meet in the subject's [[backend/frameworks/aspnet-core/index|index]]: register before `Build()`, compose after. Registration — telling the program what services exist — happens before `Build()`; composition — declaring endpoints and middleware order — happens after it. This lesson's program needs no service yet, so its first phase is honestly empty, and saying so out loud is part of learning the boundary.

## Think of it like this
<!-- bite: b6cf5b18-0a00-4e8f-8b99-d85dee4aaa4b -->

Think of opening a restaurant for the day. First you set up what exists: stock the fridge, wake the ovens, put the staff on the rota. Only then do you open the hatch and start taking orders, in the order the tickets will reach cooks. You cannot stock the fridge "after opening" and expect the lunch service to have noticed.

**Where the analogy stops working.** A kitchen forgives a late delivery; the program does not. The boundary is enforced by the builder object itself: once `Build()` has made the app, the registration list is closed, and a registration line written after it has nowhere to go. The next step is seeing exactly where that line falls.

## Where we stopped
<!-- bite: 8dd24694-fc10-4902-902c-45890a4bab11 -->

[[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|Lesson 001]] stopped with the template's own program running once and then stopped, its sample answer recorded in your notes and nothing of ours written. This lesson replaces that program with four lines of Mama Put's own and runs it the same way, so the only moving part between "template answers" and "we answer" is the program text.

## Terms used in this lesson
<!-- bite: 69b9dc22-b22f-4722-a642-24c76f985ae7 -->

1. **Builder**: The object `WebApplication.CreateBuilder(args)` makes first. You register what exists on the builder; you compose nothing on it.
2. **Build**: The call `builder.Build()` that closes registration and makes the app object. It is the boundary between the two phases, and this lesson's programs mark it on its own line.
3. **App object**: The `app` that `Build()` returns. Endpoint and middleware declarations are calls on it, written after `Build()`.
4. **Endpoint**: One declared answer to one kind of request. `app.MapGet("/", ...)` declares the endpoint for `GET /`.
5. **Handler**: The small piece of code an endpoint runs when its request arrives. Here it is the lambda `() => "Mama Put is open!"`, which takes nothing and answers that text.
6. **Pipeline**: The path a request walks through the app — middleware stations in composition order, then the endpoint that claimed it, then back out. This lesson names it; [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|005 — Middleware]] builds it.
7. **Run**: The call `app.Run()` that starts the server listening. Nothing answers a request before it, and `Run` is the last line of every program in this batch.

## Step 1: look at the template program before replacing it
<!-- bite: 8e59a16e-763a-49a5-bae6-ff4a7ff89e2d -->

Open `Program.cs` from [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|lesson 001]]. Before changing anything, find the four beats every ASP.NET Core program is built from — a builder line, a `Build()` line, endpoint declarations, and a final `Run()` line — and note any `using` lines above them. Predict, then look: which beat does the template's sample endpoint belong to? It belongs after `Build()`, with the declarations, because declaring an answer is composition. Keep the template's `using` lines exactly as generated; this lesson's replacement sits below them, and whether the template's implicit usings already cover the names we use is a first-compile check on LIVE 167, not something to guess-fix here.

**Done when** you can point at the builder line, the `Build()` boundary, the sample declaration and the `Run()` line in your own file, whatever sample your template generated.

## Step 2: replace the program with Mama Put's first endpoint
<!-- bite: 92842fb8-791f-4dae-be49-427c2a9aa6aa -->

Replace the template's declaration lines (keeping any generated `using` lines above) with the whole of Mama Put so far:

```csharp
var builder = WebApplication.CreateBuilder(args);

var app = builder.Build();

app.MapGet("/", () => "Mama Put is open!");

app.Run();
```

Read it as the two phases with the boundary on its own line. Before `Build()`: one line, creating the builder — and, honestly, no registrations, because a text answer at `/` needs no service. After it: one declaration, `MapGet`, and then `Run()`. That is the entire application. Notice what is absent as deliberately as what is present: no port number appears anywhere in our code (the server chooses and prints its address at start-up), and no JSON is written by hand, because a handler that returns text answers text.

**Done when** the file reads builder, blank line, `Build()`, blank line, `MapGet`, blank line, `Run()` — in that order, with the boundary between registration and composition impossible to miss.

## Step 3: run it and ask it the one question it knows
<!-- bite: e648acf2-ee9b-4394-ae50-6b603b73eea2 -->

```bash
dotnet run
# should start the app and print the URL it is listening on
```

In a second terminal, substituting your printed port into the placeholder:

```bash
curl -i http://localhost:<printed-port>/
# should answer 200 with the body: Mama Put is open!
```

Predict before you run: the request walks the pipeline, the one endpoint that claimed `/` runs its lambda, and the text comes back. If the compile refuses a name, the likeliest cause at this stage is a missing or altered template `using` line — restore the generated ones first, exactly as step 1 kept them, before suspecting the four lines above.

**Done when** curl shows status 200 and the body `Mama Put is open!`, from a program of four statements.

## Step 4: ask it a question it does not know
<!-- bite: f892c483-3981-458c-aa86-3ff1f4a42c88 -->

```bash
curl -i http://localhost:<printed-port>/suya
# should answer 404: no endpoint claimed /suya, so no handler ran
```

Stop the app with Ctrl+C afterwards. This second answer is as instructive as the first: 404 here means "no route matched", produced by the pipeline itself, with no handler, no dish lookup and no code of ours involved. Hold on to the distinction, because routing will add a second kind of 404 in the next lesson — a route that matched, a dish that does not exist, and our handler answering 404 itself. Two different journeys, one status code, and a client that only sees the status.

**Done when** `/` answers 200 with our text and `/suya` answers 404 with no handler of ours running, and you can say which journey each took.

## Seeing the two phases
<!-- bite: c05cb1f6-173e-4a45-b172-a1cde6d5b968 -->

The program as a picture, with the boundary where the code puts it: registering belongs before `Build()`, composing after it, listening only at `Run()`.

![The two phases of a Minimal API program: CreateBuilder opens phase 1 registering what exists, builder.Build closes it and makes the app object, endpoints and middleware are composed after Build, and app.Run starts the server listening](../../../images/aspnet1-pipeline.svg)

## Seeing one request's trip
<!-- bite: faf52514-380f-4dd5-a8ce-f08775587ebd -->

Step 3 and step 4 side by side: a claimed path meets its handler; an unclaimed path meets no handler at all.

![One request through the first app: GET / is claimed by the MapGet endpoint and answered Mama Put is open with status 200, while GET /suya is claimed by no endpoint, runs no handler, and answers 404](../../../images/aspnet1-first-request.svg)

## Worked example 1: classifying each line by phase
<!-- bite: 7100f248-3e06-499d-8d90-cecefacc4b19 -->

Take the step 2 program and tag every non-blank line. One line, one tag, the boundary copied unchanged between its neighbours:

| Line | Phase |
|---|---|
| `var builder = WebApplication.CreateBuilder(args);` | before the boundary: create the builder |
| `var app = builder.Build();` | the boundary |
| `app.MapGet("/", () => "Mama Put is open!");` | after the boundary: compose an endpoint |
| `app.Run();` | after the boundary: start listening |

Count the composition lines after the boundary: $2$ — one `MapGet` and one `Run()`. Count the registration lines before it: $0$ registrations, on $1$ builder-creating line. The counts are the lesson in miniature: a program that needs no service still shows you where services will go, and the empty first phase is a fact to state, not a gap to hide.

## Worked example 2: tracing GET /
<!-- bite: 2c218dd4-46dd-4025-83de-6945fe1c048f -->

Trace the step 3 request one station at a time, predicting each stop before the next:

1. The request arrives at the listening server, method `GET`, path `/`.
2. The pipeline looks for an endpoint that claimed `GET /`. One did: the `MapGet("/"...)` declaration.
3. That endpoint's handler runs: the lambda takes nothing and produces the text `Mama Put is open!`.
4. The answer goes back out with status **200**, because the handler produced an answer and nothing refused it.

Four stops, one handler run, one answer. **200** here is not decoration: it is the pipeline reporting "a handler ran and answered", which is why the unmatched trace next door reports differently.

## Worked example 3: tracing GET /suya, and counting what exists
<!-- bite: 664497dd-14f4-4ba6-a51b-acd5f6bf46ff -->

Same walk, unclaimed path:

1. The request arrives, method `GET`, path `/suya`.
2. The pipeline looks for an endpoint that claimed `GET /suya`. None did — the only declaration claims `/` exactly.
3. No handler runs. There is no dish lookup to fail; there is no code of ours on this journey at all.
4. The pipeline itself answers **404 Not Found**.

Now count this batch's operations so far, the habit routing will formalise: declarations after `Build()` that claim a method and path: $1$. That one operation — `GET /` — is this lesson's pin. It is small enough to check by eye, which is exactly why the counting habit starts here and not at thirty routes.

## The C# in this lesson
<!-- bite: c68cd265-245e-4168-92c2-a1b6859b7e72 -->

1. **`var builder = ...`**: `var` lets the compiler infer the type from the right-hand side. You will read `var` constantly in this subject; the type is whatever the right-hand side makes.
2. **Top-level statements**: The template program is statements at file scope, executed in order, instead of a `Main` method inside a class. The order you read is the order the different phases happen — which is why the boundary earns its own line.
3. **`() => "Mama Put is open!"`**: A **lambda**, an anonymous handler: empty brackets, an arrow, and the value it answers. Endpoints in routing will grow parameters inside those brackets.
4. **`args`**: The program's command-line arguments, handed to the builder. This batch passes none explicitly; `dotnet run` supplies its own.

## Common pitfalls and traps
<!-- bite: 17eff532-7521-4360-9e47-d41f7004834f -->

1. **Registering after `Build()`.** Writing a `builder.Services...` line below the boundary is the commonest beginner error the subject's reference notes name: the builder is closed, and the line has no object to act on. Phase first, line second.
2. **Expecting `Build()` to start listening.** `Build()` makes the app object; only `Run()` listens. A program that ends after its `MapGet` lines answers nothing, silently.
3. **Deleting the template's `using` lines as clutter.** They are load-bearing until a first compile proves otherwise. Keep exactly what the template generated, then change the declaration lines.
4. **Curling a remembered port.** No port exists in our code; the server prints its address. Curl the printed URL of this run, every run.
5. **Reading the 404 body for meaning.** The no-route 404 is the pipeline's own answer; its body is not one of ours to interpret. The status is the signal at this stage.
6. **Adding a second server or a `Main` class of your own.** The template shape already is the program. Replacing its sample declaration, not re-architecting it, is this lesson's scope — the structuring lesson later earns its keep by moving code between files, not by changing this skeleton.

## Check your understanding
<!-- bite: 193f73d6-90f6-4850-80eb-3925051b0fb7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1f50da6a" -->
   A registration line is written after `builder.Build()`. What goes wrong?

   - [x] The builder is closed: registrations belong before `Build()`, and the line acts on nothing it should
   - [ ] Nothing: phases are a style preference only
   - [ ] The server listens on the wrong port

   <details><summary>Answer</summary>

   The boundary is enforced by the builder object. Before `Build()` you register what exists; after it you compose what happens. Mixing them is the error this lesson's two-phase shape exists to prevent.

   </details>

2. <!-- q: exact id="061e77c5" answer="1" -->
   In step 2's four-line program, how many endpoints are declared after the boundary?

   <details><summary>Answer</summary>

   $1$: the single `MapGet("/", ...)`. The `Run()` line declares no endpoint; it starts the server.

   </details>

3. <!-- q: gap id="dbf1ebab" answers="Build()" -->
   The line separating registration from composition is `builder.___`.

   <details><summary>Answer</summary>

   `Build()`. Everything above it registers; everything below it composes.

   </details>

4. <!-- q: mcq id="1786e7da" -->
   `GET /suya` answers 404 in step 4. Which journey produced it?

   - [x] No endpoint claimed the path, no handler ran, and the pipeline itself answered
   - [ ] The root handler ran, refused the word "suya", and answered 404
   - [ ] A dish lookup failed inside the root lambda

   <details><summary>Answer</summary>

   The unclaimed journey. Routing adds the second kind — matched route, missing dish, handler answers 404 — in the next lesson.

   </details>

5. <!-- q: open id="0a17c94d" -->
   A classmate ends the program after the `MapGet` line, saying "the endpoint is declared, so it should answer". What is missing, and what would curl observe?

   <details><summary>Answer</summary>

   `app.Run()` is missing: `Build()` made the app object and `MapGet` composed an endpoint on it, but nothing ever starts listening. Curl observes a refused connection, not an HTTP answer at all — no status line exists to read.

   </details>

6. <!-- q: exact id="b5665af6" answer="200" -->
   `GET /` runs its handler and answers successfully. Which status does the worked trace report?

   <details><summary>Answer</summary>

   $200$: a handler ran and produced an answer that nothing refused.

   </details>

## Check your understanding: worked problems
<!-- bite: ead0fef3-db81-4377-94de-dae7976ce402 -->

Work each one before opening its answer. Every problem states its own program or trace.

1. <!-- q: exact id="2e1be9eb" answer="2" -->
   A program has, after its `Build()` line, two `MapGet` calls and a `Run()` call, in that order. How many endpoints do those lines declare, counting only the declarations?

   <details><summary>Answer</summary>

   $2$: one endpoint per `MapGet` call. `Run()` declares none — it starts the server that the two declared endpoints will serve.

   </details>

2. <!-- q: exact id="76a22706" answer="0" -->
   A four-line program creates a builder, builds, declares one endpoint and runs. How many service registrations sit before `Build()`?

   <details><summary>Answer</summary>

   $0$. The one pre-boundary line creates the builder; no registration line exists yet, because the root endpoint needs no service. Stating the empty phase is part of the model.

   </details>

3. <!-- q: exact id="0ace290b" answer="404" -->
   The app declares only `GET /`. A client sends `GET /hours` before any practice route is added. What status should it observe, and which journey produced it?

   <details><summary>Answer</summary>

   $404$, from the unclaimed journey: no endpoint claimed `/hours`, no handler ran, and the pipeline itself answered — the same journey as `/suya`.

   </details>

4. <!-- q: open id="ca5562e3" -->
   Order these four lines into the only program shape this lesson allows: `app.Run();`, `app.MapGet("/", ...);`, `var app = builder.Build();`, `var builder = WebApplication.CreateBuilder(args);`. Name the phase of each line in your order.

   <details><summary>Answer</summary>

   Create the builder (registration phase opens), then `Build()` (the boundary), then `MapGet` (composition), then `Run()` (composition: start listening). Any order that puts a declaration before the boundary, or `Run()` before a declaration it should serve, breaks the two-phase rule.

   </details>

## Practice — independent task
<!-- bite: 50a1b2d9-505f-4c09-a6a8-0ffe7db9a654 -->

Add one health declaration beside the root one, using the same shape:

```csharp
app.MapGet("/health", () => "ok");
```

Then curl `/`, `/health` and `/evening` against the printed URL.

**Done when** `/` answers 200 with `Mama Put is open!`, `/health` answers 200 with `ok`, `/evening` answers 404 with no handler running — and your operation count for the project is now $2$, stated out loud.

## Your project so far
<!-- bite: 04e15333-9584-41bd-94c1-3de25add5e0c -->

```text
mama-put-api/
├── <project>.csproj     ← the one project file dotnet new webapi created in lesson 001
├── Program.cs           ← now ours: builder, Build(), MapGet /, MapGet /health (Practice), Run()
└── appsettings.json     ← template configuration, still untouched in this batch
```

Plus whatever other files your LTS template added, as recorded in [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|lesson 001]]. Everything Mama Put is, so far, lives in the one program file — routing rightly complains about exactly that next.

## Tradeoffs, limits and extensions
<!-- bite: 3bc06a5b-ee2f-4d0a-9692-f3ae3bfdca63 -->

Declaring endpoints as calls on the app object makes the program read top-to-bottom as phases, at the cost of one file doing everything until the structuring lesson splits it. The template's fuller sample program (services, HTTPS, sample data) was removed rather than kept-and-ignored, because a sample nobody reads still compiles, still serves, and still teaches the wrong first shape. If your template generates more machinery than step 2 shows, the rule stands: keep its `using` lines, replace its declaration lines, and record what your run actually did.

## Before moving on
<!-- bite: 2d573315-97ad-434c-9b67-bf508ab46c95 -->

You can now read any program in this subject as registration, boundary, composition, run — and you have seen a claimed journey answer 200 and an unclaimed one answer 404.

But one claimed address is a party trick, not a menu. Mama's customers need the list of dishes, one dish by its number, new dishes, changes and removals — each a different declared answer to a different kind of request. Choosing those declarations well is routing.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/003-routing|003 — Routing]]. Methods, path parameters, query strings, bodies and status codes, counted into this subject's first pinned operation total.

## Related
<!-- bite: 6db2b534-f20a-4a07-87a5-60b049913c42 -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|005 — Middleware]] — what the pipeline stations between Build and endpoint will be
- [[languages/07-csharp/index|the C# course]] — lambdas, `var`, top-level statements
- [[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|Your First Express App]] — the sibling first app, walked the same way

## About this lesson
<!-- bite: 4950435f-d4da-437a-af59-c6804ace41c2 -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine and nothing was restored, so the four-line program, its compile, the printed URL, the 200 and the 404 traces are what they should do, modelled in Python in `scripts/diagrams/aspnet_batch1.py` (phase counts 1 before, boundary, 2 after; traces asserted there), not observed C# behaviour. LIVE entry 167 queues the first compile first: template usings, `WebApplication.CreateBuilder` spelling, and the string-returning handler.
- **Level:** Beginner. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: the two-phase program and the pipeline picture, over one operation (`GET /`), two with the Practice health route.
- **Pin handling:** no version, port or template sample is asserted beyond the stub and index. The port is read from the running app's printed URL every time, because no port appears in our code or in any pin this subject has made.
- **Sources:** the subject index (register-before-`Build()` carrying point; the whole-program sketch in this subject's earlier reference notes), [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|lesson 001]]'s recorded folder, and the Express and Spring Boot first-app shapes for the trace structure.
