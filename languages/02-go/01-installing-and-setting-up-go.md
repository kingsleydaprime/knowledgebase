---
id: 7af62a70-8bb5-41f2-9185-cb647f650a4c
---

# Installing and Setting Up Go

**Setting up Go means installing the Go toolchain, the one `go` command that builds, runs, tests and formats your code, and opening a module folder in an editor that understands it, so every later lesson runs the same way on your machine.**

## Before you start
<!-- bite: 88e8583b-e4aa-4e56-b0da-b8eff4bb6e1d -->

You need the shared programming ideas first: variables, loops, functions and similar basics from [[programming-fundamentals/index|Programming Fundamentals]], and the orientation in [[languages/02-go/00-introduction|00 — Introduction to Go]]. You should be able to open a terminal, make a folder, move into it, and run a command there. No Go is assumed yet: step 1 checks what your machine already has before anything gets installed.

After this lesson you will be able to:

1. Install Go on Windows, macOS or Linux, and record the version you got.
2. Open a Go project in VS Code with the Go extension, and read what its status bar and Problems panel tell you.
3. Create the `menu/` folder with its module file, and run, build, install, vet and format the program inside it.
4. Cross-build the same program for another operating system from the same source, and say what you could and could not verify on your machine.

## What Go is
<!-- bite: 67f2fb06-3337-47e0-9ba9-7a0d64f735df -->

What would a language look like if it were designed for big teams and busy servers first? Go is that language. Google released it in 2009 to end slow builds and hard-to-read code across thousands of engineers, and to make servers that handle many connections at once easy to write.

What you install in this lesson is its **toolchain**: one command-line tool, `go`, that does the jobs other languages spread across a build manager, a package manager, a formatter, a linter and a test runner. You compile with the same tool that formats your code and prints the documentation. The small `menu/` command-line program you start here is the one the next four lessons carry forward, one change at a time.

## Think of it like this
<!-- bite: bbcad427-a022-4387-89a7-77cf8734d386 -->

Think of one well-kept workbench in a workshop where the saw, the hammer and the measuring tape all hang in their marked places, and every workshop uses the identical layout. You never hunt for a tool, and you never argue about where it belongs: you pick it up and work.

**Where the analogy stops working.** A bench does nothing by itself — someone still has to pick up the tools and do the work. The toolchain is the same: it compiles and checks only the program you wrote, and it will not decide what your menu should do. The layout is fixed so the work can start immediately, not so the work does itself.

## Where we stopped
<!-- bite: a4ae9f1e-35a4-4ae7-aac3-4a466f669c08 -->

No Go project exists on your machine yet, and maybe no Go either. By the end of this lesson, a folder called `menu/` will stand holding a module file and one runnable program that prints a greeting and opens the kitchen, open in an editor that understands Go. [[languages/02-go/02-language-fundamentals|Lesson 02]] to [[languages/02-go/05-errors|lesson 05]] each change that same program, so the folder you make here is the thread the next four lessons pull.

## Terms used in this lesson
<!-- bite: 34dd1c22-7efc-4d40-a83d-0e2d92e9f4d0 -->

1. **Toolchain**: The set of commands that ships with Go — compiling, running, formatting, testing, vetting and reading documentation all come from the one `go` command.
2. **Package**: A folder of Go source files that compile together. The package named `main` is the special one that builds into a runnable program.
3. **Module**: The unit a Go project is organised as, declared in a `go.mod` file at the project root. The module records the project's path and the Go version it was set up with.
4. **Standard library**: The packages that ship with Go itself, such as `fmt` for printing, imported by path rather than installed.
5. **Language server**: A program that runs beside your editor and tells it about your code: errors, completions, where a name is defined. Go's is called `gopls` ("go please").
6. **Cross-compilation**: Building a program for a different operating system or processor than the one you are building on, from the same source, with no extra toolchain to install on the target.
7. **Vet**: The built-in static check, run as `go vet`, which looks for the bug patterns Go programmers actually make — like copying a lock — rather than matters of taste.

## Step 1: Install Go
<!-- bite: ee21689a-1417-46cc-a90d-95b41de04b6b -->

First check, do not assume. Run `go version` in a terminal. If it prints a version, Go is already installed: go straight to step 2. If it says "command not found", install the newest stable release (this course was checked on 1.26):

- **Windows:** download the `.msi` installer from [go.dev/dl](https://go.dev/dl/) and run it. It adds Go to your `PATH`.
- **macOS:** download the `.pkg` installer from the same page, or with [Homebrew](https://brew.sh) run `brew install go`.
- **Linux:** use your distribution's package, or the official download, which works the same everywhere:

```bash
sudo dnf install golang                  # Fedora
sudo apt install golang                  # Debian, Ubuntu (often an older release)
# any distribution: the official tarball from go.dev/dl
sudo rm -rf /usr/local/go && sudo tar -C /usr/local -xzf go1.26.*.linux-amd64.tar.gz
echo 'export PATH=$PATH:/usr/local/go/bin' >> ~/.profile
```

Every route ends the same way: open a **new** terminal (open ones don't see `PATH` changes) and run `go version` again. If it still fails, the files are there but `PATH` doesn't reach them: find the folder holding the `go` command and add it to `PATH`.

**Done when** a new terminal prints a version for `go version`, whichever route you used.

## Step 2: Record your version, and what each version brought
<!-- bite: 3ed0b66f-0a06-4edf-8808-80a8a9dd6c57 -->

```bash
go version
go env GOPATH GOROOT GOBIN
```

The first printed `go version go1.26.12-X:nodwarf5 linux/amd64` on this course's machine; yours prints your own. Write that line down, because every later claim about what your Go does is a claim about *that* version. The second prints where your downloaded packages live (`GOPATH`), where Go itself lives (`GOROOT`), and `GOBIN`, which is usually an **empty line**: empty means `go install` drops programs in `GOPATH/bin`.

| Version | Brought |
|---|---|
| 1.11 (2018) | modules: the `go.mod` file this lesson writes |
| 1.18 (2022) | **generics**, and fuzzing built into `go test` |
| 1.21 (2023) | `min`, `max` and `clear` built in, `log/slog`, a `toolchain` line in `go.mod` |
| 1.22 (2024) | **each loop pass gets its own variable**, `for i := range 10` |
| 1.23 (2024) | range over functions (iterators) |
| 1.24 (2025) | faster maps, generic type aliases, `tool` lines in `go.mod` |
| 1.26 (2026) | the Green Tea garbage collector by default, `new` takes a value |

**Done when** your `go version` line is written down and you can say where `go install` will put a program.

## Step 3: Set up your editor: VS Code and the Go extension
<!-- bite: cdc8d21e-ca93-4359-b9d3-4b787025708f -->

Any editor works; this course uses [VS Code](https://code.visualstudio.com) because its Go support is free and complete.

1. Install VS Code, open the Extensions view (`Ctrl+Shift+X`, macOS `Cmd+Shift+X`), and install **Go** by the Go Team at Google.
2. Open the `menu/` folder from step 4 once it exists: **File → Open Folder…** (or `code .` from inside it).
3. When the extension offers to install `gopls` and its other tools, accept. If you missed it, press `Ctrl+Shift+P` (`Cmd+Shift+P`) and run **Go: Install/Update Tools**.

A short tour of what you opened:

- **Explorer** (left): your files.
- **Status bar** (bottom right, with a `.go` file open): the Go version the extension is using. It should match your step 2 line.
- **Terminal** (`` Ctrl+` ``): opens inside `menu/`, where every command in this lesson runs.
- **Problems** (`Ctrl+Shift+M`): every error `gopls` found, before you build anything.
- **Format on save**: saving a `.go` file runs the formatter and tidies its imports for you.

**Done when** the status bar shows your Go version and the integrated terminal starts in `menu/`.

## Step 4: Create the menu folder and its module
<!-- bite: 73f8c63b-32b7-406e-8536-b740eece53aa -->

Make the folder that carries the next five lessons, move into it, and declare it a module:

```bash
mkdir menu && cd menu
go mod init menu
```

`go mod init` writes a `go.mod` file holding the module path `menu` and the Go version of the toolchain that created it. From this point, `go run .` — with the dot meaning "the package in this directory" — runs the program in this folder, and `./...`, which appears in nearly every real command, means "this package and everything under it". Now open `menu/` in VS Code (step 3).

**Done when** a `go.mod` file stands in `menu/` and `pwd` (or `cd` with no arguments on Windows) shows you inside it.

## Step 5: A first program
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

**An unused import is a compile error.** Not a warning. Go was built for fast builds across huge codebases, and refusing dead imports is part of that. It's the first thing that will annoy you.

## Step 6: See the unused import fail
<!-- bite: e478cab7-56c5-4c6a-979d-e6bb3c0f2ff2 -->

This is a **fragment** — it is not part of the menu program, and that is the point. Save it as `unused_import.go` in `menu/` beside `main.go`. VS Code will delete the `"os"` line as you save (the import tidying from step 3), so save it with **File: Save without Formatting** from the Command Palette instead.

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

The run fails before anything prints, and the Problems panel underlined the same line before you ran it:

```text
# command-line-arguments
unused_import.go:5:2: "os" imported and not used
```

The intent is that dependency lists never rot. Delete `unused_import.go` when you have seen the error once: `menu/` carries one program.

**Done when** you have seen the error, can say why the compiler stopped, and have deleted the file.

## Step 7: Run it, build it, install it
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
go install .            # build and drop the binary in GOBIN, or GOPATH/bin
```

**Done when** `go run .` and `./bin/menu` both print the greeting and the opening line, and you can say where `go install .` left its copy.

## Worked example 1: hello, built and run three ways
<!-- bite: d82a6469-10b6-4bf0-821d-db792b038202 -->

This is the complete `main.go` after step 7. Save it (or check yours against it), then run the commands under it from inside `menu/`:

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

Predict before you run: `go run .` prints two lines and leaves no binary behind; the build prints nothing and leaves `bin/menu`; running that binary prints the same two lines again. On the authoring machine the two runs printed exactly:

```text
hello
menu: kitchen open
```

## Worked example 2: the toolchain checks the same program
<!-- bite: 2a21f19c-0a6f-4156-9a20-2c196d5a3fb6 -->

A program that runs is not yet a program that passes. Run the checking commands on the same `menu/` folder:

```bash
go test ./...           # test every package, recursively
go vet ./...            # static analysis for real bug patterns
go fmt ./...            # format (gofmt); do not argue about style
go mod tidy             # add missing deps, drop unused ones
go doc net/http.Server  # docs in the terminal
gofmt -l .              # list files that aren't formatted; -w rewrites them
```

`go test ./...` on a project with no tests yet prints `? menu [no test files]` and succeeds — that is the honest output for lesson 01, not an error. `go vet ./...` prints nothing when it finds nothing, and `go fmt ./...` and `gofmt -l .` print the names of files that need formatting (on a freshly saved file, none). Go uses tabs, brace placement is fixed, and the formatter has no config file, so every Go codebase looks the same. One tool did all of that, where elsewhere you would collect `mvn` or `gradle` plus `npm` plus `prettier` plus `eslint` plus `jest`. Wire the format check into a pre-commit hook → [[git/27-hooks-and-signing-1|Hooks and Signing 1]].

## Worked example 3: cross-built for three targets
<!-- bite: ec9a2c10-d677-43ac-9eb6-b28247d06671 -->

From inside `menu/`, build the same source for three operating systems:

```bash
GOOS=linux GOARCH=amd64 go build -o bin/menu-linux .
GOOS=darwin GOARCH=arm64 go build -o bin/menu-mac .
GOOS=windows GOARCH=amd64 go build -o bin/menu.exe .
```

All three builds succeed and leave three files in `bin/`: no toolchain to install, no container needed. On the authoring machine (linux/amd64) only the linux binary could be run; the darwin and windows binaries were built and listed, not executed — a machine cannot run another operating system's binary just because it compiled it. The map below puts worked examples 1 to 3 together: one tool for every job, one source for every target.

![The Go toolchain commands map showing one tool running, building and installing the menu program, testing and vetting every package, formatting and tidying the module, printing documentation in the terminal, and cross-building the same source for linux amd64, darwin arm64 and windows amd64](images/go-toolchain.svg)

## The Go in this lesson
<!-- bite: 87dcd04d-169e-4ed1-a267-c07b94c6e3df -->

1. **`go version` and `go env`**: The check-and-record habit. Your recorded line is the version every later lesson's claims are about.
2. **`go mod init menu`**: Writes `go.mod`, the file that makes a folder of Go files a project the toolchain can run with `go run .` and `./...`.
3. **`go run`, `go build`, `go install`**: Run without leaving a binary, build one where you point, or install one into `GOBIN` (or `GOPATH/bin`) — one tool, three destinations.
4. **`go test`, `go vet`, `go fmt`, `go mod tidy`, `go doc`, `gofmt -l`**: The checking half of the same tool, reached with `./...` for "this package and everything under it".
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

7. <!-- q: gap id="fb6b99e6" answers="GOPATH/bin|$GOPATH/bin|~/go/bin" -->
   `go env GOBIN` prints an empty line on your machine. `go install .` therefore puts the built program in ___.

   <details><summary>Answer</summary>

   `GOPATH/bin` (by default `~/go/bin`). An empty `GOBIN` means "not set", and Go falls back to the `bin` folder under `GOPATH`. Add that folder to `PATH` if you want to run installed programs by name.

   </details>

8. <!-- q: mcq id="df059e97" -->
   You paste a file that imports `"os"` without using it into VS Code with the Go extension, press save, and the `"os"` line disappears. What happened?

   - [ ] The compiler ran and removed the import
   - [x] The extension tidied the imports on save, as it does by default
   - [ ] VS Code could not find the `os` package and gave up on it

   <details><summary>Answer</summary>

   The extension tidies imports every time you save, so an unused import never reaches the compiler from VS Code. To keep the line on purpose, use **File: Save without Formatting**; to see the compiler's own refusal, run the file from the terminal.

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

1. Record your `go version` line in a note beside the project, then run `go env GOPATH GOROOT GOBIN` and write down the folder `go install .` uses on your machine.
2. Break `main.go` on purpose: add `"os"` to the imports, save without formatting, run `go run .`, and read the error. Then fix it the other way — keep the import and add a line that uses `os` (`os.Getenv("PATH")` printed is enough) — and run again.
3. Build all three cross targets from worked example 3, run the linux one (or whichever matches your machine), and list `bin/` to confirm all three files stand there.
4. Deliberately misformat `main.go` with spaces, save without formatting, run `gofmt -l .` to see it listed, then `gofmt -w .` and `gofmt -l .` again.

**Done when** your recorded version line exists, both the broken and the fixed import versions have been run, three binaries stand in `bin/` with your own platform's one executed, and `gofmt -l .` ends empty.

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

The toolchain's bargain is one tool for everything, bought with opinions you cannot configure away. Each comes from one of Go's four design goals:

| Goal | What it produced |
|---|---|
| Fast compilation | No header files, no circular imports, strict unused-import errors |
| Many engineers, one codebase | `gofmt` — one formatting, non-negotiable |
| Concurrent servers | Goroutines and channels in the language, not a library |
| Readable at scale | A small spec, few features, explicit error handling |

Go leaves out exceptions ([[languages/02-go/05-errors|05]]), inheritance ([[languages/02-go/04-methods-and-interfaces|04]]), constructors, operator overloading and the ternary on purpose; generics only came in 1.18 ([[languages/02-go/09-generics|09]]). The bet is that a language you can hold in your head gives code a stranger can read at 3am. The payoff is one static binary with no runtime to install, which is why Docker, Kubernetes, Terraform and the `gh` CLI are written in Go ([[devops/index|devops]]). The costs: heavy generic abstraction fights the type system, numerical work gets no operator help, GUIs are weak, and `if err != nil` three times a function is genuinely tedious. Modules in depth wait for lesson [[languages/02-go/12-modules-and-project-layout|12]].

## Before moving on
<!-- bite: a7af81b7-c577-409f-a343-5ac921f60520 -->

The toolchain stands: your version is recorded, `menu/` is a module open in an editor that understands Go, and one command family runs, builds, installs, tests, vets, formats and documents the same program — for three operating systems from one source. What the program itself is made of is next: the variables, types and functions underneath the greeting you just printed.

**Next:** [[languages/02-go/02-language-fundamentals|02 — Language Fundamentals]]. Declarations, zero values, multiple returns, `defer`, and the three control structures, added to the same `menu/` program.

## Related
<!-- bite: 2ee51cce-50be-4b72-b0db-7671fbb74022 -->
- [[languages/02-go/00-introduction|Introduction to Go]] — what Go is for, and the route through this subject
- [[languages/02-go/02-language-fundamentals|Language Fundamentals]] — the syntax
- [[languages/02-go/12-modules-and-project-layout|Modules and Project Layout]] — `go.mod` in depth
- [[backend/frameworks/net-http/index|Go Backends]] — the frameworks built on this
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime & Concurrency Models]] — where goroutines sit among the alternatives
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 472708da-e46b-4e2a-bfe8-e973e17e05fc -->

- **Run-verified:** every complete program and command printed here was compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only — `go run .` and the built `bin/menu` printed `hello` and `menu: kitchen open`; `go vet ./...` was clean; `go test ./...` reported `? menu [no test files]`; `gofmt -l .` was empty after formatting; `go doc net/http.Server` printed the type's documentation. The linux, darwin/arm64 and windows/amd64 cross-builds all succeeded; only the linux binary was executed, because the authoring machine cannot run the other two. The unused-import file was run and failed with `"os" imported and not used`, exactly as shown, then deleted. The machine has since moved to 1.26.12, where `go env GOBIN` printed an empty line. The install routes for Windows, macOS and other Linux distributions, and the VS Code steps (extension, tools prompt, Save without Formatting), are instructions for your machine written from each tool's documentation, not exercised here.
- **Level:** Beginner. Installing Go, its one built-in tool, and an editor set up to match.

*Sources: go.dev/dl and the Go installation guide, the Go release notes (1.11 to 1.26), the VS Code Go extension documentation.*
