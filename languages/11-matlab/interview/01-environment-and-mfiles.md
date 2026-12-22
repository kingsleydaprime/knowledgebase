---
id: d589e89c-9a98-4289-8d84-b38dc9b1a605
kind: interview-bank
---

# MATLAB Interview Questions: Environment and M-Files

MATLAB interviews test whether you can say where code runs, what it leaves behind, and what a silent line did — not whether you remember a menu layout. No MATLAB or Octave exists on the recording machine for this subject, so every programme below is a labelled fragment, written-not-run, and every value is a modelled trace asserted in `scripts/diagrams/matlab_course.py`, labelled modelled-not-MATLAB. Say "should display" and "should return" out loud; that honesty is part of the answer, not a hedge under it. The subject stays `[reference]` exactly as [[languages/11-matlab/index|the MATLAB course]] states it.

## The desktop and the Workspace

### Five desktop places
<!-- q: interview id="28c14d7b" level="beginner" hot="2" -->

Name the desktop places, and say which one answers each job: what am I holding, try one line once, keep this for tomorrow, show a picture?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Five places: Command Window, Workspace, Current Folder, Editor, Figure window — $5$ jobs, one each.
- "What am I holding?" is the Workspace: live variables by name and size, emptied when MATLAB closes.
- "Try one line once" is the Command Window: typed lines run at once under the `>>` prompt and keep nothing unless named.
- "Keep this for tomorrow" is a saved `.m` file in the Current Folder, written in the Editor; kept there, it is found by name.
- A picture goes to a Figure window, which only appears when a plot command asks for it — its absence before that is normal.

```matlab
% Fragment shape only, modelled-not-MATLAB: type in the Command Window,
% inspect in the Workspace, save in the Current Folder, edit in the Editor.
x = 5        % fragment: should display in the Command Window, live in the Workspace
```

**Follow-up:** You close MATLAB and reopen it. What survived, and what did not?

**Detail worth adding:** Only saved files survived. The Workspace is live memory, so typed lines and their variables are gone unless saved as `.m` files — that limit is exactly why the next lesson saves the tour as `build_table.m` ([[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]]).

**Revise:** [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]].

</details>

### A fresh tour trace
<!-- q: interview id="acd6dd81" level="intermediate" hot="2" -->

Fresh numbers, modelled: `a = 6`, then `b = a*4`, then `M = [2 5 1; 9 3 4];` with a semicolon, then a bare `5*6`. Predict the Workspace and which lines display.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `a` should hold $6$ and display; `b` should hold and display $a \times 4 = 24$.
- The `M` line stores silently because of the trailing semicolon: no display, but `M` is in the Workspace, sized $2$ by $3$.
- The bare `5*6` has no name on the left, so it should display under `ans` and `ans` should hold $30$.
- Four variables afterwards: `a`, `b`, `M`, `ans`. The display pattern is on, on, off, on — modelled, not a captured run.

```matlab
% Fragment, written-not-run; modelled trace asserted in the diagram script.
a = 6
b = a*4
M = [2 5 1; 9 3 4];   % semicolon: stored, not displayed (modelled)
5*6                   % bare expression: should land in ans
```

**Follow-up:** Which line would you delete to make the tour quietest without losing `M`?

**Detail worth adding:** Add semicolons to the named lines; the stored values do not change. The semicolon is an echo rule only — it never stops storage, which is the single most misread line in the first lesson ([[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]]).

**Revise:** [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]].

</details>

### Semicolon echo suppression
<!-- q: interview id="7b732681" level="beginner" hot="2" -->

A line ending in a semicolon prints nothing. Is that a failed line, and how do you tell in the room?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- No: a trailing semicolon suppresses the display, not the storing.
- The check is the Workspace: the named variable is there by name and size whether or not anything printed.
- Without the semicolon the Command Window should display the value every time — noise when a programme builds table after table.
- In the modelled tour the echo pattern is on, on, off, on for four lines, and the silent line is the only semicolon line.

**Follow-up:** A bare expression with a semicolon — what changes, and where does the answer go?

**Detail worth adding:** The value still lands in `ans`; only its display is suppressed. Silent never means absent — check the Workspace before retyping a line that printed nothing ([[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]]).

**Revise:** [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]].

</details>

### The automatic ans
<!-- q: interview id="1f4bc7c0" level="beginner" hot="1" -->

A bare `5*6` is typed, then later a bare `2*9`. What does `ans` hold after each, and why is `ans` a bad shelf?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A bare expression stores under the automatic name `ans`: after `5*6`, `ans` should hold $30$.
- The next bare expression overwrites it: after `2*9`, `ans` should hold $18$, and $30$ is gone unless named.
- So `ans` is a one-off convenience for a quick check, never a place to keep a result you still need.
- Anything that matters gets a real name on the left: `b = a*4`, not a bare product.

```matlab
% Fragments, written-not-run; both values modelled in the diagram script.
5*6        % should display ans = 30
2*9        % should display ans = 18, overwriting the first
```

**Follow-up:** Where do named answers live instead, and which pane lists them?

**Detail worth adding:** Named values live in the Workspace, listed by name and size. The tour's four held names — `a`, `b`, `M`, `ans` in the fresh trace above — show the split: three named, one automatic and disposable ([[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]]).

**Revise:** [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]].

</details>

### Clear names, not the window
<!-- q: interview id="435a242a" level="intermediate" hot="2" -->

The Workspace holds `a`, `b`, `M` and `ans`. What do `clc` and `clear b` each do, and how many variables remain after each?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `clc` clears the Command Window text only: modelled Workspace change is none, still $4$ variables.
- `clear b` removes the one named variable: $4$ variables become $3$ (`a`, `M`, `ans`).
- `clear` with no name removes every variable — a different, blunter tool.
- Neither spelling touches saved files in the Current Folder.

```matlab
% Fragments only, stated rules; counts modelled in the diagram script.
clc        % window text: cleared    (fragment)
clear b    % variable b: removed     (fragment)
clear      % every variable: removed (fragment)
```

**Follow-up:** You tidy the window before a demo. Did you just delete your variables?

**Detail worth adding:** No — window and Workspace are different places cleared by different spellings. Confusing them is the classic first-week accident, and the modelled counts ($4$ after `clc`, $3$ after `clear b`) are the safe way to learn it without a machine ([[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]]).

**Revise:** [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]].

</details>

## Scripts, functions and files

### Script workspace against function workspace
<!-- q: interview id="548837f6" level="intermediate" hot="2" -->

A script sets `scratch = 77`. A function sets `scratch = 77` inside and returns nothing called `scratch`. After each, what does the caller hold?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The script runs in the caller's Workspace, so `scratch` holding $77$ is still there after it ends — scripts leak by design.
- The function runs in its own Workspace: inputs arrive as copies, scratch variables die when it ends, and only named outputs cross back.
- So after the function, the caller holds no new `scratch` — functions seal by design.
- Reach for a function precisely when a helper must not redecorate your Workspace mid-calculation.

```matlab
% build_table shape (script fragment) vs double_row shape (function fragment),
% written-not-run. Caller row [4 7 1] is copied in; caller keeps [4 7 1].
function doubled = double_row(r)   % fragment spelling: own Workspace
doubled = 2*r;                     % modelled: [4 7 1] should become [8 14 2]
end
```

**Follow-up:** The function above is called with no name on the left. What happens to its answer?

**Detail worth adding:** Uncaught outputs are dropped by rule: the caller must catch the doubled row, as `doubled = double_row([4 7 1])` does in the modelled trace. That the caller's row still reads $[4\ 7\ 1]$ afterwards is the copy-in agreement working ([[languages/11-matlab/02-m-files|02 — M-Files]]).

**Revise:** [[languages/11-matlab/02-m-files|02 — M-Files]].

</details>

### Two answers in one bracket
<!-- q: interview id="acaff591" level="intermediate" hot="1" -->

`stats2` returns a sum and a count together. On $[4\ 7\ 1]$, what should each hold, and what does catching only the first do?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Modelled on $[4\ 7\ 1]$: the sum is $4 + 7 + 1 = 12$, the count is $3$.
- Both travel in one bracketed return, `[s, n] = stats2([4 7 1])`, because the first line promised both before the equals sign.
- Catching only `s = stats2(...)` hands back $12$ alone; the count is dropped by rule, not by accident.
- The function's own Workspace held copies; the caller's $[4\ 7\ 1]$ is untouched.

```matlab
% Fragment spelling, written-not-run; values modelled-not-MATLAB.
function [s, n] = stats2(v)   % fragment: two outputs promised in brackets
s = sum(v);                   % modelled on [4 7 1]: 12
n = length(v);                % modelled on [4 7 1]: 3
end
```

**Follow-up:** Why bracket the outputs at all — why not return a row of two numbers?

**Detail worth adding:** Brackets name the contract. A row return would force the caller to remember positions; bracketed outputs let the call site catch both, catch one, or drop the rest deliberately ([[languages/11-matlab/02-m-files|02 — M-Files]]).

**Revise:** [[languages/11-matlab/02-m-files|02 — M-Files]].

</details>

### Help by name, help by job
<!-- q: interview id="3194c4f8" level="beginner" hot="1" -->

You need a function that shifts a curve sideways but you do not know its name. Which help spelling fits, and what is it given?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `lookfor` fits: it searches by keyword words describing the job, not by a function name you do not have.
- `help` prints a short text summary for a name you already know; `doc` opens the fuller reference page for a known name.
- All three are labelled fragments here: spellings for your machine to answer, with no answer text promised from the authoring machine.
- The habit is to ask from inside the room — help is one spelling away, without leaving MATLAB to hunt elsewhere.

```matlab
% Fragments only, written-not-run: three help shapes for your machine.
help plot          % fragment: short summary, known name
doc plot           % fragment: full page, known name
lookfor sideways   % fragment: keyword search by job, name unknown
```

**Follow-up:** By what rule do you choose between the three spellings?

**Detail worth adding:** Name known: `help` for a summary, `doc` for the full page. Name unknown: `lookfor` with job words. The choice is about what you know, not about which is "better" ([[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]]).

**Revise:** [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]].

</details>

### Comments that document a function
<!-- q: interview id="aebe29f6" level="beginner" hot="0" -->

What do `%` lines, `%{` blocks and a `%NAME` opening comment each do, and which one doubles as help text?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A `%` line comment is text for the next human reader; MATLAB ignores it completely.
- `%{` to `%}` wraps a block paragraph of explanation — $2$ comment forms in all.
- Opening `%NAME ...` lines directly under a function's first line are its help text: `help double_row` shows those lines, stated as a rule for your machine to confirm.
- Comments explain intent to a reader; they never change what runs, and a file whose comments only repeat the code adds nothing.

```matlab
function doubled = double_row(r)   % fragment shape, written-not-run
%DOUBLE_ROW Double every entry of the row handed in.
doubled = 2*r;
end
```

**Follow-up:** Why keep the help lines in capitals with the function name first?

**Detail worth adding:** Because that is the shape the help lookup reads back. Placed under the first line and led by the name, the comment becomes the function's own documentation where the next reader looks first ([[languages/11-matlab/02-m-files|02 — M-Files]]).

**Revise:** [[languages/11-matlab/02-m-files|02 — M-Files]].

</details>

### Names that find each other
<!-- q: interview id="7c2b8bd2" level="intermediate" hot="1" -->

`double_row.m` contains `function doubled = double_it(r)`. A call to `double_row([1 2 3])` should do what, and what are the two fixes?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It should fail to find the function under that name: the function name on the first line must match the file name.
- Fix one: rename the function inside to `double_row`, so file and function agree.
- Fix two: rename the file to `double_it.m` and call that name instead.
- The neighbouring rule is location: the file must sit in the Current Folder or on the path, or a perfect file is indistinguishable from a missing one.

```matlab
% Fragment shapes only, stated rules for your machine, written-not-run.
% double_row.m holding function double_it: the call cannot find it.
% doubled = double_row([1 2 3]);   % fragment: name mismatch by rule
```

**Follow-up:** The names match, but the folder is neither the Current Folder nor on the path. Now what?

**Detail worth adding:** Saved is not the same as found. Work from that folder as the Current Folder, or put the folder on the path — the two fixes for an unfound file, exactly parallel to the two fixes for a mismatched name ([[languages/11-matlab/02-m-files|02 — M-Files]]).

**Revise:** [[languages/11-matlab/02-m-files|02 — M-Files]].

</details>

## Related
<!-- bite: 16cce837-4781-4b87-89af-92b5a5f75a79 -->

- [[languages/11-matlab/interview/index|MATLAB interview prep]] — how this bank fits the round
- [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]] — the desktop, the tour and the clearing spellings
- [[languages/11-matlab/02-m-files|02 — M-Files]] — scripts, functions and file organisation
- [[languages/11-matlab/index|MATLAB]] — the subject page, with the route through all ten lessons
