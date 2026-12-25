---
id: 482defed-bc3e-4857-8f16-49a1db7c9e15
---

# Functions That Remember

**A function in Suya is a value that carries its code and the scope it was made in.**

## Before you start
<!-- bite: fa027cdf-0da1-44e8-b6c6-882f3df9912a -->

You need the running interpreter from [[practicals/dynamically-typed-programming-language-in-go/03-running-programs/index|Running Programs]], especially scopes.

After this lesson you will be able to:

- add functions, calls and `return` to a language;
- explain what a closure is, with a drawing;
- say what a small language still lacks before people could use it for work.

## What a function is, from the inside
<!-- bite: a4d34691-0ef9-4e38-ac47-a0841880b295 -->

You have written hundreds of functions. What does the language do when you call one?

Less than you'd think: make a new scope, put the arguments in it, run the body, and bring the answer back. The only real question is what that new scope points to, and the answer gives us closures.

> **A closure is a function together with the environment in which it was defined, so that it can use variables from that environment even after the surrounding code has finished.**

Yh, that one looks like it wants to fight. The **environment** is only the scope from the last lesson: the map of names. So a closure is a function that keeps an arrow to the scope where it was born.

## Think of it like this
<!-- bite: a840ec98-355b-446e-82d8-33a2846f6b24 -->

A child leaves home for school with a lunch box packed that morning. At noon, far from home, the lunch box still has what was put in it. It doesn't matter what other children's boxes hold.

The function is the child, and the lunch box is the scope it was made in.

Where the picture stops working: a lunch box is a copy of the food. A closure doesn't copy the values. It keeps the real scope, so it can also **change** what is in it.

## Where we stopped
<!-- bite: afe526b1-5167-45f9-9637-121f1deee155 -->

Suya runs `let`, `print`, `if`, `while` and blocks. This is the program we want next. Each table in a restaurant gets its own order counter. Save it as `orders.suya`:

```text
# One counter for each table. Each one remembers its own number.
fn make_counter(table) {
    let orders = 0;
    fn add() {
        orders = orders + 1;
        return table + ": " + orders;
    }
    return add;
}

let table_one = make_counter("Table 1");
let table_two = make_counter("Table 2");
print table_one();
print table_one();
print table_two();

fn fib(n) {
    if n < 2 { return n; }
    return fib(n - 1) + fib(n - 2);
}
print fib(20);
```

The hard part is `orders`. `make_counter` has finished by the time we call `table_one()`, so why does its `orders` still exist?

## Terms used in this lesson
<!-- bite: c503d42b-b8cc-493d-908f-ea9170e65af5 -->

1. **Parameter**: This is a name a function waits to be given, such as `n` in `fn double(n)`.
2. **Argument**: This is the value you give it, such as `5` in `double(5)`.
3. **Call**: This is the act of using a function.
4. **Closure**: This is a function with the scope it was made in, as defined above.
5. **Recursion**: This is when a function calls itself.

## Seeing the closure
<!-- bite: 79a28668-3507-4e41-99ba-e745a3a203be -->

When `make_counter("Table 1")` runs, it makes a scope with `table` and `orders`. The `add` function is made inside it, so `add` keeps an arrow to it. When we call `make_counter("Table 2")`, a second scope is made, with its own `orders`.

![table_one and table_two are two functions with the same code, and each one points to its own scope: Table 1 has orders = 2 and Table 2 has orders = 1](../../images/suya-closures.svg)

In Go we get the "still exists" part free. As long as something points to a scope, Go's garbage collector leaves it alone. In C you would have to manage that yourself.

## Step 1: the function file
<!-- bite: 3672dce1-f142-4deb-b09e-17279d849cbc -->

This one file holds the new tree pieces, the reading and the running. Save it as `functions.go`:

```go
package main

// The new pieces of the tree.

// Fn makes a function: fn add(a, b) { return a + b; }
type Fn struct {
	Name   Token
	Params []Token
	Body   Block
}

// Return leaves a function with a value: return a + b;
type Return struct{ Value Node }

// Call uses a function: add(2, 3)
type Call struct {
	Fn    Node
	Paren Token
	Args  []Node
}

// Function is a value, like a number is. It remembers the scope it was made in.
type Function struct {
	fn   Fn
	home *Env
}

func (f *Function) String() string { return "<fn " + f.fn.Name.Text + ">" }

// Reading them.

func (p *Parser) function() Node {
	name := p.expect(Name)
	p.expect("(")
	var params []Token
	for p.peek().Kind != ")" {
		params = append(params, p.expect(Name))
		if !p.match(",") {
			break
		}
	}
	p.expect(")")
	return Fn{name, params, p.block()}
}

func (p *Parser) returnValue() Node {
	if p.match(";") {
		return Return{Literal{nil}}
	}
	value := p.expression()
	p.expect(";")
	return Return{value}
}

// call reads a value, then any brackets after it: counter()()
func (p *Parser) call() Node {
	value := p.primary()
	for p.peek().Kind == "(" {
		paren := p.next()
		var args []Node
		for p.peek().Kind != ")" {
			args = append(args, p.expression())
			if !p.match(",") {
				break
			}
		}
		p.expect(")")
		value = Call{value, paren, args}
	}
	return value
}

// Running them.

const maxDepth = 1000

func (in *Interp) call(n Call) any {
	f, ok := in.eval(n.Fn).(*Function)
	if !ok {
		fail(n.Paren.Line, "only functions can be called")
	}
	if len(n.Args) != len(f.fn.Params) {
		fail(n.Paren.Line, "%s needs %d values, but got %d", f.fn.Name.Text, len(f.fn.Params), len(n.Args))
	}

	scope := NewEnv(f.home)
	for i, param := range f.fn.Params {
		scope.Define(param, in.eval(n.Args[i]))
	}

	in.depth++
	if in.depth > maxDepth {
		fail(n.Paren.Line, "%s called itself too many times", f.fn.Name.Text)
	}
	in.block(f.fn.Body, scope)
	in.depth--

	result := in.result
	in.returning, in.result = false, nil
	return result
}
```

The most important line is `scope := NewEnv(f.home)`. The new scope points to where the function was **made**, not where it was **called**. Change it to `NewEnv(in.env)` and the closure is gone.

## Step 2: teach the parser
<!-- bite: 2b7e25c4-68ca-415f-9667-90f175e075bf -->

Three small changes connect it. In `parser.go`, add two cases to `statement`, just before the one for `while`:

```go
	case p.match("fn"):
		return p.function()
	case p.match("return"):
		return p.returnValue()
```

And in `unary`, change the last line from `return p.primary()` to:

```go
	return p.call()
```

## Step 3: teach the interpreter to return
<!-- bite: 3fb35836-1b72-4917-a895-00c4216e9631 -->

`return` is awkward. It can sit inside an `if`, inside a `while`, inside a block, and it must leave **all** of them at once.

Our way: raise a flag. `return` stores the value and sets `returning` to true. Every loop checks the flag and stops. When we get back to the call, it takes the value and lowers the flag.

In `interp.go`, add three fields to `Interp`:

```go
	depth     int  // how many calls are open right now
	returning bool // a return has happened, and we are on our way out
	result    any  // the value being returned
```

Then in `exec`, replace the `While` case and add two more:

```go
	case While:
		for !in.returning && truthy(in.eval(n.Cond)) {
			in.exec(n.Body)
		}
	case Fn:
		in.env.Define(n.Name, &Function{n, in.env})
	case Return:
		in.result = in.eval(n.Value)
		in.returning = true
```

## Step 3: the last three edits
<!-- bite: b81e7d4d-5653-4ed0-a21f-6ecfe09ad262 -->

Still in `interp.go`. The loop in `block` must stop when the flag is up:

```go
	for _, s := range b.Body {
		in.exec(s)
		if in.returning {
			break
		}
	}
```

The loop in `Run` does the same:

```go
	for _, s := range program {
		in.exec(s)
		if in.returning {
			break // a return outside any function ends the program
		}
	}
```

And `eval` gets one more case, after `Binary`:

```go
	case Call:
		return in.call(n)
```

## Step 4: run it
<!-- bite: 3516f2c8-9518-4f7e-9abc-a9e2e0cf94bb -->

```bash
go run . orders.suya
```

```text
Table 1: 1
Table 1: 2
Table 2: 1
6765
```

Table 1 counted to 2, Table 2 has its own 1, and `fib(20)` gave 6765 by calling itself thousands of times.

**You now have a working programming language**, in about 750 lines of Go.

## Step 5: test it
<!-- bite: b8f93c02-8e9e-4860-ab61-10a018065dee -->

Replace `suya_test.go` with this, or add these cases to yours, and run `go test .`:

```go
package main

import (
	"bytes"
	"strings"
	"testing"
)

func TestPrograms(t *testing.T) {
	tests := []struct{ name, source, want string }{
		{"call", `fn add(a, b) { return a + b; } print add(2, 3);`, "5"},
		{"no return gives nil", `fn f() {} print f();`, "nil"},
		{"return leaves a loop", `fn f() { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();`, "3"},
		{"recursion", `fn fib(n) { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);`, "6765"},
		{"closures keep their own numbers", `
			fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
			let a = make(); let b = make();
			a(); a();
			print a(); print b();`, "3\n1"},
		{"a function uses the scope it was made in", `
			let x = "outside";
			fn show() { print x; }
			fn run() { let x = "inside"; show(); }
			run();`, "outside"},
		{"a function is a value", `fn hi() {} print hi;`, "<fn hi>"},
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
		{`let x = 5; x();`, "line 1: only functions can be called"},
		{"fn f(a) {}\nf();", "line 2: f needs 1 values, but got 0"},
		{`fn f() { return f(); } f();`, "line 1: f called itself too many times"},
	}
	for _, tt := range tests {
		err := run(tt.source, &bytes.Buffer{})
		if err == nil || err.Error() != tt.want {
			t.Errorf("%s\n got %v\nwant %s", tt.source, err, tt.want)
		}
	}
}
```

The last mistake matters. A function that calls itself forever would use up memory until Go itself crashes. The `maxDepth` check stops it first, with a message in Suya's own words.

**Lab:** the finished files are in [`labs/go/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-go/04-functions-that-remember/labs/go) beside this lesson.

## Your project so far
<!-- bite: f9aa8d66-54a2-49fa-8797-9005872bdf25 -->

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
├── functions.go     ← functions, calls and closures
├── suya_test.go     ← checks whole programs
├── main.go          ← runs a .suya file
├── price.suya       ← your first Suya program
├── fizzbuzz.suya    ← choices and loops
└── orders.suya      ← functions that remember
```

Want to show somebody? `go build -o suya .` makes one file they can run without installing Go.

## What real languages add
<!-- bite: 64887ee6-65e2-4140-9b91-274b2b926e60 -->

Suya is real, but small. Before people could use it for work, it would need:

1. **Lists and maps**, to hold many values.
2. **A standard library**: files, dates, the network.
3. **Modules**, to split a program over many files.
4. **Speed.** Walking a tree is slow. Python and others first turn the tree into simple instructions called [[compilers/10-bytecode-and-virtual-machines|bytecode]]. Go and Rust turn it into machine code.
5. **Tools**: a formatter, a debugger, help inside the editor.
6. **People** who want to write in it, which is the hardest one.

Suya also borrows Go's garbage collector. The language we write in shapes the language we make.

## Common pitfalls and traps
<!-- bite: a91b9e0d-ed96-4ba8-b35f-53bfd8562f75 -->

1. **Pointing the new scope at the caller.** Functions then see different variables depending on who calls them.
2. **Forgetting to check the flag in `while`.** `return` inside `while true` would never leave.
3. **Not lowering the flag after a call.** The rest of the program stops too.
4. **No limit on depth.** One wrong Suya function crashes your whole interpreter.

## Check your understanding
<!-- bite: c9824043-b36c-4343-baa4-d22a1988a393 -->

Try each one before you open the answer.

1. <!-- q: mcq id="81cc01c4" -->
   When a Suya function is called, what does its new scope point to?

   - [ ] The scope of the code that called it
   - [x] The scope the function was made in
   - [ ] Always the outermost scope
   - [ ] Nothing

   <details><summary>Answer</summary>

   The scope it was made in. That is what lets it keep using names from there, even when it is called from somewhere else.

   </details>

2. <!-- q: exact id="e67dd548" answer="2" -->
   In Suya, what is the last number this prints?

   ```text
   fn make() {
       let n = 0;
       fn up() { n = n + 1; return n; }
       return up;
   }
   let a = make();
   let b = make();
   a();
   b();
   print a();
   ```

   <details><summary>Answer</summary>

   **2.** `a` and `b` each have their own `n`. `a` was called twice, so its `n` is 2. Calling `b` changed only `b`'s.

   </details>

3. <!-- q: open id="2f20420a" -->
   What is a closure? Explain it to someone who has never programmed, then give the standard definition.

   <details><summary>Answer</summary>

   Model answer: it is a set of instructions that carries a small box of things it needs, packed where it was written, and the box goes with it wherever it is used. The standard definition: a closure is a function together with the environment in which it was defined.

   </details>

4. <!-- q: open id="9ba14cef" -->
   Why does an interpreter limit how many calls can be open at once?

   <details><summary>Answer</summary>

   Model answer: a function that calls itself forever keeps using more memory. Without a limit the interpreter itself would crash. With one, the user gets a clear message that points at their own line.

   </details>

## Practice — independent task
<!-- bite: fcad3d27-c902-4d35-9888-117a854bc45a -->

Give Suya two abilities of its own, without copying from anywhere:

1. **A built-in function**, `len(text)`, which gives the number of characters. `len("₦500")` must be 4.
2. **A prompt**: when you run `go run .` with no file, it reads a line, runs it, and waits for the next. A `let` from one line must still be there on the next, and a mistake must not close the prompt.

Then write a program in Suya that you would actually use, such as one that splits a bill.

**Done when** both work and are tested where you can, and your own program runs from its file.

## Before moving on
<!-- bite: 5b40e8d5-c4cd-456d-8b44-38ea1b573d9f -->

You're ready when you can close the lesson, draw the two scopes behind `table_one` and `table_two`, and explain why they don't share a counter.

**Next:** [[build-your-own-shit/18-your-own-compiler|Your Own Compiler]]. Suya walks its tree every time. A compiler turns the tree into real machine code, once.

## Related
<!-- bite: 0a2864ae-90af-4278-9c52-50fec654a9a0 -->

- [[build-your-own-shit/04-your-own-language|Build Your Own Language]]: the bytecode and type-checking routes from here.
- [[compilers/11-garbage-collection|Garbage Collection]]: what Go was doing for us.
- [Crafting Interpreters](https://craftinginterpreters.com): a free book that builds a bigger language, first in Java and then in C.

## About this lesson
<!-- bite: 306c4c8c-4fbf-405d-8616-e6b493f2cc51 -->

**Level:** Intermediate. Part 4 of 4 on writing a language in Go. **Checked:** all the code ran on Go 1.26, and the output is what it printed.
