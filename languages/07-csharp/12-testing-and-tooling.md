---
id: b4c65275-de5a-4651-81dc-aefb1c110177
---

# Testing and Tooling

**Testing is writing small pieces of code that check your real code works, and tooling is the set of programs that help you write, check and ship C# code — every test in this lesson is a small programme `menu/` runs against itself before a customer does.**

## Before you start
<!-- bite: f52622cb-4e34-4b8f-8572-175687db46c3 -->

You should have `menu/` from [[languages/07-csharp/11-the-standard-library-and-ecosystem|11 — The Standard Library and Ecosystem]]: eleven files deciding, counting and composing, with a clock behind an interface and every claim so far a modelled count awaiting a run.

After this lesson you will be able to:

1. Write a fact and a theory over `menu/`'s own switches, and predict each row's verdict and amount before any test runs.
2. Say what xUnit made fresh and what it made shared — a test-class instance per test, a fixture once per class — and count both.
3. Hand-roll a test double for `IClock` with a call counter, and state when a mocking library earns its keep instead.
4. Label a coverage number honestly: what ran, counted in a model here, against what a measured report would claim.

`menu/` has eleven files of decisions nobody re-checks after a change. This lesson builds the programme that checks them.

## What testing and tooling are
<!-- bite: d73683d8-b32c-4e82-8ccd-21996a048b07 -->

Remember the moment in [[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]] when every count — bytes, instances, queries — had to be *modelled* because no SDK stood on the machine to run the real programme? Testing is the discipline that moment was missing: small programmes whose whole job is to call the real code with chosen inputs and compare what comes back against what the caller promised. Around them sits the tooling — analyzers in the compiler, coverage collectors, benchmark runners, CI steps — each a programme that reads or runs yours and reports. This lesson writes the tests for `menu/` itself, in xUnit shapes, and labels every tool output it cannot yet produce as a fragment.

## Think of it like this
<!-- bite: 24e79c0b-4279-45ec-a8db-92b12bfd4ced -->

Think of a kitchen's tasting spoon at the pass. Before a dish leaves, someone *else* than the cook who made it tastes a spoonful against the recipe card: too salty, undercooked, missing its garnish — found at the pass, not at the customer's table. The rest of the pass equipment is tooling: the thermometer that reads doneness without guessing, the ticket rail that shows what is waiting. Nobody tastes with a thermometer, and nobody checks temperature by tasting.

**Where the analogy stops working.** A spoonful tastes once; a test runs the same check a thousand times identically until the code changes, and it can check things no tongue can — exact instance counts, byte counts, the state of a fake that records every call. And tooling reports can lie the way a thermometer can be misread: a coverage report says what *ran*, never what was *checked*, which is why this lesson labels its own coverage as modelled arms hit, not measured lines.

## Where we stopped
<!-- bite: e4f2b317-1f23-4807-a1a4-c845005386a9 -->

`menu/` decides by pattern, reads through the library, and carries a composable clock — and not one file in it can tell you whether yesterday's change broke [[languages/07-csharp/06-delegates-events-and-lambdas|lesson 06]]'s events or [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]]'s discount arms. The switches are small enough to read, and far too many to re-read after every edit. This lesson adds a test project beside `menu/`, writes the facts and theories over its own decisions, doubles its clock by hand, and turns on the analyzers and coverage with their honesty labels attached.

## Terms used in this lesson
<!-- bite: 0edca6b2-e881-489b-b87b-e639dc153928 -->

1. **Test**: A small programme that calls real code with chosen inputs and asserts the result — a verdict, right or wrong, in one place. A concrete example: calling `OrderRules.StatusLine` with a Ready order and asserting its line is a test.
2. **Fact**: A single test case with one set of inputs in xUnit — the `[Fact]` attribute. One input, one expected result, one verdict.
3. **Theory**: One test method run over many input rows in xUnit, each row reported separately — the `[Theory]` attribute with `[InlineData]` rows. A concrete example: four discount rows through one method are four reported cases.
4. **Fixture**: Shared setup created once for a class of tests in xUnit — expensive state, built one time and handed to every fresh test instance.

## Terms used in this lesson: doubles, coverage and benchmarks
<!-- bite: b397bf40-4987-41b4-8fe9-c53b9e258553 -->

5. **Test double**: A stand-in for a real collaborator during a test — hand-rolled here, a small class with the same shape and a fixed answer. A concrete example: a fake clock that always says $12{:}30$ and counts how often it was asked.
6. **Coverage**: The share of code a test run *executed*, reported by a collector. It measures what ran, not what was checked — the distinction this lesson labels on every number.
7. **Analyzer**: A check that runs during compilation and reports warnings where you typed, covering style, null safety and security patterns. Roslyn analyzers are the C# form.
8. **Microbenchmark**: A timing measurement of one tiny operation, repeated enough to be meaningful, with warmup and statistics handled by the tool. BenchmarkDotNet is this ecosystem's.

## xUnit
<!-- bite: 8b79448c-8cd5-4c44-9a05-0a44f8834108 -->

The de-facto standard for new projects. The pattern, on a small calculator of the original text — a fragment spelling, preserved as the original taught it and not run:

```csharp
public class DiscountCalculatorTests
{
    [Fact]
    public void NoDiscount_ForSmallOrders()
    {
        var result = new DiscountCalculator().For(100m);
        Assert.Equal(0m, result);
    }

    [Theory]
    [InlineData(100, 0)]
    [InlineData(500, 0)]
    [InlineData(501, 50.1)]
    [InlineData(1000, 100)]
    public void AppliesTieredDiscount(decimal total, decimal expected)
        => Assert.Equal(expected, new DiscountCalculator().For(total));
}
```

## Facts, theories and fresh instances
<!-- bite: bc109fe8-cb9a-45b4-86fe-117395b9a93b -->

**`[Theory]` + `[InlineData]` is the highest-return feature** — the same argument as pytest's `parametrize` → [[languages/06-python/13-testing-and-tooling|Python]]. Each case is reported separately, so covering edge cases is cheap enough that you actually do it.

**xUnit's design choices are opinionated and mostly right:** a **new instance of the test class per test** (so state cannot leak between tests), constructor for setup and `IDisposable` for teardown, no `[SetUp]` attributes. The instance rule is a count Worked example 2 makes explicit: $3$ tests run in a class, $3$ test-class instances are created, and the fixture beside them counts $1$.

**NUnit** and **MSTest** are the alternatives; NUnit has richer assertions, MSTest is Microsoft's. **All three are fine** — xUnit is the default for new work. Choosing among them changes attribute spellings, not the discipline below, which is why this lesson teaches the shapes on `menu/` rather than the brand.

A fact asks one question; a theory asks the same question of every row. The menu step uses both shapes on the switches [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]] already built, so the test project checks decisions the programme actually makes.

## Step 1: MenuRulesTests.cs — a fact first
<!-- bite: d79a82b4-7375-47f0-a95a-5288b61b3e56 -->

Create the test project beside `menu/` — its own folder, its own project file, referencing the menu programme. The project-creation spelling is a fragment (`dotnet new xunit` creates such a folder; no creation was run here):

```csharp
public class MenuRulesTests
{
    [Fact]
    public void ReadyOrder_AcknowledgesAsReady()
    {
        var order = new Order(1, "Jollof rice", 2500m, OrderStatus.Ready);
        Assert.Equal("notify order ready", OrderRules.StatusLine(order));
    }
}
```

Name the file `MenuRulesTests.cs` inside `menu.Tests/`. **Done when** the fact exists, its expected line is [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]]'s Ready arm word for word, and you can say which single input it pins down: one order, one state, one line.

## Step 1 continued: the theory rows
<!-- bite: beb046a6-4c52-45d9-9b15-aff077456bcf -->

Now the discount switch from [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]], as four theory rows — the same four verdicts Worked example 1 counts:

```csharp
[Theory]
[InlineData(true, 1200, "0.20")]
[InlineData(false, 1200, "0.10")]
[InlineData(true, 400, "0")]
[InlineData(true, 800, "0.10")]
public void Discount_FollowsTheArms(bool isVip, decimal total, string expected)
    => Assert.Equal(expected, OrderRules.Discount(new Bill(new Customer("Ada", isVip), total)).ToString());
```

Add this method to `MenuRulesTests.cs`. **Done when** four rows stand in the file, each row's amount is predictable from [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]]'s arms — $240$, $120$, $0$, $80$ — and you can name the arm each row exercises before any runner reports it. No test run is claimed: the verdicts are the modelled arms, asserted in the diagram script.

## Seeing the test flow
<!-- bite: 0382d8bc-3721-4f5b-a8ac-f28e0961dcb3 -->

The flow the last two steps build, drawn as the diagram model asserts it: one shared fixture, a fresh instance per test, four theory rows hitting all three arms, a hand-rolled clock counting its reads, and coverage labelled modelled — because that is what it is in this lesson.

![The xUnit flow over the menu: one shared fixture created once, a fresh test class instance for each of 3 tests, a fact on the Ready state, a theory of 4 discount rows hitting 3 of 3 arms, a hand-rolled FakeClock counting 2 reads at a fixed 12:30, and coverage labelled modelled arms hit rather than a measured percentage](images/cs-test-fixture-flow.svg)

## The rest of the kit
<!-- bite: cd2fc2ab-ce4a-4a00-9dcd-28c9d74b4140 -->

**FluentAssertions** — readable assertions and much better failure messages:
```csharp
result.Should().Be(50.1m);
orders.Should().HaveCount(3).And.OnlyContain(o => o.IsPaid);
```
*(Note its licence changed to paid for commercial use in v8 — check before adopting. Alternatives: `Shouldly`, or plain xUnit assertions.)*

**Moq / NSubstitute** — mocking:
```csharp
var repo = Substitute.For<IOrderRepository>();
repo.GetAsync(1).Returns(new Order { Total = 100m });
```
**Mock sparingly.** Each mock encodes an assumption about a collaborator; a suite full of them passes while the system is broken → [[concepts/interview/02-patterns-code-quality-and-review|testing theatre]]. Mock the true boundaries — network, time, randomness, paid APIs.

## The rest of the kit: containers, web apps and snapshots
<!-- bite: 27eb295e-4107-4491-b9d3-aacef161a802 -->

The boundary tools, each for a collaborator a fake cannot honestly stand in for.

**Testcontainers** — spin up a real Postgres/Redis in Docker for integration tests. **This largely replaced in-memory database fakes**, which historically passed tests that failed against real SQL.

**`WebApplicationFactory<T>`** — spins up your whole ASP.NET Core app in-process for end-to-end API tests without a network. Genuinely one of the nicest testing stories in any ecosystem.

**Verify** — snapshot testing, for output too tedious to assert field by field.

Every spelling in this bite is a labelled fragment: no assertion library was imported, no container started, and no web app spun up by this vault. The menu step below hand-rolls the one double `menu/` actually needs, so the mocking warning above can be obeyed rather than recited.

## Step 2: a hand-rolled double for the menu
<!-- bite: ad01acde-9159-4ee1-a52e-4a0018e88896 -->

`menu/` has one true boundary: time, behind `IClock` from [[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]]. The double, in `TestDoubles.cs`, has the same shape, a fixed answer, and a counter:

```csharp
public sealed class FakeClock : IClock
{
    public int Calls { get; private set; }
    public DateTimeOffset Now
    {
        get
        {
            Calls++;
            return new DateTimeOffset(2026, 12, 16, 12, 30, 0, TimeSpan.FromHours(1));
        }
    }
}
```

**Done when** `TestDoubles.cs` exists, the fixed instant is the modelled $12{:}30$ at $+1$, and the counter reads $1$ after one read, $2$ after two — asserted in the model. Hand-rolled first: the original warning, obeyed.

## Fixtures: shared setup, fresh tests
<!-- bite: 49b5ba90-effb-45c2-b1de-0c90510785ad -->

The fixture is the other half of xUnit's bargain: setup too expensive to rebuild per test is built once and shared, while test-class state stays fresh per test. The spelling — a fragment, with the counts modelled in Worked example 2:

```csharp
public class MenuFixture
{
    public MenuFixture() { /* expensive shared setup, once */ }
}

public class MenuRulesTests : IClassFixture<MenuFixture>
{
    public MenuRulesTests(MenuFixture fixture) { /* fresh per test, fixture shared */ }
}
```

Constructor for setup, `IDisposable` for teardown when the shared thing must be released — the original rule, unchanged. The counting is the lesson in one line: $3$ tests, $3$ fresh instances, $1$ fixture.

## The analyzer story
<!-- bite: 2ae53969-f5da-454b-ad28-05923d112458 -->

**This is where C# tooling is strongest, and it's mostly free.**

**Roslyn analyzers** run as part of compilation, so warnings appear as you type, not in a separate lint step:

```xml
<PropertyGroup>
  <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
  <AnalysisLevel>latest-recommended</AnalysisLevel>
  <EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild>
</PropertyGroup>
```

**`.editorconfig` drives formatting and style**, enforced by `dotnet format` and in the IDE.

## The analyzer story: security and nullable
<!-- bite: d670cbb9-2649-4c2a-b8b4-56f840bb16c8 -->

Beyond the SDK's own checks, the worth-adding set and the one switch that matters most.

**Worth adding:** `Microsoft.CodeAnalysis.NetAnalyzers` (in the SDK), **`SonarAnalyzer.CSharp`**, and **`Roslynator`**. Security-focused: **`SecurityCodeScan`** → [[devops/12-sre-and-platform-engineering/04-devsecops|DevSecOps]].

**The nullable analyzer is the highest-value one you already have** — turn it on and treat its warnings as errors → [[languages/07-csharp/02-the-type-system|note 02]].

The project-file spelling above is a fragment: no build ran it, and no warning list exists to quote. Its claim is narrower and checkable by reading: these three switches turn analyzer warnings into build failures, so the checks below are enforced by the compiler the programme already uses, not by remembering.

## Coverage and benchmarks
<!-- bite: e757dfda-93a9-4e82-8305-69619ab22ff7 -->

```bash
dotnet test --collect:"XPlat Code Coverage"    # coverlet, then ReportGenerator
```

**Coverage measures what ran, not what was checked** — the same caveat as everywhere → [[languages/06-python/13-testing-and-tooling|Python note 13]]. Use it to find untested regions, never as a target.

**BenchmarkDotNet** is the standout tool in this ecosystem:

```csharp
[MemoryDiagnoser]
public class Benchmarks
{
    [Benchmark] public string Concat() => string.Join(",", _items);
    [Benchmark] public string Builder() { … }
}
```

**It handles warmup, JIT tiering, statistical significance and outlier detection for you** — all the things that make hand-rolled `Stopwatch` benchmarks wrong. **`[MemoryDiagnoser]` reports allocations per operation**, which is often the number you actually care about → [[languages/07-csharp/08-memory-gc-and-spans|note 08]].

## Coverage: measured against modelled, labelled
<!-- bite: 8189fbbb-93be-4247-9190-a90f27356568 -->

The honesty split, stated once and applied everywhere below: a *measured* coverage report comes from a collector watching a real run; a *modelled* count comes from reasoning about which arms a set of rows exercises. This lesson has only the second. Worked example 3 counts the discount method's arms hit by the four theory rows — $3$ of $3$ arms exercised, in the model — and labels it exactly that.

The command spelling above belongs to the first kind. No collector ran, no percentage was printed, and none is claimed: anyone quoting a coverage figure for `menu/` from this lesson is quoting the model and must say so.

## BenchmarkDotNet shapes, as fragments
<!-- bite: 4486106a-3fda-47d7-82a9-0c008fa2fb90 -->

The benchmark fragment above stays a fragment, with the modelled discipline of [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]] attached before it leaves this lesson: `[MemoryDiagnoser]`-style allocation claims are *the tool's to make on a machine with the SDK*, against a stated workload. Here, the allocation counts for concatenation and boxing are modelled in Python and asserted in the diagram script — $6$ modelled intermediate strings against $0$ — and no timing, nanosecond or byte figure is presented as a BenchmarkDotNet result. The shape is taught; the numbers wait for a run, and [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]] says what that run must control: warmup first, because tiered JIT makes cold measurements lie.

## CI
<!-- bite: 3c35056b-4fa0-4f22-9ef6-eccd7e58b1a7 -->

```yaml
- run: dotnet restore
- run: dotnet build --no-restore -c Release
- run: dotnet test --no-build -c Release --collect:"XPlat Code Coverage"
```

Add `dotnet format --verify-no-changes` to fail on unformatted code, and **`dotnet list package --vulnerable`** to catch known CVEs in dependencies → [[devops/05-ci-cd/index|CI/CD]].

This pipeline is taught as a labelled fragment: no restore ran, no build failed or passed, and no coverage was collected on any machine this vault controls. Its value here is the *order* — restore, build in Release, test what was built — which a reader can check by inspection until a real runner executes it.

## Worked example 1: the theory rows, arm by arm
<!-- bite: fc7fa515-b3ac-4a71-b407-16dce315cd12 -->

Four theory rows through [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]]'s discount arms, each amount one multiplication per line:

1. **VIP, $1200$ total.** Arm 1: IsVip true and total over $1000$ — fits. Rate $0.20$. Amount: $1200 \times 0.20 = 240$.
2. **Non-VIP, $1200$ total.** Arm 1 fails on IsVip. Arm 2: total over $500$ — fits. Rate $0.10$. Amount: $1200 \times 0.10 = 120$.
3. **VIP, $400$ total.** Arm 1 fails on the total. Arm 2 fails: $400$ is not over $500$. Discard. Rate $0$. Amount: $0$.
4. **VIP, $800$ total.** Arm 1 fails on the total: $800$ is not over $1000$. Arm 2 fits. Rate $0.10$. Amount: $800 \times 0.10 = 80$.

Beside the theory, the boundary the original calculator rows hinted at: exactly $500$ is not over $500$, so a non-VIP $500$ bill takes the discard — rate $0$, amount $0$, asserted in the model beside the four rows.

**Answer:** rates $0.20$, $0.10$, $0$, $0.10$ with amounts $240$, $120$, $0$, $80$ — the theory's four verdicts, each row isolated so a failure names its own input.

## Worked example 2: fresh instances, one fixture
<!-- bite: 5d26620e-1520-4594-98b3-50f15d751adf -->

Running three tests in one xUnit class with a shared fixture, counted step by step:

1. **Fixture created.** The class fixture is constructed once: running count $1$.
2. **Test 1 runs.** A fresh test-class instance is made: instances so far $1$. Fixture still $1$.
3. **Test 2 runs.** Another fresh instance: $1 + 1 = 2$. Fixture still $1$ — shared, not rebuilt.
4. **Test 3 runs.** Another fresh instance: $2 + 1 = 3$. Fixture still $1$, released at teardown if it implements `IDisposable`.

**Answer:** $3$ test-class instances against $1$ fixture — asserted in the model. The freshness is the isolation: state a test writes into its own instance dies with that instance, while the expensive shared setup is paid for once.

## Worked example 3: coverage counted in the model, labelled modelled
<!-- bite: 6147e3cd-477d-4091-831b-619d18d79e98 -->

Which arms do the four theory rows exercise? Counted per row, one mark per arm:

1. **Row 1 (VIP, $1200$).** Exercises the VIP arm. Arms hit: $1$.
2. **Row 2 (non-VIP, $1200$).** Exercises the over-$500$ arm. Arms hit: $1 + 1 = 2$.
3. **Row 3 (VIP, $400$).** Exercises the discard arm. Arms hit: $2 + 1 = 3$.
4. **Row 4 (VIP, $800$).** Exercises the over-$500$ arm again — already hit. Arms hit stays $3$.

**Answer:** $3$ of $3$ arms exercised — a *modelled* arm count over $4$ rows, asserted in the diagram script. It is not a measured line-coverage percentage: no collector ran, and a measured report would count lines executed in a real run, which is a different number answering a different question — what ran, not what was checked.

## The C# in this lesson
<!-- bite: 99750d65-e811-4816-9d56-ab8fdcc42e56 -->

1. **Fact against theory**: one input pinned by a fact, many rows with separate verdicts by a theory — the cheapest edge-case coverage the ecosystem offers, and the shape Step 1 writes over `menu/`'s own switches.
2. **Fresh here, shared there**: a new test-class instance per test isolates state, a class fixture shares expensive setup once, and the constructor plus `IDisposable` pair carries setup and teardown.
3. **Doubles by hand first**: a fake clock with a counter is a complete test double for `menu/`'s one real boundary, and mocking libraries are for boundaries that earn them — network, time, randomness, paid APIs; mock sparingly or the suite passes while the system breaks.

## The C# in this lesson: tooling with its labels on
<!-- bite: 9a4d9aa9-c0ce-487a-bd96-95ff56e16a78 -->

The remaining points are the tools around the tests, each with its honesty label:

4. **Analyzers in the compiler**: Roslyn warnings as you type, `.editorconfig` for style, the nullable analyzer highest-value — switched to errors, they are enforced by every build, fragment-spelled here.
5. **Coverage, measured against modelled**: measured coverage counts executed lines in a real run; modelled counts here count arms a row set exercises. Same family of question, different evidence — never quote one as the other.
6. **BenchmarkDotNet as a shape**: warmup, tiering, statistics and memory diagnosis are the tool's job on a real machine; in this lesson its allocation questions are answered by modelled counts, and its timings are not claimed at all.
7. **CI as an order**: restore, Release build, test the built thing — a fragment pipeline whose sequence can be inspected now and executed later.

## Common pitfalls and traps
<!-- bite: 261b3727-8c31-4837-b183-edff25b2b9e6 -->

1. **Shared state leaking between tests.** Tests sharing mutable instance state pass in one order and fail in another. xUnit's fresh instance per test is the cure — but fixture state *is* shared, so fixtures hold setup, not verdicts.
2. **Mocking the system under test's internals.** Every mock encodes an assumption about a collaborator; a suite mocking deeply passes while the real system is broken — testing theatre. Mock true boundaries only.
3. **Coverage as a target.** A percentage to hit teaches people to execute lines without checking them. Coverage finds untested regions; assertions do the checking, and this lesson's $3$-of-$3$ is arms hit in a model, not a target met.

## Common pitfalls and traps: continued
<!-- bite: 22bbc7c9-7df6-4de5-905e-7e25fce4e85f -->

The remaining traps are about tools quoted past their evidence:

4. **A benchmark timed cold.** First invocations run Tier 0 JIT code, so a hand-timed or unwarm measurement reports the compiler, not the method. That is why BenchmarkDotNet warms up — and why [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]'s counts are modelled, not Stopwatch readings.
5. **Quoting a fragment as a result.** A CI yaml file, a `dotnet test` command line, a `[MemoryDiagnoser]` attribute — none of these produced output here. The trap is upgrading spelling into evidence in a sentence nobody checked.
6. **Licence surprises in the kit.** FluentAssertions moved to paid commercial licensing in v8; adopting a library is a composition decision like any NuGet pin in [[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]], licence included.
7. **In-memory fakes where SQL differs.** Testcontainers replaced database fakes for a reason: dialect behaviour that fakes approve can fail against real SQL. Use fakes for boundaries you control, containers for the ones you do not.

## Check your understanding
<!-- bite: 18792acf-dd7d-432f-8aa7-4e01147ba2dc -->

Try each one before you open the answer.

1. <!-- q: mcq id="57bebd72" -->
   A theory has four discount rows. How are the verdicts reported?

   - [ ] One verdict for the method, averaged over the rows
   - [x] Each row is a separate case with its own verdict, so a failure names its input
   - [ ] Only the first failing row is reported, the rest are skipped

   <details><summary>Answer</summary>

   Each case reported separately. That separateness is the feature: covering the VIP, over-$500$ and discard arms costs four rows, and a failure points at the row that broke.

   </details>

2. <!-- q: exact id="5364ab32" answer="240" -->
   A VIP bill of $1200$ takes the $0.20$ arm through the discount switch. What is the discount amount?

   <details><summary>Answer</summary>

   $240$ — $1200 \times 0.20 = 240$. The theory row asserting the rate and the amount are two spellings of one verdict.

   </details>

3. <!-- q: gap id="aee21e43" answers="fixture" -->
   Expensive setup built once for a whole test class in xUnit, handed to each fresh test instance, is a class `___`.

   <details><summary>Answer</summary>

   A fixture — $1$ shared instance against $3$ fresh test instances in Worked example 2's count, created once and released at teardown.

   </details>

4. <!-- q: open id="e0d16876" -->
   Why hand-roll a `FakeClock` for `menu/` instead of mocking everything with a library?

   <details><summary>Answer</summary>

   Model answer: `IClock` is `menu/`'s one true boundary, and a small class with a fixed time and a call counter is a complete double with no dependency and no encoded collaborator assumptions. Library mocks earn their place at boundaries too costly to fake by hand — and each mock still encodes an assumption, so sparingly.

   </details>

5. <!-- q: mcq id="5c5d64f6" -->
   A colleague quotes this lesson's coverage figure for `menu/` as a measured percentage. What is wrong?

   - [ ] Nothing — modelled arm counts and measured line coverage are the same number
   - [x] The $3$-of-$3$ here is arms exercised by four rows in a Python model; no collector ran, so no measured percentage exists for `menu/` yet
   - [ ] Coverage percentages cannot be measured in C# at all

   <details><summary>Answer</summary>

   Measured coverage counts executed lines in a real run under a collector; the lesson's count is modelled arms hit. Different evidence, different number — and the command that would measure it is a fragment here.

   </details>

6. <!-- q: exact id="f0e99bb1" answer="1" -->
   Three tests run in one xUnit class sharing a fixture. How many times is the fixture constructed?

   <details><summary>Answer</summary>

   $1$ — once for the class, while the test class itself is instantiated $3$ times, once per test.

   </details>

## Check your understanding: worked problems
<!-- bite: afe2c32b-c644-4fe8-8046-7af799288bc1 -->

1. <!-- q: exact id="4a7bf06d" answer="80" -->
   A VIP bill of $800$ misses the VIP arm (not over $1000$) and takes the $0.10$ arm. Discount amount?

   <details><summary>Answer</summary>

   $80$ — $800 \times 0.10 = 80$, the fourth theory row's second verdict.

   </details>

2. <!-- q: exact id="b38cd90f" answer="0" -->
   A non-VIP bill totals exactly $500$. The arms ask over-$1000$-VIP, then over-$500$, then discard. Discount amount?

   <details><summary>Answer</summary>

   $0$ — $500$ is not over $500$, so the discard arm answers, the boundary beside Worked example 1.

   </details>

3. <!-- q: gap id="11403ebf" answers="2" -->
   A `FakeClock` counter starts at $0$. After the test reads `Now` twice, `Calls` is `___`.

   <details><summary>Answer</summary>

   $2$ — one increment per read, the model's counted shape: first read $1$, second read $2$.

   </details>

4. <!-- q: open id="81411e48" -->
   A new theory row is proposed: VIP bill of exactly $1000$. Predict its arm, rate and amount, stating the comparison that decides it.

   <details><summary>Answer</summary>

   Model answer: the VIP arm asks total *over* $1000$, and exactly $1000$ is not over it, so the over-$500$ arm answers — rate $0.10$, amount $1000 \times 0.10 = 100$. Boundaries are decided by the operator in the pattern, not by roundness of the number.

   </details>

## Practice — independent task
<!-- bite: cb1d4051-5603-4bf0-af5b-8bc1f3e7deca -->

1. On `menu.Tests/`, add the boundary row the theory lacks — a VIP bill of exactly $1000$, and a Ready fact's twin for a Cancelled order — predicting arm, rate, amount and line for each before running anything.
2. Read `FakeClock` twice in a test you write on paper, predict `Calls` after each read, then state in one sentence whether your completed arm count for the theory is measured or modelled, and why.

**Done when** the test project should report the $1000$ row at rate $0.10$ and amount $100$, the Cancelled fact at `check the refund`, the counter at $2$ after two reads — and every coverage sentence you write about `menu/` carries its label: modelled arms hit, measured lines pending a collector run.

## Your project so far
<!-- bite: 8e2dd415-8e90-4c44-8017-a9d5122a6329 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← menu, LINQ, generics, events, report, slices, errors, decisions, library calls
├── Dish.cs              ← record Dish and readonly record struct Serving
├── Helpers.cs           ← Max<T>, Sum<T> and Swap<T>, constrained and reused
├── OrderDesk.cs         ← OrderStatus, Order, and the desk raising OrderReady
├── MenuReport.cs        ← concurrent fetches assembled with Task.WhenAll
├── BillBuffer.cs        ← Sum over a Span view, no copied sub-bills
├── MenuErrors.cs        ← DishNotFoundException, MenuSession, and the throwing lookup
├── OrderRules.cs        ← Customer, Bill, and the status and discount switches
├── MenuFiles.cs         ← receipt line joined by the library, UTF-8 bytes counted
└── Clocks.cs            ← IClock and SystemClock, the composable time
menu.Tests/
├── menu.Tests.csproj    ← the test project beside menu/, referencing it
├── MenuRulesTests.cs    ← the Ready fact and the four discount theory rows
└── TestDoubles.cs       ← FakeClock, hand-rolled, counting its reads
```

$11$ files in `menu/`, $3$ in the test project beside it. The menu's decisions now have checks written against them — facts, theories, a fixture, a double — and the tooling around them is surveyed with every unverified output labelled. What remains unexamined is whether the code is *fast*, and what the numbers people quote for C# actually rest on.

## Tradeoffs, limits and extensions
<!-- bite: 8495b6b5-3925-4be6-852f-271c9cb1a77f -->

xUnit trades annotation ceremony for isolation by construction: fresh instances and shared fixtures are counts a reader can verify, at the price of a fixture that must hold setup rather than verdicts. Hand-rolled doubles trade library convenience for assumptions you can read; mocks trade the reverse, which is why the original warning stands — mock true boundaries, sparingly. Analyzers and `.editorconfig` trade an occasional strict build for whole classes of defect caught while typing, with the nullable analyzer the highest-value switch already in the project. Coverage and benchmarks are the honest edges of this lesson: both are taught as shapes and commands, and both are labelled — measured coverage and BenchmarkDotNet timings are evidence a collector and a warmed runtime produce on a real machine, while every number asserted here is a modelled count in the diagram script ($240$, $120$, $0$, $80$; instances $3$ against fixture $1$; arms $3$ of $3$). The first real SDK run, queued in "About this lesson", turns those labels: facts and theories execute, the collector measures, and the CI fragment becomes a pipeline or is corrected.

## Before moving on
<!-- bite: 9ab5290d-849b-4e77-8b20-74f2fc766410 -->

`menu/` is checked by its own small programmes — facts, theories, a fixture, a hand-rolled clock — and surrounded by analyzers, coverage and CI shapes whose outputs are honestly unclaimed until a run exists. The tests pin *what* the menu decides; they say nothing about what it costs to decide it per order, per line, per allocation.

**Next:** [[languages/07-csharp/13-performance-and-the-runtime|13 — Performance and the Runtime]]. The same menu code under the performance lens: allocations counted as currency in a model, string building optimisation traces, JIT tiering as labelled reference, and the instruments — `dotnet-counters`, `dotnet-trace`, BenchmarkDotNet — named as instruments-not-run until an SDK measures them.

## Related
<!-- bite: 32054678-f0bd-4302-bc12-df6ab4597232 -->
- [[languages/07-csharp/11-the-standard-library-and-ecosystem|the ecosystem]]
- [[concepts/01-best-practices/03-testing-fundamentals/index|testing fundamentals]]
- [[languages/07-csharp/13-performance-and-the-runtime|performance]] — BenchmarkDotNet in anger

## About this lesson
<!-- bite: dba2c9b3-9d6b-4637-8aea-60fa8118f4fa -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so every xUnit, analyzer, coverage, benchmark and CI spelling above is what those programmes should do when compiled and run, modelled in `scripts/diagrams/csharp_course.py` (theory rows VIP-$1200$ at $0.20$ / $240$, non-VIP-$1200$ at $0.10$ / $120$, VIP-$400$ at $0$, VIP-$800$ at $0.10$ / $80$, boundary $500$ at $0$; Ready and Cancelled facts; fresh test instances $3$ against fixture $1$; `FakeClock` fixed at $12{:}30$ counting $2$ reads; modelled arms hit $3$ of $3$, labelled not a measured coverage percentage) — asserted there before drawing, not observed .NET behaviour. FluentAssertions licensing, Moq/NSubstitute, Testcontainers, `WebApplicationFactory<T>`, Verify, Roslyn analyzer warnings, coverlet collection, BenchmarkDotNet warmup and `[MemoryDiagnoser]` allocations, and the CI pipeline order are stated spells and rules following the original text, labelled reference or fragment — no test run, collector, benchmark or pipeline executed them. A LIVE-style queue entry for this subject puts the four theory rows' verdicts and the fake clock's counter first among this lesson's risks on the first real SDK run.
- **Level:** Intermediate. Part of [[languages/07-csharp/index|C#]]: xUnit, the analyzer story, and the tooling that comes free with the SDK. `[reference]` — from the .NET testing documentation, Aug 2026; no C# projects in this vault.
- **Sources:** the .NET testing documentation (reference, Aug 2026).
