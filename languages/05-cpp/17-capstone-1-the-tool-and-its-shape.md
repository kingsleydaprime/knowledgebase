---
id: ac8e0476-a3c4-48e6-ba0a-e0dd4ce4ab4b
---

---
---

# Capstone 1: The Tool and Its Shape

**Stocktake reads a stock log of day, item and count lines into records the rest of the programme can count, look up and fit.**

## Before you start
<!-- bite: 149f5729-3ea6-4f8c-953e-561628c6c7cf -->

You need the CMake skeleton from [[languages/05-cpp/16-build-tooling-and-ecosystem|lesson 16]] — library target, app target, test target, `add_test` — and streams, exceptions and `std::vector` from [[languages/05-cpp/12-exceptions-and-error-handling|lessons 12]] and [[languages/05-cpp/10-the-stl-containers|10]]. This capstone starts a fresh folder, `stocktake/`, with the same layout.

After this lesson you will be able to:

1. Lay out a library-plus-app-plus-tests CMake project from a clean directory.
2. Parse `day item count` lines into a `Sale` record vector, with line-numbered errors.
3. Say what the parser guarantees and what it deliberately does not check.

Every program below was compiled and run with `g++` 16.2.1 and CMake 4.3.0 while this lesson was written. The fixture has $12$ lines; every count in later lessons comes from it.

## What the tool and its shape are
<!-- bite: 251a5a84-444c-497d-bc8a-8507fd8cc62d -->

A stockroom ledger arrives as text: one sale per line, the day, what was sold, how many. The tool's first job is to turn that text into records other code can trust — then counting, looking up and fitting become library calls instead of text wrangling. Shape first, arithmetic second: this lesson builds the shape and the parser.

## Think of it like this
<!-- bite: d8be34e7-81ea-48ca-8f68-7f7a458965d4 -->

Think of a stockroom clerk copying the day's ledger into a neat stock book: one ruled line per sale, columns for day, item and count. Copying is dull and error-prone by hand; the clerk who finds an illegible line writes "line 7 doesn't read" in the margin instead of guessing. That is the parser's job here, including the margin note.

**Where the analogy stops working.** A clerk can ask what a smudged day means. The parser can only refuse: a line it cannot read becomes an exception naming the line, and the programme stops rather than guessing a number into the stock book. Guessing is how stock counts drift.

## Where we stopped
<!-- bite: f92d5495-a87d-43c8-b85e-405fc19976c2 -->

[[languages/05-cpp/16-build-tooling-and-ecosystem|Lesson 16]] built `proj/`: a `core` library with one greeting function, an `app`, and one assert test — configured, built and passing from a clean directory. This capstone replaces the greeting with the real library, in a new folder `stocktake/` with the same layout. The greeting project's only job was to prove the skeleton; this one fills it.

## Terms used in this lesson
<!-- bite: a2dbecf9-8cf0-4a08-b785-586b0a20bb68 -->

1. **Fixture**: A small fixed input made for teaching, here `stock.log` with $12$ lines whose every total is known in advance.
2. **Record**: One parsed sale — a `Sale` struct with `day`, `item` and `count`, the ledger line as a value.
3. **Parser**: The function turning lines into records, refusing (by throwing) any line it cannot read whole.
4. **Library target**: The `core` CMake target holding the reusable logic, linked by both the app and the tests.
5. **Stream extraction**: `fields >> s.day >> s.item >> s.count` — reading typed values out of text, failing cleanly when the shape is wrong.

## Step 1: the layout and the build description
<!-- bite: 13bfeb2f-521f-4eee-b51b-7fbc410fd2f5 -->

The project, in full:

```text
stocktake/
├── CMakeLists.txt
├── stock.log
├── include/stock.hpp
├── src/stock.cpp
├── src/main.cpp
└── tests/test_stock.cpp
```

`CMakeLists.txt` is lesson 16's skeleton renamed (`project(stocktake ...)`), with `src/stock.cpp` in the library and `tests/test_stock.cpp` registered the same way. Nothing about the build changes between lessons — that is the point of having one.

## Step 2: the header is the contract
<!-- bite: 66bf7e77-c6aa-46a8-a9c7-b72d68b3c453 -->

```cpp
#pragma once
#include <istream>
#include <map>
#include <string>
#include <utility>
#include <vector>

struct Sale {
    int day;
    std::string item;
    int count;
};

struct Fit {
    double intercept;
    double slope;
};

// Parse "day item count" lines. Throws std::runtime_error naming the
// line number on any malformed line.
std::vector<Sale> parse_sales(std::istream &in);

std::map<std::string, int> totals_per_item(const std::vector<Sale> &sales);

// (day, total count that day), in increasing day order.
std::vector<std::pair<int, int>> daily_totals(const std::vector<Sale> &sales);

// Least-squares line y = intercept + slope * x over the points.
Fit fit_line(const std::vector<std::pair<int, int>> &points);

double predict(const Fit &fit, double x);
```

The header promises four functions; this lesson writes the first. `Sale` and `Fit` are plain records — no behaviour, just the shape data takes between functions.

## Step 3: parse, refusing to guess
<!-- bite: aba6119e-898a-4e6a-b7ed-7173eef66c2e -->

```cpp
#include "stock.hpp"

#include <algorithm>
#include <sstream>
#include <stdexcept>

std::vector<Sale> parse_sales(std::istream &in) {
    std::vector<Sale> sales;
    std::string line;
    int lineno = 0;
    while (std::getline(in, line)) {
        ++lineno;
        std::istringstream fields(line);
        Sale s;
        if (!(fields >> s.day >> s.item >> s.count)) {
            throw std::runtime_error("bad line " + std::to_string(lineno) + ": " + line);
        }
        sales.push_back(std::move(s));
    }
    return sales;
}
```

Each line is stream-extracted whole: if any of the three fields fails to read, the `if` catches it and throws with the line number and the original text attached. No partial record is ever pushed.

The fixture it reads, `stock.log` (all $12$ lines; the pattern is day, item, count):

```text
1 apples 10
1 bread 5
2 apples 12
2 bread 4
3 apples 9
3 bread 7
4 apples 14
4 bread 6
5 apples 13
5 bread 8
6 apples 16
6 bread 7
```

## Step 4: the first main
<!-- bite: 6515c6fa-ee38-4a63-8eea-fcaac9771262 -->

```cpp
#include "stock.hpp"
#include <fstream>
#include <iostream>
int main() {
    std::ifstream in("stock.log");
    auto sales = parse_sales(in);
    std::cout << "parsed " << sales.size() << " sales\n";
    std::cout << sales[0].day << " " << sales[0].item << " " << sales[0].count << "\n";
}
```

Built the lesson-16 way (configure, build, run from the project root), it printed exactly:

```text
parsed 12 sales
1 apples 10
```

## Worked example 1: a bad line, refused by name
<!-- bite: 1bbad689-1145-4c6e-9ede-eec522b90d2a -->

Point the finished capstone program (Capstone 3 has the full `main`) at a two-line file whose second line is missing its count:

```text
1 apples 10
2 bread
```

Run on the authoring machine, it printed `error: bad line 2: 2 bread` and exited with status $1$ — the parser's message reached `main`'s `catch`, nothing was counted, and no record with a guessed count entered the book. (The same refusal is asserted in the test suite: parsing `"1 apples\n"` throws.)

**Answer:** `parsed 12 sales` and `1 apples 10` from the good fixture; `error: bad line 2: 2 bread`, exit $1$, from the bad one. Refusal with a line number is the whole error design.

## The C++ in this lesson
<!-- bite: a0ec6e80-7de9-4ce1-85b9-4691e4ff658e -->

1. **Layout**: library (`core`) + app + tests, described once in target-based CMake and generated identically on any machine.
2. **Records**: plain structs (`Sale`, `Fit`) as the shapes data takes between functions; the header is the contract.
3. **Parsing**: line-by-line stream extraction into typed fields; any shortfall throws `std::runtime_error` naming the line — no partial records, no guesses.
4. **Fixture discipline**: a fixed $12$-line input whose totals ($74$ apples, $37$ bread, $111$ overall) are known before any code runs, so every later stage is checkable.

## Common pitfalls and traps
<!-- bite: b95b5fa3-4b66-466b-873b-be23a1b2d558 -->

1. **Parsing with `>>` straight off the file.** One bad line desynchronises every field after it, silently. Line-by-line extraction contains the damage to one line — and names it.
2. **Defaulting a failed field.** `s.count` left at garbage when extraction fails early. Here the throw happens *instead* of pushing the record.
3. **Building the app first.** The library target is what makes the logic testable; `main` stays a thin reader/printer (Capstone 3).
4. **Trusting the fixture to stay fixed.** Counts below are asserted against this exact file; change a line and three lessons' numbers move.

## Check your understanding
<!-- bite: f539495d-8a83-449b-8433-a45b6bfdbd9e -->

Try each one before you open the answer.

1. <!-- q: exact id="a553c8b2" answer="12" -->
   The stage program prints `parsed N sales` for the fixture. What is $N$?

   <details><summary>Answer</summary>

   $12$ — one record per fixture line, verified.

   </details>

2. <!-- q: exact id="24b8cb2b" answer="bad line 2" -->
   The bad fixture's second line is `2 bread` (no count). The program's error starts with which words?

   <details><summary>Answer</summary>

   `bad line 2: 2 bread` — the line number and the original text, from the parser's throw, caught in `main`.

   </details>

3. <!-- q: mcq id="d7e45d04" -->
   A line reads `3 apples nine` (count spelled out). What does the parser do?

   - [ ] Stores count $0$ and continues
   - [x] Throws, naming that line — extraction of the third field fails
   - [ ] Skips the line silently

   <details><summary>Answer</summary>

   Throws. The `if (!(fields >> ...))` guard refuses the whole line; no partial record is pushed.

   </details>

4. <!-- q: gap id="c302b29c" answers="library" -->
   The reusable logic lives in the CMake `core` ___ target, linked by both the app and the tests.

   <details><summary>Answer</summary>

   Library. `main` only reads, calls, and prints — the testable logic is all behind the header.

   </details>

5. <!-- q: open id="495c42c0" -->
   In your own words: why parse line-by-line into a stringstream instead of extracting fields straight from the file stream?

   <details><summary>Answer</summary>

   Model answer: a bad line read straight off the file desynchronises every field after it, with no clean place to report. One line at a time contains the failure to that line, lets the error quote the original text, and keeps the line number meaningful.

   </details>

6. <!-- q: exact id="78db417b" answer="1" -->
   The bad-fixture run exits with which status code?

   <details><summary>Answer</summary>

   $1$ — `main` returns 1 from its catch block, after printing the parser's message to `std::cerr`.

   </details>

## Check your understanding: worked problems
<!-- bite: 96ebb5eb-e5a6-4218-8ff6-37a4f0a0dd25 -->

1. <!-- q: exact id="e3d89629" answer="10" -->
   The first record prints as `1 apples 10`. What is its `count` field?

   <details><summary>Answer</summary>

   $10$ — day $1$, item `apples`, count $10$, the fixture's first line verbatim.

   </details>

2. <!-- q: exact id="e8e4098c" answer="74" -->
   Apples appear on all $6$ days with counts $10, 12, 9, 14, 13, 16$. What is their running total (Capstone 2 will print it)?

   <details><summary>Answer</summary>

   $74$ — the fixture's known total, asserted before any aggregation code existed.

   </details>

3. <!-- q: exact id="fa9d845f" answer="Y" -->
   A line `x y z` (no numbers at all) reaches the parser. Does it throw? Answer `Y` or `N`.

   <details><summary>Answer</summary>

   Y — the very first extraction (`day`) fails, the guard throws, naming line and text.

   </details>

4. <!-- q: exact id="b8632a71" answer="111" -->
   Bread counts are $5, 4, 7, 6, 8, 7$ over the six days. Apples total $74$. What is the fixture's grand total of counts?

   <details><summary>Answer</summary>

   $111$: bread $37$ plus apples $74$ — the number Capstone 3's daily totals must also reach ($15+16+16+20+21+23$).

   </details>

## Practice — independent task
<!-- bite: 0d066cbb-a424-477c-9e87-9ebc00aed229 -->

In a fresh `stocktake/` folder, build the stage yourself:

1. Recreate the layout and CMakeLists from Step 1 (adjusting the greeting skeleton from lesson 16). Predict the configure/build commands before running them.
2. Write `stock.hpp` and the parser from Steps 2–3, plus the stage `main` from Step 4. Predict `parsed 12 sales` and `1 apples 10`.
3. Feed it the bad two-line file and predict `error: bad line 2: 2 bread`, exit $1$.

**Done when** the project configures and builds clean, both runs match prediction, and you can point at the one line of the parser that refuses bad input.

## Tradeoffs, limits and extensions
<!-- bite: d5d72043-a10e-40bb-a196-649b0ef4fb3b -->

The shape chosen here — header contract, library core, thin app, assert/ctest tests — is the standard small-programme layout, and its cost is ceremony: four files before the first number is counted. The payoff arrives in Capstones 2 and 3, where aggregation and fitting are library calls with their own tests, and `main` never grows. The parser is deliberately strict (whole-line, typed fields, numbered refusals); production logs would add timestamp parsing and per-field ranges, inside the same shape.

## Before moving on
<!-- bite: 400255dc-a016-407c-8a54-98dbf1a34fd3 -->

The fixture parses into $12$ trusted records, with refusals named by line. Counting them is next.

**Next:** [[languages/05-cpp/18-capstone-2-aggregation-and-lookup|18 — Capstone 2: Aggregation and Lookup]]. Totals per item and per day, with the map-insert trap disarmed.

## Related
<!-- bite: 8c990e11-21d2-4fbe-a199-10baba67963c -->

- [[languages/05-cpp/16-build-tooling-and-ecosystem|16 — Build Tooling and Ecosystem]] — the CMake skeleton this folder follows
- [[languages/05-cpp/10-the-stl-containers|The STL Containers]] — `vector` and `map`, the records' homes
- [[languages/05-cpp/12-exceptions-and-error-handling|Exceptions and Error Handling]] — the throw/catch contract
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: eb5e6a3a-c4b4-4a4a-a16f-9ebc20c1ff47 -->

- **Run:** configured and built with CMake 4.3.0 (Make generator) and g++ 16.2.1; the stage program printed `parsed 12 sales` and `1 apples 10`; the full programme on the bad fixture printed `error: bad line 2: 2 bread` and exited $1$. Fixture totals ($74$ apples, $37$ bread, $111$ overall) computed independently before the code was written.
- **Level:** Intermediate. Capstone 1 of 3 in [[languages/05-cpp/index|C++]]: the shape and the parser.
