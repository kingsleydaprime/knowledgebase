---
id: 2f08536c-b94a-43ec-90e0-123ae101cf63
kind: interview-bank
---

# Solidity Interview Questions: Tokens, Proxies and Gas

These questions test where the money actually moves: tokens that break their spec, code that runs in someone else's storage, and tests that must stand in for a patch that will never exist. Each question links back to the lesson in [[languages/15-solidity/13-capstone-3-test-suite-specification|§03]] that teaches it. Solidity fragments are labelled written-not-run, token and slot traces are modelled in Python and asserted in the diagram script, and every gas figure is quoted, not measured.

## Tokens

### ERC-20 spec breaks, modelled
<!-- q: interview id="48b9cca0" level="intermediate" hot="2" -->

Name the ways real ERC-20 tokens break the spec your integration assumed.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Fee-on-transfer: the token skims on the way in. Sent $250$, fee $25$, received $225$ — crediting the sent amount overstates the deposit by $25$ (modelled trace, [[languages/15-solidity/07-token-standards-in-solidity|lesson 07]]).
- Missing return value: USDT-style `transfer` returns nothing where the spec promises a `bool` — decoding the return breaks the call, not the transfer.
- Rebasing: balances move with no transfer and no event — $1000$ becomes $1100$ in the dict trace, and any accounting that reads only events now disagrees with balances silently.
- The approve race: an outstanding $100$ allowance spent, then $100$ more approved and spent, moves $200$ under one intended approval.
- The defence pattern is uniform: measure balance deltas around the call, never trust the sent amount or the event stream alone.

```python
# Model traces — computed in Python, asserted in the diagram script:
# before=1000, sent=250, fee=25 → received=225 (delta), credited 225 not 250.
# rebase: balance 1000 → 1100 with events == [] (unchanged dict of events).
# approve race: 100 spent + 100 re-approved + spent = 200 moved.
```

**Follow-up:** Your vault credits $250$ on a $225$ delivery, three hundred times a day. What breaks, and in what order?

**Detail worth adding:** Solvency, silently: booked credits exceed holdings by $25$ per deposit, withdrawals keep paying out of other users' deposits, and the invariant "holdings equal the sum of credits" fails by a growing margin — visible only when someone measures. That is worked example 3 of [[languages/15-solidity/11-capstone-1-tillshare-token|capstone 1]].

**Revise:** [[languages/15-solidity/07-token-standards-in-solidity|Token Standards in Solidity]].

</details>

### ERC-4626 rounding direction
<!-- q: interview id="36604274" level="intermediate" hot="1" -->

In a tokenised vault, which way does rounding go — and who does an error favour?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The vault rounds in its own favour: deposits mint shares rounded down, withdrawals burn shares rounded down against assets, so dust stays in the vault.
- Modelled trace: depositing $2$ into $3$ assets over $2$ shares gives $(2 \times 2) \div 3 = 1$ share; redeeming $1$ of $2$ shares against $3$ assets pays $(1 \times 3) \div 2 = 1$ — integer division, asserted in the diagram script.
- Rounding the other way is an inflation attack in slow motion: each round trip mints the user the remainder, and a loop drains the vault a wei at a time.
- `convertToShares` and `previewDeposit` must agree with what `deposit` actually mints, or integrators price off a fiction.
- The selectors are computable and computed for this course: `deposit(uint256,address)` → `6e553f65`, `convertToShares(uint256)` → `c6e6f592`.

**Follow-up:** The first depositor rule exists because of rounding. Sketch the attack in two sentences.

**Detail worth adding:** First deposit $1$ wei for $1$ share, then donate a large sum directly so the share price explodes; the next depositor's shares round down to zero while their assets stay in the vault — the rounding direction plus an empty vault is the exploit ([[web3/04-smart-contract-security/index|§04]]).

**Revise:** [[languages/15-solidity/07-token-standards-in-solidity|Token Standards in Solidity]].

</details>

### Why SafeERC20 exists
<!-- q: interview id="01f94249" level="intermediate" hot="1" -->

What does SafeERC20 actually buy you over calling the token directly?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It answers the missing-return break: it calls the token and accepts either a `true` return or no return at all, reverting on an explicit `false` — so USDT-shaped tokens work through the same code path as compliant ones.
- Its companion move is measuring the balance delta around the transfer, which answers the fee-on-transfer break in the same breath.
- `forceApprove` handles the approve race by zeroing the allowance first when a token refuses to change a standing allowance — approve-to-zero, then approve the new amount.
- What it does not buy: protection against rebasing balances or a token that simply lies about balances — no wrapper fixes a counterparty that misreports, which is why the delta is measured on the receiving side.
- It is a library of small defensive calls inlined into your bytecode, not a runtime service — the same compile-to-inline honesty as modifiers.

```solidity
// Labelled fragment — written, not run: the measured-receipt shape.
uint256 before_ = token.balanceOf(address(this));
token.safeTransferFrom(msg.sender, address(this), amount);
uint256 received = token.balanceOf(address(this)) - before_;
credit[msg.sender] += received;   // the delta, never the sent amount
```

**Follow-up:** A token returns `true` and delivers nothing — balances never move. Does SafeERC20 catch it?

**Detail worth adding:** Only through the delta: the wrapper passes, the measured receipt is $0$, and the credit line adds $0$ — the loss becomes visible accounting instead of silent over-credit. A wrapper that trusted the return value alone would book the full amount of nothing.

**Revise:** [[languages/15-solidity/07-token-standards-in-solidity|Token Standards in Solidity]].

</details>

## Proxies

### delegatecall context
<!-- q: interview id="556f4cf9" level="advanced" hot="2" -->

What does `DELEGATECALL` preserve, what does it swap, and why is that dangerous?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Code from the implementation, storage of the proxy: the delegated code reads and writes the caller's slots, which is the entire mechanism of upgradeability.
- `msg.sender` and `msg.value` stay those of the original caller — the implementation sees the user, not the proxy, as its caller.
- The balance at stake is the proxy's, so delegated code can move the real funds.
- The danger is total by construction: delegated code can write any slot, including the slot holding the implementation address itself if it is foolishly sequential.
- Therefore delegate only to code you control and audited, at an address callers cannot choose — delegating to a caller-supplied address is a one-line total compromise.

```python
# Modelled context — asserted as a dict trace in the diagram script (lesson 08):
# code_from=implementation · storage_of=proxy · balance_of=proxy · msg_sender=original caller.
# No call ran; the trace is the semantics the lesson teaches.
```

**Follow-up:** A library uses `DELEGATECALL` too. When is that safe and when is it the same hole?

**Detail worth adding:** Safe when the library is your own audited code linked at compile time — the same trust as inlined code, with an address attached. It becomes the hole when the delegate target is data: user-chosen, upgradeable by a stranger, or pointed at code never audited for the storage it will touch.

**Revise:** [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|Upgradeability and Proxies in Solidity]].

</details>

### The ERC-1967 slot, computed
<!-- q: interview id="87b4bb2e" level="advanced" hot="1" -->

How is the ERC-1967 implementation slot derived, and why not just use slot 0?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The slot is `keccak256("eip1967.proxy.implementation")` minus one, computed here in pure Python and asserted against the published value beginning `360894a1` — a number far beyond any sequential layout.
- Slot 0 is exactly where the implementation's first variable lives: a naive proxy storing its logic address there collides with the implementation's owner on the first delegated call.
- The minus one keeps the label's own hash slot distinct from the data slot, the same trick namespaced storage uses everywhere.
- Because the derivation is a public recipe, tooling and auditors compute the same slot independently — the proxy's metadata is inspectable without trusting the proxy's code.
- In the capstone's computed map the sequential layout ends at slot 8; the namespaced slot exceeds slot 10 by an unbridgeable margin, asserted in the script.

```python
# Computed in Python, asserted in the diagram script:
# slot = int.from_bytes(keccak256(b"eip1967.proxy.implementation")) - 1
#     == 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc
#     > 10 (beyond every sequential slot in the capstone layout)
```

**Follow-up:** An implementation declares a variable whose computed slot equals the implementation slot. How likely, and who checks?

**Detail worth adding:** Cryptographically negligible by chance and checkable by construction: layout dumps compared in CI flag any sequential slot reaching the namespaced region. The residual risk is the deliberate one — a malicious implementation writing the slot directly, which is governance over the upgrade key, not arithmetic.

**Revise:** [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|Upgradeability and Proxies in Solidity]].

</details>

### Transparent versus UUPS, honestly
<!-- q: interview id="b2d16d88" level="advanced" hot="1" -->

Transparent proxy or UUPS — what does each pattern spend, and what does each risk?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Transparent: the proxy checks the caller — the owner reaches admin functions, everyone else is delegated — so admin and logic selectors can never clash; the cost is a check on delegation paths.
- UUPS: the upgrade function lives in the implementation, keeping the proxy minimal; the cost is that the live logic carries the power to replace itself.
- The UUPS risk is concentrated: an unguarded or buggy upgrade function in the implementation is total compromise, and a bad upgrade can leave the proxy with no working upgrade path at all.
- The transparent risk is diffuse: selector separation logic is itself upgrade-critical code, and its check rides on hot paths.
- Honesty clause: neither pattern ran for this course — both are described from [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|lesson 08]]'s fragments and cautions, and the tradeoff is recorded as a choice with costs, not as a measured result.

**Follow-up:** Your users call the owner's admin address by mistake through a transparent proxy. What happens?

**Detail worth adding:** They are delegated into the logic with an admin selector the logic treats as user input — or reverted, depending on the clash the pattern was built to prevent. The check exists so that collision is a revert at worst, never an accidental admin call executed as logic.

**Revise:** [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|Upgradeability and Proxies in Solidity]].

</details>

### Upgradeability is key-risk
<!-- q: interview id="112ce5ca" level="intermediate" hot="2" -->

Make the honest argument about upgradeability in one breath.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Upgradeability converts code-risk into key-risk: the bug that cannot be patched becomes the key that can replace everything.
- Whoever holds the upgrade path holds the funds in effect — a single wallet, a multisig, a timelock each just choose whose compromise is fatal and how slowly.
- Reentrancy made the headlines, but access control and stolen keys have cost more: Ronin's $625M was signers, Parity's $280M was an uninitialised library.
- Mitigations raise the price of the key, they do not remove it: multisig thresholds, timelocks that let users exit before a hostile upgrade lands, renouncing the role entirely.
- The prior question comes first: does this contract need to upgrade at all? Final logic has no key to steal, and its holders trade repairability for that quiet.

**Follow-up:** A timelock of 48 hours guards the upgrade. What does it actually buy a user with funds in the till?

**Detail worth adding:** An exit window: the pending upgrade is public for two days, and a user who distrusts it can withdraw before it lands. It converts a silent takeover into a announced one — governance theatre only if nobody watches the queue.

**Revise:** [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|Upgradeability and Proxies in Solidity]].

</details>

## Gas and proof

### Gas: the order of attack, quoted
<!-- q: interview id="5ac5e1d5" level="intermediate" hot="1" -->

Where does gas actually go, and in what order do you attack it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Creating a storage slot dominates everything: quoted $20{,}000$ against a slot update at $2{,}900$, a cold read at $2{,}100$, a log at $375$, a transient guard's first use near $200$, arithmetic and memory writes near $3$ — quoted schedule, labelled as such everywhere in §03, never measured here.
- So the order of attack is storage first: pack fields so one slot carries several values, cache storage reads in locals inside loops, and keep per-call state in transient storage where the platform offers it.
- Then reads: `immutable` values cost arithmetic-scale reads instead of cold storage reads — a quoted saving of $2{,}097$ per avoided cold read against the $3$ baseline.
- Then the shape of payments: pull over push, so one reverting recipient cannot freeze a loop others depend on.
- Measure before optimising for real: a snapshot diff in CI is where quoted becomes measured, and until that runs on your contract, every figure you quote carries the word quoted with it.

```python
# Quoted schedule, ranked by sorting the quoted numbers — asserted as ORDER
# in the diagram script only. Lesson 09's computed packing trace:
# uint128,uint256,uint128 = 3 slots; grouping the uint128s = 2 slots.
```

**Follow-up:** A colleague caches a storage read that runs once per transaction. What did they save, and what did they risk?

**Detail worth adding:** Roughly one cold-to-warm difference on a single read — pennies — bought with a stale-read risk if anything between the cache and the use writes that slot. The order matters because the cheap wins are the dangerous ones to take blindly.

**Revise:** [[languages/15-solidity/09-gas-optimisation|Gas Optimisation]].

</details>

### Fuzz and invariant testing, modelled
<!-- q: interview id="e3cb69f8" level="intermediate" hot="2" -->

How do you test a contract that cannot be patched after deployment?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Foundry with unit tests first: setup funding named actors, happy paths asserted, reverts expected by name.
- Fuzz by default: one typed parameter generates the input interval — a round trip over $0$, $1$, $250$, $1000$ and the `uint96` maximum asserted in the model — sampling endpoints hand-picked suites rarely include.
- Invariants over sequences: solvency (holdings equal collected minus withdrawn, credits never negative) and supply (balance sum equals total supply) checked after every generated call, not once at the end.
- Modelled proof of the idea: the capstone solvency sequence collects $850$, pays $450$, holds $400$ with credits Ada $350$ and Ben $50$ — equal at every step; the supply sequence holds $1000$ through three transfers to Ada $370$, Ben $340$, Cara $90$, treasury $200$.
- Around the suite: a fork pinned to a fixed block against real counterparties, and static analysis in CI — scanning shapes, sampling inputs, and proving only the small core, in that cost order.

```python
# Model traces — computed in Python, asserted in the diagram script:
# round trips: x - x == 0 for x in (0, 1, 250, 1000, 2**96 - 1)
# solvency: 500, +300, -200, +50, -250 → in 850, out 450, held 400 = 350 + 50.
# break: credit 50, withdraw 51 → -1, flagged at that call.
```

**Follow-up:** What do invariant tests catch that unit tests structurally cannot?

**Detail worth adding:** Multi-step exploits, where every call alone is fine and only a particular combination breaks the system — the $51$-against-$50$ overdraw is invisible to isolated cases and obvious mid-sequence. Unit tests check sequences you thought of; invariant fuzzing explores sequences you did not, which is where real exploits live.

**Revise:** [[languages/15-solidity/10-testing-and-tooling|Testing and Tooling]].

</details>

### When not to use a proxy
<!-- q: interview id="027348aa" level="intermediate" hot="1" -->

When should a contract refuse the proxy pattern entirely?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- When the logic is final and small enough to audit once: an immutable deployment has no upgrade key to steal, no layout to collide, and no reinitialiser to misuse.
- When nobody can be trusted with the key — there is no governance design more honest than the absence of the role.
- When the contract holds other people's money long-term and repairability matters less than the guarantee that the rules cannot change under them.
- When the team cannot operate the obligations a proxy creates: layout diffs in CI, multisig or timelock custody, an upgrade queue someone actually watches.
- A proxy bought "just in case" is insurance whose premium is a permanent attack surface — the just-in-case case is the one to interrogate hardest.

**Follow-up:** The team insists the logic will need fixes. No proxy is acceptable to users. What is the remaining honest option?

**Detail worth adding:** Redeploy and migrate, announced in advance with an exit window — users move funds to the new address knowing the old code is frozen, which is the proxy's benefit bought transparently instead of continuously. Or shrink the claim: keep the immutable core minimal and put the changeable parts in contracts it calls, where failure is contained.

**Revise:** [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|Upgradeability and Proxies in Solidity]].

</details>

## Related
- [[languages/15-solidity/interview/01-language-and-storage|Language and Storage]] — the first half of this bank
- [[web3/interview/01-the-web3-round|The Web3 Round]] — security and judgement questions beyond §03
- [[web3/04-smart-contract-security/index|Smart Contract Security]] — the attack-side answers
