---
id: f3328dda-f284-444f-bc69-0f62c75e5b6b
---

# Installing and Setting Up MATLAB

**Setting up MATLAB means getting MATLAB (installed with a licence, or in the browser as MATLAB Online) or its free stand-in GNU Octave, recording the version, learning the five places on its desktop, and running a first saved script from an `mtable/` folder.**

## Before you start
<!-- bite: bc2a549e-44fc-48da-a6aa-3e35fbc0626a -->

[[languages/11-matlab/00-introduction|00 — Introduction to MATLAB]] said what MATLAB is for and what to have ready. No MATLAB is assumed yet: step 1 checks what you already have access to before anything gets installed.

After this lesson you will be able to:

1. Get MATLAB through a licence or MATLAB Online, or install GNU Octave, on Windows, macOS or Linux, and record the version.
2. Name the $5$ desktop places and say what each one holds.
3. Type a short tour in the Command Window, predict what the Workspace holds, and say what a trailing semicolon and `ans` do.
4. Save and run a first script, and find help with `help`, `doc` and `lookfor`.

## What MATLAB is
<!-- bite: 9466e823-65cc-4e47-8515-817fb2d0379b -->

Where do you actually type the maths, and what has to be on your computer first? MATLAB is **a paid numerical computing program from MathWorks, built around matrices**, used across engineering for calculation, simulation and plotting. It comes with its own desktop: **$5$ named places, each doing one job.** You type in the Command Window. The values you create live in the Workspace. Saved work lives as files in the Current Folder and is edited in the Editor. Plots open in a Figure window.

There are three ways in: **MATLAB installed** with a licence (a university licence, a student licence, or a home licence), **MATLAB Online** in a web browser with a free MathWorks account (limited hours each month without a licence), and **GNU Octave**, a free, open-source program that runs most MATLAB code unchanged and has a similar desktop.

## Think of it like this
<!-- bite: 1a892756-03cb-4a14-bf72-ea2cc11b3a33 -->

Think of one desk with everything already laid out. The calculator pad is where you tap numbers in. The sheet of paper beside it shows what you have worked out so far. The filing tray holds finished work kept for later, and a drawer of blank squared paper waits for the next drawing.

**Where the analogy stops working.** Paper keeps itself when you close the desk. Typed lines do not: the Workspace is live memory, and closing MATLAB empties it. Keeping work means saving a file, which is step 7 here and the whole of the next lesson.

## Where we stopped
<!-- bite: 37b56d4e-2cd0-4d0a-b62e-b17e9786a0d6 -->

Nothing exists yet. By the end of this lesson, a folder called `mtable/` will hold `hello.m`, a first script, run from the Command Window. The thread after that is snippets by name rather than one growing program: a `build_table` script and a `double_row` function next, an `analyse_table` program after that, and a `curve_data` plot at the end.

## Terms used in this lesson
<!-- bite: a9721077-306a-4304-9755-9d603a3fa20e -->

1. **GNU Octave**: A free program that runs most MATLAB code. This subject marks the few places it differs.
2. **Command Window**: The pane where you type one line at a time. Each line runs when you press Enter; the prompt is `>>`.
3. **Workspace**: The live list of variables held right now, by name and size. Closing MATLAB empties it.
4. **Current Folder**: The folder MATLAB is working in. Saved files here are found by name.
5. **Editor**: The pane where saved files (`.m` files) are written and changed.
6. **Figure window**: The window a plot opens in. It appears only when a plot asks for it.
7. **`ans`**: The automatic variable. A bare expression with no name on the left stores its answer in `ans`, and the next one overwrites it.

## Step 1: Get MATLAB, or install Octave
<!-- bite: e14e40c1-4f29-45d6-b971-d0864d31cfac -->

First check, do not assume: does your university or employer give you a MATLAB licence? Many engineering schools have a campus-wide one. Then pick one route:

- **MATLAB, installed (Windows, macOS, Linux):** sign in at [mathworks.com](https://www.mathworks.com) with your licence (often by using your school email), download the **MATLAB installer**, run it, sign in again inside it, and pick MATLAB (toolboxes can be added later). It needs several gigabytes of disk.
- **MATLAB Online:** sign in at [matlab.mathworks.com](https://matlab.mathworks.com). Nothing to install; your files are kept in MathWorks' cloud storage, MATLAB Drive.
- **GNU Octave (free):**
  - **Windows:** `winget install GNU.Octave`, or the installer from [octave.org](https://octave.org/download).
  - **macOS:** `brew install octave` with [Homebrew](https://brew.sh).
  - **Fedora:** `sudo dnf install octave`. **Ubuntu or Debian:** `sudo apt install octave`. **Any Linux:** `flatpak install flathub org.octave.Octave`.
  - Start it as **GNU Octave (GUI)** from your apps menu, or `octave --gui` in a terminal, to get the desktop.

**Done when** MATLAB (installed or Online) or Octave opens and shows the `>>` prompt.

## Step 2: Record your version, and what each release brought
<!-- bite: c95110fa-e271-438d-a1b2-dacaf334990b -->

At the prompt, type:

```matlab
version
```

Write the answer down. MATLAB names its releases by year: an **a** release in March and a **b** release in September (`R2024b` is September 2024). Octave numbers its versions (Octave 9, Octave 10). A few releases matter for this subject:

| Release | Brought |
|---|---|
| R2016b | **local functions inside scripts**, `string` arrays, and implicit expansion (adding a row to every row of a matrix) |
| R2019b | `arguments` blocks for checking a function's inputs |
| R2025a | a new desktop, with a dark theme |

Octave has implicit expansion and allows functions in scripts (defined before they are used), but it has no `string` arrays and only partial support for `arguments` blocks.

**Done when** your version is written down and you can say which release first allowed functions inside a script.

## Step 3: Find the five places on the desktop
<!-- bite: 9ef4977c-2cde-4533-8f63-bb3bed975915 -->

MATLAB's own desktop is the editor most people use. (VS Code has a **MATLAB** extension from MathWorks that runs code through an installed MATLAB, if you already live in VS Code.) Find each place by eye before you type:

![The MATLAB desktop map: the Command Window takes typed lines with a double-greater prompt and a trailing semicolon suppressing the echo, the Workspace lists x is 5 y is 10 A is 2 by 3 and ans is 21, the Current Folder holds saved m files found by name, the Editor edits the build_table script and double_row function, and plot commands open a Figure window](images/mt-desktop.svg)

- **Command Window** (middle): the `>>` prompt.
- **Workspace** (right in MATLAB; in Octave's left column): empty for now.
- **Current Folder** (left): the folder you are in. Make a folder called `mtable` and double-click into it, or type `mkdir mtable` then `cd mtable`.
- **Editor**: opens when you create or open a file.
- **Figure window**: not there yet, because no plot has asked for it.

**Done when** the Current Folder shows `mtable`, and you can point at the Command Window and the Workspace without hunting.

## Step 4: Type the tour, one line at a time
<!-- bite: 16fcb26a-ff08-4244-b960-8f3a34d6ef47 -->

Type each line in the Command Window and press Enter. Predict the Workspace contents before the last line, then compare:

```matlab
x = 5
y = x*2
A = [1 2 3; 4 5 6];
```

The first line should display `x = 5`. The second should display `y = 10`. The third should display nothing at all, and step 5 explains why. The Workspace should then list `x`, `y` and `A`, with `A` sized $2$ by $3$: $2$ rows, $3$ columns, $6$ numbers in all.

**Done when** the Workspace shows the three names, and you can say which line displayed nothing.

## Step 5: The semicolon, and the automatic `ans`
<!-- bite: cb2681c8-13fa-48fa-9912-11652f29fc5b -->

A trailing semicolon stops the display, not the storing. The `A = [1 2 3; 4 5 6];` line still creates `A`; it just does not print it back. Without the semicolon the Command Window would show the whole table every time, which is noise when a program builds ten tables.

A bare expression does the opposite job: type `3*7` with nothing on the left, and the answer $21$ lands in `ans` and is displayed under that name. `ans` is for one-off checks, never a place to keep a result you still need, because the next bare expression overwrites it.

**Done when** you can explain why the `A` line printed nothing yet `A` is in the Workspace, and what `ans` holds after `3*7`.

## Step 6: Ask for help from inside MATLAB
<!-- bite: e06f3572-f71f-434f-ba40-c178b818ce73 -->

Three help commands cover most needs:

```matlab
help plot
doc plot
lookfor eigenvalue
```

`help` prints a short text summary in the Command Window. `doc` opens the full reference page (in Octave, the manual). `lookfor` searches by keyword: you name what you want to do, not the function that does it.

**Done when** you have run `help plot` and can say which of the three you would use to find a function whose name you do not know.

## Step 7: Save and run a first script
<!-- bite: 2ba7d139-e6aa-426c-985d-b4b4cae77ba2 -->

Everything typed so far ran once and is gone when MATLAB closes. A saved file keeps it. In the Command Window, with `mtable` as the Current Folder, type `edit hello.m`, agree to create the file, and type this into the Editor:

```matlab
% hello.m: a first script
disp('Hello from MATLAB')
x = 5;
y = x*2
```

Save it (`Ctrl+S`, macOS `Cmd+S`), then run it by typing its name, without `.m`, in the Command Window:

```matlab
hello
```

It should print `Hello from MATLAB` and then `y = 10`, and leave `x` and `y` in the Workspace. The Editor's **Run** button does the same. [[languages/11-matlab/02-m-files|Lesson 02]] is about these files.

**Done when** `hello` prints both lines, and `hello.m` shows in the Current Folder.

## Worked example 1: the tour trace
<!-- bite: db783bd1-d364-4af3-b943-a9f9b4526393 -->

The tour from steps 4 and 5, traced one line at a time:

| Typed line | Should display | Workspace afterwards |
|---|---|---|
| `x = 5` | `x = 5` | `x` holds $5$ |
| `y = x*2` | `y = 10` | adds `y` holding $10$ |
| `A = [1 2 3; 4 5 6];` | nothing | adds `A`, $2$ by $3$ |
| `3*7` | `ans = 21` | adds `ans` holding $21$ |

Four lines typed, three displays, four variables held. The semicolon line is the only one that stores silently.

## Worked example 2: which place answers this job?
<!-- bite: e6ad3687-1ce2-4799-8d23-fb8baac394fd -->

Three jobs land on the desk. Decide each one by naming its place:

1. "What is `x` worth right now, and what else am I holding?" **The Workspace.** It lists every live variable by name and size.
2. "Try `x*3` once and see." **The Command Window.** One line, runs at once, nothing kept unless you name the result.
3. "Keep these lines so I can rerun them tomorrow." **A saved file in the Current Folder**, written in the Editor, like `hello.m`.

**Answer:** look in the Workspace, try in the Command Window, keep in a file.

## Worked example 3: clearing names is not clearing the window
<!-- bite: 62fac3fa-f832-4359-89ee-9bdc824380ba -->

Two clearing commands, and their effect on the tour's Workspace of $4$ variables (`x`, `y`, `A`, `ans`):

1. `clc` clears the Command Window text. Workspace change: none, still $4$ variables.
2. `clear y` removes the named variable `y`. Workspace afterwards: `x`, `A`, `ans`, $3$ variables.
3. `clear` with no name removes every variable. Workspace afterwards: empty.

**Answer:** the window and the Workspace are different places, cleared by different commands. Neither deletes `hello.m`.

## The MATLAB in this lesson
<!-- bite: fd74da4d-a242-49c6-8afd-a1d27613d45e -->

1. **`version`**: the check-and-record habit.
2. **The `>>` prompt**: the Command Window is ready for the next line.
3. **Trailing semicolon**: stores without displaying.
4. **`ans`**: the automatic variable from a bare expression such as `3*7`, overwritten by the next one.
5. **`help`, `doc`, `lookfor`**: short text, full page, and search by job rather than by name.
6. **`edit hello.m`, then `hello`**: create a script, then run it by name.
7. **`clc` and `clear`**: clear the window text and the variables. Neither touches saved files.

## Common pitfalls and traps
<!-- bite: ee4f5254-3cd3-41ec-be8c-d4ee84917fe9 -->

1. **Expecting typed work to survive closing.** The Workspace is live memory. Save anything you want again as a file.
2. **Running a script from the wrong folder.** `hello` gives "Unrecognized function or variable 'hello'" when the Current Folder is not `mtable`. `cd` there first.
3. **Naming a script like a built-in or with a dash.** `plot.m` hides the real `plot`, and `my-script.m` cannot be run by name. Use letters, digits and underscores, starting with a letter.
4. **Keeping answers in `ans`.** The next bare expression overwrites it. Name anything you still need.
5. **Assuming Octave runs everything.** `string` arrays, `arguments` blocks and many toolboxes are MATLAB only. This subject marks those places.

## Check your understanding
<!-- bite: 03ed5441-ea03-483d-a230-5e7d4fb6df75 -->

Try each one before you open the answer.

1. <!-- q: mcq id="92d73b2d" -->
   You want to know every variable currently held, with sizes. Which place answers?

   - [ ] The Editor, because saved lines are kept there
   - [x] The Workspace, because it lists live variables by name and size
   - [ ] The Figure window, because plots are drawn there

   <details><summary>Answer</summary>

   The Workspace. After the tour it should show `x`, `y`, `A` and `ans`.

   </details>

2. <!-- q: mcq id="8e446ff2" -->
   You have no MATLAB licence and want to run this subject's code for free on your own laptop. Which route fits?

   - [ ] The MATLAB installer, skipping the sign-in
   - [x] GNU Octave, which runs most MATLAB code
   - [ ] The VS Code MATLAB extension on its own

   <details><summary>Answer</summary>

   GNU Octave. The installer needs a licence, and the VS Code extension needs an installed MATLAB to run code. (MATLAB Online is free for limited hours, but it runs in the browser, not on your laptop.)

   </details>

3. <!-- q: gap id="4b41aaa8" answers="Workspace" -->
   A bare expression stores its answer under the automatic name `ans`, while every named value being held lives in the ___.

   <details><summary>Answer</summary>

   The Workspace. `x`, `y` and `A` after the tour are all there by name; `ans` is only the one-off shortcut.

   </details>

4. <!-- q: mcq id="0d1e3c28" -->
   What does the trailing semicolon in `A = [1 2 3; 4 5 6];` change?

   - [ ] It stops `A` being stored at all
   - [x] It stores `A` without displaying it
   - [ ] It clears the Workspace after storing

   <details><summary>Answer</summary>

   It stores `A` silently. The value is in the Workspace either way; only the display is stopped.

   </details>

5. <!-- q: open id="13930584" -->
   Why is typing a tour in the Command Window not a substitute for saving a file, even if every line ran correctly?

   <details><summary>Answer</summary>

   Model answer: the Workspace is live memory, emptied when MATLAB closes, so the typed lines are gone unless saved as a file in the Current Folder. The Command Window is good for one-line tries; only a saved file reruns tomorrow.

   </details>

6. <!-- q: exact id="cfe60a5c" answer="R2016b" accept="2016b|R2016B" -->
   Which MATLAB release first allowed local functions inside a script?

   <details><summary>Answer</summary>

   R2016b, the September 2016 release.

   </details>

## Check your understanding: worked problems
<!-- bite: 489ddf08-cf79-4b98-ad4f-5705625401bd -->

1. <!-- q: exact id="b5abe5a1" answer="21" -->
   On a machine where `x = 7` then `y = x*3` are typed without semicolons, what value should `y` hold and display?

   <details><summary>Answer</summary>

   $21$: $7 \times 3 = 21$, stored under the name `y`.

   </details>

2. <!-- q: exact id="b5ec2c2d" answer="24" -->
   A bare expression `4*6` is typed with no name on the left. What value should `ans` hold afterwards?

   <details><summary>Answer</summary>

   $24$, under the automatic name `ans`, and the next bare expression would overwrite it.

   </details>

3. <!-- q: mcq id="5655d809" -->
   The Workspace holds `x`, `y`, `A` and `ans`, $4$ variables. `clear y` is typed. What should the Workspace hold now?

   - [ ] Nothing: clearing one name empties all
   - [x] `x`, `A` and `ans`, $3$ variables
   - [ ] `x`, `y`, `A`, `ans` plus a cleared copy of `y`

   <details><summary>Answer</summary>

   $3$ variables. `clear y` removes only the named variable; `clc` would have cleared the window text instead and left all $4$.

   </details>

4. <!-- q: mcq id="251acfa0" -->
   You saved `hello.m` in `mtable`, then typed `hello` and got "Unrecognized function or variable 'hello'". What is the most likely cause?

   - [ ] The script needs `run hello.m` instead
   - [x] The Current Folder is not `mtable`
   - [ ] Scripts cannot print text

   <details><summary>Answer</summary>

   The Current Folder. MATLAB finds a script by name only in the Current Folder (or on its path); `cd mtable` and type `hello` again.

   </details>

5. <!-- q: exact id="1427f2c3" answer="R2023a" accept="2023a|R2023A" -->
   MATLAB names an **a** release for March and a **b** release for September. What is the name of the March 2023 release?

   <details><summary>Answer</summary>

   R2023a: the year, then **a** for the first (March) release.

   </details>

6. <!-- q: open id="3040ca8a" -->
   You need a function that shifts a curve sideways but do not know its name. Which help command fits, and what is it given?

   <details><summary>Answer</summary>

   Model answer: `lookfor`, given keywords describing the job rather than a function name. `help` and `doc` both need a name you already know.

   </details>

## Practice — independent task
<!-- bite: 30e25424-4bc9-48fb-80a1-9122abadbf93 -->

1. Record your `version` answer in a comment at the top of `hello.m`.
2. Before typing the tour again, write your predicted Workspace after each line, including which lines should display nothing; then type it and compare.
3. Change `hello.m` so it also prints `A` (without the semicolon), predict the output, save, run `hello`, and compare.
4. Run `clear`, then `hello` again, and say which variables are back and why.

**Done when** your version is recorded, your predictions match the $4$ held variables (`x`, `y`, `A`, `ans`) with the silent line explained, and `hello` prints the lines you predicted.

## Your project so far
<!-- bite: 9208a39f-894e-4d60-ac61-92b1e5e43d52 -->

```text
mtable/
└── hello.m                 ← lesson 01: a first script, run by typing hello
```

The tour typing lives only in the Workspace until [[languages/11-matlab/02-m-files|lesson 02]] saves it as `build_table.m`.

## Tradeoffs, limits and extensions
<!-- bite: a0e42bfe-dc35-4a3a-8b8f-cfdfbc3f4df8 -->

**MATLAB costs money and Octave costs features.** MATLAB brings the polished desktop, the full documentation and the toolboxes (Simulink, Control System, Signal Processing) that engineering courses and companies use; it needs a licence, and a home licence covers only personal use. MATLAB Online removes the install but needs the internet and has monthly limits without a licence. Octave is free and runs the core language and this subject's plain code, but its desktop is plainer, it is slower on big loops, and toolboxes and newer features are missing. Typing live buys speed and costs keeping: the shared Workspace makes every earlier value available to every later line, which is convenient and is also why a stray variable from an old try can change a new result. `clear` before a rerun avoids that.

## Before moving on
<!-- bite: 7b0a763f-729a-455e-956e-8b54ca3d9262 -->

MATLAB or Octave is running and its version recorded, the five places are named, the tour is traced, a semicolon stores silently, `ans` is the one-off shelf, help is three commands away, and `hello.m` runs by name. Next, the tour itself gets saved, as a script and as a function.

**Next:** [[languages/11-matlab/02-m-files|02 — M-Files]] — saved script and function files, and how typed lines become work that reruns from the Current Folder.

## Related
<!-- bite: 1f4d8806-fda6-467e-a364-4ef7411659d1 -->

- [[languages/11-matlab/00-introduction|00 — Introduction to MATLAB]] — what MATLAB is for, and the route through this subject
- [[languages/11-matlab/index|MATLAB]] — the subject page
- [[languages/06-python/index|Python]] — NumPy and Matplotlib, the free route many engineers take instead

## About this lesson
<!-- bite: 89d30085-fdec-467f-b84d-ae5f2785cc72 -->

- **Not run yet:** the authoring machine has no MATLAB and no Octave (`which matlab octave` found nothing), so the tour and `hello.m` are what they should display (`x = 5`, `y = 10`, nothing for the `A` line, `ans = 21`; `Hello from MATLAB` then `y = 10`), not what they displayed; the tour values are asserted in `scripts/diagrams/matlab_course.py`. The install routes, the R2025a desktop and the VS Code extension are written from MathWorks' and Octave's documentation for your machine.
- **Level:** Beginner. Getting MATLAB or Octave, the version, the desktop's five places, the Command Window and Workspace, help, and a first script.
- **Sources:** planned from the SSG 340 (Technical Computing Laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide; mathworks.com (installation, MATLAB Online, release notes), octave.org (download, documentation).
