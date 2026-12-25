---
id: 783c837a-38ee-4650-9f85-3ba9070a1de6
---

# Capstone 1: Logwatch-MT — Parsing and Aggregating

**Logwatch-MT is this subject's capstone programme: parse log lines, aggregate them in one pass, and rank the paths by bytes.**

## Before you start
<!-- bite: baaec0e8-7fce-4da6-a7e4-8ed8dac0367f -->

You should have [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]–[[languages/11-matlab/07-symbolic-maths|lesson 07]] complete: the typed tour and clearing rules from [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]], scripts against functions from [[languages/11-matlab/02-m-files|02 — M-Files]], matrices and control flow from [[languages/11-matlab/03-programming-in-matlab|03 — Programming in MATLAB]], computed plotting data from [[languages/11-matlab/04-visualisation|04 — Visualisation]], the modelled toolbox arithmetic of [[languages/11-matlab/05-toolboxes|05 — Toolboxes]], the exact text round trips of [[languages/11-matlab/06-connecting-to-external-applications|06 — Connecting to External Applications]], and the symbolic traces of [[languages/11-matlab/07-symbolic-maths|07 — Symbolic Maths]].

After this lesson you will be able to:

1. State the logwatch-mt contract: five fields per line, one refusal rule, one aggregate pass.
2. Trace the modelled parse of the eight-line fixture: $7$ valid entries, $1$ refused line.
3. Aggregate by path, host and status band, with running byte totals checked entry by entry.
4. Build the ranked $5$ by $2$ counts-and-bytes table and read its column sums and linear order.

Nothing here was run on the authoring machine: there is no MATLAB, no Octave, no numpy and no sympy there, so every programme is labelled written-not-run, every string spelling is a labelled fragment, and every number below was computed by a pure-Python model in `scripts/diagrams/matlab_course.py`, asserted there and labelled modelled-not-MATLAB. The filling-in — above all the string splitting on your own machine — is left to you by contract.

## What logwatch-MT is
<!-- bite: c51c0dbe-9e5e-4c18-ad2c-6717a1e3d5fa -->

Seven lessons gave seven named snippets and no single programme. But what use is a thread carried by name at the end? **It is gathered here, once, into a larger independent build.** Logwatch-MT reads lines of the shape `host method path status bytes`, refuses a line that cannot be read in that shape, and tallies what the valid lines served: bytes by path, by host, and by status band, with the paths ranked by bytes. The next capstone lessons send that ranking out as a report, fit a line to modelled points, and plot computed data — each stage named, none of it run here.

## Think of it like this
<!-- bite: 1d496675-4b18-4f42-98fe-60ea96bf15f4 -->

Think of a gate tally again, now with a notebook that sorts itself. Lorries arrive one by one, each chalked with sender, load, whether it was let through, and weight. The tally keeper writes one row per lorry worth counting, notes the smeared sign as refused, and keeps running totals per sender and per kind of load as the queue moves — never going back to recount from the top.

**Where the analogy stops working.** A human tally keeps pairs in a book; the programme keeps a table whose columns have a stated meaning and a size, and the refusal is a rule you write: five fields, the last two numbers, or the line is refused. The sorting at the end is by bytes, largest first — a comparison stated once, not a hunch.

## Where we stopped
<!-- bite: e42364ed-434c-43ac-92be-dd99a229fe1d -->

There is no cumulative project folder to continue, and none is claimed here. The subject threaded by named snippets: the tour typing, `build_table.m` and `double_row.m` with `stats2`, the `analyse_table.m` programme, `curve_data.m`, then `toolbox_trace.m`, `share_table.m` and `symbolic_trace.m`, each carried by name through the conversion lessons. Logwatch-MT does not inherit that thread by folder; it gathers those named mechanisms — saved files, whole-table operators, logical selection, one-pass accumulation — into one new programme assembled on paper from fragments. No files are built by this lesson, and nothing was run.

## Terms used in this lesson
<!-- bite: 233e46c2-0879-47f3-8f5d-125ab1f3aa4b -->

1. **Log line**: One line of the shape `host method path status bytes`, five fields separated by spaces. Example: `alpha GET /menu 200 120`.
2. **Valid entry**: A line matching that shape, with status and bytes readable as numbers. Seven of the eight fixture lines are valid in the model.
3. **Refusal**: The modelled parse outcome for a line that does not match: no entry is produced, and the count of refused lines is kept, here $1$.
4. **Capstone**: A larger build at the end of a subject that assembles everything taught into one programme, with the contract given and the filling-in left to the learner — independent assembly, where the lessons taught by guided steps.

## Terms used in this lesson: the aggregate shapes
<!-- bite: ebda7e66-b174-4efb-a17c-711f36191a6d -->

5. **One-pass aggregate**: A single walk over the valid entries that updates every running total as it goes, so no second enumeration is ever needed.
6. **Ranked table**: The path totals ordered by bytes served, largest first. Here the ranking is `/menu`, `/beans`, `/orders`, `/missing`, `/salad`.
7. **Status band**: The hundreds group of a status code: $200$ codes form the $200$ band, $304$ the $300$ band, and so on.
8. **Fragment**: A command spelling shown for your machine to answer, with its arithmetic modelled here where arithmetic exists. A fragment is never reported as a run.

## Step 1: the fixture and the contract
<!-- bite: 52f793d5-7364-4d80-aa16-43e3f7721d9d -->

The eight-line fixture, in the file your programme will read on your own machine:

```text
alpha GET /menu 200 120
alpha GET /beans 200 80
beta POST /orders 201 40
beta GET /missing 404 30
alpha GET /menu 200 120
gamma GET /salad 304 0
beta GET /menu 500 10
garbage line without fields
```

The contract, stated before any code: a line is valid exactly when it splits into five fields and the last two read as numbers. The eighth line has four fields and no numbers at the end, so it is refused. On your machine the splitting spelling is the filling-in left to you; in the model the same rule is asserted, and Worked example 1 traces it.

**Done when** you can state the five-field shape from memory, name the refused line, and say what a refusal costs the aggregate (that line contributes nothing, and the refused count rises by one).

## Step 1 continued: the parse as a labelled fragment
<!-- bite: 389678f0-2be9-426e-8427-10d52ee1c9a7 -->

The front half, as a fragment composing the saved-file lesson with a refusal rule — written-not-run, string spellings labelled fragments for your machine:

```matlab
% logwatch_mt_parse.m: front half only (fragments, written-not-run)
% lines = ...;               % fragment: read the fixture lines as text
% for each line: split on spaces       % fragment: string ops are yours to fill
% fields = split(line);      % fragment spelling: five fields expected
% if numel(fields) ~= 5, refuse the line   % stated rule, modelled below
% status = str2double(fields{4});       % fragment shape: numbers or refusal
% bytes = str2double(fields{5});        % fragment shape: numbers or refusal
```

Read it as a contract, not a run: five fields in, numbers for the last two, or a refusal. The model implements exactly that rule in pure Python and asserts $7$ valid entries and $1$ refusal; no MATLAB string operation ran here, and none is quoted.

**Done when** the fragment stands as written, you can point at the refusal rule, and you can say which spellings above are fragments a real machine must answer.

## Seeing the pipeline
<!-- bite: 2e47879a-8535-4294-8d16-4d4a3f933839 -->

The whole front half in one flow, with the modelled counts on the nodes — a labelled-modelled schematic computed in `matlab_course.py`, not a MATLAB run:

![Labelled modelled capstone pipeline computed in Python not run in MATLAB: eight log lines enter a modelled parse giving seven valid entries and one refused garbage line, a one pass aggregate totals 400 bytes over five ranked paths with menu first at 250 bytes and three entries, hosts alpha 320 beta 80 gamma 0, and the ranked table is a 5 by 2 matrix whose bytes column sums to 400, with MATLAB string spellings as labelled fragments](images/mt-capstone-pipeline.svg)

Read it left to right: lines in, entries out or refused, one aggregate walk, ranked table out. The report, the fit and the plot are later capstone work and are not drawn here.

## Step 2: one pass, three tallies
<!-- bite: 7345089f-efd5-447d-b810-53df89300f61 -->

The aggregate walks the valid entries once. Each entry updates its path tally, its host tally and its status-band tally together, and adds its bytes to the running total. One entry shows the shape — a fragment, written-not-run, with the update rule stated in words:

```matlab
% aggregate step (fragment, written-not-run): one entry at a time
% path tally: count + 1, bytes + entry bytes   % stated rule
% host tally: count + 1, bytes + entry bytes   % stated rule
% band tally: count + 1, bytes + entry bytes   % stated rule
% running total: total + entry bytes           % traced in Worked example 1
```

Because every tally updates in the same pass, the three summaries must agree at the end: each totals $7$ entries and $400$ bytes. That agreement is a check you can run on paper, and Worked example 2 does.

**Done when** you can say what one pass updates, and why the three tallies agreeing on $7$ and $400$ is evidence the walk visited each valid entry exactly once.

## Step 2 continued: the ranked table as a matrix
<!-- bite: 38ea0866-8fe9-436a-8b19-c4f31287ae32 -->

Paths ranked by bytes, largest first, as counts and bytes per row:

| Path | Count | Bytes |
|---|---|---|
| `/menu` | $3$ | $250$ |
| `/beans` | $1$ | $80$ |
| `/orders` | $1$ | $40$ |
| `/missing` | $1$ | $30$ |
| `/salad` | $1$ | $0$ |

As a matrix this is $5$ by $2$: five rows, two columns. Read down the columns first — the linear walk the programming lesson taught — and the entries run $3, 1, 1, 1, 1$, then $250, 80, 40, 30, 0$. The last linear entry is therefore the salad bytes, $0$, and the entry before it is $30$.

**Done when** you can write the ranked table from the tallies, state its size, and name its last linear entry without looking.

## Worked example 1: parse, then running totals
<!-- bite: 3b45e320-544d-43ee-a712-21ecec9dc71e -->

**Parse**, line by line against the five-field rule: lines $1$ to $7$ each split into five fields with numbers at the end, so each is valid; line $8$, `garbage line without fields`, splits into four fields, so it is refused. Valid $7$, refused $1$ — asserted in the model.

**Running byte total**, one addition at a time over the valid entries in fixture order: $0 + 120 = 120$; then $120 + 80 = 200$; then $200 + 40 = 240$; then $240 + 30 = 270$; then $270 + 120 = 390$; then $390 + 0 = 390$; then $390 + 10 = 400$.

**Answer:** $7$ valid entries, $1$ refusal, total $400$ bytes. Computed in Python, not observed from a MATLAB parse.

## Worked example 1 continued: ranking and the matrix check
<!-- bite: 41193541-4a1c-4427-8e91-e252bf0ad27c -->

**By path:** `/menu` appears $3$ times with bytes $120 + 120 + 10 = 250$ — built one addition at a time: $120 + 120 = 240$, then $240 + 10 = 250$. `/beans` is $1$ entry, $80$ bytes; `/orders` $1$ entry, $40$; `/missing` $1$ entry, $30$; `/salad` $1$ entry, $0$.

**Rank** by bytes, largest first: $250$, then $80$, then $40$, then $30$, then $0$ — the table in Step 2.

**Matrix check:** column $1$ sums $3 + 1 + 1 + 1 + 1 = 7$, built one addition at a time: $3 + 1 = 4$, $4 + 1 = 5$, $5 + 1 = 6$, $6 + 1 = 7$. Column $2$ sums $250 + 80 + 40 + 30 + 0 = 400$: $250 + 80 = 330$, $330 + 40 = 370$, $370 + 30 = 400$, $400 + 0 = 400$. Both columns agree with the parse totals.

**Answer:** ranked counts-and-bytes matrix, $5$ by $2$, column sums $7$ and $400$ — modelled, asserted in the diagram script.

## Worked example 2: hosts, bands and shares
<!-- bite: 471e9d21-bd3a-410e-892d-0fc9cc40bb40 -->

**By host:** `alpha` serves $3$ valid lines totalling $120 + 80 + 120 = 320$ bytes. `beta` serves $3$ totalling $40 + 30 + 10 = 80$. `gamma` serves $1$ totalling $0$. Host totals: $320 + 80 + 0 = 400$, counts $3 + 3 + 1 = 7$ — the same totals by a second route.

**By status band:** the $200$ band holds $4$ entries — lines $1$, $2$, $3$ and $5$ — totalling $120 + 80 + 40 + 120 = 360$ bytes. The $300$ band holds $1$ entry at $0$ bytes; the $400$ band $1$ entry at $30$; the $500$ band $1$ entry at $10$. Bands: $4 + 1 + 1 + 1 = 7$ entries, $360 + 0 + 30 + 10 = 400$ bytes.

**Shares of the $400$**, exact fractions: menu $\frac{250}{400} = \frac{5}{8}$; beans $\frac{80}{400} = \frac{1}{5}$; orders $\frac{40}{400} = \frac{1}{10}$; missing $\frac{30}{400} = \frac{3}{40}$; salad $0$. They sum to $1$: $\frac{5}{8} + \frac{1}{5} + \frac{1}{10} + \frac{3}{40} + 0 = 1$, asserted in the model.

**Answer:** three tallies, one pass, every route totalling $7$ entries and $400$ bytes — computed in Python, not MATLAB output.

## The MATLAB in this lesson
<!-- bite: 282b8fa3-1755-43ae-a3ec-972f86896d5f -->

1. **Saved files** (fragment shapes from the m-files lesson): the parse and aggregate stages as named `.m` files, names matching functions, in a folder MATLAB can find — spellings for your machine, written-not-run here.
2. **String splitting** (labelled fragments): the five-field split and the number conversion are your filling-in; the refusal rule — five fields, last two numeric — is the stated contract, modelled exactly in Python.
3. **One-pass accumulation**: the `for`-loop shape from the programming lesson, updating path, host and band tallies together; modelled running totals $120, 200, 240, 270, 390, 390, 400$.
4. **The ranked matrix**: paths by count and bytes, $5$ by $2$, linear walk $[3\ 1\ 1\ 1\ 1\ 250\ 80\ 40\ 30\ 0]$ — whole-table shapes computed in the model, claimed as modelled, never as run output.

## Common pitfalls and traps
<!-- bite: dddab82f-bf27-4cf5-b6bf-a940a6afaad9 -->

1. **Counting the refused line.** The garbage line contributes no entry and no bytes. Totals $7$ and $400$ already exclude it; folding it in breaks every cross-check in Worked example 2.
2. **Ranking by count instead of bytes.** The contract ranks by bytes served: menu is first at $250$ bytes with $3$ entries, and salad last at $0$ despite its single entry tying the others on count.
3. **Reading the ranked matrix across.** Its linear order runs down the count column first: the last entry is $0$, not $250$. Column-major habits from the programming lesson apply unchanged.

## Common pitfalls and traps: passes and bands
<!-- bite: b54682c4-09f6-4f81-8137-f2b8f61af2bf -->

4. **Recounting in a second pass and drifting.** One pass updates all tallies together; a second walk invites a different refusal rule on the way back. The agreement check — paths, hosts and bands all totalling $7$ and $400$ — only means something if the walk was single.
5. **Banding by exact status.** $200$ and $201$ belong to one $200$ band of $4$ entries totalling $360$ bytes. Splitting them makes the band tally disagree with the path tally for no reason.
6. **Quoting string fragments as a run.** Every splitting spelling in Step 1 is a fragment. The asserted facts are the modelled counts; the run on your machine is the filling-in, still to come.

## Check your understanding
<!-- bite: fe8130cd-7a35-47d2-84f3-c77a6a906c94 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7347c41f" -->
   How many fixture lines should the modelled parse refuse, and why?

   - [ ] $0$ — every line has words in it
   - [x] $1$ — the eighth line has four fields, so the five-field rule refuses it
   - [ ] $7$ — only the garbage line has numbers at the end

   <details><summary>Answer</summary>

   $1$ refusal. Lines $1$ to $7$ each give five fields with numbers at the end; `garbage line without fields` gives four, so it is refused and contributes nothing.

   </details>

2. <!-- q: exact id="319c00c8" answer="400" -->
   Over the $7$ valid entries, what total bytes should the one-pass aggregate reach?

   <details><summary>Answer</summary>

   $400$ — running totals $120$, $200$, $240$, $270$, $390$, $390$, $400$, one addition at a time in the modelled trace.

   </details>

3. <!-- q: gap id="d3e72971" answers="bytes" -->
   Paths are ranked by ___ served, largest first, so `/menu` at $250$ leads the table.

   <details><summary>Answer</summary>

   Bytes. Ranking by count would tie four paths at $1$ entry each; ranking by bytes gives the strict order $250, 80, 40, 30, 0$.

   </details>

4. <!-- q: mcq id="c06ee387" -->
   The ranked counts-and-bytes table is stored as a matrix. What is its size and its last linear entry?

   - [ ] $2$ by $5$; last entry $0$ is in the corner beside the count
   - [x] $5$ by $2$; linear order runs down the count column first, ending at the salad bytes $0$
   - [ ] $5$ by $2$; last entry is $250$, the menu bytes

   <details><summary>Answer</summary>

   $5$ by $2$, ending at $0$. The column-major walk is $[3\ 1\ 1\ 1\ 1\ 250\ 80\ 40\ 30\ 0]$ — counts first, then bytes, salad last.

   </details>

5. <!-- q: open id="b007ae09" -->
   Why do the path, host and band tallies all totalling $7$ entries and $400$ bytes count as a real check, rather than repetition?

   <details><summary>Answer</summary>

   Model answer: the three tallies group the same seven entries three different ways — by path, by host, by status band. A missed entry, a double count, or a wrong refusal would move at least one total; agreement across independent groupings is evidence the single pass visited each valid entry once.

   </details>

6. <!-- q: exact id="892e6927" answer="250" -->
   `/menu` is served on lines $1$, $5$ and $7$ with bytes $120$, $120$ and $10$. What should its ranked byte total be?

   <details><summary>Answer</summary>

   $250$ — $120 + 120 = 240$, then $240 + 10 = 250$, making `/menu` first in the ranking.

   </details>

## Check your understanding: worked problems
<!-- bite: c0eca0a3-c18c-4f94-b19a-64f70fe69ebb -->

1. <!-- q: exact id="25f0f711" answer="320" -->
   Host `alpha` serves lines $1$, $2$ and $5$ with bytes $120$, $80$ and $120$. What should its host byte total be?

   <details><summary>Answer</summary>

   $320$ — $120 + 80 = 200$, then $200 + 120 = 320$. Hosts then total $320 + 80 + 0 = 400$.

   </details>

2. <!-- q: exact id="0416d19f" answer="360" -->
   The $200$ band holds lines $1$, $2$, $3$ and $5$. What should its byte total be, from $120$, $80$, $40$ and $120$?

   <details><summary>Answer</summary>

   $360$ — $120 + 80 = 200$, $200 + 40 = 240$, $240 + 120 = 360$. The other bands add $0 + 30 + 10$, returning the $400$ total.

   </details>

3. <!-- q: exact id="78633871" answer="6" -->
   Bytes per valid line are $[120\ 80\ 40\ 30\ 120\ 0\ 10]$. How many entries are strictly above $0$, under a logical test?

   <details><summary>Answer</summary>

   $6$ — the zero-byte salad line fails the strict test; the survivors are $[120\ 80\ 40\ 30\ 120\ 10]$, six entries in stored order.

   </details>

4. <!-- q: open id="5d715884" -->
   A fresh line `delta GET /soup 200 60` is added as a valid ninth fixture line. State the new valid count, the new byte total, and the new first-ranked path, with the one addition that decides the ranking.

   <details><summary>Answer</summary>

   Model answer: valid count becomes $8$ and the total becomes $400 + 60 = 460$. The new path holds $60$ bytes, below `/menu` at $250$, so `/menu` stays first — the deciding comparison is $250$ against $60$, both asserted shapes from the modelled table.

   </details>

## Practice — independent task
<!-- bite: b97e7a09-fb72-4e82-858d-8f71c9add328 -->

1. Write the parse and aggregate stages as named `.m` files in your own folder, fragments first, with the contract in a comment above the refusal rule. Predict, on paper before running anywhere: valid count, refused count, running byte totals, and the ranked table.
2. Then fill the string splitting on your own machine, run where MATLAB or Octave is available, and compare against your predictions. Where no machine is available, keep the modelled traces as the record and say so beside them.

**Done when** your predictions name $7$ valid and $1$ refused, the running totals ending at $400$, the ranked table headed by `/menu` at $3$ entries and $250$ bytes with column sums $7$ and $400$, and every string spelling in your files is marked as a fragment until a real run replaces it.

## Tradeoffs, limits and extensions
<!-- bite: 1df4d710-cfd0-4c7c-8553-2f692dbd5484 -->

One pass buys agreement: because path, host and band tallies update together, their totals cross-check for free, at the price of holding three tallies in memory at once — trivial at fixture scale, a stated limit at log scale. The refusal rule trades completeness for a clean contract: five fields or nothing, which refuses the garbage line honestly and would also refuse a well-meaning line with an extra field. Extensions for a machine that can run the fragments — real file reading, timestamp fields, per-host ranking — build on the same contract; none of them changes the modelled counts asserted here, and none is claimed as run.

## Before moving on
<!-- bite: 4fe9c1c6-8d49-4d78-9d84-96573dcdcc22 -->

The capstone stands assembled on paper: eight lines in, seven valid entries aggregated in one pass to $400$ bytes, paths ranked from `/menu` at $250$ down to `/salad` at $0$, every number computed in Python and labelled modelled.

**Next:** [[languages/11-matlab/09-capstone-2-logwatch-mt-report-and-interchange|09 — Capstone 2: Logwatch-MT]] — because a ranked table still trapped in the Workspace helps no one: the next lesson writes it out as comma-separated text, reads it back, and accounts for every fraction the text keeps or loses.

## Related
<!-- bite: dfc498fd-6297-4f4a-94d6-074c34375232 -->

- [[languages/11-matlab/02-m-files|02 — M-Files]] — the script and function shapes this programme composes
- [[languages/11-matlab/03-programming-in-matlab|03 — Programming in MATLAB]] — matrices, logical selection and the one-pass loop
- [[languages/11-matlab/07-symbolic-maths|07 — Symbolic Maths]] — the previous lesson, whose exact-fraction discipline the shares here reuse
- [[languages/11-matlab/index|MATLAB]] — the subject page, with the route through all ten lessons

## About this lesson
<!-- bite: 5f47fd90-832e-4656-b3eb-2d9542b3728b -->

- **Not run yet:** no MATLAB, no Octave, no numpy and no sympy exist on the authoring machine (one bounded recheck: `which matlab octave` found nothing; `python3 -c "import numpy"` and `python3 -c "import sympy"` both fail; nothing was installed or downloaded), so every programme above is written-not-run ("should display/return" in spirit, labelled fragments in form) and every count was computed by a pure-Python model asserted in `scripts/diagrams/matlab_course.py` — $8$ fixture lines parsing to $7$ valid and $1$ refused, running byte totals $120, 200, 240, 270, 390, 390, 400$, ranked paths `/menu` $3$/$250$, `/beans` $1$/$80$, `/orders` $1$/$40$, `/missing` $1$/$30$, `/salad` $1$/$0$, hosts `alpha` $320$, `beta` $80$, `gamma` $0$, bands $200$: $4$/$360$, $300$: $1$/$0$, $400$: $1$/$30$, $500$: $1$/$10$, ranked matrix $5$ by $2$ with linear walk $[3\ 1\ 1\ 1\ 1\ 250\ 80\ 40\ 30\ 0]$ and shares $\frac{5}{8}, \frac{1}{5}, \frac{1}{10}, \frac{3}{40}, 0$ — asserted there before drawing, computed in Python, not MATLAB output. The pipeline picture was drawn with the script's graph flowchart from that modelled data; string-splitting spellings are fragments, and no parse run is claimed anywhere. A LIVE-style queue entry for this subject puts the first real MATLAB or Octave run of these fragments first among the risks, ahead of any string-operation check.
- **Level:** Advanced. Capstone 1 of 3 in [[languages/11-matlab/index|MATLAB]]: the independent assembly begins — parse and aggregate gathered from the named-snippet thread, under the subject's `[reference]` modelling honesty.
- **Sources:** planned from the SSG 340 (Technical Computing Laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
