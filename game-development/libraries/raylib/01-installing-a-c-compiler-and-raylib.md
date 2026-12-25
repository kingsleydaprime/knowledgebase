---
id: 1b4f1fe8-2805-4ea8-8ccd-c5ad4c046313
---

# Installing a C Compiler and raylib

**We're installing a C compiler (`gcc` or `clang`) and raylib, a small C library that opens a window, draws 2D and 3D, plays sound and reads input, and setting things up so the compiler can find raylib.**

## Before you start
<!-- bite: adf308f2-4840-4562-bcc0-fb50b6ab2af2 -->

You know C basics: variables, functions, `if`, loops and structs → [[languages/04-c/index|C]]. You can open a terminal and run a command → [[devops/01-linux/index|Linux and the shell]].

After this lesson you will be able to:

- install a C compiler and raylib on Windows, macOS or Linux;
- check that a program using raylib compiles, links and runs;
- set up VS Code and a Makefile for the project.

## What we're installing
<!-- bite: 48eac888-c4c1-4207-8dc3-4d1144117a81 -->

Before we write a line of Rooftop Runner in C, the computer needs a compiler, the raylib library, and a way for the compiler to find raylib. How do we set that up on Windows, macOS and Linux? C code has to be **compiled** into a program before it runs, so we need a **compiler** (`gcc` or `clang`). **raylib** is a small C library that opens a window, draws 2D and 3D, plays sound and reads input. When we compile the game, the compiler needs raylib's **header** (`raylib.h`, the list of its functions) and the **linker** needs raylib's compiled code. **pkg-config** is a small tool that tells the compiler where both are.

## Seeing the set-up
<!-- bite: 7a9cf50f-3200-4410-b0cc-7dfd0025d218 -->

![Setting up for raylib: a C compiler, raylib itself, pkg-config, a check program, and an editor](../../images/gd-setup-raylib.svg)

## Terms used in this lesson
<!-- bite: 724fd147-4203-4ba7-a2ac-e3034f4fc78a -->

1. **Compiler**: A compiler turns C source code into a program the computer can run.
2. **Header**: A header file, such as `raylib.h`, declares a library's functions so your code can call them.
3. **Linking**: Linking joins your compiled code to a library's compiled code. Without it, calls to `InitWindow` have nothing to run.
4. **Shared library**: A shared library is compiled code that programs load when they start, such as `libraylib.so` on Linux.
5. **pkg-config**: pkg-config prints the compiler flags a library needs, so you don't have to remember its folders.

## Step 1 on Windows
<!-- bite: 3cdb28f3-4a9e-4627-976d-e043c83495d6 -->

Download the **raylib installer** from raylib.com (the Windows one, which includes a compiler). It installs raylib with w64devkit, a ready-made `gcc`, in `C:\raylib`.

Open `C:\raylib\w64devkit\w64devkit.exe`. It's a terminal where `gcc` and raylib are already set up; use it for every command in these lessons.

**Done when** `gcc --version` in that terminal prints a version.

## Step 1 on macOS
<!-- bite: cfd3cf83-a61c-42f3-a553-43ff294b0a2f -->

```bash
xcode-select --install          # Apple's compiler (clang) and tools
brew install raylib pkg-config  # needs Homebrew: brew.sh
```

**Done when** `clang --version` and `pkg-config --modversion raylib` both print a version.

## Step 1 on Linux
<!-- bite: 075ef843-c1e5-497d-9666-02ef05eeed25 -->

Fedora packages raylib: `sudo dnf install gcc make pkgconf raylib-devel`. On Debian and Ubuntu, build it from source (it takes a few minutes):

```bash
sudo apt install build-essential git cmake pkg-config libasound2-dev libx11-dev libxrandr-dev \
  libxi-dev libgl1-mesa-dev libglu1-mesa-dev libxcursor-dev libxinerama-dev libwayland-dev libxkbcommon-dev
git clone --depth 1 https://github.com/raysan5/raylib.git
cmake -S raylib -B raylib/build -DBUILD_SHARED_LIBS=ON
cmake --build raylib/build -j 2
sudo cmake --install raylib/build && sudo ldconfig
```

**Done when** `pkg-config --modversion raylib` prints 5.0 or later.

## Step 2: check it compiles, links and runs
<!-- bite: 39ab4d6b-d93d-4390-a7b2-83d44312b8be -->

Make a `rooftop-runner` folder with `version.c`:

```c
#include <stdio.h>
#include "raylib.h"

int main(void) {
    printf("raylib %s\n", RAYLIB_VERSION);   // a macro from raylib.h
    return 0;
}
```

```bash
gcc version.c -o version $(pkg-config --cflags --libs raylib) -lm
./version
```

On Windows's w64devkit, use `gcc version.c -o version.exe -lraylib -lgdi32 -lwinmm` instead.

**Done when** it prints `raylib 5.0` or later.

## Step 3: the editor and a Makefile
<!-- bite: a36003a6-c319-49e6-9792-7e04419489c8 -->

Install [VS Code](https://code.visualstudio.com) and Microsoft's **C/C++** extension, and open the `rooftop-runner` folder. Then add a `Makefile`, so building is one word, `make`:

```make
CFLAGS = -Wall -Wextra -std=c99 $(shell pkg-config --cflags raylib)
LIBS   = $(shell pkg-config --libs raylib) -lm

rooftop-runner: main.c
	$(CC) $(CFLAGS) main.c -o rooftop-runner $(LIBS)
```

The line under the target must start with a **tab**, not spaces. `main.c` arrives in the next lesson.

**Done when** VS Code opens `version.c` without red underlines under `raylib.h`.

## Your project so far
<!-- bite: 8af58933-ad3a-4cfd-9d94-7d2c0667dd2e -->

```text
rooftop-runner/
├── version.c   prints raylib's version: the install works
└── Makefile    builds main.c into rooftop-runner
```

## Common pitfalls
<!-- bite: e080579a-8c09-4052-b604-6cf72695f31b -->

1. **"raylib.h: No such file".** The compiler can't find the header: raylib isn't installed, or the `pkg-config` part is missing from the command.
2. **"undefined reference to …".** Compiling worked but linking didn't: the libraries at the end of the command are missing.
3. **"error while loading shared libraries" on Linux.** The library was installed but the system hasn't noticed. Run `sudo ldconfig`.

## Check your understanding
<!-- bite: 6708693a-9e68-459f-a712-dc08193c2ffd -->

1. <!-- q: mcq id="4666058d" -->
   A build fails with "undefined reference to InitWindow", though `raylib.h` was found. Which step failed?

   - [x] Linking
   - [ ] Finding the header
   - [ ] Installing the compiler
   - [ ] Running the program

   <details><summary>Answer</summary>

   The header was found, so compiling worked. Joining raylib's compiled code in is linking, and that's what's missing.

   </details>

2. <!-- q: mcq id="9da6af25" -->
   What does `pkg-config --cflags --libs raylib` do?

   - [x] Prints the flags that tell the compiler and linker where raylib is
   - [ ] Installs raylib
   - [ ] Compiles the game
   - [ ] Updates raylib to the newest version

   <details><summary>Answer</summary>

   It prints flags such as `-I/usr/include` and `-lraylib`, which `$( … )` drops into the `gcc` command.

   </details>

3. <!-- q: mcq id="bf9ebbf2" -->
   `make` says "missing separator". What's the likeliest cause?

   - [x] The command line under the target starts with spaces instead of a tab
   - [ ] raylib isn't installed
   - [ ] main.c is empty
   - [ ] pkg-config is missing

   <details><summary>Answer</summary>

   Make requires each command line to start with a tab character.

   </details>

## Before moving on
<!-- bite: 52c05993-3d2f-4362-8ec0-4e5aab296d3c -->

You're done when `version` prints raylib's version and VS Code is happy with `raylib.h`.

**Next:** [[game-development/libraries/raylib/02-your-first-window|Your First Window]]. Everything is installed; next we open a window and draw the sky and Ada.

## About this lesson
<!-- bite: 2a33fb90-4c96-46a6-9dee-3baeb83ae347 -->

- **Not run yet:** written from memory and not run on each system, so package names and versions may differ a little.
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]].
- **Written:** 2026-12-09.
