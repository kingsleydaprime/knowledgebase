---
id: b81ddabd-52b1-4df3-a0fe-9203a34067dc
---

# A View of the Text

**In C++, a piece of text can be lent out without being copied, but nobody checks that its owner is still there.**

## Before you start
<!-- bite: 1c9c0e2c-9b40-475d-9210-8ab9bfd087f0 -->

You need C++ as far as classes: [[languages/05-cpp/03-references-and-const|References and const]], [[languages/05-cpp/04-classes-and-raii|Classes and RAII]] and a look at [[languages/05-cpp/12-exceptions-and-error-handling|Exceptions]]. You need GCC 13 or newer, and Make. You don't need the C version of this project, and you don't need to know how languages are made.

After this lesson you will be able to:

- choose between owning a text and only viewing it;
- describe a token with `std::variant`, and read it with `std::visit`;
- find a view that outlived its text.

## What a lexer in C++ is
<!-- bite: b392dd4d-3ee2-4e48-9dc2-6f950efb1f0f -->

A programming language is a program that reads text and does what the text says. We're building one called **Suya**, in C++. The first part takes a line like `let price = 1500;` and cuts it into words.

> **A lexer is a program that converts a sequence of characters into a sequence of tokens.**

A **character** is one letter, digit or sign. A **token** is one word of the program, and `;` counts as a word too.

Why C++? In C, you ask for memory and you give it back, by hand, every time. C++ has another idea: tie the giving back to the closing brace `}`, so it happens by itself. This whole project tests that idea. It'll carry us a long way, and then a small Suya function will break it.

## Think of it like this
<!-- bite: 8c4a240e-0de0-4f76-a1a3-a4be2046fe77 -->

A library has one copy of a rare book. You can't take it home, but you may sit and read page 12. The library **owns** the book. You only have a **view** of it.

Ten people can view the book at once, and it costs nothing, because nobody photocopies anything.

Where the picture stops working: if the library burns down, you'd notice. In C++ your view still looks fine, and it shows you rubbish.

## The three jobs
<!-- bite: 9f13f3f0-62e1-4fe5-8834-8d54659cd7e0 -->

1. **Lexing**: cut the text into words.
2. **Parsing**: build a tree that shows which words belong together.
3. **Evaluating**: walk the tree and do what it says.

![Source code goes to the lexer, which makes tokens, then to the parser, which makes a tree, then to the evaluator, which gives the output](../../images/suya-pipeline.svg)

We start with the first.

## Step 1: start the project
<!-- bite: f4834f37-f99d-4bec-bad2-34619784e909 -->

Make a folder called `suya`. Every file goes in it. Save this as `Makefile`, and use a real tab before each command:

```make
CXXFLAGS = -std=c++20 -Wall -Wextra -Werror=switch -g -O2
CHECKS = -D_GLIBCXX_ASSERTIONS -fsanitize=address,undefined
FILES = $(wildcard *.cpp)
MAKEFLAGS += -j4

suya: $(FILES:.cpp=.o)
	$(CXX) $^ -o $@

%.o: %.cpp *.h
	$(CXX) $(CXXFLAGS) -c $< -o $@

test: suya
	sh test.sh ./suya

# The same tests, in a slower build that checks every use of memory.
suya-check: $(FILES:.cpp=.check.o)
	$(CXX) $(CHECKS) $^ -o $@

%.check.o: %.cpp *.h
	$(CXX) $(CXXFLAGS) $(CHECKS) -c $< -o $@

check: suya-check
	sh test.sh ./suya-check

clean:
	rm -f suya suya-check *.o

.PHONY: test check clean
```

There are two builds here. `make test` uses the normal one. `make check` uses a slow one that watches every use of memory and shouts when something is wrong. The watchers are called **AddressSanitizer** and **UndefinedBehaviorSanitizer**. On Fedora, get them with `sudo dnf install libasan libubsan`. On Ubuntu they come with `g++`.

C++ is slow to compile, so the Makefile builds each file on its own, four at a time.

## Step 2: a mistake is something you throw
<!-- bite: 698698ef-2922-44a8-85be-3739e3c7fee9 -->

When a Suya program has a mistake, we say so and stop. Save this as `error.h`:

```cpp
#pragma once

#include <format>
#include <stdexcept>
#include <string>

/// A mistake in the user's program. Throw one, and main prints it.
struct Mistake : std::runtime_error {
    Mistake(int line, const std::string& message)
        : std::runtime_error(std::format("line {}: {}", line, message)) {}
};
```

`throw Mistake(2, "...")` leaves the function at once, and the one that called it, and so on, until somebody catches it. On the way out, everything each function owned is cleaned up. That's worth a lot: we can stop from anywhere, however deep, and leave nothing behind.

`std::format` puts values where the `{}` are. It knows the type of each one, so you can't mix up `%s` and `%d` as in C.

## Step 3: a token knows what it is
<!-- bite: 1695668a-6505-491e-9c06-48d6811f0d02 -->

A token can be a number, some text, a name, a word like `let`, or the end of the file. Exactly one of them. For that, C++ has `std::variant`.

> **A variant is a type-safe union: an object that holds a value of exactly one of a fixed list of types, and knows which one.**

Yh, "type-safe union". Take it slowly. A **union** is one box that can hold different things at different times. **Type-safe** means that you can't take out a number if there's a name inside: C++ checks the label for you.

![Three tokens. Each has a label and a box: a Number holding 1500, a Name viewing the letters price in the source, and an End holding nothing](../../images/suya-cpp-token.svg)

## Step 3: the header
<!-- bite: 407abb0f-db07-4fd0-a349-378aa7af2b2f -->

Save this as `lexer.h`:

```cpp
#pragma once

#include <cstddef>
#include <string>
#include <string_view>
#include <variant>

// The kinds of word a program is made of. Each carries only what it needs.
struct Number { double value; };
struct Text { std::string_view chars; };
struct Name { std::string_view chars; };
struct Word { std::string_view chars; }; // let, if, +, ; and the rest
struct End {};

/// One word of the program, and the line it is on.
struct Token {
    std::variant<Number, Text, Name, Word, End> kind;
    int line;
};

/// Cuts tokens from a text that somebody else owns.
class Lexer {
public:
    explicit Lexer(std::string_view source) : rest(source) {}
    Token next();

private:
    std::string_view rest; // what we haven't read yet
    int line = 1;

    char at(std::size_t i) const;
    std::string_view take(std::size_t length);
    void skip_spaces();
    Token number();
    Token name();
    Token text();
};

std::string write_number(double number);
std::string spelling(const Token& token);
```

`std::string` **owns** its letters, and frees them. `std::string_view` is only a view: where the letters start, and how many there are.

> **A string view is an object that refers to a sequence of characters owned by something else, without copying it.**

So a `Lexer` never copies the source. The price is written in the comment above the class: somebody else must own that text, and keep it.

## Step 4: looking ahead
<!-- bite: 48ca87a3-f343-4aaf-961b-14ef9c0c1b94 -->

To know if `1.5` is one number, we must look at the character after the dot. What if the file ends there?

A `std::string_view` has no special character at its end, as C text does. And `rest[i]` doesn't check `i`. Read past the end and you're in undefined behaviour, as in C.

So every look goes through one small function, `at`. It checks first, and gives back 0 when there's nothing there. A 0 isn't a digit, a letter or a sign, so every test fails on it and we stop.

## Step 5: the lexer
<!-- bite: 36304de7-ea51-43e8-b7fa-530a353fbf5d -->

Save this as `lexer.cpp`:

```cpp
#include "lexer.h"

#include <algorithm>
#include <array>
#include <charconv>

#include "error.h"

namespace {

constexpr std::array<std::string_view, 12> KEYWORDS = {
    "let", "print", "if", "else", "while", "fn", "and", "return", "true", "false", "nil", "or"};

// Longer symbols come first, so "<=" is tried before "<".
constexpr std::array<std::string_view, 19> SYMBOLS = {"==", "!=", "<=", ">=", "+", "-", "*",
                                                      "/",  "%",  "(",  ")",  "<", ">", "=",
                                                      "!",  "{",  "}",  ",",  ";"};

bool is_digit(char c) { return c >= '0' && c <= '9'; }

/// Letters, _ and every byte of a character that isn't plain English.
bool is_letter(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_' ||
           static_cast<unsigned char>(c) >= 0x80;
}

/// How each kind of token is written. std::visit picks the right one.
struct Spelling {
    std::string operator()(const Number& number) const { return write_number(number.value); }
    std::string operator()(const Text& text) const { return std::string(text.chars); }
    std::string operator()(const Name& name) const { return std::string(name.chars); }
    std::string operator()(const Word& word) const { return std::string(word.chars); }
    std::string operator()(const End&) const { return "end of file"; }
};

} // namespace

std::string spelling(const Token& token) { return std::visit(Spelling{}, token.kind); }

/// The shortest way to write a number that reads back as the same number.
std::string write_number(double number) {
    std::array<char, 400> digits; // the longest one needs fewer than this
    auto done = std::to_chars(digits.data(), digits.data() + digits.size(), number,
                              std::chars_format::fixed);
    return std::string(digits.data(), done.ptr);
}

/// The character i places ahead, or 0 if the text ends before it.
char Lexer::at(std::size_t i) const { return i < rest.size() ? rest[i] : '\0'; }

/// Cuts the first characters off, and moves past them.
std::string_view Lexer::take(std::size_t length) {
    std::string_view taken = rest.substr(0, length);
    rest.remove_prefix(taken.size());
    return taken;
}

/// Moves past spaces, new lines and comments.
void Lexer::skip_spaces() {
    while (!rest.empty()) {
        char c = at(0);
        if (c == '#') {
            take(rest.find('\n')); // up to the end of the line, or of the file
        } else if (c == ' ' || c == '\t' || c == '\r' || c == '\n') {
            if (c == '\n') line++;
            take(1);
        } else {
            return;
        }
    }
}

Token Lexer::number() {
    std::size_t length = 0;
    while (is_digit(at(length))) length++;
    if (at(length) == '.' && is_digit(at(length + 1))) {
        length++;
        while (is_digit(at(length))) length++;
    }
    if (is_letter(at(length))) throw Mistake(line, "a number can't run into a name");
    std::string_view digits = take(length);
    double value = 0;
    auto done = std::from_chars(digits.data(), digits.data() + digits.size(), value);
    if (done.ec != std::errc{}) throw Mistake(line, "this number doesn't fit");
    return {Number{value}, line};
}

Token Lexer::name() {
    std::size_t length = 0;
    while (is_letter(at(length)) || is_digit(at(length))) length++;
    std::string_view chars = take(length);
    if (std::ranges::find(KEYWORDS, chars) != KEYWORDS.end()) return {Word{chars}, line};
    return {Name{chars}, line};
}

Token Lexer::text() {
    take(1); // the opening quote
    std::size_t length = rest.find_first_of("\"\n");
    if (at(length) != '"') throw Mistake(line, "this text has no closing quote");
    std::string_view chars = take(length);
    take(1); // the closing quote
    return {Text{chars}, line};
}

/// Cuts the next token from the source.
Token Lexer::next() {
    skip_spaces();
    if (rest.empty()) return {End{}, line};
    if (is_digit(at(0))) return number();
    if (is_letter(at(0))) return name();
    if (at(0) == '"') return text();
    for (std::string_view symbol : SYMBOLS) {
        if (rest.starts_with(symbol)) return {Word{take(symbol.size())}, line};
    }
    throw Mistake(line, std::format("I don't know the character '{}'", at(0)));
}
```

The part inside `namespace { }` is private to this file, like `static` in C.

**Predict:** `Spelling` has five functions with the same name. Which one runs for the token `price`?

<details><summary>Check</summary>

The one that takes a `Name`. `std::visit` looks at what's inside the variant and calls the function whose type fits. An object like `Spelling` is called a **visitor**.

</details>

## Step 5: a trap with round numbers
<!-- bite: ae2e2ae3-4dca-4b69-b07e-a848758156ae -->

Why did we write `write_number`? Because the easy way has a surprise in it. This line:

```cpp
std::cout << std::format("{} {}", 100000.0, 1500.0) << '\n';
```

printed this:

```text
1e+05 1500
```

`std::format` picks the **shortest** way to write a number, and `1e+05` is shorter than `100000`. Correct, but nobody wants to see that on a bill. With `std::chars_format::fixed`, we ask for ordinary digits.

## Step 6: see the tokens
<!-- bite: 1b23a1d3-f1bd-4de7-9708-6f903e8dcbfc -->

Save this as `main.cpp`:

```cpp
#include <array>
#include <format>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>

#include "lexer.h"

/// Reads a whole file.
static std::string read_file(const std::string& path) {
    std::ifstream file(path, std::ios::binary);
    if (!file) throw std::runtime_error("can't open " + path);
    return std::string(std::istreambuf_iterator<char>(file), {});
}

/// What we call each kind of token, in the same order as in Token.
constexpr std::array KIND = {"number", "text", "name", "word", "end"};

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "usage: suya program.suya\n";
        return 2;
    }
    try {
        std::string source = read_file(argv[1]);
        Lexer lexer(source);
        Token token{};
        do {
            token = lexer.next();
            std::cout << std::format("line {}  {:<6}  {}\n", token.line, KIND[token.kind.index()],
                                     spelling(token));
        } while (!std::holds_alternative<End>(token.kind));
    } catch (const std::exception& problem) {
        std::cerr << problem.what() << '\n';
        return 1;
    }
}
```

And a first Suya program, `price.suya`:

```text
# the price of two plates
let price = 1500;
print price * 2;
```

Nobody closes the file in `read_file`. The `std::ifstream` closes it when it goes away, at the end of the function. This is called **RAII**, and here is the official wording:

> **RAII (resource acquisition is initialisation) is a technique in which a resource is acquired by an object's constructor and released by its destructor, so that it is held exactly as long as the object lives.**

Wait, don't run. A **resource** is anything you must give back, such as a file or memory. The **constructor** runs when an object is made, and the **destructor** when it dies. So: tie the thing to an object, and it's given back when the object dies.

## Step 6: what it prints
<!-- bite: 6fd0df96-bef7-402b-b609-d1de611d4d60 -->

```bash
make
./suya price.suya
```

```text
line 2  word    let
line 2  name    price
line 2  word    =
line 2  number  1500
line 2  word    ;
line 3  word    print
line 3  name    price
line 3  word    *
line 3  number  2
line 3  word    ;
line 4  end     end of file
```

The comment on line 1 is gone, and line numbers still count it.

## Step 7: test it
<!-- bite: 0eab65d5-f025-41b2-818a-602417f063d8 -->

Each check writes a small program to a file, runs it, and compares. Save this as `test.sh`:

```sh
#!/bin/sh
# Cuts small Suya programs into tokens and compares the words.
suya=$1
file=$(mktemp)
trap 'rm -f "$file"' EXIT
passed=0
failed=0

check() { # check PROGRAM WANTED
    printf '%s' "$1" > "$file"
    # Keep only the words, on one line, to make the tests easy to read.
    got=$("$suya" "$file" 2>&1 | sed 's/^line [0-9]*  [a-z]* *//' | tr '\n' ' ' | sed 's/ end of file $//; s/ *$//')
    if [ "$got" = "$2" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s\n  got:    %s\n' "$1" "$2" "$got"
    fi
}

check 'let x = 5;' 'let x = 5 ;'
check 'letter' 'letter'
check 'a<=b' 'a <= b'
check '1.5 # a comment' '1.5'
check '"jollof rice"' 'jollof rice'
check 'ẹja' 'ẹja'
check 'let b = @;' "let b = line 1: I don't know the character '@'"
check 'print "rice;' 'print line 1: this text has no closing quote'
check '12abc' "line 1: a number can't run into a name"

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
```

Run `make test`, then `make check`. Both should say:

```text
9 passed, 0 failed
```

**Lab:** these files are in [`labs/cpp/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-cpp/01-a-view-of-the-text/labs/cpp) beside this lesson.

## Step 8: burn the library
<!-- bite: fb531665-9184-4726-9bd7-afeed93ca1a8 -->

Our `main` keeps the text in `source`, then makes a lexer. Why not do it in one line? We tried this in a copy:

```cpp
        Lexer lexer(read_file(argv[1]));
```

It compiles. With all our warnings on, GCC said nothing. Then `./suya price.suya` printed:

```text
line 1: I don't know the character ''
```

The text that `read_file` gave back had no name, so nobody kept it. It was freed at the `;`, and the lexer went on viewing the place where it used to be.

![On the first line, read_file makes a text and the lexer views it. At the semicolon the text is freed, and the view still points to the same place](../../images/suya-cpp-dangling.svg)

## Step 8: let the tool find it
<!-- bite: cba85231-72e2-49b4-9477-5d5cd7e47e81 -->

You could stare at that for an hour. The checking build needs one second. This is the start of what `./suya-check price.suya` said, shortened:

```text
ERROR: AddressSanitizer: heap-use-after-free
READ of size 1
    #0 Lexer::at(unsigned long) const lexer.cpp:49
    ...
freed by thread T0 here:
    ...
    #8 main main.cpp:28
```

It names the line that read the text, and the line that freed it. In Rust this program doesn't compile at all. In C++ it does, so run `make check` often.

## Your project so far
<!-- bite: 0ba29888-080b-4082-b7cf-950a44b5f8bb -->

```text
suya/
├── Makefile      ← two builds: normal, and checking
├── error.h       ← a mistake that can be thrown
├── lexer.cpp     ← cuts text into tokens
├── lexer.h       ← what a token is
├── main.cpp      ← prints the tokens of a file
├── price.suya    ← your first Suya program
└── test.sh       ← checks the lexer
```

## Common pitfalls and traps
<!-- bite: cde6d59f-6d24-4d8c-bc51-106c486136f6 -->

1. **A view of something with no name.** The text dies at the `;`. Give it a name that lives longer than the view.
2. **Returning a `std::string_view` of a local text.** The text dies at the `}`, and the view goes out into the world.
3. **Reading `rest[i]` without checking `i`.** Nothing stops you. `make check` turns on a check for it, with `_GLIBCXX_ASSERTIONS`.
4. **Trying `<` before `<=`.** The first symbol that fits wins, so longer ones go first.

## Check your understanding
<!-- bite: 00f6e738-7c1f-4fdd-bc90-e41077449f86 -->

Try each one before you open the answer.

1. <!-- q: mcq id="124cda8d" -->
   Which line leaves `word` viewing text that is gone?

   - [ ] `std::string s = "rice"; std::string_view word = s;`
   - [x] `std::string_view word = std::string("rice") + "!";`
   - [ ] `std::string word = std::string("rice") + "!";`

   <details><summary>Answer</summary>

   In the second one, the joined text has no name, so it's freed at the `;`. In the first, `s` keeps the text. In the third, `word` owns its own text.

   </details>

2. <!-- q: exact id="e3e166f5" answer="1" -->
   A `std::variant<double, std::string, bool>` is alive. How many values does it hold?

   <details><summary>Answer</summary>

   Exactly **1**. It's one of the three types, never two at once.

   </details>

3. <!-- q: open id="96b04f45" -->
   Nothing in `read_file` closes the file. Why is it closed anyway, even if an exception is thrown?

   <details><summary>Answer</summary>

   Model answer: the file belongs to a `std::ifstream` object. When the function ends, by returning or by throwing, that object is destroyed, and its destructor closes the file.

   </details>

## Practice — independent task
<!-- bite: 8fb9cd21-df9b-47f1-942b-90e438b6c87b -->

Let `//` start a comment, as `#` does.

1. Add a test first: `6 / 2 // half` should give the words `6 / 2`.
2. Change `skip_spaces` until it passes.
3. Then try the one-line `Lexer` from step 8 yourself, and read the whole report.

**Done when** the new test and the nine old ones pass under both `make test` and `make check`, and you can point to the two lines the report names.

## Before moving on
<!-- bite: 0ca4691f-d7af-4eae-818a-16faa7c92bc9 -->

You're ready when you can say who owns the source text, who only views it, and which one must live longer.

**Next:** [[practicals/dynamically-typed-programming-language-in-cpp/02-a-tree-that-frees-itself/index|A Tree That Frees Itself]]. The words are in a row. A tree will show which ones belong together, and each branch will need an owner.

## Related
<!-- bite: 8a903e15-7204-40ae-80ee-a3ee43fab81c -->

- [[practicals/dynamically-typed-programming-language-in-c/01-words-that-point/index|Words That Point]]: the same lexer in C, where you build the view yourself.
- [[practicals/dynamically-typed-programming-language-in-rust/01-words-that-carry-their-values/index|Words That Carry Their Values]]: the same lexer in Rust, where the compiler checks that the source is still there.
- [[compilers/02-lexical-analysis|Lexical Analysis]]: the theory.

## About this lesson
<!-- bite: 8187e08b-9498-4b0b-95b9-b6072734e2ab -->

**Level:** Intermediate. Part 1 of 5 on writing a language in C++. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed. The finished files were clean under AddressSanitizer, UndefinedBehaviorSanitizer and Valgrind.
