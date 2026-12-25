---
id: 9ce18f86-3679-4c3b-b90b-0d5dc4e418e6
---

# Solidity Fundamentals

**Solidity is the programming language smart contracts are written in on Ethereum: statically typed, with storage, money and addresses built into the language itself.**

## Before you start
<!-- bite: 0bb91fa6-1ff7-4f0d-8c7b-80bcf1523167 -->

You should have the MamaTill project from [[languages/15-solidity/01-installing-and-setting-up-foundry|01 — Installing and Setting Up Foundry]], with the sketch from [[web3/03-smart-contracts/01-what-a-smart-contract-is|What a Smart Contract Is]] building and passing its first test, variables and functions from [[programming-fundamentals/05-variables-and-types|variables and types]] in any language you already know, and the machine underneath from [[web3/02-ethereum-and-the-evm/02-the-evm|the EVM]].

After this lesson you will be able to:

1. Read a complete MamaTill contract and name the type and data location of every declaration.
2. Choose between value types, reference types, `bytes32` and `string` for a new field, with a reason.
3. Write `require`, custom `revert` and `assert` in the places each belongs, and say what each costs when it fires.
4. Explain checked arithmetic in Solidity 0.8 and the one deliberate exception, `unchecked`.

## What Solidity fundamentals are
<!-- bite: 2bec726d-1e35-4369-b180-57452b185bd6 -->

The sketch from What a Smart Contract Is was only a shape. But what rules actually govern a real contract file — and which of its surprises are the language, and which are the machine showing through? Solidity is a small, ordinary-looking language pointed at a very unusual computer, and most of what is different about it traces back to that computer: storage that persists at a price, money attached to calls, and code that anyone may call.

If you know any C-family language, most of the syntax is free. This lesson covers the parts that are not, by turning the sketch into a complete first version of MamaTill — written carefully here, and honestly labelled as not compiled or run, for reasons the About section states plainly.

## Think of it like this
<!-- bite: 7ee1b15e-9bc5-4737-b8d5-2e2ff9642f79 -->

Think of the till's ledger book at a market stall. Its permanent pages are the book itself, kept for years and costly to rewrite. On top of the book sit scratch slips for working sums during one customer, and customer forms posted in from outside, which staff can read but never alter.

**Where the analogy stops working.** Paper never refuses to be written on. A Solidity declaration refuses: a reference type with no stated location is an error, a function that tries to write storage while marked `view` is an error, and the compiler — not a clerk's mood — decides. The book also charges for every page touched, which paper never does.

## Where we stopped
<!-- bite: 37ada7ac-dc15-4086-8d24-3ee51ed0e5e7 -->

`mama-till/src/MamaTill.sol` holds the sketch from What a Smart Contract Is, building and tested since [[languages/15-solidity/01-installing-and-setting-up-foundry|lesson 01]]: a `balances` mapping, a running total, and a `collect` function with no precise types, no errors and no way to say who owns the till. Step 1 replaces the sketch with a complete first version. The declaration order chosen there matters — [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] measures exactly what it costs.

## Terms used in this lesson
<!-- bite: 19569f9d-1200-43bc-ab05-fb1ec20a3909 -->

1. **Value type**: A type whose values are copied as a whole, such as `uint256`, `address` and `bool`. Assigning one never shares storage with the source.
2. **Reference type**: A type whose values are reached through a location, such as an array, a `string`, a struct or a mapping. Every reference type must say where it lives.
3. **Mapping**: A key-to-value table stored on chain, written `mapping(address => uint256)`. Every possible key exists with a zero value until written.
4. **Immutable**: A value fixed at deployment and stored in the deployed code itself rather than in a storage slot. An `immutable` variable can be read but never rewritten.
5. **Payable**: Able to receive money with a call. A function without it refuses ether sent alongside the call.
6. **Custom error**: A named failure declared once and raised with `revert`, carrying typed values to the caller. It replaces string messages in modern Solidity.
7. **Checked arithmetic**: Since version 0.8, ordinary addition and subtraction revert when they overflow or underflow. Overflow used to wrap silently.

## Step 1: A whole contract, annotated: the declarations
<!-- bite: 187bfad1-cdad-4f53-81c9-7f1e41c1af05 -->

Replace the sketch with the real declarations. **Written, not run** — this file is presented as a complete written contract, but no compiler was available to check it for this lesson, and nothing below claims a compiled output.

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract MamaTill {
    address public immutable owner;
    bool public paused;
    uint64 public collectionCount;
    uint256 public totalCollected;
    uint256 public totalWithdrawn;
    mapping(address => uint256) public balances;

    event Collected(address indexed customer, uint256 amount);
    event Withdrawn(address indexed customer, uint256 amount);
    error NotOwner(address caller);
    error InsufficientCredit(uint256 requested, uint256 available);
    error TillPaused();
```

**Done when** you can say, for each declaration, whether it is a value type or a reference type, and where an `immutable` value lives.

## Step 1: A whole contract, annotated: the declarations: reading them slowly
<!-- bite: 6a31ce3d-4056-4e02-b87b-eb948e621e45 -->

Read the declarations slowly, because each one is a decision. `owner` is `immutable`: set once in the constructor below, then stored **in the deployed code, not in a storage slot**, so reading it later costs no storage read. `paused` and `collectionCount` sit together before the two big totals, an order [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] will measure. The two events and three errors are declarations only — [[languages/15-solidity/05-events-and-logs|lesson 05]] returns to events, and Step 5 to errors.

**Done when** you can defend the position of every declaration in the list, including why the small fields come before the big totals.

## Step 1: A whole contract, annotated: the functions
<!-- bite: cc198334-2430-4bb9-a8f0-a8b4b9a94aeb -->

The functions, still in the same written-not-run file:

```solidity
    constructor() {
        owner = msg.sender;
    }

    function collect() external payable {
        if (paused) revert TillPaused();
        balances[msg.sender] += msg.value;
        totalCollected += msg.value;
        collectionCount += 1;
        emit Collected(msg.sender, msg.value);
    }
```

`collect` is the sketch's function with precise types, a pause check, a counter and an announcement. The rest of the functions follow.

**Done when** you can trace `collect` and say which lines change storage and which line only announces.

## Step 1: A whole contract, annotated: the functions: withdraw
<!-- bite: 556b8d4e-5e14-4dcf-8f1a-8e10e7dea0eb -->

```solidity
    function withdraw(uint256 amount) external {
        uint256 credit = balances[msg.sender];
        if (amount > credit) revert InsufficientCredit(amount, credit);
        balances[msg.sender] = credit - amount;
        totalWithdrawn += amount;
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "send failed");
    }
```

`withdraw` checks the credit, reduces it, and only then sends — effects before the interaction. The remaining two functions are short.

**Done when** you can trace `withdraw` line by line and say which lines change storage, which line sends money, and why the order is that way.

## Step 1: A whole contract, annotated: the functions: setPaused and receive
<!-- bite: 0125ea92-f689-459c-8063-ffd5618cfc5e -->

```solidity
    function setPaused(bool value) external {
        if (msg.sender != owner) revert NotOwner(msg.sender);
        paused = value;
    }

    receive() external payable {}
}
```

`setPaused` has its owner check written inline for now; [[languages/15-solidity/04-functions-modifiers-visibility|lesson 04]] replaces that pattern with a modifier. `receive` accepts plain transfers and records no credit for them, a deliberate rough edge [[languages/15-solidity/04-functions-modifiers-visibility|lesson 04]] examines. The closing brace ends the one written-not-run contract.

**Done when** you can trace `setPaused` for a stranger and for the owner, and say what `receive` does with plain money.

## Step 2: Types — what's different
<!-- bite: 3ea58f6b-5efa-4737-98d2-7b9f863860cb -->

- **No floats.** `uint256` is the workhorse; fixed-point is done by hand → [[web3/04-smart-contract-security/04-arithmetic-and-rounding|arithmetic]]
- **`uint256` is the *cheapest* integer** despite being the largest, because the EVM word is 256 bits. Smaller types cost extra work to mask — **except** when several pack into one storage slot, where they save far more → [[web3/02-ethereum-and-the-evm/05-storage-layout-and-the-state-trie|packing]]
- **`address`** (20 bytes) and **`address payable`** — the latter is the type allowed to receive ether through a low-level call. Cast with `payable(addr)`. [[languages/15-solidity/04-functions-modifiers-visibility|Lesson 04]] covers sending.
- **`bytes32`** is a fixed value type and cheap; **`bytes`/`string`** are dynamic arrays and expensive. Prefer `bytes32` for short fixed labels.
- **`mapping`** is not iterable, has no length, and every key exists with a zero value by default. **There is no "key not found"** — you cannot distinguish "never set" from "set to zero" without a separate flag.
- **Structs and enums** work as expected; enums are `uint8` underneath.

**Done when** you can choose between `bytes32` and `string` for a new label field, and say why a mapping alone cannot list MamaTill's customers.

## Step 3: The three data locations, in the language
<!-- bite: a1225834-057f-423f-a06f-590319732b48 -->

Every reference type must declare where it lives, and getting this wrong is a real bug class. This is a labelled **fragment**, with a placeholder array added only so the lines have something to point at:

```solidity
uint256[] public myArray;   // fragment scaffolding, not part of MamaTill yet

function f(uint256[] calldata input) external {
    uint256[] memory copy = input;
    uint256[] storage saved = myArray;
    saved[0] = 1;    // writes to the chain
    copy[0] = 1;     // writes to nothing that survives
}
```

**`storage` variables are references, `memory` variables are copies** — when the source is storage. Assigning a storage struct to a `memory` local and mutating it changes nothing on-chain, a bug that passes review because it looks correct. [[languages/15-solidity/03-storage-memory-calldata|Lesson 03]] gives that rule a full treatment with MamaTill's own records.

**Done when** you can mark each line of the fragment as *points at persistent state* or *works on a copy that dies with the call*.

## Step 3: The three data locations, in the language: calldata for parameters
<!-- bite: ede26c91-eada-4e8e-baee-895c49f32258 -->

**Use `calldata` for external function array/string parameters.** It reads straight from the call input, skipping a copy, and mutating it needs a memory copy first. That is the easiest saving in the language, and Step 4's globals show where the input arrives from.

**Done when** you can choose `calldata` over `memory` for a read-only external list and say what changes if the function must write into it.

## Step 4: The globals
<!-- bite: c0c80065-4d9f-410c-96b2-5acaa2e5d978 -->

```solidity
msg.sender     // the IMMEDIATE caller — a contract if called by a contract
msg.value      // wei sent with this call
msg.data       // raw calldata
tx.origin      // the EOA that started the chain of calls — NEVER use for auth
block.timestamp, block.number, block.chainid
address(this).balance
gasleft()
```

**`tx.origin` for authorisation is a classic exploitable bug.** If your contract checks `tx.origin == owner`, then any contract the owner is tricked into calling can call yours and pass the check. **Use `msg.sender`, always** → [[web3/04-smart-contract-security/03-access-control-and-key-management|access control]].

Two honesty notes. `msg.sender` is whoever called *this* contract directly — often another contract, not a person. And block values are public and influenceable: `block.timestamp` is proposer-set, tolerable drift around twelve seconds, fine for coarse deadlines and useless as a secret or a fair coin.

**Done when** you can explain, for a call that hops through a middle contract, why `msg.sender` and the starting account differ, and which one your checks should trust.

## Step 5: Errors: `require`, `revert`, `assert`
<!-- bite: 7eadfc5e-7983-482c-a7d2-d5ced6b08650 -->

```solidity
require(cond, "message");             // input validation — refunds remaining gas
revert MyError(a, b);                 // custom error — MUCH cheaper, and typed
assert(invariant);                    // "this must never happen" — Panic, costs all gas
```

**Custom errors (0.8.4+) are strictly better than string messages** — a four-byte selector plus encoded arguments instead of a stored string, and you get structured data at the call site. There is no reason to use string reverts in new code, however handy `require(ok, "send failed")` still reads in Step 1.

**Every revert rolls back all state changes in the entire transaction**, including those made by callers. Reverting is the safe default, and "fail loudly" is the correct instinct here in a way it isn't in a web service. `assert` is reserved for invariants that mean the program itself is broken, because its failure burns the gas and reports a generic panic rather than your data.

**Done when** you can pick the right tool for three jobs: rejecting a bad amount, failing a send, and catching a broken internal invariant.

## Step 6: Visibility, and the two that matter most
<!-- bite: 7c64b625-ff9c-4c74-821e-d48da25cc280 -->

```text
external  // callable from outside only — cheapest for large params
public    // callable from anywhere
internal  // this contract and children
private   // this contract only — STILL PUBLICLY READABLE ON-CHAIN
```

Visibility decides who may reach a function or variable. `public` on a state variable also generates a getter function of the same name, which is why the declarations in Step 1 need no hand-written readers. [[languages/15-solidity/04-functions-modifiers-visibility|Lesson 04]] gives the full matrix, including the history of forgetting the specifier entirely. State the specifier every time.

**Done when** you can say who can call `collect`, who can read `balances` entries, and what `private` would and would not change.

## Step 6: Visibility, and the two that matter most: view, pure, payable
<!-- bite: d3b28749-dcb2-47ec-ad4a-aaa27d88c935 -->

```text
view      // reads state, doesn't write — free when called off-chain
pure      // touches no state at all
payable   // may receive ETH. Without it, sending ETH reverts
```

```solidity
function creditOf(address customer) external view returns (uint256) {
    return balances[customer];
}
```

`creditOf` is `view`: it reads storage and promises not to write it. That promise is enforced by the compiler for calls inside Solidity, and an external call to a `view` or `pure` function is made with `STATICCALL`, which the machine itself refuses to let write state. So `view` is a real guarantee, not documentation — and `pure` over `creditOf`'s body would be a compile-time lie, because it reads `balances`.

**`private` is not a security boundary** and never was. `payable`, finally, is the difference between `collect` accepting money and rejecting it.

**Done when** you can mark `creditOf` correctly and say why `pure` would be wrong for it.

## Step 7: The `0.8` arithmetic change
<!-- bite: 8681e483-eac6-4069-8791-85218f9be109 -->

Before Solidity 0.8, integer overflow wrapped silently, and SafeMath was mandatory boilerplate. **Since 0.8, all arithmetic is checked and reverts on overflow.** Two things follow:

- **You no longer need SafeMath.** Tutorials telling you to import it are pre-2021.
- **`unchecked { }` opts out** for a small saving, and is legitimate where overflow is provably impossible — canonically a `for` loop counter. Use it deliberately and rarely.

MamaTill's `withdraw` leans on both halves: `credit - amount` is checked, so an amount larger than the credit fails even before the explicit comparison — the comparison exists to report a typed, useful error instead of a generic arithmetic panic.

**Done when** you can say what `totalWithdrawn += amount` does at the largest possible value, and when an `unchecked` counter is safe.

## Step 8: Interfaces and calling other contracts
<!-- bite: a74a3faa-a0d9-4dcc-926b-129b5a4f8357 -->

```solidity
interface IERC20 {
    function transfer(address to, uint256 amount) external returns (bool);
}

IERC20(tokenAddress).transfer(recipient, amount);
```

This compiles to an ABI-encoded call. **Nothing verifies that the address actually holds a contract with that function.** A call to an address with no code succeeds at the machine level with empty return data — which is why `SafeERC20` exists, and why "the call didn't revert" is not the same as "it worked": a caller expecting a returned value must still decode what came back → [[web3/03-smart-contracts/02-token-standards|token standards]].

MamaTill calls no other contract yet. The interface pattern is how its future versions will, and the warning travels with it: an interface is a claim about an address, not a check on it.

**Done when** you can explain what an interface guarantees (a calling convention) and what it does not (that the code is there).

## Step 9: What Solidity doesn't have
<!-- bite: bbb13e4f-8df1-4496-ad7b-c0ef79524620 -->

No garbage collection (nothing is freed), no threads, no exceptions to catch — `try/catch` exists but only around *external calls* — no `null` (uninitialised is zero), no generics, no floats, and no standard library worth the name. **OpenZeppelin is the de facto stdlib**, and using it rather than reimplementing is the correct default where a library is needed.

MamaTill needs none of it yet: the file in Step 1 imports nothing, and stays that way through [[languages/15-solidity/05-events-and-logs|lesson 05]]. Knowing what the language refuses to give you is part of knowing where your code must supply the discipline itself.

**Done when** you can name three things a C-family programmer would reach for by habit that Solidity does not have.

## Worked example 1: the copy that writes nowhere
<!-- bite: d3a1fb8f-426a-4a6a-8e0d-1b62d8fc382b -->

Modelled with plain records standing in for the fragment in Step 3. Start: `myArray` holds $[7, 8, 9]$, and the caller passes `input` holding $[5, 2, 3]$.

1. `copy = input`: a memory copy is made, holding $[5, 2, 3]$.
2. `copy[0] = 1`: the copy becomes $[1, 2, 3]$, and `myArray` is still $[7, 8, 9]$ — the write landed on a copy that dies with the call.
3. `saved = myArray`, then `saved[0] = 1`: `saved` points at storage, so `myArray` becomes $[1, 8, 9]$.

Same-looking assignment, opposite outcomes — decided entirely by the location word on the left.

## Worked example 2: withdrawing more than the credit
<!-- bite: 78f85720-b22d-41b1-b346-b4543d8867c0 -->

Modelled trace of Step 1's `withdraw`: Ada's credit is $250$ and she asks for $300$.

1. Read the credit: $250$.
2. Compare: $300 > 250$ is true, so the call reverts with `InsufficientCredit(300, 250)`.
3. Rollback: no line after the check ran, and nothing before it changed storage. Ada's credit is still $250$, and no money moved.

The typed error carries both numbers to the caller, which a plain string — "insufficient" — could not. That is the practical difference custom errors buy.

## Worked example 3: checked and unchecked at the edge
<!-- bite: 8db3fd9f-25b5-465a-94b2-7a5e7525e53e -->

Modelled arithmetic on a small type, to see the two modes. Start with $x = 255$ as a `uint8`, whose largest value is $255$.

- Checked: $x + 1$ computes $256$, which the type cannot hold, so the operation reverts. Nothing wraps.
- Unchecked: the same sum wraps to $256 - 256 = 0$.

That is why `unchecked` belongs around a loop counter with a proven bound — its overflow is impossible, not merely unlikely — and never around money, where overflow is the bug SafeMath existed to prevent.

## Worked example 4: calling an address with nothing behind it
<!-- bite: dc8f406a-5df0-4845-bcc5-6efaa0797a4c -->

Modelled outcome, traced as machine behaviour rather than run: code casts some address holding no contract through the `IERC20` interface and calls `transfer`.

1. The call is encoded and sent to the address.
2. With no code there, the machine-level call succeeds and returns empty data.
3. The caller expected a boolean back. Decoding empty data as a boolean cannot succeed, so a careful caller treats this as a failure — the lesson SafeERC20 encodes.

"Did not revert" and "worked" part company exactly here.

## Seeing value types and reference types
<!-- bite: b270f6c0-6cc5-47de-bea6-5bea3bd6804c -->

The split that Step 2 and Step 3 keep circling: value types copy wherever they go, while a reference type's behaviour is decided by the location named on it.

![Value types such as uint256 address bool and bytes32 copy on assignment, while reference types such as arrays strings structs and mappings must name a location, with storage pointing at persistent state, memory holding a call scoped copy, and calldata read only transaction input](images/sol-value-and-reference.svg)

## The Solidity in this lesson
<!-- bite: ddb93a8f-78b4-4998-8173-c6cdb9eaa3ee -->

1. **`pragma solidity ^0.8.24;`**: Pins the compiler range. The caret allows compatible 0.8 releases, and 0.8 is what makes arithmetic checked by default.
2. **`immutable`**: A value baked into deployed code at construction. `owner` is set once from `msg.sender` and never occupies a storage slot.
3. **`mapping(address => uint256)`**: Per-customer storage. Unseen addresses read as $0$, mappings cannot be iterated or measured, and a separate flag is the only way to tell "never set" from "set to zero".
4. **`calldata` / `memory` / `storage`**: The location every reference type declares. External parameters belong in `calldata`; a `storage` local points, a `memory` local copies from storage.
5. **`revert` with a custom error**: Typed failure carrying values, cheaper than a string. `require` suits input checks and send results; `assert` is for broken invariants only.
6. **`unchecked { }`**: Opts out of checked arithmetic where overflow is provably impossible, canonically a bounded loop counter.

## Common pitfalls and traps
<!-- bite: 98ee7e57-f106-4043-8ec5-75a3c691c95e -->

1. **Treating `private` as secrecy.** It restricts other Solidity code. The stored value remains publicly readable.
2. **Authorising with `tx.origin`.** Any contract the owner is tricked into calling inherits the check. Always `msg.sender`.
3. **Importing SafeMath from an old tutorial.** Checked arithmetic has made it obsolete since 0.8.
4. **Writing `uint` where a signature matters.** The alias means `uint256`, and canonical spellings decide selectors in [[languages/15-solidity/04-functions-modifiers-visibility|lesson 04]].
5. **Expecting to iterate or count a mapping.** There is no enumeration and no length. Keep a separate list or counter if you need one.
6. **Reading "the call did not revert" as success.** Empty return data from an address with no code still needs decoding — and can fail it.

## Check your understanding
<!-- bite: 37d603eb-459f-4daf-88e8-01fc2b55a2f2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4b3e982d" -->
   In MamaTill, `owner` is declared `immutable`. Where does its value live after deployment?
   - [ ] In storage slot 0, readable like other state variables
   - [x] In the deployed code itself, with no storage slot
   - [ ] In memory, wiped when the constructor ends

   <details><summary>Answer</summary>

   In the code. An `immutable` is set once during construction and embedded in the deployed bytecode, so later reads need no storage access.

   </details>

2. <!-- q: exact id="1e28f172" answer="zero" accept="0" -->
   A mapping is asked about an address that was never written. What value does it return?

   <details><summary>Answer</summary>

   Zero. Every key exists by default with its zero value, which is why "never set" and "set to zero" cannot be told apart from a mapping alone.

   </details>

3. <!-- q: mcq id="baa5d2a5" -->
   Which failure belongs in `assert` rather than `require` or a custom revert?
   - [ ] A caller withdrawing more than their credit
   - [ ] A money send whose low-level call returned false
   - [x] An internal invariant broken, meaning the program itself is wrong

   <details><summary>Answer</summary>

   The invariant. Caller mistakes and failed sends are normal input failures and deserve typed errors; `assert` reports a generic panic, burns the gas, and means the code itself broke its own promise.

   </details>

4. <!-- q: open id="d8ba067e" -->
   Why is `tx.origin` unsafe for an owner check even though it usually equals the owner?

   <details><summary>Answer</summary>

   Model answer: `tx.origin` is the account that started the whole call chain. If the owner is tricked into calling any contract, that contract can call yours and still present the owner as origin. `msg.sender` names the immediate caller, so only the owner calling directly passes.

   </details>

5. <!-- q: gap id="c7eddfb4" answers="calldata" -->
   For a large external array parameter you rarely mutate, the cheapest location to declare is ___.

   <details><summary>Answer</summary>

   Calldata. It reads directly from the call input with no copy; copy it to memory only if the function must write into it.

   </details>

6. <!-- q: exact id="7334e7bb" answer="reverts" accept="revert" -->
   Since Solidity 0.8, ordinary addition that overflows a `uint256` ___ rather than wrapping silently.

   <details><summary>Answer</summary>

   It reverts. Checked arithmetic replaced both silent wrapping and the old SafeMath boilerplate; `unchecked` is the deliberate opt-out.

   </details>

## Check your understanding: worked problems
<!-- bite: ad1f2c13-e769-41b8-b66c-52c2ac174837 -->

1. <!-- q: exact id="346bfa0d" answer="75" -->
   On an empty modelled till, a caller collects $120$, collects $75$ more, then withdraws $120$. Type the caller's remaining credit.

   <details><summary>Answer</summary>

   $75$. One change at a time: $0 + 120 = 120$; $120 + 75 = 195$; $195 - 120 = 75$.

   </details>

2. <!-- q: exact id="1e7f9a2e" answer="2e1a7d4d" accept="0x2e1a7d4d" -->
   The canonical signature is `withdraw(uint256)`. Its selector is the first four bytes of its Keccak-256 hash, computed in Python for this course and not executed on a chain. Type the selector as eight hex digits, with or without `0x`.

   <details><summary>Answer</summary>

   `2e1a7d4d`. The hash computed for this lesson begins `2e1a7d4d…`; the selector is its first four bytes. [[languages/15-solidity/04-functions-modifiers-visibility|Lesson 04]] builds the whole dispatch story on this number.

   </details>

3. <!-- q: open id="255eec92" -->
   A function takes a long list of amounts from outside, only reads it, and a second function stores amounts into a persistent list. Say which location each parameter or local should use, and why, in one sentence each.

   <details><summary>Answer</summary>

   Model answer: the read-only external parameter is `calldata`, because it needs no copy. The persistent list is reached through a `storage` local, because only a storage reference writes through to chain state; a `memory` copy would be discarded.

   </details>

4. <!-- q: exact id="62abb3b3" answer="0" -->
   A `uint8` holding $255$ is incremented inside an `unchecked` block. Type the resulting value.

   <details><summary>Answer</summary>

   $0$. Unchecked arithmetic wraps: $255 + 1 = 256$, and $256 - 256 = 0$ in a `uint8`. Checked code would have reverted instead.

   </details>

## Practice — independent task
<!-- bite: af3e3bc1-a978-4c16-a196-ae4fd6ab5d30 -->

1. Type MamaTill v1 from Step 1 into `mama-till/src/MamaTill.sol`, replacing the sketch in your own editor. Beside every declaration write a comment naming its type kind (value or reference) and, for reference types, its location rule.
2. Add the `creditOf` view function from Step 6. Then, in a separate comment, write what `collect` would break if `paused` were declared `uint256` instead of `bool` — answer in terms of meaning first, storage second. [[languages/15-solidity/03-storage-memory-calldata|Lesson 03]] settles the storage half with numbers.

**Done when** the file holds the full v1 contract with your annotations, `creditOf` is present and marked `view`, and your comment explains the `paused` type choice without claiming the file was compiled here.

## Your project so far
<!-- bite: c5807189-efb7-4713-8e31-e610a6eccc73 -->

```text
mama-till/
└── src/MamaTill.sol ← lesson 02: MamaTill v1 with owner, paused, counters, balances, collect, withdraw, setPaused and receive; written, not run
```

## Tradeoffs, limits and extensions
<!-- bite: f294eb89-add1-4ef9-9330-1781c06feb91 -->

**Solidity is a small, ordinary language pointed at an extremely unusual machine.** Almost every surprising rule — storage versus memory semantics, why `uint256` is cheapest in isolation, why `private` isn't private, why mappings can't be iterated — is the EVM showing through, and learned as machine facts they stop being arbitrary. The tradeoffs worth carrying: custom errors spend a declaration to buy typed, cheap failures; small integer types spend masking work to buy packed slots; and `unchecked` spends the safety net exactly where a proof makes it unneeded. No external library is used yet — when one is, it is a labelled choice, not a habit.

## Before moving on
<!-- bite: 596cdeb5-2f9c-461b-9cf6-5b5664b65123 -->

Types, locations, globals, errors and checked arithmetic now describe every line of MamaTill v1. One question those declarations have quietly already answered is *where every value physically lives* — and the copy-versus-pointer behaviour that follows. That measurement is next, and it is computed, not guessed.

**Next:** [[languages/15-solidity/03-storage-memory-calldata|03 — Storage, Memory and Calldata]]. MamaTill's declarations get slot numbers and offsets, and the silent no-op bug gets its own worked example.

## Related
<!-- bite: fc98ebb2-1e0d-49a7-b0be-8c7a29236885 -->
- [[languages/15-solidity/03-storage-memory-calldata|storage, memory, calldata]] — this, in depth
- [[web3/04-smart-contract-security/index|smart contract security]] — read alongside, not after
- [[web3/frameworks/solidity/index|the Solidity toolchain]] — Foundry, Hardhat
- [[web3/02-ethereum-and-the-evm/02-the-evm|the EVM]]

## About this lesson
<!-- bite: 1cb123c8-a7f6-4a0d-bd35-15029e83fa65 -->

- **Written, not run:** `solc` and `forge` are not installed on the authoring machine and no offline solc-js copy was found in neighbouring projects, so MamaTill v1 is a complete written contract presented without compilation. Traces are modelled records; the one hash quoted was computed with a pure-Python Keccak-256 in `scripts/diagrams/solidity_course.py`, cross-checked against Node's built-in keccak-256, and is labelled computed-not-executed wherever it appears.
- **Level:** Intermediate. The language, assuming you can already program; focused on what is different, not syntax you can guess.

*Source: [reference] — Solidity 0.8.24+. Aug 2026.*
