from dataclasses import dataclass

from lexer import write_number

# Expressions: pieces that have a value.


@dataclass(slots=True)
class Literal:
    value: None | bool | float | str  # nil, true, 1500, "rice"
    line: int


@dataclass(slots=True)
class Name:
    name: str
    line: int


@dataclass(slots=True)
class Assign:
    name: str
    value: "Expr"
    line: int


@dataclass(slots=True)
class Unary:
    op: str
    right: "Expr"
    line: int


@dataclass(slots=True)
class Binary:
    op: str
    left: "Expr"
    right: "Expr"
    line: int


@dataclass(slots=True)
class Call:
    callee: "Expr"
    args: list["Expr"]
    line: int


Expr = Literal | Name | Assign | Unary | Binary | Call

# Statements: pieces that do something. An expression can be one too.


@dataclass(slots=True)
class Let:
    name: str
    value: Expr
    line: int


@dataclass(slots=True)
class Print:
    value: Expr


@dataclass(slots=True)
class Block:
    body: list["Stmt"]


@dataclass(slots=True)
class If:
    cond: Expr
    then: Block
    otherwise: "Block | If | None"


@dataclass(slots=True)
class While:
    cond: Expr
    body: Block


@dataclass(slots=True)
class Fn:
    name: str
    params: list[str]
    body: Block
    line: int


@dataclass(slots=True)
class Return:
    value: Expr


Stmt = Let | Print | Block | If | While | Fn | Return | Expr


def show(piece: Expr | Stmt) -> str:
    """Writes a piece with brackets around it: (+ 1 (* 2 3))"""
    match piece:
        case Literal(None):
            return "nil"
        case Literal(bool(value)):
            return "true" if value else "false"
        case Literal(float(value)):
            return write_number(value)
        case Literal(value):
            return f'"{value}"'
        case Name(name):
            return name
        case Assign(name, value):
            return f"(= {name} {show(value)})"
        case Unary(op, right):
            return f"({op} {show(right)})"
        case Binary(op, left, right):
            return f"({op} {show(left)} {show(right)})"
        case Call(callee, args):
            return f"({' '.join(['call', show(callee), *map(show, args)])})"
        case Let(name, value):
            return f"(let {name} {show(value)})"
        case Print(value):
            return f"(print {show(value)})"
        case Block(body):
            return f"({' '.join(['block', *map(show, body)])})"
        case If(cond, then, None):
            return f"(if {show(cond)} {show(then)})"
        case If(cond, then, otherwise):
            return f"(if {show(cond)} {show(then)} {show(otherwise)})"
        case While(cond, body):
            return f"(while {show(cond)} {show(body)})"
        case Fn(name, params, body):
            return f"({' '.join(['fn', name, *params, show(body)])})"
        case Return(value):
            return f"(return {show(value)})"
        case _:
            raise TypeError(f"show doesn't know {piece!r}")
