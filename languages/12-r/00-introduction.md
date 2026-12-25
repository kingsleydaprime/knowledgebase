---
id: 3d50965e-0d01-4d7b-aade-c847a8a78a1f
---

# Introduction to R

**R is a programming language made for statistics: you load data, summarise and plot it, draw samples from any distribution, and fit models, in a few lines each.**

## Before you start
<!-- bite: 05c8d8f6-0dd0-4ab6-9aa9-9ee00057fbad -->

You should be comfortable reading a small table of numbers and saying what a row and a column are, and know what an average is. No other programming language is assumed. [[programming-fundamentals/index|Programming Fundamentals]] covers the ideas every language shares if you want them first.

By the end of this lesson you can:

- say what R is for: statistics, data and simulation, rather than apps or websites;
- name the route through this subject, from setting up R through vectors and data frames, sampling, probability and fitting models, to the capstone;
- say what you will build: Logwatch, an R program that counts, simulates, fits and reports;
- know what to have ready before [[languages/12-r/01-installing-and-setting-up-r|lesson 01]], which installs R and RStudio.

## What R is
<!-- bite: f6676c9e-f6f6-4ebb-be25-e07acafea9ef -->

Why would anyone learn a language just for statistics? Because in R the statistics is already there. Statisticians at the University of Auckland started R in the early 1990s as a free version of an older language called S, and it is now kept by a core team and a huge community. Means, medians, standard deviations, random draws from a normal distribution, a straight-line fit with its error check: each is one built-in function, not a library you hunt for.

R works on **whole columns of data at once**. Data arrives as one column per variable (names in one column, scores in another), and you ask questions of a whole column: add $10$ to every score, keep only the rows that passed, average the column. Packages from CRAN, R's official archive of more than 20,000 add-ons, cover almost every statistical method ever published.

R is used in universities, medicine, banks and government statistics offices. It is not built for phone apps or websites; for those you would pick another language.

## Think of it like this
<!-- bite: 46fb3fa4-d468-4f08-be52-8afb50c7fd7b -->

Think of a lab bench already stocked for one kind of experiment. The scales, the measuring cylinders and the record book are on the bench before you arrive, so you start measuring at once instead of building the equipment. R is that bench for statistics: the tools for summarising, sampling and fitting are already laid out.

**Where the analogy stops working.** A bench is only good for its one experiment. R is a full programming language too, with loops, functions and files, so you can build your own tools on the bench when the stocked ones are not enough. [[languages/12-r/03-control-structures-functions-and-the-apply-family|Lesson 03]] teaches that part.

## The key ideas, before you start
<!-- bite: 57fe7dff-cd3f-452e-92b0-ddf44dcfbbfa -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Everything is a vector.** A single number is a vector of length one, and vectors count from 1 ([[languages/12-r/02-vectors-and-data-frames|lesson 02]]).
2. **A data frame holds a table.** Columns are reached by name and rows by position, like a spreadsheet ([[languages/12-r/02-vectors-and-data-frames|lesson 02]]).
3. **Work on whole vectors at once.** Adding two vectors adds them item by item, and the apply family runs a function across a whole collection without a loop ([[languages/12-r/02-vectors-and-data-frames|lesson 02]] and [[languages/12-r/03-control-structures-functions-and-the-apply-family|lesson 03]]).
4. **Randomness can be simulated.** R draws samples from distributions, so you can test an idea many times over ([[languages/12-r/04-sampling-from-distributions|lesson 04]] and [[languages/12-r/05-probability-ideas-in-r|lesson 05]]).
5. **Models are fitted to real data.** You describe a relationship, R fits it, and you read how well it fits ([[languages/12-r/06-modelling-real-data|lesson 06]]).

## What you'll learn in this subject
<!-- bite: 08c8ab3e-f2ba-46e7-bf91-7c8b500dbe7a -->

This subject has six lessons and a three-part capstone. Read them in order: the set-up and the vector lessons are the ground every later lesson stands on.

1. Installing R and RStudio, recording the version, and running a first script from an `r-course` project.
2. Vectors and data frames: the console, indexing from 1, recycling, and taking a table apart by column, row and test.
3. Control structures, functions and the apply family: `if`, loops, your own functions, and `sapply`.
4. Sampling from distributions: Bernoulli, geometric, Poisson, Gaussian and gamma draws.
5. Probability ideas in R: conditioning, sums of random values and the law of large numbers, seen by simulation.
6. Modelling real data: fitting a line, checking its residuals, and knowing when not to extrapolate.

Then a three-part capstone, [[languages/12-r/07-capstone-1-parsing-and-aggregating-logwatch|Capstone 1]], [[languages/12-r/08-capstone-2-simulating-the-success-rate|2]] and [[languages/12-r/09-capstone-3-fitting-and-reporting-logwatch|3]], where you build Logwatch, a program that parses a web server's log into a data frame, totals it, simulates its success rate, fits a trend and writes a report; and an [[languages/12-r/interview/index|interview bank]] for when you can build and want to explain it under questions.

By the end you should be able to take a table of numbers, say what it shows, test an idea about it by simulation, and fit and check a simple model.

**Have ready for [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]:** a computer where you can install programs (Windows, macOS or Linux), and about half an hour. [[languages/12-r/01-installing-and-setting-up-r|Lesson 01]] installs R and RStudio; nothing needs installing before it.

## Check your understanding
<!-- bite: d0dbd86f-a355-498f-9066-e5bae30c8059 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7ca13871" -->
   A student wants to average a column of exam scores, draw 1,000 random samples from a normal distribution, and fit a straight line to some lab readings. Which language is this subject's fit for that work?

   - [x] R, because those statistical tools are built in
   - [ ] R, because it is the usual choice for phone apps
   - [ ] None: each of those needs a separate paid program

   <details><summary>Answer</summary>

   R. Means, random draws and line fits are each a built-in function. R is not aimed at phone apps.

   </details>

2. <!-- q: gap id="8e81a9f5" answers="CRAN" -->
   R's official archive of add-on packages, with more than 20,000 of them, is called ___.

   <details><summary>Answer</summary>

   CRAN, the Comprehensive R Archive Network. R itself is downloaded from it too.

   </details>

3. <!-- q: open id="cd6c0c56" -->
   In your own words, what does it mean that R works on whole columns at once?

   <details><summary>Answer</summary>

   Model answer: you give R a whole column of values and one instruction, such as add 10 or take the average, and it applies it to every value without you writing a loop. Data is stored one column per variable, so most questions are about a whole column.

   </details>

## Before moving on
<!-- bite: 210c28ab-0ab7-4f9d-9a4e-d2af981aea4b -->

Done when you can say, in your own words, what R is for, what working on whole columns means, and the order of the lessons from setting up to fitting models.

**Next:** [[languages/12-r/01-installing-and-setting-up-r|01 — Installing and Setting Up R]] — it installs R and RStudio, records the version, and runs your first script.

## Related
<!-- bite: 1afa23ce-6c97-43e9-9939-96ff4aa27542 -->

- [[languages/index|Languages]] — the course map for every language subject.
- [[languages/12-r/01-installing-and-setting-up-r|01 — Installing and Setting Up R]] — the next lesson: install R and RStudio, run a first script.
- [[languages/11-matlab/index|MATLAB]] — the other numerical language in this course, built around matrices.

## About this lesson
<!-- bite: c282784d-90d8-4737-832c-a1009446002a -->

**Level:** Beginner. **Covers:** what R is for, the route through the subject and its capstone, and what to have ready before [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]. **Sources:** the R subject index, its lessons, and r-project.org (about R, CRAN).
