---
id: 8258c916-8c75-443e-9dee-9c8301a92e0a
---

# Installing and Setting Up Drogon

**Setting up means putting the tools on your machine and proving each one works before you depend on it.**

## Before you start
<!-- bite: ad13da3a-9998-4507-b449-32b7fc7de33f -->

You should already have:

1. Enough [[languages/05-cpp/index|the C++ course]] to read a small C++ program without the language itself becoming the puzzle.
2. A terminal you can type commands into, and permission to install software on this machine.

After this lesson you will be able to:

1. Record what your compiler and CMake print, and prove `curl` runs.
2. Say which Drogon package your machine offers, and record its name and the version it offers.
3. Build the `mama-put-api` project once, start it, ask it a question with curl, and stop it.
4. Prove Docker runs and the PostgreSQL image answers a version check.

## What setting up Drogon is
<!-- bite: 16bed9f7-8ef3-4234-b4f2-eb276e13e5a9 -->

You record the compiler that turns C++ text into a program and the CMake program that drives that build file by file, you find out what Drogon package your machine can actually install, you make one project folder standing ready, and you pull the PostgreSQL image the data lessons will use — and after each piece, a one-command check says "this works" instead of leaving you to discover a missing tool in the middle of [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]].

Two rules run through the whole lesson. First, **no compiler version, no CMake version, no C++ standard number, no Drogon version and no install command is fixed here**: you check what your machine offers, record the exact lines it prints, and build on those. Second, **no editor is named**: whichever editor you already use for the C++ course is the right one here. Where a sibling subject pins a version (Spring Boot pins Java 21 LTS; Express pins Node 24 LTS), this subject records yours instead of inventing one.

## Think of it like this
<!-- bite: a626343c-fb8d-4ac5-9cb3-a0d351f85a47 -->

Think of opening a new food stall. Before you can cook, the gas must light, the water must run, the counter must be wiped, and the fridge must be cold. You check each one separately, because "the stall is ready" is four facts, not one.

**Where the analogy stops working.** A stall's checks are senses; these checks are commands whose printed answers you record. The record matters for a C++ machine more than for most: when a later lesson meets a compiler error, "the version my machine printed in lesson 001" is part of how you know whether the code or the toolchain moved.

## Where we stopped
<!-- bite: 0f9129a7-498f-4114-9740-67a8b0645909 -->

After [[backend/frameworks/drogon/01-getting-set-up/000-introduction|000 — Introduction to Drogon]] you could say what Drogon is and what comes next, and you had installed nothing. This lesson changes exactly that: tools checked and recorded, one project folder standing ready with a program that builds, runs and answers, and the first real Mama Put route left for [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]].

## Seeing the set-up
<!-- bite: 763b5747-3394-4a77-b37a-cc26fc4ae502 -->

The whole lesson as one picture: four pieces, each ending in its own check, before any Mama Put route exists.

![Setting up for Drogon with no version pinned by the subject yet: the compiler and CMake checked with their version commands and the exact lines recorded, an editor and curl checked, a Drogon package found and recorded with the mama-put-api project built and run once, then Docker and the PostgreSQL image checked, four checked groups in all](../../../images/drogon1-setup.svg)

## Terms used in this lesson
<!-- bite: a12c2c76-09f0-479e-bae4-eb83aec7fe11 -->

1. **Compiler**: The program that turns C++ text into a runnable program. On this machine it answers to `g++` or to `clang++`, whichever the C++ course installed; both names are checked below and the one that answers is yours to record.
2. **CMake**: The build program. It reads the build file you write (`CMakeLists.txt`), works out what must be compiled in what order, and calls the compiler. The `cmake` command comes from it.
3. **Package**: A ready-made installable bundle of Drogon your operating system's own package source offers, or a source build you compile yourself from the project's own instructions. Which of those your machine got is a fact to record, not a guess to bake in.
4. **Build file**: The file named `CMakeLists.txt` that says how to turn this project's source files into one program: which files, which standard of C++ the coroutine lessons need, and which Drogon package to link.
5. **Editor**: The program you write code in. This lesson assumes you already have one from the C++ course and names no editor and no extension.
6. **curl**: A terminal program for making HTTP requests by hand. It is our probe: step 3 asks the running project a question with it.
7. **Docker**: A program that runs other programs in **containers**, sealed boxes with everything they need packaged inside.
8. **Image**: The packed-up program a container starts from, here the PostgreSQL image. No tag is pinned by this stub, so you record the tag you pull.

## Step 1: record the compiler and CMake
<!-- bite: 56c953e1-9e28-4243-a4f0-f0713374f9d8 -->

Check which compiler your machine has, and record both answers exactly as printed. Try the GNU compiler first, then the LLVM one if the first is missing — whichever prints a version is the compiler the build will use, and its exact line goes in your notes:

```bash
g++ --version
cmake --version
# if g++ answered "command not found", run this instead and record its line the same way:
clang++ --version
```

The coroutine lessons, starting with 002, need a compiler that accepts the coroutine keywords, `co_await` among them. If the compiler you recorded refuses those keywords at the first coroutine compile in [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]], that refusal is your signal to upgrade the compiler on this machine and re-record — not to rewrite the lesson around an older compiler.

**Done when** one compiler command and `cmake --version` each print a version line, and you have written both exact lines down — your toolchain record for this subject.

## Step 2: an editor and curl
<!-- bite: 16b9ee79-b0e7-4720-b85a-ff36fdddc831 -->

Open your editor on an empty folder for a moment and confirm it works, then check curl:

```bash
curl --version
# should print a curl version line (on Windows the same command works in recent terminals)
```

**Done when** your editor opens a folder and `curl --version` prints a version. No editor and no extension are prescribed by this stub; bring the one the C++ course already put on your machine.

## Step 3: find Drogon, then make and run the project
<!-- bite: 1e17101c-7196-4e71-87f0-04f425a83398 -->

First, find out what your machine offers. Ask your operating system's own package source what Drogon package it carries, under whatever name it carries it, and record three things: the package name it offered, the version it offered, and whether that offer was a ready-made package or a source build you compile yourself. If the only offer is a source build, follow the instructions the source itself ships with, and record how long configuring and building it took and anything it needed installed first. Do not copy an install command from a blog into your notes as if this subject had pinned it — the command your machine actually accepted is the record, dated by the version lines from step 1.

## Step 3: make and run the project
<!-- bite: 9ba404e0-952f-4f69-8c59-e53b0916a9ae -->

Make the folder, `mama-put-api`, and write the two files below into it. `mama-put-api/src/main.cpp` is the smallest program that listens: it names a listener address and a port, asks for one event loop per core (`setThreadNum(0)`), and starts the server with `run()`. It declares no route of its own yet, so every address earns the framework's own answer until [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]].

```text
mama-put-api/
├── CMakeLists.txt
└── src/
    └── main.cpp
```

```cmake
# CMakeLists.txt -- no floor version number is printed in this lesson, because the
# this subject pins no CMake version. Before configuring, uncomment the next line
# and fill in a floor your recorded `cmake --version` accepts (the major.minor it
# printed works), and note in your step 1 record that you added it: newer CMake
# refuses to configure without a floor line at all, older CMake only warns.
# cmake_minimum_required(VERSION <your recorded major.minor>)
project(mama-put-api LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Drogon CONFIG REQUIRED)

add_executable(mama-put-api src/main.cpp)
target_link_libraries(mama-put-api PRIVATE Drogon::Drogon)
```

```cpp
// src/main.cpp
#include <drogon/drogon.h>

int main()
{
    drogon::app()
        .addListener("0.0.0.0", 8080)
        .setThreadNum(0)  // 0 = one event loop per CPU core
        .run();
    return 0;
}
```

## Step 3: build it once, and ask it a question
<!-- bite: 002e9d84-2d96-45d8-8004-93d5dffa3ff9 -->

Before configuring, add your floor line to the build file as its comment instructs, using the major.minor from your step 1 record. Then configure, build and run, from inside `mama-put-api`:

```bash
cmake -S . -B build
cmake --build build
./build/mama-put-api
# should start listening on the port named above; leave it running and use a second terminal
```

```bash
curl -i http://localhost:8080/
# should answer with an HTTP status line from the framework itself: record the exact status and body your run shows
```

Then stop the app with Ctrl+C in its terminal. This check proves the whole chain — CMake found the Drogon package you recorded, the compiler built the program, the server started, curl reached it — without depending on any route of ours existing yet.

**Done when** configure and build finish, the program starts, curl reaches it on port 8080 and gets an HTTP answer, Ctrl+C stops it cleanly, and your notes hold the package name, the version it offered, and which kind of install it was.

## Step 4: Docker and PostgreSQL
<!-- bite: 378bfb7b-39d1-498d-8231-e03b585bfefd -->

Mama Put stores its data in PostgreSQL from [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|Data with PostgreSQL 1]], running in Docker rather than installed on your laptop. Install Docker now — Docker Desktop on Windows and macOS, your distribution's Docker Engine on Linux — and start it, so the image check below has a running daemon to talk to.

Check Docker, then fetch the PostgreSQL image and ask the image itself for its version. `<postgres-image>` means the reference you chose to pull, written in full — for example the image name with the tag your download used. No tag is pinned by this subject's stub, so the tag you record here is this project's starting point until the data lessons pin one in the open:

```bash
docker run --rm hello-world
# should print the Hello from Docker greeting

docker pull <postgres-image>
docker run --rm <postgres-image> psql --version
# should print a PostgreSQL version line: record the exact version and tag
```

**Done when** `hello-world` prints its greeting and `psql --version` inside the image prints a version, with the exact image reference recorded beside it.

## Worked example 1: counting the checks
<!-- bite: c08f92d8-3230-41c5-aab4-ba52b0863d73 -->

Four pieces were promised, and a promise you cannot count is a promise you cannot check. Count the checked groups the way the standard's one-operation-per-line rule counts anything: copy the line, change one thing.

$$\begin{aligned}
\text{checked} &= 0 &&\text{where we stopped} \\
\text{checked} &= 0 + 1 &&\text{step 1: compiler and CMake answered} \\
\text{checked} &= 1 &&\text{one group done} \\
\text{checked} &= 1 + 1 &&\text{step 2: editor and curl answered} \\
\text{checked} &= 2 &&\text{two groups done} \\
\text{checked} &= 2 + 1 &&\text{step 3: Drogon found, project built and run} \\
\text{checked} &= 3 &&\text{three groups done} \\
\text{checked} &= 3 + 1 &&\text{step 4: Docker and the image answered} \\
\text{checked} &= \mathbf{4} &&\text{four of four groups} \\
\end{aligned}$$

## Seeing the checks counted
<!-- bite: 4aecaeef-1241-4fc3-8bd7-c6e24732cfab -->

The same count as a picture, so the worked example and the steps cannot drift apart: each box is one group changing hands.

![The four setup checks in order: 0 of 4 before anything, then compiler and CMake recorded, editor and curl checked, a Drogon package found with the project built and run, and Docker with its PostgreSQL image, reaching 4 of 4 checked groups](../../../images/drogon1-setup-checks.svg)

## Worked example 2: reading a failed check
<!-- bite: 3cf919bf-adee-4f73-bbef-fd933b94f6a7 -->

Predict first, then look. Suppose step 3's configure stops with "Could not find a package configuration file provided by Drogon". Which group failed, and what is untouched?

| Group | Checked? | Why |
|---|---|---|
| Compiler and CMake | yes | step 1 already printed both version lines |
| Editor and curl | yes | step 2 already printed |
| Drogon and project | no | CMake could not find the Drogon package the build file asks for |
| Docker and image | not yet | step 4 has not run |

So the count at that moment is $4 - 1 = 3$ groups unaffected at most, and exactly $2$ done — subtracting the one group that failed from the done-before-it count. The fix is in the install record, not in the build file: go back to what your package source offered in step 3, install that offer (or finish its source build), and rerun configure. The compiler and editor groups do not need redoing, because each check was independent by design.

## Common pitfalls and traps
<!-- bite: 6edbb7a5-d827-43ab-9e76-4ebd9a229881 -->

1. **Copying an install command for Drogon from the internet and calling it the subject's.** This subject pins no install method and no version. The record is what your machine offered and accepted; a command copied from a blog is a guess wearing a uniform, and it will not match the next machine.
2. **Checking in the same terminal you installed into.** A terminal opened before an install may not see the new command. If a version command is "not found", open a fresh terminal and check again before reinstalling anything.
3. **Looking for a prescribed editor or extension.** This stub names only "an editor". Hunting for a named setup wastes the lesson; the requirement is a working editor that opens the folder.
4. **Reaching for a pinned CMake floor or C++ standard number to copy.** None is pinned here. Record what your machine printed, add only the floor your own CMake accepts if it asks, and let the coroutine compile in [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]] be the test of your compiler.
5. **Debugging the empty app as if it were broken.** Step 3's program declares no route, so curl earning a framework answer instead of our text is the expected result. [[backend/frameworks/drogon/02-the-core-backend/002-drogon|Lesson 002]] writes the first route; nothing is wrong here.
6. **Pulling the PostgreSQL image with no record of the tag.** An unrecorded floating tag is a pin nobody chose. Write the full image reference beside the version your check printed.

## Check your understanding
<!-- bite: 90078bde-1196-48ef-a4d0-112425d8d08f -->

Try each one before you open the answer.

1. <!-- q: mcq id="aaf11add" -->
   This subject's stub pins no compiler, CMake or Drogon version. What does step 1 tell you to record?

   - [x] The exact lines `g++ --version` (or `clang++ --version`) and `cmake --version` print on your machine
   - [ ] The exact version numbers printed in this lesson's code blocks
   - [ ] Nothing: versions are the toolchain's business, never to be written down

   <details><summary>Answer</summary>

   Your own printed lines. The lesson prints no version numbers on purpose: this subject pins none, so the record from your machine is the pin.

   </details>

2. <!-- q: exact id="815c1fa3" answer="4" -->
   The stub promises the toolchain, an editor and curl, the project with Drogon, and Docker with the PostgreSQL image, each with a check. How many checked groups is that, counting editor and curl as one group as step 2 does?

   <details><summary>Answer</summary>

   $4$: toolchain, editor-and-curl, Drogon-and-project, Docker-and-image — $1 + 1 + 1 + 1 = 4$.

   </details>

3. <!-- q: gap id="a228ac25" answers="cmake --version" -->
   After installing, the one-command proof for the build program is `___`.

   <details><summary>Answer</summary>

   `cmake --version`. It should print a version; "command not found" in a stale terminal is the trap step 1's pitfall names.

   </details>

4. <!-- q: mcq id="dcc1156d" -->
   Configure stops saying it cannot find a Drogon package configuration. Which record tells you what to fix?

   - [x] What your package source offered in step 3 — its name, its offered version, and whether it was a package or a source build
   - [ ] A different build file copied from another machine
   - [ ] A newer compiler, installed at random

   <details><summary>Answer</summary>

   The step 3 record. The build file asks CMake for a Drogon package by name; whether your machine has one to find is exactly what the record says, and the fix is to install that offer, not to edit the ask.

   </details>

5. <!-- q: open id="c925bea1" -->
   The project builds and curl reaches it, but every address answers the framework's own response instead of "Mama Put is open". Is step 3 broken? Answer in two sentences.

   <details><summary>Answer</summary>

   No. The step 3 program declares no route of its own, so the framework answering is the expected check result. [[backend/frameworks/drogon/02-the-core-backend/002-drogon|Lesson 002]] writes the first route.

   </details>

6. <!-- q: exact id="2940d1d9" answer="0" -->
   Lesson 001 builds how many Mama Put routes of its own?

   <details><summary>Answer</summary>

   $0$. The program that builds and runs declares no route; the first Mama Put route is [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s work.

   </details>

## Check your understanding: worked problems
<!-- bite: 224385c7-067a-49b7-bfa0-ece75791c4f5 -->

1. <!-- q: exact id="c5fa3b83" answer="2" -->
   You finished step 1 (compiler and CMake recorded) and step 2 (editor and curl checked), then stopped for the day. How many of the 4 checked groups are done?

   <details><summary>Answer</summary>

   $1 + 1 = 2$ groups: toolchain, then editor and curl. Two remain: Drogon-and-project and Docker.

   </details>

2. <!-- q: exact id="5ac3deec" answer="2" -->
   A learner's step 3 configure fails because no Drogon package is installed yet, after steps 1 and 2 passed. How many groups are checked at that moment?

   <details><summary>Answer</summary>

   $2$: toolchain and editor-and-curl are checked; the Drogon group failed, and Docker has not run yet — $4 - 1 - 1 = 2$ counted against the groups attempted.

   </details>

3. <!-- q: exact id="0fcf68b5" answer="0" -->
   How many version numbers — compiler, CMake, Drogon or PostgreSQL image tag — does lesson 001 itself fix by printing a number in the lesson?

   <details><summary>Answer</summary>

   $0$. The lesson records the version lines and the image reference your own checks print; the data lessons pin the image in the open when a migration first needs one.

   </details>

4. <!-- q: open id="0f22d7e9" -->
   A classmate insists the lesson must contain a Drogon version number and a `postgres:` tag, "like the other subjects". In two or three sentences, what do you answer?

   <details><summary>Answer</summary>

   Some other subjects pin versions; this one pins none, so you record the compiler, CMake and Drogon package your own machine offers instead of inventing numbers. When the data lessons need a fixed image, they will pin it in the open.

   </details>

## Practice — independent task
<!-- bite: 14375598-0730-4397-8f44-3292d62ce3e4 -->

Close every terminal and your editor. Then, from cold, redo the four checks without looking at the steps: both version commands, open the folder, configure and build, start the app and curl it, stop it, and the Docker image version. Fix anything that moved since your first pass.

**Done when** all four groups check again from cold, and your notes hold three records — the exact compiler and CMake lines, the Drogon package name with the version it offered and the kind of install it was, and the full PostgreSQL image reference with its printed version — with zero Mama Put routes written.

## Your project so far
<!-- bite: 8fe82d7d-5861-455b-8887-66479ac06698 -->

```text
mama-put-api/
├── CMakeLists.txt     ← asks CMake for a Drogon package and builds one program from src/main.cpp
└── src/
    └── main.cpp       ← listens on 0.0.0.0 port 8080, one event loop per core, no routes yet
```

On your computer: the recorded compiler and CMake, your editor, curl, a Drogon package (name, offered version and install kind recorded), and Docker with the PostgreSQL image.

## Tradeoffs, limits and extensions
<!-- bite: e359e583-67e3-4d81-ba37-0cf5165cddd2 -->

Recording your own toolchain instead of printing pinned versions costs uniformity: two learners may sit on different compilers, and a difference between them is discovered at the first coroutine compile, not prevented. The alternative — this author inventing version numbers no machine here confirmed — would be uniform and wrong. The data lessons repay part of the debt by pinning the PostgreSQL image in the open when the first migration needs one.

## Before moving on
<!-- bite: b5a37f9a-517d-4e19-b665-a4d812eb014a -->

**Done when** the compiler and CMake printed recorded version lines, curl printed a version, a recorded Drogon package built the project, the program ran and answered HTTP on port 8080, and the PostgreSQL image printed its version — the count at $4$ of $4$.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/002-drogon|002 — Drogon and the C++ Landscape]]. The folder runs an empty program; now the first route goes in, and the callback-versus-coroutine choice that shapes every handler after it gets made in the open.

## Related
<!-- bite: 10c5d8fa-458d-42f4-913c-0f57091a12e6 -->

- [[backend/frameworks/drogon/01-getting-set-up/000-introduction|000 — Introduction to Drogon]] — what this subject is and what to have ready
- [[languages/05-cpp/index|the C++ course]] — the language the toolchain compiles
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|Installing and Setting Up Express]] — the same four-check shape with Node 24 LTS pinned, for contrast

## About this lesson
<!-- bite: 1066a58a-246f-4c95-a861-fdcad9c8287f -->

- **Not run against real Drogon yet:** no Drogon package was installed or pulled while writing and no network was used, so the package offer, configure spelling, build output and framework answer here are what they should print, not what they printed. What was run: `g++` and `cmake` are present on the authoring machine, and the printed `CMakeLists.txt` and `src/main.cpp` were compiled in scratch against hand-written fake Drogon headers (a `find_package` stand-in and a minimal `drogon::app()`), with the build driven the same way step 3 describes. The first check for every real shape is LIVE entry 172 in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`, checks first: the install path and package availability, then the first compile.
- **Level:** Beginner. Part of [[backend/frameworks/drogon/index|Drogon]]: installing and setting up only, project folder ready for 002.
- **Pin handling, stated plainly:** the stub and index pin no compiler version, no CMake version, no C++ standard number beyond the coroutine keywords the index names, no Drogon version or install method, no editor, and no PostgreSQL image tag, so this lesson pins none either. It records three things from the learner's own machine: the compiler and CMake lines, the Drogon package offer, and the pulled image reference. The numbers it does assert — 4 checked groups — are modelled in `scripts/diagrams/drogon_batch1.py`, asserted before drawing.
- **Sources:** this lesson's stub and the subject index (the four checked pieces and the `mama-put-api` name), [[backend/frameworks/drogon/01-getting-set-up/000-introduction|lesson 000]], the earlier Drogon note's listener program shape, and the Express, Spring Boot and ASP.NET Core 001 shapes for the check-per-piece structure.
