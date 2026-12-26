---
id: 45382b24-086a-45bb-b102-0a9b9295d7b8
---

# Build Tooling and Ecosystem

**Build tooling is the set of programs that turn a C++ project into a working program, and the ecosystem is the libraries and tools that surround the language.**

## Before you start
<!-- bite: 21163319-adff-44e6-a70d-b9dbc2e5f2a8 -->

You need a working compiler and the `menu/` scratch programs from lessons 01–15 — this lesson gives that folder a build system it can grow into. Everything before it was built by hand with one `g++` command; from here, CMake describes the build and generates it.

After this lesson you will be able to:

1. Describe a project in modern, target-based CMake and build it from a clean directory.
2. Fetch a library three ways (vcpkg manifest, Conan, CPM/FetchContent) and say what each trades.
3. Turn on the warnings and sanitizers that catch what the compiler won't — and quote their real messages.
4. Wire tests into CTest, and sketch the CI job list worth copying.

Everything runnable below was actually run with `cmake` 4.3.0, `make` and `g++` 16.2.1 while this lesson was written (Ninja, `clang-tidy`, `clang-format`, vcpkg and Conan were **not** installed on the authoring machine, and the lesson says so wherever that matters). The project built here is the skeleton the capstone grows from.

## What build tooling is
<!-- bite: 0006f5e3-f4e9-41e6-bcd1-8ac2848176d4 -->

What turns a C++ project into a program? A real C++ project needs a way to build, fetch libraries, test and check code — four jobs that single `g++` commands stop covering the moment a project passes one file. This lesson is those four jobs, in the order a project meets them: build system, dependencies, tests, checks.

## Think of it like this
<!-- bite: bc9a5216-a9a7-49a4-837d-1d6d3b60520f -->

Think of a kitchen's fitted stations. The build system is the layout drawing that says where the ovens and sinks go for any room shape (CMake generates Makefiles or Ninja files from one description). Package managers are the suppliers who deliver ingredients in standard units. Tests are the tasting spoons. Warnings and sanitizers are the smoke alarms and the health inspector — unglamorous, and the reason nobody gets hurt.

**Where the analogy stops working.** Kitchens are built once. Builds are re-run thousands of times, by people who were not in the room — so the layout drawing must be executable by a stranger: configure, build, test, with no tribal knowledge. That strangeness-proofing is the whole subject of this lesson.

## Where we stopped
<!-- bite: 41a4fa05-299c-4400-af9a-a17ef79db9e5 -->

Fifteen lessons of scratch programs in `menu/`, each built by a hand-typed `g++` command. This lesson replaces the typing with a description: a `CMakeLists.txt` that builds the same greeting program as a library-plus-app-plus-test, from a clean build directory, on any machine with CMake. The capstone project that follows grows exactly this skeleton.

## Terms used in this lesson
<!-- bite: 018dedbf-ffbe-4a91-abcb-88727b1b4975 -->

1. **Build system**: The program that works out what to compile, in what order. **CMake** is the standard: it *generates* Makefiles or Ninja files from your description rather than building directly.
2. **Target**: A named thing to build in CMake — a library or an executable. Modern CMake is target-based: settings attach to targets, not to the world.
3. **Visibility keyword**: `PRIVATE` (this target only), `PUBLIC` (this target and its consumers), `INTERFACE` (consumers only, for header-only libraries).
4. **Manifest**: A project file listing dependencies with pinned versions (`vcpkg.json`), so every machine resolves the same set.
5. **Sanitizer**: A runtime checker linked into your program — AddressSanitizer (memory), UndefinedBehaviorSanitizer (UB), ThreadSanitizer (races) — that turns silent corruption into a named failure.
6. **CI**: Continuous integration — a server that builds and tests every change automatically (the job list at the end).

## CMake
<!-- bite: bed7eec2-2f5f-487e-838e-6e9d33b7edc6 -->

The de facto standard, and it generates rather than executes — producing Makefiles, Ninja files, or IDE projects from one description. Everything in [[languages/04-c/13-build-systems|the C build note]] applies; here's the C++-shaped version.

```cmake
cmake_minimum_required(VERSION 3.20)
project(myproject VERSION 1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)                 # -std=c++20, not -std=gnu++20
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)         # for clangd

add_library(core
    src/parser.cpp
    src/engine.cpp)

target_include_directories(core
    PUBLIC  ${CMAKE_CURRENT_SOURCE_DIR}/include
    PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)

target_compile_features(core PUBLIC cxx_std_20)
target_compile_options(core PRIVATE -Wall -Wextra -Wpedantic)

add_executable(app src/main.cpp)
target_link_libraries(app PRIVATE core)

enable_testing()
add_subdirectory(tests)
```

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -G Ninja
cmake --build build -j
ctest --test-dir build --output-on-failure
```

**"Modern CMake" means target-based.** Use `target_*` commands exclusively; never the old global `include_directories()` / `add_definitions()`. The visibility keywords are the whole point:

- **`PRIVATE`** — needed to build this target only
- **`PUBLIC`** — needed by this target *and* anything linking it
- **`INTERFACE`** — needed only by consumers (header-only libraries)

Get these right and consumers inherit include paths and flags automatically, which is what makes a library usable without documentation.

**Presets** (CMake 3.19+) replace the pile of shell scripts everyone used to have:

```json
// CMakePresets.json
{
  "version": 3,
  "configurePresets": [
    { "name": "debug",  "binaryDir": "build/debug",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "Debug",
                          "CMAKE_CXX_FLAGS": "-fsanitize=address,undefined" } },
    { "name": "release", "binaryDir": "build/release",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "Release" } }
  ]
}
```

```bash
cmake --preset debug && cmake --build build/debug
```

**Use Ninja** (`-G Ninja`) where it is installed. It's substantially faster than Make for large builds and parallelises better. (The authoring machine for this lesson had CMake and Make but no Ninja, so the worked example below generated Makefiles — the CMakeLists is identical either way.)

## Worked example 1: a project, built for real
<!-- bite: 8de1559d-8935-43ad-b92c-cb2b1b5cd44d -->

The skeleton the capstone grows. Layout:

```text
proj/
├── CMakeLists.txt
├── include/greet.h
├── src/greet.cpp
├── src/main.cpp
└── tests/test_core.cpp
```

`CMakeLists.txt` (the target-based shape from the CMake section, specialised):

```cmake
cmake_minimum_required(VERSION 3.20)
project(menu VERSION 1.0 LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
add_library(core src/greet.cpp)
target_include_directories(core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
target_compile_features(core PUBLIC cxx_std_20)
target_compile_options(core PRIVATE -Wall -Wextra -Wpedantic)
add_executable(app src/main.cpp)
target_link_libraries(app PRIVATE core)
enable_testing()
add_executable(core_tests tests/test_core.cpp)
target_link_libraries(core_tests PRIVATE core)
add_test(NAME core_tests COMMAND core_tests)
```

`include/greet.h` declares `std::string greeting(const std::string &name);`; `src/greet.cpp` returns `"Hello, " + name`; `src/main.cpp` prints `greeting("Ada")`. The test program asserts two facts about `greeting` and prints `all tests passed`. Then:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
./build/app
ctest --test-dir build --output-on-failure
```

On the authoring machine (CMake 4.3.0, Make generator, g++ 16.2.1) the app printed `Hello, Ada` and CTest reported `100% tests passed, 0 tests failed out of 1`. Note what the targets bought for free: `app` and `core_tests` both inherited the include path and the C++20 requirement from `core`'s `PUBLIC` declarations — neither target repeated a word of it. Change the standard in one place (`cxx_std_20`) and every consumer follows.

![Describe targets in CMakeLists, configure Make or Ninja files from it, compile and link, then run the registered tests; warnings, sanitizers and clang-tidy check around every step](images/cpp-build.svg)

**Answer:** `Hello, Ada`, one test passing, zero repeated boilerplate. Delete `build/` and the three commands rebuild everything — that reproducibility is the entire point.

## Package management
<!-- bite: f404a641-941f-43bf-ab11-06fbd4fb5e80 -->

C++ has no equivalent of Cargo or Go modules. What exists:

**vcpkg** (Microsoft) — the closest to a normal experience:

```bash
vcpkg install fmt spdlog catch2
cmake -B build -DCMAKE_TOOLCHAIN_FILE=$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake
```

```json
// vcpkg.json — manifest mode, versions pinned per project
{ "dependencies": ["fmt", "spdlog", "catch2"] }
```

**Conan** — Python-based, binary caching, strong in industry:

```ini
# conanfile.txt
[requires]
fmt/10.2.1
[generators]
CMakeDeps
CMakeToolchain
```

**CPM.cmake** — a thin wrapper over `FetchContent`; no external tool needed:

```cmake
CPMAddPackage("gh:fmtlib/fmt#10.2.1")
target_link_libraries(app PRIVATE fmt::fmt)
```

**FetchContent** — built into CMake, no dependencies at all:

```cmake
include(FetchContent)
FetchContent_Declare(fmt GIT_REPOSITORY https://github.com/fmtlib/fmt GIT_TAG 10.2.1)
FetchContent_MakeAvailable(fmt)
```

**System packages / vendoring / submodules** — as in C.

> **For a new project: vcpkg manifest mode, or CPM if you want zero extra tooling.** Neither is Cargo. Expect to spend real time on this, and expect C++ projects to have far fewer dependencies as a result — which is partly discipline and partly the friction.

Honest note from writing this lesson: neither vcpkg nor Conan was installed on the authoring machine, so the snippets above are the documented invocations, not verified runs. The CMake skeleton in Worked example 1 needs neither — which is itself the argument for starting dependency-free.

## Libraries worth knowing
<!-- bite: 126c3cf1-b525-4dc8-8ebf-51047b508633 -->

```text
fmt          formatting (std::format's origin; use it pre-C++20)
spdlog       logging, built on fmt
Catch2       testing — header-only, expressive
GoogleTest   testing — the industry default, with GoogleMock
Boost        the enormous incubator; much of it became the standard library
Abseil       Google's extensions — StatusOr, flat_hash_map, string utilities
nlohmann/json  JSON, with a very pleasant API
Eigen        linear algebra, expression templates
asio         networking and async (standalone or Boost); the basis of the proposed std::net
```

`nlohmann/json` and `fmt` are the two that most improve day-to-day C++ immediately.

## Testing
<!-- bite: 1695b062-b296-4450-8dac-50f0cc073464 -->

```cpp
// Catch2
#define CATCH_CONFIG_MAIN
#include <catch2/catch_test_macros.hpp>

TEST_CASE("stack push and pop", "[stack]") {
    Stack<int> s;
    REQUIRE(s.size() == 0);

    SECTION("after push") {          // each SECTION reruns the whole TEST_CASE
        s.push(42);
        REQUIRE(s.size() == 1);
        REQUIRE(*s.pop() == 42);
    }
}
```

```cpp
// GoogleTest
#include <gtest/gtest.h>

TEST(StackTest, PushIncreasesSize) {
    Stack<int> s;
    s.push(42);
    EXPECT_EQ(s.size(), 1);          // EXPECT_ continues; ASSERT_ aborts the test
}

TEST_P(...)                           // parameterised
MOCK_METHOD(...)                      // GoogleMock
```

**Catch2** for a new project (header-only, `SECTION` is a genuinely good idea); **GoogleTest** if you want mocking or match what most of the industry uses.

Wire into CTest so `ctest` runs everything:

```cmake
include(Catch)
catch_discover_tests(tests)
```

Neither framework was installed on the authoring machine either, so Worked example 1's test is a plain `assert` program registered with `add_test` — the same CTest wiring, zero dependencies. That is a perfectly good place to start.

## The tools that catch what the compiler won't
<!-- bite: a8bb80db-a0ea-4c4e-a5b3-3775ac7f2a31 -->

### Warnings

```bash
-Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wsign-conversion
-Wnon-virtual-dtor          # a base class without a virtual destructor
-Wold-style-cast            # C casts in C++ code
-Wsuggest-override
-Woverloaded-virtual        # hiding a base virtual by overloading
-Wnull-dereference -Wdouble-promotion -Wformat=2
-Werror                     # in CI
```

`-Wnon-virtual-dtor` and `-Wsuggest-override` catch two of the [[languages/05-cpp/07-inheritance-and-virtual-dispatch|silent inheritance bugs]] directly.

### Sanitizers

```bash
-fsanitize=address,undefined -fno-omit-frame-pointer -g -O1
-fsanitize=thread                          # separate build — incompatible with ASan
-D_GLIBCXX_DEBUG                           # libstdc++ debug mode: checks iterator
                                           # invalidation, bad comparators, bounds
```

`_GLIBCXX_DEBUG` is the C++-specific one and it's under-used. It catches the [[languages/05-cpp/10-the-stl-containers|iterator invalidation]] bugs that ASan often misses, and turns "strict weak ordering violated" from a crash into a message.

## Worked example 2: three checkers, three catches
<!-- bite: cb51f984-18ce-469b-ac4a-d88cf4a623b1 -->

Each checker below was run on the authoring machine (g++ 16.2.1) against a snippet carrying exactly one fault.

**Warnings.** A base class with a virtual function and a plain destructor, plus one C-style cast, built with `-Wnon-virtual-dtor -Wold-style-cast`:

```text
warning: 'class Base' has virtual functions and accessible non-virtual destructor [-Wnon-virtual-dtor]
warning: use of old-style cast to 'int' [-Wold-style-cast]
```

Lesson 07's silent bug (the derived destructor that never runs) is a named warning here, before it is a leak.

**UBSan.** Signed overflow, built `-fsanitize=undefined`:

```text
runtime error: signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'
```

The program printed the wrapped result anyway — the sanitizer's job is to *name* the undefined behaviour, not to fix it.

**Debug mode.** The erase-in-a-loop bug from [[languages/05-cpp/10-the-stl-containers|lesson 10]], built `-D_GLIBCXX_DEBUG`: the run aborted inside `gnu_debug::_Safe_iterator::operator++()` (in `safe_iterator.h`), naming the invalidated iterator advance instead of corrupting memory quietly. The same loop under plain optimised builds is the undefined behaviour from lesson 10, undiagnosed.

**Answer:** three different fault classes — a silent inheritance bug, an arithmetic overflow, an invalidated iterator — each named at build or run time by the checker built for it. `clang-tidy` (not installed here) is the fourth, static-analysis layer over the same fault families.

### `clang-tidy`

```yaml
# .clang-tidy
Checks: >
  bugprone-*,
  cppcoreguidelines-*,
  modernize-*,
  performance-*,
  readability-*,
  -modernize-use-trailing-return-type
WarningsAsErrors: 'bugprone-*'
```

```bash
clang-tidy src/*.cpp -- -std=c++20 -Iinclude
run-clang-tidy -p build                     # parallel, over compile_commands.json
```

**This is the tool that enforces the modern subset** from [[languages/05-cpp/15-modern-cpp-and-modules|Modern C++]]. `modernize-*` will rewrite loops to range-for, `NULL` to `nullptr`, and `new` to `make_unique` — with `-fix`, automatically. On an older codebase that's a genuinely useful afternoon. (Not run here: `clang-tidy` was not installed on the authoring machine — `command -v clang-tidy` empty — so treat the config above as the documented starting point, and verify on your machine.)

### Formatting and static analysis

```bash
clang-format -i src/*.cpp                   # .clang-format at the project root
cppcheck --enable=all --std=c++20 src/
g++ -fanalyzer                              # GCC's static analyzer
include-what-you-use                        # find unnecessary #includes
```

`clang-format` with a committed `.clang-format` ends style arguments the way `gofmt` does — just decided later and less completely.

### Compile-time and binary size

```bash
cmake --build build -- -j                   # parallelism first
ccache g++ ...                              # cache compilations; large win on rebuilds
clang -ftime-trace                          # per-file compile timeline (view in chrome://tracing)
ClangBuildAnalyzer                          # what's actually slow to compile
bloaty app                                  # what's in the binary
```

C++ build times are a real productivity cost, and the usual causes are template instantiation and heavy headers. **`ccache` and `-ftime-trace`** are the first two things to reach for. Longer-term: forward declarations, the pimpl idiom, extracting non-template code from templates, and eventually modules.

## A CI setup worth copying
<!-- bite: 68a64e19-ca11-48c0-b819-52165dcf9deb -->

```yaml
- Build: Debug + Release, GCC + Clang
- Warnings: -Wall -Wextra -Werror
- Tests under: -fsanitize=address,undefined AND -D_GLIBCXX_DEBUG
- Separate job: -fsanitize=thread
- clang-tidy on changed files
- clang-format --dry-run --Werror
- Coverage: gcov/lcov or llvm-cov
```

Building with **both GCC and Clang** catches more than either alone — they disagree about enough that it's a cheap correctness check.

## The C++ in this lesson
<!-- bite: b52b807a-bbbc-4a1d-bdb5-329278234548 -->

1. **CMake**: target-based (`PRIVATE`/`PUBLIC`/`INTERFACE`), standards as targets (`cxx_std_20`), presets instead of shell scripts, Ninja where available. Configure generates; the generator builds.
2. **Dependencies**: no Cargo equivalent — vcpkg manifest mode or Conan for managed libraries, CPM/FetchContent for zero-tooling fetches, system packages and vendoring as before. Expect friction; depend little.
3. **Testing**: Catch2 (sections, header-only) or GoogleTest (mocks, industry default), wired into CTest — or a plain assert program registered the same way, as verified here.
4. **Checks**: warning walls (`-Wnon-virtual-dtor`, `-Wold-style-cast`, `-Wsuggest-override`), sanitizers per fault class (address/undefined/thread), `_GLIBCXX_DEBUG` for iterator and comparator sins, `clang-tidy` modernize-* for the subset.
5. **Speed**: parallel builds, `ccache`, `-ftime-trace` diagnosis; CI = both compilers, warnings as errors, sanitizer jobs, tidy and format gates.

## Common pitfalls and traps
<!-- bite: 3ab3fb4b-a074-458a-9299-9c6dc650a262 -->

1. **Global CMake settings.** `include_directories()` and friends leak flags into every target. Target commands with visibility keywords, or consumers inherit chaos.
2. **Hardcoding `-std=gnu++20`.** Extensions dialect by default; `CMAKE_CXX_EXTENSIONS OFF` (and `cxx_std_20`) pins the standard you mean.
3. **Shipping a library with no test wiring.** `enable_testing()` + `add_test` costs five lines and makes `ctest` the front door (Worked example 1).
4. **Warnings without `-Werror` in CI.** A warning nobody fails on is a suggestion everybody ignores — the non-virtual-destructor class of bug included.
5. **One sanitizer build.** ASan and TSan are incompatible; debug-mode (`_GLIBCXX_DEBUG`) catches a different family again. Three jobs, not one.
6. **Assuming the tidy config ran.** `clang-tidy`, Ninja, vcpkg and Conan were all absent on the authoring machine for this lesson — check `command -v` before quoting any of them as verified.

## Check your understanding
<!-- bite: 42d48a8a-be90-4a14-9e5b-535fa7a8f4cd -->

Try each one before you open the answer.

1. <!-- q: exact id="6266bcad" answer="Hello, Ada" accept="Hello, Ada\n" -->
   Worked example 1's app, built by the generated Makefiles — what does it print?

   <details><summary>Answer</summary>

   `Hello, Ada` — the library-plus-app wiring working from a clean configure.

   </details>

2. <!-- q: exact id="077d4d33" answer="1" -->
   CTest on the worked example project reports how many tests passed, out of how many?

   <details><summary>Answer</summary>

   $1$ of $1$ — `100% tests passed, 0 tests failed out of 1`, with a plain assert program as the whole test suite.

   </details>

3. <!-- q: mcq id="53fc6afc" -->
   `PUBLIC` on `target_include_directories(core ...)` means…

   - [ ] Only `core` itself sees the include path
   - [x] `core` and everything linking it inherit the path
   - [ ] Every target in every project sees it

   <details><summary>Answer</summary>

   The middle one. `PRIVATE` is self-only, `INTERFACE` is consumers-only; `PUBLIC` is both — which is why `app` needed no include line of its own.

   </details>

4. <!-- q: gap id="68a8045c" answers="non-virtual-dtor" accept="-Wnon-virtual-dtor" -->
   The warning that names lesson 07's missing-virtual-destructor bug is `-W___`.

   <details><summary>Answer</summary>

   `-Wnon-virtual-dtor` — verified firing on the snippet in Worked example 2.

   </details>

5. <!-- q: open id="eef34f7c" -->
   In your own words: why must sanitizer builds be separate CI jobs rather than one combined build?

   <details><summary>Answer</summary>

   Model answer: the sanitizers instrument the program incompatibly — AddressSanitizer and ThreadSanitizer cannot coexist in one binary, and debug-mode (`_GLIBCXX_DEBUG`) changes library behaviour globally. Each checker needs its own build, so CI runs them as separate jobs (with `-thread` explicitly its own, per lesson 14).

   </details>

6. <!-- q: exact id="51e6b922" answer="signed integer overflow" accept="overflow" -->
   UBSan on `INT_MAX + 1` reports a runtime error naming which condition?

   <details><summary>Answer</summary>

   `signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'` — verified; the wrapped value still printed, the UB was named regardless.

   </details>

## Check your understanding: worked problems
<!-- bite: c8ff0394-ec30-4eb9-9845-7e45e9e4f317 -->

1. <!-- q: exact id="3de2ca33" answer="Make" accept="Makefile" -->
   With no Ninja installed, what generator did the worked example's configure actually produce?

   <details><summary>Answer</summary>

   Make (the default Unix Makefiles) — the same `CMakeLists.txt` would have generated Ninja files with `-G Ninja` had it been present.

   </details>

2. <!-- q: exact id="a17e1662" answer="old-style" accept="old style" -->
   The cast `(int)d` in Worked example 2 drew which named warning?

   <details><summary>Answer</summary>

   `use of old-style cast to 'int' [-Wold-style-cast]` — the C cast spelling, flagged in C++ code.

   </details>

3. <!-- q: exact id="16fb89b2" answer="_Safe_iterator" accept="safe_iterator" -->
   Under `-D_GLIBCXX_DEBUG`, the erase-in-a-loop bug aborted inside which checked type?

   <details><summary>Answer</summary>

   `gnu_debug::_Safe_iterator` — its `operator++` refused to advance an invalidated iterator, naming the bug instead of corrupting memory.

   </details>

4. <!-- q: exact id="5f626c6e" answer="vcpkg" -->
   The manifest-mode package manager from Microsoft, pinned per project by `vcpkg.json`, is ___.

   <details><summary>Answer</summary>

   vcpkg — the documented starting point in the lesson (not installed on the authoring machine; verified by absence, stated honestly).

   </details>

## Practice — independent task
<!-- bite: 2c3fd32f-edb5-48b4-8463-0b5032106feb -->

Build the worked example yourself, then break it on purpose:

1. Recreate the `proj/` layout, configure, build, run the app and `ctest`. Predict `Hello, Ada` and `1` passed before running.
2. Add `-Wnon-virtual-dtor -Wold-style-cast` to a scratch file with one fault of each kind; predict both warning names, then compile.
3. Build the overflow snippet with `-fsanitize=undefined` and the erase loop with `-D_GLIBCXX_DEBUG`; predict each checker's first error line before running.

**Done when** the project builds clean from an empty `build/`, the test passes, both warnings fired by name, and both sanitizer/debug outputs matched your predictions.

## Tradeoffs, limits and extensions
<!-- bite: d505e1a9-8125-47c2-9838-d7642a32b3a5 -->

Build tooling is where C++'s age shows: a generator-based build system because compilers differ, three-plus package managers because no standard won, header-heavy everything because modules arrived late. The mitigations are boring and effective — target-based CMake, pinned manifests, warnings as errors, sanitizer jobs, tidy gates — and they compound: a project with all of them catches its own bugs before its users do. The capstone project that follows this lesson is built on exactly this skeleton.

## Before moving on
<!-- bite: 058e1d67-40b1-47c6-a722-4df6108d59bd -->

You can describe, configure, build, test and check a C++ project with the standard tools, and quote what each checker actually says. The lessons end; the project begins.

**Next:** [[languages/05-cpp/17-capstone-1-the-tool-and-its-shape|17 — Capstone 1: The Tool and Its Shape]] — the `menu` skeleton from this lesson grows into a real CLI tool, tested as it goes.

## Related
<!-- bite: 09dba605-fcdb-4ae7-ae78-c37742a8304d -->
- [[languages/05-cpp/15-modern-cpp-and-modules|Modern C++ and Modules]] — the subset `clang-tidy` enforces
- [[languages/04-c/13-build-systems|C: Build Systems]] — Make and the fundamentals
- [[languages/04-c/14-debugging-and-tooling|C: Debugging and Tooling]] — gdb, Valgrind, perf, all applicable
- [[devops/05-ci-cd/08-ci-pipelines|CI Pipelines]] — where this belongs
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 10f32f74-839f-4b18-887b-e12bb944cc73 -->

- **Run:** the CMake project (CMake 4.3.0, Make generator — Ninja absent) configured, built `core`/`app`/`core_tests`, printed `Hello, Ada`, and passed `100% tests passed, 0 tests failed out of 1`; `-Wnon-virtual-dtor` and `-Wold-style-cast` fired by name; UBSan named the signed overflow; `-D_GLIBCXX_DEBUG` aborted the invalidated iterator in `_Safe_iterator::operator++`. Not run here (absent on the authoring machine, verified by `command -v`): Ninja, `clang-tidy`, `clang-format`, cppcheck, vcpkg, Conan, Catch2/GoogleTest — their snippets are the documented invocations, labelled as such. All with g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate. **Covers:** CMake, the package-manager situation, and the tools that catch what the compiler won't.
