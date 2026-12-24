#!/usr/bin/env python3
import sys
from pathlib import Path

from interp import run
from mistake import Mistake
from parser import parse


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
        run(parse(source))
    except (Mistake, OSError, UnicodeDecodeError) as problem:
        return fail(problem)
    return 0


if __name__ == "__main__":
    sys.exit(main())
