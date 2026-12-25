---
id: f6ba95bb-33ce-40ae-aa87-ca37864fb8d2
---

# Capstone 2: Proxy Upgrade

**The proxy upgrade swaps MamaTill's logic without swapping its address — V2 appended slot by slot, collision modelled, nothing deployed.**

## Before you start
<!-- bite: 8c0b6143-3293-4fe8-85c9-61b5e8b8e34f -->

You should have TillShare v9 from [[languages/15-solidity/11-capstone-1-tillshare-token|11 — Capstone 1: TillShare Token]] — token assembled, ledger modelled — plus the proxy rules of [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|08 — Upgradeability and Proxies in Solidity]] and the front of [[languages/15-solidity/09-gas-optimisation|09 — Gas Optimisation]] ready to upgrade.

After this lesson you will be able to:

1. Lay out MamaTill V1 and V2 slot by slot, with every offset named.
2. Prove appending preserves V1 and inserting collides — in the model, before any deployment.
3. Place the ERC-1967 implementation slot computed from its label, and say why it collides with nothing.
4. Walk the upgrade: new implementation, reinitialise once, old credits intact.

## What this walkthrough is
<!-- bite: b1d01c98-6e07-480e-a1d8-426628b49668 -->

[[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|Lesson 08]] taught why the proxy exists: immutable code holding money cannot be patched, so logic lives behind a stable address and can be swapped. This capstone performs that swap on MamaTill, as independent assembly — **the upgrade is specified here, the slot map computed, and the fragments labelled written-not-run, because no compiler or chain exists on this machine to perform it.** What you can verify line by line is the arithmetic that decides whether the swap is safe: where every variable sits before, and where it sits after.

## Think of it like this
<!-- bite: 8b9738b4-6ef2-4a37-9d6a-7d29f7309a0d -->

Think of a shop that moves to bigger premises. The shelves, stock and customer accounts stay exactly where the book says they are; only new shelves are added at the end of the aisle. Renumbering the existing shelves while customers are mid-shop would put every account in the wrong place — so the move plan is checked against the book before a single box shifts.

**Where the analogy stops working.** A shop can relabel a shelf once everyone looks away. Proxy storage has no relabelling moment: the new code reads slot numbers the instant it goes live, against balances customers may withdraw in the same block. The plan has to be right in the model first, because there is no quiet hour in which to fix it.

## Where we stopped
<!-- bite: 6bc0545c-9dda-40af-afe7-fb0d8af4788d -->

`mama-till/src/MamaTillProxy.sol` fronts v8 and `TillShare.sol` now holds the v9 token — but the logic behind the proxy is still the v8 logic, and a fee for share deposits has been agreed with customers without anywhere to store it. Step 2 lays out V1 as it stands; Step 3 appends what V2 needs; Step 4 names the slot the proxy itself lives in.

## Terms used in this lesson
<!-- bite: 4dda2c8e-7d29-4355-aaf9-671fa5c5dcf1 -->

1. **V1 and V2**: The current implementation and its replacement, sharing one proxy address and one storage.
2. **Append-only**: New variables declared after every existing one, so no existing slot or offset moves.
3. **Collision**: A V2 layout where an existing variable lands in a different slot — new code reading old data as something else.
4. **Reinitialise**: Running the new version's one-time setup on the proxy, guarded so it can run exactly once.
5. **Implementation slot**: The namespaced storage slot holding the current logic address, computed from a label rather than counted sequentially.

## Step 1: The upgrade spec
<!-- bite: e3a7eb95-0892-4e0c-b1ea-e3e2f5fff10f -->

Assemble to this spec, as with the token before it:

1. V2 adds three variables: a version word, the share token address, and a deposit fee in basis points.
2. Every V1 variable keeps its slot and offset; the three newcomers go after the last V1 variable.
3. The implementation address stays in its namespaced slot, untouched by the layout.
4. V2's setup runs once, on upgrade, and never again.

**Done when** you can name the three additions and recite the rule that keeps the first eight variables where they are.

## Step 2: V1 as it stands
<!-- bite: c38f1466-a7ef-449f-a510-f9ddfd6c49eb -->

MamaTill's layout from [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|lesson 08]], recomputed slot by slot for this capstone with the packing rule of [[languages/15-solidity/03-storage-memory-calldata|lesson 03]]. `paused` takes $1$ byte at slot $0$, offset $0$; `collectionCount` takes $8$ bytes at offset $1$; the two totals take slots $1$ and $2$ whole; slots $3$, $4$ and $5$ reserve the balances mapping, the customers mapping and the history length; the guard flag appended in [[languages/15-solidity/04-functions-modifiers-visibility|lesson 04]] sits at slot $6$, offset $0$, one byte. Eight declarations, seven slots used, slot $0$ carrying $23$ free bytes. Worked example 1 lays it out in full.

**Done when** you can place all eight V1 declarations from memory, offsets included.

## Step 3: V2 appends, nothing moves
<!-- bite: 8c50b3ed-2b5a-4207-8a25-e3b01307c7fb -->

The appends, computed the same way. Slot $6$ holds one guard byte with $31$ bytes free — a $32$-byte version word does not fit there, so `upgradeVersion` takes slot $7$ whole. After it, `shareToken` (an address, $20$ bytes) takes slot $8$ at offset $0$ and `feeBps` ($2$ bytes) packs behind it at offset $20$, leaving $10$ bytes free in slot $8$ — an $8$-byte variable appended later would still fit at offset $22$. Every V1 placement survives unchanged; worked example 2 proves it name by name.

**Done when** you can give slot and offset for all three newcomers, and say why the version word skipped slot $6$.

## Step 4: The proxy's own slot, and one-time setup
<!-- bite: 5a3d8f4c-1141-4849-9902-9b05a817a41e -->

The proxy keeps the implementation address far from the sequential layout, at the ERC-1967 slot: the Keccak-256 of the label `eip1967.proxy.implementation`, minus one. The diagram script computes it and asserts the published value beginning `360894a1` — a slot numbered in the hundreds of thousands of trillions, above the sequential slots $0$ to $8$ by an unbridgeable margin. Setup is one-time by construction: V1 initialised the proxy at version $1$, the upgrade reinitialises to $2$, and the guard reverts on any second run — modelled in worked example 4. The implementation's own constructor disables its initialisers, the Parity lesson of [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|lesson 08]], so its storage can never be taken over directly.

**Done when** you can derive the slot's recipe in words and name the two guards that make setup run once.

## Step 5: Transparent or UUPS — chosen honestly
<!-- bite: 45acd3c4-9c78-4d9a-9d19-b49ad25a7d04 -->

Two patterns route the call. A **transparent** proxy checks the caller: the owner reaches the admin functions, everyone else is delegated — simple to reason about, at the price of an extra check on paths that matter. A **UUPS** proxy keeps the upgrade function in the implementation itself: the proxy is smaller, but the live logic carries the power to replace itself, so an unguarded upgrade function is total compromise. Neither pattern was run for this lesson — both are described here as the fragments and cautions of [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|lesson 08]] present them, and the choice is recorded as a tradeoff with its cost named, not as a result. The walkthrough below assumes the owner-gated upgrade either pattern requires.

**Done when** you can state what each pattern spends and what each one risks, in one sentence each.

## Step 6: The walkthrough, end to end
<!-- bite: cb5d0393-7eef-4166-9d6b-fae4295bcbeb -->

1. Deploy the V2 implementation with its initialisers disabled in its constructor. Its storage is never used directly.
2. Confirm the V2 layout against the computed map: appends only, V1 placements intact.
3. As owner, call the upgrade with the reinitialiser for version $2$, which also records the share token address and fee.
4. Read the old credits through the new code: Ada $160$, Ben $0$ — unchanged, because every slot they live in never moved.

Each step is a fragment spelling in the Practice task; the evidence for steps 2 and 4 is the slot arithmetic of the worked examples, asserted in the diagram script.

**Done when** you can walk the four steps in order and point at the worked example that evidences each.

## Worked example 1: V1, slot by slot
<!-- bite: 70300708-1ab2-4b9d-b172-89121f6da58a -->

Computed with the packing rule — smaller values share a slot from offset $0$ until the next one does not fit:

1. `paused`, $1$ byte: slot $0$, offset $0$. Used in slot $0$: $1$.
2. `collectionCount`, $8$ bytes: fits, slot $0$, offset $1$. Used: $1 + 8 = 9$; free bytes $32 - 9 = 23$.
3. `totalCollected`, $32$ bytes: $23$ free is not enough — slot $1$, offset $0$.
4. `totalWithdrawn`, $32$ bytes: slot $2$, offset $0$. Then the three reservations: balances slot $3$, customers slot $4$, history length slot $5$.
5. `guardFlag`, $1$ byte: slot $6$, offset $0$ — the append [[languages/15-solidity/04-functions-modifiers-visibility|lesson 04]] made, still the last V1 word.

## Seeing the slot map before and after
<!-- bite: f18fd214-5d86-43dd-94eb-e8f5e6618aa7 -->

V1's seven slots, V2's two appended ones with the address and fee packed together, the inserting variant that shifts a total two slots sideways, and the namespaced slot beyond all of them. Computed in Python for this lesson; no layout was read from a chain.

![Proxy upgrade slot map computed in Python for this lesson: version one packs paused and collectionCount in slot zero with totals in slots one and two and the guard flag at slot six, version two appends the version at slot seven and the share token address with the fee packed in slot eight so nothing above moves, while inserting a fee above the totals shifts totalCollected from slot one to slot three, and the ERC-1967 slot sits far above the sequential slots](images/sol-capstone-slots.svg)

## Worked example 2: appending preserves V1
<!-- bite: 5ff746db-10d9-4cb7-ae4f-d994c4eb78ab -->

The V2 map, three appends deep, checked against V1 name by name:

1. `upgradeVersion`, $32$ bytes: slot $6$ has $31$ bytes free — short by $1$ — so it takes slot $7$, offset $0$.
2. `shareToken`, $20$ bytes: slot $8$, offset $0$. `feeBps`, $2$ bytes: packs behind it at offset $20$. Slot $8$ now uses $22$ bytes.
3. Every V1 name compared: `paused` $(0, 0)$, `collectionCount` $(0, 1)$, `totalCollected` $(1, 0)$, `totalWithdrawn` $(2, 0)$, `guardFlag` $(6, 0)$ — each identical in V2. That identity is the proof the upgrade is safe to make.

## Worked example 3: inserting collides
<!-- bite: a89df6b1-2094-40e5-877c-83ae9e9b7b2e -->

The same three additions, with the fee inserted after `paused` instead of appended — modelled, never deployed:

1. `paused`, $1$ byte: slot $0$, offset $0$. Then `newFee`, $32$ bytes: only $31$ free beside `paused`, so it takes slot $1$, offset $0$.
2. `collectionCount` is pushed to slot $2$, offset $0$ — and `totalCollected`, slot $1$ in V1, now reads at slot $3$.
3. Downstream everything shifts by the same insertion: the share token that should sit at slot $8$ lands at slot $10$.
4. New code reading slot $1$ for the total collected would meet the fee instead. That is a collision: one inserted word, every balance misread.

## Worked example 4: the namespaced slot and one-time setup
<!-- bite: 96c33e49-c1ef-4a6b-8b1f-c85db61c146a -->

Modelled trace over the upgrade itself:

1. The implementation slot computes as Keccak-256 of its label minus $1$; the script asserts it equals the published value and exceeds slot $10$ — no sequential layout reaches it.
2. Initialiser version starts at $0$; V1 setup runs once, version $1$. The upgrade's reinitialiser runs once, version $2$.
3. A second initialise call reverts against the version guard — modelled as the check that records having run.
4. Credits read through V1 and through V2 are the same dict both times: Ada $160$, Ben $0$, sum $160$. The slots never moved, so neither did the money.

## The Solidity in this lesson
<!-- bite: 0e7b5dc3-0b8b-4213-b766-cc670384290b -->

1. **Append-only layout**: V2 declarations after every V1 declaration — version at slot $7$, address and fee packed into slot $8$.
2. **Namespaced proxy slot**: the implementation address at the computed ERC-1967 slot, minus-one from the label hash, clear of all sequential slots.
3. **One-time setup**: an initialiser version guard — initialise to $1$, reinitialise to $2$, revert thereafter; the implementation disables its own initialisers in its constructor.
4. **Owner-gated upgrade**: the admin path both proxy patterns require, treated as a governance action with its key guarded accordingly.
5. **Layout checking as evidence**: the slot map computed and asserted before the fragments are trusted — CI layout comparison is the same check, automated.

## Common pitfalls and traps
<!-- bite: 9a2539b3-c1b6-4164-a5c8-72a99733437a -->

1. **Inserting a variable to keep related fields together.** Worked example 3: one inserted word moves `totalCollected` from slot $1$ to slot $3$, and every stored total is misread from the first block.
2. **Reordering declarations for tidiness.** Reordering is inserting's quieter twin — same shifted slots, easier to do by accident.
3. **Keeping proxy metadata in a sequential slot.** An implementation variable at the same slot is read as the proxy's own data, and vice versa — the reason the namespaced slot exists.
4. **Reinitialising without a version guard.** Setup that runs twice can reset balances the first run already owed customers.
5. **Leaving the implementation initialisable.** Anyone calling its setup directly becomes its owner — the Parity freeze, one constructor line prevented.
6. **Treating the pattern choice as settled by fashion.** Transparent and UUPS spend and risk different things; Step 5 records the tradeoff instead of inheriting it.

## Check your understanding
<!-- bite: a8a42076-7bfb-4399-96f5-125797156c62 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e9757acf" -->
   Which V2 change keeps every V1 variable in its slot?
   - [ ] Insert the fee beside `paused` so related fields sit together
   - [x] Append the new variables after the last V1 declaration
   - [ ] Reorder the totals so the larger comes first

   <details><summary>Answer</summary>

   Appending. Worked example 2 checks all eight V1 placements identical in V2; inserting moves `totalCollected` two slots, and reordering does the same quieter.

   </details>

2. <!-- q: exact id="f15f46a0" answer="8" -->
   In V2, `shareToken` sits in slot $8$ at offset $0$. Type the slot number `feeBps` shares with it.

   <details><summary>Answer</summary>

   $8$. The address uses $20$ bytes at offset $0$ and the $2$-byte fee packs behind it at offset $20$ of the same slot — computed in Step 3.

   </details>

3. <!-- q: gap id="120c6e6d" answers="append" -->
   New variables on an upgraded contract must only ever be declared by ___ after the existing ones.

   <details><summary>Answer</summary>

   Append. Declarations after the last existing one take fresh slots; anything earlier shifts a stored variable into the wrong slot.

   </details>

4. <!-- q: mcq id="85cb25d4" -->
   Why does the proxy address live in a namespaced slot instead of slot $0$?
   - [x] A sequential slot collides with the implementation's own first variables
   - [ ] Sequential slots are slower to read
   - [ ] The slot must be secret from holders

   <details><summary>Answer</summary>

   Collision. The implementation runs in the proxy's storage, so its slot $0$ variable and a proxy slot $0$ address occupy the same word. The ERC-1967 slot sits beyond any sequential layout, colliding with nothing.

   </details>

5. <!-- q: open id="7a86241f" -->
   Why must the implementation's constructor disable its initialisers?

   <details><summary>Answer</summary>

   Model answer: otherwise anyone can call initialise on the implementation contract itself, become its owner, and destroy or misuse it — breaking every proxy pointing at it. That is the Parity freeze; one line in the constructor prevents it, and Step 4 keeps it beside the version guard.

   </details>

6. <!-- q: open id="3754c57e" -->
   State the transparent-versus-UUPS tradeoff in one sentence each way.

   <details><summary>Answer</summary>

   Model answer: transparent spends an extra caller check on every path and risks little beyond gas, routing admin calls away from delegated ones; UUPS keeps the proxy smaller but puts the power to replace the logic inside the live implementation, so its upgrade function must be guarded like the keys it effectively holds.

   </details>

## Check your understanding: worked problems
<!-- bite: f9caf54f-90cf-4027-b163-d8709d278d9b -->

1. <!-- q: exact id="b1c298fd" answer="20" -->
   `shareToken` occupies $20$ bytes at slot $8$, offset $0$. Type the offset where the $2$-byte `feeBps` packs behind it.

   <details><summary>Answer</summary>

   $20$. Offsets count bytes from the slot start: $0 + 20 = 20$, the first free byte — where the fee begins, leaving $10$ bytes still free in slot $8$.

   </details>

2. <!-- q: exact id="48a5baa6" answer="3" -->
   A V2 inserts a $32$-byte fee after the packed slot-$0$ fields. Type `totalCollected`'s new slot number.

   <details><summary>Answer</summary>

   $3$. The fee takes slot $1$, `collectionCount` is pushed to slot $2$, and the total it displaced lands at slot $3$ — worked example 3's collision, two slots from its V1 home at $1$.

   </details>

3. <!-- q: exact id="8f4a31f9" answer="9" -->
   Slot $8$ holds the $20$-byte address and $2$-byte fee ($22$ bytes used, $10$ free). A further $32$-byte variable is appended. Type its slot number.

   <details><summary>Answer</summary>

   $9$. A $32$-byte word fits nowhere with only $10$ free, so it takes the next whole slot — the same skip the version word made past slot $6$'s $31$ free bytes in worked example 2.

   </details>

4. <!-- q: open id="681a84dd" -->
   Walk the upgrade from deployed V2 implementation to live V2, naming the guard at each step.

   <details><summary>Answer</summary>

   Model answer: deploy V2 with initialisers disabled in its constructor; verify the appended layout against the computed map; as owner, upgrade with the version-$2$ reinitialiser, which the once-only guard admits exactly once; then read old credits through V2 — Ada $160$, Ben $0$ — unchanged because no slot moved.

   </details>

## Practice — independent task
<!-- bite: 340a17e4-4625-47d3-91c7-50519a85aedd -->

Write the V2 upgrade as labelled fragments in `mama-till/src/MamaTillV2.sol`:

1. The V1 declarations in their original order, then the three appends — version, share token address, fee — with slot and offset written beside each.
2. The one-time setup path replacing constructor logic: version $1$ initialise, version $2$ reinitialise, and the constructor line disabling initialisers on the implementation.
3. Beside the layout, one sentence naming the collision a single inserted word would cause, with its slot numbers.

**Done when** the fragment shows appends only with computed slots beside them, the once-only guard by name, and every spelling labelled written-not-run.

## Your project so far
<!-- bite: d6b6cd0a-c211-4f63-a30a-7a1470bd6b24 -->

All gathered — the token now sits behind the upgradeable front, its logic replaceable:

```text
mama-till/
├── src/MamaTill.sol    ← lesson 06: v5 with inherited owner, pause and guard roles; written, not run
├── src/TillShare.sol   ← lessons 07+11: measured deposit, now the v9 capstone token; written, not run
├── src/MamaTillProxy.sol ← lesson 09: v8 proxy front with gas-pass plan; written, not run, savings quoted
├── src/MamaTillV2.sol  ← lesson 12 capstone: v10 appended layout, slot 7 version, slot 8 address and fee; written, not run
└── test/MamaTill.t.sol ← lesson 10: suite spec — units, fuzz round trip, invariants, pinned fork; written, not run
```

V2 is a file, not a deployment: the upgrade itself remains a walkthrough over modelled slots, ready to specify in the suite that follows.

## Tradeoffs, limits and extensions
<!-- bite: b1f684fb-bbe9-49fc-bce5-5fbc60fd7160 -->

**Upgradeability converts code-risk into key-risk.** The bug that cannot be patched becomes the key that can replace everything — held by one wallet, a multisig, a timelock. That conversion is sometimes worth it and sometimes not: a till whose logic is final has no upgrade key to steal, and its holders trade repairability for that quiet. The limits here stay honest: the slot map is computed, the collision proven in the model — neither is a layout read from a live proxy, and comparing layouts in CI, plus an audit of the upgrade path itself, are the steps this walkthrough cannot substitute for.

## Before moving on
<!-- bite: e4698dbc-3de4-4635-a233-52df2dad662a -->

V2 stands specified behind the same address — appends at slots $7$ and $8$, the implementation in its namespaced slot, setup runnable exactly once, old credits reading identical through new logic. One thing is still asserted only on paper: that the upgraded till behaves. A slot map proves where data sits; it does not prove what the code does with it.

**Next:** [[languages/15-solidity/13-capstone-3-test-suite-specification|13 — Capstone 3: Test Suite Specification]] writes the suite that checks the upgraded till — fuzz round trips, solvency and supply invariants, pinned forks — as the final assembly of the section.

## Related
<!-- bite: 99478037-d56c-4a31-9591-bc9aeb63bb31 -->
- [[web3/03-smart-contracts/03-upgradeability-and-proxies|upgradeability and proxies]] — the rules this walkthrough applies
- [[languages/15-solidity/03-storage-memory-calldata|storage, memory and calldata]] — the packing rule behind every offset
- [[languages/15-solidity/11-capstone-1-tillshare-token|capstone 1]] — the token being upgraded behind
- [[web3/frameworks/solidity/index|the Solidity toolchain]] — running the upgrade for real

## About this lesson
<!-- bite: 0be09024-5f02-42d1-abc2-0a54f34246c4 -->

- **Written, not run; slots modelled:** no compiler, proxy or chain was available for this capstone, so the upgrade walkthrough is specified, not performed, and no deployment outcome is claimed anywhere here. What was computed in `scripts/diagrams/solidity_course.py` is the layout arithmetic: V1 slots $0$ to $6$ with offsets, V2 appends at slot $7$ and packed slot $8$ offsets $0$ and $20$ preserving every V1 placement, the inserting variant moving `totalCollected` from slot $1$ to slot $3$, the ERC-1967 slot asserted against its published value, and the version trace $1$ then $2$ with credits Ada $160$, Ben $0$ preserved — each asserted there and labelled modelled wherever it appears.
- **Level:** Advanced capstone. The proxy upgrade performed as independent assembly over computed layouts, patterns compared honestly and nothing executed.
