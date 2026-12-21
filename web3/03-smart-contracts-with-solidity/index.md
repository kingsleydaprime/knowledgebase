# Smart Contracts with Solidity

**A smart contract is a program stored on a blockchain that holds and moves money by its own rules; Solidity is the main language for writing them for the EVM in [[web3/02-ethereum-and-the-evm/index|Ethereum and the EVM]].**

Solidity is a small language pointed at a very strange computer — most of what surprises you is the EVM showing through.

**Read [[web3/04-smart-contract-security/index|Smart Contract Security]] alongside this one, not after it.** The security material isn't an advanced topic here; it's part of learning the language.

The lessons build one project, the MamaTill contract, from v1 to v11; the last three lessons are a capstone: the TillShare token, a proxy upgrade and a test-suite specification.

## What you'll be able to do

By the end of this section you will be able to:

- write Solidity: types, errors, visibility, functions, modifiers, events and inheritance;
- use storage, memory and calldata correctly, and avoid the reference-versus-copy trap;
- implement and safely call ERC-20, 721, 1155 and 4626 tokens;
- upgrade a contract through a proxy without breaking its storage;
- optimise gas where it is worth it, and test with Foundry fuzzing and invariants;
- assemble a token, a proxy upgrade and a full test-suite specification in the capstone.

## Reading order
1. [[web3/03-smart-contracts-with-solidity/01-what-a-smart-contract-is|01 — What a Smart Contract Is]] — immutable, public, permissionless, holding money; what contracts genuinely can't do; and why "code is law" was tested once and lost
2. [[web3/03-smart-contracts-with-solidity/02-solidity-fundamentals|02 — Solidity Fundamentals]] — the language, assuming you can already program. Types, globals, errors, visibility, and the 0.8 arithmetic change that made SafeMath obsolete
3. [[web3/03-smart-contracts-with-solidity/03-storage-memory-calldata|03 — Storage, Memory and Calldata]] — **the reference-vs-copy rule that silently does nothing**, caching storage in loops, memory's quadratic cost, and transient storage
4. [[web3/03-smart-contracts-with-solidity/04-functions-modifiers-visibility|04 — Functions, Modifiers and Visibility]] — four-byte selectors, what modifiers compile to, `receive`/`fallback`, and why `.transfer()` is deprecated advice
5. [[web3/03-smart-contracts-with-solidity/05-events-and-logs|05 — Events and Logs]] — the write-only side channel; indexed vs not; the bloom filter and why `eth_getLogs` is slow; reorg safety
6. [[web3/03-smart-contracts-with-solidity/06-inheritance-and-libraries|06 — Inheritance, Libraries and Composition]] — C3 linearisation, what `library` really compiles to, and why inheritance depth is a security property here
7. [[web3/03-smart-contracts-with-solidity/07-token-standards|07 — Token Standards]] — ERC-20/721/1155/4626, **the four ways real tokens break the spec**, and why `SafeERC20` exists
8. [[web3/03-smart-contracts-with-solidity/08-upgradeability-and-proxies|08 — Upgradeability and Proxies]] — `DELEGATECALL`, the three rules you can't break, and the argument that **upgradeability converts code-risk into key-risk**
9. [[web3/03-smart-contracts-with-solidity/09-gas-optimisation|09 — Gas Optimisation]] — the wins worth taking, in order, and the ones that trade safety for pennies
10. [[web3/03-smart-contracts-with-solidity/10-testing-and-tooling|10 — Testing and Tooling]] — Foundry, and **why fuzzing and invariant testing are the baseline here rather than advanced practice**
11. [[web3/03-smart-contracts-with-solidity/11-capstone-1-tillshare-token|11 — Capstone 1: TillShare Token]] — capstone assembly: the TillShare token v9, role inheritance plus measured deposits, ledger modelled with supply conserved
12. [[web3/03-smart-contracts-with-solidity/12-capstone-2-proxy-upgrade|12 — Capstone 2: Proxy Upgrade]] — capstone walkthrough: the proxy upgrade v10, V1→V2 appended slot by slot, collision modelled, ERC-1967 slot computed
13. [[web3/03-smart-contracts-with-solidity/13-capstone-3-test-suite-specification|13 — Capstone 3: Test Suite Specification]] — capstone specification: the v11 test suite — enumerated units, fuzz round trips, solvency and supply invariants, pinned fork

## Interviews
- [[web3/03-smart-contracts-with-solidity/interview/index|Solidity interview bank]] — language and storage, tokens, proxies and gas

## Related
- [[web3/index|Web3]] — the whole subject
- [[web3/04-smart-contract-security/index|Smart Contract Security]] — read in parallel
- [[web3/frameworks/solidity/index|Solidity toolchain]] — Foundry, Hardhat, OpenZeppelin
- [[web3/frameworks/rust/index|Rust for web3]] — the other major contract language

## About this section

- **Level:** beginner to advanced. What a Smart Contract Is is beginner; Upgradeability and the proxy capstone are advanced.
- **Sources:** written from published reference material (specifications, EIPs, documentation and post-mortems), not from shipping production contracts.
- **Checked:** the contracts are written but not compiled or run. Selectors, C3 orderings, storage slots, token traces and invariant sequences are computed in Python; gas figures are quoted, not measured.
