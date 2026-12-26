---
id: 1590fc60-6bf6-4c4d-871d-4edc2c59b0b8
---

# Installing and Setting Up R

**Setting up R means installing R itself, then RStudio to work in, recording the version, making an `r-course` project, and running a first script.**

## Before you start
<!-- bite: 3a4db843-cb65-4e0b-8c41-c051f6224998 -->

[[languages/12-r/00-introduction|00 — Introduction to R]] said what R is for and what to have ready. No R is assumed yet. Step 1 first checks what your machine already has, before anything gets installed.

After this lesson you will be able to:

1. Install R and RStudio on Windows, macOS or Linux, in the right order, and record the version.
2. Type lines in the console and predict which ones print.
3. Make an RStudio project and run a saved script three ways.
4. Install a package once and load it in each session.

## What R is
<!-- bite: c79b3ccf-33fd-4b5e-9aa8-3e12b7f5c3a1 -->

What exactly do you install, to "get R"? Two separate programs. **R** is the language itself: the program that reads your lines and runs them. You download it from **CRAN**, R's official archive. On its own, R gives you a plain **console** — a text screen where you type one line, press Enter, and see the answer. **RStudio**, made by the company Posit, is the program most people work in. It puts a script editor, the console, your variables and your plots on one screen. RStudio starts R for you, so it needs R installed first.

## Think of it like this
<!-- bite: 7279fed4-5685-4a5e-867d-5cb35e49ef6c -->

Think of a car's engine and its dashboard. The engine (R) does all the work. The dashboard (RStudio) gives you the steering wheel, the gauges and the mirrors in one place. A dashboard with no engine goes nowhere — which is why R is installed first.

**Where the analogy stops working.** You can drive R with no dashboard at all. Open the plain text screen where commands are typed — a **terminal** — and run `R` or `Rscript` in it. Servers do exactly that every day. RStudio is a convenience, not part of R.

## Where we stopped
<!-- bite: a257decd-2a28-415b-900f-748365d94b69 -->

Nothing exists yet, and maybe no R either. By the end of this lesson, an RStudio project called `r-course/` will hold `hello.R` — a first script — run from RStudio and from a terminal. [[languages/12-r/02-vectors-and-data-frames|Lesson 02]] adds `first_script.R` beside it, and later lessons keep adding scripts to the same project.

## Terms used in this lesson
<!-- bite: 6054dd06-c3c5-484a-b804-d7d4a66b9f3d -->

1. **CRAN**: This is short for the Comprehensive R Archive Network. It is the official home where R and its add-on packages are downloaded from.
2. **Console**: The part of R that reads one typed line, runs it, and shows the result. The prompt `>` is it waiting for a line.
3. **Script**: A plain text file of R lines, ending in `.R`, run top to bottom when asked. Typed console lines are not kept. A script is kept.
4. **RStudio project**: A folder with an `.Rproj` file in it. Opening the project makes that folder R's working folder, so files are found by name.
5. **Package**: An add-on bundle of functions, downloaded from CRAN. `install.packages()` downloads it once. `library()` loads it into each session.

## Step 1: Install R, then RStudio
<!-- bite: 506acb41-0483-410a-8aed-d90263c10a08 -->

First check, do not assume. Open a terminal and run `R --version`. If it prints a version, R is already there — skip to RStudio. Otherwise install **R first**:

- **Windows:** `winget install RProject.R`, or from [cran.r-project.org](https://cran.r-project.org) pick **Download R for Windows → base** and run the installer with its defaults.
- **macOS:** the `.pkg` installer from CRAN (pick **arm64** for Apple silicon, **x86_64** for older Intel Macs), or `brew install --cask r`.
- **Ubuntu or Debian:** `sudo apt install r-base`. CRAN's Ubuntu page can also add its own trusted shelf of packages, if you want the newest R.
- **Fedora:** `sudo dnf install R`.

Then install **RStudio Desktop** (free) from [posit.co/download/rstudio-desktop](https://posit.co/download/rstudio-desktop/): `winget install Posit.RStudio` on Windows, `brew install --cask rstudio` on macOS, or the `.deb` / `.rpm` file on Linux.

**Done when** RStudio opens and its Console pane shows a line starting `R version` and a `>` prompt.

## Step 2: Record your version, and what each version brought
<!-- bite: 09c7225a-2e88-4c6e-a90d-4f6c1ae6e308 -->

In the Console, type:

```r
R.version.string
```

Write the answer down. R releases a new `4.x` version every April, with small fixes in between. A few releases change what code you can copy:

| Version | Brought |
|---|---|
| 3.0 (2013) | vectors longer than about 2 billion values |
| 4.0 (2020) | `data.frame()` keeps text as text (no longer turns it into factors), raw strings `r"(...)"` |
| 4.1 (2021) | the **native pipe** `\|>` and the short function form `\(x) x + 1` |
| 4.2 (2022) | UTF-8 text on Windows; an `if` given more than one TRUE/FALSE value is an error |

Two words in that table, explained: a **factor** is R's older way of storing labels — like `"male"` and `"female"` — as numbered categories, and **UTF-8** is the standard code computers use to store text, so words in many languages display properly. Code written before 4.0 may expect text columns to be factors. So check a tutorial's date before you copy from it.

**Done when** your version string is written down and you can name the version that brought `|>`.

## Step 3: Set up your editor: RStudio
<!-- bite: 3d8ac2ef-b17f-4a19-98d7-abe15cb88d73 -->

RStudio is the editor this subject assumes. (Posit's newer **Positron**, and VS Code with the **R** extension, work too.) Its screen is split into four parts called **panes** — a pane is one section of the screen:

- **Source** (top left): your scripts. It appears once a file is open.
- **Console** (bottom left): the `>` prompt, where lines run.
- **Environment** (top right): every variable you have made, with its value.
- **Files / Plots / Help** (bottom right): the project's files, your plots, and the help pages.

Learn three keys now: `Ctrl+Enter` (macOS `Cmd+Enter`) runs the current line of a script; `Ctrl+Shift+S` (`Cmd+Shift+S`) **sources** the whole file — runs every line in it; and `?mean` in the Console opens the help page for `mean`.

**Done when** you can point at all four panes and open the help page for `mean`.

## Step 4: Make an `r-course` project
<!-- bite: 33d59185-3088-4a7b-88fe-3e4ac7f1b955 -->

Click **File → New Project… → New Directory → New Project**, name it `r-course`, choose where it lives, and click **Create Project**. RStudio restarts R inside the new folder and makes `r-course.Rproj`. Now check where R is working:

```r
getwd()
```

It should print a path ending in `r-course`. "wd" means working directory — the folder R looks in when you name a file. Next time, open the project by double-clicking `r-course.Rproj`, and R starts in the right folder again.

**Done when** `getwd()` ends in `r-course` and the Files pane shows `r-course.Rproj`.

## Step 5: The console: a bare line prints, assignment does not
<!-- bite: 1691a46e-ab57-4316-870b-64ddf3e5b354 -->

Type each line in the Console. Predict first what each one shows:

```r
1 + 2
x <- 5
x * 2
```

`1 + 2` should print `[1] 3`. The `[1]` says the answer starts at item 1 — every value in R is a vector, so every answer is numbered from its first item. `x <- 5` stores $5$ under the name `x` and prints nothing; `x` then appears in the Environment pane. That storing is called **assignment**. `x * 2` should print `[1] 10`.

**Done when** you can say which of the three lines printed nothing, and see `x` in the Environment pane.

## Step 6: Save and run a first script
<!-- bite: baf7e47c-ab2b-45b9-8de1-dafc2636158a -->

Click **File → New File → R Script**, type these lines, and save as `hello.R` in `r-course`:

```r
# hello.R: a first script
# R version: (paste your R.version.string here)
scores <- c(12, 18, 15, 9)
cat("Hello from R\n")
print(mean(scores))
```

Predict the output, then run it three ways:

1. Click **Source**. It should print `Hello from R` and then `[1] 13.5`, because $(12 + 18 + 15 + 9) / 4 = 54 / 4 = 13.5$.
2. Put the cursor on a line and press `Ctrl+Enter`: just that line runs.
3. In a terminal inside `r-course`: `Rscript hello.R` prints the same two lines.

**Done when** all three ways run and print what you predicted.

## Worked example 1: will this tutorial run on my R?
<!-- bite: 247a5bea-bd84-4d2b-bf8f-f781281550c9 -->

Your `R.version.string` says `R version 4.0.5`. A tutorial's first line is:

```r
c(12, 18, 15, 9) |> mean()
```

Decide from the version table, one step at a time:

1. The line uses the native pipe `|>`.
2. The table says `|>` came in **4.1**.
3. Your R is 4.0.5, which is older than 4.1.

**Answer:** it fails with an `unexpected '>'` error, because R 4.0 reads `|` and `>` as two separate symbols. Install the current R (Step 1), or write `mean(c(12, 18, 15, 9))` instead.

## Worked example 2: why didn't my script print?
<!-- bite: 2662e640-eb9d-4a54-9ce6-2606d556bffc -->

A classmate's script ends with the bare line `mean(scores)` instead of `print(mean(scores))`. Trace what each way of running it shows:

1. **`Ctrl+Enter` on that line**: the line runs as if typed in the Console, and a bare line prints: `[1] 13.5`.
2. **`Rscript hello.R` in a terminal**: Rscript prints bare lines too: `[1] 13.5`.
3. **The Source button**: it runs `source("hello.R")`, which does **not** print bare lines. Nothing appears for that line.

**Answer:** wrap what you want shown in `print()` (or `cat()` for plain text), and the script prints the same way however it is run.

## Worked example 3: a package that isn't there
<!-- bite: 9cfc21fd-f877-4a54-ba5e-166e4155deef -->

You type `library(ggplot2)` and get:

```text
Error in library(ggplot2) : there is no package called 'ggplot2'
```

Read it one piece at a time:

1. **`library(ggplot2)`** loads a package that is already installed.
2. **`there is no package called 'ggplot2'`**: it is not installed yet.
3. The fix is `install.packages("ggplot2")` **once** (note the quotes), which downloads it from CRAN.
4. Then `library(ggplot2)` works, and you run `library()` again in **each new session**.

**Answer:** install once per machine, load once per session. Put `install.packages()` in the Console, not in your script, so the script does not download it every run.

## The R in this lesson
<!-- bite: 05398f71-c73c-43f7-8976-57e77d274762 -->

1. **`R.version.string`**: the check-and-record habit.
2. **`getwd()`**: the folder R is working in.
3. **`<-`**: assignment, which prints nothing; a bare line prints with `[1]` in front.
4. **`print()` and `cat()`**: show a value, or plain text, from a script.
5. **`Rscript file.R`**: run a script from a terminal.
6. **`install.packages("name")` and `library(name)`**: install once, load each session.
7. **`?name`**: the help page for a function.

## Common pitfalls and traps
<!-- bite: bc121a12-2624-417c-8605-1a67b0524abc -->

1. **Installing RStudio without R.** RStudio says it cannot find R. Install R first, then reopen RStudio.
2. **Working outside the project.** `read.csv("data.csv")` cannot find a file that is in `r-course` when R is working somewhere else. Open `r-course.Rproj` so `getwd()` is the project folder.
3. **Bare lines in a sourced script.** The Source button does not print them. Use `print()`.
4. **`install.packages()` inside a script.** It re-downloads every run. Install in the Console once.
5. **Forgetting the quotes.** `install.packages(ggplot2)` fails; the name needs quotes there, while `library(ggplot2)` works without them.

## Check your understanding
<!-- bite: e53764c0-6d89-4948-8aa7-70f02b8f62f3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4b0c4e81" -->
   You installed RStudio, and it says it cannot find R. What is missing?

   - [x] R itself, which RStudio starts but does not contain
   - [ ] A package from CRAN
   - [ ] An RStudio project

   <details><summary>Answer</summary>

   R itself. RStudio is an editor that starts R; install R from CRAN first, then reopen RStudio.

   </details>

2. <!-- q: exact id="6819e877" answer="4.1" accept="R 4.1|4.1.0" -->
   Which R version brought the native pipe `|>`?

   <details><summary>Answer</summary>

   4.1, in 2021.

   </details>

3. <!-- q: mcq id="cdf313dc" -->
   You type `x <- 5` in the Console. What does it show?

   - [ ] `[1] 5`
   - [x] Nothing; `x` appears in the Environment pane
   - [ ] `x = 5`

   <details><summary>Answer</summary>

   Nothing. Assignment stores the value silently; typing `x` on its own would print `[1] 5`.

   </details>

4. <!-- q: gap id="c0aaaf0b" answers="library" -->
   A package is installed once with `install.packages()`, then loaded in each new session with ___().

   <details><summary>Answer</summary>

   `library()`, as in `library(ggplot2)`.

   </details>

5. <!-- q: exact id="2858e8db" answer="13.5" -->
   `scores <- c(12, 18, 15, 9)`. What number does `print(mean(scores))` show?

   <details><summary>Answer</summary>

   $13.5$: $(12 + 18 + 15 + 9) / 4 = 54 / 4 = 13.5$, printed as `[1] 13.5`.

   </details>

6. <!-- q: open id="c2e9c129" -->
   Why does an RStudio project help when your script reads a data file by name?

   <details><summary>Answer</summary>

   Model answer: opening the project makes its folder R's working directory, so a file name like `data.csv` is looked for in the project folder. Without it, R may be working in your home folder and cannot find the file.

   </details>

## Check your understanding: worked problems
<!-- bite: 42112e1f-be3a-4023-b635-4d48efa2725a -->

1. <!-- q: exact id="05543f2d" answer="20" -->
   A script holds `marks <- c(14, 22, 26, 18)` and `print(mean(marks))`. What number should it print?

   <details><summary>Answer</summary>

   $20$: $(14 + 22 + 26 + 18) / 4 = 80 / 4 = 20$.

   </details>

2. <!-- q: mcq id="7fb92fb1" -->
   Your R is 4.0.2 and a tutorial uses `\(x) x * 2`. What happens?

   - [x] It fails: that short function form came in 4.1
   - [ ] It works: it has been in R since 3.0
   - [ ] It works only inside RStudio

   <details><summary>Answer</summary>

   It fails. `\(x)` came with the native pipe in 4.1; on 4.0 write `function(x) x * 2`.

   </details>

3. <!-- q: mcq id="5d72d481" -->
   A script's last line is the bare `mean(scores)`. You click **Source**. What prints for that line?

   - [ ] `[1] 13.5`
   - [x] Nothing
   - [ ] An error

   <details><summary>Answer</summary>

   Nothing. Source runs the file without printing bare lines; `Ctrl+Enter` or `Rscript` would print it. Use `print()` to be sure.

   </details>

4. <!-- q: open id="4590f2b4" -->
   A classmate puts `install.packages("ggplot2")` at the top of every script. What would you suggest, and why?

   <details><summary>Answer</summary>

   Model answer: run `install.packages("ggplot2")` once in the Console and keep only `library(ggplot2)` in the script. Installing downloads the package from CRAN every time the script runs, which is slow and needs the internet; loading is all the script needs.

   </details>

## Practice — independent task
<!-- bite: dfa6cae9-e9aa-4921-be0d-847eefad56d2 -->

1. Paste your `R.version.string` into the comment at the top of `hello.R`.
2. Change `scores` to four marks of your own, predict the mean on paper, then Source the script and compare.
3. Remove `print()` from the last line, Source again, then run it with `Rscript hello.R`, and note which way printed the mean.
4. Install one package with `install.packages("ggplot2")` in the Console, then load it with `library(ggplot2)`.

**Done when** your version is recorded, the mean matches your prediction, you can say which way of running skipped the bare line, and `library(ggplot2)` runs without an error.

## Your project so far
<!-- bite: 7166100e-264a-4e10-b376-283a109a7e8e -->

```text
r-course/
├── r-course.Rproj          ← lesson 01: opens R in this folder
└── hello.R                 ← lesson 01: a first script
```

RStudio also adds a hidden `.Rproj.user/` folder of its own settings; R may write `.Rhistory` there too.

## Tradeoffs, limits and extensions
<!-- bite: 8b791a42-cbb5-48c5-a2a5-c47030c436bc -->

**R plus RStudio is two installs, but after that the statistics is all built in.** That is R's set-up strength. The costs are real, too:

- R holds all your data in its memory while it works, so very large files need care, or other tools.
- The language has odd corners: indexing from 1, two assignment signs (`<-` and `=`), and three ways to run a script that print differently.
- Packages update often, so a script that ran last year may need an older package version. The `renv` package records the versions a project used.

Python with pandas does much of the same work, and is the more general language. R stays ahead for statistics teaching, published methods and quick plots.

## Before moving on
<!-- bite: e7002351-07cc-43ab-9a5a-6dccb3fdd62e -->

R and RStudio are installed and the version recorded, `r-course` is a project, the console prints bare lines and stays quiet on assignment, `hello.R` runs three ways, and packages install once and load each session. The `scores` vector in `hello.R` is the first of many: what R can do with a whole vector at once is the next lesson.

**Next:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]] — indexing from 1, recycling, and taking a table apart by column, row and test.

## Related
<!-- bite: 0ef63c32-fb5c-4c5c-96e3-33770cb0a3ca -->

- [[languages/12-r/00-introduction|Introduction to R]] — what R is for, and the route through this subject
- [[languages/12-r/index|R]] — the subject page
- [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]] — the same steps for the other common data language

## About this lesson
<!-- bite: 1b867264-0d52-4417-b301-86313847f6cd -->

- **Not run yet:** the authoring machine has no R (`which R Rscript` found nothing), so the console lines and `hello.R` are what they should print (`[1] 3`, `[1] 10`; `Hello from R` then `[1] 13.5`), not what they printed. The install commands for each system, the RStudio steps, the error messages and the Source-versus-Rscript printing are written from R's and Posit's documentation, for your machine.
- **Level:** Beginner. Installing R and RStudio, the version, an RStudio project, the console, a first script run three ways, and packages.
- **Sources:** cran.r-project.org (R installation and administration, R NEWS), posit.co (RStudio Desktop and IDE user guide).
