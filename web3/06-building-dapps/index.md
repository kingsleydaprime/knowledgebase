# Building Dapps

**A dapp (decentralised application) is an ordinary web app whose core state and rules live in smart contracts on a blockchain.**

This section is how the contract layer connects to an actual product — and the constraints (no query language, seconds-long writes that can fail after payment, a hosted RPC in the middle) that shape every dapp architecture.

**The lesson that saves the most rework is [[web3/06-building-dapps/04-indexing-and-events|Indexing and Events]].** Discovering that you cannot query a blockchain _after_ designing your product is a common and expensive surprise.

## What you'll be able to do

By the end of this section you will be able to:

- draw a dapp's real architecture and decide what goes on-chain and what goes in a database;
- connect wallets, and tell connection from authentication;
- read and write chain state safely, modelling every state a transaction can be in;
- index events into a queryable store, and handle reorgs;
- choose decentralised storage and oracles knowing what each one trusts;
- use account abstraction: sponsored gas, session keys and social recovery.

## Reading order

1. [[web3/06-building-dapps/01-the-dapp-architecture|01 — The Dapp Architecture]] — the real diagram, what belongs on-chain vs in Postgres, the stack as of 2026, and **counting the centralised components**
2. [[web3/06-building-dapps/02-wallets-and-connection|02 — Wallets and Connection]] — what a wallet is, connection vs authentication, the three signature types, **and the UX problems with no good answer yet**
3. [[web3/06-building-dapps/03-reading-and-writing-chain-state|03 — Reading and Writing Chain State]] — the RPC surface, multicall, simulate-before-send, and **the seven-state transaction machine most dapps model as two**
4. [[web3/06-building-dapps/04-indexing-and-events|04 — Indexing and Events]] — **why you cannot query a blockchain**, the indexer pipeline, reorg handling, and designing contracts to be indexable
5. [[web3/06-building-dapps/05-decentralised-storage|05 — Decentralised Storage]] — IPFS solves integrity, not persistence; Arweave, fully on-chain, and **why NFT images disappear**
6. [[web3/06-building-dapps/06-oracles|06 — Oracles]] — the trust you can't avoid, the Chainlink checks everyone omits, and **why there is no safe on-chain randomness**
7. [[web3/06-building-dapps/07-account-abstraction|07 — Account Abstraction]] — ERC-4337 and EIP-7702, sponsored gas, session keys, social recovery — and where it stands

## Related

- [[web3/index|Web3]] — the whole subject
- [[web3/frameworks/javascript/index|JavaScript/TypeScript for Web3]] — viem, wagmi, the code
- [[frontend/index|Frontend]] — the 90% of a dapp that's ordinary web development
- [[web3/03-smart-contracts/index|Smart Contracts]] and [[languages/15-solidity/index|Solidity]] — the other side of the wire

## About this section

- **Level:** intermediate; Account Abstraction is advanced.
- **Sources:** written from published reference material (specifications, EIPs, documentation and post-mortems), not from shipping production contracts.
