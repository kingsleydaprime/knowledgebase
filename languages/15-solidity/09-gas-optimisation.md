---
id: 0c0c4180-447f-418e-9326-5801289089a8
---

# Gas Optimisation

**Gas optimisation is writing contracts so each run costs users less, and saving data permanently is by far the most expensive thing a contract does.**

## Before you start
<!-- bite: 418a8bd8-7e6d-473b-9d6d-5cd07e0244cd -->

You should have MamaTill v7 from [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|08 — Upgradeability and Proxies in Solidity]] — proxy-held funds, appended layout, locked logic — plus the storage costs and events from [[languages/15-solidity/03-storage-memory-calldata|03 — Storage, Memory and Calldata]] and [[languages/15-solidity/05-events-and-logs|05 — Events and Logs]].

After this lesson you will be able to:

1. Rank the quoted costs that matter, and say which single bucket dominates all others.
2. Apply packing, caching, calldata, immutables, custom errors, events and transient storage to MamaTill, in that order.
3. Replace a push-payment loop with pull payments, and name its three failure modes.
4. Measure before optimising, with snapshot-diff discipline in review — and refuse the tricks that trade safety for pennies.

## What gas optimisation is
<!-- bite: c113d852-af84-4bd4-b6df-b2c6c7514a2a -->

Every action on Ethereum carries a fee, paid by whoever triggers it, and the fee for keeping data permanently dwarfs every other charge in the schedule. Gas optimisation is the habit of writing contracts so users pay less for the same behaviour — mostly by touching that permanent storage less often. The numbers in this lesson are **quoted from the earlier notes, not measured here**: no chain ran, no profiler ran, and every figure is labelled quoted wherever it appears. What is computed here is the ordering of those quoted figures, the slot counts, and the modelled access counts — arithmetic on stated inputs, never a measurement claim.

## Think of it like this
<!-- bite: 7e9f4297-a08f-4cab-9d19-cc31f81554ad -->

Think of a market shop where every record kept in the back warehouse costs a trip across town, while counting coins on the counter costs almost nothing. Sensible shopkeepers learn fast: keep counters tallied on the premises, batch the warehouse trips, and never send a boy across town to fetch something only needed once.

**Where the analogy stops working.** Warehouse trips here are not merely slow — they are priced by a public fee schedule, charged to whoever pays for the run, and the records, once stored, burden every node that keeps the chain. A shopkeeper's laziness costs the shopkeeper; a contract's storage habit costs every user, forever.

## Where we stopped
<!-- bite: 569c43a4-e02d-401a-b62c-605a644d354a -->

`mama-till/src/MamaTillProxy.sol` fronts `MamaTill.sol` v7, with till-share deposits measured and events emitted. Nothing has been measured yet: the guard still writes storage on every guarded call, loop totals are still read the way [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] left them cached, and no ordering of costs has been written down. Step 1 quotes that ordering; Step 5 walks MamaTill against it.

## Terms used in this lesson
<!-- bite: 0de633a8-ef83-4d3a-8f1b-92e79e482b62 -->

1. **Gas**: The metered fee unit for execution. Every opcode, storage touch and byte of data is priced, and the caller pays the meter as the run proceeds.
2. **Storage slot cost**: The quoted price of permanent state — $20{,}000$ to create a slot, $2{,}900$ to update one, $2{,}100$ to read one cold. These figures are quoted, not measured here.
3. **Packing**: Declaring sub-$32$-byte variables adjacently so several share one slot. Free at compile time, worth a whole slot per avoided touch at runtime.
4. **Caching**: Reading a storage value once into a local, working in the local, and writing back once — hoisted out of loops wherever the loop would otherwise re-read and re-write per iteration.
## Terms used in this lesson: where values live
<!-- bite: e8dfcf35-28c0-40d9-9fa0-2bfbfe1e1ac3 -->

5. **Immutable and constant**: Values baked into bytecode rather than held in storage. Reading one costs about $3$ quoted gas instead of a $2{,}100$ quoted cold read.
6. **Transient storage**: Call-scoped storage that vanishes when the transaction ends. A reentrancy guard kept there costs about $200$ quoted gas on first use instead of about $20{,}000$ quoted for a slot.
7. **Unchecked arithmetic**: Arithmetic with compiler overflow checks removed, justified per use by a proven bound — loop counters incrementing below a length are the standard case.
8. **Pull over push**: Letting each recipient withdraw their own payment, instead of the contract pushing payments to many recipients in one caller-paid loop.

## Step 1: The one rule
<!-- bite: 38d22a7f-5ffa-425c-9564-f7a995772813 -->

**Storage dominates everything else.** Quoted from the earlier notes — not measured here: $20{,}000$ gas to create a slot, $2{,}900$ to update, $2{,}100$ to read cold — against $3$ for arithmetic and $3$ for a memory write.

```text
one SSTORE  ≈  6,600 arithmetic operations   (quoted schedule)
```

**So gas optimisation is almost entirely "touch storage less."** Optimising computation is, in nearly every case, a waste of your time and your reviewers'. The ranking is computed in the diagram script by sorting these quoted numbers; the numbers themselves are quoted throughout.

**Done when** you can recite the quoted ranking from slot creation down to arithmetic, and say which bucket every real win comes from.

## Step 2: The optimisations that actually matter
<!-- bite: 86f08c80-8f4c-4ae6-be58-df6f53b693e2 -->

Eight habits, in the order they pay. The first four are storage discipline; the next three change where values live at all; the last is the first one that should make you nervous. Each gets its own bite, and every figure stays labelled quoted — nothing in this lesson was profiled on a chain.

**Done when** you can list the eight in order before reading their bites.

## Step 2: The optimisations that actually matter: pack storage variables
<!-- bite: 0c61213c-5160-4357-a188-9c9dbbfdca18 -->

**1. Pack storage variables.** Free, mechanical, and worth $20{,}000$ quoted gas per slot avoided:

```solidity
// BAD — 3 slots
uint128 b;    // slot 0, half empty (nothing adjacent fits beside it)
uint256 a;    // slot 1
uint128 c;    // slot 2, half empty

// GOOD — 2 slots
uint256 a;    // slot 0
uint128 b;    // slot 1, bytes 0-15  ┐ packed
uint128 c;    // slot 1, bytes 16-31 ┘
```

Only variables **declared adjacently** pack. Reordering declarations costs nothing → [[web3/02-ethereum-and-the-evm/05-storage-layout-and-the-state-trie|storage layout]]. Worked example 1 computes both counts.

**Done when** you can regroup a declaration block so its small fields sit together, and say which slot each field lands in.

## Step 2: The optimisations that actually matter: cache reads, use calldata
<!-- bite: b0681d11-edcb-4cf7-bef2-c3669fac104c -->

**2. Cache storage reads in locals.** Covered in [[languages/15-solidity/03-storage-memory-calldata|storage/memory/calldata]] — hoist out of loops, write back once. Usually the largest single win in real code, because loops multiply every touch. Worked example 2 recounts MamaTill's loop in modelled accesses.

**3. Use `calldata` for external parameters.** Skips the copy to memory entirely. Free.

**Done when** you can rewrite a loop that re-reads a length and an accumulator per iteration into cached form, and say what remains per iteration.

## Step 2: The optimisations that actually matter: immutable and constant
<!-- bite: cc4af6d2-6216-4789-8b92-d7bcce97b8a5 -->

**4. `immutable` and `constant` are not storage.**

```solidity
address public immutable owner;    // set in constructor, baked into BYTECODE
uint256 public constant FEE = 30;  // baked in at compile time
```

Reading either costs about $3$ quoted gas instead of $2{,}100$ quoted. **`immutable` for anything set once at deployment is close to a free win**, and it's frequently missed. In an upgradeable deployment the once-at-deployment values are set by the initializer path instead — same baked-in reading, different writing moment.

**Done when** you can name one MamaTill value that belongs in bytecode instead of storage, and give the quoted saving per read.

## Step 2: The optimisations that actually matter: errors, events, transient guards
<!-- bite: ed757380-fa2b-4d65-8113-e4e8156c6722 -->

**5. Custom errors instead of strings.** `revert Unauthorized()` is four bytes; `require(x, "Unauthorized")` stores and returns a string. Saves deployment gas *and* runtime gas, quoted schedule either way.

**6. Events instead of storage** for data the contract never reads back → [[languages/15-solidity/05-events-and-logs|events]]. About $375$ quoted gas against $20{,}000$ quoted. A design decision, not a micro-optimisation.

**7. Transient storage for reentrancy guards.** `ReentrancyGuardTransient` costs about $200$ quoted gas instead of about $20{,}000$ quoted on first use. The guard flag is exactly the species of value transient storage exists for: needed mid-call, worthless after.

**Done when** you can assign each of the three to its mechanism — shorter failures, cheaper announcements, call-scoped locks.

## Step 2: The optimisations that actually matter: unchecked arithmetic
<!-- bite: a76f452e-94d9-444e-a13e-cca54f426383 -->

**8. `unchecked` for provably-safe arithmetic.** Loop counters, mainly:

```solidity
for (uint256 i; i < len;) {
    // ...
    unchecked { ++i; }        // i < len < 2^256, cannot overflow
}
```

About $30$ to $40$ quoted gas saved per iteration. Justify each use in a comment; **this is where cleverness starts costing safety.** The justification is always the same shape: name the bound, show the counter stays below it, and only then remove the check. An unjustified `unchecked` block is a bug waiting for its input.

**Done when** you can write the bound justification for a loop counter in one sentence, before removing any check.

## Step 3: The pull-over-push pattern — safety and gas together
<!-- bite: 64fd61e1-57f3-4fd8-ab64-1476b1dd87b7 -->

One pattern where the safe shape and the cheap shape are the same shape. The push version first, as a labelled fragment — written, not run:

**Done when** you can say who pays for a push loop, before seeing the pull version.

## Step 3: The pull-over-push pattern — safety and gas together: the push loop
<!-- bite: e95b14eb-2291-4033-a683-b39e77fe627a -->

```solidity
// BAD: loops over an unbounded array, sends ETH to arbitrary addresses
function payAll() external {
    for (uint256 i; i < recipients.length; i++) {
        recipients[i].call{value: owed[recipients[i]]}("");   // one reverting recipient
    }                                                        // blocks EVERYONE
}
```

**Done when** you can point at the loop line where one reverting recipient stops everyone.

## Step 3: The pull-over-push pattern — safety and gas together: the pull replacement
<!-- bite: fc322115-6fea-44bc-a106-23a6f603832b -->

```solidity
// GOOD: each recipient withdraws their own
function withdraw() external {
    uint256 amount = owed[msg.sender];
    owed[msg.sender] = 0;
    (bool ok,) = msg.sender.call{value: amount}("");
    require(ok);
}
```

The push version has **three** problems: it can exceed the block gas limit and become permanently uncallable; a single malicious recipient with a reverting `receive()` blocks all payments; and the caller pays everyone's gas. **This is a denial-of-service bug class, not just an inefficiency** → [[web3/04-smart-contract-security/index|security]]. Worked example 3 traces the middle recipient breaking the loop.

**Done when** you can name all three push failures, and say whose gas a pull withdrawal charges.

## Step 4: Measuring, which you should do before optimising
<!-- bite: 63662096-baf1-4035-8381-1fc22b1f6932 -->

Tooling spellings, as labelled fragments — nothing ran for this lesson:

```bash
forge test --gas-report          # per-function min/avg/max
forge snapshot                   # write gas usage to a file
forge snapshot --diff            # compare against it — PUT THIS IN CI
```

**`forge snapshot --diff` in CI is the practical answer**: you see the gas cost of every PR, so regressions surface at review time rather than after deployment. Until such a run exists for MamaTill, every number in this lesson stays quoted and every saving stays a prediction to be checked by that diff.

**Done when** you can say what the diff command proves that quoted figures cannot.

## Step 5: MamaTill's gas pass
<!-- bite: f0e445fc-8327-4f00-8e19-373ca8053b26 -->

Walk the till against Step 2's order, as a labelled fragment-plan — written, not run, no saving measured:

1. **Packing:** already done — slot $0$ packs the flag and the count, totals take whole slots. Nothing to regroup.
2. **Caching:** the history refresh keeps [[languages/15-solidity/03-storage-memory-calldata|lesson 03]]'s cached shape; worked example 2 recounts it.
3. **Calldata:** entry parameters already ride calldata where the language allows.
4. **Immutable:** the owner address, set once, belongs in bytecode; quoted saving per read worked in example 4.
5. **Transient guard:** the reentrancy flag moves to transient storage; quoted first-use saving also in example 4. Events and custom errors are already MamaTill's shape from [[languages/15-solidity/04-functions-modifiers-visibility|lesson 04]] and [[languages/15-solidity/05-events-and-logs|lesson 05]].

**Done when** your pass lists all five with a verdict each — already done, or change named — and no figure claimed as measured.

## Step 6: What not to do
<!-- bite: 75903361-737f-4687-818e-02cdcaad4e5c -->

**Assembly for small wins.** Yul bypasses every compiler safety check — no overflow checks, no type safety, no bounds checks. It is appropriate in a hot loop after profiling, written by someone who reads the Yellow Paper for fun, and reviewed accordingly. **It is not appropriate to save 200 gas in a function called once a day.**

**Removing checks.** Deleting a `require` to save $50$ quoted gas is how funds get stolen. Every removed validation must be justified by a proven invariant, in a comment.

**Done when** you can state the profiling condition under which assembly becomes discussable.

## Step 6: What not to do: deployment pennies and premature work
<!-- bite: 8a5d6300-6e76-4eba-8cb4-7bf44223103e -->

**Micro-optimising deployment.** You pay it once. Runtime cost, paid by every user forever, is where the actual money is.

**Optimising before it works.** Correctness, tests, then gas. Reversing that order produces fast contracts that lose money.

**Short-circuit ordering and `++i` vs `i++`** are real but tiny. Do them if free; don't contort code for them.

**Done when** you can say the order — correctness, tests, then gas — and why deployment pennies rank last.

## Step 7: The compiler settings that matter
<!-- bite: 9c3111d2-3e3a-42af-b81a-8612426b3ac7 -->

```toml
# foundry.toml
optimizer = true
optimizer_runs = 200      # low = smaller bytecode; high = cheaper runtime
via_ir = true             # better optimisation, slower compiles
```

**The optimizer-runs setting is a trade, not a quality dial**: it estimates how many times each function will be called over the contract's life. The fragment's $200$ favours deployment size; $1000000$ favours runtime cost for a heavily-used contract. Set it to what your contract actually is — MamaTill is called daily by many customers, which argues for the runtime end, to be confirmed by the snapshot diff rather than asserted here.

**Done when** you can say what the optimizer-runs setting estimates, and which end a daily-used till argues for.

## Worked example 1: three slots or two, counted
<!-- bite: eef31687-5ff3-43e4-ab21-042538815131 -->

Modelled packing, computed with [[languages/15-solidity/03-storage-memory-calldata|lesson 03]]'s rules and asserted in the diagram script. Fields: `b` ($16$ bytes), `a` ($32$ bytes), `c` ($16$ bytes).

1. Declared `b`, `a`, `c`: `b` takes slot $0$; `a` needs $32$ bytes and only $16$ remain, so it takes slot $1$; `c` needs $16$ and slot $1$ has none left, so it takes slot $2$. Total: $3$ slots.
2. Declared `a`, `b`, `c`: `a` takes slot $0$ whole; `b` and `c` share slot $1$, offsets $0$ and $16$. Total: $2$ slots.
3. Difference: one slot — quoted $20{,}000$ gas of creation avoided per deployment plus every cheaper touch thereafter, at zero runtime risk. The only cost was declaration order.

## Seeing the quoted ranking
<!-- bite: 8a954be5-fbfc-4a45-9a0f-d910afc533dc -->

The wins ranked by the quoted schedule — quoted, not measured, in title and text alike. Storage creation first by an order of magnitude; arithmetic last, nearly free by comparison.

![Gas wins ranked by the quoted schedule from the earlier notes quoted not measured in this lesson: creating a storage slot at 20000 first, then updating a slot at 2900 and reading cold at 2100, then a log at 375, a transient guard at 200, and arithmetic, memory writes and immutable reads at 3 each](images/sol-gas-ranking.svg)

## Worked example 2: the cached loop, recounted
<!-- bite: 2ff37ad6-1655-41bb-ace0-3ad5cc421425 -->

Modelled access counts for MamaTill's history refresh over $n = 100$ stored amounts — counts asserted in this course's diagram script since [[languages/15-solidity/03-storage-memory-calldata|lesson 03]], labelled counts, not gas.

1. Uncached: the length is read on every condition check, $101$ reads, and the storage accumulator is read and written each iteration, $100$ reads and $100$ writes.
2. Cached: one length read into a local, the running sum stays local, one accumulator write at the end.
3. Saving: $200$ fewer loads and $99$ fewer stores across the loop — every one of them a quoted-$2{,}100$-class cold read or a quoted-$2{,}900$-class update avoided, while the per-item reads stay either way.

No gas was measured in step 3; the counts are the computed part, the prices are quoted.

## Worked example 3: the middle recipient breaks the loop
<!-- bite: 07225638-4879-4cf6-8f5a-9414a4a7c348 -->

Modelled trace of Step 3's fragment with three recipients, the middle one's `receive` reverting:

1. Push loop pays recipient one: succeeds. Reaches recipient two: the send reverts, and with it the whole call — recipient one's payment unwinds too.
2. Every retry hits the same wall at the same recipient. Recipient three is unreachable through this path, however legitimate their credit.
3. Pull version: recipient two's own withdrawal fails alone. Recipients one and three withdraw successfully, each charged for their own call.

Safety and cost land together: the caller stops subsidising strangers, and no single address gains a veto over everyone else's money.

## Worked example 4: quoted differences, computed honestly
<!-- bite: 38cea621-0f0e-46aa-949b-ae13b5f74669 -->

Arithmetic on quoted figures — the subtraction is computed, the inputs are quoted-not-measured.

1. Immutable read versus cold storage read: $2100 - 3 = 2097$ quoted gas saved per read.
2. Transient guard first use versus creating a storage slot: $20000 - 200 = 19800$ quoted gas saved on first use.
3. Slot creation versus one arithmetic operation: $20000 - 3 = 19997$ quoted gas — the gap the ranking picture draws.

Each line is one subtraction on quoted inputs. Until a snapshot diff runs on MamaTill, these stay predictions with the word quoted attached.

## The Solidity in this lesson
<!-- bite: a9a9bf69-0bd0-47dc-a0de-efb3071996c6 -->

1. **Packing**: adjacent sub-$32$-byte declarations share slots; `uint128, uint256, uint128` costs $3$ slots where the regrouped order costs $2$.
2. **Caching and calldata**: hoist storage reads out of loops into locals with one write-back; external parameters ride `calldata` with no memory copy.
3. **Immutables**: `immutable` and `constant` values live in bytecode, read for about $3$ quoted gas against $2{,}100$ quoted cold.
4. **Failures and announcements**: custom errors debut at four bytes; events announce unread values for about $375$ quoted gas; transient storage holds call-scoped guards for about $200$ quoted on first use.
5. **Pull payments**: each creditor withdraws their own amount with effects first, replacing a caller-paid push loop that one reverting recipient can stop forever.

## Common pitfalls and traps
<!-- bite: 64f73614-ac63-4d43-9524-8b52b87ea807 -->

1. **Optimising arithmetic while storage bleeds.** A quoted $3$-gas operation cannot repay attention priced against a quoted $20{,}000$-gas slot.
2. **Pushing payments in a loop.** Unbounded, caller-paid, and stoppable forever by one reverting recipient.
3. **Removing checks for pennies.** Unsafe by the amount saved, every time; justify removals by proven invariants or keep the check.
4. **Hand assembly for daily-called code.** Profiling first, expertise second, review always — otherwise it trades compiler safety for noise.
5. **Tuning deployment size over runtime cost.** Paid once either way; runtime is paid by every user forever.
6. **Quoting figures as measurements.** Everything here is quoted-not-measured until a snapshot diff on the real contract says otherwise.
7. **Setting the optimizer-runs dial by fashion.** It estimates lifetime calls; set it to the contract's actual calling pattern.

## Check your understanding
<!-- bite: 3941805a-9329-4c20-aaad-0e9c4e83d15c -->

Try each one before you open the answer.

1. <!-- q: mcq id="25d8e4cc" -->
   Which bucket dominates the quoted schedule?
   - [x] Storage — creating a slot is quoted at $20{,}000$ against $3$ for arithmetic
   - [ ] Arithmetic — millions of operations per call
   - [ ] Memory writes — quadratic expansion

   <details><summary>Answer</summary>

   Storage, by an order of magnitude. Nearly every real win is touching storage fewer times; computation optimisations are rounding error on the quoted schedule.

   </details>

2. <!-- q: exact id="3c6a7270" answer="2" -->
   The regrouped declaration `uint256 a; uint128 b; uint128 c;` — type its total slot count.

   <details><summary>Answer</summary>

   $2$. `a` takes slot $0$ whole; `b` and `c` share slot $1$ at offsets $0$ and $16$.

   </details>

3. <!-- q: gap id="2cf727de" answers="cached" -->
   Hoisting a storage read out of a loop into a local is called ___ storage reading.

   <details><summary>Answer</summary>

   Cached. One read in, local working, one write back — the largest single win in loop-heavy code on the quoted schedule.

   </details>

4. <!-- q: mcq id="cb5de7a1" -->
   Why does an `immutable` read undercut a cold storage read?
   - [ ] It reads a cheaper slot
   - [x] The value is baked into bytecode; no storage is touched at all
   - [ ] It is answered from memory instead

   <details><summary>Answer</summary>

   No slot is involved. Immutables and constants live in the deployed bytecode, so a read costs about $3$ quoted gas against $2{,}100$ quoted for a cold slot.

   </details>

5. <!-- q: open id="0e2c3cb2" -->
   A teammate proposes removing a balance check to save gas in `withdraw`. What must accompany any such removal?

   <details><summary>Answer</summary>

   Model answer: a proven invariant, stated in a comment, showing the check can never fail — plus the snapshot diff proving the saving is real. Deleting validation for quoted pennies without the invariant is how funds get stolen.

   </details>

6. <!-- q: open id="7d2223cd" -->
   Why does the push-payment loop fail even when every recipient is honest?

   <details><summary>Answer</summary>

   Model answer: the loop is unbounded, so enough honest recipients can still exceed the block gas limit and brick the function; and the single caller pays everyone's gas for the attempt. Honesty removes the veto, not the ceiling or the subsidy.

   </details>

## Check your understanding: worked problems
<!-- bite: b0537144-0cca-4d74-9f82-1d279a06376b -->

1. <!-- q: exact id="a42a4e09" answer="3" -->
   Declarations in order: `uint64 x; uint64 y; uint256 big; uint64 z;` ($8$, $8$, $32$, $8$ bytes). Type the total slot count.

   <details><summary>Answer</summary>

   $3$. `x` and `y` share slot $0$ at offsets $0$ and $8$; `big` takes slot $1$ whole; `z` no longer fits beside the small pair, taking slot $2$.

   </details>

2. <!-- q: exact id="33ceff3e" answer="19997" -->
   Quoted schedule: slot creation $20000$, immutable read $3$. Type the quoted difference, creation minus read.

   <details><summary>Answer</summary>

   $19997$. $20000 - 3 = 19997$ — arithmetic on quoted inputs, not a measurement.

   </details>

3. <!-- q: exact id="1a2cfcb1" answer="19800" -->
   Quoted schedule: a transient guard's first use $200$ against creating a slot at $20000$. Type the quoted saving on first use.

   <details><summary>Answer</summary>

   $19800$. $20000 - 200 = 19800$ — one subtraction on quoted figures.

   </details>

4. <!-- q: open id="2af3a21c" -->
   A payout loop over $200$ honest recipients exceeds the block gas limit mid-loop in the push design. State the redesign and its two gains, without quoting any gas figure as measured.

   <details><summary>Answer</summary>

   Model answer: switch to pull payments — each recipient withdraws their own credit with effects first. The loop ceiling disappears because no single call carries everyone's cost, and no one recipient can veto the rest; all figures remain quoted until a snapshot diff measures them.

   </details>

## Practice — independent task
<!-- bite: 71f5db9c-03f6-4532-a22b-3e7da626072b -->

1. Write MamaTill's gas pass as a checklist fragment in the file comments: the five Step 5 verdicts, each naming the quoted figure it rests on and the words quoted-not-measured beside it.
2. Regroup one declaration block of your own design so its small fields pack, and annotate each field's slot and offset. Then write the push-to-pull rewrite for a three-recipient payout in your own variable names.

**Done when** the checklist carries five verdicts with quoted labels intact, the regrouped block's slots sum correctly in your annotation, and the pull version zeroes before it sends.

## Your project so far
<!-- bite: ad74afb1-7258-4ef9-92db-ccf58b7d224c -->

```text
mama-till/
├── src/MamaTill.sol    ← lesson 06: v5 with inherited owner, pause and guard roles; written, not run
├── src/TillShare.sol   ← lesson 07: till-share deposit fragment with measured-delta crediting; written, not run
└── src/MamaTillProxy.sol ← lesson 09: v8 proxy front with gas-pass plan — immutable owner, transient guard, cached loop; written, not run, savings quoted
```

## Tradeoffs, limits and extensions
<!-- bite: 0b5691c1-8eda-48ea-b0ff-9d9694d6f559 -->

**Gas optimisation is state-access optimisation.** Every genuinely large win — packing, caching, `immutable`, events-over-storage, pull-over-push — is about touching storage fewer times. Everything else is rounding error, and the assembly-level tricks trade a real safety property for an amount of gas that rarely justifies the review burden. The discipline that keeps the trade honest is measurement order: correctness, tests, snapshot-diff in review, and only then the clever parts — with every quoted figure labelled until a diff on the real contract promotes it.

## Before moving on
<!-- bite: b8970907-e977-479d-aa23-b15a4ca630ce -->

The till's costs are now ordered and its pass planned, every saving still honestly quoted rather than measured. One discipline remains before the capstone: proving, with generated inputs and sequence attacks, that the optimised till still behaves — because a fast contract that loses money is only a faster loss.

**Next:** [[languages/15-solidity/10-testing-and-tooling|10 — Testing and Tooling]]. Unit cases, generated inputs, invariants over sequences, and why sampling beats guessing here.

## Related
<!-- bite: 7e8237b6-f355-4ee2-be33-9b8ccffeef73 -->
- [[web3/02-ethereum-and-the-evm/03-gas-and-fees|gas and fees]] — where the numbers come from
- [[languages/15-solidity/03-storage-memory-calldata|storage, memory, calldata]]
- [[languages/15-solidity/10-testing-and-tooling|testing and tooling]] — measuring it
- [[computer-architecture/13-performance|performance method]] — measure first, generally

## About this lesson
<!-- bite: d9f07942-8e3a-4fc5-9df6-9ae6128af991 -->

- **Written, not run; gas quoted, counts computed:** no compiler, profiler or EVM was available for this batch, so every fragment here is written-not-run and every gas figure is quoted from the earlier notes, not measured here. What was computed in `scripts/diagrams/solidity_course.py` is the ordering of those quoted figures, the packing slot counts ($3$ versus $2$ for the lesson fragment), the modelled loop access counts inherited from the batch-1 block, and the subtraction differences between quoted inputs — each labelled accordingly wherever it appears. Foundry snapshot spellings are labelled fragments; nothing was executed.
- **Level:** Intermediate. The optimisations that are worth doing, in order, and the ones that trade safety for pennies.

*Source: [reference] — Aug 2026.*
