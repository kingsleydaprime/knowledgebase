---
id: 3647813c-40dd-48b4-a8b2-0e68d412677b
---

# A Tree of Dataclasses

**A dataclass describes a thing by its fields, and `match` takes it apart again.**

## Before you start
<!-- bite: b560fd9e-b799-47ff-8fd8-9768ca570f02 -->

You need the lexer from [[practicals/dynamically-typed-programming-language-in-python/01-words-in-one-pattern/index|Words in One Pattern]], and dataclasses from [[languages/06-python/05-classes-and-the-object-model|Classes and the Object Model]].

After this lesson you will be able to:

- describe a tree with small dataclasses;
- take one apart with `match`;
- say what Python does when you forget a case, and make it shout.

## What a syntax tree is
<!-- bite: 6bb98a7d-8452-4b50-87f8-8e5ad14021b0 -->

The lexer gives us a flat row of words. But `1 + 2 * 3` isn't flat: `2 * 3` belongs together, and the `+` comes after it.

> **An abstract syntax tree is a tree that represents the structure of a program, in which each node is a construct of the language and its children are the parts of that construct.**

A **node** is one piece of the tree, such as a `+`. Its **children** are the pieces it works on.

![The tree for 1 + 2 * 3 has plus at the top, with 1 on its left and times on its right. Times holds 2 and 3](../../images/suya-tree-precedence.svg)

In the C version, one piece of this tree needed a struct, a union, a label, and a place in memory. What does Python need?

## Think of it like this
<!-- bite: b1151827-424e-4ab8-9fcb-862cc51c6912 -->

A nurse fills in a form for each patient: name, age, blood group. The form has three boxes, and that's all it does.

Later, another nurse picks up the form and says: "If it's a **patient** form, give me the name and the age." They don't care about the blood group, so they don't ask.

A dataclass is the form. `match` is the second nurse.

Where the picture stops working: hand the nurse a form they've never seen, and they'll ask what it is. Python's `match` puts it back on the table and says nothing.

## Where we stopped
<!-- bite: 819eefa8-8a30-4c95-8763-1c47a51de71a -->

`read_words` gives us tokens, one at a time.

## Step 1: a piece is a dataclass
<!-- bite: 880e7488-93a5-4f3c-9a05-e92435130915 -->

> **A dataclass is a class whose fields are declared with type annotations, and for which Python generates the constructor, the comparison and the printed form.**

That's a mouthful for "write the fields, get the rest free". A **constructor** is what runs when you make a new object. Here's one of ours:

```python
@dataclass(slots=True)
class Literal:
    value: None | bool | float | str  # nil, true, 1500, "rice"
    line: int
```

You write three lines, and you can already do `Literal(1500.0, 1)`, compare two of them, and print one.

`slots=True` says "these fields, and no others". So a spelling mistake such as `piece.lien = 5` is an error, where a normal class would quietly make a new field. It also takes less memory.

## Step 2: the whole tree
<!-- bite: d6294a34-2f0c-4601-85f1-e322d39e1d74 -->

Save this as `tree.py`:

```python
from dataclasses import dataclass

from lexer import write_number

# Expressions: pieces that have a value.


@dataclass(slots=True)
class Literal:
    value: None | bool | float | str  # nil, true, 1500, "rice"
    line: int


@dataclass(slots=True)
class Name:
    name: str
    line: int


@dataclass(slots=True)
class Assign:
    name: str
    value: "Expr"
    line: int


@dataclass(slots=True)
class Unary:
    op: str
    right: "Expr"
    line: int


@dataclass(slots=True)
class Binary:
    op: str
    left: "Expr"
    right: "Expr"
    line: int


Expr = Literal | Name | Assign | Unary | Binary

# Statements: pieces that do something. An expression can be one too.


@dataclass(slots=True)
class Let:
    name: str
    value: Expr
    line: int


@dataclass(slots=True)
class Print:
    value: Expr


@dataclass(slots=True)
class Block:
    body: list["Stmt"]


@dataclass(slots=True)
class If:
    cond: Expr
    then: Block
    otherwise: "Block | If | None"


@dataclass(slots=True)
class While:
    cond: Expr
    body: Block


Stmt = Let | Print | Block | If | While | Expr


def show(piece: Expr | Stmt) -> str:
    """Writes a piece with brackets around it: (+ 1 (* 2 3))"""
    match piece:
        case Literal(None):
            return "nil"
        case Literal(bool(value)):
            return "true" if value else "false"
        case Literal(float(value)):
            return write_number(value)
        case Literal(value):
            return f'"{value}"'
        case Name(name):
            return name
        case Assign(name, value):
            return f"(= {name} {show(value)})"
        case Unary(op, right):
            return f"({op} {show(right)})"
        case Binary(op, left, right):
            return f"({op} {show(left)} {show(right)})"
        case Let(name, value):
            return f"(let {name} {show(value)})"
        case Print(value):
            return f"(print {show(value)})"
        case Block(body):
            return f"({' '.join(['block', *map(show, body)])})"
        case If(cond, then, None):
            return f"(if {show(cond)} {show(then)})"
        case If(cond, then, otherwise):
            return f"(if {show(cond)} {show(then)} {show(otherwise)})"
        case While(cond, body):
            return f"(while {show(cond)} {show(body)})"
        case _:
            raise TypeError(f"show doesn't know {piece!r}")
```

One `Literal` is enough for `nil`, `true`, numbers and texts, because a Python field can hold any of them. The C++ version needs four types for these.

The quotes in `"Expr"` are there because `Expr` is only made further down.

## Step 3: match pulls it apart
<!-- bite: bb46f4d8-cbad-4905-9915-5c00dc7aa817 -->

> **Structural pattern matching compares a value with a series of patterns, and binds names to its parts when one fits.**

To **bind** a name is to give it a value. Look at this line from `show`:

```python
        case Binary(op, left, right):
            return f"({op} {show(left)} {show(right)})"
```

It asks "is this a `Binary`?", and if so, it fills in `op`, `left` and `right` in the same move.

![The piece Binary has the fields op, left, right and line. The pattern Binary(op, left, right) gives the first three to three names and leaves the line](../../images/suya-python-match.svg)

It works by **position**: the first name gets the first field. Write `Binary(left, op, right)` and Python won't complain. It'll just mix them up.

## Step 3: a pattern can look deeper
<!-- bite: 41ea55ba-1ff0-4938-b67a-0ea434297cd6 -->

These lines go further:

```python
        case Literal(None):
            return "nil"
        case Literal(bool(value)):
            return "true" if value else "false"
        case Literal(float(value)):
            return write_number(value)
```

`Literal(None)` fits only a `Literal` with `None` inside. `bool(value)` means "it must be a `bool`, and call it `value`". It looks like a function call, but inside a `case` it isn't one.

The cases are tried from top to bottom, and the first that fits wins, as in our pattern for words.

## Step 4: the parser
<!-- bite: 2132ddb9-5d29-45bb-82b0-2f899b09220c -->

Save this as `parser.py`:

```python
from lexer import Token, read_words
from mistake import Mistake
from tree import (Assign, Binary, Block, Expr, If, Let, Literal, Name, Print, Stmt, Unary,
                  While)

# How tightly each operator holds the values beside it.
STRENGTH = {"or": 1, "and": 2, "==": 3, "!=": 3, "<": 4, "<=": 4, ">": 4, ">=": 4,
            "+": 5, "-": 5, "*": 6, "/": 6, "%": 6}


class Parser:
    """Walks along the tokens, and builds the tree."""

    def __init__(self, source: str):
        self.words = read_words(source)
        self.token = next(self.words)  # the one we are looking at

    # Small helpers do all the walking.

    def next(self) -> Token:
        token = self.token
        self.token = next(self.words)
        return token

    def sees(self, chars: str) -> bool:
        return self.token.kind == "word" and self.token.value == chars

    def match(self, chars: str) -> bool:
        found = self.sees(chars)
        if found:
            self.next()
        return found

    def wanted(self, what: str) -> Mistake:
        return Mistake(self.token.line, f"expected {what} but found {self.token}")

    def expect(self, chars: str) -> None:
        if not self.match(chars):
            raise self.wanted(chars)

    def name(self) -> str:
        if self.token.kind != "name":
            raise self.wanted("a name")
        return self.next().value

    # Statements.

    def program(self) -> list[Stmt]:
        stmts = []
        while self.token.kind != "end":
            stmts.append(self.statement())
        return stmts

    def block(self) -> Block:
        body = []
        self.expect("{")
        while not self.sees("}") and self.token.kind != "end":
            body.append(self.statement())
        self.expect("}")
        return Block(body)

    def choice(self) -> If:
        cond = self.expression()
        then = self.block()
        otherwise = None
        if self.match("else"):
            otherwise = self.choice() if self.match("if") else self.block()
        return If(cond, then, otherwise)

    def statement(self) -> Stmt:
        line = self.token.line
        if self.sees("{"):
            return self.block()
        if self.match("if"):
            return self.choice()
        if self.match("while"):
            return While(self.expression(), self.block())

        # The rest end with a semicolon.
        stmt = self.simple(line)
        self.expect(";")
        return stmt

    def simple(self, line: int) -> Stmt:
        if self.match("let"):
            name = self.name()
            self.expect("=")
            return Let(name, self.expression(), line)
        if self.match("print"):
            return Print(self.expression())
        return self.expression()

    # Expressions.

    def primary(self) -> Expr:
        if self.match("("):
            inside = self.expression()
            self.expect(")")
            return inside
        line = self.token.line
        match self.token:
            case Token("number" | "text", value):
                self.next()
                return Literal(value, line)
            case Token("name", name):
                self.next()
                return Name(name, line)
            case Token("word", "nil" | "true" | "false" as word):
                self.next()
                return Literal({"nil": None, "true": True, "false": False}[word], line)
            case Token("end"):
                raise Mistake(line, "the program stopped where I expected a value")
            case _:
                raise self.wanted("a value")

    def unary(self) -> Expr:
        if self.sees("-") or self.sees("!"):
            sign = self.next()
            return Unary(sign.value, self.unary(), sign.line)
        return self.primary()

    def binary(self, weakest: int) -> Expr:
        """Reads operators that are at least as strong as weakest."""
        left = self.unary()
        while self.token.kind == "word" and STRENGTH.get(self.token.value, 0) >= weakest:
            sign = self.next()
            right = self.binary(STRENGTH[sign.value] + 1)
            left = Binary(sign.value, left, right, sign.line)
        return left

    def expression(self) -> Expr:
        left = self.binary(1)
        if not self.sees("="):
            return left
        line = self.next().line
        if not isinstance(left, Name):
            raise Mistake(line, "only a name can go on the left of =")
        return Assign(left.name, self.expression(), line)


def parse(source: str) -> list[Stmt]:
    """Turns source code into a tree."""
    return Parser(source).program()
```

## Step 4: what is new in it
<!-- bite: 6b280b53-9865-41b9-a092-1d703dda9e9b -->

If you've seen another version, you know how a parser goes: one small function for each rule, and a number for how tightly each operator holds. Three things are new:

1. `next(self.words)` presses the button on the ticket machine. The lexer runs for one word, and stops again.
2. In `primary`, `match` works on tokens too. `Token("number" | "text", value)` fits two kinds at once.
3. `STRENGTH.get(self.token.value, 0)` gives 0 for a word that isn't an operator. 0 is weaker than everything, so the loop stops.

**Predict:** `10 - 3 - 2` must mean `(10 - 3) - 2`. Which part of `binary` makes sure of that?

<details><summary>Check</summary>

The `+ 1`. The right side only takes operators that hold **tighter** than this `-`. So the second `-` is left for the loop, which puts the first result on its left.

</details>

## Step 5: see the tree
<!-- bite: 7bb6b164-b586-4fba-b537-bb7145cdab9f -->

In `suya.py`, change the imports of `read_words` to these:

```python
from mistake import Mistake
from parser import parse
from tree import show
```

And make the `try` do this:

```python
        source = Path(sys.argv[1]).read_bytes().decode()
        for stmt in parse(source):
            print(show(stmt))
```

In `test.sh`, keep everything up to the first `check` line, and replace the checks:

```sh
check '1 + 2 * 3;' '(+ 1 (* 2 3))'
check '10 - 3 - 2;' '(- (- 10 3) 2)'
check 'n < 2 or ok;' '(or (< n 2) ok)'
check '(1 + 2) * 3;' '(* (+ 1 2) 3)'
check 'a = b = -c;' '(= a (= b (- c)))'
check 'let x = "rice"; print x;' '(let x "rice")
(print x)'
check 'if a { b; } else if c { d; }' '(if a (block b) (if c (block d)))'

check 'let price = 5
print price;' 'line 2: expected ; but found print'
check 'let = 5;' 'line 1: expected a name but found ='
check 'print 1 +' 'line 1: the program stopped where I expected a value'
check '1 = 2;' 'line 1: only a name can go on the left of ='
```

```bash
sh test.sh ./suya.py
```

```text
11 passed, 0 failed
```

**Lab:** these files are in [`labs/python/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-python/02-a-tree-of-dataclasses/labs/python) beside this lesson.

## Step 6: forget a case
<!-- bite: f35131a0-1421-40f8-b7a3-73b7dd692649 -->

In Rust, a forgotten case doesn't compile. In C, GCC warns if you ask. So what does Python do? In a copy, we deleted the two lines for `Unary` in `show`, and the last two lines, the ones with `case _`. Then `a = -c;` gave:

```text
(= a None)
```

No error and no warning. When no case fits, `match` does nothing. The function reaches its end, and a Python function that ends without `return` gives back `None`. Our tree has a hole in it, and the hole looks like a word.

## Step 6: make it shout
<!-- bite: 5d76a380-0576-460b-a13b-e630b4d75d70 -->

Then we put the last two lines back, with `Unary` still missing:

```python
        case _:
            raise TypeError(f"show doesn't know {piece!r}")
```

```text
TypeError: show doesn't know Unary(op='-', right=Name(name='c', line=1), line=1)
```

`case _` fits everything that's left. Now the mistake has a name, and a line, and the piece that caused it. That printed form is free, from the dataclass.

But look **when** we find out: only when a program with a `-` runs. Write `case _: raise` at the end of every `match` that should cover everything, and then write a test for each case. Tools called type checkers can find such a hole without running the program. Python itself doesn't.

## Your project so far
<!-- bite: 54aefdbd-b5a1-423d-b8e5-423ae17f0d52 -->

```text
suya/
├── lexer.py
├── mistake.py
├── parser.py      ← builds the tree
├── price.suya
├── suya.py        ← now shows the tree
├── test.sh        ← now checks trees
└── tree.py        ← what a piece can be
```

## Common pitfalls and traps
<!-- bite: 13fb8fb5-3990-432f-a7a4-d0bb85ce9d98 -->

1. **A `match` without `case _`.** It does nothing when nothing fits, and it doesn't tell you.
2. **A plain name as a pattern.** `case LIMIT:` doesn't compare with your variable `LIMIT`. It fits anything at all, and puts it into `LIMIT`.
3. **Mixing up positions.** The order in the pattern is the order of the fields in the class.
4. **Calling a file `token.py`.** Python has a file with that name, and other parts of Python would load yours by mistake.

## Check your understanding
<!-- bite: 8b29aeec-bae2-4e8e-9a31-ec52e091ee49 -->

Try each one before you open the answer.

1. <!-- q: exact id="a185ec3b" answer="(- (* 8 2) 5)" -->
   What does `show` give for `8 * 2 - 5`?

   <details><summary>Answer</summary>

   **(- (* 8 2) 5)**. The `*` holds tighter, so it becomes one piece first. The `-` then has that piece on its left.

   </details>

2. <!-- q: mcq id="69decfbe" -->
   A function has a `match` with cases for `Name` and `Literal`, and nothing after it. You give it a `Binary`. What do you get?

   - [ ] An error that names `Binary`
   - [x] `None`
   - [ ] The result of the last case

   <details><summary>Answer</summary>

   No case fits, so `match` does nothing, and a function without a `return` gives back `None`.

   </details>

3. <!-- q: exact id="403abb97" answer="7" -->
   `Point` is a dataclass with the fields `x` and `y`. What does this print?

   ```python
   match Point(3, 7):
       case Point(y, x):
           print(x)
   ```

   <details><summary>Answer</summary>

   **7**. The pattern works by position. The name `x` stands second, so it gets the second field.

   </details>

4. <!-- q: open id="3c4536d8" -->
   Why does `Literal(bool(value))` need a line of its own, before we write numbers?

   <details><summary>Answer</summary>

   Model answer: `true` and `1500` sit in the same kind of piece, so the pattern must look at the value inside to tell them apart. `true` must be shown as `true`, not as a number or as Python's `True`.

   </details>

## Practice — independent task
<!-- bite: 3f56857c-1071-4fdf-9345-8bcbd2c18da1 -->

Write a function `simplify(piece)` that does easy sums before the program runs.

1. `1 + 2 * 3` should come out as one `Literal`, 7. `n + 2 * 3` should come out as `n + 6`.
2. Use `match` on the two simplified sides and the operator together: `match simplify(left), op, simplify(right):`.
3. Think about what must stay as it is: `"a" * 2`, `true + 1` and `1 / 0`. Those are mistakes, and they belong to the user, at the right moment.

**Done when** `show(simplify(...))` gives `7`, `(+ n 6)`, `(* "a" 2)`, `(+ true 1)` and `(/ 1 0)`.

## Before moving on
<!-- bite: 86334305-845d-4401-b42a-915fda643f2e -->

You're ready when you can write a new dataclass and its `case` in `show`, and say what happens if you forget the second.

**Next:** [[practicals/dynamically-typed-programming-language-in-python/03-python-values-in-disguise/index|Python Values in Disguise]]. The tree says what to do. Now we do it, and Python's own rules try to sneak in.

## Related
<!-- bite: f04ce636-7723-4f13-933c-4f7553dccda4 -->

- [[practicals/dynamically-typed-programming-language-in-cpp/02-a-tree-that-frees-itself/index|A Tree That Frees Itself]]: the same tree in C++, where every branch has an owner.
- [[practicals/dynamically-typed-programming-language-in-rust/02-a-tree-in-boxes/index|A Tree in Boxes]]: the same tree in Rust, where a forgotten case doesn't compile.
- [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]]: what the annotations do, and what they don't.

## About this lesson
<!-- bite: d1e32b4c-b548-49c0-a592-76afa1916ea0 -->

**Level:** Intermediate. Part 2 of 5 on writing a language in Python. **Checked:** all the code ran with Python 3.12 and 3.14 on Linux, and the output is what it printed, including both versions with a missing case. The practice task was solved and run. No type checker was run on this code.
