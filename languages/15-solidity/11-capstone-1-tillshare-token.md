---
id: 397d36d4-6525-406c-9ed8-7e7a884c5a46
---

# Capstone 1: TillShare Token

**TillShare is MamaTill's shares as a real token — owner-minted, pausable, transferable — assembled from [[languages/15-solidity/06-inheritance-and-libraries|lesson 06]] and [[languages/15-solidity/07-token-standards-in-solidity|lesson 07]], balances modelled, nothing compiled.**

## Before you start
<!-- bite: 655ef574-0615-4e71-8aa4-d403126d2b24 -->

You should have MamaTill v8 from [[languages/15-solidity/10-testing-and-tooling|10 — Testing and Tooling]] — proxy front, suite specified — plus the role diamond of [[languages/15-solidity/06-inheritance-and-libraries|06 — Inheritance and Libraries]] and the token rules of [[languages/15-solidity/07-token-standards-in-solidity|07 — Token Standards in Solidity]] ready to assemble.

After this lesson you will be able to:

1. State the TillShare spec: who may mint, who may pause, and what a transfer may move.
2. Assemble the token from the inherited role chain and the ERC-20 interface, as fragments.
3. Trace a full ledger — mints, transfers, an allowance spent, a paused revert — with supply conserved at every step.
4. Credit a deposit by the measured delta, naming the fee the sent amount would overstate.

## What this capstone is
<!-- bite: c5964951-9280-48fe-b6d3-b7fe00a73592 -->

The ten lessons before this one taught each mechanism on MamaTill, guided step by step. A capstone works the other way round: **the spec and the contract shapes are given here, and the filling-in is left to you.** You assemble TillShare from pieces you already own, then check each assembled behaviour against the modelled traces — Python dicts standing in for balances, asserted in the diagram script. No Solidity compiler exists on this machine, so every contract fragment below is labelled written-not-run, exactly as in the lessons before.

## Think of it like this
<!-- bite: 098146a5-5d0b-4c09-86fe-9608bdb04e4d -->

Think of a market stall that issues paper share slips. The stall owner prints the slips, customers hold them, slips pass hand to hand, and the stall book always adds up: slips printed equals slips held, at every moment anyone checks. The book is the whole security model — if the totals stop agreeing, the slips stop meaning anything.

**Where the analogy stops working.** Paper slips work whether or not the stall is open. Token balances live in a mapping inside running code: a transfer only happens when someone calls the contract and pays for it, the owner can pause the machine mid-afternoon, and a fee-taking slip loses value on its way into the till. The book still has to add up — the machinery for keeping it honest is smaller, and stranger, than paper.

## Where we stopped
<!-- bite: 8d0711eb-792f-49f4-bbcf-5b7da92e22eb -->

`mama-till/src/MamaTillProxy.sol` fronts v8 with `TillShare.sol` holding only a deposit fragment and `test/MamaTill.t.sol` holding the suite spec. The shares customers deposit are still someone else's token. This capstone issues MamaTill's own: Step 1 states the spec you assemble to, Steps 2 to 5 build it piece by piece, and the worked examples model the ledger it must reproduce.

## Terms used in this lesson
<!-- bite: 0a9a8c3d-d27e-4c0b-babc-303c8af25fbf -->

1. **TillShare**: MamaTill's own share token, the ERC-20-shaped claim customers hold and deposit. One token, one balance per holder.
2. **Mint**: Creating new shares. Here only the owner may mint, through the inherited owner guard.
3. **Allowance**: Permission for one spender to move up to a stated amount of a holder's shares, spent down as it is used.
4. **Total supply**: Every share in existence. The sum of all balances must equal it after every call.
5. **Measured delta**: What actually arrived, read from the till's balance before and after a deposit, rather than the amount the sender claims to have sent.

## Step 1: The spec you assemble to
<!-- bite: aeca10b0-b706-4052-b8aa-c5dd0710cddb -->

Independent assembly starts from a fixed spec, so write against this and nothing else:

1. TillShare inherits the role chain from [[languages/15-solidity/06-inheritance-and-libraries|lesson 06]] unchanged — owner, pause and reentrancy guard as bases, no slot moved.
2. Only the owner mints. Anyone may transfer. A paused token transfers nothing.
3. `transferFrom` spends allowance first and reverts past it, exactly as an ERC-20 spender expects.
4. Deposits into the till credit the measured delta, never the sent amount.

**Done when** you can recite the four lines and say which earlier lesson each one assembles.

## Step 2: Roles inherited, token attached
<!-- bite: 4b08c6c0-83f3-446d-bef1-304ac8d910a2 -->

The assembly, as a labelled fragment — written, not run. The declaration order follows [[languages/15-solidity/06-inheritance-and-libraries|lesson 06]]'s convention, most base-like first:

```solidity
contract TillShare is ERC20Share, MamaTillRoles {
    mapping(address => uint256) private _balances;
    mapping(address => mapping(address => uint256)) private _allowances;
    uint256 private _totalSupply;
}
```

`MamaTillRoles` brings the owner check, the pause switch and the guard from [[languages/15-solidity/06-inheritance-and-libraries|lesson 06]] with their slots untouched. `ERC20Share` brings the token behaviour of [[languages/15-solidity/07-token-standards-in-solidity|lesson 07]]. The order the compiler will linearise is computed in Step 3; the state above is the filling you supply in Practice.

**Done when** your fragment shows both bases named, and you can say which lesson each base came from.

## Step 2: Roles inherited, token attached: where `super` lands
<!-- bite: 7266c596-e637-475d-9e4b-a36c142d0d0c -->

The linearisation, computed by the merge of [[languages/15-solidity/06-inheritance-and-libraries|lesson 06]] from this graph:

```text
TillShare, MamaTillRoles, GuardedTill, OwnableTill,
PausableTill, TillCore, ERC20Share, Context
```

Eight names, each once. A hook defined in `GuardedTill` that ends with a `super` call therefore reaches `OwnableTill`, the next name in the order — the same landing [[languages/15-solidity/06-inheritance-and-libraries|lesson 06]] traced on the diamond alone, now with the token bases behind it. No base appears twice, and the shared `TillCore` state sits in one place only.

**Done when** you can write the order from memory and name the contract a `super` call from `GuardedTill` reaches.

## Step 3: The interface, as a fragment
<!-- bite: 605cb898-555a-468b-8fb4-14d4604e821f -->

Callers meet TillShare through its interface, given here as a labelled fragment — written, not run. The selectors beside it are computed from the signatures by the diagram script's Keccak-256, not observed on any chain:

```solidity
interface IERC20Share {
    function totalSupply() external view returns (uint256);          // 18160ddd
    function balanceOf(address who) external view returns (uint256); // 70a08231
    function transfer(address to, uint256 amount) external returns (bool);
    function approve(address spender, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount)
        external returns (bool);
    function allowance(address owner, address spender)
        external view returns (uint256);                             // dd62ed3e
    function mint(address to, uint256 amount) external;              // 40c10f19
}
```

`transfer` keeps its familiar selector `a9059cbb` and `transferFrom` carries `23b872dd`, both computed in earlier lessons. `mint` is TillShare's own addition, gated in Step 4.

**Done when** you can match each function above to its selector comment, and say why `mint` is not part of ERC-20.

## Step 4: Minting behind the owner guard
<!-- bite: 4526af87-f989-4ab5-8b9d-39191f42f1d2 -->

Minting is the one place supply grows, so it sits behind the inherited owner check, as a labelled fragment — written, not run:

```solidity
function mint(address to, uint256 amount) external onlyOwner {
    _totalSupply += amount;
    _balances[to] += amount;
    emit Transfer(address(0), to, amount);
}
```

Two updates per mint, supply and balance together, so the conservation law of Step 6 holds from the first call. A non-owner call reverts at the modifier before the body runs — worked example 1 models both paths.

**Done when** your mint fragment shows the guard first and the two updates grouped, with the supply event emitted.

## Step 5: Transfers, allowances and the pause
<!-- bite: f241b460-1dde-4abf-bc74-29e4a6bfff4d -->

Transfers move balances; allowances gate who may move them for someone else. The fragment — written, not run — keeps the pause check from the inherited roles in front of both doors:

```solidity
function transferFrom(address from, address to, uint256 amount)
    external whenNotPaused returns (bool) {
    require(_allowances[from][msg.sender] >= amount, "allowance");
    _allowances[from][msg.sender] -= amount;
    _balances[from] -= amount;
    _balances[to] += amount;
    emit Transfer(from, to, amount);
    return true;
}
```

Spend the allowance down before moving balances, revert past it, and let the pause revert before either happens. Worked example 2 traces one allowance spent and one paused transfer refused.

**Done when** your fragment decrements the allowance before touching balances, and names the pause guard by its inherited name.

## Step 6: Depositing, measured
<!-- bite: 2d66a3ab-5845-4a35-8301-d74fdfdafa5f -->

The till side of the assembly, from [[languages/15-solidity/07-token-standards-in-solidity|lesson 07]]: credit what arrived. The fragment — written, not run — measures the till's own balance around the transfer:

```solidity
uint256 before_ = IERC20Share(shareToken).balanceOf(address(this));
safeTransferFrom(shareToken, msg.sender, address(this), amount);
uint256 received = IERC20Share(shareToken).balanceOf(address(this)) - before_;
credits[msg.sender] += received;
```

`safeTransferFrom` is the wrapper of [[languages/15-solidity/07-token-standards-in-solidity|lesson 07]], answering tokens that return no value. The credit line uses `received` — worked example 3 shows the $25$ a fee-taking token would otherwise invent.

**Done when** your deposit fragment credits `received` and never the sent `amount`, and you can say why both are in the code.

## Worked example 1: minting to a supply of $1000$
<!-- bite: 4f82af81-16fd-473a-b0cd-cf1777d0d3b7 -->

Modelled ledger, Python dicts standing in for balances, asserted in the diagram script. The owner mints for three holders:

1. Mint $500$ to Ada: supply $0 + 500 = 500$; balances sum to $500$. Equal.
2. Mint $300$ to Ben: supply $500 + 300 = 800$; the sum follows it to $800$.
3. Mint $200$ to the treasury: supply $800 + 200 = 1000$; the sum is $1000$. Equal at every step.
4. A mint attempted by a non-owner reverts at the guard: Ada's balance stays $500$ and supply stays $1000$.

Transfer $120$ from Ada to Ben: Ada $500 - 120 = 380$, Ben $300 + 120 = 420$, and the sum is still $1000$ — a transfer moves shares, it never creates them.

## Seeing the token and deposit pipeline
<!-- bite: 54e47cf8-659f-4638-a910-06e82c49ce4b -->

The assembled flow with its modelled numbers: minting to a supply of $1000$, transfers and an allowance spend that conserve it, a paused transfer that moves nothing, and a measured deposit that credits $225$ of $250$ sent. Solidity spellings in the steps are labelled fragments; the figures here are computed.

![TillShare token pipeline modelled in Python for this lesson: the owner mints 500 to Ada, 300 to Ben and 200 to the treasury for a supply of 1000, transfers of 120 and 10 and an allowance spend of 90 move shares while the sum stays at supply, a paused transfer reverts with no balance moved, and a deposit of 250 through a fee-taking token credits the measured 225](images/sol-capstone-pipeline.svg)

## Worked example 2: an allowance spent, a pause honoured
<!-- bite: 8610c2b0-4c4b-4cbb-be68-d32c5dc1f93a -->

Same modelled ledger, continued — Ben stands at $420$ after worked example 1:

1. Ben approves Cara for $150$: the allowance entry reads $150$.
2. Cara spends $90$ from Ben to herself: allowance $150 - 90 = 60$ remains; Ben $420 - 90 = 330$, Cara $90$. The sum is still $1000$.
3. The owner pauses the token. Ada's transfer of $10$ to Ben reverts: Ada stays $380$, Ben stays $330$ — nothing moved, supply untouched.
4. Unpaused, the same $10$ lands: Ada $370$, Ben $340$. Final ledger: Ada $370$, Ben $340$, Cara $90$, treasury $200$ — $370 + 340 + 90 + 200 = 1000$.

One revert, zero drift. That is the pause doing its whole job.

## Worked example 3: the deposit, measured
<!-- bite: 9514ed84-e6ff-46f8-9fa5-6090dd6dc6ba -->

Modelled trace, fresh numbers for the till side. The till holds $1000$ of a fee-taking share token before Ada deposits:

1. Ada sends $250$. The token keeps a fee of $25$ on the way in.
2. The till's balance reads $1000 + 250 - 25 = 1225$ afterwards.
3. Measured delta: $1225 - 1000 = 225$. That — and only that — is credited.
4. Crediting the sent amount instead would overstate Ada's credit by $250 - 225 = 25$: shares booked that never arrived.

The fragment in Step 6 exists for exactly this $25$.

## Worked example 4: the approve race, spent twice
<!-- bite: ce315bf4-69e0-4559-b0cd-b261d5dca84f -->

Modelled from [[languages/15-solidity/07-token-standards-in-solidity|lesson 07]]'s fourth break, on this token's allowance:

1. Ben approves Cara $100$. Before Ben zeroes it, Cara spends the $100$.
2. Ben's second approval of $100$ lands on the spent allowance, reading $100$ again.
3. Cara spends that too. Total moved under one intended approval: $100 + 100 = 200$.
4. The defence stands beside the trace: a token that reverts on approving while any allowance stands blocks step 2 until the allowance is zero — modelled here as the revert the guard produces.

## The Solidity in this lesson
<!-- bite: 280ead7e-440e-4023-8929-235dc44ac9b9 -->

1. **Assembly by inheritance**: `TillShare is ERC20Share, MamaTillRoles` — role bases and token base composed in [[languages/15-solidity/06-inheritance-and-libraries|lesson 06]]'s declaration convention, slots unmoved.
2. **Computed linearisation**: eight names from `TillShare` to `Context`, with `super` from `GuardedTill` landing on `OwnableTill`.
3. **Interface discipline**: ERC-20 signatures plus an owner-gated `mint`, selectors computed and commented, never observed.
4. **Guarded supply growth**: `onlyOwner` on `mint`, supply and balance updated together, `Transfer` emitted from the zero address.
5. **Allowance-first spending**: decrement, then move, behind `whenNotPaused` — a paused token spends nothing at all.
6. **Measured crediting**: balance before, safe transfer, balance after, credit the difference.

## Common pitfalls and traps
<!-- bite: aef05cae-6d96-4ee5-a7d9-1f5e1e0a8b9f -->

1. **Minting without the guard.** Supply is the one number every other check trusts; an open mint makes the conservation law vacuous.
2. **Moving balances before spending allowance.** The spender's right must shrink first, or a reentrant path spends it twice.
3. **Crediting the sent amount.** Fee-taking tokens turn that line into $25$ of invented shares, as worked example 3 shows.
4. **Testing transfers only while unpaused.** The pause is a door too; the modelled revert in worked example 2 is behaviour, not absence of it.
5. **Filling the spec from memory instead of the four lines.** Independent assembly means assembling to the stated spec — then checking against the traces.
6. **Claiming fragment output.** Nothing compiled here; selectors are computed and ledgers modelled, and the lesson says so wherever either appears.

## Check your understanding
<!-- bite: b9d99fb6-33a4-4699-b73b-f9ce925564a7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="51f9bdf6" -->
   Who may mint TillShare, in the spec of Step 1?
   - [ ] Anyone holding shares
   - [x] Only the owner, through the inherited owner guard
   - [ ] Any approved spender

   <details><summary>Answer</summary>

   Only the owner. Minting grows total supply — the number every balance check trusts — so the spec puts it behind `onlyOwner`, and a non-owner call reverts at the modifier before the body.

   </details>

2. <!-- q: exact id="8639b645" answer="1000" -->
   The owner mints $400$ to one holder and $600$ to another. Type the total supply afterwards.

   <details><summary>Answer</summary>

   $1000$. $400 + 600 = 1000$ — supply and the sum of balances move together, which is the conservation law worked example 1 traces.

   </details>

3. <!-- q: gap id="a05b6922" answers="allowance" -->
   A spender decrementing the amount someone approved before moving balances is spending down an ___.

   <details><summary>Answer</summary>

   Allowance. It is spent down first so the right shrinks before value moves — the ordering Step 5's fragment keeps.

   </details>

4. <!-- q: mcq id="d82b2c6c" -->
   A paused TillShare receives a transfer call. What happens?
   - [x] It reverts and no balance moves
   - [ ] The transfer lands but emits no event
   - [ ] Only the allowance is spent

   <details><summary>Answer</summary>

   It reverts, moving nothing. Worked example 2 models the paused $10$ refused with Ada at $380$ and Ben at $330$ before and after — the pause guard runs before any balance changes.

   </details>

5. <!-- q: open id="bfc3306e" -->
   Write TillShare's linearisation from memory and name where `super` lands from `GuardedTill`.

   <details><summary>Answer</summary>

   Model answer: `TillShare`, `MamaTillRoles`, `GuardedTill`, `OwnableTill`, `PausableTill`, `TillCore`, `ERC20Share`, `Context`. `super` from `GuardedTill` reaches `OwnableTill`, the next name in the order — inherited from [[languages/15-solidity/06-inheritance-and-libraries|lesson 06]], with the token bases behind the role chain.

   </details>

6. <!-- q: open id="99f9b129" -->
   Why does the deposit fragment read the till's balance twice instead of crediting the amount sent?

   <details><summary>Answer</summary>

   Model answer: because a fee-taking token delivers less than it was sent — $225$ of $250$ in worked example 3. Reading before and after measures what arrived; crediting the sent amount books the $25$ fee as shares that never entered the till.

   </details>

## Check your understanding: worked problems
<!-- bite: 63f82e93-095c-4f0e-bb5f-346c6d86c805 -->

1. <!-- q: exact id="f70181e2" answer="320" -->
   Ada holds $500$ shares and transfers $180$ to Ben. Type Ada's balance afterwards.

   <details><summary>Answer</summary>

   $320$. $500 - 180 = 320$, with Ben gaining the same $180$ and the sum unchanged.

   </details>

2. <!-- q: exact id="2c923e20" answer="60" -->
   Ben approves Cara for $150$. Cara spends $90$. Type the allowance that remains.

   <details><summary>Answer</summary>

   $60$. $150 - 90 = 60$ — the worked example 2 remainder, spent down before balances moved.

   </details>

3. <!-- q: exact id="2169083a" answer="225" -->
   A till holds $1000$. A customer sends $300$ of a token taking a $75$ fee. Type the measured deposit the till may credit.

   <details><summary>Answer</summary>

   $225$. $(1000 + 300 - 75) - 1000 = 225$ — the balance delta, not the $300$ sent.

   </details>

4. <!-- q: open id="0b46752e" -->
   State the conservation law for TillShare in words, and name the two updates a mint must make together to keep it.

   <details><summary>Answer</summary>

   Model answer: the sum of all balances equals total supply after every call. A mint updates total supply and the recipient's balance together, before emitting `Transfer` — the grouping Step 4's fragment keeps, so no observable state breaks the equality.

   </details>

## Practice — independent task
<!-- bite: db2090e2-cb46-4a62-9c2d-51d8700078fe -->

Assemble TillShare yourself, from the spec and the fragments, in `mama-till/src/TillShare.sol`:

1. Write the contract shell with both bases named, then fill `mint` behind `onlyOwner`, `transfer` and `transferFrom` behind `whenNotPaused`, with the allowance decremented first in `transferFrom`.
2. Beside the code, write the linearisation and mark where `super` from `GuardedTill` lands.
3. Add the measured deposit path to the till fragment, crediting `received`, and beside it the worked example 3 numbers in words.

**Done when** the file shows the guarded mint, the allowance-first spend and the measured credit by name, the linearisation is written beside it, and every fragment is labelled written-not-run.

## Your project so far
<!-- bite: 8d733e54-7981-446e-8839-1f801f87f074 -->

Everything gathered in one place — the earlier files unchanged, the token now TillShare's own:

```text
mama-till/
├── src/MamaTill.sol    ← lesson 06: v5 with inherited owner, pause and guard roles; written, not run
├── src/TillShare.sol   ← lessons 07+11: measured deposit fragment, now the v9 capstone token; written, not run
├── src/MamaTillProxy.sol ← lesson 09: v8 proxy front with gas-pass plan; written, not run, savings quoted
└── test/MamaTill.t.sol ← lesson 10: suite spec — units, fuzz round trip, solvency invariants, pinned fork; written, not run
```

TillShare gained its own ledger in this lesson; the deposit fragment of [[languages/15-solidity/07-token-standards-in-solidity|lesson 07]] is the same file, grown into the token it was depositing.

## Tradeoffs, limits and extensions
<!-- bite: 3469b74e-6648-473c-a436-70e76e95c9be -->

**Minting stays owner-only, and that is a deliberate trust choice, not a missing feature.** A token whose supply anyone can grow has no conservation law worth the name; the cost is a central minter whose key must be guarded like the upgrade key of the next lessons. The same honesty applies to the pause: stopping all transfers is a safety switch and a censorship switch in one, which is why its modelled revert deserves the same tracing care as a transfer. Limits stay plain: the ledger here is modelled arithmetic, the role order computed — neither is a compiled token, and discovering what a real compiler would refuse is work the toolchain lessons exist for.

## Before moving on
<!-- bite: 3288461e-2c22-419a-94d6-f5b72c0eb54f -->

TillShare now stands assembled to spec — roles inherited in a computed order, supply minted only by the owner, allowances spent before balances move, deposits credited by what arrived — with every balance a modelled trace and every fragment labelled. The token itself is one immutable deployment so far; fixing it would mean a new address and stranded holders.

**Next:** [[languages/15-solidity/12-capstone-2-proxy-upgrade|12 — Capstone 2: Proxy Upgrade]] supplies the upgrade path — V1 to V2 laid out slot by slot — so the till can change its logic without changing its address or its storage.

## Related
<!-- bite: 9c6471f0-61d9-49a2-a022-0f6bd3fd2bc9 -->
- [[languages/15-solidity/06-inheritance-and-libraries|inheritance and libraries]] — the role bases assembled here
- [[web3/03-smart-contracts/02-token-standards|token standards]] — the interface and its breaks
- [[languages/15-solidity/10-testing-and-tooling|testing and tooling]] — the suite this token joins
- [[web3/frameworks/solidity/index|the Solidity toolchain]] — putting the fragments on a machine that runs them

## About this lesson
<!-- bite: 3f92a1c8-4d5e-4a21-9c03-7b2e58f41a06 -->

- **Written, not run; traces modelled:** no compiler or EVM was available for this capstone — one quick recheck found no `solc` copy in neighbouring projects — so every Solidity fragment here is labelled written-not-run and no compile or test outcome is claimed. What was modelled in `scripts/diagrams/solidity_course.py` is the token's arithmetic: the eight-name C3 order, the ledger from mints of $500$, $300$ and $200$ through allowance and pause to final balances Ada $370$, Ben $340$, Cara $90$, treasury $200$ at supply $1000$, the measured deposit of $225$ from $250$ sent, and the IERC20 selectors computed by Keccak-256 — each asserted there and labelled modelled wherever it appears.
- **Level:** Intermediate capstone. Independent assembly of the role machinery and token standard into v9, with the filling-in left to the learner as the standard asks.
