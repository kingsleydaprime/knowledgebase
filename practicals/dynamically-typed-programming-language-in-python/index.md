# A Dynamically Typed Programming Language in Python

## What this subject is

**You write the Suya language in Python, which gives you nearly everything for free, and then shows you the bill.**

The stages are the same as in any language: cut the code into words, build a tree, walk the tree. What changes is how much Python does for you. It cuts the words with one pattern, takes the tree apart with `match`, and cleans up all the memory. You only have to keep its own rules out of your language.

## By the end you'll be able to

- write a lexer as one regular expression, and hand out tokens with a generator;
- describe a tree with dataclasses, and walk it with `match`;
- find the places where Python's rules slip into your language;
- explain the recursion limit, reference counting and the garbage collector, and measure what they cost.

## Before you start

Python up to regular expressions, from [[languages/06-python/index|the Python subject]]. You don't need the Go, Rust, C or C++ version first. You need Python 3.12 or newer, and nothing else to install.

## Lessons

Read them in order. Each one adds files to the same project.

1. [[practicals/dynamically-typed-programming-language-in-python/01-words-in-one-pattern/index|01 — Words in One Pattern]]: a lexer that fits in one regular expression
2. [[practicals/dynamically-typed-programming-language-in-python/02-a-tree-of-dataclasses/index|02 — A Tree of Dataclasses]]: small classes, `match`, and a forgotten case that stays silent
3. [[practicals/dynamically-typed-programming-language-in-python/03-python-values-in-disguise/index|03 — Python Values in Disguise]]: running programs, and keeping `1 == true` out
4. [[practicals/dynamically-typed-programming-language-in-python/04-a-limit-on-the-calls/index|04 — A Limit on the Calls]]: functions and closures, and five Python calls for one of ours
5. [[practicals/dynamically-typed-programming-language-in-python/05-who-finds-the-circle/index|05 — Who Finds the Circle]]: the garbage collector on and off, the price in seconds, and five languages side by side

## Related

- [[build-your-own-shit/04-your-own-language|Programming Language guide]]: what any language must cover, and where to go after closures.
- [[practicals/index|Practicals]]: this language built in other languages.
- [[practicals/dynamically-typed-programming-language-in-c/index|A Dynamically Typed Programming Language in C]]: the same language, with every byte looked after by hand.

## About this subject

- **Level:** intermediate for three lessons, then advanced.
- **Checked:** every program ran with Python 3.12 and 3.14 on Linux, and its output is printed as it came. The finished version was compared with the C++ one on more than 2,000 small programs.
- **Not covered:** lists, modules, bytecode, types, and making it as fast as the other versions.
