---
id: 943d3d83-71b6-4b44-a3fe-71c44ebc2e01
---

# Testing and Tooling

**Testing is writing small pieces of code that check your real code works, and tooling is the set of programs that help you find bugs and slow spots.**

## Before you start
<!-- bite: 3821d0cb-7ad7-467c-8b63-8d2bf1369c20 -->

You should already be able to decode a `Codable` type with `JSONDecoder` from [[languages/08-swift/09-codable-and-json|09 — Codable and JSON]], read a throwing call with `try` from [[languages/08-swift/06-error-handling|06 — Error Handling]], and say what an `await` suspends from [[languages/08-swift/10-concurrency-and-actors|10 — Concurrency and Actors]].

After this lesson you will be able to:

1. Count the modelled checks in a Swift Testing fragment: parameterised cases, parse expects, and a throws expectation.
2. Choose what to test heavily, what to test lightly, and make the valuable tests cheap with injected fakes.
3. Name the sanitizers, the Instruments templates, and the debugging breakpoints worth configuring once.
4. Lay out a source target and a test target in a package manifest fragment, and say why no coverage number is claimed here.

Every count here is modelled in Python beside the rule it illustrates — Swift Testing, XCTest, SPM and Xcode spellings are labelled fragments, and no test is claimed as run (see "About this lesson").

## What testing and tooling are
<!-- bite: 94fa44cd-a97e-4253-a7e0-4b035c351a8f -->

[[languages/08-swift/10-concurrency-and-actors|Lesson 10]] left the compiler checking concurrency for you: structured tasks, guarded actors, data races as errors. But a program that compiles can still decode the wrong name, double the wrong number, or fetch the wrong record. How do you catch those before a user does? Before an app goes to the App Store, tests and tools are how you know it behaves. This lesson covers Swift Testing, debugging, the sanitizers and Instruments, the rest of the toolchain, and the Xcode rituals everyone hits — traced here as modelled counts over fragments, because no test runner exists on the authoring machine.

## Think of it like this
<!-- bite: 24a96e10-429b-4a1e-a289-bde50d90c742 -->

Think of a kitchen on opening night. Before a dish reaches a table, the cook tastes a spoonful from the pan and checks it against what the dish should be — salty enough, temperature right, nothing missing. The kitchen also has instruments that are not spoons: a thermometer for the oven, timers, a smoke alarm that complains about problems your tongue would never catch. A test is the spoonful: a small piece of code that checks one dish of your real code against what it should do. The tooling is the rest of the kitchen kit, catching the classes of failure a spoonful cannot taste.

**Where the analogy stops working.** A spoonful tastes whatever is actually in the pan, but a test only checks the expectations somebody wrote down — a wrong expectation passes serenely. And a kitchen alarm does not rewire itself mid-service: sanitizers and profilers here are switched on in settings and run over the suite on purpose, occasionally, because they are slow.

## Where we stopped
<!-- bite: 6f68aafe-1ffc-4c57-b274-4e7ff2b0ac78 -->

The `LoadState` snippet from [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] is the thread so far, reached by name; this lesson adds standalone fragments of its own — the Swift Testing fragment, the expanded test file in Step 1, the `Package.swift` manifest shape, and the debugger, sanitizer, Instruments and toolchain lists. No cumulative project folder was invented for them. The expanded test file spells out its own sample user, input, doubling function and repository stub, but it is still a test-file fragment: it needs a test target and a runner on your machine, and nothing here was run. Counts are what each fragment should check, modelled in `scripts/diagrams/swift_course.py`.

## Terms used in this lesson
<!-- bite: 919e11e2-a569-49da-bb58-241147b571dc -->

1. **Swift Testing**: The newer test framework, introduced in 2024, whose tests are plain functions marked `@Test`.
2. **`#expect`**: The expectation check in Swift Testing. On failure it shows the actual values being compared.
3. **Parameterised test**: One test written once and run once per argument in a list, as with the doubling example below.
4. **XCTest**: The older test framework. It is still required for UI tests and performance tests, and existing codebases use it.

## Terms used in this lesson: targets and tools
<!-- bite: 56559f02-7c18-42f5-b97e-f92264ad33a7 -->

5. **Test target**: The package target holding test files. Swift Testing and XCTest tests can work in the same target.
6. **Sanitizer**: A diagnostic mode switched on for a scheme run, such as Thread Sanitizer for data races, so the runtime reports problems a normal run survives silently.
7. **Instruments**: Apple's profiler. Its templates record where time, memory, launch time and energy go during a run.
8. **Coverage**: The share of code a test run exercised, known only from an actual run over a stated target. This lesson claims no coverage number.

## Swift Testing — the new framework
<!-- bite: 5971d44e-3a91-4150-a94a-ae6e3c65c75f -->

Introduced 2024, and it's a genuine improvement:

```swift
import Testing

@Test func userParsesCorrectly() throws {
    let user = try JSONDecoder().decode(User.self, from: sampleJSON)
    #expect(user.name == "Ada")
    #expect(user.tags.count == 3)
}

@Test(arguments: [1, 2, 3, 100])
func doublingIsPositive(_ n: Int) {
    #expect(double(n) > 0)                    // runs once per argument
}

@Test func fetchThrowsOnMissing() async {
    await #expect(throws: NetworkError.notFound) {
        try await repo.fetch(id: "nope")
    }
}
```

## Swift Testing: better than XCTest
<!-- bite: 0948a402-e4ab-480f-853e-8c2645faa375 -->

**What's better than XCTest:** `#expect` shows the actual values on failure (no more `XCTAssertEqual` guessing), parameterised tests are one line, `async` works naturally, tests run in parallel by default, and no `XCTestCase` subclassing.

**XCTest is still required** for UI tests and performance tests, and it's what existing codebases use. **Both work in the same target.**

Modelled as a count, those advantages are $5$ as listed — actual values shown, parameterised in one line, `async` naturally, parallel by default, no `XCTestCase` subclassing.

## Swift Testing: the checks counted
<!-- bite: c85ce1fd-cbb6-4601-8bd0-9f27e363f63c -->

This fragment leans on a `User`, a `sampleJSON` value, a `double` function and a `repo` defined elsewhere, so it stays a labelled fragment. Modelled over its own spellings, the counts are these. The parameterised test takes $4$ arguments — $1$, $2$, $3$ and $100$ — and `double` of each modelled argument is positive, $4$ positive cases out of $4$. The parse test carries $2$ expects: the name is `Ada`, and the tags count is $3$. The fetch test carries $1$ throws expectation, for the stated `notFound` case. Together that is $2 + 4 + 1 = 7$ modelled checks in the fragment — an expected count in the model, not a test run.

## Step 1: predict seven modelled checks
<!-- bite: f5bde710-cb69-4e79-bc3e-741101ea0f10 -->

The fragment above leans on names defined elsewhere. Write the same three tests as a labelled test file with its own minimal definitions spelled out, and predict the modelled counts before you look at the code: how many parameterised cases, how many parse expects, how many throws expects, and how many modelled checks in all:

## Step 1: the test file definitions (fragment)
<!-- bite: d9e98517-8564-4b22-884f-60624ac50852 -->

The test file starts with the names the original fragment leaned on, spelled out as a labelled fragment:

```swift
import Foundation
import Testing
struct User: Codable {
    let name: String
    let tags: [String]
}
let sampleJSON = Data("{\"name\":\"Ada\",\"tags\":[\"a\",\"b\",\"c\"]}".utf8)
func double(_ n: Int) -> Int { n * 2 }
enum NetworkError: Error { case notFound, serverError }
struct Repo {
    func fetch(id: String) async throws -> String {
        throw NetworkError.notFound
    }
}
let repo = Repo()
```

## Step 1: the tests in the file (fragment)
<!-- bite: 99abd52c-d82e-4dbe-b54f-4daa0fc0a290 -->

```swift
@Test func userParsesCorrectly() throws {
    let user = try JSONDecoder().decode(User.self, from: sampleJSON)
    #expect(user.name == "Ada")
    #expect(user.tags.count == 3)
}

@Test(arguments: [1, 2, 3, 100])
func doublingIsPositive(_ n: Int) {
    #expect(double(n) > 0)
}

@Test func fetchThrowsOnMissing() async {
    await #expect(throws: NetworkError.notFound) {
        try await repo.fetch(id: "nope")
    }
}
```

**Done when**, on your machine, a run of this test target reports the modelled counts — $4$ cases, $2$ parse expects, $1$ throws expect, $7$ in all. This fragment is written-not-run here, and changing one expected name should fail exactly one parse expect.

## What to actually test
<!-- bite: 7c90f05f-7b65-419b-819d-cb6ca11a501b -->

Mobile testing has an awkward cost curve, so aim deliberately:

- **View models — heavily.** Pure logic with a fake repository, milliseconds to run, and where your actual business rules live. **This is where the value is** → [[mobile/05-state-and-architecture|architecture]]
- **Repositories** — caching, merging, conflict handling
- **Parsing** — feed it real API responses, including malformed ones
- **A few UI tests** for critical flows only. They're slow and flaky; comprehensive UI testing is a trap
- **Snapshot tests** catch visual regressions cheaply (swift-snapshot-testing)

**Make dependencies injectable** — a protocol for the repository, a fake in tests. That's the whole reason for the protocol.

## What to actually test: five aims counted
<!-- bite: 2f9bacb8-25b6-45f1-9362-300ac57e88ca -->

Counted as listed, $5$ aims: view models heavily, repositories, parsing, a few UI tests for critical flows only, and snapshot tests. The ordering is the lesson: view-model logic with a fake repository is pure, fast to run, and where the business rules live — the notes put the value there, and call comprehensive UI testing a trap because UI tests are slow and flaky and cover the layer least likely to hold the bug. Injectable dependencies are what make the cheap tests possible: a protocol for the repository, a fake conforming to it in tests, which is the whole reason for the protocol. The millisecond figure and the `swift-snapshot-testing` spelling are the notes' claims at the originals' depth, labelled reference here — no timing and no snapshot run is claimed from this lesson's machine.

## Debugging
<!-- bite: 9ad4ea6c-d2d7-43cb-ba10-1c1febeb7dce -->

```text
po expression          # print object
p expression           # print value
bt                     # backtrace
v                      # variables (faster than po in recent LLDB)
```

**Breakpoint tricks worth knowing:**

- **Symbolic breakpoints** on `UIViewAlertForUnsatisfiableConstraints` catch Auto Layout problems at the moment they occur
- **An exception breakpoint** stops at the throw rather than in a useless stack frame. **Add this to every project** — it's the single most useful debugger setting
- **Conditional breakpoints** with a condition beat stepping through 500 iterations

## Debugging: commands and tricks counted
<!-- bite: 69645d17-1000-4200-b22e-9eba779fb61b -->

Counted as listed, $4$ printed commands — `po`, `p`, `bt` and `v` — inside a text fence, so the debugger spellings and its name are a labelled fragment at the originals' depth, not a session run here. The $3$ breakpoint tricks are counted too: symbolic breakpoints on the named Auto Layout symbol catch the problem at the moment it occurs; an exception breakpoint stops at the throw instead of a useless stack frame, and the notes say to add it to every project as the single most useful debugger setting; and a conditional breakpoint beats stepping through the $500$ iterations of the notes' example. That $500$ is the example's stated figure, kept as written — a shape for when a condition beats stepping, not a measurement from this machine.

## The sanitizers — turn these on
<!-- bite: 0c570cbc-709f-4ed9-888b-f8374314c34b -->

In the scheme's diagnostics settings:

- **Address Sanitizer** — memory errors
- **Thread Sanitizer** — **data races.** Genuinely finds bugs you'd never reproduce otherwise
- **Main Thread Checker** — on by default, catches UI updates off the main thread
- **Malloc Scribble / Zombie Objects** — use-after-free

**Run your test suite under Thread Sanitizer occasionally.** It's slow, and it finds real things.

## The sanitizers: four counted
<!-- bite: 28cd452c-4a8e-42bc-b105-f25b19aed4bd -->

Counted as listed, $4$ bullets: Address Sanitizer for memory errors; Thread Sanitizer for data races, which the notes say genuinely finds bugs you would never reproduce otherwise; Main Thread Checker, on by default, catching UI updates off the main thread; and Malloc Scribble with Zombie Objects for use-after-free. These are scheme diagnostic settings named as labelled reference at the originals' depth — no sanitizer run happened on the authoring machine, and no sanitizer finding is claimed. The standing advice kept whole is to run the test suite under Thread Sanitizer occasionally: it is slow, and it finds real things, including the race shapes [[languages/08-swift/10-concurrency-and-actors|lesson 10]] taught the compiler to reject.

## Instruments
<!-- bite: 0b3ffc4c-aa93-45b2-a114-cf667e5e4c72 -->

The profiler, and the templates that matter → [[mobile/11-performance-and-battery|performance]]:

- **Time Profiler** — where CPU goes
- **Allocations** / **Leaks** — memory growth
- **App Launch** — cold start breakdown
- **Energy Log** — battery impact

**And the Memory Graph Debugger** (the icon in the debug bar) for retain cycles → [[languages/08-swift/03-memory-and-arc|ARC]].

## Instruments: templates counted
<!-- bite: 70c2305d-72e3-41a6-ab58-c893fc2d6cd2 -->

Counted as listed, $4$ template bullets: Time Profiler for where CPU time goes; Allocations and Leaks for memory growth; App Launch for the cold-start breakdown; and Energy Log for battery impact. The Memory Graph Debugger is named separately, for retain cycles from [[languages/08-swift/03-memory-and-arc|lesson 03]]. Instruments templates are labelled Xcode reference shapes at the originals' depth: this lesson captures no profile and claims no timing from one. Their role in the subject is the one [[languages/08-swift/12-interop-and-performance|lesson 12]] will need — when a speed question arises, the answer comes from a profile on a release build, not from a guess. Until such a run exists on your machine, the template names and what each one records are the lesson.

## The test target and Package.swift
<!-- bite: 511764ff-f182-431f-b1e3-e683d7e69cfa -->

A test file needs a target to live in. The manifest shape below is a labelled fragment at the originals' depth — the tools-version line and the exact `Package` spelling are checked on your toolchain, not run here:

```swift
import PackageDescription

let package = Package(
    name: "Feed",
    targets: [
        .target(name: "Feed"),
        .testTarget(name: "FeedTests", dependencies: ["Feed"])
    ]
)
```

## The test target: two targets modelled
<!-- bite: f27b0112-c9e8-4e98-90bc-677789b70f3c -->

Modelled as a layout shape, $2$ targets: one source target, `Feed`, holding the code under test, and one test target, `FeedTests`, depending on it and holding the test files — `Sources/Feed` and `Tests/FeedTests` as the two modelled locations. This is the same-target point from the Swift Testing section in layout form: Swift Testing tests and XCTest tests both work in that one test target, with XCTest still required for UI and performance tests. The manifest fragment above leans on the package tooling of your toolchain, so its spelling stays labelled and no package was resolved or built on the authoring machine. What the model asserts is only the count and the dependency direction: $2$ targets, test depending on source.

## Coverage, honestly
<!-- bite: 9bd415a9-c804-42f0-8cda-d7fbd7ffb8a1 -->

This lesson claims no coverage percentage, and the model asserts none. Coverage is a number a real test run produces over a stated target, with stated inclusions — lines or branches exercised out of lines or branches present — and no run happened here to produce one. So the honest statement is the shape only: a coverage figure needs a run, a target, and a denominator, and quoting one from a fragment would invent all three. When you run the Step 1 test file on your machine, whatever coverage your tooling then reports is your run's number, recorded with the command that produced it — not a figure carried by this lesson.

## The rest of the toolchain
<!-- bite: 353bc970-86e3-4c18-9441-130bb9f79ad5 -->

```bash
swift-format --in-place --recursive Sources/
swiftlint
```

- **SwiftLint** — the de facto linter. Configure it once, run it in CI
- **swift-format** — Apple's formatter
- **fastlane** — build, sign, screenshot, upload → [[mobile/13-release-and-distribution|release]]
- **Periphery** — finds unused code, which is surprisingly effective on an older project

## The rest of the toolchain: four tools counted
<!-- bite: 8cd2e73e-d284-4dcf-8a44-fa8a41d60b55 -->

Counted as listed, $4$ tools: SwiftLint, the de facto linter, configured once and run in CI; `swift-format`, Apple's formatter, shown with its recursive in-place command; fastlane, for build, sign, screenshot and upload; and Periphery, which finds unused code and is surprisingly effective on an older project. The $2$ command lines — the formatter over `Sources/` and the linter — are labelled fragments at the originals' depth: no formatter or linter was run on the authoring machine, and no lint finding is claimed. Their place in the lesson is the standing setup: configure each once, then let CI run it, rather than re-deciding the rules per commit.

## The Xcode problems everyone hits
<!-- bite: 8ffbcf31-5034-492f-9180-af4143b7d110 -->

Worth knowing the rituals, because you'll need them:

- **"Unable to type-check this expression in reasonable time"** — a SwiftUI view or a long expression chain. **Break it into smaller subexpressions with explicit types.** The error never points at the real problem
- **Previews crash or won't build** — Clean Build Folder (⇧⌘K), restart Xcode. Genuinely the fix, frustratingly
- **Package resolution stuck** — File → Packages → Reset Package Caches
- **Signing errors** — usually a mismatch between bundle ID, capabilities and profile → [[mobile/frameworks/ios/index|iOS]]
- **Derived data corruption** — delete `~/Library/Developer/Xcode/DerivedData`

**These aren't your fault**, and knowing the rituals saves hours of assuming they are.

## Xcode rituals: five counted
<!-- bite: 1e66a3c9-09a1-4b00-a780-dc3771917df0 -->

Counted as listed, $5$ problems with their rituals. The type-check timeout on a SwiftUI view or long expression chain: break it into smaller subexpressions with explicit types, because the error never points at the real problem. Previews crashing or not building: Clean Build Folder, then restart Xcode — genuinely the fix, frustratingly. Package resolution stuck: reset the package caches from the menus. Signing errors: usually a mismatch between bundle ID, capabilities and profile. Derived data corruption: delete the DerivedData folder. Xcode spellings and menu names here are labelled fragments at the originals' depth — no Xcode session was run on the authoring machine, and no ritual is claimed as observed. The lesson they teach is the notes' own: these are not your fault, and knowing the rituals saves the hours spent assuming they are.

## Seeing the test target
<!-- bite: e8787d8a-6b52-4d51-8d6c-5cd3415a6f7c -->

One picture for the lesson: the manifest fragment, the two targets, both frameworks in one test target, and the modelled checks:

![Test target and package layout drawn as a labelled fragment shape: a Package manifest names two targets, one Sources Feed target and one Tests FeedTests target, Swift Testing and XCTest work in the same test target, the shown fragment expects seven modelled checks made of four parameterised cases plus two parse expects plus one throws expect, and no coverage number is claimed without a run](images/sw-test-target.svg)

## Key insight
<!-- bite: 78dbd455-34a8-4f12-b452-84abf37bec31 -->

**Swift Testing plus injectable dependencies makes the valuable tests cheap** — view-model logic runs in milliseconds and covers your actual rules. The trap is investing in UI tests, which are slow, flaky, and test the layer least likely to contain a real bug.

## The testing in this lesson
<!-- bite: 8e46f269-57f1-4709-84e5-96a95d3619af -->

1. **The fragment's checks**: $4$ parameterised cases over $[1, 2, 3, 100]$, all positive modelled; $2$ parse expects; $1$ throws expect — $7$ modelled checks in all, none run here.
2. **What to aim at**: $5$ aims counted, view models heavily with an injected fake, a few UI tests only, because comprehensive UI testing is slow, flaky and aimed at the wrong layer.
3. **Diagnostics counted**: $4$ debugger commands, $3$ breakpoint tricks, $4$ sanitizers, $4$ Instruments template bullets — Xcode spellings as labelled fragments.
4. **Layout and honesty**: $2$ SPM targets, test depending on source, both frameworks in the one test target — and no coverage number claimed without a run.

## Worked example 1: the parameterised doubling cases
<!-- bite: 280f7602-8b7f-494e-943f-733ec3be6299 -->

Run the modelled doubling over its four arguments, one case at a time:

1. **Argument $1$.** $1 \times 2 = 2$, and $2 > 0$ holds, so the case's expect is satisfied in the model.
2. **Argument $2$.** $2 \times 2 = 4$, and $4 > 0$ holds.
3. **Argument $3$.** $3 \times 2 = 6$, and $6 > 0$ holds.
4. **Argument $100$.** $100 \times 2 = 200$, and $200 > 0$ holds.

**Answer:** $4$ cases run from the one written test, $4$ modelled positive — the parameterised shape, counted not run.

## Worked example 2: the two parse expects
<!-- bite: 1d93e79d-ae78-4fe9-bc2c-0723e7a1419b -->

Check the sample user against the parse test's two expectations, one at a time:

1. **The name.** The decoded name is `Ada`, and it equals the expected `Ada`, so the first expect holds in the model.
2. **The tags.** The decoded tags list holds $3$ entries, and $3 = 3$, so the count expect holds in the model.

**Answer:** $2$ expects from the one test, both satisfied in the model — and a changed name would flip exactly the first of them, by the `#expect` rule.

## Worked example 3: expecting the thrown error
<!-- bite: 3d382c8f-509c-466f-94ca-9ecfa20a716f -->

Trace the fetch test against its stub repository, one step at a time:

1. **Call the repository.** The call asks for id `nope`, which the stub answers by throwing.
2. **Name the thrown case.** The thrown error is `NetworkError.notFound`.
3. **Compare with the expectation.** The test expects `throws: NetworkError.notFound`, and the modelled error is that case.

**Answer:** $1$ throws expect, satisfied in the model by the matching thrown case — the async shape [[languages/08-swift/10-concurrency-and-actors|lesson 10]] introduced, checked rather than run.

## Worked example 4: the layout and the total of seven
<!-- bite: a0c60196-b0d0-4c9f-96c4-effe7824b9c0 -->

Add up the fragment's modelled checks and set them in their layout, one operation at a time:

1. **Parse expects.** The parse test contributes $2$ checks.
2. **Add the parameterised cases.** $2 + 4 = 6$ modelled checks so far.
3. **Add the throws expect.** $6 + 1 = 7$ modelled checks in all.
4. **Place them.** All $7$ live in the one test target, `FeedTests`, depending on the one source target, `Feed` — $2$ targets in the modelled layout.

**Answer:** $7$ modelled checks in $1$ test target, itself $1$ of $2$ modelled targets — counted in the model, run nowhere here.

## Common pitfalls and traps
<!-- bite: 2b462de6-4653-4bc0-8f76-75247bf35eb8 -->

1. **Investing in comprehensive UI tests.** They are slow and flaky, and they test the layer least likely to contain a real bug. Keep a few UI tests for critical flows, and aim the suite at view-model logic instead.
2. **Hard-wiring the repository.** Without a protocol and a fake, view-model tests need the real thing behind them. Make dependencies injectable — that is the whole reason for the protocol.
3. **Stepping through hundreds of iterations.** A conditional breakpoint with a condition beats stepping through the notes' $500$-iteration example. Reach for the condition before the step button.
4. **Never switching Thread Sanitizer on.** Data races are genuinely found by it and rarely reproduced by eye. Run the suite under it occasionally, accepting that it is slow.
5. **Quoting a coverage number nobody ran.** Coverage needs a run, a target and a denominator. A percentage carried from a fragment invents all three — run it, name the target, then quote it.

## Check your understanding
<!-- bite: 7301a5e9-ee8b-4b14-86ff-45b5b956ab9b -->

Try each one before you open the answer.

1. <!-- q: exact id="c5dd7562" answer="4" -->
   A parameterised test is written with the arguments `[1, 2, 3, 100]` and runs once per argument. How many cases should that one written test run?

   <details><summary>Answer</summary>

   $4$ cases — one per argument in the list, as Worked example 1 traces.

   </details>

2. <!-- q: exact id="5715c86f" answer="7" -->
   A test file fragment holds $2$ parse expects, $4$ parameterised cases and $1$ throws expect. How many modelled checks is that in all?

   <details><summary>Answer</summary>

   $7$ modelled checks — $2 + 4 = 6$, then $6 + 1 = 7$, the total from Worked example 4.

   </details>

3. <!-- q: gap id="9d5ce53e" answers="values" -->
   On failure, `#expect` shows the actual ___ being compared, where the older assertion left you guessing.

   <details><summary>Answer</summary>

   Values. Showing the actual values on failure is the first advantage the notes list over XCTest.

   </details>

4. <!-- q: mcq id="30be339a" -->
   Which test types still require XCTest, in this lesson's account?

   - [ ] Parameterised unit tests in one line
   - [x] UI tests and performance tests
   - [ ] Async tests of a view model

   <details><summary>Answer</summary>

   UI tests and performance tests. XCTest is still required for those, existing codebases use it, and both frameworks work in the same target.

   </details>

5. <!-- q: open id="346eab75" -->
   Why do the notes aim the heavy testing at view models, backed by a fake repository?

   <details><summary>Answer</summary>

   Model answer: view models hold the actual business rules as pure logic, so with an injected fake repository they run fast and cover the rules directly. That is where the value is — UI tests are slow, flaky, and aimed at the layer least likely to hold a bug.

   </details>

6. <!-- q: exact id="3613447a" answer="4" -->
   The sanitizer list names Address Sanitizer, Thread Sanitizer, Main Thread Checker, and Malloc Scribble with Zombie Objects. How many bullets is that list?

   <details><summary>Answer</summary>

   $4$ bullets — memory errors, data races, off-main UI updates, and use-after-free, as listed.

   </details>

## Check your understanding: worked problems
<!-- bite: c44441ca-b28b-4886-970a-18b72de0498b -->

1. <!-- q: exact id="2412fc0a" answer="2" -->
   A parameterised doubling test is modelled over the fresh arguments `[5, -1, 0, 7]`, checking `double(n) > 0` each time. How many of the four modelled cases should pass?

   <details><summary>Answer</summary>

   $2$ pass — $5$ and $7$ double to positive values, while $-1$ doubles to a negative and $0$ doubles to $0$, neither greater than $0$.

   </details>

2. <!-- q: exact id="58a577f7" answer="1" -->
   A parse test expects the name `Ada` and a tags count of $3$. The modelled decoded user has name `Ada` but only $2$ tags, `["a", "b"]`. How many of its $2$ expects should pass?

   <details><summary>Answer</summary>

   $1$ of $2$ — the name expect holds, and the count expect fails because $2 \ne 3$.

   </details>

3. <!-- q: mcq id="fe26c9d4" -->
   A suite survives every ordinary run, and you want a diagnostic that genuinely finds data races you cannot reproduce. Which setting from this lesson do you switch on for an occasional run?

   - [ ] Main Thread Checker
   - [x] Thread Sanitizer
   - [ ] The Memory Graph Debugger

   <details><summary>Answer</summary>

   Thread Sanitizer. It is slow, so it is run occasionally, and it finds data races a normal run survives silently.

   </details>

4. <!-- q: open id="4a8f5ae4" -->
   A package is modelled with one source target and one test target that depends on it, and both test frameworks must live somewhere. Predict how many targets that package has, where the Swift Testing and XCTest tests go, and whether a coverage percentage can be quoted for it from this lesson.

   <details><summary>Answer</summary>

   Model answer: $2$ targets in all; both frameworks' tests go in the one test target, since both work in the same target; and no coverage percentage can be quoted, because coverage needs an actual run over a stated target — none is claimed here.

   </details>

## Practice — independent task
<!-- bite: de915945-1021-43ca-83b0-c63551d80f43 -->

1. Put the Step 1 test file in a test target on your own machine. Before running it, write down the modelled counts — $4$ cases, $2$ parse expects, $1$ throws expect — then run and compare.
2. Change one expected name in the parse test on paper. Predict which expect fails and what `#expect` should show, then run and compare.

**Done when** both predictions match what your run reports — the $7$ modelled checks accounted for, and exactly the one changed expect failing with its actual values shown — and you can say which target holds the tests and why no coverage figure travels with the fragment.

## Tradeoffs, limits and extensions
<!-- bite: 4d17d081-4e8c-465c-8688-c32ca3a8e92a -->

The bargain is stated in the original notes and kept whole: Swift Testing plus injectable dependencies makes the valuable tests cheap, because view-model logic with a fake repository covers the actual rules, while comprehensive UI testing is a trap of slow, flaky tests aimed at the layer least likely to hold the bug. Around that bargain sit the honest limits of the tools themselves. The sanitizers and Instruments templates are powerful precisely because they are switched on for deliberate runs — Thread Sanitizer occasionally rather than always, profilers over a release build — and neither was run on the authoring machine, so their names and jobs are labelled reference here. The Xcode rituals are the other standing cost: five named frustrations with five named resets, kept as knowledge rather than blame. And coverage stays a run's output, not a lesson's claim: until a run over a stated target exists, no percentage is quoted.

## Before moving on
<!-- bite: c80e816c-3507-468b-8b49-0b196c772151 -->

Behaviour now has checks around it — cheap logic tests where the rules live, diagnostics for the races compilation cannot see, and no coverage number invented along the way. One bill still arrives unexplained: why one call style costs more than another, and where a program's speed actually goes when it crosses into older code. That is the next lesson's whole subject.

**Next:** [[languages/08-swift/12-interop-and-performance|12 — Interop and Performance]]. Objective-C and C interop, existential boxing, and where Swift's costs actually are.

## Related
<!-- bite: e49311c1-fa83-4c83-b3af-5dc9a5d12441 -->
- [[mobile/05-state-and-architecture|architecture]] — what makes code testable
- [[languages/08-swift/10-concurrency-and-actors|concurrency]] — Thread Sanitizer's target
- [[mobile/13-release-and-distribution|release]] — CI and fastlane

## About this lesson
<!-- bite: 60e5d3f0-5a93-4a78-8322-8056f8ad5d50 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the Step 1 test file and every count above are what they should check, modelled in `scripts/diagrams/swift_course.py` (the four arguments $[1, 2, 3, 100]$ doubling positive $4$ times; $2$ parse expects over the name `Ada` and $3$ tags; $1$ throws expect for `notFound`; $7$ modelled checks in all; $5$ listed advantages, $5$ test aims, $4$ debugger commands, $3$ breakpoint tricks, $4$ sanitizers, $4$ Instruments bullets, $4$ toolchain tools and $5$ Xcode rituals counted; $2$ SPM targets in the labelled manifest fragment) — asserted there before drawing, not observed test behaviour. Swift Testing, XCTest, SPM, Xcode, Instruments, sanitizer and linter spellings, the millisecond claim and the snapshot-testing name stay labelled reference or fragments at the originals' depth, and no coverage number is claimed anywhere in the lesson. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/06-error-handling|lesson 06]]–[[languages/08-swift/09-codable-and-json|lesson 09]]'s risks, ahead of any coverage fixture.
- **Level:** Intermediate. Part of [[languages/08-swift/index|Swift]]: Swift Testing, what is worth testing, the sanitizers, and the Xcode rituals that are not your fault. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 11 notes and subject page (reference, Aug 2026).
