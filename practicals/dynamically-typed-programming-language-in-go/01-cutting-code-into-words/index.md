---
id: b4a78ac9-1d54-4f54-a32e-2a0ef1508e77
---

# Cutting Code into Words

**A programming language is run by another program, and that program can be written in Go.**

## Before you start
<!-- bite: 96af3e5f-84e9-440f-964b-147ca59ef03d -->

You need some Go: functions, slices, maps and structs, from [[languages/02-go/02-language-fundamentals|Language Fundamentals]] to [[languages/02-go/05-errors|Errors]]. Go must be installed ([[languages/02-go/01-installing-and-setting-up-go|Installing and Setting Up Go]]). You don't need to know anything about how languages are made.

After this lesson you will be able to:

- say what it means for a language to be "built with Go";
- name the three stages that take code to a result;
- write a lexer that cuts code into tokens and reports mistakes with a line number.

## What building a language in Go is
<!-- bite: 0f906cae-2d92-4c92-a802-fed860963e20 -->

You have probably heard that a language or a tool "is written in Go" and wondered how. How can one language make another?

Start from what code is: text in a file. A computer's processor can't read `print 2 + 3;`. So somebody writes a program that opens the file, reads the text, and does what it says. That program is what people call "the language" when they install it. Python's is mostly written in C. TypeScript's newest one is written in Go. Go's own one is written in Go.

> **An interpreter is a program that reads source code written in a programming language and carries out its instructions directly. A compiler translates the source code into another language, usually machine code, to be run later.**

Relax, you've used both. **Source code** is the text you type. An interpreter reads it and acts at once; a compiler writes out a translation first. You're going to write an interpreter.

## Think of it like this
<!-- bite: 48b38c95-350d-4d72-916b-3b638055d60c -->

A customer hands the cook a note written as one long line: *tworiceonechicken*. Before cooking, the cook does three things: splits it into words (*two, rice, one, chicken*), works out which words belong together (*two rice*, *one chicken*), and then cooks.

Our program does the same three jobs in the same order.

Where the picture stops working: a cook can guess what a messy note means. Our program can't guess anything. If a word makes no sense, it must stop and say where.

## The language: Suya
<!-- bite: 8794b130-2925-4f81-b8f6-109c7f098434 -->

Our language is called **Suya**, and its files end in `.suya`. By the end of these four lessons it will run this:

```text
fn double(n) { return n * 2; }
let price = 1500;
print "Two plates: " + double(price);
```

## The three jobs
<!-- bite: 96c379b9-eb0d-4fce-9e9b-29668fef8353 -->

The cook's three jobs have proper names:

1. **Lexing**: cut the text into words.
2. **Parsing**: work out which words belong together, and build a tree.
3. **Evaluating**: walk the tree and do what it says.

![Source code goes to the lexer, which makes tokens, then to the parser, which makes a tree, then to the evaluator, which gives the output](../../images/suya-pipeline.svg)

This lesson does the first one.

## Terms used in this lesson
<!-- bite: 1d67af63-1dff-4838-b508-7108b4cb8525 -->

1. **Token**: This is one word of a program, such as `let`, `price`, `=` or `1500`. A full stop at the end of a sentence counts as something, and so does a `;` here.
2. **Lexer**: This is also known as a **scanner** or **tokeniser**. It is the part that cuts text into tokens.
3. **Keyword**: This is a word the language keeps for itself, such as `let` or `if`. You can't use it as a name.
4. **Rune**: This is Go's word for one character. An `ẹ` or a `₦` is one rune, even though it takes several bytes.

## Step 1: start the project
<!-- bite: 4e0c18d8-38d1-4d45-8050-56cec699b59c -->

Make a folder and a Go module. A module is just a Go project with a name.

```bash
mkdir suya
cd suya
go mod init suya
```

Every file in these lessons goes in this folder.

## Step 2: decide what a token is
<!-- bite: b717e4c0-ded9-4654-9577-82e64b371aa6 -->

Each token needs three things: what kind of word it is, its text, and its line. The line looks boring now, but without it every error message would say "something is wrong somewhere".

Save this as `token.go`:

```go
package main

// Kind says what sort of word a token is.
type Kind string

const (
	Number Kind = "number"
	String Kind = "string"
	Name   Kind = "name"
	End    Kind = "end of file"
)

// Token is one word of the program. For keywords and symbols,
// the Kind is the text itself, such as "let" or "+".
type Token struct {
	Kind Kind
	Text string
	Line int
}

var keywords = map[string]bool{
	"let": true, "print": true, "if": true, "else": true, "while": true,
	"fn": true, "return": true, "true": true, "false": true, "nil": true,
	"and": true, "or": true,
}
```

For keywords and symbols the kind is the text itself, so later we can simply ask "is the next token a `let`?"

## Step 3: a way to report mistakes
<!-- bite: 591ac348-6c67-4ae5-808d-a27fda5f1ee3 -->

People will make mistakes in Suya, and those aren't bugs in our Go code. Save this as `errors.go`:

```go
package main

import "fmt"

// Error is a mistake in the user's program, with the line it is on.
type Error struct {
	Line int
	Msg  string
}

func (e *Error) Error() string {
	return fmt.Sprintf("line %d: %s", e.Line, e.Msg)
}

// fail stops everything and reports a mistake in the user's program.
func fail(line int, format string, args ...any) {
	panic(&Error{line, fmt.Sprintf(format, args...)})
}

// guard runs work, and turns a call to fail into an ordinary Go error.
func guard(work func()) (err error) {
	defer func() {
		switch r := recover().(type) {
		case nil:
		case *Error:
			err = r
		default:
			panic(r) // a bug in our own Go code: don't hide it
		}
	}()
	work()
	return nil
}
```

`fail` stops everything with `panic`, and `guard` catches it and hands back a normal Go error. Normally Go code returns errors one step at a time. Here a mistake can be found deep inside many calls, and all of them must stop, so this is one of the few places where `panic` is the tidy choice. Go's own `text/template` parser does the same.

## Step 4: how the lexer moves
<!-- bite: 6514cbe8-0a47-4ce5-a3a9-c85a5c2ccfe9 -->

The lexer keeps one number, `i`: the place it has reached. It looks at the character there, decides what kind of word is starting, and moves `i` to the end of that word.

Take `1500;`. The first character is a digit, so a number is starting. Keep moving while the characters are digits. At `;` we stop, and everything from the start to here is one token.

![The lexer reading 1500 followed by a semicolon: start stays on the first digit while i moves right until it meets the semicolon](../../images/suya-lexer-cursor.svg)

Names work the same way, with one trap. Read the **whole** name first, then ask if it's a keyword. If you look for `let` first, `letter` becomes `let` and `ter`.

**Predict:** what tokens should `a<=b` give, three or four? Decide before you read the code.

## Step 5: the lexer
<!-- bite: 4f89e2aa-6c52-41f3-b104-ee05e5808dd3 -->

Save this as `lexer.go`:

```go
package main

import (
	"strings"
	"unicode"
)

// Lex cuts the source code into tokens.
func Lex(source string) []Token {
	src := []rune(source)
	var tokens []Token
	line, i := 1, 0
	add := func(kind Kind, text string) {
		tokens = append(tokens, Token{kind, text, line})
	}

	for i < len(src) {
		c := src[i]
		start := i
		switch {
		case c == '\n':
			line++
			i++
		case unicode.IsSpace(c):
			i++
		case c == '#': // a comment runs to the end of the line
			for i < len(src) && src[i] != '\n' {
				i++
			}
		case isDigit(c):
			for i < len(src) && isDigit(src[i]) {
				i++
			}
			if i+1 < len(src) && src[i] == '.' && isDigit(src[i+1]) {
				i++
				for i < len(src) && isDigit(src[i]) {
					i++
				}
			}
			add(Number, string(src[start:i]))
		case unicode.IsLetter(c) || c == '_':
			for i < len(src) && (unicode.IsLetter(src[i]) || isDigit(src[i]) || src[i] == '_') {
				i++
			}
			word := string(src[start:i])
			if keywords[word] {
				add(Kind(word), word)
			} else {
				add(Name, word)
			}
		case c == '"':
			i++
			for i < len(src) && src[i] != '"' && src[i] != '\n' {
				i++
			}
			if i == len(src) || src[i] == '\n' {
				fail(line, "this text has no closing quote")
			}
			add(String, string(src[start+1:i]))
			i++
		default:
			if i+1 < len(src) {
				two := string(src[i : i+2])
				if two == "==" || two == "!=" || two == "<=" || two == ">=" {
					add(Kind(two), two)
					i += 2
					continue
				}
			}
			if !strings.ContainsRune("+-*/%()<>=!{},;", c) {
				fail(line, "I don't know the character %q", c)
			}
			add(Kind(string(c)), string(c))
			i++
		}
	}
	add(End, "")
	return tokens
}

func isDigit(c rune) bool { return c >= '0' && c <= '9' }
```

The answer was three: `a`, `<=`, `b`. The lexer checks for two-character symbols before one-character ones, or `<=` would split into `<` and `=`.

## Step 6: see the tokens
<!-- bite: bdc9bbf9-e1c3-4578-9c80-6e857293b567 -->

Save this as `main.go`. For now it only prints the tokens:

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
			for _, t := range Lex(string(source)) {
				fmt.Printf("line %d  %-12s %s\n", t.Line, t.Kind, t.Text)
			}
		})
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
```

And a first Suya program, `price.suya`:

```text
# the price of two plates
let price = 1500;
print price * 2;
```

## Step 6: what it prints
<!-- bite: 61248706-4f43-492b-a410-e70ede6a1b9b -->

Run it from the `suya` folder:

```bash
go run . price.suya
```

```text
line 2  let          let
line 2  name         price
line 2  =            =
line 2  number       1500
line 2  ;            ;
line 3  print        print
line 3  name         price
line 3  *            *
line 3  number       2
line 3  ;            ;
line 4  end of file
```

Line 1 is missing because it was a comment, and the lexer skipped it. The last token marks the end, so the parser will know when to stop.

Now put an `@` in the program and run it again. You get `line 2: I don't know the character '@'`, or whichever line you put it on.

## Step 7: test it
<!-- bite: c8cde78e-d76a-4445-ae32-f5976ad2cbad -->

Save this as `lexer_test.go`, then run `go test .`:

```go
package main

import (
	"strings"
	"testing"
)

func TestLex(t *testing.T) {
	tests := []struct{ source, want string }{
		{`let x = 5;`, `let x = 5 ;`},
		{`letter`, `letter`},             // one name, not let + ter
		{`a<=b`, `a <= b`},               // two characters, one token
		{`1.5 # a comment`, `1.5`},       // the comment is gone
		{`"jollof rice"`, `jollof rice`}, // the quotes are gone
		{`ẹja = 2`, `ẹja = 2`},           // Yoruba names work
	}
	for _, tt := range tests {
		var words []string
		for _, tok := range Lex(tt.source) {
			if tok.Kind != End {
				words = append(words, tok.Text)
			}
		}
		if got := strings.Join(words, " "); got != tt.want {
			t.Errorf("Lex(%s) = %s, want %s", tt.source, got, tt.want)
		}
	}
}

func TestLexMistakes(t *testing.T) {
	tests := []struct{ source, want string }{
		{"let a = 1;\nlet b = @;", `line 2: I don't know the character '@'`},
		{`print "rice;`, `line 1: this text has no closing quote`},
	}
	for _, tt := range tests {
		err := guard(func() { Lex(tt.source) })
		if err == nil || err.Error() != tt.want {
			t.Errorf("got %v, want %s", err, tt.want)
		}
	}
}
```

It should end with `ok`. Look at the Yoruba name `ẹja`: it works because we cut the text into runes, not bytes.

**Lab:** these files are in [`labs/go/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-go/01-cutting-code-into-words/labs/go) beside this lesson.

## Your project so far
<!-- bite: efbb1970-5979-4c77-a1fd-59c40af7a39b -->

```text
suya/
├── go.mod          ← the project's name and Go version
├── errors.go       ← reports mistakes with a line number
├── token.go        ← what a token is, and the keywords
├── lexer.go        ← cuts text into tokens
├── lexer_test.go   ← checks the lexer
├── main.go         ← prints the tokens of a file
└── price.suya      ← your first Suya program
```

## Common pitfalls and traps
<!-- bite: 9b4f4abc-81dc-4087-9c6f-64dbd6d4f16c -->

1. **Checking for keywords too early.** `letter` becomes `let` and `ter`. Read the whole word first.
2. **Checking `<` before `<=`.** Always try the longer symbol first.
3. **Leaving the line out of the token.** Adding it later means touching everything.
4. **Forgetting to move `i`.** If one case doesn't move it, the loop never ends.

## Check your understanding
<!-- bite: e96b50b7-c73c-4685-a62a-a15889a85bab -->

Try each one before you open the answer.

1. <!-- q: mcq id="ed778d8e" -->
   What does a lexer do?

   - [x] Cuts source code into tokens
   - [ ] Builds a tree from tokens
   - [ ] Runs the program
   - [ ] Turns the program into machine code

   <details><summary>Answer</summary>

   It cuts the text into tokens. Building the tree is the parser's job, and running it is the evaluator's.

   </details>

2. <!-- q: exact id="f3f90328" answer="6" -->
   How many tokens are in `total = total + 1.5;`? Count the `;`, but not the end-of-file marker. Careful with `1.5`.

   <details><summary>Answer</summary>

   Let's list them: `total`, `=`, `total`, `+`, `1.5`, `;`. That is **6**, because `1.5` is one token.

   </details>

3. <!-- q: open id="0e7139e7" -->
   Why must a lexer read a whole name before checking whether it is a keyword?

   <details><summary>Answer</summary>

   Model answer: because a name can begin with a keyword's letters. If it looked for `let` first, the name `letter` would be cut into the keyword `let` and the name `ter`.

   </details>

4. <!-- q: open id="a8c71b2d" -->
   A friend asks, "How can a language be built with Go?" Explain it to them in two or three sentences.

   <details><summary>Answer</summary>

   Model answer: code is only text, so some program has to read it and do what it says. That program can be written in any language, including Go. When people say a language is built with Go, they mean its interpreter or compiler is a Go program.

   </details>

## Practice — independent task
<!-- bite: b64fac37-95bf-4a29-aceb-60897f9a48d4 -->

Add a new symbol to Suya: `**`, for powers. Only the lexer changes in this lesson.

1. Write a test first: `2**3` should give the words `2 ** 3`.
2. Run it and watch it fail.
3. Change `lexer.go` until it passes.
4. Check that `2*3` still gives `2 * 3`.

**Done when** both tests pass. Then take it out again, because the parser doesn't know about `**`.

## Before moving on
<!-- bite: 2d417075-5a1d-46c2-ba6a-c916078b801a -->

You're ready when you can write, from memory, the loop that reads a number.

**Next:** [[practicals/dynamically-typed-programming-language-in-go/02-building-the-tree/index|Building the Tree]]. We have words, but `1 + 2 * 3` must mean 7 and not 9. A flat list of words can't say that; a tree can.

## Related
<!-- bite: d87ab58f-a3c2-449d-a56b-c3165dfcd957 -->

- [[build-your-own-shit/04-your-own-language|Build Your Own Language]]: the map of this project for any language.
- [[compilers/02-lexical-analysis|Lexical Analysis]]: the theory behind lexers.
- [[software-engineering/05-why-companies-change-languages|Why Companies Change Languages]]: why TypeScript's compiler moved to Go.

## About this lesson
<!-- bite: e387801c-24ed-4eb6-be13-73038e21e182 -->

**Level:** Intermediate. Part 1 of 4 on writing a language in Go. **Checked:** all the code ran on Go 1.26, and the output is what it printed.
