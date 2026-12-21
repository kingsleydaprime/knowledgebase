---
id: f4441aaa-a674-4425-85cb-48ae1520b83a
kind: reference
---

# Rust — Interview Prep

From [[languages/03-rust/index|the Rust course]]. **Rust interviews test the ownership model and its consequences, not syntax** — the borrow rule, the thread boundary it creates, and telling a mechanism apart from a measurement.

## Files
1. [[languages/03-rust/interview/01-ownership-and-borrowing|01 — Ownership and Borrowing]] — the three rules from first principles, move vs `Copy` vs clone, partial moves, the one borrow rule and last-use endings, lifetimes as relationships and why they elide, the four unstuck patterns, `RefCell`'s runtime panic, and `Rc` cycles with `Weak`
2. [[languages/03-rust/interview/02-traits-errors-and-generics|02 — Traits, Errors and Generics]] — the orphan rule, static vs dynamic dispatch, object safety, associated types vs generics, error enums and the `thiserror`/`anyhow`/`Box<dyn Error>` split, `?` propagation design, monomorphisation counts, const generics, and choosing a bound's shape
3. [[languages/03-rust/interview/03-concurrency-async-and-unsafe|03 — Concurrency, Async and Unsafe]] — **the round where ownership pays off**: `Send`/`Sync` from first principles, the scoped-threads guarantee, mpsc closing rules, `Arc<Mutex<T>>` vs channels, the poll model and colouring, runtime choice honesty, `unsafe`'s five permissions and soundness, FFI ownership, and performance claims stated at measured strength

## The three answers that matter most

If you prepare nothing else:

1. **"State the three ownership rules — and derive them."** (01, The three ownership rules) — reciting them is trivia; deriving the move rule from a double free is the model every later round samples.
2. **"`Arc<Mutex<T>>` or channels — how do you choose?"** (03, Arc<Mutex<T>> or channels) — tests whether you choose from the shape of the data's life (shared state vs moving ownership) or from habit.
3. **"Generics are zero-cost — defend that."** (03, Teach the measuring, not the slogan) — the fastest way to find out whether someone can separate a provable mechanism from a measured pair, and say so plainly when a difference was below the stopwatch.

## Where the capstone comes in

The strongest material you have is the finished programme. Have a crisp story ready for each piece of [[languages/03-rust/21-capstone-3-tests-measurement-and-handover|billroom/]]:

- **The parser** -> error enums that name their line, and syntax kept separate from dish checking (capstone 1; interviews 02)
- **Scoped-thread pricing** -> borrows under a joining scope, file order by join order, and the tokio check that resolved offline and was declined for stated reasons (capstone 2; interviews 03)
- **The C total** -> one safe wrapper, both totals printed at $7000$ so disagreement is visible, and the menu duplicated across the boundary with a test holding the copies together (capstone 2; interviews 03)
- **The measured pass** -> one flag changed, clone far above borrow in every run, chain and loop one band with no winner claimed (capstone 3; interviews 02–03)

## Where the rest lives

| Round | Bank |
|---|---|
| Frameworks (Axum and the backend stack) | [[backend/frameworks/axum/index\|backend/frameworks/axum/]] |
| The same language questions, in other languages | [[languages/01-java/interview/index\|Java interview prep]] · [[languages/06-python/interview/index\|Python interview prep]] |
| Algorithms | [[dsa/interview/index\|DSA interview prep]] |
| API/auth/testing, stack-agnostic | [[concepts/interview/index\|Concepts]] |
| System design | [[architecture/interview/index\|Architecture interview prep]] |

## Related
- [[languages/03-rust/19-capstone-1-the-orders-file|19 — Capstone 1: The Orders File Parser]] — build the programme these answers describe
- [[languages/03-rust/index|Rust course map]]
- [[languages/projects|the languages projects list]] — what to build next in Rust
