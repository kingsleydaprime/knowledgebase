---
id: 7cf3d951-3b26-4c94-9507-a422ed4fabf5
---

# Installing and Setting Up FastAPI

**FastAPI is a Python framework for building JSON APIs, where your type hints become the rules.**

## Before you start
<!-- bite: 8c30e60c-c3c4-49cb-8d29-7689b11db4f5 -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You don't need to know Python well yet; each lesson explains the Python it uses, and [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]] goes deeper. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

After this lesson you will be able to:

1. Install **uv** and a Python 3.11 or newer for the project, and check that uv runs.
2. Make the `mama-put` project and see what its settings file says.
3. Install Docker and pull the PostgreSQL image the app will need from Data with PostgreSQL 1.
4. Prove each piece works with a short check.

## What FastAPI is
<!-- bite: 1b15faa2-d7b9-4f51-b405-c4ef4c4f81d6 -->

Every lesson in this subject adds to one app, the Mama Put API, written in Python. But before we cook, we need a kitchen. So what do we install, and how do we know it all works before we write a single route? You write a function with typed parameters, and FastAPI uses those types to read the request, check it, and write the API documentation. Because one set of types does all three jobs, they can't drift apart.

Unlike net/http in Go, FastAPI doesn't come with Python. It's a **package** you add to your project, which is why this lesson only installs Python (through uv) and makes the empty project: in Your First FastAPI Server we add FastAPI and uvicorn, and write the first server.

## Seeing the set-up
<!-- bite: a89870bb-5fcd-4a6f-af52-e64c270042be -->

Here's everything we'll install and check, in order. The blue boxes are the checks: if each one passes, you're ready for Your First FastAPI Server.

![Setting up for FastAPI: uv and a Python 3.11 or newer with a version check, VS Code with the Python extension and curl, the mama-put project made with uv init, a check that the starter runs, then Docker and the PostgreSQL 17 image with a check of their own](../../../images/fa-setup.svg)

## Terms used in this lesson
<!-- bite: ebfd1fc2-29d2-4a47-91c2-78ab39c5ff13 -->

1. **Python**: Python is a programming language, and these lessons need version 3.11 or newer. Newer is fine; every lesson works on any version from 3.11 on.
2. **uv**: uv is the current tool for managing Python versions, project environments and packages. It can download a Python for your project, make the project's isolated environment, and add packages such as FastAPI, recording exact versions in a lockfile.
3. **Virtual environment**: This is also called a **venv**. It is a folder holding one project's Python and its packages, so two projects can use different versions of the same package. uv makes one called `.venv` inside the project.
4. **pyproject.toml**: This is the project's settings file. It names the project, says which Python versions it accepts, and lists its packages. There is one per project, not one per file.
5. **Package**: A package is Python's word for a library of code you install, like FastAPI. You add packages with `uv add` and remove them the same way.
6. **Docker**: Docker runs programs in **containers**, small sealed boxes with everything the program needs. We use it to run PostgreSQL without installing it on your laptop.
7. **Image**: An image is the packed-up program a container starts from, like `postgres:17`. You download it once and start as many containers from it as you like.

## Step 1: install uv and Python
<!-- bite: 7e270b11-7cb0-4be8-88eb-4cac4d89ae1b -->

Install **uv** (the installation page is at docs.astral.sh/uv), then let uv provide the project's Python. uv is the one tool choice for this subject: it installs and pins Python versions, creates the `.venv`, adds packages and writes the lockfile, so there is no second tool (no pyenv, no separate pip steps) to keep in step.

- **Windows:** follow the PowerShell install command on uv's installation page, in PowerShell.
- **macOS and Linux:** follow the install command on the same page, in a terminal. It puts `uv` in a folder your shell then needs on its `PATH`; a new terminal usually picks it up.

Then ask uv for a recent Python:

```bash
uv python install 3.13
```

Any Python from 3.11 on works for these lessons; 3.13 is simply a current one a new install gets you. If uv already manages several Pythons, this adds the one named.

Check uv itself, in a **new** terminal (the installer changes your `PATH`, and only new terminals may see it):

```bash
uv --version   # uv 0.x.x (any recent version works)
```

**Done when** `uv --version` prints a version.

## Step 2: an editor and curl
<!-- bite: 9e43e233-5400-45c7-a045-87958a356f79 -->

Use **VS Code** (code.visualstudio.com) with the **Python** extension (search "Python" in the Extensions panel; it's the one by Microsoft). It understands Python out of the box once the extension is there: it runs the project's files, underlines mistakes, and shows you the type of the thing under your cursor. In Python that last one matters most of the time: FastAPI reads your type hints, so seeing what a hint says is seeing what the framework will do.

To send requests to your app you'll use **curl**, a command-line program that sends one request and prints the answer.

- **macOS and Linux:** it's already there. Check with `curl --version`.
- **Windows 10 and 11:** it's there too, as `curl.exe`. In PowerShell, type `curl.exe`, not `curl`, because in older PowerShell `curl` is another command with different options.

**Done when** VS Code has the Python extension, and `curl --version` (or `curl.exe --version`) prints a version.

## Step 3: make the project
<!-- bite: afa94524-caac-4f75-b5e9-a60eb07f88e3 -->

Now the project folder. Every lesson after this one works inside it, and the folder keeps the name `mama-put`, as every later lesson uses it:

```bash
uv init mama-put
cd mama-put
```

`uv init` creates the folder with `pyproject.toml`, a starter `main.py`, a `README.md`, a `.gitignore` (which should keep `.venv/` out of git) and a `.python-version` file recording the Python uv picked. Open `pyproject.toml` and you should see the project block, like this:

```toml
[project]
name = "mama-put"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = []
```

The `requires-python` line is the range of Python versions this project accepts. If yours says something older than 3.11, change it to `">=3.11"` now; the lessons use syntax and type hints from 3.11 on.

The dependencies list is empty on purpose: there's no download yet, because FastAPI and uvicorn are added in Your First FastAPI Server, the lesson that first uses them. The first `uv run` (step 4) creates the `.venv` folder and `uv.lock`, with the exact version of everything installed. Commit the lockfile when it appears, so the project is the same on every machine.

**Done when** the `mama-put` folder exists, `pyproject.toml` says `name = "mama-put"` and a `requires-python` of 3.11 or newer, and `.gitignore` exists.

## Step 4: check that it all runs
<!-- bite: 33e83590-2c0a-4088-82e5-c1450c1809a2 -->

Run the starter program uv made for you:

```bash
uv run python main.py
# (should print uv's greeting line for this project)
```

`uv run` first makes sure the project's environment exists and matches `pyproject.toml`, then runs the command inside it. That's the habit for the whole subject: you never activate anything by hand, and `uv run` is in front of every command.

Now the check that matters for FastAPI. Create a throwaway file `check.py`:

```python
dish: str = "Jollof rice"
print(f"Python runs, and the hint says {dish!r} is text.")
```

```bash
uv run python check.py
# Python runs, and the hint says 'Jollof rice' is text.
```

Before you run it again, change the line to `dish: str = 42` and predict what happens. (Predict first, then run. It still runs and prints `42`: a Python type hint is advice, not a guard. Nothing checks it at runtime, which is exactly the gap FastAPI closes at the API boundary, where your hints become the parsing and validation rules. In [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]] that gap is the whole subject.) Put the text back if you like, then delete `check.py` and the starter `main.py`: Your First FastAPI Server writes the real `app/main.py`.

**Done when** both commands ran under `uv run` without an error, and you saw that a wrong hint still runs.

## Step 5: Docker and PostgreSQL
<!-- bite: 1fc506cf-03d5-41c6-a4f0-74c7a9f15977 -->

Mama Put stores its menu and orders in **PostgreSQL** from [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], and later uses Redis too. Rather than install each one, we run them in Docker containers. Install it now, so the big downloads are done before you need them.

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
<!-- bite: 208e038f-50c1-4ecb-9a52-a57129496bed -->

```text
mama-put/
├── .gitignore       ← keeps .venv/ (and other build output) out of git
├── .python-version  ← the Python uv pinned for this project
├── pyproject.toml   ← name mama-put, requires-python >=3.11, no dependencies yet
├── uv.lock          ← exact versions, made by the first uv run; commit it
├── README.md        ← the starter readme uv made
└── .venv/           ← the project's Python environment (never edit, never commit)
```

Plus, on your computer: uv, VS Code with the Python extension, curl, Docker and the `postgres:17` image.

## Common pitfalls
<!-- bite: 17120acf-2b83-4a39-8b4f-d61192109c93 -->

1. **`uv: command not found`.** The installer changed your `PATH`, but only new terminals see it. Open a new one.
2. **A Python older than 3.11.** `requires-python` says so, or a lesson's syntax fails later. Run `uv python install 3.13` (or any 3.11-or-newer), and keep `requires-python = ">=3.11"` in `pyproject.toml`.
3. **Running uv outside the project folder.** `uv run` looks for `pyproject.toml` from the folder you are in upward. `cd mama-put` first.
4. **Committing `.venv/`.** It is build output, thousands of files. It belongs in `.gitignore`; if it is already tracked, remove it from git and add the line.
5. **`curl` in Windows PowerShell.** It may run a different command. Type `curl.exe`.
6. **Docker installed but not running.** "Cannot connect to the Docker daemon" means Docker Desktop isn't started (Windows, macOS) or the service is stopped (Linux: `sudo systemctl start docker`).
7. **`permission denied` on Linux.** You're not in the `docker` group yet, or you haven't logged out and in since adding yourself.

## Check your understanding
<!-- bite: a72a363d-114b-49aa-b3fb-8dd7ca08dea7 -->

1. <!-- q: mcq id="c8a7db60" -->
   What do you install in this lesson, before any FastAPI code exists?

   - [x] uv and a Python for the project; FastAPI itself is added later, with `uv add`
   - [ ] FastAPI and uvicorn, with `uv add` run now
   - [ ] A PostgreSQL server, installed on your laptop
   - [ ] Nothing; Python comes with your editor

   <details><summary>Answer</summary>

   This lesson installs the tool and makes the empty project. FastAPI is a package, not part of Python, so it arrives in Your First FastAPI Server together with uvicorn, the first lesson that uses them.

   </details>

2. <!-- q: mcq id="ec0dfec7" -->
   `check.py` says `dish: str = 42`. What happens when you run `uv run python check.py`?

   - [x] It runs and prints `42`: the hint is advice, and nothing checks it at runtime
   - [ ] It refuses to run: uv reports the type mistake and exits
   - [ ] It runs, and turns `42` into the text `"42"` for you
   - [ ] It runs, and crashes when it reaches the `print`

   <details><summary>Answer</summary>

   Python type hints are not enforced while the program runs. `42` goes into `dish` as a number, the `print` works, and the mistake is invisible until something stricter looks. That is the gap FastAPI closes at the API boundary.

   </details>

3. <!-- q: gap id="fd2a06a7" answers="init" -->
   `uv ___ mama-put` creates the project folder, its `pyproject.toml`, a starter `main.py` and a `.gitignore`.

   <details><summary>Answer</summary>

   `uv init mama-put`. The first `uv run` afterwards creates `.venv/` and `uv.lock`, which is why the lockfile appears only once something has run.

   </details>

4. <!-- q: exact id="f31df4a2" answer="17" -->
   The lessons run PostgreSQL from the Docker image `postgres:__`. Which number goes there?

   <details><summary>Answer</summary>

   `17`, as in `postgres:17`. That's the image Data with PostgreSQL 1 starts for real, so it's the one to pull now.

   </details>

5. <!-- q: open id="7ef27854" -->
   Why do these lessons run PostgreSQL in a Docker container instead of installing it on your laptop?

   <details><summary>Answer</summary>

   A container is the same on every computer, starts and stops with one command, and leaves nothing behind when it's removed. The same image runs on your laptop and, from Production Config and Docker 2, on the server, so "it works on my machine" problems don't creep in.

   </details>

## Before moving on
<!-- bite: b5d9c54d-c4a2-4b8a-9f9b-f128061f4af3 -->

You're done when `uv --version` printed a version, `uv run python main.py` and `uv run python check.py` both ran, and `docker run --rm postgres:17 psql --version` printed a version.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|Your First FastAPI Server]]. The kitchen is ready; next we light the fire: add FastAPI and uvicorn to the project, and follow one request through the layers under it.

## Related
<!-- bite: 832cbcc3-7310-4062-ba5f-df857befd924 -->

- [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]]: the Python course's own start, on uv, environments and `pyproject.toml`
- [[backend/01-foundations/02-http-servers/index|HTTP Servers]]: what's underneath every framework
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|The same lesson in Express]]: compare how much Node needs installed

## About this lesson
<!-- bite: 8445dca0-3bfa-4006-9ea3-352896842fb2 -->

- **Not run yet:** written from the install steps of uv, VS Code's Python extension, Docker Desktop and Docker Engine, and not run on a fresh machine, so menu names, the starter greeting and printed versions may differ a little. The uv commands here (`uv python install`, `uv init`, `uv run`) are on the live-check list for this batch.
- **Level:** Beginner. Lesson 01 of [[backend/frameworks/fastapi/index|FastAPI]]: installing and setting up, before the project is built from Your First FastAPI Server.
- **Written:** 2026-12-13. Planned as a stub from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10. The project folder stays `mama-put`, as every later lesson uses it, and the PostgreSQL image is `postgres:17`, as Data with PostgreSQL 1 uses. Python 3.11 or newer matches the range in [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]].
