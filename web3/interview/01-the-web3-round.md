---
id: 7d797e78-6fd6-4c3b-9f01-d8fadd520382
kind: interview-bank
---

# Web3 Interview Questions: The Round

These questions test three things: whether you think like an attacker by default, whether you understand the machine underneath Solidity, and whether you're honest about what blockchains are good and bad at. Interviewers want calibration, not enthusiasm.

## Fundamentals

### What a blockchain solves
<!-- q: interview id="1bf548e0" level="intermediate" hot="2" -->

What problem does a blockchain actually solve?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Not double-spending as such, but *ordering*: spotting two conflicting spends is easy; agreeing worldwide on which came first, with no trusted clock or authority, is hard.
- With open membership you also get the Sybil problem: you can't count votes per identity, because identities are free to make.
- So influence is tied to something costly: computing work (proof of work) or money locked up (proof of stake).
- Lying then costs more than it earns.

**Follow-up:** Every cryptographic tool Bitcoin used existed by 1998. So what was new?

**Detail worth adding:** The contribution was economic, not cryptographic: making the right to write to the ledger expensive enough that honest behaviour is the profitable one. Hashing, signatures and Merkle trees were old; tying them to an incentive was the invention.

**Revise:** [[web3/01-foundations/02-the-double-spend-problem|The Double-Spend Problem]].

</details>

### When not to use a blockchain
<!-- q: interview id="41a7a1fc" level="intermediate" hot="2" -->

When would you *not* use a blockchain?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Almost always.
- If any party could be trusted to run the database, use a database: faster, cheaper, private, and you can fix mistakes.
- A blockchain buys exactly one property: no administrator.
- That property is worth its cost only when the parties truly can't agree on anyone to trust.

**Follow-up:** A client wants to track food supply chains "on the blockchain" so records can't be faked. What's the flaw?

**Detail worth adding:** The chain guarantees a record wasn't *changed* after it was written, not that it was ever *true*. Someone scans a QR code onto a pallet of the wrong goods and the lie becomes permanent. Where data comes from in the real world is the weak point, and a chain does nothing for it.

**Revise:** [[web3/08-the-honest-assessment/01-what-blockchains-are-actually-good-for|What Blockchains Are Actually Good For]].

</details>

### UTXO versus accounts
<!-- q: interview id="d1acb56f" level="intermediate" hot="1" -->

What's the difference between the UTXO model and the account model?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- UTXO (Bitcoin) stores no balances: value sits in separate unspent outputs, each spent whole, with change sent back.
- The account model (Ethereum) is a map of addresses to balances and state that changes in place.
- UTXO runs in parallel easily, since transactions spending different outputs can't conflict, and it protects against replays for free.
- Accounts suit contracts with state, but need a nonce on each transaction precisely because they lost that replay protection.

**Follow-up:** How does this explain Ethereum running transactions one at a time, and what did Solana do about it?

**Detail worth adding:** With shared mutable accounts, any transaction might touch any state, so Ethereum executes them in order. Solana makes each transaction declare up front which accounts it will touch, so transactions with no accounts in common run in parallel: an attempt to win back UTXO's parallelism inside an account model.

**Revise:** [[web3/01-foundations/04-blocks-chains-and-state|Blocks, Chains and State]].

</details>

### What the Merge changed
<!-- q: interview id="d82a2151" level="beginner" hot="1" -->

What did Ethereum's Merge change?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Only consensus: from proof of work to proof of stake.
- About 99.95% less energy.
- Much lower issuance of new ether.
- No change to throughput or fees.

**Follow-up:** So what *does* make Ethereum cheaper to use?

**Detail worth adding:** Rollups. They run transactions off the main chain and post compressed data or proofs back to it, and changes like blobs (EIP-4844) made posting that data cheap. Anyone who expected the Merge to make Ethereum fast or cheap misunderstood what it was.

**Revise:** [[web3/05-beyond-ethereum/02-layer-2s-and-rollups|Layer 2s and Rollups]].

</details>

## The EVM

### Storage, memory and calldata
<!-- q: interview id="040cdf1b" level="intermediate" hot="2" -->

Walk me through storage, memory and calldata in the EVM.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Storage persists between calls and is expensive: about 20,000 gas to create a slot, 2,100 to read one cold.
- Memory lasts one call and is cheap (about 3 gas a word), but its cost grows quadratically as it expands.
- Calldata is the transaction's read-only input, the cheapest to read.
- A `storage` local variable is a reference to the slot; a `memory` local copied from storage is a separate copy.

**Follow-up:** A function loads a struct from storage into a `memory` variable, changes a field and returns. What happened on-chain?

**Detail worth adding:** Nothing. The function changed a copy in memory, which disappears when the call ends. It compiles, runs and silently does nothing, which is why this is the real question behind the definitions. Declare the local as `storage` to change the stored struct.

**Revise:** [[web3/03-smart-contracts-with-solidity/03-storage-memory-calldata|Storage, Memory and Calldata]].

</details>

### Why gas exists
<!-- q: interview id="9c5cda2c" level="intermediate" hot="1" -->

Why does gas exist?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The halting problem: you can't tell in general whether a program will finish.
- Every node runs every transaction, so an endless loop would be a denial-of-service attack on the whole network.
- Gas turns an unanswerable question into an economic one: instead of proving a program stops, you cap its budget.
- It also prices resources: storage burdens every node forever, so it costs far more than arithmetic.

**Follow-up:** A transaction reverts. What happens to the gas it used?

**Detail worth adding:** It's still paid. A revert undoes the state changes but not the gas spent. That asymmetry is what makes spam expensive: an attacker can't flood the network with failing transactions for free.

**Revise:** [[web3/02-ethereum-and-the-evm/03-gas-and-fees|Gas and Fees]].

</details>

### DELEGATECALL
<!-- q: interview id="568220dc" level="advanced" hot="1" -->

What does `DELEGATECALL` do, and why is it dangerous?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It runs another contract's code in *your* contract's storage.
- `msg.sender` and `msg.value` stay those of your caller.
- It's how libraries and every proxy contract work.
- It's dangerous because the code you delegate to can write any of your storage slots, so delegating to untrusted code hands it everything.

**Follow-up:** What rule keeps `DELEGATECALL` safe in practice?

**Detail worth adding:** Only delegate to code you control and have audited, at an address users can't choose, and treat changing that address as a governance action (a timelock, a multisig). Never delegate to an address passed in by a caller, which is a one-line total compromise.

**Revise:** [[web3/03-smart-contracts-with-solidity/08-upgradeability-and-proxies|Upgradeability and Proxies]].

</details>

## Security

### Reentrancy
<!-- q: interview id="70add2f9" level="advanced" hot="2" -->

Explain reentrancy and how you'd prevent it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An external call hands control to the other contract; if your state wasn't updated first, it can call back in and see the old state, for example withdrawing again before its balance was set to zero.
- Fix it with Checks-Effects-Interactions: check, update your state, *then* call out.
- Add a `nonReentrant` guard as a backup.
- `.transfer()`'s 2,300-gas limit is not the answer: it breaks smart-contract wallets, and gas prices of operations get changed.

**Follow-up:** You've put `nonReentrant` on `withdraw`. How can reentrancy still get you?

**Detail worth adding:** Three variants. Cross-function: the guard is on `withdraw` but not on `transfer`, which reads the same balance. Cross-contract: each contract's guard holds, but the system's invariant across them doesn't. Read-only: an attacker re-enters a `view` function during your inconsistent moment, so a *different* protocol reads a wrong price from you. Knowing these separates candidates.

**Revise:** [[web3/04-smart-contract-security/02-reentrancy|Reentrancy]].

</details>

### Where the money was lost
<!-- q: interview id="a7197df5" level="intermediate" hot="2" -->

Where has most of the money actually been lost in crypto hacks?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Not reentrancy.
- Access control and operational failures dominate: Ronin ($625M) was stolen keys and permissions never revoked; Parity ($280M frozen) was an uninitialised library.
- Then oracle and price manipulation.
- Bridges alone account for most of the largest losses.

**Follow-up:** What does that tell you about where security effort should go?

**Detail worth adding:** The field's attention goes to clever bug classes, but the losses come from operations: key management, stale permissions, and trusting a number someone can manipulate. Audits of the code matter, but so do who holds the keys, how upgrades are approved and what happens when a signer leaves.

**Revise:** [[web3/04-smart-contract-security/08-case-studies|Case Studies]].

</details>

### Flash loans
<!-- q: interview id="b0421c55" level="advanced" hot="2" -->

How would a flash loan break my protocol?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A flash loan lends any amount with no collateral, as long as it's repaid in the same transaction.
- So any check based on a balance, a share of supply, voting weight or a spot price can be defeated for a small fee.
- "Only large holders can do this" is not a security control.
- The classic attack: borrow, push an AMM pool's reserves out of balance (which *is* its price), call a protocol that reads that price as truth, repay.

**Follow-up:** How do you defend against price manipulation?

**Detail worth adding:** Use a real oracle with staleness checks; or a time-weighted average price (though a thin pool is still cheap to hold off-balance for a while); add sanity bounds on how far a price may move; or design so you never need an outside price at all, which is what Uniswap's core does.

**Revise:** [[web3/04-smart-contract-security/05-oracle-and-price-manipulation|Oracle and Price Manipulation]].

</details>

### Controls that aren't controls
<!-- q: interview id="64477ecb" level="intermediate" hot="1" -->

Name two Solidity features that look like security controls but aren't.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `tx.origin` for authorization: `msg.sender` is the immediate caller, `tx.origin` is the wallet that started the whole chain of calls.
- Checking `tx.origin == owner` passes whenever the owner is the one who started the transaction, whatever contract is calling you.
- `private` variables: `private` only stops other contracts reading the variable in code.
- Anyone can read every storage slot with `eth_getStorageAt`, and bytecode is public, so nothing on a public chain is confidential.

**Follow-up:** Show how an attacker exploits a `tx.origin` check.

**Detail worth adding:** They deploy a contract that does something tempting (claim a free NFT) and trick the owner into calling it. That contract then calls your contract's `withdrawAll`. `tx.origin` is still the owner, so the check passes and the funds go to the attacker. Use `msg.sender` for authorization.

**Revise:** [[web3/04-smart-contract-security/index|Smart Contract Security]].

</details>

### Upgrading a proxy
<!-- q: interview id="ee4eb57d" level="advanced" hot="1" -->

What breaks when you upgrade a proxy contract?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Storage layout: the order variables are declared in the implementation decides which of the *proxy's* storage slots it reads.
- Reordering, retyping or removing a variable makes the new code read old data as something else.
- So: only append new variables, and reserve a `__gap` array for future ones.
- Keep proxy metadata in the ERC-1967 slots, and compare storage layouts automatically in CI.

**Follow-up:** Why must the implementation's constructor call `_disableInitializers()`?

**Detail worth adding:** Otherwise anyone can call `initialize` on the implementation contract itself, become its owner, and use that to destroy it or misuse it, which breaks every proxy pointing at it. That's the Parity freeze. One line in the constructor prevents it.

**Revise:** [[web3/03-smart-contracts-with-solidity/08-upgradeability-and-proxies|Upgradeability and Proxies]].

</details>

### Testing a contract
<!-- q: interview id="e1576ca8" level="intermediate" hot="1" -->

How do you test a smart contract?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Foundry, with unit tests first.
- Fuzz tests by default: one line, and the fuzzer tries zero, one wei, the maximum and everything between.
- Invariant tests: state a property that must hold after any sequence of calls ("total deposits equal the contract's balance") and let the fuzzer attack it.
- Fork tests against real mainnet contracts you integrate with.
- A static analyser such as Slither in CI.

**Follow-up:** What do invariant tests catch that unit tests can't?

**Detail worth adding:** Multi-step exploits, where every call on its own is fine and only a particular combination breaks the system. Unit tests check the sequences you thought of; an invariant fuzzer explores sequences you didn't, which is exactly where real exploits live.

**Revise:** [[web3/03-smart-contracts-with-solidity/10-testing-and-tooling|Testing and Tooling]].

</details>

## Building dapps

### Showing transaction history
<!-- q: interview id="5ebaa3e2" level="intermediate" hot="2" -->

How do you show a user their transaction history?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- You can't just ask the chain: it has no query language, only point lookups and log searches over limited block ranges.
- You need an indexer: replay the contract's event logs into a database like PostgreSQL and serve the history from there.
- Options: The Graph, Ponder, or a provider's ready-made API.
- The indexer must handle blocks that get undone.

**Follow-up:** What are reorgs, and how does an indexer deal with them?

**Detail worth adding:** A reorg replaces recent blocks with a different chain, so events you indexed can un-happen. Either wait for finality before indexing, or store each block's hash and, when a new block's parent doesn't match, unwind the rows from the orphaned blocks. Ignoring `log.removed` is the standard bug in hand-written indexers.

**Revise:** [[web3/06-building-dapps/04-indexing-and-events|Indexing and Events]].

</details>

### The states of a transaction
<!-- q: interview id="d28984bf" level="intermediate" hot="1" -->

What states can a transaction be in, from the user's side?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Idle, waiting for the user to sign, or rejected by the user.
- Pending in the mempool.
- Mined and succeeded, or mined and reverted.
- Dropped, or replaced by another transaction with the same nonce.
- Even success can be undone briefly by a reorg until the block is final.

**Follow-up:** Which state do UIs most often get wrong?

**Detail worth adding:** Mined and reverted. The transaction made it into a block, so at network level it "succeeded", but it failed at the application level and the user still paid gas. A UI that shows "Success" as soon as a receipt arrives, without checking `status`, lies to the user.

**Revise:** [[web3/06-building-dapps/01-the-dapp-architecture|The Dapp Architecture]].

</details>

### Is your dapp decentralised
<!-- q: interview id="cf22941c" level="intermediate" hot="1" -->

Is your dapp actually decentralised?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Honestly, mostly not.
- The contract is; the RPC provider, indexer, frontend hosting, domain name and storage gateway usually aren't.
- Infura has blocked addresses, and its outages have taken down large parts of the ecosystem.
- Each centralised piece is a place where users can be censored or locked out.

**Follow-up:** What one question decides whether that matters?

**Detail worth adding:** "If our company disappears, can users still get their assets out?" Publishing verified source code on Etherscan gives users a way to call the contract directly without your frontend, which is a real escape hatch that costs nothing to provide.

**Revise:** [[web3/06-building-dapps/01-the-dapp-architecture|The Dapp Architecture]].

</details>

### Randomness on-chain
<!-- q: interview id="354bd8ce" level="advanced" hot="1" -->

How do you get randomness on-chain?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- You don't, natively: everything available is predictable or can be influenced by the block proposer.
- `block.timestamp` is set by the proposer; `prevrandao` can be biased by a proposer skipping their slot.
- Use a verifiable random function service such as Chainlink VRF.
- Or commit-reveal: users commit to a hidden value first and reveal it later.

**Follow-up:** Your lottery uses a perfect random source but picks the winner in the same transaction as the entry. What goes wrong?

**Detail worth adding:** The attacker enters from a contract that checks the result and reverts if it lost, paying only gas for each try until it wins. Any randomness resolved in the same transaction as the entry is defeated, whatever the source. Split entry and draw into separate transactions.

**Revise:** [[web3/06-building-dapps/06-oracles|Oracles]].

</details>

## Judgement

### Optimistic or zk rollups
<!-- q: interview id="5b315463" level="advanced" hot="1" -->

Compare optimistic rollups and zk rollups.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Optimistic rollups assume transactions are valid and allow a 7-day window for anyone to post a fraud proof, hence 7-day withdrawals.
- zk rollups prove every batch valid with a cryptographic proof, so finality is immediate once the proof is checked.
- zk proofs cost more to produce; they ask you to trust less.
- Both settle to Ethereum, which is what makes them more than separate chains.

**Follow-up:** What should you check about a rollup's trust beyond its proof system?

**Detail worth adding:** Most run a single sequencer, which can censor or reorder transactions but not steal funds. Check whether users can force a transaction in through Ethereum if the sequencer ignores them, and who holds the upgrade keys, since an upgrade can change any rule. L2Beat's stages track exactly this.

**Revise:** [[web3/05-beyond-ethereum/02-layer-2s-and-rollups|Layer 2s and Rollups]].

</details>

### Why bridges get hacked
<!-- q: interview id="ee2db7f0" level="advanced" hot="2" -->

Why do bridges get hacked so often?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A chain can't see another chain, so someone has to vouch for what happened on the other side.
- Most bridges use a small multisig, so hundreds of millions of dollars sit behind a handful of keys.
- All the bridged value sits in one contract, which makes it a huge single target.
- Two chains and two codebases mean twice the places to get it wrong.

**Follow-up:** Ronin was "5 of 9 signers". How did one attacker get 5?

**Detail worth adding:** Four keys were held by one company, and a fifth was reachable through delegated access that was never revoked. Count independent signers, not keys. The lasting fix is light-client verification, one chain checking the other's consensus directly, made affordable by zk proofs.

**Revise:** [[web3/05-beyond-ethereum/06-bridges-and-interoperability|Bridges and Interoperability]].

</details>

### Your view on the industry
<!-- q: interview id="02dae747" level="intermediate" hot="1" -->

What's your honest view of the web3 industry?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The engineering is genuinely interesting.
- The use cases that survive scrutiny are narrower than the marketing says.
- Most of the value created so far has been financial and speculative.
- There's real, under-reported everyday use of stablecoins in places where local currencies have failed.

**Follow-up:** What is the interviewer actually testing with this question?

**Detail worth adding:** Calibration, not enthusiasm. Uncritical cheerleading and blanket dismissal both sound like someone who hasn't thought it through. Naming what doesn't work is what shows you understand what does.

**Revise:** [[web3/08-the-honest-assessment/01-what-blockchains-are-actually-good-for|What Blockchains Are Actually Good For]].

</details>

## Related
- [[web3/index|The web3 course]]
- [[web3/04-smart-contract-security/index|Smart contract security]]: most of the hard questions live here
- [[INTERVIEW|Interview Prep Index]]
