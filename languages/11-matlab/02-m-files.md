---
id: db9088c1-a67c-498d-ade1-692b829c06ff
---

# M-Files

**An M-file is a saved MATLAB programme file — a script that runs lines in your Workspace, or a function that takes inputs, works in its own Workspace, and returns outputs.**

## Before you start
<!-- bite: c87683b1-3320-4a69-b0f0-8f239ccce9c3 -->

You should have MATLAB or Octave running and the `mtable/` folder from [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]]: the tour typing in the Command Window, `x`, `y` and `A` held in the Workspace, a trailing semicolon understood, and `hello.m` run by name.

After this lesson you will be able to:

1. Say what a script does differently from a function, and what each one leaves behind.
2. Write a function file with one input and one output, and a call that returns two outputs in brackets.
3. Predict what a small script and the functions it calls should return, with the caller's table unchanged.
4. Organise files so names match, comments explain, and the Current Folder can find them.

Nothing here was run on the authoring machine: every file below is written-not-run, and every returned value is what it should return, modelled in `scripts/diagrams/matlab_course.py`.

## What an M-file is
<!-- bite: 1fc1b533-c758-44e5-a438-c719e3d65ae3 -->

The tour ran once and vanished. But what keeps a set of lines so it can run again? **A saved text file whose name ends in `.m`, holding either a list of commands or a named recipe with inputs and outputs.** A script is the list: type its name, its lines run in your Workspace, and every variable it makes stays there for you. A function is the recipe: it receives copies of what you hand it, works where you cannot see, and hands results back through its outputs. Same file ending, two different agreements about whose desk the work happens on.

## Think of it like this
<!-- bite: 612e1536-4454-4b0d-9806-6347a8868d22 -->

Think of a recipe card and a borrowed tool. A script is the recipe card you follow at your own counter: the bowls you dirty stay dirty on your counter. A function is the neighbour's special tool: you hand it an ingredient, it works on its own bench, and you get back the finished piece while your counter stays exactly as it was.

**Where the analogy stops working.** A borrowed tool can be lent again with different ingredients and it cannot leave scratches on your bench. A function can, in one way the tool cannot: if nobody catches its output, the result is simply dropped, and reborrowing means running it again from the start.

## Where we stopped
<!-- bite: 0aa32440-b182-483b-aea8-340f6db9f001 -->

[[languages/11-matlab/01-installing-and-setting-up-matlab|Lesson 01]] left `mtable/` with `hello.m`, run by typing `hello`, while the tour typing is still unsaved. This lesson saves the tour by name: `build_table.m` as a script building the same $2$ by $3$ table, `double_row.m` as a function doubling a row, and `stats2.m` returning a sum with a count beside it. Snippets kept by name, not one growing programme — each file below is shown in full and labelled written-not-run.

## Terms used in this lesson
<!-- bite: 28811f5b-8c1d-4c0c-bee1-44905eede80f -->

1. **M-file**: A saved programme file ending in `.m`. It holds either a script or a function, and its name is how you ask for it — type the name, without the `.m`.
2. **Script**: An M-file holding a list of commands with no `function` line. It runs in the caller's Workspace, so its variables remain visible afterwards.
3. **Function**: An M-file whose first line starts with the word `function`. It runs in its own Workspace: inputs arrive as copies there, and only named outputs come back.
4. **Input and output**: What a function is handed, listed inside the brackets of its first line, and what it hands back, listed before the equals sign. A script has neither bracket.

## Terms used in this lesson: comments and finding files
<!-- bite: b98adedd-a0eb-4401-a31f-63b3deeb0364 -->

5. **Comment**: Text a human reads and MATLAB ignores, marked with a percent sign. `% doubles a row` after a line explains that line to the next reader, yourself included.
6. **Block comment**: A run of comment lines wrapped between `%{` and `%}`. Use it for a paragraph of explanation, not for one short note.
7. **Current Folder**: The folder MATLAB is working in, from the previous lesson. Files kept there are found by name; files elsewhere must sit on the path, or MATLAB cannot find them.
8. **Path**: The list of folders MATLAB searches when you type a name. Being saved is not enough — a file must be in the Current Folder or on the path to be called.

## Step 1: save the tour as a script, `build_table.m`
<!-- bite: f84e9d1d-410d-4330-9d37-2ef8fcb1e69e -->

Write this file in `mtable/`, meant to be your Current Folder while you work. Shown in full, labelled written-not-run — on your machine it should build `A` and the row variables, silently, in your Workspace:

```matlab
% build_table.m: the tour lines, saved
x = 5;
y = x*2;
A = [1 2 3; 4 5 6];
row = A(1,:);
```

Typing `build_table` in the Command Window should run all four lines and leave `x`, `y`, `A` and `row` held afterwards. That leaving-behind is the whole script agreement: no inputs promised, no outputs returned, everything shared.

**Done when** you can predict the Workspace the script should leave (same four names as the tour, plus `row` holding $[1\ 2\ 3]$), and say why the file needs no `function` line.

## Step 2: write the same job as a function, `double_row.m`
<!-- bite: 6e410d00-8126-4dc8-b000-86b761819301 -->

Now the recipe version, in its own file whose name matches the function inside it. Written-not-run; the call below it should return $[2\ 4\ 6]$ for the first row:

```matlab
function doubled = double_row(r)
%DOUBLE_ROW Double every entry of the row handed in.
doubled = 2*r;
end
```

```matlab
doubled = double_row([1 2 3])   % should give [2 4 6]
```

Read the first line slowly: `doubled` before the equals sign is the output name, `r` inside the brackets is the input name, and `double_row` must match the file name or MATLAB cannot find the recipe by the name you call. Inside, `r` is a copy of what was handed in. Doubling it changes nothing the caller holds — the caller keeps $[1\ 2\ 3]$ and receives $[2\ 4\ 6]$ separately.

**Done when** you can trace the call line by line — copy in, double, hand back — and say why the caller's `row` still holds $[1\ 2\ 3]$ afterwards.

## Seeing the script and function call flow
<!-- bite: aca03b54-ef13-4976-94f6-372a9ac689b1 -->

Who holds what, in one picture (modelled call flow, not a run):

![Script and function call flow modelled: the build_table script runs in your Workspace and leaves A behind, an input row 1 2 3 is copied into the double_row functions own workspace where it computes twice the row, the returned row 2 4 6 comes back with the caller table unchanged, and stats2 returns a pair holding sum 45 and count 3 in brackets](images/mt-script-function.svg)

## Step 3: the four input and output shapes
<!-- bite: 0662d85a-2d42-440d-bf71-a68a9b3b9b05 -->

Functions come in four shapes, by what their first line promises. The fourth is the one scripts can never offer — more than one answer, handed back together:

```matlab
function show_row(r)              % inputs only: shows, returns nothing
function doubled = double_row(r)  % one input, one output
function s = total_of(v)          % many inputs possible, one output
function [s, n] = stats2(v)       % one input, many outputs, in brackets
```

`stats2` modelled on $[10\ 20\ 15]$ should return the pair $s = 45$ and $n = 3$. The caller catches both at once — `[s, n] = stats2([10 20 15])` — or catches only the first with `s = stats2(...)`. Outputs nobody catches are dropped, which is the function's version of the erased whiteboard.

**Done when** you can write the first line for "hand in a row, get back its doubled copy and its length" and say which bracket shape the call needs.

## Step 4: comments that explain, in two sizes
<!-- bite: 4c3f0021-0970-4ac5-b490-00e4c7a74895 -->

A `%` comment rides at the end of a line or stands on its own line; `%{` to `%}` wraps a block. The standard connection worth keeping: comments placed directly under a function's first line, in capitals with the function name first like `%DOUBLE_ROW ...` above, are the lines `help double_row` would show — the file documents itself where the next reader looks first. That is a stated rule here, checked as a fragment on your machine, not a run from this one.

**Done when** the three files each carry a `%` comment saying what they do, and `double_row`'s opening comment would make sense to you in three months.

## Step 5: organise files so the names find each other
<!-- bite: 604c9cfa-b80b-4059-b9dd-7579aa43ad9e -->

Three house rules, stated as rules to check on your machine:

1. **Name matches.** The function named on the first line is the file name: `double_row.m` holds `double_row`. Call `double_other` and MATLAB reports no such function, however good the file is.
2. **Folder found.** Keep working files in the Current Folder, or add their folder to the path. A perfect file in an unfound folder is indistinguishable from a missing file.
3. **One job per file.** A script that calls functions by name reads as a contents list; a function that also builds your tables hides its inputs. `build_table` builds, `double_row` doubles, `stats2` summarises.

**Done when** all three files sit in `mtable/` as your Current Folder, each name matches its file, and typing `build_table` then `double_row(row)` — where you can run them — behaves as predicted.

## Worked example 1: script builds, function doubles
<!-- bite: 064c0a0d-45ea-42d0-8cf2-9ec18c7ab41c -->

The two files together, traced as modelled state (written-not-run):

1. `build_table` runs in the Workspace: `A` becomes $[1\ 2\ 3;\ 4\ 5\ 6]$, `row` becomes $[1\ 2\ 3]$.
2. `double_row(row)` copies $[1\ 2\ 3]$ into its own Workspace as `r`, computes $2 \times r$, hands back $[2\ 4\ 6]$.
3. Caller afterwards: `row` still $[1\ 2\ 3]$, `A` untouched, new variable holds $[2\ 4\ 6]$.

**Answer:** the script shared its desk; the function borrowed a copy and returned a result. Same numbers, two agreements.

## Worked example 2: two answers in one bracket
<!-- bite: 812e6fb4-fcdb-4b4a-9280-27f468ec7a7f -->

`stats2` written in full, labelled written-not-run, then its modelled trace on $[10\ 20\ 15]$:

```matlab
function [s, n] = stats2(v)
%STATS2 Sum of the entries, and how many there are.
s = sum(v);
n = length(v);
end
```

1. Input copy: `v` holds $[10\ 20\ 15]$ inside the function.
2. `s` becomes $10 + 20 + 15 = 45$. `n` becomes $3$.
3. `[s, n] = stats2([10 20 15])` should hand the caller the pair $(45,\ 3)$.

**Answer:** $45$ and $3$ travel together because the first line promised both, in brackets, before the equals sign.

## Worked example 3: whose Workspace survives?
<!-- bite: f943b98d-7a19-4c7f-a15d-281328dc8074 -->

Two leftovers compared, as stated rules traced in the model:

1. A script sets `scratch = 99`, then ends. The caller still sees `scratch` — the script ran on the caller's desk.
2. A function sets `scratch = 99` inside, returns nothing named `scratch`, then ends. The caller's Workspace has no new `scratch` — the function's desk was cleared with it.

**Answer:** scripts leak by design, functions seal by design. Reach for a function precisely when a helper must not redecorate your Workspace.

## The MATLAB in this lesson
<!-- bite: 3ec10968-d92d-4982-8927-1ec853298d79 -->

1. **Script file**: commands only, no `function` line. Typing its name runs it in the caller's Workspace and leaves every variable behind.
2. **Function file**: first line `function out = name(in)`, file name matching `name`, own Workspace, copied inputs, bracketed outputs — `[s, n] = stats2(v)` shape included.
3. **Comments**: `%` for a line, `%{` … `%}` for a block, and opening `%NAME ...` lines as the function's own help text, all fragments for your machine to confirm.
4. **Calling by name**: type `build_table` or `double_row(row)` with no `.m`, from the Current Folder or a folder on the path.

## Common pitfalls and traps
<!-- bite: 6c35341c-ea39-4fd5-b45d-2ecaba15bccf -->

1. **Function name ≠ file name.** `double_row.m` holding a function called `double_it` will not answer to either name the way you expect. Match them exactly.
2. **Expecting function scratch work to survive.** Variables made inside a function die with its Workspace unless named as outputs. Scripts are the opposite: everything survives.
3. **Dropping outputs by not catching them.** Calling `double_row(row)` with nothing on the left, or catching only the first of `[s, n]`, discards the rest by rule, not by accident.
4. **Saved but unfound.** A file outside the Current Folder and off the path cannot be called by name, however correct its contents.
5. **Comments explaining code to the machine.** `%` lines are for the next human reader; MATLAB ignores them completely, block form included.

## Check your understanding
<!-- bite: 958ed2bc-8a2e-4a03-97d7-ba74ee544c7d -->

Try each one before you open the answer.

1. <!-- q: mcq id="771cccde" -->
   A script file and a function file both end in `.m`. What separates them?

   - [ ] Scripts are longer than functions
   - [x] A script runs in the caller's Workspace; a function runs in its own and returns named outputs
   - [ ] Functions cannot be typed in the Command Window

   <details><summary>Answer</summary>

   The Workspace agreement. `build_table` leaves `A` and `row` on your desk; `double_row` works on a copy and hands back $[2\ 4\ 6]$.

   </details>

2. <!-- q: gap id="2d340252" answers="function" -->
   A file whose first line begins with the word ___ holds a function; a file with no such line holds a script.

   <details><summary>Answer</summary>

   `function`. That first line is also where inputs and outputs are promised, in brackets on both sides of the equals sign.

   </details>

3. <!-- q: exact id="5ed282f5" answer="45" -->
   `stats2([10 20 15])` returns `[s, n]` with `s` the sum. What value should `s` hold?

   <details><summary>Answer</summary>

   $45$ — $10 + 20 + 15$, with $n = 3$ beside it in the same bracketed return.

   </details>

4. <!-- q: mcq id="a7abe521" -->
   The file `double_row.m` contains `function doubled = double_it(r)`. A call to `double_row([1 2 3])` should do what?

   - [x] Fail to find the function under that name, because the names must match
   - [ ] Return $[2\ 4\ 6]$, because the file name is what counts
   - [ ] Run as a script instead

   <details><summary>Answer</summary>

   It cannot be found by that call: the function name on the first line must match the file name. Correct the spelling on one side or the other.

   </details>

5. <!-- q: open id="01ef0b5a" -->
   A function sets `scratch = 99` inside and returns no output named `scratch`. After the call, does the caller hold `scratch`, and why?

   <details><summary>Answer</summary>

   Model answer: no. The function ran in its own Workspace, which is discarded when it ends; only named outputs cross back. A script setting `scratch` would leave it in the caller's Workspace.

   </details>

6. <!-- q: exact id="a9021f3e" answer="2" -->
   Comment forms taught here are the `%` line comment and the `%{ %}` block comment. How many forms is that?

   <details><summary>Answer</summary>

   $2$ forms — `%` for a line, `%{` … `%}` wrapping a block.

   </details>

## Check your understanding: worked problems
<!-- bite: edbf216c-02dd-4ab1-9284-6bb05d6db396 -->

1. <!-- q: exact id="e4abf6e2" answer="15, 18" accept="15 18" -->
   A function `triple(v)` returns $3$ times every entry. `triple([5 6])` should return which pair of numbers, comma-separated?

   <details><summary>Answer</summary>

   $15, 18$ — $3 \times 5 = 15$ and $3 \times 6 = 18$, handed back as the function's single output.

   </details>

2. <!-- q: exact id="9d45dcc4" answer="2, 4, 6" accept="2 4 6" -->
   `double_row` doubles every entry of its input row. What should `double_row([1 2 3])` return, comma-separated?

   <details><summary>Answer</summary>

   $2, 4, 6$ — each entry doubled inside the function's own Workspace; the caller's row is not touched.

   </details>

3. <!-- q: mcq id="6699f14f" -->
   `[s, n] = stats2([10 20 15])` is called, then `s = stats2([10 20 15])` on the next line. What do the two calls hand back?

   - [x] First the pair $45$ and $3$ caught together; then $45$ alone, the count dropped
   - [ ] Both times the pair, because outputs cannot be dropped
   - [ ] Both times $45$ alone, because brackets are decorative

   <details><summary>Answer</summary>

   Brackets at the call site choose what to catch. Uncaught outputs are dropped by rule; the function itself returns both either way.

   </details>

4. <!-- q: open id="78658c95" -->
   Your perfect `double_row.m` sits in a folder that is neither the Current Folder nor on the path. You type `double_row([1 2 3])`. Predict the outcome and name the two fixes.

   <details><summary>Answer</summary>

   Model answer: MATLAB cannot find the function by that name — saved is not the same as found. Fix it by working from that folder as the Current Folder, or by putting the folder on the path.

   </details>

## Practice — independent task
<!-- bite: c456c40c-f01c-49f7-bfef-ac755c3401f2 -->

1. Write `build_table.m`, `double_row.m` and `stats2.m` in `mtable/` exactly as shown, with a `%` comment in each. On paper first, predict the Workspace after `build_table`, the return of `double_row(row)`, and the pair from `stats2([10 20 15])`.
2. Where MATLAB or Octave is available to you, run them and compare; where it is not, keep the predictions as the record and say so beside them.

**Done when** your three predictions match the modelled values — `row` $[1\ 2\ 3]$ left in the Workspace by the script, $[2\ 4\ 6]$ returned with the caller untouched, and $(45,\ 3)$ in one bracket — and each file name matches the function it holds.

## Tradeoffs, limits and extensions
<!-- bite: 7998d8bd-17f0-4ae8-afc8-df936b6d26cd -->

Scripts are the honest default for exploration: shared Workspace, no calling ceremony, every intermediate visible. That sharing is also their hazard — a script rerun over yesterday's variables can silently reuse stale values, which is why functions, with sealed Workspaces and named returns, carry anything that must behave the same on every call. File organisation costs little and pays on every call afterwards: matched names and a found folder are the difference between a library and a pile of text files.

## Before moving on
<!-- bite: f39a058f-837a-4fcf-9ed3-466649116517 -->

Scripts run in your Workspace and leave everything behind; functions copy inputs in, work sealed, and bracket their answers back — $[2\ 4\ 6]$ and $(45,\ 3)$ traced without touching the caller's table. Saved files now stop the tour vanishing, but the numbers inside them are still typed one by one.

**Next:** [[languages/11-matlab/03-programming-in-matlab|03 — Programming in MATLAB]] — because matrices as the core object, with indexing, operators and control flow, replace hand-typed entries.

## Related
<!-- bite: ba939bd9-2d7a-4fff-9274-3161f4245b22 -->

- [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]] — the desktop the files live on
- [[languages/11-matlab/index|MATLAB]] — the subject page, with the route through all seven lessons

## About this lesson
<!-- bite: a182a1af-6082-4fec-995b-90ea12f500ea -->

- **Not run yet:** no MATLAB and no Octave exist on the authoring machine (one bounded recheck: `which matlab octave` found nothing; `/usr/local/MATLAB` and `/opt/matlab*` do not exist; nothing was installed or downloaded), and numpy is absent, so every file above is what it should return, modelled in pure Python in `scripts/diagrams/matlab_course.py` — doubled row $[2\ 4\ 6]$ with caller `A` unchanged, `stats2` pair $(45,\ 3)$, $4$ I/O shapes, $2$ comment forms — asserted there before drawing, not observed MATLAB behaviour. Name-matching, path-finding and help-text comment rules are labelled fragments/rules for your machine to confirm. A LIVE-style queue entry for this subject puts the first real MATLAB or Octave run of these files first among [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]–[[languages/11-matlab/04-visualisation|lesson 04]]'s risks.
- **Level:** Beginner. Part of [[languages/11-matlab/index|MATLAB]]: scripts and functions saved as `.m` files.
- **Sources:** planned from the SSG 340 (Technical Computing Laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
