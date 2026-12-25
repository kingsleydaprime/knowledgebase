---
id: 0257da20-5bda-4e27-809f-5d27c6132e7f
---

# Installing and Setting Up C++

**Setting up C++ means installing a C++ compiler, building with `g++` (not `gcc`) with a named standard and warnings on, and opening your project in an editor that underlines mistakes as you type, so every later lesson builds the same way on your machine.**

## Before you start
<!-- bite: ef2d789f-cc83-44bd-833d-9ec2e3080a89 -->

You need [[languages/05-cpp/00-introduction|00 — Introduction to C++]] read, and C first: this subject builds on [[languages/04-c/01-installing-and-setting-up-c|C's set-up]] and [[languages/04-c/02-the-compilation-model|C's compilation model]]. If you did the C subject on this machine, you already have most of what this lesson installs, and step 1 will say so.

After this lesson you will be able to:

1. Install a C++ compiler on Windows, macOS or Linux, and record the version you got.
2. Open a C++ project in VS Code with the C/C++ extension.
3. Build and run the first version of the `menu/` program with `g++`, a named standard and warnings on.
4. Explain why `gcc` fails to link a C++ program that `g++` builds.

## What C++ is
<!-- bite: 774f87f3-65f7-4412-8096-61c55feb5daa -->

What if C could organise a big program without getting any slower? C++ is that language: C, plus classes, templates and a large standard library, built so that what you don't use costs you nothing. Game engines, web browsers and trading systems are written in it.

Like C, it is compiled: a **compiler** turns your `.cpp` file into a runnable program, and you run that. The compilers are the same families as C — **GCC** (command `g++`) and **Clang** (`clang++`) — so if you set up C, you mostly have C++ already. What differs is the command: C++ programs need the C++ standard library linked in, and `g++` does that while `gcc` does not. [[languages/05-cpp/02-what-cpp-added|Lesson 02]] explains what C++ added to C, after you have it running.

## Think of it like this
<!-- bite: 480615b1-eb59-497d-bf70-9ec08a94efc5 -->

Think of a well-equipped kitchen built on top of a plain one. The plain kitchen (C) has a fire, pots and knives. The bigger one (C++) adds a food processor, labelled containers and timers — and none of them run unless you switch them on, so the plain cooking is just as fast as before.

**Where the analogy stops working.** A real kitchen's new tools come with guards. C++'s don't: every sharp edge of C is still there, and the new tools have sharp edges of their own. The compiler's warnings, switched on in this lesson, are the nearest thing to a guard.

## Where we stopped
<!-- bite: ec5ba5f7-626c-4178-adb8-ffeb2959be86 -->

There is no C++ program yet. By the end of this lesson, a folder called `menu/` will hold one `main.cpp` that prints the Mama Put menu greeting, built with `g++` and warnings on, open in an editor that understands C++. The binary and any scratch files are build output, not source.

## Terms used in this lesson
<!-- bite: eb9b3e18-0b64-4272-947e-53354357e8fd -->

1. **Compiler**: A program that turns C++ source into a runnable program, checking the language rules on the way. `g++` and `clang++` are the commands.
2. **C++ standard library**: The library that ships with the compiler: `std::string`, `std::cout`, containers and algorithms. It lives in the namespace `std`.
3. **Linking**: The last build step, which joins your compiled code to the libraries it uses. `g++` links the C++ standard library for you; `gcc` doesn't.
4. **Standard**: A published version of C++ (C++17, C++20, C++23). The `-std=` flag picks one, so your code means the same thing on every machine.
5. **Warning**: A message about code that is legal but probably a bug. The program still builds, so warnings you never switch on are bugs you never hear about.

## Step 1: Install a C++ compiler
<!-- bite: c91fa6c9-b06d-43f1-a6b4-4192cf4c5680 -->

First check, do not assume: run `g++ --version`. If it prints a version, go straight to step 2. If you set up the C subject on this machine, it almost certainly does. Otherwise:

- **Windows:** use **WSL**, as the C subject does, so the Linux commands in these lessons work: run `wsl --install` in PowerShell as administrator, restart, open **Ubuntu**, and follow the Linux line below. (Native route: MSYS2 from [msys2.org](https://www.msys2.org), then `pacman -S mingw-w64-ucrt-x86_64-gcc` in its UCRT64 terminal, which brings `g++` too.)
- **macOS:** run `xcode-select --install`. It installs Clang; `g++ --version` then answers with "Apple clang", which is expected and takes the same flags.
- **Linux:**

```bash
sudo apt install build-essential gdb      # Debian, Ubuntu, Mint, WSL
sudo dnf install gcc-c++ gdb              # Fedora
```

On Fedora the C++ compiler is a separate package (`gcc-c++`) from the C one (`gcc`). Open a **new** terminal afterwards and run `g++ --version` again.

**Done when** a new terminal prints a version for `g++ --version`.

## Step 2: Record your version, and know the standards
<!-- bite: c7eb2807-fd43-443a-a474-447270d0857a -->

```bash
g++ --version
```

The recording machine printed `g++ (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`. Write your first line down beside your project. The compiler you have speaks several versions of C++:

| Standard | Notable |
|---|---|
| **C++98/03** | the original standard; templates, the STL |
| **C++11** | the language changed: `auto`, lambdas, move semantics, smart pointers, range-for, `nullptr`, threads |
| **C++14** | generic lambdas, `make_unique` |
| **C++17** | structured bindings, `std::optional`, `std::variant`, `if constexpr`, filesystem |
| **C++20** | concepts, ranges, modules, coroutines, `<=>` |
| **C++23** | `std::expected`, `std::print`, deducing `this` |

**C++11 is the dividing line**: code before and after it looks like two languages, and "modern C++" means C++11 or later. This subject writes `-std=c++20` in every command.

**Done when** your `g++ --version` line is written down and you can name the standard that brought smart pointers.

## Step 3: Set up your editor: VS Code and the C/C++ extension
<!-- bite: 94e90f97-5a16-4951-a231-df39f22a6fc2 -->

Any editor works: Visual Studio (Windows), CLion (JetBrains, free for non-commercial use), or [VS Code](https://code.visualstudio.com), which this course uses. If you set up C, this step is already done.

1. Install VS Code, open the Extensions view (`Ctrl+Shift+X`, macOS `Cmd+Shift+X`), and install **C/C++** by Microsoft. On Windows with WSL, also install **WSL** and run `code .` from the Ubuntu terminal.
2. Open the `menu/` folder from step 4 once it exists: **File → Open Folder…** (or `code .` from inside it).

A short tour:

- **Explorer** (left): your files.
- **Problems** (`Ctrl+Shift+M`): errors the extension finds as you type.
- **Terminal** (`` Ctrl+` ``): opens inside `menu/`. Build here, with the full command from step 6.
- **Run button** (▷, top right of a `.cpp` file): builds with the extension's own flags, which leave warnings off and may not pick C++20. Use the terminal instead.

**Done when** VS Code has `menu/` open and its integrated terminal starts there.

## Step 4: Make the menu folder
<!-- bite: b71e6f07-3862-4682-ac5f-72c6995c48c1 -->

From wherever you keep your work (if you did the C subject, use a different parent folder so its `menu/` stays as it is):

```bash
mkdir -p menu
cd menu
```

Then open it in VS Code (step 3).

**Done when** you are standing in an empty `menu/` folder and VS Code has it open.

## Step 5: Hello, menu
<!-- bite: 6ea715f4-ec1a-437f-b6c8-4a25166f5144 -->

Save this as `menu/main.cpp`:

```cpp
#include <iostream>
#include <string>

int main() {
    std::string kitchen = "Mama Put";
    std::cout << kitchen << " menu\n";
    std::cout << "jollof: 3000 kobo\n";
    return 0;
}
```

- **`std::`**: everything in the standard library lives in the namespace `std`.
- **`<<`**: an overloaded operator, not a bit shift. `std::cout` is an object that writes to the terminal.
- **`std::string`** manages its own memory and frees itself — the first thing C++ adds over C's character arrays.
- **`"\n"` over `std::endl`**: `endl` also flushes the output, which is usually a cost you didn't want.

**Never write `using namespace std;`** in a header, and preferably not at all: it pulls thousands of names into your code and causes baffling clashes (`std::count` against your own `count`).

## Step 6: Build and run
<!-- bite: 4192ee0e-5589-4bb8-8fb3-d10f50b69bce -->

Still inside `menu/`:

```bash
g++ -std=c++20 -Wall -Wextra main.cpp -o menu && ./menu
```

```text
Mama Put menu
jollof: 3000 kobo
```

`-std=c++20` picks the standard, `-Wall -Wextra` turns warnings on, `-o menu` names the binary, and `&& ./menu` runs it only if the build succeeded. The fuller command adds `-Wpedantic` (warn on non-standard extensions), `-g` (debug symbols) and `-O2` (optimise), exactly as in C.

**Done when** the command runs with no warnings and the two lines above appear, in that order.

## Worked example 1: gcc against g++
<!-- bite: 4e6386b8-7c83-4afc-85de-765117bc7b7d -->

Build the same `main.cpp` with `gcc` instead of `g++`. This is an **intentional failure**; the output below is real, trimmed:

```bash
gcc -std=c++20 main.cpp -o menu2
```

```text
main.cpp:(.text+0x31): undefined reference to `std::cout'
/usr/bin/ld.bfd: main.cpp:(.text+0x36): undefined reference to `std::basic_ostream<…>& std::operator<< …'
```

Read the species, as in C's [[languages/05-cpp/02-what-cpp-added|lesson 02]]: `undefined reference` is a **linker** error, not a compiler error. `gcc` compiled the C++ code fine (it recognises `.cpp`), then linked without the C++ standard library, so `std::cout` and the `<<` operators have no definition. `g++` adds that library to the link. The long names with `<char, std::char_traits<char> …>` are C++'s templates showing through — [[languages/05-cpp/09-templates-and-concepts|lesson 09]].

## Worked example 2: which standard did I just compile?
<!-- bite: 5bab2555-b422-4f5b-98b6-3212c83b902d -->

Save as `version_check.cpp`:

```cpp
#include <iostream>

int main() {
    std::cout << __cplusplus << "\n";
    return 0;
}
```

```bash
for s in c++17 c++20 c++23; do printf '%s ' $s; g++ -std=$s version_check.cpp -o v && ./v; done
printf 'default '; g++ version_check.cpp -o v && ./v
```

```text
c++17 201703
c++20 202002
c++23 202302
default 202002
```

Each `-std=` choice stamps its own year and month, and this compiler's default was C++20. An older compiler's default is older (C++17 or C++14), which is why every command here names the standard instead of trusting the default.

## The C++ in this lesson
<!-- bite: f24d03ff-1e42-4540-baed-fe9dfc77d695 -->

1. **`g++ --version`**: The check-and-record habit.
2. **`g++ -std=c++20 -Wall -Wextra main.cpp -o menu`**: The build command for this subject: `g++`, a named standard, warnings on, a named binary.
3. **`#include <iostream>`, `std::cout <<`**: Printing, through an object and an overloaded operator.
4. **`std::string`**: A string that manages its own memory.
5. **`__cplusplus`**: The number the compiler stamps for the standard it used.

## Common pitfalls and traps
<!-- bite: 7c8c840d-7ae2-4454-889a-f68fce3bdd80 -->

1. **Building C++ with `gcc`.** The link fails with `undefined reference to std::cout`. Use `g++` (or `clang++`).
2. **Installing only `gcc` on Fedora.** The C++ compiler is the separate `gcc-c++` package.
3. **Trusting the default standard.** It differs between compilers and versions; write `-std=c++20`.
4. **Building with VS Code's ▷ button.** It uses the extension's own flags, without the warnings. Build in the terminal.
5. **`using namespace std;` in a header.** Every file that includes it inherits thousands of names.

## Check your understanding
<!-- bite: eeaa6214-0229-4cf2-ab67-8e0626d0e12b -->

Try each one before you open the answer.

1. <!-- q: mcq id="4b2f0821" -->
   `gcc -std=c++20 main.cpp -o menu` fails with `undefined reference to 'std::cout'`. What happened?

   - [ ] The code has a syntax error the compiler caught
   - [x] It compiled, but the link left out the C++ standard library, which `g++` adds
   - [ ] C++20 is not supported by gcc

   <details><summary>Answer</summary>

   A linker error, not a compiler error: `gcc` compiled the `.cpp` file, then linked without the C++ standard library. Build with `g++`.

   </details>

2. <!-- q: exact id="335761be" answer="202002" -->
   A program prints `__cplusplus` after `g++ -std=c++20`. Type the number it prints.

   <details><summary>Answer</summary>

   $202002$: the year and month of the C++20 standard. C++17 stamps $201703$ and C++23 $202302$.

   </details>

3. <!-- q: gap id="881d4e14" answers="C++11|c++11|11" -->
   "Modern C++" means code written for ___ or later, the standard that brought `auto`, lambdas, move semantics and smart pointers.

   <details><summary>Answer</summary>

   C++11. Code before and after it looks like two different languages.

   </details>

4. <!-- q: exact id="85fa8349" answer="gcc-c++" -->
   On Fedora, `gcc` is installed but `g++` is "command not found". Type the package name to install.

   <details><summary>Answer</summary>

   `gcc-c++`: `sudo dnf install gcc-c++`. Debian and Ubuntu bring both compilers in `build-essential`.

   </details>

5. <!-- q: open id="22d3bd3b" -->
   Why does this subject say "prefer `\n` to `std::endl`"?

   <details><summary>Answer</summary>

   Model answer: both end the line, but `std::endl` also flushes the output buffer every time, which forces a write to the terminal or file. Inside a loop that is a real slowdown you rarely need; `"\n"` ends the line and lets the library flush when it is efficient.

   </details>

## Practice — independent task
<!-- bite: 3ada248a-b61b-472a-b262-9e4744ad342f -->

In your `menu/` folder, without looking back at the worked examples:

1. Record your `g++ --version` line in a note beside the folder.
2. Add a second dish line to `main.cpp` (beans, with a price in kobo), rebuild with the step 6 command and run it. Predict the output before running.
3. Remove `#include <string>` and rebuild. Write down what your compiler says — on some compilers `<iostream>` happens to bring `std::string` with it, on others the build fails. Put the line back either way: rely only on what you include.
4. Build once with `gcc` instead of `g++` and name the stage the error comes from.

**Done when** your version line is written down, the three-line menu runs clean under `-std=c++20 -Wall -Wextra`, you have recorded what removing `<string>` did on your machine, and you named the `gcc` failure as a linker error.

## Your project so far
<!-- bite: 2442a8bb-6fab-461f-b98e-2e5b446bcf4b -->

```text
menu/
└── main.cpp                ← lesson 01: prints the Mama Put menu greeting with std::string and std::cout
```

The `menu` binary and the scratch files (`menu2`, `version_check.cpp`) are not part of the kept project; delete them when you're done.

## Tradeoffs, limits and extensions
<!-- bite: a740583e-16bb-4443-818a-2fafda63220f -->

The toolchain C++ inherits from C is the simplest there is — one compiler command — and also the reason big C++ projects need more: plain `g++` commands don't scale past a handful of files, which is why CMake and package managers arrive in [[languages/05-cpp/16-build-tooling-and-ecosystem|Build Tooling and Ecosystem]]. C++ builds are slower than C's, mostly because templates are compiled again for every type they are used with. And the compiler's warnings are a guard, not a guarantee: C++ inherits all of C's ways to corrupt memory, which [[languages/05-cpp/02-what-cpp-added|lesson 02]] faces head on.

## Before moving on
<!-- bite: 26937c34-f306-4930-bc2e-80ae7c2af22f -->

Your compiler is installed and recorded, `menu/` is open in an editor that checks it, and one `g++` command builds the greeting with a named standard and warnings on. You also saw that C++ is C's build model plus its own library. What exactly did it add to C, and what did it keep — including the bad parts?

**Next:** [[languages/05-cpp/02-what-cpp-added|02 — What C++ Added]]. The zero-cost premise, what C++ added to C, what it kept, and why it is really several languages.

## Related
<!-- bite: 08d6c5f3-e4f8-424d-81f1-3777d788c5c8 -->

- [[languages/05-cpp/00-introduction|Introduction to C++]] — what C++ is for, and the route through this subject
- [[languages/05-cpp/02-what-cpp-added|What C++ Added]] — the premise, and the subset to write
- [[languages/04-c/01-installing-and-setting-up-c|Installing and Setting Up C]] — the same compilers, set up for C
- [[languages/05-cpp/16-build-tooling-and-ecosystem|Build Tooling and Ecosystem]] — CMake, when one command is not enough
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 50466870-38e4-49fb-9bff-be9dd5aae1da -->

- **Run-verified:** `main.cpp`, the `gcc` link failure and `version_check.cpp` were built and run on 2026-12-22 with `g++ (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, as quoted (the second `undefined reference` line is trimmed). The install routes for Windows, macOS and other Linux distributions, and the VS Code steps, are instructions for your machine written from each tool's documentation, not exercised here.
- **Level:** Beginner. Installing a C++ compiler, the `g++` build command this subject uses, and an editor set up to match.

*Sources: the GCC manual, cppreference.com for the standards, Microsoft's WSL and VS Code C/C++ documentation.*
