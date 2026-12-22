---
id: 7ba3a389-c83f-4d40-a7ac-9b7096c46539
---

# Installing and Setting Up net/http

**`net/http` is the package that comes with Go for answering web requests: you say "when someone asks for this address, run this function", and Go does the rest.**

## Before you start
<!-- bite: 922d1612-ee64-4a75-8b3b-55c451e505ae -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You don't need to know Go yet; each lesson explains the Go it uses, and [[languages/02-go/01-installing-and-setting-up-go|Installing and Setting Up Go]] goes deeper. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

After this lesson you will be able to:

1. Install Go and check that it builds and runs a program.
2. Make the `mama-put` project as a Go module.
3. Install Docker and get the PostgreSQL image the app will need from Data with PostgreSQL 1.
4. Prove each piece works with a short check.

## What net/http is
<!-- bite: 5d5c333a-d4ec-47ff-8a78-cb8c340d7877 -->

Every lesson in this subject adds to one app, the Mama Put API, written in Go. But before we cook, we need a kitchen. So what do we install, and how do we know it all works before we write a single route? `net/http` is not a framework you download. It is part of Go's **standard library**, the packages that come with the language, so installing Go installs it.

Most languages need a framework on day one. Go doesn't, because it was made at Google for writing network servers, and `net/http` is good enough that many companies run it in production with nothing on top. So the only thing this subject really needs is Go itself.

## Seeing the set-up
<!-- bite: 223e76ff-8191-44a5-be31-9ee69b0b4c5a -->

Here's everything we'll install and check, in order. The blue boxes are the checks: if each one passes, you're ready for Your First net/http Server.

![Setting up for net/http: Go 1.24 or newer with a version check, VS Code with the Go extension and curl, the mama-put module made with go mod init, a check that a small program builds and runs, then Docker and the PostgreSQL 17 image with a check of their own](../../../images/nh-setup.svg)

## Terms used in this lesson
<!-- bite: 9be1d845-c20b-4705-9c89-d05daa0f3bc4 -->

1. **Go**: Go is a programming language, and also the `go` command that builds, runs and tests Go code. One install gives you both.
2. **Standard library**: This is the set of packages that come with Go, such as `fmt` for printing, `encoding/json` for JSON and `net/http` for web servers. You never download them.
3. **Module**: A module is Go's word for a project: one folder of code that is built and versioned together. A file called `go.mod` at the top says "this folder is a module" and gives it a name.
4. **Compile**: To compile is to turn your code into a program the computer can run. Go checks your types while it compiles, so a type mistake stops the program from being built at all.
5. **Docker**: Docker runs programs in **containers**, small sealed boxes with everything the program needs. We use it to run PostgreSQL without installing it on your laptop.
6. **Image**: An image is the packed-up program a container starts from, like `postgres:17`. You download it once and start as many containers from it as you like.

## Step 1: install Go
<!-- bite: 2895fc41-f61b-4722-b8ca-8e1e6b12204a -->

Install **Go 1.24** or newer. Newer is fine; every lesson works on any version from 1.24 on. (Go 1.22 is when `net/http` learned to match methods and IDs in the path, and 1.24 is what these lessons were written for.)

- **Windows:** `winget install GoLang.Go` in PowerShell, or the installer from go.dev/dl.
- **macOS:** `brew install go`, or the installer from go.dev/dl.
- **Linux:** your distribution's package may be old (check its version before trusting it). The sure way is the archive from go.dev/dl: unpack it into `/usr/local/go` and add `/usr/local/go/bin` to your `PATH`, as the page shows.

Check it, in a **new** terminal:

```bash
go version   # go version go1.24.x linux/amd64 (any go1.24 or later works)
```

**Done when** `go version` prints `go1.24` or a later number.

## Step 2: an editor and curl
<!-- bite: 0a5427b4-bd09-4abf-b735-856c5aa3a239 -->

Use **VS Code** (code.visualstudio.com) with the **Go** extension (search "Go" in the Extensions panel; it's the one by the Go Team at Google). The first time you open a `.go` file it offers to install `gopls`, the program that underlines mistakes and finishes your typing. Say yes.

To send requests to your app you'll use **curl**, a command-line program that sends one request and prints the answer.

- **macOS and Linux:** it's already there. Check with `curl --version`.
- **Windows 10 and 11:** it's there too, as `curl.exe`. In PowerShell, type `curl.exe`, not `curl`, because in older PowerShell `curl` is another command with different options.

**Done when** VS Code has the Go extension, and `curl --version` (or `curl.exe --version`) prints a version.

## Step 3: make the project
<!-- bite: db357ed3-a071-4d27-9796-621e18d9c985 -->

Now the project folder. Every lesson after this one works inside it.

```bash
mkdir mama-put
cd mama-put
go mod init mamaput
```

`go mod init` creates `go.mod`, the file that says "this folder is a Go module called `mamaput`". Everything we write lives inside this one module, even the second service later on. Open `go.mod` and you'll see two lines:

```text
module mamaput

go 1.24.0
```

The second line is the oldest Go version the project needs. Yours may show a newer number; that's fine.

There's no `npm install` step. `net/http` comes with Go, so there's nothing to download yet. When a lesson needs an outside package (a PostgreSQL driver, for one), `go get` adds it to `go.mod`.

Last, run `git init`, and add a `.gitignore` file with one line, `/mama-put`, the program file `go build` makes, so it never goes into git.

**Done when** `go.mod` exists and starts with `module mamaput`, and `.gitignore` exists.

## Step 4: check that it all runs
<!-- bite: b9c78524-ae67-46ba-921b-c89c22747609 -->

Make a throwaway file `check.go` in the project folder:

```go
package main

import (
	"fmt"
	"net/http"
	"runtime"
)

func main() {
	var dish string = "Jollof rice"
	fmt.Println(runtime.Version(), "is ready, and net/http says 200 means", http.StatusText(200)+".", dish+"!")
}
```

Run it, then ask Go to look it over for likely bugs:

```bash
go run check.go
# go1.24.x is ready, and net/http says 200 means OK. Jollof rice!

go vet check.go
# (no output means nothing suspicious)
```

Before you run it again, change `"Jollof rice"` to `42` and predict what `go run check.go` does. (It refuses to run at all: `cannot use 42 (untyped int constant) as string value`. Go checks types while it compiles, and a program with a type mistake is never built.) Put the text back.

Then delete `check.go`. Your First net/http Server writes the real `main.go`.

**Done when** `go run check.go` printed that line and `go vet check.go` was quiet.

## Step 5: Docker and PostgreSQL
<!-- bite: eafbd89a-9c71-45a5-89e7-85e8acf0605d -->

Mama Put stores its menu and orders in **PostgreSQL** from [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], and later uses Redis too. Rather than install each one, we run them in Docker containers. Install it now, so the big downloads are done before you need them.

- **Windows and macOS:** install **Docker Desktop** from docker.com and start it. On Windows it asks to turn on WSL 2; say yes.
- **Linux:** install **Docker Engine** from your distribution's instructions on docs.docker.com, then add yourself to the `docker` group (`sudo usermod -aG docker $USER`) and log out and in again. **Podman** works too: write `podman` wherever the lessons say `docker`.

Check Docker, then fetch the PostgreSQL image and ask it its version:

```bash
docker run --rm hello-world
# Hello from Docker! ...

docker pull postgres:17
docker run --rm postgres:17 psql --version
# psql (PostgreSQL) 17.x
```

`--rm` deletes each container as soon as it stops, so nothing is left running. Data with PostgreSQL 1 starts the real database container.

**Done when** `hello-world` prints its greeting and `psql --version` prints a 17.x version.

## Your project so far
<!-- bite: 3b29b071-663c-439f-8495-a37f7b846b46 -->

```text
mama-put/
├── .git/          ← made by git init
├── .gitignore     ← /mama-put, the built program
└── go.mod         ← module mamaput, and the Go version it needs
```

Plus, on your computer: Go 1.24 or newer, VS Code with the Go extension, curl, Docker and the `postgres:17` image.

## Common pitfalls
<!-- bite: 39373cef-4fd3-4046-bd7f-0cac05603c49 -->

1. **`go: command not found`.** The installer changed your `PATH`, but only new terminals see it. Open a new one. On Linux with the archive, check that `/usr/local/go/bin` is in your `PATH`.
2. **An old Go from the package manager.** `go version` says go1.19 or similar. Patterns like `GET /menu/{id}` need 1.22, and these lessons assume 1.24. Install from go.dev/dl instead.
3. **`go: cannot find main module`.** You ran a `go` command outside the `mama-put` folder. `cd` into it first.
4. **`curl` in Windows PowerShell.** It may run a different command. Type `curl.exe`.
5. **Docker installed but not running.** "Cannot connect to the Docker daemon" means Docker Desktop isn't started (Windows, macOS) or the service is stopped (Linux: `sudo systemctl start docker`).
6. **`permission denied` on Linux.** You're not in the `docker` group yet, or you haven't logged out and in since adding yourself.

## Check your understanding
<!-- bite: 6ccbfdd5-2b6b-4a30-a0d1-97a6a2c6840a -->

1. <!-- q: mcq id="adceafc1" -->
   What do you have to download to use `net/http`?

   - [x] Nothing beyond Go itself; it's part of the standard library
   - [ ] The `net/http` package, with `go get net/http`
   - [ ] A framework such as Gin, because `net/http` is only for testing
   - [ ] A separate web server program that Go talks to

   <details><summary>Answer</summary>

   `net/http` comes with Go, like `fmt` and `encoding/json`. Installing Go installs it, and `go.mod` stays two lines until a lesson needs an outside package.

   </details>

2. <!-- q: mcq id="800ed8a5" -->
   `check.go` says `var dish string = 42`. What happens when you run `go run check.go`?

   - [x] It refuses to build: a number can't go in a `string`, and nothing runs
   - [ ] It runs and prints `42`, then `go vet` reports the mistake
   - [ ] It runs, and turns `42` into the text `"42"` for you
   - [ ] It runs, and crashes when it reaches that line

   <details><summary>Answer</summary>

   Go checks types while it compiles. A type mistake means the program is never built, so nothing runs at all. That's different from Node running TypeScript, which strips the types and runs anyway.

   </details>

3. <!-- q: gap id="5f6115ae" answers="go.mod" -->
   `go mod init mamaput` creates a file called ___ that names the module and the Go version it needs.

   <details><summary>Answer</summary>

   `go.mod`. Its first line is `module mamaput`, and its second is the oldest Go version the project needs.

   </details>

4. <!-- q: open id="79ee7826" -->
   Why do these lessons run PostgreSQL in a Docker container instead of installing it on your laptop?

   <details><summary>Answer</summary>

   A container is the same on every computer, starts and stops with one command, and leaves nothing behind when it's removed. The same image runs on your laptop and, from Production Config and Docker 2, on the server, so "it works on my machine" problems don't creep in.

   </details>

## Before moving on
<!-- bite: 40668449-7668-417c-ae71-db8a071ef272 -->

You're done when `go version` printed 1.24 or later, `go run check.go` printed its line, and `docker run --rm postgres:17 psql --version` printed a version.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]]. The kitchen is ready; next we light the fire: a server that answers its first request, and what happens inside Go when it does.

## Related
<!-- bite: c8f584f5-2686-4a62-9d84-ae17a69640af -->

- [[languages/02-go/01-installing-and-setting-up-go|Installing and Setting Up Go]]: the Go course's own start
- [[backend/01-foundations/02-http-servers/index|HTTP Servers]]: what's underneath every framework
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|The same lesson in Express]]: compare how much Node needs installed

## About this lesson
<!-- bite: c920f640-8845-4387-86d7-32c131f3d21d -->

- **Not run yet:** written from the install steps of Go 1.24, VS Code's Go extension, Docker Desktop and Docker Engine, and not run on a fresh machine, so menu names and printed versions may differ a little.
- **Level:** beginner. Lesson 01 of [[backend/frameworks/net-http/index|net/http]]: installing and setting up, before the project is built from Your First net/http Server.
- **Written:** 2026-12-11. The project setup (`go mod init`, `.gitignore`) moved here from Your First net/http Server. The project folder stays `mama-put` (module `mamaput`), as every later lesson uses it, not `mama-put-api` as in Express.
