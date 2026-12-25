---
id: 15645ec4-39fd-499f-9d61-c36b476b72cb
---

# Inheritance, Libraries and Composition

**Inheritance lets one contract reuse another contract's code and state, and C3 linearisation decides the single order every `super` call follows.**

## Before you start
<!-- bite: 858caa9b-7486-41c3-b657-f4274f80fa49 -->

You should have MamaTill v4 from [[languages/15-solidity/05-events-and-logs|05 — Events and Logs]], with guarded entry points and every state change emitting, and the storage slots from [[languages/15-solidity/03-storage-memory-calldata|03 — Storage, Memory and Calldata]] still in mind.

After this lesson you will be able to:

1. Compute the linearised order of a small inheritance graph, including a diamond, and say where a `super` call lands.
2. Tell an interface, an abstract contract and a library apart, and say what each one compiles to.
3. Explain why an external library still runs in your storage, and why that is acceptable only because it can hold no state.
4. Restructure MamaTill so its owner, pause and guard roles are inherited pieces, without moving any existing slot.

## What inheritance and libraries are
<!-- bite: 1cfe9935-6e3a-4d8d-adb9-75e5fc5893be -->

MamaTill now has disciplined doors and a voice. But what happens when a second till needs the same owner check, the same pause switch and the same reentrancy guard? Copying the code three times means three places to fix and three chances to drift. Inheritance is building a new contract on the code and state of existing ones, instead of starting from nothing. A library is a bundle of functions a contract attaches to its types or calls without inheriting any state at all. Most real token contracts are assembled from ready-made, tested pieces in exactly these ways, so the rules for combining pieces safely are the subject here.

## Think of it like this
<!-- bite: d1c7efcb-b027-4f97-8d17-59c04e38b324 -->

Think of franchise shops built from one operations manual. Every shop copies the same chapters — till rules, opening hours, how refunds work — and adds its own pages for its own stock. Nothing is retyped; a correction to the manual reaches every shop at once.

**Where the analogy stops working.** A copied manual chapter cannot quietly reorder the stockroom. Inheritance can: every variable a base contract declares takes numbered slots in the derived contract, so the order contracts are combined in decides where everything lives. And when two chapters both say how to handle a refund, a franchise can shrug; a contract must follow exactly one order, computed before deployment, with no appeal afterwards.

## Where we stopped
<!-- bite: 36af9bc8-b575-47dc-adc4-e9554549e75f -->

`mama-till/src/MamaTill.sol` holds v4: one flat file carrying the owner check, the pause flag, the reentrancy guard, the totals, the credited balances and three events. Nothing is reused yet — every role lives inside `MamaTill` itself. Step 1 splits the roles into base contracts and recombines them, and the slot numbers from [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] must not move while that happens.

## Terms used in this lesson
<!-- bite: 3df6170a-ed56-42a0-a948-8c43e33ee413 -->

1. **Inheritance**: This is also known as being derived from a base. A child contract receives its parents' code and state variables, and may add its own.
2. **Linearisation**: The single most-derived-first ordering of a contract and all its bases, computed by the C3 algorithm. Every override chain follows this order.
3. **Override**: A child replacing a parent's function. When several parents define the same function, the child must name them all in `override(A, B)`.
4. **Abstract contract**: A contract that may declare state and unfinished functions, marked `abstract` and `virtual`, and so cannot be deployed on its own. It exists to be inherited from.

## Terms used in this lesson: libraries and composition
<!-- bite: 5b3aac93-0cf4-4af2-aa77-1632a0799295 -->

5. **Interface**: A declaration of function signatures with no state, no constructor and no implemented bodies. It costs nothing at runtime, because calls through it are ordinary calls by selector.
6. **Library**: A bundle of functions attached by `using for` or called by name. Internal library functions are inlined into the caller; external ones are separate deployed code reached by a delegated call.
7. **`using for`**: Syntax that attaches a library's functions to a type, so `value.max(other)` reads as a method call. It changes readability, not dispatch.
8. **Composition**: Building a system from separate contracts connected by explicit interfaces, rather than one deep inheritance chain. The preferred shape for anything beyond small shared pieces.

## Step 1: Inheritance, and the linearisation rule
<!-- bite: 77c3ad2b-0037-4e01-8bee-fbd879f1c634 -->

Solidity allows a contract to inherit from several parents, and resolves the combination into one order by **C3 linearisation**. The declaration from the standard token shape shows the one rule that surprises everyone:

```solidity
contract Token is Context, ERC20, Ownable, Pausable { }
//                ↑ most base-like ................ most derived ↑
```

**Bases are declared from most base-like to most derived, left to right**, and that is the reverse of the order they run in. Get the declaration backwards and the compiler rejects the contract with a linearisation error that reads like nonsense until you know this rule. Worked example 1 computes the order for this exact graph.

**Done when** you can state which end of the list runs first after the derived contract, and why getting it backwards is a compile error rather than a style issue.

## Step 1: Inheritance, and the linearisation rule: `super` and the diamond
<!-- bite: ea5e9b7f-77f8-4229-8307-a192f5b1b386 -->

`super` calls the **next contract in the linearised order**, not the immediate parent. In a diamond — two parents sharing one grandparent — `super.foo()` may therefore land somewhere you did not declare in that contract. This is how the standard token hooks compose: each override calls `super`, and the chain runs through every mixin exactly once:

```solidity
function _update(address from, address to, uint256 v)
    internal override(ERC20, ERC20Pausable)     // must name every parent that defines it
{
    super._update(from, to, v);
}
```

**`override(A, B)` is mandatory when multiple parents define the function.** The compiler forcing you to name them is a deliberate guard against silently inheriting the wrong implementation.

**Done when** you can say, for any contract in a diamond, which contract its `super` call reaches, by pointing at the linearised order rather than at the declaration line.

## Step 1: Inheritance, and the linearisation rule: MamaTill's roles as bases
<!-- bite: 4b57c4f1-307a-4a5f-8107-d7cdc95b5666 -->

Split MamaTill's roles into bases, as a labelled fragment folded into v4 — written, not run. `TillCore` holds the shared state, `OwnableTill` and `PausableTill` each add one role over it, and the diamond closes in `GuardedTill`:

```solidity
abstract contract TillCore { /* totals, balances, events: as in v4 */ }
abstract contract OwnableTill is TillCore { /* onlyOwner lives here */ }
abstract contract PausableTill is TillCore { /* paused flag and setPaused live here */ }

abstract contract GuardedTill is PausableTill, OwnableTill { /* hook lives here */ }
contract MamaTillRoles is GuardedTill { /* entry points as in v4 */ }
```

Nothing here is compiled for this lesson, and the variable declarations stay in the same relative order, so slots $0$ to $5$ from [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] keep their numbers. Worked example 2 computes the order of this diamond.

**Done when** your fragment shows the five contracts, the bases declared most base-like first, and a note that no slot moved.

## Step 2: Abstract contracts and interfaces
<!-- bite: 65f65cc0-7e18-47c3-969b-cacca25782f2 -->

Two declarations that look alike and do different jobs:

```solidity
interface IVault {                  // no state, no constructor, all external
    function deposit() external payable;
}

abstract contract Base {            // may have state and implemented functions
    function _hook() internal virtual;   // `virtual` = overridable
}
```

**Interfaces cost nothing at runtime** — they are a compile-time description of an ABI, and calling through one emits the same ordinary call as calling a raw address with the right selector. An abstract contract, by contrast, carries real state and real code into its children; it simply cannot be deployed alone because some of its functions are left unfinished on purpose.

**Done when** you can say which of the two declares state, which one can be deployed alone, and why neither costs anything extra to call through.

## Step 3: Libraries — two very different things under one keyword
<!-- bite: 2878035e-f881-4596-8451-5d3a6748dd35 -->

```solidity
library Math {
    function max(uint256 a, uint256 b) internal pure returns (uint256) {
        return a > b ? a : b;
    }
}

using Math for uint256;             // now: someUint.max(other)
```

One keyword, two mechanisms. Which one you get depends entirely on whether the library functions are `internal` or `external`. The next two bites separate them, because confusing them is how a delegated call into surprising storage happens.

**Done when** you can point at `max` and say which mechanism it uses, from its visibility alone.

## Step 3: Libraries — two very different things under one keyword: internal libraries inline
<!-- bite: da67b816-d996-4f50-acbd-2323bd412566 -->

**`internal` library functions are inlined into your bytecode at compile time.** There is no call, no separate deployment and no gas overhead — the compiler pastes the body where it is used. This is how almost every library you will actually use works, including the standard `Math`, `SafeCast` and `Strings` bundles: code reuse with no runtime cost at all.

That is also why `using X for Y` is **syntax only**. It attaches functions to a type for readability; nothing about dispatch changes. The most common instance, attaching the safe token helpers to the token interface, returns in the next lesson as the correct default for every token interaction.

**Done when** you can say what `using for` changes (readability) and what it does not (dispatch, cost, storage).

## Step 3: Libraries — two very different things under one keyword: external libraries delegate
<!-- bite: d1c7cf8a-9b82-4b02-a913-6966298947fc -->

**`external` and `public` library functions are different**: the library is deployed separately, and calls to it are delegated calls that must be linked at deployment. Consequences, each one load-bearing:

- The library's code runs **in your contract's storage context**, reading and writing your slots
- Deployment requires a link step (`--libraries` in the Foundry/Hardhat tooling, spelling as a fragment — nothing ran here)
- It saves bytecode size when several contracts share large logic — the main reason to bother

**Done when** you can name the storage a delegated library call touches.

## Step 3: Libraries — two very different things under one keyword: external libraries delegate: why it is tolerable
<!-- bite: bc1fcbd2-67f7-4a46-a628-757485d6b638 -->

- **A library can never hold state or receive ETH**, which is the safety property that makes delegating to one acceptable

That line is the whole safety argument. Delegated code that could keep its own money would be a honeypot; delegated code that can only ever touch the caller's storage, and holds nothing itself, is merely shared logic.

**Done when** you can state the property that makes delegating to a library tolerable, and what a delegated body that could hold funds would become.

## Step 4: Composition beats inheritance, more here than elsewhere
<!-- bite: 7925b544-047e-4690-adaa-ca271ba81e93 -->

Deep inheritance hierarchies are actively harmful in this environment:

- **Every parent's storage variables occupy slots in the child**, so the inheritance chain *is* your storage layout — and a change in a base contract shifts every derived contract's slots → [[web3/02-ethereum-and-the-evm/05-storage-layout-and-the-state-trie|storage layout]]
- **Bytecode accumulates** against the $24$ KB deployment limit (EIP-170)
- **Auditors must read the whole chain** to know what a function does. Reviewability is a security property here, not a nicety

**Prefer separate contracts with explicit interfaces**, or small mixins with clear responsibilities. The reserve-array convention — `uint256[50] private __gap;` at the end of every upgradeable base — exists so a base can add variables later without shifting its children, and it is mandatory in upgradeable systems. MamaTill's role split in Step 1 follows the small-mixin end of this advice: three roles, one diamond, no deeper.

**Done when** you can give all three costs of a deep chain, and say what the reserve array buys in an upgradeable base.

## Step 5: Use OpenZeppelin
<!-- bite: 72e8588b-2ace-4750-a50f-ca9d842643d4 -->

This is the practical takeaway, and it is not a cop-out:

```solidity
import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";
import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
```

**These implementations are audited, adversarially reviewed for a decade, and battle-tested across billions of dollars.** Your hand-rolled token is not, and the bugs in it are the specific bugs already fixed there.

**Done when** you can say why inheriting the standard implementations beats writing your own token.

## Step 5: Use OpenZeppelin: versions and alternatives
<!-- bite: c42c00b9-96e4-40c1-bab4-f685ebd18a01 -->

Two caveats. Version 5 made breaking changes — the owner is now an explicit constructor argument, and the old before-transfer hook was replaced by the single update hook — so version-match any tutorial you follow. And proxy-based systems need the upgradeable variant of the package, whose initialisers replace constructors; that machinery gets its own lesson later in this subject. Solady is the notable alternative: same primitives, aggressively gas-optimised, assembly-heavy and less approachable to read — reasonable when gas dominates and your reviewers are comfortable with it.

**Done when** you can name the two version-5 changes, and say when Solady is a reasonable alternative rather than a default.

## Worked example 1: the Token order, merged step by step
<!-- bite: 2d536392-4e94-41e3-b288-e5d9bd12df68 -->

Modelled computation — C3 implemented in this course's diagram script from the graph below, asserted there. It does not claim any chain or compiler ran. The declared graph, most base-like first: `Token is Context, ERC20, Ownable, Pausable`, with `ERC20`, `Ownable` and `Pausable` each derived from `Context`.

1. Reverse the declaration for precedence: `Pausable`, `Ownable`, `ERC20`, `Context`. Most derived base first — one operation: reverse the list.
2. Merge the four parent orders. `Pausable` heads its own order and appears in no tail, so it is taken next.
3. `Context` now heads an order but sits in the tail of `Ownable`'s order, so it is blocked. `Ownable` heads its order and appears in no tail: taken next.
4. Same test again: `ERC20` is taken, then `Context` alone remains: taken last.

Result: `Token`, `Pausable`, `Ownable`, `ERC20`, `Context` — five names, each exactly once. The merge was computed, and a `super` call from `Token`'s own override would reach `Pausable` first.

## Seeing the linearised order
<!-- bite: 79899dac-d168-4b28-833f-64ae7861a67c -->

The MamaTill roles diamond as a flow, with the contract a `super` call from `GuardedTill` reaches picked out. The shared base appears once, at the end, under both branches.

![C3 linearisation of the MamaTill roles diamond computed in Python for this lesson: MamaTillRoles then GuardedTill then OwnableTill then PausableTill then TillCore, and a super call inside GuardedTill reaches OwnableTill as the next name in that order](images/sol-c3-linearisation.svg)

## Worked example 2: the MamaTill diamond, and where `super` lands
<!-- bite: 6c60955c-2437-4d7d-8fc7-55f5db5937f9 -->

Modelled computation over Step 1's graph: `GuardedTill is PausableTill, OwnableTill`, both parents derived from `TillCore`, and `MamaTillRoles is GuardedTill`.

1. `GuardedTill` declares `PausableTill` before `OwnableTill`, most base-like first, so precedence reverses them: `OwnableTill` before `PausableTill`.
2. Merge `OwnableTill`'s order (`OwnableTill`, `TillCore`), `PausableTill`'s order (`PausableTill`, `TillCore`) and the precedence list. Take `OwnableTill`.
3. `TillCore` heads a remaining order but sits in `PausableTill`'s tail, so it waits. Take `PausableTill`, then `TillCore`.

Full order: `MamaTillRoles`, `GuardedTill`, `OwnableTill`, `PausableTill`, `TillCore`. So a hook defined in `GuardedTill` that ends with `super._hook()` hands control to `OwnableTill` — the next name in the order, even though `OwnableTill` was declared second. Predict that from the declaration line alone and you will predict it wrong.

## Worked example 3: an order that cannot exist
<!-- bite: b7acdf54-21ee-40d1-a4c2-dc570f0d7cd9 -->

Modelled rejection, asserted in the diagram script as a failed merge. Graph: `X` needs `A` before `B`, `Y` needs `B` before `A`, and `Z` inherits from both `X` and `Y`.

1. Any order for `Z` must place `A` before `B` (following `X`) and `B` before `A` (following `Y`) — one step: write the two demands side by side.
2. The merge takes whichever of `X` and `Y` it can, then finds both `A` and `B` blocked: each heads an order while sitting in the other's tail.
3. No candidate exists, so the merge fails. In a real compile this is the linearisation error: the graph itself is contradictory, and no declaration order fixes it.

The repair is structural, not syntactic: remove one demand, for example by giving `X` and `Y` a shared intermediate base instead of opposite orders.

## Worked example 4: one attached call, two mechanisms
<!-- bite: 2a726260-bd27-4ab5-af2d-649338f5471f -->

Modelled traces for `250.max(100)` under each mechanism from Step 3. No call ran; these are the contexts each mechanism creates.

1. **Internal library.** `using Math for uint256;` attaches `max`. The call resolves to `Math.max(250, 100)`, the body is pasted in at compile time, and the result $250$ is produced inside `MamaTillRoles` with no delegated call at all.
2. **External library.** The same spelling resolves to a delegated call to deployed `Math` code. The code runs with `MamaTillRoles` as the storage owner, `msg.sender` still the original caller, and any slot the body touches is a MamaTill slot.
3. **The difference that matters.** Step 3's safety property separates them: the external body can hold no state and receive no ETH of its own, so the worst it can do is act on the caller's storage — which is why linking such a library is an audited decision, not a casual one.

Same dot, two machines underneath. Visibility on the library function is the only thing that chooses between them.

## The Solidity in this lesson
<!-- bite: 6de0736f-c2f1-40b2-a58c-cd78c727cccc -->

1. **Multiple inheritance declaration**: `contract Token is Context, ERC20, Ownable, Pausable` — bases most base-like first, most derived last; the reverse of run order.
2. **`super`**: Calls the next contract in the linearised order, which in a diamond need not be either declared parent of the contract you are writing.
3. **`override(A, B)`**: Naming every parent that defines the function. Mandatory with multiple defining parents, and a guard against silent wrong inheritance.
4. **Interface vs abstract contract**: Interfaces declare signatures with no state and cost nothing at runtime; abstract contracts carry state and unfinished `virtual` functions into their children.
5. **Libraries**: `internal` functions inline into the caller with no call at all; `external` functions are deployed code reached by delegated call, linked at deployment, unable to hold state or receive ETH. `using X for Y` is readability only.

## Common pitfalls and traps
<!-- bite: bc6fb4ad-c447-47eb-bb70-7c5481dfdb7a -->

1. **Declaring bases most-derived first.** The compiler rejects it, and the error names contracts rather than the rule you broke.
2. **Assuming `super` means the parent.** It means the next name in the linearised order, which a diamond can place two branches away from your declaration.
3. **Forgetting one parent in `override(A, B)`.** The compiler refuses until every defining parent is named — that refusal is protection, not bureaucracy.
4. **Hand-rolling a standard token.** The bugs are known, fixed and published; writing your own reintroduces them under your own name.
5. **Confusing the two library mechanisms.** An external library runs in your storage. Treat linking one with the same care as delegating to any other code.
6. **Growing a deep chain to be clever.** Every level adds slots, bytecode and auditor reading. Small mixins or separate contracts carry the same reuse with less to review.
7. **Omitting the reserve array in an upgradeable base.** The first added variable then shifts every child's slots, which is the collision the next lessons make expensive.

## Check your understanding
<!-- bite: a708b32e-3ad7-423a-87b9-74a156e121a9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="edf71190" -->
   Bases are declared most base-like first. A `super` call in the derived contract reaches which base first?
   - [ ] The leftmost declared base
   - [x] The most-derived declared base — the rightmost one
   - [ ] The base with the most code

   <details><summary>Answer</summary>

   The rightmost declared base. Declaration runs most base-like to most derived, left to right; linearisation reverses it, so the last declared base sits immediately after the derived contract.

   </details>

2. <!-- q: exact id="190e952c" answer="5" -->
   `Token` linearises with `Context` last among five names, counting `Token` itself. Type the total number of names in the order.

   <details><summary>Answer</summary>

   $5$: `Token`, `Pausable`, `Ownable`, `ERC20`, `Context`. The shared base appears exactly once, at the end.

   </details>

3. <!-- q: gap id="01745441" answers="inlined" -->
   An `internal` library function's body is ___ into every caller at compile time, so there is no call at all.

   <details><summary>Answer</summary>

   Inlined. That is the whole internal-library mechanism: pasted bytecode, no deployment, no delegated call, no gas overhead.

   </details>

4. <!-- q: mcq id="30a00e56" -->
   What storage does an external library function read and write when it runs?
   - [ ] Its own storage, kept inside the library
   - [x] The calling contract's storage, because the call is delegated
   - [ ] No storage anywhere; libraries are pure by definition

   <details><summary>Answer</summary>

   The caller's. Delegated code executes in the caller's context, which is survivable only because a library can hold no state and receive no ETH of its own.

   </details>

5. <!-- q: open id="4b98b5f4" -->
   A teammate writes `override` with no parent list on a function defined by two parents, and the compiler refuses. Is the refusal a bug in the toolchain?

   <details><summary>Answer</summary>

   Model answer: no. The refusal forces the author to name every defining parent, which is a deliberate guard against silently inheriting the wrong implementation. Naming them `override(A, B)` is the fix, and it documents the intended order.

   </details>

6. <!-- q: open id="37bc6db9" -->
   Why is `using X for Y` described as syntax only?

   <details><summary>Answer</summary>

   Model answer: it only attaches library functions to a type so calls read as methods. Dispatch, storage context and cost are decided by the library functions' visibility, not by the attachment.

   </details>

## Check your understanding: worked problems
<!-- bite: 25459e68-3794-4c91-be4c-e716747afbb5 -->

1. <!-- q: exact id="505e1228" answer="4" -->
   Graph: `TillCore` has no parents. `PausableTill` and `OwnableTill` each derive from `TillCore`. `ShopTill is TillCore, PausableTill, OwnableTill` — declared most base-like first, with `TillCore` itself also named. Type the total number of names in `ShopTill`'s linearisation, counting `ShopTill` itself.

   <details><summary>Answer</summary>

   $4$. The order is `ShopTill`, `OwnableTill`, `PausableTill`, `TillCore`: the redundant direct naming of `TillCore` does not duplicate it. Each name appears exactly once.

   </details>

2. <!-- q: exact id="830a2f51" answer="4" -->
   In that same order — `ShopTill`, `OwnableTill`, `PausableTill`, `TillCore` — counting `ShopTill` as position $1$, type the position of `TillCore`.

   <details><summary>Answer</summary>

   $4$. It is the last name: $4$ names in all, shared base exactly once at the end.

   </details>

3. <!-- q: exact id="9f497bcc" answer="4" -->
   Graph: `Base` has no parents; `Left` and `Right` each derive from `Base`; `Both is Left, Right`. Its order is `Both`, `Right`, `Left`, `Base`. Type the position of `Left`, counting `Both` as position $1$.

   <details><summary>Answer</summary>

   $3$. One operation: count along the given order — `Both` $1$, `Right` $2$, `Left` $3$, `Base` $4$.

   </details>

4. <!-- q: open id="6b61ccd1" -->
   `GuardedTill` declares `PausableTill, OwnableTill` and its hook ends with a `super` call. Using the order `MamaTillRoles`, `GuardedTill`, `OwnableTill`, `PausableTill`, `TillCore`, state in two sentences where that call lands and why the declaration line alone misleads.

   <details><summary>Answer</summary>

   Model answer: it lands in `OwnableTill`, the next name after `GuardedTill` in the linearised order. The declaration line lists `PausableTill` first because declarations run most base-like first, which is the reverse of run order — so the first declared parent is the last of the two to run.

   </details>

## Practice — independent task
<!-- bite: 682dca23-a984-4c22-a587-042f49993c98 -->

1. Restructure your MamaTill fragment into the five contracts of Step 1, keeping every declaration in its v4 relative order. Beside each contract, write its linearised position in the full order.
2. Attach a two-function internal library of your own (for example a maximum-of-three helper over `uint256`) with `using for`, and write one line on the mechanism that helper uses and why.

**Done when** the fragment shows all five contracts with positions $1$ to $5$ annotated, no slot numbers changed in your notes, and the library line names its mechanism correctly.

## Your project so far
<!-- bite: f9278a86-cfc9-4f71-a671-a156125f32e2 -->

```text
mama-till/
└── src/MamaTill.sol ← lesson 06: v5 with owner, pause and guard split into TillCore, OwnableTill, PausableTill and GuardedTill bases; written, not run
```

## Tradeoffs, limits and extensions
<!-- bite: bc14bd66-cb4a-44d2-a105-49ebc8500858 -->

**Inheritance in Solidity determines your storage layout, your bytecode size, and how readable your contract is to an auditor — all three of which are security-relevant.** The general advice to favour composition applies here with unusual force, and the strongest form of it is: inherit from the standard audited implementations, compose everything else. Small mixins with one job each keep the reuse and cap the chain an auditor must read; separate contracts behind explicit interfaces remove the shared-storage coupling entirely, at the price of ordinary calls between them. Libraries sit across both shapes: internal ones are free reuse, external ones trade a link step and shared-storage execution for smaller bytecode — a trade that only pays when several contracts share the same large logic.

## Before moving on
<!-- bite: 349deab7-93a1-4dfb-8925-8d1ed624b1c0 -->

MamaTill's roles are now inherited pieces combined in a computed order, its slots unmoved, and the difference between inlined helpers and delegated libraries is named. One question remains hanging over every such assembly: the standard pieces everyone inherits are tokens, and a token is only a claim about signatures until real tokens break them.

**Next:** read [[web3/03-smart-contracts/02-token-standards|Token Standards]] in web3 for the standards themselves, then [[languages/15-solidity/07-token-standards-in-solidity|07 — Token Standards in Solidity]]. The four ways widely used tokens violate their own interface, and the measured-delta habits that survive them.

## Related
<!-- bite: a9e161a6-b04c-4c4f-83de-dfb50fb029ed -->
- [[web3/03-smart-contracts/03-upgradeability-and-proxies|upgradeability and proxies]] — where inheritance and storage collide
- [[web3/02-ethereum-and-the-evm/05-storage-layout-and-the-state-trie|storage layout]]
- [[concepts/02-design-patterns/index|design patterns]] — composition over inheritance, generally
- [[web3/frameworks/solidity/index|the Solidity toolchain]]

## About this lesson
<!-- bite: f3a7361d-7ccd-4ede-b60e-10cfe429fa57 -->

- **Written, not run; orders computed:** no compiler or EVM was available for this batch, so every contract fragment here is written-not-run. The linearisations were computed by a C3 merge implemented in `scripts/diagrams/solidity_course.py` from the graphs stated in the lesson, asserted there, and labelled modelled wherever they appear. The script handles Solidity's most-base-like-first declaration order by reversing the parent list before merging; it does not claim Solidity runs Python's machinery.
- **Level:** Intermediate. C3 linearisation, what a library actually compiles to, and why the standard implementations are the answer to most of this.

*Source: [reference] — OpenZeppelin v5. Aug 2026.*
