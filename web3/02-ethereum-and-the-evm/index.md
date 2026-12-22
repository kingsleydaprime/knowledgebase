# Ethereum and the EVM

**Ethereum is a blockchain that runs programs, and the EVM (Ethereum Virtual Machine) is the computer those programs run on.**

Ethereum is the reference implementation of "blockchain as a computer" rather than "blockchain as a ledger" — and the EVM is now a target that dozens of other chains implement, so learning it once transfers widely.

Read [[web3/01-foundations/index|Web3 Foundations]] first. Lessons **02** and **05** are the ones that change how you write Solidity.

## What you'll be able to do

By the end of this section you will be able to:

- describe Ethereum's state transition, account model and transaction fields;
- explain the EVM's four data locations and their costs, and what DELEGATECALL does;
- read a fee under EIP-1559 and avoid the out-of-gas, stuck-nonce and griefing failures;
- explain transaction types, PBS and the adversarial mempool;
- lay out storage slots, packing and mapping hashes, and say why reordering a variable breaks an upgrade;
- read Ethereum roadmap claims sceptically.

## Reading order

1. [[web3/02-ethereum-and-the-evm/01-the-world-computer|01 — Ethereum as a State Machine]] — σ(t+1) = Υ(σ(t), T), the account model, transaction fields, and why a revert refunds state but not gas
2. [[web3/02-ethereum-and-the-evm/02-the-evm|02 — The EVM]] — a 256-bit stack machine: **the four data locations and their costs**, the opcodes worth knowing (especially `DELEGATECALL`), precompiles, and why deployment runs init code
3. [[web3/02-ethereum-and-the-evm/03-gas-and-fees|03 — Gas and Fees]] — the halting problem priced; EIP-1559's burn; where gas actually goes; and the failure modes (out-of-gas, stuck nonces, gas griefing)
4. [[web3/02-ethereum-and-the-evm/04-transactions-and-the-mempool|04 — Transactions and the Mempool]] — the three nonce bugs, transaction types through EIP-7702, PBS, and why the mempool is adversarial
5. [[web3/02-ethereum-and-the-evm/05-storage-layout-and-the-state-trie|05 — Storage Layout and the State Trie]] — slots, packing, how mappings are hashed, **why reordering a variable can brick an upgrade**, and the Merkle Patricia Trie
6. [[web3/02-ethereum-and-the-evm/06-the-ethereum-roadmap|06 — The Ethereum Roadmap]] — what shipped vs what's promised, and how to read roadmap claims sceptically. **The lesson most likely to go out of date**

## Related

- [[web3/index|Web3]] — the whole subject
- [[web3/03-smart-contracts/index|Smart Contracts]] and [[languages/15-solidity/index|Solidity]] — writing for this machine
- [[compilers/10-bytecode-and-virtual-machines|Bytecode and Virtual Machines]] — the general category the EVM belongs to
- [[build-your-own-shit/15-your-own-smart-contract-vm|Your Own Smart Contract VM]] — the fastest way to make this section concrete

## About this section

- **Level:** intermediate to advanced. The EVM and Storage Layout lessons are advanced.
- **Sources:** written from published reference material (specifications, EIPs, documentation and post-mortems), not from shipping production contracts.
