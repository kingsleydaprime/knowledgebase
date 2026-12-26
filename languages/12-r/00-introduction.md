---
id: 3d50965e-0d01-4d7b-aade-c847a8a78a1f
---

# Introduction to R

**R is a programming language made for statistics: you load data, summarise and plot it, draw samples from any distribution, and fit models, in a few lines each.**

## Before you start
<!-- bite: 05c8d8f6-0dd0-4ab6-9aa9-9ee00057fbad -->

You need two small things: you can read a table of numbers and say what a row and a column are, and you know what an average is. Nothing else is assumed — no other programming language. If you want the ideas every language shares, [[programming-fundamentals/index|Programming Fundamentals]] covers them first.

By the end of this lesson you can:

- say what R is for: statistics, data and simulation, rather than apps or websites;
- name the route through this subject, from setting up R through vectors and data frames, sampling, probability and fitting models, to the capstone;
- say what you will build: Logwatch, an R program that counts, simulates, fits and reports;
- know what to have ready before [[languages/12-r/01-installing-and-setting-up-r|lesson 01]], which installs R and RStudio.

## What R is
<!-- bite: f6676c9e-f6f6-4ebb-be25-e07acafea9ef -->

Why learn a whole language just to ask questions of numbers? Because in R, the asking is already built in.

**Statistics** means collecting numbers and asking questions of them: what is the average score? How many passed? Are taller players likely to score more? In R those questions take one line each. The average of a column is one built-in function. A **distribution** — a rule that says how likely each value is — can be drawn from in one line. A **model** — a simple rule that describes how one thing moves with another, like a straight line through a scatter of points — can be fitted, and its fit checked, in a few lines.

R was started in the early 1990s at the University of Auckland, in New Zealand, as a free version of an older language called S. A core team keeps it, and a huge community adds to it. The add-ons live in **CRAN**, R's official archive, which holds more than 20,000 of them and covers almost every statistical method ever published.

R also works on **whole columns at once**. Your data usually arrives as one column per variable — names in one column, scores in another — and you ask the question of the whole column: add $10$ to every score, keep only the rows that passed, average the column. RStudio and universities use it this way every day, and so do medicine, banks and government statistics offices. It is not built for phone apps or websites. For those, pick another language.

## Think of it like this
<!-- bite: 46fb3fa4-d468-4f08-be52-8afb50c7fd7b -->

Think of a lab bench already stocked for one kind of experiment. The scales, the measuring cylinders and the record book are on the bench before you arrive. So you start measuring at once, instead of building the equipment first. R is that bench, for statistics: the tools for summarising, sampling and fitting are already laid out.

**Where the analogy stops working.** A bench is only good for its one experiment. R is a full programming language too, with loops, functions and files, so when the stocked tools are not enough, you can build your own on the bench. [[languages/12-r/03-control-structures-functions-and-the-apply-family|Lesson 03]] teaches that part.

## The key ideas, before you start
<!-- bite: 57fe7dff-cd3f-452e-92b0-ddf44dcfbbfa -->

Five ideas carry the whole subject. You do not need to remember them yet; each one gets its own lesson, named in brackets.

1. **Everything is a vector.** A vector is an ordered list of values. A single number is a vector of length one, and the places in a vector are counted from 1 — that counting is called **indexing** ([[languages/12-r/02-vectors-and-data-frames|lesson 02]]).
2. **A data frame holds a table.** Columns are reached by name and rows by position, like a spreadsheet ([[languages/12-r/02-vectors-and-data-frames|lesson 02]]).
3. **Work on whole vectors at once.** Adding two vectors adds them item by item. And the apply family runs one function over a whole collection, without a loop ([[languages/12-r/02-vectors-and-data-frames|lesson 02]] and [[languages/12-r/03-control-structures-functions-and-the-apply-family|lesson 03]]).
4. **Randomness can be simulated.** To **simulate** means to copy a real process inside the computer, many times over. R draws samples from distributions, so you can test an idea on copies instead of waiting for the real thing ([[languages/12-r/04-sampling-from-distributions-1|lesson 04]] and [[languages/12-r/06-probability-ideas-in-r-1|lesson 06]]).
5. **Models are fitted to real data.** You describe a relationship, R fits it, and you read how well the fit worked ([[languages/12-r/08-modelling-real-data-1|lesson 08]]).

## What you'll learn in this subject
<!-- bite: 08c8ab3e-f2ba-46e7-bf91-7c8b500dbe7a -->

Read the lessons in order. The set-up lesson and the vector lessons are the ground every later lesson stands on.

1. Installing R and RStudio, recording the version, and running a first script from an `r-course` project.
2. Vectors and data frames: the console, indexing from 1, recycling, and taking a table apart by column, row and test.
3. Control structures, functions and the apply family: `if`, loops, your own functions, and `sapply`.
4. Sampling from distributions, in two parts: Bernoulli, binomial and geometric draws; then Poisson, Gaussian and gamma draws with worked examples.
5. Probability ideas in R, in two parts: conditioning, Bayes, convolution and the law of large numbers; then the worked examples.
6. Modelling real data, in two parts: generated data, least squares and residuals; then fitting by hand.
7. The capstone, in three parts (below).

## The capstone and what to have ready
<!-- bite: 96b768c4-3e19-4fd8-943c-04ded234da5f -->

After lesson 8 comes a three-part capstone: [[languages/12-r/10-capstone-1-parsing-and-aggregating-logwatch|Capstone 1]], [[languages/12-r/11-capstone-2-simulating-the-success-rate|2]] and [[languages/12-r/12-capstone-3-fitting-and-reporting-logwatch|3]]. There you build **Logwatch**, a program that reads a web server's log file into a data frame, totals it, simulates its success rate, fits a trend and writes a report. A web server log, here, is the text file a server writes every time it answers somebody — one line per visit.

An [[languages/12-r/interview/index|interview bank]] waits at the end, for when you can build Logwatch and want to explain it under questions.

**Have ready for [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]:** a computer where you can install programs — Windows, macOS or Linux — and about half an hour. Nothing needs installing before [[languages/12-r/01-installing-and-setting-up-r|Lesson 01]]; it does the installing itself.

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
