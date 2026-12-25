---
id: 3fc2db24-649f-4ad2-a6bb-1c7d2d9869bd
---

# Building the Tree

**The shape of the tree decides what a line of code means, so `1 + 2 * 3` is 7 and never 9.**

## Before you start
<!-- bite: 8e9fadb1-db93-413c-a57d-e28cf267b86a -->

You need the lexer from [[practicals/dynamically-typed-programming-language-in-go/01-cutting-code-into-words/index|Cutting Code into Words]], and functions that call themselves: [[programming-fundamentals/09-recursion-and-the-call-stack|Recursion and the Call Stack]].

After this lesson you will be able to:

- draw the tree for an expression;
- explain how a parser knows that `*` goes before `+`;
- write a parser that turns tokens into a tree and points at mistakes.

## What a parser is
<!-- bite: d3e1c26a-9f01-453a-9962-552708b30287 -->

We can cut code into words now. But words in a row don't say which ones belong together. In `1 + 2 * 3`, does the `+` get `2`, or does it get `2 * 3`?

The parser answers that. It reads the tokens from left to right and builds a tree, where each piece sits on top of the pieces it needs.

> **A parser is a program that takes a sequence of tokens and builds a structure, usually an abstract syntax tree, that represents the grammatical structure of the source code.**

Easy, easy. **Grammatical structure** means the same thing as in English class: which words go together. An **abstract syntax tree** (**AST**) is just the drawing of it. "Abstract" means it leaves out things that no longer matter, such as brackets and semicolons.

## Think of it like this
<!-- bite: 6e256662-df83-4933-bb9c-faa73f72a5f8 -->

Think of a family tree upside down on the wall. To know the grandmother's total number of grandchildren, you first ask each of her children how many they have, then add up the answers.

An expression works the same way. The `+` at the top can't answer until the pieces below it have answered.

Where the picture stops working: a family tree shows who came first. In our tree the piece at the **top** is worked out **last**.

## Where we stopped
<!-- bite: e8707c15-16f0-4ae4-ac9d-db9057e56599 -->

`lexer.go` turns `price.suya` into tokens, each with its line. `errors.go` can stop with a message. Nothing understands the tokens yet.

## Seeing the tree
<!-- bite: 0d076a1b-0723-4aef-9bae-91a8695ad60a -->

Here is `1 + 2 * 3` as a tree. The `*` is lower, so it is done first, and its answer goes up to the `+`.

![The tree for 1 plus 2 times 3: plus is at the top with 1 on its left and times on its right, and times has 2 and 3 below it](../../images/suya-tree-precedence.svg)

Drawing trees in a terminal is awkward, so we'll write them with brackets, the operator first: `(+ 1 (* 2 3))`. Read it as "add 1 to (2 times 3)".

**Your turn:** write `(1 + 2) * 3` in the same way.

<details><summary>Check</summary>

`(* (+ 1 2) 3)`. The brackets in the code are gone. Their whole job was to change the shape of the tree.

</details>

## Terms used in this lesson
<!-- bite: 96437f22-de58-433b-ad78-4d220c05c5f7 -->

1. **Expression**: This is a piece of code that has a value, such as `price * 2`.
2. **Statement**: This is a piece of code that does something, such as `print price;`.
3. **Operator**: This is a symbol that works on values, such as `+` or `<`.
4. **Operand**: This is a value an operator works on. In `2 * 3`, the operands are `2` and `3`.
5. **Precedence**: This is how tightly an operator holds the values beside it. `*` holds tighter than `+`.
6. **Associativity**: This says which side goes first when the operators are equally strong. `10 - 3 - 2` goes from the left: `(10 - 3) - 2`.

## Step 1: the pieces of the tree
<!-- bite: 0c874b1c-96d8-4079-bd6b-91bba3fa606e -->

Each kind of piece is a small Go struct. Save this as `ast.go`:

```go
package main

import (
	"fmt"
	"strconv"
	"strings"
)

// Node is any piece of the tree. The types below are all the pieces there are.
type Node any

// Expressions: pieces that have a value.

// Literal is a value written in the program: 5, "rice", true or nil.
type Literal struct{ Value any }

// Var is a name being read: price
type Var struct{ Name Token }

// Assign changes a name that already exists: price = 500
type Assign struct {
	Name  Token
	Value Node
}

// Unary has one side: -price
type Unary struct {
	Op    Token
	Right Node
}

// Binary has two sides: price * 2
type Binary struct {
	Left  Node
	Op    Token
	Right Node
}

// Statements: pieces that do something.

// Let makes a new name: let price = 500;
type Let struct {
	Name  Token
	Value Node
}

// Print shows a value: print price;
type Print struct{ Value Node }

// ExprStmt is an expression used as a statement: price = 500;
type ExprStmt struct{ Value Node }

// Block is a list of statements inside { }.
type Block struct{ Body []Node }

// If chooses. Else is nil when there is none.
type If struct{ Cond, Then, Else Node }

// While repeats Body for as long as Cond is true.
type While struct{ Cond, Body Node }

// Show writes a tree on one line, with brackets around each piece.
func Show(n Node) string {
	switch n := n.(type) {
	case Literal:
		if s, ok := n.Value.(string); ok {
			return fmt.Sprintf("%q", s)
		}
		return Format(n.Value)
	case Var:
		return n.Name.Text
	case Assign:
		return "(= " + n.Name.Text + " " + Show(n.Value) + ")"
	case Unary:
		return "(" + n.Op.Text + " " + Show(n.Right) + ")"
	case Binary:
		return "(" + n.Op.Text + " " + Show(n.Left) + " " + Show(n.Right) + ")"
	case Let:
		return "(let " + n.Name.Text + " " + Show(n.Value) + ")"
	case Print:
		return "(print " + Show(n.Value) + ")"
	case ExprStmt:
		return Show(n.Value)
	case Block:
		parts := []string{"block"}
		for _, s := range n.Body {
			parts = append(parts, Show(s))
		}
		return "(" + strings.Join(parts, " ") + ")"
	case If:
		if n.Else == nil {
			return "(if " + Show(n.Cond) + " " + Show(n.Then) + ")"
		}
		return "(if " + Show(n.Cond) + " " + Show(n.Then) + " " + Show(n.Else) + ")"
	case While:
		return "(while " + Show(n.Cond) + " " + Show(n.Body) + ")"
	}
	return fmt.Sprintf("(%T)", n)
}

// Format writes a value the way print shows it.
func Format(v any) string {
	switch v := v.(type) {
	case nil:
		return "nil"
	case float64:
		return strconv.FormatFloat(v, 'f', -1, 64)
	}
	return fmt.Sprint(v)
}
```

`Node` is `any`, so a tree piece can be any of these types, and a `switch n := n.(type)` tells them apart. `Show` uses that to print the tree.

## Step 2: how to read a statement
<!-- bite: f4cb2abc-0477-4a70-b363-eeefbf5072f7 -->

Statements are the easy part, because the first word tells you what is coming. See `let`? Then a name must follow, then `=`, then an expression, then `;`.

So the parser needs only four small moves:

- `peek`: look at the next token without taking it.
- `next`: take it.
- `match`: take it only if it is what we hoped for.
- `expect`: take it, and stop with an error if it is anything else.

This style, one function for each kind of piece, is called **recursive descent**. Go's own compiler reads Go this way.

## Step 3: who holds tighter?
<!-- bite: 4e070aed-a42a-492b-93da-b160b93ecced -->

Expressions need more care. Give every operator a strength: `+` is 5 and `*` is 6.

Now read `1 + 2 * 3`. We hold `1` and see `+`. Before giving `2` to the `+`, we ask: is there something **stronger** than `+` after the `2`? There is, so `*` takes the `2` first.

The function `binary(min)` does this. It means "read operators, but only those with strength `min` or more". After taking an operator, it reads the right side by calling itself with that operator's strength **plus 1**.

> **Precedence climbing is a parsing method that reads an expression by calling itself with a rising minimum precedence, so that stronger operators are grouped before weaker ones.**

## Worked example 1: 1 + 2 * 3
<!-- bite: 3e8c6dde-941a-40bd-8943-69f5138f1e8f -->

Strengths: `+` is 5, `*` is 6.

1. `binary(1)` reads `1`. Next is `+`, strength 5. Is 5 at least 1? Yes, take it.
2. For the right side, call `binary(6)`.
3. `binary(6)` reads `2`. Next is `*`, strength 6. Is 6 at least 6? Yes, take it.
4. For its right side, call `binary(7)`, which reads `3`, sees the end, and gives back `3`.
5. `binary(6)` now has `(* 2 3)` and gives it back.
6. `binary(1)` puts it together: **`(+ 1 (* 2 3))`**.

That is the tree you saw earlier.

## Worked example 2: 10 - 3 - 2
<!-- bite: 722dbaac-3e31-4b86-aa42-c2b63ac26a11 -->

Both operators are `-`, strength 5. This is where the "plus 1" earns its place.

1. `binary(1)` reads `10`. Next is `-`, strength 5. Take it.
2. For the right side, call `binary(6)`.
3. `binary(6)` reads `3`. Next is `-`, strength 5. Is 5 at least 6? **No.** Give back just `3`.
4. `binary(1)` now has `(- 10 3)`. It loops, sees the second `-`, and takes it.
5. The right side is `2`, so the result is **`(- (- 10 3) 2)`**, which is 5.

Without the plus 1, step 3 would have taken the second `-` too. We would get `10 - (3 - 2)`, which is 9.

![The tree for 10 minus 3 minus 2: the lower minus has 10 and 3, and the top minus takes that answer and 2](../../images/suya-tree-left.svg)

## Worked example 3: n < 2 or ok
<!-- bite: 6d44996c-d768-4bb0-b993-d53996161b2e -->

Strengths: `or` is 1, `<` is 4.

1. `binary(1)` reads `n`. Next is `<`, strength 4. Take it.
2. For the right side, call `binary(5)`. It reads `2`, sees `or` with strength 1, and stops. It gives back `2`.
3. `binary(1)` has `(< n 2)`. It loops, sees `or`, strength 1. Is 1 at least 1? Yes, take it.
4. The right side is `ok`. The result is **`(or (< n 2) ok)`**.

That is why nobody has to write `(n < 2) or ok`: the comparison is stronger.

![The tree for n less than 2 or ok: or is at the top, with the comparison on its left and ok on its right](../../images/suya-tree-or.svg)

## Step 4: the parser
<!-- bite: e706b9f9-f320-4afd-9286-d9663744b674 -->

Save this as `parser.go`:

```go
package main

import "strconv"

// Parser walks along the tokens and builds the tree.
type Parser struct {
	tokens []Token
	pos    int
}

// Parse turns tokens into a list of statements.
func Parse(tokens []Token) []Node {
	p := &Parser{tokens: tokens}
	var program []Node
	for p.peek().Kind != End {
		program = append(program, p.statement())
	}
	return program
}

// Four small helpers do all the walking.

func (p *Parser) peek() Token { return p.tokens[p.pos] }

func (p *Parser) next() Token {
	t := p.tokens[p.pos]
	if t.Kind != End {
		p.pos++
	}
	return t
}

func (p *Parser) match(kind Kind) bool {
	if p.peek().Kind != kind {
		return false
	}
	p.next()
	return true
}

func (p *Parser) expect(kind Kind) Token {
	t := p.next()
	if t.Kind != kind {
		found := t.Text
		if t.Kind == End {
			found = string(End)
		}
		fail(t.Line, "expected %s but found %s", kind, found)
	}
	return t
}

// Statements.

func (p *Parser) statement() Node {
	switch {
	case p.match("let"):
		name := p.expect(Name)
		p.expect("=")
		value := p.expression()
		p.expect(";")
		return Let{name, value}
	case p.match("print"):
		value := p.expression()
		p.expect(";")
		return Print{value}
	case p.match("if"):
		cond := p.expression()
		then := p.block()
		if !p.match("else") {
			return If{cond, then, nil}
		}
		if p.peek().Kind == "if" { // else if
			return If{cond, then, p.statement()}
		}
		return If{cond, then, p.block()}
	case p.match("while"):
		cond := p.expression()
		return While{cond, p.block()}
	case p.peek().Kind == "{":
		return p.block()
	}
	value := p.expression()
	p.expect(";")
	return ExprStmt{value}
}

func (p *Parser) block() Block {
	p.expect("{")
	var body []Node
	for p.peek().Kind != "}" && p.peek().Kind != End {
		body = append(body, p.statement())
	}
	p.expect("}")
	return Block{body}
}

// Expressions.

// strength says how tightly each operator holds the values beside it.
var strength = map[Kind]int{
	"or": 1, "and": 2,
	"==": 3, "!=": 3,
	"<": 4, "<=": 4, ">": 4, ">=": 4,
	"+": 5, "-": 5,
	"*": 6, "/": 6, "%": 6,
}

func (p *Parser) expression() Node {
	left := p.binary(1)
	if p.peek().Kind != "=" {
		return left
	}
	equals := p.next()
	target, ok := left.(Var)
	if !ok {
		fail(equals.Line, "only a name can go on the left of =")
	}
	return Assign{target.Name, p.expression()}
}

// binary reads operators that are at least as strong as min.
func (p *Parser) binary(min int) Node {
	left := p.unary()
	for strength[p.peek().Kind] >= min {
		op := p.next()
		right := p.binary(strength[op.Kind] + 1)
		left = Binary{left, op, right}
	}
	return left
}

func (p *Parser) unary() Node {
	if k := p.peek().Kind; k == "-" || k == "!" {
		op := p.next()
		return Unary{op, p.unary()}
	}
	return p.primary()
}

func (p *Parser) primary() Node {
	t := p.next()
	switch t.Kind {
	case Number:
		n, _ := strconv.ParseFloat(t.Text, 64)
		return Literal{n}
	case String:
		return Literal{t.Text}
	case "true":
		return Literal{true}
	case "false":
		return Literal{false}
	case "nil":
		return Literal{nil}
	case Name:
		return Var{t}
	case "(":
		inside := p.expression()
		p.expect(")")
		return inside
	case End:
		fail(t.Line, "the program stopped where I expected a value")
	}
	fail(t.Line, "expected a value but found %s", t.Text)
	return nil
}
```

An operator that isn't in the `strength` map gives 0, which is below every `min`. That is how the loop in `binary` knows to stop at `;` or `)`.

## Step 5: see your trees
<!-- bite: 6c1357fc-cbcf-4a08-b894-84c2d868cae0 -->

In `main.go`, only the middle changes: it now parses, and prints each statement's tree.

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: go run . program.suya")
		os.Exit(2)
	}
	source, err := os.ReadFile(os.Args[1])
	if err == nil {
		err = guard(func() {
			for _, statement := range Parse(Lex(string(source))) {
				fmt.Println(Show(statement))
			}
		})
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
```

```bash
go run . price.suya
```

```text
(let price 1500)
(print (* price 2))
```

## Step 6: test it
<!-- bite: a278bc3d-8549-40a7-ac79-59f8ebf93e39 -->

Save this as `parser_test.go` and run `go test .`:

```go
package main

import "testing"

func TestParse(t *testing.T) {
	tests := []struct{ source, want string }{
		{`1 + 2 * 3;`, `(+ 1 (* 2 3))`},
		{`(1 + 2) * 3;`, `(* (+ 1 2) 3)`},
		{`10 - 3 - 2;`, `(- (- 10 3) 2)`},
		{`-2 + 5;`, `(+ (- 2) 5)`},
		{`a = b = 3;`, `(= a (= b 3))`},
		{`n < 2 or n == 5 and ok;`, `(or (< n 2) (and (== n 5) ok))`},
		{`if a { print 1; } else if b { print 2; }`, `(if a (block (print 1)) (if b (block (print 2))))`},
		{`while i < 3 { i = i + 1; }`, `(while (< i 3) (block (= i (+ i 1))))`},
	}
	for _, tt := range tests {
		if got := Show(Parse(Lex(tt.source))[0]); got != tt.want {
			t.Errorf("%s\n got %s\nwant %s", tt.source, got, tt.want)
		}
	}
}

func TestParseMistakes(t *testing.T) {
	tests := []struct{ source, want string }{
		{"let price = 5\nprint price;", "line 2: expected ; but found print"},
		{`print 2 +`, "line 1: the program stopped where I expected a value"},
		{`2 = 5;`, "line 1: only a name can go on the left of ="},
		{`{ print 1;`, "line 1: expected } but found end of file"},
	}
	for _, tt := range tests {
		err := guard(func() { Parse(Lex(tt.source)) })
		if err == nil || err.Error() != tt.want {
			t.Errorf("%s: got %v, want %s", tt.source, err, tt.want)
		}
	}
}
```

Look at the second mistake in the list, `print 2 +`. A good error says what the parser wanted, not just "syntax error".

**Lab:** these files are in [`labs/go/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-go/02-building-the-tree/labs/go) beside this lesson.

## Your project so far
<!-- bite: eb5a1f00-1c64-4443-8476-428a47fddc7e -->

```text
suya/
├── go.mod           ← the project's name and Go version
├── errors.go        ← reports mistakes with a line number
├── token.go         ← what a token is, and the keywords
├── lexer.go         ← cuts text into tokens
├── lexer_test.go    ← checks the lexer
├── ast.go           ← the pieces of the tree, and Show
├── parser.go        ← builds the tree from tokens
├── parser_test.go   ← checks the parser
├── main.go          ← prints the tree of each statement
└── price.suya       ← your first Suya program
```

## Common pitfalls and traps
<!-- bite: 4cf74b0e-f4fb-4240-8197-71ea268a0f1d -->

1. **Forgetting the plus 1.** `10 - 3 - 2` quietly becomes 9.
2. **Keeping brackets in the tree.** They have done their work once the shape is right.
3. **Treating `=` like `-`.** `a = b = 3` goes from the **right**: `b` gets 3 first. That's why `expression` handles it separately.
4. **Letting `next` run past the end.** Ours stays on the end token, so a half-finished program gives an error and not a crash.

## Check your understanding
<!-- bite: 3475cc77-85a2-4980-ab10-3e5f1bd7325c -->

Try each one before you open the answer.

1. <!-- q: mcq id="d6aa5604" -->
   Which tree is right for `2 * 3 + 4`?

   - [x] `(+ (* 2 3) 4)`
   - [ ] `(* 2 (+ 3 4))`
   - [ ] `(+ 2 (* 3 4))`

   <details><summary>Answer</summary>

   `(+ (* 2 3) 4)`. The `*` is stronger, so it takes `2` and `3`, and its answer becomes the left side of `+`.

   </details>

2. <!-- q: mcq id="3759950d" -->
   In the tree `(* (+ 1 2) 3)`, which piece is worked out first?

   - [ ] The `*`, because it is at the top
   - [x] The `+`, because the `*` needs its answer
   - [ ] They happen at the same time

   <details><summary>Answer</summary>

   The `+`. A piece can only give its answer after the pieces below it have given theirs.

   </details>

3. <!-- q: open id="c6296fbf" -->
   Why does the abstract syntax tree not need to keep the brackets from `(1 + 2) * 3`?

   <details><summary>Answer</summary>

   Model answer: the brackets only say that `1 + 2` belongs together. In the tree, `1 + 2` is already one piece under the `*`, so the shape says the same thing.

   </details>

## Check your understanding: worked problems
<!-- bite: 8e668ebd-70e5-45d9-b3b9-63d5ab8bab68 -->

1. <!-- q: exact id="a95a94d4" answer="(- (* 8 2) 5)" -->
   Write the tree for `8 * 2 - 5` with brackets, operator first, like `(+ 1 2)`.

   <details><summary>Answer</summary>

   `*` is stronger, so it takes `8` and `2`. The `-` then takes that answer and `5`: **`(- (* 8 2) 5)`**.

   </details>

2. <!-- q: exact id="a7e52f96" answer="(/ (/ 20 5) 2)" -->
   Write the tree for `20 / 5 / 2`. The `/` operator goes from the left.

   <details><summary>Answer</summary>

   The first `/` takes `20` and `5`. The second takes that answer and `2`: **`(/ (/ 20 5) 2)`**, which is 2. Grouped from the right it would be 8.

   </details>

3. <!-- q: exact id="3028a4da" answer="14" -->
   Work out the value of the tree `(+ 2 (* (- 7 3) 3))`.

   <details><summary>Answer</summary>

   Start from the bottom:

   $$7 - 3 = 4$$

   $$4 \times 3 = 12$$

   $$2 + 12 = \mathbf{14}$$

   </details>

## Practice — independent task
<!-- bite: 45bb5154-60a9-47f8-a8c8-6df8de5a7c5e -->

Bring back the power operator, `**`.

1. Put it back in the lexer.
2. Give it a strength above `*`.
3. Powers go from the **right**: `2 ** 3 ** 2` means `2 ** (3 ** 2)`. Write a test for the tree `(** 2 (** 3 2))`.
4. Change `binary` so `**` groups from the right and everything else still groups from the left.

<details><summary>Hint, after you've tried</summary>

Look at the "plus 1". What happens in worked example 2 if you leave it out?

</details>

**Done when** your new test and all the old ones pass.

## Before moving on
<!-- bite: 60dad95d-18ff-4ec9-ba31-0aa9367514ea -->

You're ready when you can trace `binary` on `4 + 6 / 2 - 1` on paper and get `(- (+ 4 (/ 6 2)) 1)`.

**Next:** [[practicals/dynamically-typed-programming-language-in-go/03-running-programs/index|Running Programs]]. The tree says what to do. Now something has to do it.

## Related
<!-- bite: 13e09d08-a235-463e-90e7-bb6dbbe9098f -->

- [[compilers/03-parsing|Parsing]]: the theory, and other ways to parse.
- [[compilers/04-asts-and-semantic-analysis|ASTs and Semantic Analysis]]: what bigger languages check on the tree before running it.

## About this lesson
<!-- bite: 79141afe-8c9b-41e6-bdd5-fece98dc4496 -->

**Level:** Intermediate. Part 2 of 4 on writing a language in Go. **Checked:** all the code ran on Go 1.26, and the trees are what it printed.
