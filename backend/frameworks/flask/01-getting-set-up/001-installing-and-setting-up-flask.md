---
id: 908b8fc1-9734-46ac-acaf-b01544d85cde
---

# Installing and Setting Up Flask

**Flask is a small Python web framework that gives you routing and very little else.**

## Before you start
<!-- bite: 1367a08c-d9e5-4d5c-917c-2b104de31494 -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You don't need to know Python well yet; each lesson explains the Python it uses, and [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]] goes deeper. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

After this lesson you will be able to:

1. Install **uv** and a Python 3.11 or newer for the project, and check that uv runs.
2. Make the `mama-put` project and see what its settings file says.
3. Install Docker and pull the PostgreSQL image the app will need from Data with PostgreSQL 1.
4. Prove each piece works with a short check.

## What Flask is
<!-- bite: d16c3f33-48bd-4ee1-b6d7-cc83234c85a4 -->

Every lesson in this subject adds to one app, the Mama Put API, written in Python. But before we cook, we need a kitchen. So what do we install, and how do we know it all works before we write a single route? You write a function for an address like `/menu`, and Flask works out which function answers each request. Everything else — how input is checked, how the code is organised, how the pieces are wired together — you choose and build yourself, usually by adding packages.

Unlike net/http in Go, Flask doesn't come with Python. It's a **package** you add to your project, which is why this lesson only installs Python (through uv) and makes the empty project: in Your First Flask Server we add Flask and write the first server.

One honest word about running a Flask app, because tutorials differ: Flask's own entry point is its command line, `flask run`, or a production server such as **gunicorn** loading your app object. A Python file on its own only *builds* the app object — it listens on nothing until something runs it. (Many tutorials end the file with `if __name__ == "__main__": app.run(...)`; that works, but it ties starting the app to that one file, which is exactly what the factory pattern in Your First Flask Server avoids.) In this subject the dev command is `uv run flask --app app.main run`, which is the same program as `uv run python -m flask --app app.main run` — `uv run` just runs it inside the project's environment.

## Seeing the set-up
<!-- bite: 9dff6f31-f5e5-4852-9396-0dcdad289d46 -->

Here's everything we'll install and check, in order. The blue boxes are the checks: if each one passes, you're ready for Your First Flask Server.

![Setting up for Flask: uv and a Python 3.11 or newer with a version check, VS Code with the Python extension and curl, the mama-put project made with uv init, a check that the starter runs, then Docker and the PostgreSQL 17 image with a check of their own](../../../images/fl-setup.svg)

## Terms used in this lesson
<!-- bite: 819a2821-9c85-49a8-b25c-d867897d3d08 -->

1. **Python**: Python is a programming language, and these lessons need version 3.11 or newer. Newer is fine; every lesson works on any version from 3.11 on.
2. **uv**: uv is the current tool for managing Python versions, project environments and packages. It can download a Python for your project, make the project's isolated environment, and add packages such as Flask, recording exact versions in a lockfile.
3. **Virtual environment**: This is also called a **venv**. It is a folder holding one project's Python and its packages, so two projects can use different versions of the same package. uv makes one called `.venv` inside the project.
4. **pyproject.toml**: This is the project's settings file. It names the project, says which Python versions it accepts, and lists its packages. There is one per project, not one per file.
5. **Package**: A package is Python's word for a library of code you install, like Flask. You add packages with `uv add` and remove them the same way.
6. **Docker**: Docker runs programs in **containers**, small sealed boxes with everything the program needs. We use it to run PostgreSQL without installing it on your laptop.
7. **Image**: An image is the packed-up program a container starts from, like `postgres:17`. You download it once and start as many containers from it as you like.

## Step 1: install uv and Python
<!-- bite: 1865fb83-f745-4a95-a162-c3d489510874 -->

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
<!-- bite: 714aa121-4e06-4cc5-8e54-82a7c118f3da -->

Use **VS Code** (code.visualstudio.com) with the **Python** extension (search "Python" in the Extensions panel; it's the one by Microsoft). It understands Python once the extension is there: it runs the project's files, underlines mistakes, and shows you the type of the thing under your cursor. In Python that last one matters most of the time: Flask does **not** read your type hints the way FastAPI does, so the editor's view of a hint is advice for you, not a rule the framework enforces — a gap this subject meets properly in Input Validation 1.

To send requests to your app you'll use **curl**, a command-line program that sends one request and prints the answer.

- **macOS and Linux:** it's already there. Check with `curl --version`.
- **Windows 10 and 11:** it's there too, as `curl.exe`. In PowerShell, type `curl.exe`, not `curl`, because in older PowerShell `curl` is another command with different options.

**Done when** VS Code has the Python extension, and `curl --version` (or `curl.exe --version`) prints a version.

## Step 3: make the project
<!-- bite: 52734cb5-a601-4af2-9868-098e50bab7c2 -->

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

The `requires-python` line is the range of Python versions this project accepts. If yours says something older than 3.11, change it to `">=3.11"` now; the lessons use syntax from 3.11 on.

The dependencies list is empty on purpose: there's no download yet, because Flask is added in Your First Flask Server, the lesson that first uses it. The first `uv run` (step 4) creates the `.venv` folder and `uv.lock`, with the exact version of everything installed. Commit the lockfile when it appears, so the project is the same on every machine.

**Done when** the `mama-put` folder exists, `pyproject.toml` says `name = "mama-put"` and a `requires-python` of 3.11 or newer, and `.gitignore` exists.

## Step 4: check that it all runs
<!-- bite: 046b268b-f2e8-4094-a1d0-2168a6aeb6e1 -->

Run the starter program uv made for you:

```bash
uv run python main.py
# (should print uv's greeting line for this project)
```

`uv run` first makes sure the project's environment exists and matches `pyproject.toml`, then runs the command inside it. That's the habit for the whole subject: you never activate anything by hand, and `uv run` is in front of every command.

Now a check that matters for Flask. Create a throwaway file `check.py`:

```python
dish: str = "Jollof rice"
print(f"Python runs, and the hint says {dish!r} is text.")
```

```bash
uv run python check.py
# Python runs, and the hint says 'Jollof rice' is text.
```

Before you run it again, change the line to `dish: str = 42` and predict what happens. (Predict first, then run. It still runs and prints `42`: a Python type hint is advice, not a guard. Nothing checks it at runtime — and Flask, unlike FastAPI, will not check your hints for you either. In this subject that checking is code *you* write, from Input Validation 1 on. In [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]] that gap is the whole subject.) Put the text back if you like, then delete `check.py` and the starter `main.py`: Your First Flask Server writes the real `app/main.py`.

**Done when** both commands ran under `uv run` without an error, and you saw that a wrong hint still runs.

## Step 5: Docker and PostgreSQL
<!-- bite: 13ee85e4-1055-40f4-a5a9-53f4153dcf21 -->

Mama Put stores its menu and orders in **PostgreSQL** from [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], and later uses Redis too. Rather than install each one, we run them in Docker containers. Install it now, so the big downloads are done before you need them.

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
<!-- bite: 006f9b1f-ad38-4b2f-b5c3-ab67bc6325e2 -->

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
<!-- bite: aed1af90-6f69-41c6-aeac-f0de25999a36 -->

1. **`uv: command not found`.** The installer changed your `PATH`, but only new terminals see it. Open a new one.
2. **A Python older than 3.11.** `requires-python` says so, or a lesson's syntax fails later. Run `uv python install 3.13` (or any 3.11-or-newer), and keep `requires-python = ">=3.11"` in `pyproject.toml`.
3. **Running uv outside the project folder.** `uv run` looks for `pyproject.toml` from the folder you are in upward. `cd mama-put` first.
4. **Committing `.venv/`.** It is build output, thousands of files. It belongs in `.gitignore`; if it is already tracked, remove it from git and add the line.
5. **`curl` in Windows PowerShell.** It may run a different command. Type `curl.exe`.
6. **Docker installed but not running.** "Cannot connect to the Docker daemon" means Docker Desktop isn't started (Windows, macOS) or the service is stopped (Linux: `sudo systemctl start docker`).
7. **`permission denied` on Linux.** You're not in the `docker` group yet, or you haven't logged out and in since adding yourself.

## Check your understanding
<!-- bite: ff0531b7-3f47-4beb-b1da-63489654e9e2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2b852e3f" -->
   What do you install in this lesson, before any Flask code exists?

   - [x] uv and a Python for the project; Flask itself is added later, with `uv add`
   - [ ] Flask, with `uv add` run now
   - [ ] A PostgreSQL server, installed on your laptop
   - [ ] Nothing; Python comes with your editor

   <details><summary>Answer</summary>

   This lesson installs the tool and makes the empty project. Flask is a package, not part of Python, so it arrives in Your First Flask Server, the first lesson that uses it.

   </details>

2. <!-- q: mcq id="bf3abc36" -->
   `check.py` says `dish: str = 42`. What happens when you run `uv run python check.py`?

   - [x] It runs and prints `42`: the hint is advice, and nothing checks it at runtime
   - [ ] It refuses to run: uv reports the type mistake and exits
   - [ ] It runs, and turns `42` into the text `"42"` for you
   - [ ] It runs, and crashes when it reaches the `print`

   <details><summary>Answer</summary>

   Python type hints are not enforced while the program runs. `42` goes into `dish` as a number, the `print` works, and the mistake is invisible until something stricter looks. Flask will not enforce the hint either; in this subject the checking at the door is code you write yourself.

   </details>

3. <!-- q: gap id="ba90f39f" answers="init" -->
   `uv ___ mama-put` creates the project folder, its `pyproject.toml`, a starter `main.py` and a `.gitignore`.

   <details><summary>Answer</summary>

   `uv init mama-put`. The first `uv run` afterwards creates `.venv/` and `uv.lock`, which is why the lockfile appears only once something has run.

   </details>

4. <!-- q: exact id="8ecde8e5" answer="17" -->
   The lessons run PostgreSQL from the Docker image `postgres:__`. Which number goes there?

   <details><summary>Answer</summary>

   `17`, as in `postgres:17`. That's the image Data with PostgreSQL 1 starts for real, so it's the one to pull now.

   </details>

5. <!-- q: open id="6afd2888" -->
   Why do these lessons run PostgreSQL in a Docker container instead of installing it on your laptop?

   <details><summary>Answer</summary>

   A container is the same on every computer, starts and stops with one command, and leaves nothing behind when it's removed. The same image runs on your laptop and, from Production Config and Docker 2, on the server, so "it works on my machine" problems don't creep in.

   </details>

## Before moving on
<!-- bite: b0df1b51-1038-428d-ac2e-77c64d952925 -->

You're done when `uv --version` printed a version, `uv run python main.py` and `uv run python check.py` both ran, and `docker run --rm postgres:17 psql --version` printed a version.

**Next:** [[backend/frameworks/flask/02-the-core-backend/002-flask|Your First Flask Server]]. The kitchen is ready; next we light the fire: add Flask to the project, and follow one request through the layers under it.

## Related
<!-- bite: 205ac108-27c4-4034-84d8-08d2a1ef761e -->

- [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]]: the Python course's own start, on uv, environments and `pyproject.toml`
- [[backend/01-foundations/02-http-servers/index|HTTP Servers]]: what's underneath every framework
- [[backend/frameworks/fastapi/01-getting-set-up/001-installing-and-setting-up-fastapi|The same lesson in FastAPI]]: compare how much the other Python framework needs installed
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|The same lesson in Express]]: compare how much Node needs installed

## About this lesson
<!-- bite: 9937eadb-70d1-4b92-a942-8a3400329e3d -->

- **Not run yet:** written from the install steps of uv, VS Code's Python extension, Docker Desktop and Docker Engine, and not run on a fresh machine, so menu names, the starter greeting and printed versions may differ a little. The uv commands here (`uv python install`, `uv init`, `uv run`) are on the live-check list for this batch.
- **Level:** Beginner. Lesson 01 of [[backend/frameworks/flask/index|Flask]]: installing and setting up, before the project is built from Your First Flask Server.
- **Written:** 2026-12-13. Planned as a stub from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10. The project folder stays `mama-put`, as every later lesson uses it, and the PostgreSQL image is `postgres:17`, as Data with PostgreSQL 1 uses. Python 3.11 or newer matches the range in [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]]. There was no toolchain pinned in the existing Flask notes, so this subject follows the FastAPI subject's pins: uv, Python 3.11 or newer, `postgres:17`.
