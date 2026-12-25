---
id: e40fcd3e-257e-4a09-a482-bf54f51be3ed
kind: interview-bank
---

# Solidity Interview Questions: Language and Storage

These questions test the machine underneath the syntax: what a contract is made of, where values live, and what the compiler does with the words you wrote. Each question links back to the lesson in [[languages/15-solidity/13-capstone-3-test-suite-specification|§03]] that teaches it. Solidity fragments below are labelled written-not-run — no compiler ran for this bank — and computed figures are labelled as computed.

## Contract anatomy and locations

### Contract anatomy: code, storage, address
<!-- q: interview id="752c68c5" level="beginner" hot="2" -->

What is a smart contract made of, and where does it live?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Three things at one address: the code (bytecode, immutable once deployed), the storage (a key-value world of 32-byte slots), and the balance.
- It runs only when called, and someone pays gas for every call — there is no background thread and no cron inside the contract.
- The address is assigned by the deployment transaction, which has no recipient; you do not choose it under `CREATE`, you predict it.
- Source compiles to bytecode with a real toolchain — in this course nothing compiled, so every contract shown to you is a written-not-run fragment, and honest answers say so.
- Calling it is permissionless: anyone may call any public function, which is why guards exist at all.

```solidity
// Labelled fragment — written, not run: the anatomy in one sketch.
contract MamaTill {
    bool public paused;                    // storage, slot 0
    mapping(address => uint256) balances;  // storage, entries hashed
}
```

**Follow-up:** Someone says "I'll deploy the fix next week like a normal app update." What is wrong with that sentence?

**Detail worth adding:** There is no update. Deployed bytecode cannot change; a fix means a new contract at a new address or an upgrade path built in from the start — which is the whole subject of the proxy questions in [[languages/15-solidity/interview/02-tokens-proxies-and-gas|Tokens, Proxies and Gas]].

**Revise:** [[web3/03-smart-contracts/01-what-a-smart-contract-is|What a Smart Contract Is]].

</details>

### Value types versus reference types
<!-- q: interview id="801bb600" level="intermediate" hot="2" -->

What is the difference between a value type and a reference type in Solidity?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A value type (`uint256`, `address`, `bool`, `bytes32`) stores the value itself; assignment copies it — change one copy and the other is untouched.
- A reference type (array, string, struct, mapping) stores a location; assignment copies or points depending on where the variable lives.
- A `storage` local is a pointer into persistent state — writes through it survive the call.
- A `memory` local is a call-scoped copy — writes through it vanish when the call ends (see the calldata question next).
- Mappings have no location outside storage at all: they can only live in storage, whatever the declaration looks like.

```solidity
// Labelled fragments — written, not run.
uint256 a = balance;   // value type: a now holds its own copy
Customer storage c = customers[msg.sender]; // reference: c points at the slot
Customer memory m = customers[msg.sender];  // reference: m is a copy in memory
```

**Follow-up:** Why does the language force you to name a location for reference types at all?

**Detail worth adding:** Because the meaning of assignment — copy or alias — is decided by the location, and hiding that decision in the type would make the silent no-op the default behaviour. Naming `storage` or `memory` is the compiler making you state which semantics you bought ([[languages/15-solidity/03-storage-memory-calldata|lesson 03]]).

**Revise:** [[languages/15-solidity/02-solidity-fundamentals|Solidity Fundamentals]].

</details>

### Storage packing, computed
<!-- q: interview id="c9e84b07" level="intermediate" hot="2" -->

How does Solidity lay out storage variables, and what does packing a struct wrong cost?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Each storage slot holds 32 bytes. Value types smaller than a slot pack consecutively, right-aligned from offset 0, while they fit.
- A field that does not fit in the remaining bytes starts the next slot — so one 32-byte field between two small fields wastes the rest of their slot.
- MamaTill computed: `paused` (1 byte, slot 0 offset 0) and `collectionCount` (8 bytes, slot 0 offset 1) share a slot with 23 bytes free; the 32-byte totals take slots 1 and 2 alone.
- The same four fields with a 32-byte value declared between the small ones cost 4 slots instead of 3 — one extra permanent slot, paid for at creation prices on every deployment.
- Mappings and arrays reserve a head slot; their entries live at hashed slots, computed from key and slot number, never stored in the head.

```python
# Model trace — computed in Python for this bank, asserted in the diagram script
# (pack(model) over the field sizes): MamaTill's first four fields.
# paused (0, 0, 1) · collectionCount (0, 1, 8) · totalCollected (1, 0, 32) · totalWithdrawn (2, 0, 32)
# slot 0 used 9 bytes, 23 free — asserted, not read from a chain.
```

**Follow-up:** Reordering two fields of different sizes — when does it change the slot count, and when does it change nothing?

**Detail worth adding:** It changes the count exactly when a field crosses a slot remainder: grouping the two small fields before the 32-byte one packs them into one slot; interleaving forces a fresh slot for the small field after the big one. Reordering fields already inside one slot changes offsets only — which still breaks upgrades (§08), because offsets are part of the layout.

**Revise:** [[languages/15-solidity/03-storage-memory-calldata|Storage, Memory and Calldata]].

</details>

### Storage collisions
<!-- q: interview id="c0fb7389" level="advanced" hot="1" -->

What is a storage collision, and which declaration changes cause one?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A collision is an existing variable landing in a different slot (or offset) in the new layout — new code then reads old data as something else.
- Inserting a variable is the classic cause: MamaTill V2 with a 32-byte fee inserted after the packed slot-0 fields moves `totalCollected` from slot 1 to slot 3 — computed, asserted in the diagram script.
- Reordering and retyping cause the same shift quietly: the layout is declaration order, nothing else.
- Appending is the safe change: V2's appends take slot 7 (the version word, skipping slot 6's 31 free bytes) and pack slot 8, with every V1 placement name-by-name identical.
- A `__gap` array reserves future slots in upgradeable bases so appends have somewhere defined to land.

```python
# Model trace — computed, asserted in the diagram script:
# V1 totalCollected (1, 0, 32) · inserted-fee V2 totalCollected (3, 0, 32) · appended V2: (1, 0, 32) unchanged.
```

**Follow-up:** How do you catch a collision before deployment, if the compiler will happily compile the broken layout?

**Detail worth adding:** Compare layouts mechanically — the compiler emits a storage-layout dump, and CI diffs it against the deployed contract's. The compiler's job ends at compiling; layout compatibility across versions is your check, which is why the capstone computes the slot map by hand once ([[languages/15-solidity/12-capstone-2-proxy-upgrade|capstone 2]]).

**Revise:** [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|Upgradeability and Proxies in Solidity]].

</details>

### Calldata, memory or storage?
<!-- q: interview id="c3483f62" level="intermediate" hot="2" -->

Storage, memory and calldata: how do you choose, and what is the classic trap?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `calldata` is the call's read-only input — the cheapest to read, and the right default for parameters you only read.
- `memory` is a call-scoped scratchpad — cheap to write, quadratic to expand, gone when the call ends; copying calldata there is how you mutate input.
- `storage` persists between calls at storage prices — the right home only for state that must outlive the call.
- The trap: a `storage` struct loaded into a `memory` local, a field changed, the function returns — nothing changed on-chain. It compiled, ran, spent gas, and silently did nothing.
- Local aliases of storage (`Customer storage c = ...`) write through; locals in memory of the same struct never do, whatever the names suggest.

```solidity
// Labelled fragments — written, not run.
function touch(address who, bytes calldata note) external {
    Customer memory m = customers[who]; // a copy — changes die with the call
    bytes memory copy = note;           // calldata copied: now mutable, still local
    Customer storage c = customers[who]; // a pointer — writes persist
}
```

**Follow-up:** Inside a loop over stored amounts, which location does the running sum belong in, and why?

**Detail worth adding:** A local (memory-speed) accumulator, written back to storage once at the end. [[languages/15-solidity/03-storage-memory-calldata|Lesson 03]] counts the accesses: caching the length and the sum saves hundreds of storage reads and writes per pass at $n = 100$ — modelled counts, asserted in the script, labelled as counts rather than measured gas.

**Revise:** [[languages/15-solidity/03-storage-memory-calldata|Storage, Memory and Calldata]].

</details>

### The visibility matrix
<!-- q: interview id="c7e8ee13" level="beginner" hot="1" -->

What do the four visibility specifiers actually permit — and what does `private` not protect?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `external`: callable from outside only — not from inside the contract without `this.`, and arguments arrive as calldata.
- `public`: outside, inside, and inherited by children — the default widest door for functions.
- `internal`: inside and children, never from outside.
- `private`: inside this contract only — not inherited, which regularly surprises people.
- None of them is secrecy: `private` state is readable by anyone with `eth_getStorageAt`, and bytecode is public. Visibility governs calling, not confidentiality.

| Specifier | Outside | Inside | Children |
|---|---|---|---|
| external | yes | via this | no (via this) |
| public | yes | yes | yes |
| internal | no | yes | yes |
| private | no | yes | no |

**Follow-up:** A `private` balance is "hidden". An attacker reads it in one call. Which call, and what does that tell you about the design?

**Detail worth adding:** A storage read at the computed slot — `eth_getStorageAt` needs no permission because the chain state is public. The design lesson: never store a secret on a public chain at all; visibility is an API discipline, and treating it as encryption is a finding, not a feature ([[web3/04-smart-contract-security/index|§04]]).

**Revise:** [[languages/15-solidity/04-functions-modifiers-visibility|Functions, Modifiers, Visibility]].

</details>

### What modifiers compile to
<!-- q: interview id="e0698274" level="intermediate" hot="1" -->

What does a modifier actually become at runtime?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A modifier is source-level inlining: its pre-checks run, then the function body, then its post-checks — spliced in at compile time, in declaration order.
- There is no wrapper object, no runtime hook, and no dynamic dispatch to intercept; `onlyOwner` on `setPaused` means a stranger's call reverts before the body exists in the execution at all.
- Because it is inlined, modifiers cannot be overridden per-call or mocked at runtime — what you read is the order that runs, first modifier first.
- The honesty note courses skip: calling a modifier a "security wrapper" overstates it. It is a text splice with a name; its guarantees are exactly the checks written, in the order written.
- Internal library functions behave the same way — inlined into your bytecode — which is why `SafeMath`-era helpers cost no call overhead.

```solidity
// Labelled fragment — written, not run: what the modifier splices into.
modifier onlyOwner() { require(msg.sender == owner, "not owner"); _; }
// setPaused with onlyOwner  ≈  require(msg.sender == owner);  /* body */;
// stranger → revert NotOwner, body never runs (modelled trace, lesson 04)
```

**Follow-up:** You write two modifiers on one function. The second one's check assumes the first already ran. Is that assumption safe — and is it visible later?

**Detail worth adding:** Safe in execution (order is fixed, left to right) and fragile in maintenance: nothing in the second modifier's text says it depends on the first, so reordering during a refactor silently changes semantics. Long modifier chains are where audits earn their fee.

**Revise:** [[languages/15-solidity/04-functions-modifiers-visibility|Functions, Modifiers, Visibility]].

</details>

### Events, topics and the bloom filter
<!-- q: interview id="a25a24fd" level="intermediate" hot="1" -->

How do events work, what do topics buy you, and why is log searching slow?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An event writes a log record into the transaction receipt — committed with the block, unreadable by contracts, and far cheaper than storage for values never read on-chain.
- Topic 0 is the Keccak-256 of the canonical signature: `Collected(address,uint256)` hashes to `8c22f554…`, computed in Python for this course and asserted in the diagram script.
- Indexed parameters become topics (up to three, plus topic 0 — four slots in a non-anonymous log); the rest travel in the data field. Filtering by topic is the fast path indexers use.
- A dynamically typed indexed value (string, array) goes in as its hash, not its contents — you can match it, never read it back.
- The bloom filter in each block header ORs three bits per topic and data chunk, so nodes skip most blocks — at the price of false positives, never false negatives, and full-range scans still walk block by block.

```python
# Computed values — asserted in the diagram script (pure-Python Keccak-256):
# topic0("Collected(address,uint256)") = 8c22f554c81b54107cd95e73...
# topic1(Ada) = address left-padded to 32 bytes; amount 250 rides in data as one word.
```

**Follow-up:** Your indexer sees an event in a block that a reorg then orphans. What breaks if you ignore the receipt's removed flag?

**Detail worth adding:** Phantom history: rows indexed from a block that no longer exists stay in your database as if confirmed. Either wait for finality or unwind by block hash (the `log.removed` check) — ignoring it is the standard hand-written-indexer bug ([[web3/06-building-dapps/04-indexing-and-events|indexing]]).

**Revise:** [[languages/15-solidity/05-events-and-logs|Events and Logs]].

</details>

### What view and pure really enforce
<!-- q: interview id="aea61a19" level="intermediate" hot="1" -->

A candidate says "`view` functions can't read state." Correct them precisely.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Backwards: `view` may read state freely — reading is its whole purpose. `pure` is the one that may read nothing.
- What `view` enforces, at compile time, is the absence of state writes: no storage writes, no ether sends, no events — the compiler rejects the shapes in your own code.
- `pure` enforces stronger: no state reads either, only its arguments and constants.
- The common correction worth making out loud: these are compile-time promises about the code you wrote, not runtime sandboxing — a `view` function calling an external contract that writes state elsewhere has still, itself, written nothing.
- Both are cheaper to call off-chain (free, no gas, no mining), which is why wallets read balances through them constantly.

**Follow-up:** You mark a function `view` that reads a price. An attacker profits by making that read return a manipulated value mid-transaction. Did `view` fail?

**Detail worth adding:** No — `view` never promised the state reads were honest, only that the function didn't write. Read-only reentrancy lives exactly here: a `view` read during another contract's inconsistent moment returns a stale or manipulated number to whoever trusts it ([[web3/04-smart-contract-security/02-reentrancy|reentrancy]]).

**Revise:** [[languages/15-solidity/02-solidity-fundamentals|Solidity Fundamentals]].

</details>

### Address derivation: CREATE and CREATE2
<!-- q: interview id="a5783885" level="advanced" hot="1" -->

How is a contract's address derived — and what could you know about it before deployment?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Under `CREATE`, the address is the last 20 bytes of the Keccak-256 of the RLP encoding of (sender, nonce) — determined by who deploys and how many times they have deployed before.
- Computed example (pure-Python Keccak, formula applied for this answer; no deployment ran): sender `0x1111…1111` at nonce 0 derives `0x8f7a45ebde059392e46a46dcc14ab24681a961ea`.
- `CREATE2` replaces the nonce with a salt and mixes in the hash of the init code: `keccak(0xff ‖ sender ‖ salt ‖ keccak(init_code))`, last 20 bytes — so the address commits to the exact code before it exists.
- That commitment is the point: counterfactual addresses can be funded and predicted before deployment, and vanity or squatting games are played against the nonce version.
- Honesty clause: the example above is one computed derivation. This course deployed nothing, so no address here was observed on a chain.

**Follow-up:** Two factories deploy the same init code with the same salt from different senders. Same address?

**Detail worth adding:** No — the sender is inside the hash, so different factories give different addresses for identical code and salt. The address binds deployer, salt and code together; change any one and the address moves.

**Revise:** [[web3/03-smart-contracts/01-what-a-smart-contract-is|What a Smart Contract Is]].

</details>

### Selectors and dispatch
<!-- q: interview id="dbc0956f" level="intermediate" hot="1" -->

How does a call find its function — and what happens when it matches nothing?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Every call begins with four selector bytes: the first four bytes of the Keccak-256 of the canonical signature, e.g. `withdraw(uint256)` → `2e1a7d4d`, computed in Python for this course.
- The dispatcher compares those bytes against each function's selector and runs the match behind its modifiers; the selector is computed, never observed from a live call here.
- Empty calldata goes to `receive` if present; an unmatched selector goes to `fallback` if present, else the call reverts.
- Signatures are canonical — types only, no spaces, no parameter names — so `withdraw(uint256)` and `withdraw (uint256)` are different functions to the machine.
- Selector collisions across contracts are possible in principle (four bytes is a small space), which is why interface standards pin signatures.

```python
# Computed selectors — asserted in the diagram script (Keccak-256, first 4 bytes):
# collect() -> e5225381 · withdraw(uint256) -> 2e1a7d4d · transfer(address,uint256) -> a9059cbb
```

**Follow-up:** A proxy forwards everything unmatched to its implementation. What must the proxy itself never forward?

**Detail worth adding:** Its own admin selectors as if they were implementation calls — the clash the transparent pattern exists to prevent: owner-called upgrade functions and user-called logic must never be reachable through the same selector path ([[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|lesson 08]]).

**Revise:** [[languages/15-solidity/04-functions-modifiers-visibility|Functions, Modifiers, Visibility]].

</details>

## Related
- [[languages/15-solidity/interview/02-tokens-proxies-and-gas|Tokens, Proxies and Gas]] — the second half of this bank
- [[web3/interview/01-the-web3-round|The Web3 Round]] — the wider round this bank sits inside
- [[web3/04-smart-contract-security/index|Smart Contract Security]] — where the security answers live
