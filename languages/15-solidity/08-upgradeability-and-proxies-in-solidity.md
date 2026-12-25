---
id: da338bc2-32af-4b07-8fde-64290aaa95e2
---

# Upgradeability and Proxies in Solidity

**Writing an upgradeable contract in Solidity means a proxy whose fallback delegates every call, an implementation that sets itself up in an initialiser instead of a constructor and locks itself on deployment, and storage that only ever grows at the end.**

## Before you start
<!-- bite: 433552be-8e24-4e15-9282-2ab46c3f7928 -->

You should have MamaTill v6 from [[languages/15-solidity/07-token-standards-in-solidity|07 — Token Standards in Solidity]], accepting till-share deposits with measured crediting, and the slot layout from [[languages/15-solidity/03-storage-memory-calldata|03 — Storage, Memory and Calldata]] firm in mind. The ideas come from [[web3/03-smart-contracts/03-upgradeability-and-proxies|Upgradeability and Proxies]] in web3: delegated calls, the three rules, the patterns and the key risk. This lesson writes them in Solidity.

After this lesson you will be able to:

1. Read the delegating fallback line by line, including its inline assembly.
2. Lay out MamaTill V1 and V2 slot by slot, and show which change collides and which does not.
3. Write an initialiser, the implementation lock and a UUPS upgrade check with OpenZeppelin.
4. Read the ERC-1967 implementation slot in a Foundry test.

## What proxies look like in Solidity
<!-- bite: 23608330-398b-4433-a7d4-c6de11bb2782 -->

The web3 lesson said a proxy borrows its logic and that three rules keep the borrowing safe. What does that look like in a `.sol` file? Mostly **library code you inherit, plus three lines you must never forget.** The proxy is OpenZeppelin's `ERC1967Proxy`; the implementation inherits `Initializable`, `OwnableUpgradeable` and `UUPSUpgradeable` from OpenZeppelin's upgradeable package; and the three lines are the `initializer` marker, the constructor that calls `_disableInitializers()`, and the `_authorizeUpgrade` check.

The rest is discipline the compiler does not enforce: never reorder state variables, never set state in a constructor, and compare storage layouts before every upgrade with `forge inspect`.

## Think of it like this
<!-- bite: 4941d694-b653-445b-a737-068a5a2174f1 -->

Think of your phone line. When you buy a new phone, you move your SIM across: the number stays the same, so everyone who calls you still reaches you, and the contacts saved on the SIM come with it. The proxy is the SIM and the number; the implementation is the handset you can swap.

**Where the analogy stops working.** A new phone reads contacts by name. A new implementation reads storage by slot number, in the order its variables are declared. Declare one new variable in the middle and every variable after it reads the wrong slot, like a phone showing each contact's number under the next person's name.

## Where we stopped
<!-- bite: 10e11b70-918b-4056-b9f6-bdadb76f093d -->

`mama-till/src/MamaTill.sol` holds v6 and `src/TillShare.sol` holds the deposit, both immutable single deployments. A bug fixed tonight would need a new contract at a new address and every customer migrated by hand. Step 1 reads the borrowing mechanism in Solidity, Steps 2 to 4 write the three rules that keep it survivable, and the MamaTill layout from [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] becomes the worked example throughout.

## Terms used in this lesson
<!-- bite: 7cd77f65-ea3b-4490-b2c4-1e84fe945fb1 -->

1. **`fallback()`**: The function that runs when a call matches no other function. A proxy's fallback forwards everything.
2. **`delegatecall`**: The Solidity and Yul name for the EVM's delegated call: target code, caller's storage and sender.
3. **`initializer`**: OpenZeppelin's modifier that lets a function run only once; used on `initialize`.
4. **`_disableInitializers()`**: Called in the implementation's constructor, it marks the implementation's own copy as initialised forever, so nobody can take it over.
5. **`_authorizeUpgrade`**: The function `UUPSUpgradeable` calls before every upgrade. You override it with the access check, such as `onlyOwner`.
6. **`forge inspect C storageLayout`**: Prints every state variable of contract `C` with its slot and offset, ready to compare between versions.

## Step 1: The mechanism: `DELEGATECALL`: the fallback that delegates
<!-- bite: 33e81f6d-80fb-47c6-ba5f-ba34306c780e -->

The proxy is essentially just a fallback: a labelled fragment, written not run:

```solidity
fallback() external payable {
    address impl = _implementation();
    assembly {
        calldatacopy(0, 0, calldatasize())
        let result := delegatecall(gas(), impl, 0, calldatasize(), 0, 0)
        returndatacopy(0, 0, returndatasize())
        switch result
        case 0 { revert(0, returndatasize()) }
        default { return(0, returndatasize()) }
    }
}
```

Copy the call in, delegate, copy the result back, bubble failure up as failure. That's the whole pattern. Everything else in the lesson is safety scaffolding around it, and the scaffolding is where the disasters live. OpenZeppelin's `ERC1967Proxy` is this fallback plus the hashed slot for `_implementation()`.

**Done when** you can walk the fragment top to bottom and name the job of each of its three copies.

## Step 2: Append-only storage, checked with `forge inspect`
<!-- bite: 2422ca1f-1709-416a-8370-bbcc0956da6a -->

Rule 1 in code. New variables go **after** every existing one:

```solidity
contract MamaTillV2 is MamaTillV1 {
    uint256 public upgradeVersion;   // appended: takes the next free slot
}
```

For your own base contracts, reserve room so they can grow without pushing their children's variables: `uint256[50] private __gap;` at the end of the base, shrunk by one for each variable you later add. OpenZeppelin's v5 upgradeable contracts do not use gaps; they keep their variables in hashed, named slots (ERC-7201), so inheriting them never shifts yours.

Before every upgrade, compare layouts:

```bash
forge inspect MamaTillV1 storageLayout > v1.txt
forge inspect MamaTillV2 storageLayout > v2.txt
diff v1.txt v2.txt     # only added lines at the end are allowed
```

**Done when** you can say what `diff` must show for a safe upgrade, and where `__gap` goes.

## Step 3: An initialiser instead of a constructor
<!-- bite: aeb59e67-43f2-43fc-811b-61c60cd4801e -->

Rule 2 in code. Install the upgradeable package once:

```bash
forge install OpenZeppelin/openzeppelin-contracts-upgradeable
echo "@openzeppelin/contracts-upgradeable/=lib/openzeppelin-contracts-upgradeable/contracts/" >> remappings.txt
```

Then set state in `initialize`, called through the proxy:

```solidity
import {Initializable} from "@openzeppelin/contracts-upgradeable/proxy/utils/Initializable.sol";
import {OwnableUpgradeable} from "@openzeppelin/contracts-upgradeable/access/OwnableUpgradeable.sol";

function initialize(address owner_) public initializer {   // `initializer` = once only
    __Ownable_init(owner_);
}
```

Use the upgradeable variant of every OpenZeppelin contract, not the standard one: the standard versions set up in constructors, which never touch the proxy's storage.

**Done when** you can say why `initialize` must carry `initializer`, and where its writes land.

## Step 4: Lock the implementation, and authorise upgrades
<!-- bite: 6a878fce-f666-40c8-af2a-3c0474b62192 -->

Rule 3 in code, plus the UUPS check:

```solidity
import {UUPSUpgradeable} from "@openzeppelin/contracts-upgradeable/proxy/utils/UUPSUpgradeable.sol";

contract MamaTillV1 is Initializable, OwnableUpgradeable, UUPSUpgradeable {
    /// @custom:oz-upgrades-unsafe-allow constructor
    constructor() { _disableInitializers(); }   // on the implementation. Non-negotiable

    function initialize(address owner_) public initializer { __Ownable_init(owner_); }

    function _authorizeUpgrade(address) internal override onlyOwner {}
}
```

The constructor runs once, on the implementation's own deployment, and switches its initialisers off. `_authorizeUpgrade` is empty because `onlyOwner` does the work; leave it out and the contract will not compile, which is OpenZeppelin protecting you from the freeze. Deploy the pair with `new ERC1967Proxy(address(impl), abi.encodeCall(MamaTillV1.initialize, (owner)))`.

**Done when** you can point to the line that locks the implementation and the line that decides who may upgrade.

## Worked example 1: appending survives, inserting collides
<!-- bite: 505c2f13-197e-4287-8a13-f4cc8494557d -->

Modelled layouts, computed with the packing rules from [[languages/15-solidity/03-storage-memory-calldata|lesson 03]] and asserted in the diagram script. V1: `paused` ($1$ byte) and `collectionCount` ($8$ bytes) share slot $0$; `totalCollected` in slot $1$; `totalWithdrawn` in slot $2$; mappings and history length reserve slots $3$, $4$, $5$; the guard flag appended in [[languages/15-solidity/04-functions-modifiers-visibility|lesson 04]] sits at slot $6$, offset $0$.

1. **V2 appends** a $32$-byte `upgradeVersion` at the end. It does not fit beside the $1$-byte guard flag, so it takes slot $7$, offset $0$, and every V1 placement is unchanged. No collision.
2. **V2 instead inserts** a $32$-byte fee after `paused`. The fee does not fit in slot $0$'s remaining $31$ bytes, so it takes slot $1$; `collectionCount` falls to slot $2$; `totalCollected` falls to slot $3$.
3. **The collision, stated plainly:** new code reading `totalCollected` at slot $3$ reads through a proxy whose slot $3$ holds the old balances mapping reservation. Same slot number, different meaning: silent corruption, no revert.

One insertion, and the till's running total is read from the wrong shelf forever.

## Seeing the proxy's storage slots
<!-- bite: 01a1961d-d5ef-49e3-a989-79140f624c22 -->

MamaTill's layout slot by slot, including the append from worked example 1, and where the hashed logic slot sits relative to all of it.

![Proxy storage layout for upgradeable MamaTill computed slot by slot in Python for this lesson: slot zero packs paused and collectionCount, slots one and two hold the totals, slots three to five reserve mappings and length, the guard flag sits at slot six and an appended version takes slot seven, while the ERC-1967 implementation slot sits far away and collides with nothing sequential](images/sol-proxy-storage.svg)

## Worked example 2: reading the implementation slot in a test
<!-- bite: 80a74872-bd00-43dc-a163-2f903faea9bb -->

Where does `ERC1967Proxy` keep the implementation address, and how can a test check it?

**Formula:** $\text{slot} = \text{keccak256}(\texttt{"eip1967.proxy.implementation"}) - 1$

1. In Solidity: `bytes32 constant IMPL_SLOT = bytes32(uint256(keccak256("eip1967.proxy.implementation")) - 1);`
2. Computed with the pure-Python Keccak-256 in the diagram script: `0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`, the published value.
3. In a Foundry test, `vm.load(address(proxy), IMPL_SLOT)` reads that slot's 32 bytes; the last 20 are the implementation's address, so `address(uint160(uint256(word)))` should equal `address(impl)`.

The test proves the proxy points where you think, without trusting any getter the implementation offers.

## Worked example 3: a test that proves the lock
<!-- bite: 71ccaaa0-4003-4ede-bb3d-34f6af63365a -->

A test that tries rule 3's attack and expects it to fail:

```solidity
function test_ImplementationIsLocked() public {
    MamaTillV1 impl = new MamaTillV1();
    vm.expectRevert(Initializable.InvalidInitialization.selector);
    impl.initialize(makeAddr("attacker"));
}
```

1. `new MamaTillV1()` runs the constructor, so `_disableInitializers()` marks the implementation as initialised.
2. `vm.expectRevert(...)` says the next call must revert with OpenZeppelin v5's `InvalidInitialization()` error.
3. `impl.initialize(attacker)` calls the implementation directly, as the Parity attacker did, and reverts.

Delete the constructor and the call succeeds, so the test fails: the test is the lock's alarm.

## The Solidity in this lesson
<!-- bite: cc9fd00e-23ee-4e82-b64e-05911031d5cc -->

1. **Delegated call context**: target code, caller storage, caller balance, original `msg.sender` and `msg.value`. The implementation holds code only.
2. **Append-only layout**: new variables go at the end, or into a reserve array's territory, only with a layout diff proving nothing moved. Insertions shift readers onto wrong slots.
3. **Initializers, not constructors**: setup runs once through the proxy via `initialize` under the `initializer` marker; constructors write to the implementation's own unread storage.
4. **Locked implementation**: `_disableInitializers()` in the implementation's constructor, non-negotiable; an unlocked one can be owned and destroyed by anyone.
5. **Hashed metadata**: the logic address lives at the ERC-1967 slot (hash of the label, minus $1$), never at slot $0$; UUPS puts upgrade authorisation in the implementation's `_authorizeUpgrade`, transparent proxies keep it in the proxy.

## Common pitfalls and traps
<!-- bite: 5111b12f-b7d3-4235-8557-f169669e87ea -->

1. **Inheriting `Ownable` instead of `OwnableUpgradeable`.** Its constructor sets the owner on the implementation, and the proxy has no owner at all.
2. **Forgetting `initializer` on `initialize`.** Anyone can call it again later and make themselves owner.
3. **Deleting the constructor because "proxies don't use constructors".** The lock lives there; without it the implementation is open.
4. **Adding a variable to a base contract without shrinking its `__gap`.** Every child's variables shift by one slot.
5. **An `_authorizeUpgrade` with no access check.** Anyone can upgrade the contract to code that empties it.
6. **Skipping the layout diff because "I only added one variable".** One variable in the wrong place is exactly worked example 1.

## Check your understanding
<!-- bite: ef3b30b2-3559-4d91-bd00-dd6acc59037f -->

Try each one before you open the answer.

1. <!-- q: gap id="0c939581" answers="append-only" -->
   Storage layout across an upgrade must stay ___: new variables go at the end, never inserted.

   <details><summary>Answer</summary>

   Append-only. Inserting shifts every later variable onto the wrong slot, and the new code silently reads old data as something else.

   </details>

2. <!-- q: mcq id="5d0e7b3c" -->
   What does `_disableInitializers()` in the implementation's constructor do?
   - [ ] Stops the proxy from ever being initialised
   - [x] Marks the implementation's own copy as initialised, so nobody can call `initialize` on it directly
   - [ ] Disables future upgrades

   <details><summary>Answer</summary>

   It locks the implementation's own state. The proxy has separate storage, so `initialize` through the proxy still works once.

   </details>

3. <!-- q: open id="b7a1c4e9" -->
   A UUPS implementation overrides `_authorizeUpgrade` with an empty body and no modifier. What can an attacker do?

   <details><summary>Answer</summary>

   Model answer: anyone can call the upgrade function, because nothing checks who is asking. An attacker upgrades the proxy to their own implementation and withdraws everything. The fix is an access check such as `onlyOwner`, ideally an owner that is a multisig behind a timelock.

   </details>

## Check your understanding: worked problems
<!-- bite: e7cdaac7-b153-4c5b-a357-fc99dba2ec4e -->

1. <!-- q: exact id="563cb1d8" answer="7" -->
   MamaTill's guard flag sits at slot $6$. V2 appends one $32$-byte version variable at the end. Type the new variable's slot number.

   <details><summary>Answer</summary>

   $7$. A $32$-byte value does not fit beside the $1$-byte flag, so appending takes the next slot, and nothing above moves.

   </details>

2. <!-- q: exact id="26b04b9c" answer="3" -->
   MamaTill V1: `totalCollected` sits at slot $1$, offset $0$. A V2 inserts a $32$-byte fee variable after the packed slot-$0$ fields. Type `totalCollected`'s new slot number under the packing rules.

   <details><summary>Answer</summary>

   $3$. The fee does not fit in slot $0$'s remaining $31$ bytes, so it takes slot $1$; `collectionCount` falls to slot $2$; `totalCollected` falls to slot $3$.

   </details>

## Practice — independent task
<!-- bite: 52f82c23-758c-47d3-8322-646d539a4582 -->

1. Write MamaTill V1 in `src/MamaTillV1.sol` as a UUPS implementation (Step 4), and V2 in `src/MamaTillV2.sol` with one appended $32$-byte variable. Run `forge inspect` on both and `diff` the layouts.
2. Write `test/Upgrade.t.sol` with worked example 3's lock test, plus a test that deploys the proxy, upgrades it to V2 as the owner, and reads the implementation slot with `vm.load`.

**Done when** the layout diff shows only the new variable at slot $7$, and both tests are written with the result you expect beside each one.

## Your project so far
<!-- bite: 26ea585d-5c10-4e5c-aad9-3422d4076481 -->

```text
mama-till/
├── src/MamaTill.sol        ← lesson 06: v5 with inherited owner, pause and guard roles; written, not run
├── src/TillShare.sol       ← lesson 07: till-share deposit with measured-delta crediting; written, not run
├── src/MamaTillProxy.sol   ← lesson 08: UUPS implementation V1 behind ERC1967Proxy, V2 appended at slot 7, locked implementation; written, not run
└── test/Upgrade.t.sol      ← lesson 08: lock test and implementation-slot test; written, not run
```

## Tradeoffs, limits and extensions
<!-- bite: 8a5718fd-95c9-4f19-bb9b-1049866e269f -->

OpenZeppelin's upgradeable package and `forge inspect` make the three rules cheap to follow, but nothing in Solidity forces you to follow them: the compiler accepts an inserted variable, an unguarded `initialize` and an empty `_authorizeUpgrade` without a word. OpenZeppelin's Foundry upgrades plugin can run the layout check for you inside tests. And every line here makes the contract changeable by whoever holds the owner key; the web3 lesson's key-risk argument applies to every contract you write this way.

## Before moving on
<!-- bite: 00fab526-d1f1-4c11-b9e7-ca173e67dd12 -->

MamaTill can now be upgraded through a UUPS proxy, its implementation is locked, its layout is checked before each upgrade, and a test reads the implementation slot directly. Every one of those runs costs gas, and the proxy's extra hop costs more on every call.

**Next:** [[languages/15-solidity/09-gas-optimisation|09 — Gas Optimisation]]. The wins worth taking, in quoted order, and the ones that trade safety for pennies.

## Related
<!-- bite: 423cbf09-76a8-4eab-9ddf-c0cb9e866387 -->

- [[web3/03-smart-contracts/03-upgradeability-and-proxies|Upgradeability and Proxies]]: the pattern and its risk, without code
- [[web3/04-smart-contract-security/03-access-control-and-key-management|access control]]: securing the upgrade key
- [[web3/04-smart-contract-security/08-case-studies|case studies]]: Parity, in full
- [[languages/15-solidity/12-capstone-2-proxy-upgrade|12 — Capstone 2: Proxy Upgrade]]: the full V1 to V2 upgrade

## About this lesson
<!-- bite: e8ab0dfa-3f07-4d8f-b9fd-f4460494432d -->

- **Not run yet:** no compiler or EVM is available on the authoring machine, so the proxy, implementation and test fragments here are written, not compiled. Storage placements were computed slot by slot in `scripts/diagrams/solidity_course.py` reusing its packing rules and asserted there (append lands at slot $7$, insertion moves the total from slot $1$ to slot $3$); the ERC-1967 slot was computed with its pure-Python Keccak-256 as hash minus one and asserted against the published value.
- **Level:** Advanced. **Sources:** OpenZeppelin Contracts Upgradeable v5 documentation (`Initializable`, `UUPSUpgradeable`, ERC-7201 storage), ERC-1967, ERC-1822, and the Foundry book (`forge inspect`, `vm.load`, `vm.expectRevert`).
