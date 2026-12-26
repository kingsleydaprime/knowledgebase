---
id: 7669869f-1575-4bb8-a61e-476ec0ed48db
---

# NASTRAN

**NASTRAN reads a plain text file that describes a structure, and writes back how far it moves and how hard it is stressed.**

## Before you start
<!-- bite: 993e5570-f1c1-48d8-9c71-c8816c523802 -->

- You can solve a small truss by hand: [[finite-element-method/02-truss-elements|Truss Elements]]. We will give NASTRAN the same wall bracket.
- You can open a terminal and run a command.

**After this lesson you will be able to:**

1. Name the three parts of a NASTRAN input file.
2. Write the file for a truss, one line per node, bar, support and load.
3. Read the results, and check them against a hand calculation.

## What NASTRAN is
<!-- bite: 180564d3-fdc6-4bb1-a765-e9ff53ddc96e -->

You solved two bars by hand, and it took a full page. An aeroplane wing has hundreds of thousands of elements. Who will do that one? In the 1960s, NASA had this same problem with its rockets, so it paid for a program that could solve any structure. That program is NASTRAN.

> **NASTRAN (NASA Structural Analysis) is a finite element program that takes a text file describing the nodes, elements, materials, supports and loads of a structure, and solves for its displacements, forces and stresses.**

It has no drawing screen of its own. It is a **solver**: text goes in, numbers come out. Engineers normally draw the part in another program, which writes the text file for them. But when something goes wrong, the person who can read that file is the one who finds the mistake. That will be you.

## Think of it like this
<!-- bite: 212e0ac6-ef8f-4104-9250-f6e97ac80774 -->

You send a tailor your measurements on paper: chest, sleeve, length, type of cloth. The tailor never sees you. If you write the sleeve wrongly, the shirt will be perfectly sewn, and it still won't fit.

NASTRAN is the tailor, and the input file is your paper.

Where it stops matching: a good tailor will call you if a sleeve looks like 3 metres. NASTRAN will sew it.

## Terms used in NASTRAN
<!-- bite: 2b80a04f-d4e7-4b45-8657-c3dcdbb1fb35 -->

1. **Input file**: This is also known as a **deck**. This is the text file you write. Its name usually ends in `.bdf` or `.dat`.
2. **Card**: This is one line of the deck that gives one fact, such as one node. The name is from the days when each line was a punched paper card.
3. **Field**: This is one item in a card. Here we separate fields with commas.
4. **Grid point**: This is NASTRAN's name for a node.
5. **Pre-processor**: This is a program where you draw the part and make the mesh. It writes the deck.
6. **Solver**: This is the program that does the sums. NASTRAN is one.
7. **Post-processor**: This is a program that draws the results in colour.

![The three programs in a row. A pre-processor writes the input deck, NASTRAN solves it, and a post-processor draws the results.](images/fem-nas-flow.svg)

## Which NASTRAN?
<!-- bite: df8f16ad-904d-4c80-91fb-e0467015978f -->

NASTRAN is now a family. They all read nearly the same deck.

| Program | What it is |
| --- | --- |
| **MSC Nastran** | Sold by the company that helped to build the first one for NASA |
| **Simcenter Nastran** | Sold by Siemens |
| **Autodesk Inventor Nastran** | Works inside a drawing program |
| **NASTRAN-95** | NASA's own old version, with its source code public |
| **MYSTRAN** | Free and open source. It reads NASTRAN decks, but it isn't NASTRAN itself |

The paid ones are used in industry. For practice at home, MYSTRAN is enough for everything in this lesson.

## The three parts of a deck
<!-- bite: 73ed5ead-67a2-477e-bee6-2455a5c80442 -->

Every deck has the same three parts, in this order:

1. **Executive control**: what kind of problem is this? It ends with the line `CEND`.
2. **Case control**: which loads and supports should be used, and which results should be printed? It ends with the line `BEGIN BULK`.
3. **Bulk data**: the structure itself, card by card. It ends with the line `ENDDATA`.

![A deck drawn as three stacked boxes. Executive control says which solution, case control picks loads, supports and results, and bulk data holds the grid points, bars, material, supports and loads.](images/fem-nas-deck.svg)

The kind of problem is a number, called the **solution sequence**:

| Line | Finds |
| --- | --- |
| `SOL 101` | Movements and stresses under steady loads |
| `SOL 103` | Natural frequencies of vibration |
| `SOL 105` | The load that causes buckling |

Our bracket has a steady load, so we want `SOL 101`.

## The cards on one page
<!-- bite: 5c09859d-2b13-459e-b69a-c9fb835cd436 -->

These seven cards describe any truss. A comma with nothing before the next comma means "use the default".

| Card | Fields, in order | Says |
| --- | --- | --- |
| `GRID` | number, (blank), x, y, z | where a node is |
| `CROD` | number, property number, node 1, node 2 | which nodes a bar joins |
| `PROD` | property number, material number, area | how thick the bar is |
| `MAT1` | material number, $E$, (blank), Poisson's ratio | what it is made of |
| `SPC1` | set number, directions, nodes… | which nodes can't move |
| `FORCE` | set number, node, (blank), size, x, y, z of the direction | the load |
| `ENDDATA` | | the end |

**Poisson's ratio** says how much a bar gets thinner when you stretch it. It is about 0.3 for steel. A truss doesn't use it, but the card wants it.

## How the cards point at each other
<!-- bite: fd85152c-fc3d-4515-a8ea-6cdf3c2959b8 -->

Each arrow means "names this card by its number":

![How the cards point at each other. A bar card names two node cards and one property card, and the property card names one material card. The support and load cards name node cards, and case control picks the supports and loads by their set numbers.](images/fem-nas-links.svg)

## Directions 1 to 6
<!-- bite: 2a86176b-267a-4fc8-9a16-d31c84c6145a -->

In NASTRAN every grid point can move in six ways, and each has a number:

- **1, 2, 3**: slide along $x$, $y$, $z$.
- **4, 5, 6**: turn about $x$, $y$, $z$.

![A grid point with six arrows. 1, 2 and 3 slide along x, y and z. 4, 5 and 6 turn about x, y and z.](images/fem-nas-six.svg)

So `SPC1,1,123456,1,2` means: in support set 1, hold directions 1 to 6 at nodes 1 and 2. They are fixed to the wall.

Our truss is flat, so node 3 may only slide along 1 and 2. The bars can't stop it from moving out of the page (3) or from spinning (4, 5, 6). We must hold those four ourselves: `SPC1,1,3456,3`. Forget this line, and the matrix can't be solved.

## Worked example 1: the wall bracket
<!-- bite: 77596762-c33c-422b-9aa2-1f2584f8efc6 -->

This is the bracket from the last lesson. Nodes 1 (0, 0) and 2 (0, 1500) are fixed to the wall, and node 3 (2000, 0) carries 12,000 N downwards. The bars have areas of 400 mm² and 625 mm², and $E = 200{,}000$ MPa.

![The wall bracket with each part labelled by its card: three grid points, two rods, a support card at the wall and a load card at node 3.](images/fem-nas-bracket.svg)

Type this into a file called `bracket.bdf`:

```text
$ Wall bracket. Units: N, mm, MPa
SOL 101
CEND
TITLE = WALL BRACKET
SUBCASE 1
  SPC = 1
  LOAD = 2
  DISPLACEMENT = ALL
  SPCFORCES = ALL
  STRESS = ALL
BEGIN BULK
$ nodes
GRID,1,,0.0,0.0,0.0
GRID,2,,0.0,1500.0,0.0
GRID,3,,2000.0,0.0,0.0
$ bars, their areas, and the steel
CROD,1,10,1,3
CROD,2,20,2,3
PROD,10,1,400.0
PROD,20,1,625.0
MAT1,1,200000.0,,0.3
$ supports
SPC1,1,123456,1,2
SPC1,1,3456,3
$ load
FORCE,2,3,,12000.0,0.0,-1.0,0.0
ENDDATA
```

A line that starts with `$` is a comment. And write `2000.0`, not `2000`, for every length, area and force. NASTRAN wants a decimal point in a number that measures something, and no point in a number that names something.

The deck is also here to download and compare: [bracket.bdf](https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/finite-element-method/data/bracket.bdf).

## Reading the deck line by line
<!-- bite: 3f42c724-f931-44f3-b9d3-45a223b8d81c -->

Let us follow bar 2 through the file:

1. `CROD,2,20,2,3`: bar 2 uses property 20, and joins nodes 2 and 3.
2. `PROD,20,1,625.0`: property 20 uses material 1, and its area is 625 mm².
3. `MAT1,1,200000.0,,0.3`: material 1 has $E = 200{,}000$ MPa.

So the program has $E$, $A$ and the two end positions. That is all you needed for $k = \dfrac{EA}{L}$, $c$ and $s$.

Now the load: `FORCE,2,3,,12000.0,0.0,-1.0,0.0`. In load set 2, at node 3, put 12,000 N in the direction (0, −1, 0), which is straight down. And `LOAD = 2` at the top switches that set on. Without it, the load sits in the file and does nothing.

## Running it
<!-- bite: b199d963-9874-428a-b86b-b233e53fbfa8 -->

With MYSTRAN installed, open a terminal in the folder that holds the deck, and run:

```bash
mystran bracket.bdf
```

Commercial versions work the same way: you give the program the name of the deck. The results go to a new text file, usually `bracket.f06`.

Open the `.f06` file and search for the word `FATAL` first. If it is there, the run failed, and the line beside it says why. If it isn't there, go on to the tables.

**Done when:** you have a `bracket.f06` with no `FATAL` in it.

## Reading the results
<!-- bite: 1f49e095-d47e-4c28-aedf-26a01616756d -->

The tables have long titles, but only a few numbers matter. For the bracket you should find these:

| Table | Row | Value |
| --- | --- | --- |
| Displacements | node 3, T1 | −0.4 mm |
| Displacements | node 3, T2 | −1.2 mm |
| Forces of single-point constraint | node 1, T1 | 16,000 N |
| Forces of single-point constraint | node 2, T1 and T2 | −16,000 N and 12,000 N |
| Stresses in rods | bar 1 | −40 MPa |
| Stresses in rods | bar 2 | 32 MPa |

- **T1** and **T2** are slides along directions 1 and 2, so they are our $u$ and $v$.
- **Forces of single-point constraint** are the reactions.
- Numbers print like `-1.200000E+00`. The `E+00` means "times 10 to the power 0", so this is −1.2. And `1.6E+04` is 16,000.

## Seeing the results
<!-- bite: daec1d51-40e5-4f02-a727-19f8eed03d56 -->

The orange arrows are the reactions, and the orange numbers are the movement of node 3:

![The bracket with the results on it. Node 3 moves 0.4 mm left and 1.2 mm down. Node 1 is pushed right with 16,000 N, and node 2 is pulled left with 16,000 N and up with 12,000 N.](images/fem-nas-results.svg)

They are the same numbers you got by hand. That is why the first model you give any new program should be one you can solve yourself.

## Three checks before you believe it
<!-- bite: 2b932cab-c45f-405a-a207-be5024ecd7ba -->

1. **Do the reactions balance the loads?** Up: 12,000 N from node 2 against 12,000 N down. Across: 16,000 N at node 1 against 16,000 N the other way at node 2. ✓
2. **Does it move the way you expect?** The load pushes down, and node 3 goes down. ✓
3. **Is the size sensible?** It moved 1.2 mm in a 2 m bracket. If it said 1.2 metres, a unit or an area is wrong.

NASTRAN never asks for your units. It only sees numbers. So choose one set and stay with it:

| Length | Force | $E$ and stress |
| --- | --- | --- |
| mm | N | MPa |
| m | N | Pa |

## Worked example 2: change the deck for three bars
<!-- bite: e0ff1e6c-cf1b-4f8c-aeb3-82185094fe60 -->

Now the three-bar hanger: nodes 1, 2 and 3 are on the ceiling at (−1200, 1600), (0, 1600) and (1200, 1600). Node 4 at (0, 0) carries 36,000 N downwards. The side bars have an area of 250 mm² and the middle bar 320 mm². Which lines change?

![The three-bar hanger with its node numbers. Nodes 1, 2 and 3 are on the ceiling and node 4 carries the load.](images/fem-nas-three.svg)

Only the bulk data changes. The top part stays the same, apart from the title.

```text
GRID,1,,-1200.0,1600.0,0.0
GRID,2,,0.0,1600.0,0.0
GRID,3,,1200.0,1600.0,0.0
GRID,4,,0.0,0.0,0.0
CROD,1,10,1,4
CROD,2,20,2,4
CROD,3,10,3,4
PROD,10,1,250.0
PROD,20,1,320.0
MAT1,1,200000.0,,0.3
SPC1,1,123456,1,2,3
SPC1,1,3456,4
FORCE,2,4,,36000.0,0.0,-1.0,0.0
ENDDATA
```

Look at bars 1 and 3. Both use property 10, because they are the same thickness. One `PROD` card can serve a thousand bars.

You should find that node 4 drops 0.5 mm. The stresses follow from the forces we found by hand, 20,000 N in the middle and 10,000 N at each side:

**What we know:** $N_2 = 20{,}000$ N, $A_2 = 320$ mm², $N_1 = 10{,}000$ N, $A_1 = 250$ mm². **What we want:** $\sigma_2 = ?$, $\sigma_1 = ?$

$$\begin{aligned}
\sigma_2 &= \dfrac{N_2}{A_2} &&\text{put the values in} \\
\sigma_2 &= \dfrac{20{,}000}{320} &&\text{divide} \\
\sigma_2 &= \mathbf{62.5 \text{ MPa}}
\end{aligned}$$

$$\begin{aligned}
\sigma_1 &= \dfrac{N_1}{A_1} &&\text{put the values in} \\
\sigma_1 &= \dfrac{10{,}000}{250} &&\text{divide} \\
\sigma_1 &= \mathbf{40 \text{ MPa}}
\end{aligned}$$

## Worked example 3: find the mistake
<!-- bite: a0ac5315-ca5e-4bad-8e49-fd0c8dd32537 -->

A classmate runs the bracket and gets node 3 moving −400 mm across and −1200 mm down. There is no `FATAL`. These are the lines that matter:

```text
GRID,3,,2000.0,0.0,0.0
PROD,10,1,400.0
PROD,20,1,625.0
MAT1,1,200.0,,0.3
FORCE,2,3,,12000.0,0.0,-1.0,0.0
```

**Look at the size of the error.** The right answer is −1.2 mm.

**What we know:** wrong answer $= -1200$ mm, right answer $= -1.2$ mm. **What we want:** times too big $= ?$

$$\begin{aligned}
\text{times too big} &= \dfrac{\text{wrong}}{\text{right}} &&\text{put the values in} \\
\text{times too big} &= \dfrac{-1200}{-1.2} &&\text{divide} \\
\text{times too big} &= \mathbf{1000}
\end{aligned}$$

Exactly 1000 smells like units. The lengths are in mm, the areas in mm² and the force in N, so $E$ must be in MPa. But the card says 200, which is steel's $E$ in **GPa**. It should be `200000.0`.

![Two brackets. With E of 200,000 the joint drops 1.2 mm. With E of 200 it drops 1200 mm, which is 1000 times too far.](images/fem-nas-mistake.svg)

One more surprise: the stresses in that wrong run are still −40 and 32 MPa. Two bars and one joint can be solved by statics alone, so $E$ makes no difference to the forces. If you check only the stresses, you will miss it!

## Common pitfalls and traps
<!-- bite: ece522b8-fbd0-4ef0-9612-025b96dde3be -->

1. **Mixed units.** NASTRAN can't warn you, because it doesn't know your units.
2. **Not holding the free directions.** A flat truss still has directions 3, 4, 5 and 6 at every node. Hold them, or the run stops with a singular matrix.
3. **A load that is never switched on.** `LOAD = 2` must match the set number in `FORCE`. The same goes for `SPC`.
4. **A missing decimal point.** `400` for an area is an error. Write `400.0`.
5. **A comma missing.** `MAT1,1,200000.0,0.3` puts 0.3 in the wrong field. The blank field needs its own comma.
6. **Using rods where the part bends.** `CROD` can't bend. For a beam, NASTRAN has other cards, such as `CBAR`.

## Check your understanding
<!-- bite: 18f8384d-6de7-4645-9b2d-f4289779a3eb -->

Try each one before you open the answer.

1. <!-- q: mcq id="4a7f1c92" -->
   You want the movements and stresses of a crane under a steady load. Which line do you need?

   - [x] `SOL 101`
   - [ ] `SOL 103`
   - [ ] `SOL 105`

   <details><summary>Answer</summary>

   `SOL 101` is for steady loads. 103 finds natural frequencies, and 105 finds the buckling load.

   </details>

2. <!-- q: gap id="b8d02e65" answers="CEND;BEGIN BULK;ENDDATA" -->
   Executive control ends with the line ___. Case control ends with the line ___. The bulk data ends with the line ___.

   <details><summary>Answer</summary>

   `CEND`, `BEGIN BULK` and `ENDDATA`.

   </details>

3. <!-- q: mcq id="e61b49d7" -->
   What does the card `CROD,7,30,4,9` say?

   - [x] Bar 7 uses property 30 and joins nodes 4 and 9
   - [ ] Bar 30 uses property 7 and joins nodes 4 and 9
   - [ ] Node 7 is at (30, 4, 9)
   - [ ] Nodes 4 and 9 are fixed in direction 7

   <details><summary>Answer</summary>

   The order is: bar number, property number, first node, second node.

   </details>

4. <!-- q: open id="1c3e8fa0" -->
   A flat truss is held correctly at the wall, but the run stops because the matrix is singular. The free joints have no `SPC1` card. What is wrong, and how do you fix it?

   <details><summary>Answer</summary>

   Each grid point has six directions. The flat bars can't stop a free joint from moving out of the page (3) or turning (4, 5, 6), so those movements have no stiffness. Add an `SPC1` card that holds directions 3456 at the free joints.

   </details>

5. <!-- q: open id="97d5b03e" -->
   Why should the first model you run in a new finite element program be one that you can solve by hand?

   <details><summary>Answer</summary>

   Because you know the right answer. If the program disagrees, the mistake is in your deck (units, supports, loads or a wrong field), and you find it on a small model before you trust a big one.

   </details>

## Check your understanding: worked problems
<!-- bite: d54c7074-18f3-4439-b174-d6de02bc82ab -->

1. <!-- q: exact id="d20f7b84" answer="50" -->
   A deck in N, mm and MPa has the card `PROD,10,1,480.0`. The results say a bar with property 10 carries 24,000 N. What stress should NASTRAN print for it, in MPa?

   <details><summary>Answer</summary>

   **What we know:** $N = 24{,}000$ N, $A = 480$ mm². **What we want:** $\sigma = ?$

   $$\begin{aligned}
   \sigma &= \dfrac{N}{A} &&\text{put the values in} \\
   \sigma &= \dfrac{24{,}000}{480} &&\text{divide} \\
   \sigma &= \mathbf{50 \text{ MPa}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="5fa9c613" answer="0.375" sigfigs="3" -->
   A deck has one bar: `GRID,1,,0.0,0.0,0.0`, `GRID,2,,1500.0,0.0,0.0` and `PROD,10,1,200.0`, with $E = 200{,}000$ MPa. Node 1 is fixed. A load of 10,000 N pulls node 2 along the bar. What T1 displacement should NASTRAN print at node 2, in mm?

   <details><summary>Answer</summary>

   **What we know:** $F = 10{,}000$ N, $L = 1500$ mm, $E = 200{,}000$ MPa, $A = 200$ mm². **What we want:** $u_2 = ?$

   $$\begin{aligned}
   u_2 &= \dfrac{FL}{EA} &&\text{put the values in} \\
   u_2 &= \dfrac{10{,}000 \times 1500}{200{,}000 \times 200} &&\text{multiply on top} \\
   u_2 &= \dfrac{15{,}000{,}000}{200{,}000 \times 200} &&\text{multiply below} \\
   u_2 &= \dfrac{15{,}000{,}000}{40{,}000{,}000} &&\text{divide} \\
   u_2 &= \mathbf{0.375 \text{ mm}}
   \end{aligned}$$

   This is $F = \dfrac{EA}{L} \times u$, turned round.

   </details>

3. <!-- q: exact id="83e6ad1f" answer="-4500" accept="-4,500" -->
   A truss carries two loads: 3000 N down at node 5 and 5000 N down at node 6. The supports are at nodes 1 and 2. NASTRAN prints a T2 reaction of 12,500 N at node 1. What T2 reaction must it print at node 2, in N?

   <details><summary>Answer</summary>

   **What we know:** the loads are −3000 N and −5000 N, which make −8000 N together, $R_1 = 12{,}500$ N. **What we want:** $R_2 = ?$

   $$\begin{aligned}
   R_1 + R_2 + \text{loads} &= 0 &&\text{take $R_1$ from both sides} \\
   R_2 + \text{loads} &= -R_1 &&\text{take the loads from both sides} \\
   R_2 &= -R_1 - \text{loads} &&\text{put the values in} \\
   R_2 &= -12{,}500 - (-8000) &&\text{subtract} \\
   R_2 &= \mathbf{-4500 \text{ N}}
   \end{aligned}$$

   The minus means the support at node 2 holds the truss **down**.

   </details>

## Flashcards
<!-- bite: 546babed-ec0d-4647-bc05-c82d173348de -->

1. <!-- card: id="6b1de8f3" --> What are the three parts of a NASTRAN deck?

   <details><summary>Answer</summary>

   Executive control, case control and bulk data, in that order.

   </details>

2. <!-- card: id="c70a25e9" --> What do `CROD`, `PROD` and `MAT1` each give?

   <details><summary>Answer</summary>

   `CROD` joins two nodes with a bar, `PROD` gives its area, and `MAT1` gives its material.

   </details>

3. <!-- card: id="09f4d67b" --> What are directions 1 to 6 at a grid point?

   <details><summary>Answer</summary>

   1, 2, 3 slide along $x$, $y$, $z$. 4, 5, 6 turn about $x$, $y$, $z$.

   </details>

4. <!-- card: id="ae5838c0" --> What do you search for first in the .f06 file?

   <details><summary>Answer</summary>

   The word `FATAL`. If it is there, the run failed.

   </details>

## Practice — independent task
<!-- bite: 4608219b-d121-410e-bcc5-1a2990a86609 -->

Write the deck for a truss of your own: a triangle with a hinge, a roller and one load. (A roller is an `SPC1` card that holds only direction 2, plus 3456.) Solve it by the method of joints first, then run it.

**Done when:** the `.f06` file has no `FATAL`, the reactions add up to the load, and every bar stress times its area gives your hand answer.

## Before moving on
<!-- bite: 9f58dc35-c64d-4615-a4d7-b4d94fef7311 -->

You are done when you can, with the lesson closed:

- [ ] Write the deck for the wall bracket from memory, with the seven cards.
- [ ] Say what each number in `SPC1,1,3456,3` means.
- [ ] Find a units mistake from the size of the error.

You have now taken one structure from paper to a professional tool. **Next:** go back to [[finite-element-method/03-beam-elements|Beam Elements]], because most real parts also bend, and rods can't.

## Related
<!-- bite: 37537e86-c036-43a2-96c3-6b091eb93bf0 -->

- [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]: choosing elements, and checking the mesh

## About this lesson
<!-- bite: 3e22f546-4a96-4d14-a4c3-03a78ad12b0c -->

- **Not run yet:** no NASTRAN program was installed when this was written, so the results here are what it should print, not what it printed. The two decks were read and solved by our own small truss solver in `scripts/diagrams/finite_element.py`, which gives the same numbers. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** what NASTRAN is, the parts of a deck, the cards for a truss, running it, and reading and checking the results. Part of the SSG 511 (Computer Graphics) and SSG 533 (Computational Methods I) outlines. **Sources:** [NASA Spinoff on NASTRAN](https://spinoff.nasa.gov/node/10117) for its history, and the [MYSTRAN project](https://github.com/MystranSolver/MYSTRANSolver).
