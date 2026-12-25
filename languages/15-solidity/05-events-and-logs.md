---
id: 6b77f169-478a-44a8-8c89-11d6e3fb63a0
---

# Events and Logs

**Events are log records a contract emits while running: cheap, permanently recorded announcements for off-chain tools, which the contract itself can never read back.**

## Before you start
<!-- bite: 1f4727f2-7c1e-419d-95cd-9717efc29acb -->

You should have MamaTill v3 from [[languages/15-solidity/04-functions-modifiers-visibility|04 — Functions, Modifiers and Visibility]], with guarded entry points and a rejecting fallback, and selectors from that lesson still fresh.

After this lesson you will be able to:

1. Break any MamaTill log into its topics and data field, and say what each part can and cannot be queried by.
2. Choose which parameters to mark `indexed`, including the dynamic-type trap and the anonymous variant.
3. Explain the bloom filter honestly: why wide log queries degenerate into scanning.
4. Emit on every MamaTill state change, with old and new values where they matter, and handle reorged-away logs without inventing credit.

## What events and logs are
<!-- bite: 77c283ca-482e-41d3-ad3f-ec2e7b3003e2 -->

MamaTill's state changes happen in the dark as far as the outside world is concerned: a customer cannot subscribe to a storage variable, and a wallet cannot watch a mapping. But what if a contract could announce what it just did — cheaply, permanently, in a record anyone can replay later, while being constitutionally unable to hear its own announcement? Events are messages a smart contract announces while it runs, recorded on the chain cheaply for apps outside to read. Your wallet uses them to show you a list of past transfers.

This lesson makes MamaTill announce every collect, withdrawal and pause, and draws the line that decides the design: what outsiders need to know belongs in a log, and what the contract itself must re-read next call belongs in storage.

## Think of it like this
<!-- bite: 92e4c9a2-7dee-4be9-b9b5-030f52c888e7 -->

Storage is the filing cabinet: expensive, and your contract can read it. **Events are shouting out the window**: cheap, permanently recorded, and **your contract can never hear its own shout.**

Anything the outside world needs to know but your code never needs to re-read should be shouted, not filed.

**Where the analogy stops working.** A shout fades unless someone writes it down. A log does not fade: it is stored in a transaction receipt and committed to by the block header, so anyone can replay it years later. And unlike a shout, it can be filtered by pre-agreed topic words — which parts of a message get a topic is a permanent design decision, made before anyone knows which questions will be asked.

## Where we stopped
<!-- bite: 099a53ef-186c-42de-b77c-869a1be9f62b -->

`mama-till/src/MamaTill.sol` holds v3. `Collected` and `Withdrawn` are declared and emitted, but as scenery from [[languages/15-solidity/02-solidity-fundamentals|lesson 02]]: nobody has examined their structure, `setPaused` still changes state silently, and a plain transfer into `receive` leaves no trace at all. Step 3 gives pauses a voice and Step 2 gives every existing event a readable anatomy.

## Terms used in this lesson
<!-- bite: d4401d3c-eb8d-4ae1-b63e-181d6b776341 -->

1. **Event and log**: An event is a declared announcement; a log is one emitted record of it, stored in a transaction receipt. Contracts write logs and can never read them back.
2. **Topic**: A 32-byte word attached to a log for filtering. Topic zero names the event; further topics carry values chosen at declaration time.
3. **Indexed parameter**: A parameter promoted to its own topic so outsiders can filter logs by its value. At most three fit beside topic zero.
4. **Anonymous event**: An event emitted without topic zero, freeing one topic slot at the cost of being unidentifiable by name.
5. **Bloom filter**: A compact probabilistic structure in each block header summarizing its logs' addresses and topics. A miss proves absence; a hit only suggests presence.
6. **Reorganisation**: This is also known as a **reorg**. A chain rewrite in which recent blocks are replaced, taking their logs with them as if they never happened.

## Step 1: Why they exist
<!-- bite: 1e057b61-679c-490c-a961-048bb37f2fc1 -->

Storage costs 20,000 gas per slot and burdens every node forever. Logs cost ~375 gas plus 8 per byte, and — crucially — **are not part of the state trie.** They live in transaction receipts, committed by the receipts root in the block header. Those figures are quoted from the earlier notes, not measured here; no chain ran for this lesson.

That's the trade: **~50× cheaper, at the cost of being unreadable from inside the EVM.** There is no log-loading opcode and there never will be, because logs aren't state. MamaTill's per-collection history array from [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] is the expensive way to remember amounts; a `Collected` log is the cheap way to announce them. Both exist for different readers.

**Done when** you can say why a contract would announce a value it could also have stored, and who each choice is for.

## Step 2: Syntax and indexing, in topics and data
<!-- bite: c9d097c3-7385-4757-86cc-723bda2a5375 -->

```solidity
event Collected(address indexed customer, uint256 amount);

emit Collected(msg.sender, msg.value);
```

Declaring `Collected` with one marked parameter and emitting it compiles to a `LOG2` record. The number is how many topics the record carries:

```text
topic0 = keccak256("Collected(address,uint256)")  ← event signature, always first
topic1 = customer                                  ← the one indexed parameter
data   = amount, ABI-encoded                       ← every non-indexed parameter
```

**Done when** you can label each part of a `Collected` log as topic zero, a topic, or data.

## Step 2: Syntax and indexing, in topics and data: what can be filtered
<!-- bite: 459b5846-0ff2-4f9b-977a-f4189be75a12 -->

**Indexed parameters are filterable; non-indexed ones are not.** Log queries filter on topics only, so the choice of what to mark is the choice of what anyone can ever query efficiently:

- **Mark** addresses and IDs — the things people filter by ("all transfers to me")
- **Don't mark** amounts and timestamps — you rarely filter on an exact amount, and each topic costs 375 extra gas on the earlier notes' accounting

**Done when** you can say which parts a query can match on, and which parts it can only read after a fetch.

## Step 2: Syntax and indexing, in topics and data: the canonical name
<!-- bite: b5364ffb-27ea-41fc-a4ff-a23e50343475 -->

Topic zero is the hash of a canonical signature, in declaration order with fully spelled types and no names — exactly like a function selector, only kept whole. For the ecosystem's standard token event:

```text
topic0 = keccak256("Transfer(address,address,uint256)")
       = 0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef
```

This value is the well-known published topic for that event, and it is also asserted in this course's diagram script, where a pure-Python Keccak-256 computes it — computed, not executed on a chain. Argument order is not a detail that can be shuffled: a signature hashed in any other order names a different, nonexistent event, and wallets watching for the real one would never see yours.

**Done when** you can write the canonical signature for `Collected` from its declaration without looking, and explain what a wrong order costs.

## Step 2: Syntax and indexing, in topics and data: hashes and anonymous events
<!-- bite: f541953b-c28a-467a-bedc-1917238c6840 -->

**Marking a dynamic type stores its hash, not its value.** A fragment makes it concrete:

```solidity
event Labeled(string indexed label, uint256 amount);
```

Emit it with the label `OPEN` and the topic carries Keccak-256 of that string — computed for this lesson as `0xf76fe33b…`, asserted in the diagram script. You can filter for a known label, but you can never recover the label from the log. If you need the value itself, emit it unmarked as well, in data.

**Anonymous events** (`event X() anonymous`) drop topic zero, freeing a fourth topic slot and saving a little gas, at the cost of being unfilterable by name. Rare, and mostly seen in heavily gas-optimised code. With no name topic, listeners tell such records apart only by shape — every anonymous event looks like every other one with the same topic count.

**Done when** you can say what a topic can never give back for a marked `string`, and what an anonymous event trades away.

## Step 3: MamaTill speaks: PausedSet joins Collected and Withdrawn
<!-- bite: 74f4e875-ac3d-4f09-9dcc-dd21a1bc9db8 -->

Give pauses a voice, as a fragment folded into v3 — written, not run:

```solidity
event PausedSet(address indexed by, bool paused);

// inside setPaused, after the assignment:
paused = value;
emit PausedSet(msg.sender, value);
```

Its topic zero is Keccak-256 of `PausedSet(address,bool)`, computed for this lesson and beginning `4533a56f…`. Marking `by` costs a topic even though `onlyOwner` means it is always the owner — and buys exactly the query an operator wants: *every pause this owner ever set*, filterable without scanning data fields. That is the marking decision working as intended: costly, permanent, and worth it for a question somebody will actually ask.

**Done when** every state-changing MamaTill function emits, and you can name the topic zero prefix of all three events.

## Step 4: What events are actually for
<!-- bite: fffd357c-b22f-4b84-8497-a33dd95b2ff3 -->

**1. Frontends.** You cannot subscribe to a storage variable. `eth_subscribe("logs", filter)` on events is how a UI learns something happened → [[web3/06-building-dapps/03-reading-and-writing-chain-state|reading chain state]].

**2. Indexers.** The Graph, Ponder, and every custom indexer build queryable databases by replaying logs. **A chain cannot answer "all transfers involving address X since January" — logs are how that question becomes answerable at all** → [[web3/06-building-dapps/04-indexing-and-events|indexing]].

**3. Cheap historical record.** Data that must be provable later but never read on-chain — audit trails, off-chain-verifiable parameters — belongs in a log, not in storage. This is a real design tool and it's underused.

**4. Debugging.** Emit around suspect logic; the receipt shows the trace. Foundry's `console.log` is nicer during development but doesn't exist on a live chain.

**Done when** you can assign each MamaTill event to its audience: wallet, indexer, auditor, or you at 2 a.m.

## Step 5: The bloom filter, and why `eth_getLogs` is slow
<!-- bite: f29d9805-ba57-449b-9618-3305e1f0538c -->

Each block header holds a **2048-bit bloom filter** over its logs' addresses and topics. A node checks the bloom to skip blocks that definitely contain no match.

Blooms have **false positives, never false negatives** — so a hit means "maybe," and the node must then open the block and check properly. With a large query range this degenerates into scanning, which is why:

- Public RPC providers cap `eth_getLogs` ranges (commonly 2,000–10,000 blocks)
- Wide historical queries time out
- **Anything beyond trivial history needs a real indexer**, not direct RPC

This is a genuine architectural constraint, and discovering it late is a common cause of rewrites → [[web3/06-building-dapps/04-indexing-and-events|indexing]].

**Done when** you can explain why a bloom "hit" still forces a node to open the block, and why a miss never does.

## Step 6: Reorg safety — the part that bites in production
<!-- bite: 233566f1-2e96-4d8f-995f-ecbbab0fb5ea -->

**Logs from a reorged-away block are gone**, and any consumer must handle it. `eth_getLogs` results carry a `removed: true` flag for exactly this, and most naive indexers ignore it.

```text
saw log at block 100 → credited a user
block 100 reorged out → the log never happened → the credit is now fabricated
```

The correct patterns are **wait for N confirmations before acting** (simple, adds latency) or **track block hashes and roll back on mismatch** (correct, more work). The `finalized` block tag from the consensus layer gives an authoritative answer at ~13 minutes on Ethereum, on the earlier notes' accounting. Worked example 4 traces the failure one step at a time.

**Done when** you can say what happens to a credit granted on an unconfirmed log, and name both defences.

## Step 7: Conventions worth following
<!-- bite: 43c1fa11-6f2d-440d-b5e2-0039f4199397 -->

- **Emit on every state change.** Silent mutations are invisible to every off-chain consumer, and auditors flag them.
- **Emit *after* the effect**, at the end of the function, so a revert never leaves a misleading log — though since reverts discard logs entirely, this is about readability more than correctness.
- **Include both old and new values** for parameter changes: `event FeeChanged(uint256 oldFee, uint256 newFee)`. Indexers reconstructing history will thank you.
- **Follow the standards exactly.** ERC-20's `Transfer` and `Approval` signatures are what every wallet and explorer watches for. A token that doesn't emit them is invisible to the ecosystem, even if it otherwise works.

**Done when** you can audit MamaTill against all four and name the one change Step 3 still owes a purely receiving transfer.

## Worked example 1: one Collected log, dissected
<!-- bite: 5209dd47-dd7d-4c7e-837c-ef35f3f34569 -->

Modelled structure — computed, not emitted on any chain. Ada, at `0x1111111111111111111111111111111111111111`, collects $250$:

1. **Topic zero:** Keccak-256 of `Collected(address,uint256)`, computed in this course's diagram script, is `0x8c22f554c81b54107cd95e734e4ef45767214974a540f34ea4a4f8c3fc7b13c3`.
2. **Topic one:** Ada's address, left-padded to 32 bytes — 24 zero bytes, then her 20 address bytes.
3. **Data:** the amount $250$ as one 32-byte word, ending in hex `0fa`.

Three parts, three jobs: topic zero says *what kind of announcement*, topic one says *whom to filter by*, and data carries *how much*, readable only after a log is fetched. A query for all of Ada's collections matches on topics zero and one without opening amounts at all.

## Seeing one log record's structure
<!-- bite: 4f955bc1-74bd-4b2d-a0b2-27972b62726a -->

The same record as a flow. Note where it ends: in a receipt that outside tools read, never back inside the contract that emitted it.

![One Collected log record: topic zero is the hash of the canonical signature Collected address uint256 computed in Python for this lesson, topic one is the customer address padded to 32 bytes, and the amount travels in the data field, after which the record lives in a transaction receipt committed with its block and not in contract storage](images/sol-event-topics.svg)

## Worked example 2: filtering by customer, scanning by amount
<!-- bite: f146610f-7be9-44fd-addf-55aaf0b6a6e6 -->

Modelled consumer trace over three `Collected` logs: Ada $250$, Ben $40$, Ada $250$ again.

1. **Query: Ada's collections.** Match topic zero (`Collected…`) and topic one (Ada padded) in one filter. Two logs return; a reader never opens the third.
2. **Query: collections of exactly $250$.** Amounts live in data, and queries cannot filter on data. The consumer fetches every `Collected` log in range by topic zero alone, then checks each data field by hand. Three logs fetched, two kept.
3. **Query: collections over $200$.** Same story, worse: data has no ordering a filter could use, so every log in range is fetched and checked.

Same records, three costs — decided at declaration time, when `customer` was marked and `amount` was not. That decision cannot be revisited for logs already emitted.

## Worked example 3: anonymous, and one slot freed
<!-- bite: 5b228fc3-ebb7-4735-9d48-2dbd8effc62b -->

A labelled fragment, modelled by counting topics:

```solidity
event Ping(address indexed who, uint256 indexed round, string note) anonymous;
```

1. Non-anonymous shape: topic zero, then `who`, then `round` — three topics, a `LOG3`. A third marked parameter would make four topics, the maximum.
2. Anonymous shape: no topic zero, so `who` and `round` are topics one and two — two topics, a `LOG2` — and a third marked parameter would still fit.
3. The price: nothing in the record says *Ping*. A listener matching two address-shaped topics cannot tell this event from any other anonymous announcement with the same shape.

One slot freed, one name surrendered. Rarely worth it outside code that is counting gas by the topic.

## Worked example 4: a reorg takes the credit back
<!-- bite: d564525f-6edb-4a26-af6e-e2b9e2559ccf -->

Modelled consumer trace, one step at a time:

1. A `Collected` log appears in block $100$. A naive consumer credits Ada's off-chain balance immediately.
2. Block $100$ is reorged out and replaced by a different block $100$ with no such log. The original log now reports `removed: true` to anyone who re-checks.
3. Ada's off-chain credit was built on an event that, in the surviving chain, never happened. The credit is fabricated — real money spoken for, backed by nothing.

Both defences from Step 6 prevent step 3: wait for confirmations before crediting, or track block hashes and roll the credit back when the chain disagrees. The contract emitted correctly throughout; the flaw was the consumer acting on an unconfirmed shout.

## The Solidity in this lesson
<!-- bite: 222f3712-af9b-4fc5-8984-257937be908e -->

1. **`event` declaration**: Names an announcement and marks which parameters become topics with `indexed`. MamaTill's three: `Collected`, `Withdrawn`, `PausedSet`.
2. **`emit`**: Writes an unmarked parameter into data and each marked one into its topic, producing a `LOG` record in the receipt. The contract keeps no copy it can read.
3. **Topic zero**: Keccak-256 of the canonical signature, kept whole — `Collected(address,uint256)` hashes to a value beginning `8c22f554…`, computed in Python here.
4. **`anonymous`**: Drops topic zero, freeing one topic slot and surrendering filter-by-name to shape matching.
5. **Log queries**: Topics are filterable (`eth_getLogs`, subscriptions); data is only readable after fetch. A 2048-bit bloom per block header skips definite misses, never definite hits.

## Common pitfalls and traps
<!-- bite: 730bb784-6382-4088-b328-9b76bba1b025 -->

1. **Reading your own events on-chain.** No opcode exists. If the contract needs the value next call, it belongs in storage.
2. **Marking amounts to make them searchable.** Amount queries are scans either way; the topic bought nothing but cost.
3. **Expecting a marked `string` back.** Its topic is a hash. Known strings can be matched; unknown ones cannot be recovered.
4. **Changing state silently.** A pause or transfer with no log is invisible to wallets, indexers and auditors.
5. **Acting on unconfirmed logs.** A reorg deletes the event, not your credit. Confirm first, or roll back by hash.
6. **Renaming a standard signature.** Wallets watch exact canonical signatures. Deviate, and your token is invisible to the ecosystem.
7. **Deciding topics late.** Marking is permanent for every log already emitted; consumers are built against the first version they ever saw.

## Check your understanding
<!-- bite: 5bffbb35-613c-4662-89dc-09d03195d219 -->

Try each one before you open the answer.

1. <!-- q: mcq id="516127f1" -->
   A non-anonymous event may mark at most how many parameters?
   - [ ] Four
   - [x] Three — topic zero plus three makes four topics in all
   - [ ] One

   <details><summary>Answer</summary>

   Three. Topic zero always occupies the first topic, leaving three for marked parameters; an anonymous event trades the name topic for a fourth marked slot.

   </details>

2. <!-- q: exact id="9b6c0e31" answer="2" -->
   `Collected(address, uint256)` marks only the customer. How many topics does one emitted log carry, topic zero included?

   <details><summary>Answer</summary>

   $2$: topic zero for the signature, topic one for the customer. The amount travels in data and adds no topic.

   </details>

3. <!-- q: gap id="94191758" answers="filterable" -->
   Only marked parameters are ___ by log queries; everything else must be read from data after a fetch.

   <details><summary>Answer</summary>

   Filterable. Topic matching is the whole query mechanism, which is why marking decisions are permanent and consequential.

   </details>

4. <!-- q: open id="bbce9413" -->
   A marked `string` parameter carries the label `OPEN`. A listener wants the label text from old logs. What can it get, and what can it never get?

   <details><summary>Answer</summary>

   Model answer: it gets the hash of `OPEN` in the topic, so it can recognise logs whose label it already knows. It can never recover the text itself from the log — the preimage is not stored anywhere in the record.

   </details>

5. <!-- q: mcq id="5b7f551b" -->
   A bloom filter check answers "maybe present" for a block. What has the node actually learned?
   - [x] Possibly a match — it must open the block and check properly
   - [ ] A definite match, safe to report to the caller
   - [ ] A definite miss, safe to skip the block

   <details><summary>Answer</summary>

   Only a possible match. Blooms never produce false negatives, so a miss proves absence — but a hit is merely suggestive and forces a real check.

   </details>

6. <!-- q: open id="e003ca87" -->
   Why can MamaTill not read back its own `Collected` logs in a later call to decide a refund?

   <details><summary>Answer</summary>

   Model answer: logs live in receipts, not in state, and no opcode loads them. Anything a later call must consult — a credit balance, say — has to be kept in storage, which is the expensive half of the trade.

   </details>

## Check your understanding: worked problems
<!-- bite: d5ea4121-167d-4b10-9250-838a59cc80fb -->

1. <!-- q: exact id="03a607d6" answer="7084f547" accept="0x7084f547" -->
   Type the first eight hex digits of topic zero for `Withdrawn(address,uint256)` — the Keccak-256 hash computed for this course, not executed on a chain.

   <details><summary>Answer</summary>

   `7084f547`. The full computed topic begins `7084f5476618d8e6…`; the first eight digits shown here identify it in the lesson's records.

   </details>

2. <!-- q: exact id="17df64b3" answer="3" -->
   An anonymous event marks three parameters. How many topics does each emitted log carry?

   <details><summary>Answer</summary>

   $3$. Anonymous events drop topic zero, so the three marked parameters are the whole topic list — and one of the four available slots stays empty.

   </details>

3. <!-- q: exact id="e91ddfd0" answer="32" -->
   A `Collected` log carries one unmarked `uint256` amount in its data field. Type the data length in bytes for that amount alone.

   <details><summary>Answer</summary>

   $32$. One ABI word: $32$ bytes, big-endian, amount $250$ ending in hex `0fa`.

   </details>

4. <!-- q: open id="df0c3c6f" -->
   A consumer credits a user on seeing a log in the newest block, then the block is reorged out and the log reports `removed: true`. State the consumer's error and both correct patterns, in two or three sentences.

   <details><summary>Answer</summary>

   Model answer: it acted on an unconfirmed log and granted credit for an event the surviving chain never contained. Wait for enough confirmations before acting, or track block hashes and roll back when the chain no longer matches.

   </details>

## Practice — independent task
<!-- bite: ba2d006a-e708-4536-acfd-e748945779e3 -->

1. Add `PausedSet` from Step 3 to MamaTill and emit it in `setPaused`. Then audit every state-changing function — collect, withdraw, pause, and the plain transfer into `receive` — and write one line on what each one announces or fails to announce.
2. In comments, predict the full topic-and-data structure of the log sequence for: Ada collects $250$, Ada withdraws $100$, the owner pauses the till. For each log give its topic count, its topic zero prefix, what sits in any further topic, and what sits in data.

**Done when** `PausedSet` is declared and emitted, your audit covers all four arrivals including the silent plain transfer, and your predicted prefixes read `8c22f554…`, `7084f547…` and `4533a56f…` in that order.

## Your project so far
<!-- bite: a451693d-49de-4187-9093-6610429c6345 -->

```text
mama-till/
└── src/MamaTill.sol ← lesson 05: v4 with Collected, Withdrawn and PausedSet emitted on every state change; written, not run
```

## Tradeoffs, limits and extensions
<!-- bite: 0a90e592-fbe6-43b7-bda1-6162b0810b57 -->

**Events are the chain's only push mechanism, and the only affordable way to record history.** Contracts write them and can never read them — which makes the marked-versus-unmarked decision permanent and consequential, because it determines what questions anyone will ever be able to ask about your contract's past. Each topic buys filterability at a per-topic price; anonymity buys a slot at the price of a name; confirmations buy safety at the price of latency, and hash-tracked rollback buys it back with work. Wide-range log queries stay slow by construction — the bloom filter only ever proves a block innocent, never guilty — so anything beyond trivial history belongs to a real indexer replaying these records.

## Before moving on
<!-- bite: 89eb667b-ee1c-4515-8395-9a525c632288 -->

MamaTill can now be heard: every collect, withdrawal and pause is a topic-filterable record in a receipt, its structure computed and dissected, its reorg hazards named. A single contract with disciplined doors and a voice is a complete small system — the natural next question is how such contracts grow by reusing each other's code without smuggling in hidden behaviour.

**Next:** [[languages/15-solidity/06-inheritance-and-libraries|06 — Inheritance and Libraries]]. MamaTill's checks and events start being inherited, and inheritance depth becomes a security property.

## Related
<!-- bite: dce4dead-808c-4d22-b389-82dee6af3ff6 -->
- [[web3/06-building-dapps/04-indexing-and-events|indexing and events]] — the consumer side
- [[languages/15-solidity/09-gas-optimisation|gas optimisation]] — logs vs storage as a design tool
- [[web3/02-ethereum-and-the-evm/02-the-evm|the EVM]] — the log opcodes

## About this lesson
<!-- bite: 7bcaffc2-bd1e-44a8-80d2-ca393661d0ae -->

- **Written, not run; hashes computed:** no compiler or EVM was available for this batch, so no log was ever emitted on a chain for these pages. Every topic zero and hash quoted — `Collected`, `Withdrawn`, `PausedSet`, the standard token `Transfer`, and the hashed `OPEN` label — was computed with the pure-Python Keccak-256 in `scripts/diagrams/solidity_course.py`, asserted there against fixed vectors and cross-checked with Node's built-in keccak-256 during authoring, and is labelled computed-not-executed wherever it appears. Gas figures for logs and topics are quoted from the earlier notes, not measured here.
- **Level:** Intermediate. The write-only side channel that every frontend, indexer and block explorer depends on.

*Source: [reference] — Aug 2026.*
