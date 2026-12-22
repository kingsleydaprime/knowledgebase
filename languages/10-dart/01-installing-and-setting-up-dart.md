---
id: dd501ffe-7a35-4083-9457-7e4124a7579f
---

# Installing and Setting Up Dart

**Setting up Dart means installing the Dart SDK (on its own, or inside Flutter), recording its version, opening your work in VS Code with the Dart extension, and running a first program from a `dart_course/` folder.**

## Before you start
<!-- bite: 51098695-94bb-4a6a-8976-11c47c0e155c -->

You should already be able to write a small program with variables, choices, loops and functions, and run a command in a terminal. [[programming-fundamentals/index|Programming Fundamentals]] covers those shared ideas if you need them again; [[languages/10-dart/00-introduction|00 — Introduction to Dart]] said what Dart is for. No Dart is assumed yet: step 1 checks what your machine already has before anything gets installed.

After this lesson you will be able to:

1. Install the Dart SDK on Windows, macOS or Linux, or use the one Flutter brings, and record the version you got.
2. Run a Dart file from the terminal and from VS Code.
3. Predict what the hello program and the greet calls print.
4. Say what Dart's two compilation modes buy Flutter, and where Dart is weaker.

## What Dart is
<!-- bite: e3129d7d-c4e4-4b22-ab89-d534445118a6 -->

What does a Java, C# or TypeScript programmer gain by learning one more typed language? Dart is **a statically typed, garbage-collected, object-oriented language** that Google built for client apps, and its syntax holds no surprises if you know any of those three. The honest reason to learn it is **Flutter**: Dart on the server exists (`shelf`, `dart_frog`) and is niche, and Dart for the web outside Flutter is legacy. Learning Dart means committing to Flutter, and that is a reasonable commitment when it is made knowingly.

Setting it up means one thing: the **Dart SDK**, which brings the `dart` command (run, test, format, analyse, manage packages). Flutter ships its own copy of the SDK, so a Flutter install already gives you `dart`.

## Think of it like this
<!-- bite: 9f21e8b6-1f29-4e31-8aaa-417a3b866ec8 -->

Think of one workshop manual used in two ways. During practice sessions the instructor can change a step and you immediately try the new step, keeping the piece of work already on your bench exactly where it is. For a customer job, the same manual is prepared in advance, step by step, so the work runs smoothly from the first minute. Dart's pair of compilation modes gives Flutter those two experiences from the same source.

**Where the analogy stops working.** A manual does not compile anything, and the prepared version is not the practice version read faster. The same Dart code is turned into two different forms: a flexible form that accepts a change while the app keeps running, and a finished form with no interpreter to warm up.

## Where we stopped
<!-- bite: 654cff5f-57b9-469d-8dfc-b885e0aa4c22 -->

Nothing exists yet, and maybe no Dart either. By the end of this lesson, a folder called `dart_course/` will hold `hello.dart` and `greet.dart`, each run from the terminal and from VS Code. The early lessons are standalone snippets: each one is a file you save in `dart_course/` and run the same way. The folder name uses an underscore because Dart package names must be `lowercase_with_underscores`, so the same name works if the folder becomes a package later.

## Terms used in this lesson
<!-- bite: 82ed79ce-548e-481c-99d4-3faabdc1018e -->

1. **Dart SDK**: The Dart compiler, runtime and tools, all driven by one command, `dart`.
2. **Statically typed**: Each value's type is fixed by the compiler, from what you write or from what it infers. A wrong kind of value is refused before the program runs.
3. **JIT (just-in-time compilation)**: Compilation that happens while the program runs, in development. It is the half of Dart that accepts a change mid-run.
4. **AOT (ahead-of-time compilation)**: Compilation finished before the program runs, for release. The app carries native machine code, with no warm-up.
5. **Hot reload**: Saving a change while a Flutter app runs and seeing the screen update with its state kept.
6. **`pub`**: Dart's package manager, with `pub.dev` as its registry. Dependencies are declared in `pubspec.yaml`.
7. **`final` and `const`**: A binding set once at runtime, and a value known at compile time.

## Step 1: Install the Dart SDK
<!-- bite: 52e0c2a5-cba9-403d-8443-8fb5207af9bd -->

First check, do not assume: run `dart --version`. If it prints, go straight to step 2. If you plan to build Flutter apps, install **Flutter** instead (its setup guide at [docs.flutter.dev](https://docs.flutter.dev/get-started)); it brings `dart` with it. Otherwise install the SDK on its own:

- **Windows:** `choco install dart-sdk` with [Chocolatey](https://chocolatey.org), or download the SDK zip from [dart.dev/get-dart/archive](https://dart.dev/get-dart/archive), unzip it (for example to `C:\tools\dart-sdk`) and add its `bin` folder to `PATH`.
- **macOS:** with [Homebrew](https://brew.sh): `brew tap dart-lang/dart` then `brew install dart`.
- **Ubuntu or Debian:** add Google's package source, then install:

```bash
sudo apt-get update && sudo apt-get install apt-transport-https
wget -qO- https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo gpg --dearmor -o /usr/share/keyrings/dart.gpg
echo 'deb [signed-by=/usr/share/keyrings/dart.gpg arch=amd64] https://storage.googleapis.com/download.dartlang.org/linux/debian stable main' | sudo tee /etc/apt/sources.list.d/dart_stable.list
sudo apt-get update && sudo apt-get install dart
```

- **Fedora and other Linux:** there is no `dnf` package. Download the Linux zip from the same archive page, unzip it to `~/dart-sdk`, and add `export PATH="$HOME/dart-sdk/bin:$PATH"` to `~/.bashrc` (or `~/.zshrc`).

Open a **new** terminal afterwards and run `dart --version` again.

**Done when** a new terminal prints a version for `dart --version`.

## Step 2: Record your version, and what each version brought
<!-- bite: 6b3fe17f-8b9a-4033-a231-d4c8d02d9f47 -->

```bash
dart --version
```

Write the line down: later claims about what compiles are claims about *that* SDK. A Flutter install also has `flutter --version`, which names the Dart version it bundles. Dart has changed in a few big steps:

| Version | Brought |
|---|---|
| 1.0 (2013) | the first stable release |
| 2.0 (2018) | a sound type system, required |
| 2.12 (2021) | **sound null safety** (opt-in) |
| 3.0 (2023) | null safety required, **records, patterns, sealed classes** |
| 3.3 (2024) | extension types |
| 3.10 (2025) | dot shorthands (`.center` where the type is known) |

Code from before 2.12 without null safety will not run on Dart 3, so check a tutorial's date before copying from it.

**Done when** your version line is written down and you can name the version that made records and patterns available.

## Step 3: Set up your editor: VS Code with the Dart extension
<!-- bite: cd6f8301-babc-41f1-aaaa-41a5332d3263 -->

Dart's own team maintains the **Dart extension for VS Code** (Android Studio and IntelliJ have a Dart plugin too, and are the usual choice once Flutter apps need emulators).

1. Install [VS Code](https://code.visualstudio.com), then in the Extensions panel (`Ctrl+Shift+X`, macOS `Cmd+Shift+X`) install **Dart** by Dart Code. (The **Flutter** extension installs it for you.)
2. Open the `dart_course/` folder from step 4 once it exists: **File → Open Folder…**. If the extension cannot find an SDK, it asks you to locate one: point it at the SDK folder from step 1.

A short tour:

- **Run | Debug** (small links above `void main()`): runs that file, with the output in the **Debug Console**.
- **Problems** (`Ctrl+Shift+M`, macOS `Cmd+Shift+M`): what `dart analyze` finds, as you type.
- **Format on save**: the Dart extension formats each file with `dart format` when you save.
- **Command Palette** (`Ctrl+Shift+P`, macOS `Cmd+Shift+P`): type "Dart:" to see its commands, such as **Dart: New Project**.
- **Terminal** (`` Ctrl+` ``): opens inside `dart_course/`.

**Done when** VS Code has `dart_course/` open, the status bar shows your Dart version, and its terminal starts there.

## Step 4: Write and run your first file
<!-- bite: dba339f4-b429-4190-838f-275f0badd46d -->

```bash
mkdir dart_course && cd dart_course
```

Save this as `hello.dart`. Predict both printed lines first; the second needs one small addition done in your head:

```dart
void main() {
  final name = 'Ada';               // final = set once
  const pi = 3.14159;               // const = known at compile time
  var count = 0;                    // inferred as int, can change

  print('Hello, $name');            // interpolation
  print('Sum: ${1 + 2}');
}
```

```bash
dart run hello.dart
```

`dart run` compiles the file just in time and runs it. Then run it a second way: **Run** above `void main()` in VS Code. The editor underlines `pi` and `count` because they are never used; that is a hint from the analyser, not an error.

**Done when** both ways should print `Hello, Ada` then `Sum: 3`.

## Step 5: Defaults and named arguments
<!-- bite: 7a434344-874b-471c-be59-f831f02462a9 -->

Save this as `greet.dart` and predict both lines on paper first:

```dart
String greet(String name, {String greeting = 'Hello', int? times}) =>
    '$greeting, $name';

void main() {
  print(greet('Ada'));
  print(greet('Ada', greeting: 'Hi'));
}
```

```bash
dart run greet.dart
```

The braces in the signature mark **named parameters**: `greeting` carries a default, and `times` is optional and may be null (`int?`), so a caller can leave it out. A named parameter with no default and no `?` needs `required`, and that is the Flutter idiom: it is why widget constructors read `Text('Hi', style: …)`. `final` is set once at runtime; `const` is known at compile time, and identical `const` values are one shared value, which is why Flutter can skip rebuilding a `const` widget.

**Done when** the program should print `Hello, Ada` then `Hi, Ada`.

## The two compilation modes, the thing that makes Flutter work
<!-- bite: 72111d71-e36a-4b9c-b715-c5728bb6bcf4 -->

`dart run` used the first of Dart's two compilers. The same source can also be compiled ahead of time:

| | Development | Release |
|---|---|---|
| Mode | **JIT** | **AOT** |
| Gives you | **stateful hot reload in under a second** | native machine code, fast startup |

Hot reload is the reason Flutter's working loop feels good: change a widget, save, and the screen updates **while keeping its state**, so you don't lose your place in a form. AOT in release means no warm-up and no compile pauses, which keeps animation smooth. Most languages pick one; Dart ships both from the same source.

![The Dart and Flutter map: one Dart codebase for Android, iOS, web and desktop runs just in time in development for stateful hot reload and ahead of time in release for native code, the dart and flutter command spellings are labelled fragments, and pubspec dependencies resolve through the pub registry](images/dt-toolchain-flutter.svg)

## The everyday commands
<!-- bite: 30023624-78ef-4756-80ec-252b072ff646 -->

```bash
dart create my_app        # a new package (console app by default)
dart run                  # run the package's program
dart test
dart format .             # one fixed style, no options
dart analyze
dart fix --apply          # applies many lint fixes for you
dart compile exe bin/my_app.dart   # AOT: a native program
```

With Flutter: `flutter create my_app`, `flutter run` (press `r` for hot reload, `R` for hot restart), `flutter test`, `flutter build appbundle --release`.

**`pub` is the package manager.** Dependencies go in `pubspec.yaml`, and `dart pub add http` writes the line for you:

```yaml
dependencies:
  http: ^1.2.0
dev_dependencies:
  test: ^1.25.0
```

Check a package's health on `pub.dev` (its scores and maintenance status) before depending on it: in an ecosystem this size, an abandoned package is a real risk.

## Worked example 1: the hello program, declaration by declaration
<!-- bite: d654a436-964c-4ce6-b27d-5a6a6654e9a2 -->

Trace `hello.dart` from step 4, one line at a time:

1. **`final name = 'Ada'`.** The type is inferred as `String`, and the binding is set once, at runtime, to `Ada`.
2. **`const pi = 3.14159`.** The value is known at compile time; nothing the running program does can change it.
3. **`var count = 0`.** Inferred as `int`, and changeable, unlike the two declarations above.
4. **`print('Hello, $name')`.** Interpolation puts the value in place: `Hello, Ada`.
5. **`print('Sum: ${1 + 2}')`.** One addition, $1 + 2 = 3$, so the line reads `Sum: 3`.

**Answer:** two lines, `Hello, Ada` then `Sum: 3`, with the three declaration kinds doing three different jobs.

## Worked example 2: the greet calls, argument by argument
<!-- bite: 88c6056a-1aa7-45ba-86df-74e8e59d4fff -->

Trace both calls from step 5:

1. **`greet('Ada')`.** Only the positional `name` is given. `greeting` takes its default, `Hello`; `times` is left out and stays null.
2. The interpolation builds `$greeting, $name` → `Hello, Ada`.
3. **`greet('Ada', greeting: 'Hi')`.** The named argument fills `greeting`, overriding the default; `times` is still left out.
4. The interpolation builds `Hi, Ada`.

**Answer:** the default supplies the word the first call leaves out, and the named argument makes the second call's choice visible where it is called.

## Worked example 3: will this tutorial run on my SDK?
<!-- bite: 7a8cb061-e4d7-4cfd-9408-05fc6b7edca0 -->

Your `dart --version` printed `Dart SDK version: 2.19.6`. A tutorial's first snippet is:

```dart
final (lat, lng) = (6.45, 3.39);   // a record, taken apart by a pattern
```

Decide from the version table, one step at a time:

1. The snippet uses a **record** `(6.45, 3.39)` and a **pattern** `final (lat, lng)`.
2. The table says records and patterns came in **3.0**.
3. Your SDK is 2.19, which is older than 3.0.

**Answer:** it will not compile on your SDK; the analyser reports it as an error. Update the SDK (or Flutter, which updates its bundled Dart) to 3.0 or newer, then run it again.

## The Dart in this lesson
<!-- bite: b05efa6d-73ef-46ee-a895-393e599cbe78 -->

1. **`dart --version`**: The check-and-record habit.
2. **`dart run file.dart`**: Compile one file just in time and run it.
3. **Declarations**: `final` is set once at runtime, `const` is a compile-time constant, and `var` is inferred and changeable.
4. **Named parameters**: braces in a signature, a default where a value is expected, `int?` where absence is allowed, and `required` where a named value has no default.
5. **Two compilations, one source**: JIT in development buys stateful hot reload; AOT in release buys native code and fast startup.
6. **`pub` and `dart format`**: packages declared in `pubspec.yaml`, and one formatting style with no options.

## Common pitfalls and traps
<!-- bite: 7afd99c7-d6b9-4a00-8e0a-ccd186e06f5c -->

1. **Installing Dart and Flutter separately, then mixing them.** Flutter brings its own Dart. With both installed, `which dart` (Windows: `where dart`) shows which one your terminal uses; keep one, or make sure Flutter's `bin` comes first on `PATH`.
2. **Naming a package with a dash.** `dart create dart-course` is refused, because package names must be `lowercase_with_underscores`: use `dart_course`.
3. **Copying a tutorial from before Dart 3.** Code without null safety no longer runs. Check its date and its Dart version first.
4. **Hunting for format options.** `dart format` is deliberately not configurable. The ecosystem decided not to argue about formatting.
5. **Depending on a package by name alone.** Check its health on `pub.dev` first: scores and maintenance status are the evidence available.

## Check your understanding
<!-- bite: 168fd8e7-7518-412d-a317-a82ada65854f -->

Try each one before you open the answer.

1. <!-- q: mcq id="f6341d30" -->
   Dart ships two compilation modes from the same source. Which pairing is right?

   - [x] JIT in development for hot reload, AOT in release for native code
   - [ ] AOT in development for hot reload, JIT in release for native code
   - [ ] JIT for both, with hot reload switched on by a flag

   <details><summary>Answer</summary>

   JIT in development, AOT in release. The development mode is what accepts a change while the app keeps running; the release mode is finished native code.

   </details>

2. <!-- q: exact id="60d83bae" answer="3" -->
   `print('Sum: ${1 + 2}')`. What should the line show after the colon and space?

   <details><summary>Answer</summary>

   $3$: one addition inside the interpolation, $1 + 2 = 3$, giving `Sum: 3`.

   </details>

3. <!-- q: gap id="081a175c" answers="final" -->
   A declaration set once at runtime, whose binding never changes afterwards, is a ___ declaration: `final name = 'Ada'`.

   <details><summary>Answer</summary>

   `final`. It is set once when the running program reaches it, unlike `const`, which is known at compile time, and unlike `var`, which may be reassigned.

   </details>

4. <!-- q: mcq id="3ce31a65" -->
   You already installed Flutter. What do you need to install to get the `dart` command?

   - [ ] The Dart SDK separately, with Homebrew, Chocolatey or apt
   - [x] Nothing: Flutter bundles its own Dart SDK
   - [ ] The Dart extension for VS Code

   <details><summary>Answer</summary>

   Nothing. Flutter ships with its own Dart SDK, so `dart` is already in Flutter's `bin` folder. The VS Code extension is an editor helper; it needs an SDK but is not one.

   </details>

5. <!-- q: open id="15127f11" -->
   Why does stateful hot reload follow from JIT in development rather than from AOT in release?

   <details><summary>Answer</summary>

   Model answer: hot reload needs the running app to accept a changed widget while keeping its place in a form or navigation stack, which is what the run-time-compiled half allows. AOT is prepared ahead of time for release, as native code with fast startup, so there is no running session to reload into.

   </details>

6. <!-- q: exact id="74e046fe" answer="3.0" accept="3|3.0|Dart 3|Dart 3.0" -->
   Which Dart version brought records, patterns and sealed classes?

   <details><summary>Answer</summary>

   Dart 3.0, in 2023. The same release made null safety required, so code written without it no longer runs.

   </details>

## Check your understanding: worked problems
<!-- bite: 687f2601-cef1-4701-8b59-9ec7bca83f4b -->

1. <!-- q: exact id="6557b324" answer="Hello, Bola" accept="Hello,Bola" -->
   `greet` has a default greeting of `Hello`. What should `greet('Bola')` return?

   <details><summary>Answer</summary>

   `Hello, Bola`: the caller supplies only the name, so the default greeting fills the interpolation.

   </details>

2. <!-- q: exact id="4b132861" answer="Hi, Kemi" accept="Hi,Kemi" -->
   What should `greet('Kemi', greeting: 'Hi')` return?

   <details><summary>Answer</summary>

   `Hi, Kemi`: the named argument overrides the default greeting.

   </details>

3. <!-- q: mcq id="4bbf782e" -->
   You use Fedora and want the Dart SDK without Flutter. Which route works?

   - [ ] `sudo dnf install dart`
   - [x] Download the Linux zip from the Dart archive, unzip it, and add its `bin` folder to `PATH`
   - [ ] Install the Dart extension in VS Code and let it bring the SDK

   <details><summary>Answer</summary>

   The zip. Fedora has no `dnf` package for Dart, and Google's package source is for apt (Ubuntu, Debian). The VS Code extension needs an SDK; it does not install one.

   </details>

4. <!-- q: mcq id="b3ec73e9" -->
   `dart create dart-course` refuses to run. What is the fix?

   - [ ] Run it with `sudo`
   - [ ] Install Flutter first
   - [x] Use `dart create dart_course`: package names must be lowercase with underscores

   <details><summary>Answer</summary>

   `dart_course`. A Dart package name becomes the name other code imports, and it must be `lowercase_with_underscores`, so a dash is refused.

   </details>

5. <!-- q: exact id="f72d95c5" answer="4" -->
   One Dart codebase is aimed at Android, iOS, the web and desktop. How many platforms is that?

   <details><summary>Answer</summary>

   $4$ platforms, one codebase carried to each by the Flutter toolchain.

   </details>

6. <!-- q: open id="95bc7406" -->
   A colleague says: "Learning Dart is a neutral general-purpose choice; Flutter is optional." Correct them in two sentences.

   <details><summary>Answer</summary>

   Model answer: learning Dart means committing to Flutter, because server use is niche and web use outside Flutter is legacy, so outside that commitment Dart has no argument against Kotlin, TypeScript or Go. The ecosystem is small outside Flutter and macros are missing, which is worth knowing before starting, and the commitment is a reasonable one when it is made knowingly.

   </details>

## Practice — independent task
<!-- bite: 2f36488c-776f-487e-85e6-963b0bf76eff -->

1. Record your `dart --version` line (and `flutter --version`, if you have Flutter) in a note in `dart_course/`.
2. In `hello.dart`, change the name to your own, predict both printed lines on paper, then run it from the terminal and from VS Code and compare.
3. In `greet.dart`, add a third call with a greeting of your own, predict its line, then run and compare.
4. Mess up the indentation in `greet.dart`, then run `dart format greet.dart` and read what it changed.

**Done when** your version line is written down, both programs print the lines you predicted, and `dart format` has put `greet.dart` back into its one style.

## Your project so far
<!-- bite: 1063e573-c49f-4535-9f2c-ba78853a15b7 -->

```text
dart_course/
├── hello.dart              ← lesson 01: final, const, var and interpolation
└── greet.dart              ← lesson 01: a default and a named argument
```

VS Code may add a hidden `.vscode/` folder of its own settings. There is no `pubspec.yaml` yet: single files run without one.

## Tradeoffs, limits and extensions
<!-- bite: 4844c087-3e35-439c-92eb-fc254272c744 -->

**Dart is a deliberately unsurprising language whose one clever idea is shipping both a JIT and an AOT compiler**, which buys Flutter sub-second stateful hot reload in development and native performance in release. Learn it for Flutter; as a general-purpose language it has no argument against Kotlin, TypeScript or Go.

Being straight about the costs: **the ecosystem is small outside Flutter**, with fewer and less mature libraries than Python, JavaScript or the JVM for anything that is not an interface; **there are no macros** (the effort was shelved in 2025), so code generation runs through `build_runner` (`json_serializable`, `freezed`), a slow build step and Dart's most-felt weakness day to day; **each isolate is single-threaded**, with no shared-memory threads → [[languages/10-dart/04-async-and-isolates|isolates]]; and **it's Google's**, whose record of keeping projects going is something people weigh. The fixed formatter trades choice for an end to formatting arguments.

## Before moving on
<!-- bite: 6465ff33-c9d4-4703-9e1f-bbf6e1f352b5 -->

Dart is installed and recorded, `dart_course/` is open in VS Code, the hello program interpolates and adds, and the greet calls run on a default and a named argument. One question every Flutter value raises next is whether it is allowed to be missing at all (a profile with no photo yet, a search with no result), and Dart's answer is written into the type itself.

**Next:** [[languages/10-dart/02-types-and-null-safety|02 — Types and Null Safety]]. Sound null safety, flow promotion and where it fails, and Dart 3's records, patterns and sealed classes.

## Related
<!-- bite: c72893f8-6e95-4240-be1e-af62f5ca0323 -->
- [[languages/10-dart/00-introduction|Introduction to Dart]] — what Dart is for, and the route through this subject
- [[languages/10-dart/index|the Dart course]]
- [[mobile/frameworks/flutter/index|Flutter]] — the reason this exists
- [[languages/index|languages]]

## About this lesson
<!-- bite: a3c09f45-3fae-467f-975f-2f12350ab7e7 -->

- **Not run yet:** the authoring machine has no Dart or Flutter (`which dart flutter` found nothing), so `hello.dart` and `greet.dart` are what they should print (`Hello, Ada` / `Sum: 3`; `Hello, Ada` / `Hi, Ada`), not what they printed; those values are asserted in `scripts/diagrams/dart_course.py`. The install commands for each system, the `dart create dart-course` refusal and the VS Code steps are instructions for your machine, written from each tool's documentation.
- **Level:** Beginner. Installing Dart, running a first file, VS Code set up to match, the two compilation modes, and where Dart is weaker.

*Sources: dart.dev (Get the Dart SDK, Dart 3 and language-evolution pages, `dart` command reference), the Dart Code extension documentation, docs.flutter.dev.*
