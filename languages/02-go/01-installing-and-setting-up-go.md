---
id: 7af62a70-8bb5-41f2-9185-cb647f650a4c
---

# Why Go, and the Toolchain

**Go is a small language from Google for servers and tools, with one built-in tool for everything.**

## Before you start
<!-- bite: 88e8583b-e4aa-4e56-b0da-b8eff4bb6e1d -->

You need the shared programming ideas first: variables, loops, functions and similar basics from [[programming-fundamentals/index|Programming Fundamentals]], and the orientation in [[languages/02-go/00-introduction|00 — Introduction to Go]]. You should be able to open a terminal, make a folder, move into it, and run a command there. No Go is assumed yet: Step 2 checks what your machine already has before anything gets installed.

After this lesson you will be able to:

1. Explain the four design goals behind Go, and name what each one produced in the language.
2. Check which Go version your machine has, record it, and install Go only if the check fails.
3. Create the `menu/` folder with its module file, and run, build, install, vet and format the program inside it.
4. Cross-build the same program for another operating system from the same source, and say what you could and could not verify on your machine.

## What the Go toolchain is
<!-- bite: 67f2fb06-3337-47e0-9ba9-7a0d64f735df -->

Remember the small workbench from the introduction: every tool in the same place, every time, no argument about where things belong. But where does the building itself happen? In Go, one command-line tool — the **toolchain** — does the jobs that other languages spread across a build manager, a package manager, a formatter, a linter and a test runner. You compile with the same tool that formats your code and the same tool that prints the documentation. That single tool is what this lesson sets up, and the small `menu/` command-line program it builds is the program the next four lessons carry forward, one change at a time.

## Think of it like this
<!-- bite: bbcad427-a022-4387-89a7-77cf8734d386 -->

Think of one well-kept workbench in a workshop where the saw, the hammer and the measuring tape all hang in their marked places, and every workshop uses the identical layout. You never hunt for a tool, and you never argue about where it belongs: you pick it up and work.

**Where the analogy stops working.** A bench does nothing by itself — someone still has to pick up the tools and do the work. The toolchain is the same: it compiles and checks only the program you wrote, and it will not decide what your menu should do. The layout is fixed so the work can start immediately, not so the work does itself.

## Where we stopped
<!-- bite: a4ae9f1e-35a4-4ae7-aac3-4a466f669c08 -->

No Go project exists on your machine yet, and nothing has been installed by this lesson so far. By the end of it, a folder called `menu/` will stand holding a module file and one runnable program that prints a greeting and opens the kitchen. Lessons 02 to 05 each change that same program, so the folder you make here is the thread the next four lessons pull.

## Terms used in this lesson
<!-- bite: 34dd1c22-7efc-4d40-a83d-0e2d92e9f4d0 -->

1. **Toolchain**: The set of commands that ships with Go — compiling, running, formatting, testing, vetting and reading documentation all come from the one `go` command.
2. **Package**: A folder of Go source files that compile together. The package named `main` is the special one that builds into a runnable program.
3. **Module**: The unit a Go project is organised as, declared in a `go.mod` file at the project root. The module records the project's path and the Go version it was set up with.
4. **Standard library**: The packages that ship with Go itself, such as `fmt` for printing, imported by path rather than installed.
5. **Cross-compilation**: Building a program for a different operating system or processor than the one you are building on, from the same source, with no extra toolchain to install on the target.
6. **Vet**: The built-in static check, run as `go vet`, which looks for the bug patterns Go programmers actually make — like copying a lock — rather than matters of taste.

## Step 1: The problem Go was built for
<!-- bite: 048da10c-700a-4a0c-9ec2-f9a800e97cd2 -->

Go came out of Google in 2009, and its design goals are unusually legible: large codebases, many engineers, slow builds, and servers that need to handle a lot of concurrent connections.

Everything distinctive about the language falls out of those four:

| Goal | What it produced |
|---|---|
| Fast compilation | No header files, no circular imports, strict unused-import errors |
| Many engineers, one codebase | `gofmt` — one formatting, non-negotiable, argument over |
| Concurrent servers | Goroutines and channels in the language, not a library |
| Readable at scale | A small spec, few features, explicit error handling |

## Step 1: The bet Go places
<!-- bite: 79aef50b-5889-44ba-a384-b1a8af701edf -->

The last one is the controversial one. Go is *deliberately* less expressive than Java or Rust. The bet is that a language you can hold entirely in your head produces code that a stranger can read at 3am during an incident — and that this matters more than elegance. Whether you agree depends on whether you've been the stranger.

**Done when** you can name all four goals from memory and say which language feature each one produced.

## The deliberate omissions
<!-- bite: 0d3660bf-fb7b-46db-8f9c-72dcc13df1e9 -->

Things Go does not have, on purpose:

- **No exceptions.** Errors are ordinary values you return and check. Verbose, but the control flow is visible on the page. → [[languages/02-go/05-errors|Errors]]
- **No inheritance.** Composition and interfaces only. There is no `extends`. → [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]]
- **No constructors, no destructors, no operator overloading, no ternary.**
- **No generics until 1.18** (2022). They exist now, and the community remains cautious about them. → [[languages/02-go/09-generics|Generics]]

Coming from Java this feels like a language with things missing. That's the correct reading — the question is whether you miss them in practice, and for network services the honest answer is mostly no.

## Install and the toolchain
<!-- bite: ee21689a-1417-46cc-a90d-95b41de04b6b -->

First check, do not assume. Run this in your terminal:

```bash
go version
```

On the machine this lesson was run-verified on it printed `go version go1.26.10-X:nodwarf5 linux/amd64`. Yours will print your own line. Write that exact line down somewhere — in a notebook, a project note, anywhere you will find it again — because every later claim about what your Go does, from loop variables to slice growth, is a claim about *that* version.

## Install and the toolchain: record yours, pin nothing
<!-- bite: 3ed0b66f-0a06-4edf-8808-80a8a9dd6c57 -->

Practice this habit now: check the version your machine actually has, record it, and pin nothing to the author's line. If the command prints a version, Go is already installed and you can skip to Step 3.

## Install and the toolchain: where its pieces live
<!-- bite: cbf48efc-f9b8-44aa-a39b-53ad639222df -->

Also run the next command once, to see where this installation keeps its pieces:

```bash
go env GOPATH GOROOT GOBIN
```

That prints three paths: where your own packages live, where the standard library lives, and where `go install` will drop built binaries. You do not memorise them; you look at them when a command surprises you.

**Done when** `go version` has printed on your machine and you have written the exact line down.

## Install and the toolchain: if the check fails on Linux
<!-- bite: 777034c2-9e4c-4857-851d-b5d20ab8ac61 -->

If `go version` failed with "command not found", install Go now. On Fedora, the package route is one command:

```bash
# Fedora
sudo dnf install golang
```

On other Linux distributions, use your distribution's Go package (for example `sudo apt install golang` on Debian and Ubuntu). Package versions vary by distribution and release, which is exactly why the step above records your version instead of assuming one: install what your system offers, then run `go version` again and write down what it says.

## Install and the toolchain: the download route
<!-- bite: 56e63739-c491-4ae8-8c0c-116c4790f55d -->

The other Linux route, and the one that works the same on every distribution, is the official download: get the tarball for your system from `go.dev/dl`, untar it into `/usr/local`, and make sure `/usr/local/go/bin` is on your `PATH`. Whichever route you took, finish with the same check:

```bash
go version
```

**Done when** a fresh terminal can run `go version` and print a version, whichever install route you used.

## Install and the toolchain: on macOS and Windows
<!-- bite: 8c40f1c5-e205-45d9-b1da-f7d4e9154e37 -->

On macOS, either install the official `.pkg` installer from `go.dev/dl`, or use the Homebrew package if you already use Homebrew: `brew install go`. On Windows, run the official `.msi` installer from `go.dev/dl`; it adds Go to your `PATH`. All three routes end the same way: open a new terminal and run `go version` there, because `PATH` changes are picked up by new terminals, not ones already open.

If `go version` still fails in the new terminal, the install placed the files but your `PATH` does not reach them. That is a `PATH` problem, not a Go problem: find where the installer put the `go` command and add that folder to `PATH`, then try the new terminal again.

**Done when** a new terminal prints your recorded `go version` line, on whichever operating system you are on.

## Step 3: Set up the editor
<!-- bite: cdc8d21e-ca93-4359-b9d3-4b787025708f -->

You need an editor that can open a whole folder, and a terminal beside the code. Any current editor does this. In Visual Studio Code, install the official Go extension after Go itself: it reads your `go.mod`, underlines problems while you type, and completes package and function names from the standard library you just installed. Open the `menu/` folder from Step 4 as the workspace once it exists, so the extension's view of the project and your terminal's working directory are the same folder.

If you use a different editor, the lesson needs only three things from it: tabs for indentation (Go's formatter writes tabs, and the `gofmt` bite below explains why), a visible terminal opened in the project folder, and a way to save files before you run commands. Everything else is taste.

**Done when** your editor can open the folder from the next step and its integrated terminal starts there.

## Step 4: Create the menu folder and its module
<!-- bite: 73f8c63b-32b7-406e-8536-b740eece53aa -->

Make the folder that carries the next five lessons, move into it, and declare it a module:

```bash
mkdir menu && cd menu
go mod init menu
```

`go mod init` writes a `go.mod` file holding the module path `menu` and the Go version of the toolchain that created it. From this point, `go run .` — with the dot meaning "the package in this directory" — runs the program in this folder, and `./...`, which appears in nearly every real command, means "this package and everything under it".

**Done when** a `go.mod` file stands in `menu/` and `pwd` (or `cd` with no arguments on Windows) shows you inside it.

## A first program
<!-- bite: 5094432d-e20b-41fc-be3a-d9ad36aec2a6 -->

Save this as `main.go` in `menu/`:

```go
package main

import "fmt"

func main() {
	fmt.Println("hello")
}
```

Three things are already unusual:

**`package main` is special.** A package named `main` with a `func main()` compiles to an executable. Anything else compiles to a library. There is no separate "is this an app or a lib" config.

**Imports are paths, not names.** `"fmt"` is a standard-library path; your own would be `"github.com/you/project/internal/store"`. The last path segment becomes the identifier.

**An unused import is a compile error.** Not a warning. This is the fast-compilation goal showing through, and it's the first thing that will annoy you.

## A first program: the unused import, seen failing
<!-- bite: e478cab7-56c5-4c6a-979d-e6bb3c0f2ff2 -->

This is a **fragment** — it is not a complete program, and that is the point. Save it as `unused_import.go` in `menu/` beside `main.go` and run it by name:

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	fmt.Println("hello")
}
```

```bash
go run unused_import.go
```

The run fails before anything prints:

```text
# command-line-arguments
unused_import.go:5:2: "os" imported and not used
```

## A first program: delete it after the error
<!-- bite: 62e57c12-e013-4eb1-a4a4-d40b3c873c50 -->

That message is run-verified: the compiler refuses the file because `"os"` is imported and never used. The intent is that dependency lists never rot. You will still find it irritating for about a week. Delete `unused_import.go` when you have seen the error once — the menu folder carries one program, and this file was only ever a demonstration.

**Done when** you have seen the error with your own eyes, can say why the compiler stopped, and have deleted the demonstration file.

## Step 5: Run it, build it, install it
<!-- bite: b0f0f510-bd1b-489d-8ce0-437b9e6d44b4 -->

Now make the hello program into the menu program every later lesson changes. In `main.go`, add one line after the greeting:

```go
	fmt.Println("menu: kitchen open")
```

That is a fragment to add inside `func main()`, under the `hello` line — worked example 1 below prints the whole finished file. Then run the toolchain's three ways of using a program, from inside `menu/`:

```bash
go run .                # compile to a temp binary and run it
go run main.go          # the same, naming the file
go build -o bin/menu .  # produce a binary at bin/menu
./bin/menu              # run what you just built
go install .            # build and drop the binary in $GOBIN
```

**Done when** `go run .` and `./bin/menu` both print the greeting and the opening line, and you can say where `go install .` left its copy.

## Worked example 1: hello, built and run three ways
<!-- bite: d82a6469-10b6-4bf0-821d-db792b038202 -->

This is the complete `main.go` after Step 5. Save it (or check yours against it), then run the commands under it from inside `menu/`:

```go
package main

import "fmt"

func main() {
	fmt.Println("hello")
	fmt.Println("menu: kitchen open")
}
```

```bash
go run .
go build -o bin/menu .
./bin/menu
```

## Worked example 1: what it prints
<!-- bite: c8a54ed5-6087-44c2-a135-1374758b19e0 -->

Predict before you run: `go run .` prints two lines and leaves no binary behind; the build prints nothing and leaves `bin/menu`; running that binary prints the same two lines again. On the authoring machine the two runs printed exactly:

```text
hello
menu: kitchen open
```

## Worked example 2: the toolchain checks the same program
<!-- bite: 2a21f19c-0a6f-4156-9a20-2c196d5a3fb6 -->

A program that runs is not yet a program that passes. Run the checking commands from Step 5's family on the same `menu/` folder:

```bash
go test ./...           # test every package, recursively
go vet ./...            # static analysis for real bug patterns
go fmt ./...            # format (gofmt); do not argue about style
go mod tidy             # add missing deps, drop unused ones
go doc net/http.Server  # docs in the terminal
```

`go test ./...` on a project with no tests yet prints `? menu [no test files]` and succeeds — that is the honest output for lesson 01, not an error. `go vet ./...` prints nothing when it finds nothing, and `go fmt ./...` prints the names of files it reformatted (on a freshly written file, none). One tool did all of that: compile, run, test, vet, format, tidy and docs, where elsewhere you would collect `mvn` or `gradle` plus `npm` plus `prettier` plus `eslint` plus `jest`.

## Worked example 3: cross-built for three targets
<!-- bite: ec9a2c10-d677-43ac-9eb6-b28247d06671 -->

From inside `menu/`, build the same source for three operating systems:

```bash
GOOS=linux GOARCH=amd64 go build -o bin/menu-linux .
GOOS=darwin GOARCH=arm64 go build -o bin/menu-mac .
GOOS=windows GOARCH=amd64 go build -o bin/menu.exe .
```

All three builds succeed and leave three files in `bin/`. This is cross-compilation, which is genuinely a feature: no toolchain to install, no container needed. On the authoring machine (linux/amd64) only the linux binary could be run and checked; the darwin and windows binaries were built and listed, not executed — a machine cannot run another operating system's binary just because it compiled it.

## Seeing the toolchain commands
<!-- bite: 1e99c3c9-5996-4fea-96db-af9376cc5f52 -->

The commands from worked examples 1 to 3 as one map: one tool for running, building, installing, testing, vetting, formatting, tidying and documenting, and one source building for every target.

![The Go toolchain commands map showing one tool running, building and installing the menu program, testing and vetting every package, formatting and tidying the module, printing documentation in the terminal, and cross-building the same source for linux amd64, darwin arm64 and windows amd64](images/go-toolchain.svg)

## `gofmt` is not negotiable
<!-- bite: cb491728-ffbe-4aee-ad5f-f65195ad6b20 -->

```bash
gofmt -l .        # list files that aren't formatted
gofmt -w .        # rewrite them
```

Go uses tabs, brace placement is fixed, and there is no config file. Every Go codebase looks the same. Whether you like the choices is beside the point — the language removed a category of argument, permanently, and the time saved is real. `go fmt ./...` from worked example 2 is the same formatter reached through the `go` command.

Wire it into a pre-commit hook the same way as any other check → [[git/27-hooks-and-signing-1|Hooks and Signing 1]].

**Done when** `gofmt -l .` in `menu/` prints nothing, and you can say which command you would run to fix it if it printed `main.go`.

## Where Go actually fits
<!-- bite: 203df51c-bcb3-4f2c-a540-fbf3315459db -->

Being honest about it, since a language note that only lists strengths is useless:

**Good at:** network services, CLI tools, infrastructure, anything where deployment simplicity and predictable concurrency matter more than expressiveness. Compilation is fast enough that the edit-test loop feels like a scripting language.

**Bad at:** heavy generic abstraction (the type system fights you), numerical and scientific work (no operator overloading, weak numeric tower), GUI applications, and anything where you'd want a rich domain model with inheritance. Go code is often more verbose than the equivalent Java or Python and that verbosity is intentional, not a gap to be optimised away.

## Where Go actually fits: the honest complaint
<!-- bite: 8c1b5ebe-fbea-4ece-86cb-daa87ac967b7 -->

**The honest complaint:** `if err != nil` three times per function is genuinely tedious, and no amount of "explicit is better" rhetoric makes it not tedious. You get used to it. Some people never do.

This is why so much of the infrastructure in [[devops/index|devops/]] — Docker, Kubernetes, Terraform, Prometheus, the `gh` CLI — is written in it. One static binary, no runtime to install on the target. That last point is worth sitting with: a Go binary has no JVM to install and no `node_modules`. It's a single file you can `scp` to a server. Compare the Dockerfile you'd write for [[backend/frameworks/spring-boot/index|a Spring Boot service]] against `FROM scratch` plus one binary.

## The Go in this lesson
<!-- bite: 87dcd04d-169e-4ed1-a267-c07b94c6e3df -->

1. **`go version` and `go env`**: The check-and-record habit. Your recorded line is the version every later lesson's claims are about.
2. **`go mod init menu`**: Writes `go.mod`, the file that makes a folder of Go files a project the toolchain can run with `go run .` and `./...`.
3. **`go run`, `go build`, `go install`**: Run without leaving a binary, build one where you point, or install one into `$GOBIN` — one tool, three destinations.
4. **`go test`, `go vet`, `go fmt`, `go mod tidy`, `go doc`**: The checking half of the same tool, reached with `./...` for "this package and everything under it".
5. **`GOOS` and `GOARCH`**: The environment variables that aim a build at another operating system and processor from the same source.

## Common pitfalls and traps
<!-- bite: 1aaae99e-6cc1-457d-9614-681e15f1523f -->

1. **Assuming a version instead of recording one.** Package managers ship different Go versions, and later lessons depend on version-specific behaviour. Run `go version`, write the line down, and check it again when something surprises you.
2. **Expecting the unused-import complaint to be a warning.** It is a compile error, by design, so dependency lists cannot rot. Delete the import or use it; there is no switch to silence it into a warning.
3. **Running commands from the wrong folder.** `go run .` compiles the package in the directory you are standing in. If the output is not your program, check `pwd` before you check your code.
4. **Fighting the formatter.** `gofmt` has no config file and the argument it removes is permanent. Run `gofmt -w .` (or `go fmt ./...`) and move on to the problem you actually have.
5. **Claiming a cross-built binary was tested.** Building for darwin or windows on a linux machine proves the source compiles for that target. It proves nothing about running there. Say "built", not "tested", unless you ran it.

## Check your understanding
<!-- bite: e49e789a-31a8-4db7-a48e-2d66fb8c4e05 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ce518f5d" -->
   Go was designed in 2009 around four goals. Which pairing is correct?

   - [x] Fast compilation, and no header files or circular imports
   - [ ] Maximum expressiveness, and a rich standard class library
   - [ ] Graphical applications, and inheritance-based domain models

   <details><summary>Answer</summary>

   Fast compilation produced no header files, no circular imports and strict unused-import errors. The other goals — many engineers sharing one codebase, concurrent servers, and readability at scale — produced `gofmt`, goroutines and channels in the language, and a small explicit spec.

   </details>

2. <!-- q: exact id="85d7a8bb" answer="1.18" -->
   Generics arrived in which Go version, and in which year?

   <details><summary>Answer</summary>

   $1.18$, in 2022. Go shipped in 2009 without generics at all, which is part of why the community remains cautious about what they enabled.

   </details>

3. <!-- q: gap id="c39629df" answers="go.mod" -->
   The file `go mod init` writes at a project root, recording the module path and the toolchain's Go version, is named ___.

   <details><summary>Answer</summary>

   `go.mod`. From the folder holding it, `go run .` runs the package in that directory and `./...` reaches everything under it.

   </details>

4. <!-- q: mcq id="7002193f" -->
   You run `go run unused_import.go`, where the file imports `"os"` and never uses it. What happens?

   - [ ] The program runs and prints a warning about the import
   - [x] Compilation fails with `"os" imported and not used`, and nothing runs
   - [ ] The import is silently dropped and the program runs

   <details><summary>Answer</summary>

   Compilation fails. An unused import is an error, not a warning — the fast-compilation goal showing through, so dependency lists never rot.

   </details>

5. <!-- q: open id="8e81bf10" -->
   In your own words: what does `gofmt` give up, and what does it buy with the trade?

   <details><summary>Answer</summary>

   Model answer: `gofmt` gives up personal style — tabs, fixed brace placement, no config file, no opt-out. In return every Go codebase looks the same, and a whole category of formatting argument is removed permanently, which is the "many engineers, one codebase" goal applied to appearance.

   </details>

6. <!-- q: exact id="752d953e" answer="gofmt -l ." accept="gofmt -l .|go fmt ./... lists nothing|gofmt -l ." -->
   Which command lists the files in the current folder that `gofmt` would reformat, without changing them?

   <details><summary>Answer</summary>

   `gofmt -l .` lists them and changes nothing; `gofmt -w .` rewrites them. An empty list means every file already matches the one fixed style.

   </details>

## Check your understanding: worked problems
<!-- bite: a342ef03-6414-48fc-bc84-a7ee9d9aa738 -->

1. <!-- q: exact id="b72debbb" answer="bin/menu.exe" accept="bin\menu.exe|menu.exe" -->
   Standing in `menu/`, you run `GOOS=windows GOARCH=amd64 go build -o bin/menu.exe .`. Name the file the build leaves, as a path from `menu/`.

   <details><summary>Answer</summary>

   `bin/menu.exe`. The `-o` flag names the output file exactly, so the windows build lands where you pointed it — and on a linux machine it is built, not run.

   </details>

2. <!-- q: mcq id="8c4735bd" -->
   `go test ./...` is run in a brand-new `menu/` module with no test files. What is the honest outcome?

   - [ ] It fails, because a project must have tests
   - [x] It succeeds and reports `? menu [no test files]`
   - [ ] It formats the code as a side effect

   <details><summary>Answer</summary>

   It succeeds and reports no test files. Testing is built into the same tool, and an empty test suite is a fact to state, not an error to hide.

   </details>

3. <!-- q: exact id="bf19060f" answer="bin/menu" accept="menu" -->
   After `go build -o bin/menu .` in `menu/`, which path runs the built program on linux or macOS?

   <details><summary>Answer</summary>

   `./bin/menu` from inside `menu/` (the `./` matters, because the shell looks in the current directory only when asked). `go run .` reaches the same program without leaving the binary behind.

   </details>

4. <!-- q: open id="0f32c98e" -->
   A teammate says: "I cross-built our windows binary from my linux machine and ran our whole test pass on it." Pick the statement apart: which part did the build actually prove, and which part could not have happened that way?

   <details><summary>Answer</summary>

   Model answer: the build proves the source compiles for windows/amd64 from the same tree — that is what `GOOS` and `GOARCH` buy. A linux machine cannot execute the windows binary, so "ran the test pass on it" cannot describe running that file there; at most the tests ran against the linux build. Built is not tested.

   </details>

## Practice — independent task
<!-- bite: 62f64c35-82c5-4e3a-acad-91ad4fa68ace -->

In your own `menu/` folder, without looking back at the worked examples:

1. Record your `go version` line in a note beside the project, then run `go env GOPATH GOROOT GOBIN` and write down which of the three paths `go install .` uses.
2. Break `main.go` on purpose: add `"os"` to the imports, run `go run .`, and read the error. Then fix it the other way — keep the import and add a line that uses `os` (`os.Getenv("PATH")` printed is enough) — and run again.
3. Build all three cross targets from worked example 3, run the linux one, and list `bin/` to confirm all three files stand there.
4. Deliberately misformat `main.go` with spaces, run `gofmt -l .` to see it listed, then `gofmt -w .` and `gofmt -l .` again.

**Done when** your recorded version line exists, both the broken and the fixed import versions have been run, three binaries stand in `bin/` with the linux one executed, and `gofmt -l .` ends empty.

## Your project so far
<!-- bite: 025f69ed-3697-4444-aec5-b861aafdd611 -->

```text
menu/
├── go.mod        ← written by go mod init: the module path menu and the toolchain version that created it
└── main.go       ← lesson 01: prints hello, then menu: kitchen open
```

The `bin/` folder from the builds is build output, not source, so it is not part of the project you carry forward — rebuild it any time with `go build`.

## Tradeoffs, limits and extensions
<!-- bite: 1abad5b1-d356-48d7-9ad3-0a9b048537d1 -->

The toolchain's bargain is one tool for everything, bought with opinions you cannot configure away: `gofmt` has no style file, unused imports and variables are errors rather than warnings, and the language underneath stays deliberately small — no exceptions, no inheritance, no operator overloading — so that code a stranger reads at 3am stays readable. The static single binary is the deployment payoff: no runtime to install on the target, one file to copy to a server, which is why CLI tools and infrastructure adopt Go first. The costs are real and stated in "Where Go actually fits": heavy generic abstraction fights the type system, numerical work gets no operator help, and the `if err != nil` ceremony is genuinely tedious. Modules in depth, and the project layout argument, belong to a later lesson; this one only needed `go.mod` to exist.

## Before moving on
<!-- bite: a7af81b7-c577-409f-a343-5ac921f60520 -->

The toolchain stands: your version is recorded, `menu/` is a module, and one command family runs, builds, installs, tests, vets, formats and documents the same program — for three operating systems from one source. What the program itself is made of is next: the variables, types and functions underneath the greeting you just printed.

**Next:** [[languages/02-go/02-language-fundamentals|02 — Language Fundamentals]]. Declarations, zero values, multiple returns, `defer`, and the three control structures, added to the same `menu/` program.

## Related
<!-- bite: 2ee51cce-50be-4b72-b0db-7671fbb74022 -->
- [[languages/02-go/02-language-fundamentals|Language Fundamentals]] — the syntax
- [[languages/02-go/12-modules-and-project-layout|Modules and Project Layout]] — `go.mod` in depth
- [[backend/frameworks/net-http/index|Go Backends]] — the frameworks built on this
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime & Concurrency Models]] — where goroutines sit among the alternatives
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 472708da-e46b-4e2a-bfe8-e973e17e05fc -->

- **Run-verified:** every complete program and command printed here was compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only — `go run .` and the built `bin/menu` printed `hello` and `menu: kitchen open`; `go vet ./...` was clean; `go test ./...` reported `? menu [no test files]`; `gofmt -l .` was empty after formatting; `go doc net/http.Server` printed the type's documentation. The linux, darwin/arm64 and windows/amd64 cross-builds all succeeded; only the linux binary was executed, because the authoring machine cannot run the other two. The unused-import file was run and failed with `"os" imported and not used`, exactly as shown, then deleted. The install routes for operating systems other than the author's, and the editor extension setup, are instructions for your machine and were not exercised by uninstalling Go here.
- **Level:** Beginner. **Covers:** what Go was designed to fix, the deliberate omissions that follow from that, installing and recording the toolchain, and the single built-in tool that replaces the pile used elsewhere. This lesson is `[reference]` material run-verified as above: no production Go project stands behind these notes yet, and the first one belongs in [[project-ideas|Project Ideas]] before they claim to be knowledge from experience.
