---
id: 917253f5-cb34-4fff-b06e-670f37d19f01
---

# Introduction to Web3

**A blockchain is a shared record of transactions, copied across thousands of computers, that nobody can secretly change and no single company controls.**

## Before you start
<!-- bite: f0ea0c1b-bbe1-4398-a110-deed263fd57c -->

You need programming first, and ideally some [[backend/index|Backend]] and [[cybersecurity/05-cryptography/index|Cryptography]]. Programming is required, while the other two are strong helps rather than requirements, because a blockchain app still has a normal web side and still rests on cryptographic primitives. The first section of the route is written to disentangle the vocabulary before any chain-specific detail arrives.

By the end of this lesson you can:

- say in your own words what a blockchain is and what problem it removes a single keeper for;
- state the honest test this subject applies to any blockchain idea before building on it;
- name the core sections of the route in order, including which section to read early;

## What Web3 is
<!-- bite: 75e08358-5fee-4a0a-b216-74a7edde1243 -->

Nothing is deployed and no contract is written here.

Web3 is the umbrella name for applications built on blockchains. Normally one keeper holds the record of who owns what, and you trust it. A blockchain removes that single keeper: many computers hold a copy and follow strict cryptographic rules to agree on transactions and their order. Ethereum also runs small programs, called smart contracts.

That structure buys one real offer: a state anyone can verify, agreed without trust, with no administrator who can rewrite, censor, or switch it off. Remove that need and an ordinary database usually does the job far more cheaply. This subject therefore teaches building properly and judging honestly whether a project needs a blockchain at all.

A released contract cannot simply be patched, and attackers are well funded, so security work happens before release. That shapes much of the route.

## Think of it like this
<!-- bite: 99d49b73-d0c0-410e-b517-9ccc30675700 -->

Think of a village noticeboard that every household keeps a copy of. When a new notice goes up, the copies have to agree on what was posted and in what order, and nobody is in charge of the board. Changing an old notice would mean persuading most of the village to accept a different past, which is why what is already agreed is so hard to rewrite in secret.

Where the analogy stops working: a blockchain must get automatic agreement from strangers who may be lying, using cryptographic rules and costly consensus on order. Most engineering and security failures live in that difference.

## What you'll learn in this subject
<!-- bite: fb126397-5e57-49ef-85e8-178231d19c76 -->

The core lessons, in order:

1. **Foundations** — how blockchains reach agreement, the cryptography they use, blocks, and what a token really is.
2. **What Blockchains Are Actually Good For** — read next, before going further: its four-question test rules out most blockchain ideas in seconds.
3. **Ethereum and the EVM** — how Ethereum runs programs, why every operation costs a fee, and how a contract's data is stored.
4. **Smart Contracts** — what a contract is, token standards and how real tokens break them, and upgradeable contracts, taught without code. The [[languages/15-solidity/index|Solidity]] subject then writes them, with the security section read alongside it rather than after it.
5. **Smart Contract Security** — the mistakes that have cost billions, and real case studies.
6. **Beyond Ethereum** — the trade between speed, cost, and security, networks built on top of Ethereum, zero-knowledge proofs, other chains, and bridges between chains.
7. **Building Dapps** — what belongs on the chain and what belongs in a normal database, wallets, and why a chain cannot simply be searched.
8. **The Application Layer** — finance on the chain, tokens for unique items, groups run by token votes, and other uses, with a test for new proposals.
9. **The Honest Assessment** — what survives the question of whether a database would do, how people actually lose money, regulation, and energy use.
10. **Capstone: The Till Dapp** — MamaTill from the honest test to a deployed contract with a web front end, an indexed payment history, and a security and trust review.

Separate framework subjects, organised by language, come after the core.

Read foundations first, then the honest assessment lesson placed second.

## Check your understanding
<!-- bite: a68220e7-11b6-45b5-a91a-7595deabc577 -->

Try each one before you open the answer.

1. <!-- q: mcq id="45c9846d" -->
   A proposal trusts one company to keep the record honestly and to leave it alone. What does this subject's honest test conclude?
   - [x] It does not need a blockchain, because the no-administrator part buys nothing there
   - [ ] It needs the largest possible chain, because trust always needs maximum copies
   - [ ] It needs a contract first, and a justification only afterwards

   <details><summary>Answer</summary>

   An ordinary database fits when a single trusted keeper is acceptable. Verifiable and agreed can be had without a blockchain; the part only a blockchain adds is having no administrator, and that part must be needed to justify it.

   </details>

2. <!-- q: open id="d57b532e" -->
   In your own words, why does this subject put security beside contract writing instead of leaving it until the end?

   <details><summary>Answer</summary>

   Model answer: a released contract cannot simply be patched, and attackers are well funded, so mistakes found after release may be unfixable. Security has to shape the writing from the start, including the choice of whether to make a contract upgradeable at all.

   </details>

3. <!-- q: gap id="836c5e72" answers="administrator" -->
   The one offer only a blockchain makes is verifiable state, agreed without trust, and with no single ___ in charge.

   <details><summary>Answer</summary>

   Administrator. Without needing that third part, a database with an audit trail is usually the better tool.

   </details>

## Before moving on
<!-- bite: c3e405b2-eca7-418c-be5c-80000b29a8eb -->

Done when you can summarise in your own words, without looking: what a blockchain is, the three-part offer and which part justifies using one, why security sits beside contract writing, and the core route with the honest assessment read early.

**Next:** [[web3/01-foundations/01-what-web3-actually-is|What Web3 Actually Is]]. It disentangles the vocabulary, states the one technical claim under all of it, and gives the test that kills most blockchain proposals.

## Related
<!-- bite: c460f5dd-cb66-43f3-a3e4-258b9e3bd8a4 -->

- [[web3/index|Web3]] — the subject index, with the core section order, the framework guides it presents, and its practice material.
- [[web3/01-foundations/01-what-web3-actually-is|What Web3 Actually Is]] — the first lesson of Foundations: the vocabulary, and the claim underneath all of it.

## About this lesson
<!-- bite: b71b7c4a-039b-4aed-ae26-cec230f12eb3 -->

**Level:** Beginner to intermediate, after programming. **Covers:** what a blockchain and web3 are, the honest test for using one, and the core section route. **Sources:** the Web3 subject index and the first lesson of its Foundations section, What Web3 Actually Is.
