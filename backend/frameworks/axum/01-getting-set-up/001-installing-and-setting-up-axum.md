---
id: 2af5a4a4-9ef1-492b-8f5b-485f6301ac12
---

# Installing and Setting Up Axum

**Axum is a library for building web servers in Rust: you say "when someone asks for this address, run this function", and Axum turns each request into a call to your function and its return value into a response.**

## Before you start
<!-- bite: 1ef15783-68cb-4829-887e-cce9ceb97d22 -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You don't need to know Rust yet; each lesson explains the Rust it uses, and [[languages/03-rust/01-installing-and-setting-up-rust|Installing and Setting Up Rust]] goes deeper. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

After this lesson you will be able to:

1. Install Rust and check that it builds and runs a program.
2. Make the `mama-put` project with `cargo new`.
3. Install Docker and get the PostgreSQL image the app will need from Data with PostgreSQL 1.
4. Prove each piece works with a short check.

## What Axum is
<!-- bite: ed847463-3604-4f18-b177-d0385df133e3 -->

Every lesson in this subject adds to one app, the Mama Put API, written in Rust. But before we cook, we need a kitchen. So what do we install, and how do we know it all works before we write a single route? Axum is small on purpose. It sits on top of three other Rust libraries that each do one job — Tokio, hyper and Tower — and it adds the part that's missing: routing requests to your functions, in a way the compiler can check.

Unlike net/http in Go, Axum doesn't come with Rust. It's a **crate** you add to your project, which is why this lesson only installs Rust and makes the empty project: in Your First Axum Server we add Axum, Tokio and tower-http, and write the first server.

## Seeing the set-up
<!-- bite: e4da13d8-92a6-4e5c-a945-45ac99c25ebf -->

Here's everything we'll install and check, in order. The blue boxes are the checks: if each one passes, you're ready for Your First Axum Server.

![Setting up for Axum: Rust 1.85 or newer with a version check, VS Code with the rust-analyzer extension and curl, the mama-put project made with cargo new, a check that cargo run prints Hello, world! and cargo check is quiet, then Docker and the PostgreSQL 18 image with a check of their own](../../../images/ax-setup.svg)

## Terms used in this lesson
<!-- bite: c7ac595c-21c0-4ab8-b31f-f425b9db5067 -->

1. **Rust**: Rust is a programming language, and `rustc` is its compiler. The installer **rustup** puts both on your computer and keeps them updated.
2. **Cargo**: Cargo is Rust's build tool and package manager. It builds your program, runs it, tests it, and downloads the crates it needs. `cargo --version` comes with the same install as `rustc`.
3. **Crate**: A crate is Rust's word for a package of code: a library or a program. Axum is a crate; so is your app. `Cargo.toml` is the settings file that names your crate and lists the others it uses.
4. **Edition**: The edition is the version of the language rules a crate uses, written in `Cargo.toml`. These lessons are written for edition 2024, which needs Rust 1.85 or newer. It's not the compiler version itself.
5. **Docker**: Docker runs programs in **containers**, small sealed boxes with everything the program needs. We use it to run PostgreSQL without installing it on your laptop.
6. **Image**: An image is the packed-up program a container starts from, like `postgres:18`. You download it once and start as many containers from it as you like.

## Step 1: install Rust
<!-- bite: 9621a5d7-c2fe-4d34-a3f3-890dce518c0d -->

Install **Rust 1.85 or newer** with **rustup**, the official installer and updater, from [rustup.rs](https://rustup.rs). It installs `rustc` (the compiler) and `cargo` (the build tool) together, and `rustup update` moves both to a newer version later. Newer is fine; every lesson works on any version from 1.85 on. (1.85 is when edition 2024 arrived, and that's what these lessons assume.)

- **Windows:** download and run `rustup-init.exe` from rustup.rs. It installs into your user profile, no administrator rights needed.
- **macOS:** run `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh` in a terminal, or install from rustup.rs.
- **Linux:** the same `curl … | sh` command works. Your distribution's package may be old (check its version before trusting it); rustup is the sure way, and it puts `cargo` in `~/.cargo/bin`.

Check it, in a **new** terminal (the installer changes your `PATH`, and only new terminals see it):

```bash
rustc --version   # rustc 1.85.0 (any 1.85 or later works)
cargo --version   # cargo 1.85.0 (…)
```

**Done when** `rustc --version` and `cargo --version` both print a version of 1.85 or later.

## Step 2: an editor and curl
<!-- bite: 762d6312-1361-4fd0-8ebe-129844a43588 -->

Use **VS Code** (code.visualstudio.com) with the **rust-analyzer** extension (search "rust-analyzer" in the Extensions panel; it's the one by the rust-analyzer team). It underlines mistakes and shows you the type of the thing under your cursor as you type, which matters more in Rust than anywhere else: half of learning Axum is seeing what type something is. The first time you open a `.rs` file it offers to install the analyzer program; say yes.

To send requests to your app you'll use **curl**, a command-line program that sends one request and prints the answer.

- **macOS and Linux:** it's already there. Check with `curl --version`.
- **Windows 10 and 11:** it's there too, as `curl.exe`. In PowerShell, type `curl.exe`, not `curl`, because in older PowerShell `curl` is another command with different options.

**Done when** VS Code has the rust-analyzer extension, and `curl --version` (or `curl.exe --version`) prints a version.

## Step 3: make the project
<!-- bite: 902638fe-05fe-49f9-ba3a-9985ac05d70b -->

Now the project folder. Every lesson after this one works inside it.

```bash
cargo new mama-put
cd mama-put
```

`cargo new` makes a folder with `Cargo.toml`, `src/main.rs` holding the smallest possible Rust program, a `.gitignore` containing `/target` (the folder Cargo builds into, so compiled files never go into git), and a git repository of its own. Everything we write lives inside this one crate, even the second service later on. Open `Cargo.toml` and you'll see:

```toml
[package]
name = "mama-put"
version = "0.1.0"
edition = "2024"

[dependencies]
```

The `edition` line is the language rules this crate uses. Yours says `"2024"` if your Rust is 1.85 or newer; on an older toolchain it says `"2021"`, which is your cue to run `rustup update`. The dependencies list is empty on purpose: there's no download yet, because Axum, Tokio and tower-http are added in Your First Axum Server, the lesson that first uses them. `Cargo.lock`, with the exact version of every crate, appears on the first build — commit it when it does, so the build is the same on every machine.

**Done when** the `mama-put` folder exists, `Cargo.toml` says `name = "mama-put"` and `edition = "2024"`, and `.gitignore` exists.

## Step 4: check that it all runs
<!-- bite: d20ff0b5-9ead-4a62-b0b6-06ce97d1bf81 -->

Run the program Cargo made for you, then ask Cargo to look it over without building it:

```bash
cargo run
#    Compiling mama-put v0.1.0 (…)
#     Finished `dev` profile [unoptimized + debuginfo] target(s) in (…)
#      Running `target/debug/mama-put`
# Hello, world!

cargo check
#    Checking mama-put v0.1.0 (…)
#     Finished `dev` profile [unoptimized + debuginfo] target(s) in (…)
```

`cargo check` is the fast look: it type-checks everything and builds nothing, which in Rust is most of the time you'll spend waiting anyway.

Before you run it again, add one line above the `println!` in `src/main.rs` and predict what `cargo run` does:

```rust
fn main() {
    let dish: &str = 42;
    println!("Hello, world!");
}
```

(Predict first, then run. It refuses to build at all: `error[E0308]: mismatched types — expected `&str`, found integer`. Rust checks types while it compiles, and a program with a type mistake is never built.) Take the line back out; Your First Axum Server replaces `main.rs` with the real first server.

**Done when** `cargo run` printed `Hello, world!` and `cargo check` finished without errors.

## Step 5: Docker and PostgreSQL
<!-- bite: 601aec75-1953-4c41-bc22-7175c4dbe083 -->

Mama Put stores its menu and orders in **PostgreSQL** from [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], and later uses Redis too. Rather than install each one, we run them in Docker containers. Install it now, so the big downloads are done before you need them.

- **Windows and macOS:** install **Docker Desktop** from docker.com and start it. On Windows it asks to turn on WSL 2; say yes.
- **Linux:** install **Docker Engine** from your distribution's instructions on docs.docker.com, then add yourself to the `docker` group (`sudo usermod -aG docker $USER`) and log out and in again. **Podman** works too: write `podman` wherever the lessons say `docker`.

Check Docker, then fetch the PostgreSQL image and ask it its version:

```bash
docker run --rm hello-world
# Hello from Docker! ...

docker pull postgres:18
docker run --rm postgres:18 psql --version
# psql (PostgreSQL) 18.x
```

`--rm` deletes each container as soon as it stops, so nothing is left running. Data with PostgreSQL 1 starts the real database container.

**Done when** `hello-world` prints its greeting and `psql --version` prints an 18.x version.

## Your project so far
<!-- bite: 506685b5-55bb-41d0-819e-6278521747f2 -->

```text
mama-put/
├── .git/          ← made by cargo new (its own repository)
├── .gitignore     ← /target, the folder Cargo builds into
├── Cargo.toml     ← name mama-put, edition 2024, no dependencies yet
├── Cargo.lock     ← exact versions, made by the first build; commit it
└── src/
    └── main.rs    ← the default "Hello, world!" program, replaced in the next lesson
```

Plus, on your computer: Rust 1.85 or newer, VS Code with the rust-analyzer extension, curl, Docker and the `postgres:18` image.

## Common pitfalls
<!-- bite: 1c69670c-de3e-4133-9c98-851f870e486a -->

1. **`rustc: command not found`.** The installer changed your `PATH`, but only new terminals see it. Open a new one. On Linux and macOS the commands live in `~/.cargo/bin`; check that directory is on your `PATH`.
2. **An old Rust from the package manager.** `rustc --version` says 1.7x or older, and `Cargo.toml` says `edition = "2021"`. These lessons assume 1.85 and edition 2024. Run `rustup update`, or install from rustup.rs instead.
3. **Cargo can't find `Cargo.toml`.** You ran a `cargo` command outside the `mama-put` folder. `cd` into it first.
4. **`curl` in Windows PowerShell.** It may run a different command. Type `curl.exe`.
5. **Docker installed but not running.** "Cannot connect to the Docker daemon" means Docker Desktop isn't started (Windows, macOS) or the service is stopped (Linux: `sudo systemctl start docker`).
6. **`permission denied` on Linux.** You're not in the `docker` group yet, or you haven't logged out and in since adding yourself.

## Check your understanding
<!-- bite: 2a7b5a40-101c-4504-a10f-7adf8de6ff06 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fbe58f66" -->
   What do you install in this lesson, before any Axum code exists?

   - [x] Rust (through rustup); Axum itself is added to the project later, with `cargo add`
   - [ ] Axum and Tokio, with `cargo add` run now
   - [ ] A PostgreSQL server, installed on your laptop
   - [ ] Nothing; Rust comes with your editor

   <details><summary>Answer</summary>

   This lesson installs the toolchain and makes the empty project. Axum is a crate, not part of Rust, so it arrives in Your First Axum Server together with Tokio and tower-http, the first lesson that uses them.

   </details>

2. <!-- q: mcq id="156ed10a" -->
   `main.rs` says `let dish: &str = 42;`. What happens when you run `cargo run`?

   - [x] It refuses to build: `error[E0308]: mismatched types`, and nothing runs
   - [ ] It runs and prints `42`, then `cargo check` reports the mistake
   - [ ] It runs, and turns `42` into the text `"42"` for you
   - [ ] It builds fine, and crashes when it reaches that line

   <details><summary>Answer</summary>

   Rust checks types while it compiles. A `&str` can't hold an integer, so the program is never built and nothing runs at all — the mistake stops you before the program starts, not after.

   </details>

3. <!-- q: gap id="976c556d" answers="new" -->
   `cargo ___ mama-put` creates the project folder, its `Cargo.toml`, a starter `src/main.rs` and a git repository.

   <details><summary>Answer</summary>

   `cargo new mama-put`. It also writes `.gitignore` with `/target`, so what Cargo compiles never goes into git.

   </details>

4. <!-- q: exact id="f3ba7f38" answer="18" -->
   The lessons run PostgreSQL from the Docker image `postgres:__`. Which number goes there?

   <details><summary>Answer</summary>

   `18`, as in `postgres:18`. That's the image Data with PostgreSQL 1 starts for real, so it's the one to pull now.

   </details>

5. <!-- q: open id="4f1f623b" -->
   Why do these lessons run PostgreSQL in a Docker container instead of installing it on your laptop?

   <details><summary>Answer</summary>

   A container is the same on every computer, starts and stops with one command, and leaves nothing behind when it's removed. The same image runs on your laptop and, from Production Config and Docker 2, on the server, so "it works on my machine" problems don't creep in.

   </details>

## Before moving on
<!-- bite: c994f23d-0006-4546-a703-178a15049059 -->

You're done when `rustc --version` printed 1.85 or later, `cargo run` printed `Hello, world!`, and `docker run --rm postgres:18 psql --version` printed a version.

**Next:** [[backend/frameworks/axum/02-the-core-backend/002-what-axum-is-and-a-first-server|Your First Axum Server]]. The kitchen is ready; next we light the fire: add Axum, Tokio and tower-http to the project, and follow one request through the four layers under every Axum app.

## Related
<!-- bite: 97d9fa53-dcc2-43cd-86e1-4e4eab08311c -->

- [[languages/03-rust/01-installing-and-setting-up-rust|Installing and Setting Up Rust]]: the Rust course's own start
- [[backend/01-foundations/02-http-servers/index|HTTP Servers]]: what's underneath every framework
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|The same lesson in Express]]: compare how much Node needs installed

## About this lesson
<!-- bite: 8ac1ee82-ee7b-45b0-a6b2-21708ce289b9 -->

- **Not run yet:** written from the install steps of rustup, VS Code's rust-analyzer extension, Docker Desktop and Docker Engine, and not run on a fresh machine, so menu names and printed versions may differ a little.
- **Level:** Beginner. Lesson 01 of [[backend/frameworks/axum/index|Axum]]: installing and setting up, before the project is built from Your First Axum Server.
- **Written:** 2026-12-12. Planned as a stub from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10; the Rust install and the `cargo new` steps moved here from Your First Axum Server, which had them as its "What to install" and step 1. The project folder stays `mama-put`, as every later lesson uses it, and the PostgreSQL image is `postgres:18`, as Data with PostgreSQL 1 uses.
