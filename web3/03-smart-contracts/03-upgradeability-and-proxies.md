---
id: ccedfd04-734f-4bfb-9801-357ac69b6f44
---

# Upgradeability and Proxies

**A proxy makes a contract upgradeable by splitting it into a fixed front contract holding the money and data, and swappable logic that runs against that data.**

## Before you start
<!-- bite: d8192685-fabe-4aeb-b033-d9c3c0525f3c -->

You should have [[web3/03-smart-contracts/02-token-standards|02 — Token Standards]], with MamaTill accepting till-share deposits, plus how a contract's data sits in numbered storage slots from [[web3/02-ethereum-and-the-evm/05-storage-layout-and-the-state-trie|storage layout]] and the EVM's call instructions from [[web3/02-ethereum-and-the-evm/02-the-evm|the EVM]]. No contract language is needed: this lesson is about the mechanism and the risk, whatever language the contracts are written in.

After this lesson you will be able to:

1. Trace a delegated call: whose code runs, whose storage it touches, and who the sender still is.
2. State the three rules an upgradeable contract cannot break, and the disaster behind each.
3. Name the transparent, UUPS, beacon and diamond patterns by where their upgrade logic lives.
4. State the key-risk argument, and the mitigations that make an upgrade public rather than silent.

## What upgradeability and proxies are
<!-- bite: a8061285-529c-41c1-8c2d-d850f7f8aa3d -->

Deployed code can never change. So how does a project ship a fix to a contract already holding other people's money, the way an app update patches a phone? It cannot patch the deployed bytecode. Instead it splits the system in two: a permanent front contract that holds the funds and the data at a fixed address, and a replaceable logic contract whose code the front contract borrows for every call. Swapping the borrowed logic is the upgrade. Everything dangerous about the pattern lives in that borrowing mechanism and in who is allowed to swap.

## Think of it like this
<!-- bite: 337f2827-691c-4b79-9ea5-d7541bc8cd45 -->

Deployed code can't change. So instead of one contract, you deploy **two**: a permanent front door with all the money and data in it, and a swappable back room with the logic. The front door forwards every call to the back room, but **the back room runs using the front door's data.**

Swap the back room and you've "upgraded." **Which also means whoever can swap it can replace your contract with one that empties it.**

**Where the analogy stops working.** A back room worker still works in their own room, with their own shelves. Borrowed logic has no shelves of its own: it reads and writes the front door's storage slots by number, believing them to be its own variables. Change which variable sits in which slot and the new worker reads old records as something else entirely.

## Terms used in this lesson
<!-- bite: 72de3254-0e2c-4a1f-9673-9ae669e17878 -->

1. **Proxy**: The fixed front contract. It holds the funds, the storage and the address users call, and forwards every call to the logic contract behind it.
2. **Implementation**: The swappable logic contract. It holds code and no state of its own; run through a proxy, it operates on the proxy's storage.
3. **Delegated call**: A call form (the EVM's `DELEGATECALL`) that runs the target's code in the caller's context: caller's storage, caller's balance, original sender and value.
4. **Initialiser**: A once-only setup function called through the proxy after deployment, replacing the constructor the pattern cannot use.
5. **Transparent proxy**: A proxy pattern (ERC-1967) where upgrade logic lives in the proxy and the admin cannot call implementation functions, avoiding selector collisions at the cost of an extra storage read per call.
6. **UUPS**: The universal upgradeable proxy standard (ERC-1822). Upgrade logic lives in the implementation, so calls are cheaper and the proxy is smaller, but an implementation shipped without upgrade authorisation freezes the system forever.

## Step 1: The mechanism: `DELEGATECALL`
<!-- bite: 970ee7ff-5808-4b5e-a9ce-5a812e72458c -->

The borrowed-code call is **`DELEGATECALL`**, and its context rules are the whole mechanism. A user calls the proxy. The proxy delegates to the implementation. The implementation's code runs **in the caller's context**: the proxy's storage, the proxy's balance, and the *original* sender and value. The implementation is a code library that believes it is the proxy.

Three ownerships, one sentence each: the proxy holds storage and ETH and the address of the logic; the implementation holds code and no state; the caller stays the caller throughout. The proxy itself is little more than a catch-all function: copy the call in, delegate it, copy the result back, and pass failure on as failure. Worked example 1 traces all five context fields.

**Done when** you can say, for one delegated call, whose code runs, whose storage is touched, and who the sender still is.

## Step 2: The three rules you cannot break
<!-- bite: 1d22fc4f-f341-42d3-a835-ec6797d140c0 -->

Three rules, each bought with a named disaster. Break any one and the failure is silent data corruption or total loss, not a clean revert. They follow one per bite; worked example 2 computes a slot collision.

**Done when** you can name all three rules before reading their bites.

## Step 2: The three rules you cannot break: rule 1, storage is append-only
<!-- bite: d581cf75-8318-4b24-aa96-b259f41bbab1 -->

**1. Storage layout is append-only.** The implementation's variable declarations decide which of the *proxy's* slots it reads. Reorder, retype or remove a variable and the new code reads old data as something else → [[web3/02-ethereum-and-the-evm/05-storage-layout-and-the-state-trie|storage layout]]. Base contracts reserve a block of empty slots, a "gap", so they can grow later without pushing everything after them. **Compare the old and new layouts automatically before every upgrade.** That check is what actually prevents the disaster, because it catches the shift before deployment rather than after.

**Done when** you can say which slot numbers a V2 may touch, and what a layout comparison checks.

## Step 2: The three rules you cannot break: rule 2, no constructors
<!-- bite: dfe6d5aa-e460-4658-a6c4-639868f85376 -->

**2. No constructors. Use initialisers.** A constructor runs at *the implementation's* deployment and writes to *its* storage, which the proxy never reads. So state must be set through an initialiser function called on the proxy, guarded so it can run only once. Libraries ship upgradeable variants of their contracts for exactly this reason: the ordinary versions do their setup in constructors, which do nothing useful behind a proxy.

**Done when** you can say where a constructor's writes land, and why the proxy never sees them.

## Step 2: The three rules you cannot break: rule 3, lock the implementation
<!-- bite: a5631ded-18ef-4ae2-88e2-9ca6dfa3a2ee -->

**3. Lock the implementation.** An uninitialised implementation contract is directly callable, and **anyone can initialise it and become its owner.** With a self-destruct or delegate-capable function, they can then destroy it and brick every proxy pointing at it. **This is the Parity multisig freeze of November 2017: about $280$ million dollars rendered permanently inaccessible**, and the mechanism was exactly this.

The defence costs one line: the implementation's own constructor switches its initialisers off for good, so only the proxy's copy of the state can ever be initialised.

**Done when** you can narrate the takeover of an unlocked implementation in three steps, ending at bricked proxies.

## Step 3: The patterns
<!-- bite: 09c3cdd3-41a8-49c8-845a-2ed867a88c66 -->

| Pattern | Where the upgrade logic lives | Notes |
|---|---|---|
| **Transparent (ERC-1967)** | In the proxy | The admin can't call implementation functions, avoiding selector collisions. Costs an extra storage read per call. Largely superseded |
| **UUPS (ERC-1822)** | In the **implementation** | Cheaper calls, smaller proxy. **Risk: ship an implementation without its upgrade authorisation check and the contract is permanently frozen** |
| **Beacon** | In a shared beacon contract | One upgrade updates many proxies at once. Right for factory-deployed contracts |
| **Diamond (ERC-2535)** | Per-function routing table | Routes each selector to a different "facet". Escapes the 24 KB limit. **Complex, harder to audit, and the ecosystem has largely moved away from it** |

**UUPS is the current default.** Use a standard implementation rather than writing one. **ERC-1967 fixes the collision problem** by storing the implementation address at a hashed slot, Keccak-256 of `eip1967.proxy.implementation` minus $1$, a slot no compiler will assign, so proxy metadata can never collide with application variables. Any hand-rolled proxy that puts the implementation address in slot $0$ has a live bug. Worked example 2 computes that slot.

**Done when** you can place each pattern by where its upgrade logic lives, and say which slot a correct proxy uses for the logic address.

## Step 4: The honest argument
<!-- bite: cc0540ab-5dc0-4720-9326-9849ebf8fe5a -->

**An upgradeable contract is not immutable. It is a contract that a specific party can replace with arbitrary code.**

That party can, at any moment:

- Replace the logic with a version that transfers all funds to itself
- Do it in one transaction, with no warning
- Do it because they chose to, or because their key was stolen

**So the security of an "immutable, trustless" upgradeable protocol reduces entirely to the security of its upgrade key.** All the auditing in the world sits behind that one door. The mitigations follow in the next bite; they are real, and none of them is free.

**Done when** you can state the reduction, protocol security equals upgrade-key security, in one sentence.

## Step 4: The honest argument: mitigations, and the prior question
<!-- bite: 9926482d-5879-44a2-a53e-4e164da975af -->

Mitigations, and they are real:

- **A multisig** rather than a single-key account: several keys required, held by several people
- **A timelock** on upgrades: queue, wait $48$ hours, execute. Users get a window to exit if the queued code is malicious. **This is the single most valuable mitigation**, because it converts a silent rug into a public one
- **Governance-controlled** upgrades → [[web3/07-the-application-layer/03-daos-and-governance|DAOs]]
- **Renouncing upgradeability** once the protocol is stable: genuinely immutable, genuinely unfixable

**Done when** you can rank the mitigations and name the most valuable one.

## Step 4: The honest argument: mitigations, and the prior question: asked first
<!-- bite: 1905271f-ad22-4de8-b044-eb75125ef69a -->

**And the real question, asked first:** does this need to be upgradeable at all? Uniswap's core contracts are immutable; new versions are new deployments users migrate to voluntarily. That is a coherent alternative: it trades "we can fix bugs" for "we cannot rug you," and for a protocol holding other people's money it is often the better trade.

**When you evaluate any protocol, find the upgrade key and the timelock delay before reading anything else.** It tells you more about your actual risk than the audit report does → [[web3/04-smart-contract-security/03-access-control-and-key-management|access control]].

**Done when** you can state the immutable-deployment alternative fairly, and say what to look for first in any protocol.

## Worked example 1: one delegated call, five fields
<!-- bite: e8ac22fc-5f59-4d68-aad2-ec819f401a30 -->

Modelled context trace: a dict of who owns what during one delegated call, asserted in the diagram script. No call ran.

1. **Code from:** the implementation. Its `collect` body is what executes.
2. **Storage of:** the proxy. Every slot read or written is a proxy slot, numbered by the implementation's declarations.
3. **Balance of:** the proxy. Value arriving with the call lands in the proxy, never in the implementation.
4. **Sender:** the original caller, unchanged by the delegation. Authorisation checks inside the borrowed code see the user, not the proxy.
5. **Value:** credited to the proxy's balance, spendable by the borrowed code's logic against proxy storage.

Five fields, and the pattern in one line: borrowed code, native everything-else. Rule 2 exists because a constructor gets field 2 wrong by construction.

## Seeing the proxy's storage slots
<!-- bite: 4a531fd8-4eb4-4305-946c-a5096ade277a -->

MamaTill's layout slot by slot, as the Solidity compiler places it: the version append from the Solidity lesson, and where the hashed logic slot sits relative to all of it.

![Proxy storage layout for upgradeable MamaTill computed slot by slot in Python for this lesson: slot zero packs paused and collectionCount, slots one and two hold the totals, slots three to five reserve mappings and length, the guard flag sits at slot six and an appended version takes slot seven, while the ERC-1967 implementation slot sits far away and collides with nothing sequential](images/sol-proxy-storage.svg)

## Worked example 2: slot zero versus the hashed slot
<!-- bite: 1a18cb77-de47-4ea6-b037-4c29c1d7b8fc -->

Modelled collision, computed in the diagram script. A hand-rolled proxy keeps its logic address in slot $0$. The implementation's first variable, the owner address ($20$ bytes), also lands at slot $0$, offset $0$.

1. Both claims on slot $0$: proxy metadata says "logic lives here", implementation layout says "owner lives here". One step: compare the two slot numbers, both $0$.
2. Whichever side the deployed pair favours, the other side reads nonsense: the owner check compares against a logic address, or delegation reads an owner as code.
3. The ERC-1967 repair stores the logic address at Keccak-256 of `eip1967.proxy.implementation`, minus $1$: computed for this lesson as `0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`, asserted against its published value. That slot collides with no sequential slot an application can declare.

Naive slot $0$ is a live bug by arithmetic, not by opinion.

## Worked example 3: the unlocked implementation, taken over
<!-- bite: 6903c76d-84d9-418d-88ae-78e82ba9a98d -->

Modelled takeover trace, rule 3's disaster in steps:

1. An implementation ships without its initialisers locked. Anyone may call its initialiser directly, on the implementation itself rather than through any proxy, and becomes its owner.
2. The new owner calls a self-destruct-capable path and destroys the implementation contract outright.
3. Every proxy pointing at that address now delegates to empty code. Funds sit in the proxies, unreachable, permanently: the Parity outcome, about $280$ million dollars of it, with no upgrade path left to appeal to.

The one-line defence costs nothing: lock the implementation in its own constructor, as rule 3 says.

## Common pitfalls and traps
<!-- bite: af260199-794f-4f85-8000-3fcbb4241751 -->

1. **Reordering, retyping or removing a variable.** V2 reads V1's data as something else. Append only, and compare layouts before every upgrade.
2. **Setting state in a constructor.** The writes land in the implementation's storage, which the proxy never reads. Initialise through the proxy.
3. **Leaving the implementation unlocked.** Anyone can own it, and owning it can mean destroying every proxy that trusts it.
4. **Keeping the logic address in slot 0.** It collides with the first application variable by construction. Use the hashed slot.
5. **Shipping UUPS without upgrade authorisation.** The contract can never be upgraded again: permanently frozen, funds included.
6. **Keeping the only upgrade key on one person.** The protocol's security is that key's security. Multisig and timelock, or say so plainly.
7. **Calling an upgradeable protocol trustless.** It is patchable and therefore trusted. Pretending otherwise is the commonest category error in the field.

## Check your understanding
<!-- bite: 915cbed8-1dab-4cfa-ad3f-624de9f67039 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a367b1c9" -->
   During a delegated call, whose storage does the borrowed code read and write?
   - [ ] The implementation's own storage
   - [x] The proxy's storage: the code believes it is the proxy
   - [ ] A fresh copy made per call

   <details><summary>Answer</summary>

   The proxy's. Delegation runs target code in the caller's context: caller storage, caller balance, original sender. That is also why declarations, not constructors, decide slot meanings.

   </details>

2. <!-- q: mcq id="ec9854ac" -->
   Where does a transparent proxy keep its upgrade logic?
   - [x] In the proxy itself, which is why the admin cannot call implementation functions
   - [ ] In the implementation, checked on every call
   - [ ] In a separate beacon contract

   <details><summary>Answer</summary>

   In the proxy. Separating admin calls from user calls avoids selector collisions, at the cost of an extra storage read per call, which is why UUPS, with logic in the implementation, became the default.

   </details>

3. <!-- q: open id="e29d3cf4" -->
   An implementation ships with initialisers enabled and no lock. State the takeover path and its end-state for dependent proxies.

   <details><summary>Answer</summary>

   Model answer: anyone calls the initialiser on the implementation directly and becomes its owner, then destroys it through a self-destruct-capable path. Proxies delegating to the destroyed code are bricked with funds inside: the Parity freeze. Locking the implementation in its constructor prevents the first step.

   </details>

4. <!-- q: open id="92aba099" -->
   Why is a timelock called the single most valuable upgrade mitigation?

   <details><summary>Answer</summary>

   Model answer: it converts a silent one-transaction replacement into a public, queued change with a waiting window. Users who distrust the queued code can exit before it takes effect, so the rug, if attempted, happens in daylight with an exit door open.

   </details>

## Check your understanding: worked problems
<!-- bite: 68463013-c47d-4d45-a255-03b7c53b9c57 -->

1. <!-- q: exact id="b32e5e74" answer="360894a1" accept="0x360894a1" -->
   Type the first eight hex digits of the ERC-1967 implementation slot computed for this lesson (Keccak-256 of the label, minus $1$).

   <details><summary>Answer</summary>

   `360894a1`. The full computed slot begins `0x360894a1…` and matches its published value; it sits far beyond any sequential slot.

   </details>

2. <!-- q: exact id="30f85ba1" answer="0" -->
   A hand-rolled proxy stores its logic address in slot $0$. The implementation's owner variable also occupies slot $0$. Type the distance in slots between the two claims: logic slot minus owner slot.

   <details><summary>Answer</summary>

   $0$. $0 - 0 = 0$: complete overlap, which is the collision. The hashed slot removes it by construction.

   </details>

3. <!-- q: open id="33d3d40b" -->
   A queued upgrade sits in a $48$-hour timelock. The queued code, once executed, would move all funds to its deployer. State what users can still do in the window, and what that makes the attempt.

   <details><summary>Answer</summary>

   Model answer: users can exit, by withdrawing or migrating, before execution, so the attempt is a public one with an open door rather than a silent one-transaction replacement. That publicity is the timelock's entire value.

   </details>

## Practice — independent task
<!-- bite: 35983ba2-8cef-4c85-9932-42b0f28111f1 -->

1. Pick a large DeFi protocol and find its main contract on a block explorer. Answer from what you read there: is it behind a proxy, which pattern (transparent, UUPS, beacon), which address can upgrade it, and is that address a multisig, a timelock or a single key?
2. Write one paragraph on what a stolen upgrade key could do to that protocol, and how long its users would have to react.

**Done when** your notes name the pattern, the upgrade address and its type, and your paragraph gives a reaction time in hours (zero if there is no timelock).

## Tradeoffs, limits and extensions
<!-- bite: ce6ac189-ec4f-41bf-bbe0-fee1989bf74e -->

**Upgradeability converts a code-risk into a key-risk.** Immutable contracts can be exploited but never rugged; upgradeable ones can be patched but always trusted. Neither is correct in general, but pretending an upgradeable protocol is trustless is a category error, and it's the most common one in the field. The pattern menu prices the same trade differently: transparent proxies pay a storage read per call to keep admin and user selectors apart; UUPS pays with freeze-risk if authorisation is ever omitted; beacons trade one upgrade for many proxies at once; diamonds trade auditability for escaping the size limit. Underneath all of them, append-only storage, initialisers instead of constructors, a locked implementation and a hashed metadata slot are not options; they are the floor. Writing them in a contract language is the applied half: [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|Upgradeability and Proxies in Solidity]].

## Before moving on
<!-- bite: 9aedf519-b8da-466d-8b76-ffe5cafecd29 -->

You can now trace a delegated call, state the three rules and the patterns, and say plainly that an upgradeable contract is only as safe as its upgrade key. That completes the language-neutral core of smart contracts. Writing them is taught in a language subject; reading attacks on them needs that language too.

**Next:** [[languages/15-solidity/00-introduction|Solidity]], the language most contracts in this subject are written in, then [[web3/04-smart-contract-security/index|Smart Contract Security]], read beside it.

## Related
<!-- bite: 00cb60db-d776-449d-a631-e6980471c494 -->
- [[web3/02-ethereum-and-the-evm/05-storage-layout-and-the-state-trie|storage layout]]: the rules' origin
- [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|Upgradeability and Proxies in Solidity]]: the same pattern written in Solidity
- [[web3/04-smart-contract-security/03-access-control-and-key-management|access control]]: securing the upgrade key
- [[web3/04-smart-contract-security/08-case-studies|case studies]]: Parity, in full
- [[web3/02-ethereum-and-the-evm/02-the-evm|the EVM]]: `DELEGATECALL`

## About this lesson
<!-- bite: 17a6b7af-f957-4718-873d-e7b0f16e581d -->

- **Traces and slots computed, not run:** the delegation trace is modelled, storage placements were computed slot by slot in `scripts/diagrams/solidity_course.py`, and the ERC-1967 slot was computed with its pure-Python Keccak-256 as hash minus one and asserted against the published value. No contract was deployed.
- **Level:** Advanced. How to change immutable code, the storage rules that make it survivable, and the honest argument that upgradeability is a centralisation decision rather than a technical one.

*Source: ERC-1967, ERC-1822, ERC-2535, and the Parity post-mortem. Aug 2026.*
