---
id: d640d6a3-420e-48b6-aeb9-2e3aa8a3e889
---

# Installing Python and Pygame

**We're installing Python, which runs our code, Pygame, the library that opens a window, draws, plays sound and reads the keyboard, and a virtual environment to keep them together.**

## Before you start
<!-- bite: ea69c17f-3e53-4395-ad25-bf323907d90d -->

You know Python basics: variables, functions, `if` and loops → [[languages/06-python/index|Python]]. You can open a terminal and run a command → [[devops/01-linux/index|Linux and the shell]].

After this lesson you will be able to:

- install Python 3.10 or later on Windows, macOS or Linux;
- make a project folder with its own virtual environment;
- install Pygame into it, check it runs, and set up VS Code to use it.

## What we're installing
<!-- bite: c72a69ca-9290-47d4-8451-d1a8d4efb005 -->

Before we write a line of Rooftop Runner, the computer needs Python, Pygame and an editor that knows about both. How do we set that up so it works the same on Windows, macOS and Linux? **Python** runs our code. **Pygame** is the library that opens a window, draws, plays sound and reads the keyboard; we use **pygame-ce**, the community edition, which is the same library kept more actively up to date (you still write `import pygame`). A **virtual environment** is a folder inside the project that holds its own packages, so this game's Pygame never clashes with any other project.

## Seeing the set-up
<!-- bite: 0ac0eac7-d3b7-4959-b504-5d71d948d26c -->

![Setting up for Pygame: Python, a virtual environment, pygame-ce, a check that it runs, and an editor](../../images/gd-setup-pygame.svg)

## Terms used in this lesson
<!-- bite: 62f2e25e-d41f-4994-b70b-ece3d8d8ab53 -->

1. **Interpreter**: The interpreter is the program, `python`, that reads your `.py` files and runs them.
2. **Package**: A package is someone else's code you install to use in yours. Pygame is a package.
3. **pip**: pip is Python's package installer. It downloads a package and puts it where Python can find it.
4. **Virtual environment**: A virtual environment is a folder with its own copy of the interpreter's settings and its own packages, used by one project.
5. **PATH**: PATH is the list of folders your terminal searches when you type a command such as `python`.

## Step 1 on Windows
<!-- bite: 7a5715e4-4478-4399-85d2-e25e3f430005 -->

Download Python 3.12 or 3.13 from python.org. On the installer's first screen, tick **Add python.exe to PATH**, then **Install Now**.

Open a new terminal (PowerShell) and check:

```powershell
py --version
```

On Windows the `py` launcher is the reliable way to start Python. Use `py` wherever these lessons say `python3`.

**Done when** it prints `Python 3.12` or later.

## Step 1 on macOS
<!-- bite: af99ceae-690e-47a8-9067-cdf8b97802a1 -->

macOS may have an old Python, or none. Install a current one with [Homebrew](https://brew.sh), or the installer from python.org:

```bash
brew install python@3.12
python3 --version
```

**Done when** `python3 --version` prints 3.10 or later.

## Step 1 on Linux
<!-- bite: 58c1ecf3-0e46-4c28-9fe2-6ef8579c4eb4 -->

Most distributions already have Python 3. Check it, and add the virtual-environment module where it's packaged separately:

```bash
python3 --version
sudo apt install python3-venv python3-pip     # Debian and Ubuntu
sudo dnf install python3-pip                  # Fedora (venv is already included)
```

**Done when** `python3 --version` prints 3.10 or later and `python3 -m venv --help` prints its help.

## Step 2: a project with its own environment
<!-- bite: 23e3acb1-61c9-4d81-aab2-f648e84ce89a -->

```bash
mkdir rooftop-runner
cd rooftop-runner
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
```

The prompt now starts with `(.venv)`. That means `python` and `pip` are this project's own. Activate it again each time you open a new terminal for the game.

**Done when** `python -c "import sys; print(sys.prefix)"` prints a path ending in `rooftop-runner/.venv`.

## Step 3: install Pygame and check it
<!-- bite: 5ac1799b-9944-4f91-b6c3-ed186ca0b388 -->

```bash
pip install pygame-ce==2.5.2
pip freeze > requirements.txt      # a list of exact versions, so anyone can rebuild this environment
python -m pygame.examples.aliens   # a small game that ships with Pygame
```

**Done when** a window opens with Pygame's "aliens" example, and you can play it with the arrow keys and Space. Close it to carry on.

## Step 4: the editor
<!-- bite: 8528dd8a-e745-44b6-b389-6d5454b9c022 -->

Install [VS Code](https://code.visualstudio.com) and its **Python** extension (by Microsoft). Open the `rooftop-runner` folder, then press Ctrl+Shift+P (Cmd+Shift+P on a Mac), choose **Python: Select Interpreter**, and pick the one in `.venv`.

Add a `.gitignore` with one line, `.venv/`, so the environment never goes into git: `requirements.txt` is enough to rebuild it.

**Done when** VS Code's status bar shows the `.venv` interpreter and `import pygame` in a new file isn't underlined.

## Your project so far
<!-- bite: 1f9a2667-0e6f-4de9-a439-5befd9fa2e91 -->

```text
rooftop-runner/
├── .venv/              Python and Pygame for this project only
├── .gitignore          .venv/
└── requirements.txt    pygame-ce==2.5.2
```

## Common pitfalls
<!-- bite: 675592ed-603d-4e0e-aed3-1ca75832b176 -->

1. **"python is not recognized" on Windows.** PATH wasn't ticked in the installer. Use `py`, or run the installer again and choose **Modify**.
2. **Installing with the environment switched off.** Pygame then lands in the system's Python, and the game can't find it from `.venv`. Check for `(.venv)` before `pip install`.
3. **Both `pygame` and `pygame-ce` installed.** They fight over `import pygame`. Keep only `pygame-ce`.

## Check your understanding
<!-- bite: c6dcda5a-f0ba-4807-b310-c14bbcccbb6d -->

1. <!-- q: mcq id="8bd6af17" -->
   Why give the game its own virtual environment?

   - [x] So its packages and versions don't clash with any other project's
   - [ ] Because Pygame refuses to install without one
   - [ ] To make the game run faster
   - [ ] So the game runs on computers without Python

   <details><summary>Answer</summary>

   Each project keeps its own packages, so two projects can need different versions of the same library.

   </details>

2. <!-- q: mcq id="7872db47" -->
   You open a new terminal and `import pygame` fails, though it worked yesterday. What's the likeliest cause?

   - [x] The virtual environment isn't activated in this terminal
   - [ ] Pygame uninstalled itself
   - [ ] requirements.txt is missing
   - [ ] VS Code is closed

   <details><summary>Answer</summary>

   Activation lasts for one terminal. Run the activate command again, and the prompt shows `(.venv)`.

   </details>

3. <!-- q: mcq id="cc3be569" -->
   What is `requirements.txt` for?

   - [x] Recording exact package versions, so the environment can be rebuilt anywhere
   - [ ] Making Python start faster
   - [ ] Listing the game's levels
   - [ ] Telling git which files to ignore

   <details><summary>Answer</summary>

   `pip install -r requirements.txt` in a fresh environment installs exactly the same versions.

   </details>

## Before moving on
<!-- bite: ca322b01-ab17-4e7c-991e-30d3f9aec33c -->

You're done when Pygame's aliens example runs from your project's environment and VS Code uses that environment.

**Next:** [[game-development/libraries/pygame/02-your-first-window|Your First Window]]. Everything is installed; next we open our own window and draw the sky and Ada.

## About this lesson
<!-- bite: d21a1799-924e-45d3-b9ff-6496bc7641b8 -->

- **Not run yet:** written from memory and not run on each system, so installer screens and version numbers may differ a little.
- **Level:** beginner. Part of [[game-development/libraries/pygame/index|Pygame]].
- **Written:** 2026-12-09.
