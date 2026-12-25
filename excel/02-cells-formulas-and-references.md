---
id: f97c7cb0-bb19-4b2c-b35b-27d0eeb7fc09
---

# Cells, Formulas and References

**A formula in Excel starts with an equals sign, and Excel works out the answer again every time a number it uses changes.**

## Before you start
<!-- bite: 29f69a34-bcb9-4d5e-8094-5e28c6e40e6c -->

- You need a blank sheet. Open Microsoft Excel and choose *Blank workbook*. LibreOffice Calc (free) and Google Sheets (in a browser) work the same way for everything here.
- You only need the maths you already have: adding, subtracting, multiplying and dividing.

**What you will be able to do after this lesson:**

1. Type numbers and words into a sheet, and write a formula.
2. Copy one formula down a whole column.
3. Stop part of a formula from moving when you copy it, using the `$` sign.
4. Read Excel's error messages.

## What cells and formulas are
<!-- bite: 322709e0-9bde-4dd5-8800-2c17104067e0 -->

Mama Nkechi sells snacks. Every evening she multiplies each price by the number sold, then adds everything up. If she finds out that one price was wrong, she must do the sums again.

Excel does the sums for her. The screen is a big grid of boxes, and each box is called a **cell**. In some cells she types numbers. In others she types a **formula**, which is an instruction such as "multiply this cell by that cell". When a number changes, every answer that depends on it changes by itself.

> **A cell reference is the address of a cell, made of its column letter and row number, which a formula uses to get the value in that cell.**

Easy, it's only a house address. Columns have letters across the top, and rows have numbers down the side. The cell in column B and row 2 lives at **B2**. "Value" just means whatever is in the cell. So when a formula says `B2`, it is saying "go to that house and bring what you find".

## Think of it like this
<!-- bite: 6d282bb9-1f4c-475e-8c05-b434418793b2 -->

Think of a class where each student sits at a desk with a number card. You tell Tolu: "Your number is whatever Ada has, times whatever Bola has." If Ada changes her card, Tolu changes his too. Nobody has to tell him again.

Ada and Bola are cells with numbers. Tolu is a cell with a formula.

**Where the picture stops matching.** Tolu needs a moment to notice and do the sum. Excel updates every formula at once, even thousands of them.

## Terms used in a spreadsheet
<!-- bite: c5ab2a22-03a5-4d64-84fa-41e33c05e10b -->

1. **Workbook**: This is the whole Excel file.
2. **Worksheet**: This is also known as a **sheet**. This is one page of the workbook, and it has its own grid. The tabs at the bottom take you from one sheet to another.
3. **Cell**: This is one box in the grid.
4. **Cell address**: This is also known as a **cell reference**. This is the name of a cell: its column letter, then its row number, such as `C5`.
5. **Formula bar**: This is the long white box above the grid. The cell shows the answer, and the formula bar shows the formula behind it.
6. **Fill handle**: This is the small square at the bottom right corner of the cell you have selected. You drag it to copy a formula to other cells.

## Step 1: type in the data
<!-- bite: 0d9ef192-ef21-4353-b7b2-dc5782393e73 -->

Click a cell, type, and press **Enter**. Fill in this sheet:

![A sheet with headings Item, Price and Sold in row 1. Row 2 is Meat pie, 500, 40. Row 3 is Puff-puff, 100, 150. Row 4 is Chin chin, 300, 25. Row 5 is Zobo, 400, 30.](images/xl-data.svg)

Type only the number: `500`, not `₦500` or `500 naira`. With the word "naira" in the cell, Excel takes it as text, and it can't multiply text. The naira sign can be added later, from *Format Cells*.

Words go to the left of the cell and numbers go to the right. That is a quick way to catch a "number" that Excel has read as text.

## Step 2: your first formula
<!-- bite: 77efc4ee-ac0f-41f7-90e5-832532a20c9c -->

How much money did the meat pies bring? It is the price times the number sold. The price is in `B2` and the number sold is in `C2`.

Click cell `D2`, type this, and press **Enter**:

```text
=B2*C2
```

- `=` tells Excel "this is a formula, work it out". Without it, Excel just shows the letters.
- `*` means multiply. On the keyboard there is no × sign.

![The same sheet with Money in D1. The formula bar shows =B2*C2 for cell D2, and D2 shows 20000. The cells B2 and C2 are outlined.](images/xl-first.svg)

The cell shows **20000**, because $500 \times 40 = 20{,}000$. Click `D2` again and look at the formula bar: the formula is still there behind the answer.

## Watch it change by itself
<!-- bite: 860fecf7-6aad-4f91-bf57-efdbfb7645c4 -->

Now change the price of a meat pie. Click `B2`, type `600` and press **Enter**. Don't touch `D2`.

`D2` becomes **24000**, because $600 \times 40 = 24{,}000$. You didn't do any sum again.

This only works because we wrote `=B2*C2`. If you had typed `=500*40`, the answer would stay at 20000 for ever. So **put numbers in cells, and put the cell addresses in formulas**.

Change `B2` back to `500` before you go on.

## The signs, and which one goes first
<!-- bite: 75698762-597c-41b6-aa89-ce74e3472f16 -->

| What you want | Sign | Example | Answer |
|---|---|---|---|
| Add | `+` | `=7+2` | 9 |
| Subtract | `-` | `=7-2` | 5 |
| Multiply | `*` | `=7*2` | 14 |
| Divide | `/` | `=7/2` | 3.5 |
| Raise to a power | `^` | `=7^2` | 49 |

Excel follows the same order you learned in school (BODMAS): brackets first, then powers, then multiply and divide, then add and subtract.

- `=2+3*4` gives **14**. The multiplying is done first: $3 \times 4 = 12$, then $2 + 12 = 14$.
- `=(2+3)*4` gives **20**. The bracket is done first: $2 + 3 = 5$, then $5 \times 4 = 20$.

To divide by more than one thing, use a bracket: $\frac{12}{2 \times 3}$ is `=12/(2*3)`, which gives **2**. Without the bracket, `=12/2*3` goes from left to right and gives **18**.

**One trap:** `=-2^2` gives **4** in Excel, while in your maths class $-2^2 = -4$. Excel puts the minus sign on the 2 first. If you want $-4$, write `=-(2^2)`.

## Step 3: copy the formula down
<!-- bite: b6ae47ac-3049-4383-acd3-3a544eb8ae22 -->

There are three more snacks. You don't have to type three more formulas.

1. Click `D2`.
2. Point at the small square at its bottom right corner, the fill handle.
3. Hold the mouse button, drag down to `D5`, and let go.

![Two copies of the sheet. On the left are the answers in column D: 20000, 15000, 7500 and 12000. On the right are the formulas behind them: =B2*C2, =B3*C3, =B4*C4 and =B5*C5.](images/xl-fill.svg)

Look at the right side of the picture. Excel didn't copy the exact words. In row 3 it wrote `=B3*C3`, and in row 4, `=B4*C4`. That is what we wanted, but how did it know?

## Relative references: why the formula moved
<!-- bite: c055708b-b092-4818-bb43-1f658d8bae96 -->

In `D2`, we wrote `=B2*C2`. Excel remembers it as directions: "take the cell **two steps to my left**, and multiply it by the cell **one step to my left**".

Copy those directions to `D3`, and two steps to the left of `D3` is `B3`. So the formula becomes `=B3*C3`. An address like this is called a **relative reference**.

> **A relative reference is a cell reference that changes when the formula is copied to another cell.**

"Relative" means "depending on where you are standing". "The house next to mine" is a different house for each person who says it.

- Copy a formula one row **down**, and the row **number** goes up by 1: `B2` becomes `B3`.
- Copy it one column to the **right**, and the column **letter** moves by one: `B2` becomes `C2`.

## When moving is a problem
<!-- bite: a0817b33-77d0-438b-9e1a-bcd22dc76f11 -->

Suppose Mama Nkechi pays a market fee of 7.5% on the money from each snack. She puts the rate in one cell, `G1`, so that she can change it in one place. In `E2` she types `=D2*G1`, which gives **1500**. Correct.

Then she copies it down, and disaster:

![Column E after copying =D2*G1 down. E2 is 1500, but E3, E4 and E5 are 0. The formulas behind them are =D3*G2, =D4*G3 and =D5*G4, which point at empty cells below G1.](images/xl-wrong.svg)

(Columns B and C are left out of the picture to save space.)

In `E3`, the formula became `=D3*G2`. `D3` is right, but `G2` is empty, and Excel counts an empty cell as 0. So the fee is 0.

`D2` should move, and `G1` should stay. We need a way to nail `G1` down.

## Absolute references: the dollar sign
<!-- bite: 168520bc-28fd-4fc7-8699-fc657ef1d470 -->

Put a `$` in front of the part that must not move. In `E2`, type:

```text
=D2*$G$1
```

Now copy it down again.

![Column E after copying =D2*$G$1 down. The answers are 1500, 1125, 562.5 and 900, and every formula still ends in $G$1.](images/xl-absolute.svg)

`D2` moved to `D3`, `D4` and `D5`. `$G$1` stayed at home in every row.

> **An absolute reference is a cell reference that stays the same when the formula is copied, written with a `$` before both the column letter and the row number.**

The `$` here has nothing to do with money. Read it as a nail. The first `$` nails the column, and the second nails the row.

**A quick way to type it:** click inside the address while you are writing the formula and press **F4**. On some laptops it is **Fn + F4**.

## Mixed references: nail only one part
<!-- bite: f62fa568-c4de-46d4-9201-6b7581fec8ec -->

You can nail only the letter, or only the number. This is called a **mixed reference**.

| You write | Column | Row |
|---|---|---|
| `B2` | moves | moves |
| `$B$2` | stays | stays |
| `$B2` | stays | moves |
| `B$2` | moves | stays |

The rule is simple: whatever has a `$` just before it stays.

## Worked example 1: a price table
<!-- bite: bad8342c-6bd6-4b8e-b9f1-46ef50760ee0 -->

Mama Nkechi wants a table on the wall that shows the price of 1, 2, 5 or 10 of each snack. The unit prices go down column A, and the numbers bought go along row 1.

**What we want:** one formula, in `B2`, that we can copy to the whole table.

**Step 1: write it for one cell.** The first answer is `=A2*B1`.

**Step 2: ask what must stay.** The price is always in column **A**, so nail the letter: `$A2`. The number bought is always in row **1**, so nail the number: `B$1`.

**Step 3: write the formula** in `B2`, then copy it right and down:

```text
=$A2*B$1
```

![A price table. Row 1 holds 1, 2, 5 and 10. Column A holds 100, 300 and 500. The formula =$A2*B$1 fills the table; the cell D4 shows 2500 and its formula is =$A4*D$1.](images/xl-mixed.svg)

**Check one:** cell `D4` became `=$A4*D$1`, which is $500 \times 5 = 2{,}500$ ✓. That is twelve answers from one formula.

## Worked example 2: how often did each face come up?
<!-- bite: 6a047905-4563-488d-87ce-ad84aa5524c6 -->

A student throws a die 60 times and counts each face. They want the **relative frequency** of each one, which is the count divided by the total number of throws.

The counts are in `B2` to `B7`, and the total, 60, is in `B8`.

**The formula in words:** relative frequency = count ÷ total.

- The count is in the same row each time, so it must move: `B2`.
- The total is always in `B8`, so it must stay: `$B$8`.

Type this in `C2`, and copy it down to `C7`:

```text
=B2/$B$8
```

![Counts of a die thrown 60 times: 8, 12, 9, 11, 7 and 13, with the total 60 in B8. Column C shows the relative frequencies 0.1333, 0.2, 0.15, 0.1833, 0.1167 and 0.2167.](images/xl-dice.svg)

**Check:** the relative frequencies should add up to 1. $0.1333 + 0.2 + 0.15 + 0.1833 + 0.1167 + 0.2167 = 1$ ✓

If you forget the `$` signs, `C3` becomes `=B3/B9`. `B9` is empty, so you are dividing by 0, and Excel shows an error.

## Excel's error messages
<!-- bite: 547ac9c0-b3df-4a9b-9d4b-1a3c1ac671a0 -->

An error message looks like shouting, but it is trying to help you.

1. **`#DIV/0!`**: you divided by 0 or by an empty cell. Check the bottom of the fraction. A missing `$` often causes it.
2. **`#VALUE!`**: you used text where a number was needed, such as a cell that holds `500 naira`.
3. **`#NAME?`**: Excel doesn't know a word in your formula. You probably spelled something wrong.
4. **`#REF!`**: the formula points at a cell that no longer exists, because somebody deleted its row or column. Undo with **Ctrl + Z**.
5. **`#####`**: nothing is wrong with the number. The column is too narrow to show it. Drag the edge of the column to make it wider.

## Common pitfalls and traps
<!-- bite: bf5f1963-e6b9-4bad-bf1a-1becb72a9c31 -->

1. **Forgetting the `=`.** Excel shows `B2*C2` as plain words.
2. **Typing numbers inside the formula.** `=500*40` never changes. Use the addresses.
3. **Using `x` or `×` for multiply.** It must be `*`.
4. **Forgetting the `$`** on a cell that every row must share, such as a rate or a total.
5. **Putting `$` everywhere.** If you copy `=$B$2*$C$2` down, every row shows the answer for row 2.
6. **Trusting an answer that looks fine.** An empty cell counts as 0 and gives no error. Check one row with a calculator.

## Check your understanding
<!-- bite: c61365fb-08f1-4276-a07d-44af665203e9 -->

1. <!-- q: mcq id="3f942c4f" -->
   Which one is a correct Excel formula for "the value in B4 times the value in C4"?

   - [ ] `B4*C4`
   - [ ] `=B4xC4`
   - [x] `=B4*C4`
   - [ ] `=4B*4C`

   <details><summary>Answer</summary>

   A formula starts with `=`, multiply is `*`, and an address is the letter first and then the number.

   </details>

2. <!-- q: gap id="f3e058ea" answers="relative;absolute" -->
   `B2` is a ___ reference, because it changes when you copy it. `$B$2` is an ___ reference, because it stays the same.

   <details><summary>Answer</summary>

   Relative, then absolute. The two `$` signs nail both the column and the row.

   </details>

3. <!-- q: mcq id="d5db0c7e" -->
   A cell shows `#DIV/0!`. What happened?

   - [ ] The column is too narrow
   - [x] The formula divided by 0 or by an empty cell
   - [ ] A word in the formula was spelled wrong
   - [ ] The cell it points at was deleted

   <details><summary>Answer</summary>

   Dividing by 0 has no answer, and Excel treats an empty cell as 0. A narrow column shows `#####`, a wrong word shows `#NAME?`, and a deleted cell shows `#REF!`.

   </details>

4. <!-- q: open id="d9d54f88" -->
   Your friend types `=250*12` instead of putting 250 and 12 in two cells. The answer is right. Why is it still a bad idea?

   <details><summary>Answer</summary>

   The formula won't change when the price or the number changes, so your friend must find it and edit it by hand. It also hides where the numbers came from. If 250 and 12 are in their own cells, such as `A2` and `B2`, then `=A2*B2` updates by itself, and everyone can see the numbers.

   </details>

## Check your understanding: worked problems
<!-- bite: dce5e54b-2b4e-4f4b-8cb0-bafa0f8418a2 -->

1. <!-- q: exact id="3dde0c32" answer="23" -->
   What does Excel show for `=5+3*6`?

   <details><summary>Answer</summary>

   Multiplying goes first: $3 \times 6 = 18$. Then $5 + 18 = \mathbf{23}$.

   </details>

2. <!-- q: exact id="0dd7b725" answer="=B5*$F$1" accept="B5*$F$1" -->
   Cell `C2` holds `=B2*$F$1`. You copy it down to `C5`. What formula is in `C5`?

   <details><summary>Answer</summary>

   It moved down 3 rows, so `B2` becomes `B5`. `$F$1` is nailed, so it stays. The formula is `=B5*$F$1`.

   </details>

3. <!-- q: exact id="cacfd931" answer="=$A4*D$1" accept="$A4*D$1" -->
   Cell `B2` holds `=$A2*B$1`. You copy it to `D4`. What formula is in `D4`?

   <details><summary>Answer</summary>

   It moved 2 columns to the right and 2 rows down. In `$A2` only the row moves, so it becomes `$A4`. In `B$1` only the column moves, so it becomes `D$1`. The formula is `=$A4*D$1`.

   </details>

4. <!-- q: exact id="a404dfac" answer="0.25" accept="1/4|25%" -->
   `A1` holds 6, `A2` holds 4 and `A3` holds 8. What does `=(A1-A2)/A3` show?

   <details><summary>Answer</summary>

   The bracket goes first: $6 - 4 = 2$. Then $2 \div 8 = \mathbf{0.25}$.

   </details>

## Flashcards
<!-- bite: 3452c9ea-7f90-4824-9185-c1a9212810a3 -->

1. <!-- card: id="788424ea" --> What must every Excel formula start with?

   <details><summary>Answer</summary>

   An equals sign, `=`.

   </details>

2. <!-- card: id="7f901f82" --> What does the `$` do in `$G$1`?

   <details><summary>Answer</summary>

   It stops the column and the row from changing when you copy the formula.

   </details>

3. <!-- card: id="b1d46d8b" --> In `B$1`, which part moves when you copy?

   <details><summary>Answer</summary>

   The column letter moves. The row stays at 1, because the `$` is just before it.

   </details>

4. <!-- card: id="d2908ddf" --> What does `#REF!` mean?

   <details><summary>Answer</summary>

   The formula points at a cell that was deleted.

   </details>

## Practice — independent task
<!-- bite: ae700e38-69ff-4279-bc52-141f50e3438a -->

Make a sheet for your own spending this week. Put at least five things in it, with the price and how many you bought. Work out the cost of each with one formula that you copy down. Then put a transport charge rate, such as 10%, in one cell, and use it to work out the extra charge on every row.

**Done when:** changing the rate in that one cell changes every row, and no number is typed inside a formula.

## Before moving on
<!-- bite: b861d9bb-6f43-4a40-a36d-f112c3d78ae3 -->

You are done when you can, with the lesson closed:

- [ ] Write a formula that multiplies two cells, and copy it down a column.
- [ ] Say what `$A2`, `A$2` and `$A$2` each do when copied.
- [ ] Say what is wrong when you see `#DIV/0!` or `#NAME?`.

To add up five cells you could write `=D2+D3+D4+D5+D6`. For five hundred cells, your hand will pain you. **Next:** [[excel/03-everyday-functions|Everyday Functions]], where one short word does the whole job.

## Related
<!-- bite: a63c3e6b-ba93-478e-acd3-3c47fe071f0c -->

- [[excel/03-everyday-functions|Everyday Functions]]
- [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]]

## About this lesson
<!-- bite: 925e0be7-715a-407a-b2a6-c4b7181137d8 -->

**Level:** Foundation. **Covers:** cells and addresses, typing data, writing formulas, the order of operations, copying, relative, absolute and mixed references, and error messages. Every answer was worked out in LibreOffice Calc, and every picture is drawn, by `scripts/diagrams/excel_basics.py`.
