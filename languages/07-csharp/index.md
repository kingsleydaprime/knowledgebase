# C#

## What C# is

**C# is Microsoft's programming language, used for business apps, websites and Unity games.** It runs on .NET, which works on Windows, Mac and Linux.

The language, and the .NET platform around it. **Not the frameworks** — ASP.NET Core belongs in [[backend/frameworks/index|backend/frameworks/]] and Unity in [[game-development/engines/unity/index|game-development/engines/]].

> **The one idea:** C# is what Java would look like if it had shipped its good ideas faster — **value types, reified generics, records, pattern matching, LINQ and `async`/`await` all arrived years earlier.** The cost is a garbage collector you must respect wherever latency is bounded, which is why the same language reads very differently in a web API and in a game loop.

## By the end you'll be able to

- choose between structs, classes and records, and turn on nullable reference types;
- use collections, LINQ, generics, delegates and events without the usual traps;
- write correct `async`/`await` code and avoid hidden allocations with spans;
- handle errors and use pattern matching and switch expressions;
- test a project and measure it properly with BenchmarkDotNet;
- build `logwatch-cs`, a log analyser that parses, fetches, reports and is tested.

## Lessons

**01–03 are the model. 04–07 are the features that define the language. 08–13 are the runtime and the practice. 14–16 are the capstone** — one programme, `logwatch-cs`, built from mechanisms the earlier lessons used.

0. [[languages/07-csharp/00-introduction|00 — Introduction to C#]] — what C# is, what it is for, and the route through this subject
1. [[languages/07-csharp/01-installing-and-setting-up-csharp|01 — Installing and Setting Up C#]] — install the .NET SDK on any system, the .NET naming mess untangled, VS Code with the C# Dev Kit, the one `dotnet` command, and **the Unity version footnote**
2. [[languages/07-csharp/02-the-type-system|02 — The Type System]] — value vs reference types, **nullable reference types**, and why reified generics beat erasure
3. [[languages/07-csharp/03-classes-records-and-structs|03 — Classes, Records and Structs]] — three ways to define a type, and **which to reach for**
4. [[languages/07-csharp/04-collections-and-linq|04 — Collections and LINQ]] — the standout feature, deferred execution, **and the `IQueryable` trap that loads your whole table**
5. [[languages/07-csharp/05-generics-and-constraints|05 — Generics and Constraints]] — constraints, generic maths, variance, and the array-covariance wart
6. [[languages/07-csharp/06-delegates-events-and-lambdas|06 — Delegates, Events and Lambdas]] — `Func`/`Action`, closures, **events as a memory leak**, and expression trees
7. [[languages/07-csharp/07-async-await-and-tasks|07 — Async, Await and Tasks]] — the model everyone copied, and **the four ways to deadlock**
8. [[languages/07-csharp/08-memory-gc-and-spans|08 — Memory, GC and Spans]] — generational GC, **why allocation matters in a game loop**, `Span<T>`, `IDisposable`
9. [[languages/07-csharp/09-error-handling|09 — Error Handling]] — the hierarchy, exception filters, **`throw;` vs `throw ex;`**, and the result-type debate
10. [[languages/07-csharp/10-pattern-matching-and-modern-csharp|10 — Pattern Matching and Modern C#]] — switch expressions, records-as-ADTs, and the syntax that removed the ceremony
11. [[languages/07-csharp/11-the-standard-library-and-ecosystem|11 — The Standard Library and Ecosystem]] — the BCL, **DI as a platform feature**, EF Core and the N+1
12. [[languages/07-csharp/12-testing-and-tooling|12 — Testing and Tooling]] — xUnit, Testcontainers, **Roslyn analyzers**, BenchmarkDotNet
13. [[languages/07-csharp/13-performance-and-the-runtime|13 — Performance and the Runtime]] — tiered JIT, Native AOT, SIMD, and where C# actually sits
14. [[languages/07-csharp/14-capstone-1-logwatch-cs-parse-and-aggregate|14 — Capstone 1: Logwatch — Parsing and Aggregating]] — the independent assembly begins: `Span` slicing over log lines, a `readonly record struct` entry, one-pass aggregation, LINQ ordering
15. [[languages/07-csharp/15-capstone-2-logwatch-cs-fetch-and-reporting|15 — Capstone 2: Logwatch — Fetching and Reporting]] — bounded concurrent fetch behind an injected handler, results in request order, the atomic temp-then-move report
16. [[languages/07-csharp/16-capstone-3-logwatch-cs-testing-and-pricing|16 — Capstone 3: Logwatch — Testing and Pricing]] — xUnit facts and theories with modelled verdicts, the allocation pass over the report, and where the real runs would come from

## The things worth carrying

1. **".NET Framework" is the dead Windows-only one; ".NET 5+" is the live one** → [[languages/07-csharp/01-installing-and-setting-up-csharp|01]]
2. **Unity trails the language by years.** Learn C# properly; adjust at the boundary → [[languages/07-csharp/01-installing-and-setting-up-csharp|01]]
3. **You choose whether a type is copied or shared** — `struct` vs `class`. Java doesn't let you → [[languages/07-csharp/02-the-type-system|02]]
4. **`<Nullable>enable</Nullable>` is the highest-value line in the project file** → [[languages/07-csharp/02-the-type-system|02]]
5. **Reified generics mean `List<int>` stores unboxed ints.** A real performance gap over erasure → [[languages/07-csharp/02-the-type-system|02]]
6. **Records for data, classes for behaviour, `readonly record struct` for small values** → [[languages/07-csharp/03-classes-records-and-structs|03]]
7. **LINQ is lazy. Enumerating twice runs it twice** → [[languages/07-csharp/04-collections-and-linq|04]]
8. **`.ToList()` in the wrong place moves the filter from SQL into C#** and loads the table → [[languages/07-csharp/04-collections-and-linq|04]]
9. **`out` for producers, `in` for consumers** — and array covariance is an unsound wart → [[languages/07-csharp/05-generics-and-constraints|05]]
10. **An event subscription is a strong reference.** Always unsubscribe → [[languages/07-csharp/06-delegates-events-and-lambdas|06]]
11. **Sequential `await`s are not concurrent.** `Task.WhenAll` is → [[languages/07-csharp/07-async-await-and-tasks|07]]
12. **`async void` exceptions crash the process.** `.Result` deadlocks. Async all the way down → [[languages/07-csharp/07-async-await-and-tasks|07]]
13. **Boxing is invisible allocation**, and it's what kills frame times → [[languages/07-csharp/08-memory-gc-and-spans|08]]
14. **`Span<T>` slices without copying** — but it's stack-only and can't cross an `await` → [[languages/07-csharp/08-memory-gc-and-spans|08]]
15. **`throw;` preserves the stack trace; `throw ex;` destroys it** → [[languages/07-csharp/09-error-handling|09]]
16. **`TryX` is C#'s idiomatic result type**, and it's been there since v1 → [[languages/07-csharp/09-error-handling|09]]
17. **A switch _expression_ is exhaustiveness-checked** — bugs move to compile time → [[languages/07-csharp/10-pattern-matching-and-modern-csharp|10]]
18. **Reuse `HttpClient`; use `DateTimeOffset`; never `Random` for secrets** → [[languages/07-csharp/11-the-standard-library-and-ecosystem|11]]
19. **Injecting a Scoped service into a Singleton captures it forever** → [[languages/07-csharp/11-the-standard-library-and-ecosystem|11]]
20. **Your first measurements are Tier 0 code.** Warm up, or use BenchmarkDotNet → [[languages/07-csharp/13-performance-and-the-runtime|13]]
21. **`logwatch-cs` reuses mechanisms you've already built** and puts them together into one programme → [[languages/07-csharp/14-capstone-1-logwatch-cs-parse-and-aggregate|14]]
22. **A modelled number is not a measured one.** Say which one you have → [[languages/07-csharp/16-capstone-3-logwatch-cs-testing-and-pricing|16]]

## Interview prep

[[languages/07-csharp/interview/index|C# interview bank]] — 32 questions across types and values, async/memory/errors, and LINQ/testing/performance,, each with a strong answer, a follow-up and the detail worth adding.

## Where this connects

|                                                                           |                                            |
| ------------------------------------------------------------------------- | ------------------------------------------ |
| [[game-development/engines/unity/index\|Unity]]                                 | **The reason many readers arrive here**    |
| [[languages/01-java/index\|Java]]                                         | The closest neighbour — compare constantly |
| [[backend/index\|backend course]]                                         | The concepts ASP.NET Core implements       |
| [[languages/06-python/index\|Python]] · [[languages/03-rust/index\|Rust]] | The async and pattern-matching comparisons |
| [[computer-architecture/10-caches-in-depth\|caches]]          | Why structs beat classes in arrays         |

## Try it yourself

1. **`dotnet new webapi` and build one endpoint** with EF Core against a real Postgres in Testcontainers. **An afternoon**, and it makes lessons 11 and 12 concrete.
2. **Cause the N+1**, see it in the SQL log, fix it with `Include`, and record the query counts.
3. **Run BenchmarkDotNet on string concatenation against `StringBuilder` and `string.Create`** with `[MemoryDiagnoser]`. **Lesson 08's allocation argument, in numbers.**
4. **Turn `<Nullable>enable</Nullable>` on in an existing project** and count what it finds.
5. **Then do it in Unity**: write the same maths as a `class` and a `readonly record struct`, put 100,000 in an array, and measure. **That single test is lessons 02, 03 and 08 at once.**

## About this subject

- **Level:** beginner to advanced.
- **Projects:** no real C# project sits behind these lessons yet; the backend projects so far are in Node, Nest and Java.
- **Checked:** no .NET SDK was available, so the programmes, the capstone included, were written but not run, and each is labelled that way. Every counted claim was checked by the script that draws its picture. Performance comparisons (lesson 13) are reported from published sources, not measured.
- **Not covered yet:** ASP.NET Core in depth (it belongs in [[backend/frameworks/aspnet-core/index|backend/frameworks/aspnet-core/]]), Blazor, MAUI, source generators, `unsafe` and P/Invoke, and Roslyn as a platform.

## Related

- [[languages/index|languages/]] — all the language subjects
- [[game-development/index|game development]]
