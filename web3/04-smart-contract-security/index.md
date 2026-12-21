# Smart Contract Security

**Smart contract security is keeping code that holds real money, cannot be patched, and can be called by anyone, from being drained.**

**Read this alongside [[web3/03-smart-contracts-with-solidity/index|Smart Contracts with Solidity]], not after it.** In this domain security isn't an advanced topic bolted onto the language — it's the reason the language is used the way it is.

**If you read one lesson here, read [[web3/04-smart-contract-security/08-case-studies|Case Studies]].** It's the fastest way to understand why everything else in this section is written the way it is — and its table shows that the money went somewhere different from where the field's attention goes.

## What you'll be able to do

By the end of this section you will be able to:

- say why contract security differs from web security, and rank what reduces risk;
- find and fix reentrancy, including the cross-function, cross-contract and read-only variants;
- get access control, key management and signature checks right;
- round in the protocol's favour and defend against the vault inflation attack;
- resist oracle manipulation and flash loans, and protect users from MEV;
- prepare for an audit, read an audit report, and learn from the big exploits.

## Reading order
1. [[web3/04-smart-contract-security/01-why-this-is-different|01 — Why Security Is Different Here]] — no patching, no perimeter, funded adversaries, composability as attack surface, and what actually reduces risk (ranked)
2. [[web3/04-smart-contract-security/02-reentrancy|02 — Reentrancy]] — the canonical bug, the **three variants people miss** (cross-function, cross-contract, read-only), and why `.transfer()` is not the fix
3. [[web3/04-smart-contract-security/03-access-control-and-key-management|03 — Access Control and Key Management]] — **the largest category of losses**: `tx.origin`, the initialiser trap, multisig signer independence, and the four signature checks
4. [[web3/04-smart-contract-security/04-arithmetic-and-rounding|04 — Arithmetic, Precision and Rounding]] — 0.8 fixed overflow and not precision; multiply before dividing; **round in the protocol's favour**; the vault inflation attack
5. [[web3/04-smart-contract-security/05-oracle-and-price-manipulation|05 — Oracles, Flash Loans and Price Manipulation]] — flash loans make capital rentable, so **spot price as truth is the field's most reliable exploit**. TWAPs, staleness checks, and not needing a price at all
6. [[web3/04-smart-contract-security/06-mev-front-running-and-ordering|06 — MEV, Front-Running and Transaction Ordering]] — sandwiching, PBS, why MEV can't be eliminated, and what actually protects users
7. [[web3/04-smart-contract-security/07-the-audit-process|07 — The Audit Process]] — what an audit is and isn't, how to prepare, **and how to read someone else's report**
8. [[web3/04-smart-contract-security/08-case-studies|08 — Case Studies — Where the Money Actually Went]] — The DAO, Parity, Ronin, Wormhole, Nomad, Euler, Curve, Mango — and the pattern across all of them

## Related
- [[web3/index|Web3]] — the whole subject
- [[cybersecurity/index|Cybersecurity]] — the parent discipline, and what doesn't transfer
- [[web3/03-smart-contracts-with-solidity/10-testing-and-tooling|10 — Testing and Tooling]] — fuzzing and invariants
- [[cybersecurity/06-attacks-and-threats/index|Attacks and Threats]] — the web equivalents

## About this section

- **Level:** intermediate to advanced. Oracle manipulation and MEV are advanced.
- **Sources:** written from published reference material (specifications, EIPs, documentation and post-mortems), not from shipping production contracts.
