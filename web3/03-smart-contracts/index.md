# Smart Contracts

**A smart contract is a program stored on a blockchain that holds and moves money by its own rules, at an address anyone can call.**

This section teaches the ideas every contract meets, whatever language it is written in: what a contract is and cannot do, what token standards promise and how real tokens break them, and how a contract that cannot change gets upgraded anyway. Writing contracts is taught in the [[languages/15-solidity/index|Solidity]] subject.

**Read [[web3/04-smart-contract-security/index|Smart Contract Security]] alongside the Solidity subject, not after it.**

The lessons follow one example, the MamaTill contract: a stall till that takes payments and credits customers.

## What you'll be able to do

By the end of this section you will be able to:

- say what a smart contract is, what it can't do, and why "code is law" failed its first real test;
- name the four ways real tokens break ERC-20, and the NFT and vault hazards;
- trace a delegated call, state the three upgrade rules, and argue that upgradeability converts code-risk into key-risk.

## Reading order
1. [[web3/03-smart-contracts/01-what-a-smart-contract-is|01 — What a Smart Contract Is]] — immutable, public, permissionless, holding money; what contracts genuinely can't do; and why "code is law" was tested once and lost
2. [[web3/03-smart-contracts/02-token-standards|02 — Token Standards]] — ERC-20/721/1155/4626, **the four ways real tokens break the spec**, and why every library ships a safe wrapper
3. [[web3/03-smart-contracts/03-upgradeability-and-proxies|03 — Upgradeability and Proxies]] — `DELEGATECALL`, the three rules you can't break, and the argument that **upgradeability converts code-risk into key-risk**

**Writing contracts:** the Solidity language, these tokens and proxies written in it, gas, testing and the MamaTill capstone are in [[languages/15-solidity/index|languages/15-solidity/]] ([[web3/03-smart-contracts/04-solidity|why it is its own subject]]).

## Interviews
- [[languages/15-solidity/interview/index|Solidity interview bank]] — language and storage, tokens, proxies and gas

## Related
- [[web3/index|Web3]] — the whole subject
- [[languages/15-solidity/index|Solidity]] — the language, with these ideas written as code
- [[web3/04-smart-contract-security/index|Smart Contract Security]] — read in parallel with Solidity
- [[web3/frameworks/solidity/index|Solidity toolchain]] — Foundry, Hardhat, OpenZeppelin
- [[web3/frameworks/rust/index|Rust for web3]] — the other major contract language

## About this section

- **Level:** beginner to advanced. What a Smart Contract Is is beginner; Upgradeability and Proxies is advanced.
- **Sources:** written from published reference material (specifications, EIPs, documentation and post-mortems), not from shipping production contracts.
- **Checked:** the MamaTill sketch is written but not compiled here (the Solidity subject builds it). Token traces, vault rounding and storage slots are computed in Python in `scripts/diagrams/solidity_course.py`.
