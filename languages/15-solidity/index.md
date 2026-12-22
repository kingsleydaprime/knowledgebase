# Solidity

## What Solidity is

**Solidity is the main programming language for writing smart contracts: programs that live on Ethereum and other EVM blockchains, hold money, and move it by their own rules.**

Solidity is a small, ordinary-looking language pointed at a very strange computer, and most of what surprises you is the EVM showing through: storage that costs money, money attached to calls, code anybody can call and nobody can patch. This subject teaches the language on one running project, MamaTill, a stall till that takes payments and credits customers, from its first Foundry build to a token, a proxy upgrade and a full test suite.

The ideas underneath, what a smart contract is, what token standards promise and how upgrades work, are taught without code in [[web3/03-smart-contracts/index|web3: Smart Contracts]]. This subject is where they become Solidity, the same way [[languages/06-python/index|Python]] is a language subject that [[backend/index|Backend]] uses.

**Read [[web3/04-smart-contract-security/index|Smart Contract Security]] alongside this one, not after it.** The security material isn't an advanced topic here; it's part of learning the language.

## By the end you'll be able to

- install Foundry, pin the compiler, and build and test a project with `forge`;
- write Solidity: types, errors, visibility, functions, modifiers, events and inheritance;
- use storage, memory and calldata correctly, and avoid the reference-versus-copy trap;
- call any ERC-20 safely with measured deltas and `SafeERC20`, and build an ERC-4626 vault on OpenZeppelin;
- upgrade a contract through a UUPS proxy without breaking its storage;
- optimise gas where it is worth it, and test with Foundry fuzzing and invariants;
- assemble a token, a proxy upgrade and a full test-suite specification in the capstone.

## Lessons

**Getting started**

0. [[languages/15-solidity/00-introduction|00 — Introduction to Solidity]] — what Solidity is for, where it runs, the five key ideas and the route through this subject
1. [[languages/15-solidity/01-installing-and-setting-up-foundry|01 — Installing and Setting Up Foundry]] — `foundryup` per OS, the `solc` 0.8 version table, VS Code with the Solidity extension, `forge init` in `mama-till/`, a first build and a first passing test

**The language**

2. [[languages/15-solidity/02-solidity-fundamentals|02 — Solidity Fundamentals]] — the language, assuming you can already program. Types, globals, errors, visibility, and the 0.8 arithmetic change that made SafeMath obsolete
3. [[languages/15-solidity/03-storage-memory-calldata|03 — Storage, Memory and Calldata]] — **the reference-vs-copy rule that silently does nothing**, caching storage in loops, memory's quadratic cost, and transient storage
4. [[languages/15-solidity/04-functions-modifiers-visibility|04 — Functions, Modifiers and Visibility]] — four-byte selectors, what modifiers compile to, `receive`/`fallback`, and why `.transfer()` is deprecated advice
5. [[languages/15-solidity/05-events-and-logs|05 — Events and Logs]] — the write-only side channel; indexed vs not; the bloom filter and why `eth_getLogs` is slow; reorg safety
6. [[languages/15-solidity/06-inheritance-and-libraries|06 — Inheritance, Libraries and Composition]] — C3 linearisation, what `library` really compiles to, and why inheritance depth is a security property here

**Tokens and upgrades, applied**

7. [[languages/15-solidity/07-token-standards-in-solidity|07 — Token Standards in Solidity]] — the ERC-20 interface, `SafeERC20` on every call, the measured deposit, guarded NFT receivers, and an ERC-4626 vault with a virtual offset
8. [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|08 — Upgradeability and Proxies in Solidity]] — the delegating fallback, append-only layouts checked with `forge inspect`, initialisers, the implementation lock and UUPS

**Cost and confidence**

9. [[languages/15-solidity/09-gas-optimisation|09 — Gas Optimisation]] — the wins worth taking, in order, and the ones that trade safety for pennies
10. [[languages/15-solidity/10-testing-and-tooling|10 — Testing and Tooling]] — Foundry, and **why fuzzing and invariant testing are the baseline here rather than advanced practice**

**Capstone — MamaTill, assembled**

11. [[languages/15-solidity/11-capstone-1-tillshare-token|11 — Capstone 1: TillShare Token]] — capstone assembly: the TillShare token v9, role inheritance plus measured deposits, ledger modelled with supply conserved
12. [[languages/15-solidity/12-capstone-2-proxy-upgrade|12 — Capstone 2: Proxy Upgrade]] — capstone walkthrough: the proxy upgrade v10, V1→V2 appended slot by slot, collision modelled, ERC-1967 slot computed
13. [[languages/15-solidity/13-capstone-3-test-suite-specification|13 — Capstone 3: Test Suite Specification]] — capstone specification: the v11 test suite: enumerated units, fuzz round trips, solvency and supply invariants, pinned fork

**Interview bank:** [[languages/15-solidity/interview/index|Solidity interview bank]] — language and storage; tokens, proxies and gas.

## Where the tools are

`languages/` teaches the language; the tools around it have a reference page:

### → **[[web3/frameworks/solidity/index|web3/frameworks/solidity/]]** — Foundry's other commands, Hardhat, OpenZeppelin, Slither and Aderyn

## Related

- [[web3/index|Web3]] — the subject Solidity serves: blockchains, the EVM, security, dapps
- [[web3/03-smart-contracts/index|Smart Contracts]] — what a contract is, token standards and proxies, without code
- [[web3/04-smart-contract-security/index|Smart Contract Security]] — read in parallel
- [[web3/frameworks/rust/index|Rust for web3]] — the other major contract language
- [[languages/index|Languages]] — every language subject

## About this subject

- **Level:** beginner to advanced. Foundry set-up and fundamentals are beginner; proxies and the proxy capstone are advanced.
- **Sources:** written from published reference material (the Solidity documentation and release notes, the Foundry book, OpenZeppelin v5, EIPs and post-mortems), not from shipping production contracts.
- **Checked:** not run yet. Neither Foundry nor `solc` is installed on the authoring machine, so every contract, command and test is written, not compiled or run. Selectors, C3 orderings, storage slots, token traces, vault share maths and invariant sequences are computed in Python in `scripts/diagrams/solidity_course.py` and asserted there; gas figures are quoted, not measured.
- **Not covered yet:** Yul and inline assembly in depth, deployment scripts and verification as lessons, and Vyper (named on the toolchain page).
