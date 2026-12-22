---
id: 7914f9f3-ff9d-41f8-8710-586a2b17d1c2
---

# Token Standards

**A token standard is an agreed list of functions and events a token contract must expose, so wallets and exchanges can work with it without special code.**

## Before you start
<!-- bite: f93bfdd6-db46-4af4-8d77-e725c9348661 -->

You should have [[web3/03-smart-contracts/01-what-a-smart-contract-is|01 — What a Smart Contract Is]], with MamaTill as a till that holds money by its own rules, and the token shapes from [[web3/01-foundations/07-tokens-coins-and-nfts|foundations/07 — Tokens, Coins and NFTs]] behind it. No contract language is needed: this lesson is about what the standards promise and how real tokens behave, whatever language a contract is written in.

After this lesson you will be able to:

1. Name the four ways widely used tokens break the ERC-20 spec, and the integration failure each one causes.
2. Say why a deposit must credit the measured balance change, never the amount the sender claims.
3. Explain the NFT receiver callback and the whole-collection approval as security surfaces, not conveniences.
4. State the ERC-4626 rounding directions, and why an unseeded vault is exploitable.

## What a token standard is
<!-- bite: 1f0d0e7b-c4f0-4f42-84be-4e76e33bbc6e -->

A new token can appear in a wallet the day it is made, with no special code on the wallet's side. How? The wallet already speaks a fixed list of functions and messages, and the new contract merely exposes them. An ERC is **a function signature list plus expected events**. There is no registry, no certification and no enforcement: a contract *is* an ERC-20 because it exposes those functions and emits those events, and wallets and exchanges recognise it on that basis.

**So "it implements ERC-20" is a claim about function signatures, not about behaviour.** A token can be almost-compliant, and almost is where the bugs live. Real tokens return nothing, take fees, rebase, freeze accounts and call you back mid-transfer, and roughly half the DeFi exploit surface is integrations that assumed otherwise. MamaTill's customers hold till shares, fungible claims on the till's takings, and the till will accept deposits of them; everything below is about what happens between a deposit being sent and MamaTill believing it arrived. Four widely used tokens break ERC-20 in four different directions, one per Step 1 bite.

## Think of it like this
<!-- bite: 11cf85a0-dd37-441b-8558-8acce8ac1091 -->

Think of a standard plug socket. Any appliance with the right pins fits any socket in the world, so a traveller can charge a phone anywhere without carrying a bag of adapters. The socket promises a shape, and the shape is all it promises.

**Where the analogy stops working.** A socket cannot quietly take a cut of the electricity, change its voltage overnight, freeze one traveller's account, or call the appliance back mid-charge to ask it for more. Real tokens do every one of those. Fitting the pins, matching the signatures, says nothing about behaviour, and behaviour is where integrations lose money.

## Terms used in this lesson
<!-- bite: 8d88c95f-3740-4c6b-95c0-926fddb34a1f -->

1. **Token standard (ERC)**: A numbered interface of function signatures and events. A contract conforms by exposing them; nothing certifies it, and conformance says nothing about behaviour.
2. **Measured delta**: The change in the receiving contract's own balance across a transfer, read before and after. The only safe amount to credit.
3. **Fee-on-transfer**: A token that keeps a cut of every transfer, so the recipient receives less than was sent. Crediting the sent amount overstates every such deposit.
4. **Rebasing**: A token whose balances change without any transfer or event, by a supply adjustment applied to all holders at once. Cached absolute balances silently desynchronise.
5. **Approval race**: Changing a non-zero allowance to another non-zero value lets the spender front-run and spend both amounts. The defence is approving to zero first.
6. **Vault share**: A deposit receipt from a tokenised vault under ERC-4626: assets in, shares out, shares redeemable for a share of the assets plus yield. Share price is a ratio, so rounding direction decides who keeps the dust.

## Step 1: ERC-20, break 1: no return value
<!-- bite: 6e7e2ae2-7b16-4775-b70b-e80fef1f7fdd -->

ERC-20 is the fungible-token interface: transfers, approvals and balance reads under fixed function names, with `Transfer` and `Approval` events every wallet watches for.

**1. No return value.** The spec says `transfer` returns a true/false answer. **USDT and BNB return nothing.** A caller that insists on reading an answer fails when there is none, so naive integrations simply cannot transfer USDT. This is the single most common integration bug in DeFi, and it fails closed: annoying, not exploitable, which is why it survived so long. The fix is a wrapper that checks the call succeeded and accepts either an answer of true or no answer at all.

**Done when** you can say why insisting on an answer from a silent transfer fails, and why the failure is merely annoying rather than dangerous.

## Step 1: ERC-20, break 2: fee on transfer
<!-- bite: ce9c7495-95eb-429d-a8cd-5514952c5e91 -->

**2. Fee-on-transfer.** Some tokens take a cut in `transfer`, so the recipient receives less than was sent. Any contract that assumes its balance grew by the sent amount is wrong.

**The defence is to measure:** read your own balance, receive the transfer, read your balance again, and credit the difference. A customer sends $250$ with a fee of $25$: the measured difference is $225$, and $225$ is what the till may credit. Crediting $250$ gives $25$ of credit backed by nothing, on every deposit, forever. The [[languages/15-solidity/07-token-standards-in-solidity|Solidity lesson]] writes this as three lines of code.

**Done when** you can describe the measured-delta deposit in three steps and say which number gets credited.

## Step 1: ERC-20, break 3: rebasing
<!-- bite: fc5d7023-f461-4c1e-b2aa-9603b11cd9d3 -->

**3. Rebasing.** Balances change without a `Transfer` event; stETH and AMPL are the standard examples. Any contract caching a balance, or accounting in absolute rather than proportional terms, silently desynchronises: its books say one thing, holders actually have another, and no event announces the gap. There is no wrapper fix for this one; the defence is accounting in shares of a total rather than in cached absolutes, or refusing rebasing assets altogether. Worked example 2 traces a balance moving with nobody notified.

**Done when** you can say why a cached absolute balance cannot survive a rebase, and what accounting shape replaces it.

## Step 1: ERC-20, break 4: the approve race
<!-- bite: fc9d3517-3db7-4d93-8597-1be7f6d356dc -->

**4. The approve race (and USDT's response).** Changing a non-zero allowance to another non-zero value lets the spender front-run and spend both. **USDT refuses** to set a non-zero allowance while one is outstanding, so integrations must approve to zero first, then to the new amount.

These four breaks are why every serious contract library ships a **safe wrapper** for token calls: it tolerates missing answers, fails loudly on real failure, and zeroes an allowance before replacing it. Use one for every external token interaction, without exception. Others worth knowing: tokens with blocklists (USDC and USDT can freeze addresses), tokens with more than $18$ or fewer than $6$ decimals, and ERC-777's transfer hooks, which re-introduce reentrancy into what everyone assumes is a safe operation; the imBTC/Uniswap V1 exploit of April 2020 was exactly this.

**Done when** you can narrate the front-run that spends both allowances, and say what the wrapper does about it.

## Step 2: ERC-721, NFTs, and their two hazards
<!-- bite: 8bafe061-e081-446f-ae94-3f4f124c9d4b -->

ERC-721 gives each token id one owner: `ownerOf(tokenId)`, `safeTransferFrom(from, to, tokenId)`, `approve(to, tokenId)`, `setApprovalForAll(operator, approved)` and `tokenURI(tokenId)`. Identity per token, not quantity. Two of these are security surfaces:

- **`safeTransferFrom` calls `onERC721Received` on the recipient if it is a contract**, to stop tokens being sent to contracts that cannot handle them. It is also **a reentrancy vector**: the recipient gets control mid-transfer, before your function has finished. Several NFT mints were exploited by re-entering through this callback to bypass a per-wallet limit. **Guard it, and apply Checks-Effects-Interactions** → [[web3/04-smart-contract-security/02-reentrancy|reentrancy]].
- **`setApprovalForAll` grants control over your entire collection**, to one operator, indefinitely. Marketplace phishing overwhelmingly targets this signature rather than single approvals, because one signature takes everything.

**Done when** you can state both hazards, mid-transfer control and blanket control, and the guard each one demands.

## Step 3: ERC-1155, multi-token
<!-- bite: ae412cfb-31ec-4fb2-86a4-90f55229cdb9 -->

One contract, many token ids, each fungible or not. Balances are read per account and id, `balanceOf(account, id)`, and `safeBatchTransferFrom` moves a list of ids and amounts in one call.

**Batching is the point:** transferring $50$ game items costs far less than $50$ ERC-721 transfers. It is the standard for games and editioned collectibles. It has the same receiver callback, `onERC1155Received`, and the same reentrancy consideration: the recipient is called back mid-batch, so the guard from Step 2 travels with it.

**Done when** you can say what one ERC-1155 contract replaces, and which Step 2 hazard it inherits.

## Step 4: ERC-4626, tokenised vaults
<!-- bite: 135cec13-dcad-4497-9e90-1d420ea98932 -->

A standard interface for deposit an asset, receive shares that accrue yield: `deposit(assets, receiver)` returns shares, `redeem(shares, owner, receiver)` returns assets, and `convertToShares` and `totalAssets` read the price.

It exists because every yield protocol had reimplemented share accounting, and **many had done it wrong in the same way**: the **inflation or donation attack**, where the first depositor donates assets directly to an empty vault to skew the share price and steal later depositors' funds through rounding.

**The standard doesn't fix that by itself.** The mitigations are seeding the vault with a small deposit at deployment, or a **virtual shares and assets** offset in the share maths. A vault doing neither is exploitable, and this has happened repeatedly in production → [[web3/04-smart-contract-security/04-arithmetic-and-rounding|rounding]].

**Done when** you can narrate the donation attack in three steps, and name both mitigations.

## Step 4: ERC-4626, rounding direction
<!-- bite: 60821781-fd03-4485-b0dd-b333e72e2106 -->

**Rounding direction is set by the standard**: deposits round shares *down*, withdrawals round assets *down*. **Always round in the protocol's favour.** Every "off by one wei" exploit is a rounding direction chosen in the user's favour, compounded a million times. Worked example 3 computes both directions on small numbers.

**Done when** you can state both directions without looking, and why the protocol, never the caller, keeps the dust.

## Step 5: Others worth knowing
<!-- bite: 4402e8c1-7bc0-4ef3-98df-cb535241fbcc -->

- **ERC-2612 `permit`**: approve by signature. Removes the separate approval transaction, and is why one-click swaps are possible. It uses [[web3/06-building-dapps/02-wallets-and-connection|EIP-712 typed signatures]].
- **ERC-2981**: a royalty *info* interface. Advisory only; marketplaces choose whether to honour it, and most stopped.
- **ERC-165**: interface detection, `supportsInterface(interfaceId)`. How a contract asks another what it implements.

**Done when** you can say what each of the three adds, and which one is advisory only.

## Seeing the interface and its breaks
<!-- bite: 902473ff-920a-477a-8cb0-1adc78f5ae97 -->

One interface, four breaks, one answer, modelled as dict traces, with the measured deposit numbers from break 2.

![ERC-20 interface and its four spec breaks modelled in Python for this lesson: no return value, a fee taken in transfer leaving 225 received from 250 sent, balances rebasing from 1000 to 1100 without an event, and the approve race spending 100 then 100 again, each answered by SafeERC20 with measured deltas](images/sol-token-breaks.svg)

## Worked example 1: spending both allowances
<!-- bite: fed31423-7a10-4f96-b2e6-3bfba95f274e -->

Modelled trace of break 4, one step at a time:

1. Allowance stands at $100$. The owner signs a change to a new allowance of $100$ for the same spender.
2. A watcher front-runs the change and spends the standing $100$ first. The change now lands, setting a fresh $100$.
3. The spender spends that too: $100 + 100 = 200$ taken against an owner who only ever intended to allow $100$ at a time.

Against USDT the second step fails instead: approving a non-zero amount while $100$ stands is refused, so the owner must approve $0$ first, which is exactly what the safe wrapper does under the hood.

## Worked example 2: a balance that moved silently
<!-- bite: 54b3c284-7970-49d3-a0d5-74436d35e20e -->

Modelled trace of break 3:

1. A holder's cached balance in an integrating contract reads $1000$. No event is pending; nothing has happened yet.
2. The token rebases upward by a tenth. The holder's true balance is now $1000 + 100 = 1100$; the integrating contract's books still say $1000$, and its event list for the change is empty.
3. Anything priced off the cached $1000$, such as collateral value, share counts or payout weights, is wrong by the full gap of $100$ until some other path refreshes it.

No transfer failed and no rule was broken by the token. The integrator's assumption, that balances only move by transfers it can see, was the bug.

## Worked example 3: rounding in the protocol's favour
<!-- bite: ba7a67e4-f3a9-479e-88ae-a7e80baed49c -->

Modelled vault arithmetic, computed in the diagram script. Vault holdings: $3$ assets against $2$ shares outstanding.

**Formula:** $\text{shares} = \dfrac{\text{assets in} \times \text{total shares}}{\text{total assets}}$, rounded down.

1. Deposit $2$ assets: $\text{shares} = \dfrac{2 \times 2}{3} = \dfrac{4}{3} = 1.33\ldots$, rounded down: $1$ share issued.
2. Redeem $1$ share against the same $3$ assets and $2$ shares: $\text{assets} = \dfrac{1 \times 3}{2} = 1.5$, rounded down: $1$ asset returned.
3. The dust, $0.33$ of a share and $0.5$ of an asset, stays in the vault at every step. Reverse either direction and the dust leaks to the caller instead, once per call, forever.

## Common pitfalls and traps
<!-- bite: 8e9523f6-b33f-4bc0-848e-ac76b92e58a7 -->

1. **Assuming the sent amount arrived.** Fee-on-transfer tokens make the till credit money it never received.
2. **Insisting on an answer the token never sends.** USDT's `transfer` returns nothing; naive calls fail and the integration simply cannot move the token.
3. **Caching absolute balances of a rebasing token.** The book and the holding part company with no event to warn you.
4. **Approving over a standing allowance.** Front-running spends both amounts; approve zero first.
5. **Leaving the receiver callback unguarded.** Mid-transfer control is reentrancy with a polite name.
6. **Treating `setApprovalForAll` as routine.** One signature, whole collection, indefinitely: phishing targets exactly this.
7. **Shipping an unseeded vault with friendly rounding.** The donation attack and dust leaks are both one default away.

## Check your understanding
<!-- bite: 2cee4211-2526-4fad-a366-efc7e2ed8279 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4be1d0a7" -->
   What makes a contract an ERC-20 token?
   - [ ] A certificate from the Ethereum Foundation
   - [x] Exposing the ERC-20 functions and events; nothing checks its behaviour
   - [ ] Passing an audit listed in a public registry

   <details><summary>Answer</summary>

   Exposing the functions and events. There is no registry or certification, which is why a token can match every signature and still take fees, rebase or return nothing.

   </details>

2. <!-- q: mcq id="1488aed1" -->
   Which ERC-4626 direction keeps the dust inside the protocol on withdrawal?
   - [ ] Round assets up in the withdrawer's favour
   - [x] Round assets down: the protocol keeps the remainder
   - [ ] Round either way; the amounts are too small to matter

   <details><summary>Answer</summary>

   Down. Deposits round shares down and withdrawals round assets down; both directions favour the vault, and the reverse leaks value on every call.

   </details>

3. <!-- q: open id="f8d00bcd" -->
   Why does marketplace phishing target `setApprovalForAll` rather than per-token `approve`?

   <details><summary>Answer</summary>

   Model answer: one blanket approval hands an operator the whole collection indefinitely, present and future tokens included. Per-token approval would need a fresh signature per asset, so a single phished signature takes everything under the blanket form.

   </details>

4. <!-- q: open id="877545d0" -->
   A token freezes a customer's address after MamaTill has credited them. Name the design consequence this forces on integrations, beyond the four breaks.

   <details><summary>Answer</summary>

   Model answer: credited balances can become unmovable through no fault of the till, so integrations must treat token behaviour as adversarial and keep accounting that survives per-account freezes. Measured deltas on the way in do not help on the way out, which is why token choice itself is a risk decision.

   </details>

## Check your understanding: worked problems
<!-- bite: 96f25f83-6603-4114-b04f-f17c254597cd -->

1. <!-- q: exact id="5e617e11" answer="360" -->
   A deposit sends $400$ of a token charging a $40$ fee. Type the measured amount received.

   <details><summary>Answer</summary>

   $360$. $400 - 40 = 360$: credit the delta, not the sent $400$.

   </details>

2. <!-- q: exact id="cfc99a46" answer="100" -->
   A spender holds a standing allowance of $50$. The owner changes it to a further $50$, and the spender front-runs and spends both. Type the total spent.

   <details><summary>Answer</summary>

   $100$. $50 + 50 = 100$: double the amount the owner intended to have outstanding at once.

   </details>

3. <!-- q: exact id="3c2625a5" answer="550" -->
   A rebasing balance stands at $500$ in an integrator's cache. The token rebases every holder up by a tenth, with no event. Type the holder's true balance afterwards.

   <details><summary>Answer</summary>

   $550$. $500 + 50 = 550$, while the cache still reads $500$: the gap is the desync.

   </details>

4. <!-- q: exact id="2b288400" answer="2" -->
   A vault holds $6$ assets against $4$ shares. A deposit of $4$ assets mints shares at fair value rounded down: shares $= (4 \times 4) / 6$ with whole-number division. Type the shares minted.

   <details><summary>Answer</summary>

   $2$. $4 \times 4 = 16$; $16 / 6 = 2$ remainder $4$; rounded down, $2$ shares, and the remainder stays in the vault.

   </details>

## Practice — independent task
<!-- bite: c8fa75b3-33a9-439a-ae37-8eb3380a98b1 -->

1. Open USDT's contract on a block explorer (Etherscan, "Contract" tab). Find its `transfer` and `approve` functions and write down: does `transfer` return a value, does `approve` refuse a change while an allowance stands, and is there a blocklist? Then write which of the four breaks an integration with USDT must handle.
2. List the three interfaces from Steps 2 to 4 as one-line specs, saying what a holder gains and what a caller must guard, and mark which Step 2 hazard each one carries or drops.

**Done when** your USDT note answers all three questions with the function you read it from, and the ERC-4626 line states both rounding directions.

## Tradeoffs, limits and extensions
<!-- bite: 8852bd30-39d8-485d-81aa-686133825c6d -->

**"It implements ERC-20" is a claim about function signatures, not about behaviour.** Every safe integration measures actual balance changes, uses a safe wrapper for token calls, and treats an incoming token contract as adversarial code. The limits are real: no wrapper fixes rebasing books, only share-of-total accounting or refusal does; no interface check proves behaviour, only testing against the real token on a copy of the chain shows it; and blanket approvals and receiver callbacks remain surfaces to guard per integration. Measure, wrap, and distrust the token you cannot see inside. Writing all of this in a contract language is the applied half: [[languages/15-solidity/07-token-standards-in-solidity|Token Standards in Solidity]].

## Before moving on
<!-- bite: 2d7f4c03-e544-4232-8209-5e68ae8722bc -->

You can now say what a token standard promises and what it does not, and the neighbouring standards (unique tokens, multi-tokens, vaults) are mapped with their hazards named. MamaTill itself is still a single deployment that can never change. The next question is how to fix deployed logic when a bug appears in code that cannot change.

**Next:** [[web3/03-smart-contracts/03-upgradeability-and-proxies|03 — Upgradeability and Proxies]]. Delegated calls, append-only storage, and why the upgrade key becomes the whole security story.

## Related
<!-- bite: 22472269-64ff-48b4-9a48-b71347f865c3 -->
- [[web3/01-foundations/07-tokens-coins-and-nfts|tokens, coins and NFTs]]: what a token is
- [[languages/15-solidity/07-token-standards-in-solidity|Token Standards in Solidity]]: the same standards written in Solidity
- [[web3/04-smart-contract-security/02-reentrancy|reentrancy]]: the callbacks above
- [[web3/07-the-application-layer/01-defi-primitives|DeFi primitives]]: what gets built on these
- [[build-your-own-shit/16-your-own-token-and-wallet|build your own token and wallet]]

## About this lesson
<!-- bite: f5724275-8b12-453b-8d55-1959fd7fda51 -->

- **Traces modelled, not run:** the four spec-break traces and the vault rounding were modelled as Python dicts and whole-number arithmetic in `scripts/diagrams/solidity_course.py`, and asserted there. No contract was deployed.
- **Level:** Intermediate. ERC-20, 721, 1155 and 4626, the non-compliant tokens that break integrations, and the defences, without code.

*Source: EIP-20, EIP-721, EIP-1155, EIP-4626 and published exploit post-mortems. Aug 2026.*
