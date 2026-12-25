from typing import Any

from mistake import Mistake


class Scope:
    """The names made in one place, and an arrow to the scope outside."""

    __slots__ = ("names", "parent")

    def __init__(self, parent: "Scope | None"):
        self.names: dict[str, Any] = {}
        self.parent = parent

    def define(self, name: str, value: Any, line: int) -> None:
        """Makes a new name in this scope."""
        if name in self.names:
            raise Mistake(line, f"{name} already exists here")
        self.names[name] = value

    def find(self, name: str, line: int) -> dict[str, Any]:
        """Finds the names that hold this one, here or further out."""
        scope = self
        while scope is not None:
            if name in scope.names:
                return scope.names
            scope = scope.parent
        raise Mistake(line, f"I don't know the name {name}")
