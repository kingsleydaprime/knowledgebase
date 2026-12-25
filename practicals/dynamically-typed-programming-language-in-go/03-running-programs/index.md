---
id: 8f265f91-f973-4544-8c6b-026cf50522cd
---

# Running Programs

**A tree comes alive when one function walks over it and does what each piece says.**

## Before you start
<!-- bite: 91aff220-fafb-4aa1-94fb-324132c0c6cd -->

You need the parser from [[practicals/dynamically-typed-programming-language-in-go/02-building-the-tree/index|Building the Tree]].

After this lesson you will be able to:

- write the function that works out the value of a tree;
- explain what a scope is, and how a language finds a name;
- run a real Suya program with variables, choices and loops.

## What evaluating is
<!-- bite: ddab0d21-e839-4a32-97ee-e8e33a68bce9 -->

We have the tree `(+ 1 (* 2 3))`. How do we get 7 out of it?

Ask the top piece for its value. It can't answer yet, so it asks the piece on its left and the piece on its right. They do the same. When the answers come back, it adds them.

> **Evaluation is the process of working out the value of an expression. A tree-walking interpreter evaluates a program by visiting the nodes of its abstract syntax tree directly.**

Don't mind the grammar. **Node** is the proper word for a piece of the tree. **Visiting** means calling our function on it. That's all.

## Think of it like this
<!-- bite: 6145dc8e-daa5-417a-978f-711fdb54e962 -->

A manager is asked for the shop's total sales. She asks each branch, each branch asks each of its cashiers, and the cashiers read their own tills. The numbers travel back up, and she adds them once.

Where the picture stops working: the branches could all count at the same time. Our interpreter asks for the left side, waits, and only then asks for the right.

## Where we stopped
<!-- bite: 9cb89c35-7d7b-49ad-8358-55ce9a7744fd -->

`parser.go` gives us a list of statements, each one a tree. `main.go` only prints them.

## Terms used in this lesson
<!-- bite: 051c860f-91e4-4c43-910a-3988b8864eb4 -->

1. **Statement and expression**: As before, a statement does something, and an expression has a value.
2. **Scope**: This is the part of a program where a name can be used. In Suya, each `{ }` makes a new one.
3. **Environment**: This is where the interpreter keeps the names of a scope and their values.
4. **Shadowing**: This is when an inner scope makes a name that already exists outside. Inside, you see the inner one, and the outer one is untouched.
5. **Truthy**: This describes a value that counts as true in an `if`.

## Step 1: where names live
<!-- bite: 8e96a8a1-ab7a-43b0-8e2e-27cfbeea7c39 -->

`let price = 1500;` must remember the price somewhere. A Go map does that: name on one side, value on the other.

But look at this:

```text
let a = 1;
{
    let a = 2;
    print a;
}
print a;
```

## Step 1: a map for each scope
<!-- bite: b5e73ba3-d70a-410b-8751-eb483f78c1f0 -->

That program must print 2, then 1. One map can't hold both. So every `{` gets **its own map**, with an arrow to the scope outside it. To find a name, look in your own map. Not there? Follow the arrow and look in the next.

![The inner scope holds a = 2 and points to the outer scope, which holds a = 1 and price = 1500](../../images/suya-scopes.svg)

**Predict:** inside the inner scope in the picture, what does `price` give?

<details><summary>Check</summary>

1500. It isn't in the inner map, so the search follows the arrow and finds it outside.

</details>

## Step 1: the code
<!-- bite: 7740ef10-8cfd-4575-af59-1d6d8b6aa438 -->

Save this as `env.go`:

```go
package main

// Env is one scope: the names made inside it, and the scope around it.
type Env struct {
	names  map[string]any
	parent *Env
}

func NewEnv(parent *Env) *Env {
	return &Env{names: map[string]any{}, parent: parent}
}

// find walks outwards until it meets the scope that holds the name.
func (e *Env) find(name Token) *Env {
	for scope := e; scope != nil; scope = scope.parent {
		if _, ok := scope.names[name.Text]; ok {
			return scope
		}
	}
	fail(name.Line, "I don't know the name %s", name.Text)
	return nil
}

// Define makes a new name in this scope.
func (e *Env) Define(name Token, value any) {
	if _, ok := e.names[name.Text]; ok {
		fail(name.Line, "%s already exists here", name.Text)
	}
	e.names[name.Text] = value
}

func (e *Env) Get(name Token) any        { return e.find(name).names[name.Text] }
func (e *Env) Set(name Token, value any) { e.find(name).names[name.Text] = value }
```

`Define` only looks in its own scope, and `Set` searches outwards. That is the whole difference between `let a = 2;` and `a = 2;`.

## Step 2: decide the rules
<!-- bite: c892e825-42d8-4bb0-8ae0-48751eb1c8b3 -->

A language is a set of decisions, and now they are yours to make. Here are ours:

1. **What counts as false?** Only `false` and `nil`. So `0` counts as true.
2. **What does text plus a number give?** They join: `"₦" + 1500` is `₦1500`.
3. **What if you divide by zero?** The program stops with an error.
4. **What if a name doesn't exist?** The program stops with an error.
5. **Can you make the same name twice in one scope?** No.

JavaScript, Python and Go each answer these differently. That's a big part of why languages feel different.

## Step 3: exec and eval
<!-- bite: 136f1410-0cc4-400e-9d7f-50c3315ce2a3 -->

Two functions do all the work. `exec` **does** a statement. `eval` **works out** an expression. Each is one big `switch` on the kind of node.

Look at how short `if` is in the code below. Suya's `if` is a Go `if`, and Suya's `while` is a Go `for`. **We are borrowing Go's features to build Suya's.** That is what "built with Go" really means.

## Step 3: the code
<!-- bite: b3a63e7b-8264-4e25-af56-179f1d51a642 -->

Save this as `interp.go`:

```go
package main

import (
	"fmt"
	"io"
	"math"
)

// Interp runs a tree. env is the scope we are in right now.
type Interp struct {
	out io.Writer
	env *Env
}

func NewInterp(out io.Writer) *Interp {
	return &Interp{out: out, env: NewEnv(nil)}
}

// Run does each statement of the program in order.
func (in *Interp) Run(program []Node) {
	for _, s := range program {
		in.exec(s)
	}
}

// exec does one statement.
func (in *Interp) exec(n Node) {
	switch n := n.(type) {
	case Let:
		in.env.Define(n.Name, in.eval(n.Value))
	case Print:
		fmt.Fprintln(in.out, Format(in.eval(n.Value)))
	case ExprStmt:
		in.eval(n.Value)
	case Block:
		in.block(n, NewEnv(in.env))
	case If:
		if truthy(in.eval(n.Cond)) {
			in.exec(n.Then)
		} else if n.Else != nil {
			in.exec(n.Else)
		}
	case While:
		for truthy(in.eval(n.Cond)) {
			in.exec(n.Body)
		}
	}
}

// block does the statements of b inside scope, then goes back to the old scope.
func (in *Interp) block(b Block, scope *Env) {
	old := in.env
	in.env = scope
	for _, s := range b.Body {
		in.exec(s)
	}
	in.env = old
}

// eval works out the value of one expression.
func (in *Interp) eval(n Node) any {
	switch n := n.(type) {
	case Literal:
		return n.Value
	case Var:
		return in.env.Get(n.Name)
	case Assign:
		value := in.eval(n.Value)
		in.env.Set(n.Name, value)
		return value
	case Unary:
		right := in.eval(n.Right)
		if n.Op.Kind == "!" {
			return !truthy(right)
		}
		return -number(n.Op, right)
	case Binary:
		return in.binary(n)
	}
	panic(fmt.Sprintf("eval: unknown node %T", n))
}

func (in *Interp) binary(n Binary) any {
	left := in.eval(n.Left)

	// "and" and "or" may finish without looking at the right side.
	switch n.Op.Kind {
	case "and":
		if !truthy(left) {
			return left
		}
		return in.eval(n.Right)
	case "or":
		if truthy(left) {
			return left
		}
		return in.eval(n.Right)
	}

	right := in.eval(n.Right)
	switch n.Op.Kind {
	case "==":
		return left == right
	case "!=":
		return left != right
	case "+":
		l, leftIsText := left.(string)
		r, rightIsText := right.(string)
		if leftIsText || rightIsText {
			if !leftIsText {
				l = Format(left)
			}
			if !rightIsText {
				r = Format(right)
			}
			return l + r
		}
	}

	l, r := number(n.Op, left), number(n.Op, right)
	switch n.Op.Kind {
	case "+":
		return l + r
	case "-":
		return l - r
	case "*":
		return l * r
	case "/", "%":
		if r == 0 {
			fail(n.Op.Line, "can't divide by zero")
		}
		if n.Op.Kind == "/" {
			return l / r
		}
		return math.Mod(l, r)
	case "<":
		return l < r
	case "<=":
		return l <= r
	case ">":
		return l > r
	case ">=":
		return l >= r
	}
	panic("binary: unknown operator " + n.Op.Text)
}

// truthy: only false and nil count as false.
func truthy(v any) bool { return v != nil && v != false }

// number checks that a value is a number before we do maths with it.
func number(op Token, v any) float64 {
	n, ok := v.(float64)
	if !ok {
		fail(op.Line, "%s needs numbers, but got %s", op.Text, Format(v))
	}
	return n
}
```

`and` and `or` are handled before the right side is touched. In `false and 1 / 0`, the answer is already known, so the division never happens. This is called **short-circuit evaluation**.

## Step 4: put it together
<!-- bite: 641d7a7a-4fa3-4f4d-a2cd-fdda535db749 -->

`main.go` now runs the program. Everything we've built is in one line of `run`: lex, parse, run.

```go
package main

import (
	"fmt"
	"io"
	"os"
)

// run takes source code all the way to its output.
func run(source string, out io.Writer) error {
	return guard(func() {
		NewInterp(out).Run(Parse(Lex(source)))
	})
}

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: go run . program.suya")
		os.Exit(2)
	}
	source, err := os.ReadFile(os.Args[1])
	if err == nil {
		err = run(string(source), os.Stdout)
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
```

## Step 5: a real program
<!-- bite: 83541b29-c6e9-422e-a118-b01c37a4636b -->

FizzBuzz is the traditional first test. Count to 15, and say one word for multiples of 3, another for multiples of 5, and both for multiples of 15. Ours is at a suya spot. Save it as `fizzbuzz.suya`:

```text
# FizzBuzz, with suya and pepper
let i = 1;
while i <= 15 {
    if i % 15 == 0 { print "suya pepper"; }
    else if i % 3 == 0 { print "suya"; }
    else if i % 5 == 0 { print "pepper"; }
    else { print i; }
    i = i + 1;
}
```

```bash
go run . fizzbuzz.suya
```

```text
1
2
suya
4
pepper
suya
7
8
suya
pepper
11
suya
13
14
suya pepper
```

Stop and enjoy that one. You wrote a program in a language that didn't exist this morning.

## Step 6: test it
<!-- bite: 685d00e2-598b-4734-a784-46d0b41ee595 -->

Save this as `suya_test.go` and run `go test .`:

```go
package main

import (
	"bytes"
	"strings"
	"testing"
)

func TestPrograms(t *testing.T) {
	tests := []struct{ name, source, want string }{
		{"order of work", `print 1 + 2 * 3;`, "7"},
		{"text and numbers join", `print "₦" + 1500 * 2;`, "₦3000"},
		{"shadowing", `let a = 1; { let a = 2; print a; } print a;`, "2\n1"},
		{"assignment reaches outwards", `let a = 1; { a = 2; } print a;`, "2"},
		{"loop", `let i = 0; while i < 3 { print i; i = i + 1; }`, "0\n1\n2"},
		{"and stops early", `print false and 1 / 0;`, "false"},
		{"zero is true", `if 0 { print "yes"; } else { print "no"; }`, "yes"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			var out bytes.Buffer
			if err := run(tt.source, &out); err != nil {
				t.Fatal(err)
			}
			if got := strings.TrimSpace(out.String()); got != tt.want {
				t.Errorf("got %q, want %q", got, tt.want)
			}
		})
	}
}

func TestMistakes(t *testing.T) {
	tests := []struct{ source, want string }{
		{"let a = 1;\nprint b;", "line 2: I don't know the name b"},
		{`let a = 1; let a = 2;`, "line 1: a already exists here"},
		{`print 1 / 0;`, "line 1: can't divide by zero"},
		{`print "rice" * 2;`, "line 1: * needs numbers, but got rice"},
	}
	for _, tt := range tests {
		err := run(tt.source, &bytes.Buffer{})
		if err == nil || err.Error() != tt.want {
			t.Errorf("%s: got %v, want %s", tt.source, err, tt.want)
		}
	}
}
```

**Lab:** these files are in [`labs/go/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-go/03-running-programs/labs/go) beside this lesson.

## Your project so far
<!-- bite: 1ca9fb7d-a539-439a-b813-77cfe7bca8d4 -->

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
├── env.go           ← scopes: where names and values live
├── interp.go        ← walks the tree and does the work
├── suya_test.go     ← checks whole programs
├── main.go          ← runs a .suya file
├── price.suya       ← your first Suya program
└── fizzbuzz.suya    ← your first real one
```

## Common pitfalls and traps
<!-- bite: 377a83a5-ad64-45f1-88f3-c65c235abba5 -->

1. **Using one map for everything.** Shadowing breaks, and names leak out of blocks.
2. **Working out both sides of `and` first.** Then `false and 1 / 0` stops the program.
3. **Forgetting to go back to the old scope after a block.** Every later name lands in the wrong place.
4. **Letting Go's own errors reach the user.** If someone multiplies text, say so on the right line. That is what `number` is for.

## Check your understanding
<!-- bite: d3e2b99a-3f8c-4f63-a041-f43863a78a0e -->

Try each one before you open the answer.

1. <!-- q: exact id="1fb2ece2" answer="3" -->
   In Suya, what does this print?

   ```text
   let n = 1;
   { n = 3; }
   print n;
   ```

   <details><summary>Answer</summary>

   **3.** There is no `let` inside the block, so `n = 3` searches outwards and changes the outer `n`.

   </details>

2. <!-- q: exact id="c46d2266" answer="1" -->
   In Suya, what does this print?

   ```text
   let n = 1;
   { let n = 3; }
   print n;
   ```

   <details><summary>Answer</summary>

   **1.** The `let` makes a new `n` in the inner scope. It disappears at `}`, and the outer one was never touched.

   </details>

3. <!-- q: open id="419bcbed" -->
   Why must `and` look at its left side before working out its right side?

   <details><summary>Answer</summary>

   Model answer: if the left side is false, the whole thing is false, so the right side isn't needed. People rely on this to stay safe, as in `n != 0 and 10 / n > 2`, where the division must not happen when `n` is 0.

   </details>

4. <!-- q: gap id="914d5347" answers="scope|environment;outer|parent|next|enclosing" -->
   To find a name, the interpreter looks in the current ___ first. If the name isn't there, it looks in the ___ one.

   <details><summary>Answer</summary>

   Scope, then outer. It keeps following the arrow outwards until it finds the name or runs out of scopes.

   </details>

## Practice — independent task
<!-- bite: 2f4f5bb0-3a79-48b8-a40c-50bb6ec0ec37 -->

Write `total.suya`. It should add up the numbers from 1 to 100 with a `while` loop and print the total.

Then add a rule to the language: `print` with several values, like `print "Total:", total;`, which puts a space between them. You'll touch `ast.go`, `parser.go` and `interp.go`.

**Done when** `total.suya` prints `Total: 5050`, you have a test for the new `print`, and the old tests still pass.

## Before moving on
<!-- bite: bf34d735-727a-4d5e-81f3-cf68e7aa5b5c -->

You're ready when you can explain, with a drawing of two scopes, why `let a = 2;` and `a = 2;` do different things inside a block.

**Next:** [[practicals/dynamically-typed-programming-language-in-go/04-functions-that-remember/index|Functions That Remember]]. Suya can choose and repeat, but you can't give a piece of work a name and use it again.

## Related
<!-- bite: b6f86887-9c41-4d2a-b884-76be1e0e5b20 -->

- [[build-your-own-shit/04-your-own-language|Build Your Own Language]]: the map of the whole project.
- [[programming-fundamentals/06-control-flow|Control Flow]]: choices and loops, from the user's side.

## About this lesson
<!-- bite: 3ca5e08c-3144-4229-8e1f-c80a349288bc -->

**Level:** Intermediate. Part 3 of 4 on writing a language in Go. **Checked:** all the code ran on Go 1.26, and the output is what it printed.
