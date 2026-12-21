# Beyond Ethereum

**Beyond Ethereum is the rest of the blockchain landscape, and the scaling problem that produced most of it.**

Read [[web3/02-ethereum-and-the-evm/index|Ethereum and the EVM]] first — most of these designs are best understood as different answers to constraints Ethereum made visible.

## What you'll be able to do

By the end of this section you will be able to:

- explain the scalability trilemma and deflate a TPS claim;
- compare optimistic and zk rollups, rollups and sidechains, and spot sequencer centralisation;
- explain what zero-knowledge proofs give, and SNARKs versus STARKs;
- compare Solana's and Bitcoin's designs with Ethereum's;
- evaluate a bridge, and size up any chain with a six-question checklist.

## Reading order
1. [[web3/05-beyond-ethereum/01-the-scalability-trilemma|01 — The Scalability Trilemma]] — why throughput is capped by the weakest verifier, how to deflate a TPS claim, and how rollups escape the constraint (partly)
2. [[web3/05-beyond-ethereum/02-layer-2s-and-rollups|02 — Layer 2s and Rollups]] — optimistic vs zk, rollup vs sidechain, and **the sequencer centralisation everyone glosses over**. Where you should actually be building
3. [[web3/05-beyond-ethereum/03-zero-knowledge-proofs|03 — Zero-Knowledge Proofs]] — why **succinctness matters more than the zero-knowledge part**, SNARKs vs STARKs, what's deployed, and the under-constraining footgun
4. [[web3/05-beyond-ethereum/04-solana-and-the-alternative-model|04 — Solana and the Alternative Model]] — parallel execution via declared accounts, Proof of History, rent — and an honest ledger of what the speed costs
5. [[web3/05-beyond-ethereum/05-bitcoin-and-utxo|05 — Bitcoin and the UTXO Model]] — UTXO properly, why Script's limits are refusals rather than oversights, Taproot and Lightning, and the block-size war
6. [[web3/05-beyond-ethereum/06-bridges-and-interoperability|06 — Bridges and Interoperability]] — **the worst security record in the field, and why it's structural.** How to evaluate one
7. [[web3/05-beyond-ethereum/07-other-chains|07 — The Rest of the Landscape]] — Cosmos/IBC, Polkadot, Move, Near, Cardano — and a six-question checklist for any chain you've never heard of

## Related
- [[web3/index|Web3]] — the whole subject
- [[web3/06-building-dapps/index|Building Dapps]] — building on top of all this
- [[web3/frameworks/rust/index|Rust for web3]] — Solana, CosmWasm, ink!
- [[architecture/04-distributed-systems/index|Distributed Systems]]

## About this section

- **Level:** intermediate to advanced.
- **Sources:** written from published reference material (specifications, EIPs, documentation and post-mortems), not from shipping production contracts.
