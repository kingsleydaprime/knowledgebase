---
id: 7bec727b-3332-4211-b395-f82007b5e31f
---

# Planning Before You Type

**Planning before you type means understanding the problem and sketching a solution before you open the editor.**

## What planning before you type is
<!-- bite: b9fc7fb6-a05c-496b-933d-3f902b09c979 -->

What goes wrong when you start typing straight away?

The instinct when given a problem is to open an editor and start typing. For anything past twenty lines, this reliably produces code you rewrite three times, discover a missing case halfway through, and then bolt something on at the end.

**Most professional programming time goes to thinking, reading and deciding rather than typing** — see [[software-engineering/01-what-software-engineering-is|what software engineering is]].

## Understand the problem first
<!-- bite: a4b44d8e-3c9f-436f-acb2-f2a27baa087d -->

Sounds trivial. It's the step most often skipped, and skipping it means building the wrong thing correctly — the most expensive failure available.

Before anything else, answer:

- **What are the inputs?** What types, what ranges, where do they come from?
- **What are the outputs?** Exactly what shape?
- **What are the rules?** How does one become the other?
- **What are the edge cases?** Empty, zero, one, huge, negative, missing, malformed
- **What should happen when it goes wrong?**

**Then do one example by hand.** Take a real input, work out the correct output on paper, and keep it — it's your first test case, and it will catch more than you expect.

**If you can't do it by hand, you cannot write code for it.** That's not an insult; it's a useful signal. It means the problem isn't understood yet, and no amount of typing will fix that.

## Decomposition
<!-- bite: 8dc98397-7b4c-4dfb-b811-3f97a6aab60a -->

Break the problem into pieces small enough to hold in your head, then check the pieces still compose.

*"Build a program that reads a CSV of student marks and prints a report"* is not one problem:

1. Read the file
2. Parse each line into fields
3. Convert marks from text to numbers
4. Handle rows that are malformed
5. Calculate the average per student
6. Assign a grade from the average
7. Format the output
8. Print it

**Each of those is a [[programming-fundamentals/08-functions|function]], and now each is small enough to be obviously right.** You can also write and test them one at a time, in any order, rather than having a program that either works completely or not at all.

**The failure mode is splitting along the wrong seam** — pieces that need to know too much about each other. If step 5 needs to understand the file format, the split was wrong.

## Pseudocode
<!-- bite: ad0492b1-ddfb-410e-bc62-d8967e7fb06f -->

**Pseudocode is your solution written in structured English**, ignoring syntax entirely. No semicolons, no exact function names, nothing that runs.

```text
FUNCTION calculate_grade(marks):
    IF the list is empty:
        RETURN "No marks"

    total = 0
    FOR each mark in marks:
        add mark to total

    average = total / number of marks

    IF average >= 90: RETURN "A"
    ELSE IF average >= 80: RETURN "B"
    ELSE IF average >= 70: RETURN "C"
    ELSE: RETURN "F"
```

**Why bother when you could write the real thing?**

**It separates two hard problems.** *What should happen* and *how do I say it in this language* are both difficult. Doing them simultaneously is why beginners get stuck — the logic evaporates while you're looking up how to write a loop.

**It's fast to change.** Spotting a missing case in pseudocode costs a crossed-out line. Spotting it in written code costs a refactor.

**It exposes the gaps.** Writing the above, you're forced to decide about the empty list — a decision the English description let you skip, and one that would have crashed later.

**It survives a language change.** The pseudocode is the same for Python, Java or Go.

**It's language-independent, so it's how you talk to other people about code** — which is most of what a technical discussion is.

## Flowcharts
<!-- bite: b91aff09-46d7-4475-a846-3ff743462061 -->

For anything with branching that's hard to follow in prose, a diagram is better than words:

```text
      ┌──────────┐
      │  start   │
      └────┬─────┘
           ▼
    ┌──────────────┐
    │ read number  │
    └──────┬───────┘
           ▼
      ╱──────────╲
     ╱  n > 100?  ╲──── no ──┐
     ╲            ╱          │
      ╲──────────╱           ▼
           │ yes      ┌─────────────┐
           ▼          │ print "low" │
    ┌─────────────┐   └──────┬──────┘
    │ print "high"│          │
    └──────┬──────┘          │
           └────────┬────────┘
                    ▼
                 ┌──────┐
                 │ end  │
                 └──────┘
```

Rectangles for actions, diamonds for decisions, arrows for flow.

**What flowcharts are uniquely good at is showing you a path you forgot.** Every diamond has two arrows out. If one leads nowhere, you've found a missing case *before* writing it — and missing branches are exactly the class of bug that produces silent wrong answers.

Don't diagram everything. Diagram the part where the branching is genuinely confusing.

## Working top-down
<!-- bite: 4671b5c5-243f-460b-94a7-7d328c475cc8 -->

Write the shape first, in terms of functions that don't exist yet:

```python
def main():
    data = read_file("marks.csv")
    students = parse_students(data)
    report = build_report(students)
    print(report)
```

That's the whole program, and it's readable before any of it works. Then implement each function — and each is small, isolated, and testable on its own.

**This is the same abstraction move as everything else in the course**: decide what the pieces *are* before deciding how they work. Its practical benefit is that you can stop at any point with something coherent, rather than a half-written monolith.

## How much planning is right
<!-- bite: b1b5b56b-180f-403a-8130-3e082005c2a9 -->

**Judgement, not rule.** Planning a ten-line script is waste. Not planning a five-hundred-line program is worse waste.

A workable calibration:

| Size | Planning |
|---|---|
| Under ~20 lines | Just write it |
| A function with real branching | A few lines of pseudocode |
| A program with several parts | Decompose into functions, sketch the main flow |
| Anything with tricky logic | Pseudocode it, plus a flowchart for the tricky part |
| Anything you'll maintain | The above, plus write down *why* you chose this shape |

**The signal that you under-planned is rewriting.** If you're restructuring a third time, stop typing and go back to paper.

**The signal that you over-planned is a perfect design for a problem you don't understand yet.** For anything genuinely unfamiliar, writing a rough version to *learn the problem* and then throwing it away is legitimate and often faster. The mistake is keeping it.

## Write it down for later
<!-- bite: 8883183c-d452-4e47-b1a5-994a0491cc9b -->

A note about *why* — why this structure, what else you considered, what constraint forced it — costs two minutes and saves an hour when you or someone else comes back in three months. The code shows *what*; only you know *why*, and you will not remember.

At professional scale this becomes an architecture decision record → [[concepts/01-best-practices/05-documentation-practices|documentation practices]].

## Check your understanding
<!-- bite: 15aa01c1-0527-40cf-be68-1656454fe2e5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2ff44a86" -->
   You've been asked to write a program, and you can't work out the right output for one example input by hand. What does that tell you?

   - [ ] You should start coding and figure it out as you go
   - [x] The problem isn't understood yet, so more typing won't help
   - [ ] The problem is too hard for a program
   - [ ] You need a faster language

   <details><summary>Answer</summary>

   You don't understand the problem yet. If you can't do it by hand, you can't write code for it. Go back to the inputs, outputs, rules and edge cases. When you can do one example on paper, keep it as your first test case.

   </details>

2. <!-- q: mcq id="66a9dcc4" -->
   A program reads a CSV of student marks and prints a report. The "calculate average" function has to know which column number the marks are in and how the file is quoted. What is wrong?

   - [ ] Nothing; functions should know everything they might need
   - [x] The problem was split along the wrong seam, so pieces know too much about each other
   - [ ] The average should be calculated before reading the file
   - [ ] It should be one big function instead

   <details><summary>Answer</summary>

   Wrong seam. The averaging step should get a list of numbers and know nothing about the file format. Parsing belongs in its own piece, so each one can be understood and tested alone.

   </details>

3. <!-- q: open id="5939189d" -->
   Give two reasons for writing pseudocode before real code, rather than going straight to the real thing.

   <details><summary>Answer</summary>

   Any two of these:

   - It separates two hard problems: what should happen, and how to say it in this language. Doing both at once is why beginners get stuck.
   - It is cheap to change. A missing case costs a crossed-out line, not a refactor.
   - It exposes gaps, such as forcing you to decide what an empty list should do.
   - It works the same for any language, so you can use it to talk about code with other people.

   </details>

4. <!-- q: exact id="abb39c69" answer="2" -->
   In a flowchart, how many arrows leave every decision diamond?

   <details><summary>Answer</summary>

   2, one for yes and one for no. If one of them leads nowhere, you've found a missing case before you wrote any code.

   </details>

5. <!-- q: mcq id="1b4fb10e" -->
   You are restructuring the same program for the third time. What does the lesson say this means?

   - [ ] You planned too much
   - [x] You planned too little, so stop typing and go back to paper
   - [ ] The language is wrong for the problem
   - [ ] This is normal and needs no change

   <details><summary>Answer</summary>

   You under-planned. Repeated rewriting is the signal. The opposite signal, a perfect design for a problem you don't understand yet, means you over-planned.

   </details>

6. <!-- q: open id="404e1baa" -->
   This is a top-down `main` function. What is the benefit of writing it before any of the four functions it calls exist?

   ```python
   def main():
       data = read_file("marks.csv")
       students = parse_students(data)
       report = build_report(students)
       print(report)
   ```

   <details><summary>Answer</summary>

   The whole program's shape is decided and readable before any detail is written. Each function is then small, separate and testable on its own, and you can stop at any point with something coherent rather than a half-written block of code. It's the same move as the rest of the course: decide what the pieces are before how they work.

   </details>

## Related
<!-- bite: 83f1e0fe-bd71-472b-aa21-dc3f39e9cc11 -->
- [[programming-fundamentals/08-functions|functions]] — what decomposition produces
- [[programming-fundamentals/12-choosing-what-to-build-next|what to build next]] — where to apply this
- [[software-engineering/02-the-software-development-lifecycle|the SDLC]] — this, at professional scale
- [[architecture/01-system-design-fundamentals/01-how-to-approach-system-design/index|how to approach system design]] — this, at system scale
- [[learning/index|how I learn]] — the board-and-notebook version of the same instinct

## About this lesson
<!-- bite: 6b1906a4-ebcb-4a31-bdac-51af70611194 -->

**Level:** Beginner. **Covers:** Pseudocode, flowcharts, decomposition — the part that feels like not-programming and is where most of the quality comes from.

*Source: [reference] — from the freeCodeCamp Introduction to Programming course.*
