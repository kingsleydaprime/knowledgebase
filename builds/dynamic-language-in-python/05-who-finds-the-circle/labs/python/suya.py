#!/usr/bin/env python3
import argparse
import gc
import sys
from pathlib import Path

from interp import run
from mistake import Mistake
from parser import parse
from scope import Scope


def fail(message: object) -> int:
    """Prints what went wrong, after everything the program printed before it."""
    sys.stdout.flush()
    print(message, file=sys.stderr)
    return 1


def report() -> None:
    """Asks Python's own collector which scopes are still in memory."""
    before = sum(isinstance(thing, Scope) for thing in gc.get_objects())
    gc.collect()
    after = sum(isinstance(thing, Scope) for thing in gc.get_objects())
    print(f"scopes left at the end: {before}, after one more look: {after}", file=sys.stderr)


def main() -> int:
    options = argparse.ArgumentParser(prog="suya")
    options.add_argument("program")
    options.add_argument("--memory", action="store_true", help="count the scopes left at the end")
    options.add_argument("--no-gc", action="store_true", help="never look for circles")
    chosen = options.parse_args()

    if chosen.no_gc:
        gc.disable()
    sys.setrecursionlimit(100_000)  # our own limit, of 1,000 Suya calls, comes first
    try:
        run(parse(Path(chosen.program).read_bytes().decode()))
    except (Mistake, OSError, UnicodeDecodeError) as problem:
        return fail(problem)
    except RecursionError:
        return fail("this program goes too deep")
    if chosen.memory:
        report()
    return 0


if __name__ == "__main__":
    sys.exit(main())
