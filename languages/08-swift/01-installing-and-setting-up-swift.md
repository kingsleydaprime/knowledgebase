---
id: b8db9ba2-9797-403c-b7e2-88d8622b1da4
---

# Installing and Setting Up Swift

**Setting up Swift means installing the Swift toolchain (through Xcode on a Mac, or the swift.org installer on Linux and Windows), running a first file with the `swift` command, and opening your work in an editor that understands Swift, so every later lesson runs the same way on your machine.**

## Before you start
<!-- bite: 140e99e6-2ea0-4519-9425-958994525314 -->

You should already be able to write a small program with variables, choices, loops and functions, and run a command in a terminal. [[programming-fundamentals/index|Programming Fundamentals]] covers those shared ideas if they still feel shaky; [[languages/08-swift/00-introduction|00 — Introduction to Swift]] said what Swift is for. No Swift is assumed yet: step 1 checks what your machine already has before anything gets installed.

After this lesson you will be able to:

1. Install Swift on macOS, Linux or Windows, and record the version you got.
2. Say which jobs any machine can do with Swift, and which need a Mac with Xcode.
3. Run a Swift file with `swift`, and build, test and run a package with Swift Package Manager.
4. Read a labelled-argument call the way Swift writes it.

## What Swift is
<!-- bite: f9ddb716-8b36-4d80-afac-b87606c4db0e -->

What language do iPhone apps speak? Mostly Swift: Apple's replacement for Objective-C, released in 2014 and open-sourced in 2015. It is compiled, statically typed and memory-safe, with optionals, value types, generics, protocols and structured concurrency. Its design goal shows everywhere: **safe by making unsafety explicit** — you cannot accidentally use a missing value, and you cannot accidentally overflow an integer.

It is the only first-class way to build for iOS, macOS, watchOS, visionOS and tvOS. Swift also runs on Linux and Windows for servers and command-line tools, but there it is a small player beside Go and Rust. What you install in this lesson is the **toolchain**: the compiler, the `swift` command, and Swift Package Manager.

## Think of it like this
<!-- bite: a6951116-b917-4dcf-9240-a96e80b6400d -->

Think of Swift as a well-kept workshop inside one company's building. The benches, the labelled drawers and the tool wall are all laid out by the same owner, and every risky tool sits in a rack with its name written large: you pick it up on purpose, where everyone can see you pick it up. Building for iPhone, iPad and Mac is walking into that workshop; the tools in it are the best in their trade.

**Where the analogy stops working.** A workshop door opens both ways. Swift's door opens mainly one way: outside Apple's building, the same tools work for server and command-line jobs, but the flagship machines — the iOS Simulator, the signing tools, the app-submit desk — exist only inside, on a Mac.

## Where we stopped
<!-- bite: 8dc8f2c8-57f9-4405-8e32-3fb60c2ad723 -->

Nothing exists yet, and maybe no Swift either. By the end of this lesson, a folder called `swift-course/` will hold `profile.swift`, your first program, and a small package called `menu` that Swift Package Manager builds, tests and runs. The early lessons are standalone snippets: each one is a file you save in `swift-course/` and run with `swift <file>.swift`.

## Terms used in this lesson
<!-- bite: fb7bf667-e18d-42ba-a73a-943a40349438 -->

1. **Toolchain**: The compiler, the `swift` command and Swift Package Manager, installed together as one version.
2. **Xcode**: Apple's development environment, on macOS only. It contains a Swift toolchain and the iOS SDKs; you need it to build, sign and submit iPhone apps.
3. **SDK (software development kit)**: The platform libraries a build links against. Apple's SDKs ship with Xcode, which is why they are not on a Linux or Windows machine.
4. **Swift Package Manager (SPM)**: The tool that creates, builds, tests and fetches dependencies for packages. Its manifest, `Package.swift`, is itself Swift code.
5. **Optional**: A type that says a value may be absent, written with a question mark — `String?` means a string or nothing. [[languages/08-swift/02-values-references-and-optionals|Lesson 02]] is devoted to it.
6. **Argument label**: The name written before a value in a call, such as `at:` in `list.remove(at: 3)`. In Swift, labels are part of the function's name.

## Step 1: Install Swift
<!-- bite: 57bd8f61-e10d-467a-b2ae-5f57c46dc080 -->

First check, do not assume: run `swift --version`. If it prints a version, go straight to step 2. Otherwise:

- **macOS:** for these lessons, `xcode-select --install` is enough: it brings the command-line toolchain. For iPhone apps, install **Xcode** from the Mac App Store instead (a large download), open it once to accept the licence, and it brings the same toolchain plus the iOS SDKs and Simulator.
- **Linux:** install with **swiftly**, the official installer from [swift.org/install](https://www.swift.org/install/):

```bash
curl -O https://download.swift.org/swiftly/linux/swiftly-$(uname -m).tar.gz
tar zxf swiftly-$(uname -m).tar.gz
./swiftly init
```

  It installs the latest release and tells you the one line to add to your shell; the swift.org page lists the system packages your distribution needs first.
- **Windows:** follow [swift.org/install/windows](https://www.swift.org/install/windows/): it installs Visual Studio's C++ build tools, then `winget install --id Swift.Toolchain -e`. Or use WSL and the Linux route.

Open a **new** terminal afterwards and run `swift --version` again.

**Done when** a new terminal prints a version for `swift --version`.

## Step 2: Record your version, and what each version brought
<!-- bite: 0680ca18-18d1-49bd-b0d9-2ab82b40db96 -->

```bash
swift --version
```

Write the version line down: later claims about what compiles are claims about *that* toolchain. Swift moves fast:

| Version | Brought |
|---|---|
| 1.0 (2014) | the language, alongside Objective-C |
| 2.0 (2015) | `throws`/`try` error handling, `guard`; open source that December |
| 4 (2017) | `Codable` for JSON and other formats |
| 5.0 (2019) | a stable binary interface on Apple platforms |
| 5.5 (2021) | `async`/`await` and actors |
| 6.0 (2024) | **strict concurrency checking**: data races become compile errors |

Swift 6's checking is the largest change since the language settled, and moving an old codebase onto it is real work → [[languages/08-swift/10-concurrency-and-actors|concurrency]].

**Done when** your version line is written down and you can name the version that turned data races into compile errors.

## Step 3: Set up your editor
<!-- bite: 9900bb2d-1109-4ba5-a006-1a019291041a -->

For iPhone apps on a Mac, the editor is **Xcode**: there is no alternative for building, signing and submitting. For these lessons on any machine, use [VS Code](https://code.visualstudio.com):

1. Install VS Code, open the Extensions view (`Ctrl+Shift+X`, macOS `Cmd+Shift+X`), and install **Swift**, the official extension from the Swift project. It uses the toolchain you just installed.
2. Open the `swift-course/` folder from step 4 once it exists: **File → Open Folder…** (or `code .` from inside it).

A short tour:

- **Explorer** (left): your files.
- **Problems** (`Ctrl+Shift+M`): compiler errors and warnings as you type.
- **Terminal** (`` Ctrl+` ``): opens inside `swift-course/`, where every command in this lesson runs.
- **Package Dependencies** (in Explorer, once a package exists): what SPM fetched.

**Done when** VS Code has `swift-course/` open and the integrated terminal starts there.

## Step 4: Run your first file
<!-- bite: 8f200169-c832-4429-8463-0531a34ce4d9 -->

```bash
mkdir swift-course && cd swift-course
```

Save this as `profile.swift`:

```swift
struct UserProfile { let name: String }
let maximumRetryCount = 3
let profile = UserProfile(name: "Ada")
print("\(profile.name) \(maximumRetryCount)")
```

```bash
swift profile.swift
```

`swift` with a file name compiles that one file and runs it straight away. Predict the line before running: the profile carries `Ada`, the constant carries 3, and `\( … )` puts each value into the string.

**Done when** the program should print `Ada 3`.

## Step 5: Make a package with Swift Package Manager
<!-- bite: 71b6730c-258c-4ceb-af99-3972cec1dc77 -->

Single files are fine for snippets; real Swift lives in **packages**. Still in `swift-course/`:

```bash
mkdir menu && cd menu
swift package init --type executable
swift run
swift build            # build only
swift test             # run the tests (none yet)
```

`swift package init` writes `Package.swift` and a `Sources/` folder with `main.swift`, which prints `Hello, world!`; `swift run` builds it and runs it. The manifest is Swift code, and a dependency is one line in it:

```swift
dependencies: [
    .package(url: "https://github.com/apple/swift-argument-parser", from: "1.3.0")
]
```

CocoaPods and Carthage appear in older Apple projects; **use SPM for anything new**. [[languages/08-swift/01-installing-and-setting-up-swift|Lesson 01]]–[[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] add no dependencies.

**Done when** `swift run` inside `menu/` should print `Hello, world!`.

## Style: labels are part of the name
<!-- bite: 06552b7c-2c4a-4acb-8097-9b9869884d20 -->

```swift
struct UserProfile { }          // UpperCamelCase for types
let maximumRetryCount = 3       // lowerCamelCase for everything else
func fetchUser(withID id: String) async throws -> User { }
```

**Swift's API design guidelines are unusually opinionated**, and the ecosystem follows them. Method names read as phrases at the call site — `list.remove(at: 3)`, not `list.removeAt(3)`. `fetchUser(withID id: String)` has two names for one parameter: `withID` is what the caller writes, `id` is what the function body uses. So a call reads as a sentence, and a missing or wrong label is a compile error, not a wrong guess at runtime. `swift-format` and SwiftLint are the standard formatting tools.

## Worked example 1: which machine can do this job?
<!-- bite: 8307ed3c-ec0b-469a-9e03-7ef4d0d675e8 -->

Three jobs land on the same desk. Decide each one from what each machine has:

1. "Build and test a plain Swift package on a Linux server." — **Any machine with the toolchain.** `swift build` and `swift test` are package commands, and Linux is well supported for them.
2. "Build an iPhone app and submit it." — **A Mac with Xcode, only.** The iOS SDKs, signing and submitting all live there.
3. "Run a command-line tool on Windows." — **Any machine with the toolchain.** Only the iOS build is walled off.

![The Swift toolchain map: Xcode on macOS builds signs and submits iOS apps because there is no alternative for iOS, Swift Package Manager resolves dependencies from a Package.swift manifest written in Swift, the swift build swift test and swift run commands handle plain packages, and the Linux and Windows toolchain does server and command line work but cannot build iOS apps because Apple SDKs and Xcode are missing](images/sw-toolchain.svg)

**Answer:** package and command-line work travels; the iOS build does not.

## Worked example 2: reading a labelled call
<!-- bite: 7c09f017-ad74-4822-bc46-3f41492b6381 -->

Read the labels as the sentence:

1. `list.remove(at: 3)` — the label `at:` says what the 3 is: the position to remove from.
2. `fetchUser(withID: "u1")` — the label `withID:` says what the string is, and the function still receives it as `id` inside.
3. `UserProfile(name: "Ada")` from step 4 — the label `name:` at construction names the field it fills.

**Answer:** in Swift the call site is part of the API, so reading labels is reading the sentence the author meant.

## Worked example 3: the deployment target is a decision
<!-- bite: a74775b8-777d-4140-9335-630177f007f3 -->

An iPhone app sets the oldest iOS version it supports. Three modern Apple APIs — `@Observable`, SwiftData and `NavigationStack` — all require **iOS 17**.

1. Known: the app wants `@Observable`. Requirement: iOS 17.
2. So the deployment target must be iOS 17 or later.
3. So every user on iOS 16 or older can no longer install updates.

**Answer:** adopting any one of the three is a product decision about who your users are, made on purpose and written down, the same way you recorded `swift --version`.

## The Swift in this lesson
<!-- bite: 4d27c755-6775-419c-9d85-761408616008 -->

1. **`swift --version`**: The check-and-record habit.
2. **`swift file.swift`**: Compile one file and run it — how the early lessons' snippets run.
3. **`swift package init --type executable`, `swift run`, `swift build`, `swift test`**: Swift Package Manager's whole life of a package.
4. **`struct`, `let`, `print("\( … )")`**: A type, a constant, and a value put into a string.
5. **Argument labels**: `remove(at: 3)` — the label is part of the name.

## Common pitfalls and traps
<!-- bite: 5198ac12-af9e-40ac-be8b-e1fa20682e95 -->

1. **Expecting Linux or Windows to build an iPhone app.** The toolchain travels; the iOS SDKs and Xcode do not.
2. **Downloading all of Xcode when you only need the compiler.** On a Mac, `xcode-select --install` is enough for these lessons; Xcode is for app work.
3. **Installing Swift from an old distribution package on Linux.** Use swiftly, which installs and updates the official releases.
4. **Reading calls by position alone.** `remove(at: 3)` carries its meaning in the label. Skipping labels is skipping half the sentence.
5. **Learning Swift as a general-purpose escape.** Outside Apple platforms the ecosystem is small. Learn it to ship on Apple platforms and the bargain is a good one.

## Check your understanding
<!-- bite: 7672cef9-a747-4987-ab3e-8c73eba9bc22 -->

Try each one before you open the answer.

1. <!-- q: mcq id="67c787b9" -->
   A developer wants the first-class language for a new iPhone app. Which choice fits, and why?

   - [x] Swift, because it is Apple's language for iPhone apps and missing values are handled explicitly
   - [ ] Kotlin, because it is the recommended language for Android apps
   - [ ] Go, because its server ecosystem is the largest

   <details><summary>Answer</summary>

   Swift. It is the only first-class way onto iOS, and its design goal is safe by making unsafety explicit.

   </details>

2. <!-- q: exact id="f42ed173" answer="6" accept="6.0|Swift 6" -->
   Which Swift version made data races compile errors through strict concurrency checking?

   <details><summary>Answer</summary>

   Swift 6, in 2024. Moving an existing codebase onto its checking is real work, which [[languages/08-swift/10-concurrency-and-actors|lesson 10]] covers.

   </details>

3. <!-- q: gap id="e38f2d14" answers="Xcode" -->
   The development environment on macOS that builds, signs and submits iPhone apps — with no alternative — is ___.

   <details><summary>Answer</summary>

   Xcode. It lives on macOS, which is why the iOS build is walled to that machine.

   </details>

4. <!-- q: mcq id="0c29cb67" -->
   You are on Ubuntu and `swift --version` says "command not found". What does this lesson install?

   - [ ] Xcode, from the Mac App Store
   - [x] The official toolchain through swiftly, from swift.org
   - [ ] Nothing: Swift does not run on Linux

   <details><summary>Answer</summary>

   swiftly, the official installer, which puts the latest release on your path. Swift runs well on Linux for packages and command-line tools; only iPhone apps need a Mac.

   </details>

5. <!-- q: open id="baccf393" -->
   Why does `list.remove(at: 3)` read better than `list.removeAt(3)`, in Swift's own habit?

   <details><summary>Answer</summary>

   Model answer: argument labels are part of the name, so the call site reads as a phrase — remove at position 3 — and the API guidelines make method names read that way throughout the ecosystem. The label carries the meaning the glued-together name used to hide.

   </details>

6. <!-- q: exact id="39a2324b" answer="swift profile.swift" -->
   Which command compiles `profile.swift` and runs it straight away?

   <details><summary>Answer</summary>

   `swift profile.swift`. For a package, `swift run` does the same job from inside the package folder.

   </details>

## Check your understanding: worked problems
<!-- bite: 5ec03e24-2804-4471-9377-7e896997f3c4 -->

1. <!-- q: exact id="154672c9" answer="Ada 3" accept="Ada3" -->
   The profile snippet sets the name to `Ada` and `maximumRetryCount` to 3, then prints both with a space between. What should it print?

   <details><summary>Answer</summary>

   `Ada 3` — the profile's name and the constant.

   </details>

2. <!-- q: exact id="8734aa62" answer="17" accept="iOS 17" -->
   An app adopts SwiftData. What is the oldest iOS version it can support?

   <details><summary>Answer</summary>

   iOS 17. SwiftData, `@Observable` and `NavigationStack` all require it, so adopting any of them drops users on iOS 16 and older.

   </details>

3. <!-- q: mcq id="5f12c13a" -->
   A Linux server must build and test a plain Swift package, with no iPhone app involved. Which commands fit?

   - [x] `swift build` and `swift test` from the plain toolchain
   - [ ] `xcodebuild` against the iPhone Simulator
   - [ ] Nothing — Swift cannot build anywhere but a Mac

   <details><summary>Answer</summary>

   The plain toolchain. Linux is well supported for package, server and command-line work; only the iOS build needs Xcode and Apple's SDKs.

   </details>

4. <!-- q: open id="84ba3a51" -->
   A colleague says: "Swift is a well-designed modern language, so I will learn it as my general-purpose server language instead of Go." Correct them in two sentences from this lesson.

   <details><summary>Answer</summary>

   Model answer: Swift is genuinely well designed but its best tools live on one vendor's platforms, and on servers it is a small player beside Go and Rust. Learn it to ship on Apple platforms; as a general language you will wonder where the ecosystem is.

   </details>

## Practice — independent task
<!-- bite: 9abb11c0-0b37-4aa3-be39-3aa6f59b67d0 -->

1. Record your `swift --version` line in a note in `swift-course/`.
2. Change the profile name in `profile.swift` to your own name, predict the printed line on paper, then run it and compare.
3. In `menu/`, change the `print` in `main.swift` to print `Mama Put menu`, and run it with `swift run`.

**Done when** your version line is written down, `profile.swift` prints the line you predicted (your name beside 3), `swift run` in `menu/` prints `Mama Put menu`, and you can say which of the three jobs in worked example 1 each machine can do.

## Your project so far
<!-- bite: 9e93adb7-4f2e-4c07-a98b-626c40ce206b -->

```text
swift-course/
├── profile.swift           ← lesson 01: the first snippet, run with swift profile.swift
└── menu/
    ├── Package.swift       ← written by swift package init: the package manifest, in Swift
    └── Sources/
        └── main.swift      ← lesson 01: prints Mama Put menu after your practice edit
```

`swift package init` may nest `main.swift` one folder deeper (`Sources/menu/main.swift`), depending on your Swift version; `ls -R Sources` shows where yours is. The `.build/` folder is build output, not source.

## Tradeoffs, limits and extensions
<!-- bite: 90d3b0ba-f4dd-4197-aeef-26c3c2ed9076 -->

**Swift is a genuinely well-designed modern language locked to one vendor's platforms.** Learning it is learning Apple development — a large, well-paid and durable niche, not a general-purpose skill the way Go or Python is. On servers it exists but does not meaningfully compete with Go or Rust.

**Xcode, honestly:** it is the least-loved major IDE in software. Slow indexing, unhelpful errors (especially in SwiftUI, where one type error can produce "the compiler is unable to type-check this expression in reasonable time"), and previews that break. Everyone puts up with it; learning its shortcuts and the Clean Build Folder / Reset Package Caches ritual pays for itself. The language model itself — copied values, missing values made into types, memory without a garbage collector — is the next three lessons.

## Before moving on
<!-- bite: 185b1328-e8e7-49e0-8b7e-222f1a16a7e9 -->

Swift is installed and recorded, `swift-course/` is open in an editor that understands it, one file runs with `swift`, and a package builds and runs with SPM. One habit from other languages survives all of that: values passed around with no rule for whether they are copied or shared, and missing values with no marking at all. Swift's two defining answers to that habit are the next lesson's whole subject.

**Next:** [[languages/08-swift/02-values-references-and-optionals|02 — Values, References and Optionals]]. Structs copy and classes share, there is no null, and absence becomes a type.

## Related
<!-- bite: 8d63e797-2bf5-4147-81cd-4e35b365e24a -->

- [[languages/08-swift/00-introduction|Introduction to Swift]] — what Swift is for, and the route through this subject
- [[languages/08-swift/index|Swift]] — the subject page, with the route through all the lessons
- [[mobile/frameworks/ios/index|iOS]] — the platform Swift exists for
- [[languages/index|Languages]] — where this subject sits among the language subjects

## About this lesson
<!-- bite: aa4a8434-9533-4f4f-a247-2b5c4d685d73 -->

- **Not run yet:** no Swift toolchain is installed on the authoring machine, so `profile.swift` and the `menu` package are what they should print (`Ada 3`, `Hello, world!`), not what they printed; the `Ada 3` line is asserted in `scripts/diagrams/swift_course.py`. The install commands for macOS, Linux and Windows and the VS Code steps are instructions for your machine, written from swift.org's install pages and the extension's documentation.
- **Level:** Beginner. Installing Swift, running a file and a package, the split between Xcode and the plain toolchain, and Swift's labelled-call style.

*Sources: swift.org install guides and release notes, Swift's API Design Guidelines, Apple's Xcode documentation.*
