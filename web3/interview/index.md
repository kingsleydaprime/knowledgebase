---
id: 25a92509-a3a2-4e93-be33-25764873964d
kind: reference
---

# Web3 — Interview Prep

**A web3 interview tests how blockchains, the EVM and contracts work, and above all how they get attacked.**

This bank draws on the [[web3/index|Web3 subject]].

## Files
1. [[web3/interview/01-the-web3-round|01 — The Web3 Round]] — fundamentals, the EVM, Solidity and security, building dapps, and the judgement questions. 🔥 marks what comes up constantly
2. [[web3/03-smart-contracts-with-solidity/interview/index|Solidity interview prep]] — the Solidity section's own bank: language and storage, tokens, proxies and gas

## What actually prepares you

These questions map what the round asks; they are not a substitute for practice. **What prepares you most is a deployed contract you can talk about.** Web3 hiring weights demonstrated work heavily, because the field is young and credentials are thin. A testnet deployment with a real test suite, an audit you did of someone else's code, or a bug bounty finding all outperform any answer here → [[build-your-own-shit/16-your-own-token-and-wallet|Your Own Token and Wallet]].

## What this round tests

Unusually for a hiring round, **the security questions are the technical core, not a specialism.** You cannot patch, the code is public, and adversaries are funded — so "how would this be attacked?" is the default framing for every question about how something works.

Two failure modes to avoid:

1. **Reciting vulnerability classes.** Everyone can define reentrancy. Naming the read-only variant, or knowing that access control and stolen keys have cost more than reentrancy ever did, is what demonstrates understanding
2. **Uncalibrated enthusiasm.** A candidate who can't name what blockchains are bad at reads as someone who has absorbed marketing rather than engineering

## Related
- [[web3/index|Web3]] · [[web3/04-smart-contract-security/index|Smart Contract Security]]
- [[cybersecurity/interview/index|Cybersecurity interview prep]] — the adjacent round
- [[INTERVIEW|Interview Prep Index]]

## About this bank

- **Level:** intermediate to advanced.
- **Format:** one file on the whole round (🔥 marks what comes up constantly), plus the Solidity section's own bank.
- **Sources:** written from the Web3 lessons, not from sitting these interviews.
