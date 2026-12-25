---
id: 1a935ef4-960a-4ee8-93d6-0ec77aad3b18
---

# Capstone 3: Test Suite Specification

**The test suite writes MamaTill's proof obligation down — units, fuzz round trips, invariants after every call — traces modelled, no test run.**

## Before you start
<!-- bite: 22676e64-9ad9-4f77-a81e-2a7a4f8e9590 -->

You should have v10 from [[languages/15-solidity/12-capstone-2-proxy-upgrade|12 — Capstone 2: Proxy Upgrade]] — appended layout, one-time setup — plus the token of [[languages/15-solidity/11-capstone-1-tillshare-token|11 — Capstone 1: TillShare Token]] and the testing shapes of [[languages/15-solidity/10-testing-and-tooling|10 — Testing and Tooling]] ready to specify against.

After this lesson you will be able to:

1. Enumerate the capstone suite: setup, named reverts, fuzz conversions, invariants.
2. Trace the fuzz round trip over its sampled boundaries, endpoints included.
3. Check solvency and supply step by step over generated-looking sequences.
4. Name the sequence step at which a broken guard fails an invariant, and the guard that restores it.

## What this specification is
<!-- bite: 0102ca37-4a6b-4851-bfb5-c29ec75e42ad -->

[[languages/15-solidity/10-testing-and-tooling|Lesson 10]] specified a suite for v8; this capstone specifies the suite for the assembled till — token, upgrade and all — as independent assembly: **the cases are enumerated here, the traces they must reproduce are modelled, and the filling-in of the test file is left to you.** Foundry spellings appear as labelled fragments throughout, because no test runner exists on this machine. What is checked instead is the arithmetic each case asserts, computed in the diagram script before it is printed here.

## Think of it like this
<!-- bite: 5252a5a8-8f3e-46a3-95d1-8874e842349b -->

Think of proving a bridge safe before the first lorry crosses. Engineers load it past its rating, shake it, and watch the strain gauges after every load — not once at the end. A crack that appears mid-test stops the programme then, while stopping is still cheap.

**Where the analogy stops working.** A bridge is one structure in one place. A deployed till is attacked by anyone, anywhere, in sequences no engineer enumerates by hand — which is why the loads here are generated, the gauges are invariants checked after every call, and the crossing that matters happens only after the programme passes.

## Where we stopped
<!-- bite: 6e092ebc-5c52-49d2-a45b-094a6b1d89b7 -->

`test/MamaTill.t.sol` holds [[languages/15-solidity/10-testing-and-tooling|lesson 10]]'s v8 spec: units, one fuzz round trip, solvency invariants, a pinned fork. Since then the till grew its own token and an upgrade path, and neither has a specified case anywhere. Step 1 extends the skeleton; Steps 2 to 4 enumerate what the extension must check; the worked examples model the traces.

## Terms used in this lesson
<!-- bite: b4e25075-9efa-44c3-b7f1-4e77a393e922 -->

1. **Suite specification**: The enumerated list of cases a test file must contain — names, actors, inputs, assertions — before any of it runs.
2. **Round trip**: Deposit then withdraw the same amount, asserting the actor is restored exactly. The fuzz form samples the amount.
3. **Solvency invariant**: Holdings always equal total collected minus total withdrawn, equivalently the sum of credits, with no credit negative.
4. **Supply invariant**: The sum of token balances always equals total supply, through mints and transfers alike.
5. **Break trace**: A modelled sequence with one guard removed, shown failing its invariant at the exact call that breaks it.

## Step 1: The extended skeleton
<!-- bite: f482c1f0-2ad2-47d7-8cff-9cf493e60e1e -->

[[languages/15-solidity/10-testing-and-tooling|Lesson 10]]'s skeleton, extended for token and upgrade — a labelled fragment, written, not run:

```solidity
function setUp() public {
    till = new MamaTillProxy(implV2);
    share = TillShare(address(till));
    vm.startPrank(owner);
    share.mint(ada, 500);
    share.mint(ben, 300);
    vm.stopPrank();
}
```

Setup now funds actors in ether and in shares, so both ledgers exist before the first case runs. Every case below names its actors the same way — `ada`, `ben`, `cara` for customers, `owner` for the guarded doors.

**Done when** your skeleton funds both balances before any test body, with pranking started and stopped around the mints.

## Step 2: The unit cases, enumerated
<!-- bite: 9baa9db2-eea3-46f4-bd9c-b8899bd8060f -->

Named, one behaviour each — the cases a reader can check off against the spec:

1. `test_Collect` — funded actor collects, credited balance asserted.
2. `test_RevertWhen_Overdrawn` — unfunded withdrawal reverts with the named error.
3. `test_RevertWhen_Paused` — collect and transfer both revert while paused.
4. `test_RevertWhen_NonOwnerMints` — a customer's mint reverts at the guard.
5. `test_RevertWhen_AllowanceOverspent` — spending past an allowance reverts.
6. `test_UpgradePreservesCredits` — credits read through V1 and V2 identical.

Six names, six behaviours. The revert cases are not decoration beside the happy paths; in this domain they are half the contract.

**Done when** your spec lists all six names and you can say which guard each revert case pins.

## Step 3: Fuzz conversions
<!-- bite: df37e9ae-baaa-462f-90e5-b67abc6d8dcf -->

Each round-trip-shaped unit converts by declaring its amount. The fragment — written, not run — is [[languages/15-solidity/10-testing-and-tooling|lesson 10]]'s form, now over the sampled set of worked example 1:

```solidity
function testFuzz_RoundTrip(uint96 amount) public {
    vm.assume(amount > 0);
    vm.deal(ada, amount);
    vm.prank(ada);
    till.collect{value: amount}();
    vm.prank(ada);
    till.withdraw(amount);
    assertEq(ada.balance, amount);
}
```

Beside it, two more conversions ride along: the fee-deposit case, asserting credited equals the measured delta for generated fees, and the transfer case, asserting the balance sum survives generated transfers. One typed parameter each; the tooling does the enumerating.

**Done when** you can convert any Step 2 case with an amount into fuzz form and name its assumption.

## Step 4: The invariants, stated
<!-- bite: 0d9512f3-41e0-4063-a0a9-43da6c5d031f -->

Four properties, checked after every generated call — fragments, written, not run:

```solidity
function invariant_Solvency() public view {
    assertEq(address(till).balance,
             till.totalCollected() - till.totalWithdrawn());
}
function invariant_Supply() public view {
    assertEq(share.totalSupply(),
             share.balanceOf(ada) + share.balanceOf(ben)
             + share.balanceOf(cara) + share.balanceOf(treasury));
}
```

Monotonic totals and non-negative credits ride along as the other two halves: collected never decreases, no credit ever below zero. Worked examples 2 and 3 model sequences these four must hold across; worked example 4 models one they catch.

**Done when** you can state all four invariants in words, naming the two totals solvency rests on.

## Step 5: Fork, scanner and the gate
<!-- bite: f3ef9081-895b-4146-9d72-7728d75f02d5 -->

Around the suite, the rest of [[languages/15-solidity/10-testing-and-tooling|lesson 10]]'s gate, unchanged and still fragments: a fork pinned at a fixed block number against real neighbouring contracts, and a static scan of the shapes — reentrancy, unchecked returns, shadowed variables — before anything executes. The order is the deployment gate from [[languages/15-solidity/10-testing-and-tooling|lesson 10]], now run over the assembled till: units, fuzz conversions, long invariants, coverage read for gaps, scanner triaged, pinned fork, gas snapshot diff in review. No step is skipped because an earlier one went green.

**Done when** you can recite the gate in order and say which step promotes quoted gas to measured.

## Worked example 1: the round trip, sampled
<!-- bite: 3a9e8801-db23-45c3-ac80-2e920dd46532 -->

Modelled computation — Python dicts standing in for balances, asserted in the diagram script; no fuzz run happened. Sampled amounts: $0$, $1$, $250$, $1000$, and $2^{96} - 1$, the `uint96` maximum the fragment names.

1. Deposit $x$, credited $x$. Withdraw $x$: balance returns by one subtraction, $x - x = 0$, at every sample.
2. $0 - 0 = 0$; $1 - 1 = 0$; $250 - 250 = 0$; $1000 - 1000 = 0$; the maximum minus itself $= 0$.
3. The actor's funds restore exactly in every case — including both endpoints a hand-picked suite would rarely include together.

The $0$ case passes through the fragment's assumption guard rather than the body; sampled either way, it is sampled on purpose.

## Seeing the harness shape
<!-- bite: 5efb12d5-7d8a-4d6f-a5d3-2d3f38b67057 -->

The suite as layers — the enumerated units at the base, generated fuzz above them, long invariant sequences over them, pinned fork and scanner around the whole. Foundry spellings in the steps are labelled fragments; the layer counts are an illustrative shape, labelled practice in the lesson text, not a measurement.

![Capstone test harness shape modelled in Python for this lesson: named unit cases at the base including the revert cases, generated fuzz round trips sampling 0, 1, 250, 1000 and the uint96 maximum above them, long invariant sequences holding solvency at 850 in and 450 out and supply at 1000 after every call, and a pinned fork plus static scanning around the whole](images/sol-capstone-harness.svg)

## Worked example 2: solvency over five calls
<!-- bite: d455a7da-314f-482d-8712-303253476b37 -->

Modelled sequence over the upgraded till, checked after every call. Credits start empty; totals run to $850$ in and $450$ out:

1. Ada collects $500$: credits sum $500$; holdings $500 - 0 = 500$. Equal.
2. Ben collects $300$: sum $800$; $800 - 0 = 800$. Equal.
3. Ada withdraws $200$: Ada $300$, sum $600$; $800 - 200 = 600$. Equal.
4. Ada collects $50$ more: Ada $350$, sum $650$; $850 - 200 = 650$. Equal.
5. Ben withdraws $250$: Ben $50$; final — Ada $350$, Ben $50$, holdings $850 - 450 = 400$, and $350 + 50 = 400$. Equal at every step, which is the invariant's whole demand.

## Worked example 3: supply held through transfers
<!-- bite: ad2417c4-3d84-4bd5-be7f-dc79104e20cd -->

The token half, replayed as the supply invariant's sequence. Supply $1000$; balances start Ada $500$, Ben $300$, treasury $200$:

1. Transfer $120$, Ada to Ben: Ada $380$, Ben $420$. Sum $380 + 420 + 200 = 1000$. Held.
2. Transfer $90$, Ben to Cara through her allowance: Ben $330$, Cara $90$. Sum still $1000$. Held.
3. Transfer $10$, Ada to Ben: Ada $370$, Ben $340$. Final — $370 + 340 + 90 + 200 = 1000$, the capstone token's closing ledger, supply never moved.

No call in the sequence is remarkable. The invariant's teeth are that it checks every one of them anyway.

## Worked example 4: the break the invariants catch
<!-- bite: 04956fd7-7777-423a-98cb-5f33155dc303 -->

Modelled failure, same machinery with the withdrawal guard removed:

1. Ben's credit stands at $50$ after worked example 2. A broken path lets $51$ out: $50 - 51 = -1$.
2. The non-negative half fails at that call — a credit of $-1$ cannot occur in a solvent till, so the sequence is flagged there, not at a later audit.
3. Restore the guard — check the credit covers the withdrawal before sending — and the same sequence reverts at the overdraw instead of corrupting the books.

## The Solidity in this lesson
<!-- bite: dea864af-9219-4e50-92c0-ffe4bb183ddc -->

1. **Extended setup**: funded actors in ether and shares, deployment through the proxy at V2, pranking scoped to the mints.
2. **Enumerated reverts**: overdraw, paused, non-owner mint, overspent allowance — each with its named error or guard, beside the happy paths.
3. **Fuzz form**: typed amount plus `vm.assume`, `uint96` bounding the interval endpoints the suite must sample.
4. **Invariant form**: solvency and supply equalities, monotonic totals, non-negative credits — checked after every generated call.
5. **Upgrade case**: credits asserted identical through V1 and V2, the suite-level twin of the slot proof before it.

## Common pitfalls and traps
<!-- bite: 807af068-834e-4a1d-bf91-1f4f46978963 -->

1. **Specifying happy paths only.** The enumerated reverts of Step 2 are half the contract; a suite without them proves the till works when nothing goes wrong.
2. **Asserting single calls instead of sequences.** Worked example 4's break is invisible call by call and fatal in combination — only the invariants see it.
3. **Sampling the middle only.** The round trip must include $0$, $1$ and the maximum; endpoints are where assumptions go to be found out.
4. **Fork-testing unpinned.** Nondeterministic gates train teams to ignore red, which is worse than no gate.
5. **Trusting the slot proof as behaviour proof.** Slots prove where data sits; only the suite proves what upgraded code does with it.
6. **Claiming fragment output.** Nothing ran; spellings awaiting a toolchain are a specification, and specifications labelled as results ship untested tills.

## Check your understanding
<!-- bite: 401a3e37-4f8d-4dcd-b0b2-c85cb7347dbb -->

Try each one before you open the answer.

1. <!-- q: mcq id="943df6a2" -->
   Why is the round trip written in fuzz form rather than as three hand-picked cases?
   - [ ] It runs faster than unit tests
   - [x] It samples boundaries and endpoints the author never chose, at near-zero extra cost
   - [ ] It replaces the need for invariants

   <details><summary>Answer</summary>

   Sampling breadth. One typed parameter generates the interval including $0$, $1$ and the maximum; an attacker is paid to find the unimagined input, so the suite generates cases the author did not pick.

   </details>

2. <!-- q: exact id="7e907595" answer="400" -->
   A till collected $850$ in total and paid out $450$. Type the holdings the solvency invariant expects.

   <details><summary>Answer</summary>

   $400$. $850 - 450 = 400$ — worked example 2's residual, credits Ada $350$ and Ben $50$ summing to the same figure.

   </details>

3. <!-- q: gap id="3e8b870d" answers="invariant" -->
   A property that must hold after every call in any generated sequence is an ___.

   <details><summary>Answer</summary>

   Invariant. Checked continuously across sequences, it catches combination failures that single-call tests structurally miss.

   </details>

4. <!-- q: mcq id="59a437dd" -->
   What does pinning the fork test to a fixed block number buy?
   - [ ] Faster execution than a local chain
   - [x] Identical starting state on every run, including real counterparty behaviour
   - [ ] Immunity from needing assertions

   <details><summary>Answer</summary>

   Determinism with real contracts. The same state every run makes pass and fail mean the same thing each time; unpinned runs drift with live state and train teams to ignore red.

   </details>

5. <!-- q: open id="e80fd2de" -->
   What environment does `vm.prank(ada)` control, and what does it deliberately not control?

   <details><summary>Answer</summary>

   Model answer: it makes the next call's `msg.sender` be Ada, scripting the caller. It does not fund Ada, move time, or change balances — those are `vm.deal`, `vm.warp` and the calls under test, each scripted separately so behaviour under test stays the only uncontrolled variable.

   </details>

6. <!-- q: open id="1bbe5b6e" -->
   Separate static scanning, fuzz sampling and formal verification by what each guarantees.

   <details><summary>Answer</summary>

   Model answer: static scanning reads shapes without running code and guarantees nothing about behaviour; fuzzing and invariants sample generated inputs and sequences for counterexamples; formal verification proves a property over all inputs at the highest effort. Sampling finds bugs that exist; only proof excludes the rest.

   </details>

## Check your understanding: worked problems
<!-- bite: 775f6328-b0f5-47cc-8eee-da5efc70c262 -->

1. <!-- q: exact id="7d21aca2" answer="250" -->
   A till collected $320$ from one customer and $80$ from another, then paid out $150$. Type the expected holdings under solvency.

   <details><summary>Answer</summary>

   $250$. Collected $320 + 80 = 400$; $400 - 150 = 250$ held, matching the sum of remaining credits.

   </details>

2. <!-- q: exact id="6dd81208" answer="240" -->
   One customer collects $410$, collects $90$ more, then withdraws $260$. Type their remaining credit.

   <details><summary>Answer</summary>

   $240$. $410 + 90 = 500$; $500 - 260 = 240$.

   </details>

3. <!-- q: exact id="f630c850" answer="-1" -->
   A customer with credit $50$ attempts to withdraw $51$ through a broken path. Type the resulting (impossible) credit.

   <details><summary>Answer</summary>

   $-1$. $50 - 51 = -1$ — worked example 4's break, exactly where the non-negative half fails.

   </details>

4. <!-- q: open id="536af930" -->
   State both capstone invariants in words, name the call at which a $51$-against-$50$ overdraw breaks solvency, and name the guard that restores it.

   <details><summary>Answer</summary>

   Model answer: holdings always equal total collected minus total withdrawn, equivalently the sum of credits, with no credit negative; and the sum of token balances always equals total supply. The overdraw breaks solvency at the withdrawal call itself, driving a credit to $-1$; the restore is the check-before-send guard, reverting the overdraw instead of booking it.

   </details>

## Practice — independent task
<!-- bite: fb385d86-1ada-4ef6-ab46-05a4ecced717 -->

Write the capstone suite spec as a labelled fragment file extending `test/MamaTill.t.sol`:

1. The extended `setUp` funding actors in ether and shares through the proxy.
2. Step 2's six named cases, Step 3's three fuzz conversions, and Step 4's four invariants — each by name, reverts included.
3. The pinned-fork setup line with its fixed block number, and beside the suite, the gate step that promotes quoted gas to measured.

**Done when** every enumerated case and invariant appears by name, the fork line carries a fixed block, and every spelling is labelled a fragment rather than a result.

## Your project so far
<!-- bite: 2b0d47de-9ce2-4f74-9f77-8c3e2dae5710 -->

Everything gathered and now specified — the full till, token, upgrade and suite in one tree:

```text
mama-till/
├── src/MamaTill.sol    ← lesson 06: v5 with inherited owner, pause and guard roles; written, not run
├── src/TillShare.sol   ← lessons 07+11: measured deposit, now the v9 capstone token; written, not run
├── src/MamaTillProxy.sol ← lesson 09: v8 proxy front with gas-pass plan; written, not run, savings quoted
├── src/MamaTillV2.sol  ← lesson 12 capstone: v10 appended layout, slot 7 version, slot 8 address and fee; written, not run
└── test/MamaTill.t.sol ← lessons 10+13: suite spec extended — units, fuzz, invariants, pinned fork; written, not run
```

The project is complete as a specification: every file exists as a fragment, every number as a modelled trace, awaiting only a machine that can run them.

## Tradeoffs, limits and extensions
<!-- bite: f7c89a37-f44a-4e43-9f18-07def7860617 -->

**Sampling is not proof, and the specification says so.** Fuzz round trips and invariant sequences find counterexamples inside the sampled space — enormous, and still finite. Formal verification excludes the rest at proving effort, appropriate for the core money paths and ruinous as a default. The honest hierarchy stands: scan cheaply, sample broadly, pin the reals, prove the small core that must not fail, and audit what holds real value — with the modelling limit stated plainly here, that none of these traces ran, and a green specification is a plan for evidence, not evidence itself.

## Before moving on
<!-- bite: cc2f3ee6-88f9-43dd-b6ab-f6e7c7f1eb3a -->

The subject closes assembled: a token issued and paused under inherited roles, an upgrade appended slot by slot behind a namespaced address, and a suite specified to check both — units by name, fuzz over the endpoints, invariants after every call, forks pinned, scanners first. Every contract remains written-not-run and every figure modelled or quoted, for the toolchain reasons recorded at each closing note; what changed across the capstones is that the filling-in is now yours.

**Next:** rehearse the whole subject against its [[languages/15-solidity/interview/index|Solidity interview bank]], then read [[web3/04-smart-contract-security/index|04 — Smart Contract Security]] alongside the toolchain — security from here is a parallel subject, and the bank is where the ten lessons become answers you can say out loud.

## Related
<!-- bite: 22ff064d-edfa-4e92-955a-04a6264c48ff -->
- [[languages/15-solidity/10-testing-and-tooling|testing and tooling]] — the v8 suite this specification extends
- [[languages/15-solidity/11-capstone-1-tillshare-token|capstone 1]] — the token whose supply the invariants hold
- [[languages/15-solidity/12-capstone-2-proxy-upgrade|capstone 2]] — the upgrade whose credits the suite checks
- [[web3/04-smart-contract-security/index|smart contract security]] — read in parallel from here

## About this lesson
<!-- bite: c96f6484-9ca7-49db-a363-861a2f2165d9 -->

- **Written, not run; traces modelled:** no compiler, test runner or EVM was available for this capstone — one quick recheck found no `solc` copy — so every Foundry spelling here is a labelled fragment and no test outcome is claimed. What was modelled in `scripts/diagrams/solidity_course.py` is the suite's arithmetic: round trips over $0$, $1$, $250$, $1000$ and the `uint96` maximum, the five-call solvency sequence ($850$ in, $450$ out, Ada $350$, Ben $50$, held $400$), the supply sequence holding $1000$ to final balances Ada $370$, Ben $340$, Cara $90$, treasury $200$, and the $51$-against-$50$ break — each asserted there and labelled modelled wherever it appears. Harness layer counts are an illustrative shape, not a measurement.
- **Level:** Intermediate capstone. The final assembly of the subject: suite specified over token and upgrade, filling-in left to the learner.
