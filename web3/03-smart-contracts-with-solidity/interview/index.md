---
id: 5d3c4177-31f2-4161-8dad-a3f711dcc75a
kind: reference
---

# Solidity — Interview Prep

**Solidity interviews test whether you understand the machine underneath the language** — storage slots, dispatch, delegatecall — because deployed code holding money cannot be patched, so the language details that look like trivia are where the money is lost.

The questions draw on lessons 01–10, up to [[web3/03-smart-contracts-with-solidity/10-testing-and-tooling|Testing and Tooling]].

## Files
1. [[web3/03-smart-contracts-with-solidity/interview/01-language-and-storage|01 — Language and Storage]] — contract anatomy, value vs reference types, storage packing and collisions, calldata/memory/storage, visibility, modifiers, events and topics, `view`/`pure`, address derivation, selectors and dispatch
2. [[web3/03-smart-contracts-with-solidity/interview/02-tokens-proxies-and-gas|02 — Tokens, Proxies and Gas]] — ERC-20 spec breaks and measured crediting, ERC-4626 rounding, SafeERC20, delegatecall context, the ERC-1967 slot, transparent vs UUPS, upgradeability as key-risk, gas order-of-attack, invariant and fuzz testing, when not to use a proxy

## The three answers that matter most

If you prepare nothing else:

1. **"Walk me through storage, memory and calldata — and what a `memory` local copied from storage does when you change it."** (01, Calldata, memory or storage?) — the silent no-op is the language's most expensive surprise, and the follow-up separates candidates who have hit it from candidates who have read about it.
2. **"What breaks when you upgrade a proxy?"** (02, Upgrading a proxy) — storage layout is where upgrades destroy funds quietly; naming the collision with computed slots is the answer that shows the model.
3. **"How do you test a contract that cannot be patched?"** (02, Fuzz and invariant testing) — hand-picked cases verify your imagination; generated sequences are how the field meets attackers on their own ground.

## What this round is actually testing

**Whether you reason about defaults.** Declared types copy or point by location, modifiers inline rather than wrap, addresses derive rather than get chosen, and storage slots never move. A candidate who has the machine model answers each question from the same few facts; one who memorised syntax comes apart on the follow-up, which is always about the default they did not know existed.

**The tell:** ask what happens to a `storage` struct loaded into `memory` and then changed. "Nothing happens on-chain — it compiled and silently did nothing" is the answer that shows the model.

## Where the rest lives

| Round | Bank |
|---|---|
| The wider web3 round | [[web3/interview/index\|Web3 interview prep]] |
| Smart contract security | [[web3/04-smart-contract-security/index\|Smart Contract Security]] |
| The Solidity toolchain | [[web3/frameworks/solidity/index\|the Solidity toolchain]] |
| Stack-agnostic engineering | [[concepts/interview/index\|Concepts]] |

## Related
- [[web3/03-smart-contracts-with-solidity/11-capstone-1-tillshare-token|Capstone 1: TillShare Token]] — assemble the token these answers describe
- [[web3/03-smart-contracts-with-solidity/13-capstone-3-test-suite-specification|Capstone 3: Test Suite Specification]] — the suite behind the testing answers
- [[INTERVIEW|Interview Prep]]

## About this bank

- **Level:** intermediate to advanced.
- **Format:** two files of questions, each with what a strong answer covers.
- **Sources:** written from the Solidity lessons; the contracts behind the answers are written but not run.
