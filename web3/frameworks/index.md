# Web3 Frameworks

**Web3 frameworks are the languages and tools you build with on each chain: the same ideas, done one stack at a time.**

Sections [[web3/01-foundations/index|01]]–[[web3/08-the-honest-assessment/index|08]] hold true whatever the language; these pages show how each language does it.

## What you'll be able to do

By the end of this section you will be able to:

- pick a web3 language from the chain and the job you want;
- say what Solidity, Rust, JavaScript/TypeScript, Python and Go are each actually used for.

## The languages, and what each is actually for

| Language | Role | Folder |
|---|---|---|
| **Solidity** | **The contract language.** EVM chains — Ethereum and every L2. The default | [[web3/frameworks/solidity/index\|solidity/]] |
| **Rust** | **The other contract language.** Solana, CosmWasm, ink!, NEAR — plus most chain clients | [[web3/frameworks/rust/index\|rust/]] |
| **JS / TS** | **The client layer.** Frontends, indexers, bots, scripts. viem, wagmi, ethers | [[web3/frameworks/javascript/index\|javascript/]] |
| **Python** | **Scripting, analysis, security tooling.** web3.py, Slither, Vyper | [[web3/frameworks/python/index\|python/]] |
| **Go** | **Infrastructure.** Geth, Cosmos SDK, indexers, backend services | [[web3/frameworks/go/index\|go/]] |

## Which to learn, in what order

**If you want to write contracts on EVM chains** — the largest job market by a wide margin:
**Solidity + Foundry**, then TypeScript for the client side. That combination covers most of the field.

**If you want to write contracts on Solana:**
**Rust + Anchor.** A genuinely different mental model, not just a different syntax → [[web3/05-beyond-ethereum/04-solana-and-the-alternative-model|Solana]].

**If you're a frontend developer entering the field:**
**TypeScript + viem + wagmi.** You already have 90% of the skills; the chain is one unusual data source → [[web3/06-building-dapps/index|Building Dapps]].

**If you want to do security work:**
Solidity deeply, plus Python for tooling, plus enough Rust to read Solana programs.

## The uncomfortable truth about language choice

**Solidity is not a good language.** It has awkward semantics, sharp edges, and a design that leaks its VM everywhere. **It is also where the overwhelming majority of value, tooling, jobs and audited libraries are**, because the EVM became the field's standard target.

Learn the one your target chain uses. **The transferable knowledge is in sections 01–08, not in the syntax** — someone who understands reentrancy, storage layout and oracle manipulation picks up a new contract language in a week.

## Related
- [[web3/index|Web3]] — the whole subject
- [[backend/frameworks/index|Backend frameworks]] — the same one-page-per-stack layout
- [[languages/index|Languages]] — the languages themselves, properly

## About this section

- **Level:** intermediate.
- **Sources:** the tools' official documentation.
