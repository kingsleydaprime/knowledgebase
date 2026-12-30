# Your Own Shell in C

## What this subject is

**You write danfo, a small shell in C that runs programs, joins them with pipes, and survives Ctrl-C.**

A shell is the program that reads what you type in a terminal and starts other programs. You use one every day, and it's smaller than it looks: about 700 lines by the end. On the way you meet the calls that every Linux program is started with.

## By the end you'll be able to

- start any program with `fork`, `execvp` and `waitpid`;
- send its output to a file or into another program;
- explain why `cd` can't be a program;
- stop a program with Ctrl-Z, and carry on with `fg` and `bg`.

## Before you start

C up to structs and memory, from [[languages/04-c/index|the C subject]]. You need Linux (or WSL on Windows), GCC and Make. The lessons explain processes, signals and pipes as they come.

## Lessons

Read them in order. Each one adds to the same project, and each one ends with a shell that works.

1. [[practicals/your-own-shell-in-c/01-a-loop-that-listens/index|01 — A Loop That Listens]]: read lines, and cut them into words
2. [[practicals/your-own-shell-in-c/02-two-of-you/index|02 — Two of You]]: start programs with `fork` and `execvp`
3. [[practicals/your-own-shell-in-c/03-the-command-that-cannot-be-a-program/index|03 — The Command That Can't Be a Program]]: `cd`, `export`, `exit` and `$NAME`
4. [[practicals/your-own-shell-in-c/04-swapping-the-plugs/index|04 — Swapping the Plugs]]: `<`, `>`, `>>` and `2>`
5. [[practicals/your-own-shell-in-c/05-joining-programs-with-pipes/index|05 — Joining Programs with Pipes]]: `|`, and the pipeline that hangs
6. [[practicals/your-own-shell-in-c/06-ctrl-c-and-the-background/index|06 — Ctrl-C and the Background]]: signals, `&` and zombies
7. [[practicals/your-own-shell-in-c/07-a-room-for-each-job/index|07 — A Room for Each Job]]: process groups, and lending out the terminal
8. [[practicals/your-own-shell-in-c/08-stop-and-carry-on/index|08 — Stop and Carry On]]: Ctrl-Z, `fg` and `bg`

## Related

- [[build-your-own-shit/07-your-own-shell|Shell guide]]: what any shell must cover, in any language.
- [[os/index|Operating Systems]]: the theory behind every call used here.
- [[practicals/index|Practicals]]: other things built step by step.

## About this subject

- **Level:** intermediate for five lessons, then advanced.
- **Checked:** every program ran with GCC on Linux, and its output is printed as it came.
- **Not covered:** `*.txt`, `if` and `for`, functions, and old lines with the up arrow.
