# Web3 Foundations

**Blockchain foundations are the ideas every chain is built on: the problem blockchains solve, the cryptography they use, how they store state, who gets to write, and how it all reaches the network.**

This is the layer everything else assumes. It covers what problem blockchains solve, the primitives they're built from, how state is represented, who gets to write, and how it all reaches the network. Chain-agnostic — nothing here is specific to Ethereum.

If you read only two lessons here, read **02** (the problem) and **05** (the answer).

## What you'll be able to do

By the end of this section you will be able to:

- say what web3 actually claims, and test a blockchain proposal against it;
- explain the double-spend problem and why Sybil resistance is the real difficulty;
- use hashes, Merkle proofs, signatures and HD wallets (BIP-32/39/44) as a blockchain does;
- compare UTXO and account models, and PoW, PoS and BFT consensus by what an attack costs;
- explain gossip, the mempool, node types and RPC providers, and what a token or NFT really is.

## Reading order
1. [[web3/01-foundations/01-what-web3-actually-is|01 — What Web3 Actually Is]] — the vocabulary disentangled, the one technical claim underneath all of it, what you give up to get it, and the test that kills most blockchain proposals
2. [[web3/01-foundations/02-the-double-spend-problem|02 — The Double-Spend Problem]] — why ordering (not detection) is the hard part, why Sybil resistance is the real problem, what was tried before 2008 and why it failed
3. [[web3/01-foundations/03-cryptographic-primitives|03 — The Cryptographic Primitives]] — hashes as *identity*, Merkle proofs, recoverable signatures, and BIP-32/39/44. Assumes [[cybersecurity/05-cryptography/index|Cryptography]] and covers only what's blockchain-specific
4. [[web3/01-foundations/04-blocks-chains-and-state|04 — Blocks, Chains and State]] — block anatomy, why immutability is economic, **UTXO vs the account model**, and why state is derived rather than stored
5. [[web3/01-foundations/05-consensus|05 — Consensus — Who Gets to Write]] — PoW, PoS and BFT read through one question: *what does an attack cost and who does it cost?* Plus what a 51% attack can and cannot do
6. [[web3/01-foundations/06-networking-and-nodes|06 — The Network Layer — Nodes, Gossip and the Mempool]] — gossip, the public mempool, node types, client diversity, and **the RPC-provider centralisation under most dapps**
7. [[web3/01-foundations/07-tokens-coins-and-nfts|07 — Tokens, Coins and NFTs]] — a token is a row in a mapping; the approve footgun; decimals; and what an NFT actually is, said plainly

## Related
- [[web3/index|Web3]] — the whole subject
- [[web3/02-ethereum-and-the-evm/index|Ethereum and the EVM]] — the next layer up
- [[architecture/04-distributed-systems/index|Distributed Systems]] — the parent field
- [[cybersecurity/05-cryptography/index|Cryptography]] — the primitives, properly

## About this section

- **Level:** beginner to advanced. Consensus is advanced.
- **Sources:** written from published reference material (specifications, EIPs, documentation and post-mortems), not from shipping production contracts.
