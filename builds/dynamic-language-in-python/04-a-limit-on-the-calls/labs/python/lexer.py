import math
import re
from collections.abc import Iterator
from dataclasses import dataclass
from decimal import Decimal

from mistake import Mistake

KEYWORDS = {"let", "print", "if", "else", "while", "fn",
            "and", "or", "return", "true", "false", "nil"}

# One pattern for every kind of word. The first line that fits wins.
WORD = re.compile(r"""
    (?P<space>   [ \t\r\n]+ | \#[^\n]* )
  | (?P<clash>   [0-9]+ (?:\.[0-9]+)? [A-Za-z_\x80-\U0010FFFF] )
  | (?P<number>  [0-9]+ (?:\.[0-9]+)? )
  | (?P<name>    [A-Za-z_\x80-\U0010FFFF] [A-Za-z_\x80-\U0010FFFF0-9]* )
  | (?P<text>    "[^"\n]*" )
  | (?P<symbol>  [=!<>]= | [-+*/%()<>=!{},;] )
""", re.VERBOSE)


@dataclass(frozen=True, slots=True)
class Token:
    """One word of the program, and the line it is on."""

    kind: str  # "number", "text", "name", "word" or "end"
    value: float | str
    line: int

    def __str__(self) -> str:
        return write_number(self.value) if self.kind == "number" else self.value


def write_number(number: float) -> str:
    """The shortest way to write a number, without an e in it."""
    if number.is_integer() or not math.isfinite(number):
        return f"{number:.0f}"
    return f"{Decimal(repr(number)):f}"


def read_words(source: str) -> Iterator[Token]:
    """Gives the tokens one at a time, as they are asked for."""
    line = 1
    at = 0
    while at < len(source):
        found = WORD.match(source, at)
        if found is None and source[at] == '"':
            raise Mistake(line, "this text has no closing quote")
        if found is None:
            raise Mistake(line, f"I don't know the character '{source[at]}'")

        chars = found.group()
        at = found.end()
        match found.lastgroup:
            case "space":
                line += chars.count("\n")
            case "clash":
                raise Mistake(line, "a number can't run into a name")
            case "number":
                value = float(chars)
                if math.isinf(value):
                    raise Mistake(line, "this number doesn't fit")
                yield Token("number", value, line)
            case "name" if chars not in KEYWORDS:
                yield Token("name", chars, line)
            case "text":
                yield Token("text", chars[1:-1], line)
            case _:
                yield Token("word", chars, line)
    yield Token("end", "end of file", line)
