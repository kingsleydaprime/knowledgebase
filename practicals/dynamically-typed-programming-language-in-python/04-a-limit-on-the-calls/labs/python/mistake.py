class Mistake(Exception):
    """A mistake in the user's program. Raise one, and suya.py prints it."""

    def __init__(self, line: int, message: str):
        super().__init__(f"line {line}: {message}")
