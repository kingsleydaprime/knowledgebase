---
id: e70e3738-fb3b-4fca-83aa-617f1fdf486d
---

# Introduction to Solidity

**Solidity is the main programming language for writing smart contracts: programs that live on Ethereum and other EVM blockchains, hold money, and move it by their own rules.**

## Before you start
<!-- bite: 8393eac9-f332-45d1-8554-6209e4c16302 -->

You should know what a smart contract is and have the MamaTill sketch from [[web3/03-smart-contracts/01-what-a-smart-contract-is|What a Smart Contract Is]], and know how Ethereum runs code from [[web3/02-ethereum-and-the-evm/02-the-evm|the EVM]]. You should be able to program in at least one language; [[programming-fundamentals/index|Programming Fundamentals]] covers the ideas every language shares.

By the end of this lesson you can:

- say what Solidity is for, and where its code runs;
- name the five ideas the whole subject rests on;
- name the route through this subject, from installing Foundry to the three-part capstone;
- know what to have ready before [[languages/15-solidity/01-installing-and-setting-up-foundry|lesson 01]], which installs Foundry.

## What Solidity is
<!-- bite: e44ec60a-a07b-4199-ad4f-c85beccca68e -->

Why does a blockchain need its own language? Because the computer it runs on is strange. The Ethereum Virtual Machine (EVM) runs the same code on thousands of machines at once, charges a fee for every step, keeps every stored value forever, and lets anybody in the world call your code. Solidity was designed for that machine. Gavin Wood proposed it in 2014, and the Ethereum team, led by Christian Reitwiessner, built it; it has been the main contract language since Ethereum launched in 2015.

If you know JavaScript, Java or C, the syntax will look familiar: curly braces, typed variables, functions, `if` and `for`. What is new is the machine showing through: storage that costs money to write, money attached to function calls, and no way to fix code once it is deployed.

The same Solidity runs on every EVM chain, not only Ethereum: Base, Arbitrum, Optimism, Polygon and BNB Chain all run it. The compiler, `solc`, turns a `.sol` file into EVM bytecode, and **Foundry**, the toolkit this subject uses, builds, tests and deploys it.

## Think of it like this
<!-- bite: 2aef821a-54f8-40cf-889e-58c6c54f78a7 -->

Think of a Mama Put stall with a till that runs itself. The rules are painted on the till for every customer to read: pay this, get a receipt; the owner can withdraw on Fridays. Nobody can repaint the rules after opening day, and anybody passing on the road may try to cheat the till.

Solidity is the paint and the brush: the language you write those rules in, before the till opens.

**Where the analogy stops working.** A painted rule can be read wrongly by a customer and argued over. A contract's rules are run exactly as written, by machines that do not argue. A mistake in the paint is not a misunderstanding; it is the rule, and anyone who spots it can use it to empty the till.

## The key ideas, before you start
<!-- bite: 7cd20a75-ec94-4b85-9553-92d4a089e647 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A contract is code plus storage at an address.** Everything in it is public, even what is marked `private` ([[languages/15-solidity/02-solidity-fundamentals|lesson 02]]).
2. **Where data lives decides what it costs and whether a change sticks.** Storage is permanent and expensive; memory and calldata last for one call ([[languages/15-solidity/03-storage-memory-calldata|lesson 03]]).
3. **Anybody can call any outside-facing function.** Visibility and modifiers are the doors and locks ([[languages/15-solidity/04-functions-modifiers-visibility|lesson 04]]).
4. **Deployed code cannot change.** Tokens follow shared standards but often break them, and an upgradeable contract swaps code risk for key risk ([[languages/15-solidity/07-token-standards-in-solidity|lesson 07]] and [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|lesson 08]]).
5. **Tests are the safety net.** Fuzzing and invariant tests are the normal standard here, not an advanced extra ([[languages/15-solidity/10-testing-and-tooling|lesson 10]]).

## What you'll learn in this subject
<!-- bite: 1b238eb1-cd7f-4d04-b2ff-1bd1fca64ad1 -->

This subject has ten lessons and a three-part capstone. Read them in order, with [[web3/04-smart-contract-security/index|Smart Contract Security]] beside them: the security lessons read Solidity, and every lesson here has a security side.

1. Installing and setting up Foundry, recording the compiler version, and building and testing the MamaTill sketch.
2. Solidity fundamentals: types, errors, visibility and checked arithmetic, in MamaTill v1.
3. Storage, memory and calldata: slot packing, and the reference-versus-copy trap.
4. Functions, modifiers and visibility: selectors, `receive` and `fallback`, guarded doors.
5. Events and logs: what outside tools can see, and indexed topics.
6. Inheritance and libraries: C3 linearisation and reusing audited code.
7. Token standards in Solidity: measured deposits, `SafeERC20`, guarded callbacks and vault rounding.
8. Proxies in Solidity: the delegating fallback, initialisers, the implementation lock and UUPS.
9. Gas optimisation: the wins worth taking and the ones that trade safety for pennies.
10. Testing and tooling: unit, fuzz and invariant tests in Foundry.

[[languages/15-solidity/07-token-standards-in-solidity|Lesson 07]] and [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|lesson 08]] apply ideas taught language-neutrally in web3: [[web3/03-smart-contracts/02-token-standards|Token Standards]] and [[web3/03-smart-contracts/03-upgradeability-and-proxies|Upgradeability and Proxies]]. Read each just before its Solidity lesson.

Then a three-part capstone, [[languages/15-solidity/11-capstone-1-tillshare-token|Capstone 1]], [[languages/15-solidity/12-capstone-2-proxy-upgrade|2]] and [[languages/15-solidity/13-capstone-3-test-suite-specification|3]]: the TillShare token, a proxy upgrade of MamaTill, and its full test suite. There is also an [[languages/15-solidity/interview/index|interview bank]] for when you can build and want to explain it under questions.

**Have ready for [[languages/15-solidity/01-installing-and-setting-up-foundry|lesson 01]]:** a computer where you can install programs (Windows, macOS or Linux), a terminal, Git, and about half an hour. On Windows, [[languages/15-solidity/01-installing-and-setting-up-foundry|lesson 01]] uses WSL, which needs a restart.

## Check your understanding
<!-- bite: 9b120802-f755-47a6-bab2-25ddc5edc5b8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b5c1e7a2" -->
   A team writes a contract in Solidity and wants it to run on Base instead of Ethereum. What do they need to change in the language they use?
   - [ ] Rewrite it in a Base-only language
   - [x] Nothing in the language: Base runs the EVM, so the same Solidity compiles for it
   - [ ] Translate it to JavaScript first

   <details><summary>Answer</summary>

   Nothing in the language. Base is an EVM chain, so Solidity compiled by `solc` runs there as it does on Ethereum. Addresses, fees and deployed contracts differ; the language does not.

   </details>

2. <!-- q: gap id="4d82f0c9" answers="storage" -->
   Data a contract keeps between calls, and pays a high fee to write, lives in ___.

   <details><summary>Answer</summary>

   Storage. Memory and calldata last for one call only; storage stays on the chain and is the expensive place to write.

   </details>

3. <!-- q: open id="9a3e6d17" -->
   A friend says, "If my contract has a bug, I'll just push a fix like I do for my website." What is wrong with that plan?

   <details><summary>Answer</summary>

   Model answer: deployed contract code cannot change. A fix means a new contract at a new address, or an upgradeable design planned before deployment, which hands someone a key that can replace the code. Meanwhile anybody who finds the bug can use it against the money the contract holds.

   </details>

## Before moving on
<!-- bite: 01086c08-15ed-44bf-bd05-cd5ca96f6cfd -->

Done when you can say, in your own words, what Solidity is for, where its code runs, why deployed code is hard to fix, and the order of the lessons from Foundry to the capstone.

**Next:** [[languages/15-solidity/01-installing-and-setting-up-foundry|01 — Installing and Setting Up Foundry]]. It installs Foundry, records the compiler version, and builds and tests the MamaTill sketch.

## Related
<!-- bite: 3afd93fd-617d-4215-9abb-de698c8f9302 -->

- [[languages/index|Languages]]: the course map for every language subject.
- [[web3/index|Web3]]: the subject this language serves, with blockchains, security and dapps.
- [[web3/frameworks/solidity/index|Solidity toolchain]]: Foundry, Hardhat, OpenZeppelin and the security scanners in one page.
- [[web3/frameworks/rust/index|Rust for web3]]: the other major contract language.

## About this lesson
<!-- bite: 35a82a5d-f14c-4f64-8e02-41fde88a40b9 -->

**Level:** Beginner. **Covers:** what Solidity is for, the route through the subject and its capstone, and what to have ready before [[languages/15-solidity/01-installing-and-setting-up-foundry|lesson 01]]. **Sources:** soliditylang.org (history and documentation), the Foundry book, and this subject's lessons.
