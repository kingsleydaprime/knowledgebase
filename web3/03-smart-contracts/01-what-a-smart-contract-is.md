---
id: 612060d5-b9f7-4590-bf4b-75025c9109c5
---

# What a Smart Contract Is

**A smart contract is a program at an address on a blockchain, made of code plus storage, that anyone can call only through a paid transaction.**

## Before you start
<!-- bite: 01ceb319-9bd1-46aa-8296-f4a429b4ed42 -->

You should already be able to write a function in any language that takes money in, records who paid, and pays out again, and you should have met the machine underneath in [[web3/02-ethereum-and-the-evm/01-the-world-computer|the world computer]].

After this lesson you will be able to:

1. Point to the three parts of a deployed contract: its code, its storage and its address.
2. Name the four properties that make a contract unlike ordinary app code, and say what each one forces you to do.
3. Say what a contract genuinely cannot do, and name the usual workaround for each limit.
4. Sketch the first version of MamaTill, the till contract that grows through the Solidity subject.

## What a smart contract is
<!-- bite: 854f3503-5d58-453a-aea8-e29fe3cb0a01 -->

A normal app runs on a server somebody owns, and when the code is wrong that owner fixes it and nobody else sees the mistake. But what if the program had to live somewhere no single owner could quietly change it, and hold money while it waited? That is the situation a contract puts you in.

MamaTill is the running example for smart contracts in this vault. It is a stall till: a customer sends money in and gets a credit recorded under their address, and later withdraws part of that credit back to themselves. This lesson sketches it; the next two use it to explain tokens and upgrades without code; and the [[languages/15-solidity/00-introduction|Solidity]] subject writes it for real, measures where its values live, decides who may call what, and makes it announce what it did. Everything in this lesson is the reason those later rules exist.

## Think of it like this
<!-- bite: 05e69c3b-1c36-493e-8b69-f95b8f9abdda -->

Think of a till box bolted down in a market square, with a glass front. Anyone passing can see the coins inside, read the rules painted on the box, and put money in through the slot. The rules say whose coins are whose, and the box hands money back only when the rules allow it.

**Where the analogy stops working.** A real till box is one object in one place. A contract is copied to thousands of computers, every one of which runs it and agrees on the result, and unlike the box it has no back door: once the rules are deployed, nobody — not even the person who wrote them — can open the box and repaint them.

## Where we stopped
<!-- bite: 1edfd940-e0d5-42c2-9fce-0ae876e2d1e8 -->

You have no Solidity file yet, only the idea of a till from the lessons before this one. Step 1 creates a folder called `mama-till/` and puts a first sketch of the contract in it, so later lessons have something real to correct and extend.

## Terms used in this lesson
<!-- bite: d8d7fc91-f68a-4893-9ce5-a9af840754eb -->

1. **Smart contract**: A program deployed on a blockchain at its own address, holding its own storage and often money. In ordinary code the same job would be a class on a server nobody else can inspect.
2. **Address**: This is also known as an **account address**. It is the 20-byte name a deployed contract lives at, and other contracts and wallets call it there.
3. **Storage**: The contract's own persistent values, kept on chain. They survive between calls, which makes them readable by anyone and expensive to write.
4. **Bytecode**: The compiled form of the contract code. Bytecode is what actually sits at the address and runs when called — source code is only how humans write it.
5. **Immutable**: Unchangeable after deployment. The deployed bytecode cannot be patched, only replaced by a different contract at a different address.
6. **Deterministic**: Running the same call with the same inputs always gives the same result on every node. That agreement is what lets thousands of computers trust one outcome.
7. **Deploy**: To send the transaction that creates a contract at a fresh address. Deployment happens once, at the start of a contract's life.

## Step 1: Anatomy — code, storage and an address
<!-- bite: bc90b6e0-a5c2-4c02-95a4-7fe417d99c9e -->

Start `mama-till/` with a first sketch. It is a **fragment**: an idea sketch written to show the shape, not a checked program, and nothing in this lesson claims it ran anywhere.

```solidity
contract MamaTill {
    mapping(address => uint256) public balances;
    uint256 public totalCollected;

    function collect() external payable {
        balances[msg.sender] += msg.value;
        totalCollected += msg.value;
    }
}
```

The sketch already shows the three parts. The **code** is the `collect` function and everything compiled from it. The **storage** is the two declarations: `balances`, one credit per customer address, and `totalCollected`, the running sum. The **address** is where the deployed copy will live, and it is also where any money sent to `collect` ends up — the contract's balance sits alongside its storage, not inside a variable.

**Done when** you can point at one thing in the sketch for each of the three parts, and say where the money itself lives.

## Step 1: Anatomy — code, storage and an address: what it is not
<!-- bite: c9a151ee-9a3e-4ba2-a52c-2331f4736777 -->

What a contract is **not** follows from those three parts. It is not a server process waiting for requests, because nothing runs until a transaction calls it. It is not a legal contract, because nothing about deployment makes its outcome enforceable in court. And it is not a private database, because the storage in part two is readable by anyone who asks.

**Done when** you can give the one-line reason for each of the three negatives.

## Step 2: The name is wrong, and that matters
<!-- bite: d7a2e6a5-7070-40d8-9514-0d847a5687c1 -->

Szabo's 1994 term is unhelpful twice over:

- **Not smart.** It's a deterministic program with no intelligence, no discretion, and no ability to interpret intent.
- **Not a contract.** It's not a legal agreement. It doesn't bind anyone, isn't enforceable in court by virtue of being on-chain, and a court will happily rule against what the code did.

**"Code is law" was a slogan, and Ethereum abandoned it in practice within two years.** The 2016 hack of the DAO was resolved by hard-forking the chain to reverse the theft, precisely because the community would not accept the code's outcome as final. That fork is why Ethereum Classic exists. **The most-cited principle in the field was tested once and lost** → [[web3/04-smart-contract-security/08-case-studies|case studies]].

A better name is **"an autonomous agent with a bank account"**, or simply: a public API with money in it.

**Done when** you can say in one sentence each why the thing is neither smart nor a contract.

## Step 3: The four properties that change everything: immutable and public
<!-- bite: 2f7f01d6-7794-4e89-807e-76a325a53354 -->

**1. Immutable.** Deployed code cannot be changed. No patch, no rollback, no hotfix. If it ships with a bug, the bug is permanent and public. Upgrade patterns exist, but they add a *different* trust assumption — someone can change the code — and that's a trade, not a solution → [[web3/03-smart-contracts/03-upgradeability-and-proxies|proxies]].

**2. Public.** Bytecode is readable by anyone, most contracts publish verified source, and **storage is readable regardless of the `private` keyword.** `private` is a *compiler* visibility modifier, not encryption — the value sits in a storage slot anyone can read with one RPC call. Putting a secret in a `private` variable is one of the most common beginner mistakes, and it is fully exploitable.

For MamaTill that sentence is concrete: a customer's credit in `balances` is not a secret balance in a bank sense. Anyone can read it. The design must work anyway.

**Done when** you can explain what `private` hides (other Solidity code) and what it does not (the value itself).

## Step 3: The four properties that change everything: permissionless and paid-for
<!-- bite: 509db907-71f0-439c-a046-6315ec07e130 -->

**3. Permissionless and adversarial.** Every public function is callable by anyone, in any order, at any time, with any arguments, arbitrarily many times, possibly from another contract, possibly re-entering mid-execution. **There is no "users won't do that."** Someone will, automatically, within minutes, if there's money in it.

**4. Financially incentivised.** The value held is the bug bounty for finding your mistake. Ordinary bugs cost embarrassment; these cost the entire balance, irreversibly, to an anonymous party. **This is the property that makes smart contract engineering a distinct discipline** rather than just "programming with extra steps."

For MamaTill: a stranger may call `collect` with 1 unit of money a thousand times, or call a future withdraw with amounts chosen to probe the checks. The contract cannot assume calls arrive in the tidy order of the worked examples below — the examples are a single trace, not a promise.

**Done when** you can name a call order a stranger could choose that the happy-path trace never shows.

## Step 4: What contracts genuinely can't do
<!-- bite: 1af4a875-7aef-49cc-8edc-c749f441ea81 -->

Worth learning early, because a great deal of wasted effort comes from assuming otherwise:

| Can't | Because | Workaround |
|---|---|---|
| Run on a schedule | Nothing executes without a paid transaction | Keeper networks (Chainlink Automation, Gelato) |
| Read the internet | Determinism — nodes would get different answers | [[web3/06-building-dapps/06-oracles\|Oracles]] |
| Generate randomness | Same reason. `block.timestamp` and `blockhash` are **proposer-influenced** | Chainlink VRF, or commit-reveal |
| Keep a secret | Storage is public | Commit-reveal, or off-chain computation with proofs |
| Know the "real" time | `block.timestamp` is proposer-set, tolerable drift ~12s | Don't rely on precision below a minute |
| Loop over unbounded data | Block gas limit | Pagination, or a pull-based pattern |
| Call itself later | No async, no callbacks | Someone must send a transaction |

## Step 4: What contracts genuinely can't do: block.timestamp
<!-- bite: af644c5f-e774-4cec-962d-e64df4831f32 -->

**`block.timestamp` deserves a specific warning.** It is set by the block proposer, who has meaningful latitude within the limits other nodes accept. Using it as a randomness source is a known-exploitable pattern; using it for coarse deadlines ("after next Tuesday") is fine. Treat every value that arrives from the block itself — timestamp, block hash, your own address — as public and predictable, never as a secret or a fair coin.

**Done when** you can give one safe use of `block.timestamp` and one unsafe use, and say who influences it.

## Step 5: The lifecycle
<!-- bite: 5d0a87d5-c6ac-4762-80d7-67075668508c -->

A contract's life has four moves, and deployment is the one-way door between the second and third:

1. **Write** the source code.
2. **Compile** it to bytecode for the Ethereum Virtual Machine — EVM. Compiling is done by a toolchain on your own machine; no compiler ran for the sketch in this lesson.
3. **Deploy** with a transaction that has no recipient. The new address is derived from the deployer's address and account nonce (hashed, keeping the last 20 bytes), so it is predictable in advance — or, with `CREATE2`, chosen through a salt instead.
4. **Call forever.** Anyone may call the address at any time, and the code runs only then, paid for by the caller's transaction.

Predictable addresses are a feature to know about, not a surprise: other people can work out where a contract will live before it exists, and can send money to that address ahead of deployment.

## Step 6: How this changes how you write code
<!-- bite: a60fc5e7-fe1f-4a4f-8599-9e594473fccf -->

The practices that are *nice to have* elsewhere are **mandatory here**:

- **Checks-Effects-Interactions** as a reflex, not a preference → [[web3/04-smart-contract-security/02-reentrancy|reentrancy]]
- **Test the adversary, not the happy path.** Fuzzing and invariant testing are the default, not advanced techniques → [[languages/15-solidity/10-testing-and-tooling|testing]]
- **Minimise.** Every line is attack surface you cannot remove later. The best security property a contract can have is *not being there*.
- **Assume every external call is hostile**, including calls to contracts you wrote.
- **Get it audited before it holds real value**, and understand that an audit reduces risk rather than eliminating it → [[web3/04-smart-contract-security/07-the-audit-process|audits]]

**Done when** you can pick the one habit on this list that changes how `collect` should be written, and say why.

## Worked example 1: Ada collects, Ben collects, Ada withdraws
<!-- bite: e2ab11eb-9940-4eb6-9d16-27ce07c4369c -->

Amounts below are in wei, Ethereum's smallest unit, kept small so the arithmetic can be checked by hand. The trace is **modelled**: a simple record of credits updated one call at a time, standing in for the mapping. No chain was run.

Start: both credits are $0$, and `totalCollected` is $0$.

1. Ada calls `collect` with $250$: Ada's credit becomes $0 + 250 = 250$, and `totalCollected` becomes $0 + 250 = 250$.
2. Ben calls `collect` with $40$: Ben's credit becomes $0 + 40 = 40$, and `totalCollected` becomes $250 + 40 = 290$.
3. Ada withdraws $100$: Ada's credit becomes $250 - 100 = 150$.

After step 3: Ada holds $150$, Ben holds $40$, `totalCollected` is $290$, and the till holds $290 - 100 = 190$.

## Worked example 2: Ben empties his credit, then tries one too many
<!-- bite: f64e99cb-0772-47b1-909a-68aa792b0204 -->

Continue the same modelled trace:

1. Ben withdraws $40$: Ben's credit becomes $40 - 40 = 0$, and the till holds $190 - 40 = 150$.
2. Ben withdraws $1$ more: the guarded check compares the request against the credit, $1 > 0$ is true, so the call fails and **nothing changes**. Ada still holds $150$, Ben still holds $0$, and the till still holds $150$.

That second call is the whole design in miniature: a withdraw that is not checked against the caller's own credit would pay Ben money that is Ada's.

## Worked example 3: a stranger calls out of order
<!-- bite: acd0af7d-1966-4fd3-b337-eb69e91adca0 -->

Now a third address, Cy, who has never used the till, calls `collect` with $10$ between other people's calls, then Ada withdraws $150$ — all of her credit at once:

1. Cy collects $10$: Cy's credit becomes $0 + 10 = 10$, and `totalCollected` becomes $290 + 10 = 300$.
2. Ada withdraws $150$: Ada's credit becomes $150 - 150 = 0$.

Nothing in the rules cared that Cy was a stranger, or that Ada emptied her credit in one call. Callers arrive in any order and with any amount; the checks are the only thing standing between order and chaos.

## Worked example 4: money arrives with no credit recorded
<!-- bite: 0238ba22-fe38-4978-8b58-8fa480a77c95 -->

Suppose $7$ arrives at the till by a plain transfer that never calls `collect`. Modelled result: the till's balance rises by $7$, but no credit does, because no function recorded one.

Now the balance and the sum of credits disagree by exactly $7$. That gap is not a rounding error and it is not spent yet — it is stray money sitting in the contract. Lesson 04 returns to how stray money arrives, and why a contract must not assume its balance always equals the sum of its credits.

## Seeing a contract's anatomy
<!-- bite: e3279c01-bec5-4840-bd74-abc3dd02cdf3 -->

The lifecycle as one flow: source becomes bytecode in a toolchain, a deploy transaction with no recipient assigns the address, and from then on the code sits at that address running only when anyone calls it.

![A flow from writing MamaTill source, to compiling to bytecode in a toolchain, to a deploy transaction with no recipient that assigns an address, to the live contract of code plus storage plus balance at that address, to anyone calling it while it runs only when called and paid for](images/sol-contract-anatomy.svg)

## The Solidity in this lesson
<!-- bite: cd134c36-51b6-491f-bb95-68c4bd7491e6 -->

1. **`contract`**: Groups related storage and functions under one deployed unit with its own address. Everything MamaTill grows later sits inside this one declaration.
2. **`mapping(address => uint256)`**: One stored number per customer address. Asking about an address never seen before gives $0$, not an error — [[languages/15-solidity/02-solidity-fundamentals|Solidity Fundamentals]] makes that precise.
3. **`payable`**: Marks `collect` as allowed to receive money with the call. Without it, sending money to the function fails.
4. **`msg.sender` and `msg.value`**: The caller's address and the money attached to this call. Together they are how the till knows whose credit to increase, and by how much.

## Common pitfalls and traps
<!-- bite: e3d2ed2b-3e5b-4685-bf51-6cbcce6879a9 -->

1. **Assuming `private` keeps a secret.** It hides a value from other Solidity code only. The value sits in a readable storage slot.
2. **Assuming the code can be fixed later.** Deployment is one-way. A bug found afterwards is permanent public knowledge.
3. **Assuming callers behave.** Any address can call any public function, in any order, with any arguments, possibly through another contract.
4. **Assuming the contract wakes up by itself.** No schedule, no internet, no later callback. Something must pay for a transaction, every time.
5. **Using block values as randomness or secrets.** Timestamp and block hash are proposer-influenced and public.
6. **Equating the balance with the sum of credits.** Money can arrive without any function running, so the two can differ.

## Check your understanding
<!-- bite: aaed65b3-431d-4c8c-85c8-e48cf5668d3e -->

Try each one before you open the answer.

1. <!-- q: mcq id="3785a00b" -->
   Which three things make up a deployed smart contract?
   - [ ] Source code, a server and a database password
   - [x] Code, storage it controls, and an address it lives at
   - [ ] A legal agreement, a court order and a bank account

   <details><summary>Answer</summary>

   Code plus storage at an address. The bytecode runs at that address, the storage values persist there between calls, and money sent to the contract sits at the same address.

   </details>

2. <!-- q: exact id="b9202235" answer="immutable" accept="immutability|cannot be changed|unchanged" -->
   Deployed bytecode cannot be patched or rolled back. That property is called ___.

   <details><summary>Answer</summary>

   Immutable. The only way to change the rules is to deploy a different contract at a different address, which is why upgrade patterns trade one trust assumption for another.

   </details>

3. <!-- q: mcq id="a2407f1a" -->
   Why is `block.timestamp` a bad randomness source?
   - [x] The block proposer influences it, and everyone can predict it
   - [ ] It is measured in wei, which wraps around
   - [ ] It only changes once a day

   <details><summary>Answer</summary>

   The proposer sets it within the limits other nodes accept, so it is predictable and influenceable. Coarse deadlines are fine; fair coins are not.

   </details>

4. <!-- q: open id="ca772c28" -->
   A teammate stores an API key in a `private` variable and says it is safe because the variable is private. Explain, in two or three sentences, why it is not safe.

   <details><summary>Answer</summary>

   Model answer: `private` restricts other contract code, not readers. The value sits in a storage slot that anyone can read directly, and the bytecode is public, so the key must be treated as published the moment it is stored.

   </details>

5. <!-- q: gap id="c57e8fac" answers="transaction" -->
   A contract never runs on a timer. It runs only when someone pays for a ___ to call it.

   <details><summary>Answer</summary>

   Transaction. Every execution is paid for by a transaction from an account, which is also why a contract cannot read the internet or rely on callbacks to itself.

   </details>

6. <!-- q: open id="456cfb14" -->
   "Code is law" was tested by the 2016 DAO hack. What happened, and what does it prove about the slogan?

   <details><summary>Answer</summary>

   Model answer: the code allowed the theft, so the community hard-forked the chain to reverse it rather than accept the outcome. The slogan lost because people, not code, decide what the chain accepts when the two disagree.

   </details>

## Check your understanding: worked problems
<!-- bite: e9a59137-62f3-43da-9c7c-1338b4768a98 -->

1. <!-- q: exact id="b4fbb50b" answer="75" -->
   On an empty till, Ada collects $120$, then Ada collects $75$ more, then Ada withdraws $120$. Type Ada's remaining credit.

   <details><summary>Answer</summary>

   $75$. One change at a time: $0 + 120 = 120$; $120 + 75 = 195$; $195 - 120 = 75$.

   </details>

2. <!-- q: exact id="f9e53da4" answer="190" -->
   On an empty till, Ada collects $250$, Ben collects $40$, and Ada withdraws $100$. Type the modelled till balance — money collected minus money withdrawn, with no stray arrivals.

   <details><summary>Answer</summary>

   $190$. Collected: $250 + 40 = 290$. Withdrawn: $100$. Balance: $290 - 100 = 190$.

   </details>

3. <!-- q: open id="f81271fd" -->
   Ben's credit is $0$ and he calls withdraw with $1$. Predict, without running anything: does the call succeed, and what are all credits afterwards?

   <details><summary>Answer</summary>

   Model answer: it fails the credit check, because $1 > 0$, and a failed call changes nothing. Every credit stays exactly as it was — in worked example 2, Ada kept $150$ and Ben kept $0$.

   </details>

4. <!-- q: exact id="f7d83360" answer="3" -->
   Of these four candidate properties — immutable, public, permissionless, scheduled to run by itself — how many actually apply to a deployed contract? Type the count.

   <details><summary>Answer</summary>

   $3$. Immutable, public and permissionless all apply. Scheduled-to-run-by-itself does not: nothing executes without a paid transaction.

   </details>

## Practice — independent task
<!-- bite: 636ff888-4647-4dce-be44-783359b4f209 -->

1. Create the `mama-till/` folder and type the Step 1 sketch into `MamaTill.sol` in your own editor. Add one comment per part naming the code, the storage and where the money lives. Do not try to run it yet — no compiler is assumed in this lesson.
2. Under the sketch, add a comment block listing three things your till still cannot do (from the table in Step 4's section) and the workaround you would reach for first. Then write one sentence on what a stranger could call, in what order, that the worked examples never show.

**Done when** `MamaTill.sol` holds the sketch with its three parts labelled, and your comment block names three limits with workarounds plus one out-of-order call.

## Your project so far
<!-- bite: 335ddd4a-9d51-4367-aef8-b689d65c6741 -->

```text
mama-till/
└── MamaTill.sol    ← lesson 01: a sketch of collect with a balances mapping and a running total; written, not run
```

## Tradeoffs, limits and extensions
<!-- bite: 746b7529-6f8a-44e7-bd61-573b3ec31fae -->

**A smart contract is a public API, with no auth by default, that cannot be patched, holds money, and is called by adversaries who profit from your mistakes.** Every unusual practice in this course is a response to that sentence. Immutability buys trust that the rules will not quietly change, and the price is that mistakes cannot be quietly fixed either; the upgrade patterns of [[web3/03-smart-contracts/03-upgradeability-and-proxies|lesson 03]] sell some of that trust back for the ability to patch, and should be read as that trade, not as a free repair. If you internalise nothing else, internalise that the environment — not the language — is what makes this hard.

## Before moving on
<!-- bite: 263def93-a21d-41da-b64b-ed05563369bc -->

Code plus storage at a predictable address, readable by anyone, callable by anyone, and permanent once deployed: the sketch now has a reason for every rule a contract language puts on it. Before any language, two ideas every contract meets: the token standards it will hold and call, and how a contract that cannot change gets fixed anyway.

**Next:** [[web3/03-smart-contracts/02-token-standards|02 — Token Standards]]. What ERC-20 and its neighbours promise, and the four ways real tokens break the promise.

## Related
<!-- bite: da150cf2-6d53-4711-acf6-1e051ad21851 -->
- [[languages/15-solidity/02-solidity-fundamentals|Solidity fundamentals]] — the language
- [[web3/04-smart-contract-security/01-why-this-is-different|why security is different here]] — the fuller argument
- [[web3/02-ethereum-and-the-evm/01-the-world-computer|the world computer]] — the machine underneath
- [[concepts/01-best-practices/index|best practices]] — the general versions of these habits

## About this lesson
<!-- bite: 17380f0d-5ed4-4d11-8e5c-2c65b978246e -->

- **Written, not run:** no Solidity compiler was available on the authoring machine for this batch — `solc` and `forge` are not installed, and a bounded search found no offline solc-js copy in neighbouring projects. The MamaTill sketch is therefore presented as a fragment, and every amount traced is a modelled record updated by hand-checked addition and subtraction, not an EVM execution. Nothing here claims an output a chain produced.
- **Level:** Beginner. The definition, the four properties that make writing one unlike any other programming, and why the name is misleading.

*Source: [reference] — Aug 2026.*
