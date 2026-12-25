---
id: b8242d1d-e84d-4907-8cce-99eebf0bc024
---

# Functions, Modifiers and Visibility

**A contract call is four selector bytes a dispatcher matches, visibility decides who may reach each function, and modifiers wrap its body.**

## Before you start
<!-- bite: bc98f7e0-0651-4c98-989e-619f44070deb -->

You should have MamaTill v2 from [[languages/15-solidity/03-storage-memory-calldata|03 — Storage, Memory and Calldata]] — records, history array, packed slots and a cached loop — and the language rules from [[languages/15-solidity/02-solidity-fundamentals|02 — Solidity Fundamentals]] behind it.

After this lesson you will be able to:

1. Compute a function's selector from its canonical signature and lay out the calldata for a call.
2. Place every MamaTill function and variable on the visibility matrix, and say what `private` does not protect.
3. Write a modifier that checks before the body and cleans up after it, in the right order.
4. Decide what `receive` and `fallback` should do in MamaTill, and send money with `.call` guarded and effects first.

## What functions, modifiers and visibility are
<!-- bite: b3441285-4959-431f-8b95-f7300e4c2c87 -->

MamaTill's functions exist, its slots are measured, and its loops are cached. But what happens mechanically when a call arrives — how does the contract find the right function, who exactly is allowed through each door, and what runs before a function's first line? Functions are the actions a contract offers; visibility is the list of who may reach each action; modifiers are checks and bookkeeping wrapped around an action's body. A banking app works the same way: some buttons are open to everyone, and the ones that move your money only work for the account owner, after the app has checked you are who you claim.

This lesson answers all three questions on MamaTill: dispatch by selector, visibility for every declaration, modifiers replacing the inline owner check, and a deliberate decision about plain transfers.

## Think of it like this
<!-- bite: 478f3c38-9eb3-4b5e-85c2-2e7a0a214159 -->

Think of the till's buttons. The collect button anyone may press, the pause button has the owner's keyhole on it, and the credit window is glass: you can read the number from outside even though you cannot press through it. Taped over each button is a checklist — *check the key, then press, then lock up again* — and the checklist is followed every single press.

**Where the analogy stops working.** Buttons cannot be pressed in a sneaky order by a machine behind the till. Contract functions can: any address, including another contract, may call any reachable function at any moment, mid-execution included. And the glass on the private window is only a convention for other Solidity code — the number behind it can be read directly by anyone who asks the chain.

## Where we stopped
<!-- bite: b27403c0-bd2a-48b3-b650-2575cb957b93 -->

`mama-till/src/MamaTill.sol` holds v2 from [[languages/15-solidity/03-storage-memory-calldata|lesson 03]]. `setPaused` still carries its owner check written inline, `withdraw` sends money with no reentrancy guard beyond doing effects first, and plain transfers land in an empty `receive` that records nothing. Calls arrive by selector whether you have thought about selectors or not — Step 1 makes that explicit.

## Terms used in this lesson
<!-- bite: cee5d944-630a-4633-9cf7-f3206929ca09 -->

1. **Selector**: The first four bytes of the Keccak-256 hash of a function's canonical signature. It is how a call names its function on the wire.
2. **Canonical signature**: The signature with fully spelled types and no names or spaces, such as `withdraw(uint256)`. One spelling, one selector — aliases give a different function.
3. **Dispatcher**: The generated code at a contract's entry that compares an incoming selector against each function's and jumps to the match. There is no method table behind it.
4. **Visibility**: Who may reach a function or variable: `external`, `public`, `internal` or `private`. It is enforced by the compiler for Solidity callers, not by secrecy.
5. **Modifier**: A named wrapper whose body is inlined around a function's body at the underscore placeholder. Code before it runs first; code after it runs on the way out.
6. **Fallback and receive**: The two entry points for calls no function matches. `receive` takes plain money transfers; `fallback` takes everything else unmatched.

## Step 1: Dispatch: the function selector
<!-- bite: de9d050f-e6ad-4761-b557-adf09d4a8d76 -->

There is no method table. A call is **four bytes plus arguments**. For the best-known function in the ecosystem:

```text
selector = first 4 bytes of keccak256("transfer(address,uint256)")
         = 0xa9059cbb

calldata = 0xa9059cbb
           000...0071C7656EC7ab88b098defB751B7401B5f6d8976F   ← address, padded to 32 bytes
           000...00000000000000000000000000000000000000000064 ← uint256 100
```

The compiler generates a dispatcher: compare the first four bytes against each function's selector, jump to the match, else fall through to the fallback. Worked example 1 computes MamaTill's own `withdraw` selector and calldata the same way. The hash values in this lesson were **computed with a pure-Python Keccak-256** and asserted in the diagram script — computed, not executed on any chain.

**Done when** you can lay out the bytes of a `transfer` call from its signature alone, and say where the arguments begin.

## Step 1: Dispatch: the function selector: canonical signatures
<!-- bite: 7c736033-6048-4701-9db2-8fc0bcb25bb3 -->

Three things follow from the selector being just four matched bytes:

- **The signature string is canonical.** `uint` must be written `uint256`, no spaces, no parameter names. Get it wrong and you compute a selector for a function that doesn't exist.
- **Four bytes is small enough to collide.** Different functions *can* share a selector; the compiler rejects it within one contract, but **a proxy and its implementation can collide across the boundary** — which is what the [[web3/03-smart-contracts/03-upgradeability-and-proxies|transparent proxy]] pattern exists to handle.
- **Argument types are not verified at runtime.** The machine decodes bytes according to what the signature *claims*. Mismatched encoding means silently wrong values, not an error.

Treat the ABI as a wire protocol you are implementing, not a language feature you are using. The next step decides who gets past that dispatcher at all.

**Done when** you can write the canonical signature for a function taking an address and an amount, and say why `uint` would break it.

## Step 2: Visibility, precisely
<!-- bite: 8a751df1-344c-4c28-8c8e-2100110096eb -->

| | Callable by | Notes |
|---|---|---|
| `external` | Outside only | Args can be `calldata` → **cheapest for large parameters** |
| `public` | Anywhere | Generates a getter for state variables |
| `internal` | This contract + inheritors | The default for state variables |
| `private` | This contract only | **Not inherited, and NOT confidential** |

**`private` means "not visible to other Solidity code."** The value is in a storage slot that anyone reads with `eth_getStorageAt`, and the bytecode is public. There is no privacy modifier, because there is no privacy → [[web3/03-smart-contracts/01-what-a-smart-contract-is|what a smart contract is]].

**Forgetting a visibility specifier used to default to `public`** — that is exactly how the first Parity multisig lost ~$31M in July 2017, via an unprotected initialiser. Solidity 0.5 made the specifier mandatory, which is a good example of a language change driven by a nine-figure loss. MamaTill declares every specifier explicitly, and so should you.

**Done when** you can place each MamaTill declaration on this table and justify `external` for its two entry functions.

## Step 3: Modifiers are textual inlining
<!-- bite: 4da54b00-155c-4d74-9deb-922169b4173e -->

```solidity
modifier onlyOwner() {
    if (msg.sender != owner) revert NotOwner(msg.sender);
    _;                              // ← the function body goes HERE
}
```

The compiler substitutes the body at `_`. Two consequences people miss, and the second bite below covers them: code after `_;` runs after the function, and the modifier's code is duplicated into every function that uses it.

For MamaTill, `setPaused` becomes one line of intent — `function setPaused(bool value) external onlyOwner` — instead of a hand-copied check in every owner-only function forever.

**Done when** you can expand `onlyOwner` around a one-line body by hand and show exactly where the body lands.

## Step 3: Modifiers are textual inlining: after the underscore, and the size bill
<!-- bite: ce10c204-bcaf-4118-b369-d916c0fae381 -->

**Code after `_;` runs after the function**, which is how the reentrancy guard works:

```solidity
modifier nonReentrant() {
    require(!_entered, "reentrant call");
    _entered = true;
    _;
    _entered = false;          // runs on the way out
}
```

**Modifiers duplicate their code into every function that uses them**, growing bytecode. On a contract near the 24KB deployment limit (EIP-170), converting modifiers to internal function calls is a standard size fix — `_checkOwner()` instead of inlining the check five times.

**Modifier order is execution order**, left to right. `function f() external onlyOwner nonReentrant whenNotPaused` runs the ownership check first. Where one modifier's precondition depends on another's effect, the order is load-bearing.

**Done when** you can trace a guarded call from the first modifier line to the line after `_`, in order.

## Step 3: Modifiers are textual inlining: MamaTill guarded
<!-- bite: bd8b4185-d841-41e9-8a0b-01fe359b9e50 -->

Apply both modifiers as a labelled fragment folded into v2 — written, not run. The guard flag is a new state variable, **appended** after the slot-5 reservation from [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] so no earlier slot moves:

```solidity
bool private _entered;    // appended: slot 6, offset 0

function setPaused(bool value) external onlyOwner {
    paused = value;
}

// in withdraw's signature only:
function withdraw(uint256 amount) external nonReentrant { /* body unchanged */ }
```

**Done when** your file shows both modifiers in use, `_entered` appended in the layout notes at slot 6, and `withdraw`'s body untouched.

## Step 3: Modifiers are textual inlining: MamaTill guarded: why a readable lock is fine
<!-- bite: f82a889f-7884-4b06-bef7-aaaffcaa5ce1 -->

`_entered` is `private`: other Solidity code cannot reach it, and — Step 2's lesson — anyone can still read slot 6's value off the chain. That is fine here: the flag is a lock, not a secret. [[languages/15-solidity/03-storage-memory-calldata|Lesson 03]]'s transient storage would make the same guard cheaper where the toolchain supports it; the storage version is kept because its behaviour needs no opcode beyond the ones already in play.

**Done when** you can say why a publicly readable lock still locks, while a publicly readable secret would not stay secret.

## Step 4: `receive` and `fallback`
<!-- bite: 30009421-b806-4365-a8cd-e1218ee02b87 -->

```solidity
receive() external payable { }             // plain ETH transfer, empty calldata
fallback() external payable { }            // unmatched selector, or ETH with no receive
```

Dispatch in words, because the outcomes are what MamaTill must decide:

1. Calldata empty: run `receive` if it exists, else `fallback` if payable, else revert.
2. Calldata present: a matching selector runs that function.
3. No match: run `fallback` if it exists, else revert.

**A contract with neither cannot receive plain ether** — `send`/`transfer`/`call` with value will revert. That's usually what you want; accidental ether acceptance is a real source of stuck funds.

**Done when** you can route the three dispatch outcomes without looking at the list.

## Step 4: `receive` and `fallback`: MamaTill's decision
<!-- bite: 3e27ce9e-a809-4bd1-a4af-e8dea9cd4e45 -->

MamaTill keeps its empty `receive` for now — plain transfers accepted, nothing recorded, a known rough edge — but gains a fallback that fails loudly instead of silently swallowing unknown calls:

```solidity
error UnknownSelector(bytes4 selector);

fallback() external payable {
    revert UnknownSelector(msg.sig);
}
```

**`fallback` is how proxies work.** Every unmatched call falls through and gets delegated to the implementation. That is the entire mechanism, and also why an empty fallback in a non-proxy contract is a decision to accept *anything anyone sends*, forever.

**Done when** you can explain why MamaTill's fallback reverts while a proxy's delegates — same entry point, opposite intentions.

## Step 4: `receive` and `fallback`: ether that arrives uninvited
<!-- bite: 05dd4776-22d1-4049-a75e-c875589eb102 -->

**But ether can still arrive uninvited**, via `SELFDESTRUCT` (in the same transaction as creation, post-EIP-6780) or by being the recipient of block rewards. So **`address(this).balance` can increase without any of your code running** — which is why invariants of the form `require(address(this).balance == expectedTotal)` are breakable, and have been broken deliberately to grief contracts.

**Done when** you can route four arrivals — plain transfer, known selector, unknown selector, money with data — to the entry point each one reaches in MamaTill, and name the fifth arrival that runs no code at all.

## Step 5: Sending ETH — the current correct answer
<!-- bite: 999989a6-c408-4c7a-b559-772ef00ca733 -->

```solidity
(bool ok, ) = recipient.call{value: amount}("");
require(ok, "send failed");
```

**Not `.transfer()` and not `.send()`.** Both forward a fixed 2300-gas stipend, which was intended as reentrancy protection and instead became a compatibility bug: smart-contract wallets and multisigs commonly need more than 2300 gas in their `receive`, so `.transfer()` reverts on them. Worse, gas costs are repriced in most network upgrades, so any hardcoded stipend has a shelf life.

**Use `.call` with a [[web3/04-smart-contract-security/02-reentrancy|reentrancy guard]] and Checks-Effects-Interactions**, which is the protection that actually works. Any tutorial still recommending `.transfer()` predates 2019. MamaTill's `withdraw` already does effects first; Step 3 added the guard.

**Done when** you can say why the 2300 stipend fails on a smart-contract wallet, and name the two protections that replace it.

## Step 6: Function types and callbacks
<!-- bite: a7ba82ee-6a4a-48b0-956d-3e2d4f109117 -->

Solidity has function pointers (`function(uint) external returns (bool)`), rarely used directly. What you meet in practice is the **callback interface** pattern — `onERC721Received`, flash-loan callbacks, Uniswap V3's `uniswapV3SwapCallback`.

**Every callback is an entry point into your contract from a third party, mid-execution.** They must be access-controlled like any other public function — "only the pool may call this" — and forgetting that is a recurring exploit in flash-loan integrations. Visibility and modifiers from Steps 2 and 3 are exactly the tools for that job, which is why callbacks belong in this lesson and not as an afterthought.

**Done when** you can state the access rule for a callback you have never seen, from first principles.

## Worked example 1: withdraw's selector and calldata, byte by byte
<!-- bite: 29ddb8bb-a9f1-407b-8808-53c62f02b88f -->

**What we know.** The function is `withdraw(uint256 amount)`, and the call sends $100$. **What we want:** the selector, and the total calldata length.

1. Canonical signature: `withdraw(uint256)` — the parameter name `amount` is dropped, and `uint256` is already fully spelled. One operation: remove the name.
2. Hash it: Keccak-256 of that string, **computed in Python for this lesson** and asserted in the diagram script, begins `2e1a7d4d…`. First four bytes: `2e1a7d4d`.
3. Encode the argument: $100$ as one 32-byte word ends in byte `0x64`, since $100$ in hex is $64$.
4. Assemble: $4$ selector bytes $+ 32$ argument bytes $= 36$ bytes of calldata.

Prose form of the same computation, for anyone checking by hand: $\text{selector} = \text{first 4 bytes of } \operatorname{keccak256}(\text{"withdraw(uint256)"}) = \texttt{2e1a7d4d}$.

## Seeing dispatch by selector
<!-- bite: 096de38f-498f-4cac-9aa7-51b3d5b94613 -->

The dispatcher's decision, with MamaTill's computed selector on the matching branch. Empty data and unmatched selectors are different roads to different entry points.

![Contract dispatch: an incoming call compares its first four bytes against each function selector, runs the match behind its modifiers, sends empty data to receive when present, and sends an unmatched call to fallback when present or reverts, with withdraw uint256 showing selector 2e1a7d4d computed in Python](images/sol-dispatch.svg)

## Worked example 2: who may call what, traced
<!-- bite: 1413029e-e35c-4c25-a0fb-bea77ac5a3a1 -->

Modelled outcomes for four attempts against MamaTill v3, using the visibility matrix from Step 2:

| Attempt | Entry reached | Outcome |
|---|---|---|
| Stranger calls `collect` with $10$ | `collect`, `external` | Runs; stranger's credit becomes $10$ |
| Stranger calls `setPaused` | `setPaused`, `external onlyOwner` | Reverts `NotOwner`; `paused` unchanged |
| A child contract calls an `internal` helper | The helper, `internal` | Runs; inheritance is exactly who `internal` admits |
| Anyone reads `_entered` off chain | No function; slot 6 directly | Value visible; `private` never hides it |

Every row is the matrix applied, not a guess: reachability first, then the modifiers on the reached function, then the body.

## Worked example 3: modifier order, traced
<!-- bite: aee4ccd2-a3e5-47ed-a879-5b8799c6faa9 -->

`setPaused` with `onlyOwner`, called by a stranger, modelled one line at a time:

1. Dispatcher matches `setPaused(bool)` — its own selector, computed the same way as worked example 1.
2. `onlyOwner` runs first, because it is written first: `msg.sender != owner` is true, so the call reverts with `NotOwner(stranger)`.
3. The body never runs. `paused` keeps its old value, and nothing after `_` exists to run either.

Now the owner calls it: the check passes, `_` inlines the body, `paused` takes the new value, and the call ends with no after-code in this modifier. Order was the whole story: a check written *after* `_` would have paused first and asked questions later.

## Worked example 4: four arrivals routed
<!-- bite: b0c572d1-affe-4fd6-bb69-bf179f5b22b4 -->

Modelled dispatch outcomes for MamaTill as Step 4 left it, one arrival per row:

1. **Plain transfer, empty data, $25$ attached:** reaches `receive`, which is empty — money accepted, no credit recorded, no event.
2. **Call to `collect` with $25$:** selector matches, `collect` runs, credit recorded. Data present, so `receive` is never consulted.
3. **Call with an unknown selector and data:** no match, so `fallback` runs and reverts `UnknownSelector` with the four stray bytes named. Before Step 4, this arrival would have had nowhere to land but a silent acceptance or a bare revert.
4. **Plain transfer with the `receive` hypothetically removed:** empty data falls to the payable `fallback`, which reverts the same way. Removing `receive` alone never refuses ether while a payable fallback stands.

## The Solidity in this lesson
<!-- bite: 6a2a1a7f-5435-4e75-929f-f6bfc61f0768 -->

1. **Selector**: First four bytes of the Keccak-256 hash of the canonical signature — `withdraw(uint256)` gives `2e1a7d4d`, computed in Python here, never executed on a chain for this lesson.
2. **Visibility matrix**: `external` outside only, `public` anywhere plus a generated getter, `internal` this contract and inheritors, `private` this contract only — and never confidential.
3. **Modifier**: Body inlined at `_`. Before-code guards, after-code cleans up, order is left to right, and repeated use duplicates bytecode until an internal function is cheaper.
4. **`receive` / `fallback`**: Empty call-data reaches `receive`; unmatched calls reach `fallback`; neither existing means revert. A payable fallback accepts everything.
5. **Low-level send**: `(bool ok, ) = recipient.call{value: amount}("")` plus a check — the current correct answer, replacing the fixed-stipend `.transfer()` and `.send()`.

## Common pitfalls and traps
<!-- bite: 55f7654a-0a60-46c8-981a-bd3b2ae6529b -->

1. **Non-canonical signatures.** `uint`, spaces or parameter names hash to a selector for a function that does not exist.
2. **Trusting `private` with a secret.** It limits Solidity readers only; the slot value is public.
3. **Authorising by origin.** The starting account is not the caller. `msg.sender` is, every time.
4. **Checks after the underscore.** A guard placed after `_` has already let the body run; order is the protection.
5. **Recommending `.transfer()` from old tutorials.** Its 2300-gas stipend reverts on smart-contract wallets and ages badly under repricing.
6. **Assuming balance equals credits.** Ether arrives by `SELFDESTRUCT` and block rewards without running any of your code.
7. **Leaving callbacks open.** A callback with no access rule is a public function with a polite name.

## Check your understanding
<!-- bite: 5a2f9e4a-0a60-46c8-981a-bd3b2ae6529b -->

Try each one before you open the answer.

1. <!-- q: mcq id="73b2de71" -->
   How many bytes of a call's calldata does the dispatcher compare to find the function?
   - [ ] 32 — the first argument word
   - [x] 4 — the selector
   - [ ] 20 — the caller address length

   <details><summary>Answer</summary>

   Four. The selector is the first four bytes of the signature hash; everything after it is arguments, decoded on trust in the matched type.

   </details>

2. <!-- q: exact id="c26fefd5" answer="e5225381" accept="0xe5225381" -->
   The canonical signature is `collect()`. Its selector — first four bytes of its Keccak-256 hash, computed in Python for this course — is eight hex digits. Type it, with or without `0x`.

   <details><summary>Answer</summary>

   `e5225381`. The hash of `collect()` begins `e5225381…`; with no arguments, the whole calldata is those four bytes.

   </details>

3. <!-- q: mcq id="62c2ef29" -->
   A `private` state variable holds a value. Who can read that value?
   - [ ] Only the deploying account
   - [x] Anyone who reads the storage slot directly; other Solidity code cannot reach it through the contract
   - [ ] Nobody, until the contract is destroyed

   <details><summary>Answer</summary>

   Anyone. `private` is a compiler visibility rule for other contract code. The slot's contents are public chain state.

   </details>

4. <!-- q: open id="ee17047b" -->
   A modifier does cleanup after `_`. A teammate moves the cleanup above `_` "for tidiness". What breaks?

   <details><summary>Answer</summary>

   Model answer: the cleanup now runs before the body — for a reentrancy guard, the lock resets before the guarded code executes, so the protection covers nothing. Position relative to `_` is semantics, not style.

   </details>

5. <!-- q: mcq id="61a60ec6" -->
   An external call to a `view` function is executed how?
   - [ ] With a fresh storage copy the callee may write
   - [x] By a static call that the machine refuses to let write state
   - [ ] With the caller's gas stipend of 2300

   <details><summary>Answer</summary>

   By `STATICCALL`. Inside Solidity the compiler enforces `view` at compile time; across an external boundary the machine enforces it, which makes the guarantee real at both levels.

   </details>

6. <!-- q: exact id="eb9854a7" answer="2300" -->
   `.transfer()` forwards a fixed gas stipend. Type that stipend.

   <details><summary>Answer</summary>

   $2300$. It was meant as reentrancy protection and became a compatibility bug: smart-contract wallets often need more than that in `receive`, and repricing upgrades strand any fixed number.

   </details>

## Check your understanding: worked problems
<!-- bite: 31d8d22e-ac00-4390-bd02-10049035fb6b -->

1. <!-- q: exact id="876b7d15" answer="70a08231" accept="0x70a08231" -->
   The canonical signature is `balanceOf(address)`. Type its selector — the first four bytes of its Keccak-256 hash as computed for this course — as eight hex digits.

   <details><summary>Answer</summary>

   `70a08231`. Hash `balanceOf(address)`, take the first four bytes: $70$, $a0$, $82$, $31$.

   </details>

2. <!-- q: exact id="cf94f258" answer="4" -->
   A call to `collect()` carries no arguments. Type the total calldata length in bytes.

   <details><summary>Answer</summary>

   $4$. Selector alone: $4 + 0 = 4$ bytes.

   </details>

3. <!-- q: exact id="61f7a792" answer="6" -->
   MamaTill's slots $0$ to $5$ are occupied or reserved as in [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] — slot $0$ packed fields, slots $1$ and $2$ totals, slots $3$ and $4$ mappings, slot $5$ the history length. A new `bool` guard flag is appended as the next state variable. Type its slot number.

   <details><summary>Answer</summary>

   $6$. Appending takes the next free slot number: $5 + 1 = 6$, at offset $0$. Earlier slots keep their numbers, which is the point of appending.

   </details>

4. <!-- q: open id="a23cd9cd" -->
   Ether arrives at MamaTill attached to calldata whose selector matches no function. Trace, in order, which entry point runs and what the caller observes, given Step 4's fallback.

   <details><summary>Answer</summary>

   Model answer: the dispatcher finds no match and falls through to `fallback`, which reverts with `UnknownSelector` naming the four selector bytes. The ether moves back with the failed call — nothing is credited, and no state changes.

   </details>

## Practice — independent task
<!-- bite: 570617ea-70d3-479a-aff8-b860dcf6ebb7 -->

1. Refactor MamaTill: replace the inline owner check in `setPaused` with the `onlyOwner` modifier, append `_entered` and guard `withdraw` with `nonReentrant`, and add the `UnknownSelector` fallback from Step 4. Keep every other line as it was.
2. Beside each function and state variable, write which visibility it carries and one sentence on what changing it would break. Include the answer for `_entered`: who may call it (nobody — it is a variable, not a function), who may read its slot, and why that is acceptable.

**Done when** the file shows both modifiers applied, the fallback present, slots $0$ to $5$ unmoved with the guard at $6$ in your notes, and every declaration annotated.

## Your project so far
<!-- bite: 95c6d766-88ea-4f24-8347-34328d49fb7c -->

```text
mama-till/
└── src/MamaTill.sol ← lesson 04: v3 with onlyOwner and nonReentrant modifiers, an appended guard flag at slot 6, and a rejecting fallback; written, not run
```

## Tradeoffs, limits and extensions
<!-- bite: 92261ac1-c6ce-4ebb-88df-5ea792f5d198 -->

**A function call is four bytes matched against a jump table, with no type checking and no method resolution.** Selectors can collide, arguments are decoded on trust, `private` is a compiler fiction, and any unmatched call lands in your fallback. Treat the ABI as a wire protocol you're implementing rather than a language feature you're using. The standing trades: modifiers buy readable guards at the price of duplicated bytecode, repaid by an internal function when the size bill arrives; `external` buys cheap `calldata` at the price of a boundary hop for internal callers; a strict fallback buys loud failures at the price of proxy flexibility; and `.call` buys compatibility at the price of needing the guard and the effects-first order that make it safe.

## Before moving on
<!-- bite: c343d5da-c50c-4070-b892-6db85ff8e08a -->

Dispatch is four bytes, visibility is a compiler matrix that never hides a value, modifiers inline their checks around `_`, and money leaves by a guarded low-level call: MamaTill's doors now have locks, keys and a decision about stray arrivals. One sense is still missing — when the till does something, nobody outside can hear about it yet, because even its declared events have only been scenery. Making state changes audible is next.

**Next:** [[languages/15-solidity/05-events-and-logs|05 — Events and Logs]]. Topics computed in Python, each indexed choice made permanent, and the bloom filter that makes wide history queries slow.

## Related
<!-- bite: 2642cf07-e29c-4749-81c0-58000eca231a -->
- [[languages/15-solidity/06-inheritance-and-libraries|inheritance and libraries]]
- [[web3/04-smart-contract-security/03-access-control-and-key-management|access control]]
- [[web3/03-smart-contracts/03-upgradeability-and-proxies|proxies]] — built entirely on `fallback` + `DELEGATECALL`
- [[web3/02-ethereum-and-the-evm/02-the-evm|the EVM]]

## About this lesson
<!-- bite: 8fb459ca-3be7-4e6e-bc9e-2a944066dfff -->

- **Written, not run; hashes computed:** no compiler or EVM was available for this batch, so dispatch traces are modelled outcomes and every selector quoted was computed with the pure-Python Keccak-256 in `scripts/diagrams/solidity_course.py`, asserted there against fixed vectors including the empty-input and `transfer(address,uint256)` values, and cross-checked with Node's built-in keccak-256 during authoring. Computed-not-executed is stated wherever a hash appears.
- **Level:** Intermediate. The dispatch mechanism, what modifiers really compile to, and the fallback functions that catch what you didn't expect.

*Source: [reference] — Aug 2026.*
