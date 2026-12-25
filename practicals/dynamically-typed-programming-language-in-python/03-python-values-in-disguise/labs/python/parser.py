from lexer import Token, read_words
from mistake import Mistake
from tree import (Assign, Binary, Block, Expr, If, Let, Literal, Name, Print, Stmt, Unary,
                  While)

# How tightly each operator holds the values beside it.
STRENGTH = {"or": 1, "and": 2, "==": 3, "!=": 3, "<": 4, "<=": 4, ">": 4, ">=": 4,
            "+": 5, "-": 5, "*": 6, "/": 6, "%": 6}


class Parser:
    """Walks along the tokens, and builds the tree."""

    def __init__(self, source: str):
        self.words = read_words(source)
        self.token = next(self.words)  # the one we are looking at

    # Small helpers do all the walking.

    def next(self) -> Token:
        token = self.token
        self.token = next(self.words)
        return token

    def sees(self, chars: str) -> bool:
        return self.token.kind == "word" and self.token.value == chars

    def match(self, chars: str) -> bool:
        found = self.sees(chars)
        if found:
            self.next()
        return found

    def wanted(self, what: str) -> Mistake:
        return Mistake(self.token.line, f"expected {what} but found {self.token}")

    def expect(self, chars: str) -> None:
        if not self.match(chars):
            raise self.wanted(chars)

    def name(self) -> str:
        if self.token.kind != "name":
            raise self.wanted("a name")
        return self.next().value

    # Statements.

    def program(self) -> list[Stmt]:
        stmts = []
        while self.token.kind != "end":
            stmts.append(self.statement())
        return stmts

    def block(self) -> Block:
        body = []
        self.expect("{")
        while not self.sees("}") and self.token.kind != "end":
            body.append(self.statement())
        self.expect("}")
        return Block(body)

    def choice(self) -> If:
        cond = self.expression()
        then = self.block()
        otherwise = None
        if self.match("else"):
            otherwise = self.choice() if self.match("if") else self.block()
        return If(cond, then, otherwise)

    def statement(self) -> Stmt:
        line = self.token.line
        if self.sees("{"):
            return self.block()
        if self.match("if"):
            return self.choice()
        if self.match("while"):
            return While(self.expression(), self.block())

        # The rest end with a semicolon.
        stmt = self.simple(line)
        self.expect(";")
        return stmt

    def simple(self, line: int) -> Stmt:
        if self.match("let"):
            name = self.name()
            self.expect("=")
            return Let(name, self.expression(), line)
        if self.match("print"):
            return Print(self.expression())
        return self.expression()

    # Expressions.

    def primary(self) -> Expr:
        if self.match("("):
            inside = self.expression()
            self.expect(")")
            return inside
        line = self.token.line
        match self.token:
            case Token("number" | "text", value):
                self.next()
                return Literal(value, line)
            case Token("name", name):
                self.next()
                return Name(name, line)
            case Token("word", "nil" | "true" | "false" as word):
                self.next()
                return Literal({"nil": None, "true": True, "false": False}[word], line)
            case Token("end"):
                raise Mistake(line, "the program stopped where I expected a value")
            case _:
                raise self.wanted("a value")

    def unary(self) -> Expr:
        if self.sees("-") or self.sees("!"):
            sign = self.next()
            return Unary(sign.value, self.unary(), sign.line)
        return self.primary()

    def binary(self, weakest: int) -> Expr:
        """Reads operators that are at least as strong as weakest."""
        left = self.unary()
        while self.token.kind == "word" and STRENGTH.get(self.token.value, 0) >= weakest:
            sign = self.next()
            right = self.binary(STRENGTH[sign.value] + 1)
            left = Binary(sign.value, left, right, sign.line)
        return left

    def expression(self) -> Expr:
        left = self.binary(1)
        if not self.sees("="):
            return left
        line = self.next().line
        if not isinstance(left, Name):
            raise Mistake(line, "only a name can go on the left of =")
        return Assign(left.name, self.expression(), line)


def parse(source: str) -> list[Stmt]:
    """Turns source code into a tree."""
    return Parser(source).program()
