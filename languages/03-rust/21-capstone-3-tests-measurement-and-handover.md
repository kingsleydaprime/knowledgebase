---
id: 28834134-17a9-40f3-9697-cd18ec3f82b2
---

# Capstone 3: Tests, Measurement and Handover

**This final part proves `billroom/` from outside its modules, times its costs, banks one measured optimisation, and hands it over.**

## Before you start
<!-- bite: d24e0f27-ed64-42a4-aae5-181dd527469e -->

You need the working pipeline from [[languages/03-rust/20-capstone-2-threads-the-c-boundary-and-the-report|20 — Capstone 2: Threads, the C Boundary and the Report]], the three test kinds from [[languages/03-rust/16-modules-cargo-and-testing|16 — Modules, Cargo and Testing]], and measured pairs with `black_box` from [[languages/03-rust/18-performance-and-zero-cost|18 — Performance and Zero-Cost Abstractions]]. You should be able to say which test kind runs documentation examples, and why a debug-build timing is fiction.

After this lesson you will be able to:

1. Run the full suite — unit, integration and doc tests — and state its counts.
2. Time the capstone's three cost shapes with a `black_box` harness whose totals assert equal first.
3. Claim only the inequalities the runs held in every session, and name the pairs that share a band instead.
4. Bank one measured optimisation — a single flag in the C build — with before and after readings from the same bench programme.

## What the final part is
<!-- bite: 55b5c24a-7db0-46bd-9d38-d6a16974f54d -->

Everything `billroom/` does so far was checked from inside its own modules, by the unit tests printed beside the code. A finished programme owes proof from the outside: tests that use only the public API the way the binary does, and timings for the claims the earlier lessons made about clone against borrow, chains against loops, and the cost of crossing into C. This part adds those proofs, makes exactly one measured change, and then stops — the variations in Practice are the learner's independent assembly, with the contracts and expected totals given here.

## Think of it like this
<!-- bite: d3e13e09-0a5d-4fe7-8c43-6026eb4fc9ee -->

Think of opening a food business after the trial week. The regulars have eaten from the kitchen all along — those are the unit tests, cooks tasting at the pass. Now strangers order from the printed menu exactly as written, sight unseen: those are the integration tests, and the menu either matches the kitchen or it does not. And before changing the till, the owner times the queue with the old till and the new one, counting the same customers through both, rather than trusting the salesman.

**Where the analogy stops working.** A tasting can be argued with; a stopwatch cannot — but a stopwatch reading taken once, on a quiet afternoon, proves less than it seems to. That is why the bench below asserts both sides compute the same answer first, and why its conclusions are stated as bands and held inequalities, never as one afternoon's numbers promoted to laws.

## Where we stopped
<!-- bite: 1be4851f-7073-47c4-9ff9-ff68a1377df8 -->

`billroom/` runs end to end after capstone 2: eleven unit tests and one doc test pass, the report prints both totals at $7000$, and the C library builds with [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s flags — `cc` with `-fPIC` and no optimisation flag. This part adds the integration test file and the bench example, runs the bench once as built, then changes one line of `build.rs` and runs it again. Nothing else in the pipeline changes: the optimisation is measured against an unchanged programme, which is what makes its readings attributable.

## Terms used in this lesson
<!-- bite: 7d7f41c7-f3d6-4377-90be-b7d5df01e385 -->

1. **Integration test**: A test in a crate's `tests/` folder that links the library as an outside caller would, using only its public API — here, the parse-to-report pipeline exactly as the binary runs it.
2. **Bench harness**: A small timed programme that first asserts both sides compute the same total, then times each side in a release build with `black_box` guarding the work from the optimiser.
3. **Band**: The range a timing reading occupies across runs on one machine. Two shapes whose bands overlap are reported as the same band, with no winner claimed between them.
## Terms used in this lesson: continued
<!-- bite: 9150841b-0528-49dc-a60b-ffc8aab45083 -->

4. **Held inequality**: A direction that survived every run — clone above borrow, say — as opposed to a single reading's ordering, which flips between sessions and earns no claim.
5. **`black_box`**: The standard library's opaque barrier. Passing a result through it stops the optimiser deleting the timed work as dead code, and the accumulated checksum proves both sides did equal work.
6. **Handover spec**: The given contracts for independent work — inputs, expected outputs, edge cases and a Done-when — under which the learner fills in variations the printed programme does not contain.

## Step 1: integration tests against the public API
<!-- bite: f451da0b-9eff-4cb1-877b-d25130be0a82 -->

Save as `billroom/core/tests/report.rs`. Nothing here names a private item: the file parses the sample text, enriches it, totals it in C, renders it and writes it, using only the re-exports at the crate root:

```rust
//! Integration tests: the public API alone, the way `app` uses it.

use billroom_core::{
    enrich_concurrent, parse_orders, render_report, total_via_c, write_atomic,
};

fn sample() -> String {
    "# id,dish,qty\n1,jollof,2\n2,beans,1\n3,yam,3\n4,salad,1\n".to_string()
}

#[test]
fn end_to_end_report_matches_hand_totals() {
    let orders = parse_orders(&sample()).unwrap();
    let priced = enrich_concurrent(&orders).unwrap();
    let line_totals: Vec<u32> = priced.iter().map(|p| p.line_total).collect();
    assert_eq!(line_totals, vec![3000, 900, 2400, 700]);
    let c_total = total_via_c(&line_totals);
    assert_eq!(c_total, 7000);
    let text = render_report(&priced, c_total);
    assert!(text.contains("3 yam x3 @ 800 = 2400"));
    assert!(text.contains("rust total 7000"));
}

#[test]
fn written_report_survives_a_second_write() {
    let orders = parse_orders(&sample()).unwrap();
    let priced = enrich_concurrent(&orders).unwrap();
    let totals: Vec<u32> = priced.iter().map(|p| p.line_total).collect();
    let text = render_report(&priced, total_via_c(&totals));
    let dir = std::env::temp_dir().join(format!("billroom-it-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let path = dir.join("report.txt");
    write_atomic(&path, "stale\n").unwrap();
    write_atomic(&path, &text).unwrap();
    let back = std::fs::read_to_string(&path).unwrap();
    assert_eq!(back, text);
    assert!(back.contains("c total 7000"));
    let _ = std::fs::remove_dir_all(&dir);
}
```

**Done when** you can say which re-export each line uses, and why a name that stopped being `pub` would fail here first instead of in the binary.

## Step 2: the bench harness
<!-- bite: 753ab4fa-bb5b-4c4f-8aff-26145f98fb8d -->

Save as `billroom/core/examples/bench.rs`. Three pairs, each asserting equal totals before any timing: chain against hand loop over the [[languages/03-rust/18-performance-and-zero-cost|lesson 18]] price pattern, clone against borrow over dish names, and the Rust total against the C total through the FFI wrapper:

```rust
//! The capstone measurement pass, in lesson 18's discipline: both
//! sides assert the same total first, then timing. Run it with
//! `cargo run --release --example bench -p billroom-core` from the
//! workspace root. Report bands and held inequalities, not winners.

use billroom_core::total_via_c;
use std::hint::black_box;
use std::time::Instant;

fn run_bench<F: FnMut() -> u64>(name: &str, iters: u32, mut f: F) {
    let check = f();
    let start = Instant::now();
    let mut acc: u64 = 0;
    for _ in 0..iters {
        acc = acc.wrapping_add(black_box(f()));
    }
    let elapsed = start.elapsed();
    println!(
        "{name}: {} ns/op over {iters} iterations (checksum {acc}, one-off check {check}, total {elapsed:?})",
        elapsed.as_nanos() / iters as u128
    );
}

fn main() {
    let prices: Vec<u64> = (0..1024).map(|i| (i as u64 % 7 + 1) * 300).collect();

    let chain_total: u64 = prices.iter().filter(|p| **p > 1000).map(|p| *p * 2).sum();
    let loop_total: u64 = {
        let mut t = 0u64;
        for p in &prices {
            if *p > 1000 {
                t += *p * 2;
            }
        }
        t
    };
    assert_eq!(chain_total, loop_total);
    println!("chain and loop totals both {chain_total}");
    run_bench("iterator chain", 200_000, || {
        prices.iter().filter(|p| **p > 1000).map(|p| *p * 2).sum()
    });
    run_bench("hand loop", 200_000, || {
        let mut t = 0u64;
        for p in &prices {
            if *p > 1000 {
                t += *p * 2;
            }
        }
        t
    });

    let dishes: Vec<&str> = ["jollof", "beans", "yam", "salad"].repeat(250);
    let cloned_len: u64 = dishes.iter().map(|d| d.to_string().len() as u64).sum();
    let borrowed_len: u64 = dishes.iter().map(|d| d.len() as u64).sum();
    assert_eq!(cloned_len, borrowed_len);
    println!("name lengths both {cloned_len}");
    run_bench("clone every name", 20_000, || {
        dishes.iter().map(|d| d.to_string().len() as u64).sum()
    });
    run_bench("borrow every name", 20_000, || {
        dishes.iter().map(|d| d.len() as u64).sum()
    });

    let small: Vec<u32> = prices.iter().map(|p| *p as u32).collect();
    let rust_total: u32 = small.iter().sum();
    assert_eq!(rust_total, total_via_c(&small));
    println!("rust and C totals both {rust_total}");
    run_bench("rust total", 200_000, || small.iter().sum::<u32>() as u64);
    run_bench("c total via ffi", 200_000, || total_via_c(&small) as u64);
}
```

**Done when** the three `assert_eq!` lines are pointed out: no pair is timed until both sides are proven to compute the same answer — $1927200$, $4750$ and $1227300$ on this data.

## Worked build: the full suite
<!-- bite: c4346dab-486d-424d-8650-d474c2d8a8f8 -->

Run from inside `billroom/`:

```bash
cargo test --offline
```

The rings stack exactly as [[languages/03-rust/16-modules-cargo-and-testing|lesson 16]] taught them: $11$ unit tests in the library, $2$ integration tests in `tests/report.rs`, and $1$ doc test on `total_via_c` — $14$ passing in all, plus the binary crate's empty harness at $0$. The integration pair proves the pipeline end to end from outside the modules, including a second atomic write replacing a stale report without tearing it.

**Done when** the counts read $11$, $2$ and $1$ in that order, and you can say which file each ring lives in.

## Worked build: the bench, before the optimisation
<!-- bite: b9ca4fa6-e491-4510-8fd1-74aec9fdbad6 -->

Run the bench in a release build, before changing anything. Release is not a preference here: [[languages/03-rust/18-performance-and-zero-cost|lesson 18]] measured the same loop at $4.7$ seconds unoptimised against roughly a third of a second optimised, so a debug timing would measure the profile, not the code:

```bash
cargo run --offline --release -p billroom-core --example bench
```

One recorded run, with the C object built by capstone 2's flags:

```text
chain and loop totals both 1927200
iterator chain: 541 ns/op over 200000 iterations (checksum 385440000000, one-off check 1927200, total 108.23881ms)
hand loop: 500 ns/op over 200000 iterations (checksum 385440000000, one-off check 1927200, total 100.027082ms)
```

The remaining two pairs from this same run follow in the next bite, read together with this one.

**Done when** the bench has run in release and all three asserted totals — $1927200$, $4750$, $1227300$ — have printed from your copy of the programme.

## Worked build: reading the before readings
<!-- bite: e09ff781-70db-42ec-adf5-6523286bda13 -->

The recorded before run's remaining lines, quoted whole:

```text
name lengths both 4750
clone every name: 8499 ns/op over 20000 iterations (checksum 95000000, one-off check 4750, total 169.989177ms)
borrow every name: 164 ns/op over 20000 iterations (checksum 95000000, one-off check 4750, total 3.297173ms)
rust and C totals both 1227300
rust total: 38 ns/op over 200000 iterations (checksum 245460000000, one-off check 1227300, total 7.630575ms)
c total via ffi: 2301 ns/op over 200000 iterations (checksum 245460000000, one-off check 1227300, total 460.217046ms)
```

## Worked build: reading the before readings: the verdicts
<!-- bite: 9deaa4e1-0ab1-4b71-964e-ab45100e00ed -->

Two verdicts are already earned here, and one is not. Clone against borrow — $8499$ against $164$ ns/op — is the inequality [[languages/03-rust/18-performance-and-zero-cost|lesson 18]] found in every session, and it held again: each clone pays an allocation the borrow never makes. ## Worked build: reading the before readings: the C pair
<!-- bite: 77525a24-8a12-46bc-b3c7-861dc3477ef1 -->

The C total at $2301$ ns/op stands far above the Rust total at $38$, through a wrapper that also converts and allocates on every call; which part of that gap is the C loop and which is the crossing is exactly what the next step separates. Chain against loop — $541$ against $500$ here, the other way round in other runs of this same bench — earns no direction at all.

**Done when** the three verdicts can be stated as: clone far above borrow, C far above Rust, chain and loop unranked.

## Step 3: one measured optimisation
<!-- bite: 740f0b44-ee5f-4b01-b877-2f3eedb172df -->

Exactly one thing changes: the C object gets optimised. Replace `billroom/core/build.rs` with the same script and one added flag, `-O2`, in the `cc` arguments:

```rust
use std::process::Command;

fn main() {
    println!("cargo:rerun-if-changed=bill_pricing.c");
    let out = std::env::var("OUT_DIR").unwrap();
    let obj = format!("{out}/bill_pricing.o");
    let lib = format!("{out}/libbill_pricing.a");

    let status = Command::new("cc")
        .args(["-fPIC", "-O2", "-c", "bill_pricing.c", "-o", &obj])
        .status()
        .unwrap();
    assert!(status.success(), "cc failed to compile bill_pricing.c");

    let status = Command::new("ar")
        .args(["rcs", &lib, &obj])
        .status()
        .unwrap();
    assert!(status.success(), "ar failed to archive bill_pricing.o");

    println!("cargo:rustc-link-search=native={out}");
    println!("cargo:rustc-link-lib=static=bill_pricing");
}
```

Because the script changed, Cargo reruns it and relinks the optimised object on the next build; touching `bill_pricing.c` forces the same if a stale archive is ever in doubt. No Rust source changes, so the bench programme above is byte-identical between the two runs — one variable, the flag.

**Done when** the only difference from capstone 2's build script is the added `-O2`, and you can say why that single-variable rule is what licenses attributing the next readings to the flag.

## Worked build: the bench, after
<!-- bite: ddd7bd32-c14d-4aa5-a1fc-d62dd2e3b0e3 -->

Rerun the same command. One recorded after run:

```text
chain and loop totals both 1927200
iterator chain: 692 ns/op over 200000 iterations (checksum 385440000000, one-off check 1927200, total 138.525391ms)
hand loop: 606 ns/op over 200000 iterations (checksum 385440000000, one-off check 1927200, total 121.222527ms)
name lengths both 4750
clone every name: 9462 ns/op over 20000 iterations (checksum 95000000, one-off check 4750, total 189.258037ms)
borrow every name: 248 ns/op over 20000 iterations (checksum 95000000, one-off check 4750, total 4.972869ms)
rust and C totals both 1227300
rust total: 42 ns/op over 200000 iterations (checksum 245460000000, one-off check 1227300, total 8.460741ms)
c total via ffi: 512 ns/op over 200000 iterations (checksum 245460000000, one-off check 1227300, total 102.485494ms)
```

## Worked build: the bench, after: the verdicts
<!-- bite: 8727c67f-eb17-4836-b5e4-b9d061b0bb9f -->

Read with the before run, and repeated runs beside it — $512$ to $633$ ns/op for the C side across the after sessions, $2300$ to $2321$ across the before sessions — the verdicts are these. The flag took the C total from the $2301$ band down to the $512$ band: the unoptimised object was the larger part of the gap, and with one variable changed the attribution is the experiment's own. The C side still stands far above the Rust total at $42$ in the same runs — the wrapper's per-call conversion and the call itself remain, and no claim of crossing-is-free is made. ## Worked build: the bench, after: clone and chain
<!-- bite: 1d75a614-c693-4021-aa76-076e55dd8e5d -->

Clone held far above borrow again, $9462$ against $248$. Chain and loop, $692$ against $606$ here and reversed in other sessions of this bench, stay one band with no winner claimed. And the full suite still passes unchanged: the optimisation altered no observable output — the report's two totals are still $7000$ and $7000$.

**Done when** your own before and after runs are recorded as bands, the suite re-passes at $14$, and the three verdicts are stated with their inequalities and their band, nothing stronger.

## Seeing the measured pairs
<!-- bite: 8239e636-152b-48f9-b019-bb8e539f748a -->

The recorded pairs pictured with their verdicts: a shared band where no winner is claimed, the one inequality that never flickered, and the flag's before against its after.

![The capstone measured pairs pictured from the recorded runs as iterator chain 692 nanoseconds per operation against hand loop 606 sharing a band with no winner claimed, clone every name 9462 against borrow every name 248 with clone far slower in every run, and the C total through the FFI wrapper moving from 2301 before the optimisation flag to 512 after it against a Rust total of 42](images/rust-capstone-measured.svg)

## The handover, specced
<!-- bite: ecb98d6e-646d-41bb-8290-b18b52e4a273 -->

The printed programme is complete; what remains is yours, under contracts stated here so the work is checkable rather than open-ended. Add a fifth dish — egusi at $1200$ is the suggested row — to both tables: the macro invocation in `menu.rs` and the C table in `bill_pricing.c`, then extend the agreement assertions to cover it. Add an order for it to a copy of the sample and predict the new line total and both report totals before running. Re-run the bench three times and record the bands with their verdicts in your own words. Finally, remove `-O2` in a scratch copy and confirm the C side returns to its before band — the control experiment that proves the flag, not the afternoon, did the work.

## The Rust in this lesson
<!-- bite: 4902f007-60f7-4121-b2ff-4d26b12d75c6 -->

1. **Three rings of tests**: unit tests beside the code, integration tests against the public API alone, and a doc test that keeps `total_via_c`'s example honest — $11$, $2$ and $1$ passing.
2. **Assert-equal, then time**: every bench pair proves both sides compute the same total before the stopwatch starts, so a fast wrong answer can never win a pair.
3. **Bands, not constants**: readings drift between runs and sessions; the honest report is the band each shape occupied and the inequalities that held in all of them.
## The Rust in this lesson: continued
<!-- bite: 41c67e40-c6c4-45b9-9d86-2980a3717bba -->

4. **One variable at a time**: the optimisation changed one flag in `build.rs` and no Rust source, so the before and after bands attribute to the flag by construction.
5. **The gain, stated at its size**: the C total fell from the $2301$ band to the $512$ band and still stands far above the Rust total — both halves of that sentence are the measurement.
6. **Behaviour unchanged**: the suite and the report's twin $7000$ totals are identical before and after, which is the proof that the optimisation bought speed without buying different answers.

## Common pitfalls and traps
<!-- bite: a1d88add-2394-41fe-86e0-f2948580bb74 -->

1. **Timing a debug build.** The release profile is built into the bench command for [[languages/03-rust/18-performance-and-zero-cost|lesson 18]]'s reason: unoptimised numbers measure the profile. `--release` first, conclusions second.
2. **Quoting one run as a law.** Chain against loop reversed direction across sessions of this very bench. A single reading's ordering is noise; the band and the held inequalities are the reportable results.
3. **Changing two things and crediting one.** Flag plus wrapper plus code shape would leave the gain unattributable. The pass changed the flag only, and says so.
## Common pitfalls and traps: continued
<!-- bite: bbcabaa3-06aa-4bcb-993e-f05cb94822ef -->

4. **Testing through private doors.** An integration test that reaches inside the crate proves nothing about the API the binary actually uses. `tests/report.rs` names only re-exports, on purpose.
5. **Optimising the unmeasured.** The clone pair says where the first suspicion belongs — allocations — and the shipped code was already on the borrow side of it. Fixing what was never slow is how programmes get slower.
6. **Forgetting the control run.** Without removing `-O2` again in scratch, the after band could be an afternoon effect. The handover spec makes the control a task, not an afterthought.

## Check your understanding
<!-- bite: 31fea167-2a91-47f7-9e73-4f5435803ca7 -->

Try each one before you open the answer.

1. <!-- q: exact id="0da93e2b" answer="14" accept="14|fourteen" -->
   The full suite after this lesson: $11$ unit, $2$ integration and $1$ doc test. Type the total passing count.

   <details><summary>Answer</summary>

   $14$. In steps: $11 + 2 = 13$, then $13 + 1 = 14$ — the three rings stacked by one `cargo test`.

   </details>

2. <!-- q: mcq id="c85a0017" -->
   The after run reads chain $692$ ns/op and loop $606$; other sessions of the same bench reversed the direction. The honest report is:
   - [ ] The loop is faster by about $5\%$
   - [x] Same band, direction unstable across sessions — no winner claimed from this pair
   - [ ] The chain is faster by about $5\%$

   <details><summary>Answer</summary>

   The band. Readings that reverse between sessions are noise around equal cost on this workload — naming either shape the winner would dress one afternoon's drift as a law.

   </details>

3. <!-- q: gap id="c07b4d18" answers="dead" accept="dead" -->
   Every timed result passes through `black_box` so the optimiser cannot delete the work as ___ code.

   <details><summary>Answer</summary>

   Dead. Without the barrier a discarded pure computation is deleted whole, and the bench would time an empty loop while printing a checksum of nothing.

   </details>

4. <!-- q: exact id="cf976b7a" answer="9462" accept="9462" -->
   The recorded after run reads clone-every-name at $9462$ ns/op. Type that reading.

   <details><summary>Answer</summary>

   $9462$ ns/op — against borrow-every-name at $248$ in the same run. The claim carried away is the held inequality, clone far above borrow in every run, not either constant.

   </details>

5. <!-- q: mcq id="746ff15f" -->
   Why does changing only the `-O2` flag license crediting the flag with the C total's fall from the $2301$ band to the $512$ band?
   - [ ] Because `-O2` is known to speed C up by about four times everywhere
   - [x] Because it was the single variable changed between the two bench runs — same bench programme, same totals asserted
   - [ ] Because the Rust side also changed, cancelling the difference

   <details><summary>Answer</summary>

   The experimental design, not the flag's reputation. One change between two runs of an identical harness is what attribution means; the control task in the handover — removing the flag again — is the same logic run backwards.

   </details>

6. <!-- q: open id="9cd3f3bd" -->
   In your own words: which numbers from this lesson's bench may be quoted as findings, and which must be reported only as bands or not at all? Name one of each.

   <details><summary>Answer</summary>

   Model answer: findings are the held inequalities — clone far above borrow in every run, the C side far above the Rust total in every run, and the before/after C bands keeping their order. Numbers that stay bands are the chain-versus-loop readings, whose direction reversed across sessions; a single session's $692$ against $606$ must never be quoted as either shape winning.

   </details>

## Check your understanding: worked problems
<!-- bite: f1c3cafe-c1a4-4f00-b450-42eff623b012 -->

1. <!-- q: exact id="aa572731" answer="2100" accept="2100" -->
   Salad costs $700$ a portion. An order asks for $3$ salads. Type the line total: $3 \times 700 = ?$.

   <details><summary>Answer</summary>

   $2100$. One multiplication: $3 \times 700 = 2100$.

   </details>

2. <!-- q: exact id="d682838b" answer="5300" accept="5300" -->
   Line totals: jollof $3000$, beans $900$, salad $1400$ for two. Type the combined total, one operation per line.

   <details><summary>Answer</summary>

   $5300$. First addition: $3000 + 900 = 3900$. Then the next: $3900 + 1400 = 5300$.

   </details>

3. <!-- q: exact id="b88c0d0a" answer="1227300" accept="1227300" -->
   The bench's price pattern is $1024$ values cycling $300, 600, \ldots, 2100$. Both the Rust sum and the C total asserted this value before timing. Type it.

   <details><summary>Answer</summary>

   $1227300$. It is the exact total both sides asserted equal — the same-dish check that licenses timing the pair at all.

   </details>

4. <!-- q: mcq id="df6a492d" -->
   Where does the suite's single doc test live?
   - [ ] In `core/tests/report.rs`, beside the integration tests
   - [x] In the doc comment on `total_via_c` in `ffi_pricing.rs`, run by `cargo test` like any other test
   - [ ] In the binary's `main.rs`, above `fn main`

   <details><summary>Answer</summary>

   On the function it documents. That is the doc-test contract from [[languages/03-rust/16-modules-cargo-and-testing|lesson 16]]: examples in documentation are compiled and run, so the printed example cannot rot into a lie.

   </details>

## Practice — independent task
<!-- bite: 46887f65-b6db-4b0a-b57a-cb7a5bee53a2 -->

In `billroom/`, under the handover spec above, without looking back at the printed assertions:

1. Add egusi at $1200$ to both price tables and extend the agreement assertions to cover the fifth dish; predict the assertion that fails if only one table gets it.
2. Add `5,egusi,2` to a copy of the sample, predicting its line total and both report totals before running the binary.
## Practice — independent task: continued
<!-- bite: fee9f1ec-f0f7-425c-895d-4303c0d6d4e3 -->

3. Run the bench three times and write the bands with verdicts in your own words, naming which pairs earned no winner.
4. In a scratch copy, remove `-O2` from `build.rs`, rerun the bench, and confirm the C side's band returns — then restore the flag.

**Done when** the five-dish agreement passes with the predicted failure seen first, the new order's totals match your prediction, three bench runs are recorded as bands with honest verdicts, and the control run has put the C side back in its before band under your own hands.

## Your project so far
<!-- bite: b4cef7b3-18c8-4a34-a9ee-ed7d21fc022a -->

The capstone is complete. `bill/` and `bill-experiments/` stand unchanged from [[languages/03-rust/18-performance-and-zero-cost|lesson 18]], and `billroom/` below is the finished programme: parser, threaded pricing, C total, atomic report, full test suite and measured bench, gathered from the whole `bill/` spine.

```text
bill/
├── Cargo.toml                  ← lesson 16: workspace root, members core and app, resolver 2
├── core/
│   ├── Cargo.toml              ← lesson 16: the bill-core library package
│   ├── src/
│   │   ├── lib.rs              ← lesson 16: crate docs, modules menu and pricing, total_of re-export
│   │   ├── menu.rs             ← lesson 17: dish_table! generates price_of and is_known from one table
│   │   └── pricing.rs          ← lesson 16: totals, pub(crate) tip helper, panicking price, five unit tests and a doc example
│   └── tests/
│       └── report.rs           ← lesson 16: two integration tests against the public API alone
└── app/
    ├── Cargo.toml              ← lesson 16: the bill binary package, path dependency on bill-core, report-line feature
    └── src/
        └── main.rs             ← lesson 16: thin binary printing the report, one line behind the feature flag
bill-experiments/                 ← lessons 02–18: every experiment file, unchanged by the capstone
billroom/
├── Cargo.toml                  ← capstone 1: workspace root, members core and app, resolver 2
├── orders.txt                  ← capstone 1: the sample input, one comment line and four orders
├── report.txt                  ← capstone 2: the written report, twin totals at 7000
├── core/
│   ├── Cargo.toml              ← capstone 1: the billroom-core library package, no dependencies
│   ├── build.rs                ← capstone 3: compiles bill_pricing.c with cc -fPIC -O2, archives and links it
│   ├── bill_pricing.c          ← capstone 2: bill_total and bill_price_for, lesson 15's library minus the doubling helper
│   ├── src/
│   │   ├── lib.rs              ← capstone 2: all five modules declared, pipeline re-exports
│   │   ├── menu.rs             ← capstone 1: dish_table! generates price_of and is_known, two unit tests
│   │   ├── orders.rs           ← capstone 1: parse_orders and parse_orders_file, BillroomError, three unit tests
│   │   ├── enrich.rs           ← capstone 2: scoped-thread pricing in file order, two unit tests
│   │   ├── ffi_pricing.rs      ← capstone 2: safe wrapper over the C calls, two unit tests and a doc example
│   │   └── report.rs           ← capstone 2: render_report and write_atomic, two unit tests
│   ├── tests/
│   │   └── report.rs           ← capstone 3: two integration tests against the public API alone
│   └── examples/
│       └── bench.rs            ← capstone 3: the measured pass, three pairs over asserted totals
└── app/
    ├── Cargo.toml              ← capstone 1: the billroom binary package, path dependency on billroom-core
    └── src/
        └── main.rs             ← capstone 2: parse, enrich, total in C, render, write, print
```

## Tradeoffs, limits and extensions
<!-- bite: 37eb3125-ec41-4897-a25a-8472b6c42eaf -->

The measurement's honest boundary is its workload: a $1024$-element pattern in cache, trivial calls, one machine, afternoons of drift. The bands travel as method, not as numbers — assert equal totals, time in release, change one variable, report held inequalities. The programme's own limits stand where earlier parts put them: the menu duplicated across the boundary and held by a test, no quoting in the orders format, threads where waiting work would argue for async, and an FFI total measured slower than the Rust sum it cross-checks — kept deliberately, because its job in this pipeline is agreement made visible, not speed bought at the boundary.

## Before moving on
<!-- bite: e1bd0800-549f-473f-9fcc-445d35ad2611 -->

`billroom/` is finished and measured: tickets in, priced in parallel, totalled in C and by Rust to the same $7000$, written atomically, proven by $14$ tests and timed by a bench whose claims are stated at exactly the strength its runs earned. The eighteen topic lessons taught the mechanisms one at a time on `bill/`; the capstone assembled them into a programme of your own to extend. What remains for a language subject is saying it all out loud under questioning.

**Next:** [[languages/03-rust/interview/index|Interview Prep]] — the answers said out loud, weighted toward ownership, traits and errors, and concurrency with `unsafe`. Then [[languages/projects|the languages projects list]] for what to build next in Rust.

## Related
<!-- bite: 3cbef1c3-6fde-4578-abe2-9fbab84977af -->
- [[languages/03-rust/18-performance-and-zero-cost|Performance and Zero-Cost Abstractions]] — the discipline this bench inherits
- [[languages/03-rust/16-modules-cargo-and-testing|Modules, Cargo and Testing]] — the three test rings
- [[languages/03-rust/interview/index|Rust interview prep]] — the questions this subject now drills
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 1f915e20-853b-4b8e-9f85-10846f7f6bf8 -->

- **Run-verified:** the complete final programme was built first in a scratch `billroom/` tree on the authoring machine with rustc and cargo 1.96.0 and run end to end before printing, then the printed programmes were extracted back out of the three capstone texts and rerun from the extracted tree. Extraction honesty: the $15$ printed files — the three manifests, `orders.txt`, the C source, both versions' successors `lib.rs`, `main.rs` and `build.rs` taken at their last printing, and every other printed source — are byte-identical to the scratch originals; the only scratch files absent from the extracted tree are the generated `Cargo.lock` and `report.txt`, which Cargo and the programme regenerate. From the extracted tree the suite passes $14$ and the binary prints the twin $7000$ totals with no temp file left behind. The full suite passed $14$: $11$ unit tests, $2$ integration tests, $1$ doc test. The bench ran before the optimisation with the C object built by capstone 2's flags (recorded run quoted: chain $541$, loop $500$, clone $8499$, borrow $164$, Rust total $38$, C total $2301$ ns/op, totals $1927200$, $4750$ and $1227300$ asserted equal first), and after adding only `-O2` to `build.rs` (recorded run quoted: chain $692$, loop $606$, clone $9462$, borrow $248$, Rust total $42$, C total $512$ ns/op; further runs read the C side between $512$ and $633$ ns/op after and $2300$ to $2321$ ns/op before). Chain against loop reversed direction across sessions of this bench, so no winner is claimed there; clone far above borrow and the C side far above the Rust total held in every run. The report's twin totals remained $7000$ throughout.
- **Level:** Intermediate → Advanced, as capstone part 3 of 3. **Covers:** the integration suite, the measured optimisation pass, and the handover spec. `[reference]` material, run-verified as above; the known gaps stand as the subject home page names them — no `no_std`, no WebAssembly, `serde` only passing — and this capstone claims none of them filled.
