---
id: 862c7b7c-f646-4941-ad9d-55a2c829016b
---

# Storage, Memory and Calldata

**Storage, memory and calldata are the three places a value can live while a Solidity program runs, and choosing the wrong one changes both cost and meaning.**

## Before you start
<!-- bite: 2b71303f-616e-4902-84f3-eabec03b1d27 -->

You should have MamaTill v1 from [[languages/15-solidity/02-solidity-fundamentals|02 — Solidity Fundamentals]], with its `paused`, `collectionCount` and two totals in that declaration order, and the skeleton from [[web3/03-smart-contracts/01-what-a-smart-contract-is|What a Smart Contract Is]] behind it.

After this lesson you will be able to:

1. Predict whether an assignment copies a value or points at it, before running anything.
2. Compute which storage slot and offset each MamaTill field occupies, and what reordering would cost.
3. Choose `calldata`, cached locals and bounded memory arrays deliberately, with access counts to back the choice.
4. Say what transient storage keeps, what it throws away, and when it is not storage at all.

## What storage, memory and calldata are
<!-- bite: edda24af-c53f-4596-a2c3-c957453d1d3c -->

[[languages/15-solidity/02-solidity-fundamentals|Lesson 02]] declared MamaTill's fields and locations in words. But where does `paused` physically sit, why did writing through one local change the chain while writing through another changed nothing, and why does looping over storage cost so much more than looping over a copy? Those are one question wearing three costumes: every value lives exactly somewhere — in persistent storage slots, in call-scoped memory, or in the call's own input data — and the machine charges and behaves differently for each address.

This lesson measures all three on MamaTill itself. The contract gains a small customer record and a history array, and every number drawn or quoted is computed from the field sizes and formulas printed here — modelled arithmetic, labelled as such, because no chain ran for this lesson.

## Think of it like this
<!-- bite: 6c5a9cfd-7cf4-4646-b8a5-f2c475fe82fc -->

Three places a value can live:

- **calldata** — the letter someone posted you. You can read it, you can't edit it, it's gone when you're done
- **memory** — your desk. Write freely, wiped when you leave the room
- **storage** — the filing cabinet. Survives forever, costs a fortune to write to

Confusing the desk with the filing cabinet is the bug. Using the filing cabinet when the desk would do is the waste.

**Where the analogy stops working.** Two memory locals on the same desk do not copy each other — they point at the same pile, so editing through one shows through the other. And the filing cabinet is not a row of labelled drawers in declaration order: small values share one 32-byte slot, while a mapping's entries hide at hashed positions no drawer metaphor predicts.

## Where we stopped
<!-- bite: 59e49f60-20f2-4d5f-a0e9-852c2bccbb06 -->

`mama-till/src/MamaTill.sol` holds v1: `owner`, `paused`, `collectionCount`, both totals, `balances`, and the collect, withdraw, set-paused and receive functions. It has no per-customer record beyond the money credit, and no history of collection amounts. Step 2 adds both at the end of the declarations — where they belong, for a reason measured in Step 1's worked example.

## Terms used in this lesson
<!-- bite: 38438bf5-0618-4c3b-b302-54f3d8801394 -->

1. **Storage slot**: One 32-byte word of persistent state. Every stored value lives in a numbered slot, and slots are the unit storage reads and writes are charged by.
2. **Packing**: Fitting several values smaller than 32 bytes into one slot, in declaration order. A packed group costs one slot wherever its members are touched together, and wastes the leftover bytes.
3. **Offset**: A field's starting byte inside its slot, counted from the least significant end. `paused` at offset $0$ occupies the lowest byte of its slot.
4. **Reference and copy**: A `storage` local is a **reference** — a pointer whose writes persist. A `memory` local made from storage is a **copy** — its writes die with the call.
5. **Transient storage**: Storage cleared at the end of the transaction that wrote it. It behaves like memory that several calls in one transaction can share.
6. **Memory expansion**: Growing memory's high-water mark during a call. Memory is never freed inside a call, and expanding past it is charged by a quadratic formula.

## Step 1: The reference-vs-copy rule
<!-- bite: 5be8581b-1954-4b11-8c70-f47afbf36de4 -->

Suppose MamaTill gains a small per-customer record — Step 2 adds it for real; here it is scaffolding so the rule has something to act on. This whole bite is one code block to read, not a file to run:

```solidity
struct Customer { uint64 lastCollection; bool active; }
mapping(address => Customer) public customers;

function broken(address a) external {
    Customer memory u = customers[a];   // COPY — u lives on the desk
    u.active = false;                   // edits the copy
}                                       // copy discarded. customers[a] IS UNCHANGED.

function works(address a) external {
    Customer storage u = customers[a];  // POINTER into the filing cabinet
    u.active = false;                   // writes through to state
}
```

**Done when** you can cover the location words and still say which function changes the chain — then uncover them and check.

## Step 1: The reference-vs-copy rule: both compile, one does nothing
<!-- bite: 33764b7e-4741-4ccb-a8c4-8b91c857bc21 -->

**Both compile. Both run. One does nothing.** No warning, no revert — the transaction succeeds and the state is unchanged. This is the single most common "why isn't my contract working" bug, and it's why `storage` vs `memory` on a local variable is worth a second look in every review.

**Done when** you have found the one word in the broken version that causes the silence, and can say what changing it does.

## Step 1: The reference-vs-copy rule: every assignment
<!-- bite: 89313159-3d0a-47ba-b797-9645ad4ab797 -->

The rule underneath, for every way a value can be assigned:

| Assignment | Result |
|---|---|
| `storage` → `storage` (local) | **Reference.** Writes go through |
| `storage` → `memory` | **Copy.** Writes are discarded |
| `memory` → `memory` | **Reference.** Both names point at the same data |
| `calldata` → `memory` | **Copy** |
| anything → a state variable | **Copy** — a full deep copy into storage, and expensive |

Note row three: two `memory` variables alias each other. `memory` behaves like a pointer between locals but like a copy when it came from storage — inconsistent-feeling, but it follows from *when* the copy happens (at the storage boundary).

**Done when** you can fill this table from memory for a new assignment, and justify row three by the storage boundary.

## Step 2: Giving MamaTill a customer record and a history
<!-- bite: 93bb3d05-c085-4be6-8cbc-20956383e130 -->

Append the record and a history array to the declarations, after `balances` — appending, so every slot from [[languages/15-solidity/02-solidity-fundamentals|lesson 02]] keeps its number:

```solidity
struct Customer { uint64 lastCollection; bool active; }
mapping(address => Customer) public customers;
uint256[] public collectionAmounts;
```

**Done when** the declarations are appended in your file and you can say which slot numbers did not move.

## Step 2: Giving MamaTill a customer record and a history: collect maintains both
<!-- bite: c688e203-1b1b-4bf9-9b7a-20a0140d09d5 -->

Teach `collect` to maintain them, as a fragment to fold into the existing function:

```solidity
customers[msg.sender].lastCollection = uint64(block.number);
customers[msg.sender].active = true;
collectionAmounts.push(msg.value);
```

Two honest notes. `lastCollection` starts at $0$, which is also block $0$'s number, so "never collected" and "collected at block $0$" share a face — the zero-value ambiguity from [[languages/15-solidity/02-solidity-fundamentals|lesson 02]], kept here because block $0$ predates any real till. And the cast to `uint64` truncates in principle; at $2^{64}$ blocks it stops mattering, but a cast is a choice to say so deliberately.

**Done when** your file has the two new declarations appended after `balances`, `collect` maintains both, and you can say which slot numbers did not move.

## Step 3: Function parameters: use `calldata`
<!-- bite: 751ad52e-7e69-4a5e-8c23-ef09498f5e6a -->

```solidity
function recordList(uint256[] memory amounts) external { }    // copies the whole array in
function recordFast(uint256[] calldata amounts) external { }   // reads directly from the call input
```

**The `calldata` version is strictly cheaper for `external` functions**, and the difference grows linearly with array size — for a large array it is thousands of gas by the earlier notes' accounting. Use `calldata` unless you need to mutate the argument: the moment a function writes into its list, it needs a `memory` copy to write into (Step 1's table, row four).

Constraints, stated plainly: `calldata` belongs to `external` function parameters (a `public` function may declare it since 0.6.9, but a call from inside the contract still crosses a copy boundary, so internal helpers should take `memory`). And `calldata` is immutable — there is no editing the posted letter.

**Done when** you can pick the location for a new external parameter and name the one job that would force a change.

## Step 4: Cache storage reads in loops
<!-- bite: e731c6ec-d608-4929-9c35-7a6f4727e0c4 -->

MamaTill can now recompute its collected total from its history. Each `SLOAD` was quoted in the earlier notes at 2100 gas cold and 100 warm, each `SSTORE` at 2900 to 20000 — quoted figures, not measured here, because the access *counts* are what this lesson computes:

```solidity
// BAD — reads the length, and the accumulator, from storage every iteration
function refreshTotal() external {
    totalCollected = 0;
    for (uint256 i = 0; i < collectionAmounts.length; i++) {
        totalCollected += collectionAmounts[i];
    }
}

```

The cached version reads the length and the accumulator once each, keeps the running sum in a local, and writes back once:

## Step 4: Cache storage reads in loops: the cached version
<!-- bite: 629ace62-22c4-4e8f-9cd0-41d1adc79cf4 -->

```solidity
function refreshTotalCached() external {
    uint256 len = collectionAmounts.length;
    uint256 sum = 0;
    for (uint256 i = 0; i < len; ) {
        sum += collectionAmounts[i];
        unchecked { ++i; }
    }
    totalCollected = sum;
}
```

On a 100-item loop the uncached version reads the length $101$ times ($100$ passes plus the final failed check) and reads and writes the accumulator $100$ times each way; the cached version reads the length once and writes the accumulator once. Worked example 4 counts the saving exactly. The transformation is mechanical — **hoist storage into locals, write back once** — and it is most of practical gas optimisation → [[languages/15-solidity/09-gas-optimisation|gas optimisation]].

**Done when** you can count, for a loop of your own, how many length reads and accumulator writes each version makes.

## Step 5: The memory expansion trap
<!-- bite: 1f6461e5-7ba1-4df9-b406-a67e98ac57a7 -->

Memory is cheap per word but expanding it is charged quadratically. In words, $w$ is the new high-water mark in 32-byte words, and expanding from empty to $w$ words costs $C(w)=3w+\lfloor w^2/512\rfloor$ — worked example 3 writes that formula out in full, one operation per line, with numbers.

For ordinary use it is negligible. For code that allocates large arrays — decoding big calldata, building a large return value, hashing a big buffer — it becomes the dominant cost, and it grows faster than you expect. **Memory is never freed within a call**, so allocating in a loop accumulates toward that high-water mark; only the growth beyond what was already paid for is charged again.

**Practical consequence:** a function that loops building a `memory` array of user-controlled length is a denial-of-service risk on itself. Bound the length explicitly. Worked example 3 puts numbers on both halves of the formula.

**Done when** you can compute the expansion cost for a 100-word array from the formula, one operation per line.

## Step 6: Transient storage (EIP-1153)
<!-- bite: 10f5da8c-44d9-44fe-bd1e-4bdb9e7a7fb0 -->

Since Dencun (2024), `TSTORE`/`TLOAD` provide storage that is **cleared at the end of the transaction** at roughly memory-like cost (100 gas, as quoted in the earlier notes — not measured here). Values survive between calls *inside* one transaction and vanish when it ends, which no ordinary storage and no memory can do.

The killer use is **reentrancy guards**: the classic guard costs ~20,000 gas on the first call because it writes a storage slot. A transient guard costs ~200 on the same accounting. OpenZeppelin ships `ReentrancyGuardTransient`, and it's a straight upgrade where your toolchain supports the opcode. It's also the right tool for any within-transaction accumulator, such as flash-accounting in a pooled AMM.

Beware the mirror-image mistake: transient values do **not** survive to the next transaction. Anything a later caller must read belongs in ordinary storage, whatever it cost to write.

**Done when** you can name one job for each of the three: a persistent credit, a within-transaction flag, and a read-only input list.

## Worked example 1: MamaTill's slots, computed
<!-- bite: c42c8fce-61c8-410b-bb44-cc2396aa1f18 -->

**The formula.** A value that fits in the current slot's remaining bytes is packed into it at the next offset; a value that does not fit starts the next slot. A 32-byte value therefore always starts a fresh slot.

**What we know.** In declaration order: `paused` is $1$ byte, `collectionCount` is $8$ bytes, `totalCollected` is $32$ bytes, `totalWithdrawn` is $32$ bytes. **What we want:** each field's slot and offset.

**Done when** you can state the fit test a field must pass to share a slot.

## Worked example 1: MamaTill's slots, computed: the computation
<!-- bite: 2b009832-353f-47a9-a14a-ca5602ce90bc -->

$$\begin{aligned}
\text{paused: } & 1 \le 32 &&\text{slot 0, offset } 0\\
\text{used in slot 0: } & 0 + 1 = 1 &&\text{one byte used}\\
\text{collectionCount: } & 8 \le 32 - 1 = 31 &&\text{fits slot 0}\\
\text{offset: } & 0 + 1 = 1 &&\text{slot 0, offset } 1\\
\text{used in slot 0: } & 1 + 8 = 9 &&\text{nine bytes used}\\
\text{totalCollected: } & 32 > 32 - 9 = 23 &&\text{does not fit, so slot 1, offset } 0\\
\text{totalWithdrawn: } & 32 > 0 &&\text{slot 2, offset } 0
\end{aligned}$$

The four fields occupy slots $0$, $1$ and $2$: **3 slots**, with $32 - 9 = 23$ bytes of slot 0 left unused. Then `balances` reserves slot 3, `customers` reserves slot 4, and the `collectionAmounts` length reserves slot 5 — a mapping or array length owns its slot while its entries live at hashed positions ($2 + 3 = 5$ reserved slots before any entry).

## Seeing MamaTill's storage packing
<!-- bite: 9fce01a5-8d19-4240-b304-25a0f9c7f9c9 -->

The computed layout as one flow, with the offsets from worked example 1 in each box.

![MamaTill storage packing computed from field sizes: slot 0 holds paused at offset 0 using 1 byte and collectionCount at offset 1 using 8 bytes with 23 bytes free, slot 1 holds totalCollected, slot 2 holds totalWithdrawn, and slots 3, 4 and 5 reserve the balances mapping, the customers mapping and the collectionAmounts length](images/sol-storage-packing.svg)

## Worked example 2: one big field in the wrong place
<!-- bite: c6f8d865-7616-4652-895c-a759608e1b10 -->

**What we know.** The same four fields in a worse order: `paused` ($1$ byte), `totalCollected` ($32$ bytes), `collectionCount` ($8$ bytes), `totalWithdrawn` ($32$ bytes). **What we want:** the slot count, against the $3$ from worked example 1.

$$\begin{aligned}
\text{paused: } & \text{slot 0, offset } 0 &&\text{used } 0 + 1 = 1\\
\text{totalCollected: } & 32 > 32 - 1 = 31 &&\text{slot 1, offset } 0\\
\text{collectionCount: } & 8 \le 32 &&\text{slot 2, offset } 0\\
\text{totalWithdrawn: } & 32 > 32 - 8 = 24 &&\text{slot 3, offset } 0
\end{aligned}$$

**4 slots** instead of $3$ — the small fields were separated by a full-width field, so neither could share. Ordering small fields together before each 32-byte field is the whole trick, and it is why Step 2's additions went at the end of the declarations rather than beside their cousins.

## Worked example 3: memory expansion at 100 and 1000 words
<!-- bite: 5416c952-c94c-4782-b234-e8048f897302 -->

**The formula** is the one from Step 5, $C(w) = 3w + \lfloor w^2/512 \rfloor$, for expansion from empty.

**Case one: 100 words.** What we know: $100$ `uint256` values are $100 \times 32 = 3200$ bytes, which is $3200 / 32 = 100$ words. What we want: $C(100)$.

$$\begin{aligned}
3 \times 100 &= 300 &&\text{linear part}\\
100^2 &= 10000 &&\text{square the words}\\
10000 / 512 &= 19.53\ldots &&\text{divide, then floor}\\
C(100) &= 300 + 19 = 319 &&\text{total}
\end{aligned}$$

**Case two: 1000 words.** Linear part $3 \times 1000 = 3000$; square $1000^2 = 1000000$; $1000000 / 512 = 1953.125$, floored to $1953$; total $3000 + 1953 = 4953$. Ten times the words cost about fifteen times as much — the quadratic term, $1953$, is now most of a second linear term, and at larger sizes it takes over entirely. All four numbers are asserted from this formula in `scripts/diagrams/solidity_course.py`; none was measured on a chain.

## Seeing the three locations and their flow
<!-- bite: b8da2abb-f869-4488-9686-0984f49335f6 -->

The three locations and the copies between them. Read the arrows as assignments: calldata can be copied into memory but never written back, a storage local points so its writes persist, and memory never reaches the outside world directly.

![The three data locations: calldata as read only transaction input that copies into memory when mutated, memory as a desk wiped at call end whose locals alias each other, and storage as persistent state reached through a pointer local whose writes go through, with outside tools reading storage and logs but never memory](images/sol-data-locations.svg)

## Worked example 4: counting the loop's storage accesses
<!-- bite: 087d6373-e5c5-47d3-807c-099d401887bf -->

**What we know.** `refreshTotal` over a $100$-item history, from Step 4. **What we want:** the reads and writes saved by caching.

$$\begin{aligned}
\text{uncached length reads: } & 100 + 1 = 101 &&\text{one per check, including the last}\\
\text{uncached accumulator reads: } & 100 &&\text{one per += }\\
\text{uncached loads counted: } & 101 + 100 = 201\\
\text{cached loads counted: } & 1 &&\text{the length, once}\\
\text{loads saved: } & 201 - 1 = 200\\
\text{stores saved: } & 100 - 1 = 99 &&\text{one final write instead of one per item}
\end{aligned}$$

The per-item reads of `collectionAmounts[i]` happen in both versions and are deliberately not counted: caching removes the *repeated* reads of the same slot, not the reads of the data itself. Two hundred loads and ninety-nine stores, removed by moving two reads out of a loop.

## The Solidity in this lesson
<!-- bite: a4657ecd-f5ad-4062-934a-0be37d8e78d0 -->

1. **`storage` local**: A reference into persistent state. Writing through it writes the chain — the only local form that does.
2. **`memory` local**: A copy when sourced from storage, an alias when sourced from another `memory` local. The declaration word alone does not say which; the source does.
3. **`calldata` parameter**: Read-only transaction input for `external` functions. Cheapest way to receive an array you will not mutate.
4. **Slot packing**: Sub-32-byte values share slots in declaration order from offset $0$. A 32-byte value always starts a fresh slot, and appended declarations keep earlier numbers.
5. **`unchecked { ++i; }`**: Skips the overflow check on a counter whose bound is a cached length, so the increment cannot overflow.
6. **Transient storage**: Transaction-scoped storage via `TSTORE`/`TLOAD`, cleared when the transaction ends. Right for guards and within-transaction accumulators, wrong for anything persistent.

## Common pitfalls and traps
<!-- bite: 8c1dc796-d4a1-491b-a044-7b90bf60acc6 -->

1. **The silent memory copy.** `Customer memory c = customers[a]` then editing `c` compiles, succeeds, and changes nothing on chain.
2. **Reading storage inside a loop condition.** `i < items.length` re-reads the length slot on every pass; cache it first.
3. **Accumulating into a storage variable.** Each `+=` is a read plus a write; keep the running sum in a local and write once.
4. **Unbounded memory growth.** Allocating by a user-controlled length makes memory expansion a self-inflicted denial of service; bound it.
5. **Assuming mapping entries sit in the next slot.** Entries live at hashed positions derived from key and slot; only the reservation is sequential.
6. **Expecting transient values in the next transaction.** They are cleared at transaction end. Persistence needs ordinary storage.

## Check your understanding
<!-- bite: 8901be7f-e760-4860-9b7b-57829c8eb73b -->

Try each one before you open the answer.

1. <!-- q: mcq id="10e23741" -->
   `Customer memory c = customers[a]; c.active = false;` — what happens to the stored record?
   - [x] Nothing; the edit landed on a discarded copy
   - [ ] The stored record becomes inactive, as intended
   - [ ] The call reverts because memory cannot be written

   <details><summary>Answer</summary>

   Nothing on chain. A `memory` local sourced from storage is a copy, so the mutation dies with the call and the transaction still succeeds.

   </details>

2. <!-- q: exact id="0e5337ff" answer="1" -->
   In MamaTill's layout, `collectionCount` sits in slot 0 at offset ___.

   <details><summary>Answer</summary>

   $1$. `paused` takes the first byte at offset $0$, so the next packed field starts at $0 + 1 = 1$.

   </details>

3. <!-- q: exact id="258e2a8a" answer="3" -->
   A fresh struct declares `uint8 a`, `uint8 b`, `uint256 c`, `bool d`, `uint64 e` in that order. How many slots do the five fields occupy?

   <details><summary>Answer</summary>

   $3$. `a` and `b` share slot $0$ at offsets $0$ and $1$; `c` needs a full slot, slot $1$; `d` and `e` share slot $2$ at offsets $0$ and $1$.

   </details>

4. <!-- q: open id="8ed42bbe" -->
   Two `memory` locals alias each other, but a `memory` local made from storage does not alias storage. Explain both halves from when the copy happens.

   <details><summary>Answer</summary>

   Model answer: the copy happens at the storage boundary. Storage-to-memory copies the values, so later writes hit the copy. Memory-to-memory assignment copies no data — both names point at the same memory — so writes through one show through the other.

   </details>

5. <!-- q: gap id="8226cc69" answers="calldata" -->
   An external function only reads a long array parameter. The cheapest location to declare it is ___.

   <details><summary>Answer</summary>

   Calldata. It reads straight from the call input and skips the copy into memory; copy only if the function must mutate.

   </details>

6. <!-- q: mcq id="7bf0d1b7" -->
   A transient flag is set during a transaction. When can a later transaction read it?
   - [ ] In the next block, until someone clears it
   - [x] Never; it was cleared when the writing transaction ended
   - [ ] Only if the same caller sends again

   <details><summary>Answer</summary>

   Never. Transient storage lives for one transaction — shared between calls inside it, gone afterwards. Persistent facts need ordinary storage.

   </details>

## Check your understanding: worked problems
<!-- bite: 26ec429e-1501-4e5e-9302-d6509d910431 -->

1. <!-- q: exact id="518e9afd" answer="3" -->
   Fields in order: `bool p` ($1$ byte), `uint256 big`, `uint64 count` ($8$ bytes). How many slots do they occupy?

   <details><summary>Answer</summary>

   $3$. `p` takes slot $0$ offset $0$; `big` does not fit in the remaining $31$ bytes, so slot $1$; `count` starts slot $2$ at offset $0$. Separated small fields cannot share.

   </details>

2. <!-- q: exact id="aa31d59d" answer="98" -->
   Using $C(w) = 3w + \lfloor w^2/512 \rfloor$ for expansion from empty, type $C(32)$.

   <details><summary>Answer</summary>

   $98$. Linear part: $3 \times 32 = 96$. Square: $32^2 = 1024$. Floored division: $1024 / 512 = 2$. Total: $96 + 2 = 98$.

   </details>

3. <!-- q: exact id="0ee17fcb" answer="100" -->
   `refreshTotal` runs over a $50$-item history. Counting only length reads and accumulator reads, how many loads does caching save against the uncached version?

   <details><summary>Answer</summary>

   $100$. Uncached: $50 + 1 = 51$ length reads plus $50$ accumulator reads, $101$ counted loads. Cached: $1$ length read. Saving: $101 - 1 = 100$.

   </details>

4. <!-- q: open id="c8cb19bb" -->
   A reentrancy guard flag must protect calls across several contracts inside one transaction, and must not persist afterwards. Choose transient or ordinary storage, and justify the choice in two sentences, including the cost side.

   <details><summary>Answer</summary>

   Model answer: transient storage. The flag is needed only within the transaction, so its automatic clearing is exactly right, and its writes cost memory-like prices instead of a full storage write on the first guarded call.

   </details>

## Practice — independent task
<!-- bite: 09f3443d-5995-4ec6-bf61-b7850dc46f7a -->

1. Append the `Customer` struct, the `customers` mapping and `collectionAmounts` to MamaTill after `balances`, and fold the three maintenance lines into `collect`. Do not reorder any earlier declaration.
2. Write the broken and working pair from Step 1 as two short functions in a comment block, each annotated with your prediction of the stored record's `active` value afterwards. Then add `refreshTotalCached` from Step 4 and annotate its counted loads for a 10-item history.

**Done when** the appended declarations hold slots 4 and 5 in your layout notes, both predictions are written before any run, and your load count for the 10-item loop agrees with the formula: uncached $21$ counted loads, cached $1$, saving $20$.

## Your project so far
<!-- bite: 7fbfd86f-99d5-4df1-a8b7-bb7d6d757425 -->

```text
mama-till/
└── src/MamaTill.sol ← lesson 03: v2 with customers records and a collection history appended at slots 4 and 5, plus a cached refreshTotal; written, not run
```

## Tradeoffs, limits and extensions
<!-- bite: 04e1a56b-d28a-4a8d-ad14-d18e1fedbb9a -->

**`memory` vs `storage` is not a performance hint — it changes program semantics.** One writes to the chain, the other writes to a value about to be thrown away, and the compiler will not tell you which you meant. Packing trades readability for slots: grouping small fields before each full-width field saves whole slots, at the price of an order future readers must understand — and never reorder an already deployed layout casually, since the packing *is* the storage meaning. Caching trades a stale-copy risk inside one call for large savings, which is safe exactly because one call's locals cannot be changed under you mid-loop by anyone else. Transient storage trades persistence for price and automatic clearing.

## Before moving on
<!-- bite: 64ceeafa-5876-455b-87a5-8220819f9374 -->

Copy versus pointer decided, slots measured at $3$ against $4$ for the same fields, loops counted at $200$ loads saved, and memory priced by its quadratic term: MamaTill's values now have known homes and known costs. What remains undecided is *who may call what, in what order* — and how a call finds its function at all.

**Next:** [[languages/15-solidity/04-functions-modifiers-visibility|04 — Functions, Modifiers and Visibility]]. Selectors computed in Python, the visibility matrix, modifiers as inlined checks, and sending money the current way.

## Related
<!-- bite: a7dfe43a-16fe-4441-844a-50c71c8990b6 -->
- [[web3/02-ethereum-and-the-evm/05-storage-layout-and-the-state-trie|storage layout]] — where storage physically is
- [[languages/15-solidity/09-gas-optimisation|gas optimisation]]
- [[web3/02-ethereum-and-the-evm/02-the-evm|the EVM]] — the four data locations at the opcode level

## About this lesson
<!-- bite: ece5d836-5cd7-4e60-9f3e-5c99b602092b -->

- **Written, not run; arithmetic computed:** no compiler or EVM was available for this batch, so the slot layouts, memory costs and loop counts here were computed in Python by `scripts/diagrams/solidity_course.py` from the field sizes and formulas printed in the lesson, and asserted there before the pictures were drawn. Gas figures for storage reads, writes and transient operations are quoted from the earlier notes and labelled as quoted, not measured on this machine.
- **Level:** Intermediate. The distinction that causes the most silent bugs and the most wasted gas in Solidity.

*Source: [reference] — Aug 2026.*
