---
id: ee956c58-4470-4c35-a686-91137f739e17
---

# Build Systems

**A build system turns a project's files into a working programme, rebuilding only what changed by tracking which files depend on which.**

## Before you start
<!-- bite: 24b016b9-0336-49f6-a294-5135386ab1fc -->

You need [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s `menu/` layout — `include/menu/`, `src/`, `tests/test_stack.c` — and [[languages/04-c/03-headers-and-the-translation-unit|lesson 03]]'s fact that `#include` is textual: the compiler sees one translation unit at a time and records nothing about who included what. You should be able to hand-compile the four translation units, link them, and print the $7300$-cent total. This lesson replaces those hand commands with Make and CMake, runs both on the recording machine, and proves the incremental rebuilds with real header touches.

After this lesson you will be able to:

1. Explain Make's model — targets, prerequisites, recipes — and write a Makefile with variables, a pattern rule, order-only prerequisites, and `.PHONY` targets.
2. Make Make learn header dependencies with `-MMD -MP`, and prove with a touched header that exactly the dependent objects rebuild.
3. Configure, build, and test the same project out of source with CMake, using `target_*` commands with correct `PRIVATE`/`PUBLIC` visibility.
4. Describe C's dependency options honestly — system packages, vendoring, header-only libraries, submodules, FetchContent, Conan/vcpkg — and say which are run here and which are fragments.
5. Build static and shared libraries, explain link order from a recorded failure, and say which library `-lstack` actually picked when both forms sat in the folder.

## What build systems are
<!-- bite: 19c8ccc2-e0be-4161-b936-15401c7136ba -->

A project with four translation units needs four compile commands and a link, typed in the right order, with the right `-Iinclude` on every line. Miss one and the failure arrives at link time, far from the typo. Double the project and the hand commands double; worse, the expensive mistake is the silent one — edit a header, forget that three files include it, and run a programme built from yesterday's objects. A build system is the machine-readable answer to "what must be rebuilt, and in what order?" Make records the answer as targets with prerequisites and timestamps. CMake records it as targets with visibilities and generates the executor's files. Both were run against `menu/` on the recording machine — GNU Make 4.4.1 and CMake 4.3.0 — and every build quoted here is that run, trimmed.

## Think of it like this
<!-- bite: dbd66fba-cbcc-4dd4-bf8b-3cfdd47687b9 -->

Think of a kitchen rule: remake a dish only if one of its ingredients arrived fresher than the dish. Nobody reheats the soup because potatoes were delivered; the onion soup waits until onions move. The rule needs two things written down — what goes into each dish, and when each ingredient last changed — and then the decision is mechanical.

**Where the analogy stops working.** Make's clock check is timestamps, not contents: touch a header without changing a word and Make rebuilds anyway, and edit a file inside the same timestamp tick and it may miss the change entirely. And Make does not know what goes into `main.o` until a tool tells it — the header list under each object is taught, via `-MMD`, not inferred from the source. The recipe list is only as honest as its teacher.

## Where we stopped
<!-- bite: 59d45890-d024-45bf-9157-9adc2e3fe109 -->

`menu/` holds `include/menu/prices.h` and `stack.h`, `src/main.c`, `prices.c` and `stack.c`, and `tests/test_stack.c`. The last lesson ended with hand commands: four `gcc -c` lines, a link line, and a test binary built by hand. There is no `Makefile` and no `CMakeLists.txt` yet, and nothing records that `main.o` depends on both headers. This lesson writes both build descriptions for the same files, runs a parallel build, a no-op rebuild, two header-touch incremental rebuilds, and a clean rebuild under Make; then repeats the configure-build-test cycle under CMake; then handles libraries and dependencies.

## Terms used in this lesson
<!-- bite: afcda4a2-ce52-4ef8-a879-c13639826855 -->

1. **Target**: The thing a rule produces — a file such as `build/main.o` or `menu`, or a phony name such as `all` that produces nothing and groups work. Make's question is always "is this target older than any prerequisite?"
2. **Prerequisite**: A file a target depends on. If any prerequisite is newer than the target, the recipe runs. `build/main.o` depends on `src/main.c` and, once taught, on both headers.
3. **Recipe**: The tab-indented commands a rule runs to remake its target. `$@`, `$<` and `$^` expand to the target, the first prerequisite, and all prerequisites.
4. **Pattern rule**: A rule with `%` standing for a stem — `build/%.o` from `src/%.c` — so one rule covers every source file instead of a paragraph per file.
5. **Order-only prerequisite**: A prerequisite after `|`, such as `| $(OBJ_DIR)`. It must exist before the recipe runs, but its timestamp never triggers a rebuild — a folder created once should not rebuild the world.
## Terms used in this lesson: continued
<!-- bite: 2c59d658-615f-437f-b62f-a64c9b03befe -->

6. **Phony target**: A target declared `.PHONY` because no file of that name is produced — `all`, `clean`, `test`. Without the declaration, a stray file named `clean` would silently disable the clean rule.
7. **Out-of-source build**: CMake's discipline of generating build files into a separate directory (`build/`) from a source tree that stays clean. The same sources can be configured twice, for two generators, without either polluting the other.
8. **Visibility**: CMake's `PRIVATE`, `PUBLIC` and `INTERFACE` on `target_*` commands: needed to build this target only, needed by this target and its consumers, or needed only by consumers. Correct visibility is what lets consumers skip knowing your include paths.
9. **Static and shared libraries**: The `.a` archive of objects copied into the binary at link time, versus the `.so` loaded at run time. `-fPIC` position-independent code is required for the shared form.
10. **Vendoring**: Copying a dependency's source into `third_party/` and building it yourself — ugly, completely reproducible, and very common in serious C projects for exactly that reason.

## Why a build system
<!-- bite: defac02a-471c-4820-a4de-0bb76a727275 -->

Compiling by hand doesn't scale past a couple of files. [[languages/04-c/12-modular-c-and-project-structure|Lesson 12]]'s ending is the shape at menu scale:

```bash
gcc -std=c17 -Wall -Wextra -Iinclude -c src/prices.c -o prices.o
gcc -std=c17 -Wall -Wextra -Iinclude -c src/stack.c -o stack.o
gcc -std=c17 -Wall -Wextra -Iinclude -c src/main.c -o main.o
gcc main.o prices.o stack.o -o menu
```

You need something that recompiles **only what changed** — and to know that, it has to understand which files depend on which. Because [[languages/04-c/03-headers-and-the-translation-unit|`#include` is textual]], changing one header can require recompiling fifty `.c` files, and nothing in the language records that.

That dependency problem is what build systems exist for.

## `make`
<!-- bite: e75c7196-549a-4d6a-b154-c4c0fff22355 -->

Make's model is small: **targets, prerequisites, and recipes.** If any prerequisite is newer than the target, run the recipe.

```make
menu: main.o prices.o stack.o
	$(CC) $^ -o $@

main.o: src/main.c include/menu/prices.h include/menu/stack.h
	$(CC) $(CFLAGS) -c src/main.c -o main.o
```

> **Recipes must be indented with a tab character, not spaces.** This is Make's most notorious wart and it produces `Makefile:2: *** missing separator.  Stop.` — reproduced on the recording machine with a space-indented recipe, exit $2$. The tab is not whitespace style; it is the syntax that says "this line is a command".

That four-line shape is a fragment of the model — the objects were built by the hand commands above. The real Makefile follows, pattern rule and all.

## `make`: the real Makefile
<!-- bite: a8c5a169-9b45-45a9-9731-1072173e087c -->

Save as `menu/Makefile`. Every recipe line begins with a real tab character; in print they are the indented lines under each rule.

```make
CC      := gcc
CFLAGS  := -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude
LDFLAGS :=
LDLIBS  := -lm

SRC_DIR := src
OBJ_DIR := build
TARGET  := menu

SRCS := $(wildcard $(SRC_DIR)/*.c)
OBJS := $(patsubst $(SRC_DIR)/%.c,$(OBJ_DIR)/%.o,$(SRCS))
DEPS := $(OBJS:.o=.d) $(OBJ_DIR)/test_stack.d

.PHONY: all clean test

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) $(LDFLAGS) $^ -o $@ $(LDLIBS)

$(OBJ_DIR)/%.o: $(SRC_DIR)/%.c | $(OBJ_DIR)
	$(CC) $(CFLAGS) -MMD -MP -c $< -o $@

$(OBJ_DIR)/test_stack.o: tests/test_stack.c | $(OBJ_DIR)
	$(CC) $(CFLAGS) -MMD -MP -c $< -o $@

$(OBJ_DIR)/test_stack: $(OBJ_DIR)/test_stack.o $(OBJ_DIR)/stack.o
	$(CC) $^ -o $@

$(OBJ_DIR):
	mkdir -p $@

test: $(OBJ_DIR)/test_stack
	./$(OBJ_DIR)/test_stack

clean:
	rm -rf $(OBJ_DIR) $(TARGET)

-include $(DEPS)
```

`menu/` needs no mathematics library, so `LDLIBS := -lm` is the variable shown with its customary value rather than a need: the point is that libraries belong at the end of the link line, in `LDLIBS`, after `$^`. An empty `LDLIBS` builds identically here.

## `make`: reading the variables
<!-- bite: 4cd0fa95-eb38-4e60-abe8-a2aebac7b41a -->

The unfamiliar parts of any Makefile are the variables and the automatic ones:

| | |
|---|---|
| `:=` vs `=` | `:=` expands once (use this); `=` re-expands on every use |
| `$@` | the target |
| `$<` | the first prerequisite |
| `$^` | all prerequisites |
| `%` | pattern rule wildcard |
| `\|` | *order-only* prerequisite — must exist, but its timestamp is ignored |
| `.PHONY` | this target isn't a file (or a file named `clean` would break it) |

`$(wildcard $(SRC_DIR)/*.c)` collects the three sources; `$(patsubst ...)` rewrites each into `build/%.o`. Add a fourth `.c` file to `src/` and the pattern rule, the object list, and the dependency files all follow with no further edits — that is the difference between a Makefile and the hand commands it replaces. The order-only `| $(OBJ_DIR)` guarantees the folder exists before any compile, while its creation timestamp, being order-only, triggers nothing.

## `make`: phony targets and the test rule
<!-- bite: c509c000-7cfb-461d-8f1f-fa2a564b33e4 -->

`.PHONY: all clean test` marks three names that are actions, not files. Without it, `make clean` with a stray file called `clean` in the folder would report it up to date and delete nothing. The test rule is [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s plain programme wired in: `build/test_stack.o` from `tests/test_stack.c`, linked against `build/stack.o` alone — the minimal objects its includes demand — and run as `./build/test_stack`. Its dependency file is in `DEPS` beside the three source dependencies, so a touched `stack.h` rebuilds the test object too, exactly as the worked example below shows for `main.o`.

## `-MMD -MP`: how Make learns headers
<!-- bite: 7604bba1-5e19-4f42-9fc0-73149524cb2a -->

This is how Make learns about headers. `-MMD` makes the compiler emit a `.d` file alongside each `.o`:

```make
build/main.o: src/main.c include/menu/prices.h include/menu/stack.h
include/menu/prices.h:
include/menu/stack.h:
```

That is the real `build/main.d` from the run below, quoted whole: the object depends on its source and both headers, and `-MP` adds the two bare header lines as dummy targets, so deleting a header later does not break the build with "no rule to make target". `-include $(DEPS)` pulls those files in, so Make now knows `main.o` depends on those headers and rebuilds it when they change.

## `-MMD -MP`: without them
<!-- bite: 6bd08daf-0ee3-4319-8c45-9e4cdde8470f -->

**Without this, editing a header doesn't trigger a rebuild**, and you get baffling behaviour where your change appears to do nothing. Hand-maintained header dependencies are the classic Makefile bug — this pair of flags fixes it permanently. ## `make`: the day-to-day commands
<!-- bite: 50004dcc-77c4-4741-a4fb-6438bbfa8914 -->

The commands worth knowing, all run in the worked examples:

```bash
make -j4                 # parallel build — the easiest speedup available
make -n                  # dry run: print commands without running them
make -B                  # force rebuild everything
make --debug=b           # why did it decide to rebuild that?
```

(`-j4` here stands for `-j$(nproc)`-style parallelism; the recorded run used `-j4`.)

## Seeing the build graph
<!-- bite: 315e7f9a-4996-4cd4-8da5-dae06279bed6 -->

The graph the Makefile encodes, with the header reach that `-MMD` teaches it — prices header to `main.o` and `prices.o`, stack header to `main.o`, `stack.o` and the test object:

![The menu build graph from the actual make run: three parallel compiles with the dependency flags produce main prices and stack objects, the link joins them into menu, a header change rebuilds only its dependents such as prices h rebuilding main and prices objects while stack object stays, and the cmake targets prices stack menu and test stack rebuild the same sets out of source](images/c-build-graph.svg)

## Worked example 1: parallel build, then no work
<!-- bite: a0b6f636-6a86-4bda-a6e9-4e10ada96a73 -->

In `menu/`, from a clean slate:

```bash
make clean
make -j4
./menu
make -j4
```

```text
rm -rf build menu
mkdir -p build
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/main.c -o build/main.o
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/prices.c -o build/prices.o
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/stack.c -o build/stack.o
gcc  build/main.o build/prices.o build/stack.o -o menu -lm
pushed 3 bills, len=3
popped 1800
popped 2500
popped 3000
stack total 7300 cents
library total 7300 cents
make: Nothing to be done for 'all'.
```

## Worked example 1: the trace
<!-- bite: 33dc5590-a9a2-44bf-992b-6f89f1dfd8ab -->

Four commands the first time: the folder is created by an order-only prerequisite, the three compiles run in parallel with no ordering among them, and the link waits for all three objects. The doubled space in `gcc  build/...` is the empty `LDFLAGS` expanding to nothing, kept here as recorded. The second `make -j4` prints `Nothing to be done`: every target is newer than every prerequisite, so the recipe set is empty. That single line is the build system's whole promise kept.

**Done when** your first build shows the same four commands and your second shows the nothing-to-do line.

## Worked example 2: touching a header rebuilds only its dependents
<!-- bite: d534111d-2411-4a46-bafd-1eedf48a7ff4 -->

Predict first, then touch. `prices.h` is included by `main.c` and `prices.c` only, so `stack.o` must not rebuild:

```bash
sleep 1
touch include/menu/prices.h
make -n
```

```text
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/main.c -o build/main.o
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/prices.c -o build/prices.o
gcc  build/main.o build/prices.o build/stack.o -o menu -lm
```

Run that rebuild for real (`make`) before the next touch, so each touch is measured from an up-to-date tree; a dry run leaves the header newer than the objects and the next touch would rebuild for both reasons at once.

## Worked example 2: the other header, and why make decided
<!-- bite: 5beae5d5-995e-4014-88d2-6b0d5d69ae68 -->

Now the stack header, whose dependents are `main.o` and `stack.o` — and the debug flag that explains a decision instead of just printing commands (trimmed):

```bash
make
sleep 1
touch include/menu/stack.h
make -n
make --debug=b -n
```

```text
gcc … -c src/main.c -o build/main.o
gcc … -c src/stack.c -o build/stack.o
gcc  build/main.o build/prices.o build/stack.o -o menu -lm

Prerequisite 'include/menu/stack.h' is newer than target 'build/main.o'.
Must remake target 'build/main.o'.
```

Touching `prices.h` rebuilt `main.o` and `prices.o` and relinked `menu`, leaving `stack.o` untouched; touching `stack.h` rebuilt `main.o` and `stack.o`, leaving `prices.o` untouched. Note the relink happens either way — `menu` depends on all three objects, and a rebuilt object is newer than the binary. `make -B` forces every recipe regardless of timestamps; it was run on this project and recompiled all three objects before relinking.

**Done when** you predicted both rebuild sets before touching anything, and `--debug=b` named the exact prerequisite-newer reason for one of them.

## Worked example 3: clean rebuild and the test target
<!-- bite: 9a2b4d7b-0bdd-48f2-95bc-c5e241e361f0 -->

```bash
make clean
make -j4
make test
```

```text
rm -rf build menu
mkdir -p build
gcc … -c src/main.c -o build/main.o
gcc … -c src/prices.c -o build/prices.o
gcc … -c src/stack.c -o build/stack.o
gcc  build/main.o build/prices.o build/stack.o -o menu -lm
gcc … -c tests/test_stack.c -o build/test_stack.o
gcc build/test_stack.o build/stack.o -o build/test_stack
./build/test_stack
ok
```

`clean` removes exactly what the build made — `build/` and the `menu` binary — and nothing else; the sources and the hand-written build descriptions survive, which is what makes the rebuild a fair test. **Done when** `make test` prints `ok` from a `test_stack` binary compiled by the Makefile, not by hand.

## CMake
<!-- bite: 0488d1b5-1833-4bb5-a0a5-07498152c52a -->

Make is a build *executor*. CMake is a build *generator* — it produces Makefiles, Ninja files, Visual Studio projects, or Xcode projects from one description. That cross-platform generation is why it won. Save the description as `menu/CMakeLists.txt` — the same four translation units, described as targets instead of files:

```cmake
cmake_minimum_required(VERSION 3.16)
project(menu VERSION 1.0 LANGUAGES C)

set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

add_library(prices src/prices.c)
target_include_directories(prices PUBLIC include)
target_compile_options(prices PRIVATE -Wall -Wextra -Wpedantic)

add_library(stack src/stack.c)
target_include_directories(stack PUBLIC include)
target_compile_options(stack PRIVATE -Wall -Wextra -Wpedantic)

add_executable(menu src/main.c)
target_link_libraries(menu PRIVATE prices stack)

enable_testing()
add_executable(test_stack tests/test_stack.c)
target_link_libraries(test_stack PRIVATE stack)
add_test(NAME stack COMMAND test_stack)
```

Two settings beyond the usual snippet, both learned from the recording machine: `CMAKE_C_EXTENSIONS OFF`, without which the recorded compile line read `-std=gnu17` — the GNU dialect, not the C17 this subject compiles with everywhere else; with it, the line reads `-std=c17`. And the description splits one generic library into `prices` and `stack`, matching the two modules [[languages/04-c/12-modular-c-and-project-structure|lesson 12]] built.

## CMake: configure, build, test — run
<!-- bite: ce6429a0-246c-471d-b44f-ae9fc8b1e987 -->

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build -j
./build/menu
ctest --test-dir build --output-on-failure
```

```text
-- The C compiler identification is GNU 16.2.1
-- Configuring done
-- Generating done
-- Build files have been written to: <menu>/build
[ 12%] Building C object CMakeFiles/prices.dir/src/prices.c.o
[ 25%] Building C object CMakeFiles/stack.dir/src/stack.c.o
[ 37%] Linking C static library libprices.a
[ 50%] Linking C static library libstack.a
[ 75%] Building C object CMakeFiles/test_stack.dir/tests/test_stack.c.o
[ 75%] Building C object CMakeFiles/menu.dir/src/main.c.o
[100%] Linking C executable test_stack
[100%] Linking C executable menu
pushed 3 bills, len=3
popped 1800
popped 2500
popped 3000
stack total 7300 cents
library total 7300 cents
1/1 Test #1: stack ............................   Passed    0.00 sec

100% tests passed, 0 tests failed out of 1
```

`-S .` names the source tree, `-B build` the out-of-source build tree: no generated file lands beside the sources, and the same sources configured into a second folder would not interfere with the first. The build makes two static libraries from the two modules and links each executable against what it needs — the link lines CMake generated carry the libraries after the objects, as link order demands.

## CMake: targets, visibility, and the incremental proof
<!-- bite: c7e0bcff-d94b-46d9-a719-550c6c365246 -->

**"Modern CMake" means target-based.** Use `target_*` commands, never the old global `include_directories()` / `add_definitions()`. The visibility keywords are the point:

- **`PRIVATE`** — needed to build this target only
- **`PUBLIC`** — needed to build this target *and* anything linking it
- **`INTERFACE`** — needed only by consumers

Getting these right means dependencies propagate automatically and consumers don't have to know your include paths. `menu` here includes no path of its own: the `PUBLIC include` on both libraries is what puts `-Iinclude` on its compile line. The warning flags are `PRIVATE` because they discipline this target's own compilation, not its consumers'.

The incremental proof matches Make's, with target names: touching `prices.h` rebuilt `prices.c.o` and `main.c.o` and relinked `menu`, while `stack` reported `Built target stack` untouched; touching `stack.h` rebuilt `stack.c.o`, `main.c.o` and `test_stack.c.o`. CMake learned those header dependencies itself — no `-MMD` flag appears anywhere in the description.

## CMake: compile commands and generators
<!-- bite: d3545b9d-ef72-47bc-99f7-b578eca7de3c -->

`CMAKE_EXPORT_COMPILE_COMMANDS` produces `compile_commands.json`, which is what `clangd` (and therefore your editor's autocomplete, go-to-definition and diagnostics) reads. **Turn it on.** For Make, `bear -- make` generates the same file. Both tools are absent on the recording machine (`bear` and `clangd` not found), so that sentence is a labelled fragment — but the file itself is real here: the recorded build wrote `build/compile_commands.json` with `-std=c17` compile lines for all four translation units. The cross-platform generator paths — a Visual Studio or Xcode project generated on Windows or macOS — are likewise labelled fragments: only the Unix Makefiles generator was run here.

## The alternatives
<!-- bite: 8c432326-c306-45f2-b10b-d13848d2a7f5 -->

| Tool | Character |
|---|---|
| **Ninja** | very fast executor; you generate it from CMake or Meson, not by hand |
| **Meson** | cleaner syntax than CMake, generates Ninja. Genuinely nicer; smaller ecosystem |
| **Autotools** | `./configure && make && make install`. Ancient, arcane, still everywhere in GNU projects |
| **Bazel** | hermetic and reproducible; heavy, aimed at monorepos |
| **`zig cc`** | Zig's compiler as a drop-in C cross-compiler — genuinely useful for cross builds |

If you're starting fresh: **Make for something small, CMake for anything with dependencies or that others will build.** On the recording machine none of the five was run — `which ninja` finds nothing there — so this table is reference material, not a measured comparison. The two tools above are the measured ones.

## Dependencies — the honest state
<!-- bite: e257d73a-6622-4246-be13-3983551ce996 -->

C has **no standard package manager.** This is its biggest practical weakness compared to [[languages/02-go/12-modules-and-project-layout|Go modules]] or [[languages/03-rust/16-modules-cargo-and-testing|Cargo]].

What people actually do:

**1. System packages** — `apt install libcurl4-openssl-dev`, then `pkg-config`:

```make
CFLAGS  += $(shell pkg-config --cflags libcurl)
LDLIBS  += $(shell pkg-config --libs libcurl)
```

Easy, and it makes your build depend on the distro. Version pinning is whatever the distro shipped. On the recording machine `pkg-config` exists and `zlib` resolves — `pkg-config --cflags --libs zlib` printed `-DWITH_GZFILEOP -lz` — while `libcurl` does not resolve (`pkg-config --exists libcurl` fails), so the libcurl lines above are a labelled fragment and the zlib line is the run that proves the mechanism.

**2. Vendoring** — copy the source into `third_party/` and build it yourself. Ugly, and completely reproducible. Very common in serious C projects for exactly that reason. `menu/third_party/` is empty today; an empty folder is the placeholder, not a dependency.

## Dependencies — the honest state: continued
<!-- bite: f263c0e2-3ec1-4e46-a4ee-4f35007299ee -->

**3. Header-only libraries** — drop in one `.h`. The [stb](https://github.com/nothings/stb) libraries popularised this and it's genuinely pleasant:

```c
#define STB_IMAGE_IMPLEMENTATION      /* exactly ONE .c file does this */
#include "stb_image.h"
```

That pair is a fragment: nothing was downloaded or compiled under it here. The rule it teaches — one translation unit defines the implementation, every other just includes the declarations — is the same exactly-once discipline [[languages/04-c/03-headers-and-the-translation-unit|lesson 03]] built for ordinary functions.

**4. Git submodules** — `git submodule add`, then `add_subdirectory()`. Works; submodules are their own source of friction. → [[languages/03-rust/index|`git/18-power-tools`]] covers submodules. Labelled fragment here: no submodule was added or built in `menu/`.

## Dependencies — the honest state: continued, continued
<!-- bite: bd6bd760-5d59-4fc5-959a-2dda434cf3af -->

**5. CMake FetchContent** — the closest thing to a package manager built in:

```cmake
include(FetchContent)
FetchContent_Declare(cjson
    GIT_REPOSITORY https://github.com/DaveGamble/cJSON.git
    GIT_TAG v1.7.18)
FetchContent_MakeAvailable(cjson)
target_link_libraries(app PRIVATE cjson)
```

Labelled fragment: FetchContent clones at configure time, which needs network access, so it was not run against `menu/`. The shape is the honest part — declare, make available, link a target — and the failure mode is the network.

**6. Conan / vcpkg** — real package managers, if the team adopts one. Named only; neither was run.

The consequence of all this: **C projects minimise dependencies.** Where a Node project has 400 and a Rust project 50, a serious C project has five, and often writes its own hash table rather than take a sixth. That's partly discipline and partly the packaging story being bad enough to make dependencies genuinely expensive.

## Libraries
<!-- bite: f4e2d783-8d8a-488b-b9f8-1966d5bf3ae1 -->

```bash
# Static — .a, an archive of .o files, copied into the binary
gcc -c src/stack.c -o stack.o
ar rcs libstack.a stack.o
gcc src/main.c -L. -lstack -o app        # -lstack finds libstack.a or libstack.so

# Shared — .so, loaded at run time
gcc -fPIC -c src/stack.c -o stack.o      # -fPIC: position-independent code, REQUIRED
gcc -shared stack.o -o libstack.so
gcc src/main.c -L. -lstack -o app
LD_LIBRARY_PATH=. ./app              # the loader must find it at RUN time
```

Adapted here to the `menu/` paths and `-Iinclude`. One correction from running it, below: when both forms sit in the folder, `-lstack` picked the shared library, not the archive.

```bash
ldd app          # what shared libs does this need?
nm -D libstack.so   # what symbols does it export?
```

## Libraries: static, shared, and which one -lstack picked
<!-- bite: e136d3e9-f438-48ca-868f-ce7bc46d36d1 -->

Run on a scratch copy of the stack module with a three-line consumer (`rc=0 v=42` in every success below). With only `libstack.a` present, the correct order links and runs; with only the `-shared` form, the binary builds but will not start until the loader can find the library:

```text
gcc usestack.c -L. -lstack -o app_static && ./app_static        -> rc=0 v=42
gcc usestack.c -L. -lstack -o app_shared && ./app_shared         -> error while loading shared libraries: libstack.so (exit 127)
LD_LIBRARY_PATH=. ./app_shared                                   -> rc=0 v=42
```

## Libraries: what ldd and nm showed
<!-- bite: cca8968f-e921-4925-a49c-47e24b5f2b2c -->

`ldd ./app_shared` named `libstack.so` among its needs, and `nm -D libstack.so` listed the five stack symbols as `T` — the dynamic export table doing at run time what the static archive does at link time. ## Libraries: which form -lstack picked
<!-- bite: 905c40e3-92c9-42f3-a08b-7b58260fc664 -->

Then the surprise the snippet above hides: with **both** `libstack.a` and `libstack.so` in the folder, `-lstack` linked the shared library. `ldd` on that binary reported `libstack.so => not found` and the run failed with the loader error, exit $127$, even though a perfectly good archive sat beside it. Linkers prefer the shared form. To force the archive by exact name:

```bash
gcc usestack.c -L. -l:libstack.a -o app_exactstatic && ./app_exactstatic
```

```text
rc=0 v=42
```

and `ldd` on that binary lists no `libstack` at all — the archive's code is inside it. **Done when** you can say which form `-lstack` picked in a folder holding both, and name the flag that forces the other.

## Libraries: link order, recorded
<!-- bite: 3cd8c99c-299c-4414-97a2-026393549a58 -->

**Link order matters** with static libraries: `-l` flags must come *after* the objects that need them. The classic telling — `gcc -lm main.c` fails where `gcc main.c -lm` works, because the linker processes left to right and discards a library whose symbols nothing has requested yet — **failed on the recording machine**: with a `sqrt` consumer, `gcc -lm needsqrt.c` linked and printed $7$, and so did the same command with no `-lm` at all, because on this glibc the math entry points resolve without the separate library. The rule is real; that example of it is not, here. The recorded failure uses the static archive, which still discards unrequested members:

```text
gcc -L. -lstack usestack.c -o app_wrong
/usr/bin/ld.bfd: usestack.c:(.text+0xe): undefined reference to `stack_create'
/usr/bin/ld.bfd: usestack.c:(.text+0x31): undefined reference to `stack_push'
collect2: error: ld returned 1 exit status
```

Exit $1$, four undefined references trimmed to two. `-lstack` before the object that needs it: the linker scans the archive, finds no pending undefined symbol it can satisfy, discards it, and the references arrive afterwards to an empty table. This trips up everyone once — now it has tripped the lesson first, on purpose.

## A CI target worth having
<!-- bite: 28c7482d-c49e-44d3-9814-f6750c1e809e -->

```make
.PHONY: check
check: CFLAGS += -fsanitize=address,undefined -fno-omit-frame-pointer -g -O1
check: clean all
	./run_tests
```

Build and test under sanitizers as a separate target, since they're too slow for normal development but are where the real bugs surface. → [[devops/05-ci-cd/08-ci-pipelines|CI Pipelines]]

That target is a **labelled fragment** on the recording machine: sanitizer builds fail to link there (missing runtime libraries), so `make check` as written cannot run here. It stays in the lesson because the target is right — it is the machine that cannot honour it yet, and the debugging lesson next quotes that linker failure verbatim.

## Step 1: write the Makefile and build in parallel
<!-- bite: 0cd75072-56d1-48e0-8551-6c22dbfbb6a1 -->

Write `menu/Makefile` exactly as printed, tabs and all. Run `make clean`, then `make -j4`, then `./menu`, then `make -j4` again.

**Done when** the first build shows the folder creation, three parallel compiles and the link; the second shows `Nothing to be done for 'all'.`

## Step 2: touch a header and predict the rebuild
<!-- bite: e16d7b7b-b475-4625-9550-7ff5d6988958 -->

Before touching anything, write down which objects rebuild for `prices.h` and for `stack.h`. Then `touch` each in turn and read `make -n`, finishing with `make --debug=b -n` on one of them.

**Done when** both predictions match the dry runs, and you can quote the "newer than target" line that explains one rebuild.

## Step 3: configure CMake out of source and test
<!-- bite: 0421c629-5a8a-4d5c-94be-a666842c6800 -->

Write `menu/CMakeLists.txt` exactly as printed. Configure into `build/`, build in parallel, run `./build/menu`, then `ctest --test-dir build`. Confirm `build/compile_commands.json` exists and its first compile line carries `-std=c17`.

**Done when** `ctest` passes $1$ of $1$, the menu output matches the Make build's six lines, and the source folder gained no generated files outside `build/`.

## The C in this lesson
<!-- bite: 23f5fc9e-04aa-484a-8fd7-788201544cca -->

1. **Make**: targets wait on prerequisites and rebuild when one is newer; variables collect the sources, one pattern rule compiles them all, `-MMD -MP` dependency files teach the header graph, and the recorded touch experiments rebuilt exactly `main.o`+`prices.o` for `prices.h` and `main.o`+`stack.o` for `stack.h`.
2. **CMake**: targets with visibility replace file lists; `PUBLIC include` is what gave `menu` its include path; the same header touches rebuilt the same object sets out of source, and `compile_commands.json` was generated with `-std=c17` (extensions off — the first run without that line read `-std=gnu17`).
## The C in this lesson: continued
<!-- bite: 8a9630f1-c2bb-471a-a5d0-c8305866fcc2 -->

3. **Dependencies**: no standard manager — system `pkg-config` (zlib run, libcurl absent), vendoring into `third_party/`, header-only, submodules, FetchContent, Conan/vcpkg — the last four labelled fragments, and the consequence is projects that count dependencies on one hand.
4. **Libraries**: static archives link in after their objects or are discarded (recorded undefined references); shared libraries load at run time (`LD_LIBRARY_PATH` run, exit $127$ without it); and with both forms present `-lstack` picked `.so`, so `-l:libstack.a` names the archive exactly.
5. **Link order's classic `-lm` example failed here** — `sqrt` linked with `-lm` first and with no `-lm` — and the lesson now demonstrates the rule with the archive that actually fails.

## Common pitfalls and traps
<!-- bite: 86736bfb-f972-4562-899d-64a1cb0be795 -->

1. **Spaces instead of a tab.** Reproduced: `Makefile:2: *** missing separator.  Stop.` The error names the line; the fix is one tab character in the recipe.
2. **Hand-maintained header lists.** They rot silently: the first unlisted header change produces a binary built from stale objects, indistinguishable from success. `-MMD` dependency files cannot rot that way.
3. **A missing `.PHONY`.** A file named `clean` or `test` in the folder disables the rule of the same name, and `make clean` reports success while deleting nothing.
4. **Order-only confusion.** Listing `$(OBJ_DIR)` as a normal prerequisite rebuilds everything whenever the folder's timestamp moves; it belongs after `|`, where it must exist but never triggers.
## Common pitfalls and traps: continued
<!-- bite: dbd72eac-a921-4aa4-9d9d-37222b44f513 -->

5. **Global CMake commands.** `include_directories()` and `add_definitions()` spray flags at every target in the folder; `target_*` with visibility confines each setting to the target that owns it.
6. **In-source CMake builds.** Configuring in the source tree litters generated files beside `CMakeLists.txt`; `-B build` keeps the tree clean and lets two builds coexist.
7. **Assuming `-lstack` means the archive.** Recorded the other way: with both forms present the linker took `.so`. Name `-l:libstack.a` when the archive is the point.
8. **Quoting the sanitizer CI target as run.** It is the right target on the wrong machine — here it is a labelled fragment, and `make check` fails at the link.

## Check your understanding
<!-- bite: 429ba7d3-e541-40c1-9ff9-60d8f4ff7659 -->

Try each one before you open the answer.

1. <!-- q: mcq id="38f8a5ec" -->
   `touch include/menu/prices.h` then `make -n` on the recorded Makefile prints compiles for which objects?

   - [ ] All three objects and nothing else
   - [x] `main.o` and `prices.o`, then the relink — `stack.o` untouched
   - [ ] Only `prices.o`, with no relink

   <details><summary>Answer</summary>

   `main.c` and `prices.c` include `prices.h`; `stack.c` does not, and the `-MMD` dependency files say so. The relink still runs because `menu` depends on all three objects and a rebuilt one is newer than the binary. Touched the other way, `stack.h` rebuilt `main.o` and `stack.o`.

   </details>

2. <!-- q: exact id="39e36ecb" answer="2" -->
   A Makefile recipe is indented with spaces instead of a tab. `make` exits $2$ naming the line. Type the line number the recorded error named.

   <details><summary>Answer</summary>

   $2$: the recorded error read `Makefile:2: *** missing separator.  Stop.` — line $2$ held the space-indented recipe. The fix is a tab at the start of that line.

   </details>

3. <!-- q: gap id="3f9209e7" answers="order-only" -->
   In `$(OBJ_DIR)/%.o: $(SRC_DIR)/%.c | $(OBJ_DIR)`, the `| $(OBJ_DIR)` part is an ___ prerequisite: the folder must exist, but its timestamp never rebuilds anything.

   <details><summary>Answer</summary>

   Order-only. As a normal prerequisite the build folder's creation time would sit newer than the objects and force rebuilds forever.

   </details>

4. <!-- q: open id="4175e3d3" -->
   `target_include_directories(prices PUBLIC include)` — why `PUBLIC` and not `PRIVATE`, when `menu` (the consumer) never writes an include path?

   <details><summary>Answer</summary>

   Model answer: `PUBLIC` propagates. `prices` needs `include` to build itself, and anything linking `prices` — `menu` — inherits the include path on its own compile line. With `PRIVATE`, `menu` would have to repeat `target_include_directories(menu PRIVATE include)` and know `prices`' layout; with `INTERFACE` only consumers would get it and `prices.c` itself would fail. The flags that discipline only `prices`' own compilation, by contrast, correctly stay `PRIVATE`.

   </details>

5. <!-- q: mcq id="a9162e17" -->
   The folder holds both `libstack.a` and `libstack.so`. `gcc usestack.c -L. -lstack -o app` on the recording machine linked which form?

   - [ ] The static archive, always
   - [x] The shared library — `ldd` reported `libstack.so => not found` until the loader path was set
   - [ ] Neither; the link fails with an ambiguity error

   <details><summary>Answer</summary>

   The shared form. The linker prefers `.so` when both are present, so the binary needed `LD_LIBRARY_PATH=.` to start. `-l:libstack.a` is the exact-name form that forces the archive, and its `ldd` lists no `libstack` at all.

   </details>

6. <!-- q: exact id="843307c3" answer="127" -->
   The shared-linked binary runs with no loader path set and fails to start: `error while loading shared libraries: libstack.so`. Type the exit code the shell reported.

   <details><summary>Answer</summary>

   $127$: the loader refuses before `main` runs. With `LD_LIBRARY_PATH=.` the same binary printed `rc=0 v=42` and exited $0$ — the library was found at run time, which is the shared form's whole contract.

   </details>

## Check your understanding: worked problems
<!-- bite: af315de9-fecb-4017-ae31-0fbaf039cc87 -->

1. <!-- q: exact id="62656afc" answer="1" -->
   After a full build, `make -j4` runs again with nothing touched. Type the count of compile commands in its output.

   <details><summary>Answer</summary>

   $0$ compiles: the output was the single line `make: Nothing to be done for 'all'.` Every target is newer than every prerequisite, so no recipe fires.

   </details>

2. <!-- q: gap id="5e0605af" answers="stack.o" -->
   Touching `include/menu/stack.h` rebuilt `main.o` and ___, then relinked `menu`; `prices.o` was left untouched because `prices.c` never includes that header.

   <details><summary>Answer</summary>

   `stack.o`. The recorded dry run showed the `main.c` and `stack.c` compiles only — the dependency files, not enthusiasm, decide the set.

   </details>

3. <!-- q: exact id="28c7482d" answer="3" -->
   `build/main.d` lists the object depending on `src/main.c`, `include/menu/prices.h` and `include/menu/stack.h`. Type how many prerequisites that line names.

   <details><summary>Answer</summary>

   $3$: the source plus the two headers — the exact set a touched-header rebuild is computed from, one dependency file per object.

   </details>

4. <!-- q: open id="433fe0b0" -->
   A teammate proposes replacing `menu/`'s empty `third_party/` plan with a FetchContent clone of a JSON library at configure time. Give the honest trade in two sentences, citing this lesson's run status.

   <details><summary>Answer</summary>

   Model answer: FetchContent (`FetchContent_Declare` then `MakeAvailable`, then link the target) is the closest built-in to a package manager and versions the dependency in the build description — but it clones over the network at configure time, so on the recording machine it is a labelled fragment, never run against `menu/`. Vendoring the same source into `third_party/` trades that configure-time network for a visible, reproducible copy the project controls; system packages trade it for whatever the distro shipped.

   </details>

## Practice — independent task
<!-- bite: 3d9e63b6-20df-49d8-a7a3-d9cd162a072f -->

In your own copy of `menu/`:

1. Add a fourth source file of your own under `src/` (a module of your choosing, with its header under `include/menu/`) and confirm the Makefile builds it with no edit beyond the file appearing.
2. Predict, then touch, each header in turn; record both rebuild sets and one `--debug=b` reason line.
3. Configure a second CMake build folder (`build2/`) beside `build/` from the same sources and build both; then delete one folder and rebuild the other.
4. Link the stack consumer shared and static by exact name (`-l:libstack.a`), and record `ldd` for each.

**Done when** the new module builds under both systems, both header-touch sets matched your predictions, the two CMake folders never interfered, and the two `ldd` outputs differ exactly by the `libstack.so` line.

## Your project so far
<!-- bite: 44600b0c-380e-4de7-9196-2a29aac3b3ac -->

```text
menu/
├── CMakeLists.txt          ← lesson 13: prices and stack libraries, menu and test_stack executables, extensions off
├── Makefile                ← lesson 13: pattern rule, -MMD -MP deps, phony all/clean/test
├── include/
│   └── menu/
│       ├── prices.h          ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
│       └── stack.h           ← lesson 12: opaque Stack with the five stack functions
├── src/
│   ├── main.c                ← lesson 12: bills pushed, popped 1800 2500 3000, both totals 7300
│   ├── prices.c              ← lesson 05: definitions at exact widths; static helper total_of in int64_t
│   └── stack.c               ← lesson 12: struct Stack defined here only; static grow doubles from 8
├── tests/
│   └── test_stack.c          ← lesson 12: plain main, assert-driven, prints ok
└── third_party/              ← empty: vendored code lands here when a build needs it
```

`build/` directories from either system are generated artefacts of the runs, not kept source, and `make clean` or deleting the folder removes them whole. The scratch library experiments (`libstack.a`, `libstack.so`, the consumer programmes) live outside the kept tree.

## Tradeoffs, limits and extensions
<!-- bite: 35c728a3-3b66-4bf9-a761-0f50edc762cf -->

Make decides by timestamps — cheap, portable, and blind to content, clock skew, and same-tick edits; the `-MMD` files it trusts are only as fresh as the last compile. CMake buys cross-platform generation (other generators and operating systems are labelled fragments here: only Unix Makefiles on this Linux machine was run) at the price of a larger description language and generated files to keep out of source control. The dependency story is the honest limit: six strategies, two of them (`pkg-config` with zlib, and empty vendoring) touched by a real run, the rest labelled fragments, and no standard manager to end the argument. The sanitizer `check` target is right and unrunnable here, so CI-grade sanitizer testing waits for a machine whose libraries link. Concurrency, signals, embedded cross-builds (`zig cc` included) and newer language revisions remain named gaps; a cross-compiler row in a table is not a cross-build that ran.

## Before moving on
<!-- bite: e6136a31-8801-410b-8fde-5ba39aa7139b -->

`menu/` builds two ways now — a hand-written Makefile that learned its headers, and a CMake description that generates the same builds out of source — and both rebuild exactly what a touched header owns. A build that reliable deserves to be broken on purpose next: four distinct failures, each met with the tool built for it.

**Next:** [[languages/04-c/14-debugging-and-tooling|14 — Debugging and Tooling]]. Compiler warnings, `gdb` batch sessions on a deliberate segfault, `printf` tracing, and an honest map of which tools run on this machine.

## Related
<!-- bite: a9de3ae5-8a76-48d3-8a1c-2cdb01a95f9e -->

- [[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]] — the dependency problem `-MMD` solves
- [[languages/04-c/12-modular-c-and-project-structure|Modular C]] — the layout being built
- [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]] — the sanitizer flags
- [[languages/03-rust/16-modules-cargo-and-testing|Rust: Cargo]] — what a solved dependency story looks like
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 7912654e-4188-4f33-ab1a-8ff47af85822 -->

- **Run-verified:** GNU Make 4.4.1 and CMake 4.3.0 on the recording machine, `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, `-std=c17 -Wall -Wextra` discipline. Make: parallel build (the four recorded commands), no-op rebuild (`Nothing to be done for 'all'.`), `make -n` after touching `prices.h` (only `main.o`+`prices.o`) and after touching `stack.h` (only `main.o`+`stack.o`), `--debug=b` reason lines trimmed, `make -B` full rebuild, `make clean` + rebuild + `make test` (`ok`). CMake: out-of-source configure, parallel build, menu output identical, `ctest` $1$ of $1$ passed, both header-touch incremental sets matched Make's, `compile_commands.json` generated. Libraries: static-only correct order ran (`rc=0 v=42`), wrong order failed with the quoted undefined references trimmed, shared-only needed `LD_LIBRARY_PATH=.` (exit $127$ without), both-present picked `.so` (`ldd` recorded), `-l:libstack.a` forced the archive. `pkg-config` ran for `zlib` (printed `-DWITH_GZFILEOP -lz`); `libcurl` does not resolve here. The space-indented Makefile error was reproduced (`missing separator`, exit $2$).
- **Corrections to the source material, verified by running it:** the source's claim that `gcc -lm main.c` fails where `gcc main.c -lm` works did **not** reproduce — a `sqrt` consumer linked with `-lm` first and with no `-lm` at all on this glibc — so link order is now demonstrated with the static archive, which does discard unrequested members. The source's `-lstack` comment ("finds libstack.a or libstack.so") hid the recorded preference for `.so` when both exist; that is now stated with its `ldd` evidence. `CMAKE_C_EXTENSIONS OFF` was added after the first recorded compile line read `-std=gnu17`; with it, the generated `compile_commands.json` reads `-std=c17`. The sanitizer `check` target, FetchContent, submodules, `bear`, Ninja/Meson/Bazel/`zig cc`, and the non-Unix CMake generators are labelled fragments — absent or network-bound here, not run.
- **Level:** Intermediate. **Covers:** `make` from first principles, then CMake, then the honest state of C dependency management.
