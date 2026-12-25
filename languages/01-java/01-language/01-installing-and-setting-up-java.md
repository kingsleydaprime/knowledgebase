---
id: ab2cfdbb-038f-43ad-8b92-069894edabec
---

# Installing and Setting Up Java

**Setting up Java means installing a JDK (Java Development Kit), recording its version, opening your work in IntelliJ IDEA or VS Code, and compiling and running a first program from a `java-course/` folder.**

## Before you start
<!-- bite: 2edb014f-6418-4a51-bbca-3dfbc0bce90c -->

You should already be able to write a small program with variables, choices, loops and functions, and run a command in a terminal. [[programming-fundamentals/index|Programming Fundamentals]] covers those shared ideas if you need them again; [[languages/01-java/00-introduction|00 — Introduction to Java]] said what Java and the JVM are for. No Java is assumed yet: step 1 checks what your machine already has before anything gets installed.

After this lesson you will be able to:

1. Install a JDK on Windows, macOS or Linux, and record the version you got.
2. Compile a Java file with `javac` and run it with `java`, and run it from your editor.
3. Read the two errors a new set-up most often gives: a class in the wrong file, and a class compiled for a newer Java.
4. Pick a Java version for a project from the long-term-support releases.

## What Java is
<!-- bite: 565bafd9-a39c-4639-a6e9-85828bc15cda -->

What do you actually install to write Java? Java is **a statically typed, compiled language whose programs run on the JVM (Java Virtual Machine)**: `javac` turns your `.java` file into bytecode, and the JVM runs that bytecode on any machine that has one. So you need two things, and one download gives you both: the **JDK**, which holds the compiler `javac`, the JVM behind the `java` command, and tools such as `jshell` and `javap`.

The JDK is free and open source (OpenJDK). Several companies build and support it, and their builds behave the same: **Eclipse Temurin** (from Adoptium, the usual free choice), Microsoft, Amazon Corretto, Red Hat, and Oracle's own. This subject uses Temurin.

## Think of it like this
<!-- bite: 40c79413-fc88-402d-8a93-a3a7af9e67dd -->

Think of a recipe written once in a standard notation, and a kitchen in every restaurant that can cook from it. The JDK is the full kitchen kit: the writing desk where recipes are checked and copied out neatly (`javac`), and the stove that cooks them (the JVM). A restaurant that only reheats finished meals needs just the stove, and that is what a bare runtime is.

**Where the analogy stops working.** A kitchen cooks the same way every time, but the JVM learns while it runs: it watches which parts of your program run often and compiles those to fast machine code as it goes. Section 02 shows that. For now, the kit just has to be installed and on your path.

## Where we stopped
<!-- bite: 3f976f58-34bc-4819-92d3-15c57ad862e5 -->

Nothing exists yet, and maybe no JDK either. By the end of this lesson, a folder called `java-course/` will hold `Hello.java`, compiled into `out/` and run from the terminal and from your editor. Section 01's lessons are standalone programs: each one is a `.java` file you save in `java-course/` and run the same way, with no build tool. Maven and Gradle come in section 03.

## Terms used in this lesson
<!-- bite: e7f6543a-f919-4eaf-9338-52da0ea65bcb -->

1. **JVM (Java Virtual Machine)**: The program that loads bytecode and runs it. It is the part that differs per operating system.
2. **JDK (Java Development Kit)**: The JVM plus Java's development tools (`javac`, `jshell`, `javap`). Install a JDK, not a bare runtime.
3. **`javac`**: The Java compiler. It turns `Hello.java` into `Hello.class`.
4. **Bytecode and `.class` file**: The compiled, portable form of a class. Its header records which Java version it was compiled for.
5. **LTS (long-term support)**: A Java release that gets updates for years. A new Java comes out every six months; every fourth one, every two years, is LTS.
6. **`JAVA_HOME`**: An environment variable naming the JDK folder. Build tools and IDEs read it to find your JDK.

## Step 1: Install a JDK
<!-- bite: 235adfa0-b492-434d-b625-2ecc72ae01c3 -->

First check, do not assume: run `java -version` and `javac -version`. If both print 21 or newer, go straight to step 2. If `java` prints but `javac` is "not found", you have only a runtime: install a JDK. Install **JDK 21**:

- **Windows:** `winget install EclipseAdoptium.Temurin.21.JDK`, or the `.msi` from [adoptium.net](https://adoptium.net); tick **Set JAVA_HOME** in the installer.
- **macOS:** `brew install --cask temurin@21` with [Homebrew](https://brew.sh), or the `.pkg` from adoptium.net.
- **Fedora:** `sudo dnf install java-21-openjdk-devel` (the `-devel` package is the one with `javac`).
- **Ubuntu or Debian:** `sudo apt install openjdk-21-jdk`.
- **Any of them, many versions side by side:** [SDKMAN](https://sdkman.io) (`sdk install java 21-tem`), on Linux, macOS or WSL.

Open a **new** terminal afterwards and run both version commands again.

**Done when** a new terminal prints version 21 (or newer) for both `java -version` and `javac -version`.

## Step 2: Record your versions, and pick an LTS
<!-- bite: 011e0429-41e0-4eb8-b8e6-368dfeb96d45 -->

```bash
java -version
javac -version
```

Write both lines down. The authoring machine printed `openjdk version "21.0.13.1" 2026-11-17 LTS` (Temurin) and `javac 21.0.13.1`; both numbers must match, or two JDKs are mixed on your path. Projects use LTS releases:

| LTS | Brought |
|---|---|
| 8 (2014) | lambdas and streams; still in many old systems |
| 11 (2018) | `java Hello.java` runs a file without `javac`, a built-in HTTP client |
| 17 (2021) | **records**, sealed classes, text blocks |
| 21 (2023) | **virtual threads**, pattern matching in `switch` |
| 25 (2025) | a simpler `main` for small programs (`void main()`), scoped values |

This subject's runs use 21; 25 is the newest LTS and runs everything here too.

**Done when** both version lines are written down, they match, and you can name the first LTS that had records.

## Step 3: Set up your editor: IntelliJ IDEA
<!-- bite: e009451c-e4b8-4716-9cce-c9b928ec6ed8 -->

Most Java is written in **IntelliJ IDEA** (its free tier is enough), and it is the editor this subject assumes. VS Code works too: install the **Extension Pack for Java** (Microsoft) and you get running, debugging and Maven/Gradle support.

1. Install IntelliJ IDEA from [jetbrains.com/idea](https://www.jetbrains.com/idea/) (or with the JetBrains Toolbox app).
2. Open the `java-course/` folder from step 4 once it exists: **File → Open…**. Under **File → Project Structure → SDK**, pick the JDK from step 1 (IntelliJ usually finds it).

A short tour:

- **Project** (left): your files.
- **Run icon** (green ▶ in the margin beside `main`): compiles and runs that class, with the output in the **Run** panel at the bottom.
- **Problems** (`Alt+6`, macOS `Cmd+6`): errors and warnings as you type.
- **Terminal** (`Alt+F12`, macOS `Option+F12`): opens inside `java-course/`.
- **Quick fix** (`Alt+Enter`, macOS `Option+Enter`) on anything underlined: IntelliJ offers the fix, such as adding an import.

**Done when** IntelliJ has `java-course/` open with your JDK selected, and its terminal starts there.

## Step 4: Compile and run your first program
<!-- bite: a67bf6c6-3824-4adb-8ae5-ae0734b5d6bb -->

```bash
mkdir java-course && cd java-course
```

Save this as `Hello.java`. Predict both printed lines first:

```java
public class Hello {
    public static void main(String[] args) {
        String name = "Ada";
        System.out.println("Hello, " + name);
        System.out.println("Sum: " + (1 + 2));
    }
}
```

```bash
javac -d out Hello.java
java -cp out Hello
```

`javac -d out` writes `out/Hello.class`; `java -cp out Hello` tells the JVM to look in `out/` (the class path) for a class named `Hello` and start at its `main`. Note: `java` takes the class name, not the file name. Then run it a second way: the green ▶ beside `main` in IntelliJ.

**Done when** both ways print `Hello, Ada` then `Sum: 3` (they did on the authoring machine).

## Step 5: Two shortcuts: `java Hello.java` and `jshell`
<!-- bite: 408830a3-e9fa-4bf2-9e6c-d3468d6e6296 -->

For a one-file program you can skip `javac`:

```bash
java Hello.java
```

This compiles in memory and runs at once, printing the same two lines, and leaves no `.class` file behind. For trying one line, **JShell** answers as you type:

```text
$ jshell
jshell> 7 / 2
$1 ==> 3
jshell> /exit
```

`7 / 2` is `3` because both numbers are `int`, so the division drops the remainder; [[languages/01-java/01-language/02-fundamentals|lesson 02]] explains why.

![Setting up Java pictured from the lesson run: Hello.java is compiled by javac from the JDK into Hello.class bytecode with class file major version 65 for Java 21, the java command starts the JVM which runs it and prints Hello, Ada and Sum: 3, and the shortcut java Hello.java compiles in memory and runs in one step](images/java-setup-toolchain.svg)

**Done when** `java Hello.java` prints both lines and JShell has answered one line for you.

## Worked example 1: a class in the wrong file
<!-- bite: 36740966-95ec-4e5e-92d1-8e6358bba813 -->

You copied `Hello.java`'s text into a file called `Greeting.java` and ran `javac -d out Greeting.java`. The run printed:

```text
Greeting.java:1: error: class Hello is public, should be declared in a file named Hello.java
public class Hello {
       ^
1 error
```

Read it one piece at a time:

1. **`Greeting.java:1`**: the file and the line, line 1.
2. **`class Hello is public`**: the class it found is `public` and named `Hello`.
3. **`should be declared in a file named Hello.java`**: the rule is that a public class lives in a file with exactly its name.

**Answer:** rename the file to `Hello.java` (or the class to `Greeting`); the names must match, capital letters included.

## Worked example 2: which Java was this compiled for?
<!-- bite: cf8a9662-3485-49e8-ba4e-f23a0d28f64e -->

A teammate's program fails on a server with `UnsupportedClassVersionError: Hello has been compiled by a more recent version of the Java Runtime (class file version 65.0), this version of the Java Runtime only recognizes class file versions up to 61.0`. Which Java compiled it, and which Java is the server running?

Every `.class` file records a **major version**, and for modern Java it is the Java version plus 44:

$$\text{major} = \text{Java version} + 44$$

- **Known:** compiled major $= 65$, server's highest $= 61$. **Unknown:** both Java versions $= ?$
- **Rearrange:** $\text{Java version} = \text{major} - 44$.
- **Put in values:** $65 - 44 = 21$ and $61 - 44 = 17$.

On the authoring machine, `javap -v out/Hello.class | grep major` printed `major version: 65`, and with `javac --release 17` it printed `61`.

**Answer:** compiled with Java 21, run on Java 17. Install 21 on the server, or compile with `javac --release 17` so the class runs on 17.

## Worked example 3: will this tutorial compile on my JDK?
<!-- bite: 62d1939b-26e1-4c3a-bceb-aeaa399dffcf -->

Your `javac -version` printed `javac 11.0.24`. A tutorial's first line is:

```java
record Point(int x, int y) {}
```

Decide from the version table, one step at a time:

1. The line declares a **record**.
2. The table says records arrived in the 17 LTS (they were first final in Java 16, a non-LTS release).
3. Your compiler is 11, older than 16.

**Answer:** it will not compile; `javac` 11 does not know the word `record` there. Install JDK 21 (step 1) and check that `javac -version` changed in a new terminal.

## The Java in this lesson
<!-- bite: ef2f1a50-995b-4768-83dd-ca2105ff9406 -->

1. **`java -version`, `javac -version`**: The check-and-record habit; the two must match.
2. **`javac -d out Hello.java` then `java -cp out Hello`**: Compile into `out/`, then run the class by name.
3. **`java Hello.java`**: Compile in memory and run a single file.
4. **`jshell`**: Try one line at a time.
5. **`javap -v`**: Read a `.class` file's header, including its major version.
6. **`public static void main(String[] args)`**: where every program in section 01 starts.

## Common pitfalls and traps
<!-- bite: ca3bb756-1d0f-4b70-a5e4-7ecaf0bd70fb -->

1. **Installing a runtime instead of a JDK.** `java` works but `javac` is "not found". On Fedora the JDK is the `-devel` package.
2. **Two JDKs on the path.** `java -version` and `javac -version` print different numbers, and classes compiled by one fail on the other. Keep one first on `PATH`, and point `JAVA_HOME` at the same one.
3. **Running the file name.** `java -cp out Hello.class` fails; `java` takes the class name, `Hello`.
4. **A public class in a file of another name.** The file must be `Hello.java` for `public class Hello`, capitals included.
5. **Copying from a tutorial for a newer Java.** Records, `switch` patterns or `void main()` will not compile on an older JDK. Check the version table first.

## Check your understanding
<!-- bite: 3054ae5b-3c27-4497-9d56-60d62372c892 -->

Try each one before you open the answer.

1. <!-- q: mcq id="936dae29" -->
   `java -version` prints a version, but `javac -version` says "command not found". What is installed?

   - [ ] A full JDK with a broken `javac`
   - [x] Only a Java runtime, with no compiler
   - [ ] Nothing: `java` comes with the operating system

   <details><summary>Answer</summary>

   Only a runtime. A JDK includes `javac`; install one (on Fedora, `java-21-openjdk-devel`).

   </details>

2. <!-- q: exact id="9e8db4aa" answer="17" accept="Java 17|JDK 17" -->
   Which LTS release was the first to include records?

   <details><summary>Answer</summary>

   17 (2021). Records became final in Java 16, which was not an LTS release.

   </details>

3. <!-- q: mcq id="73912462" -->
   `javac -d out Hello.java` worked. Which command runs the program?

   - [ ] `java out/Hello.class`
   - [x] `java -cp out Hello`
   - [ ] `javac -cp out Hello`

   <details><summary>Answer</summary>

   `java -cp out Hello`: the class path is `out/`, and `java` takes the class name, not a file name.

   </details>

4. <!-- q: gap id="86d8e15b" answers="Hello.java" -->
   `public class Hello` must be saved in a file named ___.

   <details><summary>Answer</summary>

   `Hello.java`, with the same capital letters as the class.

   </details>

5. <!-- q: exact id="af454416" answer="3" -->
   In JShell you type `7 / 2`. What does it answer?

   <details><summary>Answer</summary>

   $3$. Both numbers are `int`, so the division keeps only the whole part.

   </details>

6. <!-- q: open id="ddafcce8" -->
   Why does a project usually pick an LTS release such as 21 rather than the newest six-monthly release?

   <details><summary>Answer</summary>

   Model answer: an LTS release keeps getting security and bug fixes for years, while a non-LTS release stops getting them about six months later when the next one comes out. A project that runs for years wants updates without changing Java version every six months.

   </details>

## Check your understanding: worked problems
<!-- bite: 233cafbd-d93d-4a7f-8716-466055623556 -->

1. <!-- q: exact id="3c25c316" answer="69" -->
   Java 25 compiles a class. What major version does its `.class` file record? (Major version = Java version + 44.)

   <details><summary>Answer</summary>

   $69$: $25 + 44 = 69$.

   </details>

2. <!-- q: exact id="bd4eaa93" answer="11" accept="Java 11|JDK 11" -->
   A server's error says it only recognises class file versions up to 55.0. Which Java is it running?

   <details><summary>Answer</summary>

   Java 11: $\text{Java version} = 55 - 44 = 11$.

   </details>

3. <!-- q: mcq id="8a44e2f0" -->
   A tutorial uses `switch` with type patterns (`case Circle c ->`). Your `javac -version` prints 17. What do you do?

   - [ ] Nothing, 17 has it
   - [x] Install JDK 21, where pattern matching in `switch` became final
   - [ ] Add `--release 17` to `javac`

   <details><summary>Answer</summary>

   Install 21. Pattern matching in `switch` is a 21 feature; `--release` can only target an older Java than the compiler, never add features.

   </details>

4. <!-- q: open id="18f9196f" -->
   `java -version` prints 21 and `javac -version` prints 17. What problem will this cause, and how do you fix it?

   <details><summary>Answer</summary>

   Model answer: two JDKs are on the path, so you compile with one and run with the other; classes compiled by a newer `javac` then fail on an older `java` with `UnsupportedClassVersionError`. Remove one or put the JDK you want first on `PATH`, set `JAVA_HOME` to the same folder, and check both commands print the same version.

   </details>

## Practice — independent task
<!-- bite: 7e7d2775-2c97-4dc1-8857-0737316d4e13 -->

1. Record your `java -version` and `javac -version` lines in a note in `java-course/`.
2. In `Hello.java`, change the name to your own and the sum to `(10 + 5)`, predict both lines on paper, then run it from the terminal and from IntelliJ and compare.
3. Copy `Hello.java` to `Greeting.java`, compile the copy, read the error, then delete the copy.
4. Run `javap -v out/Hello.class | grep major` and work out your Java version from the number.

**Done when** both version lines are written down, `Hello` prints the lines you predicted, you have read the wrong-file error, and your `javap` number minus 44 matches your `javac -version`.

## Your project so far
<!-- bite: 9097afc5-9fd7-4b01-8540-45ac09ec8749 -->

```text
java-course/
├── Hello.java              ← lesson 01: the first program
└── out/
    └── Hello.class         ← made by javac; build output, not source
```

IntelliJ also adds a hidden `.idea/` folder and a `java-course.iml` file of its own settings.

## Tradeoffs, limits and extensions
<!-- bite: 70b1cb5b-4da3-4337-876a-89c47aae8728 -->

**One JDK download gives you a compiler, a runtime and tools that behave the same on every system**, and that is Java's set-up strength. The costs: an IDE as heavy as IntelliJ uses a lot of memory on a small laptop (VS Code is lighter); plain `javac` stops scaling past a few files, which is why real projects use **Maven or Gradle** ([[languages/01-java/03-tooling/01-build-tools|section 03]]) and a wrapper that pins the build tool; and Oracle's own JDK builds have licence terms for commercial use, which is one reason teams choose Temurin, Corretto or Microsoft's builds. Java 25's `void main()` makes first programs shorter, but most code you will read still uses `public static void main(String[] args)`, so this subject keeps it.

## Before moving on
<!-- bite: 0efe8295-4b94-4d5e-bc70-946151eb08f2 -->

A JDK is installed and recorded, `java-course/` is open in IntelliJ, `Hello` compiles into `out/` and runs, and you can read the two set-up errors. What is actually in that file (types, operators, strings, arrays, and how values pass into methods) is the next lesson.

**Next:** [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]]. Types and casting, operators, console input and output, strings, arrays, control flow, pass-by-value and `BigDecimal` money.

## Related
<!-- bite: 62145edf-2ee8-41d2-abb6-f91a44e6ac19 -->

- [[languages/01-java/00-introduction|Introduction to Java]] — what Java is for, and the route through this subject
- [[languages/01-java/01-language/index|01 — Language]] — this section
- [[languages/01-java/03-tooling/01-build-tools|Build Tools]] — Maven and Gradle, when one file is not enough
- [[languages/09-kotlin/01-installing-and-setting-up-kotlin|Installing and Setting Up Kotlin]] — the same JDK, with another language on top

## About this lesson
<!-- bite: f51fdbef-7a15-49a6-8913-6ebe64952815 -->

- **Run 2026-12-22** on Temurin `21.0.13.1` (Fedora): `javac -d out Hello.java` and `java -cp out Hello` printed `Hello, Ada` and `Sum: 3`; `java Hello.java` printed the same; `jshell` answered `7 / 2` with `3`; the `Greeting.java` error is quoted exactly; `javap -v` showed major version 65, and 61 with `--release 17`. Those values are asserted in `scripts/diagrams/java_course.py`. The install commands for Windows, macOS and Ubuntu and the IntelliJ steps are instructions for your machine, written from each tool's documentation, not run here.
- **Level:** Beginner. Installing a JDK, compiling and running a first program, the editor set up to match, and reading the two common set-up errors.

*Sources: adoptium.net, the OpenJDK JEP index (JEP 330 single-file launch, JEP 395 records, JEP 441 switch patterns, JEP 512), the `java`, `javac` and `javap` tool references, the IntelliJ IDEA documentation.*
