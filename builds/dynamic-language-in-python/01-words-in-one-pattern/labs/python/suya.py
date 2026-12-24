#!/usr/bin/env python3
import sys
from pathlib import Path

from lexer import read_words
from mistake import Mistake


def fail(message: object) -> int:
    """Prints what went wrong, after everything the program printed before it."""
    sys.stdout.flush()
    print(message, file=sys.stderr)
    return 1


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: suya.py program.suya", file=sys.stderr)
        return 2
    try:
        source = Path(sys.argv[1]).read_bytes().decode()
        for token in read_words(source):
            print(f"line {token.line}  {token.kind:<6}  {token}")
    except (Mistake, OSError, UnicodeDecodeError) as problem:
        return fail(problem)
    return 0


if __name__ == "__main__":
    sys.exit(main())
