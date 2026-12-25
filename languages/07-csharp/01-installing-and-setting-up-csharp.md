---
id: aad7aa93-b0fb-42c7-9489-6299d7996719
---

# Installing and Setting Up C#

**Setting up C# means installing the .NET SDK, which brings the compiler, the runtime and the one `dotnet` command, and opening a project in an editor that understands it, so every later lesson builds and runs the same way on your machine.**

## Before you start
<!-- bite: 75210d11-f6d0-43ac-80b1-f8958f1d0696 -->

You should already be able to write a small program with variables, loops and functions in any language, and run it from a terminal. The [[programming-fundamentals/index|Programming Fundamentals]] notes cover those ideas; [[languages/07-csharp/00-introduction|00 — Introduction to C#]] said what this subject is for. No .NET is assumed yet: step 1 checks what your machine already has before anything gets installed.

After this lesson you will be able to:

1. Install the .NET SDK on Windows, macOS or Linux, and record the version you got.
2. Say which ".NET" name means the live, cross-platform runtime — and which one is dead.
3. Open a C# project in VS Code with the C# Dev Kit, and scaffold, run, test and format it with the one `dotnet` command.
4. Read a project file, check nullable checking is on, and predict what a top-level-statements program prints.

## What C# is
<!-- bite: c0bbc611-97c6-4c42-aae7-b4ec36953508 -->

What would Java look like if it had shipped its good ideas faster? C# is close to the answer: a typed, garbage-collected language from Microsoft (2000) that got `async`/`await`, records, pattern matching and LINQ years before Java did. It runs on **.NET**, and the names around it confuse everyone, so here they are once:

| Name | What it is |
|---|---|
| **C#** | The language |
| **.NET Framework** | The old, **Windows-only** runtime. 4.8 is the end of the line. Legacy |
| **.NET Core** | The cross-platform, open-source rewrite. Versions 1–3 |
| **.NET 5 and later** | **Core, renamed.** This is the one you install |
| **Mono** | An older independent implementation, and what Unity used for years |

What you install in this lesson is the **.NET SDK**: the C# compiler, the runtime that runs your program, the standard library, and the `dotnet` command that drives them all.

## Think of it like this
<!-- bite: 3d35ee00-8424-4bf6-a15f-73e95de2916b -->

Think of one well-kept workshop with a single front desk. Every job — starting a new bench, running the saw, ordering a spare part, checking the work, packing the finished piece — goes through that same desk, so you never hunt for six different offices. The workshop itself is .NET: the desk is the `dotnet` command, the benches are your programs, and the tidy-up crew (the garbage collector) clears away offcuts nobody is using any more.

**Where the analogy stops working.** A workshop sells work to customers; a runtime does no work until your program runs on it, and the tidy-up pauses are timed by the machine, not by a foreman you can watch. That timing is why the same convenience feels free in a business app and expensive in a game loop.

## Where we stopped
<!-- bite: 8eb98e99-e012-4096-b743-81f2f1bbb19e -->

There is no `menu/` program yet, and maybe no .NET either. By the end of this lesson, `menu/` will be a console program that prints the Mama Put menu, open in an editor that understands C#. It runs through [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]]–[[languages/07-csharp/05-generics-and-constraints|lesson 05]], written with only the standard library: each later lesson adds one idea to the same folder. No packages are added, so nothing needs an account or a server.

## Terms used in this lesson
<!-- bite: a8b21fce-e2d1-43f3-b613-57b2d9c81bba -->

1. **SDK (software development kit)**: Everything needed to build programs: the compiler, the runtime, the standard library and the `dotnet` command. You install the SDK, not just the runtime.
2. **CLR (common language runtime)**: The part that runs your program: it compiles IL to machine code as the program starts (just-in-time, JIT), collects garbage and enforces the type system.
3. **IL (intermediate language)**, also called **CIL**: The bytecode C# compiles to. IL sits between your source and the machine.
4. **BCL (base class library)**: The standard library that ships with .NET — strings, collections, files, maths.
5. **LTS (long-term support)**: A release Microsoft fixes for three years. Even-numbered .NET releases (8, 10) are LTS; odd-numbered ones (9, 11) get two years.
6. **NuGet**: The package store, and the command that adds a named package to a project. [[languages/07-csharp/01-installing-and-setting-up-csharp|Lesson 01]]–[[languages/07-csharp/05-generics-and-constraints|lesson 05]] add none.
7. **Project file (`.csproj`)**: The small readable file that says which .NET version to target and which switches are on.

## Step 1: Install the .NET SDK
<!-- bite: 1f82636f-2eee-4203-953e-c5fad153f315 -->

First check, do not assume: run `dotnet --version`. If it prints `10.` or higher, go straight to step 2. Otherwise install the **.NET 10 SDK**, the current LTS:

- **Windows:** `winget install Microsoft.DotNet.SDK.10` in a terminal, or the installer from [dotnet.microsoft.com/download](https://dotnet.microsoft.com/download).
- **macOS:** the `.pkg` installer from the same page (pick Arm64 on Apple silicon), or `brew install --cask dotnet-sdk`.
- **Linux:**

```bash
sudo apt install dotnet-sdk-10.0      # Ubuntu
sudo dnf install dotnet-sdk-10.0      # Fedora
```

If your distribution has no package, Microsoft's `dotnet-install.sh` script from the same download page installs into your home folder. Open a **new** terminal afterwards (open ones don't see the `PATH` change) and run `dotnet --version` again.

**Done when** a new terminal prints a version starting `10.` (or newer) for `dotnet --version`.

## Step 2: Record your version, and what each version brought
<!-- bite: b6e9e561-1158-49ab-a5b1-3b24c88f76dd -->

```bash
dotnet --version
dotnet --list-sdks
```

The first prints the SDK the `dotnet` command will use; the second lists every SDK installed, with its folder. Write the first line down: later claims about what compiles are claims about *that* version. Each .NET release ships a C# version, and the language has changed a lot:

| C# | .NET | Brought |
|---|---|---|
| 5 (2012) | Framework 4.5 | **`async`/`await`**, later copied by JavaScript, Python and Rust |
| 8 (2019) | Core 3 | **nullable reference types**, switch expressions |
| 9 (2020) | 5 | **records**, top-level statements |
| 10–11 | 6–7 | file-scoped namespaces, global usings, raw strings |
| 12 (2023) | 8 | primary constructors, collection expressions |
| 14 (2025) | 10 | extension members, the `field` keyword |

**Done when** your version line is written down and you can name the C# version that brought records.

## Step 3: Set up your editor: VS Code and the C# Dev Kit
<!-- bite: 35de81f1-400c-43aa-96e6-55d745fd24c8 -->

Any editor works: Visual Studio (Windows, heavy, excellent), Rider (JetBrains, free for non-commercial use), or [VS Code](https://code.visualstudio.com), which this course uses.

1. Install VS Code, open the Extensions view (`Ctrl+Shift+X`, macOS `Cmd+Shift+X`), and install **C# Dev Kit** by Microsoft. It brings the **C#** extension with it.
2. Open the `menu/` folder from step 4 once it exists: **File → Open Folder…** (or `code .` from inside it).

A short tour of what you opened:

- **Explorer** (left): your files, and below them a **Solution Explorer** section showing the project.
- **Problems** (`Ctrl+Shift+M`): compiler errors and nullable warnings, before you run anything.
- **Terminal** (`` Ctrl+` ``): opens inside `menu/`, where every command in this lesson runs.
- **Run** (`F5`, or ▷ at the top right of `Program.cs`): builds and runs the project with the debugger attached.

**Done when** VS Code has `menu/` open, Solution Explorer shows the `menu` project, and the integrated terminal starts there.

## Step 4: Scaffold menu, and meet the dotnet command
<!-- bite: 84efbb89-f03d-42c1-b745-ce2f7f52b10c -->

```bash
dotnet new console -o menu
cd menu
dotnet run
```

The template creates two files that matter: `menu.csproj`, the project file, and `Program.cs`, the program, which prints `Hello, World!`. That run proves the SDK, the project file and the build agree. Now open `menu/` in VS Code (step 3). The same command does everything else in a program's life:

```bash
dotnet run                      # build and run
dotnet build                    # build only
dotnet add package Serilog      # add a dependency (NuGet); not in lessons 01–05
dotnet test                     # run tests
dotnet format                   # format
dotnet publish -c Release       # produce something to deploy
```

![The .NET map: the dotnet command scaffolds and runs the menu program, C# compiles to intermediate language, the common language runtime just in time compiles and runs it with garbage collection and the type system, the base class library is the standard library the program calls, and NuGet adds named packages when a later lesson needs one](images/cs-toolchain-runtime.svg)

**Done when** `Hello, World!` appears and `menu/` holds `menu.csproj` and `Program.cs` (plus the `bin/` and `obj/` build folders).

## Step 5: Read the project file
<!-- bite: 64ec29d6-4b45-4c81-aea2-c94e8085d674 -->

Open `menu.csproj`. The console template writes something like this:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>
</Project>
```

`OutputType` says this builds a program, not a library. `TargetFramework` names the .NET version: it should match your SDK. `ImplicitUsings` imports the common namespaces, so `Console` works without a `using` line. **`<Nullable>enable</Nullable>` is the most valuable line in the file**: it turns on the compiler's warnings for values that might be null. New templates include it; if yours doesn't (an older project, a copied file), add it. What it catches is the next lesson.

**Done when** `menu.csproj` shows `<Nullable>enable</Nullable>` and a `TargetFramework` matching your SDK.

## Step 6: Replace the greeting with the menu's
<!-- bite: c152fadc-eff1-4eb9-a14a-7486fb032b7f -->

In `menu/Program.cs`, replace everything with the version below. There is no class and no `Main` — that ceremony from older C# is optional now (top-level statements, C# 9):

```csharp
// Program.cs — top-level statements: no class, no Main
Console.WriteLine("Mama Put menu");
Console.WriteLine("- Jollof rice");
Console.WriteLine("- Beans and plantain");
Console.WriteLine("- Moi moi");
```

```bash
dotnet run
```

**Done when** the program should print the four lines above, in that order — heading first, then the three dishes the later lessons will give prices and types to.

## Worked example 1: which ".NET" is this job?
<!-- bite: 26bec2f4-a6b8-4264-8d0b-e6385bee947d -->

Three requests land on the same desk. Decide each one from the naming table in "What C# is", one line at a time:

1. "Maintain our Windows-only .NET Framework 4.8 app." — **Maintenance work.** The name says Framework, the version says 4.8: the end of the line. Nothing new starts here.
2. "Start a cross-platform service on Mac and Linux." — **.NET 5 or later, on an LTS.** Not Framework, not the old Core 1–3 branding: the renamed live line, today .NET 10.
3. "Ship this Unity game to a console." — **Current C# knowledge, checked against Unity's level.** The language transfers; Unity's own C# level and its ahead-of-time compiler decide which syntax actually compiles there.

## Worked example 2: is this .NET still supported?
<!-- bite: 16a2bd64-0613-4315-a22b-54d129e86c9f -->

An LTS release gets three years of fixes from its release month: support ends = release date + 3 years. Today is December 2026. Which LTS can a new project use?

**.NET 8.** Known: released November 2023, LTS. Unknown: support end = ?

$$\text{end} = 2023 + 3 = 2026 \text{ (November)}$$

November 2026 is already behind us: **.NET 8 is out of support.**

**.NET 10.** Known: released November 2025, LTS. Unknown: support end = ?

$$\text{end} = 2025 + 3 = 2028 \text{ (November)}$$

Supported for nearly two more years. The odd-numbered releases (9, 11) get two years, so .NET 9 also ended in November 2026 ($2024 + 2$). The decision: **target .NET 10**, and move to .NET 12 when it ships in November 2027.

## Worked example 3: tracing a modern program
<!-- bite: 233890bd-62bf-4cef-a361-1ed80694c83d -->

Predict before running. This whole file is a complete modern C# program:

```csharp
// Program.cs — top-level statements: no class, no Main
Console.WriteLine("Hello");

var user = new User("Ada", 36);            // a record
Console.WriteLine(user with { Age = 37 }); // non-destructive mutation

record User(string Name, int Age);
```

1. `Console.WriteLine("Hello")` prints `Hello`.
2. `new User("Ada", 36)` builds a record with `Name` = `Ada`, `Age` = 36.
3. `user with { Age = 37 }` copies that record and changes only `Age`. The original stays at 36; the printed copy shows 37.
4. The record's generated `ToString()` should print `User { Name = Ada, Age = 37 }`.

So the program should print two lines: `Hello`, then the record line. Records themselves are taught in [[languages/07-csharp/03-classes-records-and-structs|lesson 03]]; this only shows how short a modern program can be.

## The C# in this lesson
<!-- bite: 0a81a1aa-45c0-4666-8812-2f152d59f53a -->

1. **`dotnet --version` and `dotnet --list-sdks`**: The check-and-record habit. Your recorded line is the SDK every later lesson's claims are about.
2. **`dotnet new console -o menu`**, then `run`, `build`, `test`, `format`, `publish`: one command for the whole life of a program.
3. **Top-level statements**: A program can be plain statements with no class and no `Main`. The compiler wraps them for you.
4. **`record` and `with`**: `record User(string Name, int Age);` declares a type in one line; `user with { Age = 37 }` makes a changed copy and leaves the original alone.
5. **`<Nullable>enable</Nullable>`**: One project-file switch turns the compiler's null warnings on for the whole program.

## Common pitfalls and traps
<!-- bite: 4a9877ea-d75b-4555-853e-32cfed08d1d7 -->

1. **Targeting ".NET Framework" for a new program.** The name sounds like the current one and is the dead Windows-only line. New work targets .NET 10.
2. **Installing only the runtime.** The runtime runs programs but can't build them; `dotnet new` then fails. Install the **SDK**.
3. **Starting new work on an out-of-support release.** .NET 8 and 9 both ended in November 2026. Check the support date before you pick a version.
4. **Assuming Unity accepts today's C#.** Unity trails the .NET releases by years. Check your Unity version's supported C# level first.
5. **Removing `<Nullable>enable</Nullable>`.** It is one line and the most valuable one in the file.

## Check your understanding
<!-- bite: 75cb66f6-1f95-49a0-94a3-17438c79b711 -->

Try each one before you open the answer.

1. <!-- q: mcq id="952570ed" -->
   A new cross-platform service should target which line?

   - [ ] .NET Framework 4.8
   - [x] .NET 5 or later, on a supported LTS release
   - [ ] .NET Core 3 unchanged

   <details><summary>Answer</summary>

   .NET 5 or later — Core renamed, Framework dropped; today that means .NET 10. Framework 4.8 is the Windows-only end of the line: maintenance, not a new target.

   </details>

2. <!-- q: exact id="b7cfff87" answer="6" -->
   How many verbs does step 4's `dotnet` list show — run, build, add, test, format, publish?

   <details><summary>Answer</summary>

   6 — one command for the whole life of the program, where other platforms use a separate build tool, package manager, test runner and formatter.

   </details>

3. <!-- q: gap id="ea146441" answers="nullable|Nullable" -->
   The single most valuable line in the project file turns on ___ checking: `<Nullable>enable</Nullable>`.

   <details><summary>Answer</summary>

   Nullable (reference-type) checking — warnings when code may use a value that could be null. What it catches is the next lesson's subject.

   </details>

4. <!-- q: mcq id="827fca89" -->
   You want today's C# syntax inside a Unity project. What decides whether it compiles?

   - [ ] The newest .NET LTS
   - [x] The C# level your Unity version supports, which trails .NET by years
   - [ ] The editor theme

   <details><summary>Answer</summary>

   Unity's supported level. Unity does not use current C# — historically old Mono, plus IL2CPP for ahead-of-time platforms — so the language knowledge transfers but a subset is unavailable.

   </details>

5. <!-- q: open id="669ae44e" -->
   Why do modern C# programs start without a class, a static `Main` and a namespace block?

   <details><summary>Answer</summary>

   Top-level statements (C# 9) made the ceremony optional: the program is plain statements, and the compiler wraps them. The older shape still works — it is just no longer required for a small program like `menu`.

   </details>

6. <!-- q: exact id="29601941" answer="2" -->
   After `dotnet new console -o menu`, how many files you edit does `menu/` hold, not counting the `bin/` and `obj/` build folders?

   <details><summary>Answer</summary>

   2 — `menu.csproj` and `Program.cs`. Later lessons add files one idea at a time, and "Your project so far" always recounts them.

   </details>

7. <!-- q: exact id="40ac3fa2" answer="5" -->
   `async`/`await` arrived in C# in 2012, and other languages copied it. Which C# version brought it?

   <details><summary>Answer</summary>

   C# 5, with .NET Framework 4.5. JavaScript, Python, Rust and Swift took the same keywords afterwards.

   </details>

8. <!-- q: mcq id="4f43fa9c" -->
   `dotnet --version` works, but `dotnet new console` fails saying no SDK was found. What did you install?

   - [x] Only the .NET runtime, which can run programs but not build them
   - [ ] .NET Framework 4.8
   - [ ] The C# Dev Kit without VS Code

   <details><summary>Answer</summary>

   Only the runtime. Building needs the SDK, which contains the compiler and the templates. Install the .NET 10 SDK and run `dotnet --list-sdks` to see it listed.

   </details>

## Check your understanding: worked problems
<!-- bite: 463e6b14-14b8-4dae-8b37-9b3ed2f824da -->

1. <!-- q: exact id="db4ad332" answer="3" -->
   Even-numbered .NET releases are LTS. How many years of support does each get?

   <details><summary>Answer</summary>

   3 years from release — the promise behind "target a supported LTS".

   </details>

2. <!-- q: exact id="d5772324" answer="2028" -->
   .NET 10 was released in November 2025 and is LTS. In which year does its support end?

   <details><summary>Answer</summary>

   $2025 + 3 = 2028$, in November. .NET 8, released in 2023, ended in November 2026, which is why new work targets 10.

   </details>

3. <!-- q: exact id="1f7f3751" answer="37" -->
   In worked example 3, `user` starts at `Age = 36` and the printed copy is `user with { Age = 37 }`. What age does the printed record show?

   <details><summary>Answer</summary>

   37 — the `with` copy's age. The original `user` stays at 36; `with` never changes it.

   </details>

4. <!-- q: exact id="ec66c305" answer="2026" -->
   .NET 9 is a standard-term release (two years of support), released in November 2024. In which year did its support end?

   <details><summary>Answer</summary>

   $2024 + 2 = 2026$, in November — the same month as .NET 8, although 8 came out a year earlier.

   </details>

5. <!-- q: open id="0f27da0f" -->
   A colleague says: "We will start the new service on .NET Framework 4.8 — it is the standard .NET." Correct them in two sentences using the naming table.

   <details><summary>Answer</summary>

   Model answer: ".NET Framework" is the old Windows-only runtime and 4.8 is the end of its line — maintenance work only. New cross-platform work targets .NET 5 or later (Core, renamed), and today that means the supported LTS, .NET 10.

   </details>

## Practice — independent task
<!-- bite: b27bb32d-cf1c-492e-b4bf-42da0510f3cb -->

1. Record your `dotnet --version` line beside the project, and run `dotnet --list-sdks` to see where the SDK lives.
2. Re-scaffold the template beside `menu/` under a throwaway name, run it, note the `TargetFramework` it wrote, then delete the throwaway.
3. Change one dish line in `menu/Program.cs` to a dish your own kitchen serves, and run it both ways: `dotnet run` in the terminal and `F5` in VS Code.

**Done when** your version line is written down, `menu/` runs from both the terminal and VS Code and should print the heading plus three dishes from your edited file, `menu.csproj` carries `<Nullable>enable</Nullable>`, and you can say which naming-table row a ".NET Framework 4.8" job belongs to without looking.

## Your project so far
<!-- bite: 2f1384c4-2fee-470b-ba73-8c5a2d4cea85 -->

```text
menu/
├── menu.csproj          ← the project file: net10.0 target, Nullable and ImplicitUsings on
└── Program.cs           ← top-level statements; prints the heading and three dish names
```

The `bin/` and `obj/` folders are build output, not source; `dotnet build` remakes them. The greeting is the whole program so far — the next lesson gives the dishes amounts and types, on this same folder.

## Tradeoffs, limits and extensions
<!-- bite: 26ea0bcf-2d25-4856-8d17-b61f6a647292 -->

**Where C# wins:** enterprise backends ([[backend/frameworks/aspnet-core/index|ASP.NET Core]]), Windows desktop, **Unity game development**, and cross-platform services, with the best `async` story of any mainstream language. **Where it doesn't:** systems programming without a runtime, scripting and data science (Python owns those), and anything where a garbage-collector pause is unacceptable. The one-command toolchain removes a whole class of "works on my machine" drift; the cost is the naming history the table untangles.

**Unity, if that's why you're here:** Unity does not use current C#. It ran on old Mono for years, trails the .NET releases, historically used a non-generational garbage collector (so avoiding allocations matters *more* there), and compiles to C++ through **IL2CPP** for iOS, consoles and WebGL. None of that makes the language knowledge wrong — it makes a subset unavailable. Learn the language properly; adjust at the boundary.

## Before moving on
<!-- bite: dceba767-0b40-4a4c-bcc1-eb4b3d71aca2 -->

`menu/` exists, runs, and carries the switch that matters: one `dotnet` command, a supported LTS target, `<Nullable>enable</Nullable>` on, an editor that shows the compiler's warnings, and a greeting with three dishes waiting for types. What a dish name alone cannot say is whether a price is present, whether a customer block exists, or whether assigning a dish to a second variable copies it or shares it — and those three questions are exactly where C# programs quietly go wrong. The type system answers all three next.

**Next:** [[languages/07-csharp/02-the-type-system|02 — The Type System]]. Value types against reference types, nullable reference types switched on in lesson 01's project file, and why `var` is inference, not dynamism.

## Related
<!-- bite: d54cee4c-b49b-4407-b04c-c04a90459e82 -->

- [[languages/07-csharp/00-introduction|Introduction to C#]] — what C# is for, and the route through this subject
- [[languages/07-csharp/02-the-type-system|the type system]] — value vs reference, and nullability
- [[languages/07-csharp/index|the course]]
- [[languages/01-java/index|Java]] — the closest neighbour
- [[game-development/engines/unity/index|Unity]] — the reason many people arrive here

## About this lesson
<!-- bite: 81598bd2-23b5-4173-af09-f8050cb94488 -->

- **Not run yet:** no .NET SDK is installed on the authoring machine, so the template greeting, the generated `menu.csproj`, the menu greeting and the record program are what they should print, not what they printed. The `labs/README.md` route of running C# inside the official .NET SDK container with Podman applies when this lesson is run. The install commands for Windows, macOS and Linux and the VS Code steps are instructions for your machine, written from each tool's documentation.
- **Level:** Beginner. Installing the .NET SDK, the .NET names untangled, the one `dotnet` command, and an editor set up to match.

*Sources: the .NET download and install documentation, the .NET support policy, "What's new in C#" for each version, the VS Code C# Dev Kit documentation.*
