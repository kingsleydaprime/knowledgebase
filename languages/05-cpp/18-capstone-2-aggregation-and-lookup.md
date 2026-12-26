---
id: 54f327f0-0680-40d5-8a2f-e10083dc6ec5
---

---
---

# Capstone 2: Aggregation and Lookup

**Stocktake totals every item and every day from the parsed records, using map insertions that cannot accidentally invent data.**

## Before you start
<!-- bite: 1d822596-9528-4eb8-a86e-8b81d348de0c -->

You need Capstone 1's parsed `std::vector<Sale>` and the `map`/`unordered_map` discipline from [[languages/05-cpp/10-the-stl-containers|lesson 10]] — especially that `operator[]` inserts. The fixture is still `stock.log`: $12$ lines, $111$ total count, known in advance.

After this lesson you will be able to:

1. Total counts per item and per day with `std::map` accumulation.
2. Look up with `find`/`at`/`contains` without inserting phantom entries.
3. Assert both aggregations in the test suite, against the fixture's known totals.

Every number below was printed by the compiled programme or asserted by its tests (g++ 16.2.1, CMake 4.3.0) while this lesson was written.

## What aggregation and lookup are
<!-- bite: 819c70a2-6d64-4ca5-b4d5-7f614180f82a -->

Twelve records are twelve facts; nobody wants facts, they want totals. Aggregation folds the records into per-item sums and per-day sums. Lookup answers questions about those sums — `apples` totalled $74$, day $4$ sold $20$ — without creating answers that were never asked about. This lesson is those two folds, plus the trap that the obvious spelling springs.

## Think of it like this
<!-- bite: ada66f21-ab5b-4d1f-af58-de4170663a99 -->

Think of the stock book from Capstone 1 being totalled by hand: a column for apples, a column for bread, each sale added to its column as the clerk reads down. The clerk never invents a column for an item that was not sold — when the book is consulted for "toiletries", the answer is "no such column", not a fresh empty one.

**Where the analogy stops working.** `std::map::operator[]` *does* invent the column: reading a missing key creates it with a default value. That is convenient for accumulation (`totals[item] += count` needs the entry to exist first) and treacherous for lookup. This lesson uses each spelling only where its behaviour is the one wanted — and says so at every site.

## Where we stopped
<!-- bite: 4d67159f-06dc-48aa-9e94-ac95b216d932 -->

Capstone 1 left `parse_sales` returning $12$ trusted records and a `main` that printed the count and the first record. This lesson adds the two aggregation functions to `stock.cpp`, grows `main` to print both totals tables, and adds the aggregation asserts to `tests/test_stock.cpp`. The fit comes next lesson; nothing here assumes it.

## Terms used in this lesson
<!-- bite: 50319fed-c0a3-4c55-b316-058a5ee41040 -->

1. **Aggregate**: Fold many records into fewer totals — here, sum `count` grouped by `item`, and grouped by `day`.
2. **Accumulation**: `totals[s.item] += s.count` — read-or-create the entry, then add. The create half is `operator[]` doing its one useful trick.
3. **Lookup**: Asking for a total without changing the map: `find` (iterator or `end()`), `at` (throws), `contains` (bool). None of them insert.
4. **Structured binding**: `for (const auto &[key, value] : totals)` — unpacking each map pair into two names instead of `first`/`second`.

## Step 1: totals per item
<!-- bite: 4151edcb-d766-4663-a2bb-e36860ec9b23 -->

```cpp
std::map<std::string, int> totals_per_item(const std::vector<Sale> &sales) {
    std::map<std::string, int> totals;
    for (const auto &s : sales) totals[s.item] += s.count;
    return totals;
}
```

One line of work: `totals[s.item]` default-creates the entry the first time an item appears ($0$), then `+=` accumulates. That is the one place `operator[]`'s inserting behaviour is exactly what is wanted — written deliberately, not by accident. The `std::map` keeps keys sorted, so the report prints alphabetically.

## Step 2: totals per day
<!-- bite: d67a9826-e3ed-40b8-94ff-40a046cd854d -->

```cpp
std::vector<std::pair<int, int>> daily_totals(const std::vector<Sale> &sales) {
    std::map<int, int> by_day;
    for (const auto &s : sales) by_day[s.day] += s.count;
    return {by_day.begin(), by_day.end()};
}
```

Same accumulation, then the ordered map is poured into a vector of pairs in day order — the shape the fit in Capstone 3 consumes. Returning pairs (not a map) keeps the fit function free of map details.

## Step 3: a main that prints both tables
<!-- bite: e3fcd53d-603a-44be-881d-fc9999ff34c2 -->

```cpp
#include "stock.hpp"
#include <fstream>
#include <iostream>
int main() {
    std::ifstream in("stock.log");
    auto sales = parse_sales(in);
    for (const auto &[item, total] : totals_per_item(sales))
        std::cout << item << " " << total << "\n";
    for (const auto &[day, total] : daily_totals(sales))
        std::cout << day << " " << total << "\n";
}
```

Built and run on the fixture, it printed exactly:

```text
apples 74
bread 37
1 15
2 16
3 16
4 20
5 21
6 23
```

Every number was known before the code ran: apples $10+12+9+14+13+16 = 74$, bread $5+4+7+6+8+7 = 37$, days $15, 16, 16, 20, 21, 23$ by adding each day's two lines. The two tables cross-check: both sum to $111$.

## Worked example 1: the trap, isolated
<!-- bite: f6befac5-9c23-4ba6-8e71-76c3f4081195 -->

The lookup spelling to avoid, demonstrated on the lesson-10 pattern:

```cpp
std::map<std::string, int> m;
int seen = m["missing"];   // prints/uses 0 — and m now HAS a "missing" entry
```

Reading a missing key on a non-const map inserts it (the $0$ above) before the read completes: a lookup becomes a mutation, and a later `m.size()` has grown by a question nobody meant to ask. The total functions above use that insert *on purpose*, in accumulation, where creation is the job. Everywhere else in this programme, lookups go through `find`, `at` or `contains`:

```cpp
if (auto it = totals.find("apples"); it != totals.end()) {
    std::cout << it->second << "\n";       // 74
}
std::cout << totals.contains("toiletries") << "\n";   // 0 — and still no such entry
```

**Answer:** accumulation inserts (Step 1's `+=` depends on it); lookup must not. The two spellings are both `operator[]`-adjacent traps with names — `find`/`contains`/`at` are the lookup trio, and the diff between them is visible in the signature.

## Worked example 2: the tests gain teeth
<!-- bite: e2cb4795-6db7-489c-81df-e43bf6a4b166 -->

`tests/test_stock.cpp` grows the aggregation asserts (the parser asserts from Capstone 1 stay):

```cpp
const auto totals = totals_per_item(sales);
assert(totals.at("apples") == 22);   // the 3-sale test input: 10 + 12
assert(totals.at("bread") == 5);

const auto days = daily_totals(sales);
assert(days.size() == 2 && days[0].second == 15 && days[1].second == 12);
```

Run through the same CTest wiring as lesson 16, the suite printed `all tests passed` and CTest reported `100% tests passed`. Note `.at(...)` in the tests: if the aggregation ever dropped an item, the test *throws* `std::out_of_range` and fails loudly, where `totals["apples"]` would have quietly defaulted to $0$ and compared wrong-but-survivable. Tests are exactly where the non-inserting lookup earns its keep.

**Answer:** both asserts held on the compiled programme; change any fixture count and the totals assert is the first thing to fail — which is the fixture discipline working as intended.

## The C++ in this lesson
<!-- bite: e6452d13-772c-4e07-ae4b-d4d9c5d08fbc -->

1. **Accumulate with `[]`, look up without it**: `totals[key] += x` is the one deliberate insert; `find`/`contains`/`at` for every read.
2. **Ordered reporting**: `std::map` iteration is sorted, so item and day tables print in order with no explicit sort.
3. **Shape choices**: pairs out of `daily_totals` (not a map) so the fit consumes plain points; structured bindings at every print site.
4. **Tests as lookups**: `.at()` in asserts turns a missing key into a thrown failure instead of a silent $0$.

## Common pitfalls and traps
<!-- bite: 4f2b6beb-8aaf-4dc3-a5f6-518252a5fe53 -->

1. **Looking up with `operator[]`.** It inserts a default and grows the map (Worked example 1). `find` returns `end()`; `contains` answers bool; `at` throws. Pick deliberately.
2. **Accumulating into a `const` map.** `operator[]` will not compile there — correct, and the compiler saying so is the trap working for you.
3. **Reading `first`/`second` in range-for.** Structured bindings say what the pair means; `.first` on a `pair` from a map is where typos breed.
4. **Trusting totals that were never cross-checked.** Items and days both sum to $111$ here; two routes to one total is the cheapest verification there is.
5. **Hash order in reports.** `unordered_map` iteration order is unspecified — use `std::map` (sorted) for anything a human reads, as here.

## Check your understanding
<!-- bite: 02dca891-6f0f-4aa2-8e2b-63cdc35cf301 -->

Try each one before you open the answer.

1. <!-- q: exact id="8f47f1f8" answer="74" -->
   The items table prints apples with what total?

   <details><summary>Answer</summary>

   $74$: $10 + 12 + 9 + 14 + 13 + 16$ across the six days, printed by the verified run.

   </details>

2. <!-- q: exact id="9f36ac53" answer="111" -->
   Both tables cross-check to the same grand total. What is it?

   <details><summary>Answer</summary>

   $111$: items $74 + 37$, days $15 + 16 + 16 + 20 + 21 + 23$.

   </details>

3. <!-- q: mcq id="e68f16a1" -->
   `int seen = m["missing"];` on a non-const `std::map` — afterwards, `m.size()` has…

   - [ ] Stayed the same — reads never insert
   - [x] Grown by one — the lookup inserted a default entry
   - [ ] Thrown `std::out_of_range`

   <details><summary>Answer</summary>

   Grown. `operator[]` inserts-or-returns; the read *is* a write when the key is absent. Use `find`/`contains`/`at` to look without inserting.

   </details>

4. <!-- q: gap id="347d2bbc" answers="find" -->
   The lookup that returns `end()` for a missing key, inserting nothing, is `___`.

   <details><summary>Answer</summary>

   `find`. Its siblings: `contains` (bool) and `at` (throws). All three leave the map untouched.

   </details>

5. <!-- q: open id="ca0faa2e" -->
   In your own words: why is `totals[s.item] += s.count` correct here, while the same spelling is a trap in a lookup?

   <details><summary>Answer</summary>

   Model answer: accumulation *wants* the entry created ($0$) the first time an item appears, then added to — the insert is the job. A lookup wants no mutation at all: inserting a phantom entry changes `size()`, iteration, and later logic. Same operator, opposite intents; the spelling must match the intent.

   </details>

6. <!-- q: exact id="c1583c4e" answer="23" -->
   Day $6$'s total in the printed days table is what?

   <details><summary>Answer</summary>

   $23$: $16$ apples $+ 7$ bread — the table's last line.

   </details>

## Check your understanding: worked problems
<!-- bite: 503e3bee-fdfb-4b03-b6c0-f2b40312ce1c -->

1. <!-- q: exact id="1e82cf65" answer="37" -->
   Bread's six counts are $5, 4, 7, 6, 8, 7$. What total prints for bread?

   <details><summary>Answer</summary>

   $37$ — the second line of the items table.

   </details>

2. <!-- q: exact id="491a8dfc" answer="20" -->
   Day $4$: apples $14$, bread $6$. What does the days table print for day $4$?

   <details><summary>Answer</summary>

   $20$ — the largest day in the fixture.

   </details>

3. <!-- q: exact id="1ddb65f6" answer="22" -->
   The 3-sale test input (`1 apples 10`, `1 bread 5`, `2 apples 12`) asserts apples total to what?

   <details><summary>Answer</summary>

   $22$: $10 + 12$, checked with `.at("apples")` in the verified test run.

   </details>

4. <!-- q: exact id="ee03c28a" answer="0" -->
   `totals.contains("toiletries")` on the fixture totals — what prints, and what happens to the map's size?

   <details><summary>Answer</summary>

   $0$ (false), and nothing happens to the size: `contains` is a pure lookup — the contrast with `operator[]` from Worked example 1.

   </details>

## Practice — independent task
<!-- bite: d50aff50-3b54-41ca-b563-c0e34a301e82 -->

Extend the programme yourself, predicting before running:

1. Add a lookup line to `main`: print the `apples` total via `find`, and `contains` for a missing item. Predict both lines and that the size is unchanged after.
2. Change one fixture count (apples day $3$: $9 \to 19$) and predict the new apples total, day $3$ total, and grand total. Run and compare; revert the fixture.
3. In the tests, replace one `.at(...)` with `[...]`: break the aggregation on purpose (swap an item string) and watch whether the failure is a thrown exception, a wrong value, or silence. Say which lookup you would keep in tests, and why.

**Done when** the programme and tests build and pass, predictions matched — `74`, `37`, the day table, the cross-check sum $111$ — and you can point at the one deliberate insert in the accumulation.

## Tradeoffs, limits and extensions
<!-- bite: 56887d7c-7a1c-4e23-a2a8-51c2045b1721 -->

`std::map` was chosen for reporting (sorted output, $O(\log n)$ lookup on two keys) where `unordered_map` would be faster and unordered — the right trade for a human-read report over two items, wrong for a million. The accumulation idiom (`operator[] +=`) is the standard library's accepted shortcut, safe exactly where creation is intended. The deeper lesson is that C++ maps make lookup-versus-insert a spelling choice the compiler mostly cannot check for you: `contains`/`find`/`at` exist so the choice can be made explicit at every site.

## Before moving on
<!-- bite: bca40edf-08ed-4943-bf0c-139b3e5ccd29 -->

Records parse, items and days total correctly, and lookups no longer invent data. The trend is the last computation.

**Next:** [[languages/05-cpp/19-capstone-3-trend-fit-and-report|19 — Capstone 3: Trend Fit and Report]]. Least squares over the daily totals, residuals checked, day 7 flagged.

## Related
<!-- bite: fda02ddc-c191-476d-9ad6-77299f7b973c -->

- [[languages/05-cpp/17-capstone-1-the-tool-and-its-shape|17 — Capstone 1: The Tool and Its Shape]] — the parser these records came from
- [[languages/05-cpp/10-the-stl-containers|10 — The STL Containers]] — map vs unordered_map, invalidation
- [[languages/05-cpp/09-modelling-real-data-2|09 — Modelling Real Data 2: Worked Examples]] — the fit worked by hand
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 5f74a382-7122-4d66-bd56-b4ef9b27497a -->

- **Run:** the stage programme printed the items table (`apples 74`, `bread 37`) and days table (`15 16 16 20 21 23`) exactly as walked; the test suite's aggregation asserts passed under CTest (`100% tests passed`). g++ 16.2.1, CMake 4.3.0, 2026-12-26.
- **Level:** Intermediate. Capstone 2 of 3 in [[languages/05-cpp/index|C++]]: aggregation and lookup.
