# Capstone: The Till Dapp

**The web3 capstone takes MamaTill, the stall till that runs through this subject, from "should this be on a chain at all?" to a deployed contract with a working web front end, an indexed payment history and a written security and trust review.**

It joins the subject's sections into one product: the honest test from section 08, the architecture and wallets from section 06, the contract ideas from section 03, and the security review from section 04. It is language-neutral at this level: the contract can be written in any contract language. The Solidity route builds that contract in [[languages/15-solidity/index|Solidity's own capstone]].

## Reading order
1. [[web3/09-capstone-the-till-dapp/01-capstone-1-should-mamatill-be-on-a-chain|01 — Capstone 1: Should MamaTill Be on a Chain?]] — the four-question test, a threat model, on-chain versus database, the choice of chain *(coming soon)*
2. [[web3/09-capstone-the-till-dapp/02-capstone-2-the-till-dapp|02 — Capstone 2: The Till Dapp]] — testnet deployment, wallet connection, reads, and writes with every transaction state shown *(coming soon)*
3. [[web3/09-capstone-the-till-dapp/03-capstone-3-history-and-the-audit|03 — Capstone 3: History and the Audit]] — an indexed history that survives reorgs, a security review, the upgrade-key report and the honest assessment *(coming soon)*

**Done when** (for the whole capstone): the design page answers the four questions with reasons; the dapp takes a testnet payment from a wallet and shows each state the transaction passes through; the history page lists payments from the indexer, not from the chain directly; and the review names the upgrade key, the timelock delay and every security-checklist item with pass or fail.

## Related
- [[web3/projects|Web3 projects]] — "A full dapp, indexed" is this capstone's shape
- [[web3/06-building-dapps/index|Building Dapps]] — the sections it leans on most

## About this section

- **Planned:** 2026-12-22, when the Solidity lessons and their MamaTill contract capstone moved to [[languages/15-solidity/index|languages/15-solidity/]]. All three lessons are stubs. The design follows the existing "A full dapp, indexed" project in [[web3/projects|Web3 projects]] (contract, Next.js front end and an indexer on an L2 testnet).
