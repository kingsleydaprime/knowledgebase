# Trees

**A tree is a structure for data that branches: one root, and every other item hangs under exactly one parent.**

"Tree" is a shape, not one structure. A dozen different things are trees, built for different jobs, and the word alone tells you almost nothing. The lessons separate the general idea from the particular structure this course is built on, so that "binary search tree" never has to carry all the meaning at once.

## What you'll be able to do

By the end of this section you will be able to:

- use the tree vocabulary correctly, including height versus depth;
- name the five binary-tree shapes and say why a complete tree needs no pointers;
- search, insert into and delete from a binary search tree, and explain why each costs $O(h)$;
- show, with a measurement, how sorted input turns a search tree into a list.

## Reading order

1. [[01-trees|01 — Trees]] — what a tree is, the vocabulary, the height-versus-depth trap, and a catalogue of **the kinds of tree** with what each is for
2. [[02-binary-trees|02 — Binary Trees]] — at most two children; the five shapes (full, perfect, complete, balanced, degenerate) each with an implementation; and why a complete tree needs no pointers
3. [[03-binary-search-trees|03 — Binary Search Trees]] — the ordering rule, search, insert and delete, the ADT, self-balancing, and why every cost is $O(h)$ rather than $O(\log n)$
4. [[04-traversal/index|04 — Traversal]] — a folder: the three depth-first orders, and level-order

## The one idea that runs through all of it

**A tree's cost is its height, and its height is not guaranteed.**

Every binary search tree operation is $O(h)$. When the tree is balanced, $h \approx \log_2 n$ and a million items are 20 comparisons away. When it is degenerate, $h = n$ and the same structure is a [[../04-linked-lists|linked list]] with extra steps.

Degeneracy is not a rare accident — **inserting already-sorted data causes it every time**, and sorted input is the most common input there is. That single fact is why self-balancing trees exist, and why the lab in lesson 3 builds the same keys two ways and measures the difference.

## Where the other tree-shaped structures live

Two more structures are trees but have their own lessons, because what makes them interesting is not their treeness:

- [[../07-heaps|07 — Heaps & Priority Queues]] — a complete binary tree with a much weaker ordering rule, stored in a flat array.
- [[../08-tries|08 — Tries / Prefix Trees]] — a tree where the **path** spells a word rather than any node holding one.

And [[../09-graphs/03-subgraphs-trees-and-forests|the graphs folder]] defines a tree without a root at all — connected and acyclic — which is where the $n-1$ edge count and the one-path-between-any-two-nodes property actually come from.

## Question banks

One bank per lesson: micro-questions with the answers hidden behind toggles, for closed-book recall rather than reading. Method explained in [[dsa/02-data-structures/01-arrays-qb|the arrays bank]].

- [[01-trees-qb|Trees: question bank]]
- [[02-binary-trees-qb|Binary Trees: question bank]]
- [[03-binary-search-trees-qb|Binary Search Trees: question bank]]
- [[04-traversal/index|04 — Traversal]] — banks for that folder's lessons

---

## Related

- [[../index|Data Structures]] — the parent section
- [[../09-graphs/index|Graphs]] — the general case; a tree is a graph with no cycles
- [[databases/index|Databases]] — where B-trees and B+ trees take these ideas to disk

## About this section

- **Level:** intermediate.
- **Sources:** written against a Codility course, then checked against the NeetCode 150 list.
- **Checked:** the lab in lesson 03 builds the same keys two ways and measures the difference in height.
- **Not covered yet:** building a self-balancing tree; lesson 03 describes AVL and red-black trees but does not implement their rotations.
