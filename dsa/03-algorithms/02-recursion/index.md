# Recursion

**Recursion is solving a problem by having a function call itself on a smaller copy of the same problem.**

The first lesson teaches the technique, the second teaches how to price it, and the third is the shortcut for when the shape is standard. [[09-recursion-and-the-call-stack|Programming Fundamentals covers the mechanics]]: what a frame is, how a call returns. This section is about recursion as a **problem-solving and cost-analysis technique**: how to break a problem down so a recursive solution exists, and how to get from recursive code to a complexity. Nearly everything later in this subject is a recursion with a particular shape, so this is the section they all point back to.

## What you'll be able to do

By the end of this section you will be able to:

- write a recursive function from three questions: base case, recursive case, progress;
- say why a recursion's time is its call count and its space is its depth, and fix repeated subproblems with memoisation;
- turn recursive code into a recurrence, draw its recursion tree and sum the work level by level;
- apply the Master Theorem, and spot the cases where it does not apply.

## The lessons

1. [[01-recursion-fundamentals|01 — Recursion Fundamentals]] — the three questions that produce a recursive function; base case, recursive case and progress; winding and unwinding through the call stack; why space is the *depth* and time is the *call count*; the three ways recursion fails; and memoisation as the fix for repeated subproblems — 2,692,537 calls down to 59.
2. [[02-recursion-trees-and-recurrences|02 — Recursion Trees and Recurrences]] — turning code into $T(n) = aT(n/b) + f(n)$; drawing the tree; computing nodes, size and work at level $k$; **the three cases — leaves dominate, levels equal, root dominates**; subtractive recurrences; the substitution method; and the doubling test for checking a complexity claim without reading the code.
3. [[03-the-master-theorem|03 — The Master Theorem]] — the same three cases as a theorem with precise conditions; what "polynomially larger" means and why Case 3 needs it; the regularity condition; and **the three situations where the theorem genuinely fails**, including the $n\log n$ trap that produces a confidently wrong answer.

## The thread through all three

**Recursion is induction executed by a machine.** The base case is the base step, the recursive case is the inductive step, and progress is what guarantees the two meet. That is why the method for writing one is three questions rather than a mental trace — you are constructing a proof, and a proof does not require you to picture every case.

**The cost of a recursion is a recurrence, and a recurrence is a tree.** Once you can compute the work at an arbitrary level, every divide-and-conquer complexity in the subject falls out of the same three-way comparison. Merge sort's $n\log n$, binary search's $\log n$, tree traversal's $n$ and Strassen's $n^{2.807}$ are four readings of one table.

**Time and space are different questions.** Naive Fibonacci at $n=30$ makes 2.7 million calls at a depth of 30. The call count is the time; the depth is the memory, and the stack is a small fixed resource — about 996 usable frames in CPython by default. This is why [[01-depth-first-search|DFS]] ships in a recursive and an iterative form.

**The routing question for everything downstream is: do the recursive calls overlap?**

1. If two branches ever solve the identical subproblem, cache it — you are in [[15-dynamic-programming|dynamic programming]], and the cache is the whole algorithm.
2. If they never do, a cache is pure overhead, and you are in [[04-divide-and-conquer|divide and conquer]] or [[01-depth-first-search|traversal]].
3. If the recursion makes a choice and then *undoes* it, you are in [[14-backtracking|backtracking]].

## Question banks

One bank per lesson: micro-questions with the answers hidden behind toggles, for closed-book recall rather than reading. Method explained in [[dsa/02-data-structures/01-arrays-qb|the arrays bank]].

- [[01-recursion-fundamentals-qb|Recursion Fundamentals: question bank]]
- [[02-recursion-trees-and-recurrences-qb|Recursion Trees & Recurrences: question bank]]
- [[03-the-master-theorem-qb|The Master Theorem: question bank]]

---

## Related

- [[03-algorithms/index|Algorithms]] — the parent section
- [[01-complexity-analysis/index|Complexity Analysis]] — the measuring system these lessons extend
- [[04-divide-and-conquer|Divide and Conquer]] — the technique these recurrences describe
- [[15-dynamic-programming|Dynamic Programming]] — memoisation, generalised
- [[14-backtracking|Backtracking]] — recursion that undoes its choices
- [[09-recursion-and-the-call-stack|Programming Fundamentals: recursion and the call stack]] — the mechanics, if they are still shaky
- [[05-induction-and-recursion|Discrete maths: induction and recursion]] — the proof side

## About this section

- **Level:** beginner to advanced. Recursion Fundamentals starts at beginner; the Master Theorem ends at advanced.
- **Sources:** written against a Codility course, then checked against the NeetCode 150 list; the proof side is in Discrete maths: induction and recursion.
- **Checked:** every lab was run and its expected output taken from that run:

| Lesson | What the lab demonstrates |
| :--- | :--- |
| [[01-recursion-fundamentals\|01 — Recursion Fundamentals]] | `sys.getrecursionlimit()` reports 1,000 but only **996** frames are usable; naive Fibonacci making 242,785 calls for **26** distinct subproblems; a base case the argument steps over, failing on odd input only; and a tail call blowing the stack, because Python does not eliminate them |
| [[02-recursion-trees-and-recurrences\|02 — Recursion Trees and Recurrences]] | the level-by-level work table for five recurrences, each matching its **exact** closed form; and the doubling test returning 2.00 for linear, 4.00 for quadratic, 3.02 for $n^{\log_2 3}$, and a slowly-falling 2.2 for $n\log n$ |
| [[03-the-master-theorem\|03 — The Master Theorem]] | each case's verdict checked against measured work; Strassen's constant ratio to $n^{2.807}$ holding at 2.32; and the $n\log n$ gap case measuring 2.55/2.49/2.44 — **distinguishable from the wrong answer by the numbers alone** |
