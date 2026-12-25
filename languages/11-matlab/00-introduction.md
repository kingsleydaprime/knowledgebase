---
id: 0100d668-7b14-4614-bc38-975842784dfd
---

# Introduction to MATLAB

**MATLAB is a programming environment built for numbers, where you work with matrices, plot the results, and reach for specialist toolboxes when a problem needs them.**

## Before you start
<!-- bite: b9b2ff29-3e8c-49d8-812f-f8a9d3adfbd8 -->

With that understood, the useful preparation is modest. Be comfortable reading a table of numbers and a simple graph. No earlier programming experience is assumed, because the route teaches programming after setting up and saved files.

By the end of this lesson you can:

- say what MATLAB is for, numerical work with matrices, plots and engineering toolboxes rather than general app building;
- name the route, from setting up MATLAB and saved script files through programming and visualisation to toolboxes, outside connections and symbolic maths;
- say what you will write and draw, namely short saved scripts and functions, plots of data and functions, and later examples that work with symbols instead of only numbers;
- know what to have ready before [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]], which gets MATLAB or Octave running.

## What MATLAB is
<!-- bite: 17448317-43c4-4f33-b73c-036b43d46d16 -->

You type maths on matrices, which are tables of numbers treated as single working objects, plot the results, and reach for toolboxes for control, signals and more. In short: calculation, picture and specialist extension belong together.

The word environment matters. The first lesson sets MATLAB up and tours the desktop, the command window and the workspace, the places where you type, see inputs and inspect what is currently held. Only after that does the route move to saved script and function files, then to programming with variables, matrices, loops, conditions and functions. In other words, the subject starts by showing you where work happens before asking you to save and structure that work.

No wider claim is needed here.

## Think of it like this
<!-- bite: a431a2eb-4f4c-45ae-be74-9a853eb7cd6b -->

Think of a well-equipped workbench for someone who works with numbers all day. The calculator is built in, the graph paper is already squared, and the special instruments are in labelled drawers ready to pull out. You still have to decide what you are making, but you do not have to build the bench before you can start measuring.

Where the analogy stops working is that a bench mostly holds objects, while MATLAB also remembers your working and lets you save repeatable steps. The script lessons turn a one-off calculation into something you can run again. The toolbox lessons then add specialist drawers for areas such as control and signals, and the final lesson steps away from measuring with numbers at all and works with symbols.

## The key ideas, before you start
<!-- bite: 7458e1fa-4816-427e-bf14-7d0e9108c44c -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Everything is a matrix.** Even a single number is a $1 \times 1$ matrix, and most operations work on whole matrices ([[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]).
2. **Your work is saved in M-files.** Scripts and functions live in files you can run again ([[languages/11-matlab/02-m-files|lesson 02]]).
3. **Work on whole arrays instead of loops.** One line on a whole array is shorter and usually faster than a loop over its items ([[languages/11-matlab/03-programming-in-matlab|lesson 03]]).
4. **Plot to see what the numbers say.** A chart shows a trend or a mistake faster than a table ([[languages/11-matlab/04-visualisation|lesson 04]]).
5. **Toolboxes add specialist tools.** Signal processing, symbolic maths and others are add-ons you reach for when a problem needs them ([[languages/11-matlab/05-toolboxes|lesson 05]] and [[languages/11-matlab/07-symbolic-maths|lesson 07]]).

## What you'll learn in this subject
<!-- bite: f7458d8a-677b-44aa-8864-076b62779497 -->

This subject has seven lessons and a three-part capstone. Setting up comes before saved files, saved files before programming, and programming before the richer visualisation and toolbox work.

1. Installing and setting up MATLAB (or the free GNU Octave): the version, the desktop, the command window and the workspace, and a first script.
2. Saved script and function files: keeping work so it can be run again.
3. Programming in MATLAB: variables, matrices, loops, conditions and functions.
4. Visualisation: plotting data and functions in two and three dimensions.
5. Toolboxes: the add-on collections engineers use most.
6. Connecting to external applications: calling, and being called by, other programs and systems.
7. Symbolic maths: algebra and calculus with symbols instead of numbers.

Then a three-part capstone, [[languages/11-matlab/08-capstone-1-logwatch-mt-parse-and-aggregate|Capstone 1]], [[languages/11-matlab/09-capstone-2-logwatch-mt-report-and-interchange|2]] and [[languages/11-matlab/10-capstone-3-logwatch-mt-fit-and-plot|3]], where you build Logwatch-MT, a program that parses log lines, totals and ranks them, writes a report, and fits and plots a curve; and an [[languages/11-matlab/interview/index|interview bank]] for when you can build and want to explain it under questions.

That route takes you from opening MATLAB to repeatable numerical work, then to pictures and specialist tools.

**Have ready for [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]:** a computer (Windows, macOS or Linux) and about half an hour, and find out whether your university gives you a MATLAB licence. Without one, [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]] installs the free GNU Octave or uses MATLAB Online; nothing needs installing before it.

## Check your understanding
<!-- bite: 421fe737-da4e-4600-ac68-404252453f8c -->

Try each one before you open the answer.

1. <!-- q: mcq id="19dad7dd" -->
   An engineer has a table of measurements, wants to calculate with it as a matrix, plot the result, and later reach for control or signals tools. Which environment matches this subject's purpose?

   - [x] MATLAB, because it is built for matrix maths, plotting and specialist toolboxes
   - [ ] Swift, because it is Apple's language for iPhone and Mac apps
   - [ ] Kotlin, because it is the recommended language for Android apps

   <details><summary>Answer</summary>

   MATLAB. The subject is built around numerical work on matrices, plots and toolboxes, not around building phone apps.

   </details>

2. <!-- q: gap id="c90ddf93" answers="matrices" -->
   In this subject, maths is typed on ___, plot results are inspected, and toolboxes are reached for when a specialist problem appears.

   <details><summary>Answer</summary>

   Matrices. Working with tables of numbers as single objects is central to MATLAB.

   </details>

3. <!-- q: open id="c8fbbe7e" -->
   In your own words, why does the route start with the desktop and the command window before saved files and programming?

   <details><summary>Answer</summary>

   Model answer: you need to know where work happens first: where you type, where the values you made are held, and where files are kept. Saved files then make that work repeatable, and programming builds on both.

   </details>

## Before moving on
<!-- bite: 368f3844-9966-4467-a4f8-6446a5da3e22 -->

Done when you can summarise, in your own words, what MATLAB is for, and name the seven lessons in order.

**Next:** [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]] — it gets MATLAB or Octave running, tours the desktop, and runs your first script.

## Related
<!-- bite: 7623f399-967f-4b4d-a1cb-cff53f8ce4c8 -->

- [[languages/index|Languages]] — the course map for every language subject.
- [[languages/11-matlab/01-installing-and-setting-up-matlab|01 — Installing and Setting Up MATLAB]] — the next lesson: get MATLAB or Octave, tour the desktop, run a first script.

## About this lesson
<!-- bite: 8da4a4ef-7d1b-4c67-bf4e-07b040865626 -->

**Level:** Beginner. **Covers:** what MATLAB is for, the seven-lesson route and the capstone, and what to have ready before [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]. **Sources:** the MATLAB subject index, planned on 2026-12-05 from the SSG 340 Technical Computing Laboratory outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide, and lesson 01 in this subject.
