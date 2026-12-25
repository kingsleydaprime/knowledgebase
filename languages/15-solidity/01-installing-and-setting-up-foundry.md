---
id: 00050b97-da8d-4fbb-a886-dab7f862cc07
---

# Installing and Setting Up Foundry

**Setting up Foundry means installing its four tools, pinning the Solidity compiler version, and turning the `mama-till/` folder into a Foundry project that builds and passes a first test, so every later lesson builds and tests the same way on your machine.**

## Before you start
<!-- bite: a47d69fa-c509-42ff-b1e1-e4092badf96f -->

You should have the MamaTill sketch from [[web3/03-smart-contracts/01-what-a-smart-contract-is|What a Smart Contract Is]] saved as `mama-till/MamaTill.sol`, and [[languages/15-solidity/00-introduction|00 — Introduction to Solidity]] said what Solidity is for. You need a terminal and Git; [[git/index|Git]] covers Git if it is new to you.

After this lesson you will be able to:

1. Install Foundry on Windows, macOS or Linux, and check all four of its tools.
2. Record your Foundry and compiler versions, and say what the main 0.8 compiler releases added.
3. Turn `mama-till/` into a Foundry project, build it, and run a first passing test.
4. Convert between ether and wei, and read a version pragma.

## What Foundry is
<!-- bite: 6544f579-faa3-485a-ba36-eb3979f8128b -->

How do you compile a contract, test it and deploy it, when the machine it runs on is a whole blockchain? With a toolkit that brings a small blockchain to your laptop. **Foundry** is that toolkit: four command-line tools, written in Rust by Paradigm and first released in 2021, with a stable 1.0 since February 2025.

- **`forge`** builds, tests and deploys contracts.
- **`cast`** talks to a chain from the terminal: reads values, sends transactions, decodes data.
- **`anvil`** runs a local Ethereum node on your machine.
- **`chisel`** is a Solidity prompt for trying one line at a time.

Tests in Foundry are written in Solidity too, so one language covers the contract and its checks. `forge` also fetches the Solidity compiler, `solc`, in whatever version you pin.

## Think of it like this
<!-- bite: cfe8723e-b786-4c3e-92fa-f62680fd0415 -->

Think of a driving school yard. Before anyone takes a car onto Third Mainland Bridge, they practise in a closed yard with cones, a fake roundabout and an instructor who can reset the car at any moment. Mistakes there cost nothing.

Foundry is that yard for contracts. `anvil` and `forge test` give you a private chain where every test starts fresh, money is free and nothing is public.

**Where the analogy stops working.** A practice yard is gentler than the road. Foundry's chain runs the same EVM rules as the real one, so a contract that passes in the yard behaves the same on the chain. What the yard cannot give you is the real chain's attackers, real prices, and the other contracts you will call. Fork testing in [[languages/15-solidity/10-testing-and-tooling|lesson 10]] brings some of that in.

## Where we stopped
<!-- bite: 780de573-89c8-40a0-8b8a-0bdfad42fc0d -->

`mama-till/MamaTill.sol` holds the sketch from What a Smart Contract Is: a `balances` mapping, a running `totalCollected`, and a `collect` function, typed in your editor and never compiled. By the end of this lesson the same folder is a Foundry project: the sketch sits in `src/`, compiles, and passes a test in `test/`. Every later lesson changes these files.

## Terms used in this lesson
<!-- bite: 041906e6-bb97-41dc-9129-34cf27e121e2 -->

1. **foundryup**: Foundry's installer and updater. Running it again later updates all four tools.
2. **solc**: the Solidity compiler. It turns a `.sol` file into EVM bytecode; `forge` downloads the version you ask for.
3. **Pragma**: the `pragma solidity ^0.8.24;` line at the top of a file, which says which compiler versions may compile it.
4. **foundry.toml**: the project's settings file: where the source lives, which `solc` to use, and how to optimise.
5. **forge-std**: Foundry's standard test library. It gives tests a base contract, `Test`, and cheatcodes such as `vm.prank`.
6. **Wei**: the smallest unit of ether. One ether is $10^{18}$ wei, and contracts count money in wei.

## Step 1: Install Foundry
<!-- bite: 6a3edacc-0725-4430-ae8f-bf8b43e50df8 -->

**macOS and Linux.** Install `foundryup`, then run it:

```bash
curl -L https://foundry.paradigm.xyz | bash
# open a new terminal so foundryup is on your PATH, then:
foundryup
```

Linux needs `git` and `curl` first (`sudo apt install git curl` on Ubuntu, `sudo dnf install git curl` on Fedora). On macOS, if `anvil` later complains about `libusb`, run `brew install libusb`.

**Windows.** Use WSL, so the commands match every lesson. In PowerShell as administrator run `wsl --install`, restart, open **Ubuntu** from the Start menu, then follow the Linux steps inside it.

Check all four tools from a new terminal:

```bash
forge --version
cast --version
anvil --version
chisel --version
```

**Done when** all four commands print a version line.

## Step 2: Record your versions, and what each version brought
<!-- bite: f1a97a4f-075e-4051-8dd0-e1116437ff08 -->

Write down the `forge --version` line. Then the compiler: this subject pins `solc` 0.8.24, so every file starts `pragma solidity ^0.8.24;`. The caret means "0.8.24 or any later 0.8 release, but not 0.9".

| `solc` release | What it added that this subject uses |
|---|---|
| 0.8.0 (Dec 2020) | Arithmetic checked by default: overflow reverts instead of wrapping |
| 0.8.4 (Apr 2021) | Custom errors: `error NotOwner();` with `revert NotOwner();` |
| 0.8.20 (May 2023) | Default target Shanghai, with the `PUSH0` opcode; set `evm_version` for chains that lack it |
| 0.8.24 (Jan 2024) | Cancun: transient storage (`tstore`, `tload`) in inline assembly |
| 0.8.26 (May 2024) | `require(condition, CustomError())` (default pipeline from 0.8.27) |
| 0.8.28 (Oct 2024) | `transient` state variables |

**Done when** your `forge` version is written down and you can name the release that made overflow revert.

## Step 3: Set up your editor: VS Code
<!-- bite: bba3d2ea-4510-4b63-b031-eeef65f21ba7 -->

Install [VS Code](https://code.visualstudio.com/), then the **Solidity** extension by Nomic Foundation (search "Solidity Nomic"). It reads Foundry projects, including `foundry.toml` and its libraries. On Windows, also install the **WSL** extension, then run `code .` inside Ubuntu so VS Code opens the Linux folder.

A short tour once `mama-till/` is open (Step 4):

1. **Explorer** (left): `src/`, `test/`, `lib/` and `foundry.toml`.
2. **Red underlines**: the extension compiles as you type and marks errors in place.
3. **Hover** over a name to see its type; **F12** jumps to where it is declared, even inside `lib/forge-std`.
4. **Terminal** (`` Ctrl+` ``): opens in the project folder, where every `forge` command runs.

To format with Foundry's own formatter, set **Solidity: Formatter** to `forge` in the settings.

**Done when** VS Code has `mama-till/` open and its terminal prints `forge --version`.

## Step 4: Turn `mama-till/` into a Foundry project
<!-- bite: ab39ffec-17ed-4ef0-92b6-80cf77b4fa2f -->

Run these inside `mama-till/`. `--force` lets `forge init` use a folder that already has files in it:

```bash
cd mama-till
forge init --force
rm src/Counter.sol test/Counter.t.sol script/Counter.s.sol
mv MamaTill.sol src/MamaTill.sol
```

`forge init` sets up Git and fetches `forge-std` into `lib/`. If it stops asking who you are, run `git config --global user.name "Your Name"` and `git config --global user.email you@example.com`, then run it again.

Add two lines to the top of `src/MamaTill.sol`, above `contract MamaTill`:

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;
```

and pin the compiler in `foundry.toml`, under `[profile.default]`:

```toml
solc_version = "0.8.24"
```

Then build:

```bash
forge build
```

**Done when** `forge build` should end with `Compiler run successful`, and an `out/` folder appears.

## Step 5: Write and run your first test
<!-- bite: eecc1965-e76b-492b-a1ae-a2b3a21577c7 -->

Save this as `test/MamaTill.t.sol`:

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {Test} from "forge-std/Test.sol";
import {MamaTill} from "../src/MamaTill.sol";

contract MamaTillTest is Test {
    MamaTill till;

    function setUp() public {
        till = new MamaTill();                  // a fresh till before every test
    }

    function test_CollectAddsToTotal() public {
        address ada = makeAddr("ada");          // a named test address
        vm.deal(ada, 1 ether);                  // give Ada 1 ether
        vm.prank(ada);                          // the next call comes from Ada
        till.collect{value: 0.25 ether}();
        assertEq(till.totalCollected(), 0.25 ether);
        assertEq(till.balances(ada), 0.25 ether);
    }
}
```

Run it with `forge test`. `forge` finds every function whose name starts `test`, runs `setUp` before each one, and reports pass or fail.

**Done when** `forge test` should print `[PASS] test_CollectAddsToTotal()` and `1 passed; 0 failed`.

## Seeing the set-up
<!-- bite: 27f18fd2-bd39-4ad8-aeef-787dc7065a62 -->

![Setting up Foundry for the MamaTill project: foundryup installs forge, cast, anvil and chisel, forge init turns the mama-till folder into a project with src, test, lib and foundry.toml, forge build compiles src with the pinned solc, and forge test runs the test contract against a fresh local chain](images/sol-foundry-setup.svg)

## Worked example 1: ether to wei in the first test
<!-- bite: 841a5c02-df9e-4929-aa5d-507767f7943f -->

The test sends `0.25 ether`. What number does the contract actually store?

**Formula:** $\text{wei} = \text{ether} \times 10^{18}$

**Known:** ether $= 0.25$. **Unknown:** wei $= ?$

1. $\text{wei} = 0.25 \times 10^{18}$
2. $\text{wei} = 2.5 \times 10^{17}$
3. $\text{wei} = 250{,}000{,}000{,}000{,}000{,}000$

So `totalCollected` holds $250{,}000{,}000{,}000{,}000{,}000$, and `0.25 ether` in the code is only a readable way to write it. Ada started with $1$ ether, so she keeps $10^{18} - 2.5 \times 10^{17} = 7.5 \times 10^{17}$ wei, which is $0.75$ ether. Local tests charge no gas price by default, so nothing else comes off.

## Worked example 2: which compilers may build the file?
<!-- bite: 10199f90-1975-4240-b285-7df06bab2aed -->

The file says `pragma solidity ^0.8.24;`. Which of `0.8.20`, `0.8.24`, `0.8.28` and `0.9.0` may compile it?

**Rule:** `^0.8.24` allows any version $\ge 0.8.24$ and $< 0.9.0$.

1. `0.8.20`: $0.8.20 < 0.8.24$, too old. **No.**
2. `0.8.24`: equal to the lower bound. **Yes.**
3. `0.8.28`: $\ge 0.8.24$ and $< 0.9.0$. **Yes.**
4. `0.9.0`: not below $0.9.0$. **No.**

Two versions qualify. Pinning `solc_version = "0.8.24"` in `foundry.toml` picks one of them, so everyone who builds the project gets the same bytecode.

## Worked example 3: the test, call by call
<!-- bite: 31530210-8dbb-48db-919a-2f94131ad449 -->

Read `test_CollectAddsToTotal` one line at a time, and say what each changes.

1. `makeAddr("ada")`: a fixed test address with the label `ada`, so traces print a name instead of hex.
2. `vm.deal(ada, 1 ether)`: Ada's balance is set to $10^{18}$ wei. Nothing is mined or transferred.
3. `vm.prank(ada)`: the **next call only** has `msg.sender` set to Ada.
4. `till.collect{value: 0.25 ether}()`: the till's `balances[ada]` and `totalCollected` both grow by $2.5 \times 10^{17}$ wei.
5. Both `assertEq` lines compare against `0.25 ether`, so both pass.

Leave out step 3 and the payment comes from the test contract itself, so `balances(ada)` stays $0$ and the second `assertEq` fails. That is how a test tells you who called.

## The Foundry in this lesson
<!-- bite: 99f75ae6-25ed-4b40-a365-5b90479a20e2 -->

1. **`foundryup`** installs and updates `forge`, `cast`, `anvil` and `chisel`.
2. **`forge init --force`** turns an existing folder into a project: `src/`, `test/`, `script/`, `lib/forge-std` and `foundry.toml`.
3. **`pragma solidity ^0.8.24;`** plus **`solc_version`** in `foundry.toml`: the range a file accepts, and the one version the project uses.
4. **`forge build`** compiles; **`forge test`** runs every `test…` function, with `setUp` first.
5. **Cheatcodes** from `forge-std`: `vm.deal` sets a balance, `vm.prank` sets the next caller, `makeAddr` makes a labelled address.

## Common pitfalls and traps
<!-- bite: afd6b1a9-cd74-44e5-a923-cc773e436dee -->

1. **Running `forge` in the wrong folder.** It looks for `foundry.toml` in the current folder; outside the project it fails or builds nothing.
2. **Leaving the `Counter` files in.** They build and pass, so a green run can hide that your own test never ran.
3. **Writing `ether` amounts as plain numbers.** `collect{value: 1}()` sends 1 wei, not 1 ether.
4. **Expecting `vm.prank` to last.** It sets the caller for one call only; `vm.startPrank` and `vm.stopPrank` cover a stretch.
5. **Leaving the compiler unpinned.** Different machines then pick different `solc` versions, and the bytecode differs.

## Check your understanding
<!-- bite: b2056e47-cc1c-4fbc-9acd-91859ec99dea -->

Try each one before you open the answer.

1. <!-- q: mcq id="c2f81d4e" -->
   Which Foundry tool runs a local Ethereum node on your machine?
   - [ ] `forge`
   - [ ] `cast`
   - [x] `anvil`
   - [ ] `chisel`

   <details><summary>Answer</summary>

   `anvil`. `forge` builds and tests, `cast` talks to a chain from the terminal, and `chisel` is a Solidity prompt.

   </details>

2. <!-- q: gap id="7e05b3a9" answers="setUp" -->
   Before each test function runs, `forge test` runs the function named ___.

   <details><summary>Answer</summary>

   `setUp`. It runs before every test, so each test starts with a fresh `MamaTill`.

   </details>

3. <!-- q: mcq id="58d9c4f1" -->
   A test calls `vm.prank(ada)` once and then makes two calls to the till. Who is `msg.sender` for the second call?
   - [ ] Ada, because the prank lasts until the test ends
   - [x] The test contract, because `vm.prank` covers the next call only
   - [ ] Nobody: the second call reverts

   <details><summary>Answer</summary>

   The test contract. `vm.prank` sets the caller for exactly one call; use `vm.startPrank` and `vm.stopPrank` for several.

   </details>

4. <!-- q: open id="a6e3f0b8" -->
   Why does this subject pin `solc_version` in `foundry.toml` when every file already has a pragma?

   <details><summary>Answer</summary>

   Model answer: the pragma only gives a range, such as 0.8.24 up to but not including 0.9.0, so different machines could pick different compilers inside it and produce different bytecode. Pinning one version makes every build the same.

   </details>

## Check your understanding: worked problems
<!-- bite: d8fda5c2-167f-45c2-ba9e-8d03082fdecf -->

1. <!-- q: exact id="3b7d92e5" answer="1500000000000000000" accept="1.5e18" -->
   A test sends `1.5 ether`. Type the amount in wei, as a whole number.

   <details><summary>Answer</summary>

   $1{,}500{,}000{,}000{,}000{,}000{,}000$. $\text{wei} = 1.5 \times 10^{18}$.

   </details>

2. <!-- q: exact id="e9a40c6d" answer="0.6" -->
   Ada is given $2$ ether with `vm.deal`, then pays the till `1.4 ether`. Local tests charge no gas price. Type how much ether she has left.

   <details><summary>Answer</summary>

   $0.6$. $2 - 1.4 = 0.6$ ether, which is $6 \times 10^{17}$ wei.

   </details>

3. <!-- q: mcq id="0f6c18a7" -->
   A file says `pragma solidity ^0.8.20;`. Which compiler may NOT build it?
   - [ ] 0.8.20
   - [ ] 0.8.26
   - [x] 0.9.0

   <details><summary>Answer</summary>

   0.9.0. The caret allows $\ge 0.8.20$ and $< 0.9.0$, so 0.8.20 and 0.8.26 qualify and 0.9.0 does not.

   </details>

## Practice — independent task
<!-- bite: 82bbdbe6-a248-4144-ad69-f425e16e4b9a -->

1. Add a second test, `test_TwoCustomersAddUp`, in which Ada pays `0.25 ether` and Bayo pays `0.5 ether`. Before running it, write the `totalCollected` you expect in wei in a comment. Then run `forge test`.
2. Open `chisel`, type `uint256 x = 0.25 ether;` and then `x`, and check the value against worked example 1. Type `!quit` to leave.

**Done when** both tests pass, your comment matches $750{,}000{,}000{,}000{,}000{,}000$ wei, and `chisel` showed the same number as worked example 1.

## Your project so far
<!-- bite: 310134ff-7857-4d27-ac6a-112e0d655725 -->

```text
mama-till/
├── foundry.toml          ← lesson 01: solc_version pinned to 0.8.24
├── lib/forge-std/        ← lesson 01: fetched by forge init
├── src/MamaTill.sol      ← lesson 01: the sketch, with SPDX and pragma lines; builds
└── test/MamaTill.t.sol   ← lesson 01: test_CollectAddsToTotal; passes
```

Later lessons show each file by name; they all live in this project. Contracts go in `src/`, tests in `test/`.

## Tradeoffs, limits and extensions
<!-- bite: fb539aca-9c2d-4257-beda-68e4820ba570 -->

Foundry keeps the whole project in one language, runs fast, and makes fuzz testing a one-line change, which is why this subject uses it. Hardhat, the main alternative, writes tests in TypeScript and suits teams whose deployment scripts are already TypeScript; the two can share one repository ([[web3/frameworks/solidity/index|Solidity toolchain]] compares them). A local chain tells you what your code does, not what the real chain's other contracts and attackers will do; [[languages/15-solidity/10-testing-and-tooling|lesson 10]] adds fuzzing and fork tests for that.

## Before moving on
<!-- bite: 17e6d821-fb7f-45a6-82cc-1e916b667802 -->

Done when Foundry is installed with all four tools, your versions are written down, `forge build` compiles the sketch and `forge test` passes your tests.

**Next:** [[languages/15-solidity/02-solidity-fundamentals|02 — Solidity Fundamentals]]. The sketch builds but says nothing about who owns the till or what can go wrong; [[languages/15-solidity/02-solidity-fundamentals|lesson 02]] turns it into a complete first version with types, errors and an owner.

## Related
<!-- bite: a1bca6d3-5b4b-4ded-b5b6-ec1c278b62f9 -->

- [[languages/15-solidity/00-introduction|00 — Introduction to Solidity]]: the route through this subject.
- [[web3/frameworks/solidity/index|Solidity toolchain]]: Foundry's other commands, Hardhat, OpenZeppelin and the scanners.
- [[languages/15-solidity/10-testing-and-tooling|10 — Testing and Tooling]]: fuzz, invariant and fork tests in Foundry.

## About this lesson
<!-- bite: 20a25ca9-4d19-4357-859b-1f41513c545e -->

- **Not run yet:** neither Foundry nor `solc` is installed on the authoring machine, so the install commands, the build and the test are written, not run. The outputs given (`Compiler run successful`, `[PASS] …`) are what Foundry prints for these steps according to its documentation; the wei arithmetic is asserted in `scripts/diagrams/solidity_course.py`.
- **Level:** Beginner. **Sources:** the Foundry book (installation, `forge init`, cheatcodes), the Solidity release notes for the version table, and the Nomic Foundation Solidity extension's documentation.
