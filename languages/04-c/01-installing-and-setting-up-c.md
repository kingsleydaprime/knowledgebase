---
id: 8d4ab971-fde6-4da6-8f65-c244130b45cc
---

# Installing and Setting Up C

**Setting up C means installing a C compiler, learning the one command that turns your source into a program with every useful warning switched on, and opening your project in an editor that underlines mistakes as you type, so every later lesson builds the same way on your machine.**

## Before you start
<!-- bite: 23d1816d-3992-4d33-b195-8a98a90dc4a8 -->

You need [[languages/04-c/00-introduction|00 — Introduction to C]] read, and you should already be able to open a terminal, change directory and run a command there. No C compiler is assumed yet: step 1 checks what your machine already has before anything gets installed.

After this lesson you will be able to:

1. Install a C compiler on Windows, macOS or Linux, and record the version you got.
2. Open a C project in VS Code with the C/C++ extension, and read what its Problems panel tells you.
3. Build and run the first version of the `menu/` program with one `gcc` command that names its standard and turns warnings on.
4. Show why `-Wall -Wextra` is not optional, with a bug that compiles silently without it.

## What C is
<!-- bite: 2aac4b5d-0e17-4fc4-8080-63fbf49a883c -->

What is the language under the languages? C is a small language from 1972 that maps almost directly onto how a machine stores and moves data. Operating system kernels, the runtimes of Python and Java, databases and firmware are written in it.

C is a **compiled** language: you never run your `.c` file. A program called the **compiler** reads it and writes a separate, runnable program, and you run that. So the one thing to install is a compiler. On Linux and Windows that is usually **GCC** (the command `gcc`); on macOS it is **Clang**, which answers to the same `gcc` command and takes the same flags. This lesson starts the `menu/` program that [[languages/04-c/01-installing-and-setting-up-c|lesson 01]] to [[languages/04-c/06-pointers|lesson 06]] change one step at a time.

## Think of it like this
<!-- bite: b7ecba15-d4ef-4d49-92ee-c41c689b7d81 -->

Think of writing a letter in English for someone who reads only Yoruba. You don't hand them your draft; a translator reads it and hands back a finished Yoruba copy, and that copy is what gets read. If your English is unclear, the translator stops and asks, before anything is delivered.

**Where the analogy stops working.** A careful translator also warns you when a sentence is legal but probably not what you meant. A C compiler does that only if you ask: by default it stays quiet about most suspicious code. Turning those warnings on is half of this lesson.

## Where we stopped
<!-- bite: 7600f180-4251-40e1-9750-0bf50cfc8f73 -->

There is no program yet, and maybe no compiler. [[languages/04-c/00-introduction|Lesson 00]] was orientation only. By the end of this lesson, a folder called `menu/` will hold one `main.c` that prints the Mama Put menu greeting, built with warnings on and open in an editor that understands C. Every generated file — the `menu` binary and anything else a build leaves — is build output, not source; the project tree at the end lists only the source you keep.

## Terms used in this lesson
<!-- bite: 64eb0c02-03fd-4135-b710-636d29a1e1ff -->

1. **Compiler**: A program that turns C source text into a runnable program, checking the language rules on the way. `gcc` is the command you type; it runs every stage for you.
2. **GCC and Clang**: The two main free C compilers. GCC is the GNU one, standard on Linux; Clang is the one Apple ships. Both accept the flags this subject uses.
3. **Flag**: An option written after the command, starting with `-`, such as `-Wall`. Flags choose the standard, the warnings, the output name and more.
4. **Warning**: A message about code that is legal C but probably a bug. The program still builds, so a warning you never switched on is a bug you never hear about.
5. **Standard**: A published version of the C language (C99, C11, C17, C23). The `-std=` flag picks one, so your code means the same thing on every machine.
6. **Binary**: The runnable program the compiler writes, such as `menu` (`menu.exe` on Windows).

## Step 1: Install a C compiler
<!-- bite: 790072a4-e777-470a-b693-5667395a44b4 -->

First check, do not assume: run `gcc --version`. If it prints a version, go straight to step 2. If it says "command not found", install one:

- **Windows:** this subject's commands (`ls`, `./menu`, `nm`, `ldd`) are Linux commands, so the closest match is **WSL**, Linux inside Windows. Open PowerShell as administrator, run `wsl --install`, restart, open **Ubuntu** from the Start menu, and follow the Linux line below inside it. (A native route also exists: MSYS2 from [msys2.org](https://www.msys2.org), then `pacman -S mingw-w64-ucrt-x86_64-gcc` in its UCRT64 terminal.)
- **macOS:** run `xcode-select --install` and accept. It installs Clang, and `gcc --version` will then answer with "Apple clang": that is expected.
- **Linux:**

```bash
sudo apt install build-essential gdb      # Debian, Ubuntu, Mint, WSL
sudo dnf install gcc gdb                  # Fedora
```

`gdb` is the debugger [[languages/04-c/14-debugging-and-tooling|lesson 14]] uses; installing it now saves a trip. Open a **new** terminal afterwards and run `gcc --version` again.

**Done when** a new terminal prints a version for `gcc --version`.

## Step 2: Record your version, and know the standards
<!-- bite: 593b4dd8-5065-4a24-86c5-5ea8c1f3c5d8 -->

```bash
gcc --version
```

The recording machine printed `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`. Yours may differ; write your first line down beside your project, because later claims about warnings and defaults are claims about *that* compiler. The compiler you have can speak several versions of C:

| Standard | Notable |
|---|---|
| **C89/C90** | the old baseline; declarations must come before statements |
| **C99** | `//` comments, declare-anywhere, `stdint.h`, `bool`, designated initialisers |
| **C11** | `_Static_assert`, atomics, threads, anonymous structs |
| **C17** | bug fixes only |
| **C23** | `nullptr`, `constexpr`, `typeof`, `#embed`, `bool` as a keyword |

This subject writes `-std=c17` in every command, so your code means the same thing whatever your compiler's default is (worked example 3 shows why). C23 is named here, not taught in depth.

**Done when** your `gcc --version` line is written down and you can say which standard brought `//` comments.

## Step 3: Set up your editor: VS Code and the C/C++ extension
<!-- bite: ae1b2ea6-ec7f-4c62-96e6-e8b675091052 -->

Any editor works; this course uses [VS Code](https://code.visualstudio.com).

1. Install VS Code, open the Extensions view (`Ctrl+Shift+X`, macOS `Cmd+Shift+X`), and install **C/C++** by Microsoft. On Windows with WSL, also install **WSL**, then run `code .` from the Ubuntu terminal so VS Code works inside Linux.
2. Open the `menu/` folder from step 4 once it exists: **File → Open Folder…** (or `code .` from inside it).

A short tour of what you opened:

- **Explorer** (left): your files.
- **Problems** (`Ctrl+Shift+M`): errors the extension finds as you type, such as a missing semicolon, before you build.
- **Terminal** (`` Ctrl+` ``): opens inside `menu/`. Build here, with the full command from step 6.
- **Run button** (▷, top right of a `.c` file): builds and runs with the extension's own flags, which leave warnings off. Use the terminal instead, so `-Wall -Wextra` is always on.

**Done when** VS Code has `menu/` open and its integrated terminal starts there.

## Step 4: Make the menu folder
<!-- bite: 1c457d30-81cb-45c7-b1d7-35756df3cb24 -->

From wherever you keep your work:

```bash
mkdir -p menu
cd menu
```

Then open it in VS Code (step 3). This folder carries [[languages/04-c/01-installing-and-setting-up-c|lesson 01]] to [[languages/04-c/06-pointers|lesson 06]]: the greeting below becomes a multi-file program with macros, sized types and a bill walked with pointers.

**Done when** you are standing in an empty `menu/` folder and VS Code has it open.

## Step 5: Hello, menu
<!-- bite: dbe35972-c4dd-45c0-9e6f-7db536937ac2 -->

This is the whole first version of the running program. Save it as `menu/main.c`:

```c
#include <stdio.h>

int main(void) {
    printf("Mama Put menu\n");
    printf("jollof: 3000 cents\n");
    return 0;
}
```

- **`#include <stdio.h>`** pastes in the declarations for `printf`. `<>` searches system paths, `""` searches your project first.
- **`int main(void)`**: `void` explicitly means "no parameters". Bare `main()` means "unspecified parameters", which is different and worse.
- **`return 0`**: 0 is success. Non-zero is failure, and that's what a shell's `$?` and `&&` read → [[devops/01-linux/12-bash-scripting|Bash Scripting]].
- **`\n` matters.** Output to a terminal is sent a line at a time; without a newline it may not appear when you expect.

## Step 6: Build and run
<!-- bite: da649fff-f71e-4730-b6f3-e19ed5388c55 -->

Still inside `menu/`, build and run:

```bash
gcc -std=c17 -Wall -Wextra main.c -o menu && ./menu
```

```text
Mama Put menu
jollof: 3000 cents
```

No warnings, and the program printed its two lines. `-std=c17` picks the standard, `-Wall -Wextra` turns the warnings on, `-o menu` names the binary (without it, gcc writes `a.out`), and `&& ./menu` runs it only if the build succeeded. On native Windows the binary is `menu.exe`.

**Done when** the command runs with no warnings and the two lines above appear, in that order.

## Step 7: The flags you will use
<!-- bite: c2d8ee82-0c64-4228-8e2a-d6a24a66b09b -->

```bash
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 main.c -o menu
```

| Flag | Does |
|---|---|
| `-std=c17` | choose the language standard (`c99`, `c11`, `c17`, `c23`) |
| `-Wall -Wextra` | **turn on warnings — C's defaults are far too quiet** |
| `-Wpedantic` | warn on non-standard extensions |
| `-Werror` | warnings become errors; correct for CI |
| `-g` | debug symbols, for `gdb` |
| `-O0 / -O2 / -O3` | optimisation level; `-O0` for debugging |
| `-fsanitize=address,undefined` | runtime bug detection → [[languages/04-c/14-debugging-and-tooling\|Debugging and Tooling]] |
| `-I dir` | where to look for headers |
| `-L dir -lfoo` | link `libfoo` from `dir` |

You don't need them all yet. `-std=c17 -Wall -Wextra` goes on every build in this subject; the rest arrive with the lessons that need them. A build system that writes these for you is [[languages/04-c/13-build-systems|lesson 13]]; until then the plain `gcc` command is the whole machinery.

## Worked example 1: a compiler error, missing semicolon
<!-- bite: 52c1d9bf-2bc4-4ea2-8863-91f470724f38 -->

Save as `miss.c` and compile it. This is an **intentional failure** — the diagnostic below is real `gcc` output, trimmed:

```c
#include <stdio.h>
int main(void) {
    printf("Mama Put menu\n")
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra miss.c -o miss
```

```text
miss.c: In function ‘main’:
miss.c:3:30: error: expected ‘;’ before ‘return’
    3 |     printf("Mama Put menu\n")
      |                              ^
```

Read it left to right: file, line 3, column 30, then the rule, then the line with a caret under the spot. No binary was written. The fix is one character, at the caret; VS Code's Problems panel showed the same line before you built.

## Worked example 2: a bug only the warnings catch
<!-- bite: ec56d127-c854-46db-b1cb-6ff7648b64bb -->

Save as `total.c`. It prints a total that was never given a value — a real bug, and legal C:

```c
#include <stdio.h>

int main(void) {
    int total;
    printf("total: %d\n", total);
    return 0;
}
```

Build it twice, first with no flags, then with this subject's flags:

```bash
gcc total.c -o total
gcc -std=c17 -Wall -Wextra total.c -o total
```

The first build printed **nothing at all** and wrote a binary that prints whatever happened to be in memory. The second printed, trimmed:

```text
total.c:5:5: warning: ‘total’ is used uninitialized [-Wuninitialized]
    5 |     printf("total: %d\n", total);
total.c:4:9: note: ‘total’ was declared here
```

Same code, same compiler: the only difference is whether you asked. [[languages/04-c/06-pointers|Lesson 06]] shows the same pattern for use-after-free and returning a local's address.

## Worked example 3: which standard did I just compile?
<!-- bite: cceca5a9-27f1-41b9-9879-83c797329b7b -->

A complete program that prints the standard macro. Save as `version_check.c`:

```c
#include <stdio.h>

int main(void) {
    printf("%ld\n", (long)__STDC_VERSION__);
    return 0;
}
```

```bash
for s in c11 c17 c23; do printf '%s ' $s; gcc -std=$s -Wall -Wextra version_check.c -o version_check && ./version_check; done
printf 'default '; gcc -Wall -Wextra version_check.c -o version_check && ./version_check
```

```text
c11 201112
c17 201710
c23 202311
default 202311
```

Each `-std=` choice stamped its own value, and the recording machine's default (no flag) was C23. That is why every command here writes `-std=c17`: without it, your compiler's default decides, silently, and an older compiler's default is older.

## The C in this lesson
<!-- bite: 800cae17-eda5-45d4-a6f9-31f9ab4ed253 -->

1. **`gcc --version`**: The check-and-record habit. Your recorded line is the compiler every later lesson's claims are about.
2. **`gcc -std=c17 -Wall -Wextra main.c -o menu`**: The build command for this subject: a named standard, warnings on, a named binary.
3. **`&& ./menu`**: Run the binary only if the build succeeded.
4. **`#include <stdio.h>`, `int main(void)`, `printf`, `return 0`**: The four pieces every small C program starts from.
5. **`__STDC_VERSION__`**: The number the compiler stamps for the standard it used, so a program can say which C it was built as.

## Common pitfalls and traps
<!-- bite: 5764b53b-49ee-452f-b23f-19d6d2ba982d -->

1. **Compiling without `-Wall -Wextra`.** C's defaults are far too quiet; worked example 2's bug built with no message at all.
2. **Building with VS Code's ▷ button.** It uses the extension's own flags, without the warnings. Build in the terminal with the full command.
3. **Assuming the compiler's default standard.** The recording machine's default was C23; an older compiler's is older. Write `-std=c17`.
4. **Forgetting `-o`.** Without it, gcc writes `a.out` (`a.exe` on Windows), and `./menu` runs an older build or nothing.
5. **Running `menu` without `./`.** The shell looks in the current folder only when asked.

## Check your understanding
<!-- bite: 944d9037-b325-4f82-8fd9-cf29bc99e8de -->

Try each one before you open the answer.

1. <!-- q: exact id="b09fd62b" answer="201710" -->
   A program prints `__STDC_VERSION__` and the command was `gcc -std=c17`. Type the number it printed on the recording machine.

   <details><summary>Answer</summary>

   $201710$. The C17 choice stamps that value; C11 stamped $201112$ and C23 stamped $202311$ in the same run.

   </details>

2. <!-- q: mcq id="61ebe373" -->
   `int total;` is printed before it is given a value. Which build tells you about it?

   - [ ] `gcc total.c -o total`, because gcc always warns about real bugs
   - [x] `gcc -std=c17 -Wall -Wextra total.c -o total`
   - [ ] Neither: the program fails to compile either way

   <details><summary>Answer</summary>

   Only the build with `-Wall -Wextra`. Without flags gcc compiled it silently and wrote a binary that prints whatever was in memory; with them it warned `'total' is used uninitialized`.

   </details>

3. <!-- q: gap id="3231c4ae" answers="xcode-select --install" -->
   On macOS, the command that installs Apple's C compiler (Clang) is ___.

   <details><summary>Answer</summary>

   `xcode-select --install`. Afterwards `gcc --version` answers with "Apple clang", because on macOS the `gcc` command is Clang, which takes the same flags.

   </details>

4. <!-- q: exact id="c39ed790" answer="a.out" accept="a.out|a.exe" -->
   You run `gcc -std=c17 -Wall -Wextra main.c` with no `-o`. Type the name of the binary gcc writes on Linux.

   <details><summary>Answer</summary>

   `a.out` (`a.exe` on Windows). `-o menu` names the binary yourself, which is why every command here has it.

   </details>

5. <!-- q: open id="3f929ec1" -->
   VS Code's ▷ button built and ran your program fine. Why does this subject still tell you to build in the terminal?

   <details><summary>Answer</summary>

   Model answer: the button uses the extension's own build flags, which don't include `-Wall -Wextra` or `-std=c17`. A bug like an uninitialised variable then builds silently. The terminal command keeps the standard named and the warnings on for every build.

   </details>

## Practice — independent task
<!-- bite: e437740b-46a9-4b84-8d5a-d4fab01de081 -->

In your `menu/` folder, without looking back at the worked examples:

1. Record your `gcc --version` line in a note beside the folder.
2. Add a third `printf` line to `main.c` — a beans price — then rebuild with the step 6 command and run it. Predict the third line before running.
3. Deliberately remove the semicolon after the beans `printf`. Find the error in the Problems panel first, then rebuild and read gcc's line and column. Put the semicolon back.
4. Build `total.c` from worked example 2 both ways on your own machine, and write down whether your compiler warned without the flags.

**Done when** your version line is written down, the three-line greeting runs clean under `-std=c17 -Wall -Wextra`, the broken build's line and column were read correctly, and you know what your compiler says about `total.c` with and without the flags.

## Your project so far
<!-- bite: 1976a086-ee2b-40e3-8ece-96ec27871918 -->

```text
menu/
└── main.c                  ← lesson 01: the greeting, two printf lines, built with one plain gcc command
```

The `menu` binary and the scratch files from the worked examples (`miss.c`, `total.c`, `version_check.c`) are not part of the kept project; delete them when you're done.

## Tradeoffs, limits and extensions
<!-- bite: ba6eb7fe-4fb1-4b0e-8d12-187e1a67c635 -->

C is small, fast and everywhere: every operating system kernel (Linux, Windows, macOS), most language runtimes (CPython, HotSpot, V8, the Go runtime), the databases (SQLite, PostgreSQL, Redis), the infrastructure (nginx, OpenSSL, curl, git), and nearly all firmware → [[hardware/index|hardware]]. It is also the language every other one speaks when calling across languages, which is why [[languages/03-rust/15-unsafe-and-ffi|Rust's FFI lesson]] is about C.

The price: C gives you **no safety at all**. No bounds checking, no ownership, no null protection, no automatic memory management, no strings and no collections in the language. That is why Microsoft and Google both report that roughly 70% of serious security bugs in their large C and C++ codebases are memory-safety bugs → [[cybersecurity/06-attacks-and-threats/04-password-malware-and-exploits|Exploits]]. Not because C programmers are careless: the language gives you no mechanism to be careful *with*.

So: **learn C to understand the machine and read the world's infrastructure. Reach for it on new projects only when you genuinely need it** — embedded targets, existing C codebases, or a stable boundary other languages call into.

## Before moving on
<!-- bite: 958dc988-67d9-4408-b34a-405bd460f1a1 -->

Your compiler is installed and recorded, `menu/` is open in an editor that checks it as you type, and one `gcc` command builds the greeting with a named standard and every useful warning on. But what did that one command actually do? It ran four separate stages, and knowing them is what makes the next errors readable.

**Next:** [[languages/04-c/02-the-compilation-model|02 — The Compilation Model]]. Stop the build after each of its four stages, read what each leaves behind, and tell a compiler error from a linker error.

## Related
<!-- bite: c177b82c-914f-4d5e-a688-d33953cbd5cd -->

- [[languages/04-c/00-introduction|Introduction to C]] — what C is for, and the route through this subject
- [[languages/04-c/02-the-compilation-model|The Compilation Model]] — what the one `gcc` command does, stage by stage
- [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]] — `gdb` and the sanitizers
- [[languages/03-rust/index|Rust]] — the language built to replace this one
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 033e8a5c-b01a-4f21-8697-4f4115c5d293 -->

- **Run-verified:** `main.c`, the missing-semicolon failure and `version_check.c` were compiled and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only, as quoted. `total.c` was built both ways on the same machine on 2026-12-22: no output without flags, the `-Wuninitialized` warning with `-std=c17 -Wall -Wextra`. The install routes for Windows (WSL, MSYS2), macOS and Linux distributions other than Fedora, and the VS Code steps, are instructions for your machine written from each tool's documentation, not exercised here.
- **Level:** Beginner. Installing a C compiler, the build command this subject uses, and an editor set up to match.

*Sources: the GCC manual, Microsoft's WSL and VS Code C/C++ documentation, msys2.org, Apple's Command Line Tools documentation.*
