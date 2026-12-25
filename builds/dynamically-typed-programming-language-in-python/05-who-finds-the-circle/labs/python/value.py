from dataclasses import dataclass

from lexer import write_number
from scope import Scope
from tree import Fn


@dataclass(slots=True, eq=False)  # two functions are equal only if they are the same one
class Function:
    """A function's code, and the scope it was made in."""

    code: Fn
    home: Scope


# Any value a Suya program can hold.
Value = None | bool | float | str | Function


def truthy(value: Value) -> bool:
    """Only false and nil count as false."""
    return value is not None and value is not False


def same(left: Value, right: Value) -> bool:
    """Python says 1.0 == True. Suya doesn't."""
    return type(left) is type(right) and left == right


def to_text(value: Value) -> str:
    match value:
        case None:
            return "nil"
        case bool():
            return "true" if value else "false"
        case float():
            return write_number(value)
        case str():
            return value
        case Function(code):
            return f"<fn {code.name}>"
        case _:
            raise TypeError(f"{value!r} is not a Suya value")
