---
id: 2a8665f1-731e-440d-b0da-16be2525c2ac
---

# Token Standards in Solidity

**Writing token standards in Solidity means declaring a token's interface, calling every outside token through a safe wrapper, crediting only the balance change you measured, and building vaults and NFT receivers on audited library code.**

## Before you start
<!-- bite: a84d4402-0e1f-49fe-9aa9-e91a057b27cd -->

You should have MamaTill v5 from [[languages/15-solidity/06-inheritance-and-libraries|06 — Inheritance and Libraries]], with roles inherited and slots unmoved, and the standards themselves from [[web3/03-smart-contracts/02-token-standards|Token Standards]] in web3: the four ways real tokens break ERC-20, the two NFT hazards and the vault rounding rules. This lesson writes those defences in Solidity.

After this lesson you will be able to:

1. Declare the ERC-20 interface in Solidity and call a token through it.
2. Write a deposit that credits the measured balance delta, using `SafeERC20` for every call.
3. Guard an NFT receiver callback with `nonReentrant`.
4. Build an ERC-4626 vault on OpenZeppelin with a virtual offset, and compute what the offset does to a donation attack.

## What token standards look like in Solidity
<!-- bite: ed9a6944-54fe-4ced-8776-0a6dba79ac7c -->

The web3 lesson said what ERC-20 promises and how real tokens break it. How does that become code that MamaTill can trust? In Solidity a standard is an **`interface`**: a list of function signatures with no bodies. Your contract holds a token's address typed as that interface, and every call through it is an outside call into code you did not write.

So the Solidity side is mostly defence. Wrap every token call so silent returns and odd approvals are handled; read your own balance before and after a transfer instead of trusting the amount; mark any function that hands control to an outside contract with a reentrancy guard; and build vaults on OpenZeppelin's audited ERC-4626, whose share maths already rounds the right way.

## Think of it like this
<!-- bite: 5fb3a0f5-b395-42bd-9448-a08043217bfd -->

Think of the cashier at a busy Mama Put stall. A customer says, "I've paid you ₦2,000 by transfer." A careful cashier does not write ₦2,000 in the book because the customer said so. She opens her bank app, looks at the balance, and writes down what actually arrived, after the bank's charges.

**Where the analogy stops working.** A bank app is honest about its charges. A token contract is code anyone could have written: it may take a fee, return no answer, or call your contract back before the transfer has finished. The cashier's habit of checking is the whole defence, and in Solidity it has to be written into every deposit, because the contract never gets tired of being careful but also never thinks to be.

## Where we stopped
<!-- bite: 42088f91-f624-4084-8cf9-39ab6f381a64 -->

`mama-till/src/MamaTill.sol` holds v5: inherited roles, guarded doors, emitted events, no token handling at all. Customers ask that the till accept till-share deposits and credit the depositors. Steps 1 to 3 take that request apart: the deposit shape everyone assumes is wrong for four different real tokens, and the fix is measured deltas plus the safe wrapper.

## Terms used in this lesson
<!-- bite: bf8627e2-3fcf-4762-8436-4dcaf71ff8ef -->

1. **`interface`**: A Solidity type that lists function signatures with no bodies. `IERC20(token).transfer(...)` calls the token's code through that list.
2. **`SafeERC20`**: OpenZeppelin's wrapper library for token calls. It tolerates missing return values, reverts on failure, and zeroes an allowance before replacing it with `forceApprove`.
3. **`using A for B`**: Attaches library `A`'s functions to type `B`, so `token.safeTransfer(...)` calls `SafeERC20.safeTransfer(token, ...)`.
4. **`nonReentrant`**: OpenZeppelin's modifier that blocks a function from being entered again while it is still running.
5. **Virtual offset**: In OpenZeppelin's ERC-4626, extra shares and assets counted in the share maths but owned by nobody, set by `_decimalsOffset()`. It makes the donation attack cost the attacker more than it gains.

## Step 1: The interface, declared and called
<!-- bite: c05f24e7-b694-441d-9d19-aa9254076fb9 -->

The ERC-20 interface in Solidity, the part MamaTill needs:

```solidity
interface IERC20 {
    function balanceOf(address account) external view returns (uint256);
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
    function approve(address spender, uint256 amount) external returns (bool);
    event Transfer(address indexed from, address indexed to, uint256 value);
}
```

A call is `IERC20(shareToken).transferFrom(msg.sender, address(this), amount)`. The compiler encodes the call with the function's selector, `transfer(address,uint256)` hashing to `a9059cbb`, and **expects 32 bytes back to decode as the `bool`**. That expectation is exactly what USDT breaks, and worked example 2 traces it. In practice you import OpenZeppelin's `IERC20` rather than typing your own.

**Done when** you can write the interface from memory and say what the caller expects back from `transfer`.

## Step 2: Every token call through `SafeERC20`
<!-- bite: d7b00a74-a98e-43a8-a49e-f82a5dd66310 -->

Install OpenZeppelin once, in `mama-till/`:

```bash
forge install OpenZeppelin/openzeppelin-contracts
echo "@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/" >> remappings.txt
```

Then attach the wrapper to the interface:

```solidity
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

using SafeERC20 for IERC20;
token.safeTransfer(to, amount);          // handles missing return values, reverts on failure
token.safeTransferFrom(from, to, amount);
token.forceApprove(spender, amount);     // handles the USDT approve quirk
```

`safeTransfer` makes a low-level call, then accepts either no return data or a `true`. `forceApprove` sets the allowance to zero first when the token demands it. **Use `SafeERC20` for every external token interaction, without exception.**

**Done when** `forge build` compiles with the two imports, and you can say what each of the three calls handles.

## Step 3: The measured deposit
<!-- bite: f833938f-792f-4e37-b0ab-4de761a12ff4 -->

Fee-on-transfer tokens deliver less than was sent, so the till credits what arrived:

```solidity
function depositShares(uint256 amount) external nonReentrant {
    uint256 before = shareToken.balanceOf(address(this));
    shareToken.safeTransferFrom(msg.sender, address(this), amount);
    uint256 received = shareToken.balanceOf(address(this)) - before;   // use THIS, not `amount`
    credits[msg.sender] += received;
    emit SharesDeposited(msg.sender, received);
}
```

This is the load-bearing line for MamaTill's till-share deposits: credit `received`, or the till credits money it never got. Worked example 1 traces the overstatement to the unit. `nonReentrant` is there because `safeTransferFrom` hands control to the token's code mid-function.

**Done when** you can write the three measured-delta lines from memory and say which variable gets credited.

## Step 4: Guarding NFT receivers
<!-- bite: 19c4c2dc-a6c0-48d5-892f-d81ff60bedda -->

A contract that accepts NFTs implements the receiver function, and `safeTransferFrom` calls it mid-transfer:

```solidity
import {IERC721Receiver} from "@openzeppelin/contracts/token/ERC721/IERC721Receiver.sol";

function onERC721Received(address, address from, uint256 tokenId, bytes calldata)
    external nonReentrant returns (bytes4)
{
    require(msg.sender == address(menuBadges), NotOurCollection());
    badgeOwner[tokenId] = from;                       // effects before anything else
    return IERC721Receiver.onERC721Received.selector; // 0x150b7a02
}
```

Three habits: check `msg.sender` is the collection you expect, because anyone can call this function; record state before any outside call (Checks-Effects-Interactions); and return the exact selector, `0x150b7a02`, or the transfer reverts. ERC-1155's `onERC1155Received` and `onERC1155BatchReceived` follow the same pattern.

**Done when** you can name the three habits and say what happens if the function returns the wrong value.

## Step 5: A vault on OpenZeppelin, with a virtual offset
<!-- bite: 179c6270-0203-4adf-aea8-8fd2a8d3ed03 -->

Writing ERC-4626 share maths yourself is how vaults got drained. Inherit OpenZeppelin's and set the offset:

```solidity
import {ERC4626} from "@openzeppelin/contracts/token/ERC20/extensions/ERC4626.sol";

contract TillVault is ERC4626 {
    constructor(IERC20 asset_) ERC20("Till Vault Share", "tvTILL") ERC4626(asset_) {}

    function _decimalsOffset() internal pure override returns (uint8) {
        return 3;   // 10**3 virtual shares
    }
}
```

OpenZeppelin computes shares as $\text{assets} \times (\text{supply} + 10^{\text{offset}}) / (\text{totalAssets} + 1)$, rounded down, and assets the other way round, also rounded down. Both directions favour the vault, as the standard requires. Worked example 3 runs the donation attack against it.

**Done when** you can say what `_decimalsOffset` returns here and which direction both conversions round.

## Step 6: ERC-165, asking what a contract supports
<!-- bite: 58730945-6bb5-45be-89c6-6e9a75922b7b -->

Before sending an NFT to a contract, a caller can ask whether it implements an interface:

```solidity
bool ok = IERC165(target).supportsInterface(type(IERC721Receiver).interfaceId);
```

`supportsInterface(bytes4)` has selector `01ffc9a7`, computed with the pure-Python Keccak-256 in this subject's diagram script. An interface id is the XOR of the selectors in the interface; for a one-function interface it is that function's selector, so `IERC721Receiver`'s id is `0x150b7a02`. A `true` answer is a claim, not proof: the contract decides what it reports.

**Done when** you can say what `supportsInterface` answers and why a `true` is still only a claim.

## Worked example 1: a till-share deposit, measured
<!-- bite: 12c687a8-a247-4166-81d8-07f606321d38 -->

Modelled trace over Python dicts standing in for balances: computed, not a transfer on any chain. MamaTill's balance before: $1000$. A customer deposits $250$ till shares, and the share token keeps a fee of $25$ in transfer.

1. Naive crediting adds the sent amount: $1000 + 250 = 1250$ believed, $1225$ actual. One subtraction: $1250 - 1225 = 25$ of credit backed by nothing.
2. Measured crediting reads the delta: $(1000 + 250 - 25) - 1000 = 225$ received. The customer is credited $225$, the till's books match its holdings, and the fee is visible rather than stolen.

Same deposit, two credits, difference exactly the fee. Step 3's three lines are the whole defence.

## Worked example 2: why the plain call fails on USDT
<!-- bite: fdddc4f4-3973-4d9b-b227-d970ba87f046 -->

Trace `IERC20(usdt).transfer(to, 100)` called through the plain interface, step by step.

1. The call is encoded: selector `a9059cbb`, then `to` and `100`, each padded to 32 bytes.
2. USDT's `transfer` runs and moves the tokens. It is declared with no return value, so it returns **0 bytes**.
3. The caller's compiled code expects **32 bytes** to decode as the `bool`. $0 < 32$, so decoding fails and the whole call reverts, undoing the transfer.

`safeTransfer` makes the same call at a lower level and checks: success, and either 0 bytes back or a 32-byte `true`. Step 3 passes, so the transfer stands.

## Worked example 3: the donation attack, with and without the offset
<!-- bite: cbbdf795-a98d-419b-97bc-39b6a276cbb8 -->

An attacker deposits $1$ into an empty vault, then sends $20{,}000$ straight to it as a donation. A victim then deposits $20{,}000$.

**No protection** (shares $=$ assets $\times$ supply $/$ totalAssets, after a 1-for-1 first deposit):

1. Attacker: $1$ share. After the donation the vault holds $1 + 20{,}000 = 20{,}001$.
2. Victim: $\text{shares} = \dfrac{20{,}000 \times 1}{20{,}001} = 0.99\ldots$, rounded down to $0$.
3. The attacker's single share now owns all $40{,}001$.

**OpenZeppelin, offset 3:**

1. Attacker: $\dfrac{1 \times (0 + 1000)}{0 + 1} = 1000$ shares. The vault holds $20{,}001$.
2. Victim: $\dfrac{20{,}000 \times (1000 + 1000)}{20{,}001 + 1} = \dfrac{40{,}000{,}000}{20{,}002} = 1999.8$, rounded down to $1999$ shares.
3. Victim's shares are worth $\dfrac{1999 \times (40{,}001 + 1)}{2999 + 1000} = 19{,}995$. The attacker's $1000$ shares are worth $\dfrac{1000 \times 40{,}002}{3999} = 10{,}003$, from $20{,}001$ spent.

The victim loses $5$; the attacker loses $9{,}998$. The attack still runs, but now it only costs the attacker money.

## Seeing the offset at work
<!-- bite: 77577124-5999-4607-a89a-772d05247ef3 -->

![The ERC-4626 donation attack computed for lesson 07: the attacker deposits 1 and donates 20000, then a victim deposits 20000; with no protection the victim gets 0 shares and the attacker takes 40001, while with a virtual offset of 3 the victim gets 1999 shares worth 19995 and the attacker can redeem only 10003 of the 20001 spent](images/sol-vault-offset.svg)

## The Solidity in this lesson
<!-- bite: d4e7719e-b016-4c14-868b-16ee846b6157 -->

1. **Measured delta**: read balance, transfer, read again, credit the difference: `received`, never the sent `amount`.
2. **`SafeERC20`**: `safeTransfer`, `safeTransferFrom`, `forceApprove`: tolerates silent returns, reverts on failure, zeroes before replacing an allowance.
3. **Receiver callbacks**: `onERC721Received` and its multi-token sibling call the recipient mid-transfer; check the sender, record state first, mark them `nonReentrant`, return the exact selector.
4. **Vaults on OpenZeppelin**: inherit `ERC4626`, override `_decimalsOffset()`, and let its maths round both directions down.
5. **`supportsInterface`**: ERC-165's question, answered by the contract itself, so a claim rather than proof.

## Common pitfalls and traps
<!-- bite: 7248954a-f790-412f-9c65-4bc5c8c409ee -->

1. **Calling `transfer` through the plain interface.** It reverts on every token that returns nothing, USDT included. Use `safeTransfer`.
2. **Crediting `amount` instead of `received`.** Fee-on-transfer tokens make the till credit money it never got.
3. **Forgetting `nonReentrant` on a function that moves tokens.** The token, or an NFT receiver, gets control mid-function.
4. **Not checking `msg.sender` in `onERC721Received`.** Anyone can call it with a made-up token id and fake a deposit.
5. **Returning the wrong value from a receiver.** The transfer reverts, and the NFT cannot be sent to your contract at all.
6. **Writing your own ERC-4626 share maths.** The rounding and the empty-vault case are where vaults lose money; inherit the audited one.

## Check your understanding
<!-- bite: 1ca27095-79f8-41de-9683-774d89a48509 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9d7effb2" -->
   A Solidity call expects `bool` from a token whose `transfer` returns nothing. What happens?
   - [x] The call reverts on decode: the integration cannot transfer that token naively
   - [ ] The call succeeds and treats silence as `true`
   - [ ] The call succeeds and treats silence as `false`

   <details><summary>Answer</summary>

   It reverts. There is no boolean in the return data to decode, which is why silent-return tokens need the safe wrapper that checks success without demanding a value.

   </details>

2. <!-- q: gap id="e220328b" answers="measured" -->
   A safe deposit credits the ___ balance delta, never the sent amount.

   <details><summary>Answer</summary>

   Measured. Reading the balance before and after is the entire defence against fee-on-transfer tokens.

   </details>

3. <!-- q: mcq id="6a2d9e14" -->
   `onERC721Received` returns `bytes4(0)` by mistake. What happens when someone sends an NFT to the contract with `safeTransferFrom`?
   - [ ] The NFT arrives and the mistake is ignored
   - [x] The transfer reverts, because the receiver did not return `0x150b7a02`
   - [ ] The NFT is burned

   <details><summary>Answer</summary>

   It reverts. `safeTransferFrom` checks the returned value equals the receiver selector, `0x150b7a02`; anything else means "I can't handle this", so the token stays with the sender.

   </details>

4. <!-- q: open id="d3b8f5a0" -->
   Why does `depositShares` carry `nonReentrant` even though it only calls a token?

   <details><summary>Answer</summary>

   Model answer: calling the token hands control to code you did not write. A token with transfer hooks, such as ERC-777, can call back into MamaTill before `credits` is updated, so the guard blocks a second entry until the first call finishes.

   </details>

## Check your understanding: worked problems
<!-- bite: 426082f6-305b-4704-8ceb-e0df510ed83a -->

1. <!-- q: exact id="839bb6c7" answer="225" -->
   MamaTill holds $1000$. A customer sends $250$ of a fee-taking token; the fee is $25$. Type the measured deposit MamaTill may credit.

   <details><summary>Answer</summary>

   $225$. $(1000 + 250 - 25) - 1000 = 225$. Crediting $250$ overstates the deposit by exactly the fee.

   </details>

2. <!-- q: exact id="71c4ea92" answer="1999" -->
   An OpenZeppelin vault with offset 3 holds $10{,}001$ assets and $1000$ shares. A victim deposits $10{,}000$. Shares $= \lfloor 10{,}000 \times (1000 + 1000) / (10{,}001 + 1) \rfloor$. Type the shares minted.

   <details><summary>Answer</summary>

   $1999$. $10{,}000 \times 2000 = 20{,}000{,}000$, and $20{,}000{,}000 / 10{,}002 = 1999.6$, rounded down to $1999$.

   </details>

## Practice — independent task
<!-- bite: 2284764e-6a67-4224-a499-eeea9eddebe2 -->

1. Write MamaTill's till-share deposit in `src/TillShare.sol`: the `SafeERC20` import and `using` line, the measured-delta deposit from Step 3, and an event for the credited amount. Beside it, in comments, write what breaks for each of the four token shapes if the credit line used the sent amount instead.
2. Write `TillVault` from Step 5 in `src/TillVault.sol` and run `forge build`.

**Done when** both files build, the deposit credits only the measured variable, and your four comment lines name a distinct failure each.

## Your project so far
<!-- bite: 214b8866-69ad-4c92-b859-adf2677b8f12 -->

```text
mama-till/
├── src/MamaTill.sol    ← lesson 06: v5 with inherited owner, pause and guard roles; written, not run
├── src/TillShare.sol   ← lesson 07: till-share deposit with measured-delta crediting and SafeERC20 calls; written, not run
└── src/TillVault.sol   ← lesson 07: ERC-4626 vault on OpenZeppelin with offset 3; written, not run
```

## Tradeoffs, limits and extensions
<!-- bite: d4694019-e369-4b08-a4b7-b205663a8d40 -->

Library code buys safety you could not write in an afternoon, and costs a dependency you must pin and read: OpenZeppelin v5 changed hook names and constructor arguments from v4, so a tutorial written for v4 may not compile. `SafeERC20` and measured deltas fix the fee, silent-return and approve breaks, but not rebasing; for a rebasing token, account in shares of a total or refuse the token. The offset makes donation attacks unprofitable, not impossible, and a vault seeded with a real first deposit at launch is safer still.

## Before moving on
<!-- bite: 9d8b1ca6-dc11-467d-8b2b-7dc82b5fceaa -->

MamaTill can now take till-share deposits that survive fee-taking and silent tokens, NFT receivers are guarded, and a vault inherits audited share maths. The till itself is still a single deployment that cannot change. Fixing deployed logic needs the proxy pattern, written in Solidity.

**Next:** read [[web3/03-smart-contracts/03-upgradeability-and-proxies|Upgradeability and Proxies]] in web3 for the ideas, then [[languages/15-solidity/08-upgradeability-and-proxies-in-solidity|08 — Upgradeability and Proxies in Solidity]], which writes the delegating proxy, initialisers and the implementation lock.

## Related
<!-- bite: 57d7e26a-ca52-4b6e-b3d1-bad9c7415b1e -->

- [[web3/03-smart-contracts/02-token-standards|Token Standards]]: the standards and their breaks, without code
- [[web3/04-smart-contract-security/02-reentrancy|reentrancy]]: why the guard and Checks-Effects-Interactions matter
- [[web3/04-smart-contract-security/04-arithmetic-and-rounding|arithmetic and rounding]]: more on rounding direction
- [[web3/frameworks/solidity/index|Solidity toolchain]]: OpenZeppelin and its versions

## About this lesson
<!-- bite: a27f3271-117e-49a9-9b24-a1531b3d1757 -->

- **Not run yet:** no compiler or EVM is available on the authoring machine, so every contract fragment here is written, not compiled. The deposit trace, the donation-attack numbers and the selectors (`a9059cbb`, `01ffc9a7`, `150b7a02`, `6e553f65` for `deposit(uint256,address)`) are computed in `scripts/diagrams/solidity_course.py` and asserted there.
- **Level:** Intermediate. **Sources:** OpenZeppelin Contracts v5 documentation (`SafeERC20`, `ERC4626`, `IERC721Receiver`), EIP-20, EIP-721, EIP-165 and EIP-4626.
