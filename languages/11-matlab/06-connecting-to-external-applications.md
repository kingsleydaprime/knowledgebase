---
id: 34d6fffe-3804-44dd-ac46-1b80f6f19ea6
---

# Connecting to External Applications

**Connecting MATLAB to external applications means data and calls crossing the boundary: tables written to files other programs read, and other programs asked to run in return.**

## Before you start
<!-- bite: 58d7c2bb-31d5-4335-9b10-c58bca3f819e -->

You should have the toolbox lesson behind you: [[languages/11-matlab/05-toolboxes|05 — Toolboxes]], with its modelled convolution $[1\ 4\ 8\ 12\ 11\ 4]$ and transfer values from exact fractions. You also need the thread table $A = [1\ 2\ 3;\ 4\ 5\ 6]$ from [[languages/11-matlab/03-programming-in-matlab|03 — Programming in MATLAB]], because that $2$ by $3$ table is the data that crosses the boundary in Worked example 1.

After this lesson you will be able to:

1. Name the five interchange shapes: text file, binary file, process call, Python engine, and COM automation.
2. Trace a text write and read-back round trip, entry by entry, and say when it is exact.
3. Show, with fractions, what rounding a value into text destroys.
4. Read the process, Python-engine and COM spellings as labelled fragments, knowing what each is for without claiming a run.

Nothing here was run on the authoring machine: the round trip was computed end to end in pure Python (with exact `Fraction` decimals) in `scripts/diagrams/matlab_course.py`, and every MATLAB write, read, process, Python-engine and COM spelling is a labelled fragment for your machine to answer. Say "should" wherever a programme is concerned.

## What connecting to external applications is
<!-- bite: a57874b0-b477-48a2-9af2-bf9c23603368 -->

Everything so far stayed inside one MATLAB session: `build_table.m` built a table, `curve_data.m` plotted it. But what use is a computed table if it cannot leave? **Leave it does, in files and in calls.** Data crosses out as a file another program can read — plain comma-separated text a spreadsheet or a Python script understands, or MATLAB's own binary file shape — and control crosses out as a call: asking the operating system to run a command, asking Python to run code, or asking another Windows application, through COM, to do its part. In each direction the same question applies: what exactly crosses, and does it arrive unchanged?

## Think of it like this
<!-- bite: 83fc782a-7e37-40bd-9af8-e44ea619be6b -->

Think of MATLAB as one office in a building with other offices. A table can be handed through the hatch as a typed sheet anyone can read — slow, plain, but every office understands the typing. Or it can be sent as a sealed parcel in MATLAB's own packing, fast for MATLAB to reopen and opaque to everyone else. And instead of handing things over, you can knock on a neighbour's door — the Python office, the spreadsheet office — and ask them to do a piece of work themselves.

**Where the analogy stops working.** Offices share a corridor and a language. Programs share neither by default: the neighbour must exist, be running or be startable, and speak the exact protocol the call uses. A knocked door with nobody behind it — a missing Python, a missing application — stops the call, however correct the spelling was.

## Where we stopped
<!-- bite: ed0899f3-3417-476f-9626-0c991f71f077 -->

The named snippet thread — the desktop tour, `build_table.m` and `double_row.m`, `stats2`, `analyse_table.m` totalling $41$ over the readings $[-4\ 10\ 0\ 25\ 10]$, and `curve_data.m` — is carried by name in the `mtable/` scratch folder. This lesson adds one named snippet, `share_table.m`, written-not-run: the thread table written out as text and read back, with the round trip traced in the model. Still snippets by name, still no single growing application claimed.

## Terms used in this lesson
<!-- bite: 1b8dfa9d-ed1d-48bf-b1eb-20a05e6b1563 -->

1. **External application**: Any program outside the current MATLAB session — a spreadsheet, a Python script, the operating system itself — that MATLAB exchanges data or calls with.
2. **Text interchange**: Data sent as readable characters, here comma-separated values (CSV): one row per line, entries separated by commas. Any program that can split on commas can read it.
3. **Round trip**: Writing data out and reading it back in, then comparing. A round trip is exact when the read-back equals the original, entry for entry, size included.
4. **Binary file shape**: MATLAB's own packed file form, saved and loaded whole. Fast and faithful for MATLAB, opaque to programs that do not speak that packing — a fragment spelling here (`save` / `load`).

## Terms used in this lesson: calls across the boundary
<!-- bite: 106c6081-a20a-49ca-8af4-3224cc040480 -->

5. **Process call**: Asking the operating system to run a command as a separate process, spelled `system('command')` — a labelled fragment here. The command runs outside MATLAB; MATLAB gets a status back.
6. **Python engine call**: Asking a Python interpreter, reached from MATLAB, to run Python code and hand results back — spellings such as `pyrun` and `pyenv`, fragments here. It needs a Python installed in the way MATLAB expects.
7. **COM automation**: COM is the Windows component mechanism for driving another application — opening the spreadsheet application from MATLAB and asking it to fill cells, for instance. The spelling `actxserver('Excel.Application')` is a labelled fragment here; it exists only where that mechanism and application exist.
8. **Fragment**: A command spelling shown for your machine to answer, with its underlying arithmetic modelled here where arithmetic exists. A fragment is never reported as a run.

## Step 1: text out, text in — the CSV round trip
<!-- bite: 8dd94c0b-54cd-49b4-8b70-8f889ec74390 -->

The snippet shape, written-not-run, over the thread table:

```matlab
% share_table.m: the table out as text, and back in (fragments, written-not-run)
A = [1 2 3; 4 5 6];
writematrix(A, 'table.csv')   % fragment: write rows as comma-separated text
B = readmatrix('table.csv');  % fragment: parse the text back into a table
```

The write should produce exactly two lines of text — `1,2,3` on the first line and `4,5,6` on the second, one comma between neighbours, a new line between rows. The read should split each line on its commas and rebuild the $2$ by $3$ table. Both the text and the comparison were computed in the model: Worked example 1 traces every entry.

**Done when** you can write out the two text lines for $A$ from memory, and say what the read-back comparison checks (every entry, and the $2$ by $3$ size).

## Seeing the interchange flow
<!-- bite: 18e1c7d1-f1f3-4dde-9cd6-75ef769de65d -->

The flow, drawn from the model — a labelled-modelled schematic computed in `matlab_course.py`, **not** a capture of any file transfer or program call. The numbers on it are the traced round trip of the next steps:

![Labelled modelled external data interchange flow, not a MATLAB run: MATLAB writes the table 1 2 3 and 4 5 6 as comma separated text with a new line between rows, another program reads that text back and the parsed table equals the original, exact decimals 0.5 and 1.25 round trip exactly while one third rounded to two places loses one three hundredth, with process Python engine and COM spellings as labelled fragments and the round trip computed in Python](images/mt-external-flow.svg)

## Step 2: exact in text, lossy at a rounding
<!-- bite: c7ce6989-3f35-4461-aeb5-449d621f534e -->

Integer entries survive text perfectly: `1` written is `1` read. Exact decimals survive too, when the text carries them exactly: $\frac{1}{2}$ written as `0.5` parses back to $\frac{1}{2}$, and $\frac{5}{4}$ written as `1.25` parses back to $\frac{5}{4}$ — both checked with exact fractions in the model. What does not survive is a value the text was forced to round. $\frac{1}{3}$ written to two decimal places becomes `0.33`, which parses as $\frac{33}{100}$ — and $\frac{1}{3} - \frac{33}{100} = \frac{1}{300}$ is lost on the way out. The text file is faithful to what was written; the loss happened at the writing, when $\frac{1}{3}$ was squeezed into two places. Worked example 2 shows every step.

**Done when** you can say which of $\frac{1}{2}$, $\frac{5}{4}$ and $\frac{1}{3}$ survive a two-decimal text round trip unchanged, and give the amount lost for the one that does not.

## Step 3: calling out — a process, a Python engine, a COM application
<!-- bite: 1067b8a2-f389-40ab-a4a5-f8c9a401d60e -->

Three doors, all labelled fragments — spellings for your machine, purposes stated here, no run claimed anywhere:

```matlab
% fragments only: three ways to ask outside MATLAB
status = system('echo hello');            % process call: OS runs a command
% pyrun("print(1 + 1)")                    % Python engine: Python code from MATLAB
% app = actxserver('Excel.Application');  % COM: drive the spreadsheet application
```

Read each for its purpose. `system` hands a command string to the operating system, which runs it as its own process; MATLAB receives a status back — $0$ in the usual success shape, stated here as the fragment's contract, not an observed run. The Python-engine spelling hands code to a Python interpreter MATLAB has been pointed at, and brings results back as tables. The COM spelling starts (or attaches to) a Windows application that exposes itself for automation, and returns a handle MATLAB can send instructions through, cell by cell or sheet by sheet. Each needs its neighbour present — the command, the interpreter, the application — and each fails by absence, not by wrong arithmetic.

**Done when** you can say, for each of the three spellings, what sits on the other side of the door and what MATLAB gets back.

## Step 4: choosing the shape — hatch, parcel, or knock
<!-- bite: 09a6f5cf-bf5d-4715-b029-587be4b9331c -->

The five shapes from the terms, matched to their jobs as stated rules: text interchange (CSV) when everyone must read it, accepting the rounding warning of Step 2; the binary shape when only MATLAB reads it back and fidelity matters most; a process call when the operating system already owns the tool; the Python engine when the work is naturally Python; COM when the work must happen inside a Windows application the user is watching. The `save` / `load` pair is the binary fragment spelling: values go into MATLAB's packed file whole, names and sizes included, and come back whole — modelled here only as a stated shape, with no asserted bytes.

**Done when** you can match each of the five shapes to the situation it fits, in one clause each.

## Worked example 1: the thread table, out and back, entry by entry
<!-- bite: 43c1d09c-b200-4c8d-9445-458ac427c4e1 -->

**What we know:** $A = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix}$, size $2$ by $3$. **What we want:** the exact text written, and the read-back compared entry by entry.

Write row $1$: entries $1$, then comma, then $2$, then comma, then $3$ — the line `1,2,3`. New line. Write row $2$ the same way: $4$, comma, $5$, comma, $6$ — the line `4,5,6`. The file text is exactly `1,2,3` then a new line then `4,5,6` then a new line.

Read back: split line $1$ on commas — $1$, $2$, $3$ in row $1$. Split line $2$ on commas — $4$, $5$, $6$ in row $2$. Compare against $A$: position $(1,1)$: $1 = 1$; $(1,2)$: $2 = 2$; $(1,3)$: $3 = 3$; $(2,1)$: $4 = 4$; $(2,2)$: $5 = 5$; $(2,3)$: $6 = 6$. Sizes: $2$ rows by $3$ columns both ways.

**Answer:** the round trip is exact — read-back equals $A$, all six entries and the size. This equality was computed in the model (`_csv_write_rows` then parse, asserted equal), not observed from a MATLAB file.

## Worked example 2: exact decimals, and the one that rounding takes
<!-- bite: b3061fa6-a608-42c7-a645-1d04dd840c60 -->

**The exact pair.** $\frac{1}{2}$ as text: `0.5`; parse `0.5` as a fraction: $\frac{5}{10}$, which reduces to $\frac{1}{2}$. Equal — nothing lost. $\frac{5}{4}$ as text: `1.25`; parse: $\frac{125}{100}$, reduces to $\frac{5}{4}$. Equal — nothing lost. Both assertions use exact `Fraction` parsing in the model, so "equal" means equal, not nearly.

**The rounded one.** $\frac{1}{3}$ to two decimal places: `0.33`. Parse it exactly: $\frac{33}{100}$. Now the loss, one subtraction at a time over a common denominator of $300$:

- $\frac{1}{3} - \frac{33}{100} = \frac{100}{300} - \frac{99}{300}$ — same denominator $300$.
- $= \frac{1}{300}$ — subtract the numerators.

**Answer:** $\frac{1}{300}$ is destroyed by the rounding into text, before any reading happens. The read-back is a faithful $\frac{33}{100}$ of a value that was already changed.

## Worked example 3: the readings row crosses, and keeps its total
<!-- bite: 87cf011f-9673-4ac3-b7b0-69c698d757fa -->

The `analyse_table.m` row from [[languages/11-matlab/03-programming-in-matlab|lesson 03]], $v = [-4\ 10\ 0\ 25\ 10]$, as a single text line: `-4,10,0,25,10`. Read back: split on commas — $-4$, then $10$, then $0$, then $25$, then $10$. Compare with $v$: all five entries equal, in order, negatives and the zero included — text carries the minus sign and the zero as plainly as any digit.

The thread check, recomputed on the read-back row, one addition at a time: $-4 + 10 = 6$; then $6 + 0 = 6$; then $6 + 25 = 31$; then $31 + 10 = 41$.

**Answer:** the row round-trips exactly and still totals $41$, still with $3$ positives — the lesson-03 programme's answers survive the trip, because every entry was an integer written in full.

## The MATLAB in this lesson
<!-- bite: cc3ad3a7-94d0-4b36-a441-18e9b62f1d3a -->

1. **Text interchange** (fragment spellings `writematrix` / `readmatrix`): rows as comma-separated lines. Modelled end to end — $[1\ 2\ 3;\ 4\ 5\ 6]$ out as `1,2,3` / `4,5,6`, back exact; readings row back exact with total $41$.
2. **Binary shape** (fragment spellings `save` / `load`): MATLAB's packed whole-table file. Stated shape only; no bytes asserted.
3. **Process call** (fragment spelling `system`): the operating system runs a command string; a status comes back. Purpose and contract only.
4. **Python engine** (fragment spellings `pyrun`, `pyenv`): Python code run from MATLAB, results back as tables. Needs the expected Python present.
5. **COM automation** (fragment spelling `actxserver`): driving a Windows application through COM. Needs that mechanism and application present.
6. **Rounding warning**: $\frac{1}{3}$ at two decimal places loses $\frac{1}{300}$ at the writing step; $\frac{1}{2}$ and $\frac{5}{4}$ lose nothing when written exactly.

## Common pitfalls and traps
<!-- bite: 79f3c5a7-d5e1-428a-9510-99cd5ce7fde4 -->

1. **Blaming the read-back for a writing loss.** `0.33` reads back faithfully as $\frac{33}{100}$; the $\frac{1}{300}$ was destroyed when $\frac{1}{3}$ was rounded into text. Compare against what was written, not what was hoped.
2. **Expecting text to be the binary parcel.** CSV is for every reader and carries only the characters written — no names, no sizes beyond the lines themselves. MATLAB-to-MATLAB fidelity is the binary shape's job.
3. **Calling a door nobody stands behind.** `system`, the Python engine and COM each need their neighbour: the command, the interpreter as configured, the Windows application. Absence stops the call before any arithmetic.
4. **Assuming a fragment ran.** Every spelling in Step 3 is labelled. A lesson that quotes a status, a Python result or a spreadsheet cell as observed would be inventing the run this lesson honestly does not have.
5. **Losing the shape in the text.** Rows and commas are the whole structure: two rows make two lines. A table written without its row breaks comes back as one long row — count lines as carefully as entries.

## Check your understanding
<!-- bite: 38c0e37a-bcf4-4b88-acda-55a338c8f158 -->

Try each one before you open the answer.

1. <!-- q: mcq id="29be40e0" -->
   MATLAB writes $[1\ 2\ 3;\ 4\ 5\ 6]$ as comma-separated text. What should the file contain?

   - [ ] One line: `1,4,2,5,3,6`, reading down the columns first
   - [x] Two lines: `1,2,3` then `4,5,6`, one row per line
   - [ ] The table packed whole, readable only by MATLAB

   <details><summary>Answer</summary>

   Two lines, `1,2,3` and `4,5,6`. Text interchange writes rows across, commas between entries, a new line between rows — the modelled trace in Worked example 1.

   </details>

2. <!-- q: gap id="facaf6cf" answers="round trip" -->
   Writing data out and reading it back, then comparing entry by entry and in size, is a ___.

   <details><summary>Answer</summary>

   A round trip. It is exact when the read-back equals the original — as it does for $A$ and for the readings row, and does not for a rounded $\frac{1}{3}$.

   </details>

3. <!-- q: exact id="e2dadf6a" answer="41" -->
   The readings row $[-4\ 10\ 0\ 25\ 10]$ is written as text and read back exactly. What total should the read-back row still give?

   <details><summary>Answer</summary>

   $41$ — $-4 + 10 = 6$, $+0 = 6$, $+25 = 31$, $+10 = 41$, recomputed on the parsed row in Worked example 3.

   </details>

4. <!-- q: mcq id="f3f3844d" -->
   `system(command)` is used in this lesson as a fragment. What is its stated purpose?

   - [x] Hand a command string to the operating system to run as its own process; a status comes back
   - [ ] Run Python code inside MATLAB's own interpreter
   - [ ] Open a Windows spreadsheet by automation

   <details><summary>Answer</summary>

   The process call. The operating system runs the command outside MATLAB and MATLAB receives a status — purpose and contract only, no run claimed.

   </details>

5. <!-- q: open id="f9772e98" -->
   Why is the binary `save` / `load` shape taught here only as a stated shape, while the CSV round trip is traced entry by entry?

   <details><summary>Answer</summary>

   Model answer: the CSV text is plain and its write/parse steps can be computed exactly in pure Python, so equality can be asserted honestly. The binary packing's bytes are MATLAB's own format with no machine here to produce them, so only its shape and purpose are stated, as a fragment.

   </details>

6. <!-- q: mcq id="3ee88044" -->
   Which value survives a text round trip written exactly, losing nothing?

   - [ ] $\frac{1}{3}$ written as `0.33`
   - [x] $\frac{5}{4}$ written as `1.25`
   - [ ] $\frac{1}{3}$ written as `0.3333`

   <details><summary>Answer</summary>

   $\frac{5}{4}$ as `1.25` parses back to exactly $\frac{5}{4}$. Both forms of $\frac{1}{3}$ are roundings, so both lose — $0.33$ loses $\frac{1}{300}$.

   </details>

## Check your understanding: worked problems
<!-- bite: 9b2cc149-3743-43ea-bcc6-664e42b3fd59 -->

1. <!-- q: mcq id="281ba820" -->
   The table $\begin{bmatrix} 7 & 8 \\ 9 & 10 \end{bmatrix}$ is written as comma-separated text and read back. What should the second text line be, and what does the read-back last entry equal?

   - [ ] `7,9` — readings run down the columns; last entry $8$
   - [x] `9,10` — second row across; last entry $10$, equal to the original
   - [ ] `9,10` — but the read-back last entry is $0$, the text having no size

   <details><summary>Answer</summary>

   `9,10`, last entry $10$. Rows are written across with a new line between them, and the modelled round trip of this fresh table is asserted equal in the script, entry by entry.

   </details>

2. <!-- q: mcq id="bded05b7" -->
   $\frac{2}{3}$ is written into text rounded to two decimal places. What text results, and what does it parse back as?

   - [ ] `0.66`, parsing as $\frac{33}{50}$
   - [x] `0.67`, parsing as $\frac{67}{100}$
   - [ ] `0.67`, parsing as $\frac{2}{3}$ exactly

   <details><summary>Answer</summary>

   `0.67`, parsing as $\frac{67}{100}$. The rounding loses $\frac{1}{300}$ — $\frac{2}{3} - \frac{67}{100} = \frac{200}{300} - \frac{201}{300} = -\frac{1}{300}$, the read-back being slightly high — computed exactly in the model.

   </details>

3. <!-- q: exact id="fd92bf9d" answer="0" -->
   $\frac{3}{4}$ is written exactly as `0.75` and parsed back. How much is lost in the round trip?

   <details><summary>Answer</summary>

   $0$ lost — `0.75` parses to $\frac{75}{100} = \frac{3}{4}$ exactly, like $\frac{1}{2}$ and $\frac{5}{4}$ before it. Loss comes from rounding, not from text itself.

   </details>

4. <!-- q: open id="7e09ebe5" -->
   A colleague's Python script must read a MATLAB table containing the value $\frac{1}{3}$, and the original value matters. State which interchange shape fits, and the one warning that must travel with the data.

   <details><summary>Answer</summary>

   Model answer: text interchange, the comma-separated shape any program can split and parse — the binary parcel would be opaque to the Python script. The warning: write $\frac{1}{3}$ with enough decimal places (or as a fraction-friendly decimal) wherever it travels, because squeezing it to two places destroys $\frac{1}{300}$ at the writing step, before the colleague's script ever reads it.

   </details>

## Practice — independent task
<!-- bite: 29b340ed-d6ca-43b0-ae8d-e21087fdc521 -->

1. Write `share_table.m` as in Step 1, with the two text lines `1,2,3` and `4,5,6` written as comments above the `writematrix` line. Where MATLAB is available, run it and compare the file's text with your comment; where it is not, keep the traced comparison as the record.
2. Then make two fresh round trips by hand and predict before checking anywhere: the table $\begin{bmatrix} 7 & 8 \\ 9 & 10 \end{bmatrix}$ (read-back should equal it), and $\frac{2}{3}$ written to two decimal places (the read-back should be $\frac{67}{100}$, off by $\frac{1}{300}$). State, for the three call spellings, what neighbour each one needs present.

**Done when** both text lines for $A$ are written down with the six-entry comparison, the readings row still totals $41$ on its read-back, both fresh predictions are stated in advance, and each of `system`, the Python-engine and COM spellings has its required neighbour named.

## Tradeoffs, limits and extensions
<!-- bite: ddff7804-8d04-4062-9960-1b5140ad5d06 -->

Text trades fidelity for reach: anyone can read it, and rounding is the price, paid at the writing step where it can be controlled by writing enough places. The binary shape trades reach for fidelity: MATLAB reopens it whole, nobody else can peek. Process calls trade control for convenience — the operating system owns the running — and the Python engine and COM trade presence for power: each needs its neighbour installed, configured, or open on screen. This lesson asserts only what pure Python could compute honestly — the text round trips and their exact losses — and leaves every call a fragment for a machine where the neighbours exist.

## Before moving on
<!-- bite: b7c2df9f-d6eb-4b92-bce5-80fb4843b4a8 -->

Data crossed the boundary and came back checked: the thread table out as two text lines and back exact, exact decimals surviving and a rounded third losing its $\frac{1}{300}$ in the open, the readings row keeping its total $41$ — and the three doors to other programs named, their spellings fragments, their neighbours required.

**Next:** [[languages/11-matlab/07-symbolic-maths|07 — Symbolic Maths]] — because everything so far computed with numbers, and the last family waits with a different kind of data altogether: symbols, expanded, differentiated and solved without ever choosing a value.

## Related
<!-- bite: c2d1de13-2be8-48bf-b648-47417d9c6734 -->

- [[languages/11-matlab/05-toolboxes|05 — Toolboxes]] — the families whose data this lesson sends out
- [[languages/11-matlab/07-symbolic-maths|07 — Symbolic Maths]] — the adjacent family, now taught in full
- [[languages/11-matlab/index|MATLAB]] — the subject page, with the route through all seven lessons

## About this lesson
<!-- bite: f1cb63f5-234c-4c26-921f-e9100c206bf7 -->

- **Not run yet:** no MATLAB, no Octave, no numpy and no sympy exist on the authoring machine (one bounded recheck: `which matlab octave` found nothing; `python3 -c "import numpy"` and `python3 -c "import sympy"` both fail; nothing was installed or downloaded), so every programme above is written-not-run ("should display/return" in spirit, labelled fragments in form) and the interchange numbers were computed in pure Python with exact `Fraction` decimals and asserted in `scripts/diagrams/matlab_course.py` — text `1,2,3` / `4,5,6` round-tripping to the $2$ by $3$ original, readings row round-tripping with total $41$, $\frac{1}{2}$ and $\frac{5}{4}$ exact as `0.5` and `1.25`, $\frac{1}{3}$ to `0.33` losing $\frac{1}{300}$, $\frac{2}{3}$ to `0.67` off by $\frac{1}{300}$ — asserted there before drawing, not observed MATLAB behaviour. The interchange-flow picture was drawn with the script's graph flowchart from that modelled data; `writematrix`, `readmatrix`, `save`, `load`, `system`, `pyrun` and `actxserver` spellings are fragments, and no process, Python-engine or COM run is claimed anywhere. A LIVE-style queue entry for this subject puts the first real MATLAB or Octave run of these fragments first among [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]–[[languages/11-matlab/04-visualisation|lesson 04]]'s risks, ahead of any external-programme check.
- **Level:** Beginner. Part of [[languages/11-matlab/index|MATLAB]]: text and binary interchange, a computed CSV round trip with its rounding loss, and process, Python-engine and COM call fragments.
- **Sources:** planned from the SSG 340 (Technical Computing Laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
