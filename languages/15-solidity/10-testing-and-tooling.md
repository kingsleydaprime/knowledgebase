---
id: b9fcc944-8131-4c8f-bc17-cd111ed88ceb
---

# Testing and Tooling

**Testing here means proving a contract's behaviour before deployment, with tools that generate hostile inputs because deployed code holding money cannot be patched.**

## Before you start
<!-- bite: a5e149c1-3568-4e73-8704-ef7b2a232296 -->

You should have MamaTill v8 from [[languages/15-solidity/09-gas-optimisation|09 — Gas Optimisation]] — proxy front, measured deposits, quoted-not-measured savings — ready to be specified as a test suite, fragments and all.

After this lesson you will be able to:

1. Specify MamaTill's unit suite: setup, funded actors, happy paths and revert cases.
2. Convert a round-trip unit test into a fuzz test, and say which inputs it samples.
3. State solvency as an invariant, and show a broken variant the invariant catches mid-sequence.
4. Choose fork-pinned integration tests and static analysis for the gaps units cannot reach.

## What testing and tooling are
<!-- bite: 2637665c-52b0-4cdd-940d-e8bfb69d7045 -->

A normal app can be fixed with an update; a deployed contract holding funds cannot be patched, rolled back or quietly repaired. Testing here therefore means checking behaviour *before* anything goes live, with tooling built to attack the contract the way a motivated stranger will: generated amounts at the boundaries, generated sequences of calls, and real neighbouring contracts instead of polite mocks. The spellings below are Foundry's, presented as labelled fragments — **no test ran for this lesson**, because no toolchain exists on this machine to run one. What is modelled instead is the suite MamaTill needs, trace by trace.

## Think of it like this
<!-- bite: ae52971d-5344-4996-a6f0-4f5cc5614e73 -->

Think of crash-testing a prototype car. Engineers do not prove safety by driving gently round the block once; they ram it, roll it and drop weights on it, on purpose, before any stranger is allowed near one. The expensive damage happens in the lab, where it is cheap and informative.

**Where the analogy stops working.** A crashed prototype can be rebuilt for the next test. Deployed contract code is the one copy strangers can attack with real funds attached — so the lab work here is not a courtesy stage, it is the only stage where mistakes are free. And unlike the test track, the attackers adapt: they read the published code and probe exactly the cases the builders never imagined.

## Where we stopped
<!-- bite: 2bd2945a-46a9-4d80-a7fa-b9ca486ac931 -->

`mama-till/src/MamaTillProxy.sol` fronts v8 with `TillShare.sol` deposits measured and the gas pass planned — and not one test specified anywhere. Every behaviour so far rests on reading the fragments carefully. Step 2 specifies the suite's skeleton, Steps 3 and 4 grow teeth, and worked examples model the traces the suite must reproduce.

## Terms used in this lesson
<!-- bite: 64365eda-a570-4619-8261-6d762991734f -->

1. **Unit test**: One specified behaviour checked in isolation — deposit, then assert the credited balance. Fast, legible, and blind to everything the author did not imagine.
2. **Fuzz test**: A test whose input is generated across a declared range rather than hand-picked, so boundaries and odd values are sampled without enumeration.
3. **Invariant**: A property that must hold after *every* call in *any* sequence — solvency, monotonic totals, no negative credit. Checked continuously, not once.
4. **Fork test**: A test run against a pinned copy of live chain state, so real neighbouring contracts — including their non-compliant behaviour — are the counterparties, not mocks.
5. **Cheatcode**: A test-only instruction that scripts the chain for the test: funding an actor, impersonating a caller, freezing time, expecting a revert.
6. **Static analysis**: Scanning code without running it for known-dangerous shapes — reentrancy patterns, unchecked returns, shadowed variables — before any test executes.

## Step 1: Why testing is different here
<!-- bite: e4cbba37-8b6b-4f60-997e-8f72418807b3 -->

You cannot patch. You cannot roll back. Your code is public and holds money, and someone is paid to find your bug. **The testing bar is closer to avionics than to web development** — and the tooling has evolved to match, which is genuinely one of the field's better outcomes. Everything after this bite is that bar, itemised for MamaTill.

**Done when** you can give the three reasons the bar sits where it does, in three sentences.

## Step 2: Foundry — the default
<!-- bite: e8137616-c12c-4714-bc59-2a57154bd051 -->

Tests are written **in Solidity**, run in a native EVM, and are fast enough to run on every save. MamaTill's skeleton, as a labelled fragment — written, not run:

```solidity
import {Test} from "forge-std/Test.sol";

contract MamaTillTest is Test {
    MamaTill till;
    address alice = makeAddr("alice");

    function setUp() public {              // runs before EVERY test
        till = new MamaTill();
        vm.deal(alice, 10 ether);          // give alice a balance
    }

    function test_Collect() public {
        vm.prank(alice);                   // next call comes FROM alice
        till.collect{value: 1 ether}();
        assertEq(till.balances(alice), 1 ether);
    }
```

The revert case belongs beside it — the next bite continues the same contract.

## Step 2: Foundry — the default: the revert case
<!-- bite: 022e7583-49cb-4523-8e72-9eaaa1b64b90 -->

```solidity
    function test_RevertWhen_Overdrawn() public {
        vm.prank(alice);
        vm.expectRevert(abi.encodeWithSelector(
            MamaTill.InsufficientBalance.selector, 1 ether, 0));
        till.withdraw(1 ether);
    }
}
```

Prank the unfunded path, expect the named error, then call `withdraw` overdrawn — the exact shape Step 3 generalises. Cheatcodes and run commands follow in their own bites.

**Done when** your skeleton shows setup funding a named actor, one happy path asserted, and the revert case sketched beside it.

## Step 2: Foundry — the default: the cheatcodes worth memorising
<!-- bite: 79d1e7b2-b8a7-4390-a9c9-26f31e64e536 -->

```solidity
vm.prank(addr)              // next call's msg.sender
vm.startPrank(addr)         // ...until stopPrank
vm.deal(addr, amount)       // set ETH balance
vm.warp(timestamp)          // set block.timestamp
vm.roll(blockNumber)        // set block.number
vm.expectRevert(...)        // assert the next call reverts
vm.expectEmit(...)          // assert an event was emitted
vm.mockCall(...)            // stub an external contract
vm.snapshot() / revertTo()  // save and restore chain state
deal(token, to, amount)     // give an ERC-20 balance (forge-std helper)
```

Each line scripts one piece of environment the test needs controlled — sender, funds, clock, failure, observation — so the behaviour under test is the only uncontrolled variable left.

**Done when** you can match each cheatcode above to the environment piece it controls.

## Step 2: Foundry — the default: running it, as fragments
<!-- bite: e94a7a15-4cfa-409f-a9bb-ae42a6f1cac5 -->

```bash
forge test -vvv          # traces for failing tests. -vvvv for all
forge coverage
forge fmt
forge test --gas-report
```

Labelled fragments, all of them: **nothing ran for this lesson**, so these spellings are the shapes to type when a toolchain exists, not results obtained here. What they would produce — traces, coverage, formatted source, per-function gas — is exactly the evidence Step 4's workflow demands before deployment.

**Done when** you can say what each command would show, and why none of its output may be claimed from this lesson.

## Step 3: Fuzzing — the default, not an extra
<!-- bite: 6c12ae9e-f3e7-4f8f-9f34-8591af8b3b4c -->

Declare a parameter and the tooling generates hundreds of random inputs automatically. MamaTill's round trip, as a labelled fragment:

```solidity
function testFuzz_CollectThenWithdraw(uint96 amount) public {
    vm.assume(amount > 0);
    vm.deal(alice, amount);

    vm.startPrank(alice);
    till.collect{value: amount}();
    till.withdraw(amount);
    vm.stopPrank();

    assertEq(alice.balance, amount);       // round-trips exactly, for ANY amount
}
```

**This costs one line and finds edge cases you would never enumerate** — zero, one wei, the `uint96` maximum, boundary values around your comparisons.

**Done when** you can point at the generated parameter and say what range produces.

## Step 3: Fuzzing — the default, not an extra: sampling over choosing
<!-- bite: 40023cd8-2430-4271-9f22-1033b663d5bf -->

`uint96` rather than `uint256` keeps values in a realistic range; `vm.assume` discards inputs that don't apply. **Write fuzz tests by default.** In this domain a unit test with three hand-picked values is the weaker choice. Worked example 1 models the round trip over the sampled boundaries.

**Done when** you can convert any MamaTill unit test into fuzz form, and name the assumption that keeps its inputs applicable.

## Step 4: Invariant testing — the technique that finds real bugs
<!-- bite: 0bf1e150-8a2c-476b-a9b3-34db993ab390 -->

State a property that must hold **no matter what sequence of calls anyone makes**, and let the fuzzer attack it. MamaTill's solvency invariant, as a labelled fragment:

```solidity
function invariant_SolvencyHolds() public view {
    assertEq(address(till).balance,
             till.totalCollected() - till.totalWithdrawn());
}
```

The tooling generates random sequences of calls against your contract and checks the invariant after each. **This is the closest practical thing to a proof**, and it's the technique that catches the multi-step exploits that unit tests structurally cannot — the ones where each individual call is fine and the combination isn't.

**Good invariants to reach for:** total supply equals the sum of balances; the contract is always solvent; no user can withdraw more than they deposited; a monotonic value never decreases. If you write one test beyond the happy path, make it this. Worked examples 2 and 3 model a passing sequence and a caught break.

**Done when** you can state MamaTill's solvency invariant in words, and name its two totals.

## Step 5: Fork testing
<!-- bite: a35961c0-8212-4fb4-9715-a227734f47a4 -->

Run against real mainnet state, as a labelled fragment — written, not run, and requiring a data-source address supplied through the environment at run time:

```solidity
function setUp() public {
    vm.createSelectFork(vm.envString("MAINNET_RPC"), 19_000_000);
}
```

Now you can test against **the actual USDT contract, the actual Uniswap pool, the actual oracle** — including all their non-compliant behaviour. Any protocol integrating with existing contracts should fork-test, because the mock you wrote behaves better than the real thing does → [[web3/03-smart-contracts/02-token-standards|token standards]].

Pin the block number: unpinned fork tests are non-deterministic and will fail randomly in CI. Worked example 4 traces the drift.

**Done when** you can say what pinning buys, and what an unpinned run guarantees instead.

## Step 6: Static analysis
<!-- bite: d23408d4-a223-4618-a56c-750a62880c8a -->

```bash
slither .                    # the standard. Fast, high signal, some noise
aderyn                       # Rust-based, newer, good output
```

Labelled fragments again — **run Slither in CI** when a toolchain exists. It catches reentrancy, uninitialised storage, unchecked return values, and shadowed variables essentially for free. Triage the false positives once and suppress them with comments.

**Formal verification** — Certora, Halmos, and the SMTChecker built into solc — proves properties over all inputs rather than sampling. Expensive in effort, appropriate for high-value core logic, and worth knowing exists.

**Done when** you can separate scanning, sampling and proving into three sentences, cheapest first.

## Step 7: The rest of the toolchain
<!-- bite: 4066c79c-685a-4d48-80dd-ddaf66fef5be -->

| Tool | For |
|---|---|
| **Foundry** | Testing, scripting, deployment. The default |
| **Hardhat** | JS/TS ecosystem, complex deploy pipelines, existing JS test suites |
| **Anvil** | Local node (ships with Foundry). `anvil --fork-url $RPC` for a mainnet fork |
| **Cast** | CLI for chain interaction: `cast call`, `cast send`, `cast storage`, `cast 4byte` |
| **Tenderly** | Transaction simulation and debugging on live chains. Excellent for post-mortems |
| **Etherscan** | Verify source so users can read what they're calling. **Do this on every deployment** |

**Foundry vs Hardhat:** use Foundry unless you have a specific reason — Solidity tests remove a language boundary, fuzzing and invariants are first-class, and it's dramatically faster. Hardhat wins when your deployment pipeline is already TypeScript, and the two coexist in one repo without difficulty.

**Done when** you can pick between the two by the reason each exists, not by habit.

## Step 8: A workflow that works
<!-- bite: 7f6de14a-01e4-4d89-9cbc-2d19a8c65fbd -->

```text
1. forge init, write the contract
2. Write unit tests for the happy path
3. Convert them to fuzz tests — nearly free
4. Write 2-3 invariants and let them run long
5. forge coverage — aim high, and read what's uncovered rather than chasing the number
6. slither . — triage everything
7. Fork-test against real integrations
8. forge snapshot --diff in CI, so gas regressions surface at review
9. Deploy to a testnet. Use it yourself. Break it
10. Get audited before it holds real value
```

Run against MamaTill this order is the deployment gate: no step skipped because a unit test passed early, and step 8 ties straight back to the quoted figures of the previous lesson — the diff is where quoted becomes measured.

**Done when** you can recite the gate in order and say which step promotes quoted gas to measured gas.

## Worked example 1: the round trip at the boundaries
<!-- bite: 3f84fc97-0c4d-4c5b-ad97-6cbd092c5bfa -->

Modelled computation — Python dicts standing in for balances, asserted in the diagram script; no fuzz run happened. Sampled amounts: $0$, $1$, $250$, and $2^{96} - 1$, the `uint96` maximum the fragment names.

1. Deposit $x$, credited balance $x$. Withdraw $x$: balance returns to $0$ — one subtraction per amount.
2. Repeat for each sample: $0 - 0 = 0$, $1 - 1 = 0$, $250 - 250 = 0$, and the maximum minus itself $= 0$.
3. The actor's funds are restored exactly in every case — the fragment's assertion shape — including the endpoints a hand-picked suite would never both include.

Four cases, one property. A unit suite proves the cases its author imagined; the fuzz form proves the interval between them.

## Seeing the harness shape
<!-- bite: bd325ced-426f-48bc-97ec-83843be53453 -->

The suite as layers — many cheap unit cases at the base, generated fuzz inputs above them, few long invariant sequences over them, fork and static checks around the whole. Foundry spellings in the lesson are labelled fragments; the traces here are modelled.

![Test harness shape for MamaTill modelled in Python for this lesson: many unit cases at the base, generated fuzz inputs including 0, 1 and the uint96 maximum above them, a few long invariant sequences checked after every call, and fork testing plus static analysis around the whole](images/sol-test-pyramid.svg)

## Worked example 2: solvency through a call sequence
<!-- bite: 529a2c78-8f9a-4500-a50f-ddcac4903524 -->

Modelled handler sequence, asserted step by step in the diagram script. Credits start empty; totals collected $300$ in, $140$ out across the sequence.

1. Collect $250$ for Ada: credits sum $250$; collected minus withdrawn $250 - 0 = 250$. Equal.
2. Collect $40$ for Ben: sum $290$; balance side $290 - 0 = 290$. Equal.
3. Withdraw $100$ for Ada: sum $190$; $290 - 100 = 190$. Equal, and no credit negative.
4. Collect $10$ for Ada, withdraw $40$ for Ben: final credits Ada $160$, Ben $0$; $300 - 140 = 160$. Equal at every step, which is the invariant's whole demand.

Each individual call was ordinary. The invariant's teeth show only across the sequence — step 3 of the next example breaks it.

## Worked example 3: the break the invariant catches
<!-- bite: 7df7dc1a-f7f4-4900-a8f5-ed2658a85f1f -->

Modelled failure, same machinery with one guard removed:

1. Ben's credit stands at $40$. A broken withdrawal path allows $41$ out — the modelled overdraw, $40 - 41 = -1$.
2. The non-negative half of the invariant fails immediately: a credit of $-1$ cannot occur in a solvent till, so the sequence is flagged at that call, not at some later audit.
3. Restore the guard — check effects before the send, exactly as the till already does — and the same sequence reverts at the overdraw instead of corrupting the books.

Unit tests ask "did this call work?" The invariant asks "can the books still be true?" — the second question catches the combination exploits.

## Worked example 4: pinned fork versus drifting fork
<!-- bite: 70691cc2-f2ab-42d8-8d38-9b0fe88c6f1f -->

Modelled determinism trace, no fork run for this lesson:

1. **Pinned at block $19{,}000{,}000$:** every run resurrects identical chain state. Real USDT, real pool, real oracle — same bytes every time, so a passing run means the same thing on rerun.
2. **Unpinned:** each run reads whatever live state exists that day. A token behaviour that changes between runs — a fee adjusted, a pool rebalanced — changes the test's premise silently.
3. **The failure shape:** yesterday's green turns red with no code change in the repository, or worse, yesterday's red turns green and ships. Pinning moves that nondeterminism out of the gate.

Mocks behave better than the real contracts; unpinned reals behave differently every day. Pinned reals are the middle worth paying for.

## The Solidity in this lesson
<!-- bite: ef98f2a3-54ed-4cf9-b317-eea21a935ca8 -->

1. **`setUp` and actors**: a fresh deployment and a funded, named caller before every case — `makeAddr`, `vm.deal`, `vm.prank` scripting sender and funds.
2. **Assertions of outcome**: `assertEq` on balances and events via `vm.expectEmit`, failures via `vm.expectRevert` with the named custom error's selector.
3. **Fuzz form**: a typed parameter plus `vm.assume` guards generates the input range; `uint96` bounds amounts to a realistic interval including both endpoints.
4. **Invariant form**: handler-driven random sequences with the solvency equality checked after every call — collected minus withdrawn equals the sum of credits, never negative.
5. **Fork pin**: `createSelectFork` at a fixed block number against a data source named by environment — real counterparties, deterministic state.

## Common pitfalls and traps
<!-- bite: 734a98a6-deff-45a9-ad5a-1d20956d591c -->

1. **Treating hand-picked unit cases as proof.** They verify the author's imagination; attackers monetise everything outside it.
2. **Skipping the fuzz conversion.** One parameter declaration is the whole cost — refusing it is choosing weaker evidence for no saving.
3. **Asserting single calls instead of sequences.** Multi-step exploits are fine call by call and fatal in combination; only invariants see them.
4. **Fork-testing unpinned.** Nondeterministic gates train teams to ignore red, which is worse than no gate.
5. **Trusting polite mocks for real integrations.** The mock omits exactly the non-compliant behaviour the integration must survive.
6. **Chasing a coverage number.** Read what is uncovered; a percentage is a prompt for questions, not a result.
7. **Claiming fragment output as run output.** Nothing here ran; spellings awaiting a toolchain are plans, and plans labelled as results are how untested tills ship.

## Check your understanding
<!-- bite: a22ad16d-19f0-4188-9551-777f471dc0ed -->

Try each one before you open the answer.

1. <!-- q: mcq id="80bbef7f" -->
   Why is fuzzing the default rather than an extra in this domain?
   - [ ] It runs faster than unit tests
   - [x] It samples the inputs and boundaries the author never imagined, at near-zero extra cost
   - [ ] It replaces the need for any invariant

   <details><summary>Answer</summary>

   Sampling breadth. One typed parameter generates hundreds of inputs including endpoints; an attacker is paid to find the unimagined case, so the suite must generate cases the author did not choose.

   </details>

2. <!-- q: exact id="d6e60d1b" answer="160" -->
   A till collected $300$ in total and paid out $140$. Type the balance the solvency invariant expects the contract to hold.

   <details><summary>Answer</summary>

   $160$. $300 - 140 = 160$ — the modelled sequence's residual, credits Ada $160$ and Ben $0$ summing to the same figure.

   </details>

3. <!-- q: gap id="8d3719bd" answers="invariant" -->
   A property that must hold after every call in any sequence is an ___.

   <details><summary>Answer</summary>

   Invariant. Checked continuously across generated sequences, it catches combination failures that single-call tests structurally miss.

   </details>

4. <!-- q: mcq id="988d439a" -->
   What does pinning a fork test to block $19{,}000{,}000$ buy?
   - [ ] Faster execution than a local chain
   - [x] Identical starting state on every run, including real counterparty behaviour
   - [ ] Immunity from needing assertions

   <details><summary>Answer</summary>

   Determinism with real contracts. The same state every run makes pass and fail mean the same thing each time; unpinned runs drift with live state.

   </details>

5. <!-- q: open id="4efbe3f2" -->
   What environment does `vm.prank(alice)` control, and what does it deliberately not control?

   <details><summary>Answer</summary>

   Model answer: it makes the next call's `msg.sender` be alice, scripting the caller. It does not fund alice, move time, or change balances — those are `vm.deal`, `vm.warp` and the calls under test, each scripted separately so the behaviour under test stays the only uncontrolled variable.

   </details>

6. <!-- q: open id="21d64051" -->
   Separate static analysis, fuzz sampling and formal verification by what each guarantees.

   <details><summary>Answer</summary>

   Model answer: static analysis scans shapes without running code and guarantees nothing about behaviour; fuzzing and invariants sample generated inputs and sequences for counterexamples; formal verification proves a property over all inputs, at the highest effort. Sampling finds bugs that exist; only proof excludes the rest.

   </details>

## Check your understanding: worked problems
<!-- bite: 1ba0b1e2-7d12-436e-b75a-1ceafefcb1d2 -->

1. <!-- q: exact id="c3281ea1" answer="290" -->
   A till collected $400$ from one customer and $60$ from another, then paid out $170$. Type the expected contract balance under the solvency invariant.

   <details><summary>Answer</summary>

   $290$. Collected $400 + 60 = 460$; $460 - 170 = 290$ held, matching the sum of remaining credits.

   </details>

2. <!-- q: exact id="8a11901e" answer="150" -->
   One customer collects $310$, collects $90$ more, then withdraws $250$. Type their remaining credit.

   <details><summary>Answer</summary>

   $150$. $310 + 90 = 400$; $400 - 250 = 150$.

   </details>

3. <!-- q: exact id="1f540dad" answer="-1" -->
   A customer with credit $40$ attempts to withdraw $41$ through a broken path. Type the resulting (impossible) credit.

   <details><summary>Answer</summary>

   $-1$. $40 - 41 = -1$ — the modelled break, exactly where the invariant's non-negative half fails.

   </details>

4. <!-- q: open id="5df0f5bb" -->
   State MamaTill's solvency invariant in words, name the sequence step at which a $41$-against-$40$ overdraw breaks it, and name the guard that restores it.

   <details><summary>Answer</summary>

   Model answer: contract balance always equals total collected minus total withdrawn, equivalently the sum of credits, with no credit negative. The overdraw breaks it at the withdrawal call itself, driving a credit to $-1$; the restore is the check-before-send guard on the withdrawal path, reverting the overdraw instead of booking it.

   </details>

## Practice — independent task
<!-- bite: 28491294-d79b-49bd-8bf0-e9e2b9a4cfc0 -->

1. Write MamaTill's suite spec as a labelled fragment file: `setUp` with a funded actor, three named unit cases (happy collect, overdraw revert, paused revert), one fuzz round trip, and two invariants (solvency equality, monotonic totals).
2. Add the fork-pinned setup line with its block number, and a comment naming which real counterparty behaviour it exists to expose. Beside the suite, write which workflow step promotes each quoted gas figure from the previous lesson to measured.

**Done when** the spec shows all five required pieces by name, the fork line carries a fixed block number, and every command spelling is labelled a fragment rather than a result.

## Your project so far
<!-- bite: faaa9a95-31c0-4178-996c-5391f4d857a4 -->

```text
mama-till/
├── src/MamaTill.sol    ← lesson 06: v5 with inherited owner, pause and guard roles; written, not run
├── src/TillShare.sol   ← lesson 07: till-share deposit fragment with measured-delta crediting; written, not run
├── src/MamaTillProxy.sol ← lesson 09: v8 proxy front with gas-pass plan; written, not run, savings quoted
└── test/MamaTill.t.sol ← lesson 10: suite spec — units, fuzz round trip, solvency invariants, pinned fork; written, not run
```

## Tradeoffs, limits and extensions
<!-- bite: 71b58955-e87e-492a-9407-5a22d8a48f46 -->

**Fuzzing and invariant testing are the baseline in this domain, not advanced practice.** A hand-written unit test verifies the case you imagined; an invariant test attacks the ones you didn't. Since the attacker's whole job is to find the sequence of calls you never considered, testing that generates sequences you never considered is the only kind that meets them on their ground. The limits stay honest: sampling — fuzz or invariant — finds counterexamples without excluding the rest, which is what formal verification buys at proving effort; fork tests cost a data source and discipline to pin; and none of it substitutes for the audit that follows a green suite holding real value.

## Before moving on
<!-- bite: 9245685d-54a2-4de4-b7a9-d1f997bd9f72 -->

The till now has a specified suite — units, generated round trips, solvency invariants over sequences, pinned forks against real counterparties, and scanners before audit — with every spelling labelled a fragment and every trace modelled. With this lesson the lessons of this subject stand revised to the teaching standard; the contracts themselves remain written-not-run throughout, for the toolchain reasons each closing note records.

**Next:** [[languages/15-solidity/11-capstone-1-tillshare-token|11 — Capstone 1: TillShare Token]]. The lessons so far each built one piece; the capstone assembles them into a token, an upgrade and a suite. Keep [[web3/04-smart-contract-security/index|Smart Contract Security]] open beside it: security is a parallel subject, not a sequel.

## Related
<!-- bite: 41ba242b-4114-4e90-8307-deb0c2385218 -->
- [[web3/frameworks/solidity/index|the Solidity toolchain]] — installing and configuring these
- [[web3/04-smart-contract-security/07-the-audit-process|the audit process]] — what comes after
- [[languages/15-solidity/09-gas-optimisation|gas optimisation]] — measuring
- [[concepts/01-best-practices/index|best practices]] — testing generally

## About this lesson
<!-- bite: 66a6d6aa-7454-4d1a-9d18-f408a81490eb -->

- **Written, not run; traces modelled:** no compiler, test runner or EVM was available for this batch — the toolchain recheck found no `solc` and no `forge` — so every Foundry and Hardhat spelling here is a labelled fragment, written-not-run, and no test outcome is claimed. What was modelled in `scripts/diagrams/solidity_course.py` is the suite's arithmetic: round trips over sampled amounts including $0$, $1$ and the `uint96` maximum, the five-step solvency sequence ($300$ in, $140$ out, Ada $160$, Ben $0$), and the modelled overdraw break — each asserted there and labelled modelled wherever it appears.
- **Level:** Intermediate. Foundry, the testing techniques that are mandatory rather than advanced, and a workable local workflow.

*Source: [reference] — Foundry, Aug 2026.*
